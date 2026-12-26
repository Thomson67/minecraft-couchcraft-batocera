"""Réglages vocaux communs et essai local du microphone, uniquement sur demande."""
import threading

from langues import LANGUAGES
import voice_mic


LABELS = {
    "enabled": ("Chat vocal", "Voice chat", "Sprachchat", "Chat de voz", "Chat vocale"),
    "activation": ("Activation", "Activation", "Aktivierung", "Activación", "Attivazione"),
    "shortcut": ("Raccourci manette", "Controller shortcut", "Controller-Taste", "Atajo del mando", "Scorciatoia pad"),
    "microphone": ("Microphone", "Microphone", "Mikrofon", "Micrófono", "Microfono"),
    "test": ("Tester le micro", "Test microphone", "Mikrofon testen", "Probar micrófono", "Prova microfono"),
    "sensitivity": ("Sensibilité", "Sensitivity", "Empfindlichkeit", "Sensibilidad", "Sensibilità"),
    "volume": ("Volume des voix", "Voice volume", "Sprachlautstärke", "Volumen de voz", "Volume delle voci"),
    "communication": ("Discussion", "Chat mode", "Chatmodus", "Conversación", "Conversazione"),
    "on": ("Activé", "On", "Ein", "Activado", "Attiva"),
    "off": ("Désactivé", "Off", "Aus", "Desactivado", "Disattiva"),
    "default": ("Par défaut", "Default", "Standard", "Predeterminado", "Predefinito"),
    "PTT": ("Maintenir pour parler", "Push to talk", "Push-to-Talk", "Pulsar para hablar", "Premi per parlare"),
    "VOICE": ("À la voix", "Voice activation", "Sprachaktivierung", "Por voz", "A voce"),
    "proximity": ("Proximité", "Proximity", "Nähe", "Proximidad", "Prossimità"),
    "group": ("Groupe", "Group", "Gruppe", "Grupo", "Gruppo"),
    "save": ("Enregistrer", "Save", "Speichern", "Guardar", "Salva"),
    "refresh": ("Actualiser les micros", "Refresh microphones", "Mikrofone suchen", "Buscar micrófonos", "Cerca microfoni"),
    "scan": ("Recherche des micros…", "Finding microphones…", "Mikrofone werden gesucht…", "Buscando micrófonos…", "Ricerca microfoni…"),
    "shared": ("Un micro par PC", "One microphone per PC", "Ein Mikrofon pro PC", "Un micrófono por PC", "Un microfono per PC"),
    "stop": ("Arrêter", "Stop", "Stopp", "Detener", "Interrompi"),
    "level": ("Niveau du micro", "Microphone level", "Mikrofonpegel", "Nivel del micrófono", "Livello del microfono"),
    "peak": ("Niveau maximal", "Peak level", "Spitzenpegel", "Nivel máximo", "Livello massimo"),
    "speak": ("Parle normalement pendant 5 secondes.", "Speak normally for 5 seconds.",
              "Sprich 5 Sekunden lang in normaler Lautstärke.", "Habla con normalidad durante 5 segundos.",
              "Parla normalmente per 5 secondi."),
    "silent": ("Aucun son détecté. Vérifie le micro et son bouton de coupure.",
               "No sound detected. Check the microphone and mute switch.",
               "Kein Ton erkannt. Prüfe Mikrofon und Stummschalter.",
               "No se detecta sonido. Comprueba el micrófono y el botón de silencio.",
               "Nessun suono rilevato. Verifica il microfono e il tasto muto."),
    "missing": ("Ce micro est introuvable. Rebranche-le ou sélectionne un autre micro avant de jouer.",
                "Microphone not found. Reconnect it or select another microphone before playing.",
                "Mikrofon nicht gefunden. Schließe es wieder an oder wähle vor dem Spielen ein anderes aus.",
                "No se encuentra el micrófono. Vuelve a conectarlo o elige otro antes de jugar.",
                "Microfono non trovato. Ricollegalo o scegline un altro prima di giocare."),
    "unavailable": ("Test impossible. Vérifie le micro, puis actualise la liste.",
                    "Unable to test. Check the microphone, then refresh the list.",
                    "Test nicht möglich. Prüfe das Mikrofon und aktualisiere die Liste.",
                    "No se pudo hacer la prueba. Comprueba el micrófono y actualiza la lista.",
                    "Prova non riuscita. Verifica il microfono e aggiorna l’elenco."),
    "help_enabled": (
        "Active le vocal sur chaque PC qui souhaite participer. Ce réglage s’applique à tous les modes dès la prochaine partie locale ou Online.",
        "Enable voice chat on each participating PC. This applies to every game mode from the next local or Online game.",
        "Aktiviere den Sprachchat auf jedem teilnehmenden PC. Die Einstellung gilt für alle Modi ab dem nächsten lokalen oder Online-Spiel.",
        "Activa el chat en cada PC participante. El ajuste se aplica a todos los modos a partir de la próxima partida local u Online.",
        "Attiva la chat su ogni PC partecipante. L’opzione vale per tutte le modalità dalla prossima partita locale o Online."),
    "help_PTT": (
        "Maintiens le raccourci pour parler. Relâche-le pour couper le micro.",
        "Hold the shortcut to talk. Release it to mute the microphone.",
        "Halte die Tastenkombination zum Sprechen gedrückt. Lass sie los, um das Mikrofon stummzuschalten.",
        "Mantén el atajo para hablar. Suéltalo para silenciar el micrófono.",
        "Tieni premuta la combinazione per parlare. Rilasciala per disattivare il microfono."),
    "help_VOICE": (
        "Le micro transmet dès que le son dépasse le seuil. Les conversations dans la pièce peuvent être entendues. Le raccourci coupe ou réactive le micro.",
        "The mic transmits when sound exceeds the threshold. Conversations in the room may be heard. Use the shortcut to mute or unmute.",
        "Das Mikrofon sendet ab dem Schwellenwert. Gespräche im Raum können hörbar sein. Per Tastenkombination schaltest du das Mikrofon stumm oder wieder ein.",
        "El micro transmite al superar el umbral. Se pueden oír conversaciones de la habitación. El atajo silencia o reactiva el micro.",
        "Il microfono trasmette oltre la soglia. Si possono sentire le conversazioni nella stanza. La scorciatoia disattiva o riattiva il microfono."),
    "help_shortcut": (
        "Maintiens la touche Hotkey de Batocera et appuie sur la touche choisie. Si tu désactives ce raccourci, utilise les commandes clavier du mod.",
        "Hold the Batocera Hotkey and press the selected button. If you disable this shortcut, use the mod’s keyboard controls.",
        "Halte den Batocera-Hotkey gedrückt und drücke die gewählte Taste. Ohne diese Kombination kannst du die Tastatursteuerung der Mod verwenden.",
        "Mantén pulsada la tecla Hotkey de Batocera y pulsa el botón elegido. Sin este atajo, usa las teclas del mod.",
        "Tieni premuto il tasto Hotkey di Batocera e premi il pulsante scelto. Se disattivi la scorciatoia, usa i comandi da tastiera della mod."),
    "help_microphone": (
        "Choisis le micro partagé par les joueurs de ce PC. Par défaut, le jeu utilise le périphérique d’entrée du système. Actualise la liste après un branchement.",
        "Select the microphone shared by players on this PC. By default the game uses the system input. Refresh the list after connecting a device.",
        "Wähle das gemeinsame Mikrofon für diesen PC. Standardmäßig nutzt das Spiel den Systemeingang. Aktualisiere die Liste nach dem Anschließen.",
        "Elige el micrófono compartido en este PC. Por defecto se usa la entrada del sistema. Actualiza la lista al conectar un dispositivo.",
        "Scegli il microfono condiviso su questo PC. Di norma si usa l’ingresso di sistema. Aggiorna l’elenco dopo il collegamento."),
    "help_test": (
        "Valide pour mesurer le niveau sonore pendant 5 secondes. Le test reste local, sans enregistrer ni transmettre ta voix.",
        "Confirm to check the sound level for 5 seconds. The test runs locally without saving or transmitting your voice.",
        "Bestätige, um den Pegel 5 Sekunden lang lokal zu messen. Deine Stimme wird weder gespeichert noch gesendet.",
        "Confirma para medir el nivel de sonido durante 5 segundos. La prueba es local. Tu voz no se guarda ni se transmite.",
        "Conferma per misurare il livello per 5 secondi. La prova è locale. La tua voce non viene salvata né trasmessa."),
    "help_sensitivity": (
        "En activation à la voix, augmente la sensibilité si tes mots sont coupés. Réduis-la si le bruit ambiant déclenche le micro.",
        "For voice activation, increase sensitivity if words get cut off. Lower it if background noise triggers the mic.",
        "Erhöhe bei Sprachaktivierung die Empfindlichkeit, falls Wörter fehlen. Senke sie, wenn Hintergrundgeräusche das Mikrofon aktivieren.",
        "En modo por voz, sube la sensibilidad si se cortan tus palabras. Bájala si el ruido activa el micro.",
        "Con l’attivazione a voce, aumenta la sensibilità se le parole si interrompono. Riducila se il rumore attiva il microfono."),
    "help_volume": (
        "Règle le volume des autres joueurs sur ce PC. Les effets du jeu gardent leur volume actuel.",
        "Adjust the volume of other players on this PC. Game sounds keep their current volume.",
        "Regle die Lautstärke der anderen Spieler auf diesem PC. Die Spielgeräusche bleiben gleich laut.",
        "Ajusta el volumen de los demás jugadores en este PC. Los sonidos del juego conservan su volumen.",
        "Regola il volume degli altri giocatori su questo PC. I suoni del gioco mantengono il proprio volume."),
    "help_communication": (
        "L’hôte choisit le mode de discussion. En proximité, la voix s’éloigne avec le personnage. En groupe, les participants s’entendent même à distance.",
        "The host chooses how to chat. In proximity mode voices fade with distance. In group mode players can hear each other even when far apart.",
        "Der Gastgeber wählt den Chatmodus. Im Näherungsmodus werden entfernte Stimmen leiser. In der Gruppe hört ihr euch auch aus der Ferne.",
        "El anfitrión elige el modo. En proximidad, la voz se atenúa con la distancia. En grupo, los participantes se oyen incluso desde lejos.",
        "L’host sceglie la modalità. In prossimità, le voci si attenuano con la distanza. In gruppo ci si sente anche da lontano."),
}


