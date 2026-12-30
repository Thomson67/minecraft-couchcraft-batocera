"""Sélecteur de profils Minecraft. GTK et evdev ne sont requis qu'en mode graphique."""

import importlib.util
import os
import sys
import threading
import time
import xml.etree.ElementTree as ET

import accueil
import aide_graphismes
import apercus
import captures
import graphismes
import langues
import legendes
import musique
import mise_a_jour
import comptes
import comptes_ui
import online
import online_ui
import paysage
import realisme
import reseau
import reseau_ui
import voice
import voice_ui
import survie
import vestiaire_ui
import wine_fox
from guide import Guide
from fiches import FILTRES, filter_cards

STATES = {"classic": "Par défaut", "installed": "Installé", "waiting": "Fichier requis",
          "available": "À installer", "compose": "À composer", "blocked": "Indisponible"}
PLAYABLE = {"classic", "installed"}
CONFIRM = {"update": "Mettre à jour ce profil ?",
           "uninstall": "Retirer le contenu de ce profil ? Les mondes seront conservés."}
KEYS = {"Up": "up", "Down": "down", "Left": "left", "Right": "right",
        "Return": "activate", "KP_Enter": "activate", "Escape": "back",
        "Page_Up": "page_up", "Page_Down": "page_down", "F5": "update", "Delete": "uninstall",
        "F3": "guide", "F4": "filter", "Tab": "filter",
        "F1": "skins", "F2": "pack", "F6": "graphics", "F7": "avatars"}
# EmulationStation nomme le bouton du bas « b » et celui de droite « a ».
PAD = {"b": "activate", "a": "back", "start": "play", "y": "update", "x": "uninstall", "toggle": "filter",
       "pageup": "skins", "pagedown": "pack", "l3": "graphics", "r3": "graphics"}


SETTINGS = {
    "direct": "Lancement direct",
    "preset": "Profil graphique",
    "engine": "Moteur",
    "shader": "Shaders Complementary",
    "quality": "Qualité des shaders",
    "night": "Luminosité nocturne",
    "dof": "Profondeur de champ",
    "texture": "Textures",
    "patrix_mobs": "Créatures de Patrix",
    "animations": "Animations du joueur",
    "firstperson": "Corps en vue subjective",
    "skinlayers3d": "Skins en relief",
    "model_hud": "Miniature du joueur",
    "distance": "Distance de rendu",
    "backend": "API graphique",
    "fps": "Afficher les FPS",
    "vsync": "VSync (synchro verticale)",
    "fps_limit": "Limite de FPS",
}
CUSTOM_FIELDS = ("engine", "shader", "quality", "distance", "backend")
DIRECT_HELP = ("Oui permet de passer l’écran de version de CLauncher pour tous les profils. "
               "Si le profil n’est pas encore prêt, CLauncher s’ouvre pour terminer l’installation. "
               "Choisis Non pour retrouver l’écran de version.")
PLAYER_HELP = ("Choisis les joueurs pour cet effet. Valider te ramène aux réglages. "
               "Annuler rétablit cette ligne. Appliquer enregistre tous les réglages.")


