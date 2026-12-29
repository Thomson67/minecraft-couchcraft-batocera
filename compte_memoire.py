"""Caches privés du lanceur. Le mode durable nécessite les attributs trusted de Linux."""
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import stat
import subprocess
from uuid import uuid4

import microsoft_auth as auth


JAR = Path(__file__).with_name("couchcraft-memory.jar")
JAR_SHA = "913a8aa8340954b4ab7256d4a88abc3cd73903bc5fbb5a9062dce9010d161c6e"
KEY_ATTR = "trusted.couchcraft.microsoft.v1"
LIMIT = 65536
OVERHEAD = 12 + 16  # nonce et tag GCM
DEVICE_DIR = ".compte-microsoft"
DEVICE_FILE = "compte.bin"


def _private(fd, directory):
    s = os.fstat(fd)
    if (s.st_uid != os.getuid() or stat.S_IMODE(s.st_mode) != (0o700 if directory else 0o600)
            or not (stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode) and s.st_nlink == 1)):
        raise OSError("storage")


def _crypt(java, action, key, data):
    if (len(key) != 32 or JAR.is_symlink() or not JAR.is_file()
            or hashlib.sha256(JAR.read_bytes()).hexdigest() != JAR_SHA):
        raise OSError("storage")
    # Aucune option JVM du jeu ni agent tiers. Données et clé ne passent que par les tubes.
    result = subprocess.run([str(java), "-Xmx32m", "-XX:-UsePerfData", "-cp", str(JAR),
                             "fr.couchcraft.memory.Vault", action],
                            cwd="/", env={"LANG": "C"}, input=key + data, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, timeout=8)
    expected = len(data) + (OVERHEAD if action == "seal" else -OVERHEAD)
    if result.returncode or expected <= 0 or len(result.stdout) != expected:
        raise OSError("storage")
    return result.stdout


class Cache:
    """Un seul fichier par durée. Une nouvelle clé à chaque écriture durable."""

    def __init__(self, path, java=None):
        self.path = path
        self.java = java
        self.error = "device_storage" if java else "storage"

    @contextmanager
    def _folder(self, create=False):
        folder = self.path.parent
        try:
            if create:
                folder.mkdir(mode=0o700, exist_ok=True)
            try:
                fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            except FileNotFoundError:
                if create:
                    raise
                yield None
                return
            try:
                # Un support qui ignore 0700 peut laisser un répertoire vide
                # après le test. Il ne doit pas bloquer les durées temporaires.
                if not create:
                    try:
                        os.stat(self.path.name, dir_fd=fd, follow_symlinks=False)
                    except FileNotFoundError:
                        yield None
                        return
                _private(fd, True)
                yield fd
            finally:
                os.close(fd)
        except (OSError, AttributeError, subprocess.SubprocessError):
            raise auth.AuthError(self.error) from None

    def read(self):
        with self._folder() as folder:
            if folder is None:
                return None
            try:
                fd = os.open(self.path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
            except FileNotFoundError:
                return None
            with os.fdopen(fd, "rb") as stream:
                _private(fd, False)
                data = stream.read(LIMIT + OVERHEAD + 1)
                if self.java:
                    if not OVERHEAD < len(data) <= LIMIT + OVERHEAD:
                        raise OSError("storage")
                    data = _crypt(self.java, "open", os.getxattr(fd, KEY_ATTR), data)
                if not 1 <= len(data) <= LIMIT:
                    raise OSError("storage")
                return data

    def write(self, data, *, probe=False):
        if not 1 <= len(data) <= LIMIT:
            raise auth.AuthError(self.error)
        with self._folder(create=True) as folder:
            os.fsync(folder)
            name = ".tmp-" + uuid4().hex
            fd = os.open(name, os.O_CREAT | os.O_EXCL | os.O_RDWR | os.O_NOFOLLOW, 0o600, dir_fd=folder)
            try:
                with os.fdopen(fd, "w+b") as output:
                    _private(fd, False)
                    if self.java:
                        # L'attribut réservé à l'administrateur suit le même inode
                        # lors du remplacement atomique. Aucune clé dans le flux du fichier.
                        key = os.urandom(32)
                        os.setxattr(fd, KEY_ATTR, key, os.XATTR_CREATE)
                        if os.getxattr(fd, KEY_ATTR) != key:
                            raise OSError("storage")
                        payload = _crypt(self.java, "seal", key, data)
                    else:
                        payload = data
                    output.write(payload)
                    output.flush()
                    os.fsync(fd)
                    if probe:
                        output.seek(0)
                        if _crypt(self.java, "open", os.getxattr(fd, KEY_ATTR), output.read(LIMIT + OVERHEAD + 1)) != data:
                            raise OSError("storage")
                        return
                os.replace(name, self.path.name, src_dir_fd=folder, dst_dir_fd=folder)
                os.fsync(folder)
            finally:
                try:
                    os.unlink(name, dir_fd=folder)
                except FileNotFoundError:
                    pass

    def clear(self):
        with self._folder() as folder:
            if folder is not None:
                try:
                    os.unlink(self.path.name, dir_fd=folder)
                except FileNotFoundError:
                    return
                os.fsync(folder)
