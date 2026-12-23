//! World generation from loaded content (M4b subset). Every entity gets a dense index after
//! sorting by string ID (§3.6), so file order and entry order never matter.
use crate::belief::{BeliefBlock, SubjectRange};
use crate::content::space::node_id;
use crate::content::{Content, ContentError};
use crate::graph::Graph;
use crate::ids::{BodyId, PolityId, Tick};
use crate::rng::{WorldgenKey, WorldgenRng};
use crate::state::{
    Aggregates, Body, Polity, Region, RegionEdge, Sol, SolNode, Tier, Transfer, Truth, World,
    WorldHeader, YearMonth,
};
use crate::subsystems::{econ, force, holds_range, resources, rnd};
use rand::RngExt;
use std::borrow::Cow;
use std::collections::BTreeMap;
use std::path::PathBuf;

/// A world with no player polity: the High set is the first `ai_high` entries of `default_high`.
pub fn worldgen(content: &Content, seed: u64) -> Result<World, ContentError> {
    worldgen_for(content, seed, None)
}

/// A world for `player` (WLD-005): the player's polity starts High, and so does each of the first
/// `Content::ai_high()` entries of `default_high` other than the player (WS-08a D13, ARC-056). The
/// choice is recorded in `header.player` (inside the state hash), so a replay from seed and scenario
/// rebuilds the same tiers (`Save::start_world`).
pub fn worldgen_for(
    content: &Content,
    seed: u64,
    player: Option<PolityId>,
) -> Result<World, ContentError> {
    if player.is_some_and(|p| p.index() >= content.polities.len()) {
        return Err(ContentError::one(format!(
            "player {player:?} is not one of the {} polities",
            content.polities.len()
        )));
    }
    let mut polities: Vec<_> = content.polities.iter().collect();
    polities.sort_by(|a, b| a.id.cmp(&b.id));
    let player_id = player.and_then(|p| polities.get(p.index())).map(|p| &p.id);
    let ai_high: Vec<&String> = content
        .setting
        .default_high
        .iter()
        .filter(|id| Some(*id) != player_id)
        .take(usize::from(content.ai_high()))
        .collect();
    let polities: Vec<Polity> = polities
        .iter()
        .enumerate()
        .map(|(i, p)| Polity {
            id: PolityId(i as u16),
            content_id: p.id.clone(),
            alive: true,
            kind: p.kind,
            tier: if ai_high.contains(&&p.id) || player == Some(PolityId(i as u16)) {
                Tier::High
            } else {
                Tier::Macro
            },
            agg: Aggregates::default(),
        })
        .collect();

    let ranges = subject_ranges(content);
    let beliefs = polities
        .iter()
        .map(|p| initial_beliefs(&ranges, p.tier))
        .collect();

    let header = WorldHeader {
        seed,
        scenario: content.scenario.id.clone(),
        content_hash: content.hash,
        tick: Tick(0),
        start: year_month(content.scenario.start),
        end: year_month(content.scenario.end),
        player,
        delegation: Default::default(),
        subject_ranges: ranges,
    };
    let truth = Truth {
        tech: tech_truth(content, &mut WorldgenRng::new(seed)),
    };
    Ok(World::new(
        header,
        truth,
        region_graph(content)?,
        sol(content)?,
        polities,
        beliefs,
    ))
}

/// Per tech (sorted by ID, so index = `TechIdx`): viability, perf, cost, each one uniform draw
/// from the `"rnd"` worldgen stream keyed by (tech ID, k). A [D] placeholder until WS-05 defines
/// the priors; keying by (tag, ID) keeps every tech's truth independent of the rest of the
/// content and of other subsystems' truth (ARC-034).
fn tech_truth(content: &Content, rng: &mut WorldgenRng) -> Vec<[f64; 3]> {
    content
        .tech_ids
        .iter()
        .map(|id| {
            std::array::from_fn(|k| {
                rng.stream(WorldgenKey {
                    tag: "rnd",
                    id,
                    purpose: k as u32,
                })
                .random::<f64>()
            })
        })
        .collect()
}

/// A scenario date; `validate` has checked that the month is 1..=12.
fn year_month((year, month): (i32, u32)) -> YearMonth {
    YearMonth {
        year,
        month: month as u8,
    }
}

/// Fixed order (§3.2): WS-03 structural, WS-05 tech, WS-05 repeatable, WS-08b deposits, WS-11
/// intel. Contiguous from 0.
fn subject_ranges(content: &Content) -> Vec<SubjectRange> {
    let lens = [
        (econ::RANGE, econ::subject_count(content)),
        (rnd::TECH_RANGE, rnd::subject_count(content)),
        (rnd::REPEATABLE_RANGE, rnd::repeatable_count(content)),
        (resources::RANGE, resources::subject_count(content)),
        (force::RANGE, force::subject_count(content)),
    ];
    let mut start = 0;
    lens.into_iter()
        .map(|(owner, len)| {
            let r = SubjectRange {
                owner: Cow::Borrowed(owner),
                start,
                len,
            };
            start += len;
            r
        })
        .collect()
}

