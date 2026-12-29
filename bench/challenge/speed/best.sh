#!/usr/bin/env bash
#   best.sh REF PROGRAM [BRANCH]
# Builds the best program so far, which the one of this commit has to beat: the radio/ beside this file on BRANCH of origin (main), or the release if there is none.
# That is also done if both are the same: then the same program came again, and it has to lose. Only Yukon's baseline (REF) has nothing to beat, and gets no PROGRAM.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); ref=$1 to=$2 branch=${3:-main}
case "$ref" in refs/heads/yukon/baseline/*) echo "the baseline has nothing to beat"; exit;; esac
top=$(git -C "$here" rev-parse --show-toplevel); radio=$(git -C "$here" rev-parse --show-prefix)radio
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
git -C "$top" fetch -q --depth 1 origin "refs/heads/$branch"
there=$(git -C "$top" ls-tree FETCH_HEAD "$radio")
if [ -z "$there" ]; then echo "the best so far is the release"; exec "$here/build.sh" "$to"; fi
git -C "$top" archive FETCH_HEAD "$radio" | tar -x -C "$work"
echo "the best so far is $radio on $branch, $(git -C "$top" rev-parse --short FETCH_HEAD)"
NO_TESTS=1 "$here/build.sh" "$to" "$work/$radio"
