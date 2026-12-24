//! `orchestra bench` (WS-02 §3.9, ARC-090, ARC-091): tick, stage and snapshot costs. All timing is
//! here; sim-core has no clock and only reports when a stage starts (`step_observed`).
use crate::batch::quantile;
use crate::{load, player};
use clap::{ArgGroup, Args};
use sim_core::{
    Breakdown, History, HistoryConfig, STAGES, Term, VarKey, World, explain, explain_many,
    list_vars, snapshot_size, step_observed, worldgen_for,
};
use std::borrow::Cow;
use std::collections::{BTreeSet, VecDeque};
use std::hint::black_box;
use std::path::PathBuf;

/// World seed of every bench, so that runs on different machines do the same work.
const SEED: u64 = 1;

#[derive(Args)]
#[command(group(ArgGroup::new("source").required(true)))]
pub struct BenchArgs {
    /// Content root (§3.1 layout).
    #[arg(long, default_value = "content")]
    content: PathBuf,
    #[arg(long, group = "source")]
    scenario: Option<String>,
    /// The ARC-090 synthetic scenario with its stub load (builds with feature `bench` only).
    #[cfg(feature = "bench")]
    #[arg(long, group = "source", conflicts_with = "player")]
    synthetic: Option<Load>,
    /// Ticks to time, after the warm-up that fills the snapshot ring.
    #[arg(long, value_parser = clap::value_parser!(u32).range(1..))]
    ticks: u32,
    /// The player's polity (content ID); default none.
    #[arg(long)]
    player: Option<String>,
    /// Fail if the median `History::step` takes longer, in ms.
    #[arg(long)]
    max_ms: Option<f64>,
    /// Fail if one `World` snapshot is larger, in MB (10^6 bytes, as in WS-02 §5).
    #[arg(long)]
    max_mb: Option<f64>,
}

#[cfg(feature = "bench")]
#[derive(Clone, Copy, PartialEq, clap::ValueEnum)]
enum Load {
    Peace,
    War,
}

pub fn bench(a: BenchArgs) -> Result<(), String> {
    let world = start_world(&a)?;
    let config = HistoryConfig::default();
    let mut history = History::new(world, config).map_err(|e| format!("{e:?}"))?;
    let warm_up = u32::from(config.ring) + 1;
    for _ in 0..warm_up {
        history.step_unbounded(&[]);
    }

    // The gated time gets its own pass: `History::step` alone, as in play. Another step of the
    // same world just before it would warm the caches and the allocator.
    let mut history_ms = Vec::new();
    for _ in 0..a.ticks {
        let t = now();
        history.step_unbounded(&[]);
        history_ms.push(ms_since(t));
    }
    // Then the parts of a tick, on as many further ticks, holding as many snapshots as `History`
    // does: freeing each world at once would hand the next clone warm memory.
    let (mut step_ms, mut clone_ms, mut drop_ms) = (Vec::new(), Vec::new(), Vec::new());
    let mut stage_ms = vec![Vec::new(); STAGES.len()];
    let mut ring = VecDeque::from(vec![
        history.current().clone();
        usize::from(config.ring) + 1
    ]);
    for _ in 0..a.ticks {
        let t = now();
        let mut next = ring[ring.len() - 1].clone();
        clone_ms.push(ms_since(t));
        let mut marks = Vec::with_capacity(STAGES.len() + 1);
        let t = now();
        step_observed(&mut next, &[], &mut |_| marks.push(now()));
        step_ms.push(ms_since(t));
        marks.push(now());
        for (stage, pair) in stage_ms.iter_mut().zip(marks.windows(2)) {
            stage.push((pair[1] - pair[0]).as_secs_f64() * 1e3);
        }
        ring.push_back(next);
        let t = now();
        drop(ring.pop_front());
        drop_ms.push(ms_since(t));
    }

    let world = history.current();
    let high = world.polities.iter().filter(|p| is_high(p)).count();
    println!(
        "{}: {} polities ({high} high-fidelity), {} ticks after {warm_up} warm-up ticks",
        world.header.scenario,
        world.polities.len(),
        a.ticks
    );
    println!("{:<16}{:>10}{:>10}", "ms per tick", "median", "p95");
    let tick_ms = row("History::step", &mut history_ms);
    row("step", &mut step_ms);
    row("World clone", &mut clone_ms);
    row("Oldest dropped", &mut drop_ms);
    for (stage, times) in STAGES.iter().zip(&mut stage_ms) {
        row(&format!("  {stage:?}"), times);
    }
    let (bytes, beliefs) = snapshot_size(world);
    let mb = bytes as f64 / 1e6;
    println!(
        "World snapshot: {mb:.2} MB, of which beliefs {:.2} MB ({:.0}%)",
        beliefs as f64 / 1e6,
        100.0 * beliefs as f64 / bytes as f64
    );
    println!(
        "Snapshot ring: {:.1} MB ({} + 1 snapshots)",
        mb * f64::from(config.ring + 1),
        config.ring
    );
    lazy_costs(&history)?;
    autosave_cost(world)?;

    check("median History::step", tick_ms, "ms", a.max_ms)?;
    check("World snapshot", mb, "MB", a.max_mb)
}

