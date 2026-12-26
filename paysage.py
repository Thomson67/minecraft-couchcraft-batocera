"""Décor animé de l'accueil GTK. Les coordonnées suivent le cadrage « cover » de lac.jpg."""
from math import cos, sin, tau
from pathlib import Path
import random
import sys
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


# Quatre calques translucides et une bande de particules. La planche est
# préparée par tools/prepare_paysage.py, le lanceur n'a besoin que du PNG.
ATLAS = Path(__file__).resolve().parent / "interface" / "lac-calques.png"
LAYER_W, LAYER_H, TILE = (WIDTH + 1) // 2, (HEIGHT + 1) // 2, 64
SPRITES = (
    ("#def6ff", "block"), ("#c8eaff", "block"), ("#ffcf74", "block"),
    ("#ffb9cf", "block"), ("#ff9d33", "block"), ("#e5f6ff", "block"),
    ("#9cdafa", "light"), ("#fffaca", "light"), ("#ff9c28", "light"), ("#ffef70", "light"),
    ("#adbcdb", "smoke"), ("#ffdbb0", "smoke"),
)
_LIGHTS = ((917,596), (1090,593), (1279,595), (1136,520), (1200,516), (1330,517),
           (1295,399), (1470,522), (1572,437), (1576,525), (1363,515))


class Lake:
    """Calques et particules du chalet, chargés une seule fois par taille d’écran."""
    def __init__(self, Pix, width, height):
        self.Pix = Pix
        self.width, self.height = width, height
        self.scale, self.dx, self.dy = frame(width, height)
        sheet = Pix.Pixbuf.new_from_file(str(ATLAS))
        if (sheet.get_width(), sheet.get_height()) != (LAYER_W, LAYER_H * 4 + TILE) or not sheet.get_has_alpha():
            raise ValueError("Calques du décor incomplets.")
        self.tint = tuple(sheet.new_subpixbuf(0, i * LAYER_H, LAYER_W, LAYER_H) for i in range(4))
        self.sprites = {key: sheet.new_subpixbuf(i * TILE, LAYER_H * 4, TILE, TILE)
                        for i, key in enumerate(SPRITES)}
        self.stamp = None
        rng = random.Random(2613)
        self.particles = [(rng.uniform(420, 1740), rng.random(), rng.uniform(.45, 1.15))
                          for _ in range(110)]
        self.stars = [(rng.uniform(372, 1530), rng.uniform(0, 211), rng.random())
                      for _ in range(94)]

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
        self.sprites[key].composite(surface, x0, y0, x1-x0, y1-y0, left, top, w/TILE, h/TILE,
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
        self.failed = False
        self.on_failure = None
        self.image = Gtk.Image()
        widget.add_overlay(self.image)
        widget.set_overlay_pass_through(self.image, True)
        self.image.show()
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
        self.failed = False
        if state:
            self.start()
        else:
            self.stop()

    def start(self):
        if not self.enabled or self.failed or self.timer or not self.widget.get_mapped():
            return
        width = self.widget.get_allocated_width()
        # En 4K le calcul peut dépasser une période. Laisser GTK afficher
        # l’image et traiter les commandes avant de calculer la suivante.
        self.timer = self.GLib.timeout_add(83 if width <= 1920 else 150, self._tick,
                                           priority=self.GLib.PRIORITY_DEFAULT_IDLE)

    def _tick(self):
        w, h = self.widget.get_allocated_width(), self.widget.get_allocated_height()
        if min(w, h) <= 1:
            return True
        try:
            if self.lake is None or (self.lake.width, self.lake.height) != (w, h):
                self.lake = Lake(self.Pix, w, h)
            self.image.set_from_pixbuf(self.lake.render(time.monotonic() - self.origin))
        except (self.GLib.Error, MemoryError, ValueError, OverflowError, OSError, KeyError) as error:
            # Garder le JPEG et la préférence sur disque. Un nouvel essai est
            # possible dans les paramètres, sans réinstaller tout le catalogue.
            self.timer = self.lake = None
            self.failed = True
            self.image.clear()
            print(f"Catalogue · Fond animé · {type(error).__name__} · {error}", file=sys.stderr)
            if self.on_failure:
                self.on_failure()
            return False
        return True

    def stop(self):
        if self.timer:
            self.GLib.source_remove(self.timer)
        self.timer = self.lake = None
        self.image.clear()
