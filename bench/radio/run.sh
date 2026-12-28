#!/usr/bin/env bash
# Run one tool once:  run.sh <tool> <input> <snr> <output-prefix>
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
. "$here/env.sh"; . "$here/tools.sh"
if in_box "$1" && [ ! -f /.dockerenv ]; then
  in_container env PHASES="${PHASES:-}" MAXDRIFT="$MAXDRIFT" COARSE="${COARSE:-}" "$here/run.sh" "$@"
else
  # Launch time for the phase reports (CLOCK_MONOTONIC), taken here so that container start-up is not counted.
  if [ -n "${PHASES:-}" ]; then BENCH_T0=$(python3 -c "import time; print(time.monotonic())"); export BENCH_T0; fi
  "run_$1" "${@:2}"
fi
