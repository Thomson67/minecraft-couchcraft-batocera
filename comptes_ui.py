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
    "remember": ("Mémorisation", "Remember me", "Anmeldung speichern", "Recordar sesión", "Memorizza accesso"),
    "once": ("Cette fois", "This time", "Nur dieses Mal", "Esta vez", "Questa volta"),
    "restart": ("Jusqu’au redémarrage", "Until restart", "Bis zum Neustart", "Hasta reiniciar", "Fino al riavvio"),
    "device": ("Sur ce PC", "On this PC", "Auf diesem PC", "En este PC", "Su questo PC"),
    "confirm_device": ("Mémoriser sur ce PC ?", "Remember me on this PC?", "Anmeldung auf diesem PC speichern?",
                       "¿Recordar la sesión en este PC?", "Memorizzare l’accesso su questo PC?"),
    "save_device": ("Mémoriser sur ce PC", "Remember me on this PC", "Auf diesem PC speichern",
                    "Recordar en este PC", "Memorizza su questo PC"),
    "device_help": ("Même après un redémarrage, toute personne qui utilise ce PC pourra jouer avec ton compte.",
                    "Anyone using this PC can play with your account, even after a restart.",
                    "Auch nach einem Neustart kann jeder an diesem PC mit deinem Konto spielen.",
                    "Cualquier persona que use este PC podrá jugar con tu cuenta, incluso después de reiniciar.",
                    "Chiunque usi questo PC potrà giocare con il tuo account anche dopo un riavvio."),
    "device_forget": ("Pour retirer l’accès, choisis Déconnecter et oublier dans Comptes.",
                      "To remove access, select Sign out and forget in Accounts.",
                      "Um den Zugriff zu entfernen, wähle in Konten die Option Abmelden und entfernen.",
                      "Para eliminar el acceso, elige Cerrar sesión y olvidar en Cuentas.",
                      "Per rimuovere l’accesso, seleziona Disconnetti e dimentica in Account."),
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
    "checking": ("Vérification en cours…", "Checking…", "Überprüfung läuft…", "Comprobando…", "Verifica in corso…"),
    "approved": ("Connexion Microsoft validée", "Microsoft sign-in confirmed", "Microsoft-Anmeldung bestätigt",
                 "Acceso a Microsoft confirmado", "Accesso Microsoft confermato"),
    "connected": ("Compte connecté", "Signed in", "Angemeldet", "Sesión iniciada", "Accesso effettuato"),
    "saved": ("Compte mémorisé", "Saved account", "Gespeichertes Konto", "Cuenta guardada", "Account memorizzato"),
    "expired": ("Session expirée", "Session expired", "Sitzung abgelaufen", "Sesión caducada", "Sessione scaduta"),
    "valid": ("Accès Java confirmé", "Java access confirmed", "Java-Zugriff bestätigt",
              "Acceso a Java confirmado", "Accesso a Java confermato"),
    "next_launch": ("La session sera vérifiée au lancement du jeu.", "Your session will be checked when you start the game.",
                    "Die Sitzung wird beim Spielstart geprüft.", "La sesión se comprobará al iniciar el juego.",
                    "La sessione verrà verificata all’avvio del gioco."),
    "continue": ("Continuer", "Continue", "Weiter", "Continuar", "Continua"),
    "manage": ("Gérer le compte", "Manage account", "Konto verwalten", "Gestionar cuenta", "Gestisci account"),
    "to_online": ("Retour au menu Online", "Back to Online", "Zurück zu Online", "Volver a Online", "Torna a Online"),
    "to_settings": ("Retour aux paramètres", "Back to settings", "Zurück zu den Einstellungen",
                    "Volver a ajustes", "Torna alle impostazioni"),
    "retry": ("Réessayer", "Try again", "Erneut versuchen", "Reintentar", "Riprova"),
    "failure": ("Connexion interrompue", "Sign-in interrupted", "Anmeldung unterbrochen",
                "Acceso interrumpido", "Accesso interrotto"),
    "xbox": ("Profil Xbox", "Xbox profile", "Xbox-Profil", "Perfil de Xbox", "Profilo Xbox"),
    "xsts": ("Autorisation Xbox", "Xbox authorization", "Xbox-Autorisierung", "Autorización de Xbox", "Autorizzazione Xbox"),
    "minecraft": ("Services Minecraft", "Minecraft services", "Minecraft-Dienste", "Servicios de Minecraft", "Servizi Minecraft"),
    "rights": ("Accès à Minecraft Java", "Minecraft Java access", "Zugriff auf Minecraft Java", "Acceso a Minecraft Java", "Accesso a Minecraft Java"),
    "profile": ("Profil Java", "Java profile", "Java-Profil", "Perfil de Java", "Profilo Java"),
    "storage": ("Enregistrement du compte", "Saving your account", "Konto speichern", "Guardando la cuenta", "Salvataggio account"),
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

