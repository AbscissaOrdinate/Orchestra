//! Shared helpers: run the built `orchestra` binary against the sim-core test content.
use std::path::PathBuf;
use std::process::{Command, Output};

pub fn content() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../sim-core/tests/content")
}

pub fn orchestra(args: &[&str]) -> Output {
    Command::new(env!("CARGO_BIN_EXE_orchestra"))
        .args(args)
        .output()
        .expect("orchestra runs")
}

/// Runs `command args... --content <test content>`; panics unless the exit status is zero.
pub fn ok(command: &str, args: &[&str]) -> String {
    let content = content();
    let mut all = vec![command];
    all.extend_from_slice(args);
    all.extend_from_slice(&["--content", content.to_str().unwrap()]);
    let out = orchestra(&all);
    assert!(
        out.status.success(),
        "{}",
        String::from_utf8_lossy(&out.stderr)
    );
    String::from_utf8(out.stdout).unwrap()
}
