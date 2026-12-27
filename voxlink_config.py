"""Confidentialité de VoxLink Fabric 1.2.4-26.3, dans chaque profil de jeu."""
import json
from pathlib import Path
from tempfile import NamedTemporaryFile


# VoxLinkConfig.load() active ces six fonctions lorsqu'une clé est absente.
# relayEnabled concerne le relais entre joueurs. TURN reste disponible.
_DISABLED = ("logUploadEnabled", "autoUPnP", "relayEnabled", "updateCheckEnabled",
             "joinRequiredModsCheck", "hostModSyncPublish")
_BOOLEANS = (*_DISABLED, "parallelP2P", "useWebSocket", "autoCollapseCreateUi",
             "allowInsecureServerUrl", "offlineMode")
_INTEGERS = ("configVersion", "heartbeatInterval", "signalPollInterval",
             "connectionTimeout", "maxReconnectAttempts")


class LocalProfilesDisabled(Exception):
    """Le profil VoxLink de l'hôte exclut explicitement les pseudos locaux."""


def _unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def _load(path):
    # Une erreur de lecture dans le mod rétablit ses valeurs par défaut.
    # Refuser une configuration ambiguë avant de lancer Java.
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    if not isinstance(data, dict):
        raise ValueError
    if any(type(data[k]) is not bool for k in _BOOLEANS if k in data):
        raise ValueError
    if any(type(data[k]) is not int for k in _INTEGERS if k in data):
        raise ValueError
    if data.get("configVersion", 1) not in (0, 1):
        raise ValueError
    if data.get("serverUrl") is not None and not isinstance(data["serverUrl"], str):
        raise ValueError
    return data


def prepare(game_dir, *, local_profiles=False):
    """Appliquer les protections, conserver les autres choix et renvoyer le chemin du fichier."""
    game = Path(game_dir)
    folder = game / "config"
    path = folder / "voxlink.json"
    if game.is_symlink() or not game.is_dir() or folder.is_symlink() or (folder.exists() and not folder.is_dir()):
        raise ValueError(f"Dossier de configuration VoxLink inattendu · {folder}")
    folder.mkdir(exist_ok=True)
    # VoxLink écrit aussi ces deux chemins fixes lors de sa sauvegarde.
    for candidate in (path, folder / "voxlink.json.tmp", folder / "voxlink.json.bak"):
        if candidate.is_symlink() or (candidate.exists() and (
                not candidate.is_file() or candidate.stat().st_nlink != 1)):
            raise ValueError(f"Fichier VoxLink inattendu · {candidate}")
    try:
        previous = _load(path)
        if local_profiles and previous.get("offlineMode") is False:
            raise LocalProfilesDisabled
        settings = {**previous, "configVersion": 1, **dict.fromkeys(_DISABLED, False)}
        content = json.dumps(settings, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        encoded = content.encode("utf-8")
    except (ValueError, RecursionError) as error:
        raise ValueError(f"Configuration VoxLink invalide, fichier conservé · {path}") from error
    if settings != previous:
        with NamedTemporaryFile(dir=folder, prefix=".voxlink-", delete=False) as output:
            staged = Path(output.name)
            try:
                output.write(encoded)
                output.close()
                staged.replace(path)
            finally:
                staged.unlink(missing_ok=True)
    return path
