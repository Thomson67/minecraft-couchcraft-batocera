"""Profil actif du catalogue. Mémorisation facultative par appareil."""
import json
import os
from pathlib import Path
import re
import stat
import threading
import time
from uuid import UUID

import compte_memoire as memory
import langues
import microsoft_auth as auth

# Identifiant public Entra du port. L’accès aux services Minecraft est contrôlé
# à la connexion. Un fichier local reste prioritaire, même s'il est invalide.
CLIENT_ID = "716322cf-f4e7-48ec-809d-b7557c9d3c71"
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
        try:
            info = path.lstat()
        except FileNotFoundError:
            return _guid(CLIENT_ID)
        if not stat.S_ISREG(info.st_mode) or info.st_size > 80:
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
        root = Path(root)
        self.client = client_id(root)
        self.runtime = runtime or Path("/run") / f"minecraft-couchcraft-{os.getuid()}"
        self._transient = memory.Cache(self.runtime / CACHE)
        self._device = memory.Cache(root / memory.DEVICE_DIR / memory.DEVICE_FILE,
                                    root / "runtime/java/current/bin/java")
        self._storage_error = False
        self._local_selected = False
        self._lock = threading.Lock()
        self._generation = 0
        self._active = False
        self._profile = None
        self._session = None
        self._restore()

    def _restore(self):
        # Le fichier de l'ancien lanceur, sous /run, conserve sa durée initiale.
        # Ne jamais reprendre une autre identité si le cache durable est illisible.
        remember = "device"
        try:
            data = self._device.read()
            if data is None:
                remember = True
                data = self._transient.read()
                if data is None:
                    return
            saved = json.loads(data)
            if (not self.client or not isinstance(saved, dict) or saved["client"] != self.client
                    or type(saved["active"]) is not bool
                    or not re.fullmatch(r"[a-zA-Z0-9_]{1,16}", saved["name"])
                    or not re.fullmatch(r"[!-~]{1,32768}", saved["refresh"])):
                raise ValueError
            self._profile = dict(client=self.client, name=saved["name"], uuid=_guid(saved["uuid"]),
                                 refresh=saved["refresh"], remembered=remember)
            self._active = saved["active"]
        except (auth.AuthError, KeyError, TypeError, ValueError, RecursionError):
            self._storage_error = remember == "device"

    def check_device(self):
        # Test de lecture et d’écriture avant le QR, sans toucher au compte.
        self._device.write(os.urandom(32), probe=True)

    def _store(self, profile, active):
        remember = profile["remembered"] if profile else False
        if remember is False:
            self._transient.clear()
            self._device.clear()
            return
        if remember is True:
            target, other = self._transient, self._device
        elif remember == "device":
            target, other = self._device, self._transient
        else:
            raise auth.AuthError("storage")
        # Ne conserver ni jeton de jeu, ni code Microsoft. La destination est
        # prête avant d’enlever l’ancienne copie en cas de changement de durée.
        data = json.dumps(dict(profile, active=active)).encode("ascii")
        target.write(data)
        try:
            other.clear()
        except auth.AuthError:
            if not self._profile or self._profile["remembered"] != remember:
                target.clear()
            raise

    def set_remember(self, remember):
        with self._lock:
            if not self._profile:
                raise auth.AuthError("reauth")
            if remember and not self._profile["refresh"]:
                raise auth.AuthError("no_refresh")
            profile = dict(self._profile, remembered=remember)
            self._store(profile, self._active)
            self._profile = profile
            self._generation += 1

    def requires_selection(self):
        with self._lock:
            return self._storage_error and not self._local_selected

    def status(self):
        with self._lock:
            profile = self._profile or {}
            status = dict(configured=bool(self.client), microsoft=self._active,
                          name=profile.get("name", ""), remembered=profile.get("remembered", False))
            if profile:
                # Un nom restauré depuis le disque n'est pas une session vérifiée.
                status["verified"] = self._session is not None and time.monotonic() - self._created < 900
                status["renewable"] = bool(profile["refresh"])
            if self._storage_error:
                status["storage_error"] = True
            return status

    def active_name(self):
        status = self.status()
        return status["name"] if status["microsoft"] else ""

    def skin_identity(self):
        """Lier le vestiaire au profil actif sans exposer la session au menu."""
        with self._lock:
            if self._active and self._profile:
                return self._profile["name"], self._profile["uuid"]
            return None

    def upload_skin(self, identity, png, variant, cancel):
        # Le nom et le compte doivent toujours être ceux de la confirmation,
        # même si la session mémorisée vient d'être renouvelée.
        if not identity or self.skin_identity() != identity:
            raise auth.AuthError("skin_account")
        session = self.session(cancel)
        if (not session or (session.name, session.uuid) != identity
                or self.skin_identity() != identity):
            raise auth.AuthError("skin_account")
        auth.upload_skin(session, png, variant, cancel)

    def _accept(self, session, remember, cancel, generation, expected=None):
        with self._lock:
            if generation != self._generation or cancel.is_set():
                raise auth.AuthError("cancelled")
            if session.client_id != self.client or (expected and session.uuid != expected):
                raise auth.AuthError("reauth")
            if not session.refresh_token:
                remember = False
            profile = dict(client=self.client, name=session.name, uuid=session.uuid,
                           refresh=session.refresh_token, remembered=remember)
            self._store(profile, True)
            self._storage_error = False
            self._profile, self._active = profile, True
            self._session, self._created = session, time.monotonic()
            self._generation += 1
            return session

    def login(self, show, cancel, remember=False, progress=None):
        if not self.client:
            raise auth.AuthError("unconfigured")
        with self._lock:
            generation = self._generation
        session = auth.login(self.client, show, cancel, progress=progress)
        if progress:
            progress("storage")
        self._accept(session, remember, cancel, generation)

    def select(self, microsoft):
        with self._lock:
            if microsoft and not self._profile:
                raise auth.AuthError("reauth" if self.client else "unconfigured")
            if self._profile and self._profile["remembered"]:
                self._store(self._profile, microsoft)
            self._active = microsoft
            self._local_selected = not microsoft
            self._generation += 1

    def forget(self):
        with self._lock:
            self._store(None, False)
            self._active = False
            self._storage_error = False
            self._profile = self._session = None
            self._generation += 1

    def session(self, cancel):
        with self._lock:
            if self._storage_error and not self._local_selected:
                raise auth.AuthError("device_storage")
            if not self._active:
                return None
            if cancel.is_set():
                raise auth.AuthError("cancelled")
            if self._session and time.monotonic() - self._created < 900:
                return self._session
            profile, generation = self._profile, self._generation
            if not profile["refresh"]:
                raise auth.AuthError("reauth")
        # Un échec de renouvellement ne lance jamais le monde sous une autre identité.
        fresh = auth.refresh(self.client, profile["refresh"], cancel)
        return self._accept(fresh, profile["remembered"], cancel, generation, profile["uuid"])


