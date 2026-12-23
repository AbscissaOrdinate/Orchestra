//! M4g: the WS-02 v1.5–v1.7 runtime contract on the stub subsystems (WS-02 §7): ARC-012, 017,
//! 027–029, 054, 055, 082 (player tier), 084, 110–112, the note stream (P-02-R7) and POAM #78's
//! disk half. Determinism comparisons are same-platform.
use sim_core::notify::STUB_KINDS;
use sim_core::stubs::Knobs;
use sim_core::subsystems::StubUnit;
use sim_core::subsystems::ai::ADVISE;
use sim_core::subsystems::dip::{DipState, RebelOp, Sighting};
use sim_core::*;
use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};

// ── helpers ─────────────────────────────────────────────────────────────────

const ALDER: PolityId = PolityId(0); // High; the player in most tests
const BIRCH: PolityId = PolityId(1); // High
const CEDAR: PolityId = PolityId(2); // Macro unless it is the player

fn content_root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/content")
}

fn content() -> Content {
    Content::load(&content_root(), "test").unwrap()
}

fn start(player: Option<PolityId>) -> World {
    worldgen_for(&content(), 11, player).unwrap()
}

fn with_knobs(player: Option<PolityId>, set: impl FnOnce(&mut Knobs)) -> World {
    let mut world = start(player);
    set(&mut world.stub.knobs);
    world
}

fn history(world: World) -> History {
    History::new(world, HistoryConfig::default()).unwrap()
}

fn order(polity: PolityId, tick: u32, kind: OrderKind) -> Order {
    let tick = Tick(tick);
    Order { polity, tick, kind }
}

fn set(value: f64) -> OrderKind {
    OrderKind::StubSet { value }
}

fn delegate(subsystem: Subsystem, mode: Delegation) -> OrderKind {
    OrderKind::SetDelegation { subsystem, mode }
}

fn agg(p: PolityId, field: &'static str) -> VarKey {
    VarKey {
        owner: Owner::Polity(p),
        block: "agg".into(),
        field: field.into(),
    }
}

fn notification(kind: &'static str, tick: u32, severity: Severity, to: Audience) -> Notification {
    Notification {
        kind: kind.into(),
        severity,
        subject: Owner::Polity(ALDER),
        audience: to,
        tick: Tick(tick),
        source: "stub.trace".into(),
        link: Some(agg(ALDER, "gdp")),
    }
}

/// `(polity, ai, reason)` of this tick's rejections.
fn rejections(world: &World) -> Vec<(PolityId, bool, String)> {
    let of = |e: &Event| match &e.kind {
        EventKind::OrderRejected {
            polity, ai, reason, ..
        } => Some((*polity, *ai, reason.to_string())),
        _ => None,
    };
    world.events.iter().filter_map(of).collect()
}

/// State hash without this tick's events (rejection events differ by design).
fn hash_without_events(world: &World) -> Hash {
    let mut world = world.clone();
    world.events.clear();
    state_hash(&world)
}

fn bytes<T: serde::Serialize + ?Sized>(v: &T) -> Vec<u8> {
    postcard::to_stdvec(v).unwrap()
}

fn copy_tree(src: &Path, dst: &Path) {
    fs::create_dir_all(dst).unwrap();
    for e in fs::read_dir(src).unwrap() {
        let p = e.unwrap().path();
        let to = dst.join(p.file_name().unwrap());
        if p.is_dir() {
            copy_tree(&p, &to);
        } else {
            fs::copy(&p, &to).unwrap();
        }
    }
}

/// An empty private directory for one test.
fn temp_dir(name: &str) -> PathBuf {
    let dir = Path::new(env!("CARGO_TARGET_TMPDIR")).join(name);
    let _ = fs::remove_dir_all(&dir);
    dir
}

// ── ARC-012 ─────────────────────────────────────────────────────────────────

/// ARC-012 (P-02-D2, P-02-E1): with the stub's `gdp_official` = 1.2 × `gdp`, `own()`, `other(p)`
/// and `econ()` all give the official figure. The missing accessors are `compile_fail` doc tests
/// on `PolityView` and `EconView`.
#[test]
fn arc_012_view_reads_official_gdp() {
    let mut world = start(None);
    step(&mut world, &[]);
    for viewer in [ALDER, BIRCH] {
        let view = PolityView::new(&world, viewer);
        for p in [ALDER, BIRCH, CEDAR] {
            let truth = &world.polities[p.index()].agg;
            assert!(truth.gdp.get() > 0.0);
            let official = view.other(p).gdp.get();
            assert_eq!(official, truth.gdp_official.get());
            assert!((official / truth.gdp.get() - 1.2).abs() < 1e-12);
        }
        let official = view.other(viewer).gdp.get();
        assert_eq!(view.own().gdp.get(), official);
        assert_eq!(view.econ().gdp().get(), official);
    }
}

/// ARC-012 (P-02-D5): of the rebel ops a→c and b→c and the sightings by a and by b, `dip()` seen
/// by a lists only a's.
#[test]
fn arc_012_dip_view_filters_by_viewer() {
    let op = |supporter| RebelOp {
        supporter,
        target: CEDAR,
        level: 0.5,
        since: Tick(0),
        funded: 0.0,
    };
    let sighting = |observer| Sighting {
        observer,
        region: RegionId(1),
        q: 0.5,
    };
    let world = with_knobs(None, |k| {
        k.dip = Some(DipState {
            absorbed: Vec::new(),
            rebel: vec![op(ALDER), op(BIRCH)],
            sightings: vec![sighting(ALDER), sighting(BIRCH)],
        });
    });
    for viewer in [ALDER, BIRCH] {
        let dip = PolityView::new(&world, viewer).dip();
        assert_eq!(dip.rebel().collect::<Vec<_>>(), [&op(viewer)]);
        assert_eq!(dip.sightings().collect::<Vec<_>>(), [&sighting(viewer)]);
    }
    let dip = PolityView::new(&world, CEDAR).dip();
    assert_eq!((dip.rebel().count(), dip.sightings().count()), (0, 0));
}

// ── ARC-017 ─────────────────────────────────────────────────────────────────

