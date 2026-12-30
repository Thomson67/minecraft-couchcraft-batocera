"""Better Player Model 1.1.6 pour Fabric 26.3, variante Java du mod."""
from http.client import HTTPException
import json
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile
from zipfile import BadZipFile, ZipFile, ZipInfo

from plages_github import _portion

SOURCE_NAME = "better-player-model-pure-java-1.1.6-26.3.jar"
SOURCE_SIZE = 36_404_727
SOURCE_SHA256 = "da792e2ce30f9678539d60030f7458f3ff790658a38cb59163cb9099ac51e004"
FILENAME = "better-player-model-couchcraft-1.1.6-26.3.jar"
SIZE = 24_313_398
SHA256 = "4aff779ed9330934ceb6779c960b5d9c6b00fd236eadfebc860783a30047219e"

SOURCE_PATH = "/Zhop0rez/BetterPlayerModel/releases/download/v1.1.6/" + SOURCE_NAME
_EXCLUDED = "assets/better_player_model/builtin/wine_fox/"
# Les 699 entrées de la collection optionnelle sont traitées à part dans wine_fox.
# Seules ces deux plages immuables sont demandées, avec fin exclue. La seconde
# conserve l'index ZIP, nécessaire pour contrôler la position de chaque entrée.
_RANGES = (
    (0, 13_808_891, "9918f7822590383b8844cd007e567175b43e5394998a0d8e0cce4ce8ffad3000"),
    (33_632_896, SOURCE_SIZE, "7006f1186ed9d843f700c746a2febb24106fc0051c43573f6d0c3037c000bb22"),
)


def _assemble(source, target):
    """Reconstituer sans recompression pour un résultat identique sur chaque PC."""
    with ZipFile(source) as jar, ZipFile(target, "x") as output:
        start, end = _RANGES[0][1], _RANGES[1][0]
        entries = sorted(jar.infolist(), key=lambda e: e.header_offset)
        if (json.loads(jar.read("fabric.mod.json"))["id"] != "better_player_model"
                or not {start, end}.issubset({e.header_offset for e in entries})):
            raise ValueError("Better Player Model · version inattendue.")
        for entry in entries:
            excluded = start <= entry.header_offset < end
            if excluded != entry.filename.startswith(_EXCLUDED):
                raise ValueError("Better Player Model · index ZIP inattendu.")
            if excluded:
                continue
            item = ZipInfo(entry.filename, (2000, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.external_attr = (0o40755 << 16 | 0x10) if entry.is_dir() else 0o100644 << 16
            output.writestr(item, jar.read(entry))


def _download(target, progress):
    with TemporaryFile(dir=target.parent) as source:
        for i, portion in enumerate(_RANGES, 1):
            progress(f"Better Player Model · GitHub {i}/{len(_RANGES)}")
            try:
                _portion(*portion, source, chemin=SOURCE_PATH, taille=SOURCE_SIZE)
            except (HTTPException, OSError, ValueError):
                # Les exceptions HTTP peuvent contenir une URL temporaire signée.
                raise ValueError("Better Player Model · téléchargement partiel impossible. "
                                 f"Réessaie ou dépose {SOURCE_NAME} dans catalogue/imports/.") from None
        try:
            _assemble(source, target)
        except (BadZipFile, KeyError, TypeError, ValueError):
            raise ValueError("Better Player Model · assemblage incorrect.") from None


def prepare(manager, progress):
    """Privilégier l'original local vérifié. Sans progression, contrôle hors ligne uniquement."""
    from catalogue import directory, validate_file

    original = manager.imports / SOURCE_NAME
    if manager.imports.is_symlink():
        raise ValueError("Better Player Model · lien inattendu dans les imports.")
    if original.is_symlink() or original.exists():
        validate_file(original, dict(file=SOURCE_NAME, size=SOURCE_SIZE, sha256=SOURCE_SHA256))
        return original

    wardrobe = manager.folder / "vestiaire"
    cache = wardrobe / "cache"
    target = cache / FILENAME
    if wardrobe.is_symlink() or cache.is_symlink() or target.is_symlink():
        raise ValueError("Better Player Model · lien inattendu dans le cache.")
    spec = dict(file=FILENAME, size=SIZE, sha256=SHA256)
    try:
        validate_file(target, spec)
    except ValueError:
        if progress is None:
            raise ValueError("Better Player Model · valide ton choix dans le vestiaire pour réparer le cache.") from None
        directory(wardrobe)
        directory(cache)
        with TemporaryDirectory(dir=cache) as tmp:
            staged = Path(tmp) / FILENAME
            _download(staged, progress)
            validate_file(staged, spec)
            staged.replace(target)
    return target
