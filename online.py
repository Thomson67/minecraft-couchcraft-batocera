"""Orchestration des parties Online. Aucun service lancé depuis Jouer ou à l'installation."""
from contextlib import ExitStack
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile

import catalogue
import comptes
import microsoft_auth
import graphismes
import langues
import lancement
import sortie
import reseau
import voxlink
import voxlink_config
import voice
import voxlink_fabric

BRIDGE = Path(__file__).with_name("couchcraft-online.jar")
BRIDGE_SHA = "9b22aaee0028c47270fb903bf033d5867873f560c8bf11b29dfb4e3b76664bbc"
SERVERS = Path(__file__).with_name("couchcraft-servers.jar")
SERVERS_SHA = "e8849b85cc8f33ccc973ab721ee2621e50485eaae4774d6171fc4889f7363ba7"
CODE = re.compile(r"[A-HJ-NP-Z2-9]{6}")
NAME = re.compile(r"[A-Za-z0-9 _-]{1,11}")
OLD_NAME = re.compile(r"[A-Za-z0-9 _-]{1,16}")

# Le chat et les erreurs réseau ne reçoivent jamais le texte libre d'un pair ni la réponse brute du service.
TEXT = {
    "servers": ("Vérification du profil Java et ouverture du multijoueur…",
                "Checking your Java profile and opening multiplayer…",
                "Java-Profil wird geprüft und Mehrspieler geöffnet…",
                "Verificando el perfil de Java y abriendo el multijugador…",
                "Verifica del profilo Java e apertura del multigiocatore…"),
    "bridge": ("Vérifie les mods du profil et réinstalle le lanceur si couchcraft-servers.jar est absent ou modifié.",
               "Check the profile’s mods and reinstall the launcher if couchcraft-servers.jar is missing or modified.",
               "Prüfe die Profil-Mods. Installiere den Launcher bei fehlender oder geänderter couchcraft-servers.jar neu.",
               "Revisa los mods del perfil y reinstala el lanzador si falta couchcraft-servers.jar o se ha modificado.",
               "Controlla le mod del profilo e reinstalla il launcher se couchcraft-servers.jar manca o è stato modificato."),
    "prepare": ("Préparation du profil et de VoxLink Fabric…", "Preparing profile and VoxLink Fabric…",
                "Profil und VoxLink Fabric werden vorbereitet…", "Preparando el perfil y VoxLink Fabric…", "Preparazione del profilo e di VoxLink Fabric…"),
    "metadata": ("Vérification de Minecraft et Fabric…", "Checking Minecraft and Fabric…",
                 "Minecraft und Fabric werden geprüft…", "Verificando Minecraft y Fabric…", "Verifica di Minecraft e Fabric…"),
    "libraries": ("Préparation de Minecraft et Fabric…", "Preparing Minecraft and Fabric…",
                  "Minecraft und Fabric werden vorbereitet…", "Preparando Minecraft y Fabric…", "Preparazione di Minecraft e Fabric…"),
    "assets": ("Ressources du jeu…", "Game resources…", "Spielressourcen…", "Recursos del juego…", "Risorse del gioco…"),
    "space": ("Espace insuffisant. Libère de la place puis réessaie.", "Not enough space. Free some space and try again.",
              "Speicherplatz fehlt. Schaffe Platz und versuche es erneut.", "Falta espacio. Libera espacio y vuelve a intentarlo.",
              "Spazio insufficiente. Libera spazio e riprova."),
    "files": ("Préparation de Minecraft et Fabric impossible. Vérifie la connexion et les fichiers du jeu, puis réessaie.",
              "Could not prepare Minecraft and Fabric. Check your connection and game files, then retry.",
              "Minecraft und Fabric konnten nicht vorbereitet werden. Prüfe Verbindung und Spieldateien und versuche es erneut.",
              "No se pudo preparar Minecraft y Fabric. Revisa la conexión y los archivos del juego e inténtalo de nuevo.",
              "Impossibile preparare Minecraft e Fabric. Controlla la connessione e i file del gioco e riprova."),
    "cancelled": ("Préparation annulée.", "Setup cancelled.", "Vorbereitung abgebrochen.", "Preparación cancelada.", "Preparazione annullata."),
    "snapshot": ("Copie de secours impossible. Vérifie l’espace libre avant de publier le salon.",
                 "Backup failed. Check free space before publishing the room.",
                 "Sicherung fehlgeschlagen. Prüfe den freien Speicherplatz vor der Veröffentlichung.",
                 "La copia falló. Comprueba el espacio libre antes de publicar la sala.",
                 "Backup non riuscito. Controlla lo spazio prima di pubblicare la stanza."),
    "failed": ("Préparation interrompue. Vérifie les fichiers et les mods de ce mode, puis réessaie.",
               "Setup interrupted. Check the files and mods for this mode, then try again.",
               "Vorbereitung unterbrochen. Prüfe Dateien und Mods für diesen Modus und versuche es erneut.",
               "Preparación interrumpida. Revisa los archivos y mods del modo e inténtalo de nuevo.",
               "Preparazione interrotta. Verifica file e mod di questa modalità e riprova."),
    "profile": ("Profil Fabric incomplet. Vérifie le mode et réessaie avec JOUER.",
                "Incomplete Fabric profile. Check the mode and retry with PLAY.",
                "Fabric-Profil unvollständig. Prüfe den Modus und versuche es mit SPIELEN erneut.",
                "Perfil Fabric incompleto. Revisa el modo y vuelve a probar con JUGAR.",
                "Profilo Fabric incompleto. Controlla la modalità e riprova con GIOCA."),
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
    "conflict": ("Retire la copie de VoxLink ou du module Online ajoutée manuellement dans mods.",
                 "Remove the manually installed VoxLink or Online bridge JAR from mods.",
                 "Entferne die manuell installierte VoxLink- oder Online-JAR aus mods.",
                 "Retira de mods el JAR de VoxLink o del módulo Online instalado manualmente.",
                 "Rimuovi da mods il JAR di VoxLink o del modulo Online installato manualmente."),
    "config": ("Configuration VoxLink illisible. Vérifie config/voxlink.json dans ce profil.",
               "Check this profile’s config/voxlink.json. VoxLink settings cannot be read.",
               "Prüfe config/voxlink.json im Profil. Die VoxLink-Einstellungen sind nicht lesbar.",
               "Revisa config/voxlink.json del perfil. La configuración de VoxLink no se puede leer.",
               "Controlla config/voxlink.json nel profilo. Le impostazioni di VoxLink non sono leggibili."),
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
    "local_blocked": ("Les profils locaux ne sont pas autorisés par la configuration de ce salon.",
                      "This room’s settings do not allow local profiles.",
                      "Die Einstellungen dieses Raums erlauben keine lokalen Profile.",
                      "La configuración de esta sala no admite perfiles locales.",
                      "Le impostazioni di questa stanza non consentono profili locali."),
    "local_active": ("Profils locaux actifs dans ce salon et en LAN. Pseudos non vérifiés.",
                     "Local profiles active in this room and on LAN. Names are unverified.",
                     "Lokale Profile im Raum und im LAN aktiv. Namen werden nicht geprüft.",
                     "Perfiles locales activos en esta sala y en LAN. Nombres sin verificar.",
                     "Profili locali attivi nella stanza e in LAN. Nomi non verificati."),
}


