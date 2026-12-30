#!/usr/bin/env python3
"""Point d'entrée du catalogue pour le port Minecraft Couchcraft de Batocera."""
import argparse
from contextlib import contextmanager
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
from uuid import uuid4
from zipfile import BadZipFile

from catalogue import Catalogue, directory, ensure_link, json_bytes, managed_pointer, switch, validate_file
import accueil
import captures
import graphismes
import mise_a_jour
import modeles_3d
import realisme
import anciens_mondes
import comptes
import lancement
import preparation_jeu
import online
import reseau
import sortie
import voice
import langues
from vestiaire import INCLUDED_SKINS

SOURCE = Path(__file__).resolve().parent
RELEASE = "v0.4.0"
SCRIPT = "catalogue_port.py"
CORE = "install-minecraft-couchcraft.py"
RECONNECT = SOURCE / "couchcraft-reconnect.jar"
RECONNECT_SHA = "9bb8856b7b9d234828ff3317b96bb246ced6685e75d2f08b0d4d14c9aa5f63df"
FILES = (SCRIPT, CORE, "catalogue.py", "catalogue_ui.py", "catalogue.lock.json", "aventures.py",
         "packs_visuels.py", "guide.py", "guide_contenus.py", "fiches.py", "narrations.py", "mondes.py",
         "twilightforest.py", "plages_github.py",
         "graphismes.py", "aide_graphismes.py", "rendu_options.py", "survie.py", "apparence.py",
         "realisme.py", "apercus.py", "captures.py", "mise_a_jour.py", realisme.DISTANCE_MOD,
         graphismes.ANIMATIONS_MOD, graphismes.MOTION_MOD, graphismes.RELIEF_MOD, graphismes.EFFECTS_MOD,
         "vestiaire.py", "vestiaire_ui.py", "skin_java_ui.py", "anciens_mondes.py", "lancement.py",
         "preparation_jeu.py", "telechargements_jeu.py", "twilightforest-fr.json",
         "sortie.py", "diagnostic_sortie.py", "secours_monde.py",
         "compte_memoire.py", "couchcraft-memory.jar",
         "comptes.py", "comptes_ui.py", "microsoft_auth.py", "qr_connexion.py", "couchcraft-session.jar",
         "entrees-manette-v5.py", RECONNECT.name, "reseau.py", "reseau_ui.py", "couchcraft-lan-fixed.jar",
         "voice.py", "voice_ui.py", "voice_mic.py", "voice_pad.py", "couchcraft-voice.jar",
         "online.py", "online_ui.py", "voxlink.py", "voxlink_config.py", "voxlink_fabric.py",
         "couchcraft-online.jar", "couchcraft-servers.jar") + accueil.FILES + langues.FILES + tuple(INCLUDED_SKINS) + modeles_3d.FILES


def load_base():
    spec = importlib.util.spec_from_file_location("minecraft_couchcraft", SOURCE / CORE)
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    return base


def port_bytes(base, menu):
    script = base.ROOT / "bibliotheque" / SCRIPT if menu else base.ROOT / CORE
    return base.port_content(script, base.PORT_MARKER)


