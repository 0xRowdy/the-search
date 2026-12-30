#!/usr/bin/env bash
#   build.sh --radio FOLDER                    writes the radio/ of the release that everything here is about, to start from
#   build.sh PROGRAM                           builds that release
#   build.sh PROGRAM FOLDER [build options]    the same with your radio/ in it, if it passes the release's own tests of radio/
# The file `release` names the release, and nothing else does. All but radio/*.blood comes from it, whatever this checkout holds: also
# radio/package.blood, whose `caps: []` has the compiler refuse code there that touches a file, the network or another process, and C code.
# Compiler and tests run in a sandbox (bubblewrap) without a network. NO_SANDBOX=1 leaves that out, for a Mac, and NO_TESTS=1 the tests, for a quick look.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
full() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
read -r name commit < "$here/release"
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
mkdir "$work/src" "$work/home"
git -C "$here" cat-file -e "$commit^{commit}" 2>/dev/null || git -C "$here" fetch -q --depth 1 https://github.com/0xRowdy/the-search "$commit"
git -C "$(git -C "$here" rev-parse --show-toplevel)" archive "$commit" | tar -x -C "$work/src"
if [ "$1" = --radio ]; then
  [ ! -e "$2" ] || { echo "$2 is there already" >&2; exit 1; }
  mv "$work/src/radio" "$(full "$2")"; echo "the radio/ of $name is in $2"; exit
fi
to=$(full "$1") from=${2:+$(full "$2")}
blood=$("$work/src/tools/install-blood.sh" ${BLOOD_DIR:+"$BLOOD_DIR"})
(cd "$work/src" && HOME=$work/home "$blood/blood" pkg fetch)         # what the release's package.lock names, by hash
if [ -n "$from" ]; then
  if find "$from" -mindepth 1 -iname '.git*' | grep .; then echo "radio/ may not have files that git itself reads" >&2; exit 1; fi
  if grep -rnE '^ *test\b' --include='*.blood' --exclude='*_tests.blood' "$from"; then echo "tests go into *_tests.blood" >&2; exit 1; fi
  if grep -rnwE 'perf|wait_clock_ns|[a-z_]+_timeout|sleep|wait_cancel|fiber_[a-z]+|carrier_limit|job_id' --include='*.blood' --exclude='*_tests.blood' "$from"; then
    echo "these words can be clocks or tell the number of threads, so radio/ may not have them" >&2; exit 1
  fi
  # `Tasks` knows the number of threads. Honest code only names it in needs { ... }.
  # shellcheck disable=SC2016
  tasks=$(cd "$from"; export LC_ALL=C; grep -ranw Tasks --include='*.blood' --exclude='*_tests.blood' . | sed -E 's/(^|[ :])needs \{[A-Za-z_., ]*\}//g; s/`Tasks`//g' | grep -aw Tasks || true)
  if [ -n "$tasks" ]; then
    echo "$tasks"; echo "Tasks can tell the number of threads, so radio/ may only name it in needs { ... }, on one line, or as \`Tasks\` in a comment" >&2; exit 1
  fi
  find "$work/src/radio" -maxdepth 1 -name '*.blood' ! -name package.blood ! -name '*_tests.blood' -delete
  find "$from" -maxdepth 1 -type f -name '*.blood' ! -name package.blood ! -name '*_tests.blood' -exec cp {} "$work/src/radio/" \;
fi
box() {
  if [ -n "${NO_SANDBOX:-}" ]; then (cd "$work/src" && HOME=$work/home "$@"); else
    bwrap --unshare-all --die-with-parent --new-session --clearenv --setenv PATH /usr/bin:/bin --setenv HOME "$work/home" \
      --ro-bind /usr /usr --ro-bind /lib /lib --ro-bind /lib64 /lib64 --ro-bind /bin /bin --ro-bind-try /etc/alternatives /etc/alternatives \
      --dev /dev --proc /proc --tmpfs /tmp --ro-bind "$blood" "$blood" --bind "$work" "$work" --chdir "$work/src" "$@"
  fi
}
box "$blood/blood" build cli.main -o "$work/program" "${@:3}"
mv "$work/program" "$work.program"; trap 'rm -rf "$work" "$work.program"' EXIT      # out of reach of what the tests run
if [ -n "$from" ] && [ -z "${NO_TESTS:-}" ]; then box "$blood/blood" test radio --release; fi
mv "$work.program" "$to"
