//! M4e: ARC-060–063 (save, load, input log, replay, state hash). Determinism tests compare runs
//! on the same platform (WS-02 §7).
use sim_core::*;
use std::path::{Path, PathBuf};

fn content_root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/content")
}

/// Scenario ID is read from the content, not written here (ARC-010 grep).
fn start(seed: u64) -> World {
    let root = content_root();
    let files = std::fs::read_dir(root.join("scenarios")).unwrap();
    let scenario = files.map(|e| e.unwrap().path()).min().unwrap();
    let id = scenario.file_stem().unwrap().to_str().unwrap();
    worldgen(&Content::load(&root, id).unwrap(), seed).unwrap()
}

/// Scripted player orders for tick `t`: valid sets every 7th tick, one out-of-range order.
fn orders_at(t: u32) -> Vec<Order> {
    let set = |value| Order {
        polity: PolityId(0),
        tick: Tick(t),
        kind: OrderKind::StubSet { value },
    };
    match t {
        50 => vec![set(2.0)],
        t if t % 7 == 0 => vec![set(f64::from(t % 10) / 10.0)],
        _ => vec![],
    }
}

/// Hash after each of `ticks` ticks of `world`, driven by the scripted orders.
fn hashes(mut world: World, ticks: u32) -> Vec<Hash> {
    (0..ticks)
        .map(|_| {
            let t = world.header.tick.0;
            step(&mut world, &orders_at(t));
            state_hash(&world)
        })
        .collect()
}

/// A History of `ticks` ticks of the scripted run, checkpointing every 12.
fn run_history(seed: u64, ticks: u32) -> History {
    let mut h = History::new(start(seed), HistoryConfig::default())
        .unwrap()
        .with_checkpoints(12);
    for t in 0..ticks {
        h.step(&orders_at(t)).unwrap();
    }
    h
}

fn save_of(h: &History) -> Save {
    h.save()
}

/// The test content's hash (`world.header.content_hash`, ARC-053), which loads must match.
fn content_hash() -> Hash {
    start(0).header.content_hash
}

// ── ARC-060 ─────────────────────────────────────────────────────────────────

/// ARC-060: two 120-tick runs, same seed, scenario and input log, hash equal at every tick; the
/// hash does respond to the seed and to the inputs.
#[test]
fn arc_060_same_inputs_same_hash_every_tick() {
    let a = hashes(start(42), 120);
    let b = hashes(start(42), 120);
    assert_eq!(a, b);
    assert_eq!(
        a.iter().collect::<std::collections::BTreeSet<_>>().len(),
        120
    );
    assert_ne!(a, hashes(start(43), 120), "seed must change the hash");
    let mut world = start(42);
    let no_orders: Vec<Hash> = (0..120)
        .map(|_| {
            step(&mut world, &[]);
            state_hash(&world)
        })
        .collect();
    assert_ne!(a, no_orders, "orders must change the hash");
}

// ── ARC-061 ─────────────────────────────────────────────────────────────────

/// ARC-061: run 60, save, load, run 60 more equals a straight 120-tick run.
#[test]
fn arc_061_save_load_continue_equals_straight_run() {
    let straight = *hashes(start(42), 120).last().unwrap();
    let saved = save_of(&run_history(42, 60));
    let loaded = Save::from_bytes(&saved.to_bytes(), &content_hash()).unwrap();
    assert_eq!(loaded, saved, "load returns exactly what was saved");
    assert_eq!(loaded.header.tick, Tick(60));
    let mut world = loaded.world;
    for t in 60..120 {
        step(&mut world, &orders_at(t));
    }
    assert_eq!(state_hash(&world), straight);
}

// ── ARC-062 ─────────────────────────────────────────────────────────────────

fn tick0_save() -> Save {
    run_history(7, 0).save()
}

#[test]
fn arc_062_wrong_magic() {
    let mut s = tick0_save();
    s.header.magic = *b"NOPE";
    assert_eq!(
        Save::from_bytes(&s.to_bytes(), &content_hash()),
        Err(SaveError::BadMagic(*b"NOPE"))
    );
}

#[test]
fn arc_062_wrong_format_version() {
    let mut s = tick0_save();
    s.header.format = SAVE_FORMAT_VERSION + 1;
    assert_eq!(
        Save::from_bytes(&s.to_bytes(), &content_hash()),
        Err(SaveError::FormatVersion {
            found: SAVE_FORMAT_VERSION + 1,
            expected: SAVE_FORMAT_VERSION
        })
    );
}

