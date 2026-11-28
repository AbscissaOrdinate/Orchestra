#!/usr/bin/env bash
# ARC-030: all randomness in sim-core comes from `RngFactory::stream` or `worldgen_stream`
# (src/rng.rs). No other `SeedableRng` constructor appears in crates/sim-core/src/. Scoped to
# src/ because tests may seed ChaCha8Rng directly (POAM #47). Thread-local and OS RNGs are
# also banned by the ARC-004 clippy lints.
set -euo pipefail
cd "$(dirname "$0")/.."

pattern='SeedableRng|seed_from_u64|from_seed|from_rng|from_os_rng|try_from_os_rng|thread_rng|rand::rng\('
hits=$(grep -rnE "$pattern" crates/sim-core/src --include='*.rs' | grep -v '^crates/sim-core/src/rng.rs:' || true)
if [[ -n "$hits" ]]; then
  echo "ARC-030: RNG constructed outside crates/sim-core/src/rng.rs:"
  echo "$hits"
  exit 1
fi
echo "ARC-030: no SeedableRng constructor in crates/sim-core/src outside rng.rs"
