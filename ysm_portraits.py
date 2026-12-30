"""Vues de face YSM affichées à la demande dans le vestiaire, hors du fil GTK."""
from http.client import HTTPSConnection, HTTPException
from pathlib import Path
from tempfile import TemporaryDirectory

# Les identifiants désignent les variantes de la collection, y compris Teio Classic 256.
FRONTS = {
    "bonus-escanor": "mbb3a2868",
    "bonus-changli": "md01bd94c",
    "bonus-wukong": "m54df33fa",
    "bonus-teio": "mad9bbb74",
}
LIMIT = 2 * 1024**2


def _download(model):
    conn = HTTPSConnection("ysm.9minecraft.net", timeout=5)
    try:
        conn.request("GET", f"/img/m/{model}/front.webp",
                     headers={"Accept": "image/webp,image/png,image/jpeg", "User-Agent": "Couchcraft-Batocera/1.0"})
        with conn.getresponse() as response:
            if response.status != 200 or response.headers.get_content_type() not in (
                    "image/webp", "image/png", "image/jpeg"):
                raise ValueError("Aperçu indisponible")
            data = response.read(LIMIT + 1)
            if not data or len(data) > LIMIT or response.length:
                raise ValueError("Taille de portrait incorrecte")
            return data
    finally:
        conn.close()


def _webp(data):
    # Le chargeur WebP est facultatif dans GdkPixbuf. Utiliser le décodeur
    # système avec un tampon borné, même si GTK ne connaît que PNG et JPEG.
    import ctypes as c
    from gi.repository import GdkPixbuf as Pix, GLib
    lib = c.CDLL("libwebp.so.7")
    info = lib.WebPGetInfo
    info.argtypes = [c.c_char_p, c.c_size_t, c.POINTER(c.c_int), c.POINTER(c.c_int)]
    info.restype = c.c_int
    width, height = c.c_int(), c.c_int()
    if not info(data, len(data), c.byref(width), c.byref(height)):
        raise ValueError("WebP illisible")
    w, h = width.value, height.value
    if not (0 < w <= 1024 and 0 < h <= 1024):
        raise ValueError("Dimensions WebP incorrectes")
    rgba = c.create_string_buffer(4 * w * h)
    decode = lib.WebPDecodeRGBAInto
    decode.argtypes = [c.c_char_p, c.c_size_t, c.c_void_p, c.c_size_t, c.c_int]
    decode.restype = c.c_void_p
    if not decode(data, len(data), rgba, len(rgba), 4 * w):
        raise ValueError("Portrait WebP incomplet")
    return Pix.Pixbuf.new_from_bytes(GLib.Bytes.new(rgba.raw), Pix.Colorspace.RGB, True, 8, w, h, w * 4)


def _decode(data, tmp):
    from gi.repository import GdkPixbuf as Pix
    webp = data.startswith(b"RIFF") and data[8:12] == b"WEBP"
    if webp:
        try:
            return _webp(data)
        except (OSError, AttributeError):
            pass  # Une autre version de libwebp peut être prise en charge par GTK.
    if not webp and not data.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")):
        raise ValueError("Format de portrait inattendu")
    path = tmp / "source"
    path.write_bytes(data)
    fmt, w, h = Pix.Pixbuf.get_file_info(str(path))
    if not fmt or fmt.get_name() not in ("jpeg", "png", "webp") or not (0 < w <= 1024 and 0 < h <= 1024):
        raise ValueError("Portrait non reconnu")
    return Pix.Pixbuf.new_from_file(str(path))


def load(root, key):
    """Ne publier dans le cache qu'une image décodée. L'emblème reste utilisable en cas d'échec."""
    from catalogue import directory
    from gi.repository import GdkPixbuf as Pix, GLib
    model = FRONTS[key]
    try:
        folder = directory(directory(directory(root / "vestiaire") / "cache") / "ysm")
        path = folder / (model + ".png")
        if path.is_symlink() or (path.exists() and not path.is_file()):
            return None
        if path.is_file() and 0 < path.stat().st_size <= 4 * 1024**2:
            try:
                fmt, w, h = Pix.Pixbuf.get_file_info(str(path))
                if fmt and fmt.get_name() == "png" and 0 < w <= 1024 and 0 < h <= 1024:
                    Pix.Pixbuf.new_from_file_at_scale(str(path), 64, 64, True)
                    return path
            except GLib.Error:
                pass
        data = _download(model)
        with TemporaryDirectory(dir=folder) as work:
            tmp = Path(work)
            pix = _decode(data, tmp)
            staged = tmp / "portrait.png"
            pix.savev(str(staged), "png", [], [])
            staged.replace(path)
        return path
    except (OSError, HTTPException, ValueError, GLib.Error):
        return None
