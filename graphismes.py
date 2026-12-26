"""Réglages communs, contraintes des cartes et écriture réversible pour Minecraft et Iris."""

import json
import re
from zipfile import ZipFile, BadZipFile

import rendu_options


TEXTURES = {"faithful": "faithful-32x", "staytrue": "stay-true-updated"}
RENDER_MODS = ("couchcraft_omega", "sodium", "iris")
SHADER = "complementary-unbound"
FIXED_TEXTURES = {"anaglyph", "silta", "rulezero", "city"}


def choices(key):
    shaders = [("off", "Désactivés")]
    if key != "rulezero":
        shaders += [("reimagined", "Reimagined"), ("unbound", "Unbound")]
    textures = [("vanilla", "Vanilla"), ("faithful", "Faithful 32x"), ("staytrue", "Stay True Updated")]
    if key == "classic":
        textures.insert(0, ("default", "Packs du jeu"))
    elif key in FIXED_TEXTURES:
        textures = [("default", "Ressources du profil")]
    return {
        "engine": [("classic", "Couchcraft classique"), ("omega", "Couchcraft Omega Iris")],
        "shader": shaders,
        "quality": [("low", "Faible"), ("medium", "Moyenne"), ("high", "Haute"), ("ultra", "Ultra")],
        "texture": textures,
        "distance": [("default", "Réglage du jeu")] + [(str(d), f"{d} chunks") for d in (8, 12, 16, 24, 32)],
        "backend": [("default", "Réglage du jeu"), ("opengl", "OpenGL"), ("vulkan", "Vulkan")],
    }


def defaults(key):
    values = {name: pairs[0][0] for name, pairs in choices(key).items()}
    values["quality"] = "medium"
    return values


def for_mode(key, settings):
    """Appliquer les exceptions à la session sans modifier les préférences communes."""
    validate("classic", settings)
    values = settings.copy()
    if key in FIXED_TEXTURES:
        values["texture"] = "default"
    elif key != "classic" and values["texture"] == "default":
        # Seul le jeu classique dispose des packs personnels du joueur.
        values["texture"] = "vanilla"
    if key == "rulezero":
        values["shader"] = "off"
    return values


def validate(key, values):
    fields = choices(key)
    if not isinstance(values, dict) or values.keys() != fields.keys():
        raise ValueError("Réglages incomplets. Ouvre Paramètres → Lancement et graphismes puis utilise F5.")
    for name, pairs in fields.items():
        if not isinstance(values[name], str) or values[name] not in dict(pairs):
            raise ValueError(f"Choix graphique incompatible · {name}")
    rendu_options.options(values)


def check_asset(name, path, spec):
    """Les trois JAR de rendu forment un ensemble, distinct de la liste de mods ordinaires."""
    with ZipFile(path) as archive:
        if name == SHADER:
            if spec["file"] != rendu_options.SHADER_FILE or "shaders/shaders.properties" not in archive.namelist():
                raise ValueError("Archive Complementary incorrecte.")
        elif name in TEXTURES.values():
            if "pack.mcmeta" not in archive.namelist():
                raise ValueError("Pack de textures incorrect.")
        else:
            meta = json.loads(archive.read("fabric.mod.json"), strict=False)
            if meta.get("id") != name or meta.get("version") != spec["version"]:
                raise ValueError(f"Version ou identifiant inattendu · {name}")


def personal_mods(folder, *, omega=True, skins=False):
    """Conserver les autres JAR du jeu classique, même si CLauncher ajoute ses propres optimisations."""
    managed = {"couchcraft", "couchcraft_lan_auto", *RENDER_MODS}
    if omega:
        managed.add("fabric-api")
    if skins:
        managed.update(("customskinloader", "customskinloader-bootstrap"))
    for path in folder.iterdir():
        if path.name.startswith(".") or path.suffix.lower() != ".jar" or not path.is_file():
            continue
        try:
            with ZipFile(path) as jar:
                if "fabric.mod.json" in jar.namelist():
                    meta = json.loads(jar.read("fabric.mod.json"), strict=False)
                    if (meta.get("id") in managed
                            or "couchcraft" in meta.get("provides", [])):
                        continue
        except (BadZipFile, ValueError) as error:
            raise ValueError(f"Vérifie le mod personnel {path.name} avant de lancer Omega.") from error
        yield path


