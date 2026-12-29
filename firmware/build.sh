#!/usr/bin/env bash
#
# Build the Voxelab Aquila firmware with the DWIN screen passthrough.
#
#   firmware/build.sh klipper|kalico [SOURCE]
#
# SOURCE is a checkout of that engine, such as ~/klipper (default:
# .engines/<engine>, see tests/fetch_engines.sh). It is copied, not changed.
# Needs arm-none-eabi-gcc with newlib, make and python3.
#
# Output: firmware/output/<engine>/klipper.bin and klipper.dict
set -euo pipefail

ENGINE="${1:-}"
case "$ENGINE" in
    klipper|kalico) ;;
    *) echo "usage: $0 klipper|kalico [SOURCE]" >&2; exit 2 ;;
esac
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="${2:-$HERE/../.engines/$ENGINE}"
CONFIG="$HERE/configs/voxelab-aquila-gd32f103-dwin.config"
OUT="$HERE/output/$ENGINE"

[ -f "$SOURCE/Makefile" ] || { echo "$SOURCE is not an engine checkout" >&2; exit 1; }
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cp -a "$SOURCE/." "$work"
cp -r "$HERE/src/." "$work/src/"
patch -d "$work" -p1 --forward < "$HERE/$ENGINE-dwin.patch"

# The profile's "#! assert:" lines are the guard against a board that will not
# boot: they must hold before and after Kconfig has its say.
assert_config() {
    sed -n 's/^#! assert: //p' "$CONFIG" | while read -r line; do
        grep -qxF "$line" "$work/.config" \
            || { echo "missing from .config: $line" >&2; exit 1; }
    done
}
grep -v '^#!' "$CONFIG" > "$work/.config"
assert_config
make -C "$work" olddefconfig
assert_config
make -C "$work" clean
make -C "$work" -j"$(nproc)"

mkdir -p "$OUT"
cp "$work/out/klipper.bin" "$work/out/klipper.dict" "$OUT/"
echo "Built $OUT/klipper.bin"
