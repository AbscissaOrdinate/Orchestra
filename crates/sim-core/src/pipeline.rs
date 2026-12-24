//! Tick pipeline (WS-02 §3.3, ADR-0005): fixed ordered stages; within a stage every subsystem
//! reads the stage-start `&World` and returns new blocks, which are committed at stage end.
use crate::belief::{BeliefBlock, Observation};
use crate::delegation::{Delegation, Subsystem, SubsystemSet};
use crate::explain::{Breakdown, Tracked, VarKey};
use crate::ids::{PolityId, Tick};
use crate::notify::Notification;
use crate::rng::{RngFactory, StreamKey};
use crate::state::{Aggregates, Event, EventKind, Order, OrderKind, Tier, World};
use crate::subsystems::dip::DipView;
use crate::subsystems::econ::EconView;
use crate::subsystems::gov::{Gate, GatePreview};
use crate::subsystems::{
    ForceBlock, GovBlock, RndBlock, ai, combat, econ, force, gov, resources, rnd, space, tier,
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
    pub notifications: &'a mut Vec<Notification>,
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

/// What the player's tick did (ARC-110). Empty when `header.player` is `None`.
#[derive(Clone, Debug, PartialEq)]
pub struct TickReport {
    /// The tick that ran.
    pub tick: Tick,
    /// Orders D2 emitted for the player's `Auto` subsystems, with their R1 gate.
    pub delegated: Vec<(Order, Gate)>,
    /// The player's own (D1) orders that reached R1, with their gate.
    pub gates: Vec<(Order, Gate)>,
    /// The player polity's orders rejected this tick, from the `OrderRejected` events.
    pub rejected: Vec<(Order, Rejection)>,
}

/// The `OrderRejected` event's reason.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Rejection {
    pub reason: Cow<'static, str>,
}

/// Another polity's public figures (§3.8). `gdp` is the official figure.
pub struct PublicAggregates<'a> {
    pub gdp: &'a Tracked,
    pub population: &'a Tracked,
    pub gov_debt: &'a Tracked,
    pub treasury: &'a Tracked,
}

/// The viewer's own aggregates (§3.8): every field, except that `gdp` is the official figure and
/// the true one is absent.
pub struct OwnAggregates<'a> {
    pub gdp: &'a Tracked,
    pub population: &'a Tracked,
    pub military_power: &'a Tracked,
    pub orbital_assets: &'a Tracked,
    pub gov_debt: &'a Tracked,
    pub treasury: &'a Tracked,
}

