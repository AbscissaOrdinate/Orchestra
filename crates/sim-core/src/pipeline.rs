//! Tick pipeline (WS-02 §3.3, ADR-0005): fixed ordered stages; within a stage every subsystem
//! reads the stage-start `&World` and returns new blocks, which are committed at stage end.
use crate::belief::{BeliefBlock, Observation};
use crate::explain::{Breakdown, VarKey};
use crate::ids::{PolityId, Tick};
use crate::rng::{RngFactory, StreamKey};
use crate::state::{Event, EventKind, Order, OrderKind, Polity, Tier, World};
use crate::subsystems::{
    EconBlock, ForceBlock, GovBlock, RndBlock, ai, combat, econ, force, gov, resources, rnd, space,
    tier,
};
use rand_chacha::ChaCha8Rng;
use serde::{Deserialize, Serialize};
use std::borrow::Cow;
use std::collections::BTreeSet;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub enum Stage {
    D1Orders,
    D2AiDecide,
    R1ApplyOrders,
    R2Exogenous,
    R3Production,
    R4Finance,
    R5Politics,
    R5bForces,
    R6External,
    R6bLosses,
    R7Tier,
    I1Observe,
    I2Report,
}

/// Every tick runs these in this order (ARC-020).
pub const STAGES: [Stage; 13] = [
    Stage::D1Orders,
    Stage::D2AiDecide,
    Stage::R1ApplyOrders,
    Stage::R2Exogenous,
    Stage::R3Production,
    Stage::R4Finance,
    Stage::R5Politics,
    Stage::R5bForces,
    Stage::R6External,
    Stage::R6bLosses,
    Stage::R7Tier,
    Stage::I1Observe,
    Stage::I2Report,
];

/// Per-tick context passed to subsystems. Sinks are appended in call order.
pub struct TickCtx<'a> {
    pub tick: Tick,
    rng: RngFactory,
    pub events: &'a mut Vec<Event>,
    pub observations: &'a mut Vec<Observation>,
    /// `Some` only during an explain replay (§3.5).
    capture: Option<&'a BTreeSet<VarKey>>,
    captured: Vec<(VarKey, Breakdown)>,
}

impl TickCtx<'_> {
    /// This tick's stream for `key` (§3.4). Panics on a repeated key in debug/test builds.
    pub fn rng(&mut self, key: StreamKey) -> ChaCha8Rng {
        self.rng.stream(key)
    }

    /// Keeps `b` if this replay is capturing `key` (called by `Lazy::set`).
    pub(crate) fn capture(&mut self, key: &VarKey, b: Breakdown) {
        if self.capture.is_some_and(|c| c.contains(key)) {
            self.captured.push((key.clone(), b));
        }
    }
}

#[derive(Clone, Debug, PartialEq)]
pub struct TickReport {
    /// The tick that just ran.
    pub tick: Tick,
}

/// What D2 decide code sees (ARC-012): its own polity, blocks and beliefs, plus public
/// information (every polity's identity, tier and aggregates; the map and Sol graph).
/// There is no accessor for `Truth` or another polity's detail blocks.
///
/// ```
/// fn own(v: &sim_core::PolityView) -> f64 { v.polity().agg.gdp.get() + v.polities().len() as f64 }
/// ```
/// ```compile_fail
/// fn peek(v: &sim_core::PolityView) { let _ = v.truth(); }
/// ```
/// ```compile_fail
/// fn peek(v: &sim_core::PolityView) { let _ = v.world.truth(); }
/// ```
/// ```compile_fail
/// fn peek(v: &sim_core::PolityView) { let _ = &v.world.econ[1]; }
/// ```
/// ```compile_fail
/// fn peek(v: &sim_core::PolityView) { let _ = v.econ_of(sim_core::PolityId(1)); }
/// ```
#[derive(Clone, Copy)]
pub struct PolityView<'a> {
    world: &'a World,
    id: PolityId,
}

