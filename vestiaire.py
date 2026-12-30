"""Un vestiaire partagé associe les mêmes PNG aux pseudos dans chaque mode."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import zlib
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import BadZipFile, ZipFile

import apparence
import modeles_3d
import catalogue as cat
import reseau
import survie

# L’ordre des collections détermine le parcours avec R1 et les quatre tenues initiales.
PACKS = {
    "Jeux vidéo": {
        "mario": "Mario", "bowser": "Bowser", "link": "Link", "yoshi": "Yoshi", "zelda": "Zelda",
        "toad": "Toad", "wario": "Wario", "waluigi": "Waluigi", "shy-guy": "Shy Guy",
        "donkey-kong": "Donkey Kong", "samus-aran": "Samus Aran", "mega-man": "Mega Man",
        "sonic": "Sonic", "reimu-hakurei": "Reimu Hakurei", "ayano-aishi": "Ayano Aishi",
        "yuri-ddlc": "Yuri (DDLC)",
        "link-bouclier": "Link au bouclier",
        "link-bleu": "Link en bleu",
    },
    "Comics": {
        "spider-man": "Spider-Man", "batman": "Batman", "iron-man": "Iron Man",
        "captain-america": "Captain America", "deadpool": "Deadpool", "groot": "Groot",
        "joker": "Joker", "miles-morales": "Miles Morales", "loki": "Loki", "venom": "Venom",
        "cyclope": "Cyclope", "wolverine": "Wolverine",
        "captain-america-acier": "Captain America 2",
    },
    "Mangas et jeux": {
        "goku": "Goku Super Saiyan", "luffy": "Luffy", "sacha": "Sacha",
        "yoshi-retro": "Yoshi rétro", "chevaucheur": "Chevaucheur", "mage-azur": "Mage azur",
        "hu-tao": "Hu Tao",
        "son-goku": "Son Goku", "naruto": "Naruto Uzumaki", "itachi": "Itachi Uchiha",
        "zoro": "Roronoa Zoro", "zenitsu": "Zenitsu Agatsuma", "ayanokoji": "Ayanokoji",
        "ecoliere-rubis": "Écolière rubis", "tenue-ecarlate": "Tenue écarlate",
        "saber-armure": "Saber en armure",
    },
    "Dessins animés": {
        "homer": "Homer Simpson", "taz": "Taz", "winnie": "Winnie", "minion": "Minion",
        "rick-sanchez": "Rick Sanchez",
        "peter-griffin": "Peter Griffin",
    },
    "Aventure": {
        "stormtrooper": "Stormtrooper", "pirate-squelette": "Pirate squelette",
        "aviateur": "Aviateur", "zombie": "Zombie", "herobrine-chic": "Herobrine chic",
        "armure-cuir": "Armure de cuir", "grenouille-pirate": "Grenouille pirate",
        "ghostface": "Ghostface", "capitaine-pirate": "Capitaine pirate",
        "roi-du-nether": "Roi du Nether",
        "soldat-masque": "Soldat masqué", "forgeron": "Forgeron", "bucheron": "Bûcheron",
        "ombre-doree": "Ombre dorée", "explorateur": "Explorateur",
        "heros-cape": "Héros à la cape", "renard-mage": "Renard mage", "vieux-sage": "Vieux sage",
        "sage-toge": "Sage en toge",
        "masque-nuit": "Masque de nuit", "officier-kaki": "Officier kaki",
    },
    "Animaux et fêtes": {
        "pere-noel": "Père Noël", "lutine": "Lutine de Noël", "manchot": "Manchot de Noël",
        "ronald": "Ronald", "panda-geant": "Panda géant", "doge": "Doge",
        "neko": "Neko", "neko-rose": "Neko rose",
        "bonhomme-neige": "Bonhomme de neige", "gorille": "Gorille", "chat-noir": "Chat noir",
        "manchot-echarpe": "Manchot à écharpe", "canard-noel": "Canard de Noël",
        "grinch": "Grinch", "steve-noel": "Steve de Noël", "echarpe-grise": "Écharpe grise",
        "bonnet-noel": "Bonnet de Noël",
        "singe-lunettes": "Singe à lunettes",
    },
    "Styles": {
        "veste-rouge": "Veste rouge", "pastel": "Rose pastel", "gentleman": "Gentleman",
        "cravate-rouge": "Cravate rouge", "chaine-or": "Chaîne en or",
        "awesome-boy": "Awesome Boy", "galaxy-girl": "Galaxy Girl", "gamerfleet": "GamerFleet",
        "jazzghost": "Jazzghost", "jenny-belle": "Jenny Belle", "verity": "Verity",
        "noeud-papillon": "Nœud papillon", "robe-rose": "Robe rose",
        "cardigan-sable": "Cardigan sable", "cheveux-roses": "Cheveux roses",
        "tablier-noir": "Tablier noir", "veste-creme": "Veste crème",
    },
    "Insolites": {
        "chat-costume": "Chat en costume", "zombie-poulet": "Zombie poulet",
        "renard-chic": "Renard chic", "pyjama-renard": "Pyjama renard",
        "zombie-rose": "Zombie rose", "steve-toge": "Steve en toge", "citrouille": "Citrouille",
        "canard-pilote": "Canard pilote", "steve-poulet": "Steve poulet",
        "poulet-agent": "Poulet agent",
    },
    "Mode urbaine": {
        "costume-noir": "Costume noir", "sweat-bleu": "Sweat bleu",
        "lunettes-noires": "Lunettes noires", "t-shirt-blanc": "T-shirt blanc",
        "sweat-araignee": "Sweat araignée", "style-gothique": "Style gothique",
        "creeper-neon": "Creeper néon", "street-orange": "Tenue orange",
        "tresses-vertes": "Tresses vertes", "portugal-7": "Portugal n° 7",
    },
}
INCLUDED_SKINS = {f"skins-jeux/{slug}.png": (pack, label)
                  for pack, models in PACKS.items() for slug, label in models.items()}

# Variantes des anciens ZIP déjà représentées dans le vestiaire. On compare le
# contenu, jamais le nom. Un PNG personnel ajouté hors ZIP reste disponible.
ZIP_VARIANTS = {
    "zip:2e098c81b720f131a002f324d65bd360d0fffa05eca6150245ddf0f0e455cb6e": "zombie",
    "zip:8b8ad8ff1179f0ceddfef87b42464e7d0300caf17faf4cbf19bff533f3f37983": "pere-noel",
    "zip:a35818acda5f21f6eb0c678587f310c762cb0ab4751c696a8504744db570efa9": "chevaucheur",
    "zip:f9ed8a6f407341c9673a3ce4fa3599128f6f427d0472b09bd78171b8bc90619f": "deadpool",
    "zip:2e6169d77e861419812bc360ce5f7363b843248e37a43b5665efae5a86ffbeb7": "peter-griffin",
    "zip:82b703b88aea3355a16a520ae821438cec7536d83b88a30d5786c64e31010b21": "minion",
    "zip:28f5ce49e43fdf1527da75b9c324897a6ca22684b5c5036ae289f843579603c6": "luffy",
    "zip:81e234426909e6a4dd7ce8b56115e4635be059e2a5006c4948c8ea88aaf8fd04": "homer",
    "zip:8cd71481fbe9415a14f074ad57f650818dbfee68acadeab0e26b965ea459d185": "sonic",
    "zip:8c14edaefb7085c7420954b0c3927d249ebd8bc771b5de6fdcf2909e50893728": "zombie",
}


def is_skin(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 1024 * 1024:
        return False
    with path.open("rb") as stream:
        header = stream.read(24)
    return (len(header) == 24 and header[:16] == b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"
            and struct.unpack(">II", header[16:]) in ((64, 32), (64, 64)))


def _java_key(uuid):
    # Un changement de pseudo ne change pas la tenue. Aucun identifiant de
    # compte en clair ni donnée d'authentification dans le dossier partagé.
    return hashlib.sha256(uuid.encode("ascii")).hexdigest()


class Vestiaire:
    def __init__(self, manager, models):
        self.manager = manager
        self.folder = cat.directory(manager.folder / "vestiaire")
        self.common = self.folder / "commun"
        self.models = {
            "armure": dict(manager.files["armure"], label="Armure", pack="Classiques"),
            "ingenieur": dict(manager.files["ingenieur"], label="Ingénieur", pack="Classiques"),
            **models,
        }

    def _game(self, key):
        return self.manager.storage if key == "classic" else self.manager.profile(key)

    def nickname(self, key):
        base = self.manager.base
        default = base.data_dir(base.ROOT) / "launcher_settings.json"
        path = base.ROOT / "profils" / key / ".clauncher/launcher_settings.json"
        if key == "classic" or not path.is_file():
            path = default
        if path.is_file():
            return json.loads(path.read_text()).get("nickname") or "Joueur1"
        return "Joueur1"

    def _installed(self):
        for key in sorted(set(cat.CARDS).union(survie.COMBINATIONS) - {"classic"}):
            game = self.manager.profiles / key
            if (not game.is_symlink() and (game / ".catalogue-v1").is_file()
                    and (game / ".actif").is_symlink()):
                yield key, game

    def players(self):
        # Un invité créé dans une aventure peut ne pas exister en classique.
        names = apparence.players(self.manager.storage, self.nickname("classic"))
        for key, game in self._installed():
            try:
                nickname = self.nickname(key)
            except (OSError, ValueError, AttributeError):
                continue
            names.extend(apparence.players(game, nickname, self.manager.storage))
        guest = reseau.settings(self.manager)["nickname"]
        if guest:
            names.append(guest)
        return list(dict.fromkeys(names))

    def _identity(self):
        accounts = getattr(self.manager, "_accounts", None)
        return accounts.skin_identity() if accounts else None

    def _selection(self):
        # Ne pas déplacer les anciens lots. Le premier enregistrement crée le lot commun.
        for folder in (self.common, self.folder / "classic"):
            if folder.is_symlink():
                raise ValueError("Dossier de skins inattendu.")
            if cat.managed_pointer(folder, ".actif", ".lot-"):
                return folder
        previous = []
        for key, _ in self._installed():
            folder = self.folder / key
            if not folder.is_symlink() and cat.managed_pointer(folder, ".actif", ".lot-"):
                previous.append(folder)
        return max(previous, key=lambda p: (p / ".actif").lstat().st_mtime_ns, default=self.common)

    def current(self, key):
        self._game(key)
        bundle = cat.managed_pointer(self._selection(), ".actif", ".lot-")
        if not bundle:
            return None
        if (bundle / "java").is_symlink() or (bundle / "skins").is_symlink():
            raise ValueError("Dossier de skins inattendu.")
        values = json.loads((bundle / "manifest.json").read_text())
        if not isinstance(values, dict) or type(values.get("enabled")) is not bool or not isinstance(values.get("choices"), dict):
            raise ValueError("Sélection de skins illisible.")
        java = values.get("java_skins", {})
        if not isinstance(java, dict) or not all(re.fullmatch("[a-f0-9]{64}", name)
                                                 and isinstance(choice, str) and choice
                                                 for name, choice in java.items()):
            raise ValueError("Sélection de skins illisible.")
        return values

    def _source(self, spec, download=True):
        target = cat.directory(self.folder / "cache") / spec["file"]
        if Path(spec["file"]).name != spec["file"] or target.is_symlink():
            raise ValueError("Chemin de skin invalide.")
        try:
            cat.validate_file(target, spec)
        except ValueError:
            if not download:
                raise ValueError("Rouvre Paramètres → Skins et valide pour réparer les fichiers.")
            with TemporaryDirectory(dir=target.parent) as tmp:
                staged = Path(tmp) / target.name
                cat.fetch(spec, staged)
                cat.validate_file(staged, spec)
                staged.replace(target)
        return target

    def _personal(self, name):
        return self.manager.storage / "skins" / (name + ".png")

    def _included(self):
        for filename, (pack, label) in INCLUDED_SKINS.items():
            path = Path(__file__).parent / filename
            if is_skin(path):
                # Même identifiant que le PNG dans un ancien ZIP personnel.
                yield dict(id="zip:" + cat.checksum(path), path=path, label=label, pack=pack)

    def _from_zip(self, archive):
        # Aucun nom de membre du ZIP ne sert de chemin sur Batocera.
        if archive.stat().st_size > 32 * 1024**2:
            return
        cache = cat.directory(self.folder / "imports")
        with ZipFile(archive) as source:
            infos = source.infolist()
            if len(infos) > 1024:
                return
            total = 0
            for entry in infos:
                if (entry.is_dir() or entry.flag_bits & 1 or entry.file_size > 1024**2
                        or not entry.filename.lower().endswith(".png") or "__MACOSX" in entry.filename
                        or ".." in Path(entry.filename).parts or Path(entry.filename).is_absolute()
                        or "\\" in entry.filename):
                    continue
                total += entry.file_size
                if total > 16 * 1024**2:
                    return
                raw = source.read(entry)
                if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
                    continue
                digest = hashlib.sha256(raw).hexdigest()
                target = cache / (digest + ".png")
                if target.is_symlink():
                    continue
                if not target.is_file() or cat.checksum(target) != digest:
                    self.manager.base.write_atomic(target, raw)
                if is_skin(target):
                    label = re.sub(r"-[0-9]+$", "", Path(entry.filename).stem)
                    label = re.sub(r"[-_]+", " ", label).strip().title()
                    yield dict(id="zip:" + digest, path=target, label=label or "Tenue",
                               pack=archive.stem[:22] if archive.stem.lower() != "skins" else "Mon pack")

    def _imports_folder(self):
        root = cat.directory(self.manager.storage / "skins")
        return cat.directory(root / "mes-skins")

    def _imports(self):
        folder = self._imports_folder()
        root = folder.parent
        for path in sorted(folder.iterdir()) + [root / "skins.zip", self.manager.storage / "skins.zip"]:
            if path.is_symlink() or not path.is_file():
                continue
            if path.suffix.lower() == ".png" and is_skin(path):
                yield dict(id="local:" + path.name, path=path, label=path.stem, pack="Mes skins")
            elif path.suffix.lower() == ".zip":
                try:
                    yield from self._from_zip(path)
                except (BadZipFile, ValueError, OSError, RuntimeError, EOFError, zlib.error):
                    # Une copie réseau inachevée n'empêche pas d'utiliser les autres modèles.
                    continue

    def open(self, key, progress):
        values = self.current(key) or {}
        enabled = values.get("enabled", False)
        progress("Chargement des modèles et des aperçus…")
        self._imports_folder()
        names = self.players()
        if not names:
            raise ValueError("Choisis un pseudo dans CLauncher puis rouvre le vestiaire.")
        choices = values.get("choices", {})
        custom = {name: self._personal(name) for name in names if is_skin(self._personal(name))}
        included = {skin["id"]: skin for skin in self._included()}
        skins = list(included.values())
        # Une source momentanément indisponible ne doit pas bloquer les autres lots.
        def model(key):
            spec = self.models[key]
            try:
                path = self._source(spec)
                if is_skin(path):
                    return dict(id=key, path=path, label=spec["label"], pack=spec["pack"])
            except (OSError, ValueError):
                return None

        with ThreadPoolExecutor(max_workers=5) as pool:
            skins.extend(m for m in pool.map(model, self.models) if m)
        bundled = {skin["path"].stem for skin in included.values()}
        imports = {}
        for skin in self._imports():
            ident = skin["id"]
            if ident in included or ZIP_VARIANTS.get(ident) in bundled:
                continue
            imports[ident] = skin
        skins.extend(imports.values())
        if not skins and not enabled and len(custom) < len(names):
            raise ValueError("Aucun modèle disponible. Vérifie Internet ou ajoute un PNG dans skins/mes-skins.")
        # Une tenue importée reste sélectionnable même après le retrait du ZIP.
        previous = self._selection() / ".actif/skins"
        restored = {}
        known = {skin["id"] for skin in skins}
        for name in names:
            choice = choices.get(name)
            if choice and choice not in known and not (choice == "custom" and name in custom):
                path = previous / (name + ".png")
                if is_skin(path):
                    restored[name] = path
        data = dict(enabled=enabled, names=names, choices=choices, skins=skins, custom=custom, restored=restored)
        identity = self._identity()
        if identity:
            name, uuid = identity
            account = _java_key(uuid)
            choice = values.get("java_skins", {}).get(account)
            personal = self._personal(name)
            old = previous.parent / "java" / (account + ".png")
            custom = personal if is_skin(personal) else None
            missing = choice and choice not in known and not (choice == "custom" and custom)
            data["java"] = dict(name=name, choice=choice, custom=custom,
                                restored=old if missing and is_skin(old) else None)
        data["modeles_3d"] = modeles_3d.panel(self.manager, values)
        return data

    def _loader(self, download):
        spec = self.manager.files["customskinloader"]
        source = self._source(spec, download)
        with ZipFile(source) as jar:
            if json.loads(jar.read("fabric.mod.json"), strict=False)["id"] != spec["mod_id"]:
                raise ValueError("Le JAR de skins ne correspond pas à CustomSkinLoader.")
        return source

    def save(self, key, values, progress):
        existing = self.current(key) or {}
        saved = self._selection() / ".actif/skins"
        enabled, choices = values["enabled"], values["choices"]
        names = self.players()
        if type(enabled) is not bool or not isinstance(choices, dict) or not choices.keys() <= set(names):
            raise ValueError("Pseudos modifiés. Rouvre le vestiaire.")
        if enabled and (not names or set(names) != choices.keys()):
            raise ValueError("Choisis un skin pour chaque pseudo.")
        java_skins = dict(existing.get("java_skins", {}))
        account = None
        if "java" in values:
            identity, row = self._identity(), values["java"]
            if (not identity or not isinstance(row, dict) or row.get("name") != identity[0]
                    or "choice" not in row or row["choice"] == ""
                    or not (row["choice"] is None or isinstance(row["choice"], str))):
                raise ValueError("Pseudos modifiés. Rouvre le vestiaire.")
            account = _java_key(identity[1])
            if row["choice"] is None:
                java_skins.pop(account, None)
            else:
                java_skins[account] = row["choice"]
        folder = cat.directory(self.common)
        previous = cat.managed_pointer(folder, ".actif", ".lot-")
        with TemporaryDirectory(dir=folder) as tmp:
            bundle = cat.directory(Path(tmp) / (".lot-" + uuid4().hex))
            target = cat.directory(bundle / "skins")
            # Ne jamais confondre J1 connecté avec un pseudo local homonyme.
            # Garder les tenues des autres comptes même en éditant hors ligne.
            manifest = dict(enabled=enabled, choices=choices)
            if java_skins:
                manifest["java_skins"] = java_skins
                directory = cat.directory(bundle / "java")
                for owner, choice in java_skins.items():
                    if enabled and owner == account:
                        continue
                    old = saved.parent / "java" / (owner + ".png")
                    if choice == existing.get("java_skins", {}).get(owner) and is_skin(old):
                        shutil.copyfile(old, directory / old.name)
            if enabled:
                progress("Vérification de CustomSkinLoader et des tenues…")
                self._loader(True)
                local = {skin["id"]: skin["path"] for skin in self._imports()}
                local.update((skin["id"], skin["path"]) for skin in self._included())

                def copy_skin(name, choice, prior, old, destination):
                    if (choice == prior and is_skin(old)
                            and choice not in local and choice not in self.models
                            and not (choice == "custom" and is_skin(self._personal(name)))):
                        source = old
                    elif choice == "custom":
                        source = self._personal(name)
                    elif choice in local:
                        source = local[choice]
                    elif choice in self.models:
                        spec = self.models[choice]
                        source = self._source(spec)
                        if "githubusercontent.com" in spec["url"]:
                            licence = "ingenieur-licence" if choice == "ingenieur" else "armure-licence"
                            path = self._source(self.manager.files[licence])
                            shutil.copyfile(path, bundle / path.name)
                    else:
                        raise ValueError("Modèle absent. Rouvre le vestiaire.")
                    if not is_skin(source):
                        raise ValueError(f"Vérifie le PNG de {name}.")
                    shutil.copyfile(source, destination)

                for name, choice in choices.items():
                    filename = name + ".png"
                    copy_skin(name, choice, existing.get("choices", {}).get(name), saved / filename, target / filename)
                if account in java_skins:
                    old = saved.parent / "java" / (account + ".png")
                    prior = existing.get("java_skins", {}).get(account)
                    copy_skin(identity[0], java_skins[account], prior, old, directory / old.name)
            elif existing:
                for name in names:
                    old = saved / (name + ".png")
                    if existing["choices"].get(name) == choices.get(name) and is_skin(old):
                        shutil.copyfile(old, target / old.name)
            rows = values.get("modeles_3d", modeles_3d.selected(existing))
            modeles_3d.save(self.manager, manifest, bundle, rows, progress)
            (bundle / "manifest.json").write_bytes(cat.json_bytes(manifest))
            bundle.rename(folder / bundle.name)
            cat.switch(folder, ".actif", bundle.name)
        if previous:
            shutil.rmtree(previous)
        if any(rows):
            return "Personnages 3D enregistrés pour tous les modes."
        return ("Skins activés pour tous les modes."
                if enabled else "Skins désactivés pour tous les modes. Tes PNG sont conservés.")

    def equip(self, key, game, mods):
        source = self._loader(False)
        target = mods / source.name
        if os.path.lexists(target):
            raise ValueError(f"Mod de skins en double · {source.name}")
        shutil.copyfile(source, target)
        skins = self._selection() / ".actif/skins"
        previous = [self.folder / slug / ".actif/skins" for slug in (*cat.CARDS, *survie.COMBINATIONS)]
        # Récupération si Batocera a été arrêté en pleine partie Microsoft.
        link = game / "CustomSkinLoader/LocalSkin/skins"
        if link.is_symlink():
            path = link.readlink()
            if path.parent == self._runtime(key) / ".session" and path.name.startswith(".skins-java-"):
                previous.append(path)
        apparence.connect(game, self.manager.storage, skins, self.manager.base.write_atomic, previous=previous)

    def _runtime(self, key):
        return self.manager.render_root if key == "classic" else self.manager.profile(key)

    @contextmanager
    def java_session(self, key, name, uuid):
        """Adapter la vue de CSL au nom vérifié, sans réécrire les choix locaux."""
        state = self.current(key)
        if not state or not state["enabled"]:
            yield
            return
        account = _java_key(uuid)
        override = account in state.get("java_skins", {})
        if not override and not any(p.lower() == name.lower() for p in state["choices"]):
            yield
            return
        game = self._game(key)
        saved = self._selection() / ".actif/skins"
        root = self._runtime(key)
        if not cat.managed_pointer(root, ".session", ".jeu-") or not re.fullmatch("[a-zA-Z0-9_]{1,16}", name):
            raise ValueError("Pseudos modifiés. Rouvre le vestiaire.")
        with TemporaryDirectory(dir=root / ".session", prefix=".skins-java-") as temp:
            target = Path(temp)
            for path in saved.glob("*.png"):
                if path.stem.lower() != name.lower() and is_skin(path):
                    shutil.copyfile(path, target / path.name)
            if override:
                skin = saved.parent / "java" / (account + ".png")
                if not is_skin(skin):
                    raise ValueError("Rouvre Paramètres → Skins et valide pour réparer les fichiers.")
                shutil.copyfile(skin, target / (name + ".png"))
            atomic = self.manager.base.write_atomic
            apparence.connect(game, self.manager.storage, target, atomic, previous=(saved,))
            try:
                yield
            finally:
                link = game / "CustomSkinLoader/LocalSkin/skins"
                if link.is_symlink() and link.readlink() == target:
                    apparence.connect(game, self.manager.storage, saved, atomic, previous=(target,))
