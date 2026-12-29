#!/bin/sh
# Le canal stable utilise l'instantané du lanceur publié avec la v0.5.0.
install_minecraft() (
    set -eu
    staging=$(mktemp -d)
    trap 'rm -rf -- "$staging"' EXIT
    revision=638d46a02013b5fe64db5d36aaa70acf221c9b71
    curl -q -fsSL --proto '=https' --retry 2 --connect-timeout 15 --max-time 120 \
        "https://codeload.github.com/Thomson67/minecraft-couchcraft-batocera/tar.gz/$revision" \
        -o "$staging/source.tar.gz"
    tar -xzf "$staging/source.tar.gz" --strip-components=1 -C "$staging"
    python3 "$staging/catalogue_port.py" installer --canal stable --revision v0.5.0
)
install_minecraft
