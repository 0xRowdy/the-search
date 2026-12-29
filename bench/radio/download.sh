#!/usr/bin/env bash
# Fetch the benchmark inputs one at a time and record byte size and SHA-256 of each.
#   download.sh <data-dir> <data-files.txt> <hashes.csv>
set -euo pipefail
base=https://bldata.berkeley.edu/seti_benchmarking
data=$1 list=$2 hashes=$3
mkdir -p "$data"
echo "file,url,bytes,sha256" > "$hashes"
while read -r path; do
  [ -n "$path" ] || continue
  name=$(basename "$path")
  want=$(curl -fsSI "$base/$path" | tr -d '\r' | awk 'tolower($1)=="content-length:"{print $2}')
  if [ "$(stat -c %s "$data/$name" 2>/dev/null || echo 0)" != "$want" ]; then
    curl -fsS --retry 5 --retry-delay 10 -C - -o "$data/$name" "$base/$path"
  fi
  got=$(stat -c %s "$data/$name")
  [ "$got" = "$want" ] || { echo "$name: got $got bytes, server says $want" >&2; exit 1; }
  echo "$name,$base/$path,$got,$(sha256sum "$data/$name" | cut -d' ' -f1)" >> "$hashes"
  echo "$(date -Is) done $name"
done < "$list"
