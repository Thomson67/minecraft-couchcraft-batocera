"""Profil actif du catalogue. Aucune donnée d'authentification dans /userdata."""
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import threading
import time
from uuid import UUID

import langues
import microsoft_auth as auth

# Identifiant PUBLIC de cette application après inscription et approbation.
# Aucun secret client dans une application distribuée.
CLIENT_ID = ""
CONFIG = "microsoft-client-id.txt"
CACHE = "compte.json"


def _guid(text):
    if not isinstance(text, str) or len(text) != 36:
        raise ValueError
    parsed = UUID(text)
    if not parsed.int or str(parsed) != text.lower():
        raise ValueError
    return str(parsed)


def client_id(root):
    path = root / CONFIG
    try:
        if not os.path.lexists(path):
            return _guid(CLIENT_ID)
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 80:
            return ""
        return _guid(path.read_text(encoding="ascii").strip())
    except (OSError, ValueError):
        return ""


def backend(manager):
    # Partagé par Jouer, LAN, Online et les reconstructions du menu après changement de langue.
    if not hasattr(manager, "_accounts"):
        manager._accounts = Accounts(manager.base.ROOT)
    return manager._accounts


class Accounts:
    def __init__(self, root, runtime=None):
        self.client = client_id(Path(root))
        self.runtime = runtime or Path("/run") / f"minecraft-couchcraft-{os.getuid()}"
        self._lock = threading.Lock()
        self._generation = 0
        self._active = False
        self._profile = None
        self._session = None
        if self.client:
            self._restore()

    def _check_dir(self):
        info = self.runtime.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
                or stat.S_IMODE(info.st_mode) != 0o700):
            raise OSError("storage")

    def _restore(self):
        try:
            self._check_dir()
            fd = os.open(self.runtime / CACHE, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as stream:
                info = os.fstat(fd)
                if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                        or stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1
                        or not 1 <= info.st_size <= 65536):
                    return
                saved = json.loads(stream.read(65537))
            if (not isinstance(saved, dict) or saved["client"] != self.client
                    or type(saved["active"]) is not bool
                    or not re.fullmatch(r"[a-zA-Z0-9_]{1,16}", saved["name"])
                    or not re.fullmatch(r"[!-~]{1,32768}", saved["refresh"])):
                return
            self._profile = dict(client=self.client, name=saved["name"], uuid=_guid(saved["uuid"]),
                                 refresh=saved["refresh"], remembered=True)
            self._active = saved["active"]
        except (OSError, KeyError, TypeError, ValueError, RecursionError):
            return

    def _store(self, profile, active):
        try:
            if not profile or not profile["remembered"]:
                if os.path.lexists(self.runtime):
                    self._check_dir()
                    (self.runtime / CACHE).unlink(missing_ok=True)
                return
            self.runtime.mkdir(mode=0o700, exist_ok=True)
            self._check_dir()
            # Seul le jeton de renouvellement est nécessaire entre deux lancements.
            with tempfile.NamedTemporaryFile(dir=self.runtime, delete=False) as temp:
                path = Path(temp.name)
                try:
                    os.fchmod(temp.fileno(), 0o600)
                    temp.write(json.dumps(dict(profile, active=active)).encode("ascii"))
                    temp.close()
                    os.replace(path, self.runtime / CACHE)
                finally:
                    path.unlink(missing_ok=True)
        except OSError:
            raise auth.AuthError("storage") from None

    def status(self):
        with self._lock:
            profile = self._profile or {}
            return dict(configured=bool(self.client), microsoft=self._active,
                        name=profile.get("name", ""), remembered=profile.get("remembered", False))

    def active_name(self):
        status = self.status()
        return status["name"] if status["microsoft"] else ""

    def _accept(self, session, remember, cancel, generation, expected=None):
        with self._lock:
            if generation != self._generation or cancel.is_set():
                raise auth.AuthError("cancelled")
            if session.client_id != self.client or (expected and session.uuid != expected):
                raise auth.AuthError("reauth")
            profile = dict(client=self.client, name=session.name, uuid=session.uuid,
                           refresh=session.refresh_token, remembered=remember)
            self._store(profile, True)
            self._profile, self._active = profile, True
            self._session, self._created = session, time.monotonic()
            self._generation += 1
            return session

    def login(self, show, cancel, remember=False):
        if not self.client:
            raise auth.AuthError("unconfigured")
        with self._lock:
            generation = self._generation
        session = auth.login(self.client, show, cancel)
        self._accept(session, remember, cancel, generation)

    def select(self, microsoft):
        with self._lock:
            if microsoft and not self._profile:
                raise auth.AuthError("reauth" if self.client else "unconfigured")
            if self._profile and self._profile["remembered"]:
                self._store(self._profile, microsoft)
            self._active = microsoft
            self._generation += 1

    def forget(self):
        with self._lock:
            self._store(None, False)
            self._active = False
            self._profile = self._session = None
            self._generation += 1

    def session(self, cancel):
        with self._lock:
            if not self._active:
                return None
            if cancel.is_set():
                raise auth.AuthError("cancelled")
            if self._session and time.monotonic() - self._created < 900:
                return self._session
            profile, generation = self._profile, self._generation
        # Un échec de renouvellement ne lance jamais le monde sous une autre identité.
        fresh = auth.refresh(self.client, profile["refresh"], cancel)
        return self._accept(fresh, profile["remembered"], cancel, generation, profile["uuid"])


