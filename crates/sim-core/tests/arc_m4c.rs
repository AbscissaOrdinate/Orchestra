//! M4c acceptance tests: WS-02 ARC-030–034 (RNG) and ARC-040–046 (explainability). ARC-044 is
//! in `arc_044.rs` (feature `lazy-inline`); ARC-030's grep is `ci/arc_030_seedable_rng.sh`; the
//! ARC-040 `compile_fail` tests are doc tests on `Tracked` and `Lazy`.
//! Determinism comparisons are same-platform (WS-02 §7).
use rand::{Rng, RngExt};
use rand_chacha::ChaCha8Rng;
use rand_chacha::rand_core::SeedableRng;
use rand_distr::{Distribution, LogNormal};
use serde::Serialize;
use sim_core::subsystems::StubUnit;
use sim_core::*;
use std::borrow::Cow;
use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};

// ── helpers ─────────────────────────────────────────────────────────────────

fn content_root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/content")
}

fn load(root: &Path, seed: u64) -> (Content, World) {
    let content = Content::load(root, "test").unwrap();
    let world = worldgen(&content, seed).unwrap();
    (content, world)
}

fn hash<T: Serialize + ?Sized>(v: &T) -> blake3::Hash {
    blake3::hash(&postcard::to_stdvec(v).unwrap())
}

fn term(label: &'static str, value: f64) -> Term {
    Term {
        label: label.into(),
        value,
        link: None,
    }
}

/// `n` stub units with strengths in (0.5, 1], ids from `first`.
fn units(first: u32, n: u32) -> Vec<StubUnit> {
    (0..n)
        .map(|i| StubUnit {
            id: UnitId(first + i),
            strength: Lazy::init(Breakdown::sum(vec![term(
                "start",
                1.0 - f64::from(i % 50) / 100.0,
            )])),
        })
        .collect()
}

/// Test world with `n` stub units in each high-fidelity polity.
fn world_with_units(n: u32) -> World {
    let (_, mut world) = load(&content_root(), 42);
    let high: Vec<usize> = (world.polities.iter())
        .filter(|p| p.tier == Tier::High)
        .map(|p| p.id.index())
        .collect();
    for (k, &i) in high.iter().enumerate() {
        world.force[i].units = units(1 + k as u32 * n, n);
    }
    world
}

fn assert_sums(key: &VarKey, b: &Breakdown) {
    let sum: f64 = b.terms.iter().map(|t| t.value).sum();
    let tol = 1e-9 * b.total.abs().max(1.0);
    assert!((sum - b.total).abs() <= tol, "{key:?}: Σ {sum} ≠ {b:?}");
}

fn bytes(b: &Breakdown) -> Vec<u8> {
    postcard::to_stdvec(b).unwrap()
}

fn copy_dir(src: &Path, dst: &Path) {
    std::fs::create_dir_all(dst).unwrap();
    for e in std::fs::read_dir(src).unwrap() {
        let path = e.unwrap().path();
        let to = dst.join(path.file_name().unwrap());
        if path.is_dir() {
            copy_dir(&path, &to);
        } else {
            std::fs::copy(&path, &to).unwrap();
        }
    }
}

// ── ARC-031 ─────────────────────────────────────────────────────────────────

/// ARC-031: golden values of the pinned RNG crates and the §3.4 stream derivation. The `u64` and
/// uniform `f64` values are platform-independent; `LogNormal` uses `exp`, so it is exact on
/// x86-64 Linux (CI) and checked to 1e-12 relative elsewhere.
#[test]
fn arc_031_rng_golden() {
    let mut r = ChaCha8Rng::seed_from_u64(42);
    let first: [u64; 3] = std::array::from_fn(|_| r.next_u64());
    assert_eq!(
        first,
        [
            12578764544318200737,
            17529487244874322312,
            7886285670807131020
        ]
    );

    let x: f64 = LogNormal::new(0.0, 0.5)
        .unwrap()
        .sample(&mut ChaCha8Rng::seed_from_u64(42));
    let golden = 1.2699666231939588_f64;
    if cfg!(all(target_arch = "x86_64", target_os = "linux")) {
        assert_eq!(x.to_bits(), golden.to_bits(), "{x}");
    } else {
        assert!((x - golden).abs() <= 1e-12 * golden, "{x}");
    }

    let mut s = RngFactory::new(42, Tick(0)).stream(StreamKey {
        tag: "eco",
        entity: 3,
        purpose: 0,
    });
    assert_eq!(s.next_u64(), 16460933805651989612);
    assert_eq!(
        s.random::<f64>().to_bits(),
        0.9772430632731485_f64.to_bits()
    );

    // Worldgen streams (§3.4, v1.4): the tag is part of the key.
    let mut w = WorldgenRng::new(42);
    let key = WorldgenKey {
        tag: "rnd",
        id: "tech.x.g1",
        purpose: 0,
    };
    let mut s = w.stream(key);
    assert_eq!(s.next_u64(), 3836930447119007349);
    assert_eq!(
        s.random::<f64>().to_bits(),
        0.22075548803030975_f64.to_bits()
    );
    let mut s = w.stream(WorldgenKey { tag: "gov", ..key });
    assert_eq!(s.next_u64(), 17605137790745200010);
}

