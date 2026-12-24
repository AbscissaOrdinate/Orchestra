//! The ARC-090 synthetic scenario and its stub load (feature `bench` only; `orchestra bench
//! --synthetic`). The load lives in the stub block, so no other serialized type changes, and a
//! build without `bench` keeps its save layout (format 3).
use crate::belief::Observation;
use crate::content::space::{
    Atmosphere, Body, BodyClass, BodyDeposits, Composition, Node, SizeClasses, TransferDef, node_id,
};
use crate::content::{
    Content, Edge, Polity, Provenance, Region, RegionEdge, Scenario, Setting, Terrain,
};
use crate::explain::{Breakdown, Lazy, Owner, Term, Tracked, VarKey};
use crate::ids::{EngagementId, PolityId, RegionId, SubjectIdx, WarId};
use crate::pipeline::{Stage, TickCtx};
use crate::rng::StreamKey;
use crate::state::{Cell, EdgeKind, EngagementRecord, OrbitRegime, PolityKind, Tier, World};
use crate::subsystems::ForceBlock;
use crate::subsystems::force::promote_force;
use crate::subsystems::tier::{StubMacro, macro_of, store_macro};
use crate::worldgen::worldgen_for;
use rand::RngExt;
use serde::{Deserialize, Serialize};
use std::borrow::Cow;

// ARC-090 counts (WS-02 v1.7).
pub const POLITIES: usize = 55;
pub const REGIONS: usize = 132;
pub const BODIES: usize = 68;
pub const NODES: usize = 89;
/// Undirected; the graph holds each one in both directions.
const TRANSFERS: usize = 967;
pub const TECHS: usize = 300;
/// WS-05 §2: ≈ 12 repeatable lines.
pub const REPEATABLES: usize = 12;
pub const EARTH_DEPOSITS: usize = 82;
pub const OFF_EARTH_DEPOSITS: usize = 100;
pub const UNITS_PER_POLITY: usize = 300;
pub const OBSERVATIONS: usize = 3000;
/// Wartime variant (P-11-A1).
pub const PROMOTED: usize = 4;
pub const ENGAGEMENTS: usize = 70;

/// `Lazy` variables per unit beside `force.strength`: 8 in all.
const UNIT_VARS: [&str; 7] = [
    "readiness",
    "experience",
    "supply",
    "fuel_state",
    "munitions",
    "manpower",
    "wear",
];
/// Load `Tracked` per polity by tier. With the 8 every polity already has (7 aggregates and the
/// trace variable), the world holds 6 × 470 + 49 × 10 = 3,310: the ~3,200 of v1.6 and the ~110
/// strategic-feed variables of v1.7 (2 per polity).
const fn var_count(tier: Tier) -> usize {
    match tier {
        Tier::High => 462,
        Tier::Macro => 2,
    }
}

const TAG: &str = "stub.load";
const BLOCK: &str = "load";

/// The extra tracked state, per polity. Part of the snapshot; empty outside the synthetic world.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Load {
    vars: Vec<Vec<Tracked>>,
    /// `UNIT_VARS.len()` values per unit, in the order of the polity's `force` units (the bench
    /// never removes a unit).
    units: Vec<Vec<Lazy>>,
}

/// The synthetic world at tick 0: 1 player and 5 AI high-fidelity polities, the rest macro. `war`
/// adds the force-promoted macro polities and the engagement records.
pub fn world(seed: u64, war: bool) -> World {
    let mut world =
        worldgen_for(&content(), seed, Some(PolityId(0))).expect("the synthetic content is valid");
    let of_tier = |tier: Tier| {
        let list = world.polities.iter().filter(move |p| p.tier == tier);
        list.map(|p| p.id).collect::<Vec<_>>()
    };
    let mut detailed = of_tier(Tier::High);
    if war {
        let promoted: Vec<PolityId> = of_tier(Tier::Macro).into_iter().take(PROMOTED).collect();
        detailed.extend(&promoted);
        world.stub.knobs.contacts = promoted;
        world.stub.knobs.engagements = ENGAGEMENTS;
    }
    world.stub.knobs.observations = OBSERVATIONS;
    // One full-strength unit per point: 214 military and 86 orbital, so `UNITS_PER_POLITY`.
    let force = StubMacro {
        power: [42.0, 43.0, 43.0, 43.0, 43.0],
        orbital: 86.0,
    };
    let mut first_unit = 0;
    for p in detailed {
        store_macro(&mut world.polities[p.index()].agg, &force);
        let block = promote_force(&world, p, first_unit);
        first_unit = block.units.last().map_or(first_unit, |u| u.id.0 + 1);
        world.force[p.index()] = block;
    }
    world.stub.load = Load {
        vars: (world.polities.iter())
            .map(|p| vec![Tracked::default(); var_count(p.tier)])
            .collect(),
        units: (world.force.iter())
            .map(|b| vec![Lazy::default(); UNIT_VARS.len() * b.units.len()])
            .collect(),
    };
    world
}

