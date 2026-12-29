"""Choix du profil de jeu et connexion Microsoft à la manette."""
from math import ceil
import threading
import time

import comptes
import online_ui
import qr_connexion


# Ordre des langues du lanceur (fr, en, de, es, it).
LABELS = {
    "local": ("Profil local", "Local profile", "Lokales Profil", "Perfil local", "Profilo locale"),
    "microsoft": ("Compte Microsoft", "Microsoft account", "Microsoft-Konto", "Cuenta Microsoft", "Account Microsoft"),
    "active": ("Actif", "Active", "Aktiv", "Activo", "Attivo"),
    "local_help": ("Utilise ton pseudo local. Pour jouer avec des amis, l’hôte doit accepter les profils locaux.",
                   "Use your local name. To play with friends, the host must accept local profiles.",
                   "Verwende deinen lokalen Namen. Für gemeinsame Spiele muss der Gastgeber lokale Profile erlauben.",
                   "Usa tu nombre local. Para jugar con amigos, el anfitrión debe aceptar perfiles locales.",
                   "Usa il tuo nome locale. Per giocare con gli amici, l’host deve accettare i profili locali."),
    "microsoft_help": ("Connecte un compte qui donne accès à Minecraft Java Edition. Le jeu utilisera le nom de ton profil Java.",
                       "Sign in with an account that has access to Minecraft Java Edition. The game will use your Java profile name.",
                       "Melde dich mit einem Konto mit Zugriff auf Minecraft Java Edition an. Im Spiel erscheint dein Java-Profilname.",
                       "Inicia sesión con una cuenta que tenga acceso a Minecraft Java Edition. Se usará el nombre de tu perfil Java.",
                       "Accedi con un account che ha accesso a Minecraft Java Edition. Il gioco userà il nome del tuo profilo Java."),
    "switch": ("Tu peux revenir au profil local sans déconnecter ce compte.",
               "You can switch to the local profile without signing out.",
               "Du kannst zum lokalen Profil wechseln, ohne dich abzumelden.",
               "Puedes volver al perfil local sin cerrar la sesión.",
               "Puoi tornare al profilo locale senza disconnettere questo account."),
    "identity": ("Changer de profil peut changer ton inventaire dans un même monde.",
                 "Switching profiles can change your inventory in the same world.",
                 "Ein Profilwechsel kann dein Inventar in derselben Welt ändern.",
                 "Al cambiar de perfil, tu inventario puede cambiar en el mismo mundo.",
                 "Cambiando profilo, il tuo inventario può cambiare nello stesso mondo."),
    "remember": ("Mémoriser jusqu’au redémarrage", "Remember until restart", "Bis zum Neustart merken",
                 "Recordar hasta reiniciar", "Ricorda fino al riavvio"),
    "temporary": ("Tu restes connecté pour cette partie. À la prochaine ouverture du lanceur, tu devras te reconnecter.",
                  "You stay signed in for this launcher session and the game you start.",
                  "Die Anmeldung gilt für diese Launcher-Sitzung und das gestartete Spiel.",
                  "La sesión se mantiene en esta apertura del lanzador y en la partida que inicies.",
                  "L’accesso vale per questa sessione del launcher e per la partita che avvii."),
    "shared": ("Jusqu’au redémarrage de Batocera, les autres utilisateurs de ce PC pourront jouer avec ton compte. Pense à te déconnecter.",
               "Until Batocera restarts, other users of this PC can play with your account. Remember to sign out.",
               "Bis Batocera neu startet, können andere Nutzer dieses PCs mit deinem Konto spielen. Denke daran, dich abzumelden.",
               "Hasta que reinicies Batocera, otros usuarios de este PC podrán jugar con tu cuenta. Recuerda cerrar la sesión.",
               "Fino al riavvio di Batocera gli altri utenti di questo PC potranno giocare con il tuo account. Ricorda di disconnetterti."),
    "login": ("Connexion par QR code", "Sign in with a QR code", "Mit QR-Code anmelden",
              "Entrar con código QR", "Accedi con codice QR"),
    "wait": ("Demande du code à Microsoft…", "Requesting a code from Microsoft…",
             "Code wird bei Microsoft angefordert…", "Solicitando el código a Microsoft…", "Richiesta del codice a Microsoft…"),
    "scan": ("1. Scanne ce QR code avec ton téléphone ou ouvre cette adresse dans ton navigateur.",
             "1. Scan this QR code with your phone or open this address in your browser.",
             "1. Scanne den QR-Code mit deinem Smartphone oder öffne diese Adresse im Browser.",
             "1. Escanea el código QR con tu móvil o abre esta dirección en el navegador.",
             "1. Scansiona il codice QR con il telefono o apri questo indirizzo nel browser."),
    "enter": ("2. Saisis ce code sur la page Microsoft et confirme la connexion.",
              "2. Enter this code on the Microsoft page and confirm sign-in.",
              "2. Gib diesen Code auf der Microsoft-Seite ein und bestätige die Anmeldung.",
              "2. Introduce este código en la página de Microsoft y confirma el inicio de sesión.",
              "2. Digita il codice sulla pagina Microsoft e conferma l’accesso."),
    "safe": ("Saisis uniquement un code que tu as toi-même demandé sur ce PC. Ne le partage pas.",
             "Only use a code you requested on this PC. Never share it.",
             "Verwende nur einen Code, den du selbst an diesem PC angefordert hast. Teile ihn nicht.",
             "Usa solo el código que has solicitado en este PC. No lo compartas.",
             "Usa solo il codice che hai richiesto su questo PC. Non condividerlo."),
    "time": ("Temps restant", "Time left", "Verbleibende Zeit", "Tiempo restante", "Tempo rimasto"),
    "forget": ("Déconnecter et oublier", "Sign out and forget", "Abmelden und entfernen",
               "Cerrar sesión y olvidar", "Disconnetti e dimentica"),
    "confirm": ("Oublier ce compte sur ce PC ?", "Forget this account on this PC?", "Konto auf diesem PC entfernen?",
                "¿Olvidar la cuenta en este PC?", "Dimenticare l’account su questo PC?"),
    "forget_help": ("Tu repasseras au profil local. Tes mondes et ton compte Microsoft seront conservés.",
                    "You will return to the local profile. Your worlds and Microsoft account will be kept.",
                    "Du wechselst zum lokalen Profil. Deine Welten und dein Microsoft-Konto bleiben erhalten.",
                    "Volverás al perfil local. Conservarás tus mundos y tu cuenta Microsoft.",
                    "Tornerai al profilo locale. I tuoi mondi e il tuo account Microsoft saranno conservati."),
}


