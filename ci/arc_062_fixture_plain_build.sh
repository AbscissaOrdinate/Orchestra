#!/usr/bin/env bash
# ARC-062, POAM #47: the save fixture has the layout of a build without `stubs`. The tests are
# always built with them, so compare the fixture world's hash with the stub-free `orchestra` binary.
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(sed -nE 's/^pub const SAVE_FORMAT_VERSION: u32 = ([0-9]+);/\1/p' crates/sim-core/src/save.rs)
want=$(cat "crates/sim-core/tests/fixtures/save_v$version.hash")
got=$(cargo run --locked -q -p orchestra-cli -- run --content crates/sim-core/tests/content --scenario test --seed 7 --ticks 0)
[[ "$got" == "$want" ]] || { echo "ARC-062 FAIL: stub-free tick-0 hash $got, fixture v$version world $want"; exit 1; }
echo "ARC-062: the v$version fixture world matches the stub-free build"
