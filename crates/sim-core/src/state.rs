//! World state model (WS-02 §3.2, ADR-0004): plain structs of `Vec`s indexed by typed IDs.
use crate::belief::{BeliefBlock, BeliefsWriter, Observation, SubjectRange};
use crate::delegation::{Delegation, SUBSYSTEMS, Subsystem};
use crate::explain::Tracked;
use crate::graph::Graph;
use crate::ids::{BodyId, EngagementId, NodeId, PolityId, RegionId, TagIdx, Tick, UnitId, WarId};
use crate::notify::Notification;
use crate::pipeline::TickCtx;
use crate::subsystems::{EconBlock, ForceBlock, GovBlock, ResourceState, RndBlock, SpaceState};
use serde::{Deserialize, Serialize};
use std::borrow::Cow;

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct WorldHeader {
    pub seed: u64,
    pub scenario: String,
    /// blake3 of the canonical parsed content (ARC-053).
    pub content_hash: [u8; 32],
    pub tick: Tick,
    /// Scenario start, copied from content at worldgen (ARC-054).
    pub start: YearMonth,
    /// Last month played, copied from `Scenario.end` (ARC-112).
    pub end: YearMonth,
    /// The player's polity (WLD-005); `None` for a headless run. Part of the state hash, so
    /// replay from seed and scenario starts from the same tiers.
    pub player: Option<PolityId>,
    /// The player's mode per subsystem, indexed by `Subsystem` (ARC-028).
    pub delegation: [Delegation; SUBSYSTEMS],
    /// The five subject ranges in the fixed §3.2 order (ARC-016).
    pub subject_ranges: Vec<SubjectRange>,
}

/// A calendar month; `month` is 1..=12.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub struct YearMonth {
    pub year: i32,
    pub month: u8,
}

impl YearMonth {
    pub fn plus(self, months: u32) -> Self {
        let total = i64::from(self.year) * 12 + i64::from(self.month) - 1 + i64::from(months);
        Self {
            year: total.div_euclid(12) as i32,
            month: total.rem_euclid(12) as u8 + 1,
        }
    }
}

impl WorldHeader {
    /// The month tick `tick` plays: start + tick months. The only calendar source.
    pub fn date(&self) -> YearMonth {
        self.start.plus(self.tick.0)
    }
}

