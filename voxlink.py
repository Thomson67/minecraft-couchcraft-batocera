"""Client local de VoxLink 1.0.4 pour le port Linux x86_64.

L'API de « ui serve » est celle du client officiel. Elle permet de conserver
les mots de passe hors des lignes de commande, même pour les salons privés.
"""
from contextlib import closing, contextmanager, suppress
from http.client import HTTPConnection, HTTPException
import json
import os
from pathlib import Path
import re
import select
import signal
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import weakref


VERSION = "1.0.4"
MC = "26.3"
BINARY = f"VoxLink-CLI-linux-amd64-v{VERSION}"
SPEC = {
    "file": BINARY,
    "url": f"https://github.com/AUGUHDAR/VoxLink-app/releases/download/{VERSION}/{BINARY}",
    "sha256": "64fe319209586c34d53a53c8f766b32eb01b57ebe608604f626185dff32bc071",
    "size": 2908836,
}
PRIVACY = dict(autoUPnP=False, autoUpdate=False, relayEnabled=False, logUploadEnabled=False)
MODS = dict(joinRequiredModsCheck=False, hostModSyncPublish=False)
CODE = re.compile(r"[A-HJ-NP-Z2-9]{6}")


class VoxError(Exception):
    """Ne pas remonter de texte libre, jeton, adresse IP ou mot de passe."""

    def __init__(self, code):
        self.code = code if isinstance(code, str) and re.fullmatch("[A-Z_0-9]{1,48}", code) else "CLI"
        super().__init__(self.code)


