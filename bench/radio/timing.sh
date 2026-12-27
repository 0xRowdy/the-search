#!/usr/bin/env bash
# Time every tool on scan 0014, one after another. Nothing else should run on the machine.
#   timing.sh <timing.csv> [label ...]        label = tool:format[:snr], default is S/N 10 and the whole list below. RUNS (default 5) per label.
# WAIT (default 0): seconds to wait for a quiet machine before each run. With 0 it looks once and stops if the machine is busy.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); . "$here/env.sh"; . "$here/tools.sh"
csv=$1; shift
scan=blc44_guppi_59103_03070_DIAG_TIC159107668_0014.rawspec.0000
labels=("$@")
[ $# -gt 0 ] || labels=(seticore:h5 seticore2:h5 turboseti-rs-gpu:h5 turboseti-rs-compat-gpu:h5 turboseti-rs-cpu:h5
  turboseti-rs-compat-cpu:h5 turboseti-rs-gpu:fil turboseti-rs-compat-gpu:fil turboseti-rs-cpu:fil turboseti-rs-compat-cpu:fil
  hyperseti:h5 hyperseti:fil turboseti-gpu:h5 bliss:h5 bliss-nofilter:h5 turboseti-cpu:h5
  the-search:h5 the-search-noinj:h5 the-search:fil the-search:h5:8.0 the-search-digest:h5 the-search-cadence:fil:8.0)
mkdir -p "$BENCH/out/timing"
for l in "${labels[@]}"; do
  IFS=: read -r tool fmt snr <<< "$l"
  input=$BENCH/data/$scan.fil; [ "$fmt" = fil ] || input=$BENCH/derived/$scan.h5
  [ "$tool" != the-search-digest ] || input=$BENCH/data/power_law_blc73_guppi_58832_16209_MESSIER031_0057.rawspec.0000.h5
  files=("$input"); [ "$tool" != the-search-cadence ] || files=("$BENCH"/data/blc44_guppi_59103_*.fil)
  opt=(--label "$l" --input "${files[@]}" --out "$csv" --log "$BENCH/logs/timing-$tool-$fmt-${snr:-10}.log" --runs "${RUNS:-5}" --wait "${WAIT:-0}")
  case $tool in the-search*) opt+=(--no-gpu);; *cpu) ;; *) opt+=(--gpu);; esac
  # turboSETI on CPU: numba compiles on every run. The Search: a compiled program. Neither caches anything between runs.
  case $tool in turboseti-cpu|the-search*) opt+=(--no-warmup);; esac
  cmd=("$here/run.sh" "$tool" "$input" "${snr:-10}" "$BENCH/out/timing/$tool-$fmt")
  if in_box "$tool"; then in_container python3 "$here/time_tool.py" "${opt[@]}" -- "${cmd[@]}"
  else python3 "$here/time_tool.py" "${opt[@]}" -- "${cmd[@]}"; fi
done
