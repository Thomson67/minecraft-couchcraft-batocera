"""Client public Microsoft pour Minecraft Java. Aucun stockage, aucune redirection.

Le code affiché se saisit sur le site Microsoft, jamais dans le lanceur. La réponse
du fournisseur et les jetons ne doivent pas apparaître dans les messages d'erreur.
"""
import base64
from dataclasses import dataclass, field
from http.client import HTTPException, HTTPSConnection, IncompleteRead
import json
import re
from socket import EAI_AGAIN, gaierror
from time import monotonic
from typing import Optional
from urllib.parse import urlencode
from uuid import UUID, uuid4


VERIFICATION_URIS = frozenset({
    "https://www.microsoft.com/link",
    "https://microsoft.com/devicelogin",
    "https://www.microsoft.com/devicelogin",
})
_MS = "login.microsoftonline.com"
_XBL = "user.auth.xboxlive.com"
_XSTS = "xsts.auth.xboxlive.com"
_MC = "api.minecraftservices.com"
_OAUTH = "/consumers/oauth2/v2.0/"
_SCOPE = "XboxLive.SignIn XboxLive.offline_access"
_MAX_RESPONSE = 256 * 1024
_TIMEOUT = 12
_POLL_RETRIES = 2


@dataclass(frozen=True)
class Session:
    name: str
    uuid: str
    xuid: str = field(repr=False)
    token: str = field(repr=False)
    refresh_token: Optional[str] = field(repr=False)
    client_id: str


class AuthError(Exception):
    """Code local et éventuel statut HTTP, sans texte fourni par un serveur."""

    def __init__(self, code, status=None, *, retryable=False):
        self.code = code
        self.status = status if type(status) is int and 400 <= status <= 599 else None
        self.retryable = retryable
        super().__init__(code)


def _check(cancel):
    if cancel.is_set():
        raise AuthError("cancelled")


def _identifier(value, code):
    if not isinstance(value, str) or not re.fullmatch(
            r"(?:[\da-fA-F]{32}|[\da-fA-F]{8}(?:-[\da-fA-F]{4}){3}-[\da-fA-F]{12})", value, re.ASCII):
        raise AuthError(code)
    parsed = UUID(value)
    if not parsed.int:
        raise AuthError(code)
    return str(parsed)


def _secret(value, code="service"):
    if not isinstance(value, str) or not re.fullmatch(r"[!-~]{1,32768}", value):
        raise AuthError(code)
    return value


def _request(cancel, host, path, data=None, bearer=None):
    """Requêtes TLS directes vers des destinations fixes. Les réponses 3xx sont refusées."""
    _check(cancel)
    headers = {"Accept": "application/json", "User-Agent": "Minecraft-Couchcraft-Batocera",
               "Cache-Control": "no-store"}
    body = None
    if data is not None:
        if host == _MS:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            body = urlencode(data).encode("ascii")
        else:
            headers["Content-Type"] = "application/json"
            body = json.dumps(data).encode("utf-8")
    if host in (_XBL, _XSTS):
        headers["x-xbl-contract-version"] = "1"
    if bearer is not None:
        if host != _MC:
            raise AuthError("service")
        headers["Authorization"] = "Bearer " + _secret(bearer)
    try:
        # HTTPSConnection vérifie par défaut le certificat et le nom du serveur.
        connection = HTTPSConnection(host, timeout=_TIMEOUT)
        try:
            connection.request("POST" if body is not None else "GET", path, body=body, headers=headers)
            with connection.getresponse() as response:
                status = response.status
                if status < 200 or 300 <= status < 400 or status >= 500 or status == 429:
                    raise AuthError("service", status)
                raw = response.read(_MAX_RESPONSE + 1)
        finally:
            connection.close()
    except (HTTPException, OSError, ValueError) as error:
        _check(cancel)
        transient = (isinstance(error, (TimeoutError, ConnectionError, IncompleteRead))
                     or isinstance(error, gaierror) and error.errno == EAI_AGAIN)
        raise AuthError("network", retryable=transient) from None
    _check(cancel)
    if len(raw) > _MAX_RESPONSE:
        raise AuthError("service", status)
    try:
        result = json.loads(raw)
    except (ValueError, RecursionError):
        if status >= 400:
            return status, {}
        raise AuthError("service") from None
    if not isinstance(result, dict):
        raise AuthError("service", status)
    return status, result


