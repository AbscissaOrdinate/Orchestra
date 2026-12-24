//! Save, load, replay and the state hash (WS-02 §3.7, ADR-0009).
//! `save = postcard(SaveHeader, World, InputLog, Recorder, notes)`;
//! `state_hash = blake3(postcard(World))`.
use crate::ids::Tick;
use crate::pipeline::step;
use crate::record::{Note, Recorder};
use crate::state::{Order, World};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::fmt;

/// Bump whenever any serialized type changes (ARC-062); the fixture test enforces it.
pub const SAVE_FORMAT_VERSION: u32 = 3;
pub const SAVE_MAGIC: [u8; 4] = *b"ORCH";

pub type Hash = [u8; 32];

/// How the bytes after the header are stored. `Lz4` is reserved for ARC-064 (Full); until then
/// every save is `None` and loading an `Lz4` save is `SaveError::Codec`.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Codec {
    None,
    Lz4,
}

#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct SaveHeader {
    pub magic: [u8; 4],
    pub format: u32,
    pub sim_core: String,
    pub content_hash: Hash,
    pub seed: u64,
    /// The state is the world before this tick runs (§3.5 snapshot convention).
    pub tick: Tick,
    /// `std::env::consts::{OS, ARCH}` of the machine that wrote the save.
    pub platform: String,
    pub codec: Codec,
}

impl SaveHeader {
    /// The header of a save of `world` made on this machine.
    pub fn new(world: &World) -> Self {
        Self {
            magic: SAVE_MAGIC,
            format: SAVE_FORMAT_VERSION,
            sim_core: crate::version().to_string(),
            content_hash: world.header.content_hash,
            seed: world.header.seed,
            tick: world.header.tick,
            platform: current_platform(),
            codec: Codec::None,
        }
    }
}

/// Player orders since scenario start (AI orders are recomputed on replay), each with the tick it
/// was submitted in, plus optional state hashes. That tick is not always `Order.tick`: D1 rejects
/// an order stamped for another tick, and replay must reject it in the same tick (#521). A
/// checkpoint `(n, h)` is `state_hash` of the world with `header.tick = n`.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct InputLog {
    pub orders: Vec<(Tick, Order)>,
    pub checkpoints: Vec<(Tick, Hash)>,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Save {
    pub header: SaveHeader,
    pub world: World,
    pub log: InputLog,
    /// Not hashed; `rebuild_recorder` reproduces it.
    pub recorder: Recorder,
    /// The note stream (§3.7 `NoteLog`); not hashed, not rebuilt by replay.
    pub notes: Vec<Note>,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum SaveError {
    BadMagic([u8; 4]),
    FormatVersion {
        found: u32,
        expected: u32,
    },
    ContentHash {
        found: Hash,
        expected: Hash,
    },
    /// The save is compressed with a codec this build can't read.
    Codec(Codec),
    Decode(String),
}

impl fmt::Display for SaveError {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Self::BadMagic(m) => write!(f, "not an Orchestra save (magic {m:?})"),
            Self::FormatVersion { found, expected } => {
                write!(f, "save format {found}, this build reads format {expected}")
            }
            Self::ContentHash { found, expected } => write!(
                f,
                "save was made with different content (hash {}, loaded content {})",
                hash_hex(found),
                hash_hex(expected)
            ),
            Self::Codec(c) => write!(f, "this build can't read saves compressed with {c:?}"),
            Self::Decode(e) => write!(f, "corrupt save: {e}"),
        }
    }
}

impl std::error::Error for SaveError {}

pub fn current_platform() -> String {
    format!("{}-{}", std::env::consts::OS, std::env::consts::ARCH)
}

/// `blake3(postcard(world))` (ADR-0009).
pub fn state_hash(world: &World) -> Hash {
    *blake3::hash(&postcard::to_stdvec(world).expect("World serializes")).as_bytes()
}

/// Postcard bytes of `world` (one snapshot, WS-02 §5), and of its beliefs alone.
pub fn snapshot_size(world: &World) -> (usize, usize) {
    let all = postcard::to_stdvec(world).expect("World serializes");
    let beliefs = postcard::to_stdvec(world.beliefs()).expect("beliefs serialize");
    (all.len(), beliefs.len())
}

pub fn hash_hex(h: &Hash) -> String {
    blake3::Hash::from_bytes(*h).to_hex().to_string()
}

/// Encodes a save without owning its parts, so callers need not clone a `World`.
pub fn save_bytes(
    header: &SaveHeader,
    world: &World,
    log: &InputLog,
    recorder: &Recorder,
    notes: &[Note],
) -> Vec<u8> {
    postcard::to_stdvec(&(header, world, log, recorder, notes)).expect("save serializes")
}

impl Save {
    /// The scenario-start world this save was played from, regenerated from its seed and
    /// player choice (`replay` starts here).
    pub fn start_world(
        &self,
        content: &crate::content::Content,
    ) -> Result<World, crate::content::ContentError> {
        crate::worldgen::worldgen_for(content, self.world.header.seed, self.world.header.player)
    }

    pub fn to_bytes(&self) -> Vec<u8> {
        save_bytes(
            &self.header,
            &self.world,
            &self.log,
            &self.recorder,
            &self.notes,
        )
    }

