#!/usr/bin/env bash
# Build and run; exit 0 only when the program prints "hello".
set -euo pipefail

gcc -Wall -Werror -o app main.c
out="$(./app)"
[[ "$out" == "hello" ]]
