"""Choix des skins par pseudo. Le formulaire ne modifie aucun fichier du jeu."""

from pathlib import Path
import struct
import threading

import skin_java_ui
import wine_fox
import ysm_collection
import ysm_portraits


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


class ModelGrid(SkinGrid):
    """Un brouillon par place dans l'écran partagé, indépendant des pseudos PNG."""
    COLUMNS = 3
    PAGE = COLUMNS * 2

    def __init__(self, data):
        self.items = {"": dict(id="", name="Skin classique", preview=None)}
        self.items.update((m["id"], m) for m in data["items"] if m["id"])
        self.selected = [key if key in self.items and key != wine_fox.ACTION else "" for key in data["selected"]]
        self.player = 0
        self.ysm = {k: v for k, v in self.items.items() if k in ysm_collection.MODELS}
        self.portrait_root = data.get("portrait_root")
        self.requested = set()
        self.ysm_only = False
        super().__init__(self.items, self.selected[0])

    def switch(self, player):
        self.player = player % len(self.selected)
        selected = self.selected[self.player]
        self.cursor = self.keys.index(selected) if selected in self.keys else 0

    def toggle_ysm(self):
        if not self.ysm:
            return
        self.ysm_only = not self.ysm_only
        choices = self.ysm if self.ysm_only else self.items
        current = self.selected[self.player]
        super().__init__(choices, current if current in choices else next(iter(choices)))

    @property
    def count(self):
        if self.ysm_only:
            return len(self.ysm)
        return len(self.items) - 1 - int(wine_fox.ACTION in self.items)

    @property
    def has_fox(self):
        return next(iter(wine_fox.MODELS)) in self.items

    def add_fox(self, items):
        """Insérer la collection après sa tuile sans perdre les choix en cours."""
        entries = list(self.items.items())
        at = self.keys.index(wine_fox.ACTION)
        entries[at] = wine_fox.ACTION, dict(self.items[wine_fox.ACTION], preview=items[0]["preview"])
        entries[at+1:at+1] = [(item["id"], item) for item in items]
        self.items = dict(entries)
        super().__init__(self.items, items[0]["id"])

    def command(self, key):
        if key.startswith("player:"):
            self.switch(int(key.split(":")[1]))
        elif key in ("skins", "pack"):
            self.switch(self.player + (1 if key == "pack" else -1))
        elif key in ("graphics", "filter"):
            self.toggle_ysm()
        elif key == "update":
            self.selected[:] = [""] * len(self.selected)
            if self.ysm_only:
                self.toggle_ysm()
            self.cursor = 0
        elif key.startswith("tile:") or key == "activate":
            if key != "activate":
                slot = int(key.split(":")[1])
                if not 0 <= slot < len(self.visible):
                    return
                self.cursor = self.page * self.PAGE + slot
            key = self.keys[self.cursor]
            if key == wine_fox.ACTION:
                if not self.has_fox:
                    return "wine_fox"
                self.cursor = self.keys.index(next(iter(wine_fox.MODELS)))
                return
            self.selected[self.player] = key
        else:
            self.move(key)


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
        self.avatars = ModelGrid(data["modeles_3d"]) if data.get("modeles_3d") else None
        self.on_avatars = False
        if self.avatars:
            self.values["modeles_3d"] = self.avatars.selected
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
        return bool(self.java and self.index == 1 and not self.on_avatars)

    @property
    def can_upload(self):
        return self.on_java and self.grid is None and self.choice(self.java) is not None

    @property
    def page(self):
        return max(0, self.index - 1) // self.PAGE

    def command(self, key):
        if key == "exit":
            return "exit"
        if self.avatars and not self.grid and key in ("avatars", "uninstall"):
            self.on_avatars = not self.on_avatars
            self.avatars.switch(self.avatars.player)
            return
        if self.on_avatars:
            if key == "back":
                if self.avatars.ysm_only:
                    self.avatars.toggle_ysm()
                else:
                    self.on_avatars = False
            elif key == "play":
                return "apply"
            else:
                return self.avatars.command(key)
            return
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


