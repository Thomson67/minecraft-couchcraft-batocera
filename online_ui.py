"""Serveurs Java et salons VoxLink. Le choix du service ne lance aucune requête."""
import string
import threading

import lancement
from langues import LANGUAGES

# Même ordre que la liste des langues du lanceur.
LABELS = {
    "local": ("Profil local", "Local profile", "Lokales Profil", "Perfil local", "Profilo locale"),
    "java": ("Serveurs Minecraft Java", "Minecraft Java servers", "Minecraft-Java-Server",
             "Servidores de Minecraft Java", "Server Minecraft Java"),
    "java_help": ("Trouve un serveur ou ajoute son adresse. Il doit accepter ta version du jeu et tes mods.",
                  "Find a server or add its address. It must support your game version and mods.",
                  "Suche einen Server oder gib seine Adresse ein. Spielversion und Mods müssen zum Server passen.",
                  "Busca un servidor o añade su dirección. Debe admitir tu versión del juego y tus mods.",
                  "Cerca un server o aggiungi il suo indirizzo. Deve accettare la tua versione del gioco e le tue mod."),
    "one_player": ("J1 uniquement · Accès Java requis", "P1 only · Java access required",
                   "Nur Spieler 1 · Java-Zugang nötig", "Solo J1 · Requiere acceso a Java",
                   "Solo G1 · Richiede l’accesso a Java"),
    "sign_in": ("Se connecter", "Sign in", "Anmelden", "Iniciar sesión", "Accedi"),
    "browse_java": ("Voir les serveurs", "Browse servers", "Server anzeigen", "Ver servidores", "Sfoglia server"),
    "rooms": ("Salons publics et privés", "Public and private rooms", "Öffentliche und private Räume",
              "Salas públicas y privadas", "Stanze pubbliche e private"),
    "rooms_help": ("Partage ton monde ou rejoins celui d’un ami par code. Choisissez le même mode de jeu sur chaque PC.",
                   "Share your world or join a friend with a code. Choose the same game mode on each PC.",
                   "Teile deine Welt oder tritt per Code bei. Wählt auf jedem PC denselben Spielmodus.",
                   "Comparte tu mundo o únete al de un amigo con un código. Elegid el mismo modo en cada PC.",
                   "Condividi il tuo mondo o entra con un codice. Scegliete la stessa modalità su ogni PC."),
    "room_identity": ("Profil local si l’hôte l’autorise", "Local profile if allowed by the host",
                      "Lokales Profil mit Erlaubnis des Hosts", "Perfil local si lo permite el anfitrión",
                      "Profilo locale se l’host lo consente"),
    "browse_rooms": ("Voir les salons", "Browse rooms", "Räume anzeigen", "Ver salas", "Sfoglia stanze"),
    "host": ("Créer un salon", "Create a room", "Raum erstellen", "Crear una sala", "Crea stanza"),
    "join": ("Rejoindre par code", "Join by code", "Mit Code beitreten", "Unirse con código", "Entra con codice"),
    "lobby": ("Salons publics", "Public rooms", "Öffentliche Räume", "Salas públicas", "Stanze pubbliche"),
    "history": ("Favoris et historique", "Favourites and history", "Favoriten und Verlauf", "Favoritos e historial", "Preferiti e cronologia"),
    "name": ("Nom du salon (11 caractères max.)", "Room name (up to 11 characters)",
             "Raumname (max. 11 Zeichen)", "Nombre de la sala (máx. 11 caracteres)", "Nome stanza (max 11 caratteri)"),
    "nickname": ("Pseudo de l’invité", "Guest name", "Gastname", "Nombre del invitado", "Nome dell’ospite"),
    "microsoft_name": ("Pseudo Java · Microsoft", "Java name · Microsoft", "Java-Name · Microsoft",
                       "Nombre de Java · Microsoft", "Nome Java · Microsoft"),
    "microsoft_tip": ("Ton compte Microsoft détermine ton pseudo Minecraft Java. Reviens au profil local pour modifier ton pseudo d’invité.",
                      "Your Microsoft account sets your Minecraft Java name. Switch to the local profile to edit your guest name.",
                      "Dein Microsoft-Konto legt deinen Minecraft-Java-Namen fest. Wechsle zum lokalen Profil, um deinen Gastnamen zu ändern.",
                      "Tu cuenta Microsoft determina tu nombre de Minecraft Java. Vuelve al perfil local para editar tu nombre de invitado.",
                      "Il tuo account Microsoft determina il nome di Minecraft Java. Torna al profilo locale per modificare il nome dell’ospite."),
    "password": ("Mot de passe", "Password", "Passwort", "Contraseña", "Password"),
    "optional": ("Facultatif", "Optional", "Optional", "Opcional", "Facoltativa"),
    "visibility": ("Visibilité", "Visibility", "Sichtbarkeit", "Visibilidad", "Visibilità"),
    "public": ("Public", "Public", "Öffentlich", "Pública", "Pubblica"),
    "private": ("Privé", "Private", "Privat", "Privada", "Privata"),
    "local_profiles": ("Profils locaux VoxLink", "Local VoxLink profiles", "Lokale VoxLink-Profile",
                       "Perfiles locales de VoxLink", "Profili locali VoxLink"),
    "limit": ("PC maximum", "Maximum PCs", "Max. PCs", "Máximo de PC", "PC massimi"),
    "players": ("Joueurs", "Players", "Spieler", "Jugadores", "Giocatori"),
    "code": ("Code du salon", "Room code", "Raumcode", "Código de la sala", "Codice stanza"),
    "connect": ("Rejoindre", "Join", "Beitreten", "Unirse", "Entra"),
    "confirm": ("Publier le salon ?", "List the room publicly?", "Raum veröffentlichen?", "¿Publicar la sala?", "Pubblicare la stanza?"),
    "confirm_local": ("Autoriser les profils locaux ?", "Allow local profiles?", "Lokale Profile erlauben?",
                      "¿Permitir perfiles locales?", "Consentire i profili locali?"),
    "confirm_local_public": ("Publier avec les profils locaux ?", "Publish with local profiles?", "Mit lokalen Profilen veröffentlichen?",
                             "¿Publicar con perfiles locales?", "Pubblicare con i profili locali?"),
    "allow": ("Autoriser et jouer", "Allow and play", "Erlauben und spielen", "Permitir y jugar", "Consenti e gioca"),
    "publish": ("Publier et jouer", "Publish and play", "Veröffentlichen und spielen", "Publicar y jugar", "Pubblica e gioca"),
    "cancel": ("Annuler", "Cancel", "Abbrechen", "Cancelar", "Annulla"),
    "refresh": ("Actualiser", "Refresh", "Aktualisieren", "Actualizar", "Aggiorna"),
    "star": ("Ajouter aux favoris", "Add favourite", "Als Favorit speichern", "Añadir a favoritos", "Aggiungi ai preferiti"),
    "unstar": ("Retirer des favoris", "Remove favourite", "Aus Favoriten entfernen", "Quitar de favoritos", "Rimuovi dai preferiti"),
    "erase": ("Effacer", "Erase", "Löschen", "Borrar", "Cancella"),
    "empty": ("Aucun salon", "No rooms", "Keine Räume", "Sin salas", "Nessuna stanza"),
    "retry_lobby": ("Aucun salon compatible. Nouvelle recherche dans 10 s.",
                    "No matching rooms. Checking again in 10 s.",
                    "Keine passenden Räume. Neue Suche in 10 s.",
                    "No hay salas compatibles. Nueva búsqueda en 10 s.",
                    "Nessuna stanza compatibile. Nuova ricerca tra 10 s."),
    "empty_lobby": ("Vérifie que l’hôte a choisi Public et que vous avez le même mode de jeu. Dès que l’hôte voit le code, tu peux aussi choisir Online VoxLink → Rejoindre par code.",
                    "Check that the host chose Public and that you both selected the same game mode. Once the host sees the code, you can also use Online VoxLink → Join by code.",
                    "Prüfe, ob der Raum öffentlich ist und ihr denselben Spielmodus nutzt. Sobald der Gastgeber den Code sieht, kannst du auch Online VoxLink → Mit Code beitreten wählen.",
                    "Comprueba que la sala sea pública y que ambos uséis el mismo modo de juego. Cuando el anfitrión vea el código, también puedes usar Online VoxLink → Unirse con código.",
                    "Verifica che la stanza sia pubblica e che abbiate scelto la stessa modalità. Appena l’host vede il codice, puoi anche usare Online VoxLink → Entra con codice."),
    "wait": ("Recherche…", "Searching…", "Suche läuft…", "Buscando…", "Ricerca…"),
    "invalid": ("Saisis un code de 6 caractères.", "Enter a 6-character code.", "Gib einen 6-stelligen Code ein.",
                "Introduce un código de 6 caracteres.", "Inserisci un codice di 6 caratteri."),
    "invalid_nickname": ("Pseudo invalide. Saisis 1 à 16 caractères parmi A–Z, a–z, 0–9 et _.",
                         "Enter a name of 1–16 characters using A–Z, a–z, 0–9 and _.",
                         "Wähle einen Namen mit 1–16 Zeichen aus A–Z, a–z, 0–9 und _.",
                         "Escribe un nombre de 1 a 16 caracteres con A–Z, a–z, 0–9 y _.",
                         "Scegli un nome da 1 a 16 caratteri usando A–Z, a–z, 0–9 e _."),
    "unnamed": ("Donne un nom au salon.", "Name your room.", "Benenne deinen Raum.",
                "Ponle nombre a la sala.", "Dai un nome alla stanza."),
    "failure": ("Salons indisponibles. Réessaie.", "Rooms unavailable. Try again.", "Räume nicht verfügbar. Versuche es erneut.",
                "Salas no disponibles. Vuelve a intentarlo.", "Stanze non disponibili. Riprova."),
    "launch_failed": ("Lancement impossible", "Could not start Minecraft", "Start fehlgeschlagen",
                      "No se pudo iniciar Minecraft", "Avvio non riuscito"),
    "first": ("Choisissez la même fiche et des profils différents. Le lanceur prépare Minecraft et Fabric automatiquement. "
              "L’hôte ouvre le monde de la campagne dans Solo.",
              "Choose the same mode and use different profiles. The launcher prepares Minecraft and Fabric automatically. "
              "The host opens the campaign world in Singleplayer.",
              "Wählt denselben Modus und verschiedene Profile. Der Launcher bereitet Minecraft und Fabric automatisch vor. "
              "Der Gastgeber öffnet die Kampagnenwelt im Einzelspieler.",
              "Elegid el mismo modo y perfiles distintos. El lanzador prepara Minecraft y Fabric automáticamente. "
              "El anfitrión abre el mundo de la campaña en Un jugador.",
              "Scegliete la stessa modalità e profili diversi. Il launcher prepara Minecraft e Fabric in automatico. "
              "Chi ospita apre il mondo della campagna in Giocatore singolo."),
    "invite": ("Ouvre ton monde dans Solo. Attends que VoxLink affiche le code de 6 caractères dans le chat, puis donne-le à tes invités.",
               "Open your world in Singleplayer. Wait for VoxLink to show the 6-character code in chat, then share it with your guests.",
               "Öffne deine Welt im Einzelspieler. Warte, bis VoxLink den sechsstelligen Code im Chat anzeigt, und gib ihn deinen Gästen.",
               "Abre tu mundo en Un jugador. Espera a que VoxLink muestre el código de 6 caracteres en el chat y compártelo con tus invitados.",
               "Apri il mondo in Giocatore singolo. Aspetta che VoxLink mostri il codice di 6 caratteri nella chat e invialo agli ospiti."),
    "private_tip": ("Le salon reste hors de la liste publique. Tu peux ajouter un mot de passe. Quitter le monde ferme le salon.",
                    "The room stays off the public list. You can add a password. Leaving the world closes the room.",
                    "Der Raum bleibt unsichtbar in der öffentlichen Liste. Du kannst ein Passwort festlegen. Beim Verlassen der Welt schließt sich der Raum.",
                    "La sala no aparece en la lista pública. Puedes añadir una contraseña. Al salir del mundo se cierra la sala.",
                    "La stanza non compare in elenco. Puoi aggiungere una password. Uscendo dal mondo chiudi la stanza."),
    "password_private": ("Un salon avec mot de passe reste privé. Pour le publier, efface d’abord le mot de passe.",
                         "Password-protected rooms are private. Clear the password first to make this room public.",
                         "Räume mit Passwort sind privat. Entferne zuerst das Passwort, um den Raum öffentlich zu machen.",
                         "Las salas con contraseña son privadas. Borra la contraseña antes de publicar la sala.",
                         "Le stanze con password sono private. Rimuovi la password prima di rendere pubblica la stanza."),
    "public_tip": ("Le salon sera public et sans mot de passe. Des inconnus pourront modifier ton monde. Une sauvegarde sera créée avant le lancement.",
                   "The room will be public with no password. Strangers can join and change your world. A backup will be made before launch.",
                   "Der Raum wird öffentlich und hat kein Passwort. Fremde können deine Welt verändern. Vor dem Start wird eine Sicherung erstellt.",
                   "La sala será pública y no tendrá contraseña. Desconocidos podrán modificar tu mundo. Se hará una copia de seguridad antes de iniciar.",
                   "La stanza sarà pubblica e senza password. Gli estranei potranno modificare il mondo. Prima di iniziare verrà eseguito un backup."),
    "privacy": ("Les participants peuvent voir ton adresse IP. Les pseudos locaux ne sont pas vérifiés.",
                "Participants may see your IP address. Local names are not verified.",
                "Teilnehmer können deine IP-Adresse sehen. Lokale Namen werden nicht geprüft.",
                "Los participantes pueden ver tu dirección IP. Los nombres locales no se verifican.",
                "I partecipanti possono vedere il tuo indirizzo IP. I nomi locali non sono verificati."),
    "local_tip": ("Choisis Oui pour accueillir les joueurs qui utilisent un pseudo local. Ce choix vaut pour ce salon uniquement.",
                  "Choose Yes to let players join with a local name. This choice applies only to this room.",
                  "Wähle Ja, um Spieler mit lokalen Namen zuzulassen. Dies gilt nur für diesen Raum.",
                  "Elige Sí para aceptar jugadores con nombres locales. Esta elección solo se aplica a esta sala.",
                  "Scegli Sì per accettare giocatori con nomi locali. La scelta vale solo per questa stanza."),
    "local_risk": ("Tant que le salon est ouvert, Minecraft ne vérifie pas les pseudos dans ce monde, même en LAN. Un joueur peut prendre le pseudo d’un autre.",
                   "While the room is open, Minecraft does not verify names in this world, even over LAN. A player can use someone else’s name.",
                   "Solange der Raum offen ist, prüft Minecraft in dieser Welt auch im LAN keine Namen. Ein Spieler kann den Namen eines anderen verwenden.",
                   "Mientras la sala esté abierta, Minecraft no verificará los nombres en este mundo, ni siquiera en LAN. Un jugador podría usar el nombre de otro.",
                   "Finché la stanza è aperta, Minecraft non verifica i nomi in questo mondo, nemmeno in LAN. Un giocatore può usare il nome di un altro."),
    "local_lan": ("Le mot de passe du salon ne protège pas l’accès direct par le réseau local.",
                  "A room password does not protect direct LAN access.",
                  "Ein Raumpasswort schützt den direkten LAN-Zugriff nicht.",
                  "La contraseña de la sala no protege el acceso directo por LAN.",
                  "La password della stanza non protegge l’accesso diretto via LAN."),
    "ip": ("Les participants peuvent voir ton adresse IP.", "Participants may see your IP address.",
           "Teilnehmer können deine IP-Adresse sehen.", "Los participantes pueden ver tu dirección IP.",
           "I partecipanti possono vedere il tuo indirizzo IP."),
    "devices": ("L’hôte compte pour un PC. En écran partagé, compte aussi chaque joueur local pour respecter les limites de la carte.",
                "The host counts as one PC. Count every split-screen player towards the map’s player limit.",
                "Der Gastgeber zählt als ein PC. Beim Spielerlimit der Karte zählt jeder lokale Spieler einzeln.",
                "El anfitrión cuenta como un PC. Cada jugador en pantalla dividida cuenta para el límite del mapa.",
                "L’host conta come un PC. Ogni giocatore a schermo condiviso conta per il limite della mappa."),
    "guest": ("Un seul joueur par PC invité. L’écran partagé reste disponible chez l’hôte.",
              "One player per guest PC. Split screen is available on the host PC.",
              "Ein Spieler pro Gast-PC. Geteilter Bildschirm ist beim Gastgeber möglich.",
              "Un jugador por PC invitado. El anfitrión puede usar pantalla dividida.",
              "Un giocatore per PC ospite. Lo schermo condiviso è disponibile sul PC dell’host."),
    "login": ("À l’écran titre de Minecraft, attends que VoxLink tente de te connecter automatiquement. En cas d’échec, vérifie le code avec l’hôte.",
              "Wait at the Minecraft title screen while VoxLink tries to connect automatically. If it fails, check the code with the host.",
              "Warte im Minecraft-Titelbildschirm, während VoxLink die Verbindung automatisch versucht. Prüfe bei Problemen den Code mit dem Gastgeber.",
              "Espera en la pantalla de título mientras VoxLink intenta conectarte automáticamente. Si falla, comprueba el código con el anfitrión.",
              "Attendi nella schermata iniziale mentre VoxLink tenta di connetterti automaticamente. Se non riesci a entrare, verifica il codice con l’host."),
    "nickname_tip": ("L’hôte doit accepter les profils locaux. Choisis un pseudo unique et garde-le pour retrouver ton inventaire.",
                     "The host must allow local profiles. Pick a unique name and keep it to recover your inventory.",
                     "Der Gastgeber muss lokale Profile zulassen. Wähle einen eindeutigen Namen und behalte ihn für dein Inventar.",
                     "El anfitrión debe aceptar perfiles locales. Elige un nombre único y consérvalo para recuperar tu inventario.",
                     "L’host deve accettare i profili locali. Scegli un nome univoco e mantienilo per ritrovare il tuo inventario."),
    "nickname_edit": ("Valide pour ouvrir le clavier. Ce PC mémorise le pseudo d’invité sans changer ton pseudo local.",
                      "Confirm to open the keyboard. This PC remembers your guest name without changing your local name.",
                      "Bestätige, um die Tastatur zu öffnen. Dieser PC merkt sich den Gastnamen. Dein lokaler Name bleibt gleich.",
                      "Confirma para abrir el teclado. Este PC recuerda tu nombre de invitado sin cambiar el nombre local.",
                      "Conferma per aprire la tastiera. Questo PC ricorda il nome dell’ospite senza cambiare il nome locale."),
    "browse": ("La liste tient compte du mode de jeu et des mods. Sélectionne un salon pour voir les options de connexion.",
               "The list matches your game mode and mods. Select a room for join options.",
               "Die Liste richtet sich nach Spielmodus und Mods. Wähle einen Raum für die Beitrittsoptionen.",
               "La lista tiene en cuenta el modo de juego y los mods. Selecciona una sala para ver cómo unirte.",
               "L’elenco tiene conto della modalità e delle mod. Seleziona una stanza per le opzioni di accesso."),
    "recent": ("Les codes enregistrés sur ce PC peuvent expirer, même dans les favoris. Demande le nouveau code à l’hôte.",
               "Codes saved on this PC can expire, even in favourites. Ask the host for a new code.",
               "Auf diesem PC gespeicherte Codes können auch in Favoriten ablaufen. Frage den Gastgeber nach dem neuen Code.",
               "Los códigos guardados en este PC pueden caducar, incluso en favoritos. Pide el nuevo código al anfitrión.",
               "I codici salvati su questo PC possono scadere, anche nei preferiti. Chiedi il nuovo codice all’host."),
}

