"""Orchestration des parties Online. Aucun service lancé depuis Jouer ou à l'installation."""
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time

import catalogue
import graphismes
import langues
import lancement
import reseau
import survie
import voxlink
import voice
import voice_channel

BRIDGE = Path(__file__).with_name("couchcraft-online.jar")
BRIDGE_SHA = "16312cabcbc1deba80ca24d1b48dc32bcbd5c8071ebb91db09ce34503908fe6f"
CODE = re.compile(r"[A-HJ-NP-Z2-9]{6}")
NAME = re.compile(r"[A-Za-z0-9 _-]{1,16}")

# Le chat et les erreurs réseau ne reçoivent jamais le texte libre d'un pair ni la réponse brute du service.
TEXT = {
    "prepare": ("Préparation du profil et de VoxLink…", "Preparing profile and VoxLink…",
                "Profil und VoxLink werden vorbereitet…", "Preparando el perfil y VoxLink…", "Preparazione del profilo e di VoxLink…"),
    "profile": ("Lance ce mode une fois avec JOUER et Play dans CLauncher, puis réessaie.",
                "Start this mode once with PLAY and Play in CLauncher, then try again.",
                "Starte diesen Modus zuerst mit SPIELEN und Play in CLauncher.",
                "Inicia este modo una vez con JUGAR y Play en CLauncher.", "Avvia la modalità una volta con GIOCA e Play in CLauncher."),
    "mismatch": ("Profil différent. Dans Mode de jeu, choisis la même sélection et les mêmes mods que l’hôte.",
                 "Profile mismatch. Select the host’s game mode and mods.",
                 "Profil stimmt nicht überein. Wähle denselben Spielmodus und dieselben Mods wie der Gastgeber.",
                 "Perfil incompatible. Elige el modo y los mods del anfitrión.", "Profilo diverso. Scegli la modalità e le mod dell’host."),
    "lan": ("Pour héberger, active l’ouverture LAN automatique dans Paramètres → Réseau.",
            "To host, enable automatic LAN sharing in Settings → Network.",
            "Aktiviere für eigene Räume die automatische LAN-Freigabe in Einstellungen → Netzwerk.",
            "Para crear una sala, activa la apertura LAN automática en Ajustes → Red.",
            "Per ospitare, attiva la condivisione LAN automatica in Impostazioni → Rete."),
    "download": ("VoxLink indisponible ou fichier non reconnu. Vérifie la connexion et relance l’installation.",
                 "VoxLink unavailable or file not recognized. Check your connection and reinstall.",
                 "VoxLink nicht verfügbar oder Datei unbekannt. Prüfe die Verbindung und installiere erneut.",
                 "VoxLink no disponible o archivo desconocido. Comprueba la conexión y reinstala.",
                 "VoxLink non disponibile o file non riconosciuto. Verifica la connessione e reinstalla."),
    "password": ("Vérifie le mot de passe du salon.", "Check the room password.", "Prüfe das Raumpasswort.",
                 "Comprueba la contraseña de la sala.", "Verifica la password della stanza."),
    "expired": ("Salon fermé ou code inconnu.", "Room closed or unknown code.", "Raum geschlossen oder Code unbekannt.",
                "Sala cerrada o código desconocido.", "Stanza chiusa o codice sconosciuto."),
    "full": ("Salon complet.", "Room full.", "Raum voll.", "Sala llena.", "Stanza piena."),
    "invalid": ("Vérifie les champs du salon.", "Check the room details.", "Prüfe die Raumangaben.",
                "Comprueba los datos de la sala.", "Verifica i dati della stanza."),
    "nickname_save": ("Impossible de mémoriser le pseudo de l’invité sur ce PC.",
                      "Could not save the guest name on this PC.",
                      "Der Gastname konnte auf diesem PC nicht gespeichert werden.",
                      "No se pudo guardar el nombre del invitado en este PC.",
                      "Impossibile salvare il nome dell’ospite su questo PC."),
    "network": ("Connexion VoxLink impossible. Réessaie depuis Online.", "VoxLink connection failed. Try again from Online.",
                "VoxLink-Verbindung fehlgeschlagen. Versuche es unter Online erneut.",
                "Error de conexión a VoxLink. Vuelve a intentarlo en Online.", "Connessione a VoxLink fallita. Riprova da Online."),
    "code": ("VoxLink • Code du salon", "VoxLink • Room code", "VoxLink • Raumcode",
             "VoxLink • Código de sala", "VoxLink • Codice stanza"),
    "closed": ("Salon fermé. Le monde reste en local.", "Room closed. Your world stays local.",
               "Raum geschlossen. Deine Welt bleibt lokal.", "Sala cerrada. El mundo sigue en local.",
               "Stanza chiusa. Il mondo rimane in locale."),
}


