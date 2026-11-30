//! Save, load, replay and the state hash (WS-02 §3.7, ADR-0009).
//! `save = postcard(SaveHeader, World, InputLog)`; `state_hash = blake3(postcard(World))`.
use crate::ids::Tick;
use crate::pipeline::step;
use crate::state::{Order, World};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::fmt;

/// Bump whenever any serialized type changes (ARC-062); the fixture test enforces it.
pub const SAVE_FORMAT_VERSION: u32 = 2;
pub const SAVE_MAGIC: [u8; 4] = *b"ORCH";

pub type Hash = [u8; 32];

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
        }
    }
}

/// Player orders since scenario start (AI orders are recomputed on replay), plus optional state
/// hashes. A checkpoint `(n, h)` is `state_hash` of the world with `header.tick = n`.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct InputLog {
    pub orders: Vec<Order>,
    pub checkpoints: Vec<(Tick, Hash)>,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Save {
    pub header: SaveHeader,
    pub world: World,
    pub log: InputLog,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum SaveError {
    BadMagic([u8; 4]),
    FormatVersion { found: u32, expected: u32 },
    ContentHash { found: Hash, expected: Hash },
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

pub fn hash_hex(h: &Hash) -> String {
    blake3::Hash::from_bytes(*h).to_hex().to_string()
}

/// Encodes a save without owning its parts, so callers need not clone a `World`.
pub fn save_bytes(header: &SaveHeader, world: &World, log: &InputLog) -> Vec<u8> {
    postcard::to_stdvec(&(header, world, log)).expect("save serializes")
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
        save_bytes(&self.header, &self.world, &self.log)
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
        let (mut world, rest): (World, _) = postcard::take_from_bytes(rest).map_err(decode)?;
        let (log, rest): (InputLog, _) = postcard::take_from_bytes(rest).map_err(decode)?;
        if !rest.is_empty() {
            return Err(SaveError::Decode("trailing bytes".into()));
        }
        world.map.rebuild();
        world.sol.graph.rebuild();
        Ok(Self { header, world, log })
    }
}

impl InputLog {
    pub fn to_bytes(&self) -> Vec<u8> {
        postcard::to_stdvec(self).expect("InputLog serializes")
    }

    pub fn from_bytes(bytes: &[u8]) -> Result<Self, SaveError> {
        postcard::from_bytes(bytes).map_err(|e| SaveError::Decode(e.to_string()))
    }

    /// Orders grouped by the tick they are for.
    // Without the stubs `OrderKind` has no variants, so `Order` is uninhabited (see `pipeline::validate`).
    #[cfg_attr(not(any(test, feature = "stubs")), allow(unreachable_code))]
    pub fn orders_by_tick(&self) -> BTreeMap<Tick, Vec<Order>> {
        let mut by_tick: BTreeMap<Tick, Vec<Order>> = BTreeMap::new();
        for o in &self.orders {
            by_tick.entry(o.tick).or_default().push(o.clone());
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
pub fn replay(mut start: World, save: &Save) -> Replay {
    let orders = save.log.orders_by_tick();
    let mut expected: BTreeMap<Tick, Hash> = save.log.checkpoints.iter().copied().collect();
    expected
        .entry(save.header.tick)
        .or_insert_with(|| state_hash(&save.world));
    while start.header.tick < save.header.tick {
        let t = start.header.tick;
        step(&mut start, orders.get(&t).map_or(&[][..], Vec::as_slice));
        if let Some(h) = expected.get(&start.header.tick)
            && state_hash(&start) != *h
        {
            return Replay::Diverged {
                tick: start.header.tick,
                platform_differs: save.header.platform != current_platform(),
            };
        }
    }
    Replay::Match
}
