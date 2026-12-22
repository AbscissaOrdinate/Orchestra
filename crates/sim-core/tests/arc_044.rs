//! ARC-044: `Lazy` breakdowns rebuilt on query equal what inline storage would have held.
//! Runs only with the test-only feature that stores every `Lazy` breakdown inline:
//! `cargo test -p sim-core --features lazy-inline --test arc_044` (a CI step).
#![cfg(feature = "lazy-inline")]
use sim_core::subsystems::StubUnit;
use sim_core::*;
use std::collections::BTreeSet;
use std::path::Path;

/// 300 stub units in a high-fidelity polity; 25 ticks (0–24) so ticks 1, 12 and 24 exist. With
/// the default ring 12 / autosave 12, the three ticks resolve from the scenario start, an
/// autosave and the ring, so every replay path is covered.
#[test]
fn arc_044_lazy_replay_equals_inline() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/content");
    let mut world = worldgen(&Content::load(&root, "test").unwrap(), 42).unwrap();
    let high = world
        .polities
        .iter()
        .find(|p| p.tier == Tier::High)
        .unwrap()
        .id;
    world.force[high.index()].units = (0..300)
        .map(|i| StubUnit {
            id: UnitId(i),
            strength: Lazy::init(Breakdown::sum(vec![Term {
                label: "start".into(),
                value: 1.0 - f64::from(i % 50) / 100.0,
                link: None,
            }])),
        })
        .collect();
    let mut hist = History::new(world, HistoryConfig::default()).unwrap();
    let mut stored = Vec::new();
    for t in 0..25 {
        hist.step(&[]).unwrap();
        if [1, 12, 24].contains(&t) {
            stored.push((t, hist.current().clone()));
        }
    }
    let sources: Vec<Source> = stored
        .iter()
        .map(|(t, _)| hist.source(Tick(*t)).unwrap())
        .collect();
    assert_eq!(sources, [Source::Start, Source::Autosave, Source::Ring]);

    for (t, world) in &stored {
        let units = &world.force[high.index()].units;
        assert_eq!(units.len(), 300);
        let keys: BTreeSet<VarKey> = units.iter().map(StubUnit::strength_key).collect();
        let rebuilt = explain_many(&hist, &keys, Tick(*t)).unwrap();
        assert_eq!(rebuilt.len(), 300);
        // The single-key API named by the criterion agrees with the batched replay.
        assert_eq!(
            explain_at(&hist, &rebuilt[0].0, Tick(*t)).unwrap(),
            rebuilt[0].1
        );
        for ((key, b), unit) in rebuilt.iter().zip(units) {
            assert_eq!(*key, unit.strength_key());
            let inline = unit.strength.why().unwrap();
            assert_eq!(
                postcard::to_stdvec(b).unwrap(),
                postcard::to_stdvec(inline).unwrap(),
                "{key:?} @ {t}"
            );
            assert_eq!(b.total.to_bits(), unit.strength.get().to_bits());
            let sum: f64 = b.terms.iter().map(|t| t.value).sum();
            assert!((sum - b.total).abs() <= 1e-9 * b.total.abs().max(1.0));
        }
    }
}
