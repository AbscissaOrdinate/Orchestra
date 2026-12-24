//! Test-only stub subsystems (WS-02 §7; compiled under `cfg(test)` or feature `stubs`).
//! Each stage, the trace stub writes one `Tracked` per polity with a random-walk step drawn from
//! `RngFactory`, and logs the stage as an event. In R5b the WS-11 stub walks every unit's `Lazy`
//! strength. The knobs drive the ARC-014/020–024 and ARC-032 tests.
use crate::belief::BeliefsWriter;
use crate::belief::{Belief, Observation, Scale, SubjectRange};
use crate::delegation::{Subsystem, SubsystemSet};
use crate::explain::{Breakdown, Owner, Term, Tracked, VarKey};
use crate::ids::{EngagementId, PolityId, RegionId, SubjectIdx, Tick, UnitId, WarId};
use crate::notify::{Audience, Notification, Severity};
use crate::pipeline::{PolityView, STAGES, Stage, TickCtx};
use crate::rng::StreamKey;
use crate::state::{
    Cell, ControlChange, EngagementRecord, Event, EventKind, Order, OrderKind, Polity, World,
};
use crate::subsystems::ForceBlock;
use crate::subsystems::dip::DipState;
use crate::subsystems::gov::{BlockReason, Gate};
use rand::RngExt;
use rand_chacha::ChaCha8Rng;
use serde::{Deserialize, Serialize};
use std::borrow::Cow;

#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct StubBlock {
    /// Trace stub: one tracked variable per polity, a random-walk step per stage.
    pub x: Vec<Tracked>,
    /// ARC-032: sum of the extra R2 stub's 1,000 draws (0 when off).
    pub burned: f64,
    /// ARC-021 pair, both written in R3 from each other's stage-start value.
    pub a: Vec<f64>,
    pub b: Vec<f64>,
    /// Set by `OrderKind::StubSet` in R1.
    pub set: Vec<f64>,
    /// ARC-014: the observed subject's belief mean as each stage started.
    pub seen: Vec<(Stage, Option<f64>)>,
    /// The ARC-090 bench load. Only in `bench` builds, so the layout of every other build is
    /// unchanged.
    #[cfg(feature = "bench")]
    pub load: crate::synthetic::Load,
    /// Test inputs, not simulation state: not serialized, so not hashed or finiteness-checked.
    #[serde(skip)]
    pub knobs: Knobs,
}

#[derive(Clone, Debug, Default, PartialEq)]
pub struct Knobs {
    /// The trace stub writes NaN in this stage (ARC-023).
    pub nan_stage: Option<Stage>,
    /// Run the ARC-021 pair in swapped call order.
    pub swap_pair: bool,
    /// Stub combat destroys this unit at this tick (ARC-024).
    pub kill: Option<(Tick, PolityId, UnitId)>,
    /// Pushed in R3 every tick; its subject's belief is logged in `seen` (ARC-014).
    pub observe: Option<Observation>,
    /// The stub AI of this polity emits `StubSet { value }` every tick (ARC-022).
    pub ai_order: Option<(PolityId, f64)>,
    /// An extra R2 stub draws 1,000 values each tick (ARC-032).
    pub burn: bool,
    /// ARC-025: at this tick the stub line behind `subject` advances a level, so the I1 hook
    /// resets that polity's subject to `next_prior`.
    pub advance: Option<(Tick, PolityId, SubjectIdx, Belief)>,
    /// ARC-026: at this tick the stub combat emits a record carrying this `ControlChange`.
    pub control: Option<(Tick, ControlChange)>,
    /// ARC-026: R6b runs WS-07's `control` function before WS-11's and WS-08's.
    pub swap_r6b: bool,
    /// ARC-025: the hook also writes this subject, which is outside its own range.
    pub rogue: Option<(PolityId, SubjectIdx)>,
    /// ARC-083: WS-07's contact list, the macro polities that should hold force detail.
    pub contacts: Vec<PolityId>,
    /// ARC-017: pushed in R3 of the given tick, in this order.
    pub observe_at: Option<(Tick, Vec<Observation>)>,
    /// The stub WS-06 state (ARC-012, ARC-084); its `absorbed` list applies at `absorb_at`.
    pub dip: Option<DipState>,
    pub absorb_at: Option<Tick>,
    /// Emitted in R6 of its own `tick` (ARC-027, ARC-029).
    pub notify: Vec<Notification>,
    /// Every subsystem's stub policy emits one `StubPolicy` order per call (ARC-028).
    pub policies: bool,
    /// The stub policies draw their value instead of using a constant (ARC-028(d)).
    pub policies_draw: bool,
    /// The stub gate blocks orders whose value is odd (ARC-110).
    pub gate_odd: bool,
    /// `Some`: collects D2's `ai::decide` calls, in order (ARC-028(e)).
    pub decide_calls: Option<Vec<(PolityId, SubsystemSet)>>,
    /// The stub AI of `.0` emits this order for polity `.1` every tick (ARC-082, ARC-084).
    pub ai_order_for: Option<(PolityId, PolityId, OrderKind)>,
    /// The unit walk sets these units' strength a second time in the same tick (ARC-044).
    pub set_twice: Vec<UnitId>,
    /// ARC-090: observations pushed per tick, and engagement records per tick between `contacts`.
    #[cfg(feature = "bench")]
    pub observations: usize,
    #[cfg(feature = "bench")]
    pub engagements: usize,
}

