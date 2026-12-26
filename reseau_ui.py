"""Réglages LAN et lancement invité. Le formulaire ne modifie aucun fichier."""
import lancement
import online_ui
import reseau

# Ordre des langues du lanceur.
LABELS = {
    "title": ("Réseau", "Network", "Netzwerk", "Red", "Rete"),
    "enabled": ("Ouverture LAN automatique", "Auto-open to LAN", "LAN automatisch öffnen",
                "Abrir en LAN automáticamente", "Apri in LAN automaticamente"),
    "on": ("Activée", "On", "Ein", "Activada", "Attiva"),
    "off": ("Désactivée", "Off", "Aus", "Desactivada", "Disattivata"),
    "port": ("Port LAN", "LAN port", "LAN-Port", "Puerto LAN", "Porta LAN"),
    "auto": ("Auto", "Auto", "Auto", "Auto", "Auto"),
    "fixed": ("Fixe", "Fixed", "Fest", "Fijo", "Fissa"),
    "apply": ("Enregistrer", "Save", "Speichern", "Guardar", "Salva"),
    "guest": ("Lancer en invité LAN", "Play as a LAN guest", "Als LAN-Gast starten",
              "Jugar como invitado en LAN", "Gioca come ospite LAN"),
    "addresses": ("IP locale de ce PC", "This PC’s local IP", "Lokale IP dieses PCs",
                  "IP local de este PC", "IP locale di questo PC"),
    "refresh_ip": ("Actualiser l’IP", "Refresh IP", "IP aktualisieren", "Actualizar IP", "Aggiorna IP"),
    "missing": ("Aucune IPv4 détectée. Vérifie le réseau puis actualise.",
                "No IPv4 address found. Check your network and refresh.",
                "Keine IPv4-Adresse gefunden. Prüfe das Netzwerk und aktualisiere die Liste.",
                "No se encontró ninguna IPv4. Comprueba la red y actualiza.",
                "Nessun indirizzo IPv4 trovato. Verifica la rete e aggiorna."),
    "range": ("Saisis un port de 1024 à 65535. Laisse vide ou saisis 0 pour Auto.",
              "Enter a port from 1024 to 65535. Leave blank or enter 0 for Auto.",
              "Gib einen Port von 1024 bis 65535 ein. Leer oder 0 bedeutet Auto.",
              "Escribe un puerto del 1024 al 65535. Déjalo vacío o escribe 0 para Auto.",
              "Inserisci una porta da 1024 a 65535. Lascia vuoto o inserisci 0 per Auto."),
    "help_enabled": (
        "Quand tu ouvres un monde en Solo, les joueurs du même réseau peuvent le rejoindre. Désactive cette option pour le garder privé.",
        "Opening a singleplayer world lets others on your local network join. Turn this off to keep it private.",
        "Andere im lokalen Netzwerk können deiner Einzelspielerwelt beitreten. Schalte diese Option aus, um die Welt privat zu halten.",
        "Al abrir un mundo en solitario podrán entrar otros jugadores de tu red local. Desactiva esta opción para mantenerlo privado.",
        "Quando apri un mondo in giocatore singolo, altri giocatori della rete locale possono entrare. Disattiva per tenerlo privato."),
    "help_port": (
        "Utilise Gauche ou Droite pour choisir Auto ou Fixe. Valide pour saisir le numéro. En mode Auto, le jeu indique le port dans le chat.",
        "Use Left / Right to switch between automatic and fixed ports. Select to enter a number. In Auto mode, the game shows the port in chat.",
        "Links / Rechts wechselt zwischen automatischem und festem Port. Bestätige, um eine Nummer einzugeben. Bei Auto steht der Port im Chat.",
        "Izquierda / Derecha cambia entre puerto automático y fijo. Confirma para escribir el número. En Auto, el puerto aparece en el chat.",
        "Sinistra / Destra cambia tra porta automatica e fissa. Conferma per inserire il numero. In Auto, la porta appare nella chat."),
    "help_nickname": (
        "Ce pseudo sert aussi dans Online quand tu rejoins une partie. Ton pseudo local et celui que tu utilises pour héberger ne changent pas.",
        "You also use this name when joining an Online game. Your name for local play and hosting stays the same.",
        "Dieser Name gilt auch, wenn du einem Online-Spiel beitrittst. Dein Name für lokale Spiele und als Gastgeber bleibt gleich.",
        "También usarás este nombre al entrar en una partida de Online. Tu nombre local y de anfitrión no cambia.",
        "Questo nome vale anche quando entri in una partita Online. Il nome locale e quello che usi per ospitare non cambiano."),
    "help_apply": (
        "Enregistre ces réglages sur ce PC. Pour héberger, retourne à l’accueil, choisis JOUER puis ouvre ton monde en Solo.",
        "Save these settings on this PC. To host, go back to the main menu, choose PLAY and open a singleplayer world.",
        "Speichere die Einstellungen auf diesem PC. Zum Hosten gehe ins Hauptmenü, wähle SPIELEN und öffne deine Einzelspielerwelt.",
        "Guarda los ajustes en este PC. Para alojar una partida, vuelve al inicio, elige JUGAR y abre tu mundo en solitario.",
        "Salva le impostazioni su questo PC. Per ospitare, torna al menu principale, scegli GIOCA e apri il mondo in giocatore singolo."),
    "help_guest": (
        "Enregistre et lance le mode sélectionné avec ton pseudo d’invité. Dans Minecraft, choisis Multijoueur puis le monde de l’hôte.",
        "Save and launch the selected mode with your guest name. In Minecraft, choose Multiplayer and select the host’s world.",
        "Speichere und starte den gewählten Modus mit deinem Gastnamen. Wähle in Minecraft Mehrspieler und dann die Welt des Gastgebers.",
        "Guarda y abre el modo elegido con tu nombre de invitado. En Minecraft, elige Multijugador y selecciona el mundo del anfitrión.",
        "Salva e avvia la modalità scelta con il nome dell’ospite. In Minecraft, scegli Multigiocatore e poi il mondo di chi ospita."),
}

