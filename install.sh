#!/bin/sh
# Le canal stable utilise l'instantané du lanceur publié avec la v0.4.0.
install_minecraft() (
    set -eu
    staging=$(mktemp -d)
    trap 'rm -rf -- "$staging"' EXIT
    revision=7cd2e0651931b79867293e3914485dab48d4887c
    curl -q -fsSL --proto '=https' --retry 2 --connect-timeout 15 --max-time 120 \
        "https://codeload.github.com/Thomson67/minecraft-couchcraft-batocera/tar.gz/$revision" \
        -o "$staging/source.tar.gz"
    tar -xzf "$staging/source.tar.gz" --strip-components=1 -C "$staging"
    python3 "$staging/catalogue_port.py" installer --canal stable --revision v0.4.0
)
install_minecraft
