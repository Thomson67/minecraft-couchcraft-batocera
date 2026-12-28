"""Deux profils de session pour Java 26.3. Les paramètres manuels restent indépendants."""
from io import BytesIO
import json
from zipfile import ZipFile, ZipInfo

CHOICES = [("custom", "Personnalisé"), ("realistic", "Réaliste"), ("ultra_realistic", "Ultra réaliste")]
TEXTURE_FIELDS = {"realistic": "realistic_texture", "ultra_realistic": "ultra_realistic_texture"}
HD_TEXTURES = ("optimum", "rotrblocks", "rotrblocks3d", "modernarch")
DEFAULT_MOBS = "on"
EXTRAS = ("continuity", "lithium", "entity_texture_features", "entity_model_features")
MANAGED = {*EXTRAS, "physicsmod", "couchcraft_distance"}
DISTANCE_MOD = "couchcraft-distance.jar"
DISTANCE_HASH = "8b8dc55c0210125bb54dbdb7a4de31e592dab29161cc0f9467a8a792da7478c8"
NORMAL = "Derivative.zip"
OCEAN = "Derivative-Pro.zip"
FOREGROUND = {NORMAL: "Derivative-Couchcraft-DOF.zip", OCEAN: "Derivative-Pro-Couchcraft-DOF.zip"}
# Derivative 26.5 utilise 0.0005 par défaut. BASIC_BRIGHTNESS affecterait
# aussi les grottes et le plein jour. Laisser cette valeur au joueur.
_NIGHT = {"soft": "0.001", "bright": "0.002", "very_bright": "0.004"}
# Valeurs proposées par Derivative 26.5. Le rayon du flou du fond est
# proportionnel à l'intensité, y compris quand la cible est très proche.
_DOF_INTENSITY = {"light": "0.001", "foreground": "0.0015", "cinematic": "0.005"}
DERIVATIVE = {
    "NORMAL_MAP": "true", "SPECULAR_MAP": "false", "PARALLAX": "false",
    "VOLUMETRIC_FOG_DENSITY": "1.0", "BLOOM_AMOUNT": "0.3",
    "AUTO_EXPOSURE_BIAS": "-0.5", "SPECULAR_HIGHLIGHT_BRIGHTNESS": "0.25",
}


def active(values):
    return values.get("preset") in TEXTURE_FIELDS


def texture_field(values):
    """Un choix de textures par profil, y compris le profil personnalisé."""
    return TEXTURE_FIELDS.get(values.get("preset"), "texture")


def texture(values):
    return values[texture_field(values)]


def separate_mobs(values):
    return active(values) and texture(values) in HD_TEXTURES and values.get("patrix_mobs", DEFAULT_MOBS) == "on"


# L'archive 26.3 de Patrix contient aussi des entités de blocs (coffres, pots,
# panneaux…) et des équipements de joueur. Ne pas les substituer au pack choisi.
_MOBS = frozenset("""
    allay armadillo axolotl bat bear bee blaze breeze camel cat chicken copper_golem
    cow creaking creeper dolphin enderman endermite fish fox frog ghast goat guardian
    hoglin horse illager iron_golem llama nautilus panda parrot phantom pig piglin
    rabbit sheep silverfish skeleton slime sniffer snow_golem spider squid strider
    sulfur_cube tadpole turtle wandering_trader warden witch wither wolf zombie
""".split())


def _mob_file(name):
    if name in ("CREDITS.txt", "Features List (mobs).txt"):
        return True
    if not name.startswith("assets/minecraft/") or not name.endswith(
            (".png", ".png.mcmeta", ".properties", ".jem")):
        return False
    path = name.removeprefix("assets/minecraft/")
    if path.startswith("optifine/cem/"):
        # Tous les modèles de cette version concernent les créatures, sauf la cloche.
        return path != "optifine/cem/bell.jem"
    if path.startswith(("optifine/anim/golem_eyes", "optifine/anim/warden_horn")):
        return True
    if path.startswith(("textures/entity/", "optifine/random/entity/")):
        group, _, rest = path.split("/entity/", 1)[1].partition("/")
        if group == "equipment":
            return rest.partition("/")[0].endswith(("_saddle", "_body"))
        return group in _MOBS
    return False


