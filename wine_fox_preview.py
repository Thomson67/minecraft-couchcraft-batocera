"""Vues en pied des modèles Wine Fox, sans fenêtre GTK ni chargement de code du modèle.

Ne reçoit que le JAR ou le cache vérifié de Wine Fox. On lit la géométrie
statique, jamais les animations ou expressions Molang des personnages.
"""
import json
from math import cos, radians, sin


_SIZE = 168
_MARGIN = 6
# Sommets du cube codés x + 2y + 4z. Origine, extrémités des axes u et v.
_FACES = {"north": (2, 3, 0), "east": (3, 7, 1), "south": (7, 6, 5),
          "west": (6, 2, 4), "up": (6, 7, 2), "down": (0, 1, 4)}
# Garder l'expression neutre, sans les accessoires déployés devant le visage
# dans la pose de construction (armes, parapluie, effets magiques, etc.).
_HIDE = {"Expression", "Mask", "bq", "BQ", "emoji", "face_emoji", "eyeemoji2",
         "Eyelid4", "Eyelid5", "ku_ku_yan", "biyan", "ysmGlowmofazhen14",
         "gun", "Elytra", "UmbrellaArm", "witchcap3", "SMAllfox",
         "ysmGlowmofazhenL", "ysmGlowmofazhenR", "mofazhang3", "ak",
         "gan_tan_hao", "wen_hao", "ysmGlowHalo", "HaloRoot",
         "bag", "qunziY", "dress", "ysmGlowEnd_rod"}


def _uv(cube):
    uv = cube["uv"]
    if isinstance(uv, dict):
        return {name: (*item["uv"], *item["uv_size"]) for name, item in uv.items()}
    # Atlas Bedrock à dépliage automatique, les coordonnées sont entières.
    u, v = uv
    w, h, d = (int(s) for s in cube["size"])
    tiles = {"north": (u+d, v+d, w, h), "south": (u+2*d+w, v+d, w, h),
             "east": (u, v+d, d, h), "west": (u+d+w, v+d, d, h),
             "up": (u+d, v, w, d), "down": (u+d+w, v+d, w, -d)}
    if cube.get("mirror"):
        tiles["east"], tiles["west"] = tiles["west"], tiles["east"]
        return {k: (x+dx, y, -dx, dy) for k, (x, y, dx, dy) in tiles.items()}
    return tiles


def _rotate(part, parent):
    if not part.get("rotation"):
        return parent
    px, py, pz = part["pivot"]
    rx, ry, rz = map(radians, part["rotation"])
    cx, cy, cz = cos(rx), cos(ry), cos(rz)
    # Sens des rotations XYZ de l'export Bedrock.
    sx, sy, sz = -sin(rx), sin(ry), -sin(rz)

    def apply(x, y, z):
        x, y, z = x-px, y-py, z-pz
        y, z = cx*y-sx*z, sx*y+cx*z
        x, z = cy*x+sy*z, -sy*x+cy*z
        return parent(px+cz*x-sz*y, py+sz*x+cz*y, pz+z)

    return apply


def _faces(bones):
    # AllBody exclut les décors et la transformation du personnage en renard.
    # Les objets accrochés aux mains sont tous déployés dans la pose de construction.
    names = {b["name"] for b in bones}
    root = "AllBody" if "AllBody" in names else "UpperBody"
    # La variante à neuf queues a la même tenue que la servante.
    # Montrer son éventail de l'autre côté pour les distinguer dans la grille.
    turn = -.20 if "WeiBa" in names else .28
    front = (1-turn*turn)**.5

    def project(x, y, z):
        x, z = front*x+turn*z, front*z-turn*x
        return x, -y-.075*z, z-.075*y

    active = {}
    for bone in bones:
        name, parent = bone["name"], bone.get("parent")
        if name != root and parent not in active:
            continue
        if name == "bone3" and "ak" in names:
            continue  # L'arme de rechange de la Survivante traverse la tête.
        if name == "WeiBa":
            bone = dict(bone, rotation=[24, 0, 0])
        elif name in ("ysmGlowrightwing", "ysmGlowleftwing"):
            # Replier légèrement les ailes pour garder la même échelle que les autres tenues.
            bone = dict(bone, rotation=[0, 55 if name == "ysmGlowrightwing" else -55, 0])
        if parent in ("LeftHand", "RightHand"):
            continue
        if name in _HIDE or name.startswith("Expression_"):
            continue
        if parent == "Mouth" and name not in ("weixiao", "Mouth_smile"):
            continue
        transform = active[name] = _rotate(bone, active.get(parent, project))
        for cube in bone.get("cubes", ()):
            move = _rotate(cube, transform)
            offset = cube.get("inflate", 0)
            x, y, z = (a-offset for a in cube["origin"])
            w, h, d = (s+2*offset for s in cube["size"])
            points = [move(x+w*(i & 1), y+h*((i >> 1) & 1), z+d*(i >> 2)) for i in range(8)]
            for side, tile in _uv(cube).items():
                a, b, c = _FACES[side]
                yield points[a], points[b], points[c], tile