#[test]
fn arc_062_wrong_content_hash() {
    let bytes = tick0_save().to_bytes();
    let other = [9; 32];
    assert_eq!(
        Save::from_bytes(&bytes, &other),
        Err(SaveError::ContentHash {
            found: content_hash(),
            expected: other
        })
    );
}

#[test]
fn arc_062_non_save_file_is_bad_magic() {
    assert_eq!(
        Save::from_bytes(b"hello world", &content_hash()),
        Err(SaveError::BadMagic(*b"hell"))
    );
}

/// A future `SaveHeader` layout still reports its version.
#[test]
fn arc_062_format_checked_before_header() {
    let mut bytes = SAVE_MAGIC.to_vec();
    bytes.extend([(SAVE_FORMAT_VERSION + 1) as u8, 0xff, 0xff, 0xff]); // a one-byte varint
    assert_eq!(
        Save::from_bytes(&bytes, &content_hash()),
        Err(SaveError::FormatVersion {
            found: SAVE_FORMAT_VERSION + 1,
            expected: SAVE_FORMAT_VERSION
        })
    );
}

/// Truncated and padded files are `Decode` errors, never panics.
#[test]
fn arc_062_corrupt_bytes_are_decode_errors() {
    let bytes = tick0_save().to_bytes();
    let cut = Save::from_bytes(&bytes[..bytes.len() - 1], &content_hash());
    assert!(matches!(cut, Err(SaveError::Decode(_))), "{cut:?}");
    let padded = Save::from_bytes(&[bytes, vec![0]].concat(), &content_hash());
    assert!(matches!(padded, Err(SaveError::Decode(_))), "{padded:?}");
}

/// A save from another platform loads; its state is intact.
#[test]
fn arc_062_other_platform_loads() {
    let mut s = tick0_save();
    s.header.platform = "plan9-mips".into();
    let loaded = Save::from_bytes(&s.to_bytes(), &content_hash()).unwrap();
    assert_eq!(loaded.header.platform, "plan9-mips");
    assert_eq!(state_hash(&loaded.world), state_hash(&s.world));
}