impl Knobs {
    pub(crate) fn absorb_now(&self, tick: Tick) -> bool {
        self.absorb_at == Some(tick)
    }
}

impl StubBlock {
    pub fn new(n: usize) -> Self {
        Self {
            x: vec![Tracked::default(); n],
            a: vec![1.0; n],
            b: vec![1.0; n],
            set: vec![0.0; n],
            ..Self::default()
        }
    }
}

/// The trace stub's output for one stage, committed at stage end.
pub(crate) struct Traced {
    x: Vec<Tracked>,
    seen: Option<(Stage, Option<f64>)>,
    #[cfg(feature = "bench")]
    load: Option<crate::synthetic::Change>,
}

impl Traced {
    pub(crate) fn commit(self, world: &mut World) {
        world.stub.x = self.x;
        world.stub.seen.extend(self.seen);
        #[cfg(feature = "bench")]
        if let Some(change) = self.load {
            change.commit(&mut world.stub.load);
        }
    }
}

pub(crate) fn trace(world: &World, ctx: &mut TickCtx, stage: Stage) -> Traced {
    ctx.events.push(Event {
        tick: ctx.tick,
        kind: EventKind::StageRan(stage),
    });
    let k = &world.stub.knobs;
    if let (Stage::R3Production, Some(o)) = (stage, &k.observe) {
        ctx.observations.push(o.clone());
    }
    if let (Stage::R3Production, Some((tick, list))) = (stage, &k.observe_at)
        && *tick == ctx.tick
    {
        ctx.observations.extend(list.iter().cloned());
    }
    // §7: one notification of a stub kind per stage.
    ctx.notifications.push(Notification {
        kind: Cow::Borrowed("stub.stage"),
        severity: Severity::Info,
        subject: Owner::World,
        audience: Audience::Public,
        tick: ctx.tick,
        source: Cow::Borrowed("stub.trace"),
        link: Some(trace_key(PolityId(0))),
    });
    if stage == Stage::R6External {
        let due = k.notify.iter().filter(|n| n.tick == ctx.tick);
        ctx.notifications.extend(due.cloned());
    }
    let purpose = STAGES.iter().position(|&s| s == stage).unwrap() as u32;
    let x = world
        .stub
        .x
        .iter()
        .enumerate()
        .map(|(i, prev)| {
            if !world.polities[i].alive {
                return prev.clone();
            }
            let step = if k.nan_stage == Some(stage) {
                f64::NAN
            } else {
                let key = StreamKey {
                    tag: "stub.trace",
                    entity: i as u64,
                    purpose,
                };
                ctx.rng(key).random::<f64>() - 0.5
            };
            let mut next = prev.clone();
            next.set(Breakdown::stock(
                prev.get(),
                vec![Term {
                    label: Cow::Owned(format!("{stage:?}")),
                    value: step,
                    link: None,
                }],
            ));
            next
        })
        .collect();
    let seen = k.observe.as_ref().map(|o| {
        let belief = world.beliefs()[o.polity.index()].get(o.subject);
        (stage, belief.map(|b| b.mean()))
    });
    Traced {
        x,
        seen,
        #[cfg(feature = "bench")]
        load: crate::synthetic::walk(world, ctx, stage),
    }
}

