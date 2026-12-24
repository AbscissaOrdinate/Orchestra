//! `orchestra batch` (WS-02 §3.9, ARC-071): N independent single-threaded runs, summarized per
//! metric and sampled tick. Runs are numbered, and results are gathered by run index, so the
//! summary is identical for any `--threads`.
use crate::{ContentArgs, load, player};
use clap::Args;
use serde_json::{Map, Value, json};
use sim_core::{Content, Owner, PolityId, VarKey, explain, step, worldgen_for};
use std::borrow::Cow;
use std::panic::{AssertUnwindSafe, catch_unwind};
use std::path::PathBuf;
use std::sync::atomic::{AtomicUsize, Ordering};

#[derive(Args)]
pub struct BatchArgs {
    #[command(flatten)]
    content: ContentArgs,
    /// Number of runs; run i uses seed `seed_base + i`.
    #[arg(long)]
    runs: usize,
    #[arg(long)]
    seed_base: u64,
    #[arg(long)]
    ticks: u32,
    /// Variables to summarize, as `<polity id>.<block>.<field>` (e.g. `polity.x.agg.gdp`).
    #[arg(long, value_delimiter = ',', required = true)]
    metrics: Vec<String>,
    /// Ticks to sample, counted as ticks already run; default the final tick.
    #[arg(long, value_delimiter = ',')]
    at: Vec<u32>,
    /// Worker threads; default one per core. The output never depends on it.
    #[arg(long)]
    threads: Option<usize>,
    /// The player's polity (content ID); default none.
    #[arg(long)]
    player: Option<String>,
    #[arg(long)]
    out: PathBuf,
}

/// `[sampled tick][metric]`, `NaN` where the variable is not finite.
type Sample = Vec<Vec<f64>>;

pub fn batch(a: BatchArgs) -> Result<(), String> {
    if a.runs == 0 {
        return Err("--runs must be at least 1".into());
    }
    let content = load(&a.content.content, &a.content.scenario)?;
    let player = player(&content, a.player.as_deref())?;
    let at = sample_ticks(&a.at, a.ticks)?;
    let keys = a
        .metrics
        .iter()
        .map(|m| metric_key(&content, m))
        .collect::<Result<Vec<_>, _>>()?;
    let probe = worldgen_for(&content, a.seed_base, player).map_err(|e| e.to_string())?;
    if let Some(i) = keys.iter().position(|k| explain(&probe, k).is_none()) {
        return Err(format!("--metrics {}: no such variable", a.metrics[i]));
    }
    let threads = a
        .threads
        .unwrap_or_else(|| std::thread::available_parallelism().map_or(1, usize::from));
    let results = run_all(a.runs, threads, |i| {
        one_run(
            &content,
            a.seed_base.wrapping_add(i as u64),
            player,
            &at,
            &keys,
        )
    });
    let metrics: Map<String, Value> = a
        .metrics
        .iter()
        .enumerate()
        .map(|(m, name)| {
            let ticks: Map<String, Value> = at
                .iter()
                .enumerate()
                .map(|(t, tick)| {
                    let values = results.iter().flatten().map(|s| s[t][m]);
                    let finite: Vec<f64> = values.filter(|v| v.is_finite()).collect();
                    let failed = a.runs - finite.len();
                    (tick.to_string(), summarize(finite, failed))
                })
                .collect();
            (name.clone(), Value::Object(ticks))
        })
        .collect();
    let summary = json!({
        "scenario": a.content.scenario,
        "seed_base": a.seed_base,
        "runs": a.runs,
        "ticks": a.ticks,
        "player": a.player,
        "metrics": metrics,
    });
    let text = serde_json::to_string_pretty(&summary).map_err(|e| e.to_string())? + "\n";
    std::fs::write(&a.out, text).map_err(|e| format!("{}: {e}", a.out.display()))
}

/// Sorted, distinct sample ticks, each within the run; the final tick if none are given.
fn sample_ticks(at: &[u32], ticks: u32) -> Result<Vec<u32>, String> {
    let mut at = if at.is_empty() {
        vec![ticks]
    } else {
        at.to_vec()
    };
    at.sort_unstable();
    at.dedup();
    match at.last() {
        Some(&last) if last > ticks => Err(format!("--at {last} is past --ticks {ticks}")),
        _ => Ok(at),
    }
}

fn metric_key(content: &Content, metric: &str) -> Result<VarKey, String> {
    let mut parts = metric.rsplitn(3, '.');
    let (Some(field), Some(block), Some(owner)) = (parts.next(), parts.next(), parts.next()) else {
        return Err(format!(
            "--metrics {metric}: expected <polity id>.<block>.<field>"
        ));
    };
    let polity: PolityId = content
        .polity_id(owner)
        .ok_or_else(|| format!("--metrics {metric}: no polity {owner}"))?;
    Ok(VarKey {
        owner: Owner::Polity(polity),
        block: Cow::Owned(block.to_string()),
        field: Cow::Owned(field.to_string()),
    })
}

