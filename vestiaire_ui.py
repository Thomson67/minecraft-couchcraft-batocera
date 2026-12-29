"""Choix des skins par pseudo. Le formulaire ne modifie aucun fichier du jeu."""

from pathlib import Path
import struct

import skin_java_ui


class SkinGrid:
    """Le curseur ne modifie pas la tenue du joueur avant validation."""
    COLUMNS = 8
    PAGE = COLUMNS * 3

    def __init__(self, models, current):
        self.keys = tuple(models)
        self.cursor = self.keys.index(current)
        self.starts = []
        previous = None
        for i, model in enumerate(models.values()):
            pack = model.get("pack")
            if not i or pack != previous:
                self.starts.append(i)
                previous = pack

    @property
    def page(self):
        return self.cursor // self.PAGE

    @property
    def pages(self):
        return (len(self.keys) + self.PAGE - 1) // self.PAGE

    @property
    def visible(self):
        start = self.page * self.PAGE
        return self.keys[start:start + self.PAGE]

    def move(self, key):
        n = len(self.keys)
        i = self.cursor
        if key in ("left", "right"):
            self.cursor = (i + (1 if key == "right" else -1)) % n
        elif key in ("up", "down"):
            row, column = divmod(i, self.COLUMNS)
            rows = (n + self.COLUMNS - 1) // self.COLUMNS
            row = (row + (1 if key == "down" else -1)) % rows
            self.cursor = min(n - 1, row * self.COLUMNS + column)
        elif key in ("skins", "pack", "page_up", "page_down"):
            page = (self.page + (1 if key in ("pack", "page_down") else -1)) % self.pages
            self.cursor = min(n - 1, page * self.PAGE + i % self.PAGE)
        elif key == "update":
            if len(self.starts) > 1:
                self.cursor = next((start for start in self.starts if start > i), 0)


class Selection:
    """Ligne 0 pour l'activation, puis une ligne par pseudo Couchcraft."""
    PAGE = 4

    def __init__(self, data):
        self.names = list(data["names"])
        self.index = 0
        self.grid = None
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
        self.java = None
        account = data.get("java")
        if account:
            # La ligne Microsoft et le pseudo local homonyme sont indépendants.
            self.java = "Microsoft · " + account["name"]
            self.names.insert(0, self.java)
            models = {None: dict(id=None, label="Skin du compte", path=None, pack="Minecraft Java")}
            models.update((s["id"], s) for s in data["skins"])
            if account.get("custom"):
                models["custom"] = dict(id="custom", label="PNG personnel", pack="Mes skins",
                                        path=account["custom"])
            saved = account.get("choice")
            if saved and saved not in models and account.get("restored"):
                models[saved] = dict(id=saved, label="Tenue enregistrée", pack="Mes skins",
                                     path=account["restored"])
            self.models[self.java] = models
            self.values["java"] = dict(name=account["name"], choice=saved if saved in models else None)

    def choice(self, name):
        if name == self.java:
            return self.values["java"]["choice"]
        return self.values["choices"][name]

    def _choose(self, name, key):
        if name == self.java:
            self.values["java"]["choice"] = key
        else:
            self.values["choices"][name] = key
        if key is not None:
            self.values["enabled"] = True

    @property
    def on_java(self):
        return bool(self.java and self.index == 1)

    @property
    def can_upload(self):
        return self.on_java and self.grid is None and self.choice(self.java) is not None

    @property
    def page(self):
        return max(0, self.index - 1) // self.PAGE

    def command(self, key):
        if key == "exit":
            return "exit"
        if self.grid is not None:
            grid = self.grid
            if key == "back":
                self.grid = None
                return
            if key.startswith("tile:"):
                slot = int(key.split(":")[1])
                if not 0 <= slot < len(grid.visible):
                    return
                grid.cursor = grid.page * grid.PAGE + slot
                key = "activate"
            if key == "activate":
                name = self.names[self.index - 1]
                self._choose(name, grid.keys[grid.cursor])
                self.grid = None
            else:
                grid.move(key)
            return
        if key in ("back", "skins"):
            return "return"
        if key == "play":
            return "apply"
        if key == "update" and self.can_upload:
            return "review_upload"
        if key.startswith("skin:"):
            _, row, key = key.split(":")
            if row == "page":
                pages = (len(self.names) + self.PAGE - 1) // self.PAGE
                if pages:
                    self.index = ((self.page + (1 if key == "right" else -1)) % pages) * self.PAGE + 1
                return
            index = self.page * self.PAGE + int(row) if row != "0" else 0
            if not 0 <= index <= len(self.names):
                return
            self.index = index
        if key == "activate":
            if not self.index:
                return "apply"
            name = self.names[self.index - 1]
            if self.models[name]:
                self.grid = SkinGrid(self.models[name], self.choice(name))
            return
        if key == "pack" and self.names:
            # R1 / F2 change de collection uniquement dans le vestiaire.
            self.index = self.index or 1
            name = self.names[self.index - 1]
            models = self.models[name]
            first = {}
            for model in models.values():
                first.setdefault(model.get("pack"), model["id"])
            if len(first) > 1:
                position = list(first).index(models[self.choice(name)].get("pack"))
                self._choose(name, list(first.values())[(position + 1) % len(first)])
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
                pos = models.index(self.choice(name))
                self._choose(name, models[(pos + (1 if key == "right" else -1)) % len(models)])