/// Every latent value sampled at world generation (P-1). Built only by `worldgen`; reachable only
/// as `&Truth` (ARC-011).
///
/// ```
/// fn read(w: &sim_core::World) -> &sim_core::Truth { w.truth() }
/// ```
/// ```compile_fail
/// fn write(w: &mut sim_core::World) { let _t: &mut sim_core::Truth = &mut w.truth; }
/// ```
/// ```compile_fail
/// fn write(w: &mut sim_core::World) { let _t = w.truth_mut(); }
/// ```
/// ```compile_fail
/// fn write(w: &mut sim_core::World) { w.truth().tech.clear(); }
/// ```
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Truth {
    /// Per tech (`TechIdx`): viability, perf, cost, drawn by `worldgen_stream` keyed by tech ID
    /// (ARC-034). Placeholder uniform draws [D] until WS-05.
    pub tech: Vec<[f64; 3]>,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct World {
    pub header: WorldHeader,
    truth: Truth,
    /// Static after load.
    pub map: Graph<Region, RegionEdge>,
    /// Static after worldgen.
    pub sol: Sol,
    pub polities: Vec<Polity>,
    pub econ: Vec<EconBlock>,
    pub gov: Vec<GovBlock>,
    pub rnd: Vec<RndBlock>,
    pub force: Vec<ForceBlock>,
    pub resources: ResourceState,
    pub space: SpaceState,
    /// This tick only; written by WS-07 in R6, read by WS-11 in R6b.
    pub engagements: Vec<EngagementRecord>,
    /// Military occupation per region; world-level, WS-07 writes it in R6b only (§3.2, ARC-026).
    pub control: ControlState,
    /// Per polity; written only in stage I1 (ARC-014).
    beliefs: Vec<BeliefBlock>,
    /// This tick only.
    pub events: Vec<Event>,
    /// This tick only; I2 moves the sink here (ARC-027).
    pub notifications: Vec<Notification>,
    /// The observations I1 applied this tick, in push order; I1 is the only writer (ARC-017).
    pub observations: Vec<Observation>,
    /// Test-only stub subsystem state (§7).
    #[cfg(any(test, feature = "stubs"))]
    pub stub: crate::stubs::StubBlock,
}

impl World {
    pub(crate) fn new(
        header: WorldHeader,
        truth: Truth,
        map: Graph<Region, RegionEdge>,
        sol: Sol,
        polities: Vec<Polity>,
        beliefs: Vec<BeliefBlock>,
    ) -> Self {
        let n = polities.len();
        let n_regions = map.nodes.len();
        Self {
            header,
            truth,
            map,
            sol,
            econ: vec![EconBlock::default(); n],
            gov: vec![GovBlock::default(); n],
            rnd: vec![RndBlock::default(); n],
            force: vec![ForceBlock::default(); n],
            resources: ResourceState::default(),
            space: SpaceState::default(),
            engagements: Vec::new(),
            control: ControlState::new(n_regions),
            beliefs,
            events: Vec::new(),
            notifications: Vec::new(),
            observations: Vec::new(),
            #[cfg(any(test, feature = "stubs"))]
            stub: crate::stubs::StubBlock::new(n),
            polities,
        }
    }

    pub fn truth(&self) -> &Truth {
        &self.truth
    }

    pub fn beliefs(&self) -> &[BeliefBlock] {
        &self.beliefs
    }

    /// Stage I1 (ARC-014, ARC-025): applies the tick's observations in push order through the
    /// single `BeliefsWriter`, then runs the post-observation hooks. The beliefs are moved out
    /// while the hooks run, so a hook reads everything else from the stage-start `&World` and
    /// this tick's post-observation beliefs from its writer.
    pub(crate) fn observe(&mut self, ctx: &mut TickCtx) {
        let mut beliefs = std::mem::take(&mut self.beliefs);
        let mut writer = BeliefsWriter::all(&mut beliefs);
        // A dead polity's blocks never change (ARC-084), and `observations` keeps exactly what was
        // applied (ARC-017).
        let alive = |p: PolityId| self.polities.get(p.index()).is_some_and(|p| p.alive);
        ctx.observations
            .retain(|o| alive(o.polity) && writer.observe(o));
        for (hook, own) in I1_HOOKS {
            let mut w = BeliefsWriter::limited(&mut beliefs, &self.header.subject_ranges, own);
            hook(self, &mut w, ctx);
        }
        self.beliefs = beliefs;
        self.observations = std::mem::take(ctx.observations);
    }

    /// This world as a build without `stubs` writes it: postcard bytes without the stub block,
    /// which is the last field. The ARC-062 fixture has this layout, and every test build turns
    /// `stubs` on (POAM #47).
    #[cfg(any(test, feature = "stubs"))]
    pub fn plain_bytes(&self) -> Vec<u8> {
        let mut bytes = postcard::to_stdvec(self).expect("World serializes");
        let stub = postcard::to_stdvec(&self.stub).expect("StubBlock serializes");
        bytes.truncate(bytes.len() - stub.len());
        bytes
    }

    /// This world with `beliefs` as every polity's beliefs on subjects 0, 1, …, and every later
    /// subject unknown. `&[]` undoes the start priors the stubs add (`stubs::initial_prior`).
    #[cfg(any(test, feature = "stubs"))]
    pub fn with_only_beliefs(&self, beliefs: &[crate::belief::Belief]) -> World {
        let mut world = self.clone();
        let subjects: u32 = self.header.subject_ranges.iter().map(|r| r.len).sum();
        let mut writer = BeliefsWriter::all(&mut world.beliefs);
        for p in &self.polities {
            for s in 0..subjects {
                let belief = beliefs.get(s as usize).copied();
                writer.set(p.id, crate::ids::SubjectIdx(s), belief);
            }
        }
        world
    }
}

/// An I1 post-observation hook (§3.2).
pub(crate) type I1Hook = fn(&World, &mut BeliefsWriter, &mut TickCtx);

/// The MVP hook list: fixed, hand-written, one entry per subsystem that needs one, each with the
/// subject ranges it may write. WS-05's repeatable re-bind is the only one.
pub(crate) const I1_HOOKS: &[(I1Hook, &[&str])] = &[(
    crate::subsystems::rnd::rebind_repeatables,
    &[crate::subsystems::rnd::REPEATABLE_RANGE],
)];

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum PolityKind {
    NationState,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Tier {
    High,
    Macro,
}

/// Present for every polity in every tier (§3.8).
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Aggregates {
    pub gdp: Tracked,
    pub population: Tracked,
    pub military_power: Tracked,
    pub orbital_assets: Tracked,
    /// WS-03 ECO-004, public: official GDP is what decide-stage code sees (P-02-E1).
    pub gdp_official: Tracked,
    pub gov_debt: Tracked,
    pub treasury: Tracked,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Polity {
    pub id: PolityId,
    pub content_id: String,
    pub alive: bool,
    pub kind: PolityKind,
    pub tier: Tier,
    pub agg: Aggregates,
}

/// Map region. M4b keeps only the ID; WS-08a §3.2 fields arrive with M4d.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Region {
    pub content_id: String,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum EdgeKind {
    Land,
    Strait,
    Coast,
    SeaLane,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct RegionEdge {
    pub kind: EdgeKind,
    /// Great-circle km.
    pub cost: u32,
}

/// WS-08b §3.2.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub enum OrbitRegime {
    Surface,
    Low,
    Medium,
    Synchronous,
    High,
    Lagrange,
    Transit,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Body {
    pub content_id: String,
}

/// Sol graph node. M4b subset of WS-08b §3.2 (radii and `hub` arrive with M4d).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct SolNode {
    pub content_id: String,
    pub body: BodyId,
    pub regime: OrbitRegime,
}

/// Sol graph edge. M4b subset of WS-08b §3.2; derived edges (WS-08b §4.2) arrive later, so M4b
/// loads only `transfers.ron` edges.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Transfer {
    /// km/s.
    pub dv: f64,
    pub months: u16,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Sol {
    pub bodies: Vec<Body>,
    pub graph: Graph<SolNode, Transfer>,
}

/// Where an engagement happens (WS-07 §3.4).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Cell {
    Region(RegionId),
    Node(NodeId),
}

/// A region changing military hands (WS-07 §3.4).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct ControlChange {
    pub region: RegionId,
    pub from: PolityId,
    pub to: PolityId,
}

/// One combat result (WS-07 writes these in R6; WS-11 and WS-08 apply them in R6b). `id` is the
/// record's index in this tick's list. `polity`, `unit` and `destroyed` are the M4 stub's unit
/// result, replaced by WS-07 §3.4's `units` when WS-07 and WS-11 land; the other fields use WS-07
/// §3.4's names.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct EngagementRecord {
    pub id: EngagementId,
    pub war: WarId,
    pub cell: Cell,
    /// Filled only on Ground records and Macro front records.
    pub control: Vec<ControlChange>,
    pub polity: PolityId,
    pub unit: UnitId,
    pub destroyed: bool,
}

