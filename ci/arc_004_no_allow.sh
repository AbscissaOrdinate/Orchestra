#!/usr/bin/env bash
# ARC-004: no lint opt-out for the banned types and methods anywhere in sim-core (§3.1 lint scope).
# Reads whole files, so an attribute split over several lines is caught too.
set -euo pipefail
cd "$(dirname "$0")/.."
hits=$(find crates/sim-core -name '*.rs' -print0 | sort -z |
  xargs -0 perl -0777 -ne 'print "$ARGV: $1(... clippy::disallowed_ ...)\n" while /\b(allow|expect)\s*\([^)]*clippy::disallowed_/g')
if [[ -n "$hits" ]]; then echo "ARC-004 FAIL: sim-core may not opt out of the bans:"; echo "$hits"; exit 1; fi
echo "ARC-004: no allow(clippy::disallowed_*) in sim-core"