def message(t, key):
    return TEXT[key][list(langues.LANGUAGES).index(t.code)]


def error_text(t, error):
    code = str(error.code).upper()
    if "PASSWORD" in code:
        key = "password"
    elif "FULL" in code:
        key = "full"
    elif code in ("ROOM_NOT_FOUND", "ROOM_EXPIRED", "ROOM_CLOSED", "INVALID_CODE"):
        key = "expired"
    elif code in ("CHECKSUM", "DOWNLOAD", "CLI", "SETTINGS", "PRIVACY", "IO"):
        key = "download"
    elif code == "INCOMPATIBLE":
        key = "mismatch"
    elif code == "INVALID_PARAMS":
        key = "invalid"
    else:
        key = "network"
    return message(t, key)


def mode_prefix(key):
    return "BC" + hashlib.sha256(key.encode()).hexdigest()[:4].upper()


def voice_tag(tag):
    # Même longueur que BC. Un invité sans micro peut toujours rejoindre le salon.
    return "BV" + tag[2:]


def has_voice(room):
    return str(room.get("name", "")).startswith("BV")


def expected_mode(t, room):
    """Le texte proposé provient du catalogue local, jamais du nom du salon distant."""
    name = room.get("name", "")
    for key in (*catalogue.CARDS, *survie.COMBINATIONS):
        if name.startswith((mode_prefix(key), voice_tag(mode_prefix(key)))):
            title = catalogue.CARDS[key][0] if key in catalogue.CARDS else survie.title(survie.COMBINATIONS[key])
            return " · " + t("Mode de jeu") + " → " + t(title)
    return ""


def profile_tag(manager, key):
    """Marque de compatibilité annoncée dans le nom. Elle n'authentifie personne."""
    if key == "classic":
        # Même contenu requis pour les mods personnels, liberté de rendu et de tenue.
        mods = sorted(catalogue.checksum(p) for p in graphismes.personal_mods(
            manager.storage / "mods", omega=True, skins=True))
    else:
        _, state = manager.state(key)
        mods = sorted(value for path, value in state["files"].items()
                      if path.startswith("mods/") and "customskinloader" not in path.lower())
    data = json.dumps([catalogue.MC, "fabric", key, mods]).encode()
    return mode_prefix(key) + hashlib.sha256(data).hexdigest()[:8].upper() + " "


def matching_room(room, tag, code=None):
    if not isinstance(room, dict) or not CODE.fullmatch(str(room.get("code", ""))):
        return False
    if code is not None and room["code"] != code:
        return False
    name = room.get("name")
    return (isinstance(name, str) and name.startswith((tag, voice_tag(tag))) and bool(NAME.fullmatch(name[len(tag):]))
            and room.get("gameVersion") in (None, "", catalogue.MC)
            and str(room.get("loader") or "").lower() in ("", "fabric"))


def snapshot(manager, key):
    # Le mode classique peut contenir plusieurs mondes. Le choix du monde intervient après la copie.
    game = manager.storage if key == "classic" else manager.profile(key)
    manager._snapshot("online-" + key, game, lambda _line: None)


