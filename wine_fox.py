"""Collection facultative Wine Fox & Friends de Better Player Model 1.1.6."""
from http.client import HTTPException
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile
from zipfile import BadZipFile, ZipFile, ZipInfo

import bpm_install as bpm
from plages_github import _portion
from wine_fox_preview import render

PACK = "Wine Fox & Friends"
ACTION = "@wine-fox"
PREFIX = "assets/better_player_model/builtin/wine_fox/"
MODELS = {
    "01_taisho_maid": "Wine Fox · Taishō",
    "02_new_year": "Nouvel An",
    "03_astronaut": "Astronaute",
    "04_kongfu": "Kung-fu",
    "05_magical": "Magicienne",
    "06_hanfu": "Hanfu",
    "07_jk": "Uniforme scolaire",
    "08_sta": "Star Bai (Sta)",
    "09_hailuo": "Hailuo",
    "10_zhiban": "Zhiban",
    "11_salesperson": "Vendeuse",
    "12_little": "Petite Wine Fox",
    "13_matured": "Grande Wine Fox",
    "14_momo": "MoMo",
    "15_kluonoa": "KLuoNuoYa",
    "16_tactics": "Tenue tactique",
    "17_mini": "Wine Fox mini",
    "18_wedding": "Mariée Sakura",
    "19_nine_tailed": "Neuf queues",
    "20_survivor": "Survivante",
    "21_saint": "Sainte",
    "22_elf": "Elfe",
}
# Le cache du mod de base reste inchangé pour les quatre créations et les imports.
CACHE = "wine-fox-1.1.6.zip"
# Changer le cadrage sans invalider les modèles, ni réutiliser les anciens bustes.
PREVIEWS = "wine-fox-1.1.6-pied-v1"
SIZE = 49_342_019
SHA256 = "d8de25487539df14d3d76ea6e76008b17bb48662c9bbd76c2f816c4c4f97bf85"
EFFECTS = frozenset(name + ".ogg" for name in (
    "atk1", "atk2", "atk3", "atk3ready", "car_idle", "car_run", "def1", "def2",
    "fly_on", "horn", "horn_long", "magic01", "magic01_shoot", "magic_01",
    "magicbow", "motor", "shengyin", "swingsword", "swingswordspin", "swingswordtwo"))
# Plages immuables (fin exclue) des ressources et de l'index ZIP de la version
# Pure Java. Les en-têtes et données des 26 pistes ne sont jamais demandés.
_RANGES = (
    (13_808_891, 14_309_274, "5d96a95a248ed7b065ff2de86bb801a3ba74829c2a06676f58a52a3462d27926"),
    (15_036_272, 16_333_239, "66d3c8bd66df0955efd57647e2edf8677dc0134c1266ba3c4c4aa9813a1d0d7a"),
    (16_619_156, 17_343_680, "39bd1c05d6718e225fa0bdb2103f51a5153c0b3c1492d7fd86ea763313ee9172"),
    (17_980_271, 19_827_516, "3a6e5786f520b2a82a58add0ccd71b8788327d6438176c22031cd03cb3b07325"),
    (20_585_286, 20_591_998, "7b4e696da16d90a8dc8de55ff95db58f79db81f1690881ad9af8a18f4013bf06"),
    (23_079_526, 23_392_391, "adcb7f5be703e6c6d86159f54c5e2e91af2459ac01d6121f7760379ab6a54337"),
    (23_992_245, 24_029_922, "39909857c9f93baf140d070683a38cb8292af303a9168f49fb3111ae36562fd0"),
    (24_187_348, 25_638_827, "38b8b687cadc4f723f69c3f2073f43473bc22587e72f9535390c300aa89cd182"),
    (26_365_813, 27_106_108, "f0a8b7023d092137a5d5e686651d08137cf37c16832c665b0d8a78d52f463155"),
    (27_392_564, 27_399_141, "ee3f74cdb814cf6b90fa19a6f82c577bb4e562445e8aba8ef42d99b23914308c"),
    (27_669_339, 27_700_555, "ed52e590c9de11c0b6a3643988bfa6c88804ed0a4cba205d5aaabfbc5e2405c2"),
    (27_870_887, 28_473_348, "36639510931fa7eb883a493776f535863a2d2a9e6eeb77ccbd94672f0a839d5d"),
    (29_200_346, 29_461_802, "e70609d0e150a90500fe0b5171e26666049608288a5e46917e999cd4b162acbb"),
    (29_747_725, 30_140_492, "2a262eae18205ff75e61142f4939b20d6a31eb5d9a2e615e60f43f682e137fcc"),
    (30_426_946, 31_156_551, "284f6153f163e4765aa796a85fa2b91bc74d664b5217ca57f5c494729102062c"),
    (31_426_747, 31_494_202, "cac4ae0a1df442e41a46d0dba7ce4a49186422d2c8d32490072306e2d4f7a322"),
    (31_664_532, 32_445_771, "0de4e4ceed36d7803f5fb2672f190545284fec9c9211508be1c00fe41f0a67c8"),
    (32_732_223, 32_944_473, "817a1db56f52214b410aef6bc6ab7745e1bc7c02591e28aa3c1e876922ffd90a"),
    (33_384_995, 33_632_896, "c2d42bc5f2d45620ee55116f87354e7ad9aa5281d73b55f814d453110393f91b"),
    (36_148_186, 36_404_727, "1197b1a23a8592cc2cfb91729d7f8b4320c84f99e00654a9b07aa92321337cc6"),
)