def _read_skin(path):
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
    return src


def _front(path):
    src = _read_skin(path)
    return _avatar(src) if src else None


def _avatar(src, variant=None):
    """Assembler les faces du PNG Java. Les anciens formats partagent leurs membres."""
    from gi.repository import GdkPixbuf as Pix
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
    width = 3 if (variant or skin_java_ui.model(src)) == "slim" else 4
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
    def __init__(self, Gtk, root, unit, button, label, box, dispatch, pads, t, accounts, changed):
        self.t = t
        from gi.repository import GdkPixbuf, Pango, GLib

        self.accounts, self.idle_add, self.changed = accounts, GLib.idle_add, changed
        self.review = None

        self.nearest = GdkPixbuf.InterpType.NEAREST
        self.icon_size = Gtk.IconSize
        self.pads = pads
        self.unit = unit
        self.widget = box()
        root.pack_start(self.widget, True, True, 0)
        self.stack = Gtk.Stack()
        self.stack.set_homogeneous(False)
        controls, preview = box(True, unit // 2), box(True, unit // 4)
        self.stack.add_named(controls, "players")
        self.confirmation = skin_java_ui.Confirmation(box, label, button, pads, t, unit)
        self.stack.add_named(self.confirmation.widget, "upload")
        for part in (self.stack, preview):
            part.get_style_context().add_class("panel")
            self.widget.pack_start(part, part is preview, True, 0)
        self.stack.set_size_request(unit * 47, -1)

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
            area = Gtk.EventBox()
            area.add(nameplate)
            area.set_visible_window(False)
            action = f"skin:{i}:activate" if i else "skin:0:right"
            area.connect("button-press-event", lambda *_: dispatch(action) or True)
            row.pack_start(area, True, True, 0)
            left = pads.button("LEFT", "", f"skin:{i}:left", "arrow")
            right = pads.button("RIGHT", "", f"skin:{i}:right", "arrow")
            value = button("", action, "option")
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

        browser = box(True, unit // 2)
        self.stack.add_named(browser, "grid")
        toolbar = box(spacing=unit // 2)
        browser.pack_start(toolbar, False, False, 0)
        self.previous = pads.button("L1", t("Page précédente"), "page_up", "filter", "F1")
        self.next = pads.button("R1", t("Page suivante"), "page_down", "filter", "F2")
        self.position = label("", "accent")
        self.position.set_xalign(.5)
        toolbar.pack_start(self.previous, False, False, 0)
        toolbar.pack_start(self.position, True, True, 0)
        toolbar.pack_end(self.next, False, False, 0)
        tiles = Gtk.Grid(column_homogeneous=True, row_homogeneous=True,
                         column_spacing=unit // 3, row_spacing=unit // 3)
        browser.pack_start(tiles, True, True, 0)
        self.cells = []
        for i in range(SkinGrid.PAGE):
            tile = Gtk.Button()
            tile.set_can_focus(False)
            tile.get_style_context().add_class("skin-cell")
            tile.connect("clicked", lambda _, slot=i: dispatch(f"tile:{slot}"))
            picture = Gtk.Image()
            tile.add(picture)
            tiles.attach(tile, i % SkinGrid.COLUMNS, i // SkinGrid.COLUMNS, 1, 1)
            self.cells.append((tile, picture))

        self.player = label("", "name")
        self.figure = Gtk.Image()
        self.title = label("", "name")
        self.pack = label("", "accent")
        self.tip = label("Le skin suit le pseudo choisi en rejoignant la partie.", "muted", True)
        self.enable_hint = pads.hint("RIGHT", t("Activer les skins"))
        self.worn = label("", "accent")
        for child in (self.player, self.figure, self.title, self.pack, self.tip, self.enable_hint, self.worn):
            child.set_halign(Gtk.Align.CENTER)
            if isinstance(child, Gtk.Label):
                child.set_justify(Gtk.Justification.CENTER)
                if child is not self.tip:
                    child.set_ellipsize(Pango.EllipsizeMode.END)
                    child.set_max_width_chars(28)
            preview.pack_start(child, child is self.figure, True, 0)
        self.apply = pads.button("START", t("Appliquer"), "play", shortcut="F8")
        self.upload = pads.button("X", t("Profil Java"), "update", shortcut="F5")
        self.choose = pads.button("A", t("Grille des skins"), "activate", "primary", "Enter")
        preview.pack_end(self.apply, False, False, 0)
        preview.pack_end(self.upload, False, False, 0)
        preview.pack_end(self.choose, False, False, 0)
        self.widget.show_all()
        self.widget.hide()
        self.widget.set_no_show_all(True)

    def show(self, data):
        self.form = Selection(data)
        self.review = None
        self.identity = self.accounts.skin_identity() if self.form.java else None
        if self.identity and self.identity[0] != self.form.values["java"]["name"]:
            self.identity = None
        # Le premier joueur peut ouvrir la grille dès son arrivée dans le vestiaire.
        self.form.index = 1 if self.form.names else 0
        self.values = self.form.values
        self.cache = {}
        self.drawn = None
        self.widget.show()
        self._refresh()

    def hide(self):
        self.widget.hide()
        self.review = self.identity = None
        self.cache = {}
        self.drawn = None

    def command(self, key):
        if self.review:
            action = self.review.command(key)
            if action == "exit":
                return action
            if action == "close":
                self.review = None
            self._refresh()
            if action == "send":
                self.review.start(self.accounts, self.idle_add, self._sent)
            return
        action = self.form.command(key)
        if action == "review_upload":
            name = self.form.java
            skin = self.form.models[name][self.form.choice(name)]
            self.review = skin_java_ui.Review(self.identity, skin, _read_skin(skin["path"]))
            action = None
        if not action:
            self._refresh()
        return action

    def _sent(self, review, result, status):
        if review is self.review:
            review.state, review.status = result, status
            self._refresh()
            self.changed()

    def _image(self, skin):
        path = skin["path"]
        if path is None:
            return None
        if path not in self.cache:
            self.cache[path] = _front(path)
        return self.cache[path]

    def _preview(self, name, skin, image, index, total):
        self.player.set_text(name)
        self.title.set_text(self.t(skin["label"]))
        self.title.set_tooltip_text(self.t(skin["label"]))
        self.pack.set_text(f'{self.t(skin["pack"])}    ·    {index + 1} / {total}')
        self.figure.clear()
        if image:
            # La ligne Microsoft affiche aussi le bouton Profil Java sous l'aperçu.
            compact = self.form.can_upload and not self.review
            scale = max(1, 3 * self.unit // 8 if compact else self.unit // 2)
            self.figure.set_from_pixbuf(image.scale_simple(16 * scale, 32 * scale, self.nearest))
        elif skin["path"] is None:
            self.figure.set_from_icon_name("avatar-default", self.icon_size.DIALOG)
        else:
            self.figure.set_from_icon_name("image-missing", self.icon_size.DIALOG)
            self.pack.set_text(self.t("Aperçu indisponible"))

    def _refresh_grid(self):
        form = self.form
        grid = form.grid
        name = form.names[form.index - 1]
        models = form.models[name]
        active = form.choice(name)
        selected = grid.keys[grid.cursor]
        self.worn.set_text(self.t("Tenue actuelle") if active == selected else "")
        self._preview(name, models[selected], self._image(models[selected]), grid.cursor, len(grid.keys))
        # Les 24 boutons sont réutilisés. Ne recalculer les miniatures qu'au changement de page.
        if self.drawn != (name, grid.page, active):
            self.position.set_text(f"{grid.page + 1} / {grid.pages}")
            self.previous.set_sensitive(grid.pages > 1)
            self.next.set_sensitive(grid.pages > 1)
            keys = grid.visible
            scale = max(1, self.unit // 5)
            for slot, (tile, picture) in enumerate(self.cells):
                style = tile.get_style_context()
                style.remove_class("equipped")
                tile.set_sensitive(slot < len(keys))
                tile.set_opacity(1 if slot < len(keys) else 0)
                if slot >= len(keys):
                    picture.clear()
                    tile.set_tooltip_text(None)
                    tile.get_accessible().set_name("")
                    continue
                key = keys[slot]
                skin = models[key]
                caption = self.t(skin["label"])
                if active == key:
                    style.add_class("equipped")
                    caption += " · " + self.t("Tenue actuelle")
                tile.set_tooltip_text(caption)
                tile.get_accessible().set_name(caption)
                image = self._image(skin)
                if image:
                    picture.set_from_pixbuf(image.scale_simple(16 * scale, 32 * scale, self.nearest))
                elif skin["path"] is None:
                    picture.set_from_icon_name("avatar-default", self.icon_size.LARGE_TOOLBAR)
                else:
                    picture.set_from_icon_name("image-missing", self.icon_size.LARGE_TOOLBAR)
            self.drawn = (name, grid.page, active)
        for slot, (tile, _) in enumerate(self.cells):
            style = tile.get_style_context()
            (style.add_class if slot == grid.cursor % grid.PAGE else style.remove_class)("selected")

    def _refresh(self):
        unit, form = self.unit, self.form
        enabled = form.values["enabled"]
        browsing = form.grid is not None
        self.upload.set_visible(form.can_upload and not self.review)
        if self.review:
            self.stack.set_visible_child_name("upload")
            for widget in (self.apply, self.choose, self.worn, self.tip, self.enable_hint):
                widget.hide()
            review = self.review
            self.confirmation.show(review, form.values["java"]["name"])
            image = _avatar(review.src, review.variant) if review.src else None
            self._preview(form.java, review.skin, image, 0, 1)
            self.pack.set_text(self.t("Bras fins" if review.variant == "slim" else "Bras classiques"))
            return
        self.stack.set_visible_child_name("grid" if browsing else "players")
        self.apply.set_visible(not browsing)
        self.pads.change(self.apply, self.t("Appliquer en local" if form.java else "Appliquer"))
        self.choose.set_visible(bool(form.index))
        self.choose.set_sensitive(bool(form.index and form.models[form.names[form.index - 1]]))
        self.pads.change(self.choose, self.t("Choisir" if browsing else "Grille des skins"))
        self.worn.set_visible(browsing)
        self.tip.set_visible(not browsing and (enabled or bool(form.index)))
        if form.on_java:
            tip = ("Sur cette Batocera uniquement. Profil Java permet de changer le skin en ligne."
                   if form.can_upload else "Choisis une tenue dans la grille ou garde ton skin Minecraft.")
        else:
            tip = "Le skin suit le pseudo choisi en rejoignant la partie."
        self.tip.set_text(self.t(tip))
        self.enable_hint.set_visible(not browsing and not enabled and not form.index)
        if browsing:
            self._refresh_grid()
            return
        first = form.page * Selection.PAGE
        total = len(form.names)
        self.pages.set_visible(total > Selection.PAGE)
        self.count.set_text(self.t("CHOISIS PAR PSEUDO") if total <= Selection.PAGE else
                            self.t("PSEUDOS") + f"    {first + 1} – {min(first + Selection.PAGE, total)} / {total}")
        self.figure.clear()
        self.player.set_text("")
        self.title.set_text(self.t("Aperçu indisponible"))
        self.title.set_tooltip_text(None)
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
            key = form.choice(name)
            skin = models[key]
            value.set_label(self.t(skin["label"])[:17])
            value.set_tooltip_text(self.t(skin["label"]))
            image = self._image(skin)
            if image:
                head = image.new_subpixbuf(4, 0, 8, 8)
                face.set_from_pixbuf(head.scale_simple(unit * 3, unit * 3, self.nearest))
            elif skin["path"] is None:
                face.set_from_icon_name("avatar-default", self.icon_size.LARGE_TOOLBAR)
            if index == max(form.index, 1):
                self._preview(name, skin, image, list(models).index(key), len(models))
