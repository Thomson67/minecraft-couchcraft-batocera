"""Imports de cartes Java fournies localement, sans modification de la sauvegarde source."""
import gzip
from io import BytesIO
from pathlib import Path
import re
import shutil
import stat
import time
from zipfile import BadZipFile, ZipFile, is_zipfile
import zlib

LIMIT = 128 * 1024**2
DATA_VERSION = 5023  # Java 26.3


def ready(path, waiting=False):
    if path.is_symlink() or not path.is_file():
        return False
    info = path.stat()
    if waiting and time.time_ns() - info.st_ctime_ns < 1_000_000_000:
        return False
    if not 0 < info.st_size <= LIMIT:
        raise ValueError(f"Taille du ZIP incorrecte · {path.name}")
    if not is_zipfile(path):
        raise ValueError(f"ZIP incomplet ou illisible · {path.name}")
    return True


def checked_prefix(archive):
    # Le ZIP peut avoir un dossier parent, mais il ne doit contenir qu'un seul monde.
    levels = [m for m in archive.infolist() if m.filename.split("/")[-1] == "level.dat"
              and not m.filename.startswith("__MACOSX/")]
    if len(levels) != 1:
        raise ValueError("Le ZIP doit contenir un seul monde Java avec son level.dat.")
    member = levels[0]
    prefix = member.filename[:-len("level.dat")]
    if (member.file_size > 4 * 1024**2 or "\\" in prefix or prefix.startswith("/") or
            any(p in (".", "..") for p in prefix.split("/"))):
        raise ValueError("Dossier de monde incorrect.")
    try:
        with gzip.GzipFile(fileobj=BytesIO(archive.read(member))) as stream:
            data = stream.read(4 * 1024**2 + 1)
    except (OSError, EOFError, zlib.error, BadZipFile) as error:
        raise ValueError("Le level.dat de la carte est illisible.") from error
    # Marqueur TAG_Int de DataVersion dans le composé Data de la sauvegarde.
    match = re.search(rb"\x03\x00\x0bDataVersion(.{4})", data, re.DOTALL)
    if (len(data) > 4 * 1024**2 or not data.startswith(b"\x0a\x00\x00\x0a\x00\x04Data")
            or not match or int.from_bytes(match[1], "big") != DATA_VERSION):
        raise ValueError("Cette sauvegarde ne correspond pas à Minecraft Java 26.3.")
    return prefix


def unpack(path, dest):
    if not ready(path):
        raise ValueError(f"Carte absente · Dépose {path.name} dans catalogue/imports/.")
    with ZipFile(path) as src:
        prefix = checked_prefix(src)
        dest.mkdir()
        seen, size = set(), 0
        for member in src.infolist():
            if not member.filename.startswith(prefix) or member.is_dir():
                continue
            name = member.filename[len(prefix):]
            size += member.file_size
            if (name in seen or "\\" in name or any(part in ("", ".", "..") for part in name.split("/"))
                    or stat.S_ISLNK(member.external_attr >> 16) or member.flag_bits & 1
                    or size > 512 * 1024**2 or len(seen) >= 16000):
                raise ValueError("Chemin ou volume de carte invalide.")
            seen.add(name)
            if name == "session.lock" or name.startswith("__MACOSX/"):
                continue
            if Path(name).suffix.lower() in {".jar", ".class", ".exe", ".dll", ".so", ".sh", ".py", ".bat", ".cmd"}:
                raise ValueError("Fichier de programme inattendu dans la carte.")
            target = dest / name
            target.parent.mkdir(exist_ok=True, parents=True)
            with src.open(member) as source, target.open("xb") as out:
                shutil.copyfileobj(source, out, length=256*1024)


def use_world(spec, imports, saves, work, bundle):
    # Ne pas réimporter une carte commencée pendant une réparation ou un changement de skins.
    world = saves / spec["world"]
    existing = world.exists()
    if world.is_symlink() or (existing and (not (world / "level.dat").is_file() or
                                            (world / "level.dat").is_symlink())):
        raise ValueError(f"Sauvegarde à vérifier · {world}")
    if not existing:
        world = work / spec["world"]
        unpack(imports / spec["file"], world)
    # Le client d'un autre PC doit aussi activer les ressources locales en LAN.
    for rel in ("resourcepacks/resources.zip", "resources.zip"):
        pack = world / rel
        if pack.parent.is_symlink() or pack.is_symlink():
            raise ValueError("Lien de ressources inattendu.")
        if pack.is_file():
            if pack.stat().st_size > LIMIT:
                raise ValueError("Pack de carte trop grand.")
            with ZipFile(pack) as z:
                if "pack.mcmeta" not in z.namelist():
                    raise ValueError("Pack de carte sans métadonnées.")
            target = bundle / "resourcepacks" / (spec["world"] + "-ressources.zip")
            shutil.copyfile(pack, target)
            return None if existing else world, target
    if spec.get("pack_required"):
        raise ValueError("Le ZIP de Rule Zero doit inclure son pack resourcepacks/resources.zip.")
    return None if existing else world, None
