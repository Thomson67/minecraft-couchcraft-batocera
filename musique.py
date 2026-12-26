"""Lecture facultative du menu à partir de la seule bibliothèque locale du joueur."""

import json
import re
import shutil
import subprocess


def _metadata(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 16 * 1024 * 1024:
        return {}
    data = json.loads(path.read_bytes())
    return data if isinstance(data, dict) else {}


def _installed(base):
    """Résoudre uniquement les objets du menu de la version déjà préparée par CLauncher."""
    shared = base.data_dir(base.ROOT) / "shared"
    version = base.VERSION
    metadata = _metadata(shared / "versions" / version / (version + ".json"))
    index = metadata.get("assetIndex")
    if metadata.get("id") != version or not isinstance(index, dict):
        return []
    name = str(index.get("id", ""))
    if not re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*", name):
        return []
    assets = shared / "assets"
    objects = _metadata(assets / "indexes" / (name + ".json")).get("objects")
    if not isinstance(objects, dict):
        return []
    tracks = []
    for key, entry in objects.items():
        if not key.startswith("minecraft/sounds/music/menu/") or not key.endswith(".ogg"):
            continue
        digest = entry.get("hash") if isinstance(entry, dict) else None
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{40}", digest):
            continue
        path = assets / "objects" / digest[:2] / digest
        if (not path.parent.is_symlink() and not path.is_symlink() and path.is_file()
                and 0 < path.stat().st_size == entry.get("size") and path not in tracks):
            tracks.append(path)
    return tracks


def _playlist(manager):
    folder = manager.folder / "musique"
    if not folder.is_symlink() and folder.is_dir():
        personal = sorted(path for path in folder.iterdir() if path.suffix.lower() == ".ogg"
                          and not path.is_symlink() and path.is_file() and path.stat().st_size)
        if personal:
            return personal
    return _installed(manager.base)


class Player:
    """Un seul lecteur pour tous les écrans du catalogue, y compris au changement de langue."""
    def __init__(self, manager):
        self.manager = manager
        self.setting = manager.folder / "musique-menu"
        self.process = None
        try:
            self.enabled = not self.setting.exists() or (
                not self.setting.is_symlink() and self.setting.is_file()
                and self.setting.stat().st_size == 2 and self.setting.read_bytes() == b"1\n")
        except OSError:
            self.enabled = False

    @property
    def available(self):
        return self.process is not None and self.process.poll() is None

    def set_enabled(self, enabled):
        if self.setting.is_symlink():
            raise ValueError("Lien de réglages inattendu.")
        self.manager.base.write_atomic(self.setting, b"1\n" if enabled else b"0\n")
        self.enabled = enabled
        if enabled:
            self.start()
        else:
            self.stop()

    def start(self):
        if not self.enabled or self.available:
            return
        self.stop()
        try:
            mpv = shutil.which("mpv")
            tracks = _playlist(self.manager) if mpv else []
            if not tracks:
                return
            # Entrées Ogg uniquement, y compris les objets sans extension. Le canal
            # privé est fermé par le système même si le lanceur est tué brutalement.
            self.process = subprocess.Popen([
                mpv, "--no-config", "--no-terminal", "--no-video", "--no-autoload-files",
                "--demuxer=lavf", "--demuxer-lavf-format=ogg", "--input-ipc-client=fd://0",
                "--volume=45", "--loop-playlist=inf", "--shuffle", "--", *map(str, tracks)],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, ValueError, RecursionError):
            # Installation incomplète, index illisible ou lecteur indisponible.
            return

    def stop(self):
        process, self.process = self.process, None
        if process is None:
            return
        process.stdin.close()
        try:
            process.wait(timeout=0.5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
