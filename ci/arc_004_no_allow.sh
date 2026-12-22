#!/usr/bin/env bash
# ARC-004: no lint opt-out for the banned types and methods anywhere in sim-core (§3.1 lint scope).
set -euo pipefail
cd "$(dirname "$0")/.."
if grep -rnE '(allow|expect)\(.*clippy::disallowed_' crates/sim-core/ --include='*.rs' --include='*.toml'; then
  echo "ARC-004 FAIL: sim-core may not allow clippy::disallowed_*"; exit 1
fi
echo "ARC-004: no allow(clippy::disallowed_*) in sim-core"