/// What D2 decide code sees (ARC-012): its own polity, blocks and beliefs, plus public
/// information (every polity's tier, life and public aggregates; the map and Sol graph).
/// There is no accessor for `Truth`, another polity's detail blocks or private aggregates, true
/// GDP, or the kept observations.
///
/// ```
/// use sim_core::*;
/// fn sees(v: &PolityView, p: PolityId) -> f64 {
///     v.own().gdp.get() + v.own().military_power.get() + v.other(p).gdp.get()
/// }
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
/// ```compile_fail
/// fn peek(v: &sim_core::PolityView, p: sim_core::PolityId) { let _ = v.other(p).military_power; }
/// ```
/// ```compile_fail
/// fn peek(v: &sim_core::PolityView, p: sim_core::PolityId) { let _ = v.other(p).orbital_assets; }
/// ```
/// ```compile_fail
/// fn peek(v: &sim_core::PolityView) { let _ = v.own().agg.gdp; }
/// ```
/// ```compile_fail
/// fn peek(v: &sim_core::PolityView) { let _ = v.polity().agg.gdp; }
/// ```
/// ```compile_fail
/// fn peek(v: &sim_core::PolityView) { let _ = v.observations(); }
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
    pub fn id(&self) -> PolityId {
        self.id
    }
    pub fn tick(&self) -> Tick {
        self.world.header.tick
    }
    pub fn tier(&self) -> Tier {
        self.tier_of(self.id)
    }
    pub fn own(&self) -> OwnAggregates<'a> {
        let a = self.agg(self.id);
        OwnAggregates {
            gdp: &a.gdp_official,
            population: &a.population,
            military_power: &a.military_power,
            orbital_assets: &a.orbital_assets,
            gov_debt: &a.gov_debt,
            treasury: &a.treasury,
        }
    }
    pub fn other(&self, p: PolityId) -> PublicAggregates<'a> {
        let a = self.agg(p);
        PublicAggregates {
            gdp: &a.gdp_official,
            population: &a.population,
            gov_debt: &a.gov_debt,
            treasury: &a.treasury,
        }
    }
    fn agg(&self, p: PolityId) -> &'a Aggregates {
        &self.world.polities[p.index()].agg
    }
    /// Public: every polity ID is below this.
    pub fn polity_count(&self) -> usize {
        self.world.polities.len()
    }
    /// Public.
    pub fn alive(&self, p: PolityId) -> bool {
        self.world.polities[p.index()].alive
    }
    /// Public.
    pub fn tier_of(&self, p: PolityId) -> Tier {
        self.world.polities[p.index()].tier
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
    /// Official statistics only (P-02-E1).
    pub fn econ(&self) -> EconView<'a> {
        EconView::new(self.agg(self.id))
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
    /// Without other polities' covert rows (P-02-D5).
    pub fn dip(&self) -> DipView<'a> {
        DipView::new(self.world, self.id)
    }
    /// This polity's `"dip"` stream for `purpose` at this tick (WS-06 §4.12), from a factory of
    /// its own: a view has no `TickCtx`, and `advise` runs outside any tick. Crate-only, because
    /// it is keyed by the world seed.
    pub(crate) fn ai_rng(&self, purpose: u32) -> ChaCha8Rng {
        RngFactory::new(self.world.header.seed, self.tick()).stream(StreamKey {
            tag: "dip",
            entity: u64::from(self.id.0),
            purpose,
        })
    }
    /// Test stub knobs (the stub AI reads its scripted orders here).
    #[cfg(any(test, feature = "stubs"))]
    pub(crate) fn knobs(&self) -> &'a crate::stubs::Knobs {
        &self.world.stub.knobs
    }
}

/// The orders `subsystem`'s AI policy proposes for the player now (Advisor mode, ARC-028). A pure
/// query on the committed world; empty if there is no living player polity.
pub fn advise(world: &World, subsystem: Subsystem) -> Vec<Order> {
    living_player(world).map_or_else(Vec::new, |p| {
        ai::advise(&PolityView::new(world, p), subsystem)
    })
}

/// Previews a draft tray against the committed state its orders will meet (ARC-110): D1's checks
/// per order, then the gate of those that pass, in log order. Pure. Any order whose polity isn't
/// `header.player` is `"not player"`, also when there is no player.
pub fn validate_orders(world: &World, orders: &[Order]) -> Vec<Result<GatePreview, Rejection>> {
    let checked: Vec<Option<Cow<'static, str>>> = orders
        .iter()
        .map(|o| {
            check_order(world, o, false).or_else(|| {
                (world.header.player != Some(o.polity)).then_some(Cow::Borrowed(NOT_PLAYER))
            })
        })
        .collect();
    let passed: Vec<Order> = orders
        .iter()
        .zip(&checked)
        .filter(|(_, reason)| reason.is_none())
        .map(|(o, _)| o.clone())
        .collect();
    let mut previews = gov::gate_preview(world, &passed).into_iter();
    checked
        .into_iter()
        .map(|reason| match reason {
            Some(reason) => Err(Rejection { reason }),
            None => Ok(previews.next().expect("one preview per passed order")),
        })
        .collect()
}

/// Runs D1..I2 on `world` with this tick's player `orders`, then increments the tick.
pub fn step(world: &mut World, orders: &[Order]) -> TickReport {
    run_tick(world, orders, None, None, &mut |_| {}).0
}

/// `step`, calling `on_stage` as each stage starts, so that `orchestra bench` can time the stages
/// with its own clock (ARC-091). The callback gets no state, so it can't change the result.
pub fn step_observed(
    world: &mut World,
    orders: &[Order],
    on_stage: &mut dyn FnMut(Stage),
) -> TickReport {
    run_tick(world, orders, None, None, on_stage).0
}

/// Test-only (ARC-082): runs the stages up to and including `last` of this tick, then stops with
/// the tick not yet advanced, so a test can see the state after any stage.
#[cfg(any(test, feature = "stubs"))]
pub fn step_through(world: &mut World, orders: &[Order], last: Stage) {
    run_tick(world, orders, None, Some(last), &mut |_| {});
}