/// ARC-017: 3 observations pushed at tick 1 and none at tick 2: after tick 1 the list holds the 3
/// in push order and is hashed; after tick 2 it is empty; replaying tick 1 rebuilds it. One that
/// I1 ignores (its subject is unknown to the polity) is not kept.
#[test]
fn arc_017_observations_kept_one_tick_and_replayed() {
    let observe = |polity, subject, value| Observation {
        polity,
        subject: SubjectIdx(subject),
        value,
        noise_sigma: 0.5,
        source: "stub".into(),
    };
    let pushed = vec![
        observe(BIRCH, 4, 1.0),
        observe(ALDER, 2, -1.0),
        observe(BIRCH, 0, 0.25),
    ];
    let mut world = start(None);
    let tech = world.header.subject_ranges[1].start;
    let ignored = observe(ALDER, tech, 1.0);
    let list = [&pushed[..], &[ignored]].concat();
    world.stub.knobs.observe_at = Some((Tick(1), list));

    let mut hist = history(world);
    hist.step(&[]).unwrap();
    assert!(hist.current().observations.is_empty());
    let mut before = hist.current().clone();
    hist.step(&[]).unwrap();
    let after = hist.current().clone();
    assert_eq!(after.observations, pushed);
    let mut without = after.clone();
    without.observations.clear();
    assert_ne!(state_hash(&without), state_hash(&after), "must be hashed");
    step_capture(&mut before, &[], &BTreeSet::new());
    assert_eq!(before.observations, pushed, "replay of the tick");
    hist.step(&[]).unwrap();
    assert!(hist.current().observations.is_empty());
}

// ── ARC-027 ─────────────────────────────────────────────────────────────────

/// ARC-027(a): no duplicate kind; every kind's prefix is its owner tag, which is in `TAGS`.
#[test]
fn arc_027a_kinds_unique_and_owned() {
    let names: BTreeSet<&str> = KINDS.iter().map(|d| d.kind).collect();
    assert_eq!(names.len(), KINDS.len());
    for d in KINDS {
        assert_eq!(d.kind.split('.').next(), Some(d.owner), "{}", d.kind);
        assert!(TAGS.iter().any(|(tag, _)| *tag == d.owner), "{}", d.kind);
    }
    // The v1.7 registrations: P-02-K2, and P-02-T2 without its Full kind.
    let count = |owner| KINDS.iter().filter(|d| d.owner == owner).count();
    assert_eq!((count("wld"), count("rnd")), (2, 5));
}

/// ARC-027(b): a stub raises every registered kind once; each is in that tick's
/// `World.notifications` with its fields intact and a link that `explain` resolves. The list is
/// this tick's only.
#[test]
fn arc_027b_every_kind_raised_with_fields() {
    let kinds = || KINDS.iter().chain(STUB_KINDS).map(|d| d.kind);
    let raised: Vec<Notification> = kinds()
        .map(|k| notification(k, 1, Severity::Warning, Audience::Polity(BIRCH)))
        .collect();
    let mut world = with_knobs(None, |k| k.notify = raised.clone());
    step(&mut world, &[]);
    step(&mut world, &[]);
    for n in &raised {
        assert_eq!(
            world.notifications.iter().filter(|m| *m == n).count(),
            1,
            "{n:?}"
        );
        assert_eq!((n.tick, n.source.as_ref()), (Tick(1), "stub.trace"));
        assert!(explain(&world, n.link.as_ref().unwrap()).is_some());
    }
    // §7: the trace stub raises one notification per stage, each with a resolvable link.
    let per_stage = |n: &&Notification| n.kind == "stub.stage";
    let traced: Vec<_> = world.notifications.iter().filter(per_stage).collect();
    let extra = raised.iter().filter(per_stage).count();
    assert_eq!(traced.len(), STAGES.len() + extra);
    for n in traced {
        assert!(explain(&world, n.link.as_ref().unwrap()).is_some());
    }
    step(&mut world, &[]);
    assert!(raised.iter().all(|n| !world.notifications.contains(n)));
}

/// ARC-027(c): an unregistered kind panics, naming it.
#[test]
fn arc_027c_unregistered_kind_panics() {
    let n = notification("stub.unknown", 0, Severity::Info, Audience::Public);
    let mut world = with_knobs(None, |k| k.notify = vec![n]);
    let run = std::panic::AssertUnwindSafe(|| step(&mut world, &[]));
    let err = std::panic::catch_unwind(run).unwrap_err();
    let message = err.downcast_ref::<String>().unwrap();
    assert!(message.contains("stub.unknown"), "{message}");
}

// ── ARC-028 ─────────────────────────────────────────────────────────────────

/// ARC-028(a): six `SetDelegation { Auto }` orders at tick 0 give the player D2 orders every tick
/// from tick 1; the log holds only those six; replay matches every checkpoint.
#[test]
fn arc_028a_all_auto_logs_only_delegation_and_replays() {
    let world = with_knobs(Some(ALDER), |k| {
        k.policies = true;
        k.policies_draw = true;
    });
    let orders = Subsystem::ALL.map(|s| order(ALDER, 0, delegate(s, Delegation::Auto)));
    let mut hist = history(world.clone()).with_checkpoints(12);
    let first = hist.step(&orders).unwrap();
    assert!(first.delegated.is_empty(), "D2 precedes R1");
    assert_eq!(first.gates.len(), 6);
    assert_eq!(hist.current().header.delegation, [Delegation::Auto; 6]);
    for t in 1..120 {
        let report = hist.step(&[]).unwrap();
        let from: Vec<_> = report
            .delegated
            .iter()
            .map(|(o, _)| (o.polity, o.tick, o.kind.subsystem()))
            .collect();
        let want = Subsystem::ALL.map(|s| (ALDER, Tick(t), Some(s)));
        assert_eq!(from, want, "tick {t}");
        assert!(report.gates.is_empty() && report.rejected.is_empty());
    }
    let save = hist.save();
    assert_eq!(save.log.orders, orders.map(|o| (Tick(0), o)));
    assert_eq!(save.log.checkpoints.len(), 10);
    assert_eq!(replay(world, &save), Replay::Match);
}

