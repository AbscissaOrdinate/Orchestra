//! Run history for explain queries (WS-02 §3.5, ADR-0007): the current world, a ring of recent
//! snapshots, rolling autosaves, user saves, the scenario-start world and the input log.
//! Autosaves and user saves are in-memory snapshots, or, with a save directory, files in the
//! ARC-062 save format that explain queries read back (POAM #78).
//! History settings are run settings, not world state: nothing here feeds back into `step`.
use crate::explain::{Breakdown, ExplainError, VarKey};
use crate::ids::Tick;
use crate::notify::{Notification, always_on};
use crate::pipeline::{TickReport, step, step_capture};
use crate::record::{MAX_NOTE, Note, NoteError, Recorder};
use crate::save::{Hash, InputLog, Save, SaveHeader, save_bytes, state_hash};
use crate::state::{Order, World};
use std::borrow::Cow;
use std::collections::{BTreeMap, BTreeSet, VecDeque};
use std::path::PathBuf;
use std::sync::Arc;

/// The values `ring` and `autosave_every` may take.
pub const HISTORY_STEPS: [u8; 7] = [1, 2, 3, 6, 12, 18, 24];

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct HistoryConfig {
    pub ring: u8,
    pub autosave_every: u8,
    pub autosaves_kept: u8,
}