def _assemble(source, target):
    """Les animations restent intactes. BPM ignore les pistes absentes."""
    with ZipFile(source) as jar, ZipFile(target, "x") as output:
        entries = sorted(jar.infolist(), key=lambda e: e.header_offset)
        muted = effects = 0
        for item, following in zip(entries, entries[1:]):
            name = item.filename
            if not name.startswith(PREFIX):
                continue
            included = any(a <= item.header_offset and following.header_offset <= b
                           for a, b, _ in _RANGES[:-1])
            audio = name.endswith(".ogg")
            keep = not audio or name.rsplit("/", 1)[-1] in EFFECTS
            if included != keep:
                raise ValueError("Wine Fox · index ZIP inattendu.")
            if item.is_dir():
                continue
            if not keep:
                muted += 1
                continue
            if audio:
                effects += 1
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            payload = jar.read(item)
            if name == PREFIX + "14_momo/animations/tlm.animation.json":
                # Un seul événement déclenche un disque du jeu dans le lot 1.1.6.
                payload = payload.replace(b'"minecraft:music_disc.strad"', b'""')
            output.writestr(info, payload)
        if (muted, effects) != (26, 28):
            raise ValueError("Wine Fox · index ZIP inattendu.")


def _download(target, progress):
    with TemporaryFile(dir=target.parent) as source:
        for i, block in enumerate(_RANGES, 1):
            progress(f"Wine Fox · GitHub {i}/{len(_RANGES)}")
            try:
                _portion(*block, source, chemin=bpm.SOURCE_PATH, taille=bpm.SOURCE_SIZE)
            except (HTTPException, OSError, ValueError):
                raise ValueError("Wine Fox · Téléchargement interrompu. Réessaie depuis le vestiaire.") from None
        try:
            _assemble(source, target)
        except (BadZipFile, KeyError, ValueError):
            raise ValueError("Wine Fox · index ZIP inattendu.") from None


def prepare(manager, progress, runtime=None):
    """Source locale prioritaire. Aucun réseau au lancement."""
    from catalogue import directory, validate_file
    original = manager.imports / bpm.SOURCE_NAME
    if runtime is None and (original.exists() or original.is_symlink()):
        runtime = bpm.prepare(manager, None)
    if runtime == original:
        return runtime
    cache = directory(directory(manager.folder / "vestiaire") / "cache")
    target = cache / CACHE
    if target.is_symlink():
        raise ValueError("Wine Fox · lien inattendu dans le cache.")
    spec = dict(file=CACHE, size=SIZE, sha256=SHA256)
    try:
        validate_file(target, spec)
    except ValueError:
        if progress is None:
            raise ValueError("Wine Fox · Valide tes choix dans le vestiaire pour réparer le cache.") from None
        with TemporaryDirectory(dir=cache) as tmp:
            staged = Path(tmp) / CACHE
            _download(staged, progress)
            validate_file(staged, spec)
            staged.replace(target)
    return target


def _items(folder=None):
    return [dict(id=key, name=name, pack=PACK, preview=folder / (key + ".png") if folder else None)
            for key, name in MODELS.items()]


def install(manager, progress=None):
    """Le worker du vestiaire génère les vues en pied absentes, hors du fil GTK."""
    from catalogue import directory
    source = prepare(manager, progress)
    cache = directory(directory(manager.folder / "vestiaire") / "cache")
    folder = directory(cache / PREVIEWS)
    items = _items(folder)
    missing = []
    for item in items:
        preview = item["preview"]
        if preview.is_symlink() or not preview.is_file() or not preview.stat().st_size:
            missing.append(item)
    if not missing:
        return items
    with ZipFile(source) as jar, TemporaryDirectory(dir=folder) as tmp:
        for i, item in enumerate(missing, 1):
            preview = item["preview"]
            if progress:
                progress(f"Wine Fox · Aperçus · {i}/{len(missing)}")
            try:
                staged = Path(tmp) / preview.name
                render(jar, PREFIX + item["id"] + "/", staged)
                staged.replace(preview)
            except (ImportError, OSError, ValueError, KeyError, StopIteration, BadZipFile):
                # L'absence d'une dépendance graphique ne prive pas du modèle.
                item["preview"] = None
    return items


def panel(manager, rows):
    """La première ouverture des skins ne télécharge jamais la collection."""
    action = dict(id=ACTION, name=PACK, preview=None)
    if ((manager.imports / bpm.SOURCE_NAME).is_file()
            or (manager.folder / "vestiaire" / "cache" / CACHE).is_file()):
        try:
            items = install(manager)
            action["preview"] = items[0]["preview"]
            return [action, *items]
        except (OSError, ValueError, BadZipFile):
            pass
    if any(key in MODELS for key in rows):
        # Une réparation de cache ne doit jamais réinitialiser les places choisies.
        return [action, *_items()]
    return [action]


def pack(source, key):
    """Un ZIP YSM autonome par variante, en conservant crédits, licence et contrôleurs."""
    if key not in MODELS:
        raise ValueError("Wine Fox · Modèle inconnu.")
    root = PREFIX + key + "/"
    data = BytesIO()
    with ZipFile(source) as library, ZipFile(data, "w") as archive:
        for entry in library.infolist():
            if entry.filename.startswith(root) and not entry.is_dir():
                archive.writestr(ZipInfo(entry.filename[len(root):]), library.read(entry))
        if "ysm.json" not in archive.namelist():
            raise ValueError("Wine Fox · Modèle absent.")
    return data.getvalue()