ERRORS = {
    "unconfigured": ("Identifiant Microsoft invalide. Vérifie microsoft-client-id.txt ou utilise le profil local.",
                     "Invalid Microsoft app ID. Check microsoft-client-id.txt or use a local profile.",
                     "Ungültige Microsoft-App-ID. Prüfe microsoft-client-id.txt oder nutze das lokale Profil.",
                     "ID de aplicación de Microsoft no válido. Revisa microsoft-client-id.txt o usa el perfil local.",
                     "ID app Microsoft non valido. Controlla microsoft-client-id.txt o usa il profilo locale."),
    "client": ("Microsoft refuse la configuration de l’application. Vérifie son inscription dans Entra.",
               "Microsoft rejected the app configuration. Check its Entra registration.",
               "Microsoft lehnt die App-Konfiguration ab. Prüfe die Registrierung in Entra.",
               "Microsoft rechazó la configuración de la aplicación. Revisa su registro en Entra.",
               "Microsoft ha rifiutato la configurazione dell’app. Verifica la registrazione in Entra."),
    "registration": ("Minecraft refuse actuellement l’identifiant de cette application. Le profil local reste disponible.",
                     "Minecraft currently rejects this app ID. You can still use a local profile.",
                     "Minecraft lehnt diese App-ID derzeit ab. Das lokale Profil bleibt verfügbar.",
                     "Minecraft rechaza actualmente este ID de aplicación. Puedes seguir usando el perfil local.",
                     "Minecraft al momento rifiuta questo ID app. Puoi ancora usare il profilo locale."),
    "minecraft_denied": ("Minecraft a refusé la connexion. Réessaie plus tard.",
                         "Minecraft denied sign-in. Try again later.",
                         "Minecraft hat die Anmeldung abgelehnt. Versuche es später erneut.",
                         "Minecraft denegó el acceso. Inténtalo más tarde.",
                         "Minecraft ha negato l’accesso. Riprova più tardi."),
    "network": ("Connexion impossible. Vérifie Internet et l’heure de Batocera.",
                "Check your Internet connection and Batocera clock.", "Prüfe Internetverbindung und Batocera-Uhrzeit.",
                "Comprueba Internet y la hora de Batocera.", "Verifica Internet e l’ora di Batocera."),
    "cancelled": ("Connexion annulée.", "Sign-in cancelled.", "Anmeldung abgebrochen.", "Conexión cancelada.", "Accesso annullato."),
    "denied": ("Autorisation refusée.", "Access denied.", "Zugriff verweigert.", "Acceso denegado.", "Accesso negato."),
    "expired": ("Code expiré. Demande un nouveau code.", "Code expired. Request a new one.",
                "Code abgelaufen. Fordere einen neuen an.", "Código caducado. Solicita otro.", "Codice scaduto. Richiedine un altro."),
    "signin_again": ("La session n’a pas été acceptée. Choisis Réessayer pour demander un nouveau code.",
                     "Session not accepted. Select Try again to request a new code.",
                     "Sitzung nicht akzeptiert. Wähle Erneut versuchen, um einen neuen Code anzufordern.",
                     "Sesión no aceptada. Elige Reintentar para solicitar otro código.",
                     "Sessione non accettata. Scegli Riprova per richiedere un nuovo codice."),
    "reauth": ("Dans Paramètres → Comptes, déconnecte le compte et reconnecte-toi.",
               "Sign out and reconnect in Settings → Accounts.", "Unter Einstellungen → Konten abmelden und erneut anmelden.",
               "En Ajustes → Cuentas, cierra la sesión y vuelve a entrar.", "Esci e accedi di nuovo in Impostazioni → Account."),
    "xbox": ("Vérifie ton profil Xbox sur xbox.com.", "Check your Xbox profile on xbox.com.",
             "Prüfe dein Xbox-Profil auf xbox.com.", "Comprueba tu perfil Xbox en xbox.com.", "Verifica il profilo Xbox su xbox.com."),
    "family": ("Vérifie les autorisations du groupe familial Xbox.", "Check your Xbox family permissions.",
               "Prüfe die Xbox-Familienfreigaben.", "Comprueba los permisos familiares de Xbox.", "Verifica le autorizzazioni della famiglia Xbox."),
    "license": ("Accès Java non confirmé. Vérifie que le lanceur officiel propose Jouer ou Installer pour Java avec ce compte.",
                "Java access not confirmed. Check that the official launcher offers Play or Install for Java with this account.",
                "Java-Zugriff nicht bestätigt. Prüfe, ob der offizielle Launcher für Java mit diesem Konto Spielen oder Installieren anbietet.",
                "Acceso a Java sin confirmar. Comprueba que el lanzador oficial ofrezca Jugar o Instalar para Java con esta cuenta.",
                "Accesso a Java non confermato. Verifica che il launcher ufficiale offra Gioca o Installa per Java con questo account."),
    "xuid": ("Identifiant Xbox indisponible. Vérifie ton profil sur xbox.com puis réessaie.",
             "Xbox ID unavailable. Check your profile on xbox.com and retry.",
             "Xbox-ID nicht verfügbar. Prüfe dein Profil auf xbox.com und versuche es erneut.",
             "ID de Xbox no disponible. Revisa tu perfil en xbox.com y vuelve a intentarlo.",
             "ID Xbox non disponibile. Controlla il profilo su xbox.com e riprova."),
    "no_refresh": ("Microsoft n’a pas autorisé le renouvellement. Ce compte est connecté pour cette fois uniquement.",
                   "Microsoft did not grant renewal. You are signed in for this session only.",
                   "Microsoft hat die Verlängerung nicht genehmigt. Die Anmeldung gilt nur für diese Sitzung.",
                   "Microsoft no autorizó la renovación. El acceso solo vale para esta sesión.",
                   "Microsoft non ha autorizzato il rinnovo. L’accesso vale solo per questa sessione."),
    "profile": ("Crée ton profil Java sur minecraft.net puis reconnecte-toi.", "Create your Java profile on minecraft.net and sign in again.",
                "Erstelle dein Java-Profil auf minecraft.net und melde dich erneut an.",
                "Crea tu perfil de Java en minecraft.net y vuelve a iniciar sesión.", "Crea il tuo profilo Java su minecraft.net e accedi di nuovo."),
    "device_storage": ("Stockage protégé indisponible. Choisis une autre durée. Si le compte est illisible, ouvre Comptes puis choisis Profil local ou Déconnecter et oublier.",
                       "Protected storage unavailable. Choose a different duration. If the account is unreadable, open Accounts and select Local profile or Sign out and forget.",
                       "Geschützter Speicher nicht verfügbar. Wähle eine andere Dauer. Ist das Konto unlesbar, wähle unter Konten Lokales Profil oder Abmelden und entfernen.",
                       "Almacenamiento protegido no disponible. Elige otra duración. Si no se puede leer la cuenta, ve a Cuentas y elige Perfil local o Cerrar sesión y olvidar.",
                       "Archivio protetto non disponibile. Scegli un’altra durata. Se l’account è illeggibile, in Account scegli Profilo locale o Disconnetti e dimentica."),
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