    /// Rejects a wrong magic, format version or content hash with its own error, checked on the
    /// leading bytes before the header or world is decoded. A save from another platform loads (OQ-A1).
    pub fn from_bytes(bytes: &[u8], content_hash: &Hash) -> Result<Self, SaveError> {
        let decode = |e: postcard::Error| SaveError::Decode(e.to_string());
        // Magic on the raw bytes, then the (magic, format) prefix, then the full header, so a
        // non-save file is `BadMagic` and a future header layout is `FormatVersion`, not `Decode`.
        let Some(&magic) = bytes.first_chunk::<4>() else {
            return Err(SaveError::Decode("file too short".into()));
        };
        if magic != SAVE_MAGIC {
            return Err(SaveError::BadMagic(magic));
        }
        let ((_, format), _): (([u8; 4], u32), _) =
            postcard::take_from_bytes(bytes).map_err(decode)?;
        if format != SAVE_FORMAT_VERSION {
            return Err(SaveError::FormatVersion {
                found: format,
                expected: SAVE_FORMAT_VERSION,
            });
        }
        let (header, rest): (SaveHeader, _) = postcard::take_from_bytes(bytes).map_err(decode)?;
        if header.content_hash != *content_hash {
            return Err(SaveError::ContentHash {
                found: header.content_hash,
                expected: *content_hash,
            });
        }
        if header.codec != Codec::None {
            return Err(SaveError::Codec(header.codec));
        }
        let (mut world, rest): (World, _) = postcard::take_from_bytes(rest).map_err(decode)?;
        let (log, rest): (InputLog, _) = postcard::take_from_bytes(rest).map_err(decode)?;
        let (recorder, rest): (Recorder, _) = postcard::take_from_bytes(rest).map_err(decode)?;
        let (notes, rest): (Vec<Note>, _) = postcard::take_from_bytes(rest).map_err(decode)?;
        if !rest.is_empty() {
            return Err(SaveError::Decode("trailing bytes".into()));
        }
        if !recorder.has_rows(world.header.tick.0 as usize) {
            return Err(SaveError::Decode(
                "recorder rows don't match the tick".into(),
            ));
        }
        world.map.rebuild();
        world.sol.graph.rebuild();
        Ok(Self {
            header,
            world,
            log,
            recorder,
            notes,
        })
    }
}

impl InputLog {
    pub fn to_bytes(&self) -> Vec<u8> {
        postcard::to_stdvec(self).expect("InputLog serializes")
    }

    pub fn from_bytes(bytes: &[u8]) -> Result<Self, SaveError> {
        postcard::from_bytes(bytes).map_err(|e| SaveError::Decode(e.to_string()))
    }

    /// Orders grouped by the tick they were submitted in; within a tick, log order is kept.
    pub fn orders_by_tick(&self) -> BTreeMap<Tick, Vec<Order>> {
        let mut by_tick: BTreeMap<Tick, Vec<Order>> = BTreeMap::new();
        for (tick, order) in &self.orders {
            by_tick.entry(*tick).or_default().push(order.clone());
        }
        by_tick
    }
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Replay {
    Match,
    /// The first checkpoint tick whose replayed hash differs. `platform_differs` means the save
    /// was made on another platform, so this is expected float drift, not corruption (§3.7).
    Diverged {
        tick: Tick,
        platform_differs: bool,
    },
}

/// Replays `save.log` on `start` (the scenario-start world, regenerated from the save's seed and
/// scenario) up to `save.header.tick`, comparing the state hash at every checkpoint and at the
/// end against `save.world`. Returns the first mismatch.
pub fn replay(start: World, save: &Save) -> Replay {
    let mut expected: BTreeMap<Tick, Hash> = save.log.checkpoints.iter().copied().collect();
    expected
        .entry(save.header.tick)
        .or_insert_with(|| state_hash(&save.world));
    let diverged = rerun(start, save).find(|world| {
        let checkpoint = expected.get(&world.header.tick);
        checkpoint.is_some_and(|h| state_hash(world) != *h)
    });
    diverged.map_or(Replay::Match, |world| Replay::Diverged {
        tick: world.header.tick,
        platform_differs: save.header.platform != current_platform(),
    })
}

/// The `Recorder` of `save`, rebuilt from `start` and the input log (ARC-111).
pub fn rebuild_recorder(start: World, save: &Save) -> Recorder {
    let mut recorder = Recorder::default();
    recorder.add_keys(save.recorder.keys(), start.header.tick.0 as usize);
    for world in rerun(start, save) {
        recorder.append(&world);
    }
    recorder.blank_unrecorded(&save.recorder);
    recorder
}

/// The world after each tick of `save`'s run, from `start` up to `save.header.tick`.
fn rerun(start: World, save: &Save) -> impl Iterator<Item = World> {
    let orders = save.log.orders_by_tick();
    let end = save.header.tick;
    let mut world = start;
    std::iter::from_fn(move || {
        let t = world.header.tick;
        (t < end).then(|| {
            step(&mut world, orders.get(&t).map_or(&[][..], Vec::as_slice));
            world.clone()
        })
    })
}