SERVICES = ("Online Microsoft", "Online VoxLink")
MENU = ("host", "join", "lobby", "history")
FIELDS = {"services": SERVICES, "menu": MENU, "host": ("name", "visibility", "password", "local_profiles", "limit", "host"),
          "join": ("code", "password", "nickname", "connect"), "confirm": ("cancel", "publish")}
CODES = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
# Le catalogue réserve 9 des 20 caractères du nom VoxLink à l’identifiant du profil.
LENGTH = {"code": 6, "name": 11, "password": 32, "nickname": 16}
PAGE = 5
LOBBY_RETRIES = 6
LOBBY_INTERVAL_MS = 10000


def display(field, value):
    return "•" * len(value) if field == "password" else value


class Keyboard:
    """B annule la saisie sans altérer la valeur du formulaire."""
    def __init__(self, field, value):
        self.field, self.value, self.index, self.upper = field, value, 0, field == "code"

    @property
    def keys(self):
        if self.field == "code":
            return CODES
        letters = string.ascii_uppercase if self.upper else string.ascii_lowercase
        if self.field == "nickname":
            return letters + string.digits + "_⇧"
        chars = letters + string.digits + "_- ⇧"
        return chars + (string.punctuation if self.field == "password" else "")

    def insert(self, char):
        if len(char) != 1 or len(self.value) >= LENGTH[self.field] or not char.isascii():
            return
        if self.field == "code":
            char = char.upper()
        if char in self.keys or (self.field != "code" and char.isalpha()):
            self.value += char

    def command(self, key):
        if key == "back":
            return "cancel"
        if key == "play":
            return "save"
        if key == "update":
            self.value = self.value[:-1]
        elif key == "uninstall" and self.field != "code":
            self.upper = not self.upper
        elif key.startswith("letter:"):
            self.index = int(key[7:])
            key = "activate"
        if key == "activate":
            char = self.keys[self.index]
            if char == "⇧":
                self.upper = not self.upper
            else:
                self.insert(char)
        elif key in ("left", "right", "up", "down"):
            self.index = (self.index + {"left": -1, "right": 1, "up": -8, "down": 8}[key]) % len(self.keys)


