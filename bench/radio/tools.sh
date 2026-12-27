# shellcheck shell=bash
# One function per tool configuration:  run_<tool> <input> <snr> <output-prefix>
# All search |drift| <= 4 Hz/s and otherwise keep the tool's defaults. Set PHASES=1 to report start-up and read time.
# Every tool writes <output-prefix>.dat (hyperseti: .csv, The Search: .json).
MAXDRIFT=${MAXDRIFT:-4}
SRC=$BENCH/src
SHIM=${PHASES:+LD_PRELOAD=$BENCH/scripts/h5read_shim.so}

_turboseti() { # gpu-flag input snr prefix
  local d; d=$(mktemp -d "$BENCH/tmp/ts.XXXX")
  local run=("$BENCH/envs/turboseti/bin/turboSETI")
  [ -z "${PHASES:-}" ] || run=("$BENCH/envs/turboseti/bin/python" "$BENCH/scripts/phases_py.py" turbo_seti.find_doppler.seti_event:main)
  LD_LIBRARY_PATH=$TURBOSETI_CUDA "${run[@]}" "$2" -M "$MAXDRIFT" -s "$3" -g "$1" -o "$d" -l warning
  mv "$d"/*.dat "$4.dat"; rm -rf "$d"
}
run_turboseti-cpu() { _turboseti n "$@"; }
run_turboseti-gpu() { _turboseti y "$@"; }
_rs() { # extra-flags input snr prefix
  # SETI_PROFIL is tested for presence, not value, so set it only when profiling. $1 is split on purpose.
  # shellcheck disable=SC2086
  env ${PHASES:+SETI_PROFIL=1} "$SRC/turboSETI-rs/target/release/turboSETI-rs" "$2" 1 "$3" "$MAXDRIFT" "$4.dat" $1
}
run_turboseti-rs-cpu() { _rs "" "$@"; }
run_turboseti-rs-gpu() { _rs "--gpu" "$@"; }
run_turboseti-rs-compat-cpu() { _rs "--compat-turboseti" "$@"; }
run_turboseti-rs-compat-gpu() { _rs "--compat-turboseti --gpu" "$@"; }
run_hyperseti() {
  local run=("$BENCH/envs/hyperseti/bin/findET")
  [ -z "${PHASES:-}" ] || run=("$BENCH/envs/hyperseti/bin/python" "$BENCH/scripts/phases_py.py" hyperseti.findET:cmd_tool)
  "${run[@]}" "$1" --max-dd "$MAXDRIFT" --threshold "$2" -o "$3.csv" -t csv -l warning
}
# The next three run inside the container.
run_seticore()  { env $SHIM "$SRC/seticore/build-bench/seticore"   "$1" --max_drift "$MAXDRIFT" --snr "$2" --output "$3.dat"; }
run_seticore2() { env $SHIM "$SRC/seticore2/build-bench/seticore2" "$1" --max_drift "$MAXDRIFT" --snr "$2" --output "$3.dat"; }
# --nchan-per-coarse is what bliss detects by itself on the 18 s GBT files; on the 5.7 s multichirp file it guesses 262144.
# bliss removes hits by default when under 10% of the track's samples were sigma-clipped (above 4 sigma each), which
# removes weak and drifting signals. "bliss-nofilter" switches only that off.
run_bliss-nofilter() { BLISS_ARGS=--nofilter-sigmaclip run_bliss "$@"; }
run_bliss() {
  local n=${COARSE:-64}; [ -n "$n" ] || n=64
  env $SHIM "$SRC/bliss/build-bench/bliss/bliss_find_hits" "$1" --nchan-per-coarse 1048576 -c 0 --number-coarse "$n" -md "-$MAXDRIFT" -MD "$MAXDRIFT" -s "$2" ${BLISS_ARGS:-} -o "$3.dat" dat
}
# The Search prints its report; S/N picks the program built for it (install/the-search.sh). It has no --max-drift option:
# 392 steps of 0.0102 Hz/s = 4.0 Hz/s is built in. "cadence" gives it all six scans; the others see one.
_the_search() { "$BENCH/envs/the-search/$1" radio "${@:3}" --json > "$2.json"; }
run_the-search() { _the_search "the-search-$2" "$3" "$1"; }
run_the-search-noinj() { _the_search "the-search-noinj-$2" "$3" "$1"; }
# Start-up and SHA-256 only: PR #7 refuses the injected file, but hashes all 3.25 GB of it first. Exit code 1 is the refusal.
run_the-search-digest() { "$BENCH/envs/the-search/the-search-$2" radio "$1" --json > "$3.json" || [ $? = 1 ]; }
run_the-search-cadence() { _the_search "the-search-$2" "$3" "${1%/*}"/blc44_guppi_59103_*.fil; }
in_box() { case $1 in seticore|seticore2|bliss|bliss-nofilter) return 0;; *) return 1;; esac; }
