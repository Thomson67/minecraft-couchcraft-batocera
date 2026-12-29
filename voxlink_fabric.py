"""VoxLink Fabric pour les seules sessions Online de Minecraft 26.3."""
import json
from pathlib import Path
import shlex
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

import catalogue
import voxlink_config


SPEC = {
    "file": "voxlink-1.2.4-26.3-fabric.jar",
    "url": "https://cdn.modrinth.com/data/qqeQJjgq/versions/1yxkyz6M/voxlink-1.2.4-26.3-fabric.jar",
    "size": 1115531,
    "sha512": ("b9a085a47ed7332bbd2a43a9bf78e532309e090ca3d54ded01aaa4460e97c198"
               "9d2b56993225d60339ab9d4eba906381f3f83a1c24275433036ee5acecd8b451"),
    "mod_id": "voxlink",
    "version": "1.2.4-26.3",
}


class Conflict(ValueError):
    """Un autre exemplaire de VoxLink ou du pont est déjà chargé dans cette session."""


class ConfigError(ValueError):
    """Le profil ne permet pas de garantir les paramètres de confidentialité."""


def _metadata(path):
    try:
        with ZipFile(path) as jar:
            if "fabric.mod.json" not in jar.namelist():
                return {}
            meta = json.loads(jar.read("fabric.mod.json"), strict=False)
            if not isinstance(meta, dict):
                raise ValueError
            return meta
    except (BadZipFile, ValueError, RecursionError, RuntimeError) as error:
        raise ValueError(f"Mod Fabric illisible · {path.name}") from error


def _has_api(folder):
    # Une bibliothèque telle que fabric-api-base ne remplace pas l'API complète.
    found = False
    for path in folder.iterdir():
        if path.name.startswith(".") or path.suffix.lower() != ".jar" or not path.is_file():
            continue
        meta = _metadata(path)
        aliases = meta.get("provides", [])
        ids = [meta.get("id"), *aliases] if isinstance(aliases, list) else [meta.get("id")]
        if any(name in ids for name in ("voxlink", "couchcraft_online", "couchcraft_servers")):
            raise Conflict(f"Mod Online déjà présent · {path.name}")
        if "fabric-api" in ids:
            found = True
    return found


def _check(path, spec):
    catalogue.validate_file(path, spec)
    meta = _metadata(path)
    if meta.get("id") != spec["mod_id"] or meta.get("version") != spec["version"]:
        raise ValueError(f"Identifiant ou version Fabric incorrecte · {path.name}")


def _cached(folder, spec):
    filename = spec["file"]
    if Path(filename).name != filename or not filename.endswith(".jar"):
        raise ValueError("Nom de fichier Fabric incorrect.")
    target = catalogue.directory(folder) / filename
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise ValueError(f"Cache Online inattendu · {target}")
    try:
        _check(target, spec)
    except ValueError:
        with TemporaryDirectory(dir=folder) as temp:
            staged = Path(temp) / filename
            catalogue.fetch(spec, staged)
            _check(staged, spec)
            staged.replace(target)
    return target


def check_session(manager, key, env):
    """Contrôler le dossier actif sans charger de mod ni modifier la configuration."""
    if key == "classic":
        game = manager.storage
        session = manager.render_root / ".session/mods"
        # isolate_mods peut être actif pour Omega, les skins ou le LAN.
        isolated = f"-Dfabric.modsFolder={session}" in shlex.split(env.get("_JAVA_OPTIONS", ""))
        active = session if isolated else game / "mods"
    else:
        game = manager.profile(key)
        active = game / ".session/mods"
    return game, _has_api(active)


def mods(manager, key, env, *, local_profiles=False):
    """Préparer les JAR à joindre au vocal, sans écrire dans les dossiers mods du joueur."""
    game, has_api = check_session(manager, key, env)
    paths = [_cached(manager.base.ROOT / "voxlink", SPEC)]
    if not has_api:
        paths.append(_cached(manager.render_root / "cache", manager.files["fabric-api"]))
    try:
        voxlink_config.prepare(game, local_profiles=local_profiles)
    except (OSError, ValueError) as error:
        raise ConfigError from error
    return paths