def _oauth_error(data, *, status=None, renewing=False):
    error = data.get("error")
    if error in ("authorization_declined", "access_denied"):
        raise AuthError("denied", status)
    if error in ("expired_token", "bad_verification_code", "invalid_grant", "interaction_required",
                 "login_required", "consent_required"):
        raise AuthError("reauth" if renewing else "expired", status)
    if error in ("unauthorized_client", "invalid_client", "invalid_scope", "invalid_resource",
                 "unsupported_grant_type", "invalid_request"):
        raise AuthError("client", status)
    raise AuthError("service", status)


def login(client_id, show, cancel, progress=None):
    """Afficher l'URI officielle et le code court, puis attendre l'accord du joueur."""
    client_id = _identifier(client_id, "client")
    status, device = _request(cancel, _MS, _OAUTH + "devicecode", {"client_id": client_id, "scope": _SCOPE})
    if status != 200 or "error" in device:
        _oauth_error(device, status=status)
    url = device.get("verification_uri")
    code = device.get("user_code")
    expiry, delay = device.get("expires_in"), device.get("interval", 5)
    if (not isinstance(url, str) or url.removesuffix("/") not in VERIFICATION_URIS
            or not isinstance(code, str) or not re.fullmatch(r"[A-Za-z0-9-]{6,16}", code)
            or type(expiry) is not int or not 1 <= expiry <= 3600
            or type(delay) is not int or not 1 <= delay <= 300):
        raise AuthError("service")
    poll = {"client_id": client_id, "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
            "device_code": _secret(device.get("device_code"))}
    deadline = monotonic() + expiry
    show(url.removesuffix("/"), code, expiry)
    # RFC 8628 §3.5. Le premier appel attend lui aussi l'intervalle de Microsoft.
    retries = 0
    while True:
        if cancel.wait(max(0, min(delay, deadline - monotonic()))):
            raise AuthError("cancelled")
        if monotonic() >= deadline:
            raise AuthError("expired")
        try:
            status, data = _request(cancel, _MS, _OAUTH + "token", poll)
        except AuthError as error:
            # Uniquement pendant l'attente de l'accord. Conserver le même code
            # et la même échéance, sans réessayer un refus ou une erreur TLS.
            if not error.retryable or retries >= _POLL_RETRIES:
                raise
            retries += 1
            delay *= 2
            continue
        if status == 200 and "error" not in data:
            return _session(client_id, data, cancel, progress=progress)
        if data.get("error") == "slow_down":
            delay += 5
        elif data.get("error") != "authorization_pending":
            _oauth_error(data, status=status)


def refresh(client_id, refresh_token, cancel):
    """Réutiliser l'accord du joueur et vérifier de nouveau son accès Java."""
    client_id = _identifier(client_id, "client")
    body = {"client_id": client_id, "grant_type": "refresh_token", "scope": _SCOPE,
            "refresh_token": _secret(refresh_token, "reauth")}
    status, data = _request(cancel, _MS, _OAUTH + "token", body)
    if status != 200 or "error" in data:
        _oauth_error(data, status=status, renewing=True)
    return _session(client_id, data, cancel, refresh_token)


def _xbox(cancel, host, path, audience, properties):
    status, data = _request(cancel, host, path, {
        "Properties": properties, "RelyingParty": audience, "TokenType": "JWT"})
    if status != 200 or "XErr" in data:
        reason = str(data.get("XErr"))
        if reason in ("2148916236", "2148916237", "2148916238"):
            raise AuthError("family", status)
        if reason in ("2148916233", "2148916235", "2148916227", "2148916229", "2148916234"):
            raise AuthError("xbox", status)
        raise AuthError("reauth" if status == 401 else "service", status)
    return _secret(data.get("Token")), data


