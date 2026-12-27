#!/usr/bin/env bash
# Run every tool on the injected and the control scan at a given threshold per tool. Not timed; a log line records seconds.
#   [WHICH=inj] completeness_runs.sh <tag> tool=snr [tool=snr ...]       output: out/completeness/<tag>/<tool>.<inj|ctl>.{dat,csv,json}
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); . "$here/env.sh"
tag=$1; shift
dir=$BENCH/out/completeness/$tag; mkdir -p "$dir"
declare -A file=([inj]=$BENCH/data/power_law_blc73_guppi_58832_16209_MESSIER031_0057.rawspec.0000.h5
                 [ctl]=$BENCH/data/blc73_guppi_58832_16209_MESSIER031_0057.gpuspec.0000.h5)
for pair in "$@"; do
  tool=${pair%%=*} snr=${pair#*=}
  # Same samples in a file The Search can open (plain_h5.py).
  case $tool in the-search*) file[inj]=$BENCH/derived/power_law_blc73_0057.plain.h5;; esac
  for which in ${WHICH:-inj ctl}; do
    s=$(date +%s)
    timeout "${LIMIT:-900}" "$here/run.sh" "$tool" "${file[$which]}" "$snr" "$dir/$tool.$which" > "$BENCH/logs/comp-$tag-$tool-$which.log" 2>&1
    code=$?
    if [ -f "$dir/$tool.$which.json" ]; then n=$(grep -o '"summary":"A tone at' "$dir/$tool.$which.json" | wc -l)
    else n=$(cat "$dir/$tool.$which".{dat,csv} 2>/dev/null | grep -vc '^#\|drift_rate'); fi
    echo "$tag,$tool,$which,$snr,$code,$(( $(date +%s) - s )),$n" | tee -a "$dir/runs.csv"
  done
done
