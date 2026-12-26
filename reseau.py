"""Choix de partage LAN et identité de l'invité de ce PC, tous modes confondus."""
import ipaddress
import json
import os
from pathlib import Path
import secrets
import socket
import struct
import subprocess

import lancement

FIXED = Path(__file__).with_name("couchcraft-lan-fixed.jar")
FIXED_SHA = "dfcf40dca1094facc493d596c29a1b4d3035e5a922741ce2fa9cc0c8e88cb8b7"


def _original(manager):
    return manager.storage / "mods" / manager.base.LAN_MOD


def valid_port(value):
    return type(value) is int and (value == 0 or 1024 <= value <= 65535)


def _valid(values):
    return (isinstance(values, dict) and set(values) == {"enabled", "port", "nickname"}
            and type(values["enabled"]) is bool and valid_port(values["port"])
            and lancement.valid_guest_name(values["nickname"]))


def settings(manager):
    """Sur la première installation, respecter aussi un choix manuel .jar.disabled."""
    path = manager.folder / "reseau.json"
    if not os.path.lexists(path):
        jar = _original(manager)
        active = jar.is_file() and not jar.is_symlink() and not os.path.lexists(jar.with_suffix(".jar.disabled"))
        return dict(enabled=active, port=0, nickname=None)
    try:
        if path.is_file() and not path.is_symlink() and path.stat().st_size <= 1024:
            values = json.loads(path.read_text(encoding="utf-8"))
            if _valid(values):
                return values
    except (OSError, ValueError, RecursionError):
        pass
    # Une préférence illisible ne doit jamais rouvrir le monde au réseau.
    return dict(enabled=False, port=0, nickname=None)


def guest_name(manager, key):
    saved = settings(manager)["nickname"]
    if saved:
        return saved
    # Préserver les pseudos personnalisés des mondes existants. Sur deux
    # installations neuves, le nom de l'hôte est généralement Joueur1.
    try:
        local = manager.wardrobe.nickname(key)
    except (OSError, ValueError, AttributeError):
        local = None
    if lancement.valid_guest_name(local) and local.lower() != "joueur1":
        return local
    return "Invite_" + secrets.token_hex(3).upper()


def save(manager, values):
    path = manager.folder / "reseau.json"
    if not _valid(values) or path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("Réglages réseau incorrects.")
    if values["enabled"]:
        extension(manager, values)
    manager.base.write_atomic(path, (json.dumps(values, sort_keys=True) + "\n").encode("ascii"))


def save_guest_name(manager, name):
    values = settings(manager)
    if values["nickname"] != name:
        save(manager, dict(values, nickname=name))


def extension(manager, values=None):
    """Aucun renommage de JAR. La session reçoit au plus une extension LAN."""
    if values is None:
        values = settings(manager)
    if not values["enabled"]:
        return None
    jar = _original(manager)
    if not os.path.lexists(jar):
        jar = jar.with_suffix(".jar.disabled")
    if (jar.is_symlink() or not jar.is_file()
            or manager.base.digest(jar, "sha256") != manager.base.ASSETS["lan"][2]):
        raise ValueError("Extension LAN absente ou incorrecte.")
    if not values["port"]:
        return jar
    if FIXED.is_symlink() or not FIXED.is_file() or manager.base.digest(FIXED, "sha256") != FIXED_SHA:
        raise ValueError("Extension LAN à port fixe absente ou incorrecte.")
    return FIXED


def needs_session(manager):
    """Isoler aussi le jeu classique si le partage diffère du dossier mods permanent."""
    jar = _original(manager)
    return extension(manager) != (jar if os.path.lexists(jar) else None)


def configure(manager, env):
    env.pop("COUCHCRAFT_LAN_PORT", None)
    values = settings(manager)
    if values["enabled"] and values["port"]:
        env["COUCHCRAFT_LAN_PORT"] = str(values["port"])


def local_addresses():
    """IPv4 des interfaces locales actives, sans requête vers une machine distante."""
    addresses = []
    try:
        import fcntl
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            for _, name in socket.if_nameindex():
                request = struct.pack("256s", os.fsencode(name)[:15])
                try:
                    flags = struct.unpack_from("H", fcntl.ioctl(sock, 0x8913, request), 16)[0]
                    if not flags & 1 or flags & 8:  # interface arrêtée ou boucle locale
                        continue
                    data = fcntl.ioctl(sock, 0x8915, request)
                    addresses.append(socket.inet_ntoa(data[20:24]))
                except OSError:
                    continue
    except (ImportError, OSError):
        pass
    if not addresses:
        try:
            addresses = subprocess.check_output(["hostname", "-I"], timeout=1, text=True,
                                                stderr=subprocess.DEVNULL).split()
        except (OSError, subprocess.SubprocessError):
            return []
    result = []
    for address in addresses:
        try:
            ip = ipaddress.IPv4Address(address)
        except ValueError:
            continue
        if not (ip.is_loopback or ip.is_unspecified or ip.is_multicast or ip.is_reserved) and address not in result:
            result.append(address)
    return result