FIELDS = ("enabled", "activation", "shortcut", "microphone", "test", "sensitivity", "volume", "communication")
OPTIONS = {"enabled": (False, True), "activation": ("PTT", "VOICE"), "shortcut": ("l3", "r3", "l2", "r2", "off"),
           "communication": ("proximity", "group")}


class Selection:
    """Conserver les modifications dans le menu jusqu'à la validation."""
    def __init__(self, values):
        self.values = dict(values)
        self.index = 0
        self.devices = None

    @property
    def field(self):
        return FIELDS[self.index]

    def command(self, key):
        if key == "play":
            return "apply"
        if key == "update":
            return "refresh"
        if key in ("exit", "back"):
            return "exit" if key == "exit" else "return"
        if key.startswith("voice:"):
            _, field, key = key.split(":")
            self.index = FIELDS.index(field)
        if key in ("up", "down"):
            self.index = (self.index + (1 if key == "down" else -1)) % len(FIELDS)
            return
        if key not in ("activate", "left", "right"):
            return
        field = self.field
        if field == "test":
            return "test" if key == "activate" else None
        value = self.values[field]
        delta = -1 if key == "left" else 1
        if field in ("sensitivity", "volume"):
            value = 0 if key == "activate" and value == 100 else min(100, max(0, value + delta * 5))
        else:
            if field == "microphone":
                if self.devices is None:
                    return
                options = ("", *self.devices)
            else:
                options = OPTIONS[field]
            value = options[(options.index(value) + delta) % len(options)] if value in options else options[0]
        self.values[field] = value


