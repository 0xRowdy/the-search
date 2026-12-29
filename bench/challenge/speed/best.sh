#!/usr/bin/env bash
#   best.sh REF PROGRAM [BRANCH]
# Builds the best program so far, which the one of this commit has to beat: the radio/ beside this file on BRANCH of origin (main), or the release if there is none.
# That is also done if both are the same: then the same program came again, and it has to lose. Only Yukon's baseline (REF) has nothing to beat, and gets no PROGRAM.
# PROGRAM.radio gets the name that git gives to all that is in that radio/. It stays the same as long as the best does.
#   best.sh --now [BRANCH]
# Prints that name as it is at this moment. There is none, here and in PROGRAM.radio, if the best is the release.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); ref=$1
if [ "$ref" = --now ]; then branch=${2:-main}; else to=$2 branch=${3:-main}; fi
case "$ref" in refs/heads/yukon/baseline/*) echo "the baseline has nothing to beat"; exit;; esac
top=$(git -C "$here" rev-parse --show-toplevel); radio=$(git -C "$here" rev-parse --show-prefix)radio
git -C "$top" fetch -q --depth 1 origin "refs/heads/$branch"
there=$(git -C "$top" ls-tree FETCH_HEAD "$radio")
if [ "$ref" = --now ]; then echo "$there"; exit; fi
echo "$there" > "$to.radio"
if [ -z "$there" ]; then echo "the best so far is the release"; exec "$here/build.sh" "$to"; fi
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
git -C "$top" archive FETCH_HEAD "$radio" | tar -x -C "$work"
echo "the best so far is $radio on $branch, $(git -C "$top" rev-parse --short FETCH_HEAD)"
NO_TESTS=1 "$here/build.sh" "$to" "$work/$radio"
