"""Entrées OpenAL de Simple Voice Chat. Seul un test explicite ouvre le micro."""
import ctypes as c
import json
import math
from pathlib import Path
import select
import subprocess
import sys
import time

ALC_CAPTURE_DEVICE_SPECIFIER = 0x310
ALC_CAPTURE_SAMPLES = 0x312
AL_FORMAT_MONO_FLOAT32 = 0x10010
ERRORS = {10: "UNAVAILABLE", 11: "OPEN", 12: "CAPTURE"}


class MicError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _libraries(manager):
    # Même bibliothèque que LWJGL si CLauncher l'a déjà extraite pour Fabric.
    from lancement import fabric_version
    base = manager.base
    versions = base.data_dir(base.ROOT) / "shared/versions"
    try:
        for folder in sorted(versions.glob("fabric-loader-*"), reverse=True):
            if not fabric_version(folder.name, base.VERSION):
                continue
            for name in ("libopenal.so", "libopenal.so.1", "libopenal64.so"):
                path = folder / "natives" / name
                if path.is_file() and path.resolve() == path.absolute():
                    yield str(path.absolute())
    except OSError:
        pass
    yield "libopenal.so.1"
    yield "libopenal.so"


def _library(paths):
    signatures = {
        "alcGetString": (c.c_void_p, c.c_void_p, c.c_int),
        "alcGetError": (c.c_int, c.c_void_p),
        "alcGetIntegerv": (None, c.c_void_p, c.c_int, c.c_int, c.POINTER(c.c_int)),
        "alcCaptureOpenDevice": (c.c_void_p, c.c_char_p, c.c_uint, c.c_int, c.c_int),
        "alcCaptureStart": (None, c.c_void_p),
        "alcCaptureStop": (None, c.c_void_p),
        "alcCaptureSamples": (None, c.c_void_p, c.c_void_p, c.c_int),
        "alcCaptureCloseDevice": (c.c_ubyte, c.c_void_p),
    }
    for path in paths:
        try:
            lib = c.CDLL(path)
            for name, (result, *args) in signatures.items():
                func = getattr(lib, name)
                func.restype, func.argtypes = result, args
            return lib
        except (OSError, AttributeError):
            continue
    raise MicError("UNAVAILABLE")


def _names(lib):
    # ALC retourne une suite de chaînes UTF-8 séparées et terminées par NUL.
    position = lib.alcGetString(None, ALC_CAPTURE_DEVICE_SPECIFIER)
    names = []
    if position:
        for _ in range(256):
            data = c.string_at(position)
            if not data:
                break
            position += len(data) + 1
            try:
                name = data.decode("utf-8")
            except UnicodeDecodeError:
                continue
            if len(name) <= 512 and name.isprintable() and name.strip() and name not in names:
                names.append(name)
    return names


def _capture(lib, name, emit, stop):
    if name and name not in _names(lib):
        raise MicError("OPEN")
    # Même fréquence et format que le mod. Aucun échantillon ne quitte ce processus.
    buffer = (c.c_float * 9600)()
    device = lib.alcCaptureOpenDevice(name.encode() if name else None, 48000, AL_FORMAT_MONO_FLOAT32, len(buffer))
    if not device:
        raise MicError("OPEN")
    try:
        lib.alcCaptureStart(device)
        if lib.alcGetError(device):
            raise MicError("OPEN")
        received = False
        end = time.monotonic() + 5
        while time.monotonic() < end:
            if stop():
                return
            available = c.c_int()
            lib.alcGetIntegerv(device, ALC_CAPTURE_SAMPLES, 1, c.byref(available))
            size = min(available.value, len(buffer))
            if lib.alcGetError(device) or size < 0:
                raise MicError("CAPTURE")
            if size:
                lib.alcCaptureSamples(device, buffer, size)
                if lib.alcGetError(device):
                    raise MicError("CAPTURE")
                peak = max(map(abs, buffer[:size]))
                emit(20 * math.log10(min(1., max(1e-5, peak))))
                received = True
        if not received:
            raise MicError("CAPTURE")
    finally:
        lib.alcCaptureStop(device)
        lib.alcCaptureCloseDevice(device)


def _command(manager, *args):
    return [sys.executable, "-I", "-u", str(Path(__file__).resolve()),
            json.dumps(list(_libraries(manager))), *args]


def devices(manager):
    """Noms exacts des entrées proposées par le mod. Le choix par défaut reste possible."""
    try:
        output = subprocess.check_output(_command(manager, "list"), stdin=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL, timeout=3)
        return json.loads(output)
    except (OSError, ValueError, subprocess.SubprocessError):
        return []


def test(manager, name, on_level, cancel_event):
    """Depuis un fil de travail, fournir les crêtes en dBFS pendant cinq secondes."""
    if cancel_event.is_set():
        return
    try:
        proc = subprocess.Popen(_command(manager, "test", json.dumps(name)), stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0)
    except OSError:
        raise MicError("UNAVAILABLE") from None
    # Le pilote peut se bloquer pendant l'ouverture ou la fermeture. Isoler aussi
    # la capture de GTK et fermer l'entrée standard si le joueur quitte l'écran.
    try:
        deadline = time.monotonic() + 8
        while not cancel_event.is_set():
            if time.monotonic() >= deadline:
                raise MicError("CAPTURE")
            if not select.select([proc.stdout], [], [], .08)[0]:
                continue
            data = proc.stdout.read(1)
            if not data:
                try:
                    code = proc.wait(timeout=.5)
                except subprocess.TimeoutExpired:
                    raise MicError("CAPTURE") from None
                if code:
                    raise MicError(ERRORS.get(code, "CAPTURE"))
                return
            if data[0] <= 100 and not cancel_event.is_set():
                on_level(-float(data[0]))
    finally:
        proc.stdin.close()
        proc.stdout.close()
        try:
            proc.wait(timeout=.35)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


if __name__ == "__main__":
    try:
        audio = _library(json.loads(sys.argv[1]))
        if sys.argv[2] == "list":
            print(json.dumps(_names(audio)))
        elif sys.argv[2] == "test":
            # Une seule grandeur par mesure, codée sur un octet.
            _capture(audio, json.loads(sys.argv[3]), lambda db: sys.stdout.buffer.write(bytes([-round(db)])),
                     lambda: bool(select.select([sys.stdin], [], [], .1)[0]))
    except MicError as error:
        sys.exit(next(number for number, name in ERRORS.items() if name == error.code))