class Selection:
    def __init__(self, item, guest_name="", microsoft_name="", *, service=None):
        self.item = item
        self.microsoft_name = microsoft_name
        self.guest_name = microsoft_name or guest_name
        self.maximum = 8 if item["id"] in ("classic", "rulezero") else item["fiche"].maximum
        self.minimum = 2  # La limite du salon compte les PC. La carte compte tous les joueurs.
        self.from_services = service is not None
        self.page, self.index = ("services", service) if self.from_services else ("menu", 0)
        self.rooms, self.draft = [], {}
        self.local_confirmed = False
        self.source = self.keyboard = None
        self.notice = ""
        self.launch_error = ""

    @property
    def field(self):
        if self.page in FIELDS:
            return FIELDS[self.page][self.index]
        return "room" if self.rooms else "refresh"

    @property
    def room(self):
        return self.rooms[self.index] if self.field == "room" else None

    def _join(self, room=None):
        self.page = "join"
        self.draft = dict(role="join", code=room["code"] if room else "", password="", nickname=self.guest_name)
        focus = "code" if not room else "password" if room.get("hasPassword") else "connect"
        self.index = FIELDS["join"].index(focus)

    def back(self):
        self.local_confirmed = False
        if self.page == "services":
            return "return"
        if self.page == "menu":
            if self.from_services:
                self.page, self.index = "services", 1
                return
            return "return"
        if self.page == "confirm":
            self.page, self.index = "host", len(FIELDS["host"]) - 1
        elif self.source:
            self.page, self.index = self.source
            self.source = None
            self.draft.clear()
        else:
            self.index, self.page = MENU.index(self.page), "menu"
            self.rooms = []
            self.draft.clear()

    def command(self, key):
        self.local_confirmed = False
        self.notice = ""
        if key == "exit":
            return "exit"
        if self.keyboard:
            action = self.keyboard.command(key)
            if action == "save":
                value = self.keyboard.value
                if self.field in ("name", "password"):
                    value = value.strip()
                if self.field == "code" and self.draft["code"] != value:
                    self.draft["password"] = ""  # Ne pas réutiliser le secret d’un autre salon.
                if self.page == "host" and self.field == "password" and value and self.draft["public"]:
                    self.draft["public"] = False
                    self.notice = "password_private"
                self.draft[self.field] = value
            if action:
                self.keyboard = None
            return
        if key == "back":
            return self.back()
        if key.startswith("online:"):
            self.index = int(key[7:])
            key = "activate"
        if self.page == "services":
            if key in ("up", "down", "left", "right"):
                self.index = 1 - self.index
            elif key == "update":
                return "accounts"
            elif key in ("activate", "play"):
                if self.index == 0:
                    return "launch" if self.microsoft_name else "sign_in"
                self.page, self.index = "menu", 0
            return
        if key in ("up", "down"):
            count = len(FIELDS[self.page]) if self.page in FIELDS else max(1, len(self.rooms))
            self.index = (self.index + (1 if key == "down" else -1)) % count
        elif self.page in ("lobby", "history"):
            if key == "activate" and self.room:
                self.source = self.page, self.index
                self._join(self.room)
            elif key in ("update", "activate"):
                return "favorite" if self.page == "history" and self.room else self.page
            elif self.rooms and key in ("left", "right", "page_up", "page_down"):
                pages = (len(self.rooms) + PAGE - 1) // PAGE
                delta = -1 if key in ("left", "page_up") else 1
                self.index = (self.index // PAGE + delta) % pages * PAGE
        elif self.page == "menu" and key == "activate":
            self.page, self.index = self.field, 0
            if self.page == "host":
                self.draft = dict(role="host", name="Couchcraft", public=False, password="",
                                  local_profiles=False, limit=min(4, self.maximum))
            elif self.page == "join":
                self._join()
            else:
                return self.page
        elif self.page == "confirm":
            if key == "activate":
                if self.field == "cancel":
                    return self.back()
                self.local_confirmed = self.draft["local_profiles"]
                return "launch"
        elif self.page in ("host", "join"):
            if key == "activate" and self.field in LENGTH:
                if self.field == "nickname" and self.microsoft_name:
                    return
                value = self.draft[self.field]
                self.keyboard = Keyboard(self.field, "" if self.field == "name" and value == "Couchcraft" else value)
            elif key == "play" or (key == "activate" and self.field in ("host", "connect")):
                if self.page == "join" and len(self.draft["code"]) != LENGTH["code"]:
                    self.notice, self.index = "invalid", 0
                elif self.page == "join" and not lancement.valid_guest_name(self.draft["nickname"]):
                    self.notice, self.index = "invalid_nickname", FIELDS["join"].index("nickname")
                elif self.page == "host" and not self.draft["name"].strip():
                    self.notice, self.index = "unnamed", 0
                elif self.draft.get("public") or self.draft.get("local_profiles"):
                    self.page, self.index = "confirm", 0
                else:
                    return "launch"
            elif key in ("left", "right", "activate"):
                if self.field == "visibility":
                    if self.draft["password"]:
                        self.notice = "password_private"
                    else:
                        self.draft["public"] = not self.draft["public"]
                elif self.field == "local_profiles":
                    self.draft["local_profiles"] = not self.draft["local_profiles"]
                elif self.field == "limit":
                    delta = -1 if key == "left" else 1
                    step = self.draft["limit"] - self.minimum + delta
                    self.draft["limit"] = self.minimum + step % (self.maximum - self.minimum + 1)


class Panel:
    refresh_timer = None
    microsoft_name = ""

    def __init__(self, Gtk, GLib, Pango, unit, pads, t, dispatch, query=None):
        self.Gtk, self.GLib, self.Pango = Gtk, GLib, Pango
        self.unit, self.pads, self.t = unit, pads, t
        self.dispatch, self.query = dispatch, query
        self.locale = list(LANGUAGES).index(t.code)
        self.widget = Gtk.Overlay()
        self.widget.add(self._box(True, "landscape"))
        shade = self._box(True, "shade")
        self.widget.add_overlay(shade)
        self.root = self._box(True)
        self.root.set_border_width(2 * unit)
        shade.pack_start(self.root, True, True, 0)
        self.reset()

    def _box(self, vertical=False, style=""):
        box = self.Gtk.Box(orientation=self.Gtk.Orientation.VERTICAL if vertical else self.Gtk.Orientation.HORIZONTAL,
                           spacing=self.unit * 3 // 4)
        if style:
            box.get_style_context().add_class(style)
        return box

    def _label(self, text, style="", lines=0):
        label = self.Gtk.Label(label=text, xalign=0)
        if style:
            label.get_style_context().add_class(style)
        if lines:
            label.set_width_chars(1)
            label.set_max_width_chars(42)
            label.set_line_wrap(lines > 1)
            label.set_line_wrap_mode(self.Pango.WrapMode.WORD_CHAR)
            label.set_lines(lines)
            label.set_ellipsize(self.Pango.EllipsizeMode.END)
        return label

    def _button(self, key, selected):
        button = self.Gtk.Button()
        button.set_can_focus(False)
        button.get_style_context().add_class("row")
        if selected:
            button.get_style_context().add_class("selected")
        button.connect("clicked", lambda *_: self.dispatch(key))
        return button

    def _row(self, key, selected, title, detail, adjustable=False):
        button = self._button(key, selected)
        line = self._box()
        caption = self.Gtk.Box(orientation=self.Gtk.Orientation.VERTICAL)
        caption.set_valign(self.Gtk.Align.CENTER)
        caption.add(self._label(title, "name", 1))
        if detail:
            caption.add(self._label(detail, "muted", 1))
        line.pack_start(caption, True, True, 0)
        if adjustable:
            line.add(self.pads.icon("LR"))
        button.add(line)
        button.set_size_request(-1, self.unit * 4)
        return button

    def tr(self, key):
        return LABELS[key][self.locale]

    @property
    def values(self):
        if isinstance(self.form, Selection) and self.form.page == "services":
            return dict(role="servers")
        values = dict(self.form.draft)
        if values.get("local_profiles") and self.form.local_confirmed:
            values["local_confirmed"] = True
        return values

    def reset(self):
        self._stop_refresh()
        self.form = self.request = self.layout = None
        self.buttons = []
        self.entry = self.counter = None
        self.locked = False
        for child in self.root.get_children():
            child.destroy()
        self.widget.set_sensitive(True)

    def open(self, item, guest_name="", *, service=None):
        self.reset()
        self.form = Selection(item, guest_name, self.microsoft_name, service=service)
        self.render()

    def busy(self, text):
        self.locked = True
        self.form.launch_error = ""
        self.render(text)

    def error(self, text):
        self.locked = False
        self.widget.set_sensitive(True)
        if self.form:
            if self.form.page == "confirm":
                self.form.back()
            if self.form.page in ("host", "join"):
                # Laisser les commandes de correction et de relance dans le pied de page.
                self.form.launch_error = text
                self.render()
            else:
                self.render(text)

    def _stop_refresh(self):
        if self.refresh_timer is not None:
            self.GLib.source_remove(self.refresh_timer)
            self.refresh_timer = None

    def _query(self, action, retries=LOBBY_RETRIES):
        self._stop_refresh()
        # Une réponse tardive ne doit pas rouvrir un salon après Retour.
        token = self.request = object()
        query = self.query
        code = (self.form.room or {}).get("code", "")
        self.render(self.tr("wait"))

        def retry_empty():
            self.refresh_timer = None
            if (self.form and self.form.page == "lobby" and not self.form.rooms
                    and not self.locked and self.request is None):
                self._query("lobby", retries - 1)
            return False

        def complete(rooms, error):
            if self.request is not token:
                return
            self.request = None
            if rooms is not None:
                self.form.rooms = rooms
                self.form.index = next((i for i, room in enumerate(rooms) if room["code"] == code), 0)
                # L'invité ouvre souvent la liste pendant le chargement du monde hôte.
                # Arrêter dès qu'une sélection est possible pour ne pas déplacer le focus.
                if action == "lobby" and not rooms and retries > 0:
                    self.refresh_timer = self.GLib.timeout_add(LOBBY_INTERVAL_MS, retry_empty)
            self.render(error)

        def fetch():
            try:
                rooms = query(action, code)
            except ValueError as error:
                self.GLib.idle_add(complete, None, str(error))
            except Exception:
                self.GLib.idle_add(complete, None, self.tr("failure"))
            else:
                self.GLib.idle_add(complete, rooms, "")

        threading.Thread(target=fetch, daemon=True).start()

    def command(self, key):
        if not self.form or self.locked:
            return
        if self.request:
            if key not in ("back", "exit"):
                return
            self.request = None
        # Une direction répétée ou une saisie annulée ne doit pas effacer le motif.
        before = (self.form.page, self.form.draft.copy()) if self.form.launch_error else None
        result = self.form.command(key)
        if before and (result == "launch" or before != (self.form.page, self.form.draft)):
            self.form.launch_error = ""
        if self.form.page != "lobby":
            self._stop_refresh()
        if result in ("lobby", "history", "favorite"):
            self._query(result)
        elif result in ("exit", "return"):
            self.reset()
            return result
        elif result in ("launch", "accounts", "sign_in"):
            return result
        else:
            self.render()

    def keypress(self, Gdk, event):
        if self.locked or not self.form or not self.form.keyboard:
            return False
        name = Gdk.keyval_name(event.keyval)
        # Laisser passer les relâchements vers le gestionnaire commun de touches.
        if event.type != Gdk.EventType.KEY_PRESS:
            return False
        if name in ("Return", "KP_Enter"):
            self.dispatch("play")
        elif name == "BackSpace":
            self.dispatch("update")
        elif Gdk.keyval_to_unicode(event.keyval) >= 32:
            self.form.keyboard.insert(chr(Gdk.keyval_to_unicode(event.keyval)))
            self.render()
        else:
            return False
        return True

    def _keyboard_hints(self, change_case=False):
        hints = self._box()
        hints.add(self.pads.hint("ALL", self.t("Parcourir")))
        hints.add(self.pads.hint("A", self.t("Choisir")))
        hints.add(self.pads.button("X", self.tr("erase"), "update", shortcut="Backspace"))
        if change_case:
            hints.add(self.pads.button("Y", "a/A", "uninstall"))
        hints.pack_end(self.pads.button("B", self.tr("cancel"), "back", "leave", "Esc"), False, False, 0)
        hints.pack_end(self.pads.button("START", self.t("Valider"), "play", "primary", "Enter"), False, False, 0)
        self.root.add(hints)

    def _input(self):
        board = self.form.keyboard
        if self.layout != board.keys:
            self.layout = board.keys
            for child in self.root.get_children():
                child.destroy()
            header = self._box()
            header.add(self._label(self.tr(board.field), "title"))
            self.entry = self._label("", "name", 1)
            header.pack_start(self.entry, True, True, 0)
            self.counter = self._label("", "muted")
            header.add(self.counter)
            self.root.add(header)
            grid = self.Gtk.Grid(column_homogeneous=True, row_homogeneous=True,
                                 column_spacing=self.unit // 3, row_spacing=self.unit // 3)
            self.root.pack_start(grid, True, True, 0)
            self.buttons = []
            for index, char in enumerate(board.keys):
                button = self._button(f"letter:{index}", False)
                button.set_label("␣" if char == " " else char)
                self.buttons.append(button)
                grid.attach(button, index % 8, index // 8, 1, 1)
            self._keyboard_hints(change_case=board.field != "code")
            self.widget.show_all()
        for i, button in enumerate(self.buttons):
            style = button.get_style_context()
            (style.add_class if i == board.index else style.remove_class)("selected")
        self.entry.set_text(display(board.field, board.value) or "—")
        self.counter.set_text(f"{len(board.value)} / {LENGTH[board.field]}")

    def _rows(self):
        form, tr = self.form, self.tr
        if form.page in FIELDS:
            for index, key in enumerate(FIELDS[form.page]):
                text = ""
                if key == "visibility":
                    text = tr("public" if form.draft["public"] else "private")
                elif key == "local_profiles":
                    text = self.t("Oui" if form.draft["local_profiles"] else "Non")
                elif key == "publish" and not form.draft["public"]:
                    key = "allow"
                elif key == "limit":
                    text = str(form.draft[key])
                elif key in LENGTH:
                    text = display(key, form.draft[key]) or (tr("optional") if key == "password" else "—")
                    if key == "nickname" and form.microsoft_name:
                        key = "microsoft_name"
                yield index, tr(key), text
        elif not form.rooms:
            yield 0, tr("refresh"), ""
        else:
            offset = form.index // PAGE * PAGE
            for index in range(offset, min(offset + PAGE, len(form.rooms))):
                room = form.rooms[index]
                extra = [room["code"]]
                if room.get("voice"):
                    extra.append(self.t("Chat vocal"))
                if form.page == "lobby":
                    current, maximum = room.get("currentPlayers"), room.get("maxPlayers")
                    if type(current) is int and type(maximum) is int:
                        extra.append(f"{current} / {maximum}")
                if room.get("hasPassword"):
                    extra.append(tr("password"))
                yield index, ("★ " if room.get("favorite") else "") + room["name"], "   ·   ".join(extra)

    def _details(self, panel, message=""):
        form, tr = self.form, self.tr
        page = form.field if form.page == "menu" else form.page
        title = "connect" if page == "join" and form.source else page
        if page == "confirm" and form.draft["local_profiles"]:
            title = "confirm_local_public" if form.draft["public"] else "confirm_local"
        if form.launch_error:
            panel.add(self._label(tr("launch_failed"), "title", 2))
            panel.add(self._label(form.launch_error, "warning", 9))
        else:
            panel.add(self._label(tr(title), "title", 2))
        if form.microsoft_name and form.page in ("menu", "host"):
            panel.add(self._label(tr("microsoft_name") + "   " + form.microsoft_name, "accent", 2))
        if form.page == "menu":
            notes = ("first", "privacy")
        elif page == "host":
            tip = "public_tip" if form.draft["public"] else "private_tip"
            notes = ("invite", "devices", "password_private" if form.draft["password"] else tip)
            if form.field == "local_profiles":
                notes = ("local_tip", "local_risk", tip)
        elif page == "confirm":
            panel.add(self._label(form.draft["name"], "name", 1))
            notes = ("public_tip", "privacy")
            if form.draft["local_profiles"]:
                notes = ("local_risk", "public_tip" if form.draft["public"] else "local_lan", "ip")
        elif page == "join":
            if form.microsoft_name:
                notes = ("microsoft_tip", "login", "guest", "privacy")
            else:
                tip = "nickname_edit" if form.field == "nickname" else "guest"
                notes = ("login", "nickname_tip", tip, "privacy")
        else:
            notes = ("recent" if page == "history" else "browse", "guest")
            if page == "lobby" and not form.rooms and message:
                # La recherche peut être en cours ou en échec. Aucun résultat n'est encore établi.
                notes = ("browse",)
            elif page == "lobby" and not form.rooms and not self.request:
                notes = ("empty_lobby",)
                panel.add(self._label(tr("retry_lobby" if self.refresh_timer is not None else "empty"), "accent", 3))
            elif not form.rooms and not self.request:
                panel.add(self._label(tr("empty"), "accent"))
        if page in ("host", "join"):
            card = form.item["fiche"]
            total = str(card.minimum) if card.minimum == card.maximum else f"2 – {card.maximum}"
            if form.item["id"] in ("classic", "rulezero"):
                total = "2 – 8"
            panel.add(self._label(tr("players") + "   " + total, "accent"))
        panel.add(self.Gtk.Separator())
        for note in notes:
            warning = note in ("privacy", "public_tip", "local_risk", "local_lan", "ip") or note == form.notice
            panel.add(self._label(tr(note), "warning" if warning else "", 8 if note in ("local_risk", "first") else 5))
        if form.item["id"] == "recipes" and page in ("host", "join"):
            panel.add(self._label(self.t(form.item["fiche"].preuve), "muted", 4))

    def _services(self, message):
        form, tr = self.form, self.tr
        header = self._box()
        header.add(self._label("Online", "heading"))
        header.pack_start(self._label(self.t(form.item["title"]), "name", 1), True, True, 0)
        header.add(self._label("Microsoft  ·  " + form.microsoft_name if form.microsoft_name
                               else tr("local"), "accent"))
        self.root.add(header)
        cards = self._box()
        cards.set_homogeneous(True)
        cards.set_valign(self.Gtk.Align.CENTER)
        cards.set_sensitive(not self.locked)
        self.root.pack_start(cards, True, True, 0)
        for i, (icon, caption, help_text, limit) in enumerate((
                ("online", "java", "java_help", "one_player"),
                ("network", "rooms", "rooms_help", "room_identity"))):
            button = self._button(f"online:{i}", form.index == i)
            box = self._box(True)
            box.set_border_width(self.unit)
            title = self._box()
            image = self.icon(icon, 2.2)
            if image:
                title.add(image)
            title.pack_start(self._label(SERVICES[i], "title", 1), True, True, 0)
            box.add(title)
            box.add(self._label(tr(caption), "name", 1))
            box.add(self.Gtk.Separator())
            box.pack_start(self._label(tr(help_text), "", 5), True, True, 0)
            box.pack_end(self._label(tr(limit), "muted", 2), False, False, 0)
            button.add(box)
            cards.pack_start(button, True, True, 0)
        if message:
            self.root.add(self._label(message, "warning", 3))
        footer = self._box()
        footer.pack_end(self.pads.button("B", self.t("Retour"), "back", "leave", "Esc"), False, False, 0)
        if not self.locked:
            action = "browse_rooms" if form.index else "browse_java" if form.microsoft_name else "sign_in"
            footer.add(self.pads.hint("LR", self.t("Choisir")))
            footer.add(self.pads.button("A", tr(action), "activate", "primary", "Enter"))
            footer.add(self.pads.button("X", self.t("Comptes"), "update", shortcut="F5"))
        self.root.add(footer)
        self.widget.show_all()

    def render(self, message=""):
        form, tr = self.form, self.tr
        if form.keyboard:
            self._input()
            return
        self.layout = None
        self.entry = self.counter = None
        self.buttons = []
        for child in self.root.get_children():
            child.destroy()
        if form.page == "services":
            self._services(message)
            return
        header = self._box()
        header.add(self._label("Online VoxLink", "heading"))
        header.pack_start(self._label(self.t(form.item["title"]), "name", 1), True, True, 0)
        if form.page in ("lobby", "history") and len(form.rooms) > PAGE:
            header.add(self.pads.button("LEFT", "", "left"))
            header.add(self._label(f"{form.index // PAGE + 1} / {(len(form.rooms) + PAGE - 1) // PAGE}"))
            header.add(self.pads.button("RIGHT", "", "right"))
        self.root.add(header)
        panes = self._box()
        panes.set_homogeneous(True)
        self.root.pack_start(panes, True, True, 0)
        rows, summary = self._box(True), self._box(True, "panel")
        panes.add(rows)
        reading = self.Gtk.ScrolledWindow()
        reading.set_policy(self.Gtk.PolicyType.NEVER, self.Gtk.PolicyType.AUTOMATIC)
        reading.add(summary)
        panes.add(reading)
        self._details(summary, message)
        rows.set_sensitive(not self.request and not self.locked)
        for index, line, details in self._rows():
            field = FIELDS[form.page][index] if form.page in FIELDS else None
            adjustable = ((field == "visibility" and not form.draft["password"])
                          or field == "local_profiles"
                          or (field == "limit" and form.minimum != form.maximum))
            button = self._row(f"online:{index}", index == form.index, line, details, adjustable)
            rows.pack_start(button, False, False, 0)
        footer = self._box()
        footer.pack_end(self.pads.button("B", self.t("Retour"), "back", "leave", "Esc"), False, False, 0)
        # La contrainte du mot de passe est expliquée dans le panneau. Le salon privé reste lançable.
        if message or (form.notice and form.notice != "password_private"):
            footer.pack_start(self._label(message or tr(form.notice), "warning", 3), True, True, 0)
        else:
            footer.add(self.pads.hint("UD", self.t("Choisir")))
            if form.field != "nickname" or not form.microsoft_name:
                footer.add(self.pads.hint("A", self.t("Valider")))
            if form.page in ("host", "join"):
                footer.pack_end(self.pads.button("START", tr("host" if form.page == "host" else "connect"),
                                                "play", "primary"), False, False, 0)
            elif form.page == "lobby":
                footer.add(self.pads.button("X", tr("refresh"), "update", shortcut="F5"))
            elif form.page == "history" and form.room:
                label = tr("unstar" if form.room.get("favorite") else "star")
                footer.add(self.pads.button("X", label, "update", shortcut="F5"))
        self.root.add(footer)
        self.widget.show_all()
