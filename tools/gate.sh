#!/bin/sh
# The one definition of "this change is good". CI runs exactly this; run it before you push.
#   tools/gate.sh          everything
#   tools/gate.sh fast     check, lint and debug tests only
set -eu
cd "$(dirname "$0")/.."

step() { printf '\n== %s\n' "$*"; }

command -v blood >/dev/null 2>&1 || {
  echo "blood is not on PATH. Run: export PATH=\"\$(tools/install-blood.sh):\$PATH\"" >&2; exit 1; }

# Dependencies are pinned by hash in package.lock.
if [ -f package.lock ]; then step fetch; blood pkg fetch; fi

# `blood test` passes even when a definition no test reaches is refused, so check comes first.
step check; blood check
step lint; blood lint
step "test (debug)"; blood test
[ "${1:-}" = fast ] && exit 0

step "test (release)"; blood test --release
step build; mkdir -p bin; blood build cli.main -o bin/the-search
step "known answers"; ./bin/the-search verify
