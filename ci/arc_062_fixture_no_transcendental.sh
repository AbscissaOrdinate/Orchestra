#!/usr/bin/env bash
# ARC-062: the save fixture world (tick-0 worldgen) uses no transcendental functions, so its
# bytes are identical on every platform. Worldgen, RNG and state code may not call them.
set -euo pipefail
cd "$(dirname "$0")/.."
hits=$(grep -nE '\.(exp|exp2|ln|log|log2|log10|powf|powi|sqrt|cbrt|sin|cos|tan|tanh|atan2?)\(|LogNormal|Normal' \
  crates/sim-core/src/{worldgen,rng,state,graph,subsystems}.rs || true)
if [[ -n "$hits" ]]; then
  echo "ARC-062 FAIL: transcendental function in fixture-building code:"; echo "$hits"; exit 1
fi
echo "ARC-062: fixture-building code has no transcendental functions"