// ── ARC-032 ─────────────────────────────────────────────────────────────────

/// ARC-032: an extra stub subsystem drawing 1,000 values in R2 leaves every other subsystem's
/// output bit-identical at every tick (the whole world, minus that stub's own output).
#[test]
fn arc_032_extra_draws_leave_others_identical() {
    let mut plain = world_with_units(4);
    let mut extra = plain.clone();
    extra.stub.knobs.burn = true;
    for _ in 0..24 {
        step(&mut plain, &[]);
        step(&mut extra, &[]);
        assert!(extra.stub.burned > 0.0);
        let mut others = extra.clone();
        others.stub.burned = 0.0;
        assert_eq!(hash(&others), hash(&plain), "tick {:?}", plain.header.tick);
    }
}

// ── ARC-033 ─────────────────────────────────────────────────────────────────

/// ARC-033: requesting the same stream key twice in one tick panics (debug and test builds);
/// other keys, and the same key in another tick, don't.
#[test]
fn arc_033_duplicate_key_panics() {
    let key = StreamKey {
        tag: "eco",
        entity: 3,
        purpose: 0,
    };
    let mut f = RngFactory::new(42, Tick(5));
    f.stream(key);
    f.stream(StreamKey { purpose: 1, ..key });
    f.stream(StreamKey { entity: 4, ..key });
    f.stream(StreamKey { tag: "gov", ..key });
    RngFactory::new(42, Tick(6)).stream(key);
    let err = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| f.stream(key))).unwrap_err();
    let msg = err.downcast_ref::<String>().unwrap();
    assert!(msg.contains("requested twice in tick 5"), "{msg}");
}

/// ARC-033 / §3.4: streams differ by tick, and worldgen streams by content ID.
#[test]
fn arc_033_streams_keyed_by_tick_and_id() {
    let key = StreamKey {
        tag: "eco",
        entity: 3,
        purpose: 0,
    };
    let a = RngFactory::new(42, Tick(0)).stream(key).next_u64();
    let b = RngFactory::new(42, Tick(1)).stream(key).next_u64();
    assert_ne!(a, b);
    let draw = |id: &str| {
        WorldgenRng::new(42)
            .stream(WorldgenKey {
                tag: "rnd",
                id,
                purpose: 0,
            })
            .next_u64()
    };
    assert_ne!(draw("a"), draw("b"));
    assert_eq!(draw("a"), draw("a"));
}

// ── ARC-034 ─────────────────────────────────────────────────────────────────

fn truth_by_id(content: &Content, world: &World) -> BTreeMap<String, [u64; 3]> {
    let mut ids = content.tech_ids.clone();
    ids.sort();
    assert_eq!(ids.len(), world.truth().tech.len());
    ids.into_iter()
        .zip(&world.truth().tech)
        .map(|(id, t)| (id, t.map(f64::to_bits)))
        .collect()
}

