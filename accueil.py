"""Accueil du port. La sélection du joueur est distincte du curseur du catalogue."""
from pathlib import Path
from langues import LANGUAGES
from zipfile import BadZipFile, ZipFile


ART = Path(__file__).resolve().parent / "interface"
FILES = ("accueil.py", "musique.py", "paysage.py", "interface/lac.jpg", "interface/lac-calques.png",
         "interface/Jersey10-Regular.ttf", "interface/OFL.txt")
HOME = (("play", "JOUER"), ("modes", "MODE DE JEU"), ("online", "ONLINE"),
        ("settings", "PARAMÈTRES"), ("guide", "AIDE"))
SETTINGS = (("graphics", "Lancement et graphismes"), ("skins", "Skins"), ("language", "Langue"),
            ("voice", "Chat vocal"), ("network", "Réseau"), ("accounts", "Comptes"),
            ("updates", "Mises à jour automatiques"), ("music", "Musique du menu"), ("animation", "Fond animé"))
LANGUAGE = tuple(LANGUAGES.items())


class Navigation:
    def __init__(self, language="fr"):
        self.language = language
        self.active = "classic"
        self.page = "home"
        self.index = 0

    @property
    def rows(self):
        if self.page == "language":
            return LANGUAGE
        return SETTINGS if self.page == "settings" else HOME

    def choose(self, item):
        if item["status"] in ("classic", "installed"):
            self.active = item["id"]
            self.page, self.index = "home", 0

    def sync(self, entries):
        # Le joueur a pu retirer le profil actif depuis la liste des modes.
        if not any(row["id"] == self.active and row["status"] in ("classic", "installed")
                   for row in entries):
            self.active = "classic"

    def command(self, key):
        if key == "exit":
            return "exit"
        if key == "back":
            if self.page == "home":
                return "exit"
            if self.page == "language":
                self.page, self.index = "settings", 2
                return "refresh"
            self.index = next(i for i, (name, _) in enumerate(HOME) if name == self.page)
            self.page = "home"
            return "refresh"
        if key in ("up", "down"):
            self.index = (self.index + (1 if key == "down" else -1)) % len(self.rows)
            return "refresh"
        if key.startswith("home:"):
            self.index = int(key.partition(":")[2])
            key = "activate"
        if self.page == "language":
            return "save_language" if key == "activate" else None
        if self.page == "settings" and key in ("left", "right") and self.rows[self.index][0] in ("music", "animation", "updates"):
            return self.rows[self.index][0]
        if key == "activate":
            key = self.rows[self.index][0]
        if key == "language":
            self.page, self.index = "language", list(LANGUAGES).index(self.language)
            return "refresh"
        if key in ("settings", "modes"):
            self.page, self.index = key, 0
            return "refresh"
        if key in ("guide", "play", "graphics", "skins", "online", "voice", "network", "accounts", "music", "animation", "updates"):
            return key


def register_font():
    """Police privée au processus. Le thème reste utilisable sans Fontconfig."""
    import ctypes as c
    import os
    try:
        fc = c.CDLL("libfontconfig.so.1")
        fc.FcConfigAppFontAddFile.argtypes = [c.c_void_p, c.c_char_p]
        return bool(fc.FcConfigAppFontAddFile(None, os.fsencode(ART / "Jersey10-Regular.ttf")))
    except (OSError, AttributeError):
        return False


def logo_bytes(base):
    """Le logo du jeu installé reste dans son JAR, y compris après une mise à jour."""
    versions = base.data_dir(base.ROOT) / "shared/versions"
    jar = versions / base.VERSION / (base.VERSION + ".jar")
    try:
        with ZipFile(jar) as archive:
            image = archive.getinfo("assets/minecraft/textures/gui/title/minecraft.png")
            if 0 < image.file_size <= 1024 * 1024:
                return archive.read(image)
    except (OSError, KeyError, BadZipFile, RuntimeError, ValueError):
        pass
    return None


