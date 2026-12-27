"""Vignette et comparaison en plein écran. Toutes les lectures se font hors de GTK."""
import threading

import captures


CAPTIONS = {
    "local": "Ta capture de jeu",
    "vanilla": "Exemple de Darknior sans shaders",
    "reference": "Exemple de Darknior en Ultra avec Physics Pro. L’eau peut différer.",
}


class Gallery:
    def __init__(self, Gtk, pix, glib, screen, manager, unit, pads, t, box, label, dispatch):
        self.pix, self.glib, self.screen, self.manager, self.t = pix, glib, screen, manager, t
        self.source = self.preset = None
        self.busy = self.closed = False

        # Le contenu de l'image ne fixe pas la hauteur du panneau. GTK garde
        # de la place pour les textes traduits et les boutons, même en 720p.
        def frame():
            canvas = Gtk.Overlay()
            canvas.add(Gtk.Box())
            image = Gtk.Image()
            canvas.add_overlay(image)
            canvas.set_overlay_pass_through(image, True)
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
        self.page.pack_start(label("En jeu, appuie sur F2 pour remplacer cet aperçu au prochain lancement.",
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
        self.note.set_text(self.t(message))
        self.caption.set_text(self.t(message))
        for canvas, child in self.frames:
            child.clear()
            self._fit(canvas, child)

    def select(self, preset, title, *, retry=False):
        self.title.set_text(title)
        if self.preset == preset and not (retry and not self.busy and self.source is None):
            return
        self.preset = preset
        self._display(None, "Chargement de l’aperçu…")
        if not self.busy:
            self._start()

    def _start(self):
        self.busy = True
        threading.Thread(target=self._load, args=(self.preset,), daemon=True).start()

    def _load(self, preset):
        try:
            path, kind = captures.preview(self.manager, preset)
            if not path:
                path, kind = captures.fetch(self.manager, preset)
            image = (self.pix.Pixbuf.new_from_file_at_scale(
                str(path), self.screen.width, self.screen.height, True) if path else None)
            message = CAPTIONS[kind] if image else "Aperçu indisponible"
        except Exception:
            # Les téléchargements, les captures personnelles et le décodeur
            # d’images sont facultatifs. Le formulaire doit rester utilisable.
            image, message = None, "Aperçu indisponible"
        self.glib.idle_add(self._ready, preset, image, message)

    def _ready(self, preset, image, message):
        self.busy = False
        if self.closed:
            return
        if self.preset == preset:
            self._display(image, message)
        else:
            # Plusieurs pressions rapides ne lancent qu'une lecture à la fois.
            self._start()
