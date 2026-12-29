"""Associer les skins locaux aux pseudos de Couchcraft, indépendamment des manettes."""

import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import stat


_MODELS = {"armure": "Armure", "ingenieur": "Ingénieur"}
_NAME = re.compile(r"[A-Za-z0-9_]{1,16}")


def _read(path, limit):
    """Ne pas bloquer la fiche sur un gros fichier, une FIFO ou un lien inattendu."""
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            return None
        with path.open("rb") as stream:
            return stream.read(limit + 1)
    except OSError:
        return None


def _config(game, fallback, filename, field):
    for root in (game, fallback):
        if root is None:
            continue
        folder = root / "config"
        path = folder / filename
        if folder.is_symlink() or not os.path.lexists(path):
            continue
        try:
            data = json.loads(_read(path, 256 * 1024) or b"{}")
        except (ValueError, RecursionError):
            return None
        if isinstance(data, dict) and isinstance(data.get(field), list):
            return data[field]
        return None
    return None


def players(game, nickname, fallback=None):
    """Même ordre que la liste enregistrée. Un invité choisit son pseudo en rejoignant."""
    profiles = _config(game, fallback, "couchcraft-profiles.json", "profiles")
    if profiles is not None:
        guests = [p.get("name") for p in profiles if isinstance(p, dict)]
    else:
        guests = _config(game, fallback, "couchcraft.json", "guestNames")
        if guests is None:
            guests = ["Player2", "Player3", "Player4"]
    result, known = [], set()
    for name in [nickname, *guests]:
        if isinstance(name, str) and _NAME.fullmatch(name) and name.lower() not in known:
            result.append(name)
            known.add(name.lower())
    return result


def examples(names):
    return list(zip(names, ("armure", "ingenieur", "armure", "ingenieur")))


def _label(path, model, files):
    if path.parent.is_symlink():
        return "PNG perso"
    if not os.path.lexists(path):
        return _MODELS[model]
    data = _read(path, 16 * 1024)
    if data is not None:
        digest = hashlib.sha256(data).hexdigest()
        for key, label in _MODELS.items():
            spec = files.get(key, {})
            if digest == spec.get("sha256"):
                return label
    return "PNG perso"


def details(game, nickname, storage, files):
    """Aperçu avant le lancement. Un exemplaire déjà installé peut venir d’une autre fiche."""
    entries = []
    for name, model in examples(players(game, nickname, storage)):
        skin = _label(storage / "skins" / (name + ".png"), model, files)
        entries.append(f"{name} · {skin}")
    return "\n".join("    ".join(entries[i:i + 2]) for i in range(0, len(entries), 2))


def _directory(path):
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        raise ValueError(f"Dossier de skins inattendu · {path}")
    path.mkdir(exist_ok=True)
    return path


def _configure(path, atomic):
    # GameProfile lit les textures déjà fournies par Minecraft. Contrairement
    # à MojangAPI, il n'interroge aucun annuaire avec les pseudos locaux.
    site = {"name": "LocalSkin", "type": "Legacy", "skin": "LocalSkin/skins/{USERNAME}.png",
            "model": "auto", "checkPNG": True}
    settings = {"version": "15.2", "loadlist": [site], "forceLoadAllTextures": False, "enableCape": False}
    if os.path.lexists(path):
        # CSL réécrit le fichier en ajoutant ses réglages et ses chemins par
        # défaut. Ne compléter que l'ancienne liste locale du port.
        try:
            current = json.loads(_read(path, 256 * 1024) or b"null")
        except (ValueError, RecursionError):
            return
        if (not isinstance(current, dict) or current.get("version") != settings["version"]
                or current.get("forceLoadAllTextures") is not False or current.get("enableCape") is not False):
            return
        sites = current.get("loadlist")
        expanded = dict(site, cape="LocalSkin/capes/{USERNAME}.png", elytra="LocalSkin/elytras/{USERNAME}.png")
        if sites not in ([site], [expanded]):
            return
        settings = current
    settings["loadlist"].append({"name": "GameProfile", "type": "GameProfile"})
    atomic(path, (json.dumps(settings, indent=2) + "\n").encode())


def connect(game, storage, target, atomic, *, previous=()):
    config = _directory(game / "CustomSkinLoader")
    link = _directory(config / "LocalSkin") / "skins"
    if not os.path.lexists(link):
        link.symlink_to(target, target_is_directory=True)
    elif not link.is_symlink() or link.readlink() != target:
        if not link.is_symlink() or link.readlink() not in (storage / "skins", *previous):
            raise ValueError(f"Dossier de skins déjà utilisé · {link}")
        with TemporaryDirectory(dir=link.parent) as tmp:
            staged = Path(tmp) / "skins"
            staged.symlink_to(target, target_is_directory=True)
            staged.replace(link)
    _configure(config / "CustomSkinLoader.json", atomic)


def apply(game, bundle, nickname, storage, atomic):
    """Configurer le chargement local une seule fois et compléter uniquement les PNG absents."""
    target = _directory(storage / "skins")
    connect(game, storage, target, atomic)
    source = bundle / "skins"
    for src in source.glob("*-LICENSE.txt"):
        if not os.path.lexists(target / src.name):
            atomic(target / src.name, src.read_bytes())
    for player, model in examples(players(game, nickname, storage)):
        dest = target / (player + ".png")
        if not os.path.lexists(dest):
            atomic(dest, (source / (model + ".png")).read_bytes())
