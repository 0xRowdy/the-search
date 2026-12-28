#!/usr/bin/env bash
# The Search as released, and copies of it with another threshold.   the-search.sh <tag> <sha256 of the Linux package> [snr ...]
# the-search-8.0 is the released program itself. Its command line has no threshold option: `min_snr` is a constant in
# cli/main.blood, 8.0 as released. For every S/N given, a program is built from the tag with only that constant changed.
# the-search-built-8.0 is built from the tag unchanged, to compare such a build with the released program.
# the-search-noinj-<snr> leaves out the search's own injection test, which no other tool here has.
# The compiler is installed under $BENCH too.   Who built the package:  gh attestation verify FILE --repo 0xRowdy/the-search
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd)/../env.sh"
tag=$1 sha=$2; shift 2
name=the-search-$tag-linux-x64
src=$BENCH/src/the-search out=$BENCH/envs/the-search-$tag
mkdir -p "$out"
[ -f "$out/$name.tar.gz" ] || curl -fsSL -o "$out/$name.tar.gz" "https://github.com/0xRowdy/the-search/releases/download/$tag/$name.tar.gz"
echo "$sha  $out/$name.tar.gz" | sha256sum -c
tar -xzf "$out/$name.tar.gz" -C "$out"
ln -sfn "$name/the-search" "$out/the-search-8.0"
[ -d "$src" ] || git clone -q https://github.com/0xRowdy/the-search "$src"
git -C "$src" fetch -q --tags origin; git -C "$src" checkout -qf "$tag"
PATH=$("$src/tools/install-blood.sh" "$BENCH/envs/blood-0.0.24"):$PATH
cd "$src"
[ ! -f package.lock ] || blood pkg fetch
build() { blood build cli.main -o "$out/$1"; }
one() { # pattern replacement file: must match exactly once
  [ "$(grep -cF "$1" "$3")" = 1 ] || { echo "expected exactly one '$1' in $3" >&2; exit 1; }
  python3 - "$@" <<'P'
import sys
a, b, f = sys.argv[1:]
s = open(f).read()
open(f, "w").write(s.replace(a, b))
P
}
[ -z "$(git status --porcelain cli radio evidence)" ]
build the-search-built-8.0
for snr in "$@"; do
  value=$snr; [[ $snr = *.* ]] || value=$snr.0        # Blood wants a decimal point; the program keeps the name given
  one "min_snr: 8.0" "min_snr: $value" cli/main.blood; build "the-search-$snr"; git checkout -q -- cli
done
for snr in 8.0 10; do
  [ "$snr" = 8.0 ] || one "min_snr: 8.0" "min_snr: $snr.0" cli/main.blood
  one "if j % apart == apart / 2]" "if j % apart == apart]" radio/survey.blood      # never true: no window is sampled
  build "the-search-noinj-$snr"; git checkout -q -- cli radio
done
ln -sfn "$out" "$BENCH/envs/the-search"       # what tools.sh runs
{ echo "the-search $("$out/the-search-8.0" version), package sha256 $sha"; git rev-parse HEAD; blood --version; } > "$out/version.txt"
cat "$out/version.txt"; (cd "$out" && for p in the-search-*[0-9]; do [ ! -f "$p" ] || echo "$p $(sha256sum < "$p" | cut -c1-16)"; done)
