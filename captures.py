"""Aperçus locaux par préréglage. Aucune capture du joueur ne quitte ce PC."""
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import time

# Darknior, Bato-Minecraft v0.5.1. La deuxième vue emploie Physics Pro.
_URL = "https://raw.githubusercontent.com/Darknior/Bato-Minecraft/0b580e88716469a01a95ee8042d991b9cd698c8f/ui/previews/"
_EXAMPLES = {
    "vanilla": (1, 602974, "1bd040dcfbb98d6802126a4c2c255f4e3780747fec2494b056ba52f0c033675b"),
    "reference": (6, 747054, "9724d66e17f9dda90be2223c4c6aacb337e5bcfcf80f3ba4967ef78bd7cabeaa"),
}
_PRESETS = ("custom", "realistic", "ultra_realistic")


def _image(path):
    if path.is_symlink() or not path.is_file() or not 33 < path.stat().st_size <= 48 * 1024**2:
        return False
    with path.open('rb') as f:
        header = f.read(24)
        if not header.startswith(b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR'):
            return False
        width, height = struct.unpack(">II", header[16:24])
        f.seek(-12, 2)
        return 0 < width <= 8192 and 0 < height <= 8192 and width*height <= 34000000 and (
            f.read() == b'\0\0\0\0IEND\xaeB`\x82')


def begin(manager, key, preset):
    """Le jeu produit lui-même la capture avec F2. Une seule session peut être active."""
    try:
        if preset in _PRESETS:
            state = json.dumps([key, preset, time.time_ns()]).encode()
            manager.base.write_atomic(manager.render_root / 'derniere-partie.json', state)
    except OSError:
        pass


def collect(manager):
    """Au retour dans le lanceur, mémoriser le dernier F2 sans déplacer l'original."""
    marker = manager.render_root / 'derniere-partie.json'
    try:
        if marker.is_symlink() or not marker.is_file() or marker.stat().st_size > 512:
            return
        key, preset, start = json.loads(marker.read_bytes())
        marker.unlink()
        if preset not in _PRESETS or not isinstance(start, int) or not isinstance(key, str):
            return
        game = manager.storage if key == 'classic' else manager.profile(key)
        shots = game / "screenshots"
        if shots.is_symlink() or not shots.is_dir():
            return
        candidates = ((p.stat().st_mtime_ns, p) for p in shots.glob('*.png')
                      if not p.is_symlink() and p.is_file())
        stamp, path = max(candidates, default=(0, None))
        if path and stamp >= start and _image(path):
            manager.base.write_atomic(manager.render_root / (preset + '.png'), path.read_bytes())
    except (OSError, ValueError, TypeError, struct.error):
        pass


def _reference(manager, preset):
    if preset not in _PRESETS:
        raise ValueError("Aperçu inconnu.")
    kind = 'vanilla' if preset == 'custom' else 'reference'
    number, size, digest = _EXAMPLES[kind]
    name = f"darknior-{number}.jpg"
    return manager.render_root / name, kind, dict(file=name, url=_URL + str(number) + '.jpg',
                                                    size=size, sha256=digest, pack="preview")


def preview(manager, preset):
    from catalogue import validate_file
    path, kind, spec = _reference(manager, preset)
    local = manager.render_root / (preset + ".png")
    if _image(local):
        return local, "local"
    try:
        validate_file(path, spec)
        return path, kind
    except (OSError, ValueError):
        return None, ""


def fetch(manager, preset):
    from catalogue import fetch as download, validate_file
    target, kind, spec = _reference(manager, preset)
    if target.is_symlink():
        return None, ""
    with TemporaryDirectory(dir=manager.render_root) as tmp:
        staged = Path(tmp) / spec["file"]
        download(spec, staged)
        validate_file(staged, spec)
        staged.replace(target)
    return target, kind
