"""Sélecteur de profils Minecraft. GTK et evdev ne sont requis qu'en mode graphique."""

import importlib.util
import os
import sys
import threading
import time
import xml.etree.ElementTree as ET

import accueil
import survie
import vestiaire_ui
from guide import Guide
from fiches import FILTRES, filter_cards

STATES = {"classic": "Par défaut", "installed": "Installé", "waiting": "Fichier requis",
          "available": "À installer", "compose": "À composer", "blocked": "Indisponible"}
PLAYABLE = {"classic", "installed"}
EXTRAS = {"skins": "L1  Choisir mes skins", "faithful": "R1  Faithful 32x"}
CONFIRM = {"update": "Mettre à jour ce profil ?",
           "uninstall": "Retirer le contenu de ce profil ? Les mondes seront conservés."}
KEYS = {"Up": "up", "Down": "down", "Left": "left", "Right": "right",
        "Return": "activate", "KP_Enter": "activate", "Escape": "back",
        "Page_Up": "page_up", "Page_Down": "page_down", "F5": "update", "Delete": "uninstall",
        "F3": "guide", "F4": "filter", "Tab": "filter",
        "F1": "skins", "F2": "faithful", "F6": "graphics"}
# EmulationStation nomme le bouton du bas « b » et celui de droite « a ».
PAD = {"b": "activate", "a": "back", "start": "play", "y": "update", "x": "uninstall", "toggle": "filter",
       "pageup": "skins", "pagedown": "faithful", "l3": "graphics", "r3": "graphics"}


GRAPHICS = {
    "engine": ("Moteur", "Couchcraft classique conserve le rendu habituel. Omega permet les shaders et Vulkan. "
               "Revenir au moteur classique désactive les shaders."),
    "shader": ("Shaders Complementary", "Reimagined garde le style de Minecraft. Unbound privilégie un rendu réaliste. "
               "Le style choisi s’applique à toutes les vues et active Omega."),
    "quality": ("Qualité des shaders", "Ce réglage s’applique si les shaders sont actifs. "
                "À quatre, commence en qualité moyenne et baisse-la si le jeu ralentit."),
    "texture": ("Textures", "Choisis l’apparence des blocs indépendamment des shaders. "
                "Quand il est proposé sur la fiche, le raccourci R1 modifie aussi ce choix."),
    "distance": ("Distance de rendu", "Plus la distance augmente, plus le jeu doit afficher de terrain par joueur. "
                 "Essaie 8 à 12 chunks pour gagner en fluidité."),
    "backend": ("API graphique", "Vulkan active Omega. En cas d’écran noir, reviens ici et essaie OpenGL. "
                "Les performances dépendent du pilote et de la session d’affichage."),
}
SETTINGS = {
    "direct": ("Lancement direct", "Oui permet de passer l’écran de version de CLauncher pour tous les profils. "
               "Si le profil n’est pas encore prêt, CLauncher s’ouvre pour terminer l’installation. "
               "Choisis Non pour retrouver l’écran de version."),
    **GRAPHICS,
}


def graphics_summary(manager, key):
    values = manager.graphics(key)
    if values == manager.default_graphics(key):
        return ""
    choices = {k: dict(v) for k, v in manager.graphics_choices(key).items()}
    fields = ["engine"]
    if values["shader"] != "off":
        fields.extend(("shader", "quality"))
    fields.extend(k for k in ("texture", "distance", "backend") if values[k] != "default")
    text = " · ".join(choices[k][values[k]] for k in fields)
    return text + (" · Expérimental" if values["engine"] == "omega" else "")


class GraphicsEdit:
    """Les modifications restent locales à la fenêtre jusqu’à la validation."""
    def __init__(self, manager, key):
        self.saved_direct = self.direct = manager.direct_launch()
        self.choices = {name: dict(options) for name, options in manager.graphics_choices(key).items()}
        self.choices["direct"] = {False: "Non", True: "Oui"}
        self.defaults = manager.default_graphics(key)
        try:
            self.saved = manager.graphics(key)
            if any(self.saved[name] not in self.choices[name] for name in GRAPHICS):
                raise ValueError("Choix indisponible")
        except (OSError, ValueError, TypeError, KeyError):
            self.saved = None
        self.values = (self.saved or self.defaults).copy()
        self.index = 0

    @property
    def field(self):
        return tuple(SETTINGS)[self.index]

    def apply(self, manager, key, progress):
        # Le choix global ne doit pas télécharger les packs ni réparer le rendu à lui seul.
        if self.direct == self.saved_direct:
            return manager.set_graphics(key, self.values, progress)
        graphics_changed = self.values != (self.saved or self.defaults)
        if graphics_changed:
            manager.set_graphics(key, self.values, progress)
        manager.set_direct_launch(self.direct)
        message = "Lancement direct activé." if self.direct else "CLauncher s’ouvrira avant le jeu."
        return message + (" Graphismes enregistrés." if graphics_changed else "")

    def change(self, field, delta):
        if field == "direct":
            self.direct = not self.direct
            return
        values = tuple(self.choices[field])
        if len(values) < 2:
            return
        index = values.index(self.values[field])
        value = values[(index + delta) % len(values)]
        if (field == "shader" and value != "off") or (field == "backend" and value == "vulkan"):
            self.values["engine"] = "omega"
        elif field == "engine" and value == "classic":
            self.values["shader"] = "off"
            if self.values["backend"] == "vulkan":
                self.values["backend"] = "opengl"
        self.values[field] = value

    def command(self, key):
        if key in ("back", "graphics"):
            return "return"
        if key in ("exit", "activate"):
            return key
        if key == "update":
            self.values = self.defaults.copy()
        elif key in ("up", "down"):
            self.index = (self.index + (1 if key == "down" else -1)) % len(SETTINGS)
        elif key in ("left", "right"):
            self.change(self.field, 1 if key == "right" else -1)


