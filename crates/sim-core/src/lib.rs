//! Orchestra simulation core: headless, deterministic (WS-02).
#![forbid(unsafe_code)]

#[cfg(arc_004_probe)]
mod arc_004_probe;

pub mod belief;
pub mod content;
pub mod explain;
#[cfg(any(debug_assertions, test, feature = "stubs"))]
mod finite;
pub mod graph;
pub mod history;
pub mod ids;
pub mod pipeline;
pub mod rng;
pub mod save;
pub mod state;
#[cfg(any(test, feature = "stubs"))]
pub mod stubs;
pub mod subsystems;
pub mod worldgen;

pub use belief::{Belief, BeliefBlock, BeliefError, Component, Observation, Scale, SubjectRange};
pub use content::{Content, ContentError};
pub use explain::{
    Breakdown, BreakdownError, Explain, ExplainError, Lazy, Owner, Term, Tracked, VarKey, explain,
    explain_at, explain_change, explain_many, list_vars,
};
pub use graph::Graph;
pub use history::{HISTORY_STEPS, History, HistoryConfig, HistoryError, Source};
pub use ids::*;
#[cfg(any(test, feature = "stubs"))]
pub use pipeline::step_through;
pub use pipeline::{PolityView, STAGES, Stage, TickCtx, TickReport, step, step_capture};
pub use rng::{RngFactory, StreamKey, TAGS, WorldgenKey, WorldgenRng};
pub use save::{
    Hash, InputLog, Replay, SAVE_FORMAT_VERSION, SAVE_MAGIC, Save, SaveError, SaveHeader,
    current_platform, hash_hex, replay, save_bytes, state_hash,
};
pub use state::*;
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