/// A tick-1 world and `Recorder` for the fixture, holding a value of every serialized type, so
/// that a change to any of them changes the bytes. Hand-filled on tick-0 worldgen: no tick runs,
/// so no transcendental function is called.
#[cfg(not(feature = "lazy-inline"))]
fn filled(tick0: &World) -> (World, Recorder) {
    let (alder, birch) = (PolityId(0), PolityId(1));
    let scales = [Scale::Linear, Scale::Log, Scale::Logit];
    let mut world = tick0.with_only_beliefs(&scales.map(|s| Belief::normal(s, 0.5, 2.0)));
    let regimes = [
        OrbitRegime::Surface,
        OrbitRegime::Low,
        OrbitRegime::Medium,
        OrbitRegime::Synchronous,
        OrbitRegime::High,
        OrbitRegime::Lagrange,
        OrbitRegime::Transit,
    ];
    let nodes = &mut world.sol.graph.nodes;
    nodes.extend(regimes.map(|regime| SolNode {
        content_id: "node".into(),
        body: BodyId(0),
        regime,
    }));
    world.sol.graph.rebuild();
    world.header.tick = Tick(1);
    world.header.player = Some(birch);
    world.header.delegation[..3].copy_from_slice(&[
        Delegation::Manual,
        Delegation::Advisor,
        Delegation::Auto,
    ]);
    let key = |owner| VarKey {
        owner,
        block: "block".into(),
        field: "field".into(),
    };
    let breakdown = |value| {
        Breakdown::sum(vec![Term {
            label: "term".into(),
            value,
            link: Some(key(Owner::World)),
        }])
    };
    let agg = &mut world.polities[0].agg;
    let vars = [
        &mut agg.gdp,
        &mut agg.population,
        &mut agg.military_power,
        &mut agg.orbital_assets,
        &mut agg.gdp_official,
        &mut agg.gov_debt,
        &mut agg.treasury,
    ];
    for (i, var) in vars.into_iter().enumerate() {
        var.set(breakdown(i as f64 + 0.5));
    }
    world.force[0].units.push(sim_core::subsystems::StubUnit {
        id: UnitId(3),
        strength: Lazy::init(breakdown(0.75)),
    });
    let change = ControlChange {
        region: RegionId(2),
        from: alder,
        to: birch,
    };
    let record = |id, cell| EngagementRecord {
        id: EngagementId(id),
        war: WarId(4),
        cell,
        control: vec![change],
        polity: alder,
        unit: UnitId(3),
        destroyed: true,
    };
    world.engagements = vec![
        record(0, Cell::Region(RegionId(2))),
        record(1, Cell::Node(NodeId(1))),
    ];
    world.control.controller[2] = Some(birch);
    world.events = [
        EventKind::OrderRejected {
            polity: birch,
            index: 5,
            ai: true,
            reason: "reason".into(),
        },
        EventKind::UnitRemoved {
            polity: alder,
            unit: UnitId(3),
            engagement: 6,
        },
        EventKind::RegionControlChanged {
            region: RegionId(2),
            from: alder,
            to: birch,
            engagement: EngagementId(7),
        },
    ]
    .map(|kind| Event {
        tick: Tick(0),
        kind,
    })
    .into();
    let owners = [
        Owner::World,
        Owner::Polity(birch),
        Owner::Region(RegionId(2)),
        Owner::Body(BodyId(3)),
        Owner::Unit(UnitId(4)),
        Owner::Deposit(DepositId(5)),
        Owner::Facility(FacilityId(6)),
        Owner::Node(NodeId(7)),
    ];
    let severities = [Severity::Info, Severity::Warning, Severity::Critical];
    let audiences = [Audience::Public, Audience::Polity(birch)];
    let notify = |(i, subject): (usize, Owner)| Notification {
        kind: "kind".into(),
        severity: severities[i % 3],
        audience: audiences[i % 2],
        tick: Tick(9),
        source: "source".into(),
        link: Some(key(subject.clone())),
        subject,
    };
    world.notifications = owners.into_iter().enumerate().map(notify).collect();
    world.observations = vec![Observation {
        polity: birch,
        subject: SubjectIdx(2),
        value: 1.5,
        noise_sigma: 0.25,
        source: "source".into(),
    }];
    // `Recorder`'s fields are private; its bytes are (keys, values, log).
    let keys = vec![key(Owner::Polity(birch)), key(Owner::World)];
    let parts = (keys, vec![Some(2.5), None], &world.notifications);
    let recorder = postcard::from_bytes(&postcard::to_stdvec(&parts).unwrap()).unwrap();
    (world, recorder)
}