def stylesheet(unit, font):
    face = '"Jersey 10", sans-serif' if font else 'sans-serif'
    size = int(unit * (1.95 if font else 1.24))
    border = max(1, unit // 10)
    lift = max(3, unit // 4)
    return f"""
    .landscape {{
      background-color: #102037;
      background-image: linear-gradient(to right, rgba(6,15,28,.32), rgba(7,17,31,.10) 66%),
                        linear-gradient(to top, rgba(2,10,21,.68), transparent 25%),
                        url("{(ART / 'lac.jpg').as_uri()}");
      background-size: cover;
      background-position: center;
    }}
    .brand {{
      font-family: {face}; font-size: {int(unit * (5.36 if font else 3.14))}px;
      color: #f0f3f5; font-weight: bold;
      text-shadow: 0 {border*2}px #b0bfce, 0 {lift+1}px #657688, 0 {lift*2}px #050f1a;
    }}
    .edition {{ font-size: {int(unit*.88)}px; letter-spacing: {max(2,unit//4)}px;
      font-weight: bold; color: #e6f4f8; text-shadow: 0 2px #071328; }}
    .rule {{ min-height: {border}px; background-color: rgba(209,235,255,.50); }}
    button.launch {{
      background-color: rgba(23,39,58,.93); border: {border}px solid #08101b;
      border-radius: {border*2}px; padding: 0 {int(unit*1.35)}px {lift}px;
      box-shadow: inset 0 {border*2}px rgba(202,225,249,.24),
                  inset 0 -{lift}px rgba(3,9,20,.62), 0 {border}px rgba(0,0,0,.4);
    }}
    button.launch:hover {{ background-color: #31455b; border-color: #a4bbca; }}
    button.launch.current, button.launch.current:hover {{
      border-color: #e6ffd5; background-color: #40872e;
      box-shadow: inset 0 {border*3}px #78bb52, inset 0 -{lift}px #235321,
                  0 0 0 {border*2}px #0b1c19, 0 {lift}px {lift*2}px rgba(0,0,0,.3);
    }}
    .launch label {{ color: #fafcff; text-shadow: 0 2px rgba(0,0,0,.54); }}
    .launch .menu-name {{
      font-family: {face}; font-weight: {"normal" if font else "bold"}; font-size: {size}px;
    }}
    .launch .sub-name {{ font-size: {int(unit * (1.72 if font else 1.04))}px; }}
    .launch .mode-name {{ color: #bfdaec; font-size: {int(unit*.96)}px; }}
    .launch.current .mode-name {{ color: #ecffd9; }}
    .launch .more {{ font-size: {unit*3//2}px; color: #e0ecf4; font-weight: bold; }}
    .front .legend, button.leave label {{
      font-size: {int(unit*.95)}px; font-weight: bold; color: #e6ecf2; text-shadow: 0 2px #091528;
    }}
    button.leave {{ padding: {unit//3}px {unit//2}px; background-color: transparent; }}
    button.leave:hover {{ background-color: rgba(10,21,35,.76); border-color: #c1e0f6; }}
    .front .version {{ color: #c4d2e0; font-size: {int(unit*.9)}px; text-shadow: 0 1px #0f1822; }}
    .front .notice {{ color: #ffffff; font-weight: bold; background-color: rgba(9,19,33,.93);
                          padding: {unit//2}px; border-radius: 3px; }}
    """


# Petits pictogrammes monochromes sur une grille de 24 unités.
ICONS = {
    "updates": "M10 1h4v10h4l-6 6-6-6h4zM2 14h3v6h14v-6h3v9H2z",
    "accounts": "M8 2h8v2h2v6h-2v2H8v-2H6V4h2zM5 14h14v2h3v6H2v-6h3z",
    "music": "M9 5l12-3v14a4 4 0 1 1-3-4V7l-6 2v10a4 4 0 1 1-3-4z",
    "animation": "M1 3h22v18H1zm2 2v13l5-8 4 6 3-4 6 6V5zm12 2h3v3h-3z",
    "network": "M7 1h10v7h-4v3h7v4h3v8h-8v-8h3v-2H6v2h3v8H1v-8h3v-4h7V8H7zM9 3v3h6V3zM3 17v4h4v-4zM17 17v4h4v-4z",
    "language": "M2 3h7V1h3v2h7v3h-3l-3 6 2 2-2 2-3-2-5 5-2-2 5-5-3-4h3l2 2 2-4H2zm12 9h4l5 11h-3l-1-3h-6l-1 3H9zm2 2-2 4h4z",
    "online": "M12 1a11 11 0 1 1 0 22 11 11 0 0 1 0-22zM3 11h4q0-4 2-7-5 2-6 7zm6 0h6q0-5-3-8-3 3-3 8zm8 0h4q-1-5-6-7 2 3 2 7zM3 13q1 5 6 7-2-3-2-7zm6 0q0 5 3 8 3-3 3-8zm8 0q0 4-2 7 5-2 6-7z",
    "voice": "M9 2h6v2h2v9h-2v2H9v-2H7V4h2zM3 9h2v6h2v2h10v-2h2V9h2v7h-2v2h-2v1h-4v2h4v2H7v-2h4v-2H7v-1H5v-2H3z",
    "play": "M5 2h3v2h3v2h3v2h3v2h3v4h-3v2h-3v2h-3v2H8v2H5z",
    "modes": "M12 1L23 7 12 13 1 7ZM2 9l9 5v9l-9-5zm20 0v9l-9 5v-9z",
    "settings": "M2 5h4V2h5v3h11v2H11v3H6V7H2zm0 11h11v-3h5v3h4v2h-4v3h-5v-3H2z",
    "guide": "M1 3h7v1h3v17H9v-1H1zm22 0h-7v1h-3v17h2v-1h8z",
    "graphics": "M1 3h22v15h-9v2h4v2H6v-2h4v-2H1zm3 3v9h16V6z",
    "skins": "M7 2h3v2h4V2h3v2h3v2h3v6h-5v10H6V12H1V6h3V4h3z",
}


class Panel:
    def __init__(self, Gtk, GdkPixbuf, GLib, Pango, base, unit, screen, dispatch, pads, t):
        self.pads, self.t = pads, t
        self.widget = Gtk.Overlay()
        background = Gtk.Box()
        background.get_style_context().add_class("landscape")
        self.background = Gtk.Overlay()
        self.background.add(background)
        self.widget.add(self.background)
        width = min(int(screen.width * .42), 26 * unit)
        margin = max(2 * unit, (screen.width - min(screen.width, unit * 76)) // 2 + unit * 6)

        def label(text, style):
            widget = Gtk.Label(label=text, xalign=0)
            widget.get_style_context().add_class(style)
            return widget

        def image(data, kind, pixels):
            if not data:
                return None
            try:
                loader = GdkPixbuf.PixbufLoader.new_with_type(kind)
                loader.write(data)
                loader.close()
                src = loader.get_pixbuf()
                if not src or src.get_width() < 1:
                    return None
                if kind == "png":
                    # La bande du titre occupe le haut de la texture 256 × 64.
                    w, h = src.get_width(), src.get_height()
                    if w == 4*h:
                        src = src.new_subpixbuf(0, 0, w, h*44//64)
                    if not 4 <= w / src.get_height() <= 7:
                        return None
                height = max(1, round(pixels * src.get_height() / src.get_width()))
                return Gtk.Image.new_from_pixbuf(src.scale_simple(pixels, height, GdkPixbuf.InterpType.NEAREST))
            except (GLib.Error, ValueError, ZeroDivisionError):
                return None

        def icon(key, scale=1.48):
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 24 24">'
                   f'<path fill="white" fill-rule="evenodd" d="{ICONS[key]}"/></svg>')
            return image(svg.encode(), "svg", int(unit * scale))

        self.icon = icon
        self.column = column = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.unit = unit
        column.set_halign(Gtk.Align.START)
        column.set_valign(Gtk.Align.CENTER)
        column.set_margin_start(margin)
        column.set_margin_bottom(unit * 2)
        column.set_size_request(width, -1)
        self.widget.add_overlay(column)
        logo = image(logo_bytes(base), "png", width)
        if logo is None:
            logo = label("MINECRAFT", "brand")
            logo.set_xalign(.5)
        column.pack_start(logo, False, False, 0)
        self.edition = edition = Gtk.Box(spacing=unit)
        edition.set_margin_top(unit)
        edition.set_margin_bottom(unit * 3)
        column.pack_start(edition, False, False, 0)
        for part in (Gtk.Box(), label("COUCHCRAFT", "edition"), Gtk.Box()):
            if isinstance(part, Gtk.Box):
                part.get_style_context().add_class("rule")
                part.set_valign(Gtk.Align.CENTER)
            edition.pack_start(part, isinstance(part, Gtk.Box), True, 0)

        self.buttons = {}
        self.toggles = {}
        for page, choices in (("home", HOME), ("settings", SETTINGS), ("language", LANGUAGE)):
            settings = page == "settings"
            group = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=unit//3 if settings else unit*2//3)
            column.pack_start(group, False, False, 0)
            self.buttons[page] = (group, [])
            if page == "settings":
                group.pack_start(label(t("Tous les modes"), "legend"), False, False, unit//2)
            for i, (key, text) in enumerate(choices):
                button = Gtk.Button()
                button.set_can_focus(False)
                button.set_size_request(width, unit*5//2 if settings else unit * (5 if key == "modes" else 4))
                button.get_style_context().add_class("launch")
                inner = Gtk.Box(spacing=unit)
                button.add(inner)
                glyph = icon(key) if key in ICONS else None
                if glyph:
                    inner.pack_start(glyph, False, False, 0)
                caption = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
                caption.set_valign(Gtk.Align.CENTER)
                name = label(text if page == "language" else t(text), "menu-name")
                if page == "settings":
                    name.get_style_context().add_class("sub-name")
                name.set_single_line_mode(True)
                caption.pack_start(name, False, False, 0)
                inner.pack_start(caption, key != "play", True, 0)
                if key == "modes":
                    self.mode = label("", "mode-name")
                    self.mode.set_ellipsize(Pango.EllipsizeMode.END)
                    self.mode.set_max_width_chars(1)
                    caption.pack_start(self.mode, False, False, 0)
                if key == "play":
                    self.account = label("", "mode-name")
                    self.account.set_xalign(1)
                    self.account.set_ellipsize(Pango.EllipsizeMode.END)
                    self.account.set_max_width_chars(1)
                    inner.pack_end(self.account, True, True, 0)
                elif key in ("music", "animation", "updates"):
                    self.toggles[key] = label("", "mode-name")
                    inner.pack_end(self.toggles[key], False, False, 0)
                elif key == "language":
                    inner.pack_end(label(LANGUAGES[t.code], "mode-name"), False, False, 0)
                elif page == "language":
                    if key == t.code:
                        inner.pack_end(label("✓", "more"), False, False, 0)
                elif key != "play":
                    inner.pack_end(label("›", "more"), False, False, 0)
                button.connect("clicked", lambda _, index=i: dispatch(f"home:{index}"))
                group.pack_start(button, False, False, 0)
                self.buttons[page][1].append(button)

        bottom = Gtk.Box(spacing=unit)
        bottom.set_valign(Gtk.Align.END)
        bottom.set_margin_bottom(unit * 3//2)
        bottom.set_margin_start(margin)
        bottom.set_margin_end(3 * unit)
        self.widget.add_overlay(bottom)
        bottom.pack_start(pads.hint("UD", t("Choisir")), False, False, 0)
        bottom.pack_start(pads.hint("A", t("Valider")), False, False, 0)
        self.back = pads.button("B", "", "back", "leave", "Esc")
        bottom.pack_start(self.back, False, False, 0)
        bottom.pack_end(label(f"Minecraft {base.VERSION}   ·   Fabric", "version"), False, False, 0)

        self.notice = label("", "notice")
        self.notice.set_valign(Gtk.Align.END)
        self.notice.set_halign(Gtk.Align.END)
        self.notice.set_margin_start(margin + width + unit*2)
        self.notice.set_margin_end(3 * unit)
        self.notice.set_margin_bottom(unit*5)
        self.notice.set_line_wrap(True)
        self.notice.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.notice.set_max_width_chars(40)
        self.notice.set_lines(6)
        self.notice.set_ellipsize(Pango.EllipsizeMode.END)
        self.widget.add_overlay(self.notice)
        self.widget.get_style_context().add_class("front")
        self.widget.show_all()

    def feedback(self, text):
        self.notice.set_text(text or "")
        self.notice.set_visible(bool(text))
        self.notice.set_tooltip_text(text or "")

    def set_toggles(self, music, animated):
        self.toggles["music"].set_text(self.t("Activée" if music else "Désactivée"))
        state = "Indisponible" if animated is None else ("Oui" if animated else "Non")
        self.toggles["animation"].set_text(self.t(state))

    def refresh(self, nav, current, busy, notice):
        self.edition.set_margin_bottom(self.unit if nav.page == "settings" else self.unit * 3)
        self.column.set_margin_bottom(self.unit * (4 if nav.page == "settings" else 2))
        for page, (group, buttons) in self.buttons.items():
            group.set_visible(page == nav.page)
            if page == nav.page:
                for index, button in enumerate(buttons):
                    style = button.get_style_context()
                    (style.add_class if index == nav.index else style.remove_class)("current")
        self.mode.set_text(self.t(current["title"]))
        self.mode.set_tooltip_text(self.t(current["title"]))
        self.pads.change(self.back, self.t("Quitter" if nav.page == "home" else "Retour"))
        self.widget.set_sensitive(not busy)
        self.feedback(notice)
