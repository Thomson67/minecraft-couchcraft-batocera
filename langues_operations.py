"""Messages des opérations du catalogue. Les noms, chemins et erreurs système restent intacts."""

_LANGUES = ("en", "de", "es", "it")
_MESSAGES = {
    "Lien inattendu dans le catalogue": (
        "Unexpected link in the catalogue", "Unerwarteter Link im Katalog",
        "Enlace inesperado en el catálogo", "Collegamento inatteso nel catalogo"),
    "Fichier absent ou lien inattendu": (
        "Missing file or unexpected link", "Datei fehlt oder unerwarteter Link",
        "Falta el archivo o hay un enlace inesperado", "File mancante o collegamento inatteso"),
    "Fichier absent ou taille incorrecte": (
        "Missing file or incorrect size", "Datei fehlt oder Größe stimmt nicht",
        "Falta el archivo o su tamaño es incorrecto", "File mancante o dimensione errata"),
    "Empreinte incorrecte": (
        "Checksum mismatch", "Prüfsumme stimmt nicht",
        "La suma de verificación no coincide", "Il codice di controllo non corrisponde"),
    "Téléchargement intégral non prévu pour ce contenu.": (
        "This item does not support full downloads.",
        "Dieser Inhalt kann nicht vollständig heruntergeladen werden.",
        "Este contenido no admite la descarga completa.",
        "Questo contenuto non prevede il download completo."),
    "Source de téléchargement inconnue.": (
        "Unknown download source.", "Unbekannte Downloadquelle.",
        "Origen de descarga desconocido.", "Origine del download sconosciuta."),
    "Téléchargement impossible": (
        "Download failed", "Download fehlgeschlagen",
        "Error de descarga", "Download non riuscito"),
    "Dépendance inconnue ou cyclique": (
        "Unknown or circular dependency", "Unbekannte oder zirkuläre Abhängigkeit",
        "Dependencia desconocida o circular", "Dipendenza sconosciuta o circolare"),
    "Conflit avec Couchcraft": (
        "Conflict with Couchcraft", "Konflikt mit Couchcraft",
        "Conflicto con Couchcraft", "Conflitto con Couchcraft"),
    "Nom de fichier invalide.": (
        "Invalid file name.", "Ungültiger Dateiname.",
        "Nombre de archivo no válido.", "Nome file non valido."),
    "Chemin ou volume de monde invalide.": (
        "Invalid world path or size.", "Ungültiger Weltpfad oder ungültige Weltgröße.",
        "Ruta o tamaño del mundo no válidos.", "Percorso o dimensione del mondo non validi."),
    "Monde sans level.dat.": (
        "This world has no level.dat file.", "In dieser Welt fehlt level.dat.",
        "Falta el archivo level.dat del mundo.", "Nel mondo manca il file level.dat."),
    "Le contenu de la carte a changé.": (
        "The map contents have changed.", "Der Karteninhalt hat sich geändert.",
        "El contenido del mapa ha cambiado.", "Il contenuto della mappa è cambiato."),
    "Datapack inattendu.": (
        "Unexpected data pack.", "Unerwartetes Datenpaket.",
        "Paquete de datos inesperado.", "Pacchetto dati inatteso."),
    "Datapack incompatible avec la 26.3.": (
        "This data pack is incompatible with 26.3.",
        "Dieses Datenpaket ist mit 26.3 nicht kompatibel.",
        "El paquete de datos no es compatible con la versión 26.3.",
        "Il pacchetto dati non è compatibile con la versione 26.3."),
    "Dossier déjà utilisé": (
        "Folder already in use", "Ordner bereits in Gebrauch",
        "Carpeta en uso", "Cartella già in uso"),
    "Lien de profil invalide": (
        "Invalid profile link", "Ungültiger Profillink",
        "Enlace de perfil no válido", "Collegamento al profilo non valido"),
    "Le catalogue exige Minecraft Java 26.3 avec Fabric.": (
        "The catalogue requires Minecraft Java 26.3 with Fabric.",
        "Der Katalog benötigt Minecraft Java 26.3 mit Fabric.",
        "El catálogo requiere Minecraft Java 26.3 con Fabric.",
        "Il catalogo richiede Minecraft Java 26.3 con Fabric."),
    "Profil non installable.": (
        "This profile cannot be installed.", "Dieses Profil kann nicht installiert werden.",
        "No se puede instalar este perfil.", "Impossibile installare questo profilo."),
    "Dossier de profil étranger": (
        "Unrecognized profile folder", "Unbekannter Profilordner",
        "Carpeta de perfil desconocida", "Cartella del profilo non riconosciuta"),
    "Les graphismes et les skins se choisissent dans Paramètres.": (
        "Choose graphics and skins in Settings.", "Wähle Grafik und Skins in den Einstellungen.",
        "Elige los gráficos y las skins en Ajustes.", "Scegli grafica e skin in Impostazioni."),
    "JAR incorrect": ("Invalid JAR", "Ungültige JAR-Datei", "JAR no válido", "JAR non valido"),
    "JAR absent, incomplet ou incorrect": (
        "Missing, incomplete or invalid JAR", "JAR-Datei fehlt, ist unvollständig oder ungültig",
        "JAR ausente, incompleto o no válido", "JAR mancante, incompleto o non valido"),
    "Installe d’abord ce profil.": (
        "Install this profile first.", "Installiere zuerst dieses Profil.",
        "Instala primero este perfil.", "Installa prima questo profilo."),
    "Manifeste incompatible.": (
        "Incompatible manifest.", "Inkompatibles Manifest.",
        "Manifiesto incompatible.", "Manifest incompatibile."),
    "Lien de réglages inattendu.": (
        "Unexpected settings link.", "Unerwarteter Link zu den Einstellungen.",
        "Enlace de ajustes inesperado.", "Collegamento inatteso alle impostazioni."),
    "Profil inconnu.": ("Unknown profile.", "Unbekanntes Profil.", "Perfil desconocido.", "Profilo sconosciuto."),
    "Nom de composant graphique incorrect.": (
        "Invalid graphics component name.", "Ungültiger Name einer Grafikkomponente.",
        "Nombre de componente gráfico no válido.", "Nome del componente grafico non valido."),
    "Les graphismes se règlent pour tous les modes dans Paramètres.": (
        "Adjust graphics for all modes in Settings.",
        "Unter Einstellungen passt du die Grafik für alle Modi an.",
        "Configura los gráficos de todos los modos en Ajustes.",
        "Regola la grafica di tutte le modalità in Impostazioni."),
    "Nom de mod réservé": (
        "Reserved mod name", "Reservierter Mod-Name",
        "Nombre de mod reservado", "Nome della mod riservato"),
    "Extension LAN inattendue dans le profil classique.": (
        "Unexpected LAN add-on in the classic profile.", "Unerwartete LAN-Erweiterung im klassischen Profil.",
        "Complemento de LAN inesperado en el perfil clásico.", "Estensione LAN inattesa nel profilo classico."),
    "Profil déjà installé.": (
        "Profile already installed.", "Profil bereits installiert.",
        "El perfil ya está instalado.", "Profilo già installato."),
    "Retrait des extensions…": (
        "Removing add-ons…", "Erweiterungen werden entfernt…",
        "Eliminando complementos…", "Rimozione delle estensioni…"),
    "Sauvegarde des mondes et des réglages…": (
        "Backing up worlds and settings…", "Welten und Einstellungen werden gesichert…",
        "Guardando una copia de los mundos y ajustes…", "Backup dei mondi e delle impostazioni…"),
    "Identifiant Fabric inattendu": (
        "Unexpected Fabric ID", "Unerwartete Fabric-ID",
        "Identificador de Fabric inesperado", "ID Fabric inatteso"),
    "Pack de ressources incorrect": (
        "Invalid resource pack", "Ungültiges Ressourcenpaket",
        "Paquete de recursos no válido", "Pacchetto risorse non valido"),
    "Type de contenu inconnu.": (
        "Unknown content type.", "Unbekannter Inhaltstyp.",
        "Tipo de contenido desconocido.", "Tipo di contenuto sconosciuto."),
    "Un dossier existe déjà": (
        "Folder already exists", "Ordner bereits vorhanden",
        "La carpeta ya existe", "La cartella esiste già"),
    "Le catalogue a changé. Mets à jour ce profil avant de jouer.": (
        "The catalogue has changed. Update this profile before playing.",
        "Der Katalog hat sich geändert. Aktualisiere das Profil vor dem Spielen.",
        "El catálogo ha cambiado. Actualiza el perfil antes de jugar.",
        "Il catalogo è cambiato. Aggiorna il profilo prima di giocare."),
    "Manifeste incomplet.": (
        "Incomplete manifest.", "Unvollständiges Manifest.",
        "Manifiesto incompleto.", "Manifest incompleto."),
    "Chemin de manifeste invalide.": (
        "Invalid manifest path.", "Ungültiger Manifestpfad.",
        "Ruta del manifiesto no válida.", "Percorso del manifest non valido."),
    "Fichier modifié. Mets à jour ce profil pour le réparer.": (
        "A file has changed. Update this profile to repair it.",
        "Eine Datei wurde geändert. Aktualisiere das Profil zur Reparatur.",
        "Se ha modificado un archivo. Actualiza este perfil para repararlo.",
        "Un file è stato modificato. Aggiorna il profilo per ripararlo."),
    "Contenu inconnu": ("Unknown content", "Unbekannter Inhalt", "Contenido desconocido", "Contenuto sconosciuto"),
    "Dossier de skins inattendu.": (
        "Unexpected skins folder.", "Unerwarteter Skin-Ordner.",
        "Carpeta de skins inesperada.", "Cartella delle skin inattesa."),
    "Sélection de skins illisible.": (
        "Cannot read the selected skins.", "Die Skin-Auswahl ist nicht lesbar.",
        "No se puede leer la selección de skins.", "Impossibile leggere la selezione delle skin."),
    "Chemin de skin invalide.": (
        "Invalid skin path.", "Ungültiger Skin-Pfad.",
        "Ruta de skin no válida.", "Percorso della skin non valido."),
    "Rouvre Paramètres → Skins et valide pour réparer les fichiers.": (
        "Reopen Settings → Skins and confirm to repair the files.",
        "Öffne Einstellungen → Skins erneut und bestätige, um die Dateien zu reparieren.",
        "Vuelve a Ajustes → Skins y confirma para reparar los archivos.",
        "Riapri Impostazioni → Skin e conferma per riparare i file."),
    "Chargement des modèles et des aperçus…": (
        "Loading skins and previews…", "Skins und Vorschauen werden geladen…",
        "Cargando skins y vistas previas…", "Caricamento delle skin e delle anteprime…"),
    "Choisis un pseudo dans CLauncher puis rouvre le vestiaire.": (
        "Choose a player name in CLauncher, then reopen Skins.",
        "Wähle einen Spielernamen in CLauncher und öffne dann erneut Skins.",
        "Elige un nombre en CLauncher y vuelve a abrir Skins.",
        "Scegli un nome giocatore in CLauncher e riapri Skin."),
    "Aucun modèle disponible. Vérifie Internet ou ajoute un PNG dans skins/mes-skins.": (
        "No skins available. Check your connection or add a PNG to skins/mes-skins.",
        "Keine Skins verfügbar. Prüfe deine Internetverbindung oder lege eine PNG-Datei in skins/mes-skins ab.",
        "No hay skins disponibles. Comprueba tu conexión o añade un PNG a skins/mes-skins.",
        "Nessuna skin disponibile. Controlla la connessione o aggiungi un PNG in skins/mes-skins."),
    "Le JAR de skins ne correspond pas à CustomSkinLoader.": (
        "The skins JAR does not match CustomSkinLoader.",
        "Die JAR-Datei für Skins passt nicht zu CustomSkinLoader.",
        "El JAR de skins no corresponde a CustomSkinLoader.",
        "Il JAR delle skin non corrisponde a CustomSkinLoader."),
    "Pseudos modifiés. Rouvre le vestiaire.": (
        "Player names have changed. Reopen Skins.",
        "Die Spielernamen haben sich geändert. Öffne Skins erneut.",
        "Han cambiado los nombres de los jugadores. Vuelve a abrir Skins.",
        "I nomi dei giocatori sono cambiati. Riapri Skin."),
    "Choisis un skin pour chaque pseudo.": (
        "Choose a skin for each player name.", "Wähle für jeden Spielernamen einen Skin.",
        "Elige una skin para cada jugador.", "Scegli una skin per ogni giocatore."),
    "Vérification de CustomSkinLoader et des tenues…": (
        "Checking CustomSkinLoader and skins…", "CustomSkinLoader und Skins werden überprüft…",
        "Comprobando CustomSkinLoader y las skins…", "Verifica di CustomSkinLoader e delle skin…"),
    "Modèle absent. Rouvre le vestiaire.": (
        "Skin missing. Reopen Skins.", "Skin fehlt. Öffne Skins erneut.",
        "Falta una skin. Vuelve a abrir Skins.", "Skin mancante. Riapri Skin."),
    "Mod de skins en double": (
        "Duplicate skins mod", "Doppelte Skin-Mod",
        "Mod de skins duplicado", "Mod delle skin duplicata"),
    "Dossier de skins inattendu": (
        "Unexpected skins folder", "Unerwarteter Skin-Ordner",
        "Carpeta de skins inesperada", "Cartella delle skin inattesa"),
    "Dossier de skins déjà utilisé": (
        "Skins folder already in use", "Skin-Ordner bereits in Gebrauch",
        "Carpeta de skins en uso", "Cartella delle skin già in uso"),
    "Réglages incomplets. Ouvre Paramètres → Lancement et graphismes puis utilise F5.": (
        "Incomplete settings. Open Settings → Launch and graphics, then press F5.",
        "Einstellungen unvollständig. Öffne Einstellungen → Start und Grafik und drücke F5.",
        "Ajustes incompletos. Abre Ajustes → Inicio y gráficos y pulsa F5.",
        "Impostazioni incomplete. Apri Impostazioni → Avvio e grafica e premi F5."),
    "Choix graphique incompatible": (
        "Incompatible graphics option", "Inkompatible Grafikoption",
        "Opción gráfica incompatible", "Opzione grafica incompatibile"),
    "Archive Complementary incorrecte.": (
        "Invalid Complementary archive.", "Ungültiges Complementary-Archiv.",
        "Archivo de Complementary no válido.", "Archivio Complementary non valido."),
    "Pack de textures incorrect.": (
        "Invalid texture pack.", "Ungültiges Texturenpaket.",
        "Paquete de texturas no válido.", "Pacchetto di texture non valido."),
    "Version ou identifiant inattendu": (
        "Unexpected version or ID", "Unerwartete Version oder ID",
        "Versión o identificador inesperados", "Versione o ID inattesi"),
    "Profil de débogage illisible. Pour jouer, remets les FPS sur « Réglage du jeu ».": (
        "Cannot read the debug profile. Set Show FPS back to Game setting to play.",
        "Debug-Profil nicht lesbar. Wähle zum Spielen bei FPS anzeigen wieder die Spieleinstellung.",
        "No se puede leer el perfil de depuración. Para jugar, vuelve al ajuste del juego en Mostrar FPS.",
        "Profilo di debug illeggibile. Per giocare, ripristina l’impostazione di gioco in Mostra FPS."),
    "Fichier de réglages inattendu": (
        "Unexpected settings file", "Unerwartete Einstellungsdatei",
        "Archivo de ajustes inesperado", "File di impostazioni inatteso"),
    "Sauvegarde des réglages illisible": (
        "Cannot read the settings backup", "Sicherung der Einstellungen nicht lesbar",
        "No se puede leer la copia de los ajustes", "Impossibile leggere il backup delle impostazioni"),
    "Réglage graphique inconnu.": (
        "Unknown graphics setting.", "Unbekannte Grafikeinstellung.",
        "Ajuste gráfico desconocido.", "Impostazione grafica sconosciuta."),
    "Choisis Omega pour activer Complementary ou Vulkan.": (
        "Choose Omega to enable Complementary or Vulkan.",
        "Wähle Omega, um Complementary oder Vulkan zu aktivieren.",
        "Elige Omega para activar Complementary o Vulkan.",
        "Scegli Omega per attivare Complementary o Vulkan."),
    "Taille du ZIP incorrecte": (
        "Incorrect ZIP size", "Falsche ZIP-Größe",
        "Tamaño del ZIP incorrecto", "Dimensione dello ZIP errata"),
    "ZIP incomplet ou illisible": (
        "Incomplete or unreadable ZIP", "ZIP-Datei unvollständig oder nicht lesbar",
        "ZIP incompleto o ilegible", "ZIP incompleto o illeggibile"),
    "Le ZIP doit contenir un seul monde Java avec son level.dat.": (
        "The ZIP must contain a single Java world with its level.dat file.",
        "Die ZIP-Datei muss genau eine Java-Welt mit ihrer level.dat enthalten.",
        "El ZIP debe contener un solo mundo Java con su archivo level.dat.",
        "Lo ZIP deve contenere un solo mondo Java con il relativo file level.dat."),
    "Dossier de monde incorrect.": (
        "Invalid world folder.", "Ungültiger Weltordner.",
        "Carpeta del mundo no válida.", "Cartella del mondo non valida."),
    "Le level.dat de la carte est illisible.": (
        "Cannot read the map’s level.dat file.", "Die Datei level.dat der Karte ist nicht lesbar.",
        "No se puede leer el archivo level.dat del mapa.", "Impossibile leggere il file level.dat della mappa."),
    "Cette sauvegarde ne correspond pas à Minecraft Java 26.3.": (
        "This save is incompatible with Minecraft Java 26.3.",
        "Dieser Spielstand passt nicht zu Minecraft Java 26.3.",
        "Esta partida no es compatible con Minecraft Java 26.3.",
        "Questo salvataggio non è compatibile con Minecraft Java 26.3."),
    "Chemin ou volume de carte invalide.": (
        "Invalid map path or size.", "Ungültiger Kartenpfad oder ungültige Kartengröße.",
        "Ruta o tamaño del mapa no válidos.", "Percorso o dimensione della mappa non validi."),
    "Fichier de programme inattendu dans la carte.": (
        "Unexpected executable file in the map.", "Unerwartete Programmdatei in der Karte.",
        "Archivo de programa inesperado en el mapa.", "File di programma inatteso nella mappa."),
    "Sauvegarde à vérifier": (
        "Check the save", "Spielstand prüfen",
        "Revisa la partida guardada", "Controlla il salvataggio"),
    "Lien de ressources inattendu.": (
        "Unexpected resource link.", "Unerwarteter Ressourcenlink.",
        "Enlace de recursos inesperado.", "Collegamento alle risorse inatteso."),
    "Pack de carte trop grand.": (
        "Map resource pack too large.", "Ressourcenpaket der Karte zu groß.",
        "El paquete de recursos del mapa es demasiado grande.", "Pacchetto risorse della mappa troppo grande."),
    "Pack de carte sans métadonnées.": (
        "Map resource pack has no metadata.",
        "Im Ressourcenpaket der Karte fehlen die Metadaten.",
        "Faltan los metadatos del paquete de recursos del mapa.",
        "Mancano i metadati del pacchetto risorse della mappa."),
    "Le ZIP de Rule Zero doit inclure son pack resourcepacks/resources.zip.": (
        "The Rule Zero ZIP must include its resource pack at resourcepacks/resources.zip.",
        "Die ZIP-Datei von Rule Zero muss das Paket resourcepacks/resources.zip enthalten.",
        "El ZIP de Rule Zero debe incluir el paquete resourcepacks/resources.zip.",
        "Lo ZIP di Rule Zero deve includere il pacchetto resourcepacks/resources.zip."),
    "Entrée Minecraft personnalisée": (
        "Custom Minecraft entry", "Eigener Minecraft-Eintrag",
        "Entrada de Minecraft personalizada", "Voce personalizzata di Minecraft"),
    "Port classique absent.": (
        "Classic port missing.", "Klassischer Port fehlt.",
        "Falta el port clásico.", "Port classico mancante."),
    "Ce catalogue cible le port v0.2.0. Installation existante différente, aucun remplacement.": (
        "This catalogue requires port v0.2.0. Your version was left unchanged.",
        "Dieser Katalog benötigt Port v0.2.0. Deine Version bleibt unverändert.",
        "Este catálogo requiere el port v0.2.0. Se ha conservado tu versión.",
        "Questo catalogo richiede il port v0.2.0. La tua versione è rimasta invariata."),
    "Le dossier Minecraft classique a été déplacé.": (
        "The classic Minecraft folder has moved.", "Der Ordner von Klassisches Minecraft wurde verschoben.",
        "La carpeta de Minecraft clásico se ha movido.", "La cartella di Minecraft classico è stata spostata."),
    "Une autre instance CLauncher existe dans ce profil.": (
        "This profile already has another CLauncher instance.",
        "Für dieses Profil ist bereits eine andere CLauncher-Instanz vorhanden.",
        "Ya hay otra instancia de CLauncher en este perfil.",
        "Questo profilo contiene già un’altra istanza di CLauncher."),
    "CLauncher absent. Relance l’installation.": (
        "CLauncher missing. Run the installer again.", "CLauncher fehlt. Starte die Installation erneut.",
        "Falta CLauncher. Vuelve a ejecutar el instalador.", "CLauncher mancante. Riavvia l’installazione."),
    "Le serveur ne fournit pas la portion attendue du pack.": (
        "The server did not send the requested part of the pack.",
        "Der Server hat den angeforderten Teil des Pakets nicht gesendet.",
        "El servidor no ha enviado la parte solicitada del paquete.",
        "Il server non ha inviato la parte richiesta del pacchetto."),
    "Téléchargement incomplet.": (
        "Incomplete download.", "Download unvollständig.",
        "Descarga incompleta.", "Download incompleto."),
    "Le contenu de la portion reçue a changé.": (
        "The downloaded part has changed.", "Der heruntergeladene Teil hat sich geändert.",
        "La parte descargada ha cambiado.", "La parte scaricata è cambiata."),
    "Contenu inattendu dans le pack visuel.": (
        "Unexpected content in the graphics pack.", "Unerwarteter Inhalt im Grafikpaket.",
        "Contenido inesperado en el paquete gráfico.", "Contenuto inatteso nel pacchetto grafico."),
    "Pack sans métadonnées.": (
        "Pack metadata missing.", "Paketmetadaten fehlen.",
        "Faltan los metadatos del paquete.", "Mancano i metadati del pacchetto."),
    "Portions du pack invalides.": (
        "Invalid parts of the pack.", "Ungültige Paketteile.",
        "Partes del paquete no válidas.", "Parti del pacchetto non valide."),
    "Redirection GitHub refusée.": (
        "GitHub redirect rejected.", "GitHub-Weiterleitung abgelehnt.",
        "Redirección de GitHub rechazada.", "Reindirizzamento di GitHub rifiutato."),
    "Trop de redirections GitHub.": (
        "Too many GitHub redirects.", "Zu viele GitHub-Weiterleitungen.",
        "Demasiadas redirecciones de GitHub.", "Troppi reindirizzamenti di GitHub."),
    "Le fichier temporaire doit être vide.": (
        "The temporary file must be empty.", "Die temporäre Datei muss leer sein.",
        "El archivo temporal debe estar vacío.", "Il file temporaneo deve essere vuoto."),
    "Téléchargement partiel GitHub impossible.": (
        "Partial download from GitHub failed.", "Teildownload von GitHub fehlgeschlagen.",
        "Error en la descarga parcial desde GitHub.", "Download parziale da GitHub non riuscito."),
    "Format du portage The Twilight Forest inattendu.": (
        "Unexpected file format for The Twilight Forest.", "Unerwartetes Dateiformat für The Twilight Forest.",
        "Formato de archivo inesperado para The Twilight Forest.", "Formato file imprevisto per The Twilight Forest."),
    "The Twilight Forest · Assemblage incorrect. Réessaie ou utilise le JAR original dans imports.": (
        "The Twilight Forest · Assembly failed. Try again or put the original JAR in imports.",
        "The Twilight Forest · Erstellen der JAR fehlgeschlagen. Versuche es erneut oder lege die Original-JAR in imports ab.",
        "The Twilight Forest · No se pudo crear el JAR. Vuelve a intentarlo o copia el JAR original en imports.",
        "The Twilight Forest · Creazione del JAR non riuscita. Riprova o copia il JAR originale in imports."),
    "Choisis au moins une activité.": (
        "Choose at least one activity.", "Wähle mindestens eine Aktivität.",
        "Elige al menos una actividad.", "Scegli almeno un’attività."),
    "Langue incorrecte.": ("Invalid language.", "Ungültige Sprache.", "Idioma no válido.", "Lingua non valida."),
    "Configuration incorrecte": (
        "Invalid configuration", "Ungültige Konfiguration",
        "Configuración no válida", "Configurazione non valida"),
    "Arguments de la session Fabric à régénérer.": (
        "Regenerate the Fabric session arguments.",
        "Die Fabric-Sitzungsargumente müssen neu erstellt werden.",
        "Vuelve a generar los argumentos de la sesión de Fabric.",
        "Rigenera gli argomenti della sessione Fabric."),
    "Version de Minecraft ou de Fabric à vérifier.": (
        "Check your Minecraft and Fabric versions.", "Prüfe die Versionen von Minecraft und Fabric.",
        "Revisa las versiones de Minecraft y Fabric.", "Controlla le versioni di Minecraft e Fabric."),
    "Bibliothèque à vérifier": (
        "Check the library", "Bibliothek prüfen",
        "Revisa la biblioteca", "Controlla la libreria"),
    "Choisis l’instance dans CLauncher.": (
        "Choose the instance in CLauncher.", "Wähle die Instanz in CLauncher.",
        "Elige la instancia en CLauncher.", "Scegli l’istanza in CLauncher."),
    "Confirme ton pseudo et la mémoire dans CLauncher.": (
        "Confirm your player name and memory settings in CLauncher.",
        "Bestätige Spielernamen und Speicher in CLauncher.",
        "Confirma tu nombre y la memoria en CLauncher.",
        "Conferma il nome giocatore e la memoria in CLauncher."),
    "Dossier partagé inattendu.": (
        "Unexpected shared folder.", "Unerwarteter gemeinsamer Ordner.",
        "Carpeta compartida inesperada.", "Cartella condivisa inattesa."),
    "Profil Fabric incompatible.": (
        "Incompatible Fabric profile.", "Inkompatibles Fabric-Profil.",
        "Perfil de Fabric incompatible.", "Profilo Fabric incompatibile."),
    "Index des ressources à vérifier.": (
        "Check the resource index.", "Prüfe den Ressourcenindex.",
        "Revisa el índice de recursos.", "Controlla l’indice delle risorse."),
    "Vérification impossible": (
        "Verification failed", "Überprüfung fehlgeschlagen",
        "No se pudo verificar", "Verifica non riuscita"),
    "Opération interrompue": (
        "Operation interrupted", "Vorgang unterbrochen",
        "Operación interrumpida", "Operazione interrotta"),
    "Actualisation impossible": (
        "Refresh failed", "Aktualisierung fehlgeschlagen",
        "No se pudo actualizar", "Aggiornamento non riuscito"),
    "Dépose le JAR de l’auteur dans saves/minecraft/catalogue/imports/.": (
        "Place the author’s JAR in saves/minecraft/catalogue/imports/.",
        "Lege die JAR-Datei des Autors in saves/minecraft/catalogue/imports/ ab.",
        "Coloca el JAR del autor en saves/minecraft/catalogue/imports/.",
        "Copia il JAR dell’autore in saves/minecraft/catalogue/imports/."),
}