/// ARC-062 fixture: a tiny fixed world (tick-0 worldgen of the test setting, which draws only
/// uniforms, then hand-filled by `filled`), so it is identical on every platform. Fails if a
/// serialized type changed without bumping `SAVE_FORMAT_VERSION`. Run with `ORCHESTRA_BLESS=1` to
/// write the fixture for a new version.
///
/// The fixture has the layout of a build without `stubs` (POAM #47). Every test build turns
/// `stubs` on, so the test compares `World::plain_bytes`. `save_v3.hash` is the state hash of the
/// unfilled tick-0 world, which `ci/arc_062_fixture_plain_build.sh` compares with the real,
/// stub-free binary. Skipped under `lazy-inline`, which changes the `World` layout too (#83).
#[cfg(not(feature = "lazy-inline"))]
#[test]
fn arc_062_fixture_matches_current_types() {
    let tick0 = start(7);
    let hash = blake3::hash(&tick0.with_only_beliefs(&[]).plain_bytes());
    let hash = format!("{}\n", hash.to_hex());
    let (world, recorder) = filled(&tick0);
    let header = SaveHeader {
        sim_core: "fixture".into(),
        platform: "fixture".into(),
        ..SaveHeader::new(&world)
    };
    assert_eq!(header.codec, Codec::None);
    let modes = [Delegation::Manual, Delegation::Advisor, Delegation::Auto];
    let delegate = |s: Subsystem| OrderKind::SetDelegation {
        subsystem: s,
        mode: modes[s.index() % 3],
    };
    let stockpile = OrderKind::SetStockpileTarget {
        tag: TagIdx(1),
        months: 6.5,
    };
    let tiers = [Tier::High, Tier::Macro].map(|tier| OrderKind::SetTier { tier });
    let kinds = tiers.into_iter().chain(Subsystem::ALL.map(delegate));
    let order = |kind| Order {
        polity: PolityId(1),
        tick: Tick(0),
        kind,
    };
    let log = InputLog {
        orders: kinds
            .chain([stockpile])
            .map(|k| (Tick(3), order(k)))
            .collect(),
        checkpoints: vec![(Tick(12), [7; 32])],
    };
    let notes = vec![Note {
        tick: Tick(1),
        text: "fixture note".into(),
    }];

    // A stub-free save: the parts in order, with the world in its stub-free form.
    let head = postcard::to_stdvec(&header).unwrap();
    let plain = world.plain_bytes();
    let tail = postcard::to_stdvec(&(&log, &recorder, &notes)).unwrap();
    let bytes = [&head[..], &plain, &tail].concat();

    let fixtures = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures");
    let path = fixtures.join(format!("save_v{SAVE_FORMAT_VERSION}.bin"));
    let hash_path = path.with_extension("hash");
    if std::env::var_os("ORCHESTRA_BLESS").is_some() {
        std::fs::write(&path, &bytes).unwrap();
        std::fs::write(&hash_path, &hash).unwrap();
    }
    let fixture = std::fs::read(&path).unwrap_or_else(|e| {
        panic!(
            "{}: {e}. New format version? Run with ORCHESTRA_BLESS=1.",
            path.display()
        )
    });
    assert!(
        fixture == bytes,
        "serialized types changed: bump SAVE_FORMAT_VERSION and re-run with ORCHESTRA_BLESS=1"
    );
    let committed = std::fs::read_to_string(&hash_path).unwrap();
    assert_eq!(committed.trim(), hash.trim());

    // It loads once the stub block this build expects is put back.
    let stub = postcard::to_stdvec(&world.stub).unwrap();
    let split = head.len() + plain.len();
    let with_stub = [&fixture[..split], &stub, &fixture[split..]].concat();
    let loaded = Save::from_bytes(&with_stub, &content_hash()).unwrap();
    assert_eq!((loaded.world, loaded.log), (world, log));
    assert_eq!((loaded.recorder, loaded.notes), (recorder, notes));
}

/// POAM #78: with a save directory, autosaves (newest 3) and user saves are files in the ARC-062
/// format, and an autosave file resumes to the same state as the live run.
#[test]
fn arc_062_history_writes_saves_to_disk() {
    let dir = Path::new(env!("CARGO_TARGET_TMPDIR")).join("arc_062_saves");
    let _ = std::fs::remove_dir_all(&dir);
    let config = HistoryConfig {
        autosave_every: 6,
        ..HistoryConfig::default()
    };
    let mut h = History::new(start(5), config).unwrap().with_save_dir(&dir);
    for t in 0..60 {
        if t == 20 {
            h.user_save();
        }
        h.step(&orders_at(t)).unwrap();
    }
    h.user_save();
    assert!(h.io_errors().is_empty(), "{:?}", h.io_errors());
    let mut files: Vec<String> = std::fs::read_dir(&dir)
        .unwrap()
        .map(|e| e.unwrap().file_name().into_string().unwrap())
        .collect();
    files.sort();
    assert_eq!(
        files,
        [
            "autosave_00000042.orch",
            "autosave_00000048.orch",
            "autosave_00000054.orch",
            "user_00000020.orch",
            "user_00000060.orch"
        ]
    );
    let bytes = std::fs::read(dir.join("autosave_00000054.orch")).unwrap();
    let save = Save::from_bytes(&bytes, &content_hash()).unwrap();
    assert_eq!(save.header.tick, Tick(54));
    assert!(save.log.orders.iter().all(|(t, _)| *t < Tick(54)));
    let mut world = save.world;
    for t in 54..60 {
        step(&mut world, &orders_at(t));
    }
    assert_eq!(state_hash(&world), state_hash(h.current()));
}

// ── ARC-063 ─────────────────────────────────────────────────────────────────

#[test]
fn arc_063_clean_log_matches() {
    let save = save_of(&run_history(42, 60));
    let ticks: Vec<u32> = save.log.checkpoints.iter().map(|c| c.0.0).collect();
    assert_eq!(ticks, [12, 24, 36, 48, 60]);
    assert_eq!(replay(start(42), &save), Replay::Match);
}

