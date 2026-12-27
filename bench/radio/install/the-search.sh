#!/usr/bin/env bash
# The Search, built from one commit.   the-search.sh <commit> [snr ...]
# Its command line has no threshold option: `min_snr` is a constant in cli/main.blood, 8.0 as shipped. For every S/N given
# after the commit, a second program is built with only that constant changed. "the-search-noinj-<snr>" also leaves out the
# search's own injection test, which no other tool here has. The compiler is installed under $BENCH too.
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd)/../env.sh"
commit=$1; shift
src=$BENCH/src/the-search out=$BENCH/envs/the-search-${commit:0:7}
[ -d "$src" ] || git clone -q https://github.com/0xRowdy/the-search "$src"
git -C "$src" fetch -q origin; git -C "$src" checkout -qf "$commit"
PATH=$("$src/tools/install-blood.sh" "$BENCH/envs/blood-0.0.24"):$PATH
mkdir -p "$out"; cd "$src"
[ ! -f package.lock ] || blood pkg fetch
build() { blood build cli.main -o "$out/$1"; echo "$1 $(sha256sum < "$out/$1" | cut -c1-16)"; }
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
build the-search-8.0
for snr in "$@"; do
  value=$snr; [[ $snr = *.* ]] || value=$snr.0        # Blood wants a decimal point; the program keeps the name given
  one "min_snr: 8.0" "min_snr: $value" cli/main.blood; build "the-search-$snr"; git checkout -q -- cli
done
for snr in 8.0 10; do
  [ "$snr" = 8.0 ] || one "min_snr: 8.0" "min_snr: $snr.0" cli/main.blood
  one "if index % apart == apart / 2 {" "if index == plan.nchans {" radio/survey.blood
  build "the-search-noinj-$snr"; git checkout -q -- cli radio
done
ln -sfn "$out" "$BENCH/envs/the-search"       # the commit that tools.sh runs
{ git rev-parse HEAD; blood --version; } > "$out/version.txt"; cat "$out/version.txt"
