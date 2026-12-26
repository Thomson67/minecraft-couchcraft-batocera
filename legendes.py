"""Légendes de manette dessinées localement. Les actions suivent la disposition Batocera."""
from weakref import WeakSet


# Les quatre positions sont celles du bas, de droite, de gauche et du haut.
FACE = {
    "A": ("#75d867", "M9 22l7-13 7 13M12 18h8", "#80b9ff", "M10 10l12 12M10 22l12-12"),
    "B": ("#ff837a", "M12 16h6a3 3 0 0 0 0-6h-6v12h6a3 3 0 0 0 0-6", "#ff8e93", "M23 16a7 7 0 1 1-14 0 7 7 0 1 1 14 0"),
    "X": ("#67baff", "M11 10l10 12M11 22l10-12", "#f7a3d8", "M10 10h12v12H10z"),
    "Y": ("#ffd36b", "M10 10l6 7 6-7M16 17v5", "#89efc4", "M16 9l8 13H8z"),
}
DIRECTIONS = {"UD": (0, 180), "LR": (90, 270), "LEFT": (270,), "RIGHT": (90,)}
LABELS = {"UD": "↑↓", "LR": "←→", "LEFT": "←", "RIGHT": "→", "START": "Start",
          "SELECT": "Select", "A": "A", "B": "B", "X": "X", "Y": "Y", "HK": "HK", "R1": "RB"}
PS = {"A": "×", "B": "○", "X": "□", "Y": "△", "START": "Options", "SELECT": "Create", "R1": "R1"}


def sony(device):
    info = getattr(device, "info", None)
    name = getattr(device, "name", "").lower()
    return getattr(info, "vendor", None) == 0x054c or any(n in name for n in ("dualshock", "dualsense", "playstation"))


def svg(code, playstation):
    if code in FACE:
        color, path = FACE[code][2:] if playstation else FACE[code][:2]
        shape = (f'<circle cx="16" cy="16" r="15" fill="#09121f" stroke="#0a1120" stroke-width="2"/>'
                 f'<circle cx="16" cy="15.5" r="13.35" fill="#192435" stroke="{color}" stroke-width="2.3"/>'
                 f'<path d="{path}" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
    elif code in DIRECTIONS:
        shape = '<path fill="#b9c9d6" stroke="#0b1628" stroke-width="1.5" d="M10 1h12v9h9v12h-9v9H10v-9H1V10h9z"/>'
        for angle in DIRECTIONS[code]:
            shape += (f'<g transform="rotate({angle} 16 16)"><path fill="#fff" d="M11 2h10v10l-5 4-5-4z"/>'
                      '<path fill="#172536" d="M16 4l4 5h-8z"/></g>')
    elif code in ("START", "SELECT"):
        if code == "START":
            strokes = "M9 10h14M9 16h14M9 22h14"
        elif playstation:
            strokes = "M16 8v7M8 11l4 5m12-5l-4 5"
        else:
            strokes = "M8 17V9h11M13 14h11v9H13z"
        shape = ('<circle cx="16" cy="16" r="15" fill="#142338" stroke="#dfebf7" stroke-width="2"/>'
                 f'<path stroke="#fff" stroke-width="2.4" d="{strokes}" fill="none"/>')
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

    def pixbuf(self, code):
        key = code, self.playstation
        if key not in self.cache:
            data = svg(*key)
            image = None
            if data:
                try:
                    loader = self.Pix.PixbufLoader.new_with_type("svg")
                    size = round(self.unit * 1.55)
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
        pix = self.pixbuf(code)
        text = PS.get(code, LABELS[code]) if self.playstation else LABELS[code]
        if pix:
            symbol = self.Gtk.Image.new_from_pixbuf(pix)
        else:
            symbol = self.Gtk.Label(label=text)
            symbol.get_style_context().add_class("keycap")
        symbol.get_accessible().set_name(text)
        box.add(symbol)
        symbol.show()

    def icon(self, code):
        box = self.Gtk.Box()
        box.set_valign(self.Gtk.Align.CENTER)
        self.icons.add(box)
        self._draw(box, code)
        return box

    def hint(self, code, text):
        group = self.Gtk.Box(spacing=max(4, self.unit//3))
        group.set_valign(self.Gtk.Align.CENTER)
        group.pack_start(self.icon(code), False, False, 0)
        group.caption = self.Gtk.Label(label=text)
        group.caption.get_style_context().add_class("legend")
        group.add(group.caption)
        return group

    def button(self, code, text, action, style="", shortcut=None):
        button = self.Gtk.Button()
        button.set_can_focus(False)
        button.add(self.hint(code, text))
        if style:
            button.get_style_context().add_class(style)
        if shortcut:
            button.set_tooltip_text(shortcut)
        button.connect("clicked", lambda *_: self.dispatch(action))
        return button

    def change(self, button, text, code=None):
        group = button.get_child()
        group.caption.set_text(text)
        if code:
            icon = group.get_children()[0]
            if icon.code != code:
                self._draw(icon, code)