/// ARC-028(b): a player order for an `Auto` subsystem is rejected as `"delegated"` and leaves the
/// state unchanged; under `Manual` and `Advisor` it isn't.
#[test]
fn arc_028b_delegated_order_rejected() {
    let kind = OrderKind::SetStockpileTarget {
        tag: TagIdx(0),
        months: 6.0,
    };
    assert_eq!(kind.subsystem(), Some(Subsystem::Spc));
    let policy = OrderKind::StubPolicy {
        subsystem: Subsystem::Eco,
        value: 0.75,
    };
    for (kind, s) in [(kind, Subsystem::Spc), (policy, Subsystem::Eco)] {
        for mode in [Delegation::Manual, Delegation::Advisor, Delegation::Auto] {
            let mut world = start(Some(ALDER));
            world.header.delegation[s.index()] = mode;
            let mut control = world.clone();
            let report = step(&mut world, &[order(ALDER, 0, kind.clone())]);
            step(&mut control, &[]);
            if mode == Delegation::Auto {
                assert_eq!(rejections(&world), [(ALDER, false, "delegated".into())]);
                assert_eq!(report.rejected.len(), 1);
                assert_eq!(hash_without_events(&world), hash_without_events(&control));
            } else {
                assert_eq!(rejections(&world), []);
                assert_eq!(report.gates.len(), 1);
            }
        }
    }
}

/// `SetStockpileTarget` with a negative or non-finite target is rejected in D1.
#[test]
fn arc_022_stockpile_target_range() {
    for (months, ok) in [
        (0.0, true),
        (60.0, true),
        (-1.0, false),
        (f64::NAN, false),
        (f64::INFINITY, false),
    ] {
        let mut world = start(None);
        let tag = TagIdx(0);
        let kind = OrderKind::SetStockpileTarget { tag, months };
        step(&mut world, &[order(BIRCH, 0, kind)]);
        assert_eq!(rejections(&world).is_empty(), ok, "{months}");
    }
}

/// ARC-028(c): `SetDelegation` is rejected from any polity but the player's, with or without a
/// player, and when an AI emits it, even for the player.
#[test]
fn arc_028c_non_player_delegation_rejected() {
    let kind = delegate(Subsystem::Eco, Delegation::Auto);
    let reason = "not player".to_string();
    for player in [Some(ALDER), None] {
        let mut world = start(player);
        step(&mut world, &[order(BIRCH, 0, kind.clone())]);
        assert_eq!(rejections(&world), [(BIRCH, false, reason.clone())]);
        assert_eq!(world.header.delegation, [Delegation::Manual; 6]);
    }
    for target in [ALDER, BIRCH] {
        let mut world = with_knobs(Some(ALDER), |k| {
            k.ai_order_for = Some((BIRCH, target, kind.clone()));
        });
        step(&mut world, &[]);
        assert_eq!(rejections(&world), [(target, true, reason.clone())]);
        assert_eq!(world.header.delegation, [Delegation::Manual; 6]);
    }
}

/// ARC-028(d): with a policy that draws nothing, `advise` equals what D2 emits for that subsystem
/// in the next `step`. With one that draws, its value is the first draw of the (`"dip"`, ADVISE)
/// stream, two calls agree, and the state hash is unchanged.
#[test]
fn arc_028d_advise_matches_auto_and_is_pure() {
    let mut world = with_knobs(Some(ALDER), |k| k.policies = true);
    step(&mut world, &[]);
    world.header.delegation = [Delegation::Auto; 6];
    let before = state_hash(&world);
    let advice: Vec<Vec<Order>> = Subsystem::ALL.map(|s| advise(&world, s)).into();
    assert!(advice.iter().all(|a| a.len() == 1));
    assert_eq!(state_hash(&world), before);
    let report = step(&mut world.clone(), &[]);
    let emitted: Vec<Order> = report.delegated.into_iter().map(|(o, _)| o).collect();
    assert_eq!(advice.concat(), emitted);

    world.stub.knobs.policies_draw = true;
    let a = advise(&world, Subsystem::Gov);
    assert_eq!(a, advise(&world, Subsystem::Gov));
    assert_eq!(state_hash(&world), before);
    let mut stream = RngFactory::new(11, Tick(1)).stream(StreamKey {
        tag: "dip",
        entity: u64::from(ALDER.0),
        purpose: ADVISE,
    });
    let value = rand::RngExt::random::<f64>(&mut stream);
    let subsystem = Subsystem::Gov;
    let kind = OrderKind::StubPolicy { subsystem, value };
    assert_eq!(a, [order(ALDER, 1, kind)]);
    let emitted = step(&mut world, &[]).delegated;
    assert!(
        emitted.iter().all(|(o, _)| *o != a[0]),
        "D2 draws elsewhere"
    );

    assert!(advise(&start(None), Subsystem::Gov).is_empty());
}

/// ARC-028(e): D2 passes `ALL` for AI polities; for the player, its `Auto` set when any entry is
/// not `Manual` (`EMPTY` with only `Advisor`), and makes no call when all are `Manual`.
#[test]
fn arc_028e_decide_sets() {
    let calls = |modes: &[(Subsystem, Delegation)]| {
        let mut world = with_knobs(Some(ALDER), |k| k.decide_calls = Some(Vec::new()));
        for &(s, mode) in modes {
            world.header.delegation[s.index()] = mode;
        }
        step(&mut world, &[]);
        world.stub.knobs.decide_calls.unwrap()
    };
    let ai = [(BIRCH, SubsystemSet::ALL), (CEDAR, SubsystemSet::ALL)];
    assert_eq!(calls(&[]), ai);
    let with_player = |set| [&[(ALDER, set)], &ai[..]].concat();
    assert_eq!(
        calls(&[(Subsystem::Rnd, Delegation::Advisor)]),
        with_player(SubsystemSet::EMPTY)
    );
    let modes = [
        (Subsystem::Rnd, Delegation::Advisor),
        (Subsystem::Eco, Delegation::Auto),
        (Subsystem::Frc, Delegation::Auto),
    ];
    let auto = SubsystemSet::from_iter([Subsystem::Eco, Subsystem::Frc]);
    assert_eq!(calls(&modes), with_player(auto));
    let all = Subsystem::ALL.map(|s| (s, Delegation::Auto));
    assert_eq!(calls(&all), with_player(SubsystemSet::ALL));
}

