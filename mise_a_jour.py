"""Mise à jour du lanceur sous le verrou du port. Aucun accès aux mondes ni aux comptes."""

import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time
import zlib
from zipfile import BadZipFile, ZipFile

from catalogue import managed_pointer


REPO = "Thomson67/minecraft-couchcraft-batocera"
TEST = "test/catalogue"
INTERVAL = 24 * 3600
RETRY = 15 * 60
MAX_SIZE = 64 * 1024**2
SHA = re.compile(r"[a-f0-9]{40}")
TAG = re.compile(r"v?[0-9]+\.[0-9]+\.[0-9]+")
PREFERENCE = "catalogue-auto-update"
STAMP = ".catalogue-update-check"


def enabled(base):
    path = base.ROOT / PREFERENCE
    try:
        # Une préférence absente active la recherche, un fichier illisible la suspend.
        return not path.is_symlink() and (not path.exists() or
               (path.is_file() and path.stat().st_size == 2 and path.read_bytes() == b"1\n"))
    except OSError:
        return False


def set_enabled(base, enabled):
    path = base.ROOT / PREFERENCE
    if path.is_symlink():
        raise ValueError("Lien de réglages inattendu.")
    base.write_atomic(path, b"1\n" if enabled else b"0\n")


def _require(ok, message="Réponse de GitHub incorrecte."):
    if not ok:
        raise ValueError(message)


def _download(url, limit, timeout):
    result = subprocess.run([
        "curl", "-q", "--fail", "--silent", "--show-error", "--proto", "=https",
        "--connect-timeout", "3", "--max-time", str(timeout), "--max-filesize", str(limit),
        "--user-agent", REPO + "/updater", url,
    ], capture_output=True, timeout=timeout + 2)
    _require(not result.returncode, f"GitHub indisponible (curl {result.returncode}).")
    _require(0 < len(result.stdout) <= limit)
    return result.stdout


def _api(path):
    data = json.loads(_download(f"https://api.github.com/repos/{REPO}/{path}", 2 * 1024**2, 5))
    _require(isinstance(data, dict))
    return data


def _resolve(ref):
    obj = _api("git/ref/" + ref)["object"]
    # Une release peut aussi pointer sur un tag annoté.
    if ref.startswith("tags/") and obj["type"] == "tag":
        _require(SHA.fullmatch(obj["sha"]))
        obj = _api("git/tags/" + obj["sha"])["object"]
    _require(obj["type"] == "commit" and SHA.fullmatch(obj["sha"]))
    return obj["sha"]


def _target(channel, revision):
    if channel == TEST:
        _require(SHA.fullmatch(revision), "Révision de test inconnue. Réinstalle le lanceur.")
        latest = _resolve("heads/" + TEST)
    else:
        _require(channel == "stable" and (SHA.fullmatch(revision) or TAG.fullmatch(revision)),
                 "Canal ou version du lanceur inconnu. Réinstalle le lanceur.")
        release = _api("releases/latest")
        tag = release["tag_name"]
        _require(release["draft"] is False and release["prerelease"] is False and TAG.fullmatch(tag))
        if tag == revision:
            return None
        latest = _resolve("tags/" + tag)
        if TAG.fullmatch(revision):
            revision = _resolve("tags/" + revision)
    if revision == latest:
        return None
    # La seconde page évite le diff complet, même pour une mise à jour d'un seul commit.
    compare = _api(f"compare/{revision}...{latest}?per_page=1&page=2")
    _require(compare["status"] == "ahead" and compare["merge_base_commit"]["sha"] == revision,
             "Historique modifié. Mise à jour automatique suspendue pour éviter un retour en arrière.")
    return latest


def _unchanged(base, source, manifest):
    expected = manifest["hashes"]
    _require(isinstance(expected, dict) and set(manifest["files"]) == set(expected)
             and "catalogue_port.py" in expected, "Manifeste du lanceur incomplet.")
    # Partir des vrais chemins du dossier, jamais d'un chemin fourni par son manifeste.
    seen = set()
    for path in source.rglob("*"):
        _require(not path.is_symlink(), "Lien inattendu dans le lanceur.")
        if path.is_dir() or (path.parent.name == "__pycache__" and path.suffix == ".pyc"):
            continue
        name = path.relative_to(source).as_posix()
        if name != "manifest.json":
            _require(name in expected and path.is_file() and base.digest(path, "sha256") == expected[name],
                     f"Fichier personnalisé du lanceur conservé · {name}")
            seen.add(name)
    _require(seen == set(expected), "Fichiers manquants. Réinstalle le lanceur.")