class Selection:
    def __init__(self, status):
        self.status = status
        self.page = "choose"
        self.index = int(status["microsoft"])
        self.remember = False

    @property
    def rows(self):
        if self.page == "confirm":
            return ("cancel", "forget")
        if self.page == "login":
            return ("login", "remember")
        return ("local", "microsoft", "forget") if self.status["name"] else ("local", "microsoft")

    @property
    def field(self):
        return self.rows[self.index]

    def command(self, key):
        if key == "exit":
            return "exit"
        if key == "back":
            if self.page == "choose":
                return "return"
            self.index = 2 if self.page == "confirm" else 1
            self.page = "choose"
            self.remember = False
        elif key in ("up", "down"):
            self.index = (self.index + (1 if key == "down" else -1)) % len(self.rows)
        elif key in ("left", "right") and self.field == "remember":
            self.remember = not self.remember
        elif key.startswith("account:") and key[8:] in self.rows:
            self.index = self.rows.index(key[8:])
            return self.command("activate")
        elif key == "activate":
            if self.field == "cancel":
                return self.command("back")
            if self.page == "confirm":
                return "forget"
            if self.field == "remember":
                self.remember = not self.remember
            elif self.field == "forget":
                self.page, self.index = "confirm", 0
            elif self.field == "microsoft" and not self.status["configured"]:
                return "unconfigured"
            elif self.field == "microsoft" and not self.status["name"]:
                self.page, self.index = "login", 0
            else:
                return self.field


