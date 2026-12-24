//! Notification contract (WS-02 §3.3, SYS-012, ARC-027): every subsystem's warnings and reports.
//! Text and interrupt defaults are WS-09's; this file only defines the shape and the kinds.
use crate::delegation::{Delegation, Subsystem};
use crate::explain::{Owner, VarKey};
use crate::ids::{PolityId, Tick};
use crate::state::World;
use serde::{Deserialize, Serialize};
use std::borrow::Cow;

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub enum Severity {
    Info,
    Warning,
    Critical,
}

/// Who may see a notification (P-2).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Audience {
    Public,
    Polity(PolityId),
}

#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Notification {
    /// Registered in `KINDS`.
    pub kind: Cow<'static, str>,
    /// Belongs to this notification, not to the kind.
    pub severity: Severity,
    pub subject: Owner,
    pub audience: Audience,
    pub tick: Tick,
    /// The emitting subsystem's RNG tag.
    pub source: Cow<'static, str>,
    /// The breakdown to open; `None` only for a discrete fact that has an `Event`.
    pub link: Option<VarKey>,
}

impl Notification {
    pub fn visible_to(&self, polity: PolityId) -> bool {
        match self.audience {
            Audience::Public => true,
            Audience::Polity(p) => p == polity,
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct KindDef {
    pub kind: &'static str,
    /// RNG tag in `rng::TAGS`; also the kind's prefix.
    pub owner: &'static str,
    /// `Some(s)`: the player's silence settles a decision of subsystem `s`, so the kind is always
    /// on unless `s` is `Auto`.
    pub deadline: Option<Subsystem>,
}

const fn plain(kind: &'static str, owner: &'static str) -> KindDef {
    KindDef {
        kind,
        owner,
        deadline: None,
    }
}

/// The only place a kind is defined. Each owner adds its kinds with its own increment; a Full kind
/// waits for its annex (§3.3).
pub const KINDS: &[KindDef] = &[
    // WS-05 (P-02-T2)
    plain("rnd.requirement_drafted", "rnd"),
    plain("rnd.proposals_received", "rnd"),
    plain("rnd.no_bid", "rnd"),
    plain("rnd.requirement_at_risk", "rnd"),
    plain("rnd.requirement_missed", "rnd"),
    // WS-08c (P-02-K2)
    plain("wld.supply_disruption", "wld"),
    plain("wld.strategic_shortfall", "wld"),
];

/// Test-only kinds, kept out of `KINDS` as `STUB_TAGS` is out of `TAGS`.
#[cfg(any(test, feature = "stubs"))]
pub const STUB_KINDS: &[KindDef] = &[
    plain("stub.stage", "stub"),
    plain("stub.warning", "stub"),
    KindDef {
        kind: "stub.deadline",
        owner: "stub",
        deadline: Some(Subsystem::Dip),
    },
];

/// The definition of `kind`, if it is registered.
pub fn kind_def(kind: &str) -> Option<&'static KindDef> {
    let kinds = KINDS.iter();
    #[cfg(any(test, feature = "stubs"))]
    let kinds = kinds.chain(STUB_KINDS);
    kinds.into_iter().find(|d| d.kind == kind)
}

/// Whether `n` stops `History::advance` whatever the interrupt set holds (§3.3): a `Critical`
/// raise of an ordinary kind, or a deadline kind whose subsystem the player hasn't set to `Auto`.
/// `world` is the state after the tick, so the mode is the one the next D2 will use.
pub fn always_on(world: &World, n: &Notification) -> bool {
    match kind_def(&n.kind).and_then(|d| d.deadline) {
        Some(s) => world.header.delegation[s.index()] != Delegation::Auto,
        None => n.severity == Severity::Critical,
    }
}

/// Debug and test builds: panics on an unregistered kind (ARC-027). I2 checks the whole sink, so
/// no emitter can bypass it.
#[cfg(any(
    debug_assertions,
    all(any(test, feature = "stubs"), not(feature = "bench"))
))]
pub(crate) fn assert_registered(notifications: &[Notification]) {
    for n in notifications {
        assert!(
            kind_def(&n.kind).is_some(),
            "notification kind {:?} (source {:?}) is not registered in notify::KINDS",
            n.kind,
            n.source
        );
    }
}
