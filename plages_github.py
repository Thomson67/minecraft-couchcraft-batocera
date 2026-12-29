"""Lecture HTTPS bornée des portions non musicales de Re26 et Better Player Model."""
from contextlib import closing, suppress
import hashlib
from http.client import HTTPException, HTTPSConnection
import re
from urllib.parse import urlsplit


_PROJET = "Lonmo0208/Twilightforest-Re26"
_VERSION = "Fabric-26.3-4.8.4219"
_FICHIER = "twilightforest.re26-26.3-4.8.4219-fabric.jar"
_TAILLE = 24055874
# Bornes des neuf entrées Ogg dans cette version précise, fin exclue.
# Ne jamais élargir une requête à cette zone, même avec un catalogue erroné.
_MUSIQUES = (8306431, 18556354)
_CHEMIN = f"/{_PROJET}/releases/download/{_VERSION}/{_FICHIER}"
_HOTES = {"release-assets.githubusercontent.com", "objects.githubusercontent.com"}


class _Erreur(ValueError):
    """Seuls les messages fixes sont destinés à l'interface."""


def _plan(spec):
    # Valider et figer toutes les bornes avant le premier accès réseau. Une
    # portion commence à zéro, la dernière contient l'index ZIP, et chaque
    # intervalle intermédiaire omis doit rester entièrement hors des requêtes.
    erreur = "Portions du pack invalides."
    if (spec["project"] != _PROJET or spec["version_id"] != _VERSION or spec["file"] != _FICHIER
            or type(spec["size"]) is not int or spec["size"] != _TAILLE):
        raise _Erreur(erreur)
    portions = spec["sans_musique"]["portions"]
    if not isinstance(portions, list) or not 2 <= len(portions) <= 10:
        raise _Erreur(erreur)
    plan = []
    precedent = -1
    for portion in portions:
        if not isinstance(portion, list) or len(portion) != 3:
            raise _Erreur(erreur)
        debut, fin, empreinte = portion
        if (type(debut) is not int or type(fin) is not int or not precedent < debut < fin <= _TAILLE
                or (debut < _MUSIQUES[1] and fin > _MUSIQUES[0])
                or not isinstance(empreinte, str) or not re.fullmatch("[0-9a-f]{64}", empreinte)):
            raise _Erreur(erreur)
        plan.append((debut, fin, empreinte))
        precedent = fin
    if plan[0][0] != 0 or precedent != _TAILLE:
        raise _Erreur(erreur)
    return plan


def _redirection(url):
    if not url or not re.fullmatch(r"[!-~]{1,8192}", url) or "\\" in url or "#" in url:
        raise _Erreur("Redirection GitHub refusée.")
    cible = urlsplit(url)
    if (cible.scheme != "https" or cible.netloc not in _HOTES
            or not cible.path.startswith("/") or cible.path.startswith("//")):
        raise _Erreur("Redirection GitHub refusée.")
    return cible.netloc, cible.path + ("?" + cible.query if cible.query else "")


def _portion(debut, fin, empreinte, sortie, *, chemin=_CHEMIN, taille=_TAILLE):
    bornes = f"{debut}-{fin - 1}"
    entetes = {"User-Agent": "Thomson67/minecraft-couchcraft-batocera/catalogue",
               "Range": "bytes=" + bornes, "Accept-Encoding": "identity", "Connection": "close"}
    hote = "github.com"
    for _ in range(4):
        # Pas de suivi implicite des redirections, ni de lecture d'une réponse
        # intégrale. Chaque saut reçoit exactement la même plage fermée.
        with closing(HTTPSConnection(hote, timeout=40)) as connexion:
            connexion.request("GET", chemin, headers=entetes)
            with connexion.getresponse() as reponse:
                if reponse.status in (301, 302, 303, 307, 308):
                    hote, chemin = _redirection(reponse.getheader("Location"))
                    continue
                restant = fin - debut
                if (reponse.status != 206
                        or reponse.getheader("Content-Range") != f"bytes {bornes}/{taille}"
                        or reponse.getheader("Content-Length") != str(restant)
                        or reponse.getheader("Content-Encoding", "identity").lower() != "identity"
                        or reponse.getheader("Transfer-Encoding") is not None
                        or reponse.getheader("Content-Type", "").lower().startswith("multipart/")):
                    raise _Erreur("Le serveur ne fournit pas la portion attendue du pack.")
                sortie.seek(debut)
                calcul = hashlib.sha256()
                while restant:
                    bloc = reponse.read(min(restant, 256 * 1024))
                    if not bloc or len(bloc) > restant or sortie.write(bloc) != len(bloc):
                        raise _Erreur("Téléchargement incomplet.")
                    calcul.update(bloc)
                    restant -= len(bloc)
                if calcul.hexdigest() != empreinte:
                    raise _Erreur("Le contenu de la portion reçue a changé.")
                return
    raise _Erreur("Trop de redirections GitHub.")


def lire_portions(spec, sortie):
    """Remplit un fichier temporaire vide sans jamais demander les plages exclues."""
    try:
        plan = _plan(spec)
    except (KeyError, TypeError):
        raise ValueError("Portions du pack invalides.") from None
    try:
        if sortie.seek(0, 2):
            raise _Erreur("Le fichier temporaire doit être vide.")
        try:
            for portion in plan:
                _portion(*portion, sortie)
            sortie.seek(0)
        except Exception:
            with suppress(OSError, ValueError):
                sortie.seek(0)
                sortie.truncate(0)
            raise
    except _Erreur:
        raise
    except (HTTPException, OSError, ValueError):
        # Une erreur HTTP peut contenir le chemin signé de la redirection.
        raise ValueError("Téléchargement partiel GitHub impossible.") from None
