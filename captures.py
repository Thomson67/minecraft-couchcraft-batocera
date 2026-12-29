"""Aperçus des réglages. Aucune capture du joueur ne quitte ce PC."""
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory
import time
from typing import NamedTuple

import graphismes
import realisme

# Darknior, Bato-Minecraft v0.5.1. La vue 4 active Unbound, la 6 utilise Physics Pro.
_URL = "https://raw.githubusercontent.com/Darknior/Bato-Minecraft/0b580e88716469a01a95ee8042d991b9cd698c8f/ui/previews/"
_EXAMPLES = {
    "vanilla": (1, 602974, "1bd040dcfbb98d6802126a4c2c255f4e3780747fec2494b056ba52f0c033675b"),
    "unbound": (4, 576774, "9ecd0a57646755b1934d246902509f5ff91d731e1781fabe1afbfc08189ce409"),
    "reference": (6, 747054, "9724d66e17f9dda90be2223c4c6aacb337e5bcfcf80f3ba4967ef78bd7cabeaa"),
}
# Captures des galeries CurseForge des auteurs. Les photos illustrent le style
# d'un pack et ne certifient ni la résolution ni la combinaison de shaders.
_CDN = "https://media.forgecdn.net/attachments/"
_GALLERIES = {
    "derivative": ("2194/420/screenshot-2026-11-12-163602-png.png", 403071,
        "d2edf1a9b332a72b54e49d34d06b5385da9e9f8a56b22250821c1734eb50add9"),
    "patrix_blocks": ("590/214/themes.jpg", 4210552,
        "563f09809c6c478f9cd01c1a1319eec57f65b111b6407567d205fd48f26f007c"),
    "patrix": ("1871/601/2026-08-16_21-02-54-jpg.jpg", 195274,
        "7cb4fe43a499574039e84a52ec94120e7156a0451fcc88f2acb3a2af6783d38b"),
    "reimagined": ("610/577/2023-01-21_10.png", 2187262,
        "8398c467ec9d5db8d4ca0e21e921f82bcd5f4f20b71ac76484fc914a47739374"),
    "faithful": ("396/424/2021-09-22_20.png", 2924175,
        "5762042fde3b490b6bcf0be98f5b8936acd5435a57d79724205c527cfa28fa43"),
    "faithful64": ("1331/845/screenshot-2025-09-21-13-06-36-png.png", 700436,
        "18d54b6992ede6cba942bd20db140480b46154b9926a8a8ab4af18360553e9d2"),
    "staytrue": ("2442/470/cherry-jpg.jpg", 483649,
        "1ea7c528ea737836cbad217979ad5baf2cf89a8781e9f4a6478d4afbe807947f"),
    "optimum": ("933/867/2024-07-19_23.jpg", 512534,
        "d58d3f57a7a740fac165ea51402278140dd9d760b43eec36315b53b01b071b02"),
    "modernarch": ("1360/537/2025-10-17_19-02-48-jpg.jpg", 162462,
        "d2c3623e8132bb2368e40a08cc2f5574bca67e4d05a7e663e008dc208dba6786"),
    "rotrblocks": ("597/901/0-main.jpg", 666327,
        "58d4b37156f0aae58f0b5d1eedf449cdab031743d5cd253f6d04a3160bc6d8bd"),
    "rotrblocks3d": ("598/914/13.jpg", 517393,
        "dd7dc0df8b8b4d9c6066d81325be96231cc8e2707dec919bd76947371e221fb6"),
}
_PRESETS = {"custom": "vanilla", "realistic": "derivative", "ultra_realistic": "reference"}
_CUSTOM = re.compile(r"custom-[0-9a-f]{16}")


def _realistic_slot(preset, pack, mobs, smooth):
    # Les captures antérieures sans suffixe de pack utilisaient toutes Patrix.
    suffix = "" if pack == "patrix" else "-" + pack + ("-mobs" if mobs else "")
    return preset + suffix + ("-smooth" if smooth else "")


def _night_suffix(night):
    # Les captures faites avant ce réglage gardent leur nom pour la nuit naturelle.
    return "" if night == "natural" else "-night-" + night


def _dof_suffix(dof):
    # Les anciennes captures utilisaient le flou d'origine de Derivative.
    return "" if dof == "cinematic" else "-dof-" + dof


_REALISTIC_SLOTS = {_realistic_slot(preset, pack, mobs, smooth) + effects + _night_suffix(night) + _dof_suffix(dof)
                    for preset in realisme.TEXTURE_FIELDS
                    for pack in ("patrix", *realisme.HD_TEXTURES)
                    for mobs in (False, True) for smooth in (False, True)
                    for night, _ in graphismes.NIGHT_LEVELS
                    for dof, _ in graphismes.DOF_LEVELS
                    for effects in ("", "-body", "-3d", "-body-3d")}


class View(NamedTuple):
    field: str
    value: str
    example: str
    slot: str = ""


def _slot(values):
    preset = values["preset"]
    smooth = values["animations"] == "smooth"
    effects = ("-body" if values.get("firstperson") == "on" else "") + (
        "-3d" if values.get("skinlayers3d") == "on" else "")
    mixed = any(values.get(field, "off") not in ("off", "on") for field in graphismes.PLAYER_EFFECTS)
    if mixed:
        effects = ""
    if preset != "custom" or values["shader"] != "off":
        effects += _night_suffix(values.get("night", "natural"))
    if preset != "custom":
        effects += _dof_suffix(values.get("dof", graphismes.DEFAULT_DOF))
    if mixed:
        effects += "-views-" + "".join(graphismes.effect_mask(values.get(field, "off"))
                                       for field in graphismes.PLAYER_EFFECTS)
    if preset != "custom":
        return _realistic_slot(preset, realisme.texture(values), realisme.separate_mobs(values), smooth) + effects
    # Les FPS, la VSync et une qualité désactivée ne changent pas la scène.
    recipe = [values[k] for k in ("engine", "texture", "shader", "distance", "backend")]
    if values["shader"] != "off":
        recipe.append(values["quality"])
    if smooth:
        recipe.append("smooth")
    if effects:
        recipe.append(effects)
    return "custom-" + sha256(json.dumps(recipe).encode()).hexdigest()[:16]