def _api(endpoint, method, data=None, timeout=3):
    # Aucun proxy ni redirection, même si HTTP_PROXY est défini dans Batocera.
    with closing(HTTPConnection("127.0.0.1", endpoint["port"], timeout=timeout)) as conn:
        try:
            conn.request("POST", "/api/" + method, json.dumps(data or {}), {
                "X-VoxLink-Token": endpoint["token"], "Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise VoxError("CLI")
            result = json.loads(response.read(1024 * 1024))
        except TimeoutError:
            raise VoxError("TIMEOUT") from None
        except (OSError, ValueError, HTTPException, RecursionError):
            raise VoxError("CLI") from None
    if not isinstance(result, dict):
        raise VoxError("BAD_RESPONSE")
    if result.get("ok") is not True:
        raise VoxError(result.get("code") or result.get("error"))
    if not isinstance(result.get("data"), dict):
        raise VoxError("BAD_RESPONSE")
    return result["data"]


def _serve(binary):
    """Surveiller le tube du lanceur, y compris si Hotkey + Start le tue."""
    with tempfile.TemporaryDirectory(prefix="voxlink-") as directory:
        home = Path(directory)
        # 1.0.4 lit autoUpnp dans le fichier mais renvoie autoUPnP par l'API.
        settings = PRIVACY.copy()
        settings["autoUpnp"] = settings.pop("autoUPnP")
        (home / "settings.json").write_text(json.dumps(settings))
        (home / "modsync.json").write_text(json.dumps(MODS))
        portfile = home / "ui.json"
        env = dict(PATH=os.defpath, HOME=directory, VOXLINK_HOME=directory,
                   VOXLINK_EXT_ROOT=directory)
        endpoint = None
        child = subprocess.Popen([binary, "ui", "serve", "--portfile", str(portfile)],
                                 cwd=home, env=env, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            deadline = time.monotonic() + 8
            while child.poll() is None and not portfile.exists():
                if time.monotonic() >= deadline or select.select([0], [], [], .05)[0]:
                    return
            if child.poll() is not None:
                return
            endpoint = json.loads(portfile.read_bytes())
            portfile.unlink()
            if (not re.fullmatch("[a-f0-9]{32}", endpoint["token"]) or
                    type(endpoint["port"]) is not int or not 1024 <= endpoint["port"] <= 65535):
                return
            print(json.dumps(endpoint), flush=True)
            while child.poll() is None:
                if select.select([0], [], [], .25)[0]:
                    with suppress(VoxError):
                        _api(endpoint, "LeaveRoom", timeout=2)
                    return
        finally:
            child.send_signal(signal.SIGINT)
            try:
                child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


def _room(data, expected=None):
    if not isinstance(data, dict) or not CODE.fullmatch(str(data.get("code", ""))):
        raise VoxError("BAD_RESPONSE")
    if expected and data["code"] != expected:
        raise VoxError("INCOMPATIBLE")
    if data.get("loader") not in ("fabric", "", None) or data.get("gameVersion") not in (MC, "", None):
        raise VoxError("INCOMPATIBLE")
    # Ne jamais propager les jetons ni les adresses de l'hôte.
    result = {"code": data["code"]}
    for key in ("name", "category", "gameVersion", "loader", "clientTag"):
        value = data.get(key)
        if isinstance(value, str) and value.isprintable():
            result[key] = value[:128]
    for key in ("maxPlayers", "currentPlayers"):
        if type(data.get(key)) is int and 0 <= data[key] <= 100:
            result[key] = data[key]
    for key in ("visible", "hasPassword"):
        if type(data.get(key)) is bool:
            result[key] = data[key]
    return result


class Session:
    def __init__(self, binary, owner=None):
        self.room = {}
        self.port = 0
        self._process = None
        self._stop_lock = threading.Lock()
        self._cancel = owner.cancelled if owner else threading.Event()
        try:
            self._process = subprocess.Popen(
                [sys.executable, "-I", str(Path(__file__).resolve()), str(binary)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                start_new_session=True)
            if owner:
                owner._register(self)
            with self._process.stdout as pipe:
                if not select.select([pipe], [], [], 10)[0]:
                    raise VoxError("TIMEOUT")
                self._endpoint = json.loads(pipe.readline(512))
            # En 1.0.4 le service de diagnostic démarre activé même si
            # GetSettings lit false. Le couper en mémoire AVANT tout salon.
            self.call("LogUploadSetEnabled", {"enabled": False})
            logs = self.call("LogUploadStatus")
            settings = self.call("GetSettings")
            mods = self.call("GetModSyncSettings")
            if (settings.get("version") != VERSION
                    or logs.get("enabled") is not False
                    or any(settings.get(k) is not False for k in PRIVACY)
                    or any(mods.get(k) is not False for k in MODS)
                    or mods.get("configured") is not False):
                raise VoxError("PRIVACY")
        except (OSError, ValueError, subprocess.SubprocessError):
            self.close()
            raise VoxError("CANCELLED" if self._cancel.is_set() else "CLI") from None
        except BaseException:
            self.close()
            raise

    def call(self, method, data=None, timeout=3):
        if self._cancel.is_set():
            raise VoxError("CANCELLED")
        try:
            result = _api(self._endpoint, method, data, timeout)
        except VoxError:
            if self._cancel.is_set():
                raise VoxError("CANCELLED") from None
            raise
        if self._cancel.is_set():
            raise VoxError("CANCELLED")
        return result

    def alive(self):
        worker = self._process
        if worker is None or worker.poll() is not None:
            return False
        try:
            state = self.call("GetSessionState", timeout=1)
            room = state.get("room")
            return (state.get("state") in ("hosting", "in_room") and isinstance(room, dict)
                    and room.get("code") == self.room.get("code"))
        except VoxError:
            return False

    def _stop(self):
        # Non bloquant depuis le fil graphique. Le tube fermé réveille le
        # surveillant même si le fil de travail attend encore CreateRoom.
        with self._stop_lock:
            worker = self._process
            if worker is not None:
                worker.stdin.close()
            return worker

    def close(self):
        worker = self._stop()
        if worker is not None:
            try:
                worker.wait(timeout=5)
            except subprocess.TimeoutExpired:
                with suppress(ProcessLookupError):
                    os.killpg(worker.pid, signal.SIGKILL)
                worker.wait()
            self._process = None

    def connect(self, code, password):
        joined = self.call("JoinRoom", dict(code=code, password=password, gameVersion=MC), timeout=40)
        self.room = _room(joined.get("room"), code)
        self.port = self.current_port(45)

    def current_port(self, timeout=6):
        """Le port peut changer lors du passage de TURN au lien direct."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            status = self.call("GetConnState")
            if status.get("status") == "success":
                match = re.fullmatch(r"127\.0\.0\.1:(\d{1,5})", str(status.get("address", "")))
                if not match or not 1024 <= int(match[1]) <= 65535:
                    raise VoxError("CONNECTION")
                return int(match[1])
            # Un premier échec en P2P peut être suivi d'un succès via TURN.
            if not self.alive():
                raise VoxError("ROOM_CLOSED")
            self._cancel.wait(.25)
        raise VoxError("TIMEOUT")


@contextmanager
def guest_address(session):
    """Adresse stable pour Quick Play pendant le chargement et les reconnexions.

    Le premier contact peut être un ping Minecraft. Relire le port à chaque
    connexion TCP, sans interrompre une connexion déjà établie.
    """
    stop = threading.Event()
    slots = threading.BoundedSemaphore(4)

    class Forward(socketserver.BaseRequestHandler):
        def handle(self):
            if not slots.acquire(blocking=False):
                return
            try:
                local = self.request
                port = session.current_port()
                if port == self.server.server_address[1]:
                    return
                with socket.create_connection(("127.0.0.1", port), timeout=5) as tunnel:
                    for side in (local, tunnel):
                        side.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                        side.settimeout(8)
                    while not stop.is_set():
                        ready, _, _ = select.select([local, tunnel], [], [], .5)
                        for source in ready:
                            chunk = source.recv(65536)
                            if not chunk:
                                return
                            (local if source is tunnel else tunnel).sendall(chunk)
            except (OSError, VoxError):
                return
            finally:
                slots.release()

    with socketserver.ThreadingTCPServer(("127.0.0.1", 0), Forward) as server:
        server.daemon_threads = True
        thread = threading.Thread(target=server.serve_forever, args=(.1,), daemon=True)
        thread.start()
        try:
            yield "127.0.0.1:" + str(server.server_address[1])
        finally:
            stop.set()
            server.shutdown()
            thread.join()


class Client:
    def __init__(self, root):
        self.folder = Path(root).absolute() / "voxlink"
        self.cancelled = threading.Event()
        self._lock = threading.Lock()
        self._sessions = weakref.WeakSet()

    def _register(self, session):
        with self._lock:
            if self.cancelled.is_set():
                raise VoxError("CANCELLED")
            self._sessions.add(session)

    def cancel(self):
        """Annulation définitive de ce client, sans bloquer le menu."""
        with self._lock:
            self.cancelled.set()
            for session in list(self._sessions):
                session._stop()

    def _download(self, path):
        # La première installation doit aussi être annulable à la manette.
        args = ["curl", "-q", "--fail", "--silent", "--location", "--proto", "=https",
                "--proto-redir", "=https", "--max-time", "75", "--connect-timeout", "12",
                "--max-filesize", str(SPEC["size"]), "-o", str(path), SPEC["url"]]
        with subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL) as process:
            while process.poll() is None:
                if self.cancelled.wait(.1):
                    process.kill()
                    raise VoxError("CANCELLED")
            if process.returncode:
                raise VoxError("DOWNLOAD")

    def _binary(self):
        from catalogue import directory, validate_file

        if self.cancelled.is_set():
            raise VoxError("CANCELLED")
        target = self.folder / BINARY
        try:
            directory(self.folder)
            if not target.exists() and not target.is_symlink():
                with tempfile.TemporaryDirectory(dir=self.folder) as temp:
                    path = Path(temp) / BINARY
                    self._download(path)
                    validate_file(path, SPEC)
                    path.chmod(0o700)
                    path.replace(target)
            validate_file(target, SPEC)
            return target
        except ValueError:
            raise VoxError("CHECKSUM") from None
        except OSError:
            raise VoxError("IO") from None

    def prepare(self):
        """Installer et vérifier le client en local, sans ouvrir de salon."""
        Session(self._binary(), self).close()

    def lobby(self):
        with closing(Session(self._binary(), self)) as session:
            result = session.call("ListRooms", dict(source="voxlink", page=1, size=100,
                                                    loader="fabric"), timeout=15)
            if not isinstance(result.get("rooms"), list):
                raise VoxError("BAD_RESPONSE")
            rooms = []
            for item in result["rooms"]:
                with suppress(VoxError):
                    room = _room(item)
                    if room.get("visible", True):
                        rooms.append(room)
            return rooms

    def info(self, code):
        code = _code(code)
        with closing(Session(self._binary(), self)) as session:
            return _room(session.call("RoomInfo", {"code": code}, timeout=15), code)

    def host(self, port, name, password, public, limit):
        if (type(port) is not int or not 1024 <= port <= 65535 or type(public) is not bool
                or type(limit) is not int or not 2 <= limit <= 100 or not isinstance(name, str)
                or not name.strip() or len(name) > 64 or not name.isprintable()):
            raise VoxError("INVALID_PARAMS")
        params = dict(name=name, hostPort=port, password=_password(password), visible=public,
                      maxPlayers=limit, loader="fabric", gameVersion=MC, clientTag="Batocera",
                      category="other")
        session = Session(self._binary(), self)
        try:
            created = session.call("CreateRoom", params, timeout=30)
            snapshot = session.call("GetSessionState")
            if snapshot.get("state") != "hosting" or not created.get("code"):
                raise VoxError("CONNECTION")
            session.room = _room(snapshot.get("room"), created["code"])
            if (session.room.get("visible") is not public or
                    session.room.get("hasPassword") is not bool(password)):
                raise VoxError("PRIVACY")
            # Le snapshot de l'hôte en 1.0.4 affiche toujours 20, même si
            # une autre limite a été transmise au service.
            session.room["maxPlayers"] = limit
            session.port = port
            return session
        except BaseException:
            session.close()
            raise

    def join(self, code, password):
        code, password = _code(code), _password(password)
        session = Session(self._binary(), self)
        try:
            session.connect(code, password)
            return session
        except BaseException:
            session.close()
            raise


def _code(value):
    if not isinstance(value, str) or not CODE.fullmatch(value.strip().upper()):
        raise VoxError("INVALID_PARAMS")
    return value.strip().upper()


def _password(value):
    if not isinstance(value, str) or len(value) > 64 or (value and not value.isprintable()):
        raise VoxError("INVALID_PARAMS")
    return value


if __name__ == "__main__":
    _serve(sys.argv[1])