impl Default for HistoryConfig {
    fn default() -> Self {
        Self {
            ring: 12,
            autosave_every: 12,
            autosaves_kept: 3,
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum HistoryError {
    /// `ring` not in `HISTORY_STEPS`.
    Ring(u8),
    /// `autosave_every` not in `HISTORY_STEPS`.
    AutosaveEvery(u8),
    /// `autosaves_kept` must be 3 (§3.5).
    AutosavesKept(u8),
    /// `InterruptSet` cap not in `ADVANCE_CAPS`.
    AdvanceCap(u16),
    /// `resume`'s start world is not the one the save was played from.
    WrongStart,
}

impl HistoryConfig {
    pub fn validate(&self) -> Result<(), HistoryError> {
        if !HISTORY_STEPS.contains(&self.ring) {
            return Err(HistoryError::Ring(self.ring));
        }
        if !HISTORY_STEPS.contains(&self.autosave_every) {
            return Err(HistoryError::AutosaveEvery(self.autosave_every));
        }
        if self.autosaves_kept != 3 {
            return Err(HistoryError::AutosavesKept(self.autosaves_kept));
        }
        Ok(())
    }
}

/// The caps `advance` accepts.
pub const ADVANCE_CAPS: [u16; 6] = [1, 3, 6, 12, 24, 60];

/// What stops `advance` besides the always-on notifications: the selected kinds and the tick cap.
/// A session setting: not in `World`, not hashed, not logged (§3.3).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct InterruptSet {
    kinds: BTreeSet<Cow<'static, str>>,
    cap: u16,
}

impl InterruptSet {
    pub fn new(kinds: BTreeSet<Cow<'static, str>>, cap: u16) -> Result<Self, HistoryError> {
        if !ADVANCE_CAPS.contains(&cap) {
            return Err(HistoryError::AdvanceCap(cap));
        }
        Ok(Self { kinds, cap })
    }
}

impl Default for InterruptSet {
    fn default() -> Self {
        Self {
            kinds: BTreeSet::new(),
            cap: 12,
        }
    }
}

/// Why `advance` returned.
#[derive(Clone, Debug, PartialEq)]
pub enum Stop {
    /// The notifications of the last tick that stopped it.
    Interrupt(Vec<Notification>),
    Cap,
    EndOfRun(EndReason),
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum EndReason {
    /// The scenario's last month has been played.
    EndDate,
    /// The player's polity was absorbed.
    PlayerPolityEnded,
}

/// An autosave or user save: held in memory, or (`None`) only in its file.
struct Stored {
    tick: Tick,
    file: String,
    world: Option<Arc<World>>,
}

/// Where `explain_at` finds the snapshot it starts from. Only `Ring` is instant; the UI shows
/// "recomputing" for the others.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Source {
    Ring,
    Autosave,
    UserSave,
    Start,
}

/// Snapshot convention: a world whose `header.tick` is `n` is the state before tick `n` runs,
/// i.e. after tick `n − 1`. `explain_at(.., t)` reads the snapshot with `header.tick = t + 1`.
pub struct History {
    config: HistoryConfig,
    start: Arc<World>,
    current: Arc<World>,
    /// Previous snapshots, oldest first; at most `config.ring`.
    ring: VecDeque<Arc<World>>,
    /// Newest `config.autosaves_kept`, oldest first.
    autosaves: VecDeque<Stored>,
    /// Never pruned.
    user_saves: Vec<Stored>,
    /// Player orders of each tick that ran (the input log).
    inputs: BTreeMap<Tick, Vec<Order>>,
    /// Record `state_hash` after every tick that is a positive multiple of this (0 = off).
    checkpoint_every: u32,
    checkpoints: Vec<(Tick, Hash)>,
    /// Where autosaves and user saves are written, if anywhere.
    save_dir: Option<PathBuf>,
    io_errors: Vec<String>,
    recorder: Recorder,
    notes: Vec<Note>,
}

impl History {
    pub fn new(world: World, config: HistoryConfig) -> Result<Self, HistoryError> {
        config.validate()?;
        let start = Arc::new(world);
        Ok(Self {
            config,
            current: Arc::clone(&start),
            start,
            ring: VecDeque::new(),
            autosaves: VecDeque::new(),
            user_saves: Vec::new(),
            inputs: BTreeMap::new(),
            checkpoint_every: 0,
            checkpoints: Vec::new(),
            save_dir: None,
            io_errors: Vec::new(),
            recorder: Recorder::default(),
            notes: Vec::new(),
        })
    }

    /// Continues a loaded save. `start` is the scenario-start world it was played from
    /// (`Save::start_world`), where queries older than the resumed session replay from.
    pub fn resume(save: Save, start: World, config: HistoryConfig) -> Result<Self, HistoryError> {
        let id = |w: &World| {
            let h = &w.header;
            (h.seed, h.scenario.clone(), h.content_hash, h.player)
        };
        if start.header.tick != Tick(0) || id(&start) != id(&save.world) {
            return Err(HistoryError::WrongStart);
        }
        Ok(Self {
            current: Arc::new(save.world),
            inputs: save.log.orders_by_tick(),
            checkpoints: save.log.checkpoints,
            recorder: save.recorder,
            notes: save.notes,
            ..Self::new(start, config)?
        })
    }

    /// Records a state-hash checkpoint every `every` ticks into the input log (0 = never).
    pub fn with_checkpoints(mut self, every: u32) -> Self {
        self.checkpoint_every = every;
        self
    }

    /// Also writes every autosave (`autosave_<tick>.orch`, newest `autosaves_kept` kept) and user
    /// save (`user_<tick>.orch`, never pruned) into `dir`, in the ARC-062 format. `explain_at`
    /// then reads those files instead of keeping their worlds in memory; a save that could not be
    /// written stays in memory, and one that can't be read back is skipped for the next source.
    pub fn with_save_dir(mut self, dir: impl Into<PathBuf>) -> Self {
        self.save_dir = Some(dir.into());
        self
    }

    /// Disk write failures so far. A failed write never stops the simulation.
    pub fn io_errors(&self) -> &[String] {
        &self.io_errors
    }

    /// Player orders of every tick run so far, in tick order, with the checkpoints.
    pub fn input_log(&self) -> InputLog {
        InputLog {
            orders: self
                .inputs
                .iter()
                .flat_map(|(tick, orders)| orders.iter().map(|o| (*tick, o.clone())))
                .collect(),
            checkpoints: self.checkpoints.clone(),
        }
    }

    /// The current state as a save.
    pub fn save(&self) -> Save {
        Save {
            header: SaveHeader::new(&self.current),
            world: World::clone(&self.current),
            log: self.input_log(),
            recorder: self.recorder.clone(),
            notes: self.notes.clone(),
        }
    }

    /// Writes the current state to `file` in the save directory, or keeps it in memory if there
    /// is none or the write fails.
    fn store(&mut self, file: String) -> Stored {
        let world = Arc::clone(&self.current);
        let written = self.save_dir.as_ref().map(|dir| {
            let header = SaveHeader::new(&world);
            let log = self.input_log();
            let bytes = save_bytes(&header, &world, &log, &self.recorder, &self.notes);
            std::fs::create_dir_all(dir).and_then(|()| std::fs::write(dir.join(&file), bytes))
        });
        let on_disk = matches!(written, Some(Ok(())));
        if let Some(Err(e)) = written {
            self.io_errors.push(format!("{file}: {e}"));
        }
        Stored {
            tick: world.header.tick,
            file,
            world: (!on_disk).then_some(world),
        }
    }

    /// The world of a stored save; `None` if its file is missing, corrupt, or of
    /// another content, seed, player or tick (it can't tell two runs apart by their orders).
    fn read(&self, stored: &Stored) -> Option<Arc<World>> {
        if let Some(world) = &stored.world {
            return Some(Arc::clone(world));
        }
        let bytes = std::fs::read(self.save_dir.as_ref()?.join(&stored.file)).ok()?;
        let world = Save::from_bytes(&bytes, &self.start.header.content_hash)
            .ok()?
            .world;
        let same_run = world.header.tick == stored.tick
            && world.header.seed == self.start.header.seed
            && world.header.player == self.start.header.player;
        same_run.then(|| Arc::new(world))
    }

    fn remove(&mut self, old: &Stored) {
        let (Some(dir), None) = (&self.save_dir, &old.world) else {
            return;
        };
        if let Err(e) = std::fs::remove_file(dir.join(&old.file)) {
            self.io_errors.push(format!("{}: {e}", old.file));
        }
    }

    pub fn config(&self) -> HistoryConfig {
        self.config
    }

    pub fn current(&self) -> &World {
        &self.current
    }

    /// The latest tick that has run, if any.
    pub fn current_tick(&self) -> Option<Tick> {
        self.current.header.tick.0.checked_sub(1).map(Tick)
    }

    /// Whether the run has ended (ARC-112): the player's polity is no longer alive, or the
    /// scenario's last month has been played.
    pub fn ended(&self) -> Option<EndReason> {
        let w = &self.current;
        let dead = |p: crate::ids::PolityId| !w.polities[p.index()].alive;
        if w.header.player.is_some_and(dead) {
            Some(EndReason::PlayerPolityEnded)
        } else if w.header.date() > w.header.end {
            Some(EndReason::EndDate)
        } else {
            None
        }
    }

    /// Runs one tick; `Err` if the run has ended, and then nothing runs.
    pub fn step(&mut self, orders: &[Order]) -> Result<TickReport, EndReason> {
        match self.ended() {
            Some(reason) => Err(reason),
            None => Ok(self.step_unbounded(orders)),
        }
    }

    /// Runs ticks until a selected or always-on notification visible to the player, the end of
    /// the run, or the cap (ARC-029). `orders` go to the first tick; one report per tick run. The
    /// returned tick is the committed `header.tick`.
    pub fn advance(
        &mut self,
        orders: &[Order],
        set: &InterruptSet,
    ) -> (Tick, Stop, Vec<TickReport>) {
        let mut reports = Vec::new();
        let mut orders = orders;
        let stop = loop {
            match self.step(orders) {
                Ok(report) => reports.push(report),
                Err(reason) => break Stop::EndOfRun(reason),
            }
            orders = &[];
            if let Some(reason) = self.ended() {
                break Stop::EndOfRun(reason);
            }
            let hits = self.interrupts(set);
            if !hits.is_empty() {
                break Stop::Interrupt(hits);
            }
            if reports.len() >= usize::from(set.cap) {
                break Stop::Cap;
            }
        };
        (self.current.header.tick, stop, reports)
    }

    /// The last tick's notifications that stop `advance`; none without a player.
    fn interrupts(&self, set: &InterruptSet) -> Vec<Notification> {
        let w = &self.current;
        let Some(player) = w.header.player else {
            return Vec::new();
        };
        let stops = |n: &&Notification| {
            n.visible_to(player) && (set.kinds.contains(&n.kind) || always_on(w, n))
        };
        w.notifications.iter().filter(stops).cloned().collect()
    }

    /// `step` without the end-of-run check, for the CLI, which chooses its own length (§3.3).
    /// Before tick `n` runs, if `n` is a positive multiple of `autosave_every`, the world is
    /// autosaved (keeping the newest `autosaves_kept`).
    pub fn step_unbounded(&mut self, orders: &[Order]) -> TickReport {
        let n = self.current.header.tick;
        if n.0 > 0 && n.0.is_multiple_of(u32::from(self.config.autosave_every)) {
            let stored = self.store(format!("autosave_{:08}.orch", n.0));
            self.autosaves.push_back(stored);
            while self.autosaves.len() > usize::from(self.config.autosaves_kept) {
                if let Some(old) = self.autosaves.pop_front() {
                    self.remove(&old);
                }
            }
        }
        let mut next = World::clone(&self.current);
        let report = step(&mut next, orders);
        let after = next.header.tick;
        if self.checkpoint_every > 0 && after.0.is_multiple_of(self.checkpoint_every) {
            self.checkpoints.push((after, state_hash(&next)));
        }
        self.ring
            .push_back(std::mem::replace(&mut self.current, Arc::new(next)));
        while self.ring.len() > usize::from(self.config.ring) {
            self.ring.pop_front();
        }
        self.inputs.insert(n, orders.to_vec());
        self.recorder.append(&self.current);
        report
    }

    /// Saves the current world. User saves are never pruned.
    pub fn user_save(&mut self) {
        let stored = self.store(format!("user_{:08}.orch", self.current.header.tick.0));
        self.user_saves.push(stored);
    }

    /// Records these variables from the next tick on, beside those already recorded; earlier
    /// months read `None` (ARC-111). A session setting: it never changes the state.
    pub fn record(&mut self, keys: &[VarKey]) {
        self.recorder.add_keys(keys, self.rows());
    }

    /// The last `months` recorded values of each key, oldest first.
    pub fn series(&self, keys: &[VarKey], months: u16) -> Vec<Vec<Option<f64>>> {
        self.recorder.series(keys, months, self.rows())
    }

    /// Every notification visible to the player, whole run.
    pub fn notification_log(&self) -> &[Notification] {
        self.recorder.log()
    }

    /// Ticks run since scenario start.
    fn rows(&self) -> usize {
        self.current.header.tick.0 as usize
    }

    /// Appends a player note at the current `header.tick`.
    pub fn note(&mut self, text: &str) -> Result<(), NoteError> {
        if text.len() > MAX_NOTE {
            return Err(NoteError::TooLong(text.len()));
        }
        self.notes.push(Note {
            tick: self.current.header.tick,
            text: text.to_owned(),
        });
        Ok(())
    }

    pub fn notes(&self) -> &[Note] {
        &self.notes
    }

    /// `header.tick` of each autosave, oldest first.
    pub fn autosave_ticks(&self) -> Vec<Tick> {
        self.autosaves.iter().map(|s| s.tick).collect()
    }

    /// `header.tick` of each user save, in save order.
    pub fn user_save_ticks(&self) -> Vec<Tick> {
        self.user_saves.iter().map(|s| s.tick).collect()
    }

    /// Where a query for `tick` starts: the nearest snapshot with `header.tick ≤ tick`, searched
    /// ring → autosave → user save → scenario start.
    pub fn source(&self, tick: Tick) -> Result<Source, ExplainError> {
        self.base(tick).map(|(s, _)| s)
    }

    fn base(&self, tick: Tick) -> Result<(Source, Arc<World>), ExplainError> {
        if self.current_tick().is_none_or(|c| tick > c) {
            return Err(ExplainError::FutureTick {
                tick,
                current: self.current_tick(),
            });
        }
        // Newest first; a save file that can't be read is skipped.
        let in_memory = self.ring.iter().chain([&self.current]).rev();
        if let Some(w) = in_memory.into_iter().find(|w| w.header.tick <= tick) {
            return Ok((Source::Ring, Arc::clone(w)));
        }
        let mut autosaves: Vec<&Stored> = self.autosaves.iter().collect();
        let mut user_saves: Vec<&Stored> = self.user_saves.iter().collect();
        for (source, saves) in [
            (Source::Autosave, &mut autosaves),
            (Source::UserSave, &mut user_saves),
        ] {
            saves.retain(|s| s.tick <= tick);
            saves.sort_by_key(|s| std::cmp::Reverse(s.tick));
            if let Some(world) = saves.iter().find_map(|s| self.read(s)) {
                return Ok((source, world));
            }
        }
        if self.start.header.tick <= tick {
            Ok((Source::Start, Arc::clone(&self.start)))
        } else {
            Err(ExplainError::BeforeStart { tick })
        }
    }

    /// The snapshot after `tick`, if it is the current world or in the ring.
    pub(crate) fn in_memory_after(&self, tick: Tick) -> Option<&World> {
        let after = Tick(tick.0.checked_add(1)?);
        self.ring
            .iter()
            .chain(std::iter::once(&self.current))
            .find(|w| w.header.tick == after)
            .map(|w| &**w)
    }

    /// Replays from the `source` snapshot through `tick`, capturing `keys` in `tick`. Returns the
    /// world after `tick` and the captured breakdowns.
    pub(crate) fn replay(
        &self,
        tick: Tick,
        keys: &BTreeSet<VarKey>,
    ) -> Result<(World, Vec<(VarKey, Breakdown)>), ExplainError> {
        let (_, base) = self.base(tick)?;
        let mut world = Arc::unwrap_or_clone(base);
        let orders = |t: Tick| self.inputs.get(&t).map_or(&[][..], Vec::as_slice);
        while world.header.tick < tick {
            let t = world.header.tick;
            step(&mut world, orders(t));
        }
        let captured = step_capture(&mut world, orders(tick), keys);
        Ok((world, captured))
    }
}