def install(base, remove=False, *, channel="stable", revision="", internal=False):
    if channel == "stable" and not revision:
        # Installations manuelles depuis les sources ou l'ancien point d'entrée.
        revision = RELEASE
    root, port = base.ROOT, base.PORTS / base.PORT
    if os.path.lexists(port) and (not base.port_is_managed(port) or
                                 port.read_bytes() not in (port_bytes(base, True), port_bytes(base, False))):
        raise ValueError(f"Entrée Minecraft personnalisée · {port}")
    core = root / CORE
    if internal and (not core.is_file() or not (root / base.APP / base.PLAY_APP).is_file()
                     or not port.is_file() or port.read_bytes() != port_bytes(base, True)):
        raise ValueError("Port incomplet ou modifié. Relance la commande d’installation.")
    if remove:
        if not core.is_file():
            raise ValueError("Port classique absent.")
        if (base.GAME_STORAGE / "catalogue/graphismes/classic.origine.json").is_file():
            Catalogue(base).restore_classic()
        base.write_atomic(port, port_bytes(base, False), 0o755)
        print("Démarrage classique rétabli. Profils et mondes conservés.")
        return
    if core.is_file() and base.digest(core, "sha256") != base.digest(SOURCE / CORE, "sha256"):
        raise ValueError("Ce catalogue cible le port v0.2.0. Installation existante différente, aucun remplacement.")
    if not core.is_file() or not (root / base.APP / base.PLAY_APP).is_file():
        base.install(root, base.PORTS, root / "runtime/java")
    if base.game_dir(base.data_dir(root)).resolve() != base.GAME_STORAGE.resolve():
        raise ValueError("Le dossier Minecraft classique a été déplacé.")
    base.mod_version(base.GAME_STORAGE / "mods" / base.MOD)
    manager = Catalogue(base)
    old = managed_pointer(root, "bibliotheque", ".catalogue-")
    with tempfile.TemporaryDirectory(dir=root) as temp:
        dest = directory(Path(temp) / (".catalogue-" + uuid4().hex))
        for name in FILES:
            (dest / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / name, dest / name)
        hashes = {name: base.digest(dest / name, "sha256") for name in FILES}
        (dest / "manifest.json").write_bytes(json_bytes(dict(
            files=FILES, hashes=hashes, channel=channel, revision=revision)))
        # Tester la copie réellement installée avant de la rendre visible.
        subprocess.run([sys.executable, "-E", "-s", "-B", "-c",
                        "import catalogue_port, catalogue_ui; catalogue_port.load_base()"],
                       cwd=dest, check=True, timeout=15)
        dest.rename(root / dest.name)
        try:
            switch(root, "bibliotheque", dest.name)
        except OSError:
            shutil.rmtree(root / dest.name, ignore_errors=True)
            raise
    if internal:
        # Le processus qui tient le verrou redémarre avec la nouvelle version.
        return
    base.write_atomic(port, port_bytes(base, True), 0o755)
    if old and old != SOURCE:
        shutil.rmtree(old)
    anciens_mondes.recover(manager)
    count = sum(x["status"] in ("available", "installed") for x in manager.entries())
    print(f"Catalogue installé · {channel} {revision[:10]} · {count} profils disponibles. Ouvre Ports → Minecraft.")


def profile_home(base, manager, key, values=None):
    # CLauncher 1.0.3 sélectionne la première instance qu'il trouve.
    # Chaque HOME ne contient qu'une instance, avec les fichiers lourds mutualisés.
    game = manager.profile(key)
    base_data = base.data_dir(base.ROOT)
    home = directory(directory(base.ROOT / "profils") / key)
    data = directory(home / ".clauncher")
    for folder in ("shared", "cache", "runtime"):
        ensure_link(data / folder, directory(base_data / folder))
    instances = directory(data / "instances")
    if any(p.name != base.INSTANCE and (p / "instance.json").exists() for p in instances.iterdir()):
        raise ValueError("Une autre instance CLauncher existe dans ce profil.")
    instance = directory(instances / base.INSTANCE)
    profile = instance / "instance.json"
    settings = data / "launcher_settings.json"
    default = base_data / "launcher_settings.json"
    config = json.loads((settings if settings.exists() else default).read_text())
    config.update(selected_version=base.VERSION, mod_loader=1)
    nickname = config.get("nickname") or "Joueur1"
    config["nickname"] = nickname
    parameters = json.loads(profile.read_text()) if profile.exists() else {"memory_mb": 4096}
    # Conserver la version résolue par le catalogue ou par CLauncher.
    if not lancement.fabric_version(parameters.get("version_id"), base.VERSION):
        parameters["version_id"] = base.VERSION
    parameters.update(name=base.INSTANCE, mc_version=base.VERSION, mod_loader="fabric",
                      nickname=nickname,
                      java_path=str(base.ROOT / "runtime/java/current/bin/java"))
    ensure_link(instance / ".minecraft", game)
    manager.prepare(key, nickname, values)
    base.write_atomic(profile, json_bytes(parameters))
    base.write_atomic(settings, json_bytes(config))
    return home


def isolate_mods(env, game):
    # La JVM HotSpot lit _JAVA_OPTIONS après les arguments de CLauncher.
    # Supprimer son -Dfabric.addMods=<jeu>/mods évite une deuxième Fabric API.
    # Le dossier de session contient les seuls JAR à charger, y compris Couchcraft.
    path = game / ".session/mods"
    previous = env.get("_JAVA_OPTIONS", "").strip()
    env["_JAVA_OPTIONS"] = f'{previous} -Dfabric.modsFolder="{path}" -Dfabric.addMods='.lstrip()