# Chaque modèle entoure une seule valeur technique, par exemple un nom de fichier.
_MODELES = {
    "{} à réparer. Ouvre Paramètres → Lancement et graphismes puis valide.": (
        "{} needs repair. Open Settings → Launch and graphics, then confirm.",
        "{} muss repariert werden. Öffne Einstellungen → Start und Grafik und bestätige.",
        "Hay que reparar {}. Abre Ajustes → Inicio y gráficos y confirma.",
        "Occorre riparare {}. Apri Impostazioni → Avvio e grafica e conferma."),
    "Modrinth · Installation des visuels de {}…": (
        "Modrinth · Installing visuals from {}…", "Modrinth · Grafiken aus {} werden installiert…",
        "Modrinth · Instalando los recursos visuales de {}…", "Modrinth · Installazione della grafica di {}…"),
    "Vérifie le PNG de {}.": (
        "Check the PNG for {}.", "Prüfe die PNG-Datei von {}.",
        "Revisa el PNG de {}.", "Controlla il PNG di {}."),
    "Vérifie le mod personnel {} avant de lancer le jeu.": (
        "Check your mod {} before starting the game.", "Prüfe deine Mod {}, bevor du das Spiel startest.",
        "Revisa tu mod {} antes de iniciar el juego.", "Controlla la tua mod {} prima di avviare il gioco."),
    "{} incompatible avec First-person Model. Désactive Corps en vue subjective ou déplace ce mod personnel.": (
        "{} conflicts with First-person Model. Turn off First-person body or move this mod out of the mods folder.",
        "{} ist mit First-person Model inkompatibel. Deaktiviere Körper in Ego-Sicht oder verschiebe diese Mod aus dem Mods-Ordner.",
        "{} es incompatible con First-person Model. Desactiva Cuerpo en primera persona o mueve este mod fuera de la carpeta de mods.",
        "{} non è compatibile con First-person Model. Disattiva Corpo in prima persona o sposta questa mod fuori dalla cartella delle mod."),
    "{} incompatible avec First-person Model et 3D Skin Layers. Désactive les deux effets ou déplace ce mod personnel.": (
        "{} conflicts with First-person Model and 3D Skin Layers. Turn off both effects or move this mod out of the mods folder.",
        "{} ist mit First-person Model und 3D Skin Layers inkompatibel. Deaktiviere beide Effekte oder verschiebe diese Mod aus dem Mods-Ordner.",
        "{} es incompatible con First-person Model y 3D Skin Layers. Desactiva ambos efectos o mueve este mod fuera de la carpeta de mods.",
        "{} non è compatibile con First-person Model e 3D Skin Layers. Disattiva entrambi gli effetti o sposta questa mod fuori dalla cartella delle mod."),
    "{} incompatible avec Smooth Player Animations. Choisis les animations classiques ou déplace ce mod personnel.": (
        "{} conflicts with Smooth Player Animations. Choose Classic animations or move this mod out of the mods folder.",
        "{} ist mit Smooth Player Animations inkompatibel. Wähle Klassisch oder verschiebe diese Mod aus dem Mods-Ordner.",
        "{} es incompatible con Smooth Player Animations. Elige Clásicas o mueve este mod fuera de la carpeta de mods.",
        "{} non è compatibile con Smooth Player Animations. Scegli Classiche o sposta questa mod fuori dalla cartella delle mod."),
    "Carte absente · Dépose {} dans catalogue/imports/.": (
        "Map missing · Place {} in catalogue/imports/.", "Karte fehlt · Lege {} in catalogue/imports/ ab.",
        "Falta el mapa · Coloca {} en catalogue/imports/.", "Mappa mancante · Copia {} in catalogue/imports/."),
    "Réessaie ou dépose {} dans catalogue/imports.": (
        "Try again or place {} in catalogue/imports.", "Versuche es erneut oder lege {} in catalogue/imports ab.",
        "Vuelve a intentarlo o coloca {} en catalogue/imports.", "Riprova o copia {} in catalogue/imports."),
    "Prépare le profil avec Minecraft {} et Fabric.": (
        "Set up the profile with Minecraft {} and Fabric.", "Richte das Profil mit Minecraft {} und Fabric ein.",
        "Prepara el perfil con Minecraft {} y Fabric.", "Prepara il profilo con Minecraft {} e Fabric."),
    "Aventure inconnue « {} ».": (
        "Unknown adventure “{}”.", "Unbekanntes Abenteuer „{}“.",
        "Aventura desconocida «{}».", "Avventura sconosciuta «{}»."),
    "Java 25 attendu dans {}.": (
        "Java 25 is required at {}.", "Java 25 wird unter {} erwartet.",
        "Se requiere Java 25 en {}.", "È richiesto Java 25 in {}."),
    "Affichage X11 inaccessible sur DISPLAY={}. Lance depuis Ports.": (
        "Cannot access X11 on DISPLAY={}. Start the game from Ports.",
        "X11 ist auf DISPLAY={} nicht erreichbar. Starte das Spiel unter Ports.",
        "No se puede acceder a X11 en DISPLAY={}. Inicia el juego desde Ports.",
        "X11 non accessibile su DISPLAY={}. Avvia il gioco da Ports."),
}

