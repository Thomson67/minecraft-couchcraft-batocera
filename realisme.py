"""Deux profils de session pour Java 26.3. Les paramètres manuels restent indépendants."""
from io import BytesIO
import json
from zipfile import ZipFile

CHOICES = [("custom", "Personnalisé"), ("realistic", "Réaliste"), ("ultra_realistic", "Ultra réaliste")]
EXTRAS = ("continuity", "lithium", "entity_texture_features", "entity_model_features")
MANAGED = {*EXTRAS, "physicsmod", "couchcraft_distance"}
DISTANCE_MOD = "couchcraft-distance.jar"
DISTANCE_HASH = "8b8dc55c0210125bb54dbdb7a4de31e592dab29161cc0f9467a8a792da7478c8"
NORMAL = "Derivative.zip"
OCEAN = "Derivative-Pro.zip"
DERIVATIVE = {
    "NORMAL_MAP": "true", "SPECULAR_MAP": "false", "PARALLAX": "false",
    "VOLUMETRIC_FOG_DENSITY": "1.0", "BLOOM_AMOUNT": "0.3",
    "AUTO_EXPOSURE_BIAS": "-0.5", "SPECULAR_HIGHLIGHT_BRIGHTNESS": "0.25",
}


def active(values):
    return values.get("preset") in ("realistic", "ultra_realistic")


def options(values):
    ultra = values["preset"] == "ultra_realistic"
    return dict(renderDistance="32" if ultra else "16", simulationDistance="12" if ultra else "8",
                preferredGraphicsBackend='"opengl"', entityDistanceScaling="1.0",
                ao="true", biomeBlendRadius="2", entityShadows="true", mipmapLevels="4",
                textureFiltering="0", maxAnisotropyBit="2", particles="0", renderClouds='"true"')


def ocean_zip(source):
    """Adaptation locale pour l'interface Ocean V3, d'après Bato-Minecraft v0.5.1.
    Le ZIP d'origine reste intact. Aucun shader ou fichier Pro n'est distribué.
    """
    prefix = "shaders/program/Gbuffers/Water."
    hooks = {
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
    output = BytesIO()
    with ZipFile(source) as src, ZipFile(output, "w") as dst:
        for entry in src.infolist():
            data = src.read(entry)
            if entry.filename in hooks:
                anchor, patch = hooks.pop(entry.filename)
                if data.count(anchor) != 1:
                    raise ValueError(f"Derivative 26.5 · repère absent dans {entry.filename}")
                data = data.replace(anchor, b"\n" + patch, 1)
            dst.writestr(entry, data)
        if hooks:
            raise ValueError("Derivative 26.5 · fichiers d’eau absents.")
        dst.comment = b"Couchcraft Batocera: Derivative 26.5 Ocean V3"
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