fn start_world(a: &BenchArgs) -> Result<World, String> {
    #[cfg(feature = "bench")]
    if let Some(variant) = a.synthetic {
        return Ok(sim_core::synthetic::world(SEED, variant == Load::War));
    }
    #[cfg(feature = "bench")]
    eprintln!("note: this build runs the bench stubs; time a scenario with a build without them");
    let scenario = a.scenario.as_deref().unwrap_or_default();
    let content = load(&a.content, scenario)?;
    let player = player(&content, a.player.as_deref())?;
    worldgen_for(&content, SEED, player).map_err(|e| e.to_string())
}

fn is_high(p: &sim_core::Polity) -> bool {
    p.tier == sim_core::Tier::High
}

/// POAM #78 and #82: one `explain_many` over every `Lazy` variable of the last tick, and the
/// breakdowns that `Lazy::set` builds and drops in an ordinary tick.
fn lazy_costs(history: &History) -> Result<(), String> {
    let world = history.current();
    let mut keys = list_vars(world);
    keys.retain(|k| explain(world, k).is_none());
    let (Some(tick), false) = (history.current_tick(), keys.is_empty()) else {
        println!("No Lazy variables");
        return Ok(());
    };
    // The WS-11 unit variable alone (~1,800 keys at Core scale, #78), then every one.
    let units: BTreeSet<VarKey> = keys
        .iter()
        .filter(|k| k.block == "force")
        .cloned()
        .collect();
    for keys in [units, keys.iter().cloned().collect()] {
        let t = now();
        black_box(explain_many(history, &keys, tick).map_err(|e| format!("{e:?}"))?);
        let ms = ms_since(t);
        println!("explain_many, {} Lazy keys: {ms:.2} ms", keys.len());
    }
    let term = |label| Term {
        label: Cow::Borrowed(label),
        value: 0.1,
        link: None,
    };
    let t = now();
    for _ in &keys {
        let flows = vec![term("inflow"), term("outflow"), term("policy")];
        black_box(Breakdown::stock(black_box(0.5), flows));
    }
    let ms = ms_since(t);
    println!(
        "Breakdowns built and dropped by Lazy::set, {}: {ms:.2} ms",
        keys.len()
    );
    Ok(())
}

/// POAM #82: the synchronous save write that an autosave adds to `History::step`.
fn autosave_cost(world: &World) -> Result<(), String> {
    let dir = std::env::temp_dir().join(format!("orchestra-bench-{}", std::process::id()));
    let mut history = History::new(world.clone(), HistoryConfig::default())
        .map_err(|e| format!("{e:?}"))?
        .with_save_dir(&dir);
    let t = now();
    history.user_save();
    let ms = ms_since(t);
    let errors = history.io_errors().join("; ");
    std::fs::remove_dir_all(&dir).map_err(|e| format!("{}: {e} {errors}", dir.display()))?;
    if !errors.is_empty() {
        return Err(errors);
    }
    println!("Save write (as an autosave): {ms:.2} ms");
    Ok(())
}

/// Prints the median and p95 of `times` and returns the median.
fn row(label: &str, times: &mut [f64]) -> f64 {
    times.sort_by(f64::total_cmp);
    let (median, p95) = (quantile(times, 0.5), quantile(times, 0.95));
    println!("{label:<16}{median:>10.3}{p95:>10.3}");
    median
}

/// Fails if `value` is over `max` (or `max` is not a number); no limit, no check.
fn check(what: &str, value: f64, unit: &str, max: Option<f64>) -> Result<(), String> {
    match max {
        Some(max) if value.is_nan() || max.is_nan() || value > max => Err(format!(
            "{what} {value:.2} {unit} is over the limit {max} {unit}"
        )),
        _ => Ok(()),
    }
}

/// The one clock of the workspace outside `app` (WS-02 §3.1 lint scope, POAM #38).
#[allow(clippy::disallowed_types, clippy::disallowed_methods)] // bench timing; never reaches sim state
fn now() -> std::time::Instant {
    std::time::Instant::now()
}

#[allow(clippy::disallowed_types)] // bench timing; never reaches sim state
fn ms_since(start: std::time::Instant) -> f64 {
    (now() - start).as_secs_f64() * 1e3
}

#[cfg(test)]
mod tests {
    use super::*;

    /// ARC-090: a limit fails only above it, and never without one.
    #[test]
    fn arc_090_limits() {
        assert!(check("x", 10.0, "ms", None).is_ok());
        assert!(check("x", 10.0, "ms", Some(10.0)).is_ok());
        assert!(check("x", 10.1, "ms", Some(10.0)).is_err());
        assert!(check("x", 1.0, "ms", Some(f64::NAN)).is_err());
    }
}