/// ARC-034: adding an unrelated tech to the test content leaves every existing tech's sampled
/// truth bit-identical; truth depends on the seed.
#[test]
fn arc_034_added_tech_leaves_truth_identical() {
    let (content, world) = load(&content_root(), 42);
    let before = truth_by_id(&content, &world);

    let dir = Path::new(env!("CARGO_TARGET_TMPDIR")).join("arc_034");
    let _ = std::fs::remove_dir_all(&dir);
    copy_dir(&content_root(), &dir);
    let lines = std::fs::read_dir(dir.join("core/rnd/lines"))
        .unwrap()
        .map(|e| e.unwrap().path())
        .min()
        .unwrap();
    let text = std::fs::read_to_string(&lines).unwrap();
    let added = "    Tech(id: \"tech.arc_034_added\", domain: \"dom.arc_034\"),\n]";
    std::fs::write(
        &lines,
        text.trim_end().strip_suffix(']').unwrap().to_string() + added,
    )
    .unwrap();
    let (content2, world2) = load(&dir, 42);
    let after = truth_by_id(&content2, &world2);

    assert_eq!(after.len(), before.len() + 1);
    assert!(after.contains_key("tech.arc_034_added"));
    for (id, t) in &before {
        assert_eq!(after.get(id), Some(t), "{id}");
    }
    // Sampled, not constant, and seed-dependent.
    let values: BTreeSet<u64> = before.values().flatten().copied().collect();
    assert_eq!(values.len(), 3 * before.len());
    let (_, other_seed) = load(&content_root(), 43);
    assert_ne!(truth_by_id(&content, &other_seed), before);
}

// ── ARC-041 ─────────────────────────────────────────────────────────────────

/// ARC-041: after a 120-tick stub run, every `VarKey` from `list_vars` sums to its total within
/// 1e-9·max(1, |total|). `Tracked` keys are read inline; every `Lazy` key is captured in one
/// replay of the final tick.
#[test]
fn arc_041_all_vars_sum_after_120_ticks() {
    let mut hist = History::new(world_with_units(5), HistoryConfig::default()).unwrap();
    for _ in 0..120 {
        hist.step(&[]).unwrap();
    }
    let world = hist.current();
    let (mut tracked, mut lazy) = (0, BTreeSet::new());
    for key in list_vars(world) {
        match explain(world, &key) {
            Some(b) => {
                assert_sums(&key, b);
                tracked += 1;
            }
            None => {
                lazy.insert(key);
            }
        }
    }
    assert_eq!(
        tracked,
        3 * 8,
        "3 polities × (7 aggregates + the trace stub)"
    );
    assert_eq!(lazy.len(), 10);
    let found = explain_many(&hist, &lazy, Tick(119)).unwrap();
    assert_eq!(found.len(), lazy.len());
    for (key, b) in &found {
        assert_sums(key, b);
    }
}

/// ARC-041: `Breakdown::sum` edge cases.
#[test]
fn arc_041_sum_edge_cases() {
    let empty = Breakdown::sum(vec![]);
    assert_eq!((empty.total, empty.terms.len()), (0.0, 0));
    let one = Breakdown::sum(vec![term("a", -2.5)]);
    assert_eq!(one.total, -2.5);
    let many = Breakdown::sum(vec![term("a", 0.1), term("b", 0.2), term("c", -0.3)]);
    assert_sums(&list_key(), &many);
}

fn list_key() -> VarKey {
    VarKey {
        owner: Owner::World,
        block: "test".into(),
        field: "x".into(),
    }
}

/// ARC-041: `Breakdown::product` edge cases: factor = 1, base = 0, a single factor, factors whose
/// logs cancel, and the non-positive factor error.
#[test]
fn arc_041_product_edge_cases() {
    let f = |l: &'static str, v: f64| (Cow::Borrowed(l), v);
    let k = list_key();

    let b = Breakdown::product("base", 10.0, &[f("a", 1.0), f("b", 2.0)]).unwrap();
    assert_eq!(b.total, 20.0);
    assert_eq!(b.terms[0].label, "base");
    assert_eq!(b.terms[0].value, 10.0);
    assert_eq!(b.terms[1].value, 0.0, "factor = 1 contributes nothing");
    assert_eq!(b.terms[2].value, 10.0);
    assert_sums(&k, &b);

    let b = Breakdown::product("base", 0.0, &[f("a", 3.0), f("b", 0.5)]).unwrap();
    assert_eq!(b.total, 0.0);
    assert!(b.terms.iter().all(|t| t.value == 0.0));

    let b = Breakdown::product("base", 4.0, &[f("a", 1.5)]).unwrap();
    assert_eq!((b.total, b.terms[1].value), (6.0, 2.0));

    let b = Breakdown::product("base", 4.0, &[f("a", 2.0), f("b", 0.5)]).unwrap();
    assert_eq!(b.total, 4.0, "Σ ln f = 0 → total = base");
    assert!(b.terms[1..].iter().all(|t| t.value == 0.0));

    let b = Breakdown::product("base", 7.3, &[f("a", 1.1), f("b", 0.8), f("c", 2.9)]).unwrap();
    assert!((b.total - 7.3 * 1.1 * 0.8 * 2.9).abs() < 1e-12);
    assert_sums(&k, &b);
    // Shares follow ln f: a and c raise, b lowers.
    assert!(b.terms[1].value > 0.0 && b.terms[2].value < 0.0 && b.terms[3].value > 0.0);

    let b = Breakdown::product("base", 3.0, &[]).unwrap();
    assert_eq!((b.total, b.terms.len()), (3.0, 1));

    for bad in [0.0, -1.0, f64::NAN] {
        assert!(matches!(
            Breakdown::product("base", 1.0, &[f("a", 2.0), f("b", bad)]),
            Err(BreakdownError::NonPositiveFactor { label, .. }) if label == "b"
        ));
    }
}

