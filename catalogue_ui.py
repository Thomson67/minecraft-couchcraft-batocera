"""Sélecteur de profils avant CLauncher. GTK et evdev ne sont requis qu'en mode graphique."""

import importlib.util
import os
import sys
import threading
import time
import xml.etree.ElementTree as ET


STATES = {"classic": "Par défaut", "installed": "Installé",
          "available": "À installer", "blocked": "Indisponible"}
PLAYABLE = {"classic", "installed"}
EXTRAS = {"skins": "L1  Skins PNG", "faithful": "R1  Faithful 32x"}
CONFIRM = {"update": "Mettre à jour ce profil ?",
           "uninstall": "Retirer le contenu de ce profil ? Les mondes seront conservés."}
KEYS = {"Up": "up", "Down": "down", "Left": "left", "Right": "right",
        "Return": "activate", "KP_Enter": "activate", "Escape": "back",
        "Page_Up": "left", "Page_Down": "right", "F5": "update", "Delete": "uninstall",
        "F1": "skins", "F2": "faithful"}
# EmulationStation nomme le bouton du bas « b » et celui de droite « a ».
PAD = {"b": "activate", "a": "back", "start": "play", "y": "update", "x": "uninstall",
       "pageup": "skins", "pagedown": "faithful"}


class Selection:
    def __init__(self, entries, selected="classic"):
        self.entries = entries
        self.index = next((i for i, item in enumerate(entries) if item["id"] == selected), 0)
        self.confirm = None
        self.busy = False
        self.extras = {}

    @property
    def item(self):
        return self.entries[self.index]

    def command(self, key):
        """Seules les opérations validées sont renvoyées à la fenêtre."""
        if self.busy:
            return
        if key == "exit":
            return "exit"
        if self.confirm:
            if key == "activate":
                action, self.confirm, self.busy = self.confirm, None, True
                return action
            if key == "back":
                self.confirm = None
            return
        status = self.item["status"]
        if key == "back":
            return "exit"
        if key in ("play", "activate") and status in PLAYABLE:
            return "play"
        if key == "activate" and status == "available":
            self.busy = True
            return "install"
        if status == "installed" and key in EXTRAS and key in self.extras:
            self.busy = True
            return key
        if key in CONFIRM and status == "installed":
            self.confirm = key
        elif key in ("up", "down"):
            self.index = (self.index + (1 if key == "down" else -1)) % len(self.entries)


