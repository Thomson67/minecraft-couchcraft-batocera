"""Réglages communs, contraintes des cartes et écriture réversible pour Minecraft et Iris."""

import json
import re
from zipfile import ZipFile, BadZipFile

import rendu_options
import realisme


_PACKS = {
    "faithful": ("faithful-32x", "Faithful 32x"),
    "staytrue": ("stay-true-updated", "Stay True Updated"),
    "faithful64": ("faithful-64x", "Faithful 64x"),
    "optimum": ("optimum-realism", "Optimum Realism 64x"),
    "rotrblocks": ("rotrblocks", "rotrBLOCKS 128x · 2D"),
    "rotrblocks3d": ("rotrblocks-3d", "rotrBLOCKS 128x · 3D"),
    "modernarch": ("modernarch", "ModernArch 128x"),
}
TEXTURES = {key: slug for key, (slug, _) in _PACKS.items()}
REALISTIC_PACKS = [("patrix", "Patrix 32x"), *((name, _PACKS[name][1]) for name in realisme.HD_TEXTURES)]
RENDER_MODS = ("couchcraft_omega", "sodium", "iris")
SHADER = "complementary-unbound"
PLAYER_ANIMATIONS = "spa_packs"
ANIMATIONS_MOD = "couchcraft-animations.jar"
ANIMATIONS_HASH = "94fa7656cb739bfc2d7373f99d452c1aaf50683a7af542eb806b7208dbc19b45"
MOTION_MOD = "couchcraft-motion.jar"
MOTION_HASH = "0f4bf5051103e9cb25be4e19d7ed39c53d875bce12c9cbb4812b779ed5aca04d"
RELIEF_MOD = "couchcraft-relief.jar"
RELIEF_HASH = "6bbe05f6e7cc5aed47d460b56431ddcfae55748546df194f47d829e6b0cac88e"
EFFECTS_MOD = "couchcraft-effects.jar"
EFFECTS_HASH = "1c375a70c2733cdfa9a7817cba4c79f6b5afc27d2bd2f12e45d75c3fbe1d6c28"
PLAYER_EFFECTS = {
    "firstperson": ("firstperson", "notenoughanimations"),
    "skinlayers3d": ("skinlayers3d",),
}
ANIMATION_CONFLICTS = {"smoothplayeranimations", "smoothplayeranimations_lv2", "mc_motion_matching"}
FIXED_TEXTURES = {"anaglyph", "silta", "rulezero", "city"}
NIGHT_LEVELS = [("natural", "Naturelle"), ("soft", "Légèrement éclaircie"),
                ("bright", "Claire"), ("very_bright", "Très claire")]
DOF_LEVELS = [("off", "Désactivée"), ("light", "Légère"),
              ("foreground", "Premier plan net"), ("cinematic", "Cinématique")]
DEFAULT_DOF = "foreground"


def choices(key):
    shaders = [("off", "Désactivés")]
    if key != "rulezero":
        shaders += [("reimagined", "Reimagined"), ("unbound", "Unbound")]
    textures = [("vanilla", "Vanilla"), *((name, label) for name, (_, label) in _PACKS.items())]
    if key == "classic":
        textures.insert(0, ("default", "Packs du jeu"))
    elif key in FIXED_TEXTURES:
        textures = [("default", "Ressources du profil")]
    return {
        "preset": realisme.CHOICES if key not in FIXED_TEXTURES else realisme.CHOICES[:1],
        "engine": [("classic", "Couchcraft classique"), ("omega", "Couchcraft Omega Iris")],
        "shader": shaders,
        "quality": [("low", "Faible"), ("medium", "Moyenne"), ("high", "Haute"), ("ultra", "Ultra")],
        "night": list(NIGHT_LEVELS),
        "dof": list(DOF_LEVELS),
        "texture": textures,
        **{field: list(REALISTIC_PACKS) for field in realisme.TEXTURE_FIELDS.values()},
        "patrix_mobs": [("on", "Oui"), ("off", "Non")],
        "animations": [("classic", "Classiques"), ("smooth", "Fluides")],
        **{field: [("off", "Non"), ("on", "Oui")] for field in PLAYER_EFFECTS},
        "model_hud": [("off", "Non"), ("on", "Oui")],
        "distance": [("default", "Réglage du jeu")] + [(str(d), f"{d} chunks") for d in (8, 12, 16, 24, 32)],
        "backend": [("default", "Réglage du jeu"), ("opengl", "OpenGL"), ("vulkan", "Vulkan")],
        "fps": [("default", "Réglage du jeu"), ("on", "Toujours"), ("overlay", "Avec F3")],
        "vsync": [("default", "Réglage du jeu"), ("on", "Activée"), ("off", "Désactivée")],
        "fps_limit": [("default", "Réglage du jeu"),
                      *((n, n + " FPS") for n in rendu_options.FPS_LIMITS), ("unlimited", "Illimité")],
    }


