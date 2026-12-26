"""Simple Voice Chat facultatif, commun à tous les modes. Les mods du joueur restent intacts."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile, BadZipFile

import catalogue
import langues
import voice_mic

BRIDGE = Path(__file__).with_name("couchcraft-voice.jar")
BRIDGE_SHA = "07fbd1061cf74409dca751a1387b6537475e7c7e80880e6800d6e23df9ed2665"
SPEC = {
    "file": "voicechat-fabric-2.6.28+26.3.jar",
    "url": "https://cdn.modrinth.com/data/9eGKb6K1/versions/6mgv79ZZ/voicechat-fabric-2.6.28%2B26.3.jar",
    "size": 5611486,
    "sha512": "51393686a3bb7a7f8c1aaec6d6a43add22e46e7c5ebe660e35b2e91bf4fc2c861"
              "f60106a9e64791aeacf54cf724cc9727e4b86b9e9f40568bfa5465ab0e72770",
}
DEFAULTS = dict(enabled=False, activation="PTT", microphone="", sensitivity=60,
                volume=100, communication="proximity", shortcut="l3")
MESSAGES = {
    "install": ("Vérification de Simple Voice Chat…", "Checking Simple Voice Chat…",
                "Simple Voice Chat wird geprüft…", "Comprobando Simple Voice Chat…", "Verifica di Simple Voice Chat…"),
    "download": ("Simple Voice Chat indisponible ou fichier non reconnu. Vérifie la connexion et réessaie.",
                 "Simple Voice Chat unavailable or file not recognized. Check your connection and try again.",
                 "Simple Voice Chat nicht verfügbar oder Datei unbekannt. Prüfe die Verbindung und versuche es erneut.",
                 "Simple Voice Chat no disponible o archivo desconocido. Comprueba tu conexión e inténtalo de nuevo.",
                 "Simple Voice Chat non disponibile o file sconosciuto. Verifica la connessione e riprova."),
    "microphone": ("Micro introuvable. Choisis une autre entrée dans Paramètres → Chat vocal.",
                   "Microphone not found. Select another input in Settings → Voice chat.",
                   "Mikrofon nicht gefunden. Wähle einen anderen Eingang unter Einstellungen → Sprachchat.",
                   "No se encuentra el micrófono. Elige otra entrada en Ajustes → Chat de voz.",
                   "Microfono non trovato. Scegli un altro ingresso in Impostazioni → Chat vocale."),
    "conflict": ("Un autre mod vocal est déjà installé dans mods. Retire le doublon ou désactive le chat vocal du lanceur.",
                 "A voice mod is already installed in mods. Remove the duplicate or disable voice chat in the launcher.",
                 "Sprachmod bereits installiert. Entferne das Duplikat oder deaktiviere den Sprachchat im Launcher.",
                 "Ya hay un mod de voz. Quita el duplicado o desactiva el chat de voz en el lanzador.",
                 "Mod vocale già installata. Rimuovi il duplicato o disattiva la chat vocale nel launcher."),
    "port": ("Port vocal local occupé ou indisponible. Ferme l’autre partie ou désactive le chat vocal.",
             "Local voice port busy or unavailable. Close the other game or disable voice chat.",
             "Sprachport belegt oder nicht verfügbar. Schließe das andere Spiel oder deaktiviere den Sprachchat.",
             "Puerto de voz local ocupado o no disponible. Cierra el otro juego o desactiva el chat de voz.",
             "Porta vocale locale occupata o non disponibile. Chiudi l’altra partita o disattiva la chat vocale."),
}


def text(t, key):
    return MESSAGES[key][list(langues.LANGUAGES).index(t.code)]


def validate(values):
    if (not isinstance(values, dict) or set(values) != set(DEFAULTS)
            or type(values["enabled"]) is not bool
            or values["activation"] not in ("PTT", "VOICE")
            or values["communication"] not in ("proximity", "group")
            or values["shortcut"] not in ("off", "l3", "r3", "l2", "r2")
            or not isinstance(values["microphone"], str) or len(values["microphone"]) > 512
            or not values["microphone"].isprintable()
            or any(type(values[k]) is not int or not 0 <= values[k] <= 100 for k in ("volume", "sensitivity"))):
        raise ValueError("Chat vocal · Réglages invalides.")
    return dict(values)


def settings(manager):
    path = manager.folder / "vocal.json"
    try:
        if path.is_file() and not path.is_symlink() and path.stat().st_size <= 8192:
            return validate(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError, RecursionError):
        pass
    return dict(DEFAULTS)


def _paths(manager):
    """Un seul téléchargement, hors des dossiers mods persistants et des sauvegardes."""
    root = catalogue.directory(manager.base.ROOT / "vocal")
    dest = root / SPEC["file"]
    try:
        if BRIDGE.is_symlink() or catalogue.checksum(BRIDGE) != BRIDGE_SHA or dest.is_symlink():
            raise ValueError()
        try:
            catalogue.validate_file(dest, SPEC)
        except ValueError:
            with tempfile.TemporaryDirectory(dir=root) as work:
                tmp = Path(work) / SPEC["file"]
                catalogue.fetch(SPEC, tmp)
                catalogue.validate_file(tmp, SPEC)
                tmp.replace(dest)
    except (OSError, ValueError):
        raise ValueError(text(langues.Text(langues.preference(manager)), "download")) from None
    return dest, BRIDGE


def save(manager, values):
    values = validate(values)
    path = manager.folder / "vocal.json"
    if path.is_symlink():
        raise ValueError("Chat vocal · Fichier incorrect.")
    if values["enabled"]:
        _paths(manager)
    manager.base.write_atomic(path, catalogue.json_bytes(values))


def _properties(base, path, entries):
    # Le mod mémorise aussi les réglages avancés du joueur. Conserver les entrées
    # non pilotées par le lanceur, même après un changement de mode de jeu.
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("Chat vocal · Fichier incorrect.")
    previous = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    lines = [line for line in previous if line.partition("=")[0].strip() not in entries]
    for key, value in entries.items():
        raw = str(value).lower() if type(value) is bool else str(value)
        escaped = raw.replace("\\", "\\\\").replace(" ", "\\ ")
        lines.append(f"{key}={escaped}")
    base.write_atomic(path, ("\n".join(lines) + "\n").encode("utf-8"))


def configure(manager, values, folder):
    _properties(manager.base, folder / "voicechat-client.properties", dict(
        config_version=1, onboarding_finished=True, run_local_server=True, disabled=False,
        microphone_activation_type=values["activation"], microphone=values["microphone"],
        voice_chat_volume=values["volume"] / 100, voice_activity_detection=False,
        voice_activation_threshold=-5 - .75 * values["sensitivity"],
        muted=False, mute_on_join=False, java_microphone_implementation=False,
    ))
    _properties(manager.base, folder / "voicechat-server.properties", dict(
        enable_groups=True, force_voice_chat=False, allow_recording=False, voice_host="",
    ))


def _check_installed(folder, t):
    for path in folder.glob("*.jar"):
        try:
            with ZipFile(path) as jar:
                if "fabric.mod.json" not in jar.namelist():
                    continue
                meta = json.loads(jar.read("fabric.mod.json"), strict=False)
        except (BadZipFile, ValueError, KeyError):
            continue
        if isinstance(meta, dict) and meta.get("id") in ("voicechat", "couchcraft_voice"):
            raise ValueError(text(t, "conflict"))


def add_mods(env, extra=None):
    """HotSpot traite _JAVA_OPTIONS après le -Dfabric.addMods de CLauncher."""
    paths = [env["COUCHCRAFT_VOICE_MODS"]] if env.get("COUCHCRAFT_VOICE_MODS") else []
    if extra:
        paths.append(str(extra))
    previous = env.get("_JAVA_OPTIONS", "").rstrip()
    if extra and env.get("COUCHCRAFT_VOICE_MODS"):
        previous = previous.removesuffix(f'-Dfabric.addMods="{paths[0]}"').rstrip()
    previous = previous.removesuffix("-Dfabric.addMods=").rstrip()
    env["_JAVA_OPTIONS"] = f'{previous} -Dfabric.addMods="{os.pathsep.join(paths)}"'.strip()


def prepare(manager, key, env):
    for name in tuple(env):
        if name.startswith("COUCHCRAFT_VOICE_"):
            del env[name]
    values = settings(manager)
    if not values["enabled"]:
        return
    t = langues.Text(langues.preference(manager))
    if values["microphone"] and values["microphone"] not in voice_mic.devices(manager):
        raise ValueError(text(t, "microphone"))
    if key == "classic":
        _check_installed(manager.storage / "mods", t)
    mods = _paths(manager)
    folder = catalogue.directory(mods[0].parent / "config")
    configure(manager, values, folder)
    env.update(COUCHCRAFT_VOICE_MODS=os.pathsep.join(map(str, mods)),
               COUCHCRAFT_VOICE_CONFIG=str(folder), COUCHCRAFT_VOICE_LANG=t.code,
               COUCHCRAFT_VOICE_SHORTCUT=values["shortcut"],
               COUCHCRAFT_VOICE_ACTIVATION=values["activation"],
               COUCHCRAFT_VOICE_GROUP="1" if values["communication"] == "group" else "0")
    add_mods(env)


def start_pad(base, env):
    """Le parent reste le port ou CLauncher après execve. Pas de capture exclusive de la manette."""
    if not env.get("COUCHCRAFT_VOICE_MODS"):
        return
    folder = Path(tempfile.mkdtemp(prefix="couchcraft-voice-"))
    env["COUCHCRAFT_VOICE_DIR"] = str(folder)
    try:
        with (base.ROOT / "vocal/manette.log").open("wb") as log:
            subprocess.Popen([sys.executable, "-I", str(Path(__file__).with_name("voice_pad.py")),
                              str(base.ROOT / base.INPUT_HELPER), str(os.getpid())],
                             env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
    except OSError:
        folder.rmdir()
        env.pop("COUCHCRAFT_VOICE_DIR", None)
        raise
