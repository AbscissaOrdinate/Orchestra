//! Run history for explain queries (WS-02 §3.5, ADR-0007): the current world, a ring of recent
//! snapshots, rolling autosaves, user saves, the scenario-start world and the input log.
//! Autosaves and user saves are in-memory snapshots; with a save directory (M4e) each is also
//! written to disk in the ARC-062 save format.
//! History settings are run settings, not world state: nothing here feeds back into `step`.
use crate::explain::{Breakdown, ExplainError, VarKey};
use crate::ids::Tick;
use crate::pipeline::{TickReport, step, step_capture};
use crate::save::{Hash, InputLog, SaveHeader, save_bytes, state_hash};
use crate::state::{Order, World};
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
    autosaves: VecDeque<Arc<World>>,
    /// Never pruned.
    user_saves: Vec<Arc<World>>,
    /// Player orders of each tick that ran (the input log).
    inputs: BTreeMap<Tick, Vec<Order>>,
    /// Record `state_hash` after every tick that is a positive multiple of this (0 = off).
    checkpoint_every: u32,
    checkpoints: Vec<(Tick, Hash)>,
    /// Where autosaves and user saves are written, if anywhere.
    save_dir: Option<PathBuf>,
    io_errors: Vec<String>,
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
        })
    }

    /// Records a state-hash checkpoint every `every` ticks into the input log (0 = never).
    pub fn with_checkpoints(mut self, every: u32) -> Self {
        self.checkpoint_every = every;
        self
    }

    /// Also writes every autosave (`autosave_<tick>.orch`, newest `autosaves_kept` kept) and user
    /// save (`user_<tick>.orch`, never pruned) into `dir`, in the ARC-062 format.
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
            orders: self.inputs.values().flatten().cloned().collect(),
            checkpoints: self.checkpoints.clone(),
        }
    }

    fn write_save(&mut self, name: &str, world: &World) {
        let Some(dir) = &self.save_dir else { return };
        let bytes = save_bytes(&SaveHeader::new(world), world, &self.input_log());
        let result =
            std::fs::create_dir_all(dir).and_then(|()| std::fs::write(dir.join(name), bytes));
        if let Err(e) = result {
            self.io_errors.push(format!("{name}: {e}"));
        }
    }

    fn remove_save(&mut self, name: &str) {
        let Some(dir) = &self.save_dir else { return };
        if let Err(e) = std::fs::remove_file(dir.join(name)) {
            self.io_errors.push(format!("{name}: {e}"));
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

    /// Runs one tick. Before tick `n` runs, if `n` is a positive multiple of `autosave_every`,
    /// the world is autosaved (keeping the newest `autosaves_kept`).
    pub fn step(&mut self, orders: &[Order]) -> TickReport {
        let n = self.current.header.tick;
        if n.0 > 0 && n.0.is_multiple_of(u32::from(self.config.autosave_every)) {
            let current = Arc::clone(&self.current);
            self.write_save(&format!("autosave_{:08}.orch", n.0), &current);
            self.autosaves.push_back(current);
            while self.autosaves.len() > usize::from(self.config.autosaves_kept) {
                if let Some(old) = self.autosaves.pop_front() {
                    self.remove_save(&format!("autosave_{:08}.orch", old.header.tick.0));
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
        report
    }

    /// Saves the current world. User saves are never pruned.
    pub fn user_save(&mut self) {
        let current = Arc::clone(&self.current);
        self.write_save(&format!("user_{:08}.orch", current.header.tick.0), &current);
        self.user_saves.push(current);
    }

    /// `header.tick` of each autosave, oldest first.
    pub fn autosave_ticks(&self) -> Vec<Tick> {
        self.autosaves.iter().map(|w| w.header.tick).collect()
    }

    /// `header.tick` of each user save, in save order.
    pub fn user_save_ticks(&self) -> Vec<Tick> {
        self.user_saves.iter().map(|w| w.header.tick).collect()
    }

    /// Where a query for `tick` starts: the nearest snapshot with `header.tick ≤ tick`, searched
    /// ring → autosave → user save → scenario start.
    pub fn source(&self, tick: Tick) -> Result<Source, ExplainError> {
        self.base(tick).map(|(s, _)| s)
    }

    fn base(&self, tick: Tick) -> Result<(Source, &World), ExplainError> {
        if self.current_tick().is_none_or(|c| tick > c) {
            return Err(ExplainError::FutureTick {
                tick,
                current: self.current_tick(),
            });
        }
        let in_memory: Vec<&Arc<World>> = self.ring.iter().chain([&self.current]).collect();
        let sources: [(Source, Vec<&Arc<World>>); 4] = [
            (Source::Ring, in_memory),
            (Source::Autosave, self.autosaves.iter().collect()),
            (Source::UserSave, self.user_saves.iter().collect()),
            (Source::Start, vec![&self.start]),
        ];
        sources
            .into_iter()
            .find_map(|(source, snaps)| {
                snaps
                    .into_iter()
                    .filter(|w| w.header.tick <= tick)
                    .max_by_key(|w| w.header.tick)
                    .map(|w| (source, &**w))
            })
            .ok_or(ExplainError::BeforeStart { tick })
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
        let mut world = base.clone();
        let orders = |t: Tick| self.inputs.get(&t).map_or(&[][..], Vec::as_slice);
        while world.header.tick < tick {
            let t = world.header.tick;
            step(&mut world, orders(t));
        }
        let captured = step_capture(&mut world, orders(tick), keys);
        Ok((world, captured))
    }
}
