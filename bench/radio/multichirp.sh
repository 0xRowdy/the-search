#!/usr/bin/env bash
# Simulated chirps, |drift| <= 10 Hz/s, S/N 10, every tool. Output: out/multichirp.csv
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); . "$here/env.sh"
in=$BENCH/data/gbt-chirp80-0.0020V-6002.20-6003.80-m10.0-10.0-Hzsec-45.81sec-1024K-Nsti-16.rawspec.0000.h5
out=$BENCH/out/multichirp; mkdir -p "$out"
[ $# -gt 0 ] || set -- seticore seticore2 turboseti-rs-cpu turboseti-rs-compat-cpu turboseti-cpu hyperseti bliss bliss-nofilter the-search
for t in "$@"; do
  COARSE=4 MAXDRIFT=10 timeout 100 "$here/run.sh" "$t" "$in" 10 "$out/$t" > "$BENCH/logs/mc-$t.log" 2>&1 || echo "$t failed: $?"
done
"$BENCH/envs/turboseti/bin/python" "$here/multichirp.py" "$out" > "$BENCH/out/multichirp.csv"
