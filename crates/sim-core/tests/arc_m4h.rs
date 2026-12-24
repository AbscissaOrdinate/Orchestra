//! M4h acceptance tests that need no bench load: WS-02 ARC-044 (`explain_many`, POAM #78) and
//! ARC-091 (the stage callback). The synthetic scenario's tests are in `arc_090.rs`.
use sim_core::subsystems::StubUnit;
use sim_core::*;
use std::collections::BTreeSet;
use std::path::Path;

/// The test world after `ticks` ticks, with `n` stub units in one polity; `set_twice` are the
/// units whose strength the stub sets a second time every tick.
fn history(n: u32, set_twice: &[UnitId], ticks: u32) -> History {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/content");
    let mut world = worldgen(&Content::load(&root, "test").unwrap(), 42).unwrap();
    let high = world.polities.iter().position(|p| p.tier == Tier::High);
    let start = Term {
        label: "start".into(),
        value: 0.7,
        link: None,
    };
    world.force[high.unwrap()].units = (0..n)
        .map(|i| StubUnit {
            id: UnitId(i),
            strength: Lazy::init(Breakdown::sum(vec![start.clone()])),
        })
        .collect();
    world.stub.knobs.set_twice = set_twice.to_vec();
    let mut hist = History::new(world, HistoryConfig::default()).unwrap();
    for _ in 0..ticks {
        hist.step(&[]).unwrap();
    }
    hist
}

fn units(hist: &History) -> impl Iterator<Item = &StubUnit> {
    hist.current().force.iter().flat_map(|b| &b.units)
}

/// ARC-044: a variable set twice in a tick is explained by its last breakdown, as inline storage
/// would hold it, for every key of a batch and for a single key.
#[test]
fn arc_044_last_set_wins() {
    let twice = [0, 3, 4, 11, 19].map(UnitId);
    let hist = history(20, &twice, 3);
    let tick = hist.current_tick().unwrap();
    let keys: BTreeSet<VarKey> = units(&hist).map(StubUnit::strength_key).collect();
    let found = explain_many(&hist, &keys, tick).unwrap();
    assert_eq!(found.len(), 20);
    for ((key, b), unit) in found.iter().zip(units(&hist)) {
        assert_eq!(*key, unit.strength_key());
        assert_eq!(b.total.to_bits(), unit.strength.get().to_bits(), "{key:?}");
        let last = b.terms.last().unwrap().label.as_ref();
        let expected = if twice.contains(&unit.id) {
            "second set"
        } else {
            "noise"
        };
        assert_eq!(last, expected, "{key:?}");
        assert_eq!(explain_at(&hist, key, tick).unwrap(), *b);
    }
}

/// ARC-044, POAM #78: one replay explains every unit variable at Core scale (6 × 300 units), in
/// key order, each with the committed value.
#[test]
fn arc_044_explain_many_all_unit_vars() {
    let hist = history(1800, &[], 2);
    let keys: BTreeSet<VarKey> = units(&hist).map(StubUnit::strength_key).collect();
    let found = explain_many(&hist, &keys, hist.current_tick().unwrap()).unwrap();
    assert!(found.iter().map(|(k, _)| k).eq(&keys));
    assert_eq!(found.len(), 1800);
    for ((_, b), unit) in found.iter().zip(units(&hist)) {
        assert_eq!(b.total.to_bits(), unit.strength.get().to_bits());
        let sum: f64 = b.terms.iter().map(|t| t.value).sum();
        assert!((sum - b.total).abs() <= 1e-9 * b.total.abs().max(1.0));
    }
}

/// ARC-091: the callback sees each stage once, in order, and doesn't change the tick.
#[test]
fn arc_091_observed_step_equals_step() {
    let start = history(5, &[], 0).current().clone();
    let (mut plain, mut observed) = (start.clone(), start);
    for _ in 0..12 {
        let mut stages = Vec::new();
        let report = step_observed(&mut observed, &[], &mut |s| stages.push(s));
        assert_eq!(report, step(&mut plain, &[]));
        assert_eq!(stages, STAGES);
        assert_eq!(state_hash(&observed), state_hash(&plain));
    }
}
