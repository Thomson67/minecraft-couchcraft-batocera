"""Session Minecraft du catalogue Batocera, avec ou sans l'écran de CLauncher 1.0.3."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from uuid import UUID


CLIENT = "net.fabricmc.loader.impl.launch.knot.KnotClient"
SESSION = Path(__file__).with_name("couchcraft-session.jar")
SESSION_SHA = "da1d078bd60479507b9706e3f5c9443b3b4d23de7bdf9041ca68303d520b8f40"
SESSION_MAIN = "fr.couchcraft.session.Launch"
# Seules les options de gestion de la mémoire connues du port sont réutilisées.
TUNING = frozenset("""
    -XX:+UnlockExperimentalVMOptions -XX:+UseG1GC -XX:MaxGCPauseMillis=100
    -XX:+ParallelRefProcEnabled -XX:G1NewSizePercent=20 -XX:G1MaxNewSizePercent=40
    -XX:G1HeapRegionSize=4m -XX:G1ReservePercent=15 -XX:G1HeapWastePercent=5
    -XX:InitiatingHeapOccupancyPercent=20 -XX:G1MixedGCLiveThresholdPercent=90
    -XX:G1RSetUpdatingPauseTimePercent=5 -XX:SurvivorRatio=8 -XX:MaxTenuringThreshold=4
    -XX:+DisableExplicitGC -XX:+PerfDisableSharedMem -XX:+UseCompactObjectHeaders
