//! RNG (WS-02 §3.4, ADR-0006): one fresh `ChaCha8Rng` per (world seed, tag, entity, tick,
//! purpose), keyed by blake3 `derive_key`. World truth uses tick-free streams keyed by content
//! string ID. This is the only file in sim-core that seeds an RNG (ARC-030).
use crate::ids::Tick;
use rand_chacha::ChaCha8Rng;
use rand_chacha::rand_core::SeedableRng;

const CONTEXT: &str = "orchestra rng v1";

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub struct StreamKey<'a> {
    pub tag: &'a str,
    pub entity: u64,
    pub purpose: u32,
}

/// Issues this tick's streams. Panics if a key is requested twice in one tick (debug and test
/// builds; ARC-033), since that would silently correlate draws.
#[derive(Clone, Debug)]
pub struct RngFactory {
    seed: u64,
    tick: Tick,
    #[cfg(any(debug_assertions, test, feature = "stubs"))]
    issued: std::collections::BTreeSet<(String, u64, u32)>,
}

impl RngFactory {
    pub fn new(seed: u64, tick: Tick) -> Self {
        Self {
            seed,
            tick,
            #[cfg(any(debug_assertions, test, feature = "stubs"))]
            issued: Default::default(),
        }
    }

    /// One fresh ChaCha8Rng per (world seed, tag, entity, tick, purpose).
    pub fn stream(&mut self, key: StreamKey) -> ChaCha8Rng {
        #[cfg(any(debug_assertions, test, feature = "stubs"))]
        assert!(
            self.issued
                .insert((key.tag.to_string(), key.entity, key.purpose)),
            "RNG stream {key:?} requested twice in tick {}",
            self.tick.0
        );
        derive(self.seed, key.tag, key.entity, Some(self.tick), key.purpose)
    }
}

/// Tick-free stream for world truth, keyed by content string ID (ARC-034).
pub fn worldgen_stream(seed: u64, content_id: &str, purpose: u32) -> ChaCha8Rng {
    derive(seed, content_id, 0, None, purpose)
}

/// Key material = seed u64 LE ‖ tag.len() u32 LE ‖ tag ‖ entity u64 LE ‖ tick u32 LE ‖ purpose
/// u32 LE. Worldgen streams omit the tick (§3.4: "tick-free").
fn derive(seed: u64, tag: &str, entity: u64, tick: Option<Tick>, purpose: u32) -> ChaCha8Rng {
    let mut m = Vec::with_capacity(32 + tag.len());
    m.extend(seed.to_le_bytes());
    m.extend((tag.len() as u32).to_le_bytes());
    m.extend(tag.as_bytes());
    m.extend(entity.to_le_bytes());
    if let Some(t) = tick {
        m.extend(t.0.to_le_bytes());
    }
    m.extend(purpose.to_le_bytes());
    ChaCha8Rng::from_seed(blake3::derive_key(CONTEXT, &m))
}