def _extract(revision, dest):
    """Le ZIP et les empreintes des objets Git proviennent de deux requêtes HTTPS distinctes."""
    tree = _api(f"git/trees/{revision}?recursive=1")
    _require(tree["truncated"] is False and 0 < len(tree["tree"]) <= 4096)
    expected = {}
    total = 0
    for entry in tree["tree"]:
        if entry["type"] == "tree":
            continue
        name = entry["path"]
        _require(entry["type"] == "blob" and entry["mode"] in ("100644", "100755")
                 and SHA.fullmatch(entry["sha"]) and name not in expected
                 and name and "\\" not in name and not set(name.split("/")) & {"", ".", ".."}
                 and 0 <= entry["size"] <= MAX_SIZE, "Fichier Git inattendu.")
        expected[name] = entry
        total += entry["size"]
    _require(total <= MAX_SIZE and "catalogue_port.py" in expected, "Catalogue incomplet ou trop grand.")
    data = _download(f"https://codeload.github.com/{REPO}/zip/{revision}", MAX_SIZE, 60)
    prefix = REPO.split("/")[1] + "-" + revision + "/"
    with ZipFile(io.BytesIO(data)) as archive:
        _require(len(archive.infolist()) <= 4097)
        for info in archive.infolist():
            _require(info.filename.startswith(prefix) and info.orig_filename == info.filename)
            if info.is_dir():
                continue
            name = info.filename[len(prefix):]
            spec = expected.pop(name, None)
            _require(spec and spec["size"] == info.file_size
                     and stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG),
                     "Fichier inattendu dans le ZIP du lanceur.")
            content = archive.read(info)
            blob = f"blob {len(content)}\0".encode() + content
            _require(hashlib.sha1(blob).hexdigest() == spec["sha"], f"Empreinte Git incorrecte · {name}")
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(content)
    _require(not expected, "Téléchargement du lanceur incomplet.")


def _check(base, source, force, lock):
    if not force and not enabled(base):
        return False
    current = managed_pointer(base.ROOT, "bibliotheque", ".catalogue-")
    _require(current and current.resolve() == source,
             "Lance la mise à jour depuis le catalogue installé.")
    stamp = base.ROOT / STAMP
    _require(not stamp.is_symlink(), "Lien de mise à jour inattendu.")
    if not force and stamp.is_file():
        last = stamp.stat()
        interval = RETRY if last.st_size else INTERVAL
        if 0 <= time.time() - last.st_mtime < interval:
            return False
    path = source / "manifest.json"
    _require(not path.is_symlink() and path.is_file(), "Manifeste du lanceur manquant.")
    manifest = json.loads(path.read_bytes())
    channel = manifest["channel"]
    # Si Internet est coupé, éviter une attente à chaque retour au menu.
    # Une vérification réussie remplace le marqueur de nouvelle tentative.
    base.write_atomic(stamp, b"retry")
    target = _target(channel, manifest["revision"])
    if target:
        _require(lock is not None, "Verrou de session absent.")
        fd = lock.fileno()
        _unchanged(base, source, manifest)
        with tempfile.TemporaryDirectory(dir=base.ROOT) as temp:
            dest = Path(temp)
            _extract(target, dest)
            _unchanged(base, source, manifest)
            # Le parent conserve le verrou pendant toute la bascule atomique.
            subprocess.run([sys.executable, "-E", "-s", str(dest / "catalogue_port.py"),
                            "actualiser-port-interne", target, "--canal", channel],
                           env=dict(os.environ, COUCHCRAFT_PARENT_LOCK=str(fd)), pass_fds=(fd,),
                           cwd=dest, check=True, timeout=120)
    try:
        base.write_atomic(stamp, b"")
    except OSError:
        # Une erreur d'horodatage ne doit pas empêcher le redémarrage après une bascule.
        pass
    if force and not target:
        print(f"Lanceur à jour · {channel}")
    return target is not None


def check(base, source, *, force=False, lock=None):
    """True après remplacement. Une erreur réseau n’empêche jamais le lancement automatique."""
    try:
        return _check(base, source, force, lock)
    except (OSError, ValueError, KeyError, TypeError, BadZipFile, EOFError,
            RuntimeError, zlib.error, subprocess.SubprocessError) as error:
        if force:
            raise ValueError(f"Mise à jour du lanceur impossible · {error}") from error
        print(f"Mise à jour du lanceur reportée · {error}", file=sys.stderr)
        return False
