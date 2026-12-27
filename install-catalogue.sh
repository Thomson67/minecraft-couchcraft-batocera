#!/bin/sh
# Version stable 0.3.0 · le moteur et le menu proviennent du même instantané.
install_minecraft() (
    set -eu
    staging=$(mktemp -d)
    trap 'rm -rf -- "$staging"' EXIT
    curl -fsSL --retry 2 --connect-timeout 15 --max-time 120 \
        "https://codeload.github.com/Thomson67/minecraft-couchcraft-batocera/tar.gz/refs/tags/v0.3.0" \
        -o "$staging/source.tar.gz"
    tar -xzf "$staging/source.tar.gz" --strip-components=1 -C "$staging"
    python3 "$staging/catalogue_port.py" installer
)
install_minecraft