def prepare_launch(base, manager, key):
    root = base.ROOT
    env = base.launcher_env(root)
    app = root / base.APP / base.PLAY_APP
    if not app.is_file():
        raise ValueError("CLauncher absent. Relance l’installation.")
    runtime = root / "runtime/java"
    base.check_java25(runtime / "current/bin/java")
    base.check_updates(root, runtime)
    values = manager.graphics(key)
    env.pop("COUCHCRAFT_BODY_MASK", None)
    env.pop("COUCHCRAFT_LAYERS_MASK", None)
    if any(values[field] != "off" for field in graphismes.PLAYER_EFFECTS):
        env["COUCHCRAFT_BODY_MASK"] = graphismes.effect_mask(values["firstperson"])
        env["COUCHCRAFT_LAYERS_MASK"] = graphismes.effect_mask(values["skinlayers3d"])
    omega = values["engine"] == "omega" or realisme.active(values)
    if realisme.active(values):
        env["COUCHCRAFT_RENDER_PRESET"] = values["preset"]
    else:
        env.pop("COUCHCRAFT_RENDER_PRESET", None)
    if key == "classic":
        if manager.prepare_classic(values):
            isolate_mods(env, manager.render_root)
    else:
        env["HOME"] = str(profile_home(base, manager, key, values))
        isolate_mods(env, manager.profile(key))
    game = manager.storage if key == "classic" else manager.profile(key)
    data = base.data_dir(root) if key == "classic" else Path(env["HOME"]) / ".clauncher"
    env.pop("COUCHCRAFT_MODELS_ROOT", None)
    env.pop("COUCHCRAFT_MODEL_HUD", None)
    if any(modeles_3d.selected(manager.wardrobe.current(key))):
        root_3d = manager.render_root if key == "classic" else game
        env["COUCHCRAFT_MODELS_ROOT"] = str(root_3d / ".session/personnages")
        env["COUCHCRAFT_MODEL_HUD"] = values["model_hud"]
    langues.apply(manager, game, data)
    if omega:
        # Retirer seulement le paramètre que notre port vient d'ajouter.
        options = env.get("JAVA_TOOL_OPTIONS", "").rstrip()
        if options == base.JVM_OPTIONS or options.endswith(" " + base.JVM_OPTIONS):
            env["JAVA_TOOL_OPTIONS"] = options.removesuffix(base.JVM_OPTIONS).rstrip()
        if not env.get("JAVA_TOOL_OPTIONS"):
            env.pop("JAVA_TOOL_OPTIONS", None)
    reseau.configure(manager, env)
    # Même chemin pour le classique (sans .session), Omega et les campagnes.
    # Le complément reste hors des dossiers mods et des sauvegardes.
    validate_file(RECONNECT, {"file": RECONNECT.name, "sha256": RECONNECT_SHA})
    env["COUCHCRAFT_INPUT_MOD"] = str(RECONNECT)
    voice.prepare(manager, key, env)
    captures.begin(manager, key, values)
    return app, env


def start(manager, key, app, env, lock):
    base = manager.base
    direct = manager.direct_launch()
    root = base.ROOT
    os.set_inheritable(lock.fileno(), True)
    os.chdir(root)
    confirmation = sortie.start(base, env, direct)
    voice.start_pad(base, env)
    base.start_input_helper(root, env, "souris", "manette-clauncher.log")
    base.start_input_helper(root, env, "clavier", "clavier-virtuel.log")
    try:
        if direct and lancement.play_direct(base, env, confirmation):
            lancement.remember_mode(manager.folder, key)
            return
    finally:
        if confirmation is not None:
            os.close(confirmation)
    lancement.watch_launcher(app, env, root, manager.folder, key)
    os.execve(app, [app], env)


