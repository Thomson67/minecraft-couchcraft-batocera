"""Légendes de manette dessinées localement. Les actions suivent la disposition Batocera."""
from weakref import WeakSet


# Les quatre positions sont celles du bas, de droite, de gauche et du haut.
FACE = {
    "A": ("#75d867", "M9 22l7-13 7 13M12 18h8", "#80b9ff", "M10 10l12 12M10 22l12-12"),
    "B": ("#ff837a", "M12 16h6a3 3 0 0 0 0-6h-6v12h6a3 3 0 0 0 0-6", "#ff8e93", "M23 16a7 7 0 1 1-14 0 7 7 0 1 1 14 0"),
    "X": ("#67baff", "M11 10l10 12M11 22l10-12", "#f7a3d8", "M10 10h12v12H10z"),
    "Y": ("#ffd36b", "M10 10l6 7 6-7M16 17v5", "#89efc4", "M16 9l8 13H8z"),
}
DIRECTIONS = {"UD": (0, 180), "LR": (90, 270), "LEFT": (270,), "RIGHT": (90,),
              "UP": (0,), "DOWN": (180,), "ALL": (0, 90, 180, 270)}
LABELS = {"UD": "↑↓", "LR": "←→", "LEFT": "←", "RIGHT": "→", "UP": "↑", "DOWN": "↓", "ALL": "↕ ↔",
          "START": "Start", "SELECT": "Select", "A": "A", "B": "B", "X": "X", "Y": "Y", "HK": "HK",
          "L1": "LB", "R1": "RB", "L2": "LT", "R2": "RT", "L3": "LS", "R3": "RS"}
PS = {"A": "×", "B": "○", "X": "□", "Y": "△", "START": "Options", "SELECT": "Create",
      "L1": "L1", "R1": "R1", "L2": "L2", "R2": "R2", "L3": "L3", "R3": "R3"}

# Les légendes à deux caractères restent lisibles même avec une police incomplète.
LETTERS = {
    "H": "M0 10v12M7 10v12M0 16h7",
    "K": "M0 10v12M7 10l-7 6 7 6",
    "L": "M0 10v12h7",
    "R": "M0 22V10h4a3 3 0 0 1 0 6H0m3 0 4 6",
    "B": "M0 10h4a3 3 0 0 1 0 6H0h4a3 3 0 0 1 0 6H0z",
    "T": "M0 10h7M3.5 10v12",
    "S": "M7 10H3a3 3 0 0 0 0 6h1a3 3 0 0 1 0 6H0",
    "1": "M0 13l4-3v12M1 22h6",
    "2": "M0 13c0-4 7-4 7 0 0 3-7 5-7 9h7",
    "3": "M0 10h4a3 3 0 0 1 0 6H2h2a3 3 0 0 1 0 6H0",
}


def sony(device):
    info = getattr(device, "info", None)
    vendor = getattr(info, "vendor", None)
    if vendor in (0x054c, 0x045e):
        return vendor == 0x054c
    name = (getattr(device, "name", None) or "").lower().replace("-", " ")
    compact = "".join(name.split())
    return (any(n in compact for n in ("dualshock", "dualsense", "playstation"))
            or bool(set(name.split()) & {"sony", "ps3", "ps4", "ps5", "ds4"}))


def label(code, playstation):
    return PS.get(code, LABELS[code]) if playstation else LABELS[code]


