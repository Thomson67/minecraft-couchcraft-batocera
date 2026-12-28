"""Vignette et comparaison en plein écran. Toutes les lectures se font hors de GTK."""
import threading
import time

import captures
import graphismes
import rendu_options


CAPTIONS = {
    "local": "Ta capture de jeu",
    "vanilla": "Exemple de Darknior sans shaders",
    "unbound": "Unbound sur textures Vanilla · Darknior",
    "derivative": "Exemple de Derivative · Textures non précisées",
    "patrix": "Créatures de Patrix 32× · Galerie de l’auteur",
    "author": "Exemple de l’auteur. Le rendu peut varier.",
    "foliage": "rotrBLOCKS · Exemple de l’auteur, variante de feuillage non précisée.",
    "personal": "Packs du jeu · Appuie sur F2 dans Minecraft pour voir ton rendu ici.",
    "quality": "Portée des ombres en blocs",
    "distance": "Distance de rendu en chunks",
    "reference": "Ultra avec Patrix et Physics Pro · Darknior",
}

NAMES = {"patrix_blocks": "Patrix 32×", "faithful": "Faithful 32×", "faithful64": "Faithful 64×", "staytrue": "Stay True Updated",
         "modernarch": "ModernArch", "optimum": "Optimum Realism", "reimagined": "Reimagined"}


def chart_rows(view):
    choices = graphismes.choices("classic")[view.field]
    numbers = (rendu_options.shadow_distances() if view.field == "quality"
               else {key: int(key) for key, _ in choices if key != "default"})
    return [(label if view.field == "quality" else key, numbers[key], key == view.value)
            for key, label in choices if key in numbers]