def message(t, key):
    return TEXT[key][list(langues.LANGUAGES).index(t.code)]


def launch_error(t, error):
    """N’afficher que des erreurs connues, jamais de réponse externe ou de données de session."""
    reason = str(error)
    for table in (TEXT, comptes.ERRORS):
        for labels in table.values():
            if reason in labels:
                return labels[list(langues.LANGUAGES).index(t.code)]
    return message(t, "failed")


def voice_tag(tag):
    return "V" + tag[1:]


def has_voice(room):
    return room["name"].startswith("V")


def profile_tag(manager, key):
    """Marque de compatibilité annoncée dans le nom. Elle n'authentifie personne."""
    if key == "classic":
        # Même contenu requis pour les mods personnels, liberté de rendu et de tenue.
        mods = sorted(catalogue.checksum(p) for p in graphismes.personal_mods(
            manager.storage / "mods", omega=True, skins=True))
    else:
        _, state = manager.state(key)
        files = state["files"].copy()
        if key == "twilightforest":
            # La variante locale et celle sans musiques ont le même code de jeu.
            # Conserver le tag des installations d’origine sans modifier le
            # manifeste, qui valide toujours le JAR effectivement installé.
            spec = manager.files[key]
            name = "mods/" + spec["file"]
            if "sans_musique" in spec and files.get(name) == spec["sans_musique"]["sha256"]:
                files[name] = spec["sha256"]
        mods = sorted(value for path, value in files.items()
                      if path.startswith("mods/") and "customskinloader" not in path.lower())
    data = json.dumps([catalogue.MC, "fabric", key, mods]).encode()
    # Le formulaire natif limite le nom à 20 caractères, dont 11 pour le joueur.
    return "F" + base64.b32encode(hashlib.sha256(data).digest())[:7].decode("ascii") + " "