class Rooms:
    def __init__(self, manager, item, t):
        self.manager, self.item, self.t = manager, item, t
        self.key = item["id"]
        self.history = manager.folder / "salons.json"
        self.client = voxlink.Client(manager.base.ROOT)

    def guest_name(self):
        return reseau.guest_name(self.manager, self.key)

    def saved(self):
        if not self.history.is_file() or self.history.is_symlink() or self.history.stat().st_size > 65536:
            return []
        try:
            rows = json.loads(self.history.read_text())
        except (OSError, ValueError):
            return []
        if not isinstance(rows, list):
            return []
        return [r for r in rows if isinstance(r, dict) and isinstance(r.get("code"), str)
                and CODE.fullmatch(r["code"]) and isinstance(r.get("name"), str)
                and NAME.fullmatch(r["name"]) and isinstance(r.get("key"), str)
                and isinstance(r.get("favorite"), bool)][:40]

    def _save(self, rows):
        rows.sort(key=lambda r: not r["favorite"])
        self.manager.base.write_atomic(self.history, catalogue.json_bytes(rows[:40]))

    def remember(self, code, name, protected, vocal=False):
        rows = self.saved()
        favorite = any(r["favorite"] for r in rows if r["code"] == code and r["key"] == self.key)
        entry = dict(code=code, key=self.key, name=name, hasPassword=bool(protected), voice=vocal, favorite=favorite)
        self._save([entry] + [r for r in rows if r["code"] != code])

    def query(self, action, code=None):
        rows = self.saved()
        if action in ("history", "favorite"):
            if action == "favorite":
                for row in rows:
                    if row["code"] == code and row["key"] == self.key:
                        row["favorite"] = not row["favorite"]
                        self._save(rows)
                        break
            return [dict(row, mode=self.t(self.item["title"])) for row in rows if row["key"] == self.key]
        if action != "lobby":
            raise ValueError(message(self.t, "invalid"))
        tag = profile_tag(self.manager, self.key)
        fav = {row["code"] for row in rows if row["favorite"] and row["key"] == self.key}
        try:
            rooms = self.client.lobby()
        except voxlink.VoxError as error:
            raise ValueError(error_text(self.t, error)) from None
        result = []
        for room in rooms:
            if not matching_room(room, tag) or room.get("visible") is False:
                continue
            result.append(dict(code=room["code"], voice=has_voice(room), name=room["name"][len(tag):], favorite=room["code"] in fav,
                               currentPlayers=room.get("currentPlayers"), maxPlayers=room.get("maxPlayers"),
                               hasPassword=bool(room.get("hasPassword")), mode=self.t(self.item["title"])))
        return result

    def prepare(self, env, values):
        """Le profil a déjà été préparé par le catalogue. Le menu reste ouvert si un contrôle échoue."""
        base = self.manager.base
        role, password = values.get("role"), values.get("password", "")
        guest_name = None
        if role in ("join", "lan"):
            guest_name = values["nickname"] if "nickname" in values else self.guest_name()
            if not lancement.valid_guest_name(guest_name):
                raise ValueError(message(self.t, "invalid"))
        try:
            command = lancement.direct_command(base, Path(env["HOME"]) / ".clauncher", guest_name=guest_name)
        except (OSError, ValueError, KeyError, RuntimeError, IndexError, TypeError):
            raise ValueError(message(self.t, "profile")) from None
        if role == "lan":
            return Game(self, env, command)
        tag = profile_tag(self.manager, self.key)
        if not isinstance(password, str) or not re.fullmatch(r"[ -~]{0,32}", password):
            raise ValueError(message(self.t, "invalid"))
        try:
            if role == "host":
                name, public, limit = values["name"].strip(), values["public"], values["limit"]
                card = self.item["fiche"]
                maximum = 8 if self.key in ("classic", "rulezero") else card.maximum
                if (not NAME.fullmatch(name) or type(public) is not bool or type(limit) is not int
                        or not 2 <= limit <= maximum):
                    raise ValueError(message(self.t, "invalid"))
                if not reseau.settings(self.manager)["enabled"]:
                    raise ValueError(message(self.t, "lan"))
                try:
                    reseau.extension(self.manager)
                except (OSError, ValueError):
                    raise ValueError(message(self.t, "lan")) from None
                if not BRIDGE.is_file() or catalogue.checksum(BRIDGE) != BRIDGE_SHA:
                    raise ValueError(message(self.t, "download"))
                if env.get("COUCHCRAFT_VOICE_MODS"):
                    # Vérifier la disponibilité avant de quitter le menu. Le mod
                    # confirmera ensuite la prise réelle du port par la JVM.
                    try:
                        voice_channel.open_guest().close()
                    except OSError:
                        raise ValueError(voice.text(self.t, "port")) from None
                    tag = voice_tag(tag)
                self.client.prepare()
                if public:
                    snapshot(self.manager, self.key)
                return Game(self, env, command, host=(tag + name, password, public, limit))
            code = str(values.get("code", "")).upper()
            if role != "join" or not CODE.fullmatch(code):
                raise ValueError(message(self.t, "invalid"))
            info = self.client.info(code)
            if not matching_room(info, tag, code):
                raise ValueError(message(self.t, "mismatch") + expected_mode(self.t, info))
            session = self.client.join(code, password)
            audio = None
            try:
                # Le code pourrait avoir changé de propriétaire entre info et join.
                if not matching_room(session.room, tag, code):
                    raise ValueError(message(self.t, "mismatch"))
                if type(session.port) is not int or not 1024 <= session.port <= 65535:
                    raise ValueError(message(self.t, "network"))
                vocal = has_voice(session.room)
                if vocal and env.get("COUCHCRAFT_VOICE_MODS"):
                    try:
                        audio = voice_channel.open_guest()
                    except OSError:
                        raise ValueError(voice.text(self.t, "port")) from None
                try:
                    reseau.save_guest_name(self.manager, guest_name)
                except (OSError, ValueError):
                    raise ValueError(message(self.t, "nickname_save")) from None
                try:
                    self.remember(code, session.room["name"][len(tag):],
                                  password or session.room.get("hasPassword"), vocal)
                except OSError:
                    pass  # Une préférence non enregistrée ne doit pas bloquer la partie.
                return Game(self, env, command, session=session, audio=audio)
            except BaseException:
                if audio is not None:
                    audio.close()
                session.close()
                raise
        except voxlink.VoxError as error:
            raise ValueError(error_text(self.t, error)) from None