/// ARC-041: `Breakdown::stock` edge cases: the first term is "previous"; no flows; base 0.
#[test]
fn arc_041_stock_edge_cases() {
    let b = Breakdown::stock(5.0, vec![]);
    assert_eq!((b.total, b.terms.len()), (5.0, 1));
    assert_eq!(b.terms[0].label, "previous");
    let b = Breakdown::stock(0.0, vec![term("in", 2.0), term("out", -0.5)]);
    assert_eq!(b.total, 1.5);
    assert_eq!(b.terms[0].value, 0.0);
    assert_sums(&list_key(), &b);
}

// ── ARC-042 ─────────────────────────────────────────────────────────────────

/// ARC-042: `list_vars` lists every `Tracked` and `Lazy` variable; each `Tracked` key returns
/// `Some` from `explain`, each `Lazy` key `Ok` from `explain_at(current tick)` from the in-memory
/// ring (no disk).
#[test]
fn arc_042_every_var_explainable_now() {
    let mut hist = History::new(world_with_units(3), HistoryConfig::default()).unwrap();
    for _ in 0..5 {
        hist.step(&[]).unwrap();
    }
    let world = hist.current();
    let now = hist.current_tick().unwrap();
    assert_eq!(hist.source(now), Ok(Source::Ring));
    let keys = list_vars(world);
    let mut expected: BTreeSet<VarKey> = world
        .polities
        .iter()
        .flat_map(|p| {
            [
                "gdp",
                "population",
                "military_power",
                "orbital_assets",
                "gdp_official",
                "gov_debt",
                "treasury",
            ]
            .map(|f| VarKey {
                owner: Owner::Polity(p.id),
                block: "agg".into(),
                field: f.into(),
            })
            .into_iter()
            .chain([VarKey {
                owner: Owner::Polity(p.id),
                block: "stub".into(),
                field: "x".into(),
            }])
        })
        .collect();
    expected.extend(
        world
            .force
            .iter()
            .flat_map(|b| b.units.iter().map(StubUnit::strength_key)),
    );
    assert_eq!(keys.iter().cloned().collect::<BTreeSet<_>>(), expected);
    assert_eq!(keys.len(), expected.len(), "no duplicates");
    for key in &keys {
        if matches!(key.owner, Owner::Unit(_)) {
            assert!(explain(world, key).is_none());
            assert!(explain_at(&hist, key, now).is_ok(), "{key:?}");
        } else {
            assert!(explain(world, key).is_some(), "{key:?}");
        }
    }
    // An unknown key is an error, not a panic.
    let unknown = VarKey {
        owner: Owner::Unit(UnitId(9999)),
        block: "force".into(),
        field: "strength".into(),
    };
    assert_eq!(
        explain_at(&hist, &unknown, now),
        Err(ExplainError::UnknownVar(unknown))
    );
    assert!(matches!(
        explain_at(&hist, &keys[0], Tick(5)),
        Err(ExplainError::FutureTick { .. })
    ));
}

// ── ARC-043 ─────────────────────────────────────────────────────────────────

