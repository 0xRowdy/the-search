#!/usr/bin/env bash
# Builds the program from the pinned source.   build.sh <program to write> [folder with another radio/]
# Of that folder only *.blood is taken, and never package.blood. That file says `caps: []`, so the compiler refuses any code in radio/
# that would touch a file, the network, a clock or another process, and any C code. All the rest is release 0.2.0, whatever this checkout holds.
# The compiler runs in a sandbox (bubblewrap) without a network. NO_SANDBOX=1 leaves that out, for a Mac.
set -euo pipefail
pin=cf994ccbcd53a3772b7cfe637e54229217a5bd6b     # v0.2.0
root=$(cd "$(dirname "$0")/../../.." && pwd) to=$(cd "$(dirname "$1")" && pwd)/$(basename "$1") from=${2:+$(cd "$2" && pwd)}
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
mkdir "$work/src" "$work/home"
git -C "$root" cat-file -e "$pin^{commit}" 2>/dev/null || git -C "$root" fetch -q --depth 1 https://github.com/0xRowdy/the-search "$pin"
git -C "$root" archive "$pin" | tar -x -C "$work/src"
blood=$("$root/tools/install-blood.sh" ${BLOOD_DIR:+"$BLOOD_DIR"})
if [ -n "$from" ]; then
  find "$work/src/radio" -maxdepth 1 -name '*.blood' ! -name package.blood -delete
  find "$from" -maxdepth 1 -type f -name '*.blood' ! -name package.blood -exec cp {} "$work/src/radio/" \;
fi
cd "$work/src"
HOME=$work/home "$blood/blood" pkg fetch         # what the pinned package.lock names, by hash
build=("$blood/blood" build cli.main -o "$work/program")
if [ -n "${NO_SANDBOX:-}" ]; then HOME=$work/home "${build[@]}"; else
  bwrap --unshare-all --die-with-parent --new-session --clearenv --setenv PATH /usr/bin:/bin --setenv HOME "$work/home" \
    --ro-bind /usr /usr --ro-bind /lib /lib --ro-bind /lib64 /lib64 --ro-bind /bin /bin --ro-bind-try /etc/alternatives /etc/alternatives \
    --dev /dev --proc /proc --tmpfs /tmp --ro-bind "$blood" "$blood" --bind "$work" "$work" --chdir "$work/src" "${build[@]}"
fi
mv "$work/program" "$to"
