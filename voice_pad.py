"""Raccourci vocal Batocera. Lecture des manettes sans capture ni injection de touches."""
from contextlib import suppress
import importlib.util
import os
from pathlib import Path
import re
import signal
import stat
import sys
import tempfile
import time
from xml.etree import ElementTree

BUTTONS = {"l3": "BTN_THUMBL", "r3": "BTN_THUMBR", "l2": "BTN_TL2", "r2": "BTN_TR2"}
TRIGGERS = {"l2": ("ABS_Z", "ABS_BRAKE"), "r2": ("ABS_RZ", "ABS_GAS")}
MAIN_CLASSES = {b"net.fabricmc.loader.impl.launch.knot.KnotClient", b"net.minecraft.client.main.Main",
               b"fr.couchcraft.session.Launch"}


def _helper(path):
    spec = importlib.util.spec_from_file_location("minecraft_input", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _configure(helper, pad, shortcut):
    # La configuration EmulationStation prime. DualSense et Xbox ont aussi des
    # codes Linux standard, notamment les gâchettes analogiques.
    mapping = pad.mapping.copy()
    codes = pad.e
    capabilities = pad.device.capabilities(absinfo=False)
    keys = capabilities.get(codes.EV_KEY, ())
    axes = capabilities.get(codes.EV_ABS, ())
    for name, button in (("start", "BTN_START"), ("select", "BTN_SELECT"),
                         ("pagedown", "BTN_TR"), ("hotkey", "BTN_MODE"), (shortcut, BUTTONS[shortcut])):
        code = getattr(codes, button, None)
        if code in keys:
            mapping.setdefault(name, ("button", code, 1))
    if "select" in mapping:
        mapping.setdefault("hotkey", mapping["select"])
    for axis in TRIGGERS.get(shortcut, ()):
        code = getattr(codes, axis, None)
        if code in axes:
            mapping.setdefault(shortcut, ("axis", code, 1))
    configured = helper.Controller(pad.device, mapping, codes, mouse=True)
    # Ni le même bouton utilisé deux fois, ni un raccourci de sortie ou du clavier.
    reserved = (mapping.get("hotkey"), mapping.get("start"), mapping.get(configured.shortcut))
    if mapping.get(shortcut) in reserved:
        configured.mapping.pop(shortcut, None)
    configured.voice_blocked = {"hotkey", shortcut} <= configured.held
    return configured


def _game_focused(focus):
    window, pid = focus.focused()
    if not window or not focus.has_launcher_ancestor(pid):
        return False
    try:
        args = Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")
        return bool(MAIN_CLASSES.intersection(args[1:]))
    except OSError:
        return False


class Shortcut:
    def __init__(self, folder, shortcut, activation):
        self.chord = {"hotkey", shortcut}
        self.ptt = activation == "PTT"
        self.marker = folder / ("ptt" if self.ptt else "toggle")
        self.pressed = False
        self.last = 0.

    def tick(self, pads, focus, now):
        candidates = []
        for path, pad in list(pads.items()):
            try:
                actions = pad.poll(now)
            except OSError:
                pads.pop(path)
                pad.device.close()
                continue
            if not self.chord <= pad.held:
                pad.voice_blocked = False
            elif ({"exit", "toggle"}.intersection(actions)
                  or "start" in pad.held or pad.shortcut in pad.held):
                pad.voice_blocked = True
            elif not pad.voice_blocked:
                candidates.append(pad)

        # Ne pas réarmer une combinaison déjà maintenue en revenant dans le jeu.
        if candidates and not _game_focused(focus):
            for pad in candidates:
                pad.voice_blocked = True
            candidates.clear()
        if self.ptt:
            if candidates and (not self.pressed or now - self.last >= .075):
                try:
                    os.utime(self.marker, follow_symlinks=False)
                except FileNotFoundError:
                    self.marker.touch(mode=0o600, exist_ok=False)
                self.last = now
            elif self.pressed and not candidates:
                self.marker.unlink(missing_ok=True)
        elif candidates and not self.pressed:
            # Java consomme le fichier. Maintenir le bouton ne répète pas la commande.
            with suppress(FileExistsError):
                self.marker.touch(mode=0o600, exist_ok=False)
            self.last = now
        elif self.marker.exists() and (not pads or now - self.last > .5 or not _game_focused(focus)):
            self.marker.unlink(missing_ok=True)
        self.pressed = bool(candidates)


def _watch(launcher, helper, control, shortcut):
    import evdev

    focus = helper.Focus(launcher)
    pads = {}
    refresh = 0.
    try:
        while os.getppid() == launcher:
            now = time.monotonic()
            control.tick(pads, focus, now)
            if now >= refresh:
                new = {}
                helper.discover(new, evdev, mouse=True, device_paths=set(evdev.list_devices()) - pads.keys())
                for path, pad in new.items():
                    try:
                        pads[path] = _configure(helper, pad, shortcut)
                    except (OSError, ValueError):
                        pad.device.close()
                refresh = now + 1.
            time.sleep(.02)
    finally:
        for pad in pads.values():
            pad.device.close()
        focus.close()


def _private(folder):
    if (folder.parent != Path(tempfile.gettempdir())
            or not re.fullmatch(r"couchcraft-voice-[a-zA-Z0-9_-]+", folder.name)):
        return None
    try:
        attrs = folder.lstat()
    except OSError:
        return None
    if stat.S_ISDIR(attrs.st_mode) and attrs.st_uid == os.geteuid() and stat.S_IMODE(attrs.st_mode) == 0o700:
        return attrs.st_dev, attrs.st_ino


def _cleanup(folder, identity):
    # Ne retirer que nos marqueurs et seulement dans le répertoire initial.
    if identity and _private(folder) == identity:
        for name in ("ptt", "toggle"):
            (folder / name).unlink(missing_ok=True)
        with suppress(OSError):
            folder.rmdir()


def main(helper_path, launcher):
    folder = Path(os.environ["COUCHCRAFT_VOICE_DIR"])
    identity = _private(folder)
    if not identity:
        return
    shortcut = os.environ.get("COUCHCRAFT_VOICE_SHORTCUT")
    activation = os.environ.get("COUCHCRAFT_VOICE_ACTIVATION")
    try:
        if shortcut in BUTTONS and activation in ("PTT", "VOICE"):
            _watch(launcher, _helper(helper_path), Shortcut(folder, shortcut, activation), shortcut)
    except (ImportError, OSError, RuntimeError, ValueError, ElementTree.ParseError) as error:
        print(f"Raccourci vocal indisponible · {error}", file=sys.stderr)
    finally:
        if _private(folder) == identity:
            (folder / "ptt").unlink(missing_ok=True)
            (folder / "toggle").unlink(missing_ok=True)
        # Sans manette ou raccourci, les marqueurs VoxLink restent nécessaires au jeu.
        while os.getppid() == launcher:
            time.sleep(.2)
        _cleanup(folder, identity)


if __name__ == "__main__":
    def stop(*_):
        raise SystemExit

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    main(sys.argv[1], int(sys.argv[2]))
