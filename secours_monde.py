"""Copie de secours d'un seul monde, après sa fermeture par le serveur intégré."""
from contextlib import contextmanager
import fcntl
import gzip
import os
from pathlib import Path
import shutil
import stat
from tempfile import TemporaryDirectory, mkdtemp
import time
from typing import Callable, NamedTuple
import zlib


_MARGE = 1024**3
_BLOC = 1024**2
_LOCK = Path("session.lock")
_LEVEL = Path("level.dat")


class _Etat(NamedTuple):
    support: int
    inode: int
    mode: int
    taille: int
    modification: int
    changement: int


def _signature(info):
    if not (stat.S_ISDIR(info.st_mode) or (stat.S_ISREG(info.st_mode) and info.st_nlink == 1)):
        raise ValueError("Lien ou fichier spécial dans le monde.")
    return _Etat(info.st_dev, info.st_ino, info.st_mode, info.st_size,
                 info.st_mtime_ns, info.st_ctime_ns)


def _reel(dossier):
    try:
        if not dossier.name or dossier.absolute() != dossier.resolve():
            raise ValueError("Emplacement de sauvegarde indirect.")
    except RuntimeError as error:
        raise ValueError("Boucle de liens.") from error


def etat(monde: Path):
    """Inventaire comparable, sans atime (les lectures de contrôle le modifient)."""
    _reel(monde)
    resultat = {}
    attente = [monde]
    while attente:
        chemin = attente.pop()
        info = _signature(chemin.lstat())
        resultat[chemin.relative_to(monde)] = info
        if stat.S_ISDIR(info.mode):
            attente.extend(chemin.iterdir())
    if _LEVEL not in resultat or not stat.S_ISREG(resultat[_LEVEL].mode):
        raise ValueError("level.dat absent.")
    if _LOCK in resultat and not stat.S_ISREG(resultat[_LOCK].mode):
        raise ValueError("Verrou de monde invalide.")
    return resultat


def _lire(chemin, attendu):
    # Refuser une substitution entre l'inventaire et l'ouverture, même par un tube.
    fd = os.open(chemin, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        if _signature(os.fstat(fd)) != attendu or not stat.S_ISREG(attendu.mode):
            raise ValueError("Fichier du monde modifié.")
        return os.fdopen(fd, "rb")
    except BaseException:
        os.close(fd)
        raise


@contextmanager
def verrou(monde: Path):
    """Garder la JVM et les autres joueurs hors du monde pendant la décision.

    Ne jamais créer ni supprimer session.lock. Conserver ce contexte jusqu'au
    signal éventuel, sans rouvrir ce fichier dans le même processus (POSIX).
    """
    _reel(monde)
    chemin = monde / _LOCK
    attendu = _signature(chemin.lstat())
    with _lire(chemin, attendu) as fichier:
        fcntl.lockf(fichier, fcntl.LOCK_SH | fcntl.LOCK_NB)
        if _signature(chemin.lstat()) != attendu:
            raise ValueError("Verrou du monde remplacé.")
        yield


def _niveau(chemin, attendu):
    limite = 16 * _BLOC
    try:
        with _lire(chemin, attendu) as source, gzip.GzipFile(fileobj=source) as fichier:
            donnees = fichier.read(limite + 1)
    except (EOFError, zlib.error, gzip.BadGzipFile) as error:
        raise ValueError("level.dat illisible.") from error
    # Vérifier le CRC gzip et les marqueurs NBT usuels, sans charger le monde.
    if (len(donnees) > limite or not donnees.startswith(b"\x0a\x00\x00\x0a\x00\x04Data")
            or b"\x03\x00\x0bDataVersion" not in donnees or not donnees.endswith(b"\x00\x00")):
        raise ValueError("level.dat non reconnu.")


def _copier(source, cible, info):
    with _lire(source, info) as entree, cible.open("xb") as sortie:
        restant = info.taille
        while restant:
            bloc = entree.read(min(restant, _BLOC))
            if not bloc:
                raise ValueError("Fichier du monde tronqué.")
            sortie.write(bloc)
            restant -= len(bloc)
        sortie.flush()
        os.fsync(sortie.fileno())


def _comparer(source, cible, avant, apres):
    if avant.taille != apres.taille:
        raise ValueError("Taille de copie incorrecte.")
    with _lire(source, avant) as original, _lire(cible, apres) as copie:
        for bloc in iter(lambda: original.read(_BLOC), b""):
            if bloc != copie.read(_BLOC):
                raise ValueError("Contenu de copie différent.")
        if copie.read(1):
            raise ValueError("Copie plus longue que l'original.")


def _synchroniser(dossier):
    fd = os.open(dossier, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def sauvegarder(monde: Path, destination: Path, verifier: Callable[[], bool]) -> Path:
    """Publier un dossier secours-…/saves/<monde> vérifié sans remplacer de copie."""
    if not verifier():
        raise ValueError("Fermeture du monde non confirmée.")
    avant = etat(monde)
    _reel(destination)
    if monde.absolute() in (destination.absolute(), *destination.absolute().parents):
        raise ValueError("Destination dans le monde.")
    destination.mkdir(parents=True, exist_ok=True)
    volume = sum(info.taille + 4096 for info in avant.values())
    if shutil.disk_usage(destination).free < volume + _MARGE:
        raise ValueError("Espace insuffisant pour la copie de secours.")

    with TemporaryDirectory(prefix=".copie-", dir=destination) as tmp:
        saves = Path(tmp) / "saves"
        saves.mkdir()
        cible = saves / monde.name
        # L'inventaire est construit dans l'ordre parent puis enfants.
        for rel, info in avant.items():
            if stat.S_ISDIR(info.mode):
                (cible / rel).mkdir()
            elif rel != _LOCK:
                _copier(monde / rel, cible / rel, info)
        apres = etat(cible)
        if apres.keys() != avant.keys() - {_LOCK}:
            raise ValueError("Copie incomplète.")
        for rel, info in reversed(apres.items()):
            if stat.S_ISDIR(info.mode):
                _synchroniser(cible / rel)
            else:
                _comparer(monde / rel, cible / rel, avant[rel], info)
        _niveau(cible / _LEVEL, apres[_LEVEL])
        _synchroniser(saves)
        if (not verifier() or etat(monde) != avant or etat(cible) != apres
                or shutil.disk_usage(destination).free < _MARGE):
            raise ValueError("Copie de secours non confirmée.")
        # Réserver un nom unique, même si deux copies sont faites la même seconde.
        dossier = Path(mkdtemp(prefix=time.strftime("secours-%Y%m%d-%H%M%S-"), dir=destination))
        saves.rename(dossier / "saves")
        _synchroniser(dossier)
        _synchroniser(destination)
    return dossier