def defaults(key):
    values = {name: pairs[0][0] for name, pairs in choices(key).items()}
    values["quality"] = "medium"
    values["dof"] = DEFAULT_DOF
    values["patrix_mobs"] = realisme.DEFAULT_MOBS
    return values


def for_mode(key, settings):
    """Appliquer les exceptions à la session sans modifier les préférences communes."""
    # Compléter les anciens fichiers classic.json et global.json sans les réécrire.
    values = settings
    if isinstance(settings, dict):
        values = {**dict.fromkeys(realisme.TEXTURE_FIELDS.values(), "patrix"), **dict.fromkeys(PLAYER_EFFECTS, "off"),
                  "patrix_mobs": realisme.DEFAULT_MOBS, "preset": "custom", "animations": "classic", "fps": "default",
                  "model_hud": "off",
                  "vsync": "default", "fps_limit": "default", "night": "natural", "dof": DEFAULT_DOF, **settings}
    validate("classic", values)
    if key in FIXED_TEXTURES:
        if realisme.active(values):
            # Ne jamais reprendre le shader ou les textures d'un ancien profil manuel sur ces cartes.
            values.update(preset="custom", shader="off")
        values["texture"] = "default"
    elif key != "classic" and values["texture"] == "default":
        # Seul le jeu classique dispose des packs personnels du joueur.
        values["texture"] = "vanilla"
    if key == "rulezero":
        values["shader"] = "off"
    return values


def effect_mask(value):
    """Les réglages historiques s'appliquent aux quatre places, de J1 à J4."""
    if value == "on":
        return "1111"
    if value == "off":
        return "0000"
    if not isinstance(value, str) or not re.fullmatch("[01]{4}", value):
        raise ValueError("Réglage par joueur invalide.")
    return value


def effect_value(mask):
    mask = effect_mask(mask)
    return {"1111": "on", "0000": "off"}.get(mask, mask)


def validate(key, values):
    fields = choices(key)
    if not isinstance(values, dict) or values.keys() != fields.keys():
        raise ValueError("Réglages incomplets. Ouvre Paramètres → Lancement et graphismes puis utilise F5.")
    for name, pairs in fields.items():
        if name in PLAYER_EFFECTS and values[name] == effect_value(values[name]):
            continue
        if not isinstance(values[name], str) or values[name] not in dict(pairs):
            raise ValueError(f"Choix graphique incompatible · {name}")
    rendu_options.options(values)


def check_asset(name, path, spec):
    """Les trois JAR de rendu forment un ensemble, distinct de la liste de mods ordinaires."""
    with ZipFile(path) as archive:
        if name == SHADER:
            if spec["file"] != rendu_options.SHADER_FILE or "shaders/shaders.properties" not in archive.namelist():
                raise ValueError("Archive Complementary incorrecte.")
        elif name == "derivative":
            if spec["file"] != realisme.NORMAL or not any(p.startswith("shaders/") for p in archive.namelist()):
                raise ValueError("Archive Derivative incorrecte.")
        elif name == "patrix" or name in TEXTURES.values():
            if "pack.mcmeta" not in archive.namelist():
                raise ValueError("Pack de textures incorrect.")
        else:
            meta = json.loads(archive.read("fabric.mod.json"), strict=False)
            # Pour les nouveaux mods, la version de publication diffère parfois de la
            # version Fabric (+mc, -fabric…). Le SHA-256 fixe déjà le binaire exact.
            if meta.get("id") != name or (name not in realisme.MANAGED and meta.get("version") != spec["version"]):
                raise ValueError(f"Version ou identifiant inattendu · {name}")


def player_mods(values, *, models=False):
    # La sélection des modèles ne change que les passerelles ajoutées à la session.
    mods = [PLAYER_ANIMATIONS] if values["animations"] == "smooth" else []
    for field, names in PLAYER_EFFECTS.items():
        if "1" in effect_mask(values[field]):
            mods.extend(names)
    return mods


