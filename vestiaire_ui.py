"""Choix des skins par pseudo. Le formulaire ne modifie aucun fichier du jeu."""

from pathlib import Path
import struct


class Selection:
    """Ligne 0 pour l'activation, puis une ligne par pseudo Couchcraft."""
    PAGE = 4

    def __init__(self, data):
        self.names = list(data["names"])
        self.index = 0
        self.models = {}
        choices = {}
        for i, name in enumerate(self.names):
            models = {s["id"]: s for s in data["skins"]}
            if name in data.get("custom", {}):
                models["custom"] = dict(id="custom", label="PNG personnel", pack="Mes skins",
                                        path=data["custom"][name])
            if name in data.get("restored", {}):
                saved = data["choices"][name]
                models[saved] = dict(id=saved, label="Tenue enregistrée", pack="Mes skins",
                                     path=data["restored"][name])
            self.models[name] = models
            if models:
                saved = data["choices"].get(name)
                default = "custom" if "custom" in models else list(models)[i % len(models)]
                choices[name] = saved if saved in models else default
        self.values = {"enabled": bool(data["enabled"]), "choices": choices}

    @property
    def page(self):
        return max(0, self.index - 1) // self.PAGE

    def command(self, key):
        if key in ("back", "skins"):
            return "return"
        if key in ("activate", "play"):
            return "apply"
        if key == "exit":
            return "exit"
        if key.startswith("skin:"):
            _, row, key = key.split(":")
            if row == "page":
                pages = (len(self.names) + self.PAGE - 1) // self.PAGE
                if pages:
                    self.index = ((self.page + (1 if key == "right" else -1)) % pages) * self.PAGE + 1
                return
            self.index = self.page * self.PAGE + int(row) if row != "0" else 0
        if key == "pack" and self.names:
            # R1 / F2 change de collection uniquement dans le vestiaire.
            self.index = self.index or 1
            name = self.names[self.index - 1]
            models = self.models[name]
            first = {}
            for model in models.values():
                first.setdefault(model["pack"], model["id"])
            if len(first) > 1:
                choices = self.values["choices"]
                position = list(first).index(models[choices[name]]["pack"])
                choices[name] = list(first.values())[(position + 1) % len(first)]
                self.values["enabled"] = True
            return
        if key in ("up", "down"):
            self.index = (self.index + (1 if key == "down" else -1)) % (len(self.names) + 1)
        elif key in ("left", "right"):
            if not self.index:
                self.values["enabled"] = not self.values["enabled"]
                return
            name = self.names[self.index - 1]
            models = list(self.models[name])
            if models:
                choices = self.values["choices"]
                pos = models.index(choices[name])
                choices[name] = models[(pos + (1 if key == "right" else -1)) % len(models)]
                self.values["enabled"] = True


def _front(path):
    """Assembler les faces du PNG Java. Les anciens formats partagent leurs membres."""
    from gi.repository import GdkPixbuf as Pix, GLib

    try:
        path = Path(path)
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 1024 * 1024:
            return None
        with path.open("rb") as stream:
            header = stream.read(24)
            if (header[:16] != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" or
                    struct.unpack(">II", header[16:]) not in ((64, 32), (64, 64))):
                return None
            loader = Pix.PixbufLoader.new_with_type("png")
            try:
                loader.write(header + stream.read(1024 * 1024))
            finally:
                loader.close()
            src = loader.get_pixbuf()
    except (OSError, GLib.Error, struct.error):
        return None
    if not src or src.get_width() != 64 or src.get_height() not in (32, 64):
        return None
    avatar = Pix.Pixbuf.new(Pix.Colorspace.RGB, True, 8, 16, 32)
    avatar.fill(0)

    def paste(u, v, w, h, x, y, mirror=False):
        tile = src.new_subpixbuf(u, v, w, h)
        if mirror:
            tile = tile.flip(True)
        tile.composite(avatar, x, y, w, h, x, y, 1, 1, Pix.InterpType.NEAREST, 255)

    legacy = src.get_height() == 32
    raw = src.get_pixels()
    stride = src.get_rowstride()

    def transparent(x, y):
        return src.get_has_alpha() and raw[y * stride + 4 * x + 3] < 128

    paste(8, 8, 8, 8, 4, 0)
    # Un vieux PNG intégralement opaque dans cette zone n'a pas de chapeau.
    if not legacy or any(transparent(x, y) for x in range(32, 64) for y in range(32)):
        paste(40, 8, 8, 8, 4, 0)
    width = 3 if not legacy and transparent(54, 20) and transparent(55, 20) else 4
    paste(20, 20, 8, 12, 4, 8)
    paste(44, 20, width, 12, 4 - width, 8)
    paste(4, 20, 4, 12, 4, 20)
    if legacy:
        paste(44, 20, 4, 12, 12, 8, True)
        paste(4, 20, 4, 12, 8, 20, True)
    else:
        paste(36, 52, width, 12, 12, 8)
        paste(20, 52, 4, 12, 8, 20)
        paste(20, 36, 8, 12, 4, 8)
        paste(44, 36, width, 12, 4 - width, 8)
        paste(52, 52, width, 12, 12, 8)
        paste(4, 36, 4, 12, 4, 20)
        paste(4, 52, 4, 12, 8, 20)
    return avatar


