//! Subsystem entry points. In M4 every real subsystem is a no-op stub that returns its block
//! unchanged; WS-03/04/05/06/07/08b/11 replace the bodies, not the signatures (§3.3).
//! Each subsystem that owns belief subjects declares its range length (§3.2, ARC-016).
use crate::content::Content;
use crate::delegation::{Subsystem, SubsystemSet};
use crate::explain::{Breakdown, Lazy, Owner, Term, VarKey};
use crate::ids::{PolityId, RegionId, Tick, UnitId};
use crate::pipeline::{PolityView, TickCtx};
use crate::state::{
    Aggregates, ControlState, EngagementRecord, Event, EventKind, Order, OrderKind, Polity, Tier,
    World,
};
use rand_chacha::ChaCha8Rng;
use serde::{Deserialize, Serialize};
use std::borrow::Cow;

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct EconBlock {}
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct GovBlock {}
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct RndBlock {}
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct ResourceState {}
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct SpaceState {}

/// WS-11 stub: tracked units, each with a `Lazy` strength (§3.5: per-unit state is `Lazy`).
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct ForceBlock {
    pub units: Vec<StubUnit>,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct StubUnit {
    pub id: UnitId,
    /// 0 < s ≤ 1 (§3.8).
    pub strength: Lazy,
}

impl StubUnit {
    pub fn strength_key(&self) -> VarKey {
        VarKey {
            owner: Owner::Unit(self.id),
            block: Cow::Borrowed("force"),
            field: Cow::Borrowed("strength"),
        }
    }
}

/// Whether a polity of `tier` holds belief `range`. A macro polity omits the WS-05 and WS-11
/// ranges and holds the WS-03 and WS-08b ones (§3.2, ARC-016).
pub fn holds_range(range: &str, tier: Tier) -> bool {
    tier == Tier::High
        || !matches!(
            range,
            rnd::TECH_RANGE | rnd::REPEATABLE_RANGE | force::RANGE
        )
}

/// WS-03 (stub). R3 production, R4 finance.
pub mod econ {
    use super::*;
    /// The economy as decide-stage code sees it: official statistics only (P-02-E1, WS-03 §3.11).
    /// WS-03 adds its other official figures; there is no accessor for the true values.
    ///
    /// ```
    /// fn gdp(v: &sim_core::PolityView) -> f64 { v.econ().gdp().get() }
    /// ```
    /// ```compile_fail
    /// fn peek(v: &sim_core::PolityView) { let _ = v.econ().true_gdp(); }
    /// ```
    #[derive(Clone, Copy)]
    pub struct EconView<'a> {
        gdp_official: &'a crate::explain::Tracked,
    }
    impl<'a> EconView<'a> {
        pub(crate) fn new(agg: &'a Aggregates) -> Self {
            Self {
                gdp_official: &agg.gdp_official,
            }
        }
        /// Official GDP.
        pub fn gdp(&self) -> &'a crate::explain::Tracked {
            self.gdp_official
        }
    }
    /// Belief range name (WS-02 §3.2, range 1).
    pub const RANGE: &str = "eco.structural";
    /// Structural-parameter subjects: 6 per polity (WS-03 §3.11).
    pub fn subject_count(c: &Content) -> u32 {
        6 * c.polities.len() as u32
    }
    pub fn production(world: &World, _ctx: &mut TickCtx) -> Vec<EconBlock> {
        world.econ.clone()
    }
    pub fn finance(world: &World, _ctx: &mut TickCtx) -> Vec<EconBlock> {
        world.econ.clone()
    }
}

/// WS-04 (stub). R1 order gate, R5 politics.
pub mod gov {
    use super::*;
    /// Dense indices of WS-04's axes, institutions and law groups (WS-04 §3).
    #[derive(Clone, Copy, Debug, PartialEq, Eq)]
    pub struct AxisIdx(pub u8);
    #[derive(Clone, Copy, Debug, PartialEq, Eq)]
    pub struct InstIdx(pub u8);
    #[derive(Clone, Copy, Debug, PartialEq, Eq)]
    pub struct LawGroupIdx(pub u8);