# Repères de navigation pendant le chargement ou en l'absence de réseau. Seuls
# ces tracés intégrés à l'interface sont confiés au lecteur SVG.
_EMBLEMS = {
    "bonus-escanor": ("#ffd36b", "M32 22a10 10 0 1 1 0 20a10 10 0 1 1 0-20M32 11v5m0 32v5"
                      "M11 32h5m32 0h5M17 17l4 4m22 22 4 4M17 47l4-4m22-22 4-4"),
    "bonus-changli": ("#ff8e86", "M31 51C9 46 20 24 20 24S21 32 26 33C30 26 28 20 26 13"
                      "Q39 19 40 33L44 25Q55 44 35 51Q41 44 32 36Q24 45 31 51Z"),
    "bonus-wukong": ("#ffb568", "M14 45 45 14 50 19 19 50ZM20 39 25 44M39 20 44 25"
                     "M19 15V25M14 20H24M45 37V47M40 42H50"),
    "bonus-teio": ("#d5a2ff", "M22 48C9 27 22 15 32 15S55 27 42 48H34V42C46 25 31 17 26 29"
                   "Q23 34 30 42V48ZM19 32h1m24 0h1M24 22h1m14 0h1"),
}


def _emblem(key, size):
    from gi.repository import GdkPixbuf as Pix, GLib
    color, path = _EMBLEMS[key]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
           '<path d="M32 2L58 17V47L32 62L6 47V17Z" fill="#192b3a" '
           f'stroke="{color}" stroke-opacity=".5"/>'
           f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.6" '
           'stroke-linecap="round" stroke-linejoin="round"/></svg>')
    try:
        loader = Pix.PixbufLoader.new_with_type("svg")
        loader.set_size(size, size)
        loader.write(svg.encode())
        loader.close()
        return loader.get_pixbuf()
    except GLib.Error:
        return None