def personal_mods(folder, *, omega=True, skins=False, realistic=False, player=(), models=False):
    """Conserver les autres JAR du jeu classique, même si CLauncher ajoute ses propres optimisations."""
    managed = {"couchcraft", "couchcraft_lan_auto", "couchcraft_effects", "couchcraft_motion",
               *RENDER_MODS, *player}
    if models:
        managed.update({PLAYER_ANIMATIONS, "firstperson", "notenoughanimations", "skinlayers3d",
                        "couchcraft_animations", "couchcraft_relief", "better_player_model",
                        "couchcraft_models", "yes_steve_model", *ANIMATION_CONFLICTS})
    if omega or player or models:
        managed.add("fabric-api")
    if PLAYER_ANIMATIONS in player:
        managed.add("couchcraft_animations")
        if "skinlayers3d" in player:
            managed.add("couchcraft_relief")
    if skins:
        managed.update(("customskinloader", "customskinloader-bootstrap"))
    if realistic:
        managed.update(realisme.MANAGED)
    for path in folder.iterdir():
        if path.name.startswith(".") or path.suffix.lower() != ".jar" or not path.is_file():
            continue
        try:
            with ZipFile(path) as jar:
                if "fabric.mod.json" in jar.namelist():
                    meta = json.loads(jar.read("fabric.mod.json"), strict=False)
                    ids = {str(name).lower() for name in (meta.get("id"), *meta.get("provides", []))}
                    if PLAYER_ANIMATIONS in player and ids & ANIMATION_CONFLICTS:
                        raise ValueError(f"{path.name} incompatible avec Smooth Player Animations. "
                                         "Choisis les animations classiques ou déplace ce mod personnel.")
                    if "firstperson" in player and "fastanim" in ids:
                        raise ValueError(f"{path.name} incompatible avec First-person Model. "
                                         "Désactive Corps en vue subjective ou déplace ce mod personnel.")
                    if "tlskincape" in ids and ("firstperson" in player or "skinlayers3d" in player):
                        raise ValueError(f"{path.name} incompatible avec First-person Model et 3D Skin Layers. "
                                         "Désactive les deux effets ou déplace ce mod personnel.")
                    if ids & managed:
                        continue
        except (BadZipFile, json.JSONDecodeError, UnicodeDecodeError) as error:
            raise ValueError(f"Vérifie le mod personnel {path.name} avant de lancer le jeu.") from error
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
    stream = iter(lines)
    for line in stream:
        if separator == "=" and not line.lstrip().startswith(("#", "!")):
            # Properties Java peut continuer une valeur sur la ligne suivante.
            while True:
                text = line.rstrip("\r\n")
                if (len(text) - len(text.rstrip("\\"))) % 2 == 0:
                    break
                continuation = next(stream, None)
                if continuation is None:
                    line += "\n\n"
                    break
                line += continuation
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


# Les deux préréglages F3 de Java 26.3. Dès qu'on choisit un affichage
# différent pour les FPS, Minecraft attend une liste « custom » complète.
_FPS = "minecraft:fps"
_DEBUG_PROFILES = {
    "default": ("3d_crosshair", "game_version", "tps", "memory", "system_specs",
                "player_position", "player_section_position", "simple_performance_impactors"),
    "performance": ("tps", "gpu_utilization", "memory", "simple_performance_impactors"),
}


def _debug_profile(raw):
    profile = json.loads(raw) if raw is not None else {"DataVersion": 5023, "profile": "default"}
    if not isinstance(profile, dict):
        raise ValueError
    if "profile" in profile:
        name = profile.pop("profile")
        if not isinstance(name, str) or name not in _DEBUG_PROFILES or "custom" in profile:
            raise ValueError
        custom = {"minecraft:" + key: "inOverlay" for key in _DEBUG_PROFILES[name]}
        custom[_FPS] = "alwaysOn" if name == "performance" else "inOverlay"
        profile["custom"] = custom
    elif not isinstance(profile.get("custom"), dict):
        raise ValueError
    custom = profile["custom"]
    if "fps" in custom:
        custom.setdefault(_FPS, custom.pop("fps"))
    return profile


