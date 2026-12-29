#!/usr/bin/env bash
# Fetch Klipper and Kalico at the tags in engines.env into .engines/, which the
# tests and firmware/build.sh read.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
. "$ROOT/engines.env"

fetch() { # name url tag
    local dir="$ROOT/.engines/$1"
    [ "$(git -C "$dir" describe --tags 2>/dev/null)" = "$3" ] && return
    rm -rf "$dir"
    git -c advice.detachedHead=false clone -q --depth 1 --branch "$3" "$2" "$dir"
}

fetch klipper https://github.com/Klipper3d/klipper.git "$KLIPPER_TAG"
fetch kalico https://github.com/KalicoCrew/kalico.git "$KALICO_TAG"
