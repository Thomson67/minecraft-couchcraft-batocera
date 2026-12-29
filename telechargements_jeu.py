"""Cache partagé des dépendances du jeu. Aucun compte, proxy ou suivi de redirection."""
from contextlib import contextmanager, suppress
import errno
import hashlib
from http.client import HTTPException, HTTPSConnection
from io import BytesIO
import os
from pathlib import Path
import re
import stat
from threading import Event, Lock
from time import monotonic
from urllib.parse import urlsplit
from uuid import uuid4


HOSTS = frozenset({
    "piston-meta.mojang.com", "piston-data.mojang.com", "resources.download.minecraft.net",
    "libraries.minecraft.net", "meta.fabricmc.net", "maven.fabricmc.net",
})
CHUNK = 128 * 1024


def _source(url, limit):
    if (type(limit) is not int or limit <= 0 or not isinstance(url, str)
            or not re.fullmatch(r"[!-~]{1,2048}", url)):
        raise ValueError("Paramètres de téléchargement incorrects.")
    parts = urlsplit(url)
    if (parts.scheme != "https" or parts.netloc not in HOSTS or parts.query or parts.fragment
            or not parts.path.startswith("/") or parts.path.startswith("//") or "\\" in parts.path):
        raise ValueError("Source de téléchargement inconnue.")
    return parts.netloc, parts.path


@contextmanager
def _folder(root, relative):
    # Les opérations sur les enfants restent attachées au dossier ouvert,
    # même quand plusieurs téléchargements créent le même sous-dossier.
    flags = os.O_DIRECTORY | os.O_NOFOLLOW
    folder = os.open(root, flags)
    try:
        for name in relative.parts:
            with suppress(FileExistsError):
                os.mkdir(name, dir_fd=folder)
            child = os.open(name, flags, dir_fd=folder)
            os.close(folder)
            folder = child
        yield folder
    finally:
        os.close(folder)


class Cache:
    def __init__(self, root, cancel=None):
        self.root = Path(root)
        if not self.root.is_absolute() or self.root.resolve() != self.root:
            raise ValueError("Chemin de cache inattendu.")
        self.root.mkdir(parents=True, exist_ok=True)
        self.cancel = cancel if cancel is not None else Event()
        self._idle = {}
        self._lock = Lock()

    def close(self):
        with self._lock:
            for connections in self._idle.values():
                for connection in connections:
                    connection.close()
            self._idle.clear()

    def _check(self):
        if self.cancel.is_set():
            raise InterruptedError("Téléchargement annulé.")

    def _download(self, source, output, limit, size=None):
        host, path = source
        deadline = monotonic() + 180
        for attempt in range(3):
            self._check()
            output.seek(0)
            output.truncate()
            with self._lock:
                pool = self._idle.setdefault(host, [])
                connection = pool.pop() if pool else None
            try:
                if connection is None:
                    connection = HTTPSConnection(host, timeout=12)
                connection.request("GET", path, headers={"User-Agent": "Minecraft-Couchcraft-Batocera"})
                with connection.getresponse() as response:
                    if response.status in (408, 429, 500, 502, 503, 504):
                        raise ConnectionError
                    if response.status != 200:
                        raise ValueError(f"Téléchargement refusé · {host} (HTTP {response.status})")
                    length = response.getheader("Content-Length")
                    if length is not None and (not length.isdecimal() or int(length) > limit
                                               or size is not None and int(length) != size):
                        raise ValueError("Taille de téléchargement incorrecte.")
                    count = 0
                    while True:
                        self._check()
                        if monotonic() >= deadline:
                            raise ValueError("Délai de téléchargement dépassé.")
                        block = response.read1(min(CHUNK, limit - count + 1))
                        self._check()
                        if not block:
                            break
                        count += len(block)
                        if count > limit:
                            raise ValueError("Téléchargement trop volumineux.")
                        output.write(block)
                    if length is not None and count != int(length):
                        raise ConnectionError
                    if size is not None and count != size:
                        raise ValueError("Taille de téléchargement incorrecte.")
                # Ne remettre en circulation que les connexions entièrement lues.
                with self._lock:
                    self._idle.setdefault(host, []).append(connection)
                connection = None
                return
            except InterruptedError:
                raise
            except (HTTPException, OSError) as exc:
                if isinstance(exc, OSError) and (exc.filename or exc.errno in
                                                (errno.ENOSPC, errno.EDQUOT, errno.EROFS, errno.EIO)):
                    raise
                if attempt == 2 or monotonic() >= deadline:
                    raise ValueError(f"Téléchargement impossible · {host}") from None
            finally:
                if connection is not None:
                    connection.close()
            self.cancel.wait(0.5 * (attempt + 1))

    def read(self, url, limit=4194304):
        output = BytesIO()
        self._download(_source(url, limit), output, limit)
        return output.getvalue()

    def _matches(self, stream, hashes, limit, size):
        stream.seek(0)
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Fichier de cache inattendu.")
        if info.st_size > limit or size is not None and info.st_size != size:
            return False
        checks = {name: hashlib.new(name) for name in hashes}
        for block in iter(lambda: stream.read(CHUNK), b""):
            self._check()
            for digest in checks.values():
                digest.update(block)
        return all(checks[name].hexdigest() == value.lower() for name, value in hashes.items())

    def ensure(self, path, url, sha1=None, size=None, *, sha256=None, limit=134217728):
        self._check()
        source = _source(url, limit)
        path = Path(path)
        relative = path.relative_to(self.root)
        hashes = {k: v for k, v in (("sha1", sha1), ("sha256", sha256)) if v is not None}
        if (not relative.parts or ".." in relative.parts or not hashes
                or size is not None and (type(size) is not int or not 0 <= size <= limit)):
            raise ValueError("Dépendance incorrecte.")
        for name, value in hashes.items():
            if (not isinstance(value, str) or len(value) != 2 * hashlib.new(name).digest_size
                    or not re.fullmatch("[a-fA-F0-9]+", value)):
                raise ValueError("Empreinte de dépendance incorrecte.")
        with _folder(self.root, relative.parent) as folder:
            try:
                current = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
            except FileNotFoundError:
                pass
            else:
                with os.fdopen(current, "rb") as stream:
                    if self._matches(stream, hashes, limit, size):
                        return path
            staged = ".jeu-" + uuid4().hex
            fd = os.open(staged, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644, dir_fd=folder)
            try:
                with os.fdopen(fd, "w+b") as output:
                    self._download(source, output, limit if size is None else size, size)
                    if not self._matches(output, hashes, limit, size):
                        raise ValueError("Empreinte de dépendance incorrecte.")
                self._check()
                os.replace(staged, path.name, src_dir_fd=folder, dst_dir_fd=folder)
            finally:
                with suppress(FileNotFoundError):
                    os.unlink(staged, dir_fd=folder)
        return path
