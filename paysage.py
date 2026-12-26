"""Décor animé de l'accueil GTK. Les coordonnées suivent le cadrage « cover » de lac.jpg."""
from math import cos, sin, tau
import random
import time


WIDTH, HEIGHT = 1672, 941
DAY = 42.0


def cycle(seconds):
    """Crépuscule au démarrage, une saison par rotation, transitions progressives."""
    phase = seconds / DAY
    light = -sin(tau * phase)
    season = phase % 4
    weights = tuple(max(0, min(1, (cos((season - i) * tau / 4) - .55) * 3.2))
                    for i in range(4))
    return max(0, light), max(0, -light), weights


def frame(width, height):
    scale = max(width / WIDTH, height / HEIGHT)
    return scale, (width - WIDTH * scale) / 2, (height - HEIGHT * scale) / 2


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
_LIGHTS = ((917,596), (1090,593), (1279,595), (1136,520), (1200,516), (1330,517),
           (1295,399), (1470,522), (1572,437), (1576,525), (1363,515))


class Lake:
    """Calques vectoriels mis en cache et particules indépendantes, sans moteur 3D."""
    def __init__(self, Pix, width, height):
        self.Pix = Pix
        self.width, self.height = width, height
        self.scale, self.dx, self.dy = frame(width, height)
        self.sprites = {}
        self.tint = self.color_grade()
        self.stamp = None
        rng = random.Random(2613)
        self.particles = [(rng.uniform(420, 1740), rng.random(), rng.uniform(.45, 1.15))
                          for _ in range(110)]
        self.stars = [(rng.uniform(372, 1530), rng.uniform(0, 211), rng.random())
                      for _ in range(94)]

    def svg(self, w, h, body):
        loader = self.Pix.PixbufLoader.new_with_type("svg")
        loader.set_size(w, h)
        loader.write((f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
                      f'viewBox="0 0 {w} {h}">{body}</svg>').encode())
        loader.close()
        return loader.get_pixbuf()

    def color_grade(self):
        def layer(body):
            # Les dégradés sont calculés une seule fois à résolution réduite.
            return self.svg(836, 471, '<g transform="scale(.5)">'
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

    def particle(self, surface, x, y, w, h, color, alpha, shape="block"):
        """Un sprite est partagé par toutes les particules de même couleur."""
        if alpha <= .01:
            return
        scale = self.scale
        w, h = max(1, round(w * scale)), max(1, round(h * scale))
        left, top = round(x * scale + self.dx - w/2), round(y * scale + self.dy - h/2)
        x0, y0 = max(0, left), max(0, top)
        x1, y1 = min(self.width, left + w), min(self.height, top + h)
        if x1 <= x0 or y1 <= y0:
            return
        key = color, shape
        if key not in self.sprites:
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
            self.sprites[key] = self.svg(64, 64, body)
        self.sprites[key].composite(surface, x0, y0, x1-x0, y1-y0, left, top, w/64, h/64,
                                    self.Pix.InterpType.NEAREST, min(255, round(alpha * 255)))

    def render(self, seconds):
        day, night, (spring, summer, autumn, winter) = cycle(seconds)
        # La lumière change lentement. Inutile de recalculer le ciel à chaque vague.
        stamp = tuple(round(a * 36) for a in (day, night, winter, autumn))
        if self.stamp != stamp:
            self.base = self.Pix.Pixbuf.new(self.Pix.Colorspace.RGB, True, 8, self.width, self.height)
            self.base.fill(0)
            for layer, strength in zip(self.tint, stamp):
                if strength:
                    layer.composite(self.base, 0, 0, self.width, self.height, self.dx, self.dy,
                                    self.scale*2, self.scale*2, self.Pix.InterpType.BILINEAR,
                                    round(255 * strength / 36))
            self.stamp = stamp
        result = self.base.copy()
        draw = self.particle
        for x, y, phase in self.stars:
            dim = .5 + .38 * sin(seconds*1.7 + phase*73)
            draw(result, x, y, 1+2*phase, 1+2*phase, "#def6ff", night * dim)
        draw(result, 1096, 320, 217, 217, "#9cdafa", night*.42, "light")
        draw(result, 1096, 320, 162, 162, "#fffaca", day*.5, "light")

        # Panache du chalet. Chaque bouffée monte, s'élargit et se dissipe au vent.
        for i in range(11):
            age = (seconds/7 + i/11) % 1
            x = 1484 + 75*age**1.5 + 10*age*sin(seconds*1.1 + i*5.6)
            y = 228 - 254*age
            size = (10 + 37*age) * (.79 + .24*cos(i*27.3))
            draw(result, x, y, size, size*.89, "#adbcdb" if night > .45 else "#ffdbb0",
                 .32 * sin(age*3.14)**.54, "smoke")
        for i, (x, y) in enumerate(_LIGHTS):
            glow = .20 + night*.26 + .048*sin(i + seconds*3) + .025*sin(seconds*7 + i*4)
            draw(result, x, y, 90, 90, "#ff9c28", glow, "light")

        # Les bandes réfléchies s'élargissent avec la distance à la rive.
        for col, (x, y, length) in enumerate(((830, 576, 232), (922, 699, 140),
                                             (985, 707, 101), (1093, 706, 166), (1152, 793, 58))):
            for i in range(23):
                depth = (i/23)**1.35
                phase = seconds*2.7 + i*16.31 + col*5
                dx = (5 + 19*depth) * sin(phase*.57)
                width = (6+27*depth) * (1.25+.68*sin(phase))
                color = "#c8eaff" if col == 0 and night > .4 else "#ffcf74"
                draw(result, x+dx, y+depth*length+sin(phase), width, 1.5+depth*1.7,
                     color, (.48+.39*sin(phase))*(.38 if col == 0 else .57))

        # Premier plan, trois profondeurs et des vitesses différentes à chaque saison.
        for i, (x, phase, depth) in enumerate(self.particles):
            t = seconds*depth
            if i < 32 and summer:
                y = 500 + phase*342 + 24*cos(t*.81+i)
                draw(result, x+22*sin(t+i), y, 11, 11, "#ffef70",
                     summer*(.5+.45*sin(t*2+i)), "light")
            if i < 35 and (spring or autumn):
                y = (phase*1120 + t*76) % 1120 - 80
                draw(result, x+52*sin(t*1.4+i)-y*.19, y, 4+6*abs(cos(t*3+i)), 6*depth,
                     "#ffb9cf" if spring else "#ff9d33", max(spring, autumn)*.77)
            if winter:
                y = (phase*1000 + t*92) % 1000 - 30
                draw(result, x+23*cos(t+i)-y*.16, y, depth*5, depth*5, "#e5f6ff", winter*depth*.83)
        return result


class Scene:
    """Un seul minuteur par accueil. Aucun rendu hors écran ou pendant le jeu."""
    def __init__(self, manager, widget, Gtk, Pix, GLib):
        self.manager, self.widget = manager, widget
        self.Pix, self.GLib = Pix, GLib
        self.image = Gtk.Image()
        widget.add_overlay(self.image)
        widget.set_overlay_pass_through(self.image, True)
        self.path = manager.folder / "fond-anime"
        self.timer = self.lake = None
        self.origin = time.monotonic()
        try:
            self.enabled = not self.path.exists() or (
                not self.path.is_symlink() and self.path.is_file() and self.path.stat().st_size == 2
                and self.path.read_bytes() == b"1\n")
        except OSError:
            self.enabled = False
        widget.connect("map", lambda *_: self.start())
        widget.connect("unmap", lambda *_: self.stop())

    def set_enabled(self, state):
        if self.path.is_symlink():
            raise ValueError("Lien de réglages inattendu.")
        self.manager.base.write_atomic(self.path, b"1\n" if state else b"0\n")
        self.enabled = state
        if state:
            self.start()
        else:
            self.stop()

    def start(self):
        if not self.enabled or self.timer or not self.widget.get_mapped():
            return
        width = self.widget.get_allocated_width()
        self.timer = self.GLib.timeout_add(83 if width <= 1920 else 150, self._tick)

    def _tick(self):
        w, h = self.widget.get_allocated_width(), self.widget.get_allocated_height()
        if min(w, h) <= 1:
            return True
        try:
            if self.lake is None or (self.lake.width, self.lake.height) != (w, h):
                self.lake = Lake(self.Pix, w, h)
            self.image.set_from_pixbuf(self.lake.render(time.monotonic() - self.origin))
        except (self.GLib.Error, MemoryError, ValueError, OverflowError):
            # Batocera sans chargeur SVG, ou mémoire indisponible. Garder le JPEG.
            self.timer = self.lake = None
            self.image.clear()
            return False
        return True

    def stop(self):
        if self.timer:
            self.GLib.source_remove(self.timer)
        self.timer = self.lake = None
        self.image.clear()
