#!/bin/sh
# Installs the pinned Blood compiler into DIR (default ~/.local/blood-<version>) and prints DIR.
# The digests live here, not beside the download, so a changed release asset cannot pass.
set -eu

version=0.0.24
case "$(uname -sm)" in
  "Darwin arm64")
    host=macos-arm64
    want=092cfc0b1a1b47b59e237d0ccf419a0c39ccc57e2f88b348fea947490574fac7 ;;
  "Linux x86_64")
    host=linux-x86_64
    want=e17a873659d8efbc8b772a50fdfda5d4caa34918f03d69b7bbc519028aceda94 ;;
  "Linux aarch64")
    host=linux-arm64
    want=668b100fa33ad18a6ecd06977bf758c0c24eccdcdf2ea8f813d37d83c7f483d9 ;;
  *) echo "no pinned Blood toolchain for $(uname -sm)" >&2; exit 1 ;;
esac

dir=${1:-"$HOME/.local/blood-$version"}
# The stamp says which archive this directory was unpacked from. Without it, nobody checked.
stamp="$dir/.archive-sha256"
if [ -x "$dir/blood" ] && [ "$(cat "$stamp" 2>/dev/null)" = "$want" ]; then echo "$dir"; exit 0; fi
if [ -e "$dir" ]; then
  echo "$dir exists but does not hold Blood $version as installed by this script. Remove it or name another directory." >&2
  exit 1
fi

# Beside the destination, so that the last step is a single rename.
mkdir -p "$(dirname "$dir")"
tmp=$(mktemp -d "$(dirname "$dir")/.blood-XXXXXX")
trap 'rm -rf "$tmp"' EXIT
archive="$tmp/blood.tar.gz"
curl -q -fsSL --proto '=https' --retry 5 --retry-all-errors -o "$archive" \
  "https://github.com/anomalyco/blood/releases/download/v$version/blood-$version-$host.tar.gz"

if command -v sha256sum >/dev/null 2>&1; then got=$(sha256sum "$archive")
else got=$(shasum -a 256 "$archive"); fi
if [ "${got%% *}" != "$want" ]; then
  echo "Blood $version for $host has digest ${got%% *}, expected $want" >&2
  exit 1
fi

mkdir "$tmp/x"
tar -xzf "$archive" -C "$tmp/x"
echo "$want" > "$tmp/x/.archive-sha256"
# Unlike mv, rename never moves into a directory that another install has just put there.
if ! perl -e 'exit !rename(shift, shift)' "$tmp/x" "$dir" && [ "$(cat "$stamp" 2>/dev/null)" != "$want" ]; then
  echo "cannot create $dir" >&2
  exit 1
fi
echo "$dir"
