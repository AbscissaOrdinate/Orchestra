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
    let scenario = std::fs::read_dir(root.join("scenarios"))
        .unwrap()
        .next()
        .unwrap()
        .unwrap()
        .path();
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
        h.step(&orders_at(t));
    }
    h
}

fn save_of(h: &History) -> Save {
    Save {
        header: SaveHeader::new(h.current()),
        world: h.current().clone(),
        log: h.input_log(),
    }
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
    let world = start(7);
    Save {
        header: SaveHeader::new(&world),
        world,
        log: InputLog::default(),
    }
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

/// ARC-062 fixture: a tiny fixed world (tick-0 worldgen of the test setting: uniform draws only,
/// no transcendental functions, so identical on every platform) with a small input log. Fails if
/// a serialized type changed without bumping `SAVE_FORMAT_VERSION`. Run with `ORCHESTRA_BLESS=1`
/// to write the fixture for a new version. Built with the `stubs` layout (POAM #47; the self
/// dev-dependency turns it on for every test build), so it is skipped under `lazy-inline`, which
/// changes the `World` layout too (POAM #83).
#[cfg(not(feature = "lazy-inline"))]
#[test]
fn arc_062_fixture_matches_current_types() {
    let world = start(7);
    let header = SaveHeader {
        sim_core: "fixture".into(),
        platform: "fixture".into(),
        ..SaveHeader::new(&world)
    };
    let log = InputLog {
        orders: orders_at(7),
        checkpoints: vec![(Tick(12), [7; 32])],
    };
    let bytes = save_bytes(&header, &world, &log);
    let path = Path::new(env!("CARGO_MANIFEST_DIR"))
        .join(format!("tests/fixtures/save_v{SAVE_FORMAT_VERSION}.bin"));
    if std::env::var_os("ORCHESTRA_BLESS").is_some() {
        std::fs::write(&path, &bytes).unwrap();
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
    let loaded = Save::from_bytes(&fixture, &content_hash()).unwrap();
    assert_eq!((loaded.world, loaded.log), (world, log));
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
        h.step(&orders_at(t));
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
    assert!(save.log.orders.iter().all(|o| o.tick < Tick(54)));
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

/// The committed v1 fixture (zero content hash, no player) is rejected by this build with a
/// version error, not decoded (ARC-062; format 2 added the real content hash and the player).
#[test]
fn arc_062_v1_fixture_rejected() {
    let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/save_v1.bin");
    let bytes = std::fs::read(path).unwrap();
    assert_eq!(
        Save::from_bytes(&bytes, &content_hash()),
        Err(SaveError::FormatVersion {
            found: 1,
            expected: SAVE_FORMAT_VERSION
        })
    );
}
