"""Contrôle du JAR livré. Toutes les clés et données sont éphémères et locales."""
import json
from pathlib import Path
from secrets import token_bytes, token_urlsafe
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import CLASS, DEST, ENTRY, build


def check(java="java"):
    with TemporaryDirectory() as work:
        rebuilt = Path(work) / DEST.name
        build(rebuilt)
        assert rebuilt.read_bytes() == DEST.read_bytes(), "Recompiler avec le JDK 21"
    with ZipFile(DEST) as jar:
        assert jar.namelist() == [CLASS]

    def run(data, *arguments, success=False):
        result = subprocess.run([java, "-cp", DEST, ENTRY, *arguments],
                                input=data, capture_output=True, timeout=10)
        assert (result.returncode == 0) == success
        assert not result.stderr
        if not success:
            assert not result.stdout
        return result.stdout

    key = token_bytes(32)
    example = json.dumps({"refresh": token_urlsafe(255)}, separators=(",", ":")).encode("ascii")
    for data in (b"0", token_bytes(65536), example):
        sealed = run(key + data, "seal", success=True)
        assert len(sealed) == 12 + len(data) + 16
        assert run(key + sealed, "open", success=True) == data

    again = run(key + example, "seal", success=True)
    assert again[:12] != sealed[:12]
    assert run(key + again, "open", success=True) == example
    run(token_bytes(32) + sealed, "open")
    # Une altération de l'un des trois champs ne doit renvoyer aucun texte clair.
    for index in (0, 12, len(sealed) - 1):
        changed = bytearray(sealed)
        changed[index] ^= 1
        run(key + changed, "open")
    for invalid in (b"", key[:31], key, key + token_bytes(65537)):
        run(invalid, "seal")
    for invalid in (b"", key, key + sealed[:28], key + sealed[:-1], key + sealed + b"0",
                    key + token_bytes(65537 + 28)):
        run(invalid, "open")
    for args in ((), ("unknown",), ("seal", "extra"), ("open", "extra")):
        run(key + example, *args)
    print("Couchcraft Memory · JAR reproductible, bornes, aller-retour et refus sans sortie OK")


if __name__ == "__main__":
    check(*sys.argv[1:])
