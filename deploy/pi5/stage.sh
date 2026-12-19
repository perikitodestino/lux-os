#!/usr/bin/env bash
# Internal. A deployment workspace is disposable. Release selection is not a shell argument.
set -euo pipefail
umask 077
cd "$(dirname "$0")/../.."
[[ "$PWD" == "$HOME/Lux/tmp/deployment/source-"* && ! -e artifact && ! -L artifact ]]
export PATH="$HOME/.local/bin:$PATH" ASTRO_TELEMETRY_DISABLED=1 PYTHONDONTWRITEBYTECODE=1
[[ $(node -v) == v24.23.0 && $(pnpm --version) == 12.26.0 ]]
PYTHONPATH=luxos/pi5 "$HOME/Lux/runtime/python/voice/bin/python" -m unittest discover -s tests/pi5
dest="$PWD/artifact"
mkdir -p "$dest"/{pi5,web,services,tools/{pico,audio,maintenance}}
(
    cd luxos/web
    pnpm install --frozen-lockfile --prefer-offline
    (cd ../.. && node --test tests/web/dashboard.test.mjs)
    pnpm check
    pnpm build
    cp -a dist speaker_test.py package.json pnpm-lock.yaml "$dest/web/"
)
(
    cd "$dest/web"
    pnpm install --prod --frozen-lockfile --offline --config.package-import-method=copy
)
(cd luxos/pi5 && find main.py modules -type f \( -name '*.py' -o -name '*.txt' \) -print0 | tar --null -T - -cf -) | tar -xf - -C "$dest/pi5"
cp deploy/pi5/lux-*.service deploy/web/lux-web.service "$dest/services/"
cp deploy/pi5/{README.md,layout.py,layout.toml,deploy.py,backup.py,verify.py,audit.py,model-hashes.txt,stt.sha256,stt.lock,*-requirements.txt} "$dest/tools/maintenance/"
cp deploy/pico/link.py "$dest/tools/pico/"
install -m 700 experiments/desktop/voice/lux-dice "$dest/tools/audio/"
test -s "$dest/web/dist/server/entry.mjs"
test -s "$dest/pi5/main.py"
