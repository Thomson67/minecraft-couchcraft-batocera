#!/bin/sh
# Le canal stable utilise l'instantané du lanceur publié avec la v0.6.0.
install_minecraft() (
    set -eu
    staging=$(mktemp -d)
    trap 'rm -rf -- "$staging"' EXIT
    revision=97364b4e0ab06106a586d511e62d938ba744435d
    curl -q -fsSL --proto '=https' --retry 2 --connect-timeout 15 --max-time 120 \
        "https://codeload.github.com/Thomson67/minecraft-couchcraft-batocera/tar.gz/$revision" \
        -o "$staging/source.tar.gz"
    tar -xzf "$staging/source.tar.gz" --strip-components=1 -C "$staging"
    python3 "$staging/catalogue_port.py" installer --canal stable --revision v0.6.0
)
install_minecraft