def _frame(bones):
    """Cadrer les faces visibles après rotation, du bout des oreilles aux pieds."""
    faces = []
    xmin = ymin = float("inf")
    xmax = ymax = -float("inf")
    for (x, y, z), (x1, y1, z1), (x2, y2, z2), tile in _faces(bones):
        ax, ay = x1-x, y1-y
        bx, by = x2-x, y2-y
        if ax*by-ay*bx <= 0 or not (tile[2] and tile[3]):
            continue
        # Le quatrième sommet du parallélogramme peut déborder des trois autres.
        xmin, xmax = min(xmin, x, x1, x2, x1+bx), max(xmax, x, x1, x2, x1+bx)
        ymin, ymax = min(ymin, y, y1, y2, y1+by), max(ymax, y, y1, y2, y1+by)
        faces.append((x, y, z, ax, ay, z1-z, bx, by, z2-z, tile))
    if not faces:
        raise ValueError("Aucune face Wine Fox à afficher.")
    scale = (_SIZE-2*_MARGIN) / max(xmax-xmin, ymax-ymin)
    dx, dy = (_SIZE-(xmin+xmax)*scale)/2, (_SIZE-(ymin+ymax)*scale)/2
    for x, y, z, ax, ay, az, bx, by, bz, tile in faces:
        yield x*scale+dx, y*scale+dy, z, ax*scale, ay*scale, az, bx*scale, by*scale, bz, tile


def _paint(geometry, texture):
    """Projection orthographique des faces avec tampon de profondeur par pixel."""
    rgba = texture.get_pixels()
    pixels = memoryview(rgba).cast("I")
    stride = texture.get_rowstride() // 4
    desc = geometry["description"]
    tw, th = texture.get_width(), texture.get_height()
    sx, sy = tw/desc["texture_width"], th/desc["texture_height"]
    depth = [float("inf")] * (_SIZE**2)
    result = bytearray(len(depth)*4)
    output = memoryview(result).cast("I")
    for x, y, z, ax, ay, az, bx, by, bz, (tx, ty, du, dv) in _frame(geometry["bones"]):
        x1, y1, x2, y2 = x+ax, y+ay, x+bx, y+by
        det = ax*by-ay*bx
        if det <= .001:
            continue
        left = max(0, round(min(x, x1, x2, x1+bx)))
        right = min(_SIZE, round(max(x, x1, x2, x1+bx)))
        top = max(0, round(min(y, y1, y2, y1+by)))
        bottom = min(_SIZE, round(max(y, y1, y2, y1+by)))
        if left >= right or top >= bottom:
            continue
        for row in range(top, bottom):
            i = row*_SIZE
            dy = row+.5-y
            for col in range(left, right):
                dx = col+.5-x
                u = (dx*by-dy*bx)/det
                v = (dy*ax-dx*ay)/det
                if not (0 <= u < 1 and 0 <= v < 1):
                    continue
                distance = z+az*u+bz*v
                if distance > depth[i+col]:
                    continue
                px, py = int((tx+du*u)*sx), int((ty+dv*v)*sy)
                if 0 <= px < tw and 0 <= py < th:
                    index = py*stride+px
                    if rgba[4*index+3] >= 128:
                        output[i+col] = pixels[index]
                        depth[i+col] = distance
    return bytes(result)


def render(archive, prefix, target):
    """Produire une vignette PNG depuis le modèle et sa première texture."""
    import gi
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf as Pix, GLib

    player = json.loads(archive.read(prefix+"ysm.json"))["files"]["player"]
    model = json.loads(archive.read(prefix+player["model"]["main"]))["minecraft:geometry"][0]
    texture = player["texture"][0]
    path = texture if isinstance(texture, str) else texture["uv"]
    try:
        loader = Pix.PixbufLoader.new_with_type("png")
        loader.write(archive.read(prefix+path))
        loader.close()
        texture = loader.get_pixbuf()
        if not texture.get_has_alpha():
            texture = texture.add_alpha(False, 0, 0, 0)
        data = GLib.Bytes.new(_paint(model, texture))
        portrait = Pix.Pixbuf.new_from_bytes(data, Pix.Colorspace.RGB, True, 8, _SIZE, _SIZE, 4*_SIZE)
        portrait.savev(str(target), "png", [], [])
    except GLib.Error as exc:
        raise ValueError("Aperçu Wine Fox indisponible.") from exc