def _read_model(path, size):
    """Charger une vignette PNG bornée, jamais le modèle lui-même dans GTK."""
    from gi.repository import GdkPixbuf as Pix, GLib

    try:
        path = Path(path)
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 4 * 1024 * 1024:
            return None
        fmt, width, height = Pix.Pixbuf.get_file_info(str(path))
        if not fmt or fmt.get_name() != "png" or not (0 < width <= 2048 and 0 < height <= 2048):
            return None
        return Pix.Pixbuf.new_from_file_at_scale(str(path), size, size, True)
    except (OSError, GLib.Error, ValueError):
        return None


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
        self.models_button = pads.button("Y", t("Personnages 3D"), "avatars", "filter", "F7")
        self.nav.pack_start(self.models_button, False, False, 0)
        self.pages = box(spacing=unit // 3)
        self.nav.pack_end(self.pages, False, False, 0)
        self.nav.pack_end(pads.button("R1", t("Pack suivant"), "pack", "filter", "F2"), False, False, 0)
        # À la manette, les pseudos défilent avec Haut/Bas. Gauche/Droite change de tenue.
        self.pages.pack_start(pads.button("UP", "", "skin:page:left", "arrow"), False, False, 0)
        self.pages.pack_start(pads.button("DOWN", "", "skin:page:right", "arrow"), False, False, 0)
        for i in range(1, Selection.PAGE + 1):
            self.rows.append(setting(i, ""))
        self.advice = label("", "muted", True)
        controls.pack_end(self.advice, False, False, 0)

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

        models = box(True, unit // 3)
        self.stack.add_named(models, "avatars")
        slots = box(spacing=unit // 3)
        models.pack_start(slots, False, False, 0)
        slots.pack_start(pads.button("L1", "", "skins", "arrow", "F1"), False, False, 0)
        tabs = box(spacing=unit // 3)
        tabs.set_homogeneous(True)
        slots.pack_start(tabs, True, True, 0)
        self.players = []
        for i in range(4):
            tab = button("", f"player:{i}", "filter")
            tab.get_child().set_ellipsize(Pango.EllipsizeMode.END)
            tab.get_child().set_single_line_mode(True)
            self.players.append(tab)
            tabs.pack_start(tab, True, True, 0)
        slots.pack_end(pads.button("R1", "", "pack", "arrow", "F2"), False, False, 0)
        self.notice = label("", "warning", True)
        models.pack_start(self.notice, False, False, 0)
        mosaic = Gtk.Grid(column_homogeneous=True, row_homogeneous=True,
                          column_spacing=unit // 3, row_spacing=unit // 3)
        models.pack_start(mosaic, True, True, 0)
        self.model_tiles = []
        for i in range(ModelGrid.PAGE):
            tile = Gtk.Button()
            tile.set_can_focus(False)
            tile.get_style_context().add_class("skin-cell")
            tile.connect("clicked", lambda _, slot=i: dispatch(f"tile:{slot}"))
            contents = box(True, 0)
            picture, caption = Gtk.Image(), label("", "legend")
            caption.set_xalign(.5)
            caption.set_ellipsize(Pango.EllipsizeMode.END)
            caption.set_single_line_mode(True)
            contents.pack_start(picture, True, True, 0)
            contents.pack_start(caption, False, False, 0)
            tile.add(contents)
            container = tile
            if i == ModelGrid.PAGE - 1:
                # Avec la collection de base, la dernière case explique l'import.
                self.extra = container = Gtk.Stack()
                self.extra.set_homogeneous(False)
                self.extra.add_named(tile, "tile")
                info = box(True, unit // 4)
                info.set_valign(Gtk.Align.CENTER)
                for text, style in (("Import .ysm", "accent"),
                                    ("/userdata/saves/\nminecraft/skins/\nmes-modeles-3d/", "muted")):
                    line = label(text, style)
                    line.set_xalign(.5)
                    line.set_justify(Gtk.Justification.CENTER)
                    info.pack_start(line, False, False, 0)
                self.extra.add_named(info, "import")
            mosaic.attach(container, i % ModelGrid.COLUMNS, i // ModelGrid.COLUMNS, 1, 1)
            self.model_tiles.append((tile, picture, caption))
        toolbar = box(spacing=unit // 3)
        models.pack_end(toolbar, False, False, 0)
        toolbar.pack_start(pads.button("Y", t("Skins"), "avatars", "filter", "F7"), False, False, 0)
        self.ysm_button = pads.button("R3", "YSM", "graphics", "filter", "F6")
        toolbar.pack_start(self.ysm_button, False, False, 0)
        self.reset = pads.button("X", t("Retirer pour tous"), "update", "filter", "F5")
        toolbar.pack_start(self.reset, False, False, 0)
        self.model_pages = box(spacing=unit // 3)
        toolbar.pack_end(self.model_pages, False, False, 0)
        self.page_number = label("", "accent")
        for child in (pads.button("LEFT", "", "page_up", "arrow", "Page Up"), self.page_number,
                      pads.button("RIGHT", "", "page_down", "arrow", "Page Down")):
            self.model_pages.pack_start(child, False, False, 0)

        self.player = label("", "name")
        self.figure = Gtk.Image()
        self.title = label("", "name")
        self.title.set_single_line_mode(True)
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

    def _request_portrait(self, grid, key):
        if (key not in ysm_portraits.FRONTS or not grid.portrait_root or
                key in grid.requested or grid.items[key]["preview"]):
            return
        grid.requested.add(key)

        def display(path):
            # La case a pu changer de personnage, de page ou de joueur.
            if self.form.avatars is not grid or not self.widget.get_visible():
                return False
            grid.items[key]["preview"] = path
            if self.form.on_avatars and key in grid.visible:
                self._refresh_models()
            return False

        def fetch():
            path = ysm_portraits.load(grid.portrait_root, key)
            if path:
                self.idle_add(display, path)

        threading.Thread(target=fetch, daemon=True).start()

    def _model_picture(self, widget, item, size):
        path = item["preview"]
        if path or item["id"] in _EMBLEMS:
            key = path or item["id"], size
            if key not in self.cache:
                self.cache[key] = _read_model(path, size) if path else _emblem(item["id"], size)
            if self.cache[key]:
                widget.set_from_pixbuf(self.cache[key])
                return
        icon = {wine_fox.ACTION: "folder-download", "": "avatar-default"}.get(item["id"], "package-x-generic")
        widget.set_from_icon_name(icon, self.icon_size.DIALOG)
        widget.set_pixel_size(size // 2)

    def _refresh_models(self):
        t, grid = self.t, self.form.avatars
        self.stack.set_visible_child_name("avatars")
        for index, tab in enumerate(self.players):
            name = t(grid.items[grid.selected[index]]["name"])
            title = f'{t("J")}{index + 1} · {name}'
            tab.get_child().set_text(title)
            tab.get_accessible().set_name(title)
            tab.set_tooltip_text(title)
            style = tab.get_style_context()
            (style.add_class if index == grid.player else style.remove_class)("selected")
        self.model_pages.set_visible(grid.pages > 1)
        self.page_number.set_text(f"{grid.page + 1} / {grid.pages}")
        self.ysm_button.set_visible(bool(grid.ysm))
        self.pads.change(self.ysm_button, t("Tous") if grid.ysm_only else "YSM")
        self.reset.set_sensitive(any(grid.selected))
        self.notice.set_text(t("Les modèles 3D ont leur propre relief et leurs animations. "
                               "En équiper un suspend les animations Fluides pour tous."))
        active = grid.selected[grid.player]
        selected = grid.keys[grid.cursor]
        self.extra.set_visible_child_name("tile" if grid.ysm_only or len(grid.visible) == grid.PAGE else "import")
        for slot, (tile, picture, caption) in enumerate(self.model_tiles):
            visible = slot < len(grid.visible)
            tile.set_sensitive(visible)
            tile.set_opacity(1 if visible else 0)
            if not visible:
                tile.get_accessible().set_name("")
                tile.set_tooltip_text(None)
                picture.clear()
                caption.set_text("")
                continue
            key = grid.visible[slot]
            item = grid.items[key]
            style = tile.get_style_context()
            (style.add_class if key == selected else style.remove_class)("selected")
            (style.add_class if key == active else style.remove_class)("equipped")
            text = t(item["name"])
            caption.set_text(("✓  " if key == active else "") + text)
            if key == active:
                text += " · " + t("Tenue actuelle")
            tile.set_tooltip_text(text)
            tile.get_accessible().set_name(text)
            self._request_portrait(grid, key)
            self._model_picture(picture, item, 6 * self.unit)
        item = grid.items[selected]
        self.player.set_text(f'{t("Joueur")} {grid.player + 1}')
        self._model_picture(self.figure, item, 12 * self.unit)
        self.title.set_text(t(item["name"]))
        self.title.set_tooltip_text(t(item["name"]))
        self.pack.set_text(item.get("pack") or (t("3D expérimentale · Locale") if selected else t("Skins")))
        self.worn.set_visible(True)
        self.worn.set_text(t("Tenue actuelle") if active == selected else "")
        self.tip.set_visible(True)
        self.tip.set_text(t("Le modèle remplace le skin sur cette Batocera. Ton profil Java reste intact."
                            if selected else "Ce joueur garde son skin habituel."))
        self.enable_hint.hide()
        self.choose.show()
        self.choose.set_sensitive(True)
        self.pads.change(self.choose, t("Choisir"))
        self.apply.show()
        self.pads.change(self.apply, t("Appliquer en local"))
        if selected in ysm_portraits.FRONTS and selected in grid.requested:
            if item["preview"]:
                self.pack.set_text(item["pack"] + " · 9Minecraft")
            else:
                self.tip.set_text(t("L’emblème reste visible en attendant l’aperçu de 9Minecraft. Tu peux déjà choisir ce personnage."))
        if selected == wine_fox.ACTION:
            self.pack.set_text(f"{len(wine_fox.MODELS)} " + t("modèles 3D"))
            self.tip.set_text(t("Parcours les personnages Wine Fox et choisis une tenue par joueur."
                                if grid.has_fox else
                                "Installe les 22 personnages avec leurs animations et bruitages, sans les musiques."))
            self.pads.change(self.choose, t("Parcourir" if grid.has_fox else "Installer"))

    def add_fox(self, items):
        self.form.avatars.add_fox(items)
        self._refresh()

    def _refresh(self):
        unit, form = self.unit, self.form
        enabled = form.values["enabled"]
        browsing = form.grid is not None
        self.upload.set_visible(form.can_upload and not self.review)
        if form.on_avatars:
            self._refresh_models()
            return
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
        self.models_button.set_visible(bool(form.avatars))
        active = 0
        if form.avatars:
            active = sum(bool(key) for key in form.avatars.selected)
            self.pads.change(self.models_button, self.t("Personnages 3D") + (f" · {active}/4" if active else ""))
        self.advice.set_text(self.t("La 3D masque les skins des joueurs concernés. Pour les revoir, "
                                   "choisis Skin classique dans Personnages 3D." if active else
                                   "Dans le monde, utilise Haut sur la croix directionnelle ou F5 pour voir ton personnage."))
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