""".split())


def fabric_version(version, minecraft):
    match = re.fullmatch(r"fabric-loader-(\d+\.\d+\.\d+)-" + re.escape(minecraft), str(version))
    if match and tuple(map(int, match[1].split("."))) >= (0, 19, 5):
        return match[1]
    return None


def read_object(path):
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Configuration incorrecte · {path.name}")
    return value


def java_parameters(instance, shared, version, loader, mc):
    # CLauncher a déjà résolu les dépendances et leur ordre pour cette machine.
    # Ne jamais donner le fichier brut à Java (agents, commandes JVM, autre classe…).
    argfile = instance / "java-args.argfile"
    if argfile.is_symlink() or argfile.stat().st_size > 1024 * 1024:
        raise ValueError("Fichier de lancement Fabric inattendu.")
    args = shlex.split(argfile.read_text(encoding="utf-8"))
    root = shared.resolve(strict=True)
    natives = shared / "versions" / version / "natives"
    # Dans une campagne, shared est un lien. CLauncher peut avoir écrit son chemin réel.
    native_paths = [Path(arg.split("=", 1)[1]) for arg in args[:-2] if arg.startswith("-Djava.library.path=")]
    if not natives.exists():
        raise FileNotFoundError("Dossier des bibliothèques natives manquant.")
    if (len(args) < 3 or args[-2] != "-cp" or not natives.is_dir() or len(native_paths) != 1
            or not natives.resolve(strict=True).is_relative_to(root)
            or native_paths[0] not in (natives, natives.resolve(strict=True))):
        raise ValueError("Arguments de la session Fabric à régénérer.")
    jars = [Path(name) for name in args[-1].split(os.pathsep)]
    client = shared / "versions" / mc / (mc + ".jar")
    if (jars[-1] not in (client, client.resolve())
            or not any(p.name == f"fabric-loader-{loader}.jar" for p in jars)):
        raise ValueError("Version de Minecraft ou de Fabric à vérifier.")
    for jar in jars:
        if (not jar.is_absolute() or jar.suffix != ".jar"
                or not jar.resolve().is_relative_to(root)):
            raise ValueError(f"Bibliothèque à vérifier · {jar.name}")
        if not jar.is_file():
            raise FileNotFoundError("Bibliothèque manquante.")
    tuning = [arg for arg in args[:-2] if arg in TUNING or
              re.fullmatch(r"-XX:ParallelGCThreads=[1-9][0-9]{0,2}", arg)]
    return tuning, args[-1]


def valid_guest_name(name):
    return isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9_]{1,16}", name) is not None


def fabric_runtime(base, data):
    """Valide les fichiers du jeu sans lire ni créer de session de joueur."""
    instances = data / "instances"
    instance = instances / base.INSTANCE
    if any(p != instance and (p / "instance.json").is_file() for p in instances.iterdir()):
        raise ValueError("Choisis l’instance dans CLauncher.")
    config = read_object(data / "launcher_settings.json")
    profile = read_object(instance / "instance.json")
    mc = base.VERSION
    version = profile["version_id"]
    loader = fabric_version(version, mc)
    game = instance / ".minecraft"
    if (profile["mc_version"] != mc or profile["mod_loader"] != "fabric"
            or config["selected_version"] != mc or config["mod_loader"] != 1
            or not game.is_dir()):
        raise ValueError(f"Prépare le profil avec Minecraft {mc} et Fabric.")
    if version == mc and not os.path.lexists(instance / "java-args.argfile"):
        raise FileNotFoundError("Instance Fabric à préparer.")
    if not loader:
        raise ValueError("Profil Fabric incompatible.")
    memory = profile["memory_mb"]
    if type(memory) is not int or not 512 <= memory <= 4096:
        raise ValueError("Confirme ton pseudo et la mémoire dans CLauncher.")
    shared = data / "shared"
    if shared.resolve() != (base.data_dir(base.ROOT) / "shared").resolve():
        raise ValueError("Dossier partagé inattendu.")
    versions = shared / "versions"
    fabric = read_object(versions / version / (version + ".json"))
    vanilla = read_object(versions / mc / (mc + ".json"))
    if fabric.get("inheritsFrom") != mc or vanilla.get("id") != mc:
        raise ValueError("Profil Fabric incompatible.")
    assets = shared / "assets"
    index = fabric.get("assetIndex", vanilla.get("assetIndex"))
    if not isinstance(index, dict) or not re.fullmatch(r"[a-zA-Z0-9_.-]+", str(index.get("id", ""))):
        raise ValueError("Index des ressources à vérifier.")
    if not (assets / "indexes" / (str(index["id"]) + ".json")).is_file():
        raise FileNotFoundError("Index des ressources manquant.")
    tuning, cp = java_parameters(instance, shared, version, loader, mc)
    return config, profile, version, index, tuning, cp


def direct_command(base, data, *, guest_name=None, account=None):
    """L'identité, le monde et la mémoire appartiennent toujours à l'instance sélectionnée."""
    config, profile, version, index, tuning, cp = fabric_runtime(base, data)
    game = data / "instances" / base.INSTANCE / ".minecraft"
    memory = profile["memory_mb"]
    versions, assets = data / "shared/versions", data / "shared/assets"
    if account is not None:
        # L'authentification fournit le nom et l'UUID. Aucune réécriture du profil local.
        if (guest_name is not None or not valid_guest_name(account.name)
                or SESSION.is_symlink() or not SESSION.is_file()
                or hashlib.sha256(SESSION.read_bytes()).hexdigest() != SESSION_SHA):
            raise ValueError("Session Microsoft incorrecte.")
        cp = str(SESSION) + os.pathsep + cp
        identity = [SESSION_MAIN, "--username", account.name, "--uuid", account.uuid,
                    "--userType", "msa", "--clientId", account.client_id, "--xuid", account.xuid]
    else:
        nickname = profile["nickname"]
        if (not isinstance(nickname, str) or not re.fullmatch(r"[a-zA-Z0-9_]+", nickname)
                or config["nickname"] != nickname):
            raise ValueError("Confirme ton pseudo et la mémoire dans CLauncher.")
        if guest_name is not None:
            if not valid_guest_name(guest_name):
                raise ValueError("Pseudo de l’invité incorrect.")
            nickname = guest_name
        digest = hashlib.md5(("OfflinePlayer:" + nickname).encode(), usedforsecurity=False)
        player = str(UUID(bytes=digest.digest(), version=3))
        identity = [CLIENT, "--username", nickname, "--uuid", player, "--accessToken", "null",
                    "--userType", "mojang", "--clientId", "0", "--xuid", "0"]
    java = base.ROOT / "runtime/java/current/bin/java"
    args = [str(java), f"-Xmx{memory}M", "-Xms512M", *tuning,
            f"-Djava.library.path={versions / version / 'natives'}",
            "-Dminecraft.launcher.brand=CLauncher", "-Dminecraft.launcher.version=3.0", "-Dfile.encoding=UTF-8"]
    if (game / "mods").is_dir() and any((game / "mods").iterdir()):
        args.append(f"-Dfabric.addMods={game / 'mods'}")
    return args + ["-cp", cp, *identity,
                   "--version", version, "--gameDir", str(game), "--assetsDir", str(assets),
                   "--assetIndex", str(index["id"]), "--userProperties", "{}", "--versionType", "release",
                   "--fullScreen"]


def remember_mode(folder, key):
    """Aussi appelé par le veilleur isolé (-I), sans les modules du port."""
    path = folder / "dernier-mode"
    try:
        if path.is_symlink() or (path.exists() and not path.is_file()):
            return
        with TemporaryDirectory(dir=folder) as temp:
            staged = Path(temp) / path.name
            staged.write_text(key + "\n", encoding="ascii")
            staged.replace(path)
    except OSError as error:
        # Un réglage non inscriptible ne doit jamais interrompre le jeu.
        print(f"Dernier mode non mémorisé · {error}", file=sys.stderr)


def play_direct(base, env, confirmation=None):
    import sortie
    data = Path(env["HOME"]) / ".clauncher"
    try:
        command = direct_command(base, data)
        # La JVM reste fille du port pour le clavier virtuel et Hotkey + Start.
        with (data / "game.log").open("wb") as output:
            with subprocess.Popen(command, cwd=base.ROOT, env=env, stdout=output,
                                  stderr=subprocess.STDOUT) as result:
                result.wait()
        if (result.returncode in (0, -signal.SIGTERM, 128 + signal.SIGTERM)
                or sortie.recovered(confirmation, result.pid, result.returncode)):
            return True
        print(f"Minecraft · sortie {result.returncode} · voir {data / 'game.log'}", file=sys.stderr)
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(f"Lancement via CLauncher · {error}", file=sys.stderr)
    return False


# Le binaire 1.0.3 fourni par le port écrit ces lignes après le clic sur Play,
# puis après waitpid(Java). Les erreurs restent affichées pour permettre un nouvel essai.
START = b"[INFO ] Game log: "
SUCCESS = "[INFO ] Процесс игры завершился с кодом 0".encode()


def request_close(parent):
    """Équivalent du bouton Fermer, sans toucher à la fenêtre au premier plan."""
    import ctypes as c

    if not os.environ.get("DISPLAY"):
        return False
    windows = subprocess.check_output(
        ["xdotool", "search", "--all", "--pid", str(parent), "--name", "^CLauncher$"],
        timeout=2).split()
    if len(windows) != 1 or os.getppid() != parent:
        return False

    class ClientMessage(c.Structure):
        _fields_ = [("type", c.c_int), ("serial", c.c_ulong), ("send_event", c.c_int),
                    ("display", c.c_void_p), ("window", c.c_ulong), ("message_type", c.c_ulong),
                    ("format", c.c_int), ("data", c.c_long * 5), ("padding", c.c_long * 16)]

    x = c.CDLL("libX11.so.6")
    x.XOpenDisplay.restype = c.c_void_p
    x.XInternAtom.restype = c.c_ulong
    display = c.c_void_p(x.XOpenDisplay(None))
    if not display:
        return False
    try:
        protocol = x.XInternAtom(display, b"WM_PROTOCOLS", 1)
        delete = x.XInternAtom(display, b"WM_DELETE_WINDOW", 1)
        if not protocol or not delete:
            return False
        window = c.c_ulong(int(windows[0]))
        event = ClientMessage(type=33, display=display, window=window, message_type=protocol, format=32)
        event.data[0] = delete
        return bool(x.XSendEvent(display, window, 0, 0, c.byref(event)))
    finally:
        x.XCloseDisplay(display)


def close_launcher(parent):
    if os.getppid() != parent:
        return
    try:
        if request_close(parent):
            for _ in range(30):
                time.sleep(.1)
                if os.getppid() != parent:
                    return
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    # Même repli que Hotkey + Start en l'absence de fenêtre X11/XWayland.
    if os.getppid() == parent:
        try:
            os.kill(parent, signal.SIGTERM)
        except ProcessLookupError:
            pass


def watch(parent, log, folder, key):
    started = False
    pending = b""
    while os.getppid() == parent:
        block = log.read(65536)
        if not block:
            time.sleep(.15)
            continue
        *lines, pending = (pending + block).split(b"\n")
        for line in lines:
            if not started and START in line:
                remember_mode(folder, key)
                started = True
            elif started and line.rstrip().endswith(SUCCESS):
                close_launcher(parent)
                return


def watch_launcher(app, env, root, catalogue, key):
    # Ouvrir le journal AVANT execve, en ignorant toute session précédente.
    # Le descripteur est lu par un enfant, le PID de CLauncher reste celui du port.
    for folder in (app.parent, Path(env["HOME"]) / ".clauncher", root):
        try:
            with (folder / "clauncher.log").open("a+b") as log:
                log.seek(0, os.SEEK_END)
                subprocess.Popen([sys.executable, "-I", __file__, str(os.getpid()), catalogue, key],
                                 stdin=log, env=env)
                return
        except OSError as error:
            print(f"Fermeture automatique · {error}", file=sys.stderr)


if __name__ == "__main__":
    watch(int(sys.argv[1]), sys.stdin.buffer, Path(sys.argv[2]), sys.argv[3])