    /// Whether R1 applies an order (WS-04 §3.4).
    #[derive(Clone, Debug, PartialEq)]
    pub enum Gate {
        Allowed { pc_cost: f64 },
        Blocked { reason: BlockReason },
    }
    #[derive(Clone, Debug, PartialEq)]
    pub enum BlockReason {
        Unconstitutional {
            axis: AxisIdx,
        },
        Veto {
            institution: InstIdx,
            overridable: bool,
        },
        NoPoliticalCapital,
        OutOfBand,
        InvalidTarget(String),
        LawForbids {
            group: LawGroupIdx,
        },
    }
    /// The gate plus the numbers behind it (WS-04 §3.4).
    #[derive(Clone, Debug, PartialEq)]
    pub struct GatePreview {
        pub gate: Gate,
        pub vetoes: Vec<(InstIdx, f64)>,
        pub ethics: Vec<(AxisIdx, f64)>,
        pub pc_cost: f64,
    }

    /// One gate per order, in log order. The stub allows everything at no cost, unless a test
    /// turns its knob on.
    pub fn gate_orders(world: &World, orders: &[Order]) -> Vec<Gate> {
        gate_preview(world, orders)
            .into_iter()
            .map(|p| p.gate)
            .collect()
    }
    /// `gate_orders` with the numbers behind each gate; pure.
    pub fn gate_preview(world: &World, orders: &[Order]) -> Vec<GatePreview> {
        let gate = |order: &Order| {
            #[cfg(any(test, feature = "stubs"))]
            return crate::stubs::gate(world, order);
            #[cfg(not(any(test, feature = "stubs")))]
            {
                let _ = (world, order);
                Gate::Allowed { pc_cost: 0.0 }
            }
        };
        let preview = |order| GatePreview {
            gate: gate(order),
            vetoes: Vec::new(),
            ethics: Vec::new(),
            pc_cost: 0.0,
        };
        orders.iter().map(preview).collect()
    }
    pub fn politics(world: &World, _ctx: &mut TickCtx) -> Vec<GovBlock> {
        world.gov.clone()
    }
}

/// WS-05 (stub). R3 project progress.
pub mod rnd {
    use super::*;
    /// Belief range names (WS-02 §3.2, ranges 2 and 3).
    pub const TECH_RANGE: &str = "rnd.tech";
    pub const REPEATABLE_RANGE: &str = "rnd.repeatable";
    /// Three subjects per tech: viability, perf, cost (`tech_base + 3·t + k`, §3.2).
    pub fn subject_count(c: &Content) -> u32 {
        3 * c.tech_ids.len() as u32
    }
    /// One level-bound subject per repeatable line (RND-105).
    pub fn repeatable_count(c: &Content) -> u32 {
        c.repeatable_ids.len() as u32
    }
    /// I1 hook (§3.2, WS-05 RND-105): a repeatable line whose level advanced this tick gets its
    /// subject reset to the next level's prior, replacing the observed posterior. WS-05's level
    /// counters arrive in M5, so the stub build reads the test knob and a real build does nothing.
    pub(crate) fn rebind_repeatables(
        world: &World,
        beliefs: &mut crate::belief::BeliefsWriter,
        _ctx: &mut TickCtx,
    ) {
        #[cfg(any(test, feature = "stubs"))]
        crate::stubs::rebind(world, beliefs);
        #[cfg(not(any(test, feature = "stubs")))]
        let _ = (world, beliefs);
    }
    pub fn progress(world: &World, _ctx: &mut TickCtx) -> Vec<RndBlock> {
        world.rnd.clone()
    }
}

/// WS-06 (stub). D2: AI sees only its `PolityView` (ARC-012).
pub mod ai {
    use super::*;
    /// RNG purposes under tag `"dip"` (WS-06 §4.12). `ADVISE` is never used inside a tick.
    pub const DECIDE: u32 = 1;
    pub const ADVISE: u32 = 9;

    /// D2 (WS-06 §3.7): the orders of the policies in `set`, in `Subsystem` order. A macro polity
    /// runs `Dip` only.
    pub fn decide(view: &PolityView, set: SubsystemSet) -> Vec<Order> {
        let set = match view.tier() {
            Tier::High => set,
            Tier::Macro => set.intersect(SubsystemSet::one(Subsystem::Dip)),
        };
        let mut orders = run_policies(view, set, DECIDE);
        #[cfg(any(test, feature = "stubs"))]
        orders.extend(crate::stubs::scripted_ai_order(view));
        #[cfg(not(any(test, feature = "stubs")))]
        let _ = &mut orders;
        orders
    }

