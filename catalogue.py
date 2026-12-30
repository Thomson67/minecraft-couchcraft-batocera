"""Catalogue Couchcraft. Les données de chaque profil survivent à ses extensions."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import subprocess
from tempfile import TemporaryDirectory
import time
from urllib.parse import urlsplit
from uuid import uuid4
from zipfile import ZipFile, ZipInfo

import survie
import aventures
import graphismes
import modeles_3d
import realisme
import mondes
import narrations
import reseau
import lancement
from fiches import FICHES, survie_card
from packs_visuels import fetch_visual
from twilightforest import fetch_twilight

LOCK = Path(__file__).with_name("catalogue.lock.json")
CAMPAIGNS = {entry["id"]: entry for entry in narrations.campaigns() + aventures.campaigns()}
MC = "26.3"
M = "https://modrinth.com/"
DEFAULT_HINT = "Dans Solo, crée un monde. Chaque invité rejoint ensuite avec Start."
LOCAL = "Dépose le JAR de l’auteur dans saves/minecraft/catalogue/imports/."
# Titre, catégorie, description, source, artefact principal.
CARDS = {
    "classic": ("Minecraft classique", "Mes mondes",
                "Dans Solo, crée un monde ou reprends une sauvegarde. Si CLauncher s’ouvre, garde 26.3 et Fabric puis appuie sur Start.", "", None),
    "anaglyph": ("Anaglyph", "Campagne",
                 "Explorez des ruines en deux couleurs et résolvez des énigmes à deux. Comptez 30 à 45 min.",
                 "https://github.com/Ctarron/Anaglyph", "anaglyph"),
    "last-adventure": ("The Last Adventure", "Campagne coop",
                       "Six portes, six défis et deux combats de boss. Une aventure en anglais à partir d’un village enneigé.",
                       "https://github.com/jannispkz/mc-the-last-adventure", "last-adventure"),
    **{k: (v["title"], "Histoire · FR", v["description"], "", None) for k, v in CAMPAIGNS.items()},
    "town": ("New in Town", "Campagne",
             "Fondez une colonie, défendez-la des invasions et portez le combat dans le Nether.",
             M+"datapack/new-in-town", "new-in-town"),
    "rulezero": ("Rule Zero", "Campagne",
                 "Un cube bavard vous confie cinq règles à respecter. Le temps, la taille et la gravité s’en mêlent. Flashs et vue inversée.",
                 "https://www.curseforge.com/minecraft/worlds/rule-zero/files/10306543", "rulezero"),
    "city": ("Ultimate Warrior · City of the Dead", "Campagne",
             "Retrouvez les secrets d’une ville en ruine, ouvrez ses quartiers et survivez aux vagues de zombies.",
             "https://www.planetminecraft.com/project/ultimate-warrior-city-of-the-dead/", "city"),
    "bacap": ("BlazeandCave’s Advancements", "Défis",
              "Plus de 1 000 objectifs en survie. Progresse à ton rythme et compare tes exploits avec tes amis.",
              M+"datapack/blazeandcaves-advancements-pack", "blazeandcaves-advancements-pack"),
    "recipes": ("Advancement Recipes", "Quêtes",
                "Les recettes se débloquent en terminant des séries de défis, du bois à la netherite.",
                M+"datapack/advancement-recipes", "advancement-recipes"),
    "dungeons": ("Dungeons and Taverns", "Exploration",
                 "Pars en quête de donjons et de trésors. Repère les tavernes en chemin.",
                 M+"datapack/dungeons-and-taverns", "dungeons-and-taverns"),
    "qraftyfied": ("Qraftyfied", "Exploration",
                   "Des dizaines de nouvelles structures à dénicher au fil de vos expéditions.",
                   M+"datapack/qraftyfied", "qraftyfied"),
    "terralith": ("Terralith", "Exploration",
                  "Explore de nouveaux biomes, des reliefs spectaculaires et des grottes inédites.",
                  M+"mod/terralith", "terralith"),
    "nether": ("BetterNether", "Exploration",
               "Franchis un portail pour découvrir les biomes et les créatures d’un Nether transformé.",
               M+"mod/betternether", "betternether"),
    "ferme": ("Farmer’s Delight", "Survie",
              "Cultive un potager et prépare des repas en équipe avec de nouveaux ustensiles.",
              M+"mod/farmers-delight-refabricated", "farmers-delight-refabricated"),
    "end": ("BetterEnd", "Exploration", "Explore les îles de l’End. Le lanceur vérifie le JAR et installe ses quatre dépendances.",
            M+"mod/betterend/version/bJL5FcNQ", "betterend"),
    "silta": ("Tales of Silta", "Magie", "Magie, sorts et combats de boss. Installation automatique du datapack et des visuels sans les musiques du pack.",
              M+"datapack/tales-of-silta/version/ToS-2.2-for26.3", "tales-of-silta"),
    "twilightforest": ("The Twilight Forest", "Exploration",
                       "Ouvre un portail vers la forêt du crépuscule. Explore les donjons et bats les boss pour débloquer de nouvelles régions.",
                       "https://github.com/Lonmo0208/Twilightforest-Re26/releases/tag/Fabric-26.3-4.8.4219", "twilightforest"),
}


def json_bytes(data):
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()


def directory(path):
    if path.is_symlink():
        raise ValueError(f"Lien inattendu dans le catalogue · {path}")
    path.mkdir(exist_ok=True)
    return path


def checksum(path, algorithm="sha256"):
    h = hashlib.new(algorithm)
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_file(path, spec, *, original=False):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Fichier absent ou lien inattendu · {spec['file']}")
    size = path.stat().st_size
    expected = spec
    if not original and size != spec.get("size"):
        for variant in ("visual", "sans_musique"):
            if variant in spec and size == spec[variant]["size"]:
                expected = spec[variant]
                break
    if size != expected.get("size", size):
        raise ValueError(f"Fichier absent ou taille incorrecte · {spec['file']}")
    if "tree_sha256" not in expected:
        algo = "sha512" if "sha512" in expected else "sha256"
        if checksum(path, algo) != expected[algo]:
            raise ValueError(f"Empreinte incorrecte · {spec['file']}")


def fetch(spec, target):
    if spec.get("local") or "visual" in spec or "sans_musique" in spec:
        raise ValueError("Téléchargement intégral non prévu pour ce contenu.")
    url = spec["url"]
    parts = urlsplit(url)
    gallery = (spec.get("pack") == "preview" and parts.netloc == "media.forgecdn.net"
               and parts.path.startswith("/attachments/"))
    if parts.scheme != "https" or (not gallery and parts.netloc not in {
            "cdn.modrinth.com", "github.com", "codeload.github.com", "raw.githubusercontent.com",
            "drive.usercontent.google.com", "mediafilez.forgecdn.net", "edge.forgecdn.net", "handmadeskins.com"}):
        raise ValueError("Source de téléchargement inconnue.")
    timeout = 900 if spec.get("kind") == "resources" and spec.get("size", 0) > 64 * 1024**2 else 180
    result = subprocess.run([
        "curl", "-q", "--fail", "--silent", "--show-error", *([] if gallery else ["--location"]), "--proto", "=https",
        "--proto-redir", "=https", "--retry", "0" if spec.get("pack") else "2",
        "--max-time", "12" if spec.get("pack") else str(timeout), "--connect-timeout", "12",
        "--max-filesize", str(spec.get("size", 67108864)), "--user-agent",
        "Thomson67/minecraft-couchcraft-batocera/catalogue", "-o", str(target), url], capture_output=True)
    if result.returncode:
        raise ValueError(f"Téléchargement impossible · {spec['file']} (curl {result.returncode})")


def resolve(artifacts, roots):
    ordered, visiting = {}, set()

    def add(key):
        if key in ordered:
            return
        if key in visiting or key not in artifacts:
            raise ValueError(f"Dépendance inconnue ou cyclique · {key}")
        visiting.add(key)
        spec = artifacts[key]
        if spec.get("mod_id") in {"sodium", "iris", "controlify", "couchcraft", "couchcraft_omega"}:
            raise ValueError(f"Conflit avec Couchcraft · {key}")
        if Path(spec["file"]).name != spec["file"] or spec["file"] in ("", ".", ".."):
            raise ValueError("Nom de fichier invalide.")
        for dep in spec["requires"]:
            add(dep)
        ordered[key] = spec
        visiting.remove(key)

    for name in roots:
        add(name)
    return ordered


def extract_world(archive, dest, spec):
    # Le ZIP GitHub peut être recompressé. Vérifier le manifeste de l'arbre décompressé.
    prefix = spec["prefix"]
    entries = {}
    total = 0
    dest.mkdir()
    with ZipFile(archive) as source:
        for member in source.infolist():
            if not member.filename.startswith(prefix) or member.is_dir():
                continue
            name = member.filename[len(prefix):]
            total += member.file_size
            if (any(part in ("", ".", "..") for part in name.split("/")) or "\\" in name
                    or name in entries or stat.S_ISLNK(member.external_attr >> 16)
                    or total > 128 * 1024**2 or len(entries) >= 5000):
                raise ValueError("Chemin ou volume de monde invalide.")
            path = dest / name
            path.parent.mkdir(exist_ok=True, parents=True)
            data = source.read(member)
            entries[name] = hashlib.sha256(data).hexdigest()
            if name != "session.lock":
                path.write_bytes(data)
    if "level.dat" not in entries:
        raise ValueError("Monde sans level.dat.")
    if "tree_sha256" in spec:
        manifest = "".join(f"{entries[n]}  {n}\n" for n in sorted(entries))
        if hashlib.sha256(manifest.encode()).hexdigest() != spec["tree_sha256"]:
            raise ValueError("Le contenu de la carte a changé.")


def datapack_mod(source, target, key, title):
    # Même principe que les éditions Fabric de Dungeons and Taverns et Qraftyfied.
    # Les données seules sont chargées par Fabric API. Aucun code Java ajouté.
    with ZipFile(source) as pack:
        if not any(n.startswith("data/") for n in pack.namelist()) or "fabric.mod.json" in pack.namelist():
            raise ValueError("Datapack inattendu.")
        meta = json.loads(pack.read("pack.mcmeta"))["pack"]
        if meta["min_format"] not in (121, [121, 0]):
            raise ValueError("Datapack incompatible avec la 26.3.")
    shutil.copyfile(source, target)
    with ZipFile(target, "a") as jar:
        jar.writestr(ZipInfo("fabric.mod.json"), json_bytes({
            "schemaVersion": 1, "id": "batocera_" + key, "version": "1.0.0", "name": title,
            "depends": {"fabric-resource-loader-v0": "*", "minecraft": "26.3"}}))


def ensure_link(link, target):
    if not os.path.lexists(link):
        link.symlink_to(target, target_is_directory=True)
    elif not link.is_symlink() or link.readlink() != Path(target):
        raise ValueError(f"Dossier déjà utilisé · {link}")


def switch(folder, link, name):
    """Un seul remplacement atomique publie une version complète du profil."""
    with TemporaryDirectory(dir=folder) as temp:
        pointer = Path(temp) / "link"
        pointer.symlink_to(name, target_is_directory=True)
        pointer.replace(folder / link)


def managed_pointer(folder, link, prefix):
    path = folder / link
    if not os.path.lexists(path):
        return None
    if path.is_symlink() and re.fullmatch(re.escape(prefix)+r"[a-f0-9]{32}", str(path.readlink())):
        dest = folder / path.readlink()
        if dest.is_dir() and not dest.is_symlink() and (dest / "manifest.json").is_file():
            return dest
    raise ValueError(f"Lien de profil invalide · {path}")


class Catalogue:
    def __init__(self, base, lock=LOCK):
        self.base = base
        self.storage = base.GAME_STORAGE
        self.folder = directory(self.storage / "catalogue")
        self.imports = directory(self.folder / "imports")
        self.profiles = directory(self.folder / "profils")
        data = json.loads(lock.read_text())
        if data["loader"] != "fabric" or data["minecraft"] != base.VERSION or base.VERSION != MC:
            raise ValueError("Le catalogue exige Minecraft Java 26.3 avec Fabric.")
        self.files = data["artifacts"]
        self.render_files = data["graphics"]
        self.render_root = directory(self.folder / "graphismes")
        from vestiaire import Vestiaire
        self.wardrobe = Vestiaire(self, data["wardrobe"])

    def profile(self, key):
        if key == "classic" or (key not in CARDS and key not in survie.COMBINATIONS):
            raise ValueError("Profil non installable.")
        game = self.profiles / key
        if game.is_symlink() or (game.exists() and not (game/".catalogue-v1").is_file()):
            raise ValueError(f"Dossier de profil étranger · {game}")
        return game

    def plan(self, key, extras=()):
        self.profile(key)
        if extras:
            raise ValueError("Les graphismes et les skins se choisissent dans Paramètres.")
        # Les sauvegardes et les dépendances partagent le même identifiant stable.
        parts = survie.COMBINATIONS.get(key, (key,))
        roots = [CARDS[name][4] or "fabric-api" for name in parts]
        return resolve(self.files, roots)

    def _candidates(self, spec):
        # Le partage SMB peut ajouter un suffixe au nom. Ne jamais charger directement
        # un JAR trouvé ici. La taille sert de préfiltre, puis on exige l’empreinte du catalogue.
        for folder in (self.imports, self.storage / "mods"):
            if folder.is_symlink() or not folder.is_dir():
                continue
            for path in folder.iterdir():
                if path.suffix.lower() != ".jar":
                    continue
                try:
                    info = path.lstat()
                except FileNotFoundError:
                    continue
                if stat.S_ISREG(info.st_mode) and info.st_size == spec["size"]:
                    yield path

    def import_ready(self, key):
        """Le partage peut réserver la taille finale avant d'avoir fini la copie."""
        spec = self.files[CARDS[key][4]]
        if spec["kind"] == "world-import":
            return mondes.ready(self.imports / spec["file"], waiting=True)
        return bool(spec.get("local") and self._local_jar(spec, waiting=True))

    def _local_jar(self, spec, waiting=False):
        error = None
        for path in self._candidates(spec):
            try:
                # Pendant une copie, les écritures successives modifient le ctime.
                before = path.lstat().st_ctime_ns
                if waiting and time.time_ns() - before < 1_000_000_000:
                    continue
                try:
                    validate_file(path, spec, original=True)
                    return path
                except ValueError as exc:
                    if path.lstat().st_ctime_ns == before:
                        error = exc
            except FileNotFoundError:
                continue
        if error:
            raise ValueError(f"JAR incorrect · {error}") from error
        if waiting:
            return None
        raise ValueError(f"JAR absent, incomplet ou incorrect · {spec['file']}. {LOCAL}")

    def entries(self):
        rows = []
        cards = dict(CARDS)
        for key, parts in survie.COMBINATIONS.items():
            # Ne pas présenter les combinaisons jamais préparées.
            if (self.profiles / key / ".catalogue-v1").is_file():
                desc = " · ".join(survie.MODS[part][2] for part in parts)
                cards[key] = (survie.title(parts), "Ma survie", desc, "", None)
        for key, (title, category, desc, url, main) in cards.items():
            status, reason, hint = "classic", "", DEFAULT_HINT
            if key == "classic":
                hint = "À l’accueil, ouvre Paramètres → Skins pour choisir tes tenues. En jeu, appuie sur Haut de la croix directionnelle pour les voir."
            try:
                if key != "classic":
                    plan = self.plan(key, [])
                    status = "installed" if managed_pointer(self.profile(key), ".actif", ".lot-") else "available"
                    for spec in plan.values():
                        if spec["kind"] == "world-import" and spec.get("local"):
                            level = self.profile(key) / "saves" / spec["world"] / "level.dat"
                            if status != "installed" and not level.is_file():
                                path = self.imports / spec["file"]
                                if not path.is_file() or path.is_symlink():
                                    status = "waiting"
                                reason = f"ZIP de l’auteur dans saves/minecraft/catalogue/imports/\n{spec['file']}"
                        elif spec.get("local") and status != "installed" and next(self._candidates(spec), None) is None:
                            status = "waiting"
                            reason = f"{LOCAL}\n{spec['file']}"
                        if spec["kind"] in ("world", "world-import"):
                            hint = f"Ouvre « {spec['world']} » dans Solo. Les invités rejoignent avec Start."
                    if key in survie.COMBINATIONS:
                        hint = "Dans Solo, reprends un monde de cette sélection ou crée un monde en survie. J2 à J4 rejoignent avec Start."
                    if key == "town":
                        hint = "Crée un monde en survie. Ramasse une bûche pour recevoir la charte de la ville."
                    if key == "rulezero":
                        hint = "Dans Solo, ouvre RULE ZERO. Les shaders sont désactivés automatiquement dans ce mode. Attends tout le monde avant de sonner la cloche."
                    if key == "city":
                        hint = "Dans Solo, ouvre « Ultimate Warrior [1.1.5] ». Les invités rejoignent avec Start. Choisis la campagne coop."
                    if key == "twilightforest":
                        hint = "Dans Solo, crée un monde en survie. Entoure un bassin de 2 × 2 de fleurs et jette un diamant dans l’eau."
                    if key in CAMPAIGNS:
                        hint = "Crée un monde en survie. " + CAMPAIGNS[key]["hint"]
            except (OSError, ValueError, KeyError) as error:
                # Ne pas proposer une installation ou un lancement impossible.
                print(f"Catalogue · {title} ignoré · {error}", file=sys.stderr)
                continue
            card = FICHES[key] if key in FICHES else survie_card(survie.COMBINATIONS[key])
            rows.append(dict(id=key, title=title, category=category, description=desc,
                             hint=hint, reason=reason, status=status, url=url, fiche=card))
        # Les parties existantes restent en tête et les imports manuels ont leur propre filtre.
        rows.sort(key=lambda row: {"classic": 0, "installed": 1}.get(row["status"], 2))
        rows.insert(1, dict(id="survie", title="Survie à la carte", category="Mes mods",
                            description="Choisis ce qui te plaît. Cultive un potager, explore des donjons, découvre des paysages ou relève des défis.",
                            hint="Coche tes activités. Chaque combinaison retrouve ses propres mondes.",
                            status="compose", reason="", url="", fiche=survie_card(())))
        return rows

    def compose(self, choices, progress):
        key = survie.key_for(choices)
        if not managed_pointer(self.profile(key), ".actif", ".lot-"):
            self.install(key, progress)
        return key

    def state(self, key):
        bundle = managed_pointer(self.profile(key), ".actif", ".lot-")
        if not bundle:
            raise ValueError("Installe d’abord ce profil.")
        state = json.loads((bundle / "manifest.json").read_text())
        if not isinstance(state, dict) or state.get("id") != key or state.get("minecraft") != MC:
            raise ValueError("Manifeste incompatible.")
        return bundle, state

    def last_mode(self):
        path = self.folder / "dernier-mode"
        try:
            if not path.is_symlink() and path.is_file() and path.stat().st_size <= 96:
                key = path.read_text(encoding="ascii").strip()
                if key != "classic":
                    self.state(key)  # Identifiant du catalogue, profil installé et manifeste compatible.
                return key
        except (OSError, ValueError, RecursionError):
            pass
        return "classic"

    def direct_launch(self):
        path = self.folder / "lancement-direct"
        try:
            return not path.is_symlink() and path.is_file() and path.read_bytes() == b"1\n"
        except OSError:
            return False

    def set_direct_launch(self, enabled):
        path = self.folder / "lancement-direct"
        if path.is_symlink():
            raise ValueError("Lien de réglages inattendu.")
        self.base.write_atomic(path, b"1\n" if enabled else b"0\n")

    def default_graphics(self, key):
        return graphismes.defaults(key)

    def graphics_choices(self, key):
        return graphismes.choices(key)

    def graphics(self, key="classic"):
        if key not in CARDS and key not in survie.COMBINATIONS:
            raise ValueError("Profil inconnu.")
        path = self.render_root / "global.json"
        # À la mise à jour, reprendre le jeu classique sans écraser les anciens fichiers.
        if not os.path.lexists(path):
            path = self.render_root / "classic.json"
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError("Lien de réglages inattendu.")
        values = json.loads(path.read_text()) if path.is_file() else self.default_graphics("classic")
        return graphismes.for_mode(key, values)

    def _render_assets(self, key, values, progress=None, *, models=False):
        """Un cache commun, jamais chargé directement par le jeu."""
        names = []
        omega = values["engine"] == "omega" or realisme.active(values)
        player = graphismes.player_mods(values, models=models)
        if omega or player or models:
            names.append("fabric-api")
        if omega:
            names.extend(graphismes.RENDER_MODS)
        names.extend(player)
        if realisme.active(values):
            texture = realisme.texture(values)
            pack = "patrix" if texture == "patrix" else graphismes.TEXTURES[texture]
            names.extend([pack, "derivative", *realisme.EXTRAS])
            if realisme.separate_mobs(values):
                names.append("patrix")
            if values["preset"] == "ultra_realistic":
                pro = self.render_files["physicsmod-pro"]
                names.append("physicsmod-pro" if os.path.lexists(self.imports / pro["file"]) else "physicsmod")
        else:
            if values["shader"] != "off":
                names.append(graphismes.SHADER)
            if values["texture"] in graphismes.TEXTURES:
                names.append(graphismes.TEXTURES[values["texture"]])
        if not names:
            return {}
        cache = directory(self.render_root / "cache")
        bundle = self.state(key)[0] if key != "classic" else None
        assets = {}
        for i, name in enumerate(names, 1):
            spec = self.render_files[name] if name in self.render_files else self.files[name]
            filename = spec["file"]
            if Path(filename).name != filename or filename in ("", ".", ".."):
                raise ValueError("Nom de composant graphique incorrect.")
            if progress:
                progress(f"{i}/{len(names)}  ·  {filename}")
            if name == "physicsmod-pro":
                target = self.imports / filename
                validate_file(target, spec)
                assets[name] = (target, spec)
                continue
            target = cache / filename
            if bundle and name == "fabric-api" and (bundle / "mods" / filename).is_file():
                target = bundle / "mods" / filename
            try:
                validate_file(target, spec)
            except ValueError as error:
                if target.parent != cache or target.is_symlink():
                    raise
                # Un utilisateur de lab.3 ne doit pas repasser par les réglages
                # pour recevoir lab.8 après la mise à jour du lanceur.
                migration = (name == "couchcraft_omega" and not target.exists()
                             and (cache / "couchcraft-omega-0.2.0_lab.3.jar").is_file())
                if progress is None and not migration:
                    raise ValueError(f"{filename} à réparer. Ouvre Paramètres → Lancement et graphismes puis valide.") from error
                with TemporaryDirectory(dir=cache) as tmp:
                    staged = Path(tmp) / filename
                    fetch(spec, staged)
                    validate_file(staged, spec)
                    graphismes.check_asset(name, staged, spec)
                    staged.replace(target)
            assets[name] = (target, spec)
        return assets

    def set_graphics(self, key, values, progress):
        if key != "classic":
            raise ValueError("Les graphismes se règlent pour tous les modes dans Paramètres.")
        path = self.render_root / "global.json"
        if path.is_symlink():
            raise ValueError("Lien de réglages inattendu.")
        graphismes.validate(key, values)
        # Ne publier les préférences qu'après vérification du dernier téléchargement.
        self._render_assets(key, values, progress)
        # Le format manuel reste aussi lisible par le catalogue stable 0.3.0.
        saved = values.copy()
        for field in realisme.TEXTURE_FIELDS.values():
            if saved[field] == "patrix":
                saved.pop(field)
        if saved["patrix_mobs"] == realisme.DEFAULT_MOBS:
            saved.pop("patrix_mobs")
        if saved["animations"] == "classic":
            saved.pop("animations")
        if saved["night"] == "natural":
            saved.pop("night")
        if saved["dof"] == graphismes.DEFAULT_DOF:
            saved.pop("dof")
        for field in (*graphismes.PLAYER_EFFECTS, "model_hud"):
            if saved[field] == "off":
                saved.pop(field)
        if not realisme.active(values):
            saved.pop("preset", None)
        self.base.write_atomic(path, json_bytes(saved))
        return "Graphismes enregistrés pour tous les modes."

    def _render_session(self, key, game, session, values, packs):
        """Une seule pile de rendu par session, y compris pour le jeu classique."""
        classic = key == "classic"
        realistic = realisme.active(values)
        omega = values["engine"] == "omega" or realistic
        wardrobe = self.wardrobe.current(key)
        rows = modeles_3d.selected(wardrobe)
        models = any(rows)
        assets = self._render_assets(key, values, models=models)
        # Le ZIP complet reste dans le cache. Seules ses créatures seront prioritaires.
        mobs = assets.pop("patrix")[0] if realisme.separate_mobs(values) else None
        dressed = bool(wardrobe and wardrobe["enabled"])
        if classic and session:
            for source in graphismes.personal_mods(game / "mods", omega=omega, skins=dressed, realistic=realistic,
                                                   player=graphismes.player_mods(values, models=models), models=models):
                target = session / "mods" / source.name
                if target.name in (s["file"] for _, s in assets.values()):
                    raise ValueError(f"Nom de mod réservé · {target.name}")
                shutil.copyfile(source, target)
        for name, (source, spec) in assets.items():
            filename = spec["file"]
            if name == "patrix" or name in graphismes.TEXTURES.values():
                folder = directory((game if classic else session) / "resourcepacks")
                packs = [filename]
            elif name in (graphismes.SHADER, "derivative"):
                folder = directory(game / "shaderpacks")
            else:
                folder = session / "mods"
            target = folder / filename
            if not os.path.lexists(target):
                # Certains packs 128x font près de 250 Mio. Copier sur disque,
                # vérifier, puis rendre visible le fichier complet en une fois.
                with TemporaryDirectory(dir=folder) as tmp:
                    staged = Path(tmp) / filename
                    shutil.copyfile(source, staged)
                    staged.chmod(0o600)
                    validate_file(staged, spec)
                    staged.replace(target)
                continue
            validate_file(target, spec)

        if mobs is not None:
            data = realisme.mob_pack(mobs)
            digest = hashlib.sha256(data).hexdigest()
            name = f"Couchcraft-Patrix-Mobs-{digest[:16]}.zip"
            target = (game if classic else session) / "resourcepacks" / name
            if not os.path.lexists(target):
                self.base.write_atomic(target, data)
            validate_file(target, {"file": name, "size": len(data), "sha256": digest})
            packs.append(name)

        def add_helper(name, digest):
            helper = session / "mods" / name
            if os.path.lexists(helper):
                raise ValueError(f"Nom de mod réservé · {helper.name}")
            bridge = Path(__file__).with_name(name)
            validate_file(bridge, {"file": name, "sha256": digest})
            shutil.copyfile(bridge, helper)

        if any(values[field] not in ("on", "off") for field in graphismes.PLAYER_EFFECTS):
            add_helper(graphismes.EFFECTS_MOD, graphismes.EFFECTS_HASH)
        if graphismes.PLAYER_ANIMATIONS in assets:
            add_helper(graphismes.ANIMATIONS_MOD, graphismes.ANIMATIONS_HASH)
            if models:
                add_helper(graphismes.MOTION_MOD, graphismes.MOTION_HASH)
            # SPA remplace le rendu des vêtements, quel que soit le fournisseur du skin.
            if "skinlayers3d" in assets:
                add_helper(graphismes.RELIEF_MOD, graphismes.RELIEF_HASH)
        pro = "physicsmod-pro" in assets
        if realistic:
            add_helper(realisme.DISTANCE_MOD, realisme.DISTANCE_HASH)
            name = realisme.shader_name(values, pro)
            if name != realisme.NORMAL:
                shader = game / "shaderpacks" / name
                source = assets["derivative"][0]
                foreground = values["dof"] == "foreground"
                data = realisme.shader_zip(source, pro=pro, foreground=foreground)
                install = not os.path.lexists(shader)
                if not install:
                    conflict = f"Shader personnel conservé. Déplace {shader} puis réessaie."
                    if shader.is_symlink() or not shader.is_file() or shader.stat().st_size > len(data):
                        raise ValueError(conflict)
                    installed = checksum(shader)
                    if installed != hashlib.sha256(data).hexdigest():
                        # Seule la variante exacte du lanceur précédent est remplaçable.
                        if not foreground:
                            raise ValueError(conflict)
                        old = realisme.shader_zip(source, pro=pro, foreground=True, legacy=True)
                        if installed != hashlib.sha256(old).hexdigest():
                            raise ValueError(conflict)
                        install = True
                if install:
                    self.base.write_atomic(shader, data)
        elif values["texture"] == "vanilla":
            packs = []
        if key == "twilightforest":
            # Cette session est privée au mode. Le complément ne fournit que la
            # langue fr_fr et reste prioritaire si un pack graphique est actif.
            name = "Couchcraft-Twilight-FR"
            pack = session / "resourcepacks" / name
            lang = pack / "assets/twilightforest/lang"
            lang.mkdir(parents=True)
            (pack / "pack.mcmeta").write_bytes(json_bytes({"pack": {
                "description": "La Forêt du Crépuscule · Complément français",
                "min_format": [97, 1], "max_format": [97, 1]}}))
            (pack / "CREDITS.txt").write_text(
                "Traduction et corrections françaises pour Batocera.\n"
                "Textes de TeamTwilight et des contributeurs de Re26.\n"
                "https://github.com/Lonmo0208/Twilightforest-Re26/tree/Fabric-26.3-4.8.4219\n"
                "CC BY-NC-SA 4.0 · https://creativecommons.org/licenses/by-nc-sa/4.0/\n", encoding="utf-8")
            shutil.copyfile(LOCK.with_name("twilightforest-fr.json"), lang / "fr_fr.json")
            packs.append(name)
        if models:
            modeles_3d.equip(self, self.wardrobe._selection() / ".actif", session, rows)
        if dressed:
            self.wardrobe.equip(key, game, session / "mods")
        if not omega and session:
            shutil.copyfile(self.storage / "mods" / self.base.MOD, session / "mods" / self.base.MOD)
        if session:
            lan = reseau.extension(self)
            if lan:
                shutil.copyfile(lan, session / "mods" / self.base.LAN_MOD)
        graphismes.apply(game, self.render_root / (key + ".origine.json"), values,
                         packs, self.base.write_atomic, classic=classic, pro=pro)

    def prepare_classic(self, values):
        if (values["engine"] == "classic" and not realisme.active(values) and not self.extras("classic")["skins"]
                and not graphismes.player_mods(values) and not reseau.needs_session(self)
                and not any(modeles_3d.selected(self.wardrobe.current("classic")))):
            self._render_session("classic", self.storage, None, values, None)
            self._clear_classic_session()
            return False
        previous = managed_pointer(self.render_root, ".session", ".jeu-")
        with TemporaryDirectory(dir=self.render_root) as tmp:
            session = directory(Path(tmp) / (".jeu-" + uuid4().hex))
            directory(session / "mods")
            self._render_session("classic", self.storage, session, values, None)
            (session / "manifest.json").write_bytes(json_bytes(values))
            session.rename(self.render_root / session.name)
            switch(self.render_root, ".session", session.name)
        if previous:
            shutil.rmtree(previous)
        return True

    def _clear_classic_session(self):
        previous = managed_pointer(self.render_root, ".session", ".jeu-")
        if previous:
            (self.render_root / ".session").unlink()
            shutil.rmtree(previous)

    def restore_classic(self):
        graphismes.apply(self.storage, self.render_root / "classic.origine.json",
                         self.default_graphics("classic"), None, self.base.write_atomic, classic=True)
        self._clear_classic_session()

    def extras(self, key):
        wardrobe = self.wardrobe.current(key)
        return {"skins": bool(wardrobe and wardrobe["enabled"])}

    def install(self, key, progress):
        if managed_pointer(self.profile(key), ".actif", ".lot-"):
            raise ValueError("Profil déjà installé.")
        self._publish(key, progress, False)
        return "Mode installé. Sélectionne-le pour jouer."

    def update(self, key, progress):
        self.state(key)
        self._publish(key, progress, True)
        self._render_assets(key, self.graphics(key), progress)
        return "Profil vérifié et remis à la version du catalogue. Sauvegarde conservée."

    def uninstall(self, key, progress):
        game = self.profile(key)
        current, _ = self.state(key)
        runtime = managed_pointer(game, ".session", ".jeu-")
        progress("Retrait des extensions…")
        was_last = self.last_mode() == key
        (game / ".actif").unlink()
        if was_last:
            lancement.remember_mode(self.folder, "classic")
        if runtime:
            (game / ".session").unlink()
            shutil.rmtree(runtime)
        shutil.rmtree(current)
        return "Extensions retirées. Mondes, réglages et skins conservés."

    def _layout(self, key):
        game = self.profile(key)
        if not game.exists():
            with TemporaryDirectory(dir=self.profiles) as temp:
                initial = directory(Path(temp) / "initial")
                (initial / ".catalogue-v1").touch()
                initial.rename(game)
        for sub in ("config", "saves", "screenshots"):
            directory(game / sub)
        # Dossier réservé à CLauncher. Le jeu ne lit que .session/mods.
        directory(game / "mods")
        ensure_link(game / "resourcepacks", ".session/resourcepacks")
        return game

    def _snapshot(self, key, game, progress):
        progress("Sauvegarde des mondes et des réglages…")
        backups = directory(self.folder / "sauvegardes")
        with TemporaryDirectory(dir=backups) as tmp:
            copy = directory(Path(tmp) / "profil")
            for sub in ("saves", "config"):
                shutil.copytree(game / sub, copy / sub, symlinks=True)
            for sub in ("options.txt", ".actif/manifest.json"):
                source = game / sub
                if source.is_file():
                    shutil.copy2(source, copy / source.name)
            copy.rename(backups / f"{key}-{time.strftime('%Y%m%d-%H%M%S')}-{uuid4().hex[:6]}")

    def _obtain(self, spec, existing, target, progress):
        filename = spec["file"]
        imported = self.imports / filename
        # Un ZIP complet fourni par l'utilisateur peut remplacer la version visuelle
        # lors d'une actualisation. Un original installé reste valable sans l'import.
        if "visual" in spec and os.path.lexists(imported):
            validate_file(imported, spec, original=True)
            shutil.copyfile(imported, target)
            return
        if "sans_musique" in spec:
            # Une copie complète fournie après l’installation est prioritaire.
            # Une copie SMB en cours sous le nom officiel doit être signalée.
            if os.path.lexists(imported):
                validate_file(imported, spec, original=True)
                shutil.copyfile(imported, target)
                validate_file(target, spec, original=True)
                return
            for candidate in self._candidates(spec):
                try:
                    validate_file(candidate, spec, original=True)
                except (ValueError, FileNotFoundError):
                    continue
                shutil.copyfile(candidate, target)
                validate_file(target, spec, original=True)
                return
        if existing and existing.is_file() and not existing.is_symlink():
            try:
                validate_file(existing, spec)
            except ValueError:
                pass
            else:
                shutil.copyfile(existing, target)
                return
        if spec.get("local"):
            shutil.copyfile(self._local_jar(spec), target)
        elif "sans_musique" in spec:
            progress(f"GitHub · {filename}")
            fetch_twilight(spec, target)
        elif "visual" in spec:
            progress(f"Modrinth · Installation des visuels de {filename}…")
            fetch_visual(spec, target)
        else:
            fetch(spec, target)

    def _world_archive(self, spec, work):
        if spec.get("local"):
            return self.imports / spec["file"]
        archive = work / spec["file"]
        for filename in (spec["file"], spec.get("previous_file")):
            if not filename:
                continue
            candidate = self.imports / filename
            if candidate.is_symlink() or not candidate.is_file() or candidate.stat().st_size != spec["size"]:
                continue
            shutil.copyfile(candidate, archive)
            try:
                validate_file(archive, spec)
            except ValueError:
                archive.unlink()
                continue
            return archive
        fetch(spec, archive)
        validate_file(archive, spec)
        return archive

    def _build(self, key, plan, work, bundle, old, progress):
        for sub in ("mods", "resourcepacks", "skins"):
            directory(bundle / sub)
        records, packs, worlds = {}, [], []
        # Contrôler le fichier local avant tout téléchargement de dépendances.
        ordered = sorted(plan.items(), key=lambda item: not (item[1].get("local") or "sans_musique" in item[1]))
        for i, (name, spec) in enumerate(ordered, 1):
            kind, filename = spec["kind"], spec["file"]
            progress(f"{i}/{len(plan)}  ·  {filename}")
            if kind == "world-import":
                world, pack = mondes.use_world(
                    spec, lambda: self._world_archive(spec, work), self.profile(key) / "saves", work, bundle)
                if world:
                    worlds.append(world)
                if pack:
                    records[str(pack.relative_to(bundle))] = checksum(pack)
                    packs.append(pack.name)
                continue
            sub = {"resources": "resourcepacks", "fabric": "mods", "skin": "skins",
                   "license": "skins"}.get(kind)
            target = (bundle / sub if sub else work) / filename
            existing = old / sub / filename if old and sub else None
            self._obtain(spec, existing, target, progress)
            validate_file(target, spec)
            if kind == "world":
                dest = work / spec["world"]
                extract_world(target, dest, spec)
                worlds.append(dest)
                continue
            if kind == "data":
                # L'identité du datapack reste la même dans toutes les combinaisons.
                part = next(p for p in survie.COMBINATIONS.get(key, (key,)) if CARDS[p][4] == name)
                wrapped = bundle / "mods" / (part+".jar")
                datapack_mod(target, wrapped, part, CARDS[part][0])
                target = wrapped
            elif kind == "fabric":
                with ZipFile(target) as jar:
                    info = json.loads(jar.read("fabric.mod.json"), strict=False)
                    if info.get("id") != spec["mod_id"]:
                        raise ValueError(f"Identifiant Fabric inattendu · {filename}")
            elif kind == "resources":
                with ZipFile(target) as pack:
                    if "pack.mcmeta" not in pack.namelist():
                        raise ValueError(f"Pack de ressources incorrect · {filename}")
                packs.append(filename)
            elif kind not in ("skin", "license"):
                raise ValueError("Type de contenu inconnu.")
            records[str(target.relative_to(bundle))] = checksum(target)
        if key in CAMPAIGNS:
            source = work / (key+".zip")
            builder = narrations if key in narrations.STORIES else aventures
            builder.build(key, source)
            target = bundle / "mods" / (key+".jar")
            datapack_mod(source, target, key, CARDS[key][0])
            records[str(target.relative_to(bundle))] = checksum(target)
        return records, packs, worlds

    def _publish(self, key, progress, backup):
        plan = self.plan(key)
        game = self._layout(key)
        old = managed_pointer(game, ".actif", ".lot-")
        with TemporaryDirectory(dir=game, prefix=".stage-") as tmp:
            work = Path(tmp)
            bundle = directory(work / (".lot-" + uuid4().hex))
            files, packs, worlds = self._build(key, plan, work, bundle, old, progress)
            record = {"id": key, "minecraft": MC, "extras": [], "files": files, "packs": packs,
                      "versions": {n: spec.get("version_id", spec.get("version")) for n, spec in plan.items()}}
            (bundle / "manifest.json").write_bytes(json_bytes(record))
            if backup:
                self._snapshot(key, game, progress)
            for world in worlds:
                dest = game / "saves" / world.name
                if not os.path.lexists(dest):
                    world.rename(dest)
                elif dest.is_symlink() or not (dest / "level.dat").is_file():
                    raise ValueError(f"Un dossier existe déjà · {dest}")
            bundle.rename(game / bundle.name)
            switch(game, ".actif", bundle.name)
        if old:
            shutil.rmtree(old)

    def prepare(self, key, nickname, values=None):
        """Une copie de travail isole les téléchargements automatiques de CLauncher."""
        bundle, state = self.state(key)
        game = self._layout(key)
        base = self.base
        base.mod_version(self.storage / "mods" / base.MOD)
        values = self.graphics(key) if values is None else graphismes.for_mode(key, values)
        previous = managed_pointer(game, ".session", ".jeu-")
        plan = self.plan(key)
        for name, spec in plan.items():
            if state["versions"].get(name) != spec.get("version_id", spec.get("version")):
                raise ValueError("Le catalogue a changé. Mets à jour ce profil avant de jouer.")
        if not isinstance(state.get("files"), dict):
            raise ValueError("Manifeste incomplet.")
        # Les anciens lots pouvaient embarquer Faithful et CustomSkinLoader.
        # Les écarter uniquement de la session, y compris si le vestiaire est désactivé.
        ignored = set()
        if "faithful" in state["extras"]:
            ignored.add("resourcepacks/" + self.files["faithful-32x"]["file"])
        if "skins" in state["extras"]:
            ignored.add("mods/" + self.files["customskinloader"]["file"])
            ignored.update(path for path in state["files"] if path.startswith("skins/"))
        state["extras"] = []
        state["packs"] = [pack for pack in state["packs"] if "resourcepacks/" + pack not in ignored]
        for path in ignored:
            state["files"].pop(path, None)
        for path, digest in state["files"].items():
            if Path(path).parent not in (Path("mods"), Path("resourcepacks"), Path("skins")):
                raise ValueError("Chemin de manifeste invalide.")
            file = bundle / path
            if file.is_symlink() or not file.is_file() or checksum(file) != digest:
                raise ValueError("Fichier modifié. Mets à jour ce profil pour le réparer.")
        with TemporaryDirectory(dir=game) as tmp:
            session = directory(Path(tmp) / (".jeu-" + uuid4().hex))
            for sub in ("mods", "resourcepacks"):
                directory(session / sub)
                for asset in (bundle / sub).iterdir():
                    if f"{sub}/{asset.name}" in ignored:
                        continue
                    if f"{sub}/{asset.name}" not in state["files"]:
                        raise ValueError(f"Contenu inconnu · {asset.name}")
                    shutil.copyfile(asset, session / sub / asset.name)
            (session / "manifest.json").write_bytes(json_bytes(state))
            for name in ("couchcraft.json", "couchcraft-profiles.json"):
                src = self.storage / "config" / name
                dest = game / "config" / name
                if src.is_file() and not os.path.lexists(dest):
                    base.write_atomic(dest, src.read_bytes())
            self._render_session(key, game, session, values, state["packs"])
            session.rename(game / session.name)
            switch(game, ".session", session.name)
        if previous:
            shutil.rmtree(previous)
        return game
