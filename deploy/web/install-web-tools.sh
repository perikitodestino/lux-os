#!/usr/bin/env bash
set -euo pipefail

node_version=v24.23.0
pnpm_version=12.26.0
digest=2887a787e600588c0bac69748f8544b5627aff1e6957634225e6f59940297d7b
archive="node-$node_version-linux-arm64.tar.xz"
prefix="$HOME/.local"
destination="$prefix/share/node-$node_version-linux-arm64"

if [[ $(uname -m) != aarch64 ]]; then
    printf 'Este instalador requiere Raspberry Pi OS de 64 bits (aarch64).\n' >&2
    exit 1
fi

mkdir -p "$prefix/bin" "$prefix/share"
if [[ ! -x "$destination/bin/node" ]]; then
    temp=$(mktemp -d "$prefix/share/.node-install.XXXXXXXX")
    trap 'rm -rf -- "$temp"' EXIT
    curl --fail --location --retry 3 --silent --show-error \
        "https://nodejs.org/dist/$node_version/$archive" --output "$temp/$archive"
    printf '%s  %s\n' "$digest" "$temp/$archive" | sha256sum -c -
    tar -xf "$temp/$archive" -C "$temp"
    mv -T -- "$temp/${archive%.tar.xz}" "$destination"
fi

for bin in node npm npx; do
    link="$prefix/bin/$bin"
    target="$destination/bin/$bin"
    if [[ -e "$link" || -L "$link" ]]; then
        if [[ $(readlink "$link" || true) != "$target" ]]; then
            printf 'Ya existe %s. Revisa esa instalación antes de continuar.\n' "$link" >&2
            exit 1
        fi
    else
        ln -s -- "$target" "$link"
    fi
done

export PATH="$prefix/bin:$PATH"
npm install --global --prefix "$prefix" "pnpm@$pnpm_version"
node --version
npm --version
pnpm --version