def mob_pack(source):
    """Construire sur le PC un complément reproductible depuis le ZIP vérifié."""
    data = BytesIO()
    with ZipFile(source) as src, ZipFile(data, "w") as dst:
        meta = json.loads(src.read("pack.mcmeta"))
        meta["pack"]["description"] = "Patrix 32x · Mobs · Couchcraft"
        dst.writestr(ZipInfo("pack.mcmeta"), json.dumps({"pack": meta["pack"]}))
        for item in src.infolist():
            if _mob_file(item.filename):
                dst.writestr(ZipInfo(item.filename), src.read(item))
        if "assets/minecraft/optifine/cem/cow.jem" not in dst.namelist():
            raise ValueError("Modèles de créatures manquants dans Patrix.")
    return data.getvalue()


def shader_name(values, pro):
    base = OCEAN if pro else NORMAL
    return FOREGROUND[base] if values["dof"] == "foreground" else base


def derivative_options(values):
    """Cartes de normales labPBR, sans les reflets rouges observés avec Derivative."""
    settings = DERIVATIVE.copy()
    if texture(values) in HD_TEXTURES:
        settings["TEXTURE_FORMAT"] = "0"
    night = values.get("night", "natural")
    if night != "natural":
        settings["NIGHT_BRIGHTNESS"] = _NIGHT[night]
    mode = values["dof"]
    settings["DOF_ENABLED"] = "false" if mode == "off" else "true"
    if mode != "off":
        settings.update(FOCUS_MODE="0", DOF_IGNORE_HAND="true", DOF_INTENSITY=_DOF_INTENSITY[mode])
    if mode == "foreground":
        settings["DOF_CHROMA_DISPERSION"] = "false"
    return settings


def options(values):
    ultra = values["preset"] == "ultra_realistic"
    return dict(renderDistance="32" if ultra else "16", simulationDistance="12" if ultra else "8",
                preferredGraphicsBackend='"opengl"', entityDistanceScaling="1.0",
                ao="true", biomeBlendRadius="2", entityShadows="true", mipmapLevels="4",
                textureFiltering="0", maxAnisotropyBit="2", particles="0", renderClouds='"true"')


def _ocean_hooks():
    """Interface Ocean V3, d'après Bato-Minecraft v0.5.1."""
    prefix = "shaders/program/Gbuffers/Water."
    return {
        prefix + "vert": (
            b"viewPos = gl_ModelViewMatrix * gl_Vertex;",
            b"""#ifdef PHYSICS_OCEAN_V3
    viewPos = gl_ModelViewMatrix * physics_oceanVertex(gl_Vertex);
#else
    viewPos = gl_ModelViewMatrix * gl_Vertex;
#endif
"""),
        prefix + "frag": (
            b"if (materialIDs == 17u) normalData = FixWaterNormal",
            b"""#ifdef PHYSICS_OCEAN_V3
    PhysicsOceanData ccSea = physics_oceanFragment();
    normalData = normalize(mat3(gbufferModelView) * ccSea.normal);
    albedo.rgb = mix(albedo.rgb, vec3(1.0), clamp(ccSea.foam, 0.0, 1.0));
#endif
    if (materialIDs == 17u) normalData = FixWaterNormal"""),
    }