class Panel:
    def __init__(self, Gtk, GLib, Pango, unit, pads, t, dispatch, manager):
        self.Gtk, self.GLib, self.Pango = Gtk, GLib, Pango
        self.unit, self.pads, self.t = unit, pads, t
        self.dispatch, self.manager = dispatch, manager
        self.locale = list(LANGUAGES).index(t.code)
        self.widget = Gtk.Overlay()
        self.widget.add(self.box(True, "landscape"))
        shade = self.box(True, "shade")
        self.widget.add_overlay(shade)
        self.root = self.box(True)
        self.root.set_border_width(2 * unit)
        shade.add(self.root)
        self.root.set_vexpand(True)
        header = self.box()
        header.add(self.label(self.tr("enabled"), "heading"))
        header.add(self.label("Simple Voice Chat", "muted"))
        header.pack_end(self.label(self.tr("shared"), "accent"), False, False, 0)
        self.root.add(header)

        body = self.box()
        self.root.pack_start(body, True, True, 0)
        self.rows = self.box(True, "panel")
        self.rows.set_homogeneous(True)
        self.rows.set_spacing(unit // 4)
        self.rows.get_style_context().add_class("graphics")
        body.pack_start(self.rows, True, True, 0)
        self.lines = {}
        for field in FIELDS:
            row = self.box(False, "setting")
            self.rows.add(row)
            row.add(self.label(self.tr(field), "name"))
            if field == "test":
                content = pads.hint("A", "5 s")
                content.set_halign(Gtk.Align.CENTER)
            elif field == "shortcut":
                content = self._shortcuts()
            else:
                content = self.label("", lines=1)
                content.set_xalign(.5)
            if field != "test":
                row.pack_end(pads.button("RIGHT", "", f"voice:{field}:right", "arrow"), False, False, 0)
            choice = self.button(field, content)
            choice.set_size_request(unit * 14, -1)
            row.pack_end(choice, False, False, 0)
            if field != "test":
                row.pack_end(pads.button("LEFT", "", f"voice:{field}:left", "arrow"), False, False, 0)
            self.lines[field] = row, content

        info = self.box(True, "panel")
        info.set_size_request(29 * unit, -1)
        body.pack_end(info, False, False, 0)
        self.title = self.label("", "title", 2)
        self.detail = self.label("", "accent", 3)
        self.shortcut_detail = self._shortcuts()
        self.shortcut_detail.set_halign(Gtk.Align.START)
        self.help = self.label("", lines=7)
        self.notice = self.label("", "warning", 5)
        for part in (self.title, self.detail, self.shortcut_detail, Gtk.Separator(), self.help, self.notice):
            info.add(part)
        self.meter = Gtk.ProgressBar()
        self.reading = self.label("", "accent", 1)
        info.pack_end(self.meter, False, False, unit // 2)
        info.pack_end(self.reading, False, False, 0)

        self.footer = self.box()
        self.root.add(self.footer)
        self.footer.add(pads.hint("UD", t("Choisir")))
        self.footer.add(pads.hint("LR", t("Modifier")))
        self.footer.add(pads.button("X", self.tr("refresh"), "update", shortcut="F5"))
        self.footer.pack_end(pads.button("B", t("Annuler"), "back", "leave", "Esc"), False, False, 0)
        save = pads.button("START", self.tr("save"), "play", "primary", "F8")
        self.footer.pack_end(save, False, False, 0)
        self.stop = pads.button("B", self.tr("stop"), "back", "leave", "Esc")
        self.root.add(self.stop)
        self.testing = None
        self.reset()

    def tr(self, key):
        return LABELS[key][self.locale]

    def box(self, vertical=False, style=""):
        box = self.Gtk.Box(orientation=self.Gtk.Orientation.VERTICAL if vertical else self.Gtk.Orientation.HORIZONTAL,
                           spacing=self.unit * 3 // 4)
        if style:
            box.get_style_context().add_class(style)
        return box

    def label(self, text, style="", lines=0):
        label = self.Gtk.Label(label=text, xalign=0)
        if style:
            label.get_style_context().add_class(style)
        if lines:
            label.set_width_chars(1)
            label.set_max_width_chars(1)
            label.set_line_wrap(lines > 1)
            label.set_line_wrap_mode(self.Pango.WrapMode.WORD_CHAR)
            label.set_lines(lines)
            label.set_ellipsize(self.Pango.EllipsizeMode.END)
        return label

    def _shortcuts(self):
        choices = self.Gtk.Stack()
        choices.set_halign(self.Gtk.Align.CENTER)
        for value in OPTIONS["shortcut"]:
            group = self.box()
            group.set_halign(self.Gtk.Align.CENTER)
            if value == "off":
                group.add(self.label(self.tr("off")))
            else:
                group.add(self.pads.icon("HK"))
                group.add(self.label("+"))
                group.add(self.pads.icon(value.upper()))
            choices.add_named(group, value)
        return choices

    def button(self, field, content):
        button = self.Gtk.Button()
        button.set_can_focus(False)
        button.add(content)
        button.get_style_context().add_class("option")
        button.connect("clicked", lambda *_: self.dispatch(f"voice:{field}:activate"))
        return button

    @property
    def values(self):
        return dict(self.form.values)

    def reset(self):
        if self.testing:
            self.testing.set()
        self.testing = self.form = self.scanning = self.peak = None
        self.locked = False

    def open(self, values):
        self.reset()
        self.form = Selection(values)
        self.widget.show_all()
        self.scan()

    def scan(self):
        if self.scanning:
            return
        token = self.scanning = object()
        self.render()

        def complete(names):
            if token is self.scanning:
                self.form.devices = names
                self.scanning = None
                if not self.locked:
                    self.render()

        def worker():
            try:
                names = voice_mic.devices(self.manager)
            except (voice_mic.MicError, OSError):
                names = []
            self.GLib.idle_add(complete, names)
        threading.Thread(target=worker, daemon=True).start()

    def busy(self, text):
        self.locked = True
        self.render(text)

    def error(self, text):
        self.locked = False
        self.render(text)

    def test(self):
        device = self.form.values["microphone"]
        cancel = self.testing = threading.Event()
        self.peak = -100.
        self.render()

        def level(db):
            if cancel is self.testing:
                self.peak = max(db, self.peak)
                self.show_level(db)

        def finish(error):
            if cancel is not self.testing:
                return
            self.testing = None
            if error:
                self.peak = None
                self.render(self.tr("unavailable"))
            else:
                self.render(self.tr("silent") if self.peak <= -99 else "")

        def worker():
            try:
                voice_mic.test(self.manager, device, lambda db: self.GLib.idle_add(level, db), cancel)
            except (voice_mic.MicError, OSError):
                self.GLib.idle_add(finish, True)
            else:
                self.GLib.idle_add(finish, False)
        threading.Thread(target=worker, daemon=True).start()

    def show_level(self, db):
        caption = self.tr("level" if self.testing else "peak")
        self.reading.set_text(f"{caption}   {db:.0f} dBFS")
        self.meter.set_fraction(max(0., min(1., (100 + db) / 100)))

    def command(self, key):
        if not self.form or self.locked:
            return
        if key == "exit":
            self.reset()
            return "exit"
        if self.testing:
            if key in ("activate", "back"):
                self.testing.set()
                self.testing = self.peak = None
                self.render()
            return
        action = self.form.command(key)
        if action in ("apply", "return"):
            return action
        self.peak = None
        if action == "refresh":
            self.scan()
        elif action == "test":
            self.test()
        else:
            self.render()

    def value(self, field):
        value = self.form.values[field]
        if field == "enabled":
            return self.tr("on" if value else "off")
        if field in ("volume", "sensitivity"):
            return f"{value} %"
        if field == "microphone":
            return value or self.tr("default")
        return self.tr(value)

    def render(self, message=""):
        field, values = self.form.field, self.form.values
        for key, (row, label) in self.lines.items():
            style = row.get_style_context()
            (style.add_class if key == field else style.remove_class)("selected")
            if key == "shortcut":
                label.set_visible_child_name(values[key])
            elif key != "test":
                label.set_text(self.value(key))
        mode = values["activation"]
        self.title.set_text(self.tr(field))
        self.shortcut_detail.set_visible(field == "shortcut")
        self.detail.set_visible(field != "shortcut")
        if field == "shortcut":
            self.shortcut_detail.set_visible_child_name(values[field])
        else:
            detail = self.value("microphone" if field == "test" else field)
            if field == "sensitivity":
                detail += f"   ·   {-5 - .75 * values[field]:g} dBFS"
            self.detail.set_text(detail)
        self.help.set_text(self.tr("help_" + (mode if field == "activation" else field)))
        if not message:
            if self.testing:
                message = self.tr("speak")
            elif self.scanning:
                message = self.tr("scan")
            elif values["microphone"] and values["microphone"] not in self.form.devices:
                message = self.tr("missing")
            elif field == "shortcut" or (mode == "VOICE" and field == "enabled" and values["enabled"]):
                message = self.tr("help_" + mode)
        self.notice.set_text(message)
        self.notice.set_visible(bool(message))
        if self.peak is not None:
            self.show_level(self.peak)
        self.reading.set_visible(self.peak is not None)
        self.meter.set_visible(self.peak is not None)
        self.footer.set_sensitive(not self.locked)
        self.rows.set_sensitive(not self.locked and not self.testing)
        self.stop.set_visible(bool(self.testing))
        self.footer.set_visible(not self.testing)