    /// Between ticks (WS-06 §3.8): what `subsystem`'s policy proposes, drawing only under
    /// `ADVISE`.
    pub fn advise(view: &PolityView, subsystem: Subsystem) -> Vec<Order> {
        run_policies(view, SubsystemSet::one(subsystem), ADVISE)
    }

    fn run_policies(view: &PolityView, set: SubsystemSet, purpose: u32) -> Vec<Order> {
        let mut rng = view.ai_rng(purpose);
        let wrap = |kind| Order {
            polity: view.id(),
            tick: view.tick(),
            kind,
        };
        Subsystem::ALL
            .into_iter()
            .filter(|&s| set.contains(s))
            .flat_map(|s| policy(s, view, &mut rng))
            .map(wrap)
            .collect()
    }

    /// The policy of subsystem `s`. Each owner replaces its own (WS-06 `AI_POLICIES`).
    fn policy(s: Subsystem, view: &PolityView, rng: &mut ChaCha8Rng) -> Vec<OrderKind> {
        #[cfg(any(test, feature = "stubs"))]
        return crate::stubs::policy(s, view, rng);
        #[cfg(not(any(test, feature = "stubs")))]
        {
            let _ = (s, view, rng);
            Vec::new()
        }
    }
}

/// WS-06 (stub). The part of the `dip` block that WS-02's contract reads. It is not in `World`
/// yet: WS-06's increment adds the real block, and until then only the test stubs fill it.
pub mod dip {
    use super::*;

    #[derive(Clone, Debug, Default, PartialEq)]
    pub struct DipState {
        /// This tick: (absorbed, by); R7 sets `alive = false` (ARC-084).
        pub absorbed: Vec<(PolityId, PolityId)>,
        pub rebel: Vec<RebelOp>,
        pub sightings: Vec<Sighting>,
    }
    /// WS-06 §4.14.
    #[derive(Clone, Debug, PartialEq)]
    pub struct RebelOp {
        pub supporter: PolityId,
        pub target: PolityId,
        pub level: f64,
        pub since: Tick,
        pub funded: f64,
    }
    /// WS-06 §4.5.4 subset; the domain, echelon and owner estimates arrive with WS-06.
    #[derive(Clone, Debug, PartialEq)]
    pub struct Sighting {
        pub observer: PolityId,
        pub region: RegionId,
        pub q: f32,
    }

    static EMPTY: DipState = DipState {
        absorbed: Vec::new(),
        rebel: Vec::new(),
        sightings: Vec::new(),
    };

    fn state(world: &World) -> &DipState {
        #[cfg(any(test, feature = "stubs"))]
        return world.stub.knobs.dip.as_ref().unwrap_or(&EMPTY);
        #[cfg(not(any(test, feature = "stubs")))]
        {
            let _ = world;
            &EMPTY
        }
    }

    /// This tick's absorbed polities.
    pub fn absorbed(world: &World) -> &[(PolityId, PolityId)] {
        #[cfg(any(test, feature = "stubs"))]
        if !world.stub.knobs.absorb_now(world.header.tick) {
            return &[];
        }
        &state(world).absorbed
    }

    /// What `viewer` may see of `dip` (P-02-D5): rebel support shows only to its supporter, and a
    /// sighting only to its observer.
    #[derive(Clone, Copy)]
    pub struct DipView<'a> {
        dip: &'a DipState,
        viewer: PolityId,
    }
    impl<'a> DipView<'a> {
        pub(crate) fn new(world: &'a World, viewer: PolityId) -> Self {
            Self {
                dip: state(world),
                viewer,
            }
        }
        pub fn rebel(self) -> impl Iterator<Item = &'a RebelOp> {
            let ops = self.dip.rebel.iter();
            ops.filter(move |op| op.supporter == self.viewer)
        }
        pub fn sightings(self) -> impl Iterator<Item = &'a Sighting> {
            let sightings = self.dip.sightings.iter();
            sightings.filter(move |s| s.observer == self.viewer)
        }
    }
}