/// Every held subject starts unknown (`None`); a macro polity omits the WS-05 and WS-11 ranges.
/// The test stubs may supply start priors instead (`stubs::initial_prior`).
fn initial_beliefs(ranges: &[SubjectRange], tier: Tier) -> BeliefBlock {
    let slices = ranges
        .iter()
        .map(|r| {
            let held = holds_range(&r.owner, tier);
            #[cfg(any(test, feature = "stubs"))]
            let prior = crate::stubs::initial_prior(r);
            #[cfg(not(any(test, feature = "stubs")))]
            let prior: Option<crate::belief::Belief> = None;
            held.then(|| vec![prior; r.len as usize])
        })
        .collect();
    BeliefBlock::new(ranges, slices)
}

/// Map regions sorted by ID; each listed edge is added in both directions.
fn region_graph(content: &Content) -> Result<Graph<Region, RegionEdge>, ContentError> {
    let file = PathBuf::from(format!("maps/{}/edges.ron", content.scenario.map));
    let ids = sorted_ids(content.regions.iter().map(|r| r.id.as_str()));
    let nodes = ids
        .keys()
        .map(|id| Region {
            content_id: id.to_string(),
        })
        .collect();
    let mut edges = Vec::new();
    for (a, b, e) in &content.edges {
        let (a, b) = (lookup(&ids, a, &file)?, lookup(&ids, b, &file)?);
        let edge = RegionEdge {
            kind: e.kind,
            cost: e.cost,
        };
        edges.push((b, a, edge.clone()));
        edges.push((a, b, edge));
    }
    Ok(Graph::new(nodes, edges))
}

/// Bodies and nodes sorted by ID. Node ID = `node.<body stem>.<regime>[_<label>]` (WS-08b §3.2).
/// Edges: `transfers.ron` only, both directions unless `one_way`.
fn sol(content: &Content) -> Result<Sol, ContentError> {
    let file = PathBuf::from("maps/sol/transfers.ron");
    let body_ids = sorted_ids(content.bodies.iter().map(|b| b.id.as_str()));
    let mut nodes: Vec<SolNode> = content
        .bodies
        .iter()
        .flat_map(|b| {
            let body = BodyId(body_ids[b.id.as_str()]);
            b.nodes.iter().map(move |n| SolNode {
                content_id: node_id(&b.id, n),
                body,
                regime: n.regime,
            })
        })
        .collect();
    nodes.sort_by(|a, b| a.content_id.cmp(&b.content_id));
    let node_ids = sorted_ids(nodes.iter().map(|n| n.content_id.as_str()));
    let mut edges = Vec::new();
    for t in &content.transfers {
        let (a, b) = (
            lookup(&node_ids, &t.from, &file)?,
            lookup(&node_ids, &t.to, &file)?,
        );
        let transfer = Transfer {
            dv: t.dv,
            months: t.months,
        };
        if !t.one_way {
            edges.push((b, a, transfer.clone()));
        }
        edges.push((a, b, transfer));
    }
    let bodies = body_ids
        .keys()
        .map(|id| Body {
            content_id: id.to_string(),
        })
        .collect();
    Ok(Sol {
        bodies,
        graph: Graph::new(nodes, edges),
    })
}

/// String ID → dense index, in sorted order.
fn sorted_ids<'a>(ids: impl Iterator<Item = &'a str>) -> BTreeMap<&'a str, u16> {
    let mut map: BTreeMap<&str, u16> = ids.map(|id| (id, 0)).collect();
    for (i, v) in map.values_mut().enumerate() {
        *v = i as u16;
    }
    map
}

fn lookup(
    ids: &BTreeMap<&str, u16>,
    id: &str,
    file: &std::path::Path,
) -> Result<u16, ContentError> {
    ids.get(id)
        .copied()
        .ok_or_else(|| ContentError::one(format!("{}: unknown ID {id}", file.display())))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::Path;

    /// ARC-016(b): a macro polity stores no slice for the WS-05 and WS-11 ranges and holds the
    /// WS-03 and WS-08b ones; a high-fidelity polity holds all five.
    #[test]
    fn arc_016b_macro_stores_no_tech_slice() {
        // The scenario ID is read from the content, not written here (ARC-010 grep).
        let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/content");
        let files = std::fs::read_dir(root.join("scenarios")).unwrap();
        let scenario = files.map(|e| e.unwrap().path()).min().unwrap();
        let id = scenario.file_stem().unwrap().to_str().unwrap();
        let world = worldgen(&Content::load(&root, id).unwrap(), 1).unwrap();
        let ranges = &world.header.subject_ranges;
        let held = |name: &str| ranges.iter().position(|r| r.owner == name).unwrap();
        for (p, b) in world.polities.iter().zip(world.beliefs()) {
            let high = p.tier == Tier::High;
            for omitted in [rnd::TECH_RANGE, rnd::REPEATABLE_RANGE, force::RANGE] {
                assert_eq!(b.holds(held(omitted)), high, "{} {omitted}", p.content_id);
            }
            for kept in [econ::RANGE, resources::RANGE] {
                assert!(b.holds(held(kept)), "{} {kept}", p.content_id);
            }
        }
        assert!(world.polities.iter().any(|p| p.tier == Tier::Macro));
    }
}