def _set_fps(raw, mode, original):
    """Conserver les autres lignes F3, même celles modifiées entre deux parties."""
    data = _debug_profile(raw)
    entries = data["custom"]
    if mode == "default":
        saved = original.pop("fps")
        if saved is not None and not isinstance(saved, str):
            raise ValueError
        before = None if saved is None else saved.encode("utf-8")
        previous = _debug_profile(before)
        if raw is None:
            return before
        if _FPS in previous["custom"]:
            entries[_FPS] = previous["custom"][_FPS]
        else:
            entries.pop(_FPS, None)
        # Rétablir exactement le préréglage ou le fichier d'origine si possible.
        if data == previous:
            return before
    else:
        target = {"on": "alwaysOn", "overlay": "inOverlay"}[mode]
        if entries.get(_FPS) == target:
            return raw
        original.setdefault("fps", raw.decode("utf-8") if raw is not None else None)
        entries[_FPS] = target
    return (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def apply(game, journal, values, packs, atomic, *, classic=False, pro=False):
    """Rétablir seulement les champs libérés, sans écraser touches, pseudos et autres préférences."""
    previous = _read(journal)
    if previous is None and classic and values == defaults("classic"):
        return
    original = json.loads(previous) if previous is not None else {}
    if not isinstance(original, dict):
        raise ValueError(f"Sauvegarde des réglages illisible · {journal}")
    path = game / "shaderpacks" / (rendu_options.SHADER_FILE + ".txt")
    realistic = realisme.active(values)
    shader = not realistic and values["shader"] != "off"
    raw = _read(path) if shader or "preset" in original else None
    # Complementary peut rester actif quand on change de textures ou de nuit.
    # Conserver la clé historique « materials » pour relire les journaux antérieurs.
    recovery = json.loads(previous or b"{}")
    source = raw
    overrides = rendu_options.complementary_overrides(values) if shader else {}
    if shader and (overrides or "materials" in original):
        saved = original.setdefault("materials", {})
        source = _merge(raw, "=", overrides, saved, {})
        if saved:
            recovery.setdefault("materials", {}).update(saved)
        else:
            original.pop("materials")
    elif not shader:
        original.pop("materials", None)
    manual = dict(values, shader="off", engine="omega") if realistic else values
    minecraft, iris, preset = rendu_options.options(manual, (source or b"").decode("latin-1"))
    if realistic:
        minecraft.update(realisme.options(values))
        iris.update(enableShaders="true", shaderPack=realisme.shader_name(values, pro))
    fixed = {}
    if not classic:
        fixed["fullscreen"] = "true"
    if packs is not None:
        selected = ["vanilla", *["file/" + p for p in packs]]
        if realistic:
            selected.append("continuity:glass_pane_culling_fix")
        selection = json.dumps(selected)
        (minecraft if classic else fixed)["resourcePacks"] = selection

    changes = {}
    # Conserver aussi les clés sur le point d'être libérées en cas d'interruption.
    files = [
        ("jeu", game / "options.txt", ":", minecraft, fixed),
        ("iris", game / "config/iris.properties", "=", iris, {}),
    ]
    inherit = {}
    for base, foreground in realisme.FOREGROUND.items():
        inherit[foreground] = game / "shaderpacks" / (base + ".txt")
        for name in (base, foreground):
            desired = realisme.derivative_options(values) if iris.get("shaderPack") == name else {}
            files.append((name, game / "shaderpacks" / (name + ".txt"), "=", desired, {}))
    for group, target, sep, wanted, forced in files:
        if not wanted and not forced and group not in original:
            continue
        before = _read(target)
        saved = original.setdefault(group, {})
        source = before
        if wanted and before is None and group in inherit:
            # Au premier passage, reprendre les réglages personnels de la variante
            # d'origine après restauration de ses éventuelles options temporaires.
            parent = inherit[group]
            source = changes[parent][1] if parent in changes else _read(parent)
        after = _merge(source, sep, wanted, saved, forced)
        if saved:
            recovery.setdefault(group, {}).update(saved)
        else:
            original.pop(group)
        if sep == "=" and not after and not wanted:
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

    if pro or "physics" in original:
        target = game / "config/physicsmod/physics_client_config.json"
        if (game / "config").is_symlink():
            raise ValueError("Dossier config inattendu.")
        before = _read(target)
        saved = original.setdefault("physics", {})
        after = realisme.physics_config(before, pro, saved)
        if saved:
            recovery["physics"] = saved
        else:
            original.pop("physics")
        changes[target] = (before, after)

    mode = values["fps"]
    if mode != "default" or "fps" in original:
        target = game / "debug-profile.json"
        before = _read(target)
        try:
            after = _set_fps(before, mode, original)
        except (ValueError, RecursionError) as error:
            # En cas de JSON illisible, rendre la main au jeu reste possible.
            if mode != "default":
                raise ValueError("Profil de débogage illisible. Pour jouer, remets les FPS "
                                 f"sur « Réglage du jeu ». · {target}") from error
            original.pop("fps", None)
            after = before
        if "fps" in original:
            recovery["fps"] = original["fps"]
        if before != after:
            changes[target] = (before, after)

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