/// WS-07 (stub). R6: writes `engagements` only, never `force` or `space` (ARC-024).
pub mod combat {
    use super::*;
    /// R6b (WS-07 §3.5): writes this tick's `ControlChange`s into `control`, one
    /// `RegionControlChanged` event each. Reads the stage-start `&World`, so its place among the
    /// R6b functions fixes only event order. The one function that returns a `ControlState`.
    pub fn apply_control(world: &World, ctx: &mut TickCtx) -> ControlState {
        let mut control = world.control.clone();
        for rec in &world.engagements {
            for c in &rec.control {
                if let Some(slot) = control.controller.get_mut(usize::from(c.region.0)) {
                    *slot = Some(c.to);
                    ctx.events.push(Event {
                        tick: ctx.tick,
                        kind: EventKind::RegionControlChanged {
                            region: c.region,
                            from: c.from,
                            to: c.to,
                            engagement: rec.id,
                        },
                    });
                }
            }
        }
        control
    }
    /// WS-07's contact list (§4.10.1): the macro polities whose `force` block should hold detail
    /// this tick (cap 4, WS-07's). R7 reads it; no order is involved (§3.8). The stub's list is a
    /// test knob.
    pub fn contacts(world: &World) -> Vec<PolityId> {
        #[cfg(any(test, feature = "stubs"))]
        return world.stub.knobs.contacts.clone();
        #[cfg(not(any(test, feature = "stubs")))]
        {
            let _ = world;
            Vec::new()
        }
    }
    pub fn engage(world: &World, _ctx: &mut TickCtx) -> Vec<EngagementRecord> {
        #[cfg(any(test, feature = "stubs"))]
        return crate::stubs::combat(world);
        #[cfg(not(any(test, feature = "stubs")))]
        {
            let _ = world;
            Vec::new()
        }
    }
}

/// WS-11 (stub). Sole writer of `force`: R5b dynamics, R6b losses (§3.3).
pub mod force {
    use super::tier::Tiered;
    use super::*;
    /// Belief range name (WS-02 §3.2, range 5).
    pub const RANGE: &str = "force.intel";
    /// Six potential-index subjects per observed polity (WS-11 P-02h): Land, Sea, Air, Space,
    /// warheads, second strike.
    pub fn subject_count(c: &Content) -> u32 {
        6 * c.polities.len() as u32
    }
    pub fn forces(world: &World, ctx: &mut TickCtx) -> Vec<ForceBlock> {
        #[cfg(any(test, feature = "stubs"))]
        return crate::stubs::unit_walk(world, ctx);
        #[cfg(not(any(test, feature = "stubs")))]
        {
            let _ = ctx;
            world.force.clone()
        }
    }
    /// Force-only promotion (§3.8, ARC-083; WS-11 §4.12.1): builds detail for macro polity `p`
    /// from its stored potentials, conserving each domain potential and `orbital_assets`. Unit IDs
    /// start at `first_unit`.
    pub fn promote_force(world: &World, p: PolityId, first_unit: u32) -> ForceBlock {
        let stored = tier::macro_of(&world.polities[p.index()].agg);
        let units = ForceBlock::disaggregate(&stored, &tier::Template { first_unit });
        tier::check_conserved(p, &stored, &ForceBlock::aggregate(&units));
        ForceBlock { units }
    }

    /// Force-only demotion: drops `p`'s detail. The caller stores `ForceBlock::aggregate` of the
    /// old units into `agg` first (`tier::switch`, R7).
    pub fn demote_force(_world: &World, _p: PolityId) -> ForceBlock {
        ForceBlock::default()
    }

    /// Removes every unit an engagement destroyed, with an event citing the record.
    pub fn losses(world: &World, ctx: &mut TickCtx) -> Vec<ForceBlock> {
        let mut force = world.force.clone();
        for (i, e) in world
            .engagements
            .iter()
            .enumerate()
            .filter(|(_, e)| e.destroyed)
        {
            let Some(block) = force.get_mut(e.polity.index()) else {
                continue;
            };
            let before = block.units.len();
            block.units.retain(|u| u.id != e.unit);
            if block.units.len() < before {
                ctx.events.push(Event {
                    tick: ctx.tick,
                    kind: EventKind::UnitRemoved {
                        polity: e.polity,
                        unit: e.unit,
                        engagement: i as u32,
                    },
                });
            }
        }
        force
    }
}