/// Start prior for every subject of a range: N(0, 1) on the WS-03 range so ARC-014 can observe
/// a known subject; every other subject starts unknown. A `bench` build knows every subject of
/// every range the polity holds (ARC-090).
pub(crate) fn initial_prior(range: &SubjectRange) -> Option<Belief> {
    (cfg!(feature = "bench")
        || range.owner == crate::subsystems::econ::RANGE
        || range.owner == crate::subsystems::rnd::REPEATABLE_RANGE)
        .then(|| Belief::normal(Scale::Linear, 0.0, 1.0))
}

/// ARC-025: the stub `rnd.repeatable` hook.
pub(crate) fn rebind(world: &World, beliefs: &mut BeliefsWriter) {
    let k = &world.stub.knobs;
    if let Some((tick, polity, subject, next_prior)) = &k.advance
        && *tick == world.header.tick
    {
        beliefs.set(*polity, *subject, Some(*next_prior));
    }
    if let Some((polity, subject)) = k.rogue {
        beliefs.set(polity, subject, None);
    }
}

/// Stub AI (D2): the `ai_order` and `ai_order_for` knobs' orders, if they name this polity.
pub(crate) fn scripted_ai_order(view: &PolityView) -> Vec<Order> {
    let k = view.knobs();
    let own = k
        .ai_order
        .map(|(p, value)| (p, p, OrderKind::StubSet { value }));
    let other = k.ai_order_for.clone();
    [own, other]
        .into_iter()
        .flatten()
        .filter(|(by, ..)| *by == view.id())
        .map(|(_, polity, kind)| Order {
            polity,
            tick: view.tick(),
            kind,
        })
        .collect()
}

/// The stub `AiPolicy` of every subsystem (ARC-028): one order, with a constant or a drawn value.
pub(crate) fn policy(s: Subsystem, view: &PolityView, rng: &mut ChaCha8Rng) -> Vec<OrderKind> {
    let k = view.knobs();
    let kind = |value| OrderKind::StubPolicy {
        subsystem: s,
        value,
    };
    match (k.policies, k.policies_draw) {
        (false, _) => Vec::new(),
        (true, false) => vec![kind(0.5)],
        (true, true) => vec![kind(rng.random::<f64>())],
    }
}

/// The stub WS-04 gate (ARC-110).
pub(crate) fn gate(world: &World, order: &Order) -> Gate {
    let odd = |v: f64| v.rem_euclid(2.0) == 1.0;
    match order.kind {
        OrderKind::StubSet { value } | OrderKind::StubPolicy { value, .. }
            if world.stub.knobs.gate_odd && odd(value) =>
        {
            Gate::Blocked {
                reason: BlockReason::NoPoliticalCapital,
            }
        }
        _ => Gate::Allowed { pc_cost: 0.0 },
    }
}

/// ARC-021: `a' = b + 1`, `b' = 2a`, each reading the other's stage-start value.
pub(crate) fn pair(world: &World, _ctx: &mut TickCtx) -> (Vec<f64>, Vec<f64>) {
    let a = |w: &World| w.stub.b.iter().map(|b| b + 1.0).collect::<Vec<_>>();
    let b = |w: &World| w.stub.a.iter().map(|a| 2.0 * a).collect::<Vec<_>>();
    if world.stub.knobs.swap_pair {
        let new_b = b(world);
        (a(world), new_b)
    } else {
        (a(world), b(world))
    }
}

/// The stub WS-07: a unit kill (ARC-024) and a control change (ARC-026), each as its own record.
pub(crate) fn combat(world: &World) -> Vec<EngagementRecord> {
    let k = &world.stub.knobs;
    let mut records = Vec::new();
    let record = |id: usize, polity, unit, destroyed, control| EngagementRecord {
        id: EngagementId(id as u32),
        war: WarId(0),
        cell: Cell::Region(RegionId(0)),
        control,
        polity,
        unit,
        destroyed,
    };
    if let Some((tick, polity, unit)) = k.kill
        && tick == world.header.tick
    {
        records.push(record(records.len(), polity, unit, true, Vec::new()));
    }
    if let Some((tick, change)) = k.control
        && tick == world.header.tick
    {
        records.push(record(
            records.len(),
            change.to,
            UnitId(0),
            false,
            vec![change],
        ));
    }
    #[cfg(feature = "bench")]
    records.extend(crate::synthetic::engagements(world));
    records
}