/// ARC-043: ring 12, autosave every 12, 3 kept, a user save at tick 2; after 60 ticks,
/// `explain_at` for ticks 55 (ring), 30 (autosave), 5 (user save) and 1 (scenario start) equals,
/// bit-for-bit, the breakdown captured live at that tick, for every variable.
#[test]
fn arc_043_explain_at_resolution_order() {
    let start = world_with_units(3);
    let config = HistoryConfig {
        ring: 12,
        autosave_every: 12,
        autosaves_kept: 3,
    };
    let mut hist = History::new(start.clone(), config).unwrap();
    let mut live = start;
    let lazy: BTreeSet<VarKey> = live
        .force
        .iter()
        .flat_map(|b| b.units.iter().map(StubUnit::strength_key))
        .collect();
    // Live capture: tick → key → breakdown bytes.
    let mut captured: Vec<BTreeMap<VarKey, Vec<u8>>> = Vec::new();
    for t in 0..60 {
        if t == 2 {
            hist.user_save();
        }
        hist.step(&[]).unwrap();
        let mut at: BTreeMap<_, _> = step_capture(&mut live, &[], &lazy)
            .into_iter()
            .map(|(k, b)| (k, bytes(&b)))
            .collect();
        for key in list_vars(&live) {
            if let Some(b) = explain(&live, &key) {
                at.insert(key, bytes(b));
            }
        }
        assert_eq!(hash(&live), hash(hist.current()), "tick {t}");
        captured.push(at);
    }
    assert_eq!(hist.autosave_ticks(), [Tick(24), Tick(36), Tick(48)]);
    assert_eq!(hist.user_save_ticks(), [Tick(2)]);

    let keys: BTreeSet<VarKey> = captured[0].keys().cloned().collect();
    // 7 aggregates and the trace stub per polity, plus 6 units.
    assert_eq!(keys.len(), 3 * 8 + 6);
    for (tick, source) in [
        (55, Source::Ring),
        (30, Source::Autosave),
        (5, Source::UserSave),
        (1, Source::Start),
    ] {
        assert_eq!(hist.source(Tick(tick)), Ok(source), "tick {tick}");
        for key in &keys {
            let b = explain_at(&hist, key, Tick(tick)).unwrap();
            assert_eq!(bytes(&b), captured[tick as usize][key], "{key:?} @ {tick}");
        }
        let many = explain_many(&hist, &keys, Tick(tick)).unwrap();
        for (key, b) in many {
            assert_eq!(bytes(&b), captured[tick as usize][&key], "{key:?} @ {tick}");
        }
    }
}

// ── ARC-045 ─────────────────────────────────────────────────────────────────

/// ARC-045: change on hand-built breakdowns. Terms match by (label, link): matched terms give
/// the difference, added terms count from 0, removed terms go to minus their value, and a term
/// whose link differs is unmatched. `total` is the value difference and the terms sum to it.
#[test]
fn arc_045_change_matched_added_removed() {
    let link = |f: &'static str| {
        Some(VarKey {
            owner: Owner::World,
            block: "b".into(),
            field: f.into(),
        })
    };
    let prev = Breakdown::sum(vec![
        term("same", 1.0),
        Term {
            label: "linked".into(),
            value: 2.0,
            link: link("x"),
        },
        term("gone", 0.7),
    ]);
    let cur = Breakdown::sum(vec![
        term("same", 1.5),
        Term {
            label: "linked".into(),
            value: 3.0,
            link: link("y"),
        },
        term("new", -4.0),
    ]);
    let d = Breakdown::change(&prev, &cur);
    let got: Vec<(&str, Option<&str>, f64)> = d
        .terms
        .iter()
        .map(|t| {
            (
                t.label.as_ref(),
                t.link.as_ref().map(|l| l.field.as_ref()),
                t.value,
            )
        })
        .collect();
    assert_eq!(
        got,
        [
            ("same", None, 0.5),
            ("linked", Some("y"), 3.0),
            ("new", None, -4.0),
            ("linked", Some("x"), -2.0),
            ("gone", None, -0.7),
        ]
    );
    assert_eq!(d.total, cur.total - prev.total);
    assert_sums(&list_key(), &d);
    // Identical breakdowns: zero change.
    let z = Breakdown::change(&cur, &cur);
    assert!(z.total == 0.0 && z.terms.iter().all(|t| t.value == 0.0));
}