ERRORS = {
    "unconfigured": ("Connexion en attente de l’inscription du lanceur auprès de Microsoft et Minecraft. Le profil local reste disponible.",
                     "Sign-in is pending launcher registration with Microsoft and Minecraft. The local profile is available.",
                     "Die Registrierung des Launchers bei Microsoft und Minecraft steht noch aus. Das lokale Profil bleibt verfügbar.",
                     "Falta registrar el lanzador en Microsoft y Minecraft. El perfil local sigue disponible.",
                     "Il launcher è in attesa di registrazione presso Microsoft e Minecraft. Il profilo locale resta disponibile."),
    "client": ("L’application doit être autorisée par Microsoft et Minecraft.",
               "Microsoft and Minecraft must approve this app.", "Microsoft und Minecraft müssen die App freigeben.",
               "Microsoft y Minecraft deben autorizar la aplicación.", "Microsoft e Minecraft devono autorizzare l’app."),
    "network": ("Connexion impossible. Vérifie Internet et l’heure de Batocera.",
                "Check your Internet connection and Batocera clock.", "Prüfe Internetverbindung und Batocera-Uhrzeit.",
                "Comprueba Internet y la hora de Batocera.", "Verifica Internet e l’ora di Batocera."),
    "cancelled": ("Connexion annulée.", "Sign-in cancelled.", "Anmeldung abgebrochen.", "Conexión cancelada.", "Accesso annullato."),
    "denied": ("Autorisation refusée.", "Access denied.", "Zugriff verweigert.", "Acceso denegado.", "Accesso negato."),
    "expired": ("Code expiré. Demande un nouveau code.", "Code expired. Request a new one.",
                "Code abgelaufen. Fordere einen neuen an.", "Código caducado. Solicita otro.", "Codice scaduto. Richiedine un altro."),
    "reauth": ("Dans Paramètres → Comptes, déconnecte le compte et reconnecte-toi.",
               "Sign out and reconnect in Settings → Accounts.", "Unter Einstellungen → Konten abmelden und erneut anmelden.",
               "En Ajustes → Cuentas, cierra la sesión y vuelve a entrar.", "Esci e accedi di nuovo in Impostazioni → Account."),
    "xbox": ("Vérifie ton profil Xbox sur xbox.com.", "Check your Xbox profile on xbox.com.",
             "Prüfe dein Xbox-Profil auf xbox.com.", "Comprueba tu perfil Xbox en xbox.com.", "Verifica il profilo Xbox su xbox.com."),
    "family": ("Vérifie les autorisations du groupe familial Xbox.", "Check your Xbox family permissions.",
               "Prüfe die Xbox-Familienfreigaben.", "Comprueba los permisos familiares de Xbox.", "Verifica le autorizzazioni della famiglia Xbox."),
    "license": ("Ce compte ne donne pas accès à Minecraft Java Edition.", "This account has no access to Minecraft Java Edition.",
                "Dieses Konto hat keinen Zugriff auf Minecraft Java Edition.", "Esta cuenta no tiene acceso a Minecraft Java Edition.",
                "Questo account non ha accesso a Minecraft Java Edition."),
    "profile": ("Crée ton profil Java sur minecraft.net puis reconnecte-toi.", "Create your Java profile on minecraft.net and sign in again.",
                "Erstelle dein Java-Profil auf minecraft.net und melde dich erneut an.",
                "Crea tu perfil de Java en minecraft.net y vuelve a iniciar sesión.", "Crea il tuo profilo Java su minecraft.net e accedi di nuovo."),
    "storage": ("Stockage temporaire indisponible. Vérifie les droits de /run.", "Temporary storage unavailable. Check /run permissions.",
                "Temporärer Speicher nicht verfügbar. Prüfe /run.", "Almacenamiento temporal no disponible. Revisa /run.",
                "Archivio temporaneo non disponibile. Controlla /run."),
    "setup": ("Lance ce mode une fois en profil local avec JOUER puis Play dans CLauncher. Resélectionne ensuite ton compte Microsoft.",
              "Launch this mode once with a local profile using PLAY and Play in CLauncher. Select Microsoft again afterwards.",
              "Starte diesen Modus einmal lokal mit SPIELEN und Play in CLauncher. Wähle danach wieder Microsoft.",
              "Inicia el modo con el perfil local usando JUGAR y Play en CLauncher. Vuelve a elegir Microsoft.",
              "Avvia la modalità in locale con GIOCA e Play in CLauncher. Poi seleziona di nuovo Microsoft."),
    "service": ("Service de connexion indisponible. Réessaie plus tard.", "Sign-in service unavailable. Try again later.",
                "Anmeldedienst nicht verfügbar. Versuche es später erneut.", "Servicio no disponible. Inténtalo más tarde.",
                "Servizio di accesso non disponibile. Riprova più tardi."),
}


def message(t, code):
    return ERRORS.get(code, ERRORS["service"])[list(langues.LANGUAGES).index(t.code)]
