#!/usr/bin/env bash
# RUNS (default 3) instrumented runs per tool on scan 0014 (.h5), full logs kept.   phases.sh <log-dir> <tool>...
# Summarise with phases.py. Instrumented runs are separate from the timed runs, and go through the same idle and
# disturbance checks (time_tool.py): a disturbed run is repeated and its log overwritten.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); . "$here/env.sh"; . "$here/tools.sh"
scan=$BENCH/derived/blc44_guppi_59103_03070_DIAG_TIC159107668_0014.rawspec.0000.h5
out=$1; shift; mkdir -p "$out"
for t in "$@"; do
  for i in $(seq "${RUNS:-3}"); do
    cmd=(env PHASES=1 python3 "$here/time_tool.py" --label "$t" --input "$scan" --out "$out/runs.csv" --log "$out/$t.$i.log"
      --runs 1 --wait "${WAIT:-0}" --no-warmup -- "$here/run.sh" "$t" "$scan" 10 "$BENCH/out/timing/phase-$t")
    if in_box "$t"; then in_container "${cmd[@]}"; else "${cmd[@]}"; fi
  done
done