impl<'a> PolityView<'a> {
    pub fn new(world: &'a World, id: PolityId) -> Self {
        Self { world, id }
    }
    pub fn tick(&self) -> Tick {
        self.world.header.tick
    }
    pub fn polity(&self) -> &'a Polity {
        &self.world.polities[self.id.index()]
    }
    /// Public: identity, tier and aggregates of every polity.
    pub fn polities(&self) -> &'a [Polity] {
        &self.world.polities
    }
    pub fn map(&self) -> &'a crate::graph::Graph<crate::state::Region, crate::state::RegionEdge> {
        &self.world.map
    }
    pub fn sol(&self) -> &'a crate::state::Sol {
        &self.world.sol
    }
    pub fn beliefs(&self) -> &'a BeliefBlock {
        &self.world.beliefs()[self.id.index()]
    }
    pub fn econ(&self) -> &'a EconBlock {
        &self.world.econ[self.id.index()]
    }
    pub fn gov(&self) -> &'a GovBlock {
        &self.world.gov[self.id.index()]
    }
    pub fn rnd(&self) -> &'a RndBlock {
        &self.world.rnd[self.id.index()]
    }
    pub fn force(&self) -> &'a ForceBlock {
        &self.world.force[self.id.index()]
    }
    /// Test stub knobs (the stub AI reads its scripted orders here).
    #[cfg(any(test, feature = "stubs"))]
    pub(crate) fn knobs(&self) -> &'a crate::stubs::Knobs {
        &self.world.stub.knobs
    }
}

/// Runs D1..I2 on `world` with this tick's player `orders`, then increments the tick.
pub fn step(world: &mut World, orders: &[Order]) -> TickReport {
    run_tick(world, orders, None, None).0
}

/// Test-only (ARC-082): runs the stages up to and including `last` of this tick, then stops with
/// the tick not yet advanced, so a test can see the state after any stage.
#[cfg(any(test, feature = "stubs"))]
pub fn step_through(world: &mut World, orders: &[Order], last: Stage) {
    run_tick(world, orders, None, Some(last));
}

/// `step`, also returning the breakdown of every `Lazy` variable in `keys` set this tick (the
/// explain replay, §3.5). The resulting world is identical to `step`'s.
pub fn step_capture(
    world: &mut World,
    orders: &[Order],
    keys: &BTreeSet<VarKey>,
) -> Vec<(VarKey, Breakdown)> {
    run_tick(world, orders, Some(keys), None).1
}

fn run_tick(
    world: &mut World,
    orders: &[Order],
    capture: Option<&BTreeSet<VarKey>>,
    last: Option<Stage>,
) -> (TickReport, Vec<(VarKey, Breakdown)>) {
    let tick = world.header.tick;
    let mut events = Vec::new();
    let mut observations = Vec::new();
    let mut queue = Vec::new();
    let mut ctx = TickCtx {
        tick,
        rng: RngFactory::new(world.header.seed, tick),
        events: &mut events,
        observations: &mut observations,
        capture,
        captured: Vec::new(),
    };
    for stage in STAGES {
        #[cfg(any(test, feature = "stubs"))]
        let traced = crate::stubs::trace(world, &mut ctx, stage);
        match stage {
            Stage::D1Orders => queue = validate(world, &mut ctx, orders, false),
            Stage::D2AiDecide => {
                let ai_orders: Vec<Order> = world
                    .polities
                    .iter()
                    .filter(|p| p.alive)
                    .flat_map(|p| ai::decide(PolityView::new(world, p.id)))
                    .collect();
                queue.extend(validate(world, &mut ctx, &ai_orders, true));
            }
            Stage::R1ApplyOrders => {
                for order in &queue {
                    apply_order(world, order);
                }
            }
            Stage::R2Exogenous => {
                let resources = resources::exogenous(world, &mut ctx);
                #[cfg(any(test, feature = "stubs"))]
                let burned = crate::stubs::burn(world, &mut ctx);
                world.resources = resources;
                #[cfg(any(test, feature = "stubs"))]
                {
                    world.stub.burned = burned;
                }
            }
            Stage::R3Production => stage_r3(world, &mut ctx),
            Stage::R4Finance => world.econ = econ::finance(world, &mut ctx),
            Stage::R5Politics => world.gov = gov::politics(world, &mut ctx),
            Stage::R5bForces => {
                let force = force::forces(world, &mut ctx);
                let space = space::movement(world, &mut ctx);
                world.force = force;
                world.space = space;
            }
            Stage::R6External => world.engagements = combat::engage(world, &mut ctx),
            Stage::R6bLosses => {
                // WS-11, WS-08, then WS-07's `control` last (§3.3). Each reads the stage-start
                // world, so the order fixes event order only (ARC-026).
                #[cfg(any(test, feature = "stubs"))]
                let control_first = world.stub.knobs.swap_r6b;
                #[cfg(not(any(test, feature = "stubs")))]
                let control_first = false;
                let mut control = None;
                if control_first {
                    control = Some(combat::apply_control(world, &mut ctx));
                }
                let force = force::losses(world, &mut ctx);
                let space = space::losses(world, &mut ctx);
                let control = control.unwrap_or_else(|| combat::apply_control(world, &mut ctx));
                world.force = force;
                world.space = space;
                world.control = control;
            }
            Stage::R7Tier => {
                let requests: Vec<(PolityId, Tier)> = queue
                    .iter()
                    .filter_map(|o| Some((o.polity, requested_tier(&o.kind)?)))
                    .collect();
                let (polities, force) = tier::execute(world, &mut ctx, &requests);
                world.polities = polities;
                world.force = force;
            }
            Stage::I1Observe => world.observe(&mut ctx),
            Stage::I2Report => world.events = std::mem::take(ctx.events),
        }
        #[cfg(any(test, feature = "stubs"))]
        traced.commit(world);
        #[cfg(any(debug_assertions, test, feature = "stubs"))]
        crate::finite::check_world(world, stage);
        if last == Some(stage) {
            return (TickReport { tick }, Vec::new());
        }
    }
    world.header.tick = Tick(tick.0 + 1);
    let captured = std::mem::take(&mut ctx.captured);
    (TickReport { tick }, captured)
}

