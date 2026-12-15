//! ARC-071: `orchestra batch` summary JSON (WS-02 §3.9). The binary is built with the stub
//! subsystems here (dev-dependency feature), so the stub growth metric is non-trivial.
mod common;
use common::{ok, orchestra};

fn batch(threads: &str, out: &std::path::Path, at: &str) -> Vec<u8> {
    ok(
        "batch",
        &[
            "--scenario",
            "test",
            "--runs",
            "64",
            "--seed-base",
            "100",
            "--ticks",
            "10",
            "--metrics",
            "polity.alder.agg.gdp,polity.birch.agg.population",
            "--at",
            at,
            "--threads",
            threads,
            "--out",
            out.to_str().unwrap(),
        ],
    );
    std::fs::read(out).unwrap()
}

#[test]
fn arc_071_batch_byte_identical_threads_1_vs_4() {
    let dir = std::env::temp_dir().join(format!("arc071a-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let one = batch("1", &dir.join("one.json"), "0,5,10");
    let four = batch("4", &dir.join("four.json"), "0,5,10");
    assert_eq!(one, four);
    let again = batch("4", &dir.join("again.json"), "0,5,10");
    assert_eq!(four, again);
    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn arc_071_batch_stub_metric_matches_analytic() {
    // The stub adds U[0,1) per tick: after t ticks the change from tick 0 has mean t/2 and
    // variance t/12 per run, so the batch mean lies within 3 standard errors of it.
    let dir = std::env::temp_dir().join(format!("arc071b-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let json: serde_json::Value =
        serde_json::from_slice(&batch("2", &dir.join("b.json"), "0,10")).unwrap();
    let cell = |tick: &str| &json["metrics"]["polity.alder.agg.gdp"][tick];
    assert_eq!(json["runs"], 64);
    assert_eq!(cell("10")["n"], 64);
    assert_eq!(cell("10")["failed"], 0);
    let growth = cell("10")["mean"].as_f64().unwrap() - cell("0")["mean"].as_f64().unwrap();
    let se = (10.0_f64 / 12.0 / 64.0).sqrt();
    assert!((growth - 5.0).abs() < 3.0 * se, "growth {growth}, se {se}");
    let sd = cell("10")["sd"].as_f64().unwrap();
    assert!((sd - (10.0_f64 / 12.0).sqrt()).abs() < 0.3, "sd {sd}");
    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn arc_071_batch_rejects_bad_metric_and_tick() {
    let c = common::content();
    let base = [
        "batch",
        "--content",
        c.to_str().unwrap(),
        "--scenario",
        "test",
        "--runs",
        "2",
        "--seed-base",
        "1",
        "--ticks",
        "3",
        "--out",
        "/tmp/arc071-unused.json",
    ];
    for extra in [
        ["--metrics", "polity.nope.agg.gdp"],
        ["--metrics", "polity.alder.agg.nope"],
    ] {
        let out = orchestra(&[&base[..], &extra[..]].concat());
        assert!(!out.status.success());
    }
    let out = orchestra(
        &[
            &base[..],
            &["--metrics", "polity.alder.agg.gdp", "--at", "9"][..],
        ]
        .concat(),
    );
    assert!(!out.status.success());
}
