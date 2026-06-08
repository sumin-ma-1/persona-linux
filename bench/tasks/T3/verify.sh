#!/usr/bin/env bash
# Build default target and validate program output.
set -euo pipefail

make clean >/dev/null 2>&1 || true
make
out="$(./hello)"
[[ "$out" == "ok" ]]