/// `step`, also returning the breakdown of every `Lazy` variable in `keys` set this tick (the
/// explain replay, §3.5). The resulting world is identical to `step`'s.
pub fn step_capture(
    world: &mut World,
    orders: &[Order],
    keys: &BTreeSet<VarKey>,
) -> Vec<(VarKey, Breakdown)> {
    run_tick(world, orders, Some(keys), None, &mut |_| {}).1
}

fn run_tick(
    world: &mut World,
    orders: &[Order],
    capture: Option<&BTreeSet<VarKey>>,
    last: Option<Stage>,
    on_stage: &mut dyn FnMut(Stage),
) -> (TickReport, Vec<(VarKey, Breakdown)>) {
    let tick = world.header.tick;
    let mut events = Vec::new();
    let mut observations = Vec::new();
    let mut notifications = Vec::new();
    let player = world.header.player;
    let mut ai_orders = Vec::new();
    let mut queue = Vec::new();
    let mut from_player = 0; // `queue[..from_player]` came from D1, the rest from D2
    let mut report = TickReport {
        tick,
        delegated: Vec::new(),
        gates: Vec::new(),
        rejected: Vec::new(),
    };
    let mut ctx = TickCtx {
        tick,
        rng: RngFactory::new(world.header.seed, tick),
        events: &mut events,
        observations: &mut observations,
        notifications: &mut notifications,
        capture,
        captured: Vec::new(),
    };
    for stage in STAGES {
        on_stage(stage);
        #[cfg(any(test, feature = "stubs"))]
        let traced = crate::stubs::trace(world, &mut ctx, stage);
        match stage {
            Stage::D1Orders => {
                queue = validate(world, &mut ctx, orders, false);
                from_player = queue.len();
            }
            Stage::D2AiDecide => {
                let calls = decide_calls(world);
                ai_orders = calls
                    .iter()
                    .flat_map(|&(p, set)| ai::decide(&PolityView::new(world, p), set))
                    .collect();
                queue.extend(validate(world, &mut ctx, &ai_orders, true));
                #[cfg(any(test, feature = "stubs"))]
                if let Some(seen) = &mut world.stub.knobs.decide_calls {
                    seen.extend(calls);
                }
            }
            Stage::R1ApplyOrders => {
                // The gates every owner uses in R1, on the stage-start state. A blocked order has
                // no effect in this or any later stage.
                let gates = gov::gate_orders(world, &queue);
                let mut allowed = Vec::with_capacity(queue.len());
                for (i, (order, gate)) in queue.drain(..).zip(gates).enumerate() {
                    if let Gate::Allowed { .. } = gate {
                        apply_order(world, &order);
                        allowed.push(order.clone());
                    }
                    if player == Some(order.polity) {
                        let list = if i < from_player {
                            &mut report.gates
                        } else {
                            &mut report.delegated
                        };
                        list.push((order, gate));
                    }
                }
                queue = allowed;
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
            Stage::I2Report => {
                #[cfg(any(
                    debug_assertions,
                    all(any(test, feature = "stubs"), not(feature = "bench"))
                ))]
                crate::notify::assert_registered(ctx.notifications);
                world.events = std::mem::take(ctx.events);
                world.notifications = std::mem::take(ctx.notifications);
            }
        }
        #[cfg(any(test, feature = "stubs"))]
        traced.commit(world);
        #[cfg(any(
            debug_assertions,
            all(any(test, feature = "stubs"), not(feature = "bench"))
        ))]
        crate::finite::check_world(world, stage);
        if last == Some(stage) {
            return (report, Vec::new());
        }
    }
    report.rejected = rejected(world, orders, &ai_orders);
    world.header.tick = Tick(tick.0 + 1);
    let captured = std::mem::take(&mut ctx.captured);
    (report, captured)
}

/// The player polity's orders behind this tick's `OrderRejected` events, in event order.
fn rejected(world: &World, orders: &[Order], ai_orders: &[Order]) -> Vec<(Order, Rejection)> {
    let find = |e: &Event| match &e.kind {
        EventKind::OrderRejected {
            polity,
            index,
            ai,
            reason,
        } if world.header.player == Some(*polity) => {
            let list = if *ai { ai_orders } else { orders };
            let reason = reason.clone();
            Some((list.get(*index as usize)?.clone(), Rejection { reason }))
        }
        _ => None,
    };
    world.events.iter().filter_map(find).collect()
}

