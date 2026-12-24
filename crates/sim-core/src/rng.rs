//! RNG (WS-02 §3.4, ADR-0006): one fresh `ChaCha8Rng` per (world seed, tag, entity, tick,
//! purpose), keyed by blake3 `derive_key`. World truth uses tick-free `WorldgenRng` streams keyed
//! by (tag, content string ID, purpose). This is the only file in sim-core that seeds an RNG
//! (ARC-030). Every tag is registered in `TAGS` (ARC-035).
use crate::ids::Tick;
use rand_chacha::ChaCha8Rng;
use rand_chacha::rand_core::SeedableRng;

const CONTEXT: &str = "orchestra rng v1";
const WORLDGEN_CONTEXT: &str = "orchestra worldgen v1";

/// Every RNG tag and its owning spec. A new subsystem adds its tag here by PR (§3.4).
pub const TAGS: &[(&str, &str)] = &[
    ("eco", "WS-03"),
    ("gov", "WS-04"),
    ("rnd", "WS-05"),
    ("dip", "WS-06"),
    ("cbt", "WS-07"),
    ("wld", "WS-08c"),
    ("spc", "WS-08b"),
    ("frc", "WS-11"),
];

/// Test-only stub subsystem tags (registered under the `stubs` feature, §3.4).
#[cfg(all(
    any(test, feature = "stubs"),
    any(debug_assertions, not(feature = "bench"))
))]
const STUB_TAGS: &[&str] = &[
    "stub.trace",
    "stub.burn",
    "stub.unit",
    "stub.agg",
    "stub.load",
];

/// Debug and test builds: panics on a tag that is not in `TAGS` (ARC-035).
#[cfg(any(
    debug_assertions,
    all(any(test, feature = "stubs"), not(feature = "bench"))
))]
fn assert_registered(tag: &str) {
    #[cfg(any(test, feature = "stubs"))]
    let stub = STUB_TAGS.contains(&tag);
    #[cfg(not(any(test, feature = "stubs")))]
    let stub = false;
    assert!(
        stub || TAGS.iter().any(|(t, _)| *t == tag),
        "RNG tag {tag:?} is not registered in rng::TAGS"
    );
}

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
    #[cfg(any(
        debug_assertions,
        all(any(test, feature = "stubs"), not(feature = "bench"))
    ))]
    issued: std::collections::BTreeSet<(String, u64, u32)>,
}

impl RngFactory {
    pub fn new(seed: u64, tick: Tick) -> Self {
        Self {
            seed,
            tick,
            #[cfg(any(
                debug_assertions,
                all(any(test, feature = "stubs"), not(feature = "bench"))
            ))]
            issued: Default::default(),
        }
    }

    /// One fresh ChaCha8Rng per (world seed, tag, entity, tick, purpose).
    pub fn stream(&mut self, key: StreamKey) -> ChaCha8Rng {
        #[cfg(any(
            debug_assertions,
            all(any(test, feature = "stubs"), not(feature = "bench"))
        ))]
        {
            assert_registered(key.tag);
            assert!(
                self.issued
                    .insert((key.tag.to_string(), key.entity, key.purpose)),
                "RNG stream {key:?} requested twice in tick {}",
                self.tick.0
            );
        }
        let mut m = Vec::with_capacity(32 + key.tag.len());
        m.extend(self.seed.to_le_bytes());
        m.extend(prefixed(key.tag));
        m.extend(key.entity.to_le_bytes());
        m.extend(self.tick.0.to_le_bytes());
        m.extend(key.purpose.to_le_bytes());
        ChaCha8Rng::from_seed(blake3::derive_key(CONTEXT, &m))
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub struct WorldgenKey<'a> {
    pub tag: &'a str,
    pub id: &'a str,
    pub purpose: u32,
}

/// World-truth streams for one world generation (§3.4). Tick-free, keyed by subsystem tag and
/// content string ID, so two subsystems that key truth by the same ID (WS-03 and WS-04 by polity
/// ID) never share a stream. Panics on a repeated key in debug and test builds (ARC-035): a value
/// meant to be shared is drawn once and copied.
#[derive(Clone, Debug)]
pub struct WorldgenRng {
    seed: u64,
    #[cfg(any(
        debug_assertions,
        all(any(test, feature = "stubs"), not(feature = "bench"))
    ))]
    issued: std::collections::BTreeSet<(String, String, u32)>,
}

impl WorldgenRng {
    pub fn new(seed: u64) -> Self {
        Self {
            seed,
            #[cfg(any(
                debug_assertions,
                all(any(test, feature = "stubs"), not(feature = "bench"))
            ))]
            issued: Default::default(),
        }
    }

    pub fn stream(&mut self, key: WorldgenKey) -> ChaCha8Rng {
        #[cfg(any(
            debug_assertions,
            all(any(test, feature = "stubs"), not(feature = "bench"))
        ))]
        {
            assert_registered(key.tag);
            assert!(
                self.issued
                    .insert((key.tag.to_string(), key.id.to_string(), key.purpose)),
                "worldgen stream {key:?} requested twice"
            );
        }
        let mut m = Vec::with_capacity(32 + key.tag.len() + key.id.len());
        m.extend(self.seed.to_le_bytes());
        m.extend(prefixed(key.tag));
        m.extend(prefixed(key.id));
        m.extend(key.purpose.to_le_bytes());
        ChaCha8Rng::from_seed(blake3::derive_key(WORLDGEN_CONTEXT, &m))
    }
}

/// `len u32 LE ‖ bytes`: length-prefixing keeps (tag, id) splits unambiguous.
fn prefixed(s: &str) -> impl Iterator<Item = u8> {
    (s.len() as u32)
        .to_le_bytes()
        .into_iter()
        .chain(s.bytes().collect::<Vec<_>>())
}