def _xuid(claim, token):
    # Métadonnée pour --xuid uniquement. Les droits et le profil proviennent
    # toujours des deux réponses HTTPS authentifiées de Minecraft Services.
    value = claim.get("xid") or claim.get("xuid")
    if not value:
        try:
            _, body, _ = token.split(".")
            metadata = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
            value = metadata.get("xuid") or metadata.get("xid")
        except (ValueError, AttributeError, RecursionError):
            raise AuthError("xuid") from None
    if not re.fullmatch("[1-9][0-9]{0,19}", str(value)) or int(value) >= 2 ** 64:
        raise AuthError("xuid")
    return str(value)


def _has_java(cancel, path, token):
    status, rights = _request(cancel, _MC, path, bearer=token)
    items = rights.get("items")
    if status != 200 or not isinstance(items, list):
        raise AuthError("reauth" if status == 401 else "service", status)
    if not all(isinstance(item, dict) and isinstance(item.get("name"), str) for item in items):
        raise AuthError("service")
    return any(item["name"] in ("game_minecraft", "product_minecraft") for item in items)


def _session(client_id, data, cancel, previous=None, progress=None):
    def step(stage):
        _check(cancel)
        if progress is not None:
            progress(stage)

    access = _secret(data.get("access_token"))
    # L'accès courant et le droit de le renouveler sont distincts. Sans ce
    # dernier, une première connexion reste utilisable pour cette partie.
    renewed = _secret(data["refresh_token"], "reauth") if "refresh_token" in data else previous
    step("xbox")
    user, _ = _xbox(cancel, _XBL, "/user/authenticate", "http://auth.xboxlive.com",
                    {"AuthMethod": "RPS", "SiteName": _XBL, "RpsTicket": "d=" + access})
    step("xsts")
    ticket, result = _xbox(cancel, _XSTS, "/xsts/authorize", "rp://api.minecraftservices.com/",
                           {"SandboxId": "RETAIL", "UserTokens": [user]})
    try:
        claim = result["DisplayClaims"]["xui"][0]
        uhs = _secret(claim["uhs"])
    except (KeyError, IndexError, TypeError):
        raise AuthError("service") from None
    step("minecraft")
    status, auth = _request(cancel, _MC, "/authentication/login_with_xbox",
                            {"identityToken": f"XBL3.0 x={uhs};{ticket}"})
    if status == 403:
        # Le statut seul ne permet pas de conclure à un refus de l’application.
        # Ne jamais reprendre le texte de la réponse dans une erreur ou un journal.
        detail = auth.get("errorMessage")
        if isinstance(detail, str) and re.match(r"\s*Invalid app registration\b", detail, re.I):
            raise AuthError("registration", status)
        raise AuthError("minecraft_denied", status)
    if status != 200:
        raise AuthError("service", status)
    token = _secret(auth.get("access_token"))
    # Même format de jeton Bearer et même taille maximale que le pont Java.
    if token == "null" or len(token) > 16384 or not re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", token):
        raise AuthError("service")
    step("rights")
    # Une liste d'achats Bedrock ou Dungeons ne tranche pas la question de
    # l'accès Java. Exiger sa confirmation explicite par l'un des deux services.
    if not (_has_java(cancel, "/entitlements/mcstore", token)
            or _has_java(cancel, "/entitlements/license?requestId=" + str(uuid4()), token)):
        raise AuthError("license")
    step("profile")
    status, profile = _request(cancel, _MC, "/minecraft/profile", bearer=token)
    if status != 200:
        raise AuthError("profile" if status == 404 else "reauth" if status == 401 else "service", status)
    name = profile.get("name")
    if profile.get("demo") or not isinstance(name, str) or not re.fullmatch("[A-Za-z0-9_]{1,16}", name):
        raise AuthError("profile")
    return Session(name, _identifier(profile.get("id"), "profile"), _xuid(claim, token),
                   token, renewed, client_id)