/// One headless run (no orders; every polity but the player is AI), sampled at `at`.
fn one_run(
    content: &Content,
    seed: u64,
    player: Option<PolityId>,
    at: &[u32],
    keys: &[VarKey],
) -> Sample {
    let mut world = worldgen_for(content, seed, player).expect("worldgen succeeded for the probe");
    let last = at.last().copied().unwrap_or(0);
    let mut samples = Vec::new();
    for tick in 0..=last {
        if at.contains(&tick) {
            samples.push(
                keys.iter()
                    .map(|k| explain(&world, k).map_or(f64::NAN, |b| b.total))
                    .collect(),
            );
        }
        if tick < last {
            step(&mut world, &[]);
        }
    }
    samples
}

/// Runs `f(0..runs)` on `threads` workers that take the next run number as they free up, and
/// returns the results in run order. A run that panics is `None`.
fn run_all<F: Fn(usize) -> Sample + Sync>(
    runs: usize,
    threads: usize,
    f: F,
) -> Vec<Option<Sample>> {
    let next = AtomicUsize::new(0);
    let mut done: Vec<(usize, Option<Sample>)> = std::thread::scope(|scope| {
        let workers: Vec<_> = (0..threads.max(1))
            .map(|_| {
                scope.spawn(|| {
                    let mut out = Vec::new();
                    loop {
                        let i = next.fetch_add(1, Ordering::Relaxed);
                        if i >= runs {
                            break out;
                        }
                        out.push((i, catch_unwind(AssertUnwindSafe(|| f(i))).ok()));
                    }
                })
            })
            .collect();
        workers
            .into_iter()
            .flat_map(|w| w.join().expect("workers catch their panics"))
            .collect()
    });
    done.sort_by_key(|(i, _)| *i);
    done.into_iter().map(|(_, r)| r).collect()
}

/// The `q` quantile of ascending `values`, interpolated linearly between order statistics. Panics
/// if empty.
pub fn quantile(values: &[f64], q: f64) -> f64 {
    let h = (values.len() - 1) as f64 * q;
    let (lo, hi) = (h.floor() as usize, h.ceil() as usize);
    values[lo] + (h - lo as f64) * (values[hi] - values[lo])
}

/// §3.9 statistics over the finite values of one (metric, tick); `failed` counts the runs that
/// panicked or gave a non-finite value. `sd` is the sample deviation.
fn summarize(mut values: Vec<f64>, failed: usize) -> Value {
    values.sort_by(f64::total_cmp);
    let n = values.len();
    let mean = (n > 0).then(|| values.iter().sum::<f64>() / n as f64);
    let sd = mean.filter(|_| n > 1).map(|m| {
        let ss: f64 = values.iter().map(|v| (v - m) * (v - m)).sum();
        (ss / (n - 1) as f64).sqrt()
    });
    let quantile = |q: f64| (n > 0).then(|| quantile(&values, q));
    json!({
        "n": n,
        "failed": failed,
        "mean": mean,
        "sd": sd,
        "min": values.first(),
        "p5": quantile(0.05),
        "p50": quantile(0.5),
        "p95": quantile(0.95),
        "max": values.last(),
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    /// ARC-071: a panicking run is `None`, and the results are the same for any thread count.
    #[test]
    fn arc_071_run_all_orders_by_run_and_catches_panics() {
        let f = |i: usize| {
            assert!(!i.is_multiple_of(3), "run {i} fails on purpose");
            vec![vec![i as f64]]
        };
        let one = run_all(10, 1, f);
        let four = run_all(10, 4, f);
        assert_eq!(one, four);
        let failed: Vec<usize> = (0..10).filter(|&i| one[i].is_none()).collect();
        assert_eq!(failed, [0, 3, 6, 9]);
        assert_eq!(one[4], Some(vec![vec![4.0]]));
    }

    /// ARC-071: statistics of 1..=5 (sample sd, linear percentiles), and an empty cell is null.
    #[test]
    fn arc_071_summarize_known_values_and_empty() {
        let s = summarize(vec![5.0, 1.0, 3.0, 2.0, 4.0], 2);
        assert_eq!(s["n"], 5);
        assert_eq!(s["failed"], 2);
        assert_eq!(s["mean"], 3.0);
        assert_eq!(s["sd"], 2.5_f64.sqrt());
        assert_eq!(
            (s["min"].as_f64(), s["max"].as_f64()),
            (Some(1.0), Some(5.0))
        );
        assert_eq!(s["p50"], 3.0);
        assert!((s["p5"].as_f64().unwrap() - 1.2).abs() < 1e-12);
        assert!((s["p95"].as_f64().unwrap() - 4.8).abs() < 1e-12);
        let empty = summarize(Vec::new(), 7);
        assert_eq!(
            (empty["n"].as_u64(), empty["failed"].as_u64()),
            (Some(0), Some(7))
        );
        assert!(empty["mean"].is_null() && empty["max"].is_null());
    }

    #[test]
    fn arc_071_sample_ticks_default_sorted_and_bounded() {
        assert_eq!(sample_ticks(&[], 12).unwrap(), [12]);
        assert_eq!(sample_ticks(&[6, 3, 6], 12).unwrap(), [3, 6]);
        assert!(sample_ticks(&[13], 12).is_err());
    }
}