class GraphicsEdit:
    """Les modifications restent locales à la fenêtre jusqu’à la validation."""
    def __init__(self, manager):
        self.saved_direct = self.direct = manager.direct_launch()
        self.reset_requested = False
        self.terms = False
        self.effect_player = None
        self.effect_original = None
        self._options = {name: dict(options) for name, options in manager.graphics_choices("classic").items()}
        self._options["direct"] = {False: "Non", True: "Oui"}
        self.defaults = manager.default_graphics("classic")
        try:
            self.saved = manager.graphics("classic")
            for name in self.defaults:
                if name in graphismes.PLAYER_EFFECTS:
                    graphismes.effect_mask(self.saved[name])
                elif self.saved[name] not in self._options[name]:
                    raise ValueError("Choix indisponible")
        except (OSError, ValueError, TypeError, KeyError):
            self.saved = None
        self.values = (self.saved or self.defaults).copy()
        self.index = 0
        self.preview = None

    @property
    def field(self):
        return tuple(SETTINGS)[self.index]

    def option_key(self, field):
        return realisme.texture_field(self.values) if field == "texture" else field

    @property
    def choices(self):
        # La même ligne Textures pilote uniquement le profil en cours d’édition.
        return {name: self._options[self.option_key(name)] for name in SETTINGS}

    def value(self, field):
        return self.direct if field == "direct" else self.values[self.option_key(field)]

    def option_label(self, field, t):
        value = self.value(field)
        if field == "animations" and value == "classic" and t.code != "fr":
            # « Classiques » désigne aussi une collection du vestiaire.
            return t("Animations classiques")
        if field in graphismes.PLAYER_EFFECTS and value not in ("on", "off"):
            return " · ".join(f'{t("J")}{i}' for i, bit in enumerate(graphismes.effect_mask(value), 1)
                              if bit == "1")
        return t(self._options[self.option_key(field)][value])

    def visible(self, field):
        if field == "night":
            return realisme.active(self.values) or self.values["shader"] != "off"
        if field == "dof":
            return realisme.active(self.values)
        if field == "patrix_mobs":
            return realisme.active(self.values) and self.value("texture") != "patrix"
        return self.values["preset"] == "custom" or field not in CUSTOM_FIELDS

    def apply(self, manager, progress):
        # Le choix global ne doit pas télécharger les packs ni réparer le rendu à lui seul.
        if self.direct == self.saved_direct:
            return manager.set_graphics("classic", self.values, progress)
        graphics_changed = self.reset_requested or self.values != (self.saved or self.defaults)
        if graphics_changed:
            manager.set_graphics("classic", self.values, progress)
        manager.set_direct_launch(self.direct)
        message = "Lancement direct activé." if self.direct else "CLauncher s’ouvrira avant le jeu."
        return message + (" · Graphismes enregistrés." if graphics_changed else "")

    def change(self, field, delta):
        if not self.visible(field):
            return
        if field == "direct":
            self.direct = not self.direct
            return
        values = tuple(self.choices[field])
        if len(values) < 2:
            return
        if field in graphismes.PLAYER_EFFECTS and self.value(field) not in values:
            self.values[field] = "on" if delta > 0 else "off"
            return
        index = values.index(self.value(field))
        value = values[(index + delta) % len(values)]
        self._set_option(self.values, field, value)

    @staticmethod
    def _set_option(values, field, value):
        if (field == "shader" and value != "off") or (field == "backend" and value == "vulkan"):
            values["engine"] = "omega"
        elif field == "engine" and value == "classic":
            values["shader"] = "off"
            if values["backend"] == "vulkan":
                values["backend"] = "opengl"
        if field == "texture":
            field = realisme.texture_field(values)
        values[field] = value

    def preview_request(self):
        if self.terms or not self.visible(self.field):
            return None
        values = self.values.copy()
        if self.preview is not None:
            self._set_option(values, self.field, self.preview)
        return captures.request(self.field, values)

    def _effect_command(self, key):
        # Annuler rétablit uniquement cette ligne telle qu'elle était à l'ouverture.
        if self.effect_player is None:
            self.effect_original = self.value(self.field)
            self.effect_player = 0
            if key in ("pack", "uninstall"):
                return
        if key in ("back", "graphics", "pack", "uninstall", "activate"):
            if key in ("back", "graphics"):
                self.values[self.field] = self.effect_original
            self.effect_player = self.effect_original = None
        elif key in ("up", "down"):
            self.effect_player = (self.effect_player + (1 if key == "down" else -1)) % 4
        elif key in ("left", "right") or key.startswith("effect:"):
            if key.startswith("effect:"):
                self.effect_player = int(key.split(":")[1])
            mask = list(graphismes.effect_mask(self.value(self.field)))
            i = self.effect_player
            mask[i] = "0" if mask[i] == "1" else "1"
            self.values[self.field] = graphismes.effect_value("".join(mask))

    def command(self, key):
        if key.startswith("option:"):
            if self.effect_player is not None or self.terms or self.preview is not None:
                return
            _, index, key = key.split(":")
            self.index = int(index)
        if self.preview is not None:
            if key == "exit":
                return key
            if key in ("back", "activate", "pack", "uninstall", "graphics"):
                self.preview = None
            elif key in ("left", "right"):
                choices = tuple(self.choices[self.field])
                i = choices.index(self.preview) + (1 if key == "right" else -1)
                self.preview = choices[i % len(choices)]
            return
        if self.terms:
            if key in ("activate", "exit"):
                return key
            self.terms = False
            return
        if (self.field in graphismes.PLAYER_EFFECTS and key != "exit" and
                (self.effect_player is not None or key in ("pack", "uninstall") or key.startswith("effect:"))):
            self._effect_command(key)
            if key != "activate":
                return
        if key in ("pack", "uninstall"):
            # F2 ou Y / triangle, sans toucher aux options en cours d’édition.
            if self.preview_request() is not None:
                self.preview = self.value(self.field)
            return
        if (key == "activate" and self.value("texture") in ("rotrblocks", "rotrblocks3d")
                and (not self.saved or realisme.texture(self.saved) != self.value("texture"))):
            self.index = tuple(SETTINGS).index("texture")
            self.terms = True
            return
        if key in ("back", "graphics"):
            return "return"
        if key in ("exit", "activate"):
            return key
        if key == "update":
            self.reset_requested = True
            self.values = self.defaults.copy()
            if not self.visible(self.field):
                self.index = tuple(SETTINGS).index("texture")
        elif key in ("up", "down"):
            step = 1 if key == "down" else -1
            self.index = (self.index + step) % len(SETTINGS)
            while not self.visible(self.field):
                self.index = (self.index + step) % len(SETTINGS)
        elif key in ("left", "right"):
            self.change(self.field, 1 if key == "right" else -1)


class Selection:
    def __init__(self, entries, selected="classic", mode="all"):
        self.all_entries = entries
        self._filter(mode, selected)
        self.confirm = None
        self.waiting = None
        self.busy = False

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