pub(crate) fn validate(value: f64) -> Option<Cow<'static, str>> {
    (!(0.0..=1.0).contains(&value)).then_some(Cow::Borrowed("value out of range [0, 1]"))
}

pub(crate) fn apply(world: &mut World, polity: PolityId, value: f64) {
    world.stub.set[polity.index()] = value;
}

/// Key of the trace stub's variable for polity `id`.
pub(crate) fn trace_key(id: PolityId) -> VarKey {
    VarKey {
        owner: Owner::Polity(id),
        block: Cow::Borrowed("stub"),
        field: Cow::Borrowed("x"),
    }
}

/// ARC-032: an extra R2 subsystem that draws 1,000 values from its own stream.
pub(crate) fn burn(world: &World, ctx: &mut TickCtx) -> f64 {
    if !world.stub.knobs.burn {
        return world.stub.burned;
    }
    let key = StreamKey {
        tag: "stub.burn",
        entity: 0,
        purpose: 0,
    };
    let mut rng = ctx.rng(key);
    (0..1000).map(|_| rng.random::<f64>()).sum()
}

/// WS-11 stub dynamics in R5b: each unit's strength reverts toward 0.75 with uniform noise, so it
/// stays inside (0, 1]. One stream per unit per tick.
pub(crate) fn unit_walk(world: &World, ctx: &mut TickCtx) -> Vec<ForceBlock> {
    let mut force = world.force.clone();
    for unit in force.iter_mut().flat_map(|b| &mut b.units) {
        let key = StreamKey {
            tag: "stub.unit",
            entity: u64::from(unit.id.0),
            purpose: 0,
        };
        let noise = 0.02 * (ctx.rng(key).random::<f64>() - 0.5);
        let s = unit.strength.get();
        let flows = vec![
            Term {
                label: Cow::Borrowed("reversion"),
                value: 0.1 * (0.75 - s),
                link: None,
            },
            Term {
                label: Cow::Borrowed("noise"),
                value: noise,
                link: None,
            },
        ];
        let var = unit.strength_key();
        unit.strength.set(&var, Breakdown::stock(s, flows), ctx);
        if world.stub.knobs.set_twice.contains(&unit.id) {
            let again = Term {
                label: Cow::Borrowed("second set"),
                value: -0.01,
                link: None,
            };
            let b = Breakdown::stock(unit.strength.get(), vec![again]);
            unit.strength.set(&var, b, ctx);
        }
    }
    force
}

/// ARC-080: the stub WS-03 in R7. Every alive polity's `gdp` and `population` grow by a uniform
/// random step with a breakdown, whatever its tier.
pub(crate) fn agg_walk(polities: &mut [Polity], ctx: &mut TickCtx) {
    for p in polities.iter_mut().filter(|p| p.alive) {
        for (purpose, (label, var)) in [
            ("stub growth", &mut p.agg.gdp),
            ("stub growth", &mut p.agg.population),
            #[cfg(feature = "bench")]
            ("stub growth", &mut p.agg.gov_debt),
            #[cfg(feature = "bench")]
            ("stub growth", &mut p.agg.treasury),
        ]
        .into_iter()
        .enumerate()
        {
            let key = StreamKey {
                tag: "stub.agg",
                entity: u64::from(p.id.0),
                purpose: purpose as u32,
            };
            let step = ctx.rng(key).random::<f64>();
            let flow = Term {
                label: Cow::Borrowed(label),
                value: step,
                link: None,
            };
            var.set(Breakdown::stock(var.get(), vec![flow]));
        }
        // Official GDP overstates the true figure by 20% (ARC-012).
        let gdp = p.agg.gdp.get();
        let term = |label, value| Term {
            label: Cow::Borrowed(label),
            value,
            link: None,
        };
        p.agg.gdp_official.set(Breakdown::sum(vec![
            term("gdp", gdp),
            term("statistical bias", 0.2 * gdp),
        ]));
    }
}
