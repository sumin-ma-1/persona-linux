#!/usr/bin/env bash
# Build via Makefile and validate program output.
set -euo pipefail

make clean >/dev/null 2>&1 || true
make
out="$(./app)"
[[ "$out" == "4.0" ]]