def owns_listener(pid, port, udp=False):
    """N'exposer que le port annoncé par le mod et réellement en écoute dans CETTE JVM."""
    proc = Path("/proc") / str(pid)
    try:
        sockets = set()
        for fd in (proc / "fd").iterdir():
            try:
                target = os.readlink(fd)
            except OSError:
                continue
            if target.startswith("socket:["):
                sockets.add(target)
        for family in (("udp", "udp6") if udp else ("tcp", "tcp6")):
            table = proc / "net" / family
            if not table.is_file():
                continue
            for line in table.read_text().splitlines()[1:]:
                cols = line.split()
                if (len(cols) > 9 and cols[3] == ("07" if udp else "0A") and cols[1].endswith(f":{port:04X}")
                        and f"socket:[{cols[9]}]" in sockets):
                    return True
    except OSError:
        pass
    return False


class Game:
    """Une seule JVM, liée au salon de l'invité ou au premier serveur intégré de l'hôte."""
    def __init__(self, rooms, env, command, host=None, session=None, audio=None):
        self.rooms, self.host, self.session = rooms, host, session
        self.command, self.env = command, env.copy()
        self.audio = audio

    def close(self):
        if self.audio is not None:
            self.audio.close()
            self.audio = None
        if self.session is not None:
            session, self.session = self.session, None
            session.close()

    def _bridge(self, folder):
        self.env["COUCHCRAFT_ONLINE_DIR"] = str(folder)
        # L'option _JAVA_OPTIONS prime sur celle de CLauncher. modsFolder reste inchangé.
        voice.add_mods(self.env, BRIDGE)
        if self.env.get("COUCHCRAFT_VOICE_MODS"):
            self.env["COUCHCRAFT_VOICE_PORT"] = str(voice_channel.PORT)

    def _host(self, java, folder):
        with ExitStack() as stack:
            self._share(java, folder, stack)

    def _share(self, java, folder, stack):
        from concurrent.futures import ThreadPoolExecutor

        t = self.rooms.t
        closed, portfile = folder / "closed", folder / "port"

        def ended():
            return java.poll() is not None or closed.exists()

        def notice(text):
            self.rooms.manager.base.write_atomic(folder / "notice", text.encode("utf-8"))

        while not ended() and not portfile.exists():
            time.sleep(.15)
        if ended():
            return
        try:
            port = int(portfile.read_text())
            if not 1024 <= port <= 65535 or not owns_listener(java.pid, port):
                notice(message(t, "lan"))
                return
            endpoint = port
            vocal = bool(self.env.get("COUCHCRAFT_VOICE_PORT"))
            if vocal:
                signals = Path(self.env["COUCHCRAFT_VOICE_DIR"])
                deadline = time.monotonic() + 6
                while not (signals / "port-ready").is_file() and not ended():
                    if (signals / "port-error").is_file() or time.monotonic() > deadline:
                        notice(voice.text(t, "port"))
                        return
                    time.sleep(.1)
                if ended():
                    return
                if not owns_listener(java.pid, voice_channel.PORT, udp=True):
                    notice(voice.text(t, "port"))
                    return
                endpoint = stack.enter_context(voice_channel.host_address(port))
            # Le joueur peut quitter son monde pendant la négociation du tunnel.
            client = self.rooms.client
            with ThreadPoolExecutor(max_workers=1) as pool:
                future = pool.submit(client.host, endpoint, *self.host)
                self.host = None
                while not future.done():
                    if ended():
                        client.cancel()
                        break
                    time.sleep(.15)
                self.session = future.result()
            if ended() or not owns_listener(java.pid, port):
                return
            notice(message(t, "code") + " • " + self.session.room["code"])
            check = time.monotonic() + 2
            while not ended():
                time.sleep(.15)
                if time.monotonic() >= check:
                    if (not owns_listener(java.pid, port) or not self.session.alive()
                            or (vocal and not owns_listener(java.pid, voice_channel.PORT, udp=True))):
                        notice(message(t, "closed"))
                        break
                    check = time.monotonic() + 2
        except voxlink.VoxError as error:
            if not ended():
                notice(error_text(t, error))
        finally:
            self.close()

    def play(self):
        base = self.rooms.manager.base
        data = Path(self.env["HOME"]) / ".clauncher"
        java = None

        def stop(*_):
            if java is not None and java.poll() is None:
                java.terminate()

        old = {}
        try:
            with ExitStack() as stack:
                if self.host:
                    folder = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="couchcraft-online-")))
                    self._bridge(folder)
                elif self.session is not None:
                    address = stack.enter_context(voxlink.guest_address(self.session, self.audio))
                    self.command.extend(["--quickPlayMultiplayer", address])
                voice.start_pad(base, self.env)
                for mode, log in (("souris", "manette-clauncher.log"), ("clavier", "clavier-virtuel.log")):
                    base.start_input_helper(base.ROOT, self.env, mode, log)
                with (data / "game.log").open("wb") as output:
                    java = subprocess.Popen(self.command, cwd=base.ROOT, env=self.env,
                                            stdout=output, stderr=subprocess.STDOUT)
                    for sig in (signal.SIGTERM, signal.SIGINT):
                        old[sig] = signal.signal(sig, stop)
                    if self.host:
                        try:
                            self._host(java, folder)
                        except (OSError, ValueError):
                            print("VoxLink · " + message(self.rooms.t, "closed"), file=sys.stderr)
                            self.close()
                    result = java.wait()
                    if result not in (0, -signal.SIGTERM, 128 + signal.SIGTERM):
                        print(f"Minecraft · sortie {result} · {data / 'game.log'}", file=sys.stderr)
        finally:
            self.close()
            for sig, handler in old.items():
                signal.signal(sig, handler)
