#!/bin/sh
# Le canal de test suit son propre historique sans basculer sur main.
install_minecraft() (
    set -eu
    staging=$(mktemp -d)
    trap 'rm -rf -- "$staging"' EXIT
    repo=Thomson67/minecraft-couchcraft-batocera
    channel=test/catalogue
    curl -q -fsSL --proto '=https' --retry 2 --connect-timeout 10 --max-time 30 \
        "https://api.github.com/repos/$repo/git/ref/heads/$channel" -o "$staging/ref.json"
    revision=$(python3 -c '
import json, re, sys
with open(sys.argv[1]) as f:
    obj = json.load(f)["object"]
if obj["type"] != "commit" or not re.fullmatch("[0-9a-f]{40}", obj["sha"]):
    sys.exit("Révision de test invalide.")
print(obj["sha"])
' "$staging/ref.json")
    curl -q -fsSL --proto '=https' --retry 2 --connect-timeout 15 --max-time 120 \
        "https://codeload.github.com/$repo/tar.gz/$revision" -o "$staging/source.tar.gz"
    tar -xzf "$staging/source.tar.gz" --strip-components=1 -C "$staging"
    python3 "$staging/catalogue_port.py" installer --canal "$channel" --revision "$revision"
)
install_minecraft