def configure_pad(pad, codes):
    # Le mode souris de discover inclut les pads sans Hotkey ou sans profil ES.
    # Utiliser son décodeur de touches sans monopoliser les manettes via EVIOCGRAB.
    pad.mouse = False
    pad.captured = True
    for name, code in (("a", codes.BTN_EAST), ("y", codes.BTN_X), ("x", codes.BTN_Y),
                       ("pageup", codes.BTN_TL), ("pagedown", codes.BTN_TR)):
        button = ("button", code, 1)
        if button not in pad.mapping.values():
            pad.mapping.setdefault(name, button)
    pad.held = pad.logical()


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
                actions = pad.poll(now)
            except OSError:
                devices.pop(path).device.close()
                seen.discard(path)
                continue
            if window.is_active():
                for action in actions:
                    if action != "toggle":
                        command(PAD.get(action, action))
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
    button.selected {{ background-color: #204e46; border-color: #9de7ba; }}
    button.primary {{ font-weight: bold; background-color: #9de7ba; }}
    button.primary label {{ color: #11332a; }}
    button.primary:hover {{ background-color: #bcffcd; }}
    button:disabled {{ opacity: 0.6; }}
    """.encode()


def run(manager, helper_path, prepare=None):
    os.environ.setdefault("NO_AT_BRIDGE", "1")
    try:
        import gi
        gi.require_version("Gtk", "3.0")
        gi.require_version("Gdk", "3.0")
        from gi.repository import Gtk, Gdk, GLib, Pango
        if not Gtk.init_check()[0]:
            raise RuntimeError("Écran inaccessible pour le catalogue.")
    except (ImportError, ValueError) as error:
        raise RuntimeError(f"GTK 3 indisponible pour le catalogue · {error}") from error

    menu = Selection(manager.entries())
    result = None
    closing = False
    window = Gtk.Window(title="Minecraft · Bibliothèque")
    window.set_decorated(False)
    display = Gdk.Display.get_default()
    monitor = display.get_primary_monitor() or display.get_monitor(0)
    if monitor is None:
        raise RuntimeError("Aucun écran actif pour le catalogue.")
    screen = monitor.get_geometry()
    unit = max(12, min(36, screen.width // 74, screen.height // 42))
    css = Gtk.CssProvider()
    css.load_from_data(stylesheet(unit))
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

    root = box(True)
    root.set_border_width(unit * 2)
    window.add(root)
    header = box()
    root.pack_start(header, False, False, 0)
    header.pack_start(label("Minecraft", "title"), False, False, 0)
    header.pack_start(label("Fabric   ·   Couchcraft", "accent"), False, False, 0)
    counter = label("", "muted")
    header.pack_end(counter, False, False, 0)
    body = box()
    root.pack_start(body, True, True, 0)
    items = box(True, unit // 3)
    listing = scroll(body, items, False)
    listing.set_size_request(max(230, int(screen.width * .35)), -1)
    panel = box(True)
    panel.get_style_context().add_class("panel")
    body.pack_start(panel, True, True, 0)
    details = box(True)
    reading = scroll(panel, details, True)
    category, title = label(style="accent", wrap=True), label(style="title", wrap=True)
    description, hint = label(wrap=True), label(wrap=True)
    reason, source = label(style="warning", wrap=True), label(style="muted", wrap=True)
    for field in (category, title, description, hint, reason, source):
        details.pack_start(field, False, False, 0)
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
    rows = []
    help_text = "↑ ↓ Choisir     ← → Lire la fiche     Entrée Valider     Échap Retour"

    def feedback(text):
        message.set_text(text)
        message.set_tooltip_text(text)

    def rebuild():
        for row in rows:
            items.remove(row)
        rows.clear()
        for index, entry in enumerate(menu.entries):
            row = Gtk.Button()
            row.set_can_focus(False)
            row.get_style_context().add_class("row")
            content = box(True, unit // 4)
            row.add(content)
            name = label(entry["title"], "name")
            name.set_max_width_chars(31)
            name.set_ellipsize(Pango.EllipsizeMode.END)
            content.pack_start(name, False, False, 0)
            status = label(f'{entry["category"]}   ·   {STATES[entry["status"]]}', "muted")
            status.set_ellipsize(Pango.EllipsizeMode.END)
            content.pack_start(status, False, False, 0)
            row.connect("clicked", lambda _, i=index: select(i))
            items.pack_start(row, False, False, 0)
            rows.append(row)
        items.show_all()

    def reveal():
        rect = rows[menu.index].get_allocation()
        listing.get_vadjustment().clamp_page(rect.y, rect.y + rect.height)

    def refresh(notice=""):
        item = menu.item
        status = item["status"]
        for index, row in enumerate(rows):
            style = row.get_style_context()
            (style.add_class if index == menu.index else style.remove_class)("selected")
        counter.set_text(f"Bibliothèque     {menu.index + 1} / {len(rows)}")
        category.set_text(f'{item["category"].upper()}     ·     {STATES[status]}')
        title.set_text(item["title"])
        for field, key in ((description, "description"), (hint, "hint"),
                           (reason, "reason"), (source, "url")):
            field.set_text(item.get(key) or "")
            field.set_visible(bool(field.get_text()))
        reading.get_vadjustment().set_value(0)
        if not menu.busy:
            try:
                menu.extras = manager.extras(item["id"]) if status == "installed" else {}
            except (OSError, ValueError, KeyError) as error:
                menu.extras = {}
                notice = notice or f"Options indisponibles · {error}"
        options.set_visible(bool(menu.extras) and not menu.confirm)
        options.set_sensitive(not menu.busy)
        for key, toggle in toggles.items():
            toggle.set_visible(key in menu.extras)
            enabled = menu.extras.get(key, False)
            toggle.set_label(EXTRAS[key] + ("   ·   Oui" if enabled else "   ·   Non"))
            style = toggle.get_style_context()
            (style.add_class if enabled else style.remove_class)("selected")
        primary.set_visible(status != "blocked")
        primary.set_label("A  Confirmer" if menu.confirm else
                          "A  Jouer" if status in PLAYABLE else "A  Installer")
        for action in (update, remove):
            action.set_visible(status == "installed" and not menu.confirm)
        listing.set_sensitive(not menu.confirm and not menu.busy)
        back.set_label("B  Annuler" if menu.confirm else "B  Quitter")
        buttons.set_sensitive(not menu.busy)
        back.set_sensitive(not menu.busy)
        spinner.set_visible(menu.busy)
        (spinner.start if menu.busy else spinner.stop)()
        shortcuts = "     F1 / F2 Options    F5 MAJ    Suppr Retirer" if status == "installed" else ""
        feedback(CONFIRM.get(menu.confirm) or notice or help_text + shortcuts)
        GLib.idle_add(reveal)

    def select(index):
        if not menu.busy and not menu.confirm:
            menu.index = index
            refresh()

    def finished(selected, text, entries):
        nonlocal menu
        if entries:
            menu = Selection(entries, selected)
            rebuild()
        else:
            menu.busy = False
        refresh(text)

    def close_menu(selected):
        nonlocal result, closing
        result, closing = selected, True
        Gtk.main_quit()

    def work(action, selected):
        def progress(text):
            GLib.idle_add(feedback, str(text))
        try:
            if action == "play":
                prepare(selected)
                GLib.idle_add(close_menu, selected)
                return
            if action in EXTRAS:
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

    def dispatch(key):
        if closing or menu.busy:
            return
        if key in ("left", "right"):
            adj = reading.get_vadjustment()
            adj.set_value(adj.get_value() + adj.get_page_increment() * (1 if key == "right" else -1))
            return
        action = menu.command(key)
        if action == "exit" or (action == "play" and prepare is None):
            close_menu(menu.item["id"] if action == "play" else None)
        elif action:
            menu.busy = True
            refresh("Préparation du profil…")
            threading.Thread(target=work, args=(action, menu.item["id"])).start()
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
        if timer is not None:
            GLib.source_remove(timer)
        for pad in devices.values():
            pad.device.close()
        window.destroy()
    return result