# Dans la passe de sommets, neuf lectures par sommet du plein écran suffisent.
# L'écartement dépend de la hauteur de la vue pour garder le même angle en split.
# La médiane rejette une silhouette centrale isolée. On conserve une visée
# lointaine à travers une ouverture même si son encadrement domine les mesures.
_SCENE_FOCUS = b"""
        float ccDepths[9];
        int ccCount = 0;
        float ccAim = 0.0;
        for (int ccY = -1; ccY <= 1; ++ccY) {
            for (int ccX = -1; ccX <= 1; ++ccX) {
                vec2 ccOffset = vec2(0.17 * float(ccX), 0.12 * float(ccY)) * (screenSize).y;
                ivec2 ccPos = clamp(ivec2(screenSize * 0.5 + ccOffset), ivec2(0), ivec2(screenSize) - 1);
                float ccDepth = texelFetch(depthtex2, ccPos, 0).x;
                if (ccDepth < 0.56 || ccDepth >= 0.999999) continue;
                float ccZ = (ccDepth * 2.0 - 1.0) * gbufferProjectionInverse[2][3]
                            + gbufferProjectionInverse[3][3];
                float ccDistance = 1.0 / max(ccZ, 0.00001);
                if (ccX == 0 && ccY == 0) ccAim = ccDistance;
                int ccIndex = ccCount;
                while (ccIndex > 0) {
                    if (ccDepths[ccIndex - 1] <= ccDistance) break;
                    ccDepths[ccIndex] = ccDepths[ccIndex - 1];
                    --ccIndex;
                }
                ccDepths[ccIndex] = ccDistance;
                ++ccCount;
            }
        }
        float ccSceneFocus = 64.0;
        if (ccCount >= 4) ccSceneFocus = clamp(max(ccAim, ccDepths[ccCount / 2]), 2.0, 64.0);
        float ccPrev = (prevCenterDepth >= 2.0 && prevCenterDepth <= 64.0) ? prevCenterDepth : ccSceneFocus;
        float ccTau = ccSceneFocus > ccPrev ? 0.12 : 0.28;
        float ccBlend = 1.0 - exp(-clamp(frameTime, 0.0, 0.1) / ccTau);
        centerDepthSmooth = 1.0 / mix(1.0 / ccPrev, 1.0 / ccSceneFocus, ccBlend);
"""

# Derivative tronque les décalages aux pixels entiers. Pour un rayon inférieur
# au pixel, mélanger progressivement le filtrage à la couleur d'origine.
_BLUR_RADIUS = b"""
    float ccBlurRadius = max(abs(CoC.x), abs(CoC.y));
    float ccRamp = smoothstep(ccSharpRange, ccSharpRange + max(12.0, focusDist), dist);
    float ccAmount = ccRamp * min(ccBlurRadius / 1.65, 1.0) * 0.75;
    if (ccAmount < 0.02) {
        sceneData = texelFetch(colortex4, texel, 0).rgb;
        return;
    }
    CoC *= clamp(ccBlurRadius, 1.65, 2.0) / ccBlurRadius;
"""


def _focus_hook(data):
    start = b"centerDepthSmooth = mix(prevCenterDepth, centerDepth,"
    if data.count(start) != 1:
        raise ValueError("Derivative 26.5 · mise au point temporelle introuvable.")
    before, _, tail = data.partition(start)
    expression, end, after = tail.partition(b";")
    if not end or b"FOCUSING_SPEED" not in expression or b"\n" in expression:
        raise ValueError("Derivative 26.5 · expression de mise au point inattendue.")
    return before + _SCENE_FOCUS + after