def poll_pads(helper_path, window, command, controller=None):
    import evdev

    spec = importlib.util.spec_from_file_location("entrees_minecraft", helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    devices, seen = {}, set()
    refresh = 0
    active = None

    def tick():
        nonlocal refresh, seen, active
        now = time.monotonic()
        if now >= refresh:
            refresh = now + 2
            known = set(devices)
            try:
                paths = set(evdev.list_devices())
                for path in devices.keys() - paths:
                    devices.pop(path).device.close()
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
            if window.is_active() and actions:
                active = path
                if controller:
                    controller(pad.device)
                for action in actions:
                    command(action)
        if active not in devices and (active is not None or devices):
            active = min(devices, default=None)
            if controller:
                controller(devices[active].device if active is not None else None)
        return True

    return tick, devices


def stylesheet(unit, font):
    face = '"Jersey 10", sans-serif' if font else 'sans-serif'
    border, lift = max(1, unit//10), max(3, unit//4)
    return f"""
    * {{ font-family: sans-serif; font-size: {unit}px; color: #f0f5fc; }}
    window {{ background-color: #101a2b; }}
    viewport, scrolledwindow {{ background-color: transparent; }}
    .shade {{ background-color: rgba(3,13,27,.44); }}
    .panel {{
      background-color: rgba(13,28,47,.90); border-radius: 3px; padding: {unit}px;
      border: {border}px solid #091525; box-shadow: inset 0 {border*2}px rgba(192,220,250,.22);
    }}
    .heading, .title {{
      font-family: {face}; font-size: {int(unit*(2.55 if font else 1.65))}px;
      font-weight: {"normal" if font else "bold"}; color: #fff; text-shadow: 0 {border*2}px #08131d;
    }}
    .heading {{ font-size: {int(unit*(3.25 if font else 1.9))}px; }}
    .name {{ font-weight: bold; font-size: {int(unit*1.12)}px; }}
    .muted {{ color: #c1d3e6; font-size: {int(unit*.9)}px; }}
    .accent {{ color: #b6ec91; font-weight: bold; }}
    .warning {{ color: #ffd796; font-weight: bold; }}
    .legend {{ font-size: {int(unit*.94)}px; color: #f7fbff; font-weight: bold; text-shadow: 0 1px #0a1626; }}
    .keycap {{ color: #122335; background-color: #f3f8ff; font-size: {int(unit*.78)}px;
               border-radius: 5px; font-weight: bold; padding: 1px {unit//3}px;
               box-shadow: 0 2px #8397ad; text-shadow: none; }}
    button {{
      min-height: {unit}px; min-width: 0; border-radius: {border*2}px; background-image: none;
      background-color: rgba(26,44,66,.96); border: {border}px solid #061323;
      padding: {unit//2}px {unit*3//4}px; text-shadow: 0 1px #0a1522;
      box-shadow: inset 0 {border*2}px rgba(190,218,248,.26), inset 0 -{lift}px rgba(3,12,22,.55);
    }}
    button.row {{ background-color: rgba(20,37,57,.92); padding: {unit//2}px {unit}px; }}
    button:hover {{ border-color: #dceeff; background-color: #31516b; }}
    button.selected, button.primary, .setting.selected {{
      background-color: #3a7d2c; border-color: #d7fdbd;
      box-shadow: inset 0 {border*2}px #75b853, inset 0 -{lift}px #204d20;
    }}
    button.selected label, .setting.selected label {{ color: white; }}
    button.primary:hover {{ background-color: #49943b; }}
    button.filter {{ padding: {unit//3}px {unit*2//3}px; }}
    button.filter label {{ font-size: {int(unit*.93)}px; }}
    button.filter.selected {{ font-weight: bold; }}
    .setting {{ border-radius: 3px; border: 2px solid transparent; padding: {unit//3}px; }}
    .graphics .setting {{ padding: 0 {unit//3}px; border-width: 1px; }}
    progressbar.scale trough, progressbar.chosen trough {{
      background: #233952; border: 0; min-height: {unit // 2}px;
    }}
    progressbar.scale progress, progressbar.chosen progress {{
      background: #6095ba; border: 0; min-height: {unit // 2}px;
    }}
    progressbar.chosen progress {{ background: #b6ec91; }}
    button.option {{ background-color: transparent; border-color: transparent; padding: {unit//3}px; box-shadow: none; }}
    button.option:hover {{ background-color: rgba(142,196,243,.14); }}
    button.arrow {{ min-width: {2*unit}px; padding: {unit//3}px; }}
    .graphics button.option, .graphics button.arrow {{ padding: 0 {unit//3}px; border-width: 1px; }}
    button.skin-cell {{
      padding: {unit//4}px; border: {border*2}px solid #2e465d; transition-duration: 0s;
      background-color: #203850; box-shadow: inset 0 -{lift}px #132739;
    }}
    button.skin-cell:hover {{ background-color: #365a75; border-color: #e0efff; }}
    button.skin-cell.equipped {{ border-color: #87cfff; background-color: #305776; }}
    button.skin-cell.selected {{
      background-color: #38742f; border-color: #dbffab;
      box-shadow: inset 0 {border*2}px #75b853, inset 0 -{lift}px #214c20;
    }}
    button:disabled {{ opacity: 0.6; }}
    """.encode()


_RELOAD = object()


def run(manager, helper_path, prepare=None):
    nav = accueil.Navigation(langues.preference(manager))
    nav.active = manager.last_mode()
    player = musique.Player(manager)
    try:
        player.start()
        while True:
            result = _window(manager, helper_path, prepare, nav, player)
            if result is not _RELOAD:
                return result
    finally:
        player.stop()


def _window(manager, helper_path, prepare, nav, player):
    t = langues.Text(nav.language)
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

    entries = manager.entries()
    nav.sync(entries)
    menu = Selection(entries, nav.active)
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
    css.load_from_data(stylesheet(unit, font) + accueil.stylesheet(unit, font).encode())
    Gtk.StyleContext.add_provider_for_screen(window.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def box(vertical=False, spacing=unit):
        return Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL,
                       spacing=spacing)

    def label(text="", style="", wrap=False):
        widget = Gtk.Label(label=t(text), xalign=0)
        if style:
            widget.get_style_context().add_class(style)
        if wrap:
            widget.set_line_wrap(True)
            widget.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
            widget.set_width_chars(1)
            widget.set_max_width_chars(44)
        return widget

    def button(text, key, style=""):
        widget = Gtk.Button(label=t(text))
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
    pads = legendes.Legends(Gtk, GdkPixbuf, GLib, unit, lambda key: dispatch(key))
    home = accueil.Panel(Gtk, GdkPixbuf, GLib, Pango, manager.base, unit, screen, lambda key: dispatch(key), pads, t)
    scene = paysage.Scene(manager, home.background, Gtk, GdkPixbuf, GLib)

    def update_toggles():
        home.set_toggles(player.enabled, None if scene.failed else scene.enabled)
        home.toggles["updates"].set_text(t("Oui" if mise_a_jour.enabled(manager.base) else "Non"))

    scene.on_failure = update_toggles
    pages.add_named(home.widget, "home")
    rooms = None
    pending = None

    online_panel = online_ui.Panel(Gtk, GLib, Pango, unit, pads, t, lambda key: dispatch(key))
    online_panel.icon = home.icon
    pages.add_named(online_panel.widget, "online")
    audio = voice_ui.Panel(Gtk, GLib, Pango, unit, pads, t, lambda key: dispatch(key), manager)
    pages.add_named(audio.widget, "voice")
    network = reseau_ui.Panel(Gtk, GLib, Pango, unit, pads, t, lambda key: dispatch(key))
    pages.add_named(network.widget, "network")
    accounts = comptes.backend(manager)
    account_panel = comptes_ui.Panel(Gtk, GLib, Pango, unit, pads, t, lambda key: dispatch(key), accounts)
    pages.add_named(account_panel.widget, "accounts")

    def new_request():
        nonlocal rooms
        rooms = online.Rooms(manager, menu.item, t)
        online_panel.query = rooms.query

    def open_services(index=0):
        new_request()
        online_panel.microsoft_name = accounts.active_name()
        online_panel.open(menu.item, rooms.guest_name(), service=index)
        pages.set_visible_child_name("online")

    landscape = box(True, 0)
    landscape.get_style_context().add_class("landscape")
    pages.add_named(landscape, "details")
    shade = box(True, 0)
    shade.get_style_context().add_class("shade")
    landscape.pack_start(shade, True, True, 0)
    root = box(True, unit*3//4)
    root.set_border_width(unit * 2)
    shade.pack_start(root, True, True, 0)
    header = box()
    root.pack_start(header, False, False, 0)
    masthead = label("", "heading")
    header.pack_start(masthead, False, False, 0)
    counter = label("", "muted")
    header.pack_start(counter, False, False, 0)
    help_button = pads.button("LEFT", t("Guide"), "guide", shortcut="F3")
    header.pack_end(help_button, False, False, 0)
    filters = box(spacing=unit // 2)
    root.pack_start(filters, False, False, 0)
    tabs = {mode: button(text, "filter:" + mode, "filter") for mode, text in FILTRES.items()}
    for tab in tabs.values():
        filters.pack_start(tab, False, False, 0)
    filter_hint = box(spacing=unit//3)
    for element in (pads.icon("HK"), label("+"), pads.icon("SELECT"), label("/"), pads.icon("R1"), label("F4", "keycap")):
        element.set_valign(Gtk.Align.CENTER)
        filter_hint.pack_start(element, False, False, 0)
    filters.pack_end(filter_hint, False, False, 0)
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
    buttons = box(spacing=unit // 2)
    panel.pack_start(buttons, False, False, 0)
    primary = pads.button("A", "", "activate", "primary", "Enter")
    update = pads.button("X", t("Mettre à jour"), "update", shortcut="F5")
    remove = pads.button("Y", t("Retirer"), "uninstall", shortcut="Del")
    for action in (primary, update, remove):
        buttons.pack_start(action, False, False, 0)

    # Page dédiée pour que tous les réglages restent visibles sur un écran 720p.
    gallery = apercus.Gallery(Gtk, GdkPixbuf, GLib, screen, manager, unit, pads, t, box,
                             label, lambda key: dispatch(key))
    pages.add_named(gallery.page, "preview")
    enlarge = pads.button("Y", t("Aperçu") + "  ·  F2", "pack", shortcut="F2")
    enlarge.set_no_show_all(True)
    enlarge.get_child().show_all()
    header.pack_end(enlarge, False, False, 0)
    editor = box()
    root.pack_start(editor, True, True, 0)
    controls = box(True, 0)
    controls.set_size_request(int(screen.width * .55), -1)
    controls.get_style_context().add_class("panel")
    controls.get_style_context().add_class("graphics")
    editor.pack_start(controls, False, False, 0)
    controls.pack_start(label("LANCEMENT ET GRAPHISMES", "accent"), False, False, 0)
    fields = {}
    for index, (field, name) in enumerate(SETTINGS.items()):
        row = box(spacing=unit // 3)
        row.get_style_context().add_class("setting")
        caption = label(name)
        arrow_left = pads.button("LEFT", "", f"option:{index}:left", "arrow")
        arrow_right = pads.button("RIGHT", "", f"option:{index}:right", "arrow")
        command = "pack" if field in graphismes.PLAYER_EFFECTS else "right"
        value = button("", f"option:{index}:{command}", "option")
        value.set_size_request(int(screen.width * .22), -1)
        row.pack_start(caption, True, True, unit // 2)
        for control in (arrow_left, value, arrow_right):
            row.pack_start(control, False, False, 0)
        fields[field] = (row, value, arrow_left, arrow_right)
        controls.pack_start(row, True, True, 0)
    recipe_details = box(True, unit // 4)
    controls.pack_start(recipe_details, False, False, unit // 4)
    recipe_title = label(style="accent", wrap=True)
    recipe_mods = label(style="muted", wrap=True)
    recipe_distance = label(wrap=True)
    for widget in (Gtk.Separator(), recipe_title, recipe_distance, recipe_mods,
                   label("Les cartes avec leurs propres textures conservent leur rendu.", "muted", True)):
        recipe_details.pack_start(widget, False, False, 0)
    summary = box(True, unit // 3)
    summary.set_size_request(int(screen.width * .36), -1)
    summary.get_style_context().add_class("panel")
    editor.pack_start(summary, True, True, 0)
    field_title = label(style="accent", wrap=True)
    field_help = label(wrap=True)
    experiment = label("Omega est expérimental. Les réglages sont communs aux quatre vues. "
                       "Le rendu à quatre reste à tester.", "warning", True)
    for widget in (field_title, field_help, experiment):
        summary.pack_start(widget, False, False, 0)
    effect_picker = box(True, unit // 4)
    effect_rows = [button("", f"effect:{i}", "filter") for i in range(4)]
    for row in effect_rows:
        effect_picker.pack_start(row, False, False, 0)
    summary.pack_start(effect_picker, False, False, unit // 3)
    summary.pack_start(gallery.thumbnail, True, True, 0)
    apply_graphics = pads.button("A", t("Appliquer"), "activate", "primary", "Enter")
    reset_graphics = pads.button("X", t("Réinitialiser le rendu"), "update", shortcut="F5")
    summary.pack_end(apply_graphics, False, False, 0)
    summary.pack_end(reset_graphics, False, False, 0)
    # Ne pas additionner les hauteurs des deux pages au premier affichage.
    editor.show_all()
    editor.hide()
    editor.set_no_show_all(True)

    wardrobe = vestiaire_ui.Panel(Gtk, root, unit, button, label, box, lambda key: dispatch(key), pads, t,
                                  accounts, lambda: wardrobe_hints())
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
    confirm_survival = pads.button("START", t("Préparer ma survie"), "play", "primary")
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
    hints = box(spacing=unit*3//2)
    footer.pack_start(hints, True, True, 0)
    back = pads.button("B", t("Retour"), "back", "leave", "Esc")
    footer.pack_end(back, False, False, 0)
    page_hint = label(style="accent")
    footer.pack_end(page_hint, False, False, 0)
    rows = []
    def feedback(text):
        text = t(text)
        if pages.get_visible_child_name() == "home":
            home.feedback(text)
            return
        hints.hide()
        message.show()
        message.set_text(text)
        message.set_tooltip_text(text)

    def legends(*items):
        message.hide()
        for child in hints.get_children():
            child.destroy()
        for code, text in items:
            hints.pack_start(pads.hint(code, t(text)), False, False, 0)
        hints.show_all()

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
            subtitle = t(entry["category"])
            if not guide:
                subtitle += "   ·   " + t(STATES[entry["status"]])
            if not guide and entry.get("fiche"):
                f = entry["fiche"]
                count = str(f.minimum) if f.minimum == f.maximum else f"{f.minimum}–{f.maximum}"
                subtitle = count + " " + t("j.") + "   ·   " + subtitle
            status = label(subtitle, "muted")
            status.set_ellipsize(Pango.EllipsizeMode.END)
            content.pack_start(status, False, False, 0)
            row.connect("clicked", lambda _, i=index: select(i))
            items.pack_start(row, False, False, 0)
            rows.append(row)
        items.show_all()

    def reveal():
        # Au changement de langue, GTK peut encore exécuter un rappel de l'ancienne fenêtre.
        if closing or not rows or not listing.get_mapped():
            return
        rect = rows[(guide or menu).index].get_allocation()
        listing.get_vadjustment().clamp_page(rect.y, rect.y + rect.height)

    def page_progress(adj):
        limit = adj.get_upper() - adj.get_page_size()
        page_hint.set_visible(edit is None and not dressing and not composing and limit > 1)
        page_hint.set_text(t("Suite  →") if adj.get_value() < limit - 1 else
                           t("←  Début") if guide is not None else t("Début  →"))

    def after_layout(*_):
        # Les nouvelles lignes n'ont pas encore de coordonnées au changement de vue.
        if rows:
            reveal()

    items.connect("size-allocate", after_layout)
    reading.get_vadjustment().connect("changed", page_progress)
    reading.get_vadjustment().connect("value-changed", page_progress)

    def show_article(item):
        category.set_text(t(item["category"]).upper())
        for field in (description, facts, verification, hint, reason, source, buttons, spinner, filters):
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
        pads.change(back, t("Retour"))
        legends(("UD", "Rubrique"), ("LR", "Lire"), ("A", "Page suivante"))

    def begin_form(caption):
        menu.busy = False
        pages.set_visible_child_name("details")
        for widget in (body, filters, spinner, page_hint, help_button):
            widget.hide()
        spinner.stop()
        masthead.set_text(t(caption))
        back.set_sensitive(True)
        pads.change(back, t("Annuler"))

    def wardrobe_hint_state():
        form = wardrobe.form
        return (form.on_avatars, form.grid is not None, bool(form.index), form.can_upload,
                wardrobe.review.state if wardrobe.review else None)

    def wardrobe_hints():
        form = wardrobe.form
        review = wardrobe.review
        back.set_sensitive(not review or review.state != "sending")
        if review:
            if review.state == "confirm":
                items = [("UD", "Choisir"), ("A", "Valider")]
                if review.src.get_height() == 64:
                    items.insert(1, ("LR", "Bras"))
                legends(*items)
                pads.change(back, t("Annuler"))
            else:
                if review.state == "sending":
                    legends()
                else:
                    legends(("A", "Retour"))
                pads.change(back, t("Retour"))
        elif form.on_avatars:
            legends(("ALL", "Parcourir"), ("L1", "Joueur précédent"), ("R1", "Joueur suivant"), ("A", "Choisir"))
            pads.change(back, t("Retour"))
        elif form.grid is not None:
            legends(("ALL", "Parcourir"), ("X", "Pack suivant"), ("A", "Choisir"))
            pads.change(back, t("Retour"))
        else:
            if form.can_upload:
                legends(("UD", "Pseudo"), ("LR", "Tenue"), ("A", "Grille des skins"), ("X", "Profil Java"))
            elif form.index:
                legends(("UD", "Pseudo"), ("LR", "Tenue"), ("A", "Grille des skins"), ("START", "Appliquer"))
            else:
                legends(("UD", "Pseudo"), ("LR", "Modifier"), ("A", "Appliquer"))
            pads.change(back, t("Annuler"))

    def wardrobe_count():
        form = wardrobe.form
        masthead.set_text(t("Personnages 3D" if form.on_avatars else "Choisir mes skins"))
        if form.on_avatars:
            counter.set_text(f"{form.avatars.count} " + t("modèles 3D"))
            return
        models = form.models[form.names[max(0, form.index - 1)]] if form.names else ()
        count = sum(key is not None for key in models)
        counter.set_text(f"{count} " + t("modèles"))

    def show_wardrobe(data):
        nonlocal dressing
        dressing = True
        begin_form("Choisir mes skins")
        wardrobe.show(data)
        wardrobe_count()
        wardrobe_hints()

    def fox_ready(items, error):
        menu.busy = False
        wardrobe.widget.set_sensitive(True)
        back.set_sensitive(True)
        if items:
            wardrobe.add_fox(items)
            wardrobe_count()
            wardrobe_hints()
        else:
            feedback(error)

    def install_fox():
        # Le formulaire reste ouvert. Une erreur laisse aussi les quatre brouillons intacts.
        try:
            items = wine_fox.install(manager, lambda message: GLib.idle_add(feedback, message))
        except Exception as error:
            GLib.idle_add(fox_ready, None, f"Opération interrompue · {error}")
        else:
            GLib.idle_add(fox_ready, items, "")

    def refresh_survival():
        selected = composing.selected
        counter.set_text(f"{len(selected)} / {len(activities)} " + t("activités"))
        for i, (slug, choice) in enumerate(survie.MODS.items()):
            row = activities[i]
            row.set_label(("✓   " if slug in selected else "○   ") + t(choice[1]))
            style = row.get_style_context()
            (style.add_class if composing.index == i else style.remove_class)("selected")
        ready = bool(selected)
        existing = ready and any(entry["id"] == survie.key_for(selected) and entry["status"] == "installed"
                                 for entry in menu.all_entries)
        confirm_survival.set_sensitive(ready)
        pads.change(confirm_survival, t("Retrouver ma survie" if existing else "Préparer ma survie"),
                    "A" if not composing.field else "START")
        recipe.set_text(t(survie.title(selected) or "Choisis au moins une activité."))
        name.set_text(t(survie.MODS[composing.field][2] if composing.field else "Prêt à jouer ?"))
        tip.set_text(t(survie.MODS[composing.field][3] if composing.field else
                       "Valide pour ouvrir la fiche et lancer ta partie."))
        legends(("UD", "Choisir"), ("A", "Cocher"), ("START", "Préparer"))

    def show_graphics(form):
        nonlocal edit
        edit = form
        begin_form("Réglages")
        editor.show()
        refresh_graphics(retry=True)

    def refresh_graphics(retry=False):
        choices = edit.choices
        field = edit.field
        effect = field in graphismes.PLAYER_EFFECTS and not edit.terms
        picking = edit.effect_player is not None
        preset = edit.values["preset"]
        request = edit.preview_request()
        title = t(choices[edit.field][request.value]) if request else ""
        gallery.select(request, title, retry=retry)
        if edit.preview is not None:
            pages.set_visible_child_name("preview")
            return
        pages.set_visible_child_name("details")
        enlarge.set_visible(request is not None or effect)
        caption = ("Valider" if picking else "Par joueur") if effect else "Aperçu"
        pads.change(enlarge, t(caption) + "  ·  F2")
        effect_picker.set_visible(effect)
        if effect:
            mask = graphismes.effect_mask(edit.value(field))
            for i, row in enumerate(effect_rows):
                active = mask[i] == "1"
                row.set_label(("✓" if active else "○") + f'   {t("Joueur")} {i+1}   ·   ' +
                              t("Oui" if active else "Non"))
                style = row.get_style_context()
                (style.add_class if i == edit.effect_player else style.remove_class)("selected")
        gallery.thumbnail.set_visible(request is not None)
        # Laisser la place aux réglages de personnage et au résumé du profil en 720p.
        controls.set_spacing(unit // 12 if preset == "custom" else 0)
        recipe_details.set_visible(preset != "custom")
        if preset != "custom":
            ultra = preset == "ultra_realistic"
            recipe_title.set_text(edit.option_label("texture", t) + "  ·  Derivative 26.5  ·  OpenGL")
            recipe_distance.set_text(t("{solo} chunks en solo, {split} en écran partagé").format(
                solo=32 if ultra else 16, split=16 if ultra else 12))
            recipe_mods.set_text("Couchcraft Omega Iris  ·  EMF  ·  ETF  ·  Continuity  ·  Lithium"
                                 + ("  ·  Physics Mod" if ultra else ""))
        for name, (row, value, previous, following) in fields.items():
            row.set_visible(edit.visible(name))
            options_list = choices[name]
            style = row.get_style_context()
            (style.add_class if name == edit.field else style.remove_class)("selected")
            value.set_label(edit.option_label(name, t))
            # Un clic sur la valeur fixe affiche tout de même la raison du verrouillage.
            for control in (previous, following):
                control.set_sensitive(len(options_list) > 1)
        title = t(SETTINGS[field])
        if field == "direct":
            field_help.set_text(t(DIRECT_HELP))
        else:
            title += "  ·  " + edit.option_label(field, t)
            field_help.set_text(t(PLAYER_HELP) if picking else aide_graphismes.explication(field, edit.values, t.code))
        if edit.terms:
            field_help.set_text(t("Usage personnel uniquement. En confirmant, tu acceptes les conditions de rotrBLOCKS.")
                                + "\n\nhttps://illystray.com/terms/")
        field_title.set_text(title)
        controls.set_sensitive(not edit.terms and not picking)
        reset_graphics.set_visible(not edit.terms and not picking)
        pads.change(apply_graphics, t("Accepter et télécharger" if edit.terms else "Appliquer"))
        experiment.set_visible(not edit.terms and field not in ("direct", "fps", "vsync", "fps_limit", "night", "dof",
                                                              "animations", "firstperson", "skinlayers3d", "model_hud")
                               and (edit.values["engine"] == "omega" or preset != "custom"))
        changed = edit.direct != edit.saved_direct or edit.values != edit.saved
        counter.set_text(t("Non appliqué" if changed else "Réglages actuels"))
        if edit.terms:
            legends(("A", "Confirmer"))
        elif picking:
            legends(("UD", "Joueur"), ("LR", "Modifier"), ("Y", "Valider"), ("A", "Appliquer"))
        elif edit.saved is None:
            feedback("Graphismes illisibles. Vérifie les valeurs proposées puis applique-les.")
        elif effect:
            legends(("UD", "Choisir"), ("LR", "Tous"), ("Y", "Par joueur"), ("A", "Appliquer"))
        else:
            legends(("UD", "Choisir"), ("LR", "Modifier"), ("A", "Appliquer"), ("X", "Rendu par défaut"))

    def refresh(notice=""):
        current = guide or menu
        item = current.item
        editor.hide()
        enlarge.hide()
        wardrobe.hide()
        survival.hide()
        if not guide and nav.page != "modes":
            pages.set_visible_child_name("home")
            update_toggles()
            home.account.set_text(accounts.active_name())
            home.refresh(nav, menu.item, menu.busy, t(notice))
            return
        pages.set_visible_child_name("details")
        body.show()
        masthead.set_text(t("Aide" if guide else "Mode de jeu").upper())
        help_button.set_visible(guide is None)
        for index, row in enumerate(rows):
            style = row.get_style_context()
            (style.add_class if index == current.index else style.remove_class)("selected")
        counter.set_text(f"{current.index + 1} / {len(rows)}")
        help_button.set_sensitive(not menu.busy and not menu.confirm and menu.waiting is None)
        title.set_text(t(item["title"]))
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
            verification.set_text(t(card.validation))
            prefix = t(card.joueurs) + "   ·   "
            for (caption, value), (name, text) in zip(cells, card.lignes()[1:]):
                caption.set_text(t(name))
                value.set_text(t(text))
        category.set_text(prefix + t(item["category"]).upper() + "     ·     " + t(STATES[status]))
        for field, key in ((description, "description"), (hint, "hint"),
                           (reason, "reason"), (source, "url")):
            field.set_text(t(item.get(key) or ""))
            field.set_visible(bool(field.get_text()))
        waiting = menu.waiting is not None
        primary.set_visible(status != "blocked" and not waiting and not (menu.busy and status == "waiting"))
        pads.change(primary, t("Confirmer" if menu.confirm else
                               "Choisir mes mods" if status == "compose" else
                               "Attendre le fichier" if status == "waiting" else
                               "Sélectionner" if status in PLAYABLE else "Installer"))
        for action in (update, remove):
            action.set_visible(status == "installed" and not menu.confirm)
        listing.set_sensitive(not menu.confirm and not menu.busy and not waiting)
        pads.change(back, t("Annuler" if menu.confirm or waiting else "Retour"))
        buttons.set_sensitive(not menu.busy)
        back.set_sensitive(not menu.busy)
        spinner.set_visible(menu.busy or waiting)
        (spinner.start if menu.busy or waiting else spinner.stop)()
        if waiting:
            notice = "En attente du fichier. L’installation démarrera dès sa détection."
        if menu.confirm or notice:
            feedback(CONFIRM.get(menu.confirm) or notice)
        else:
            controls = [("UD", "Parcourir"), ("RIGHT", "Lire")]
            if status in PLAYABLE:
                controls.append(("START", "Jouer"))
            legends(*controls)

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
                GLib.idle_add(show_wardrobe, manager.wardrobe.open("classic", progress))
                return
            if action == "graphics":
                GLib.idle_add(show_graphics, GraphicsEdit(manager))
                return
            if action == "play":
                prepare(selected, progress=progress)
                GLib.idle_add(close_menu, selected)
                return
            if action == "save_skins":
                text = manager.wardrobe.save("classic", values, progress)
            elif action == "prepare_survival":
                selected = manager.compose(values, progress)
                text = "Ta survie est prête. Sélectionne-la pour jouer."
            elif action == "set_graphics":
                text = values.apply(manager, progress)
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

    def save_voice(values):
        try:
            voice.save(manager, values)
        except Exception as error:
            GLib.idle_add(audio.error, t(str(error)))
        else:
            GLib.idle_add(leave_voice)

    def leave_voice():
        audio.reset()
        refresh()

    def save_network(item, values, guest):
        try:
            reseau.save(manager, values)
            game = None
            if guest:
                # Aucun salon ou service VoxLink pour cette session locale.
                request = online.Rooms(manager, item, t)
                game = prepare(item["id"], request, dict(role="lan", nickname=values["nickname"]),
                               progress=lambda text: GLib.idle_add(network.busy, text))
        except Exception as error:
            GLib.idle_add(network.error, t(str(error)))
        else:
            GLib.idle_add(leave_network, game)

    def leave_network(game):
        network.reset()
        if game is None:
            refresh()
        else:
            close_menu(game)

    def connect(request, values):
        def progress(text):
            if request is rooms and pending is not None and not pending.is_set():
                online_panel.busy(text)

        try:
            game = prepare(request.key, request, values, progress=lambda text: GLib.idle_add(progress, text))
        except Exception as error:
            GLib.idle_add(connected, None, online.launch_error(t, error))
        else:
            GLib.idle_add(connected, game, "")

    def connected(game, error):
        nonlocal pending
        cancelled = pending.is_set()
        pending = None
        if cancelled or error or game is None:
            if game:
                game.close()
            new_request()
            online_panel.error("" if cancelled else error or online.message(t, "failed"))
            return
        online_panel.reset()
        close_menu(game)

    def dispatch(key):
        nonlocal menu, guide, edit, composing, dressing, rooms, pending
        if closing or menu.busy:
            return
        if rooms is not None:
            if pending is not None:
                if key in ("back", "exit") and not pending.is_set():
                    pending.set()
                    rooms.client.cancel()
                return
            if online_panel.request and key in ("back", "exit"):
                rooms.client.cancel()
                new_request()
            action = online_panel.command(key)
            if action == "return":
                rooms = None
                refresh()
            elif action == "exit":
                close_menu(None)
            elif action in ("accounts", "sign_in"):
                rooms = None
                account_panel.open(sign_in=action == "sign_in",
                                   on_selected=lambda: open_services(online_panel.form.index))
                pages.set_visible_child_name("accounts")
            elif action == "launch":
                new_request()
                pending = threading.Event()
                values = online_panel.values
                online_panel.busy(online.message(t, "servers" if values["role"] == "servers" else "prepare"))
                threading.Thread(target=connect, args=(rooms, values)).start()
            return
        if account_panel.form is not None:
            action = account_panel.command(key)
            if action == "return":
                if online_panel.form is not None:
                    open_services(online_panel.form.index)
                else:
                    refresh()
            elif action == "exit":
                close_menu(None)
            return
        if network.form is not None:
            action = network.command(key)
            if action == "return":
                refresh()
            elif action == "exit":
                close_menu(None)
            elif action == "refresh":
                network.refresh_addresses(reseau.local_addresses())
            elif action in ("apply", "guest"):
                network.busy(t("Préparation du profil…" if action == "guest" else "Réglages…"))
                threading.Thread(target=save_network, args=(menu.item, network.values, action == "guest")).start()
            return
        if audio.form is not None:
            action = audio.command(key)
            if action == "return":
                leave_voice()
            elif action == "exit":
                close_menu(None)
            elif action == "apply":
                audio.busy(voice.text(t, "install"))
                threading.Thread(target=save_voice, args=(audio.values,)).start()
            return
        if dressing:
            before, index = wardrobe_hint_state(), wardrobe.form.index
            action = wardrobe.command(key)
            if action == "exit":
                close_menu(None)
            elif action == "wine_fox":
                menu.busy = True
                wardrobe.widget.set_sensitive(False)
                back.set_sensitive(False)
                feedback("Wine Fox & Friends…")
                threading.Thread(target=install_fox).start()
            elif action in ("return", "apply"):
                dressing = False
                if action == "apply":
                    start_worker("save_skins", wardrobe.values)
                else:
                    refresh()
            else:
                if wardrobe.form.on_avatars or index != wardrobe.form.index or before[0] != wardrobe.form.on_avatars:
                    wardrobe_count()
                if before != wardrobe_hint_state():
                    wardrobe_hints()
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
                    feedback("Choisis au moins une activité.")
            return
        if edit:
            action = edit.command(key)
            if action in ("return", "activate"):
                gallery.select(None, "")
            if action == "return":
                edit = None
                refresh()
            elif action == "exit":
                close_menu(None)
            elif action == "activate":
                form, edit = edit, None
                start_worker("set_graphics", form)
            else:
                refresh_graphics(retry=key in ("pack", "uninstall"))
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
            if action == "updates":
                try:
                    mise_a_jour.set_enabled(manager.base, not mise_a_jour.enabled(manager.base))
                    refresh()
                except (OSError, ValueError) as error:
                    feedback(str(error))
                return
            if action in ("music", "animation"):
                option = player if action == "music" else scene
                try:
                    option.set_enabled(not option.enabled)
                    refresh()
                    if action == "music" and player.enabled and not player.available:
                        feedback("Pas de musique locale. Vérifie mpv et l’installation de Minecraft ou ajoute un fichier .ogg dans saves/minecraft/catalogue/musique/.")
                except (OSError, ValueError) as error:
                    feedback(str(error))
                return
            if action == "save_language":
                code = nav.rows[nav.index][0]
                try:
                    langues.Text(code)
                    langues.save(manager, code)
                except (ValueError, OSError) as error:
                    feedback(str(error))
                    return
                nav.language = code
                nav.command("back")
                close_menu(_RELOAD)
                return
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
        elif action == "voice":
            audio.open(voice.settings(manager))
            pages.set_visible_child_name("voice")
        elif action == "accounts":
            account_panel.open()
            pages.set_visible_child_name("accounts")
        elif action == "network":
            network.microsoft_name = accounts.active_name()
            values = reseau.settings(manager)
            values["nickname"] = reseau.guest_name(manager, menu.item["id"])
            network.open(menu.item, values, reseau.local_addresses())
            pages.set_visible_child_name("network")
        elif action == "online":
            open_services()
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
        if rooms is not None and online_panel.keypress(Gdk, event):
            return True
        if network.form is not None and network.keypress(Gdk, event):
            return True
        name = Gdk.keyval_name(event.keyval)
        key = KEYS.get(name)
        if name == "F8" and (dressing or rooms is not None or account_panel.form is not None or audio.form is not None
                             or network.form is not None or event.type == Gdk.EventType.KEY_RELEASE):
            key = "play"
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
        tick, devices = poll_pads(helper_path, window, dispatch, pads.controller)
        timer = GLib.timeout_add(20, tick)
    except (ImportError, OSError) as error:
        feedback(f"Manette indisponible · {error} · Utilise la souris ou le clavier.")
    try:
        Gtk.main()
    finally:
        scene.stop()
        audio.reset()
        network.reset()
        account_panel.reset()
        online_panel.reset()
        menu.cancel_wait()
        if timer is not None:
            GLib.source_remove(timer)
        for pad in devices.values():
            pad.device.close()
        Gtk.StyleContext.remove_provider_for_screen(window.get_screen(), css)
        window.destroy()
    return result