def matching_room(room, tag, code=None):
    if (not isinstance(room, dict) or not isinstance(room.get("code"), str)
            or not CODE.fullmatch(room["code"])):
        return False
    if code is not None and room["code"] != code:
        return False
    name = room.get("name")
    return (isinstance(name, str) and name.startswith((tag, voice_tag(tag))) and bool(NAME.fullmatch(name[len(tag):]))
            and room.get("gameVersion") == catalogue.MC
            and str(room.get("loader") or "").lower() == "fabric")


def snapshot(manager, key):
    # Le mode classique peut contenir plusieurs mondes. Le choix du monde intervient après la copie.
    game = manager.storage if key == "classic" else manager.profile(key)
    manager._snapshot("online-" + key, game, lambda _line: None)


class Rooms:
    def __init__(self, manager, item, t):
        self.manager, self.item, self.t = manager, item, t
        self.key = item["id"]
        self.history = manager.folder / "salons.json"
        self.client = voxlink.Client()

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
                and OLD_NAME.fullmatch(r["name"]) and isinstance(r.get("key"), str)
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
        except voxlink.DirectoryError:
            raise ValueError(message(self.t, "network")) from None
        result = []
        for room in rooms:
            if not matching_room(room, tag) or room.get("visible") is False or room.get("hasPassword"):
                continue
            result.append(dict(code=room["code"], voice=has_voice(room), name=room["name"][len(tag):], favorite=room["code"] in fav,
                               currentPlayers=room.get("currentPlayers"), maxPlayers=room.get("maxPlayers"),
                               hasPassword=bool(room.get("hasPassword")), mode=self.t(self.item["title"])))
        return result

    def prepare(self, env, values):
        """Le profil a déjà été préparé par le catalogue. Le menu reste ouvert si un contrôle échoue."""
        base = self.manager.base
        role, password = values.get("role"), values.get("password", "")
        local = values.get("local_profiles", False)
        if (type(local) is not bool or values.get("local_confirmed", False) is not local
                or (local and role != "host")):
            raise ValueError(message(self.t, "invalid"))
        try:
            account = comptes.backend(self.manager).session(self.client.cancelled)
        except microsoft_auth.AuthError as error:
            raise ValueError(comptes.message(self.t, error.code)) from None
        if role in ("play", "servers") and account is None:
            raise ValueError(comptes.message(self.t, "reauth"))
        guest_name = None
        if not account and role in ("join", "lan"):
            guest_name = values["nickname"] if "nickname" in values else self.guest_name()
            if not lancement.valid_guest_name(guest_name):
                raise ValueError(message(self.t, "invalid"))
        try:
            command = lancement.direct_command(base, Path(env["HOME"]) / ".clauncher",
                                               guest_name=guest_name, account=account)
        except (OSError, ValueError, KeyError, RuntimeError, IndexError, TypeError):
            if account:
                raise ValueError(comptes.message(self.t, "setup")) from None
            raise ValueError(message(self.t, "profile")) from None
        if role in ("lan", "play"):
            return Game(self, env, command, account)
        if role == "servers":
            # La session vérifiée reste distincte des salons. Aucun relais,
            # pseudo invité ou paramètre de partage pour le navigateur Java.
            try:
                voxlink_fabric.check_session(self.manager, self.key, env)
                if SERVERS.is_symlink() or not SERVERS.is_file() or catalogue.checksum(SERVERS) != SERVERS_SHA:
                    raise ValueError
            except voxlink_fabric.Conflict:
                raise ValueError(message(self.t, "conflict")) from None
            except (OSError, ValueError):
                raise ValueError(message(self.t, "bridge")) from None
            game = Game(self, env, command, account)
            voice.add_mods(game.env, SERVERS)
            return game
        if not isinstance(password, str) or not re.fullmatch(r"[ -~]{0,32}", password):
            raise ValueError(message(self.t, "invalid"))
        password = password.strip()
        tag = profile_tag(self.manager, self.key)
        target, public, limit = str(values.get("code", "")).upper(), False, 0
        if role == "host":
            name, public, limit = values.get("name"), values.get("public"), values.get("limit")
            maximum = 8 if self.key in ("classic", "rulezero") else self.item["fiche"].maximum
            if (not isinstance(name, str) or not NAME.fullmatch(name.strip()) or type(public) is not bool
                    or type(limit) is not int or not 2 <= limit <= maximum or (public and password)):
                raise ValueError(message(self.t, "invalid"))
            if not reseau.settings(self.manager)["enabled"]:
                raise ValueError(message(self.t, "lan"))
            try:
                reseau.extension(self.manager)
            except (OSError, ValueError):
                raise ValueError(message(self.t, "lan")) from None
            target = (voice_tag(tag) if env.get("COUCHCRAFT_VOICE_MODS") else tag) + name.strip()
        elif role != "join" or not CODE.fullmatch(target):
            raise ValueError(message(self.t, "invalid"))

        # Les JAR restent hors du répertoire mods des mondes et ne sont ajoutés
        # qu'à la JVM de cette partie. Aucun salon n'est encore créé ni rejoint.
        try:
            if BRIDGE.is_symlink() or not BRIDGE.is_file() or catalogue.checksum(BRIDGE) != BRIDGE_SHA:
                raise ValueError
            mods = voxlink_fabric.mods(self.manager, self.key, env, local_profiles=local)
        except voxlink_config.LocalProfilesDisabled:
            raise ValueError(message(self.t, "local_blocked")) from None
        except voxlink_fabric.ConfigError:
            raise ValueError(message(self.t, "config")) from None
        except voxlink_fabric.Conflict:
            raise ValueError(message(self.t, "conflict")) from None
        except (OSError, ValueError):
            raise ValueError(message(self.t, "download")) from None
        if self.client.cancelled.is_set():
            raise ValueError(message(self.t, "network"))
        if public:
            try:
                snapshot(self.manager, self.key)
            except (OSError, ValueError):
                raise OSError(message(self.t, "snapshot")) from None
        if role == "join" and not account:
            try:
                reseau.save_guest_name(self.manager, guest_name)
            except (OSError, ValueError):
                raise ValueError(message(self.t, "nickname_save")) from None
        game = Game(self, env, command, account)
        voice.add_mods(game.env, [*mods, BRIDGE])
        if role == "host" and env.get("COUCHCRAFT_VOICE_MODS"):
            game.env["COUCHCRAFT_VOICE_VOXLINK"] = "1"
        game.request = (role, target, str(limit), "1" if public else "0", password, tag,
                        *[message(self.t, key) for key in ("code", "closed", "network", "mismatch")])
        if local:
            # La confirmation appartient à cette seule demande et à sa visibilité.
            game.request += ("local-public" if public else "local-private",
                             message(self.t, "local_blocked"), message(self.t, "local_active"))
        return game