_IMPORT = "Dépose le JAR de l’auteur dans saves/minecraft/catalogue/imports/."
_ERREURS = ("Opération interrompue", "Vérification impossible", "Actualisation impossible", "JAR incorrect")


def _message(texte, index):
    if texte in _MESSAGES:
        return _MESSAGES[texte][index]

    # Ne pas découper le contenu d'un chemin, même s'il comporte des points médians.
    titre, separateur, suite = texte.partition(" · ")
    if separateur and titre in _MESSAGES:
        if titre in _ERREURS:
            suite = _message(suite, index)
        elif titre == "JAR absent, incomplet ou incorrect" and suite.endswith(". " + _IMPORT):
            suite = suite.removesuffix(_IMPORT) + _MESSAGES[_IMPORT][index]
        return _MESSAGES[titre][index] + separateur + suite

    if titre == "Modrinth" and " Réessaie ou dépose " in suite:
        cause, _, nom = suite.rpartition(" Réessaie ou dépose ")
        action = _message("Réessaie ou dépose " + nom, index)
        return titre + separateur + _message(cause, index) + " " + action

    for modele, traductions in _MODELES.items():
        debut, _, fin = modele.partition("{}")
        if texte.startswith(debut) and texte.endswith(fin) and len(texte) > len(debut) + len(fin):
            valeur = texte.removeprefix(debut).removesuffix(fin)
            return traductions[index].format(valeur)
    return texte


def traduire(texte, code):
    """Traduire un message connu sans modifier les données propres à la session."""
    if code not in _LANGUES or not isinstance(texte, str):
        return texte
    return _message(texte, _LANGUES.index(code))
