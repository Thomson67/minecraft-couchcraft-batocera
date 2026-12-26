"""Compiler les calques du chalet avec /usr/bin/python3 tools/prepare_paysage.py.

Seul ce script de développement a besoin du lecteur SVG de GdkPixbuf.
Le lanceur installe le PNG résultant et calcule les animations à chaque image.
"""
from pathlib import Path
import sys

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf as Pix

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paysage import ATLAS, LAYER_H, LAYER_W, SPRITES, TILE


# Des caches distincts laissent les fenêtres et les lanternes éclairées à la nuit tombée.
_SKY = ("M0 0 H1672 V208 L1584 274 L1524 279 L1524 248 L1491 232 L1449 249 L1449 274 "
        "L1375 245 L1334 215 L1260 310 L1212 296 L1160 341 L1090 380 "
        "L1000 359 L948 351 L864 279 L812 309 L774 308 L730 340 L687 334 "
        "L607 379 L508 364 L358 392 L0 320 Z")
_CABIN = ("M1155 478 L1271 286 L1449 311 L1449 248 L1491 231 L1527 249 "
          "L1522 313 L1592 355 L1646 443 V574 L1198 593 V485 Z")
_SNOW = ("M1183 884l102 -20 9 2 -89 21z M1368 765l134 -20 76 9 -125 22z "
         "M1480 597l102 -6 90 4v6l-95 4z M1244 656l66 -5 72 4 -82 7z "
         "M1277 287l168 23v6l-168 -21z M1524 337l66 18 -4 5 -62 -15z "
         "M1244 430l58 6 26 23 -31 -16 -54 -6 -37 26z M1448 249l42 -18 36 15 -36 -7z "
         "M1362 640l92 -8 81 4 -80 4z M1112 676l51 -6 25 4 -63 6z")
_GRASS = ("M1187 885L1370 851V762L1482 748V696L1367 705V670L1243 669V647L1355 639"
          "L1483 624V592L1672 590V941H1187Z")


def svg(w, h, body):
    loader = Pix.PixbufLoader.new_with_type("svg")
    loader.set_size(w, h)
    loader.write((f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
                  f'viewBox="0 0 {w} {h}">{body}</svg>').encode())
    loader.close()
    return loader.get_pixbuf()


def color_grade():
    def layer(body):
        # Les coordonnées sont celles du JPEG, réduites de moitié.
        return svg(LAYER_W, LAYER_H,
                        '<g transform="scale(.5)">'
                        '<linearGradient id="v"><stop stop-color="white" stop-opacity="0"/>'
                        '<stop offset=".18" stop-color="white" stop-opacity="0"/>'
                        '<stop offset=".5" stop-color="white"/>'
                        '<stop offset=".86" stop-color="white"/>'
                        '<stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient>'
                        '<mask id="sky"><rect width="1672" height="941" fill="url(#v)"/></mask>'
                        + body + '</g>')

    day = layer(f'<linearGradient id="d" x2="0" y2="1"><stop stop-color="#46adff"/>'
                '<stop offset=".8" stop-color="#bff0ff" stop-opacity=".58"/>'
                '<stop offset="1" stop-color="#ffdfaa" stop-opacity=".05"/></linearGradient>'
                f'<path d="{_SKY}" mask="url(#sky)" fill="url(#d)" opacity=".78"/>'
                '<rect width="1672" height="941" fill="#b9e8ff" opacity=".08"/>'
                f'<path d="{_GRASS}" fill="#b9ed56" opacity=".09"/>')
    night = layer(f'<path fill-rule="evenodd" d="M0 0H1672V941H0Z {_CABIN}" fill="#030f33" opacity=".57"/>'
                  f'<path d="{_SKY}" mask="url(#sky)" fill="#001034" opacity=".51"/>'
                  f'<path d="{_CABIN}" fill="#0c1631" opacity=".19"/>'
                  '<path d="M1077 302h39v37h-39z" fill="#def3ff"/>'
                  '<path d="M1083 309h8v8h-8zM1095 323h12v10h-12z" fill="#bad5f0"/>')
    snow = layer(f'<path d="{_SNOW}" fill="#eefaff" opacity=".82"/>'
                 f'<path d="{_GRASS}" fill="#bfebff" opacity=".17"/>')
    autumn = layer(f'<path d="{_GRASS}" fill="#ed7918" opacity=".21"/>'
                   '<path d="M973 542l195-120v131z" fill="#f17431" opacity=".09"/>')
    return day, night, snow, autumn


def sprite(color, shape):
    if shape == "light":
        body = (f'<radialGradient id="l"><stop stop-color="{color}"/>'
                f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
                '<circle cx="32" cy="32" r="32" fill="url(#l)"/>')
    elif shape == "smoke":
        body = (f'<path fill="{color}" d="M0 16l33-14 31 9v37L29 62 0 52z"/>'
                '<path fill="#fff" opacity=".32" d="M0 16l33-14 31 9-35 14z"/>'
                '<path fill="#364775" opacity=".35" d="M29 25l35-14v37L29 62z"/>')
    else:
        body = f'<rect width="64" height="64" fill="{color}"/>'
    return svg(TILE, TILE, body)


def build():
    if len(SPRITES) * TILE > LAYER_W:
        raise ValueError("Trop de particules pour la planche.")
    sheet = Pix.Pixbuf.new(Pix.Colorspace.RGB, True, 8, LAYER_W, LAYER_H * 4 + TILE)
    sheet.fill(0)
    for index, layer in enumerate(color_grade()):
        layer.copy_area(0, 0, LAYER_W, LAYER_H, sheet, 0, index * LAYER_H)
    for index, key in enumerate(SPRITES):
        sprite(*key).copy_area(0, 0, TILE, TILE, sheet, index * TILE, LAYER_H * 4)
    sheet.savev(str(ATLAS), "png", ["compression"], ["9"])


if __name__ == "__main__":
    build()