class Panel:
    def __init__(self, Gtk, root, unit, button, label, box, dispatch, pads, t):
        self.t = t
        from gi.repository import GdkPixbuf, Pango

        self.nearest = GdkPixbuf.InterpType.NEAREST
        self.unit = unit
        self.widget = box()
        root.pack_start(self.widget, True, True, 0)
        # L’aide sous l’aperçu peut occuper deux lignes à 720p.
        controls, preview = box(True, unit // 2), box(True, unit // 4)
        for part in (controls, preview):
            part.get_style_context().add_class("panel")
            self.widget.pack_start(part, part is preview, True, 0)
        controls.set_size_request(unit * 43, -1)

        def setting(i, caption, status=False):
            row = box(spacing=unit // 3)
            row.get_style_context().add_class("setting")
            row.set_valign(Gtk.Align.CENTER)
            controls.pack_start(row, not status, True, 0)
            face = Gtk.Image()
            nameplate = box(spacing=unit // 3)
            if not status:
                face.set_size_request(3 * unit, 7 * unit // 2)
                nameplate.pack_start(face, False, False, unit // 3)
            title = label(caption, "name")
            title.set_ellipsize(Pango.EllipsizeMode.END)
            nameplate.pack_start(title, True, True, unit // 3)
            # Un clic sur la tête sélectionne le pseudo sans changer de tenue.
            area = Gtk.EventBox()
            area.add(nameplate)
            area.set_visible_window(False)
            area.connect("button-press-event", lambda *_: dispatch(f"skin:{i}:select") or True)
            row.pack_start(area, True, True, 0)
            left = pads.button("LEFT", "", f"skin:{i}:left", "arrow")
            right = pads.button("RIGHT", "", f"skin:{i}:right", "arrow")
            value = button("", f"skin:{i}:right", "option")
            value.set_size_request(11 * unit, -1)
            for child in (left, value, right):
                row.pack_start(child, False, False, 0)
            return row, face, title, value

        self.rows = [setting(0, "Skins pour tous les modes", True)]
        self.nav = box(spacing=unit // 2)
        controls.pack_start(self.nav, False, False, 0)
        self.count = label("", "accent")
        self.nav.pack_start(self.count, True, True, 0)
        self.pages = box(spacing=unit // 3)
        self.nav.pack_end(self.pages, False, False, 0)
        self.nav.pack_end(pads.button("R1", t("Pack suivant"), "pack", "filter", "F2"), False, False, 0)
        # À la manette, les pseudos défilent avec Haut/Bas. Gauche/Droite change de tenue.
        self.pages.pack_start(pads.button("UP", "", "skin:page:left", "arrow"), False, False, 0)
        self.pages.pack_start(pads.button("DOWN", "", "skin:page:right", "arrow"), False, False, 0)
        for i in range(1, Selection.PAGE + 1):
            self.rows.append(setting(i, ""))
        controls.pack_end(label("Dans le monde, utilise Haut sur la croix directionnelle ou F5 pour voir ton personnage.",
                                "muted", True), False, False, 0)

        self.player = label("", "name")
        self.figure = Gtk.Image()
        self.title = label("", "name")
        self.pack = label("", "accent")
        self.tip = label("Le skin suit le pseudo choisi en rejoignant la partie.", "muted", True)
        self.enable_hint = pads.hint("RIGHT", t("Activer les skins"))
        for child in (self.player, self.figure, self.title, self.pack, self.tip, self.enable_hint):
            child.set_halign(Gtk.Align.CENTER)
            if isinstance(child, Gtk.Label):
                child.set_justify(Gtk.Justification.CENTER)
            preview.pack_start(child, child is self.figure, True, 0)
        preview.pack_end(pads.button("A", t("Appliquer"), "activate", "primary", "Enter"), False, False, 0)
        self.widget.show_all()
        self.widget.hide()
        self.widget.set_no_show_all(True)

    def show(self, data):
        self.form = Selection(data)
        self.values = self.form.values
        self.cache = {}
        self.widget.show()
        self._refresh()

    def hide(self):
        self.widget.hide()
        self.cache = {}

    def command(self, key):
        action = self.form.command(key)
        if not action:
            self._refresh()
        return action

    def _refresh(self):
        unit, form = self.unit, self.form
        enabled = form.values["enabled"]
        first = form.page * Selection.PAGE
        total = len(form.names)
        self.pages.set_visible(total > Selection.PAGE)
        self.count.set_text(self.t("CHOISIS PAR PSEUDO") if total <= Selection.PAGE else
                            self.t("PSEUDOS") + f"    {first + 1} – {min(first + Selection.PAGE, total)} / {total}")
        self.tip.set_visible(enabled)
        self.enable_hint.set_visible(not enabled)
        self.figure.clear()
        self.player.set_text("")
        self.title.set_text(self.t("Aperçu indisponible"))
        self.pack.set_text("")
        for line, (row, face, title, value) in enumerate(self.rows):
            index = first + line if line else 0
            row.set_visible(index <= total)
            if index > total:
                continue
            style = row.get_style_context()
            (style.add_class if form.index == index else style.remove_class)("selected")
            if not line:
                value.set_label(self.t("Activés" if enabled else "Désactivés"))
                continue
            name = form.names[index - 1]
            title.set_text(name)
            face.clear()
            models = form.models[name]
            if not models:
                value.set_label(self.t("Aucun skin"))
                continue
            key = form.values["choices"][name]
            skin = models[key]
            value.set_label(self.t(skin["label"])[:17])
            value.set_tooltip_text(self.t(skin["label"]))
            path = skin["path"]
            if path not in self.cache:
                self.cache[path] = _front(path)
            image = self.cache[path]
            if image:
                head = image.new_subpixbuf(4, 0, 8, 8)
                face.set_from_pixbuf(head.scale_simple(unit * 3, unit * 3, self.nearest))
            if index == max(form.index, 1):
                self.player.set_text(name)
                self.pack.set_text(f'{self.t(skin["pack"])}    ·    {list(models).index(key) + 1} / {len(models)}')
                if image:
                    scale = max(1, unit // 2)
                    self.figure.set_from_pixbuf(image.scale_simple(16 * scale, 32 * scale, self.nearest))
                    self.title.set_text(self.t(skin["label"])[:30])