/// A stage's share of the load, committed at stage end.
pub(crate) enum Change {
    Vars(Vec<Vec<Tracked>>),
    Units(Vec<Vec<Lazy>>),
}

impl Change {
    pub(crate) fn commit(self, load: &mut Load) {
        match self {
            Self::Vars(vars) => load.vars = vars,
            Self::Units(units) => load.units = units,
        }
    }
}

/// Pushes the observations in R3 and updates every `Tracked` in R4 and every unit `Lazy` in R5b,
/// each once per tick with a breakdown.
pub(crate) fn walk(world: &World, ctx: &mut TickCtx, stage: Stage) -> Option<Change> {
    let load = &world.stub.load;
    match stage {
        Stage::R3Production => {
            observe(world, ctx);
            None
        }
        Stage::R4Finance => {
            let polity = |(i, vars): (usize, &Vec<Tracked>)| {
                let mut rng = ctx.rng(key(i, 0));
                let next = |prev: &Tracked| {
                    let mut var = Tracked::default();
                    var.set(random_step(prev.get(), rng.random()));
                    var
                };
                vars.iter().map(next).collect()
            };
            Some(Change::Vars(
                load.vars.iter().enumerate().map(polity).collect(),
            ))
        }
        Stage::R5bForces => {
            let mut units = load.units.clone();
            for (i, (vars, block)) in units.iter_mut().zip(&world.force).enumerate() {
                if vars.is_empty() {
                    continue;
                }
                let mut rng = ctx.rng(key(i, 1));
                for (vars, unit) in vars.chunks_mut(UNIT_VARS.len()).zip(&block.units) {
                    for (var, field) in vars.iter_mut().zip(UNIT_VARS) {
                        let b = random_step(var.get(), rng.random());
                        var.set(&unit_key(Owner::Unit(unit.id), field), b, ctx);
                    }
                }
            }
            Some(Change::Units(units))
        }
        _ => None,
    }
}

/// `OBSERVATIONS` spread evenly over the high-fidelity polities, moving through every subject.
fn observe(world: &World, ctx: &mut TickCtx) {
    let n = world.stub.knobs.observations;
    let high = world.polities.iter().filter(|p| p.tier == Tier::High);
    let observers: Vec<PolityId> = high.map(|p| p.id).collect();
    let ranges = &world.header.subject_ranges;
    let subjects: usize = ranges.iter().map(|r| r.len as usize).sum();
    if n == 0 || observers.is_empty() {
        return;
    }
    let mut rng = ctx.rng(key(0, 2));
    let first = ctx.tick.0 as usize * (n / observers.len());
    ctx.observations.extend((0..n).map(|i| Observation {
        polity: observers[i % observers.len()],
        subject: SubjectIdx(((first + i / observers.len()) % subjects) as u32),
        value: rng.random::<f64>() - 0.5,
        noise_sigma: 1.0,
        source: Cow::Borrowed(TAG),
    }));
}

/// The wartime engagement records: a unit of each promoted polity in turn, none destroyed.
pub(crate) fn engagements(world: &World) -> impl Iterator<Item = EngagementRecord> {
    let knobs = &world.stub.knobs;
    let sides = knobs.contacts.iter().cycle().take(knobs.engagements);
    sides.enumerate().filter_map(|(i, &polity)| {
        let units = &world.force[polity.index()].units;
        Some(EngagementRecord {
            id: EngagementId(i as u32),
            war: WarId(0),
            cell: Cell::Region(RegionId((i % world.map.nodes.len()) as u16)),
            control: Vec::new(),
            polity,
            unit: units.get(i % units.len().max(1))?.id,
            destroyed: false,
        })
    })
}

