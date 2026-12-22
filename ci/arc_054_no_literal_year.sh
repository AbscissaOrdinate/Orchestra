#!/usr/bin/env bash
# ARC-054(b): sim code holds no calendar year. Fails on an integer literal in 1800-2199 on a
# non-comment line of crates/{sim-core,cli}/src outside `#[cfg(test)]` items, unless the line ends
# with `// arc-054: not a year`. Checks itself on a probe first.
set -euo pipefail
cd "$(dirname "$0")/.."
scan() {
  perl -ne '
    if ($. == 1) { $skip = 0; $depth = 0; $open = 0 }
    if (!$skip && /^\s*#\[cfg\(test\)\]/) { $skip = 1; $depth = 0; $open = 0; next }
    ($code = $_) =~ s{//.*}{};
    if ($skip) {                                   # the item after #[cfg(test)], to its closing brace or `;`
      $open ||= $code =~ /\{/;
      $depth += ($code =~ tr/{//) - ($code =~ tr/}//);
      $skip = 0 if $depth <= 0 && ($open || $code =~ /;\s*$/);
      next;
    }
    next if m{// arc-054: not a year\s*$};
    $code =~ s/(?<=\d)_(?=\d)//g;                  # 1_955 is 1955
    print "$ARGV:$.: $_" if $code =~ /(?<![\w.])(1[89]\d\d|2[01]\d\d)(?:_?[iu](?:8|16|32|64|128|size))?(?!\w|\.\d)/;
  } continue { close ARGV if eof;
  ' "$@"
}
probe=$(mktemp -d); trap 'rm -rf "$probe"' EXIT
cat > "$probe/bad.rs" <<'RS'
let a = 1955;
let b = 1_980i32;
let c = 2060..2070;
RS
cat > "$probe/good.rs" <<'RS'
// 1955 in a comment
let a = 6371.0 + 1955.5 + 21990.0;
let b = 2000; // arc-054: not a year
#[cfg(test)]
mod tests {
    const Y: i32 = 1955;
}
RS
[[ $(scan "$probe/bad.rs" | wc -l) -eq 3 && -z $(scan "$probe/good.rs") ]] || { echo "ARC-054: the check itself is broken"; exit 1; }
hits=$(find crates/sim-core/src crates/cli/src -name '*.rs' -print0 | sort -z | xargs -0 bash -c "$(declare -f scan); scan \"\$@\"" _)
if [[ -n "$hits" ]]; then echo "ARC-054 FAIL: literal year in sim code:"; echo "$hits"; exit 1; fi
echo "ARC-054: no literal year in crates/{sim-core,cli}/src"