/// The tier a `SetTier` order asks for.
#[cfg_attr(not(any(test, feature = "stubs")), allow(unreachable_patterns))]
fn requested_tier(kind: &OrderKind) -> Option<Tier> {
    match *kind {
        OrderKind::SetTier { tier } => Some(tier),
        _ => None,
    }
}

/// R3: every function sees the same `&World`; commits happen after all have run.
fn stage_r3(world: &mut World, ctx: &mut TickCtx) {
    let econ = econ::production(world, ctx);
    let rnd = rnd::progress(world, ctx);
    #[cfg(any(test, feature = "stubs"))]
    let (a, b) = crate::stubs::pair(world, ctx);
    world.econ = econ;
    world.rnd = rnd;
    #[cfg(any(test, feature = "stubs"))]
    {
        world.stub.a = a;
        world.stub.b = b;
    }
}

/// D1 (player orders) and D2 (AI orders): an order is valid if its polity exists and is alive, it is for this tick, and its owning
/// subsystem accepts its values. Invalid orders become `OrderRejected` events, never panics.
fn validate(world: &World, ctx: &mut TickCtx, orders: &[Order], ai: bool) -> Vec<Order> {
    let mut valid = Vec::new();
    for (index, order) in orders.iter().enumerate() {
        let reason = match world.polities.get(order.polity.index()) {
            None => Some(Cow::Borrowed("unknown polity")),
            Some(p) if !p.alive => Some(Cow::Borrowed("polity is dead")),
            Some(_) if order.tick != world.header.tick => {
                Some(Cow::Borrowed("order is not for this tick"))
            }
            Some(_) => validate_kind(&order.kind),
        };
        match reason {
            None => valid.push(order.clone()),
            Some(reason) => ctx.events.push(Event {
                tick: ctx.tick,
                kind: EventKind::OrderRejected {
                    polity: order.polity,
                    index: index as u32,
                    ai,
                    reason,
                },
            }),
        }
    }
    valid
}

/// Routes to the owning subsystem's value check; each WS adds its own variants with their checks.
fn validate_kind(kind: &OrderKind) -> Option<Cow<'static, str>> {
    match *kind {
        #[cfg(any(test, feature = "stubs"))]
        OrderKind::StubSet { value } => crate::stubs::validate(value),
        OrderKind::SetTier { .. } => None,
    }
}

/// R1: routes a validated order to the owning subsystem's `apply_order`.
#[cfg_attr(
    not(any(test, feature = "stubs")),
    allow(unused_variables, clippy::needless_pass_by_ref_mut)
)]
fn apply_order(world: &mut World, order: &Order) {
    match order.kind {
        #[cfg(any(test, feature = "stubs"))]
        OrderKind::StubSet { value } => crate::stubs::apply(world, order.polity, value),
        // R7 executes tier switches, so R1 changes nothing (ARC-082).
        OrderKind::SetTier { .. } => {}
    }
}