# Les deux durées historiques gardent leurs valeurs booléennes.
DURATIONS = {"once": False, "restart": True, "device": "device"}
EXPLANATIONS = {"once": ("temporary",), "restart": ("shared",), "device": ("device_help", "device_forget")}
STAGES = ("microsoft", "xbox", "xsts", "minecraft", "rights", "profile", "storage")


class Selection:
    def __init__(self, status):
        self.status = status
        self.page = "choose"
        self.index = int(status["microsoft"])
        self.remember = status["remembered"] if status["name"] else False

    @property
    def unreadable(self):
        return not self.status["name"] and self.status.get("storage_error", False)

    @property
    def duration(self):
        return next(key for key, value in DURATIONS.items() if value == self.remember)

    @property
    def rows(self):
        if self.page == "success":
            return ("continue", "manage")
        if self.page == "failure":
            return ("retry", "back", "local")
        if self.page == "confirm":
            return ("cancel", "forget")
        if self.page == "confirm_device":
            return ("cancel", "save_device")
        if self.page == "duration":
            return tuple(DURATIONS)
        if self.page == "login":
            return ("login", "remember")
        if self.status["name"]:
            return ("local", "microsoft", "remember", "forget")
        return ("local", "microsoft", "forget") if self.unreadable else ("local", "microsoft")

    @property
    def field(self):
        return self.rows[self.index]

    def focus(self, page, field):
        self.page = page
        self.index = self.rows.index(field)

    def _choose_duration(self, choice):
        # Ne changer l'affichage qu'après vérification du stockage.
        self.focus("choose" if self.status["name"] else "login", "remember")
        return choice

    def command(self, key):
        if key == "play" and self.field in ("login", "microsoft", "continue"):
            key = "activate"
        if key == "exit":
            return "exit"
        if key == "back":
            if self.page in ("choose", "success"):
                return "return"
            if self.page == "failure":
                self.focus("login", "login")
            elif self.page == "confirm_device":
                self.focus("duration", "device")
            elif self.page == "duration":
                self.focus("choose" if self.status["name"] else "login", "remember")
            elif self.page == "confirm":
                self.focus("choose", "forget")
            else:
                self.focus("choose", "microsoft")
                self.remember = False
        elif key in ("up", "down") or (self.page == "duration" and key in ("left", "right")):
            self.index = (self.index + (1 if key in ("down", "right") else -1)) % len(self.rows)
        elif self.field == "remember" and key in ("left", "right", "activate"):
            self.focus("duration", self.duration)
            if key != "activate":
                return self.command(key)
        elif key.startswith("account:") and key[8:] in self.rows:
            self.index = self.rows.index(key[8:])
            return self.command("activate")
        elif key == "activate":
            if self.field in ("cancel", "back"):
                return self.command("back")
            if self.field == "retry":
                self.focus("login", "login")
                return "login"
            if self.field == "manage":
                self.focus("choose", "microsoft")
                return
            if self.page == "confirm":
                return "forget"
            if self.page == "confirm_device":
                return self._choose_duration("device")
            if self.page == "duration":
                if self.field != "device":
                    return self._choose_duration(self.field)
                self.focus("confirm_device", "cancel")
            elif self.field == "forget":
                self.page, self.index = "confirm", 0
            elif self.field == "microsoft" and self.unreadable:
                self.focus("choose", "forget")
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
    stage = "microsoft"
    failure = ""

    def __init__(self, Gtk, GLib, Pango, unit, pads, t, dispatch, backend):
        self.backend = backend
        super().__init__(Gtk, GLib, Pango, unit, pads, t, dispatch)

    def tr(self, key):
        if key == "back":
            return self.t("Retour")
        if key == "cancel":
            return self.t("Annuler")
        return LABELS[key][self.locale]

    def _cancel(self):
        if self.pending is not None:
            self.pending.set()
            self.pending = None
        self._stop_countdown()

    def _stop_countdown(self):
        if self.timer is not None:
            self.GLib.source_remove(self.timer)
            self.timer = None
        self.counter = None

    def reset(self):
        self._cancel()
        self.stage, self.failure = "microsoft", ""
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
            if self.form.status["configured"] and not self.form.status["name"] and not self.form.unreadable:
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

    def _advance(self, cancel, stage):
        if self.pending is not cancel or stage not in STAGES:
            return
        self._stop_countdown()
        self.stage = stage
        self.render()

    def _complete(self, cancel, error, http=None):
        if self.pending is not cancel:
            return
        self._cancel()
        # La réponse peut avoir été validée juste avant Retour ou l’expiration,
        # pendant que le callback attend encore le fil GTK.
        status = self.backend.status()
        if status["microsoft"] and status["name"]:
            self.form = Selection(status)
            self.form.focus("success", "continue")
        elif error:
            # Cette page reste affichée même en cas de mouvement du stick.
            if error == "xuid":
                self.stage = "xbox"
            self.failure = comptes.message(self.t, "signin_again" if error == "reauth" else error)
            if type(http) is int and 400 <= http <= 599:
                self.failure += f"  (HTTP {http})"
            self.form.focus("failure", "retry")
        self.render()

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
        if action == "continue":
            if self.on_selected:
                self._selected()
                return
            action = "return"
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
            elif action in DURATIONS:
                if self.form.status["name"]:
                    if action != self.form.duration:
                        self.backend.set_remember(DURATIONS[action])
                        self.form = Selection(self.backend.status())
                        self.form.focus("choose", "remember")
                else:
                    if action == "device":
                        self.backend.check_device()
                    self.form.remember = DURATIONS[action]
                    self.form.focus("login", "login")
            elif action in ("local", "microsoft"):
                if action == "microsoft" and self.form.status["microsoft"] and not self.on_selected:
                    self.form = Selection(self.backend.status())
                    self.form.focus("success", "continue")
                    self.render()
                    return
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
        self.stage, self.failure = "microsoft", ""
        cancel = self.pending = threading.Event()
        remember = self.form.remember
        self.render()

        def show(url, code, lifetime):
            deadline = time.monotonic() + lifetime
            self.GLib.idle_add(self._challenge, cancel, url, code, deadline)

        def progress(stage):
            self.GLib.idle_add(self._advance, cancel, stage)

        def run():
            try:
                self.backend.login(show, cancel, remember, progress=progress)
            except comptes.auth.AuthError as error:
                self.GLib.idle_add(self._complete, cancel, error.code, error.status)
            except Exception:
                self.GLib.idle_add(self._complete, cancel, "service")
            else:
                self.GLib.idle_add(self._complete, cancel, None)

        threading.Thread(target=run, daemon=True).start()

    def _challenge(self, cancel, url, code, deadline):
        if self.pending is not cancel or self.stage != "microsoft":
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
            if self.pending is not cancel or self.counter is None:
                return False
            remaining = ceil(deadline - time.monotonic())
            if remaining <= 0:
                self.timer = None
                # Le réseau connaît l'échéance réelle. Une dernière requête peut
                # déjà avoir obtenu l'accord et attendre le fil graphique.
                self.counter = None
                self._clear()
                self.root.pack_start(self._label(self.tr("checking"), "title"), True, True, 0)
                self._footer()
                self.widget.show_all()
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
        if self.pending is not None or self.form.page == "failure":
            caption = self.tr("microsoft")
        elif active == "microsoft" and status["name"]:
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
        cancel = self.pending is not None or self.form.page in ("confirm", "confirm_device", "duration")
        footer.pack_end(self.pads.button("B", self.t("Annuler" if cancel else "Retour"),
                                         "back", "leave", "Esc"), False, False, 0)
        if self.pending is None:
            footer.add(self.pads.hint("UD", self.t("Choisir")))
            footer.add(self.pads.hint("A", self.t("Valider")))
        self.root.add(footer)

    def render(self, message=""):
        self._clear()
        if self.pending is not None:
            if self.stage == "microsoft":
                self.root.pack_start(self._label(self.tr("wait"), "title"), True, True, 0)
            else:
                left, right = self._panes()
                left.add(self._label(self.tr("approved"), "accent", 2))
                left.add(self._label(self.tr("checking"), "title", 2))
                self._steps(right)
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
                detail = tr(form.duration)
            elif field == "continue":
                detail = tr("to_online" if self.on_selected else "to_settings")
            elif field == "retry":
                detail = tr("login")
            elif form.page == "duration" and field == form.duration:
                detail = tr("active")
            elif field in ("microsoft", "local"):
                detail = status["name"] if field == "microsoft" else ""
                if field == active:
                    detail = "   ·   ".join(filter(None, (tr("active"), detail)))
            left.add(self._row("account:" + field, field == form.field, tr(field), detail, field == "remember"))
        if form.page == "failure":
            right.add(self._label(tr("failure"), "title", 2))
            if self.stage != "microsoft":
                right.add(self._label(tr("approved"), "accent", 2))
            right.add(self._label(tr(self.stage), "name", 2))
            right.add(self._label(self.failure, "warning", 7))
            self._footer()
            self.widget.show_all()
            return
        if form.page == "success" or (form.field == "microsoft" and status["name"]):
            self._summary(right, message)
            self._footer()
            self.widget.show_all()
            return
        if form.page == "confirm_device":
            title, notes = "confirm_device", EXPLANATIONS["device"]
        elif form.page == "duration":
            title, notes = form.field, EXPLANATIONS[form.field]
        elif form.field == "remember":
            title, notes = "remember", EXPLANATIONS[form.duration]
        elif form.page == "confirm" or form.field == "forget":
            title, notes = ("confirm" if form.page == "confirm" else "forget"), ["forget_help"]
        elif form.page == "login":
            title, notes = "login", ["microsoft_help", *EXPLANATIONS[form.duration]]
        elif form.field == "microsoft":
            title, notes = "microsoft", ["microsoft_help", "identity"]
            if not status["configured"]:
                message = comptes.message(self.t, "unconfigured")
                notes = []
        else:
            title, notes = "local", ["local_help", "identity"]
        right.add(self._label(tr(title), "title", 2))
        if status["name"] and (form.field in ("forget", "remember") or form.page != "choose"):
            right.add(self._label(status["name"], "accent"))
        if form.unreadable and not message:
            message = comptes.message(self.t, "device_storage")
        if message:
            right.add(self._label(message, "warning", 5))
        for note in notes:
            right.add(self._label(tr(note), "warning" if note in ("shared", "device_help") else "", 4))
        self._footer()
        self.widget.show_all()

    def _steps(self, column):
        current = STAGES.index(self.stage)
        for i, stage in enumerate(STAGES[1:], 1):
            style = "accent" if i < current else "name" if i == current else "muted"
            text = self.tr(stage) + ("…" if i == current else "")
            column.add(self._label(f"{i}   {text}", style, 2))

    def _summary(self, column, message):
        status, tr = self.form.status, self.tr
        verified = status.get("verified", False)
        renewable = status.get("renewable", True)
        expired = not verified and not renewable
        title = "saved" if status["remembered"] else "microsoft"
        if verified or expired:
            title = "connected" if verified else "expired"
        column.add(self._label(tr(title), "warning" if expired else "accent", 2))
        column.add(self._label(status["name"], "title", 1))
        if not expired:
            column.add(self._label(tr("valid" if verified else "next_launch"), "name", 3))
        column.add(self.Gtk.Separator())
        column.add(self._label(tr("remember") + "   ·   " + tr(self.form.duration), "", 2))
        if not renewable:
            message = comptes.message(self.t, "reauth" if expired else "no_refresh")
        if message:
            column.add(self._label(message, "warning", 5))
        elif self.form.page == "choose":
            column.add(self._label(tr("switch" if status["microsoft"] else "identity"), "muted", 3))