@contextmanager
def locked(base):
    """Conserver le même verrou pendant la mise à jour et la reprise de l'interface."""
    inherited = os.environ.pop("COUCHCRAFT_PARENT_LOCK", None)
    if inherited is None:
        with base.session_lock(base.ROOT) as lock:
            yield lock
        return
    fd = int(inherited)
    if fd < 3 or not os.path.samestat(os.fstat(fd), (base.ROOT / "minecraft.lock").stat()):
        raise ValueError("Verrou de session incorrect.")
    with os.fdopen(fd, "a") as lock:
        os.set_inheritable(fd, False)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield lock


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="jouer",
                        choices=("installer", "retirer", "lister", "ajouter", "actualiser", "supprimer",
                                 "graphismes", "jouer", "mettre-a-jour", "actualiser-port-interne"))
    parser.add_argument("profil", nargs="?")
    parser.add_argument("--canal", choices=("stable", mise_a_jour.TEST), default="stable")
    parser.add_argument("--revision", default="")
    parser.add_argument("--defaut", action="store_true", help="Rétablir les graphismes de tous les modes.")
    args = parser.parse_args()
    if args.defaut and args.action != "graphismes":
        parser.error("--defaut s’utilise avec graphismes.")
    if args.defaut and args.profil not in (None, "classic"):
        parser.error("Réglage commun à tous les modes. Utilise graphismes --defaut pour le réinitialiser.")
    base = load_base()
    if platform.machine() != "x86_64" or not shutil.which("batocera-version"):
        parser.exit(1, "Ce port nécessite Batocera x86-64.\n")
    inherited = "COUCHCRAFT_PARENT_LOCK" in os.environ
    with locked(base) as lock:
        if args.action == "actualiser-port-interne":
            if not inherited or not mise_a_jour.SHA.fullmatch(args.profil or ""):
                raise ValueError("Mise à jour interne sans révision vérifiée.")
            install(base, channel=args.canal, revision=args.profil, internal=True)
            return
        if args.action in ("installer", "retirer"):
            install(base, args.action == "retirer", channel=args.canal, revision=args.revision)
            return
        manual = args.action == "mettre-a-jour"
        if not inherited and (manual or args.action == "jouer") and mise_a_jour.check(
                base, SOURCE, force=manual, lock=lock):
            current = (base.ROOT / "bibliotheque").resolve()
            print("Lanceur mis à jour.", flush=True)
            if current != SOURCE and SOURCE.parent == base.ROOT and SOURCE.name.startswith(".catalogue-"):
                shutil.rmtree(SOURCE, ignore_errors=True)
            if not manual:
                os.set_inheritable(lock.fileno(), True)
                env = dict(os.environ, COUCHCRAFT_PARENT_LOCK=str(lock.fileno()))
                os.execve(sys.executable, [sys.executable, str(current / SCRIPT), *sys.argv[1:]], env)
        if manual:
            return
        manager = Catalogue(base)
        if args.action == "jouer":
            captures.collect(manager)
        if args.action == "lister":
            for entry in manager.entries():
                print(f"{entry['id']:16} {entry['status']:10} {entry['title']}  {entry['reason']}")
            return
        if args.action == "graphismes":
            if args.defaut:
                manager.set_graphics("classic", manager.default_graphics("classic"), print)
                print("Graphismes par défaut pour tous les modes au prochain lancement.")
            print(json.dumps(manager.graphics(args.profil or "classic"), ensure_ascii=False, indent=2))
            return
        if args.action != "jouer":
            if not args.profil:
                parser.error("Indique un identifiant de profil après la commande.")
            action = {"ajouter": manager.install, "actualiser": manager.update, "supprimer": manager.uninstall}
            print(action[args.action](args.profil, print))
            return
        # Tant que la préparation n’a pas abouti, garder le menu ouvert
        # pour afficher une erreur ou permettre la réparation du profil.
        # Le port classique conserve sa copie du pilote. Le catalogue sait aussi
        # reconnaître la JVM lancée via le pont de session Microsoft.
        base.INPUT_HELPER = str(SOURCE / base.INPUT_HELPER)
        accounts = comptes.backend(manager)
        ready = {}

        def prepare(selected, rooms=None, values=None, progress=None):
            if accounts.requires_selection():
                raise ValueError(comptes.message(langues.Text(langues.preference(manager)), "device_storage"))
            app, env = prepare_launch(base, manager, selected)
            preparation_jeu.ensure(manager, selected, env, progress,
                                   rooms.client.cancelled if rooms is not None else None)
            if rooms is not None:
                return rooms.prepare(env, values)
            if accounts.active_name():
                t = langues.Text(langues.preference(manager))
                launch = online.Rooms(manager, {"id": selected}, t)
                ready[selected] = launch.prepare(env, {"role": "play"})
            else:
                ready[selected] = app, env

        key = args.profil
        if not key:
            os.environ.update(base.graphical_env())
            try:
                import catalogue_ui
                key = catalogue_ui.run(manager, base.ROOT / base.INPUT_HELPER, prepare)
            except (RuntimeError, ImportError) as error:
                print(f"{error} Démarrage classique.", file=sys.stderr)
                key = "classic"
        if isinstance(key, online.Game):
            key.play()
            return
        if key:
            if key not in ready:
                prepare(key)
            if isinstance(ready[key], online.Game):
                ready[key].play()
            else:
                start(manager, key, *ready[key], lock)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, BadZipFile, subprocess.SubprocessError) as error:
        print(f"Minecraft · {error}", file=sys.stderr)
        sys.exit(1)