class Gallery:
    def __init__(self, Gtk, pix, glib, screen, manager, unit, pads, t, box, label, dispatch):
        self.pix, self.glib, self.screen, self.manager, self.t = pix, glib, screen, manager, t
        self.source = self.preset = None
        self.busy = self.closed = False
        self.charts = []
        self.Gtk, self.label = Gtk, label

        # Le contenu de l'image ne fixe pas la hauteur du panneau. GTK garde
        # de la place pour les textes traduits et les boutons, même en 720p.
        def frame():
            canvas = Gtk.Overlay()
            canvas.add(Gtk.Box())
            image = Gtk.Image()
            canvas.add_overlay(image)
            canvas.set_overlay_pass_through(image, True)
            grid = Gtk.Grid(column_spacing=unit, row_homogeneous=True)
            canvas.add_overlay(grid)
            canvas.set_overlay_pass_through(grid, True)
            self.charts.append(grid)
            canvas.connect("size-allocate", lambda *_: self._fit(canvas, image))
            canvas.connect("map", lambda *_: self._fit(canvas, image))
            click = Gtk.EventBox()
            click.add(canvas)
            click.connect("button-release-event", lambda *_: dispatch("pack"))
            return click, image

        self.thumbnail = box(True, unit // 4)
        small, thumb = frame()
        self.note = label(style="muted", wrap=True)
        self.thumbnail.pack_start(small, True, True, 0)
        self.thumbnail.pack_start(self.note, False, False, 0)

        self.page = box(True, unit // 2)
        self.page.set_border_width(unit)
        large, full = frame()
        self.frames = ((small.get_child(), thumb), (large.get_child(), full))
        self.page.pack_start(large, True, True, 0)
        bar = box()
        self.page.pack_start(bar, False, False, 0)
        self.title = label(style="accent")
        self.caption = label(wrap=True)
        bar.pack_start(pads.button("LEFT", "", "left", "arrow"), False, False, 0)
        bar.pack_start(self.title, False, False, 0)
        bar.pack_start(pads.button("RIGHT", "", "right", "arrow"), False, False, 0)
        bar.pack_start(self.caption, True, True, 0)
        bar.pack_end(pads.button("B", t("Retour"), "back", shortcut="Esc"), False, False, 0)
        self.page.pack_start(label("Dans Minecraft, F2 enregistre une capture pour l’aperçu du profil graphique.",
                                   "muted", True), False, False, 0)
        self.page.connect("destroy", self._close)

    def _close(self, *_):
        self.closed = True

    def _fit(self, canvas, image):
        if self.closed or self.source is None or not canvas.get_mapped():
            return
        w, h = self.source.get_width(), self.source.get_height()
        scale = min(1, canvas.get_allocated_width() / w, canvas.get_allocated_height() / h)
        width, height = max(1, int(w * scale)), max(1, int(h * scale))
        old = image.get_pixbuf()
        if old is None or (width, height) != (old.get_width(), old.get_height()):
            image.set_from_pixbuf(self.source.scale_simple(width, height, self.pix.InterpType.BILINEAR))

    def _display(self, image, message):
        self.source = image
        translated = self.t(message)
        if message == CAPTIONS["author"]:
            translated = NAMES[self.preset.example] + " · " + translated
        self.note.set_text(translated)
        self.caption.set_text(translated)
        for canvas, child in self.frames:
            child.clear()
            self._fit(canvas, child)

    def _chart(self, view):
        rows = chart_rows(view)
        limit = max(n for _, n, _ in rows)
        for grid in self.charts:
            for i, (name, amount, current) in enumerate(rows):
                style = "accent" if current else "muted"
                bar = self.Gtk.ProgressBar(hexpand=True, valign=self.Gtk.Align.CENTER)
                bar.get_style_context().add_class("chosen" if current else "scale")
                bar.set_fraction(amount / limit)
                grid.attach(self.label(name, style), 0, i, 1, 1)
                grid.attach(bar, 1, i, 1, 1)
                if view.field == "quality":
                    grid.attach(self.label(str(amount), style), 2, i, 1, 1)
            grid.show_all()

    def select(self, preset, title, *, retry=False):
        self.title.set_text(title)
        if self.preset == preset and not (retry and not self.busy and self.source is None):
            return
        self.preset = preset
        for grid in self.charts:
            for child in grid.get_children():
                child.destroy()
        if preset is None:
            self._display(None, "")
            return
        if isinstance(preset, captures.View) and preset.example == "chart":
            self._display(None, CAPTIONS[preset.field])
            self._chart(preset)
            return
        self._display(None, "Chargement de l’aperçu…")
        if not self.busy:
            self._start()

    def _start(self):
        self.busy = True
        threading.Thread(target=self._load, args=(self.preset,), daemon=True).start()

    def _load(self, preset):
        try:
            path, kind = captures.preview(self.manager, preset)
            if not path and not kind:
                # Pendant un défilement à la manette, attendre un court arrêt
                # avant de télécharger une illustration absente du cache.
                time.sleep(0.15)
                if not self.closed and self.preset == preset:
                    path, kind = captures.fetch(self.manager, preset, check_image=self._check_image)
            image = (self.pix.Pixbuf.new_from_file_at_scale(
                str(path), self.screen.width, self.screen.height, True) if path else None)
            if kind in NAMES:
                kind = "author"
            elif kind in ("rotrblocks", "rotrblocks3d"):
                kind = "foliage"
            message = CAPTIONS.get(kind, "Aperçu indisponible")
        except Exception:
            # Les téléchargements, les captures personnelles et le décodeur
            # d’images sont facultatifs. Le formulaire doit rester utilisable.
            image, message = None, "Aperçu indisponible"
        self.glib.idle_add(self._ready, preset, image, message)

    def _check_image(self, path):
        fmt, w, h = self.pix.Pixbuf.get_file_info(str(path))
        if (not fmt or fmt.get_name() not in ("jpeg", "png") or not 0 < w <= 8192
                or not 0 < h <= 8192 or w * h > 34000000):
            raise ValueError("Format ou dimensions d’image incorrects.")

    def _ready(self, preset, image, message):
        self.busy = False
        if self.closed:
            return
        if self.preset == preset:
            self._display(image, message)
        elif self.preset is not None and getattr(self.preset, "example", None) != "chart":
            # Plusieurs pressions rapides ne lancent qu'une lecture à la fois.
            self._start()