/// ARC-045: `explain_change` over `History` for a `Lazy` and a `Tracked` variable: `total`
/// equals the value difference between the two ticks.
#[test]
fn arc_045_explain_change_over_history() {
    let mut hist = History::new(world_with_units(2), HistoryConfig::default()).unwrap();
    let mut values = Vec::new();
    for _ in 0..8 {
        hist.step(&[]).unwrap();
        let w = hist.current();
        values.push((w.force[0].units[0].strength.get(), w.stub.x[0].get()));
    }
    let world = hist.current();
    let unit = world.force[0].units[0].strength_key();
    let x = VarKey {
        owner: Owner::Polity(PolityId(0)),
        block: "stub".into(),
        field: "x".into(),
    };
    for tick in [3, 7] {
        let d = explain_change(&hist, &unit, Tick(tick)).unwrap();
        assert_eq!(
            d.total,
            values[tick as usize].0 - values[tick as usize - 1].0
        );
        assert_sums(&unit, &d);
        let d = explain_change(&hist, &x, Tick(tick)).unwrap();
        assert_eq!(
            d.total,
            values[tick as usize].1 - values[tick as usize - 1].1
        );
        assert_sums(&x, &d);
    }
    assert_eq!(
        explain_change(&hist, &x, Tick(0)),
        Err(ExplainError::NoPreviousTick)
    );
}

// ── ARC-046 ─────────────────────────────────────────────────────────────────

/// ARC-046(a): `ring` and `autosave_every` accept exactly {1, 2, 3, 6, 12, 18, 24}.
#[test]
fn arc_046a_config_values() {
    let allowed = [1, 2, 3, 6, 12, 18, 24];
    for v in 0..=u8::MAX {
        let ring = HistoryConfig {
            ring: v,
            ..HistoryConfig::default()
        };
        let every = HistoryConfig {
            autosave_every: v,
            ..HistoryConfig::default()
        };
        assert_eq!(ring.validate().is_ok(), allowed.contains(&v), "ring {v}");
        assert_eq!(every.validate().is_ok(), allowed.contains(&v), "every {v}");
    }
    assert_eq!(HistoryConfig::default().validate(), Ok(()));
    // §3.5 fixes `autosaves_kept` at 3 (POAM #80).
    for kept in (0..=u8::MAX).filter(|&k| k != 3) {
        let c = HistoryConfig {
            autosaves_kept: kept,
            ..HistoryConfig::default()
        };
        assert_eq!(c.validate(), Err(HistoryError::AutosavesKept(kept)));
    }
    let (_, world) = load(&content_root(), 1);
    let bad = HistoryConfig {
        ring: 5,
        ..HistoryConfig::default()
    };
    assert!(matches!(
        History::new(world, bad),
        Err(HistoryError::Ring(5))
    ));
}

/// ARC-046(b): state hashes at every tick are identical for ring = 1 and ring = 24 (and for
/// different autosave intervals).
#[test]
fn arc_046b_ring_does_not_change_hashes() {
    let start = world_with_units(3);
    let config = |ring, autosave_every| HistoryConfig {
        ring,
        autosave_every,
        autosaves_kept: 3,
    };
    let mut a = History::new(start.clone(), config(1, 1)).unwrap();
    let mut b = History::new(start, config(24, 24)).unwrap();
    for t in 0..60 {
        a.step(&[]).unwrap();
        b.step(&[]).unwrap();
        assert_eq!(hash(a.current()), hash(b.current()), "tick {t}");
    }
}

/// ARC-046(c): after 100 ticks with autosave every 6, exactly 3 autosaves exist (the newest) and
/// no user save was removed.
#[test]
fn arc_046c_three_autosaves_user_saves_kept() {
    let (_, world) = load(&content_root(), 7);
    let config = HistoryConfig {
        ring: 12,
        autosave_every: 6,
        autosaves_kept: 3,
    };
    let mut hist = History::new(world, config).unwrap();
    for t in 0..100 {
        if t == 3 || t == 50 {
            hist.user_save();
        }
        hist.step(&[]).unwrap();
    }
    assert_eq!(hist.autosave_ticks(), [Tick(84), Tick(90), Tick(96)]);
    assert_eq!(hist.user_save_ticks(), [Tick(3), Tick(50)]);
}