class Selection:
    def __init__(self, entries, selected="classic", mode="all"):
        self.all_entries = entries
        self._filter(mode, selected)
        self.confirm = None
        self.waiting = None
        self.busy = False
        self.extras = {}

    def _filter(self, mode, selected):
        filtered = filter_cards(self.all_entries, mode)
        self.entries = filtered or filter_cards(self.all_entries, "all")
        self.mode = mode if filtered else "all"
        self.index = next((i for i, item in enumerate(self.entries) if item["id"] == selected), 0)

    @property
    def item(self):
        return self.entries[self.index]

    def cancel_wait(self):
        if self.waiting is not None:
            self.waiting.set()
            self.waiting = None

    def command(self, key):
        """Seules les opérations validées sont renvoyées à la fenêtre."""
        if self.busy:
            return
        if key == "exit":
            self.cancel_wait()
            return "exit"
        if self.waiting is not None:
            if key == "back":
                self.cancel_wait()
            return
        if self.confirm:
            if key == "activate":
                action, self.confirm, self.busy = self.confirm, None, True
                return action
            if key == "back":
                self.confirm = None
            return
        status = self.item["status"]
        if key == "filter" or key.startswith("filter:"):
            choices = list(FILTRES)
            mode = (choices[(choices.index(self.mode) + 1) % len(choices)]
                    if key == "filter" else key.partition(":")[2])
            if mode in FILTRES:
                self._filter(mode, self.item["id"])
                return "filtered"
            return
        if key in ("guide", "left"):
            return "guide"
        if key == "graphics" and status in PLAYABLE:
            return "graphics"
        if key == "back":
            return "exit"
        if key in ("play", "activate") and status in PLAYABLE:
            return "play"
        if key in ("activate", "play") and status == "compose":
            return "compose"
        if key == "activate" and status == "waiting":
            self.waiting = threading.Event()
            return "watch"
        if key == "activate" and status == "available":
            self.busy = True
            return "install"
        if status in PLAYABLE and key in EXTRAS and key in self.extras:
            self.busy = True
            return key
        if key in CONFIRM and status == "installed":
            self.confirm = key
        elif key in ("up", "down"):
            self.index = (self.index + (1 if key == "down" else -1)) % len(self.entries)


def watch_import(manager, selected, cancel, done):
    """Surveille le dossier hors du fil GTK, y compris si les sauvegardes sont sur le réseau."""
    message = ""
    try:
        while not cancel.is_set() and not manager.import_ready(selected):
            cancel.wait(1)
    except Exception as error:
        message = f"Vérification impossible · {error}"
    if not cancel.is_set():
        done(cancel, message)


def configure_pad(pad, codes):
    # Le mode souris de discover inclut les pads sans Hotkey ou sans profil ES.
    # Utiliser son décodeur de touches sans monopoliser les manettes via EVIOCGRAB.
    pad.mouse = False
    pad.captured = True
    for name, code in (("a", codes.BTN_EAST), ("y", codes.BTN_X), ("x", codes.BTN_Y), ("select", codes.BTN_SELECT),
                       ("pageup", codes.BTN_TL), ("pagedown", codes.BTN_TR),
                       ("l3", getattr(codes, "BTN_THUMBL", 317)), ("r3", getattr(codes, "BTN_THUMBR", 318))):
        button = ("button", code, 1)
        if button not in pad.mapping.values():
            pad.mapping.setdefault(name, button)
    # En l'absence de profil ES, les boutons standard viennent d'être ajoutés
    # après la création du contrôleur par le gestionnaire de pointeur.
    hotkey = pad.mapping.get("hotkey")
    if hotkey and hotkey[0] == "button":
        pad.shortcut = next((name for name in ("select", "pagedown")
                             if (button := pad.mapping.get(name)) and button[0] == "button"
                             and button[1] != hotkey[1]), None)
    pad.held = pad.logical()


def pad_actions(pad, now):
    # Le décodeur du port conserve les clics des sticks dans held mais ne les
    # renvoie pas parmi les boutons du clavier virtuel. Ignorer une Hotkey partagée.
    before = pad.held
    actions = pad.poll(now)
    if "hotkey" not in pad.held and "hotkey" not in before and not actions:
        if {"l3", "r3"} & (pad.held - before):
            return ["graphics"]
    return [PAD.get(action, action) for action in actions]