/// R7: macro polities without force detail also update their stored force values.
pub(crate) fn macro_force_walk(world: &mut [crate::state::Polity], force: &[ForceBlock]) {
    for (p, _) in (world.iter_mut().zip(force)).filter(|(p, b)| p.alive && b.units.is_empty()) {
        let mut stored = macro_of(&p.agg);
        for v in stored.power.iter_mut().chain([&mut stored.orbital]) {
            *v += 0.01;
        }
        store_macro(&mut p.agg, &stored);
    }
}

/// Keys of the load's variables: every `Tracked`, then every `Lazy`.
pub(crate) fn keys(world: &World) -> impl Iterator<Item = VarKey> {
    let load = &world.stub.load;
    let vars = load.vars.iter().enumerate().flat_map(|(p, vars)| {
        (0..vars.len()).map(move |i| VarKey {
            owner: Owner::Polity(PolityId(p as u16)),
            block: Cow::Borrowed(BLOCK),
            field: Cow::Owned(i.to_string()),
        })
    });
    let blocks = load.units.iter().zip(&world.force);
    let units = blocks.filter(|(vars, _)| !vars.is_empty());
    let units = units.flat_map(|(_, b)| &b.units).flat_map(|u| {
        UNIT_VARS
            .iter()
            .map(|field| unit_key(Owner::Unit(u.id), field))
    });
    vars.chain(units)
}

/// The load's `Tracked` variable `key`, if it is one.
pub(crate) fn tracked<'w>(world: &'w World, key: &VarKey) -> Option<&'w Tracked> {
    let (Owner::Polity(p), BLOCK) = (&key.owner, key.block.as_ref()) else {
        return None;
    };
    let vars = world.stub.load.vars.get(p.index())?;
    vars.get(key.field.parse::<usize>().ok()?)
}

/// The load's `Lazy` variable `key`, if it is one.
pub(crate) fn lazy<'w>(world: &'w World, key: &VarKey) -> Option<&'w Lazy> {
    let (Owner::Unit(id), BLOCK) = (&key.owner, key.block.as_ref()) else {
        return None;
    };
    let field = UNIT_VARS.iter().position(|f| *f == key.field)?;
    let mut blocks = world.stub.load.units.iter().zip(&world.force);
    blocks.find_map(|(vars, b)| {
        let unit = b.units.iter().position(|u| u.id == *id)?;
        vars.get(unit * UNIT_VARS.len() + field)
    })
}

fn unit_key(owner: Owner, field: &'static str) -> VarKey {
    VarKey {
        owner,
        block: Cow::Borrowed(BLOCK),
        field: Cow::Borrowed(field),
    }
}

fn key(polity: usize, purpose: u32) -> StreamKey<'static> {
    StreamKey {
        tag: TAG,
        entity: polity as u64,
        purpose,
    }
}

/// A stock with three flows and mean change 0, for a `draw` in [0, 1).
pub fn random_step(prev: f64, draw: f64) -> Breakdown {
    let flow = |label, value| Term {
        label: Cow::Borrowed(label),
        value,
        link: None,
    };
    let flows = vec![
        flow("inflow", draw),
        flow("outflow", -0.3),
        flow("policy", -0.2),
    ];
    Breakdown::stock(prev, flows)
}