class Panel(online_ui.Panel):
    """Le QR et le code utilisateur ne sont présents que sur la page d’attente."""
    pending = timer = None
    on_selected = None
    direct_login = False

    def __init__(self, Gtk, GLib, Pango, unit, pads, t, dispatch, backend):
        self.backend = backend
        super().__init__(Gtk, GLib, Pango, unit, pads, t, dispatch)

    def tr(self, key):
        if key == "cancel":
            return self.t("Annuler")
        return LABELS[key][self.locale]

    def _cancel(self):
        if self.pending is not None:
            self.pending.set()
            self.pending = None
        if self.timer is not None:
            self.GLib.source_remove(self.timer)
            self.timer = None
        self.counter = None

    def reset(self):
        self._cancel()
        self.on_selected = None
        self.direct_login = False
        super().reset()

    def open(self, *, sign_in=False, on_selected=None):
        self.reset()
        self.form = Selection(self.backend.status())
        self.on_selected = on_selected
        if sign_in:
            self.form.index = self.form.rows.index("microsoft")
            # Un compte déjà connu doit être sélectionné explicitement.
            if self.form.status["configured"] and not self.form.status["name"]:
                self.form.command("activate")
                self.direct_login = True
        self.render()

    def _selected(self):
        # Depuis Online, revenir au choix du service avec le nom du profil.
        # Aucune ouverture de serveur à la seule validation du QR.
        if self.on_selected:
            callback = self.on_selected
            self.reset()
            callback()
        else:
            self.form = Selection(self.backend.status())
            self.render()

    def _complete(self, cancel, error):
        if self.pending is not cancel:
            return
        self._cancel()
        # La réponse peut avoir été validée juste avant Retour ou l’expiration,
        # pendant que le callback attend encore le fil GTK.
        status = self.backend.status()
        if status["microsoft"]:
            self._selected()
            return
        self.render(comptes.message(self.t, error) if error else "")

    def command(self, key):
        if self.form is None:
            return
        if self.pending is not None:
            if key == "back":
                self._complete(self.pending, None)
                return
            if key != "exit":
                return
        if key == "back" and self.direct_login and self.form.page == "login":
            self.reset()
            return "return"
        action = self.form.command(key)
        if action in ("return", "exit"):
            self.reset()
            return action
        if action == "login":
            self._login()
            return
        if action == "unconfigured":
            self.render(comptes.message(self.t, action))
            return
        try:
            if action == "forget":
                self.backend.forget()
            elif action in ("local", "microsoft"):
                self.backend.select(action == "microsoft")
        except Exception as error:
            self.render(comptes.message(self.t, getattr(error, "code", "storage")))
            return
        if action in ("local", "microsoft"):
            self._selected()
        else:
            if action == "forget":
                self.form = Selection(self.backend.status())
            self.render()

    def _login(self):
        self._cancel()
        cancel = self.pending = threading.Event()
        remember = self.form.remember
        self.render()

        def show(url, code, lifetime):
            deadline = time.monotonic() + lifetime
            self.GLib.idle_add(self._challenge, cancel, url, code, deadline)

        def run():
            try:
                self.backend.login(show, cancel, remember)
            except Exception as error:
                self.GLib.idle_add(self._complete, cancel, getattr(error, "code", "service"))
            else:
                self.GLib.idle_add(self._complete, cancel, None)

        threading.Thread(target=run, daemon=True).start()

    def _challenge(self, cancel, url, code, deadline):
        if self.pending is not cancel:
            return
        self._clear()
        left, right = self._panes()
        left.set_valign(self.Gtk.Align.CENTER)
        try:
            left.add(self._qr(url))
        except (ValueError, self.GLib.Error):
            self._complete(cancel, "service")
            return
        right.add(self._label(self.tr("scan"), "", 4))
        right.add(self._label(url, "accent", 2))
        right.add(self.Gtk.Separator())
        right.add(self._label(self.tr("enter"), "", 4))
        # Police monospace pour distinguer les lettres et les chiffres du code.
        label = self._label(code)
        attrs = self.Pango.AttrList()
        attrs.insert(self.Pango.attr_family_new("monospace"))
        attrs.insert(self.Pango.attr_size_new_absolute(2 * self.unit * self.Pango.SCALE))
        attrs.insert(self.Pango.attr_weight_new(self.Pango.Weight.BOLD))
        label.set_attributes(attrs)
        right.add(label)
        self.counter = self._label("", "muted")
        right.add(self.counter)
        right.add(self._label(self.tr("safe"), "warning", 5))
        self._footer()
        self.widget.show_all()

        def tick():
            if self.pending is not cancel:
                return False
            remaining = ceil(deadline - time.monotonic())
            if remaining <= 0:
                self.timer = None
                self._complete(cancel, "expired")
                return False
            self.counter.set_text(f"{self.tr('time')}   {remaining // 60:02}:{remaining % 60:02}")
            return True

        if tick():
            self.timer = self.GLib.timeout_add(1000, tick)

    def _qr(self, url):
        from gi.repository import GdkPixbuf
        qr = qr_connexion.matrix(url)
        size = len(qr)
        pixels = bytes(0 if dark else 255 for row in qr for dark in row for _ in range(3))
        pixbuf = GdkPixbuf.Pixbuf.new_from_bytes(self.GLib.Bytes.new(pixels), GdkPixbuf.Colorspace.RGB,
                                                 False, 8, size, size, size*3)
        side = max(1, self.unit * 23 // size) * size
        return self.Gtk.Image.new_from_pixbuf(pixbuf.scale_simple(side, side, GdkPixbuf.InterpType.NEAREST))

    def _clear(self):
        for child in self.root.get_children():
            child.destroy()
        header = self._box()
        header.add(self._label(self.t("Comptes"), "heading"))
        status = self.form.status
        active = "microsoft" if status["microsoft"] else "local"
        caption = self.tr(active)
        if active == "microsoft" and status["name"]:
            caption += "   ·   " + status["name"]
        header.add(self._label(caption, "accent"))
        self.root.add(header)

    def _panes(self):
        panes = self._box()
        panes.set_homogeneous(True)
        self.root.pack_start(panes, True, True, 0)
        rows, summary = self._box(True), self._box(True, "panel")
        panes.add(rows)
        panes.add(summary)
        return rows, summary

    def _footer(self):
        footer = self._box()
        cancel = self.pending is not None or self.form.page == "confirm"
        footer.pack_end(self.pads.button("B", self.t("Annuler" if cancel else "Retour"),
                                         "back", "leave", "Esc"), False, False, 0)
        if self.pending is None:
            footer.add(self.pads.hint("UD", self.t("Choisir")))
            footer.add(self.pads.hint("A", self.t("Valider")))
        self.root.add(footer)

    def render(self, message=""):
        self._clear()
        if self.pending is not None:
            self.root.pack_start(self._label(self.tr("wait"), "title"), True, True, 0)
            self._footer()
            self.widget.show_all()
            return
        left, right = self._panes()
        form, tr = self.form, self.tr
        status = form.status
        active = "microsoft" if status["microsoft"] else "local"
        for field in form.rows:
            detail = ""
            if field == "remember":
                detail = self.t("Oui" if form.remember else "Non")
            elif field in ("microsoft", "local"):
                detail = status["name"] if field == "microsoft" else ""
                if field == active:
                    detail = "   ·   ".join(filter(None, (tr("active"), detail)))
            left.add(self._row("account:" + field, field == form.field, tr(field), detail, field == "remember"))
        if form.page == "confirm" or form.field == "forget":
            title, notes = ("confirm" if form.page == "confirm" else "forget"), ["forget_help"]
        elif form.page == "login":
            title, notes = "login", ["microsoft_help", "shared" if form.remember else "temporary"]
        elif form.field == "microsoft":
            title, notes = "microsoft", ["microsoft_help", "identity"]
            if status["name"]:
                notes = ["switch", "shared" if status["remembered"] else "temporary", "identity"]
            if not status["configured"]:
                message = comptes.message(self.t, "unconfigured")
                notes = []
        else:
            title, notes = "local", ["local_help", "identity"]
        right.add(self._label(tr(title), "title", 2))
        if form.field == "forget" or form.page == "confirm":
            right.add(self._label(status["name"], "accent"))
        if message:
            right.add(self._label(message, "warning", 5))
        for note in notes:
            right.add(self._label(tr(note), "warning" if note == "shared" else "", 4))
        self._footer()
        self.widget.show_all()
