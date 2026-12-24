#!/bin/sh
# Les fichiers du catalogue et le programme de base proviennent du même instantané.
install_catalogue_minecraft() (
    set -eu
    staging=$(mktemp -d)
    trap 'rm -rf -- "$staging"' EXIT
    curl -fsSL --retry 2 --connect-timeout 15 --max-time 120 \
        "https://codeload.github.com/Thomson67/minecraft-couchcraft-batocera/tar.gz/refs/heads/test/catalogue" \
        -o "$staging/source.tar.gz"
    tar -xzf "$staging/source.tar.gz" --strip-components=1 -C "$staging"
    python3 "$staging/catalogue_port.py" installer
)
install_catalogue_minecraft
