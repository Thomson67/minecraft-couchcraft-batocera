"""Personnages du vestiaire, un choix par place Couchcraft, sans transfert au serveur."""
import hashlib
from io import BytesIO
from pathlib import Path
import re
import shutil
from zipfile import ZipFile, ZipInfo

import bpm_install
import wine_fox
import ysm_collection

ROOT = Path(__file__).resolve().parent
BUILTINS = {"chevalier": "Chevalier", "rodeuse": "Rôdeuse", "mage": "Mage", "explorateur": "Explorateur"}
MEMBERS = ("ysm.json", "models/main.json", "models/arm.json", "textures/default.png")
BRIDGE = "couchcraft-models.jar"
BRIDGE_SHA = "bad8e25ae47e221ff31565bfafacd697edda9c1e9bdf769a19b8b21cb584a9f7"
FILES = ("modeles_3d.py", "bpm_install.py", "wine_fox.py", "wine_fox_preview.py", "ysm_portraits.py", BRIDGE,
         *(f"modeles-3d/{key}.png" for key in BUILTINS),
         *(f"modeles-3d/{key}/{member}" for key in BUILTINS for member in MEMBERS)) + ysm_collection.FILES
LIMIT = 16 * 1024**2
EMPTY = ("",) * 4
IMPORT = re.compile(r"ysm-[a-f0-9]{64}")


def selected(manifest):
    rows = (manifest or {}).get("modeles_3d", list(EMPTY))
    # Un ancien modèle retiré rend son skin habituel à cette place uniquement.
    if isinstance(rows, list):
        rows = ["" if item in ysm_collection.RETIRED else item for item in rows]
    if (not isinstance(rows, list) or len(rows) != 4 or
            not all(isinstance(item, str) and (not item or item in BUILTINS or item in wine_fox.MODELS
                                              or item in ysm_collection.MODELS or IMPORT.fullmatch(item))
                    for item in rows)):
        raise ValueError("Sélection 3D invalide. Rouvre le vestiaire.")
    return rows


def _imports(manager):
    from catalogue import directory
    folder = directory(directory(manager.storage / "skins") / "mes-modeles-3d")
    for path in sorted(folder.iterdir(), key=lambda p: p.name.casefold()):
        if path.suffix.lower() != ".ysm" or path.is_symlink() or not path.is_file():
            continue
        if not 0 < path.stat().st_size <= LIMIT or any(not c.isprintable() for c in path.name):
            continue
        # Identifiant opaque : aucun nom fourni par le joueur ne sert de chemin dans la session.
        key = "ysm-" + hashlib.sha256(path.name.encode("utf-8")).hexdigest()
        yield key, path


def panel(manager, manifest):
    rows = selected(manifest)
    items = [dict(id=key, name=name, preview=ROOT / "modeles-3d" / (key + ".png"))
             for key, name in BUILTINS.items()]
    items.extend(wine_fox.panel(manager, rows))
    items.extend(ysm_collection.panel())
    for key, path in _imports(manager):
        preview = path.with_suffix(".png")
        items.append(dict(id=key, name=path.stem[:48],
                          preview=preview if not preview.is_symlink() and preview.is_file() else None))
    return dict(items=items, selected=rows, portrait_root=manager.folder)


def save(manager, manifest, bundle, rows, progress):
    """Le lot actif change seulement après préparation de tous les éléments."""
    from catalogue import directory
    rows = selected({"modeles_3d": rows})
    if not any(rows):
        return
    imports = dict(_imports(manager))
    for key in set(rows) - set(BUILTINS) - set(wine_fox.MODELS) - {""}:
        if key in ysm_collection.MODELS:
            ysm_collection.pack(key)  # Contrôler avant la bascule du vestiaire.
            continue
        if key not in imports:
            raise ValueError("Modèle absent. Rouvre le vestiaire.")
        target = directory(bundle / "modeles") / (key + ".ysm")
        shutil.copyfile(imports[key], target)
        if not 0 < target.stat().st_size <= LIMIT:
            raise ValueError("Modèle 3D trop volumineux.")
    runtime = bpm_install.prepare(manager, progress)
    if any(key in wine_fox.MODELS for key in rows):
        wine_fox.prepare(manager, progress, runtime)
    manager._render_assets("classic", manager.default_graphics("classic"), progress, models=True)
    manifest["modeles_3d"] = rows


def _pack(key, bundle):
    if key in ysm_collection.MODELS:
        return ysm_collection.pack(key)
    if key in BUILTINS:
        data = BytesIO()
        with ZipFile(data, "w") as archive:
            for member in MEMBERS:
                archive.writestr(ZipInfo(member), (ROOT / "modeles-3d" / key / member).read_bytes())
        return ".zip", data.getvalue()
    path = bundle / "modeles" / (key + ".ysm")
    if (path.parent.is_symlink() or path.is_symlink() or not path.is_file()
            or not 0 < path.stat().st_size <= LIMIT):
        raise ValueError("Modèle absent. Rouvre le vestiaire.")
    return ".ysm", path.read_bytes()


def equip(manager, bundle, session, rows):
    """Pas de copie dans config/better_player_model/custom que le serveur intégré indexe."""
    from catalogue import directory, validate_file
    bridge = ROOT / BRIDGE
    validate_file(bridge, dict(file=BRIDGE, sha256=BRIDGE_SHA))
    runtime = bpm_install.prepare(manager, None)
    for source, name in ((bridge, BRIDGE), (runtime, bpm_install.FILENAME)):
        dest = session / "mods" / name
        if dest.exists() or dest.is_symlink():
            raise ValueError(f"Nom de mod réservé · {name}")
        shutil.copyfile(source, dest)
    folder = directory(session / "personnages")
    names = {"": ""}
    collection = None
    for key in rows:
        if key in names:
            continue
        if key in wine_fox.MODELS:
            if collection is None:
                collection = wine_fox.prepare(manager, None, runtime)
            extension, data = ".zip", wine_fox.pack(collection, key)
        else:
            extension, data = _pack(key, bundle)
        if not 0 < len(data) <= LIMIT:
            raise ValueError("Modèle 3D trop volumineux.")
        filename = "cc_" + hashlib.sha256(data).hexdigest() + extension
        names[key] = filename
        (folder / filename).write_bytes(data)
    (folder / "slots.txt").write_text("".join(names[key] + "\n" for key in rows), encoding="ascii")