FIELDS = ("enabled", "port", "nickname", "apply", "guest")
DEFAULT_PORT = 25565


class PortKeyboard(online_ui.Keyboard):
    """Le premier chiffre saisi remplace le port proposé. X en retire le dernier chiffre."""
    keys = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "Auto", "0", str(DEFAULT_PORT))

    def __init__(self, port):
        super().__init__("port", str(port or ""))
        self.replace = True

    def insert(self, char):
        if char in ("Auto", str(DEFAULT_PORT)):
            self.value = "" if char == "Auto" else char
            self.replace = True
        elif len(char) == 1 and char in "0123456789":
            if self.replace:
                self.value = ""
                self.replace = False
            if len(self.value) < 5:
                self.value += char

    def command(self, key):
        if key in ("up", "down"):
            self.index = (self.index + (3 if key == "down" else -3)) % len(self.keys)
            return
        if key == "update":
            self.replace = False
        return super().command(key)


class Selection:
    def __init__(self, item, values):
        self.item, self.draft = item, dict(values)
        self.fixed = self.draft["port"] or DEFAULT_PORT
        self.index, self.notice, self.keyboard = 0, "", None

    @property
    def field(self):
        return FIELDS[self.index]

    def command(self, key):
        self.notice = ""
        if key == "exit":
            return "exit"
        if self.keyboard:
            action = self.keyboard.command(key)
            if action == "save":
                value = self.keyboard.value
                if self.field == "port":
                    value = int(value or 0)
                    if not reseau.valid_port(value):
                        self.notice = "range"
                        return
                    if value:
                        self.fixed = value
                self.draft[self.field] = value
            if action:
                self.keyboard = None
            return
        if key == "back":
            return "return"
        if key == "update":
            return "refresh"
        if key.startswith("net:"):
            self.index = FIELDS.index(key[4:])
            key = "activate"
        if key in ("up", "down"):
            self.index = (self.index + (1 if key == "down" else -1)) % len(FIELDS)
        elif key == "play" or (key == "activate" and self.field in ("apply", "guest")):
            if not lancement.valid_guest_name(self.draft["nickname"]):
                self.index, self.notice = FIELDS.index("nickname"), "invalid_nickname"
                return
            return "apply" if key == "play" else self.field
        elif key in ("left", "right", "activate"):
            if self.field == "enabled":
                self.draft["enabled"] = not self.draft["enabled"]
            elif self.field == "port":
                if key == "activate":
                    self.keyboard = PortKeyboard(self.draft["port"])
                else:
                    self.draft["port"] = 0 if self.draft["port"] else self.fixed
            elif self.field == "nickname" and key == "activate":
                self.keyboard = online_ui.Keyboard("nickname", self.draft["nickname"])


