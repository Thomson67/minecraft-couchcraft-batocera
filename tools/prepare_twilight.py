"""Générer le verrou Re26 à partir du JAR fourni localement et déjà identifié."""
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory, TemporaryFile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from twilightforest import assembler, intervalles, verifier


def reference(path, spec):
    verifier(path.is_file() and path.stat().st_size == spec["size"])
    verifier(hashlib.sha256(path.read_bytes()).hexdigest() == spec["sha256"])
    with path.open("rb") as original, TemporaryFile() as sans, TemporaryDirectory() as work:
        with ZipFile(original) as archive:
            zones = intervalles(archive, spec["size"])
        portions = []
        for debut, fin in zones:
            original.seek(debut)
            donnees = original.read(fin - debut)
            verifier(len(donnees) == fin - debut)
            portions.append([debut, fin, hashlib.sha256(donnees).hexdigest()])
            sans.seek(debut)
            sans.write(donnees)
        cible = Path(work) / "twilightforest.jar"
        assembler(sans, cible, dict(spec, sans_musique={"portions": portions}))
        with ZipFile(cible) as jar:
            verifier(jar.testzip() is None)
        return dict(size=cible.stat().st_size, sha256=hashlib.sha256(cible.read_bytes()).hexdigest(),
                    portions=portions)


if __name__ == "__main__":
    entry = json.loads((ROOT / "catalogue.lock.json").read_text())["artifacts"]["twilightforest"]
    print(json.dumps(reference(Path(sys.argv[1]), entry), indent=2))