def _foreground(data, legacy=False):
    """Derivative 26.5. La passe des entités peut contenir les bras et les objets.
    Conserver la mise au point de chaque vue et ne flouter que ce qui est derrière.
    """
    anchor = b"float dist = GetDepthLinear(depth);"
    if data.count(anchor) != 1:
        raise ValueError("Derivative 26.5 · calcul de profondeur introuvable.")
    # Même seuil pour la cible et les échantillons, avec une petite marge pour
    # les arrondis entre la profondeur du tampon et la distance de mise au point.
    if legacy:
        # Conserver exactement les octets de la première version pour la migration.
        protection = b"""
    focusDist = max(2.0, focusDist);
    float ccSharpDepth = far * (focusDist - near) / ((far - near) * focusDist) + 0.000001;"""
    else:
        # Laisser de la place au personnage à la troisième personne et à sa
        # proximité immédiate, même pendant le changement de mise au point.
        protection = b"""
    focusDist = max(2.0, focusDist);
    float ccSharpRange = max(5.0, focusDist * 1.15);
    float ccSharpDepth = far * (ccSharpRange - near) / ((far - near) * ccSharpRange) + 0.000001;"""
        scale = b"CoC *= screenSize * DOF_INTENSITY * 1e3 * TAU;"
        blend = b"sceneData *= rSteps;"
        if data.count(scale) != 1 or data.count(blend) != 1:
            raise ValueError("Derivative 26.5 · rayon de flou introuvable.")
        data = data.replace(scale, scale + _BLUR_RADIUS)
        data = data.replace(blend, blend + b"""
    sceneData = mix(texelFetch(colortex4, texel, 0).rgb, sceneData, ccAmount);""")
    data = data.replace(anchor, protection + b"""
    if (depth <= ccSharpDepth) {
        sceneData = texelFetch(colortex4, texel, 0).rgb;
        return;
    }
    """ + anchor)
    # Empêcher le flou d'étaler la silhouette sur le décor, y compris les
    # échantillons rouge et bleu décalés. Comparer les profondeurs non linéaires.
    for coord, count in ((b"sampleCoord", 2), (b"sampleCoordR", 1), (b"sampleCoordB", 1)):
        test = b"IsDofHandPixel(" + coord + b")"
        if data.count(test) != count:
            raise ValueError("Derivative 26.5 · échantillonnage de profondeur inattendu.")
        data = data.replace(test, b"texelFetch(depthtex1, " + coord + b", 0).x <= ccSharpDepth || " + test)
    return data


def shader_zip(source, *, pro, foreground, legacy=False):
    """Créer uniquement sur le PC les variantes nécessaires, depuis le ZIP vérifié."""
    hooks = _ocean_hooks() if pro else {}
    dof = "shaders/program/Post/DoF.glsl"
    temporal = "shaders/program/Post/Temporal.vert"
    output = BytesIO()
    with ZipFile(source) as src, ZipFile(output, "w") as dst:
        if foreground and (src.namelist().count(dof) != 1 or (not legacy and src.namelist().count(temporal) != 1)):
            raise ValueError("Derivative 26.5 · fichier de profondeur de champ absent ou en double.")
        for entry in src.infolist():
            data = src.read(entry)
            if foreground and entry.filename == dof:
                data = _foreground(data, legacy)
            if foreground and not legacy and entry.filename == temporal:
                data = _focus_hook(data)
            if entry.filename in hooks:
                anchor, patch = hooks.pop(entry.filename)
                if data.count(anchor) != 1:
                    raise ValueError(f"Derivative 26.5 · repère absent dans {entry.filename}")
                data = data.replace(anchor, b"\n" + patch, 1)
            # Sortie reproductible sans recompression pour les nouvelles variantes.
            # Conserver à l'octet près les anciens ZIP Ocean déjà installés.
            dst.writestr(ZipInfo(entry.filename) if foreground else entry, data)
        if hooks:
            raise ValueError("Derivative 26.5 · fichiers d’eau absents.")
        dst.comment = b"Couchcraft Batocera: Derivative 26.5" + (b" Ocean V3" if pro else b"") + (
            b" DOF" if foreground else b"")
    return output.getvalue()


def physics_config(before, pro, saved):
    """Ne toucher qu'aux deux paramètres de vagues. Garder les autres choix du joueur."""
    data = json.loads(before) if before is not None else {}
    if not isinstance(data, dict):
        raise ValueError("Configuration de Physics Mod incorrecte.")
    for key in ("oceanPhysics", "oceanRainDropParticles"):
        if pro:
            saved.setdefault(key, [data[key]] if key in data else [])
            data[key] = True
        elif key in saved:
            old = saved.pop(key)
            if old:
                data[key] = old[0]
            else:
                data.pop(key, None)
    if not pro and not data:
        return None
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
