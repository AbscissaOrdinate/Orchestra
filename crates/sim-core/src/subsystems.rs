//! Subsystem entry points. In M4 every real subsystem is a no-op stub that returns its block
//! unchanged; WS-03/04/05/06/07/08b/11 replace the bodies, not the signatures (§3.3).
//! Each subsystem that owns belief subjects declares its range length (§3.2, ARC-016).
use crate::content::Content;
use crate::explain::{Breakdown, Lazy, Owner, Term, VarKey};
use crate::ids::UnitId;
use crate::pipeline::{PolityView, TickCtx};
use crate::state::{ControlState, EngagementRecord, Event, EventKind, Order, Polity, Tier, World};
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

/// WS-04 (stub). R5 politics.
pub mod gov {
    use super::*;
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
    pub fn decide(view: PolityView) -> Vec<Order> {
        #[cfg(any(test, feature = "stubs"))]
        return crate::stubs::ai_orders(view);
        #[cfg(not(any(test, feature = "stubs")))]
        {
            let _ = view;
            Vec::new()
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

/// R7: refresh `agg` of high-fidelity polities from detail (§3.8). Tier switches are M4f.
pub mod tier {
    use super::*;
    /// Stub `military_power` = Σ stub unit strengths, one term per unit.
    pub fn refresh(world: &World, _ctx: &mut TickCtx) -> Vec<Polity> {
        let mut polities = world.polities.clone();
        for (p, block) in polities.iter_mut().zip(&world.force) {
            if p.tier != Tier::High {
                continue;
            }
            let terms = block.units.iter().map(unit_term).collect();
            p.agg.military_power.set(Breakdown::sum(terms));
        }
        polities
    }

    fn unit_term(u: &StubUnit) -> Term {
        Term {
            label: Cow::Owned(format!("unit {}", u.id.0)),
            value: u.strength.get(),
            link: Some(u.strength_key()),
        }
    }
}
