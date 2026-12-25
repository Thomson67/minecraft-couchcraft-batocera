"""Reprendre les mondes des profils d’apparence dans Minecraft classique, une seule fois."""

import hashlib
import os
from pathlib import Path
import shutil
import stat
from tempfile import TemporaryDirectory

from catalogue import directory


PROFILES = {"skins": "Skins locaux", "faithful": "Faithful 32x", "staytrue": "Stay True Updated",
            "mario": "Super Mario Mash-up"}


def _check_entries(folder, names):
    # Ne pas importer de lien vers un autre monde ni de fichier spécial.
    for name in names:
        path = Path(folder) / name
        mode = path.lstat().st_mode
        if not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
            raise ValueError(f"lien ou fichier spécial dans {path}")
    return ()


def _copy(manager, key, world):
    identity = hashlib.sha256(os.fsencode(key + "/" + world.name)).hexdigest()
    receipt = directory(manager.folder / "mondes-repris") / identity
    if receipt.is_symlink():
        raise ValueError(f"lien inattendu dans {receipt}")
    if receipt.is_file():
        return
    saves = directory(manager.storage / "saves")
    # Le nom affiché dans level.dat est conservé. Le dossier distingue les homonymes.
    name = f"[{PROFILES[key]}] {world.name}"
    while len(os.fsencode(name)) > 240:
        name = name[:-1]
    destination = saves / name
    marker = ".reprise-" + identity
    number = 1
    while os.path.lexists(destination):
        # Une interruption après le renommage ne doit pas créer une deuxième copie.
        if (not destination.is_symlink() and destination.is_dir()
                and (destination / marker).is_file()):
            manager.base.write_atomic(receipt, os.fsencode(destination.name))
            return
        number += 1
        destination = saves / f"{name} ({number})"

    with TemporaryDirectory(dir=saves, prefix=".reprise-") as temp:
        staged = Path(temp) / "monde"
        shutil.copytree(world, staged, symlinks=True, ignore=_check_entries)
        (staged / marker).touch(exist_ok=False)
        if os.path.lexists(destination):
            raise FileExistsError(destination)
        staged.rename(destination)
    manager.base.write_atomic(receipt, os.fsencode(destination.name))
    print(f"Monde copié dans Minecraft classique → Solo · {destination.name}")


def recover(manager):
    """Appelé sous le verrou du port. Une erreur laisse l’original en place pour réessayer."""
    for key in PROFILES:
        profile = manager.profiles / key
        saves = profile / "saves"
        try:
            if profile.is_symlink() or saves.is_symlink():
                raise ValueError(f"lien inattendu dans {profile}")
            flag = profile / ".catalogue-v1"
            if flag.is_symlink() or not flag.is_file() or not saves.is_dir():
                continue
            worlds = sorted(saves.iterdir())
        except (OSError, ValueError) as error:
            print(f"Reprise impossible · {saves} · {error}")
            continue
        for world in worlds:
            try:
                if world.is_symlink():
                    raise ValueError("dossier lié")
                if world.is_dir() and any((world / name).is_file() for name in ("level.dat", "level.dat_old")):
                    _copy(manager, key, world)
            except (OSError, ValueError) as error:
                print(f"Original conservé dans {world} · {error}. Relance l’installation après correction.")