def _read(path):
    if path.is_symlink() or path.parent.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"Fichier de réglages inattendu · {path}")
    return path.read_bytes() if path.exists() else None


def _merge(raw, separator, desired, saved, fixed):
    """Retenir la valeur antérieure de chaque option le temps de son remplacement."""
    data = raw or b""
    if raw is None and separator == ":":
        data = b"version:5023\n"
    encoding = "utf-8" if separator == ":" else "latin-1"
    lines = data.decode(encoding).splitlines(keepends=True)
    edited = set(desired) | set(saved) | set(fixed)
    previous = {}
    keep = []
    for line in lines:
        if separator == ":":
            key = line.partition(":")[0]
        else:
            key = re.split(r"[ \t\f=:]", line.lstrip(), maxsplit=1)[0]
        if key in edited:
            previous[key] = line.rstrip("\r\n")
        else:
            keep.append(line)
    tail = []
    for key in list(saved):
        if key not in desired:
            original = saved.pop(key)
            if original is not None and key not in fixed:
                tail.append(original)
    for key, value in desired.items():
        saved.setdefault(key, previous.get(key))
        tail.append(key + separator + value)
    tail.extend(k + separator + v for k, v in fixed.items())
    body = "".join(keep)
    if tail:
        if body and not body.endswith(("\r", "\n")):
            body += "\n"
        body += "\n".join(tail) + "\n"
    return body.encode(encoding)


def _put(path, content, atomic):
    if content is None:
        path.unlink(missing_ok=True)
    else:
        atomic(path, content)


def apply(game, journal, values, packs, atomic, *, classic=False):
    """Rétablir seulement les champs libérés, sans écraser touches, pseudos et autres préférences."""
    previous = _read(journal)
    if previous is None and classic and values == defaults("classic"):
        return
    original = json.loads(previous) if previous is not None else {}
    if not isinstance(original, dict):
        raise ValueError(f"Sauvegarde des réglages illisible · {journal}")
    path = game / "shaderpacks" / (rendu_options.SHADER_FILE + ".txt")
    shader = values["shader"] != "off"
    raw = _read(path) if shader or "preset" in original else None
    minecraft, iris, preset = rendu_options.options(values, (raw or b"").decode("latin-1"))
    fixed = {}
    if not classic:
        fixed["fullscreen"] = "true"
    if packs is not None:
        selection = json.dumps(["vanilla", *["file/" + p for p in packs]])
        (minecraft if classic else fixed)["resourcePacks"] = selection

    changes = {}
    # Conserver aussi les clés sur le point d'être libérées en cas d'interruption.
    recovery = json.loads(previous or b"{}")
    for group, target, sep, wanted, forced in (
        ("jeu", game / "options.txt", ":", minecraft, fixed),
        ("iris", game / "config/iris.properties", "=", iris, {}),
    ):
        if not wanted and not forced and group not in original:
            continue
        before = _read(target)
        saved = original.setdefault(group, {})
        after = _merge(before, sep, wanted, saved, forced)
        if saved:
            recovery.setdefault(group, {}).update(saved)
        else:
            original.pop(group)
        if group == "iris" and not after and not wanted:
            after = None
        if before != after:
            changes[target] = (before, after)
    if shader:
        original.setdefault("preset", raw.decode("latin-1") if raw is not None else None)
        recovery["preset"] = original["preset"]
        changes[path] = (raw, preset.encode("latin-1"))
    elif "preset" in original:
        old = original.pop("preset")
        changes[path] = (raw, None if old is None else old.encode("latin-1"))

    def encode(data):
        return json.dumps(data, ensure_ascii=False).encode() if data else None

    if recovery and recovery != json.loads(previous or b"{}"):
        atomic(journal, encode(recovery))
    applied = []
    try:
        for target, (before, after) in changes.items():
            if before != after:
                _put(target, after, atomic)
                applied.append(target)
        if recovery != original:
            _put(journal, encode(original), atomic)
    except OSError:
        for target in reversed(applied):
            _put(target, changes[target][0], atomic)
        _put(journal, previous, atomic)
        raise