/// WS-08b (stub). R2 `resources`; R5b and R6b `space`.
pub mod resources {
    use super::*;
    /// Belief range name (WS-02 §3.2, range 4).
    pub const RANGE: &str = "wld.deposits";
    /// One size subject per deposit plus one cost-ratio subject per off-Earth deposit (WS-08b D7).
    pub fn subject_count(c: &Content) -> u32 {
        (c.earth_deposits + 2 * c.off_earth_deposits) as u32
    }
    pub fn exogenous(world: &World, _ctx: &mut TickCtx) -> ResourceState {
        world.resources.clone()
    }
}

pub mod space {
    use super::*;
    pub fn movement(world: &World, _ctx: &mut TickCtx) -> SpaceState {
        world.space.clone()
    }
    pub fn losses(world: &World, _ctx: &mut TickCtx) -> SpaceState {
        world.space.clone()
    }
}

/// R7: execute tier switches, then refresh `agg` of every alive polity (§3.8).
pub mod tier {
    use super::*;
    use std::collections::BTreeMap;

    /// The potential domains of WS-11 §4.13.1 (the `I_d` vector).
    pub const DOMAINS: [&str; 5] = ["Land", "Sea", "Air", "Space", "Strategic"];
    /// Relative tolerance of every conservation check (ARC-081).
    pub const TOLERANCE: f64 = 1e-6;

    /// A stub unit class, standing in for WS-11's content template (§3.8). A unit's class is its
    /// ID mod `CLASSES.len()`, so it needs no stored field. A class either carries potential in
    /// one domain or is an orbital asset in one orbit regime (potential 0).
    struct Class {
        domain: usize,
        potential: f64,
        regime: Option<u8>,
        orbital: f64,
    }
    const fn military(domain: usize) -> Class {
        Class {
            domain,
            potential: 1.0,
            regime: None,
            orbital: 0.0,
        }
    }
    const fn orbital(regime: u8) -> Class {
        Class {
            domain: 3,
            potential: 0.0,
            regime: Some(regime),
            orbital: 1.0,
        }
    }
    /// One military class per domain, then two orbital classes (two orbit regimes).
    const CLASSES: [Class; 7] = [
        military(0),
        military(1),
        military(2),
        military(3),
        military(4),
        orbital(0),
        orbital(1),
    ];