/// Military occupation (WS-07 §3.5): per region, `None` = the owner controls. WS-07 is the only
/// writer, in R6b (`combat::apply_control`); every change emits `RegionControlChanged`.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct ControlState {
    pub controller: Vec<Option<PolityId>>,
}

impl ControlState {
    pub(crate) fn new(regions: usize) -> Self {
        Self {
            controller: vec![None; regions],
        }
    }
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Order {
    pub polity: PolityId,
    pub tick: Tick,
    pub kind: OrderKind,
}

/// One enum in sim-core; each WS adds its variants by PR (§3.3).
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub enum OrderKind {
    /// Switches `Order.polity` to `tier`. R7 executes it, never an earlier stage (ARC-082, §3.8).
    SetTier { tier: Tier },
    /// The player sets a subsystem's delegation mode; R1 writes `header.delegation` (ARC-028).
    SetDelegation {
        subsystem: Subsystem,
        mode: Delegation,
    },
    /// WS-08c §3.4: stock target for a strategic tag, in months of its tagged demand. D1 checks
    /// only that `months` is finite and ≥ 0; the tag, maximum and macro checks and the effect
    /// arrive with WS-08c's R1 function.
    SetStockpileTarget { tag: TagIdx, months: f64 },
    // Test stubs stay last, so real variants have the same index with and without `stubs` (#501).
    /// Test stub order: sets the stub value; valid range [0, 1]. Not delegable.
    #[cfg(any(test, feature = "stubs"))]
    StubSet { value: f64 },
    /// Test stub order of `subsystem`'s stub AI policy; same effect and range as `StubSet`.
    #[cfg(any(test, feature = "stubs"))]
    StubPolicy { subsystem: Subsystem, value: f64 },
}

impl OrderKind {
    /// The delegable subsystem this variant belongs to: its owning spec's (§3.3 rule). `None` for
    /// WS-02's own orders.
    pub fn subsystem(&self) -> Option<Subsystem> {
        match *self {
            Self::SetTier { .. } | Self::SetDelegation { .. } => None,
            Self::SetStockpileTarget { .. } => Some(Subsystem::Spc),
            #[cfg(any(test, feature = "stubs"))]
            Self::StubSet { .. } => None,
            #[cfg(any(test, feature = "stubs"))]
            Self::StubPolicy { subsystem, .. } => Some(subsystem),
        }
    }
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Event {
    pub tick: Tick,
    pub kind: EventKind,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub enum EventKind {
    /// An order failed validation. `index` is its position in this tick's player order list
    /// (D1) or, if `ai`, in the AI order list (D2, recomputed on replay). The order itself is not
    /// copied, so no raw input values reach state.
    OrderRejected {
        polity: PolityId,
        index: u32,
        ai: bool,
        reason: Cow<'static, str>,
    },
    /// WS-11 removed a unit in R6b; `engagement` indexes this tick's `World.engagements`.
    UnitRemoved {
        polity: PolityId,
        unit: UnitId,
        engagement: u32,
    },
    /// WS-07 changed who holds a region in R6b; `engagement` is the record that caused it. This
    /// event is the breakdown of the discrete `control` variable (SYS-004, WS-02 §3.3).
    RegionControlChanged {
        region: RegionId,
        from: PolityId,
        to: PolityId,
        engagement: EngagementId,
    },
    /// Test stub trace: a stage ran (ARC-020).
    #[cfg(any(test, feature = "stubs"))]
    StageRan(crate::pipeline::Stage),
}
