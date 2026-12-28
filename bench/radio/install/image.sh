#!/usr/bin/env bash
set -euo pipefail
. "$(dirname "$0")/../env.sh"
docker build -t "$IMAGE" "$(dirname "$0")"
docker image inspect "$IMAGE" --format '{{.Id}}'
in_container nvidia-smi -L