/// WS-06 §3.7: `decide` narrows a macro polity to `Dip`.
#[test]
fn arc_028e_macro_polity_runs_dip_only() {
    let world = with_knobs(None, |k| k.policies = true);
    let emitted = |p| {
        let view = PolityView::new(&world, p);
        let orders = sim_core::subsystems::ai::decide(&view, SubsystemSet::ALL);
        let subsystems = orders.iter().map(|o| o.kind.subsystem().unwrap());
        subsystems.collect::<Vec<_>>()
    };
    assert_eq!(emitted(BIRCH), Subsystem::ALL);
    assert_eq!(emitted(CEDAR), [Subsystem::Dip]);
}

// ── ARC-029 ─────────────────────────────────────────────────────────────────

fn interrupts(kinds: &[&'static str], cap: u16) -> InterruptSet {
    InterruptSet::new(kinds.iter().map(|&k| k.into()).collect(), cap).unwrap()
}

/// K (Warning, player) at tick 5 and a Critical `Public` notification at tick 9.
fn warning_then_critical(audience: PolityId) -> World {
    let k = notification(
        "stub.warning",
        5,
        Severity::Warning,
        Audience::Polity(audience),
    );
    let critical = notification("stub.stage", 9, Severity::Critical, Audience::Public);
    with_knobs(Some(ALDER), |knobs| knobs.notify = vec![k, critical])
}

/// Advances from the start; returns the last tick run, why it stopped, and the number of reports.
fn advance(world: World, orders: &[Order], set: &InterruptSet) -> (u32, Stop, usize) {
    let mut hist = history(world);
    let (tick, stop, reports) = hist.advance(orders, set);
    assert_eq!(tick, hist.current().header.tick);
    for (i, r) in reports.iter().enumerate() {
        assert_eq!(r.tick, Tick(i as u32), "one report per tick");
    }
    (tick.0 - 1, stop, reports.len())
}

/// ARC-029: {K} stops after tick 5 with K; {} after tick 9 with the Critical one; cap 3 after
/// three ticks with `Cap`; K for another polity doesn't stop it.
#[test]
fn arc_029_selected_critical_and_cap_stops() {
    let world = warning_then_critical(ALDER);
    let raised = world.stub.knobs.notify.clone();
    let stopped = |n: usize| Stop::Interrupt(vec![raised[n].clone()]);
    let k = interrupts(&["stub.warning"], 12);
    assert_eq!(advance(world.clone(), &[], &k), (5, stopped(0), 6));
    let none = InterruptSet::default();
    assert_eq!(advance(world.clone(), &[], &none), (9, stopped(1), 10));
    let short = interrupts(&["stub.warning"], 3);
    assert_eq!(advance(world, &[], &short), (2, Stop::Cap, 3));
    let other = warning_then_critical(BIRCH);
    assert_eq!(advance(other.clone(), &[], &k), (9, stopped(1), 10));
    // With no player only the cap stops it.
    let mut headless = other;
    headless.header.player = None;
    assert_eq!(advance(headless, &[], &k), (11, Stop::Cap, 12));
}

/// ARC-029 (P-02-D4(d)): a deadline kind raised at tick 4 stops set {} while `Dip` is `Manual` or
/// `Advisor`; with `Dip` on `Auto` neither a Warning nor a Critical raise does, unless selected.
#[test]
fn arc_029_deadline_kind_follows_delegation() {
    for severity in [Severity::Warning, Severity::Critical] {
        let d = notification("stub.deadline", 4, severity, Audience::Polity(ALDER));
        let world = with_knobs(Some(ALDER), |k| k.notify = vec![d.clone()]);
        let stopped = (4, Stop::Interrupt(vec![d]), 5);
        let none = InterruptSet::default();
        assert_eq!(advance(world.clone(), &[], &none), stopped);
        let mode = |m| [order(ALDER, 0, delegate(Subsystem::Dip, m))];
        let advisor = advance(world.clone(), &mode(Delegation::Advisor), &none);
        assert_eq!(advisor, stopped);
        let auto = advance(world.clone(), &mode(Delegation::Auto), &none);
        assert_eq!(auto, (11, Stop::Cap, 12), "{severity:?}");
        let selected = interrupts(&["stub.deadline"], 12);
        let auto = advance(world, &mode(Delegation::Auto), &selected);
        assert_eq!(auto, stopped);
    }
}

/// ARC-029: state hashes at every tick equal a plain `step` run, whatever stops `advance`.
#[test]
fn arc_029_hashes_equal_plain_steps() {
    let world = warning_then_critical(ALDER);
    let orders = [order(ALDER, 0, set(0.5))];
    let mut plain = world.clone();
    let mut want = Vec::new();
    for t in 0..24 {
        step(&mut plain, if t == 0 { &orders } else { &[] });
        want.push((plain.header.tick, state_hash(&plain)));
    }
    for selected in [&["stub.warning"][..], &[]] {
        let mut hist = history(world.clone()).with_checkpoints(1);
        let set = interrupts(selected, 6);
        let mut tray = &orders[..];
        while hist.current().header.tick < Tick(24) {
            hist.advance(tray, &set);
            tray = &[];
        }
        assert_eq!(hist.input_log().checkpoints[..24], want);
    }
}

/// ARC-029: the cap accepts exactly {1, 3, 6, 12, 24, 60}; the default is 12.
#[test]
fn arc_029_cap_values() {
    for cap in 0..=u16::MAX {
        let ok = InterruptSet::new(BTreeSet::new(), cap).is_ok();
        assert_eq!(ok, [1, 3, 6, 12, 24, 60].contains(&cap), "cap {cap}");
    }
    assert_eq!(InterruptSet::default(), interrupts(&[], 12));
}

// ── ARC-054 ─────────────────────────────────────────────────────────────────

/// ARC-054(a): the 1980 scenario on the same setting loads and runs a tick, after which the date
/// is 1980-02. Part (b) is `ci/arc_054_no_literal_year.sh`.
#[test]
fn arc_054_second_start_date_from_content() {
    let date = |year, month| YearMonth { year, month };
    let later = Content::load(&content_root(), "test_1980").unwrap();
    assert_eq!(later.scenario.setting, content().scenario.setting);
    let mut world = worldgen(&later, 1).unwrap();
    assert_eq!(world.header.date(), date(1980, 1));
    step(&mut world, &[]);
    assert_eq!(world.header.date(), date(1980, 2));
    for _ in 1..12 {
        step(&mut world, &[]);
    }
    assert_eq!(world.header.date(), date(1981, 1));
    assert_eq!(start(None).header.date(), date(1955, 1));
    assert_eq!(start(None).header.end, date(1965, 12));
}

/// A scenario date with no such month, or an end before the start, fails validation.
#[test]
fn arc_054_bad_scenario_dates_rejected() {
    for (dates, errors) in [
        ("start: (1955, 13), end: (1965, 12)", 1),
        ("start: (1955, 1), end: (1965, 0)", 1),
        ("start: (1955, 2), end: (1955, 1)", 1),
    ] {
        let dir = temp_dir("arc_054");
        copy_tree(&content_root(), &dir);
        let path = dir.join("scenarios/test.ron");
        let text = fs::read_to_string(&path).unwrap();
        let edited = text.replace("start: (1955, 1), end: (1965, 12)", dates);
        assert_ne!(text, edited);
        fs::write(&path, edited).unwrap();
        let found = Content::load(&dir, "test").unwrap_err().errors;
        assert_eq!(found.len(), errors, "{found:?}");
    }
}

// ── ARC-055 ─────────────────────────────────────────────────────────────────

const POLITY_FILE: &str = "settings/test/polities/alder.ron";
const OFFICES: &str = "settings/test/offices.ron";
const FLAG_FILE: &str = "settings/test/flags/alder.svg";

/// The test content with a flag, a color and an office file.
fn ui_content(name: &str) -> PathBuf {
    let dir = temp_dir(name);
    copy_tree(&content_root(), &dir);
    fs::create_dir_all(dir.join("settings/test/flags")).unwrap();
    fs::write(dir.join(FLAG_FILE), "<svg/>").unwrap();
    fs::write(dir.join("maps/earth/display.geojson"), "{}").unwrap();
    let setting = fs::read_to_string(dir.join("settings/test/setting.ron")).unwrap();
    let header: Vec<&str> = setting.lines().filter(|l| l.starts_with("//")).collect();
    fs::write(dir.join(OFFICES), header.join("\n") + "\n[]\n").unwrap();
    edit(
        &dir,
        POLITY_FILE,
        "hf_candidate: true",
        r##"hf_candidate: true, flag: Some(Flag(asset: "alder.svg", source: "test", distribution: "test")), color: Some("#445566")"##,
    );
    dir
}

fn edit(dir: &Path, file: &str, from: &str, to: &str) {
    let path = dir.join(file);
    let text = fs::read_to_string(&path).unwrap();
    assert!(text.contains(from), "{file} lacks {from:?}");
    fs::write(&path, text.replacen(from, to, 1)).unwrap();
}

/// ARC-055: editing the flag file's bytes, `flag`, `color`, `offices.ron` or the display geometry
/// leaves `content_hash` unchanged, and a save made before the edits loads.
#[test]
fn arc_055_ui_edits_keep_hash_and_saves() {
    let dir = ui_content("arc_055_ui");
    let load = || Content::load(&dir, "test").unwrap();
    let before = load();
    let alder = &before.polities[ALDER.index()];
    assert_eq!(alder.flag.as_ref().unwrap().asset, "alder.svg");
    assert_eq!(alder.color.as_deref(), Some("#445566"));
    assert_eq!(before.hash, content().hash, "adding the UI content");
    let mut hist = history(worldgen(&before, 3).unwrap());
    hist.step(&[]).unwrap();
    let save = hist.save().to_bytes();

    for (file, from, to) in [
        (FLAG_FILE, "<svg/>", "<svg><g/></svg>"),
        (POLITY_FILE, r#"source: "test""#, r#"source: "other""#),
        (POLITY_FILE, "#445566", "#665544"),
        (OFFICES, "[]", "[ ] // edited"),
        ("maps/earth/display.geojson", "{}", r#"{"a": "polity.x"}"#),
    ] {
        edit(&dir, file, from, to);
        let after = load();
        assert_eq!(after.hash, before.hash, "{file}: {from}");
        assert!(Save::from_bytes(&save, &after.hash).is_ok(), "{file}");
    }
}

/// ARC-055: editing any other polity field changes the hash, and the old save is rejected.
#[test]
fn arc_055_other_polity_edits_change_hash() {
    let base = Content::load(&ui_content("arc_055_base"), "test").unwrap();
    let save = history(worldgen(&base, 3).unwrap()).save().to_bytes();
    for (from, to) in [
        (r#"name: "Alder Republic""#, r#"name: "Alder Union""#),
        (r#"short_name: "Alder""#, r#"short_name: "Ald""#),
        (r#"adjective: "Alder""#, r#"adjective: "Alderian""#),
        ("provenance: Orchestra", "provenance: Date"),
        (r#"analog_role: "test""#, r#"analog_role: "other""#),
    ] {
        let dir = ui_content("arc_055_other");
        edit(&dir, POLITY_FILE, from, to);
        let hash = Content::load(&dir, "test").unwrap().hash;
        assert_ne!(hash, base.hash, "{from}");
        assert!(matches!(
            Save::from_bytes(&save, &hash),
            Err(SaveError::ContentHash { .. })
        ));
    }
    // The rest (id, kind, capital, hf_candidate) can't change alone in a valid setting, so check
    // the canonical form: it holds every field but the two presentation ones.
    let polity = &base.polities[ALDER.index()];
    let bare = (
        (&polity.id, &polity.name, &polity.short_name),
        (&polity.adjective, polity.provenance, &polity.analog_role),
        (polity.kind, &polity.capital, polity.hf_candidate),
    );
    assert_eq!(bytes(polity), bytes(&bare));
}

// ── ARC-082 (v1.7) ──────────────────────────────────────────────────────────

/// ARC-082: a `SetTier` for the player's polity is rejected in D1, in D2 and in the preview, and
/// the tier is unchanged after R7.
#[test]
fn arc_082_player_tier_fixed() {
    let kind = OrderKind::SetTier { tier: Tier::Macro };
    let reason = "player tier is fixed";
    let tray = [order(ALDER, 0, kind.clone())];
    let mut world = start(Some(ALDER));
    let preview = validate_orders(&world, &tray);
    assert_eq!(preview[0].as_ref().unwrap_err().reason, reason);
    step(&mut world, &tray);
    assert_eq!(rejections(&world), [(ALDER, false, reason.into())]);
    assert_eq!(world.polities[ALDER.index()].tier, Tier::High);

    let mut world = with_knobs(Some(ALDER), |k| k.ai_order_for = Some((BIRCH, ALDER, kind)));
    step(&mut world, &[]);
    assert_eq!(rejections(&world), [(ALDER, true, reason.into())]);
    assert_eq!(world.polities[ALDER.index()].tier, Tier::High);
}

// ── ARC-084 ─────────────────────────────────────────────────────────────────

/// ARC-084: birch is absorbed by alder at tick 2. After R7 it is dead and its detail is gone,
/// with `agg` kept; at tick 3 its orders are rejected in D1 and D2; its blocks don't change over
/// the next 12 ticks, even when observations name it; its slot stays.
#[test]
fn arc_084_absorbed_polity_is_dead_and_frozen() {
    let mut world = with_knobs(None, |k| {
        k.dip = Some(DipState {
            absorbed: vec![(BIRCH, ALDER)],
            ..DipState::default()
        });
        k.absorb_at = Some(Tick(2));
        k.ai_order_for = Some((ALDER, BIRCH, set(0.5)));
        k.observe = Some(Observation {
            polity: BIRCH,
            subject: SubjectIdx(0),
            value: 1.0,
            noise_sigma: 0.5,
            source: "stub".into(),
        });
    });
    let unit = |id| StubUnit {
        id: UnitId(id),
        strength: Lazy::init(Breakdown::sum(vec![Term {
            label: "start".into(),
            value: 0.8,
            link: None,
        }])),
    };
    world.force[BIRCH.index()].units = vec![unit(1), unit(2)];
    let polities = world.polities.len();
    step(&mut world, &[]);
    step(&mut world, &[]);
    assert!(world.polities[BIRCH.index()].alive);
    assert_eq!(world.observations.len(), 1);

    let tier_order = order(BIRCH, 2, OrderKind::SetTier { tier: Tier::Macro });
    step(&mut world, &[tier_order]);
    let birch = &world.polities[BIRCH.index()];
    assert!(!birch.alive);
    assert_eq!(birch.tier, Tier::High, "it doesn't also switch tier");
    assert!(birch.agg.military_power.get() > 0.0, "agg keeps its values");
    assert!(world.force[BIRCH.index()].units.is_empty());

    let blocks = |w: &World| {
        let i = BIRCH.index();
        [
            bytes(&w.polities[i]),
            bytes(&w.econ[i]),
            bytes(&w.gov[i]),
            bytes(&w.rnd[i]),
            bytes(&w.force[i]),
            bytes(&w.beliefs()[i]),
            bytes(&w.stub.x[i]),
            bytes(&w.stub.set[i]),
        ]
    };
    let frozen = blocks(&world);
    let dead = |ai| (BIRCH, ai, "polity is dead".to_string());
    step(&mut world, &[order(BIRCH, 3, set(0.25))]);
    assert_eq!(rejections(&world), [dead(false), dead(true)]);
    for t in 4..=15 {
        assert_eq!(blocks(&world), frozen, "before tick {t}");
        assert!(world.observations.is_empty());
        step(&mut world, &[]);
    }
    assert_eq!(blocks(&world), frozen);
    assert_eq!(world.polities.len(), polities);
}

// ── ARC-110 ─────────────────────────────────────────────────────────────────

/// Eco on `Auto`, stub policies on, and a gate that blocks odd values.
fn gated_world(player: Option<PolityId>) -> World {
    let mut world = with_knobs(player, |k| {
        k.policies = true;
        k.gate_odd = true;
    });
    world.header.delegation[Subsystem::Eco.index()] = Delegation::Auto;
    world
}

fn tray() -> Vec<Order> {
    [0.0, 1.0, 2.0].map(|v| order(ALDER, 0, set(v))).into()
}

const ALLOWED: Gate = Gate::Allowed { pc_cost: 0.0 };
const BLOCKED: Gate = Gate::Blocked {
    reason: BlockReason::NoPoliticalCapital,
};

/// ARC-110(a): two player orders (one blocked), one delegated order and one out-of-range order:
/// the report holds their gates in log order and the rejection.
#[test]
fn arc_110a_report_gates_and_rejections() {
    let tray = tray();
    let report = step(&mut gated_world(Some(ALDER)), &tray);
    let delegated = OrderKind::StubPolicy {
        subsystem: Subsystem::Eco,
        value: 0.5,
    };
    let reason = "value out of range [0, 1]".into();
    assert_eq!(
        report,
        TickReport {
            tick: Tick(0),
            delegated: vec![(order(ALDER, 0, delegated), ALLOWED)],
            gates: vec![(tray[0].clone(), ALLOWED), (tray[1].clone(), BLOCKED)],
            rejected: vec![(tray[2].clone(), Rejection { reason })],
        }
    );
    // The gate is what R1 applied: the blocked order has no effect.
    let mut world = with_knobs(Some(ALDER), |k| k.gate_odd = true);
    step(&mut world, &[order(ALDER, 0, set(0.25)), tray[1].clone()]);
    assert_eq!(world.stub.set[ALDER.index()], 0.25);
}

/// ARC-110(b): the preview gives the same gate or rejection per order before the tick, an order
/// for another polity is `"not player"` (in the tick too), and the state is unchanged.
#[test]
fn arc_110b_preview_matches_and_is_pure() {
    let world = gated_world(Some(ALDER));
    let before = state_hash(&world);
    let mut tray = tray();
    tray.insert(1, order(BIRCH, 0, set(0.5)));
    let preview = validate_orders(&world, &tray);
    assert_eq!(state_hash(&world), before);
    let short: Vec<Result<Gate, String>> = preview
        .into_iter()
        .map(|p| p.map(|p| p.gate).map_err(|r| r.reason.to_string()))
        .collect();
    let want = [
        Ok(ALLOWED),
        Err("not player".to_string()),
        Ok(BLOCKED),
        Err("value out of range [0, 1]".to_string()),
    ];
    assert_eq!(short, want);

    let mut after = world.clone();
    let report = step(&mut after, &tray);
    let gates: Vec<Gate> = report.gates.into_iter().map(|(_, g)| g).collect();
    assert_eq!(gates, [ALLOWED, BLOCKED]);
    let rejected: Vec<String> = rejections(&after).into_iter().map(|r| r.2).collect();
    assert_eq!(rejected, ["not player", "value out of range [0, 1]"]);

    // With no player there is no one to preview for.
    let headless = validate_orders(&start(None), &tray[..1]);
    assert_eq!(headless[0].as_ref().unwrap_err().reason, "not player");
}

/// ARC-110(c): with no player the report is empty.
#[test]
fn arc_110c_no_player_empty_report() {
    let report = step(&mut gated_world(None), &tray());
    assert_eq!(report.tick, Tick(0));
    assert!(report.gates.is_empty());
    assert!(report.delegated.is_empty());
    assert!(report.rejected.is_empty());
}

// ── ARC-111 ─────────────────────────────────────────────────────────────────

/// Notifications for the player, the public and another polity spread over the run.
fn noisy_world() -> World {
    let to = [
        Audience::Polity(ALDER),
        Audience::Public,
        Audience::Polity(BIRCH),
    ];
    let raise = |t: u32| notification("stub.warning", t, Severity::Info, to[t as usize % 3]);
    with_knobs(Some(ALDER), |k| k.notify = (0..120).map(raise).collect())
}

fn recorded_keys() -> [VarKey; 3] {
    let trace = VarKey {
        owner: Owner::Polity(BIRCH),
        block: "stub".into(),
        field: "x".into(),
    };
    [agg(ALDER, "gdp"), trace, agg(CEDAR, "population")]
}

/// Steps `hist` to tick `end`, recording the first two keys at tick 0 and the third at tick 60.
fn run_recorded(hist: &mut History, end: u32) {
    let keys = recorded_keys();
    while hist.current().header.tick.0 < end {
        match hist.current().header.tick.0 {
            0 => hist.record(&keys[..2]),
            60 => hist.record(&keys[1..]), // one already recorded, one new
            _ => {}
        }
        hist.step(&[]).unwrap();
    }
}

/// ARC-111: 120 ticks, two keys from the start and one from tick 60. Every value is the committed
/// one, the late key reads `None` before tick 60, and the log holds exactly the notifications for
/// the player or the public.
#[test]
fn arc_111_series_and_log() {
    let keys = recorded_keys();
    let mut hist = history(noisy_world());
    run_recorded(&mut hist, 120);
    let mut plain = noisy_world();
    let mut want: [Vec<Option<f64>>; 3] = Default::default();
    let mut log = Vec::new();
    for t in 0..120 {
        step(&mut plain, &[]);
        for (i, key) in keys.iter().enumerate() {
            let value = explain(&plain, key).unwrap().total;
            want[i].push((i < 2 || t >= 60).then_some(value));
        }
        let seen = |n: &&Notification| n.audience != Audience::Polity(BIRCH);
        log.extend(plain.notifications.iter().filter(seen).cloned());
    }
    assert_eq!(hist.series(&keys, 120), want);
    assert_eq!(
        hist.series(&keys, 500),
        want,
        "no more months than were run"
    );
    let last: Vec<_> = want.iter().map(|v| v[113..].to_vec()).collect();
    assert_eq!(hist.series(&keys, 7), last);
    let unknown = [agg(BIRCH, "treasury")];
    assert_eq!(hist.series(&unknown, 2), [[None, None]]);
    let raised = |n: &&Notification| n.kind == "stub.warning";
    assert_eq!(log.iter().filter(raised).count(), 80);
    assert_eq!(hist.notification_log(), log);
}

/// ARC-111: recording changes no state hash.
#[test]
fn arc_111_recording_keeps_hashes() {
    let mut with = history(noisy_world()).with_checkpoints(1);
    run_recorded(&mut with, 120);
    let mut without = history(noisy_world()).with_checkpoints(1);
    for _ in 0..120 {
        without.step(&[]).unwrap();
    }
    assert_eq!(
        with.input_log().checkpoints,
        without.input_log().checkpoints
    );
}

/// ARC-111: save at 60, load, run 60 more: series and log equal the straight run's, and replay
/// rebuilds the whole `Recorder` equal.
#[test]
fn arc_111_save_load_and_replay_rebuild() {
    let keys = recorded_keys();
    let mut straight = history(noisy_world());
    run_recorded(&mut straight, 120);

    let mut first = history(noisy_world());
    run_recorded(&mut first, 60);
    let bytes = first.save().to_bytes();
    let mut save = Save::from_bytes(&bytes, &content().hash).unwrap();
    save.world.stub.knobs = noisy_world().stub.knobs; // test inputs aren't saved
    let mut resumed = History::resume(save, noisy_world(), HistoryConfig::default()).unwrap();
    run_recorded(&mut resumed, 120);
    assert_eq!(resumed.series(&keys, 120), straight.series(&keys, 120));
    assert_eq!(resumed.notification_log(), straight.notification_log());
    assert_eq!(resumed.save(), straight.save());

    let save = straight.save();
    assert_eq!(replay(noisy_world(), &save), Replay::Match);
    assert_eq!(rebuild_recorder(noisy_world(), &save), save.recorder);
    // A resumed session still answers for ticks before it, by replay from the start.
    let key = &keys[0];
    assert_eq!(
        explain_at(&resumed, key, Tick(5)),
        explain_at(&straight, key, Tick(5))
    );
    // It refuses a start world the save wasn't played from.
    let wrong = worldgen_for(&content(), 12, Some(ALDER)).unwrap();
    let config = HistoryConfig::default();
    assert!(matches!(
        History::resume(save, wrong, config),
        Err(HistoryError::WrongStart)
    ));
}

/// P-02-R7: notes keep their tick and text through a save, never change the hash, and one over
/// 1 KiB is refused.
#[test]
fn arc_111_notes_round_trip() {
    let mut hist = history(start(Some(ALDER)));
    hist.note("before").unwrap();
    hist.step(&[]).unwrap();
    hist.note(&"x".repeat(1024)).unwrap();
    assert_eq!(hist.note(&"x".repeat(1025)), Err(NoteError::TooLong(1025)));
    hist.note("after").unwrap();
    let at = |t, text: &str| Note {
        tick: Tick(t),
        text: text.into(),
    };
    let notes = [at(0, "before"), at(1, &"x".repeat(1024)), at(1, "after")];
    assert_eq!(hist.notes(), notes);
    let loaded = Save::from_bytes(&hist.save().to_bytes(), &content().hash).unwrap();
    assert_eq!(loaded.notes, notes);
    let mut plain = start(Some(ALDER));
    step(&mut plain, &[]);
    assert_eq!(state_hash(hist.current()), state_hash(&plain));
    assert_eq!(replay(start(Some(ALDER)), &loaded), Replay::Match);
}

// ── ARC-112 ─────────────────────────────────────────────────────────────────

/// The test scenario cut to one year, 1955-01 → 1955-12.
fn one_year(player: Option<PolityId>) -> World {
    let mut content = content();
    content.scenario.end = (1955, 12);
    worldgen_for(&content, 11, player).unwrap()
}

/// ARC-112: after 12 ticks the run has ended: `advance` runs nothing and `step` is `Err`.
#[test]
fn arc_112_end_date() {
    for player in [Some(ALDER), None] {
        let mut hist = history(one_year(player));
        for _ in 0..12 {
            assert_eq!(hist.ended(), None);
            hist.step(&[]).unwrap();
        }
        assert_eq!(hist.ended(), Some(EndReason::EndDate));
        let before = state_hash(hist.current());
        let end = (Tick(12), Stop::EndOfRun(EndReason::EndDate), vec![]);
        assert_eq!(hist.advance(&[], &InterruptSet::default()), end);
        assert_eq!(hist.step(&[]), Err(EndReason::EndDate));
        assert_eq!(state_hash(hist.current()), before);
    }
}

/// ARC-112: `advance` from tick 10 with cap 12 stops at 12 with `EndOfRun`, even when the last
/// tick raised an interrupt, which is in the world's notifications.
#[test]
fn arc_112_advance_stops_at_end() {
    let critical = notification("stub.stage", 11, Severity::Critical, Audience::Public);
    let mut world = one_year(Some(ALDER));
    world.stub.knobs.notify = vec![critical.clone()];
    let mut hist = history(world);
    for _ in 0..10 {
        hist.step(&[]).unwrap();
    }
    let (tick, stop, reports) = hist.advance(&[], &InterruptSet::default());
    assert_eq!((tick, reports.len()), (Tick(12), 2));
    assert_eq!(stop, Stop::EndOfRun(EndReason::EndDate));
    assert!(hist.current().notifications.contains(&critical));
}

/// ARC-112: absorption of the player at tick 3 ends the run after tick 3. With no player, or when
/// another polity is absorbed, only the end date applies.
#[test]
fn arc_112_player_absorbed() {
    let absorbed = |player, y| {
        let mut world = one_year(player);
        world.stub.knobs.dip = Some(DipState {
            absorbed: vec![(y, CEDAR)],
            ..DipState::default()
        });
        world.stub.knobs.absorb_at = Some(Tick(3));
        let mut hist = history(world);
        let (tick, stop, _) = hist.advance(&[], &interrupts(&[], 24));
        assert_eq!(Some(stop), hist.ended().map(Stop::EndOfRun));
        (tick, hist.ended().unwrap())
    };
    let player_ended = (Tick(4), EndReason::PlayerPolityEnded);
    assert_eq!(absorbed(Some(ALDER), ALDER), player_ended);
    let end_date = (Tick(12), EndReason::EndDate);
    assert_eq!(absorbed(Some(ALDER), BIRCH), end_date);
    assert_eq!(absorbed(None, ALDER), end_date);
}

// ── POAM #78 (ARC-043 with a save directory) ────────────────────────────────

/// With a save directory, `explain_at` reads the autosave file; a missing or corrupt file falls
/// back to the next older source. Every answer equals an in-memory run's.
#[test]
fn arc_043_explain_reads_disk_autosave() {
    let dir = temp_dir("arc_043_disk");
    let config = HistoryConfig {
        ring: 1,
        autosave_every: 6,
        ..HistoryConfig::default()
    };
    let new = || History::new(start(None), config).unwrap();
    let mut disk = new().with_save_dir(&dir);
    let mut memory = new();
    for t in 0..30 {
        for hist in [&mut disk, &mut memory] {
            if t == 2 {
                hist.user_save();
            }
            hist.step(&[order(BIRCH, t, set(0.5))]).unwrap();
        }
    }
    assert_eq!(disk.autosave_ticks(), [Tick(12), Tick(18), Tick(24)]);
    let key = agg(BIRCH, "gdp");
    let want = explain_at(&memory, &key, Tick(20)).unwrap();
    let check = |source| {
        assert_eq!(disk.source(Tick(20)), Ok(source));
        assert_eq!(explain_at(&disk, &key, Tick(20)), Ok(want.clone()));
    };
    check(Source::Autosave);
    // Prove the file is what is read: a different world in it changes the answer.
    let path = dir.join("autosave_00000018.orch");
    let good = fs::read(&path).unwrap();
    let mut save = Save::from_bytes(&good, &content().hash).unwrap();
    save.world.polities[BIRCH.index()].agg.gdp = Tracked::default();
    fs::write(&path, save.to_bytes()).unwrap();
    assert_ne!(explain_at(&disk, &key, Tick(20)), Ok(want.clone()));
    // Corrupt, then an older autosave, then the user save, then the scenario start.
    fs::write(&path, &good[..good.len() / 2]).unwrap();
    check(Source::Autosave);
    fs::remove_file(dir.join("autosave_00000012.orch")).unwrap();
    check(Source::UserSave);
    fs::remove_file(dir.join("user_00000002.orch")).unwrap();
    check(Source::Start);
}