def poll_pads(helper_path, window, command):
    import evdev

    spec = importlib.util.spec_from_file_location("entrees_minecraft", helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    devices, seen = {}, set()
    refresh = 0

    def tick():
        nonlocal refresh, seen
        now = time.monotonic()
        if now >= refresh:
            refresh = now + 2
            known = set(devices)
            try:
                paths = set(evdev.list_devices())
                helper.discover(devices, evdev, mouse=True, device_paths=paths - seen)
                seen = paths
                for path in devices.keys() - known:
                    configure_pad(devices[path], evdev.ecodes)
            except (OSError, ValueError, ET.ParseError) as error:
                print(f"Catalogue · détection manettes · {error}", file=sys.stderr)
        for path, pad in list(devices.items()):
            try:
                actions = pad_actions(pad, now)
            except OSError:
                devices.pop(path).device.close()
                seen.discard(path)
                continue
            if window.is_active():
                for action in actions:
                    command(action)
        return True

    return tick, devices


def stylesheet(unit):
    return f"""
    * {{ font-family: sans-serif; font-size: {unit}px; color: #ecf1ed; }}
    window, viewport, scrolledwindow {{ background-color: #111d20; }}
    .panel, .panel viewport, .panel scrolledwindow {{ background-color: #1c3033; }}
    .panel {{ border-radius: 12px; padding: {unit}px; }}
    .title {{ font-size: {unit*2}px; font-weight: bold; }}
    .name {{ font-weight: bold; font-size: {int(unit*1.14)}px; }}
    .muted {{ color: #b6c8c9; font-size: {int(unit*.92)}px; }}
    .accent {{ color: #9de7ba; font-weight: bold; }}
    .warning {{ color: #ffce90; font-weight: bold; }}
    button {{
      min-height: {unit}px; min-width: 0; border-radius: 7px; background-image: none;
      background-color: #294549; border: 2px solid transparent; padding: {unit//2}px {unit}px;
      box-shadow: none; text-shadow: none;
    }}
    button.row {{ background-color: #1c3033; }}
    button:hover {{ border-color: #76c1ab; }}
    button.row:hover {{ background-color: #254043; border-color: transparent; }}
    button.selected, button.row.selected:hover {{ background-color: #204e46; border-color: #9de7ba; }}
    button.filter {{ padding: {unit//3}px {unit*2//3}px; }}
    button.filter.selected {{ background-color: #9de7ba; }}
    button.filter.selected label {{ color: #11332a; font-weight: bold; }}
    button.primary {{ font-weight: bold; background-color: #9de7ba; }}
    button.primary label {{ color: #11332a; }}
    button.primary:hover {{ background-color: #bcffcd; }}
    .setting {{ border-radius: 9px; border: 2px solid transparent; padding: {unit//3}px; }}
    .setting.selected {{ background-color: #204e46; border-color: #9de7ba; }}
    button.option {{ background-color: transparent; padding: {unit//3}px; }}
    button.option:hover {{ background-color: #294549; border-color: transparent; }}
    button.arrow {{ min-width: {2*unit}px; padding: {unit//3}px; }}
    button:disabled {{ opacity: 0.6; }}
    """.encode()


def run(manager, helper_path, prepare=None):
    os.environ.setdefault("NO_AT_BRIDGE", "1")
    try:
        import gi
        gi.require_version("Gtk", "3.0")
        gi.require_version("Gdk", "3.0")
        gi.require_version("GdkPixbuf", "2.0")
        from gi.repository import Gtk, Gdk, GdkPixbuf, GLib, Pango
        font = accueil.register_font()
        if not Gtk.init_check()[0]:
            raise RuntimeError("Écran inaccessible pour le catalogue.")
    except (ImportError, ValueError) as error:
        raise RuntimeError(f"GTK 3 indisponible pour le catalogue · {error}") from error

    menu = Selection(manager.entries())
    nav = accueil.Navigation()
    guide = None
    edit = None
    composing = None
    dressing = False
    result = None
    closing = False
    window = Gtk.Window(title="Minecraft · Couchcraft")
    window.set_decorated(False)
    display = Gdk.Display.get_default()
    monitor = display.get_primary_monitor() or display.get_monitor(0)
    if monitor is None:
        raise RuntimeError("Aucun écran actif pour le catalogue.")
    screen = monitor.get_geometry()
    # L’accueil superpose ses boutons au décor, sans imposer de taille minimale.
    window.set_default_size(screen.width, screen.height)
    unit = max(12, min(36, screen.width // 74, screen.height // 42))
    css = Gtk.CssProvider()
    css.load_from_data(stylesheet(unit) + accueil.stylesheet(unit, font).encode())
    Gtk.StyleContext.add_provider_for_screen(window.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def box(vertical=False, spacing=unit):
        return Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL,
                       spacing=spacing)

    def label(text="", style="", wrap=False):
        widget = Gtk.Label(label=text, xalign=0)
        if style:
            widget.get_style_context().add_class(style)
        if wrap:
            widget.set_line_wrap(True)
            widget.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
            widget.set_width_chars(1)
            widget.set_max_width_chars(44)
        return widget

    def button(text, key, style=""):
        widget = Gtk.Button(label=text)
        widget.set_can_focus(False)
        if style:
            widget.get_style_context().add_class(style)
        widget.connect("clicked", lambda *_: dispatch(key))
        return widget

    def scroll(parent, contents, expand):
        view = Gtk.ScrolledWindow()
        view.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        view.add(contents)
        parent.pack_start(view, expand, True, 0)
        return view

    pages = Gtk.Stack()
    pages.set_homogeneous(False)
    window.add(pages)
    home = accueil.Panel(Gtk, GdkPixbuf, GLib, Pango, manager.base, unit, screen, lambda key: dispatch(key))
    pages.add_named(home.widget, "home")
    root = box(True)
    root.set_border_width(unit * 2)
    pages.add_named(root, "details")
    header = box()
    root.pack_start(header, False, False, 0)
    masthead = label("Minecraft", "title")
    header.pack_start(masthead, False, False, 0)
    header.pack_start(label("Fabric   ·   Couchcraft", "accent"), False, False, 0)
    counter = label("", "muted")
    help_button = button("←  Guide    F3", "guide")
    header.pack_end(help_button, False, False, 0)
    graphics_button = button("L3 / R3  Réglages    F6", "graphics")
    header.pack_end(graphics_button, False, False, 0)
    header.pack_end(counter, False, False, 0)
    filters = box(spacing=unit // 2)
    root.pack_start(filters, False, False, 0)
    tabs = {mode: button(text, "filter:" + mode, "filter") for mode, text in FILTRES.items()}
    for tab in tabs.values():
        filters.pack_start(tab, False, False, 0)
    filters.pack_end(label("Filtrer    HK + Select / R1    ·    F4", "muted"), False, False, 0)
    body = box()
    root.pack_start(body, True, True, 0)
    items = box(True, unit // 3)
    listing = scroll(body, items, False)
    listing.set_size_request(max(230, int(screen.width * .35)), -1)
    panel = box(True)
    panel.get_style_context().add_class("panel")
    body.pack_start(panel, True, True, 0)
    details = box(True, unit // 2)
    reading = scroll(panel, details, True)
    category, title = label(style="accent", wrap=True), label(style="title", wrap=True)
    description, hint = label(wrap=True), label(wrap=True)
    reason, source = label(style="warning", wrap=True), label(style="muted", wrap=True)
    facts = Gtk.Grid(column_spacing=unit, row_spacing=unit // 4, column_homogeneous=True)
    cells = []
    for index in range(6):
        cell = box(True, 0)
        caption, value = label(style="muted", wrap=True), label(wrap=True)
        cell.pack_start(caption, False, False, 0)
        cell.pack_start(value, False, False, 0)
        cells.append((caption, value))
        cell.set_hexpand(True)
        facts.attach(cell, index % 3, index // 3, 1, 1)
    verification = label(style="accent", wrap=True)
    for field in (category, title, description, facts, verification, hint, reason, source):
        details.pack_start(field, False, False, 0)
    article = box(True, unit)
    details.pack_start(article, False, False, 0)
    options = box(spacing=unit // 2)
    panel.pack_start(options, False, False, 0)
    toggles = {key: button("", key) for key in EXTRAS}
    for toggle in toggles.values():
        options.pack_start(toggle, False, False, 0)
    buttons = box(spacing=unit // 2)
    panel.pack_start(buttons, False, False, 0)
    primary = button("", "activate", "primary")
    update = button("X  Mettre à jour", "update")
    remove = button("Y  Retirer", "uninstall")
    for action in (primary, update, remove):
        buttons.pack_start(action, False, False, 0)

    # Page dédiée pour que tous les réglages restent visibles sur un écran 720p.
    editor = box()
    root.pack_start(editor, True, True, 0)
    controls = box(True, unit // 3)
    controls.set_size_request(int(screen.width * .55), -1)
    controls.get_style_context().add_class("panel")
    editor.pack_start(controls, False, False, 0)
    controls.pack_start(label("LANCEMENT ET GRAPHISMES", "accent"), False, False, 0)
    fields = {}
    for index, (field, (name, _)) in enumerate(SETTINGS.items()):
        row = box(spacing=unit // 3)
        row.get_style_context().add_class("setting")
        caption = label(name)
        arrow_left = button("‹", f"option:{index}:left", "arrow")
        arrow_right = button("›", f"option:{index}:right", "arrow")
        value = button("", f"option:{index}:right", "option")
        value.set_size_request(int(screen.width * .22), -1)
        row.pack_start(caption, True, True, unit // 2)
        for control in (arrow_left, value, arrow_right):
            row.pack_start(control, False, False, 0)
        fields[field] = (row, value, arrow_left, arrow_right)
        controls.pack_start(row, True, True, 0)
    summary = box(True)
    summary.get_style_context().add_class("panel")
    editor.pack_start(summary, True, True, 0)
    profile_name = label(style="name", wrap=True)
    field_title = label(style="accent", wrap=True)
    field_help = label(wrap=True)
    experiment = label("Omega est expérimental. Les réglages sont communs aux quatre vues. "
                       "Le rendu à quatre reste à tester.", "warning", True)
    for widget in (profile_name, Gtk.Separator(), field_title, field_help, experiment):
        summary.pack_start(widget, False, False, 0)
    summary.pack_end(button("A   Appliquer", "activate", "primary"), False, False, 0)
    summary.pack_end(button("X   Réinitialiser le rendu    F5", "update"), False, False, 0)
    # Ne pas additionner les hauteurs des deux pages au premier affichage.
    editor.show_all()
    editor.hide()
    editor.set_no_show_all(True)

    wardrobe = vestiaire_ui.Panel(Gtk, root, unit, button, label, box, lambda key: dispatch(key))
    survival = box()
    root.pack_start(survival, True, True, 0)
    checklist, overview = box(True), box(True)
    checklist.set_size_request(int(screen.width * .49), -1)
    for pane in (checklist, overview):
        pane.get_style_context().add_class("panel")
        survival.pack_start(pane, True, True, 0)
    checklist.pack_start(label("ACTIVITÉS", "accent"), False, False, 0)
    activities = []
    for i, choice in enumerate(survie.MODS.values()):
        row = button(choice[1], f"mod:{i}", "row")
        row.get_child().set_xalign(0)
        checklist.pack_start(row, True, True, 0)
        activities.append(row)
    recipe = label(style="name", wrap=True)
    name = label(style="accent", wrap=True)
    tip = label(wrap=True)
    for part in (recipe, Gtk.Separator(), name, tip,
                 label("Chaque sélection a ses propres mondes. Coche les mêmes activités pour retrouver une partie.", "muted", True)):
        overview.pack_start(part, False, False, 0)
    confirm_survival = button("Start   Préparer ma survie", "play", "primary")
    overview.pack_end(confirm_survival, False, False, 0)
    survival.show_all()
    survival.hide()
    survival.set_no_show_all(True)

    footer = box()
    root.pack_start(footer, False, False, 0)
    spinner = Gtk.Spinner()
    footer.pack_start(spinner, False, False, 0)
    message = label(wrap=True)
    message.set_lines(3)
    message.set_ellipsize(Pango.EllipsizeMode.END)
    footer.pack_start(message, True, True, 0)
    back = button("B  Quitter", "back")
    footer.pack_end(back, False, False, 0)
    page_hint = label(style="accent")
    footer.pack_end(page_hint, False, False, 0)
    rows = []
    help_text = "↑ ↓ Parcourir     ← Guide     → Lire     Entrée Valider"

    def feedback(text):
        if pages.get_visible_child_name() == "home":
            home.feedback(text)
            return
        message.set_text(text)
        message.set_tooltip_text(text)

    def rebuild():
        for row in rows:
            items.remove(row)
        rows.clear()
        for index, entry in enumerate((guide or menu).entries):
            row = Gtk.Button()
            row.set_can_focus(False)
            row.get_style_context().add_class("row")
            content = box(True, unit // 4)
            row.add(content)
            name = label(entry["title"], "name")
            name.set_max_width_chars(31)
            name.set_ellipsize(Pango.EllipsizeMode.END)
            content.pack_start(name, False, False, 0)
            subtitle = entry["category"] if guide else f'{entry["category"]}   ·   {STATES[entry["status"]]}'
            if not guide and entry.get("fiche"):
                f = entry["fiche"]
                count = str(f.minimum) if f.minimum == f.maximum else f"{f.minimum}–{f.maximum}"
                subtitle = f"{count} j.   ·   " + subtitle
            status = label(subtitle, "muted")
            status.set_ellipsize(Pango.EllipsizeMode.END)
            content.pack_start(status, False, False, 0)
            row.connect("clicked", lambda _, i=index: select(i))
            items.pack_start(row, False, False, 0)
            rows.append(row)
        items.show_all()

    def reveal():
        rect = rows[(guide or menu).index].get_allocation()
        listing.get_vadjustment().clamp_page(rect.y, rect.y + rect.height)

    def page_progress(adj):
        limit = adj.get_upper() - adj.get_page_size()
        page_hint.set_visible(edit is None and not dressing and not composing and limit > 1)
        page_hint.set_text("Suite  →" if adj.get_value() < limit - 1 else
                           "←  Début" if guide is not None else "Début  →")

    def after_layout(*_):
        # Les nouvelles lignes n'ont pas encore de coordonnées au changement de vue.
        if rows:
            reveal()

    items.connect("size-allocate", after_layout)
    reading.get_vadjustment().connect("changed", page_progress)
    reading.get_vadjustment().connect("value-changed", page_progress)

    def show_article(item):
        category.set_text(item["category"].upper())
        for field in (description, facts, verification, hint, reason, source, options, buttons, spinner, filters):
            field.hide()
        for child in article.get_children():
            child.destroy()
        for heading, text in item["sections"]:
            section = box(True, unit // 3)
            section.pack_start(label(heading, "accent", True), False, False, 0)
            paragraph = label(text, wrap=True)
            paragraph.set_selectable(True)
            paragraph.set_can_focus(False)
            section.pack_start(paragraph, False, False, 0)
            article.pack_start(section, False, False, 0)
        article.show_all()
        back.set_label("B  Retour")
        feedback("↑ ↓ Rubrique     ← → Lire     B / Échap Retour")

    def begin_form(caption):
        menu.busy = False
        pages.set_visible_child_name("details")
        for widget in (body, filters, spinner, page_hint, help_button, graphics_button):
            widget.hide()
        spinner.stop()
        masthead.set_text(caption)
        back.set_sensitive(True)
        back.set_label("B  Annuler")

    def show_wardrobe(data):
        nonlocal dressing
        dressing = True
        begin_form("Choisir mes skins")
        counter.set_text(str(len(data["skins"])) + " modèles")
        wardrobe.show(data)
        feedback("↑ ↓ Pseudo     ← → Tenue     R1 / F2 Pack suivant     A / Entrée Valider     B / Échap Annuler")

    def refresh_survival():
        selected = composing.selected
        counter.set_text(f"{len(selected)} / {len(activities)} activités")
        for i, (slug, choice) in enumerate(survie.MODS.items()):
            row = activities[i]
            row.set_label(("✓   " if slug in selected else "○   ") + choice[1])
            style = row.get_style_context()
            (style.add_class if composing.index == i else style.remove_class)("selected")
        ready = bool(selected)
        existing = ready and any(entry["id"] == survie.key_for(selected) and entry["status"] == "installed"
                                 for entry in menu.all_entries)
        confirm_survival.set_sensitive(ready)
        confirm_survival.set_label(("A" if not composing.field else "Start") +
                                   ("   Retrouver ma survie" if existing else "   Préparer ma survie"))
        recipe.set_text(survie.title(selected) or "Choisis au moins une activité.")
        name.set_text(survie.MODS[composing.field][2] if composing.field else "Prêt à jouer ?")
        tip.set_text(survie.MODS[composing.field][3] if composing.field else
                     "Valide avec A pour ouvrir la fiche. Tu pourras choisir tes skins et lancer le jeu.")
        feedback("↑ ↓ Choisir     A / Entrée Cocher     Start Préparer     B / Échap Annuler")

    def show_graphics(form):
        nonlocal edit
        edit = form
        begin_form("Réglages")
        editor.show()
        refresh_graphics()

    def refresh_graphics():
        profile_name.set_text("Tous les profils" if edit.field == "direct" else menu.item["title"])
        for name, (row, value, previous, following) in fields.items():
            options_list = edit.choices[name]
            style = row.get_style_context()
            (style.add_class if name == edit.field else style.remove_class)("selected")
            value.set_label(options_list[edit.direct if name == "direct" else edit.values[name]])
            # Un clic sur la valeur fixe affiche tout de même la raison du verrouillage.
            for control in (previous, following):
                control.set_sensitive(len(options_list) > 1)
        name, tip = SETTINGS[edit.field]
        if len(edit.choices[edit.field]) == 1:
            tip = ("Ce profil impose ses propres textures." if edit.field == "texture" else
                   "Ce réglage est imposé pour conserver la compatibilité avec cette aventure.")
        field_title.set_text(name)
        field_help.set_text(tip)
        experiment.set_visible(edit.field != "direct" and edit.values["engine"] == "omega")
        changed = edit.direct != edit.saved_direct or edit.values != edit.saved
        counter.set_text("Non appliqué" if changed else "Réglages actuels")
        feedback("Graphismes illisibles. Vérifie les valeurs proposées puis applique-les." if edit.saved is None else
                 "↑ ↓ Choisir     ← → Modifier     A / Entrée Appliquer     X / F5 Rendu par défaut     B / Échap Annuler")

    def refresh(notice=""):
        current = guide or menu
        item = current.item
        editor.hide()
        wardrobe.hide()
        survival.hide()
        if not guide and nav.page != "modes":
            pages.set_visible_child_name("home")
            home.refresh(nav, menu.item, menu.busy, notice)
            return
        pages.set_visible_child_name("details")
        body.show()
        masthead.set_text("Aide" if guide else "Mode de jeu")
        graphics_button.set_visible(guide is None and item.get("status") in PLAYABLE)
        graphics_button.set_sensitive(not menu.busy and not menu.confirm)
        help_button.show()
        for index, row in enumerate(rows):
            style = row.get_style_context()
            (style.add_class if index == current.index else style.remove_class)("selected")
        counter.set_text(f"{current.index + 1} / {len(rows)}")
        help_button.set_label("Retour    F3" if guide else "←  Guide    F3")
        help_button.set_sensitive(not menu.busy and not menu.confirm and menu.waiting is None)
        title.set_text(item["title"])
        reading.get_vadjustment().set_value(0)
        page_progress(reading.get_vadjustment())
        GLib.idle_add(reveal)
        if guide:
            show_article(item)
            return
        article.hide()
        buttons.show()
        filters.show()
        filters.set_sensitive(not menu.busy and not menu.confirm and menu.waiting is None)
        for mode, tab in tabs.items():
            style = tab.get_style_context()
            (style.add_class if mode == menu.mode else style.remove_class)("selected")
        status = item["status"]
        card = item.get("fiche")
        facts.set_visible(card is not None)
        verification.set_visible(card is not None)
        prefix = ""
        if card:
            verification.set_text(card.validation)
            prefix = card.joueurs + "   ·   "
            for (caption, value), (name, text) in zip(cells, card.lignes()[1:]):
                caption.set_text(name)
                value.set_text(text)
        category.set_text(prefix + f'{item["category"].upper()}     ·     {STATES[status]}')
        for field, key in ((description, "description"), (hint, "hint"),
                           (reason, "reason"), (source, "url")):
            field.set_text(item.get(key) or "")
            field.set_visible(bool(field.get_text()))
        if not menu.busy:
            try:
                menu.extras = manager.extras(item["id"]) if status in PLAYABLE else {}
                if status in PLAYABLE:
                    summary_text = graphics_summary(manager, item["id"])
                    if summary_text:
                        verification.set_text(summary_text if status == "classic" else
                                              summary_text + "\n" + card.validation)
            except (OSError, ValueError, KeyError) as error:
                menu.extras = {}
                notice = notice or f"Options indisponibles · {error}"
        options.set_visible(bool(menu.extras) and not menu.confirm)
        options.set_sensitive(not menu.busy)
        for key, toggle in toggles.items():
            toggle.set_visible(key in menu.extras)
            enabled = menu.extras.get(key, False)
            state = ("Activés" if enabled else "Désactivés") if key == "skins" else ("Oui" if enabled else "Non")
            toggle.set_label(EXTRAS[key] + "   ·   " + state)
            style = toggle.get_style_context()
            (style.add_class if enabled else style.remove_class)("selected")
        waiting = menu.waiting is not None
        primary.set_visible(status != "blocked" and not waiting and not (menu.busy and status == "waiting"))
        primary.set_label("A  Confirmer" if menu.confirm else
                          "A  Choisir mes mods" if status == "compose" else
                          "A  Attendre le fichier" if status == "waiting" else
                          "A  Sélectionner" if status in PLAYABLE else "A  Installer")
        for action in (update, remove):
            action.set_visible(status == "installed" and not menu.confirm)
        listing.set_sensitive(not menu.confirm and not menu.busy and not waiting)
        back.set_label("B  Annuler" if menu.confirm or waiting else "B  Retour")
        buttons.set_sensitive(not menu.busy)
        back.set_sensitive(not menu.busy)
        spinner.set_visible(menu.busy or waiting)
        (spinner.start if menu.busy or waiting else spinner.stop)()
        shortcuts = "     Start Jouer     L1 / F1 Skins" if status in PLAYABLE else ""
        if waiting:
            notice = "En attente du fichier. L’installation démarrera dès sa détection."
        feedback(CONFIRM.get(menu.confirm) or notice or help_text + shortcuts)

    def select(index):
        if not menu.busy and not menu.confirm and menu.waiting is None:
            current = guide or menu
            current.index = index
            refresh()

    def finished(selected, text, entries):
        nonlocal menu
        if entries:
            nav.sync(entries)
            menu = Selection(entries, selected if nav.page == "modes" else nav.active, menu.mode)
            rebuild()
        else:
            menu.busy = False
        refresh(text)

    def close_menu(selected):
        nonlocal result, closing
        result, closing = selected, True
        Gtk.main_quit()

    def work(action, selected, values):
        def progress(text):
            GLib.idle_add(feedback, str(text))
        try:
            if action == "skins":
                GLib.idle_add(show_wardrobe, manager.wardrobe.open(selected, progress))
                return
            if action == "graphics":
                GLib.idle_add(show_graphics, GraphicsEdit(manager, selected))
                return
            if action == "play":
                prepare(selected)
                GLib.idle_add(close_menu, selected)
                return
            if action == "save_skins":
                text = manager.wardrobe.save(selected, values, progress)
            elif action == "prepare_survival":
                selected = manager.compose(values, progress)
                text = "Ta survie est prête. A pour la sélectionner ou Start pour jouer."
            elif action == "set_graphics":
                text = values.apply(manager, selected, progress)
            elif action in EXTRAS:
                text = manager.toggle(selected, action, progress)
            else:
                text = getattr(manager, action)(selected, progress)
        except Exception as error:
            text = f"Opération interrompue · {error}"
        try:
            entries = manager.entries()
        except Exception as error:
            entries = None
            text = f"{text} · Actualisation impossible · {error}"
        GLib.idle_add(finished, selected, str(text), entries)

    def start_worker(action, values=None):
        menu.busy = True
        refresh("Réglages…" if action in ("graphics", "set_graphics") else "Préparation du profil…")
        threading.Thread(target=work, args=(action, menu.item["id"], values)).start()

    def import_detected(cancel, error):
        # Une annulation ou une nouvelle attente peut précéder ce rappel GTK.
        if closing or cancel is not menu.waiting:
            return
        menu.cancel_wait()
        if error:
            refresh(error)
        else:
            start_worker("install")

    def scroll_text(forward, wrap=False):
        adj = reading.get_vadjustment()
        if wrap and adj.get_value() >= adj.get_upper() - adj.get_page_size() - 1:
            adj.set_value(0)
        else:
            adj.set_value(adj.get_value() + adj.get_page_increment() * (1 if forward else -1))

    def dispatch(key):
        nonlocal menu, guide, edit, composing, dressing
        if closing or menu.busy:
            return
        if dressing:
            action = wardrobe.command(key)
            if action == "exit":
                close_menu(None)
            elif action in ("return", "apply"):
                dressing = False
                if action == "apply":
                    start_worker("save_skins", wardrobe.values)
                else:
                    refresh()
            return
        if composing:
            if key.startswith("mod:"):
                composing.index = int(key.split(":")[1])
                key = "activate"
            action = composing.command(key)
            if action == "exit":
                close_menu(None)
            elif action == "return":
                composing = None
                refresh()
            elif action == "apply":
                values, composing = tuple(composing.selected), None
                start_worker("prepare_survival", values)
            else:
                refresh_survival()
                if action == "empty":
                    feedback("Coche au moins une activité avec A pour continuer.")
            return
        if edit:
            if key.startswith("option:"):
                _, index, key = key.split(":")
                edit.index = int(index)
            action = edit.command(key)
            if action == "return":
                edit = None
                refresh()
            elif action == "exit":
                close_menu(None)
            elif action == "activate":
                form, edit = edit, None
                start_worker("set_graphics", form)
            else:
                refresh_graphics()
            return
        if guide:
            action = guide.command(key)
            if action == "return":
                guide = None
                rebuild()
                refresh()
            elif action == "select":
                refresh()
            elif action in ("previous", "next"):
                scroll_text(action == "next")
            elif action == "exit":
                close_menu(None)
            return
        if nav.page != "modes":
            action = nav.command(key)
            if action == "refresh":
                refresh()
                return
            if not action:
                return
        else:
            if key in ("right", "page_down", "page_up") or (key == "left" and menu.waiting is not None):
                scroll_text(key in ("right", "page_down"), wrap=key == "right")
                return
            action = menu.command(key)
            if action == "play" and key == "activate":
                nav.choose(menu.item)
            elif action == "exit" and key == "back":
                nav.command("back")
            if nav.page != "modes":
                # Annuler un filtre ou survoler une fiche ne change pas la partie active.
                menu = Selection(menu.all_entries, nav.active)
                rebuild()
                refresh()
                return
        if action == "exit" or (action == "play" and prepare is None):
            close_menu(menu.item["id"] if action == "play" else None)
        elif action == "compose":
            composing = survie.Selection()
            begin_form("Survie à la carte")
            survival.show()
            refresh_survival()
        elif action == "filtered":
            rebuild()
            refresh()
        elif action == "guide":
            guide = Guide(manager, menu.all_entries, menu.item["id"] if nav.page == "modes" else "menu")
            rebuild()
            refresh()
        elif action == "watch":
            refresh()
            threading.Thread(target=watch_import, daemon=True,
                             args=(manager, menu.item["id"], menu.waiting,
                                   lambda *args: GLib.idle_add(import_detected, *args))).start()
        elif action:
            start_worker(action)
        else:
            refresh()

    pressed = set()

    def keyboard(_, event):
        key = KEYS.get(Gdk.keyval_name(event.keyval))
        if not key:
            return False
        if event.type == Gdk.EventType.KEY_RELEASE:
            pressed.discard(key)
        elif key not in pressed or key in ("up", "down", "left", "right"):
            pressed.add(key)
            dispatch(key)
        return True

    window.connect("key-press-event", keyboard)
    window.connect("key-release-event", keyboard)
    window.connect("focus-out-event", lambda *_: pressed.clear())
    window.connect("delete-event", lambda *_: dispatch("exit") or True)
    rebuild()
    window.fullscreen()
    window.show_all()
    refresh()
    window.present()
    devices = {}
    timer = None
    try:
        tick, devices = poll_pads(helper_path, window, dispatch)
        timer = GLib.timeout_add(20, tick)
    except (ImportError, OSError) as error:
        feedback(f"Manette indisponible · {error} · Utilise la souris ou le clavier.")
    try:
        Gtk.main()
    finally:
        menu.cancel_wait()
        if timer is not None:
            GLib.source_remove(timer)
        for pad in devices.values():
            pad.device.close()
        window.destroy()
    return result
