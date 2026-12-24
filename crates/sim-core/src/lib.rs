//! Orchestra simulation core: headless, deterministic (WS-02).
#![forbid(unsafe_code)]

#[cfg(arc_004_probe)]
mod arc_004_probe;

pub mod belief;
pub mod content;
pub mod delegation;
pub mod explain;
#[cfg(any(
    debug_assertions,
    all(any(test, feature = "stubs"), not(feature = "bench"))
))]
mod finite;
pub mod graph;
pub mod history;
pub mod ids;
pub mod notify;
pub mod pipeline;
pub mod record;
pub mod rng;
pub mod save;
pub mod state;
#[cfg(any(test, feature = "stubs"))]
pub mod stubs;
pub mod subsystems;
#[cfg(feature = "bench")]
pub mod synthetic;
pub mod worldgen;

pub use belief::{Belief, BeliefBlock, BeliefError, Component, Observation, Scale, SubjectRange};
pub use content::{Content, ContentError};
pub use delegation::{Delegation, SUBSYSTEMS, Subsystem, SubsystemSet};
pub use explain::{
    Breakdown, BreakdownError, Explain, ExplainError, Lazy, Owner, Term, Tracked, VarKey, explain,
    explain_at, explain_change, explain_many, list_vars,
};
pub use graph::Graph;
pub use history::{
    ADVANCE_CAPS, EndReason, HISTORY_STEPS, History, HistoryConfig, HistoryError, InterruptSet,
    Source, Stop,
};
pub use ids::*;
pub use notify::{Audience, KINDS, KindDef, Notification, Severity};
#[cfg(any(test, feature = "stubs"))]
pub use pipeline::step_through;
pub use pipeline::{
    OwnAggregates, PolityView, PublicAggregates, Rejection, STAGES, Stage, TickCtx, TickReport,
    advise, step, step_capture, step_observed, validate_orders,
};
pub use record::{MAX_NOTE, Note, NoteError, Recorder};
pub use rng::{RngFactory, StreamKey, TAGS, WorldgenKey, WorldgenRng};
pub use save::{
    Codec, Hash, InputLog, Replay, SAVE_FORMAT_VERSION, SAVE_MAGIC, Save, SaveError, SaveHeader,
    current_platform, hash_hex, rebuild_recorder, replay, save_bytes, snapshot_size, state_hash,
};
pub use state::*;
pub use subsystems::dip::DipView;
pub use subsystems::econ::EconView;
pub use subsystems::gov::{BlockReason, Gate, GatePreview};
pub use worldgen::{worldgen, worldgen_for};

/// sim-core version, shown by the Tauri stub (ARC-100).
pub fn version() -> &'static str {
    env!("CARGO_PKG_VERSION")
}

/// Hash of a new world for the Tauri stub (ARC-100, POAM #37): the tick-0 `state_hash` of
/// `scenario` under `content_root`, generated with no player. It equals what
/// `orchestra run --content <root> --scenario <scenario> --seed <seed> --ticks 0` prints.
pub fn new_world_hash(
    content_root: &std::path::Path,
    scenario: &str,
    seed: u64,
) -> Result<String, ContentError> {
    let world = worldgen(&Content::load(content_root, scenario)?, seed)?;
    Ok(hash_hex(&state_hash(&world)))
}