def request(field, values):
    """Séparer le rendu d'ensemble des illustrations propres à chaque option."""
    if field == "preset":
        preset = values[field]
        example = _PRESETS[preset]
        if not realisme.active(values):
            if values["shader"] != "off":
                example = values["shader"]
            elif values["texture"] != "default":
                example = values["texture"]
        return View(field, preset, example, _slot(values))
    if field == "patrix_mobs" and realisme.active(values) and realisme.texture(values) in realisme.HD_TEXTURES:
        if realisme.separate_mobs(values):
            return View(field, "on", "patrix")
        return View(field, "off", realisme.texture(values))
    if field == "texture":
        if realisme.active(values):
            pack = realisme.texture(values)
            return View(field, pack, "patrix_blocks" if pack == "patrix" else pack, _slot(values))
        if values[field] == "default":
            return View(field, "default", "personal", _slot(values))
        return View(field, values[field], values[field])
    if field == "shader":
        return View(field, values[field], "vanilla" if values[field] == "off" else values[field])
    if field == "distance" or (field == "quality" and values["shader"] != "off"):
        return View(field, values[field], "chart")
    return None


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


def _valid_slot(name):
    if isinstance(name, str) and (match := re.fullmatch(r"(.+)-views-[01]{8}", name)):
        return match[1] in _REALISTIC_SLOTS
    return isinstance(name, str) and (name == "custom" or name in _REALISTIC_SLOTS
                                      or _CUSTOM.fullmatch(name) is not None)


def begin(manager, key, values):
    """Le jeu produit lui-même la capture avec F2. Une seule session peut être active."""
    try:
        # Ces cartes imposent leurs ressources, même pour « Packs du jeu ».
        if key in graphismes.FIXED_TEXTURES:
            (manager.render_root / 'derniere-partie.json').unlink(missing_ok=True)
            return
        slot = _slot(values) if isinstance(values, dict) else values
        if _valid_slot(slot):
            state = json.dumps([key, slot, time.time_ns()]).encode()
            manager.base.write_atomic(manager.render_root / 'derniere-partie.json', state)
    except OSError:
        pass


def collect(manager):
    """Au retour dans le lanceur, mémoriser le dernier F2 sans déplacer l'original."""
    marker = manager.render_root / 'derniere-partie.json'
    try:
        if marker.is_symlink() or not marker.is_file() or marker.stat().st_size > 512:
            return
        key, slot, start = json.loads(marker.read_bytes())
        marker.unlink()
        if not _valid_slot(slot) or not isinstance(start, int) or not isinstance(key, str):
            return
        if key in graphismes.FIXED_TEXTURES:
            return
        game = manager.storage if key == 'classic' else manager.profile(key)
        shots = game / "screenshots"
        if shots.is_symlink() or not shots.is_dir():
            return
        candidates = ((p.stat().st_mtime_ns, p) for p in shots.glob('*.png')
                      if not p.is_symlink() and p.is_file())
        stamp, path = max(candidates, default=(0, None))
        if path and stamp >= start and _image(path):
            manager.base.write_atomic(manager.render_root / (slot + '.png'), path.read_bytes())
            if _CUSTOM.fullmatch(slot):
                copies = [p for p in manager.render_root.glob('custom-*.png')
                          if _CUSTOM.fullmatch(p.stem) and not p.is_symlink() and p.is_file()]
                for old in sorted(copies, key=lambda p: p.stat().st_mtime_ns, reverse=True)[8:]:
                    old.unlink()
    except (OSError, ValueError, TypeError, struct.error):
        pass


def _view(view):
    if isinstance(view, View):
        return view
    if isinstance(view, str) and view in _PRESETS:
        return View("preset", view, _PRESETS[view], view)
    raise ValueError("Aperçu inconnu.")


def _reference(manager, kind):
    if kind in _GALLERIES:
        asset, size, digest = _GALLERIES[kind]
        name = "galerie-" + asset.replace("/", "-")
        url = _CDN + asset
    else:
        number, size, digest = _EXAMPLES[kind]
        name = f"darknior-{number}.jpg"
        url = _URL + str(number) + ".jpg"
    return manager.render_root / name, dict(file=name, url=url, size=size, sha256=digest, pack="preview")


def preview(manager, view):
    from catalogue import validate_file
    view = _view(view)
    if _valid_slot(view.slot):
        local = manager.render_root / (view.slot + ".png")
        if _image(local):
            return local, "local"
    if view.example == "personal":
        return None, "personal"
    path, spec = _reference(manager, view.example)
    try:
        validate_file(path, spec)
        return path, view.example
    except (OSError, ValueError):
        return None, ""


def fetch(manager, view, *, check_image=None):
    from catalogue import fetch as download, validate_file
    kind = _view(view).example
    target, spec = _reference(manager, kind)
    if target.is_symlink():
        return None, ""
    with TemporaryDirectory(dir=manager.render_root) as tmp:
        staged = Path(tmp) / spec["file"]
        download(spec, staged)
        validate_file(staged, spec)
        if check_image:
            check_image(staged)
        staged.replace(target)
    return target, kind
