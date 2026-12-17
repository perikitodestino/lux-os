#!/usr/bin/env bash
# Build the two Pi processes in a NEW destination. Never install firmware or user data.
set -euo pipefail
cd "$(dirname "$0")/../.."
dest=${1:?Pass an absolute path for a new staging directory}
[[ "$dest" == /* && ! -e "$dest" ]] || { echo "Expected a new absolute path" >&2; exit 1; }
export PATH="$HOME/.local/bin:$PATH"
mkdir -p "$dest/pi5" "$dest/web"
(
    cd luxos/web
    pnpm install --frozen-lockfile
    pnpm check
    pnpm build
    cp -a dist speaker_test.py package.json pnpm-lock.yaml "$dest/web/"
)
(
    cd "$dest/web"
    pnpm install --prod --frozen-lockfile
)
# Explicit list avoids copying virtual environments or local configuration.
(cd luxos/pi5 && find main.py modules -type f \( -name '*.py' -o -name '*.txt' \) -print0 | tar --null -T - -cf -) | tar -xf - -C "$dest/pi5"
test -s "$dest/web/dist/server/entry.mjs"
test -s "$dest/pi5/main.py"
