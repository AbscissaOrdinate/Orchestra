//! ARC-070: `orchestra run` and `validate` (WS-02 §3.9), driven through the binary.
mod common;
use common::{content, ok, orchestra};
use sim_core::{Content, hash_hex, state_hash, worldgen, worldgen_for};

fn library_hash(player: Option<&str>, ticks: u32) -> String {
    let content = Content::load(&content(), "test").unwrap();
    let player = player.map(|id| content.polity_id(id).unwrap());
    let mut world = worldgen_for(&content, 1, player).unwrap();
    for _ in 0..ticks {
        sim_core::step(&mut world, &[]);
    }
    hash_hex(&state_hash(&world))
}

#[test]
fn arc_070_run_with_and_without_player() {
    let args = ["--scenario", "test", "--seed", "1", "--ticks", "4"];
    let none = ok("run", &args).trim().to_string();
    let alder = ok("run", &[&args[..], &["--player", "polity.alder"]].concat())
        .trim()
        .to_string();
    assert_eq!(none, library_hash(None, 4));
    assert_eq!(alder, library_hash(Some("polity.alder"), 4));
    assert_ne!(none, alder, "the player designation is part of world truth");
    let bad = orchestra(&[
        "run",
        "--scenario",
        "test",
        "--seed",
        "1",
        "--ticks",
        "1",
        "--player",
        "polity.nope",
    ]);
    assert!(!bad.status.success());
}

#[test]
fn arc_070_run_content_flag() {
    // Tick 0 equals worldgen's hash, and a wrong content root fails.
    let hash = ok(
        "run",
        &["--scenario", "test", "--seed", "7", "--ticks", "0"],
    );
    let content = Content::load(&content(), "test").unwrap();
    let world = worldgen(&content, 7).unwrap();
    assert_eq!(hash.trim(), hash_hex(&state_hash(&world)));
    let out = orchestra(&[
        "run",
        "--content",
        "/nonexistent",
        "--scenario",
        "test",
        "--seed",
        "7",
        "--ticks",
        "0",
    ]);
    assert!(!out.status.success());
}

#[test]
fn arc_070_validate_reports_all_errors_nonzero_exit() {
    let good = ok("validate", &["--scenario", "test"]);
    assert!(good.starts_with("ok: test"), "{good}");
    // A copy of the content whose setting has two independent errors.
    let dir = std::env::temp_dir().join(format!("arc070-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    copy_dir(&content(), &dir);
    let setting = dir.join("settings/test/setting.ron");
    let text = std::fs::read_to_string(&setting).unwrap();
    assert!(text.contains("default_high:"));
    std::fs::write(
        &setting,
        text.replace("default_high:", "ai_high: Some(9), default_high:"),
    )
    .unwrap();
    let scenario = dir.join("scenarios/test.ron");
    let s = std::fs::read_to_string(&scenario).unwrap();
    std::fs::write(
        &scenario,
        s.replace("overrides: []", "overrides: [AiHigh(7)]"),
    )
    .unwrap();
    let out = orchestra(&[
        "validate",
        "--content",
        dir.to_str().unwrap(),
        "--scenario",
        "test",
    ]);
    assert!(!out.status.success());
    let err = String::from_utf8_lossy(&out.stderr);
    assert!(err.contains("ai_high 9 exceeds 5"), "{err}");
    assert!(err.contains("AiHigh(7) exceeds 5"), "{err}");
    let _ = std::fs::remove_dir_all(&dir);
}

fn copy_dir(from: &std::path::Path, to: &std::path::Path) {
    std::fs::create_dir_all(to).unwrap();
    for entry in std::fs::read_dir(from).unwrap() {
        let entry = entry.unwrap();
        let target = to.join(entry.file_name());
        if entry.file_type().unwrap().is_dir() {
            copy_dir(&entry.path(), &target);
        } else {
            std::fs::copy(entry.path(), target).unwrap();
        }
    }
}

/// WS-02 §3.3 (ARC-112): the CLI chooses its own length, so `run` goes past the scenario's last
/// month (tick 132), with and without a player.
#[test]
fn arc_112_run_is_not_bounded_by_the_end_date() {
    let args = ["--scenario", "test", "--seed", "1", "--ticks", "140"];
    assert_eq!(ok("run", &args).trim(), library_hash(None, 140));
    let alder = ok("run", &[&args[..], &["--player", "polity.alder"]].concat());
    assert_eq!(alder.trim(), library_hash(Some("polity.alder"), 140));
}