class Game:
    """Une seule JVM. Seul le mod Fabric crée ou rejoint le salon."""
    def __init__(self, rooms, env, command, account=None):
        # La JVM ne reçoit que le jeton du jeu, jamais celui de renouvellement Microsoft.
        self._token = account.token.encode("ascii") if account else None
        self.rooms, self.command, self.env = rooms, command, env.copy()
        for key in ("COUCHCRAFT_ONLINE_DIR", "COUCHCRAFT_ONLINE_FD", "COUCHCRAFT_VOICE_VOXLINK"):
            self.env.pop(key, None)
        self.request = None
        self._skins = ExitStack()
        if account:
            # La session a pu être renouvelée depuis l'ouverture du vestiaire.
            self._skins.enter_context(rooms.manager.wardrobe.java_session(rooms.key, account.name, account.uuid))

    def close(self):
        self.request = self._token = None
        self._skins.close()

    def _pipe(self, stack):
        # Requête courte à usage unique, sans mot de passe dans argv, l'environnement
        # ou un fichier. Seule la JVM reçoit le descripteur de lecture sous Linux.
        payload = ("\n".join(self.request) + "\n").encode("utf-8")
        self.request = None
        if len(payload) > 4096:
            raise ValueError(message(self.rooms.t, "invalid"))
        read, write = os.pipe()
        stack.callback(os.close, read)
        with os.fdopen(write, "wb") as stream:
            stream.write(payload)
        return read

    def _remember(self, path, code, tag):
        # Un échec de connexion ne doit jamais alimenter les favoris.
        try:
            if not path.is_file() or path.is_symlink() or path.stat().st_size > 128:
                return
            actual, name, protected = path.read_text(encoding="utf-8").splitlines()
            room = dict(code=actual, name=name, gameVersion=catalogue.MC, loader="fabric")
            if matching_room(room, tag, code) and protected in ("0", "1"):
                self.rooms.remember(code, name[len(tag):], protected == "1", has_voice(room))
        except (OSError, ValueError):
            pass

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
                # Aussi utilisé en solo avec un compte Microsoft. Un invité
                # distant n'ouvre aucun monde sur ce PC.
                if not self.request or self.request[0] != "join":
                    sortie.start(base, self.env)
                voice.start_pad(base, self.env)
                for mode, log in (("souris", "manette-clauncher.log"), ("clavier", "clavier-virtuel.log")):
                    base.start_input_helper(base.ROOT, self.env, mode, log)
                history = None
                with (data / "game.log").open("wb") as output:
                    with ExitStack() as fds:
                        inherited = ()
                        if self.request:
                            if self.request[0] == "join":
                                folder = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="couchcraft-online-")))
                                self.env["COUCHCRAFT_ONLINE_DIR"] = str(folder)
                                history = (folder / "joined", self.request[1], self.request[5])
                            fd = self._pipe(fds)
                            self.env["COUCHCRAFT_ONLINE_FD"] = str(fd)
                            inherited = (fd,)
                        java = subprocess.Popen(self.command, cwd=base.ROOT, env=self.env, pass_fds=inherited,
                                                stdin=subprocess.PIPE if self._token else None,
                                                stdout=output, stderr=subprocess.STDOUT)
                    for sig in (signal.SIGTERM, signal.SIGINT):
                        old[sig] = signal.signal(sig, stop)
                    if self._token:
                        java.communicate(input=self._token)
                    result = java.wait()
                    if result in (0, -signal.SIGTERM, 128 + signal.SIGTERM):
                        lancement.remember_mode(self.rooms.manager.folder, self.rooms.key)
                    else:
                        print(f"Minecraft · sortie {result} · {data / 'game.log'}", file=sys.stderr)
                    if history:
                        self._remember(*history)
        finally:
            try:
                self.close()
            finally:
                for sig, handler in old.items():
                    signal.signal(sig, handler)
