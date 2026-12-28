#!/bin/sh
# Starts a program in the oldest Linux that tools/cc-portable.sh links for: AlmaLinux 9, glibc 2.34.
# Use:  tools/start-on-old-linux.sh PROGRAM ARGUMENT...        Needs Docker.
set -eu
dir=$(cd "$(dirname "$1")" && pwd)
name=$(basename "$1")
shift
exec docker run --rm --network none -v "$dir:/program:ro" -w /program \
  almalinux@sha256:02df05719ef287ebd0df0a1eedb9172a00bd70703aed7b25660e426b8e0d6047 "./$name" "$@"
