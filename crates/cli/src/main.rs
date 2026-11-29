//! `orchestra`: the headless CLI (WS-02 §3.9). `run` (M4e, for ARC-060); the rest arrives in M4f.
use clap::{Args, Parser, Subcommand};
use sim_core::{
    Content, History, HistoryConfig, InputLog, Save, SaveHeader, Tick, hash_hex, state_hash,
    worldgen,
};
use std::path::PathBuf;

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
    /// Run headless and print the final state hash.
    Run(RunArgs),
}

#[derive(Args)]
struct RunArgs {
    /// Content root (§3.1 layout).
    #[arg(long, default_value = "content")]
    content: PathBuf,
    #[arg(long)]
    scenario: String,
    #[arg(long)]
    seed: u64,
    #[arg(long)]
    ticks: u32,
    /// Input log (postcard `InputLog`): player orders keyed by their tick.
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
    let Command::Run(args) = Cli::parse().command;
    if let Err(e) = run(args) {
        eprintln!("error: {e}");
        std::process::exit(1);
    }
}

fn run(a: RunArgs) -> Result<(), String> {
    let content = Content::load(&a.content, &a.scenario).map_err(|e| e.to_string())?;
    let world = worldgen(&content, a.seed).map_err(|e| e.to_string())?;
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
        history.step(orders.get(&tick).map_or(&[][..], Vec::as_slice));
    }
    let world = history.current();
    println!("{}", hash_hex(&state_hash(world)));
    if let Some(path) = &a.save {
        let save = Save {
            header: SaveHeader::new(world),
            world: world.clone(),
            log: history.input_log(),
        };
        std::fs::write(path, save.to_bytes()).map_err(|e| format!("{}: {e}", path.display()))?;
    }
    Ok(())
}

fn read(path: &std::path::Path) -> Result<Vec<u8>, String> {
    std::fs::read(path).map_err(|e| format!("{}: {e}", path.display()))
}