/// The scenario's content, built in memory at the ARC-090 counts. Every ID is generated.
fn content() -> Content {
    let id = |kind: &str, i: usize| format!("{kind}.s{i:03}");
    let ids = |kind: &str, n: usize| (0..n).map(|i| id(kind, i)).collect::<Vec<_>>();
    let name = "synthetic".to_string();
    let polities = ids("polity", POLITIES);
    let bodies: Vec<Body> = (ids("body", BODIES).into_iter().enumerate())
        .map(|(i, id)| {
            // The first bodies also have an orbit node, which makes up `NODES`.
            let regimes = [OrbitRegime::Surface, OrbitRegime::Low];
            let n = if i < NODES - BODIES { 2 } else { 1 };
            body(id, &regimes[..n])
        })
        .collect();
    let mut nodes: Vec<String> = (bodies.iter())
        .flat_map(|b| b.nodes.iter().map(|n| node_id(&b.id, n)))
        .collect();
    nodes.sort();
    let pairs = (0..NODES).flat_map(|a| (a + 1..NODES).map(move |b| (a, b)));
    let transfers = pairs.take(TRANSFERS).map(|(a, b)| TransferDef {
        from: nodes[a].clone(),
        to: nodes[b].clone(),
        dv: 3.0,
        months: 6,
        source: name.clone(),
        one_way: false,
    });
    Content {
        scenario: Scenario {
            id: name.clone(),
            map: name.clone(),
            setting: name.clone(),
            start: (1, 1),
            end: (100, 12),
            overrides: Vec::new(),
        },
        regions: ids("region", REGIONS).into_iter().map(region).collect(),
        edges: (0..REGIONS)
            .flat_map(|a| {
                [1, 2].map(|step| edge(id("region", a), id("region", (a + step) % REGIONS)))
            })
            .collect(),
        resources: Vec::new(),
        setting: Setting {
            id: name.clone(),
            name: name.clone(),
            version: String::new(),
            map: name.clone(),
            disclaimer: String::new(),
            default_high: polities.clone(),
            ai_high: None,
        },
        polities: polities.into_iter().map(polity).collect(),
        ownership: Vec::new(),
        status: Vec::new(),
        claims: Vec::new(),
        subjects: Vec::new(),
        alliances: Vec::new(),
        start: Vec::new(),
        region_names: Vec::new(),
        deposit_start: Vec::new(),
        unparsed_polities: Vec::new(),
        setting_parsed: true,
        bodies,
        transfers: transfers.collect(),
        gen_rules: None,
        kinds: Vec::new(),
        size_classes: SizeClasses::default(),
        body_deposits: BodyDeposits::default(),
        surveys: Vec::new(),
        facilities: Vec::new(),
        reach: Vec::new(),
        space_params: None,
        strategic: Vec::new(),
        resource_params: None,
        lines: Vec::new(),
        tech_ids: ids("tech", TECHS),
        repeatable_ids: ids("line", REPEATABLES),
        earth_deposits: EARTH_DEPOSITS,
        off_earth_deposits: OFF_EARTH_DEPOSITS,
        hash: [0; 32],
    }
}

fn polity(id: String) -> Polity {
    Polity {
        name: id.clone(),
        short_name: id.clone(),
        adjective: id.clone(),
        id,
        provenance: Provenance::Orchestra,
        analog_role: String::new(),
        kind: PolityKind::NationState,
        capital: String::new(),
        hf_candidate: true,
        flag: None,
        color: None,
    }
}

fn region(id: String) -> Region {
    Region {
        name: id.clone(),
        id,
        lat: 0.0,
        lon: 0.0,
        terrain: Terrain::Plains,
        island: false,
        area_km2: 1,
        frontage: None,
        pop_weight: None,
        port_class: None,
        airfield_class: None,
    }
}

fn edge(from: String, to: String) -> Edge {
    let edge = RegionEdge {
        kind: EdgeKind::Land,
        cost: 100,
        chokepoint: Vec::new(),
    };
    (from, to, edge)
}

fn body(id: String, regimes: &[OrbitRegime]) -> Body {
    let node = |&regime| Node {
        regime,
        alt_km: 0.0,
        apo_alt_km: None,
        hub: false,
        label: None,
        ascent_dv: None,
        descent_dv: None,
    };
    Body {
        name: id.clone(),
        id,
        parent: None,
        class: BodyClass::Asteroid,
        gm: 1.0,
        radius_km: 1.0,
        orbit: None,
        composition: Composition::Rocky,
        atmosphere: Atmosphere::Airless,
        aerocapture: false,
        homeworld: false,
        discovered: None,
        nodes: regimes.iter().map(node).collect(),
    }
}