/// The tier a `SetTier` order asks for.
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

const NOT_PLAYER: &str = "not player";

fn living_player(world: &World) -> Option<PolityId> {
    let p = world.header.player?;
    world.polities[p.index()].alive.then_some(p)
}

/// D2's `ai::decide` calls (§3.3): `ALL` for every alive AI polity; for the player its `Auto` set
/// if any subsystem isn't `Manual`, else no call.
fn decide_calls(world: &World) -> Vec<(PolityId, SubsystemSet)> {
    let modes = &world.header.delegation;
    let auto: SubsystemSet = Subsystem::ALL
        .into_iter()
        .filter(|s| modes[s.index()] == Delegation::Auto)
        .collect();
    let any_delegated = modes.iter().any(|m| *m != Delegation::Manual);
    let set = |p: PolityId| {
        if world.header.player == Some(p) {
            any_delegated.then_some(auto)
        } else {
            Some(SubsystemSet::ALL)
        }
    };
    let alive = world.polities.iter().filter(|p| p.alive);
    alive.filter_map(|p| Some((p.id, set(p.id)?))).collect()
}

/// D1 (player orders) and D2 (AI orders): keeps the valid orders. Invalid ones become
/// `OrderRejected` events, never panics.
fn validate(world: &World, ctx: &mut TickCtx, orders: &[Order], ai: bool) -> Vec<Order> {
    let mut valid = Vec::new();
    for (index, order) in orders.iter().enumerate() {
        match check_order(world, order, ai) {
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

/// Why `order` is invalid, if it is: its polity must exist and be alive, it must be for this
/// tick, a player order must be the player's (with no player, D1 takes scripted orders for any
/// polity) and not for an `Auto` subsystem, and its values must be in range.
fn check_order(world: &World, order: &Order, ai: bool) -> Option<Cow<'static, str>> {
    let header = &world.header;
    let is_player = header.player == Some(order.polity);
    let mode = |s: Subsystem| header.delegation[s.index()];
    let reason = match world.polities.get(order.polity.index()) {
        None => "unknown polity",
        Some(p) if !p.alive => "polity is dead",
        Some(_) if order.tick != header.tick => "order is not for this tick",
        Some(_) if !ai && header.player.is_some() && !is_player => NOT_PLAYER,
        Some(_)
            if !ai && is_player && order.kind.subsystem().map(mode) == Some(Delegation::Auto) =>
        {
            "delegated"
        }
        Some(_) => match order.kind {
            // Only the player delegates, never an AI policy acting for it.
            OrderKind::SetDelegation { .. } if ai || !is_player => NOT_PLAYER,
            OrderKind::SetTier { .. } if is_player => "player tier is fixed",
            _ => return validate_kind(&order.kind),
        },
    };
    Some(Cow::Borrowed(reason))
}

/// Routes to the owning subsystem's value check; each WS adds its own variants with their checks.
fn validate_kind(kind: &OrderKind) -> Option<Cow<'static, str>> {
    match *kind {
        OrderKind::SetTier { .. } | OrderKind::SetDelegation { .. } => None,
        OrderKind::SetStockpileTarget { months, .. } => (!(months.is_finite() && months >= 0.0))
            .then_some(Cow::Borrowed("months must be finite and at least 0")),
        #[cfg(any(test, feature = "stubs"))]
        OrderKind::StubSet { value } | OrderKind::StubPolicy { value, .. } => {
            crate::stubs::validate(value)
        }
    }
}

/// R1: routes a validated, allowed order to the owning subsystem's `apply_order`.
fn apply_order(world: &mut World, order: &Order) {
    match order.kind {
        OrderKind::SetDelegation { subsystem, mode } => {
            world.header.delegation[subsystem.index()] = mode;
        }
        // R7 executes tier switches, so R1 changes nothing (ARC-082). WS-08c's increment adds the
        // effect of its orders.
        OrderKind::SetTier { .. } | OrderKind::SetStockpileTarget { .. } => {}
        #[cfg(any(test, feature = "stubs"))]
        OrderKind::StubSet { value } | OrderKind::StubPolicy { value, .. } => {
            crate::stubs::apply(world, order.polity, value);
        }
    }
}