class Panel(online_ui.Panel):
    def tr(self, key):
        return LABELS[key][self.locale] if key in LABELS else super().tr(key)

    def open(self, item, values, addresses):
        self.reset()
        self.form = Selection(item, values)
        self.refresh_addresses(addresses)

    def refresh_addresses(self, addresses):
        self.addresses = list(addresses)
        if self.form:
            self.render()

    def error(self, text):
        self.locked = False
        if self.form:
            self.render(text)

    def command(self, key):
        if self.locked or not self.form:
            return
        result = self.form.command(key)
        if result in ("return", "exit"):
            self.reset()
        elif result is None:
            self.render()
        return result

    def _numbers(self):
        board = self.form.keyboard
        if self.layout != board.keys:
            self.layout = board.keys
            for child in self.root.get_children():
                child.destroy()
            header = self._box()
            header.add(self._label(self.tr("port"), "title"))
            self.entry = self._label("", "name")
            header.add(self.entry)
            self.root.add(header)
            self.hint = self._label(self.tr("range"), "muted", 2)
            self.root.add(self.hint)
            grid = self.Gtk.Grid(column_homogeneous=True, row_homogeneous=True,
                                 column_spacing=self.unit // 3, row_spacing=self.unit // 3)
            self.root.pack_start(grid, True, True, 0)
            self.buttons = []
            for index, key in enumerate(board.keys):
                button = self._button(f"letter:{index}", False)
                button.set_label(key)
                grid.attach(button, index % 3, index // 3, 1, 1)
                self.buttons.append(button)
            footer = self._box()
            footer.add(self.pads.hint("A", self.t("Choisir")))
            footer.add(self.pads.button("X", self.tr("erase"), "update", shortcut="Backspace"))
            footer.pack_end(self.pads.button("B", self.tr("cancel"), "back", "leave", "Esc"), False, False, 0)
            footer.pack_end(self.pads.button("START", self.t("Valider"), "play", "primary", "Enter"), False, False, 0)
            self.root.add(footer)
            self.widget.show_all()
        for index, button in enumerate(self.buttons):
            style = button.get_style_context()
            (style.add_class if index == board.index else style.remove_class)("selected")
        style = self.hint.get_style_context()
        (style.add_class if self.form.notice else style.remove_class)("warning")
        self.entry.set_text(board.value or self.tr("auto"))

    def render(self, message=""):
        form, tr = self.form, self.tr
        if form.keyboard:
            if form.field == "port":
                self._numbers()
            else:
                self._input()
            return
        self.layout = None
        self.buttons = []
        self.entry = self.counter = None
        for child in self.root.get_children():
            child.destroy()
        header = self._box()
        header.add(self._label(tr("title"), "heading"))
        header.add(self._label("LAN", "muted"))
        header.pack_start(self._label(self.t(form.item["title"]), "name", 1), True, True, 0)
        self.root.add(header)
        panes = self._box()
        panes.set_homogeneous(True)
        self.root.pack_start(panes, True, True, 0)
        rows, summary = self._box(True), self._box(True, "panel")
        panes.add(rows)
        panes.add(summary)
        rows.set_sensitive(not self.locked)
        port = form.draft["port"]
        enabled = tr("on" if form.draft["enabled"] else "off")
        port_value = f'{tr("fixed")}   {port}' if port else tr("auto")
        details = dict(enabled=f"‹  {enabled}  ›", port=f"‹  {port_value}  ›", nickname=form.draft["nickname"] or "—")
        for field in FIELDS:
            row = self._button("net:" + field, field == form.field)
            caption = self._box(True)
            caption.set_spacing(0)
            caption.set_valign(self.Gtk.Align.CENTER)
            caption.add(self._label(tr(field), "name", 1))
            if field in details:
                caption.add(self._label(details[field], "muted", 1))
            row.add(caption)
            row.set_size_request(-1, self.unit * 4)
            rows.add(row)
        summary.add(self._label(tr(form.field), "title", 2))
        summary.add(self._label(tr("help_" + form.field), "", 6))
        if form.field in ("nickname", "guest"):
            summary.add(self._label(tr("nickname_tip"), "", 5))
        summary.add(self.Gtk.Separator())
        summary.add(self._label(tr("addresses"), "accent"))
        if self.addresses:
            suffix = f":{port}" if port and form.draft["enabled"] else ""
            targets = "   ·   ".join(address + suffix for address in self.addresses)
            summary.add(self._label(targets, "name", 5))
        else:
            summary.add(self._label(tr("missing"), "warning", 3))
        footer = self._box()
        if message or form.notice:
            footer.pack_start(self._label(message or tr(form.notice), "warning", 2), True, True, 0)
        else:
            footer.add(self.pads.hint("UD", self.t("Choisir")))
            footer.add(self.pads.hint("A", self.t("Valider")))
            footer.add(self.pads.button("X", tr("refresh_ip"), "update", shortcut="F5"))
            footer.pack_end(self.pads.button("START", tr("apply"), "play", "primary", "F8"), False, False, 0)
        footer.pack_end(self.pads.button("B", self.t("Retour"), "back", "leave", "Esc"), False, False, 0)
        self.root.add(footer)
        self.widget.show_all()