    fn class(id: UnitId) -> &'static Class {
        &CLASSES[id.0 as usize % CLASSES.len()]
    }

    /// The orbit regime a stub unit sits in, if it is an orbital asset.
    pub fn regime_of(id: UnitId) -> Option<u8> {
        class(id).regime
    }

    /// A macro polity's stored force and orbital values.
    #[derive(Clone, Debug, Default, PartialEq)]
    pub struct StubMacro {
        /// `I_d` per domain.
        pub power: [f64; DOMAINS.len()],
        /// `agg.orbital_assets`.
        pub orbital: f64,
    }

    /// Where `disaggregate` starts numbering new units.
    pub struct Template {
        pub first_unit: u32,
    }

    /// §3.8. `conserved` lists the quantities a switch must hold within `TOLERANCE`.
    pub trait Tiered {
        type Macro;
        type Detail;
        type Template;
        fn aggregate(detail: &Self::Detail) -> Self::Macro;
        fn disaggregate(m: &Self::Macro, template: &Self::Template) -> Self::Detail;
        fn conserved(m: &Self::Macro) -> Vec<(&'static str, f64)>;
    }

    impl Tiered for ForceBlock {
        type Macro = StubMacro;
        type Detail = Vec<StubUnit>;
        type Template = Template;

        fn aggregate(units: &Vec<StubUnit>) -> StubMacro {
            let mut m = StubMacro::default();
            for u in units {
                let c = class(u.id);
                m.power[c.domain] += c.potential * u.strength.get();
                m.orbital += c.orbital * u.strength.get();
            }
            m
        }

        /// Per class, the fewest whole units that can carry its share, all at the same strength
        /// 0 < s ≤ 1, so the shares are met exactly.
        fn disaggregate(m: &StubMacro, template: &Template) -> Vec<StubUnit> {
            let orbital_classes = CLASSES.iter().filter(|c| c.potential == 0.0).count() as f64;
            let mut units = Vec::new();
            let mut next = template.first_unit;
            for (index, c) in CLASSES.iter().enumerate() {
                let (share, weight) = if c.potential > 0.0 {
                    (m.power[c.domain], c.potential)
                } else {
                    (m.orbital / orbital_classes, c.orbital)
                };
                if share <= 0.0 {
                    continue;
                }
                let count = (share / weight).ceil();
                let strength = share / (count * weight);
                for _ in 0..count as u32 {
                    while next as usize % CLASSES.len() != index {
                        next += 1;
                    }
                    units.push(StubUnit {
                        id: UnitId(next),
                        strength: Lazy::init(Breakdown::sum(vec![Term {
                            label: Cow::Borrowed("disaggregated"),
                            value: strength,
                            link: None,
                        }])),
                    });
                    next += 1;
                }
            }
            units
        }

        fn conserved(m: &StubMacro) -> Vec<(&'static str, f64)> {
            let mut list: Vec<_> = DOMAINS.into_iter().zip(m.power).collect();
            list.push(("military_power", m.power.iter().sum()));
            list.push(("orbital_assets", m.orbital));
            list
        }
    }

    /// The stored (macro) form of `agg`: `military_power` has one term per domain.
    pub fn macro_of(agg: &Aggregates) -> StubMacro {
        let mut m = StubMacro {
            orbital: agg.orbital_assets.get(),
            ..StubMacro::default()
        };
        for term in &agg.military_power.why().terms {
            if let Some(d) = DOMAINS.iter().position(|name| *name == term.label) {
                m.power[d] += term.value;
            }
        }
        m
    }

    /// Writes the stored form of `m` into `agg`, with breakdowns.
    pub fn store_macro(agg: &mut Aggregates, m: &StubMacro) {
        let term = |label: &'static str, value| Term {
            label: Cow::Borrowed(label),
            value,
            link: None,
        };
        agg.military_power.set(Breakdown::sum(
            DOMAINS
                .iter()
                .zip(m.power)
                .map(|(d, v)| term(d, v))
                .collect(),
        ));
        agg.orbital_assets
            .set(Breakdown::sum(vec![term("stored", m.orbital)]));
    }

    /// ARC-081: every conserved quantity of `after` is within `TOLERANCE` of `before`'s. Checked
    /// in debug and test builds, like the finiteness guard.
    pub(crate) fn check_conserved(p: PolityId, before: &StubMacro, after: &StubMacro) {
        for ((name, a), (_, b)) in ForceBlock::conserved(before)
            .into_iter()
            .zip(ForceBlock::conserved(after))
        {
            debug_assert!(
                (a - b).abs() <= TOLERANCE * a.abs().max(b.abs()),
                "tier switch of polity {} broke conservation of {name}: {a} -> {b}",
                p.0
            );
        }
    }

    /// One more than the largest unit ID in the world: where new units start.
    fn first_free_unit(world: &World) -> u32 {
        let max = world.force.iter().flat_map(|b| &b.units).map(|u| u.id.0);
        max.max().map_or(0, |m| m + 1)
    }

    /// Switches polity `p` to `to` (§3.8): promotion builds detail from the stored values;
    /// demotion stores the detail's aggregates and drops it. A pure function of `world`, so a
    /// test can promote and demote one polity and compare (ARC-081). Returns its new `Polity`
    /// and `force` block; `first_unit` numbers new units.
    pub fn switch(world: &World, p: PolityId, to: Tier, first_unit: u32) -> (Polity, ForceBlock) {
        let mut polity = world.polities[p.index()].clone();
        let force = match to {
            Tier::High => force::promote_force(world, p, first_unit),
            Tier::Macro => {
                let detail = ForceBlock::aggregate(&world.force[p.index()].units);
                store_macro(&mut polity.agg, &detail);
                force::demote_force(world, p)
            }
        };
        polity.tier = to;
        (polity, force)
    }

    /// R7 (§3.3): tier switches from this tick's `SetTier` orders (the last order per polity
    /// wins), force-only promotion and demotion from WS-07's contact list, every alive polity's
    /// `agg`, then polity death from `dip.absorbed`: `alive = false` and the detail dropped, with
    /// `agg` keeping the values just refreshed (ARC-084). An absorbed polity does not switch
    /// tier. Returns the new `polities` and `force` blocks.
    pub fn execute(
        world: &World,
        ctx: &mut TickCtx,
        requests: &[(PolityId, Tier)],
    ) -> (Vec<Polity>, Vec<ForceBlock>) {
        let mut polities = world.polities.clone();
        let mut force = world.force.clone();
        let mut first_unit = first_free_unit(world);
        let mut put = |p: PolityId, to: Tier, polities: &mut [Polity], force: &mut [ForceBlock]| {
            let (polity, block) = switch(world, p, to, first_unit);
            first_unit = block.units.last().map_or(first_unit, |u| u.id.0 + 1);
            polities[p.index()] = polity;
            force[p.index()] = block;
        };
        let absorbed = dip::absorbed(world);
        let dying = |p: PolityId| absorbed.iter().any(|&(y, _)| y == p);
        let wanted: BTreeMap<PolityId, Tier> = requests
            .iter()
            .copied()
            .filter(|&(p, _)| !dying(p))
            .collect();
        for (&p, &to) in &wanted {
            let polity = &world.polities[p.index()];
            if polity.alive && polity.tier != to {
                // A macro polity that already has force detail keeps it when promoted.
                if to == Tier::High && !force[p.index()].units.is_empty() {
                    polities[p.index()].tier = to;
                } else {
                    put(p, to, &mut polities, &mut force);
                }
            }
        }
        let contacts = combat::contacts(world);
        for p in world
            .polities
            .iter()
            .filter(|p| p.alive && p.tier == Tier::Macro)
        {
            if wanted.contains_key(&p.id) || dying(p.id) {
                continue;
            }
            let has_detail = !world.force[p.id.index()].units.is_empty();
            match (contacts.contains(&p.id), has_detail) {
                (true, false) => {
                    let block = force::promote_force(world, p.id, first_unit);
                    first_unit = block.units.last().map_or(first_unit, |u| u.id.0 + 1);
                    force[p.id.index()] = block;
                }
                (false, true) => {
                    let detail = ForceBlock::aggregate(&world.force[p.id.index()].units);
                    store_macro(&mut polities[p.id.index()].agg, &detail);
                    force[p.id.index()] = force::demote_force(world, p.id);
                }
                _ => {}
            }
        }
        for (polity, block) in polities.iter_mut().zip(&force).filter(|(p, _)| p.alive) {
            refresh(polity, block);
        }
        #[cfg(any(test, feature = "stubs"))]
        crate::stubs::agg_walk(&mut polities, ctx);
        #[cfg(feature = "bench")]
        crate::synthetic::macro_force_walk(&mut polities, &force);
        #[cfg(not(any(test, feature = "stubs")))]
        let _ = ctx;
        for p in polities.iter_mut().filter(|p| dying(p.id)) {
            p.alive = false;
            force[p.id.index()] = ForceBlock::default();
        }
        (polities, force)
    }

    /// `agg` from detail where there is any (one term per unit, SYS-009), else the stored form,
    /// started at zero if it has never been set.
    fn refresh(p: &mut Polity, block: &ForceBlock) {
        if p.tier == Tier::High || !block.units.is_empty() {
            let power = block
                .units
                .iter()
                .map(|u| unit_term(u, class(u.id).potential));
            p.agg.military_power.set(Breakdown::sum(power.collect()));
            let orbital = block.units.iter().filter(|u| class(u.id).orbital > 0.0);
            let orbital = orbital.map(|u| unit_term(u, class(u.id).orbital));
            p.agg.orbital_assets.set(Breakdown::sum(orbital.collect()));
        } else if p.agg.military_power.why().terms.is_empty() {
            store_macro(&mut p.agg, &StubMacro::default());
        }
    }

    fn unit_term(u: &StubUnit, weight: f64) -> Term {
        Term {
            label: Cow::Owned(format!("unit {}", u.id.0)),
            value: weight * u.strength.get(),
            link: Some(u.strength_key()),
        }
    }
}
