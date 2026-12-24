//! `orchestra`: the headless CLI (WS-02 §3.9). `run`, `validate` and `batch` (M4f, ARC-070/071) and
//! `bench` (M4h, ARC-090/091); `replay`, `export` and `explain` follow in later increments.
mod batch;
mod bench;

use clap::{Args, Parser, Subcommand};
use sim_core::{
    Content, History, HistoryConfig, InputLog, PolityId, Tick, hash_hex, state_hash, worldgen_for,
};
use std::path::{Path, PathBuf};

#[derive(Parser)]
#[command(
    name = "orchestra",
    version,
    about = "Orchestra headless simulation CLI"
)]
struct Cli {
    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// Load and validate a scenario; print every error and exit non-zero on any.
    Validate(ValidateArgs),
    /// Run headless and print the final state hash.
    Run(RunArgs),
    /// N independent runs summarized as JSON (identical for any thread count).
    Batch(batch::BatchArgs),
    /// Time ticks and stages and measure a snapshot; fails only over a given limit.
    Bench(bench::BenchArgs),
}

/// Where the content is and which scenario to load; shared by every command that loads content.
#[derive(Args)]
pub struct ContentArgs {
    /// Content root (§3.1 layout).
    #[arg(long, default_value = "content")]
    content: PathBuf,
    #[arg(long)]
    scenario: String,
}

#[derive(Args)]
struct ValidateArgs {
    #[command(flatten)]
    content: ContentArgs,
}

#[derive(Args)]
struct RunArgs {
    #[command(flatten)]
    content: ContentArgs,
    #[arg(long)]
    seed: u64,
    #[arg(long)]
    ticks: u32,
    /// The player's polity (content ID); default none, so every polity is AI.
    #[arg(long)]
    player: Option<String>,
    /// Input log (postcard `InputLog`): player orders with the tick each is submitted in.
    #[arg(long)]
    inputs: Option<PathBuf>,
    /// Write the final state as a save (with the input log and checkpoints).
    #[arg(long)]
    save: Option<PathBuf>,
    /// Record a state-hash checkpoint every k ticks in the saved input log.
    #[arg(long, default_value_t = 0)]
    hash_every: u32,
    #[arg(long, default_value_t = 12)]
    ring: u8,
    #[arg(long, default_value_t = 12)]
    autosave_every: u8,
}

fn main() {
    let result = match Cli::parse().command {
        Command::Validate(a) => validate(a),
        Command::Run(a) => run(a),
        Command::Batch(a) => batch::batch(a),
        Command::Bench(a) => bench::bench(a),
    };
    if let Err(e) = result {
        eprintln!("error: {e}");
        std::process::exit(1);
    }
}

/// Loads and validates the scenario; every content error is in the message (ARC-051).
pub fn load(content: &Path, scenario: &str) -> Result<Content, String> {
    Content::load(content, scenario).map_err(|e| e.to_string())
}

/// The `PolityId` of content ID `id`, if given (`--player`).
pub fn player(content: &Content, id: Option<&str>) -> Result<Option<PolityId>, String> {
    id.map(|id| {
        content
            .polity_id(id)
            .ok_or_else(|| format!("--player {id}: no such polity"))
    })
    .transpose()
}

fn validate(a: ValidateArgs) -> Result<(), String> {
    let content = load(&a.content.content, &a.content.scenario)?;
    println!(
        "ok: {} ({} polities, content hash {})",
        a.content.scenario,
        content.polities.len(),
        hash_hex(&content.hash)
    );
    Ok(())
}

fn run(a: RunArgs) -> Result<(), String> {
    let content = load(&a.content.content, &a.content.scenario)?;
    let player = player(&content, a.player.as_deref())?;
    let world = worldgen_for(&content, a.seed, player).map_err(|e| e.to_string())?;
    let config = HistoryConfig {
        ring: a.ring,
        autosave_every: a.autosave_every,
        ..HistoryConfig::default()
    };
    let mut history = History::new(world, config)
        .map_err(|e| format!("{e:?}"))?
        .with_checkpoints(a.hash_every);
    let orders = match &a.inputs {
        Some(path) => InputLog::from_bytes(&read(path)?)
            .map_err(|e| e.to_string())?
            .orders_by_tick(),
        None => Default::default(),
    };
    for _ in 0..a.ticks {
        let tick: Tick = history.current().header.tick;
        // The CLI chooses its own length, past the scenario's end if asked (§3.3).
        history.step_unbounded(orders.get(&tick).map_or(&[][..], Vec::as_slice));
    }
    let world = history.current();
    println!("{}", hash_hex(&state_hash(world)));
    if let Some(path) = &a.save {
        std::fs::write(path, history.save().to_bytes())
            .map_err(|e| format!("{}: {e}", path.display()))?;
    }
    Ok(())
}

fn read(path: &Path) -> Result<Vec<u8>, String> {
    std::fs::read(path).map_err(|e| format!("{}: {e}", path.display()))
}
