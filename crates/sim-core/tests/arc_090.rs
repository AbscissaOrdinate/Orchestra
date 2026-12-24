//! ARC-090: the synthetic bench scenario has the spec's counts and touches every tracked
//! variable. A CI step runs it in release, where `bench` builds leave out the debug checks:
//! `cargo test --release -p sim-core --features bench arc_09`.
#![cfg(feature = "bench")]
use sim_core::*;
use std::collections::BTreeSet;

/// The synthetic world after `ticks` ticks.
fn world(war: bool, ticks: u32) -> World {
    let mut world = synthetic::world(1, war);
    for _ in 0..ticks {
        step(&mut world, &[]);
    }
    world
}

fn split_vars(world: &World) -> (Vec<VarKey>, Vec<VarKey>) {
    let keys = list_vars(world).into_iter();
    keys.partition(|k| explain(world, k).is_some())
}

#[test]
fn arc_090_synthetic_world_matches_spec_counts() {
    for war in [false, true] {
        let w = world(war, 2);
        let player = w.header.player.unwrap();
        assert_eq!(w.polities[player.index()].tier, Tier::High);
        let high = w.polities.iter().filter(|p| p.tier == Tier::High);
        assert_eq!(
            high.filter(|p| p.id != player).count(),
            5,
            "AI high-fidelity"
        );
        assert_eq!(w.polities.len(), 55);
        assert_eq!(w.map.nodes.len(), 132);
        let sol = &w.sol;
        assert_eq!(sol.bodies.len(), 68);
        assert_eq!((sol.graph.nodes.len(), sol.graph.edges.len()), (89, 1934));
        let edges: BTreeSet<_> = sol.graph.edges.iter().map(|&(a, b, _)| (a, b)).collect();
        assert_eq!(edges.len(), 1934, "distinct edges");
        assert_eq!(w.truth().tech.len(), 300);

        // 300 units with 8 `Lazy` each: 6 polities, and 4 force-promoted macro ones in wartime.
        for (p, block) in w.polities.iter().zip(&w.force) {
            let promoted = war && w.stub.knobs.contacts.contains(&p.id);
            let detail = p.tier == Tier::High || promoted;
            assert_eq!(block.units.len(), if detail { 300 } else { 0 });
        }
        assert_eq!(w.stub.knobs.contacts.len(), if war { 4 } else { 0 });
        let (tracked, lazy) = split_vars(&w);
        assert_eq!(lazy.len(), (if war { 10 } else { 6 }) * 300 * 8);
        // ~3,200 polity-level and ~110 strategic-feed variables (P-02-K2).
        assert_eq!(tracked.len(), 3310);
        assert!(tracked.iter().all(|k| matches!(k.owner, Owner::Polity(_))));

        assert_eq!(w.observations.len(), 3000, "every observation was applied");
        assert_eq!(w.engagements.len(), if war { 70 } else { 0 });
    }
}

/// Every subject of every range a polity holds is known; a macro polity omits tech, repeatable
/// and intel (§3.2).
#[test]
fn arc_090_every_held_belief_subject_is_known() {
    let w = world(false, 1);
    let ranges = [
        ("eco.structural", 330, true),
        ("rnd.tech", 900, false),
        ("rnd.repeatable", 12, false),
        ("wld.deposits", 282, true),
        ("force.intel", 330, false),
    ];
    assert_eq!(w.header.subject_ranges.len(), ranges.len());
    for (range, (name, len, macro_holds)) in w.header.subject_ranges.iter().zip(ranges) {
        assert_eq!((range.owner.as_ref(), range.len), (name, len));
        for (p, beliefs) in w.polities.iter().zip(w.beliefs()) {
            let subjects = range.start..range.start + range.len;
            let known = subjects.filter(|&s| beliefs.get(SubjectIdx(s)).is_some());
            let held = p.tier == Tier::High || macro_holds;
            assert_eq!(known.count(), if held { len as usize } else { 0 }, "{name}");
        }
    }
}

/// Every `Tracked` gets a new breakdown and every `Lazy` a new value each tick, all finite and
/// explained by terms that sum to the value (ARC-041).
#[test]
fn arc_090_load_updates_every_tracked_var() {
    for war in [false, true] {
        let mut hist = History::new(world(war, 0), HistoryConfig::default()).unwrap();
        hist.step(&[]).unwrap();
        for _ in 0..2 {
            let before = hist.current().clone();
            hist.step(&[]).unwrap();
            let after = hist.current();
            let (tracked, lazy) = split_vars(after);
            for k in &tracked {
                assert_ne!(
                    explain(&before, k),
                    explain(after, k),
                    "{k:?} was not updated"
                );
            }
            let tick = hist.current_tick().unwrap();
            let lazy: BTreeSet<VarKey> = lazy.into_iter().collect();
            let rebuilt = explain_many(&hist, &lazy, tick).unwrap();
            assert_eq!(rebuilt.len(), lazy.len());
            let inline = tracked.iter().map(|k| (k, explain(after, k).unwrap()));
            for (k, b) in inline.chain(rebuilt.iter().map(|(k, b)| (k, b))) {
                let sum: f64 = b.terms.iter().map(|t| t.value).sum();
                assert!(
                    (sum - b.total).abs() <= 1e-9 * b.total.abs().max(1.0),
                    "{k:?}"
                );
            }
            // `Lazy` values: the breakdown's total is this tick's, its first term last tick's.
            for (k, b) in rebuilt.iter().step_by(97) {
                assert_eq!(explain::value(after, k), Some(b.total), "{k:?}");
                assert_eq!(explain::value(&before, k), Some(b.terms[0].value), "{k:?}");
                assert_ne!(b.total, b.terms[0].value, "{k:?} was not updated");
            }
        }
    }
}

#[test]
fn arc_090_snapshot_within_16_mb_peace_and_war() {
    for war in [false, true] {
        let w = world(war, 3);
        let (bytes, beliefs) = snapshot_size(&w);
        assert_eq!(bytes, postcard::to_stdvec(&w).unwrap().len());
        assert!(bytes <= 16_000_000, "war {war}: {bytes} bytes");
        // 55 × 612 + 6 × 1,242 known subjects at 75 bytes or a little more each.
        assert!((3_000_000..bytes).contains(&beliefs), "{beliefs} bytes");
    }
}
