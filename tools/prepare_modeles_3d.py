"""Construit les quatre avatars originaux du vestiaire et leurs vues en pied.

Développement seulement (NumPy, Pillow). Les fichiers générés sont livrés au
lanceur. Aucune dépendance de rendu ni connexion n'est requise sur Batocera.
Les noms et les pivots respectent le squelette animé de Better Player Model.
Les séquences de mouvement sont celles du mod, via ModelAssemblyFactory.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "modeles-3d"
# Tissu, ombre, revers, accent, gemme, peau, cheveux, iris.
STYLES = {
    "chevalier": ("Chevalier", "536993", "27334e", "a7c7df", "be2741", "70fdff", "bc8256", "341f1c", "24304a"),
    "rodeuse": ("Rôdeuse", "23755a", "123942", "53a665", "e38e37", "adffbb", "f7bc91", "af4224", "0e6555"),
    "mage": ("Mage", "583b8f", "25204f", "9860c2", "1f92a4", "85fff9", "ba7657", "e4e6f4", "69fdfd"),
    "explorateur": ("Explorateur", "c57134", "5a2d24", "e3af5b", "0d7792", "59ecff", "b86a43", "342028", "482115"),
}
GOLD, LIGHT, LEATHER, BOOT, INK = "e9ad45", "ffe192", "88472e", "462b2c", "161625"
FACES = ("north", "south", "west", "east", "up", "down")
SIDES = ((-1, "Right"), (1, "Left"))


def vec(values):
    return [round(x, 4) for x in values]


class Avatar:
    def __init__(self, key):
        self.key = key
        self.name, self.cloth, self.dark, self.edge, self.accent, self.gem, self.skin, self.hair, self.iris = STYLES[key]
        self.colors = []
        self.bones = {}
        self.arms = {}

    def bone(self, name, parent, x, y, z=0):
        self.bones[name] = dict(name=name, pivot=[x, y, z])
        if parent:
            self.bones[name]["parent"] = parent

    def box(self, bone, color, x, y, z, w, h, d, *, rx=0, ry=0, rz=0):
        # Un pavé par matériau dans l'atlas, avec une marge de filtrage.
        if color not in self.colors:
            self.colors.append(color)
        i = self.colors.index(color)
        tile = dict(uv=[i % 8 * 16 + 1, i // 8 * 16 + 1], uv_size=[14, 14])
        cube = dict(origin=vec((x-w/2, y-h/2, z-d/2)), size=vec((w, h, d)),
                    uv=dict.fromkeys(FACES, tile))
        if rx or ry or rz:
            cube.update(pivot=[x, y, z], rotation=[rx, ry, rz])
        self.bones[bone].setdefault("cubes", []).append(cube)

    def skeleton(self):
        b = self.bone
        b("Root", None, 0, 0)
        b("MAllBody", "Root", 0, 20.65)
        b("AllBody", "MAllBody", 0, 20.65)
        b("UpBody", "AllBody", 0, 20.65)
        b("UpperBody", "UpBody", 0, 20.65)
        b("AllHead", "UpperBody", 0, 32.425)
        b("MHead", "AllHead", 0, 33.05)
        b("Head", "MHead", 0, 33.05)
        b("Arm", "UpperBody", 0, 31.275)
        b("DownBody", "AllBody", 0, 20.65)
        b("Leg", "DownBody", 0, 21.15)
        b("ElytraLocator", "UpperBody", 0, 31.65, 2)
        b("BackpackLocator", "UpperBody", 0, 30, 2)
        b("molang", "Root", 0, 0)
        for side, label in SIDES:
            b(label+"ShoulderLocator", "Head", side*3, 42.8)
            b(label+"Arm", "Arm", side*3.4, 31.025)
            b(label+"ForeArm", label+"Arm", side*4.125, 25.075)
            b(label+"Hand", label+"ForeArm", side*4.125, 19.575)
            b(label+"HandLocator", label+"Hand", side*4.125, 19.575)
            b(label+"Leg", "Leg", side*2.15, 21.15)
            b(label+"LowerLeg", label+"Leg", side*2.05, 11.7)
            b(label+"Foot", label+"LowerLeg", side*2.05, 2.5)

    def outfit(self):
        box = self.box
        knight = self.key == "chevalier"
        coat = self.key in ("chevalier", "mage")
        top = "UpperBody"
        box(top, self.dark, 0, 25, 0, 6.35, 10.1, 4.12)
        box(top, self.cloth, 0, 28.83, 0, 7.25, 5.85, 4.48)
        box(top, self.skin, 0, 32, 0, 3.8, 3.5, 3.06)
        box(top, self.cloth, 0, 24.9, 0, 6.6, 2.94, 4.32)
        # Baudrier, ceinturon et boucle sertie.
        box(top, LEATHER, .15, 27.1, -2.37, 1.21, 10, .45, rz=39)
        box(top, GOLD, .15, 27.1, -2.62, .78, 1.7, .16, rz=39)
        box(top, BOOT, 0, 22.54, 0, 7.42, 1.92, 4.96)
        box(top, GOLD, 0, 22.54, -2.61, 2.15, 1.75, .53)
        box(top, self.dark, 0, 22.54, -2.94, 1.35, 1.01, .25)
        box(top, self.gem, 0, 22.54, -3.1, .53, .53, .19, rz=45)
        for side, label in SIDES:
            x = side*2.05
            leg, shin, foot = label+"Leg", label+"LowerLeg", label+"Foot"
            box(leg, self.dark, x, 16.4, 0, 3.72, 10.8, 3.85)
            if coat:
                skirt = 8.5 if knight else 11
                box(leg, self.cloth, x, 21.69-skirt/2, 0, 4.03, skirt, 4.96)
                box(leg, self.accent, x, 21.76-skirt/2, -2.55, 2.27, skirt-.3, .26)
                box(leg, GOLD, x, 22.12-skirt, 0, 4.08, .54, 5.14)
            else:
                box(leg, self.cloth, x, 19.85, 0, 3.93, 3.5, 4.4)
                box(leg, LEATHER, x, 15.62, 0, 3.91, 1.05, 4.02)
                box(leg, GOLD, x*1.52, 15.62, -2, .75, .7, .46)
            box(shin, BOOT, x, 7.29, .02, 3.42, 10.61, 3.58)
            box(shin, self.edge if knight else LEATHER, x, 7.3, -1.65, 2.71, 7.6, .76)
            box(shin, self.dark, x, 10.64, 0, 3.86, 2.2, 4.32)
            box(shin, GOLD, x, 10.31, 0, 3.92, .4, 4.35)
            box(foot, BOOT, x, 1.84, -.83, 3.83, 2.84, 5.58)
            box(foot, INK, x, .43, -.84, 3.97, .86, 5.79)
            box(foot, self.edge if knight else LEATHER, x, 1.75, -2.6, 3.88, 1.74, 2.41)
            # Mains et avant-bras pivotent séparément avec les objets en main.
            x = side*5.15
            arm, fore, hand = label+"Arm", label+"ForeArm", label+"Hand"
            box(arm, self.dark, x, 28.08, 0, 2.86, 7.5, 3.65)
            box(arm, self.cloth, x, 29.61, 0, 3.25, 4.35, 4.1)
            box(arm, self.edge, x, 28.49, 0, 3.48, .87, 4.32)
            box(arm, GOLD, x, 28, 0, 3.4, .31, 4.25)
            box(fore, self.dark, x, 22.69, 0, 2.83, 6.36, 3.32)
            box(fore, self.cloth if knight else LEATHER, x, 22.25, -.18, 3.12, 4.24, 3.61)
            box(fore, GOLD, x, 20.83, -.18, 3.22, .6, 3.73)
            box(fore, self.accent, x, 23.79, -.18, 3.23, .62, 3.72)
            box(hand, BOOT, x, 19, .02, 2.67, 2.97, 3.19)
            box(hand, BOOT, side*4.06, 19.56, -1.43, 1.23, 1.75, 1.03)
            # Bras de première personne recentrés pour le rendu FPS de BPM.
            for name in (arm, fore, hand, label+"HandLocator"):
                source = self.bones[name]
                part = json.loads(json.dumps(source))
                if name == arm:
                    del part["parent"]
                a, b, c = source["pivot"]
                part["pivot"] = vec((a-side*2.25, b-1.25, c))
                for cube in part.get("cubes", []):
                    a, b, c = cube["origin"]
                    cube["origin"] = vec((a-side*3.275, b-1.25, c))
                self.arms[name] = part
        # Foulard.
        box(top, self.accent, 0, 31.66, 0, 7.68, 1.96, 5.48)
        box(top, self.accent, 1.28, 29.38, -2.86, 1.65, 4.34, .6, rz=-20)
        box(top, GOLD, -.19, 30.87, -2.92, 1.6, 1.6, .46, rz=45)
        box(top, self.gem, -.19, 30.87, -3.2, .83, .83, .37, rz=45)

    def face(self):
        def head(*args, **kw):
            self.box("Head", *args, **kw)
        head(self.skin, 0, 36.85, 0, 7.6, 7.7, 6.5)
        head(self.hair, 0, 40.12, .09, 8.1, 2.35, 7.28)
        head(self.hair, 0, 37.5, 2.87, 7.88, 5.95, 1.67)
        for s in (-1, 1):
            head(self.skin, 3.84*s, 36.08, -.05, 1.09, 1.76, 1.96)
            head(self.hair, 3.50*s, 38.41, -.50, 1.09, 4.49, 5.97)
            head(self.hair, 2.80*s, 38.98, -3.61, .98, 2.51, .79, rz=15*s)
            head("fff9e6", 1.87*s, 36.62, -3.28, 1.51, 1.42, .18)
            head(self.iris, 1.73*s, 36.64, -3.45, .90, 1.43, .23)
            head("ffffff", 1.73*s-.19, 36.98, -3.59, .25, .31, .12)
            head(INK, 1.88*s, 37.28, -3.48, 1.85, .27, .33, rz=-6*s)
            head(self.hair, 1.88*s, 38.08, -3.42, 1.85, .42, .32, rz=-11*s)
        head(self.skin, 0, 35.78, -3.39, .87, 1.12, .71)
        head("7e3828", 0, 34.68, -3.37, 1.24, .26, .17)

    def chevalier(self):
        def h(*a, **k):
            self.box("Head", *a, **k)
        h(self.cloth, 0, 37.19, .07, 8.56, 8.5, 7.89)
        h(self.edge, 0, 40.32, .03, 9.12, 2.66, 8.58)
        h(self.cloth, 0, 41.81, .1, 6.62, 1.27, 6.58)
        h(GOLD, 0, 39.05, -.13, 9.32, .78, 8.69)
        h(INK, 0, 37.91, -3.96, 8.32, 1.64, .75)
        h(self.edge, 0, 35, -3.76, 7.27, 4.21, 1.48)
        h(self.edge, 0, 37.29, -4.46, 1.18, 5.13, .57)
        h(GOLD, 0, 38.61, -4.86, 1.42, 1.42, .4, rz=45)
        for s in (-1, 1):
            h(self.gem, 2.05*s, 37.72, -4.4, 2.18, .49, .24, rz=-10*s)
            h(self.edge, 4.04*s, 36.37, 0, 1.15, 5.91, 8.61)
            h(GOLD, 4.61*s, 37.82, -.14, .8, 2.47, 2.47, rx=45)
            for x in (1, 2, 3):
                h(self.dark, x*s, 35.11, -4.55, .46, 2.34-.18*x, .23)
        h(GOLD, 0, 42.91, .04, 2.86, 1.55, 2.73)
        h(self.accent, 0, 44.37, 1.47, 2.6, 3.48, 5.3, rx=-23)
        h("f14a46", 0, 45.43, 3.34, 2.07, 2.3, 5.62, rx=10)
        h(self.accent, 0, 43.56, 6.16, 1.89, 2.16, 4.69, rx=38)
        for s, label in SIDES:
            self.box(label+"Arm", self.edge, 5.89*s, 30.62, 0, 4.72, 3.42, 5.22, rz=s*16)
            self.box(label+"Arm", GOLD, 6.22*s, 29.08, 0, 4.97, .55, 5.36, rz=s*16)
            self.box("UpperBody", self.edge, 1.91*s, 27.87, -2.62, 3.4, 4.12, .44, rz=s*9)
            self.box("UpperBody", self.cloth, 1.86*s, 26.48, -2.93, 3.29, 1.24, .38, rz=s*9)
        self.box("UpperBody", self.accent, 0, 25.48, 3.56, 8.8, 12.52, 1.25, rx=10)

    def rodeuse(self):
        self.face()
        h = "Head"
        b = self.box
        # Capuche de feuilles et broche, deux mèches cuivrées.
        b(h, self.cloth, 0, 40.94, .72, 9.79, 3.08, 10.83)
        b(h, self.cloth, 0, 38.01, 4.12, 9.9, 6.37, 3.36)
        b(h, self.dark, 0, 35.05, 4.06, 9.38, 4.65, 3.27)
        b(h, self.cloth, 0, 41.92, 3.79, 5.49, 3.7, 8.29, rx=-13)
        for s in (-1, 1):
            b(h, self.cloth, 4.56*s, 37.75, .37, 1.77, 7.61, 8.62, rz=-s*6)
            b(h, self.edge, 2.71*s, 39.40, -4.69, 5.94, 1.57, 1.42, rz=s*23)
            b(h, self.hair, 3.29*s, 35.7, -3.76, 1.12, 7.68, 1.17, rz=-s*4)
            b(h, GOLD, 3.49*s, 33.26, -3.85, 1.28, .57, 1.35)
            b(h, self.edge, 1.54*s, 40.66, -4.92, 2.24, .68, 1.13, rz=-s*32)
        b(h, GOLD, 0, 39.95, -5.15, 1.96, 1.96, .5, rz=45)
        b(h, self.gem, 0, 39.95, -5.49, 1.08, 1.08, .36, rz=45)
        b("UpperBody", LEATHER, -4.76, 28.79, 4.79, 3.32, 13.41, 3.48, rz=-22)
        for i in range(3):
            b("UpperBody", "eabf86", -6.5-i*.92, 36+i*.55, 4.79, .35, 7.71, .35, rz=-22)
            b("UpperBody", self.accent, -7.51-i*.92, 38.51+i*.55, 4.79, .61, 2.18, 1.47, rz=-22)
        b("UpperBody", BOOT, 3.47, 21.95, -.33, 2.84, 3.67, 4.45)
        b("UpperBody", LEATHER, 3.5, 22.26, -2.54, 2.84, 1.83, .67)
        b("UpperBody", GOLD, 3.5, 22.04, -2.98, .58, .58, .23)

    def mage(self):
        self.face()
        b, h = self.box, "Head"
        b(h, self.hair, 0, 33.36, -3.69, 5.55, 2.19, 1.99)
        b(h, self.hair, 0, 31.32, -4.19, 3.65, 4.1, 1.88, rx=-13)
        b(h, self.hair, 0, 29.74, -4.91, 1.85, 2.25, 1.5, rx=-17)
        for s in (-1, 1):
            b(h, self.hair, s*2.08, 34.18, -4.27, 3.96, .95, .95, rz=s*21)
            b(h, self.hair, s*3.59, 34.29, -2.62, 1.55, 5.38, 1.88, rz=s*9)
            b(h, "b6afce", s*1.52, 31.76, -5.02, .38, 3.38, .32, rz=-s*14)
        # Large chapeau à pointe cassée, liseré et pierre de lune.
        b(h, self.dark, 0, 39.78, .32, 14.93, 1.18, 12.35, rz=5)
        b(h, GOLD, 0, 40.27, .32, 15.18, .38, 12.49, rz=5)
        b(h, self.cloth, 0, 41.86, .32, 9.38, 3.7, 9.05, rz=5)
        b(h, self.accent, 0, 41.33, .32, 9.52, 1.18, 9.29, rz=5)
        b(h, GOLD, 0, 41.28, -4.53, 2.23, 2.23, .6, rz=45)
        b(h, self.gem, 0, 41.28, -4.97, 1.27, 1.27, .51, rz=45)
        b(h, self.cloth, .35, 44.12, .58, 6.81, 3.75, 6.41, rz=17)
        b(h, self.cloth, 1.84, 46.74, .66, 4.57, 4.11, 4.86, rz=38)
        b(h, self.edge, 4.36, 47.86, .54, 4.76, 2.11, 2.71, rz=10)
        b(h, GOLD, 6.51, 47.24, .73, 1.25, 1.62, 1.29)
        b(h, self.gem, 6.61, 46.13, .73, 1.23, 1.23, 1.53, rz=45)
        for s, label in SIDES:
            b(label+"ForeArm", self.cloth, s*5.31, 22.36, .12, 4.06, 5.94, 4.3)
            b(label+"ForeArm", self.accent, s*5.31, 20.25, .12, 4.29, 1.43, 4.45)
            b(label+"ForeArm", GOLD, s*5.31, 21.15, .12, 4.35, .43, 4.52)
            b(label+"LowerLeg", self.dark, s*2.05, 9.92, .18, 4.01, 5.68, 5.14)
            b(label+"LowerLeg", self.edge, s*2.05, 7.37, .18, 4.08, .96, 5.25)
            b(label+"Leg", GOLD, s*2.07, 15.65, -2.95, 1.25, 1.25, .36, rz=45)

    def explorateur(self):
        self.face()
        b, h = self.box, "Head"
        b(h, LEATHER, 0, 40.12, 0, 9.15, 3.13, 8.69)
        b(h, self.edge, 0, 41.69, .08, 6.61, 1.43, 6.15)
        b(h, BOOT, 0, 39.89, -.03, 9.51, 1.19, 8.95)
        for s in (-1, 1):
            b(h, LEATHER, s*4.34, 37.54, 0, 1.12, 5.85, 4.17)
            b(h, GOLD, s*4.93, 37.04, 0, .68, 2.3, 2.6, rx=45)
            b(h, BOOT, s*2.08, 39.92, -4.67, 4.12, 3.54, 1.36)
            b(h, GOLD, s*2.08, 39.92, -5.4, 3.78, 3.18, .66)
            b(h, self.accent, s*2.08, 39.92, -5.83, 3.1, 2.45, .6)
            b(h, self.gem, s*2.08-.47, 40.09, -6.18, .61, 2.21, .22, rz=26)
            b("UpperBody", LEATHER, s*3.03, 27.01, -2.56, .74, 7.22, .62)
            b("UpperBody", self.edge, s*3.03, 25.95, -2.94, .91, .67, .29)
        b("UpperBody", BOOT, 0, 27.06, 4.41, 9.7, 10.78, 4.81)
        b("UpperBody", LEATHER, 0, 27.78, 6.62, 8.47, 7.89, 1.5)
        b("UpperBody", self.edge, 0, 32.07, 5.26, 12.42, 3.93, 4.33)
        for s in (-1, 1):
            b("UpperBody", BOOT, s*3.79, 32.07, 5.26, 1.42, 4.18, 4.62)
            b("UpperBody", self.accent, s*4.87, 25.79, 4.33, 2.37, 5.36, 3.14)
            b("UpperBody", LIGHT, s*4.87, 28.77, 4.33, 1.27, .82, 2.04)
        b("LeftForeArm", GOLD, 5.36, 22.1, -2.16, 2.21, 2.21, .59, rz=45)
        b("LeftForeArm", self.gem, 5.36, 22.1, -2.61, 1.34, 1.34, .33, rz=45)

    def atlas(self):
        assert len(self.colors) <= 64
        pixels = np.zeros((128, 128, 4), dtype=np.uint8)
        y, x = np.indices((16, 16))
        rng = np.random.default_rng(42)
        for i, color in enumerate(self.colors):
            u, v = i % 8 * 16, i // 8 * 16
            rgb = np.array(list(bytes.fromhex(color)))
            tone = 1.07 - y*.009 + .027*np.cos(x*.74) + rng.uniform(-.041, .041, (16, 16))
            tone += (x == 1)*.063 + (y == 1)*.094 - (x == 14)*.07 - (y == 14)*.068
            if color in (GOLD, LIGHT, self.edge, self.gem):
                tone += ((x+y) % 17 < 3)*.125
            pixels[v:v+16, u:u+16, :3] = np.clip(tone[:, :, None]*rgb, 0, 255)
            pixels[v:v+16, u:u+16, 3] = 255
        return pixels

    def save(self, root):
        self.skeleton()
        self.outfit()
        getattr(self, self.key)()
        folder = root / self.key
        (folder / "models").mkdir(parents=True, exist_ok=True)
        (folder / "textures").mkdir(exist_ok=True)
        texture = self.atlas()
        Image.fromarray(texture).save(folder / "textures/default.png")
        spec = {"spec": 2, "metadata": {"name": self.name, "authors": [{"name": "Couchcraft Batocera"}]},
                "properties": {"height_scale": .7, "width_scale": .7, "default_texture": "default", "free": True},
                "files": {"player": {"model": {"main": "models/main.json", "arm": "models/arm.json"},
                                     "animation": {}, "texture": ["textures/default.png"]}}}
        (folder / "ysm.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
        for kind, skeleton in (("main", self.bones), ("arm", self.arms)):
            desc = dict(identifier=f"geometry.couchcraft.{self.key}.{kind}",
                        visible_bounds_width=4, visible_bounds_height=5, visible_bounds_offset=[0, 1.5, 0],
                        texture_width=128, texture_height=128)
            model = {"format_version": "1.12.0",
                     "minecraft:geometry": [dict(description=desc, bones=list(skeleton.values()))]}
            path = folder / "models" / (kind+".json")
            path.write_text(json.dumps(model, separators=(",", ":"))+"\n", encoding="utf-8")
        preview(self.bones, texture).save(root / (self.key+".png"))


def rotation(angles):
    x, y, z = np.radians(angles) * [-1, 1, -1]
    cx, cy, cz = np.cos((x, y, z))
    sx, sy, sz = np.sin((x, y, z))
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @
            np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @
            np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def preview(bones, texture):
    """Projection orthographique des faces texturées avec tampon de profondeur."""
    scale = 3
    w = h = 320*scale
    image = np.zeros((h, w, 4), dtype=np.uint8)
    depth = np.full((h, w), np.inf)
    camera = rotation((3, 10, 0))
    # Même cadre carré et même marge que les autres personnages en pied.
    corners = np.indices((2, 2, 2)).reshape(3, -1).T
    bounds = []
    for bone in bones.values():
        for cube in bone.get("cubes", []):
            pivot = np.array(cube.get("pivot", (0, 0, 0)))
            matrix = rotation(cube.get("rotation", (0, 0, 0)))
            xyz = corners*cube["size"] + cube["origin"]
            bounds.extend(((xyz-pivot) @ matrix.T + pivot) @ camera.T)
    lo, hi = np.min(bounds, axis=0), np.max(bounds, axis=0)
    center = (hi + lo) / 2
    zoom = w*.92 / max((hi-lo)[:2])
    # Origine, orientation U, orientation V de chaque face dans le cube unité.
    faces = [((0, 1, 0), (1, 0, 0), (0, -1, 0)), ((1, 1, 1), (-1, 0, 0), (0, -1, 0)),
             ((1, 1, 0), (0, 0, 1), (0, -1, 0)), ((0, 1, 1), (0, 0, -1), (0, -1, 0)),
             ((0, 1, 1), (1, 0, 0), (0, 0, -1)), ((0, 0, 0), (1, 0, 0), (0, 0, 1))]
    for bone in bones.values():
        for cube in bone.get("cubes", []):
            pivot = np.array(cube.get("pivot", (0, 0, 0)))
            matrix = rotation(cube.get("rotation", (0, 0, 0)))
            for name, (corner, du, dv) in zip(FACES, faces):
                normal = camera @ matrix @ np.cross(du, dv)
                if normal[2] >= -.0001:
                    continue
                vertices = np.array([corner, np.add(corner, du), np.add(corner, dv)])
                world = vertices*cube["size"] + cube["origin"]
                world = (world-pivot) @ matrix.T + pivot
                screen = world @ camera.T - center
                screen *= [zoom, -zoom, 1]
                screen += [w/2, h/2, 0]
                origin, right, bottom = screen
                quad = np.vstack((screen, right+bottom-origin))
                x0, y0 = np.floor(quad[:, :2].min(axis=0)).astype(int)
                x1, y1 = np.ceil(quad[:, :2].max(axis=0)).astype(int)
                assert 0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h
                yy, xx = np.mgrid[y0:y1, x0:x1]
                dx, dy = right-origin, bottom-origin
                det = dx[0]*dy[1]-dx[1]*dy[0]
                uu = ((xx-origin[0])*dy[1]-(yy-origin[1])*dy[0])/det
                vv = ((yy-origin[1])*dx[0]-(xx-origin[0])*dx[1])/det
                z = origin[2]+uu*dx[2]+vv*dy[2]
                visible = (uu >= 0) & (vv >= 0) & (uu < 1) & (vv < 1) & (z < depth[yy, xx])
                xi, yi = xx[visible], yy[visible]
                tile = cube["uv"][name]
                u, v = tile["uv"]
                a, b = tile["uv_size"]
                rgb = texture[v+(vv[visible]*b).astype(int), u+(uu[visible]*a).astype(int), :3]
                light = .63 + .57*max(0, normal @ [-.37, .56, -.74])
                image[yi, xi, :3] = np.clip(rgb*light, 0, 255)
                image[yi, xi, 3] = 255
                depth[yi, xi] = z[visible]
    return Image.fromarray(image).resize((320, 320), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    for key in STYLES:
        Avatar(key).save(OUT)