def svg(code, playstation):
    if code in FACE:
        color, path = FACE[code][2:] if playstation else FACE[code][:2]
        shape = (f'<circle cx="16" cy="16" r="15" fill="#09121f" stroke="#0a1120" stroke-width="2"/>'
                 f'<circle cx="16" cy="15.5" r="13.35" fill="#192435" stroke="{color}" stroke-width="2.3"/>'
                 f'<path d="{path}" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
    elif code in DIRECTIONS:
        shape = ('<path fill="#192435" stroke="#d3e2f2" stroke-width="1.6" stroke-linejoin="round" '
                 'd="M10 1h12v9h9v12h-9v9H10v-9H1V10h9z"/>')
        for angle in DIRECTIONS[code]:
            shape += f'<path transform="rotate({angle} 16 16)" fill="#fff" d="M16 4l5 8H11z"/>'
    elif code in ("START", "SELECT"):
        if code == "START":
            strokes = "M9 10h14M9 16h14M9 22h14"
        elif playstation:
            strokes = "M16 8v7M8 11l4 5m12-5l-4 5"
        else:
            strokes = "M8 17V9h11M13 14h11v9H13z"
        outline = ('<path d="M12 2h8q7 0 7 7v14q0 7-7 7h-8q-7 0-7-7V9q0-7 7-7z"/>'
                   if playstation else '<circle cx="16" cy="16" r="15"/>')
        shape = (f'<g fill="#192435" stroke="#dfebf7" stroke-width="2">{outline}</g>'
                 f'<path stroke="#fff" stroke-width="2.4" d="{strokes}" fill="none"/>')
    elif code in LABELS:
        left, right = label(code, playstation)
        shape = ('<path d="M6 4h20q5 0 5 5v14q0 5-5 5H6q-5 0-5-5V9q0-5 5-5z" '
                 'fill="#192435" stroke="#dfebf7" stroke-width="1.8"/>'
                 '<g stroke="#fff" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" fill="none">'
                 f'<path transform="translate(6 0)" d="{LETTERS[left]}"/>'
                 f'<path transform="translate(19 0)" d="{LETTERS[right]}"/></g>')
    else:
        return None
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">{shape}</svg>').encode()


class Legends:
    def __init__(self, Gtk, GdkPixbuf, GLib, unit, dispatch):
        self.Gtk, self.Pix, self.GLib = Gtk, GdkPixbuf, GLib
        self.unit, self.dispatch = unit, dispatch
        self.playstation = False
        self.cache = {}
        self.icons = WeakSet()

    def controller(self, device):
        ps = sony(device)
        if ps != self.playstation:
            self.playstation = ps
            for icon in list(self.icons):
                self._draw(icon, icon.code)

    def pixbuf(self, code, compact=False):
        size = round(self.unit * (1.2 if compact else 1.55))
        key = code, self.playstation, size
        if key not in self.cache:
            data = svg(code, self.playstation)
            image = None
            if data:
                try:
                    loader = self.Pix.PixbufLoader.new_with_type("svg")
                    loader.set_size(size, size)
                    loader.write(data)
                    loader.close()
                    image = loader.get_pixbuf()
                except self.GLib.Error:
                    pass
            self.cache[key] = image
        return self.cache[key]

    def _draw(self, box, code):
        box.code = code
        for child in box.get_children():
            child.destroy()
        pix = self.pixbuf(code, box.compact)
        text = label(code, self.playstation)
        if pix:
            symbol = self.Gtk.Image.new_from_pixbuf(pix)
        else:
            symbol = self.Gtk.Label(label=text)
            symbol.get_style_context().add_class("keycap")
        symbol.get_accessible().set_name(text)
        box.set_tooltip_text(text)
        box.add(symbol)
        symbol.show()
        group = box.get_parent()
        if group and hasattr(group, "legend_shortcut") and group.get_parent():
            self._describe(group.get_parent())

    def icon(self, code, compact=False):
        box = self.Gtk.Box()
        box.compact = compact
        box.set_valign(self.Gtk.Align.CENTER)
        self.icons.add(box)
        box.connect("destroy", self.icons.discard)
        self._draw(box, code)
        return box

    def hint(self, code, text, compact=False):
        group = self.Gtk.Box(spacing=max(4, self.unit//3))
        group.set_valign(self.Gtk.Align.CENTER)
        group.pack_start(self.icon(code, compact), False, False, 0)
        group.caption = self.Gtk.Label(label=text)
        group.caption.get_style_context().add_class("legend")
        group.caption.set_no_show_all(True)
        group.caption.set_visible(bool(text))
        group.add(group.caption)
        return group

    def _describe(self, button):
        group = button.get_child()
        icon = group.get_children()[0]
        icon.set_tooltip_text(None)  # La bulle du bouton inclut le raccourci clavier.
        key = label(icon.code, self.playstation)
        name = "  ·  ".join(filter(None, (key, group.caption.get_text(), group.legend_shortcut)))
        button.get_accessible().set_name(name)
        button.set_tooltip_text(name)

    def button(self, code, text, action, style="", shortcut=None):
        button = self.Gtk.Button()
        button.set_can_focus(False)
        group = self.hint(code, text, compact=style == "arrow")
        group.set_halign(self.Gtk.Align.CENTER)
        button.add(group)
        if style:
            button.get_style_context().add_class(style)
        group.legend_shortcut = shortcut
        self._describe(button)
        button.connect("clicked", lambda *_: self.dispatch(action))
        return button

    def change(self, button, text, code=None):
        group = button.get_child()
        group.caption.set_text(text)
        group.caption.set_visible(bool(text))
        if code:
            icon = group.get_children()[0]
            if icon.code != code:
                self._draw(icon, code)
                return
        self._describe(button)
