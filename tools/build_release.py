"""Construit la pièce jointe Python autonome à partir du manifeste d'installation."""
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from catalogue_port import FILES

# L'ancienne commande d'installation exécute python3 install-minecraft-couchcraft.py.
# Conserver cette interface et embarquer le moteur v0.2.0 sans en changer un octet.
MAIN = b'''from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

with TemporaryDirectory(prefix="minecraft-batocera-") as work:
    with ZipFile(sys.argv[0]) as package:
        package.extractall(work)
    status = subprocess.run([sys.executable, Path(work) / "catalogue_port.py", "installer"])
    raise SystemExit(status.returncode)
'''


def build(dest):
    if dest.resolve() == ROOT / "install-minecraft-couchcraft.py":
        raise ValueError("Le dossier de sortie doit être distinct des sources.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, "w") as archive:
        # Dates et ordre fixes pour rendre la construction reproductible.
        archive.writestr(zipfile.ZipInfo("__main__.py"), MAIN)
        for name in sorted(FILES):
            archive.writestr(zipfile.ZipInfo(name), (ROOT / name).read_bytes())
    with zipfile.ZipFile(dest) as archive:
        if archive.testzip() or set(archive.namelist()) != {"__main__.py", *FILES}:
            raise ValueError("Paquet incomplet.")


if __name__ == "__main__":
    build(ROOT / "dist/install-minecraft-couchcraft.py")
