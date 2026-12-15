//! Tauri 2 hello-world (WS-02 §3.10, ARC-100): two commands that call sim-core.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

#[tauri::command]
fn sim_version() -> String {
    sim_core::version().to_string()
}

/// The tick-0 state hash of the first scenario in `content/scenarios` (sorted by file name), so
/// the UI shows the same value as `orchestra run --scenario <it> --seed <seed> --ticks 0`
/// (POAM #37). The seed arrives as a JS number, so it is exact only below 2^53.
#[tauri::command]
fn new_world_hash(seed: u64) -> Result<String, String> {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../content");
    let mut scenarios: Vec<String> = std::fs::read_dir(root.join("scenarios"))
        .map_err(|e| e.to_string())?
        .filter_map(|e| e.ok()?.path().file_stem()?.to_str().map(str::to_owned))
        .collect();
    scenarios.sort();
    let scenario = scenarios
        .first()
        .ok_or("no scenario in content/scenarios")?;
    sim_core::new_world_hash(&root, scenario, seed).map_err(|e| e.to_string())
}

// The ARC-004 bans in the root clippy.toml are for sim-core; tauri's generated context uses HashMap.
#[allow(clippy::disallowed_types)]
fn main() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![sim_version, new_world_hash])
        .run(tauri::generate_context!())
        .expect("error while running the Orchestra app");
}
