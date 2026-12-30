#!/usr/bin/env bash
#   processor.sh [CPUINFO]
# Says what processor this machine has, and succeeds if a score made here counts: if /proc/cpuinfo gives all its cores the one name that is in the file `processor`.
set -euo pipefail
counts=$(cat "$(dirname "$0")/processor")
here=$(sed -n 's/^model name[[:space:]]*: //p' "${1:-/proc/cpuinfo}" | sort -u)
echo "this processor: ${here:-unknown}. The one that counts: ${counts:-none}"
[ -n "$counts" ] && [ "$here" = "$counts" ]
