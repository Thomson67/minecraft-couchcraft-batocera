"""Options du rendu 26.3, sans écriture sur le disque ni modification du ZIP."""

import re


FPS_LIMITS = ("30", "60", "90", "120")
# Java 26.3 interprète cette valeur de maxFps comme « Illimité ».
UNLIMITED_FRAMERATE_CUTOFF = "260"

SHADER_FILE = "ComplementaryUnbound_r5.10.1.zip"
_STYLES = {"reimagined": "1", "unbound": "4"}
_QUALITIES = ("low", "medium", "high", "ultra")
_NIGHT = {"soft": "1.30", "bright": "1.60", "very_bright": "2.00"}

# Iris déduit le profil à partir de ses options, il ne lit pas une clé « profile ».
# Valeurs des quatre préréglages de shaders/shaders.properties dans le ZIP r5.10.1.
# L'ordre des colonnes est celui de _QUALITIES. Le style est un réglage distinct.
_PRESETS = {
    "SHADOW_QUALITY":        ("0", "2", "2", "2"),
    "shadowDistance":        ("96.0", "128.0", "192.0", "224.0"),
    "WATER_REFLECT_QUALITY": ("2", "2", "2", "2"),
    "BLOCK_REFLECT_QUALITY": ("1", "1", "3", "3"),
    "LIGHTSHAFT_QUALI_DEFINE": ("0", "1", "2", "2"),
    "SSAO_QUALI_DEFINE":     ("2", "2", "2", "2"),
    "FXAA_DEFINE":           ("-1", "1", "1", "1"),
    "DETAIL_QUALITY":        ("2", "2", "2", "3"),
    "CLOUD_QUALITY":         ("2", "2", "2", "3"),
    "ANISOTROPIC_FILTER":    ("0", "0", "0", "8"),
    "COLORED_LIGHTING":      ("0", "0", "0", "256"),
    "WORLD_SPACE_REFLECTIONS": ("-1", "-1", "-1", "1"),
    "ENTITY_SHADOW":         ("-1", "-1", "1", "1"),
    "RAIN_PUDDLES":          ("0", "0", "0", "2"),
}


def shadow_distances():
    """Portée des ombres de chaque niveau de qualité, en blocs."""
    return {key: int(float(n)) for key, n in zip(_QUALITIES, _PRESETS["shadowDistance"])}


def complementary_overrides(values):
    """Options temporaires indépendantes de la qualité et du style de Complementary."""
    if values["shader"] == "off":
        return {}
    settings = {}
    if values.get("texture") in ("optimum", "rotrblocks", "rotrblocks3d", "modernarch"):
        settings["RP_MODE"] = "3"
        if values["quality"] in ("low", "medium"):
            settings["POM"] = "false"
    night = values.get("night", "natural")
    if night != "natural":
        # Le shader ignore LIGHT_NIGHT_I tant que les multiplicateurs sont désactivés.
        settings.update(LIGHT_COLOR_MULTS="true", LIGHT_NIGHT_I=_NIGHT[night])
    return settings


def _shader_text(existing, settings):
    # Le fichier .zip.txt est un fichier Java Properties. Garder les commentaires
    # et les réglages indépendants, y compris les valeurs sur plusieurs lignes.
    kept = []
    continued = skip = False
    for line in existing.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if not continued:
            stripped = line.lstrip(" \t\f")
            if stripped.startswith(("#", "!")):
                kept.append(line)
                continue
            skip = re.split(r"[ \t\f=:]", stripped, maxsplit=1)[0] in settings
        continued = (len(line) - len(line.rstrip("\\"))) % 2 == 1
        if not skip:
            kept.append(line)
    while kept and kept[-1] == "":
        kept.pop()
    # Une éventuelle continuation à la toute fin ne doit pas absorber SHADER_STYLE.
    if kept and (len(kept[-1]) - len(kept[-1].rstrip("\\"))) % 2:
        kept.append("")
    kept.extend(f"{key}={value}" for key, value in settings.items())
    return "\n".join(kept) + "\n"


def options(values, existing_shader_text=""):
    """Renvoie les clés Minecraft, les clés Iris et le contenu du ZIP.txt adjacent."""
    engine = values["engine"]
    shader = values["shader"]
    quality = values["quality"]
    distance = values["distance"]
    backend = values["backend"]
    vsync = values.get("vsync", "default")
    limit = values.get("fps_limit", "default")
    if (engine not in ("classic", "omega") or (shader != "off" and shader not in _STYLES)
            or quality not in _QUALITIES or distance not in ("default", "8", "12", "16", "24", "32")
            or backend not in ("default", "opengl", "vulkan") or vsync not in ("default", "on", "off")
            or limit not in ("default", "unlimited", *FPS_LIMITS)):
        raise ValueError("Réglage graphique inconnu.")
    if engine == "classic" and (shader != "off" or backend == "vulkan"):
        raise ValueError("Choisis Omega pour activer Complementary ou Vulkan.")

    minecraft = {}
    if vsync != "default":
        minecraft["enableVsync"] = "true" if vsync == "on" else "false"
    if limit != "default":
        minecraft["maxFps"] = UNLIMITED_FRAMERATE_CUTOFF if limit == "unlimited" else limit
    if distance != "default":
        minecraft["renderDistance"] = distance
    if backend != "default":
        # Minecraft sérialise la valeur de cette option sous forme de chaîne JSON.
        minecraft["preferredGraphicsBackend"] = f'"{backend}"'
    if engine == "classic":
        return minecraft, {}, existing_shader_text
    if shader == "off":
        return minecraft, {"enableShaders": "false"}, existing_shader_text

    index = _QUALITIES.index(quality)
    settings = {"SHADER_STYLE": _STYLES[shader]}
    settings.update((key, row[index]) for key, row in _PRESETS.items())
    iris = {"enableShaders": "true", "shaderPack": SHADER_FILE}
    return minecraft, iris, _shader_text(existing_shader_text, settings)