/// ARC-063: a deliberately corrupted checkpoint is reported by its tick.
#[test]
fn arc_063_corrupt_checkpoint_reports_its_tick() {
    let mut save = save_of(&run_history(42, 60));
    save.log.checkpoints[2].1[0] ^= 1;
    assert_eq!(
        replay(start(42), &save),
        Replay::Diverged {
            tick: Tick(36),
            platform_differs: false
        }
    );
}

/// A divergence in a save from another platform is flagged as such, not as corruption (§3.7).
#[test]
fn arc_063_platform_difference_flagged() {
    let mut save = save_of(&run_history(42, 60));
    save.header.platform = "plan9-mips".into();
    save.log.checkpoints[0].1[0] ^= 1;
    assert_eq!(
        replay(start(42), &save),
        Replay::Diverged {
            tick: Tick(12),
            platform_differs: true
        }
    );
}

/// The saved state itself is the last checkpoint: tampering with it is caught at its tick.
#[test]
fn arc_063_tampered_final_state_detected() {
    let mut save = save_of(&run_history(42, 60));
    save.log.checkpoints.clear();
    save.world.header.seed ^= 1;
    assert_eq!(
        replay(start(42), &save),
        Replay::Diverged {
            tick: Tick(60),
            platform_differs: false
        }
    );
}

/// The committed fixtures of older formats are rejected with a version error, not decoded
/// (ARC-062; there is no migration).
#[test]
fn arc_062_old_format_fixtures_rejected() {
    for found in 1..SAVE_FORMAT_VERSION {
        let path = format!("tests/fixtures/save_v{found}.bin");
        let bytes = std::fs::read(Path::new(env!("CARGO_MANIFEST_DIR")).join(path)).unwrap();
        let expected = SAVE_FORMAT_VERSION;
        let error = SaveError::FormatVersion { found, expected };
        assert_eq!(
            Save::from_bytes(&bytes, &content_hash()),
            Err(error.clone())
        );
        assert_eq!(
            error.to_string(),
            format!("save format {found}, this build reads format {expected}")
        );
    }
}

/// A save written with the reserved codec gives its own error until ARC-064 is built.
#[test]
fn arc_062_unsupported_codec() {
    let mut s = tick0_save();
    s.header.codec = Codec::Lz4;
    assert_eq!(
        Save::from_bytes(&s.to_bytes(), &content_hash()),
        Err(SaveError::Codec(Codec::Lz4))
    );
}

/// ARC-063 (POAM #521): orders stamped for a later or an earlier tick than the one they are
/// submitted in are rejected live, and replay rejects them in the same tick. A resumed session
/// explains earlier ticks as the straight run does.
#[test]
fn arc_063_wrongly_stamped_orders_replay() {
    let config = HistoryConfig {
        ring: 1,
        ..HistoryConfig::default()
    };
    let mut hist = History::new(start(7), config).unwrap().with_checkpoints(1);
    let stamped = |tick, value| Order {
        polity: PolityId(0),
        tick: Tick(tick),
        kind: OrderKind::StubSet { value },
    };
    let future = (Tick(2), stamped(5, 1.0));
    let past = (Tick(8), stamped(1, 0.5));
    for t in 0..12 {
        let due = [&future, &past].into_iter().filter(|(at, _)| at.0 == t);
        let orders: Vec<Order> = due.map(|(_, o)| o.clone()).collect();
        hist.step(&orders).unwrap();
        let rejected = |e: &Event| matches!(e.kind, EventKind::OrderRejected { .. });
        let count = hist.current().events.iter().filter(|e| rejected(e)).count();
        assert_eq!(count, orders.len(), "tick {t}");
    }
    let save = Save::from_bytes(&hist.save().to_bytes(), &content_hash()).unwrap();
    assert_eq!(save.log.orders, [future, past]);
    assert_eq!(replay(start(7), &save), Replay::Match);

    let resumed = History::resume(save, start(7), config).unwrap();
    for key in list_vars(hist.current()) {
        for t in [1, 2, 5, 6, 8] {
            assert_eq!(
                explain_at(&resumed, &key, Tick(t)),
                explain_at(&hist, &key, Tick(t)),
                "{key:?} at {t}"
            );
        }
    }
}
