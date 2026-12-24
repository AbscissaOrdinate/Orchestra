//! ARC-090 and ARC-091: `orchestra bench` (WS-02 §3.9), driven through the binary. Times are only
//! checked against a limit in the CI bench step, never here.
mod common;
use common::{ok, orchestra};
use sim_core::STAGES;

const TEST: [&str; 4] = ["--scenario", "test", "--ticks", "3"];

/// The numbers after `label` on its line, without units and punctuation.
fn figures(out: &str, label: &str) -> Vec<f64> {
    let line = out.lines().find(|l| l.trim_start().starts_with(label));
    let line = line.unwrap_or_else(|| panic!("no {label:?} line in:\n{out}"));
    let rest = line.trim_start()[label.len()..].split_whitespace();
    rest.filter_map(|w| w.trim_matches(['(', ')', ',', ':', '%']).parse().ok())
        .collect()
}

#[test]
fn arc_090_bench_reports_all_figures() {
    let out = ok(
        "bench",
        &[&TEST[..], &["--player", "polity.alder"]].concat(),
    );
    assert!(out.contains("3 ticks after 13 warm-up ticks"), "{out}");
    for label in ["History::step", "step", "World clone", "Oldest dropped"] {
        let [median, p95] = figures(&out, label)[..] else {
            panic!("{label}: expected a median and a p95 in:\n{out}")
        };
        assert!(0.0 < median && median <= p95, "{label}");
    }
    let [size, beliefs, share] = figures(&out, "World snapshot:")[..] else {
        panic!("{out}")
    };
    assert!(size >= beliefs && (0.0..=100.0).contains(&share));
    // `(ring + 1) × size`, §3.9.
    assert!(out.contains("(12 + 1 snapshots)"), "{out}");
    assert_eq!(figures(&out, "Save write (as an autosave):").len(), 1);
}

#[test]
fn arc_091_bench_prints_every_stage() {
    let out = ok("bench", &TEST);
    for stage in STAGES {
        assert_eq!(figures(&out, &format!("{stage:?} ")).len(), 2, "{stage:?}");
    }
}

/// Exit 1 over a limit, after the full report; without limits only report.
#[test]
fn arc_090_bench_fails_over_limit() {
    let run = |limit: &[&str]| {
        let content = common::content();
        let content = ["bench", "--content", content.to_str().unwrap()];
        let out = orchestra(&[&content[..], &TEST, limit].concat());
        assert!(String::from_utf8_lossy(&out.stdout).contains("World snapshot"));
        out.status.code()
    };
    assert_eq!(run(&[]), Some(0));
    assert_eq!(run(&["--max-ms", "1e9", "--max-mb", "16"]), Some(0));
    assert_eq!(run(&["--max-ms", "0"]), Some(1));
    assert_eq!(run(&["--max-mb", "0"]), Some(1));
}

/// `--synthetic` exists only with the `bench` feature, and then excludes `--scenario`.
#[test]
fn arc_090_synthetic_needs_the_feature() {
    let synthetic = ["bench", "--synthetic", "peace", "--ticks", "1"];
    let status = |args: &[&str]| orchestra(args).status.success();
    assert_eq!(status(&synthetic), cfg!(feature = "bench"));
    assert!(!status(&[&synthetic[..], &["--scenario", "test"]].concat()));
    assert!(
        !status(&["bench", "--ticks", "1"]),
        "one source is required"
    );
}

/// ARC-091: the §5 budget rows add up to the SYS-008 total of 100 ms.
#[test]
fn arc_091_budget_table_sums_to_sys_008() {
    let root = concat!(env!("CARGO_MANIFEST_DIR"), "/../../docs/");
    let read = |file: &str| std::fs::read_to_string(format!("{root}{file}")).unwrap();
    let spec = read("specs/WS-02-architecture.md");
    let (_, table) = spec.split_once("| Stage / owner | Budget (ms) |").unwrap();
    let rows = table.lines().skip(2).take_while(|l| l.starts_with('|'));
    let budgets: Vec<u32> = rows
        .map(|l| {
            l.trim_matches('|')
                .rsplit('|')
                .next()
                .unwrap()
                .trim()
                .parse()
                .unwrap()
        })
        .collect();
    assert_eq!(budgets.len(), 10);
    assert_eq!(budgets.iter().sum::<u32>(), 100);
    let conops = read("conops.md");
    let sys_008 = conops
        .lines()
        .find(|l| l.starts_with("| SYS-008 |"))
        .unwrap();
    assert!(sys_008.contains("under 100 ms"), "{sys_008}");
}
