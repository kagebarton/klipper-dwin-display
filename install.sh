#!/usr/bin/env bash
#
# Link the screen module into a Klipper or Kalico checkout. Restart klippy
# after it, and after updating this repo.
#
#   ./install.sh [ENGINE_DIR]     (default: ~/klipper)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENGINE_DIR="${1:-$HOME/klipper}"
[ -d "$ENGINE_DIR/klippy/extras" ] \
    || { echo "$ENGINE_DIR is not a Klipper or Kalico checkout" >&2; exit 1; }

# Kalico takes outside modules in plugins/, which git ignores. Klipper has only
# extras/, where git has to be told to overlook the link, or the update manager
# calls the checkout dirty.
folder=extras
[ -d "$ENGINE_DIR/klippy/plugins" ] && folder=plugins
target="$ENGINE_DIR/klippy/$folder/dwin_display"

if [ -e "$target" ] && [ ! -L "$target" ]; then
    echo "$target is already there and is not a link: remove it first" >&2
    exit 1
fi
ln -sfn "$ROOT/dwin_display" "$target"

exclude="$ENGINE_DIR/.git/info/exclude"
if [ "$folder" = extras ] && [ -f "$exclude" ]; then
    grep -qxF klippy/extras/dwin_display "$exclude" \
        || echo klippy/extras/dwin_display >> "$exclude"
fi
echo "Linked $target"
