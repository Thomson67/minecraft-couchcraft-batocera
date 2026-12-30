"""Aide affichée au fil des choix, avant leur enregistrement."""

import graphismes
import realisme

# Les cinq textes de chaque choix suivent l’ordre français, anglais, allemand, espagnol, italien.
_LANGUES = ("fr", "en", "de", "es", "it")
_AIDE = {
    ("patrix_mobs", "on"): (
        "Garde les animaux et monstres de Patrix avec tes blocs et ta végétation. Le lanceur prépare le complément sur ce PC. Ce choix vaut pour les deux profils réalistes.",
        "Keep Patrix animals and monsters with your blocks and plants. The launcher builds the add-on locally for both realistic presets.",
        "Tiere und Monster von Patrix mit deinen Blöcken und Pflanzen. Der Launcher erstellt das Zusatzpaket auf diesem PC für beide realistischen Profile.",
        "Combina animales y monstruos de Patrix con tus bloques y plantas. El lanzador prepara el complemento en este PC para ambos perfiles realistas.",
        "Combina animali e mostri di Patrix con i blocchi e la vegetazione scelti. Il launcher prepara il pacchetto su questo PC per entrambi i profili realistici.",
    ),
    ("patrix_mobs", "off"): (
        "Garde les créatures du pack choisi ou de Minecraft. Choisis Oui pour ajouter celles de Patrix dans les deux profils réalistes.",
        "Keep the selected pack’s mobs or Minecraft’s own. Choose Yes to add Patrix mobs to both realistic presets.",
        "Behält die Kreaturen des gewählten Pakets oder von Minecraft. Wähle Ja für Patrix-Kreaturen in beiden realistischen Profilen.",
        "Mantén las criaturas del pack elegido o de Minecraft. Elige Sí para añadir las de Patrix en ambos perfiles realistas.",
        "Mantieni le creature del pacchetto scelto o di Minecraft. Scegli Sì per aggiungere quelle di Patrix in entrambi i profili realistici.",
    ),
    ("animations", "classic"): (
        "Les skins classiques gardent les mouvements de Minecraft. Les personnages 3D utilisent les animations de leur modèle.",
        "Classic skins keep Minecraft’s movements. 3D characters use their model’s animations.",
        "Klassische Skins bewegen sich wie in Minecraft üblich. 3D-Figuren nutzen die Animationen ihres Modells.",
        "Las skins clásicas conservan los movimientos de Minecraft. Los personajes 3D usan las animaciones de su modelo.",
        "Le skin classiche mantengono i movimenti di Minecraft. I personaggi 3D usano le animazioni del proprio modello.",
    ),
    ("animations", "smooth"): (
        "Smooth Player Animations anime la marche, la course et les sauts des skins PNG. Sur les modèles 3D compatibles, l’effet se limite à la marche et à la course (expérimental). Essaie avec F5.",
        "Smooth Player Animations changes walking, running and jumping for PNG skins. Compatible 3D models get experimental walking and running animations. Press F5 to see them.",
        "Smooth Player Animations verändert Gehen, Rennen und Springen bei PNG-Skins. Bei kompatiblen 3D-Modellen ist die Funktion experimentell und gilt nur für Gehen und Rennen. Teste sie mit F5.",
        "Smooth Player Animations anima la marcha, la carrera y los saltos de las skins PNG. En modelos 3D compatibles, el efecto es experimental y solo se aplica al caminar y correr. Pruébalo con F5.",
        "Smooth Player Animations modifica camminata, corsa e salti delle skin PNG. Sui modelli 3D compatibili l’effetto è sperimentale e riguarda solo camminata e corsa. Provalo con F5.",
    ),
    ("firstperson", "off"): (
        "Vue habituelle pour tous. Pour voir ton corps en baissant les yeux, active cette option pour tous ou choisis les joueurs avec F2. Le rendu des modèles 3D est expérimental.",
        "Standard view for everyone. To see your body when you look down, turn this on for all or select players with F2. Support for 3D models is experimental.",
        "Normale Ansicht für alle. Aktiviere die Körperansicht für alle oder wähle mit F2 einzelne Spieler aus. Die Ansicht für 3D-Modelle ist experimentell.",
        "Vista habitual para todos. Para ver tu cuerpo al mirar hacia abajo, activa esta opción para todos o elige jugadores con F2. La vista con modelos 3D es experimental.",
        "Visuale standard per tutti. Per vedere il corpo guardando in basso, attiva questa opzione per tutti o scegli i giocatori con F2. La visuale con modelli 3D è sperimentale.",
    ),
    ("firstperson", "on"): (
        "Les joueurs sélectionnés voient leur corps en baissant les yeux. Avec un modèle 3D, le résultat est expérimental. Si un accessoire gêne la vue, désactive l’effet pour ce joueur.",
        "Selected players can see their body when looking down. Support for 3D models is experimental. If an accessory blocks the view, turn the effect off for that player.",
        "Die gewählten Spieler sehen beim Blick nach unten ihren Körper. Bei 3D-Modellen ist das experimentell. Verdeckt Zubehör die Sicht, deaktiviere den Effekt für diesen Spieler.",
        "Los jugadores elegidos ven su cuerpo al mirar hacia abajo. Con modelos 3D el resultado es experimental. Si un accesorio tapa la vista, desactiva el efecto para ese jugador.",
        "I giocatori scelti vedono il corpo guardando in basso. Con i modelli 3D la visuale è sperimentale. Se un accessorio copre la vista, disattiva l’effetto per quel giocatore.",
    ),
    ("skinlayers3d", "off"): (
        "Les détails des skins classiques restent plats. Pour donner du relief à leur seconde couche, active cette option pour tous ou choisis les joueurs avec F2. Les modèles 3D gardent leur volume.",
        "Classic skins stay flat. Turn this on for everyone or select players with F2 to add depth to the outer layer. 3D models keep their own shape.",
        "Klassische Skins bleiben flach. Aktiviere die äußere 3D-Schicht für alle oder wähle mit F2 einzelne Spieler aus. 3D-Modelle behalten ihre Form.",
        "Las skins clásicas se ven planas. Activa el relieve de la capa exterior para todos o elige jugadores con F2. Los modelos 3D conservan su volumen.",
        "Le skin classiche restano piatte. Attiva il rilievo dello strato esterno per tutti o scegli i giocatori con F2. I modelli 3D mantengono il proprio volume.",
    ),
    ("skinlayers3d", "on"): (
        "3D Skin Layers donne du relief à la seconde couche du skin classique des joueurs sélectionnés. Vérifie de près avec F5. Les modèles 3D gardent leur propre volume.",
        "3D Skin Layers adds depth to the outer layer of selected players’ classic skins. Check up close with F5. 3D models keep their own shape.",
        "3D Skin Layers gibt der äußeren Schicht klassischer Skins der gewählten Spieler Tiefe. Sieh dir das mit F5 an. 3D-Modelle behalten ihre Form.",
        "3D Skin Layers da volumen a la capa exterior de las skins clásicas de los jugadores elegidos. Compruébalo de cerca con F5. Los modelos 3D conservan su propio volumen.",
        "3D Skin Layers dà volume allo strato esterno delle skin classiche dei giocatori scelti. Guarda da vicino con F5. I modelli 3D mantengono il proprio volume.",
    ),
    ("model_hud", "off"): (
        "Masque la miniature en haut à gauche quand un personnage 3D est équipé. Ton personnage reste visible dans le monde et le compteur de FPS garde son réglage.",
        "Hide the top-left preview when a 3D character is equipped. Your character stays visible in the world and the FPS counter keeps its own setting.",
        "Blendet die Vorschau oben links bei aktiver 3D-Figur aus. Deine Figur bleibt in der Welt sichtbar. Die FPS-Anzeige behält ihre eigene Einstellung.",
        "Oculta la miniatura de la esquina superior izquierda al equipar un personaje 3D. Tu personaje sigue visible en el mundo y el contador de FPS conserva su ajuste.",
        "Nasconde la miniatura in alto a sinistra quando usi un personaggio 3D. Il personaggio resta visibile nel mondo e il contatore FPS mantiene la sua impostazione.",
    ),
    ("model_hud", "on"): (
        "Affiche la miniature de Better Player Model en haut à gauche au lancement du jeu. Ce choix s’applique à tous les modes avec au moins un personnage 3D du vestiaire.",
        "Show the Better Player Model preview at the top left when the game starts. This applies to every mode with at least one 3D character from the wardrobe.",
        "Zeigt die Vorschau von Better Player Model beim Spielstart oben links an. Gilt in allen Modi mit mindestens einer 3D-Figur aus der Garderobe.",
        "Muestra la miniatura de Better Player Model arriba a la izquierda al iniciar el juego. Se aplica a todos los modos con al menos un personaje 3D del vestuario.",
        "Mostra la miniatura di Better Player Model in alto a sinistra all’avvio del gioco. Vale per tutte le modalità con almeno un personaggio 3D del guardaroba.",
    ),
    ("preset", "custom"): (
        "Choisis le moteur, les textures et les shaders séparément. Passe à un profil réaliste pour les régler ensemble. Tes choix personnels restent en mémoire.",
        "Choose the engine, textures and shaders separately. Switch to a realistic preset to set them together. Your custom choices are kept.",
        "Wähle Engine, Texturen und Shader einzeln. Ein realistisches Profil stellt alles zusammen ein. Deine eigenen Einstellungen bleiben gespeichert.",
        "Elige por separado el motor, las texturas y los shaders. Un perfil realista los ajusta a la vez. Se conservan tus ajustes personales.",
        "Scegli separatamente motore, texture e shader. Un profilo realistico li imposta insieme. Le tue scelte personali vengono conservate.",
    ),
    ("preset", "realistic"): (
        "Commence ici à quatre. Choisis ton pack sur la ligne Textures. Pour les arbres, essaie rotrBLOCKS 3D ou sa variante 2D plus légère.",
        "Start here with four players. Choose a pack under Textures. For trees, try rotrBLOCKS 3D or its lighter 2D variant.",
        "Starte zu viert hier. Wähle unter Texturen ein Paket. Probiere für Bäume rotrBLOCKS 3D oder die sparsamere 2D-Variante.",
        "Empieza aquí para jugar entre cuatro. Elige un pack en Texturas. Para los árboles, prueba rotrBLOCKS 3D o su variante 2D más ligera.",
        "Inizia qui per giocare in quattro. Scegli un pacchetto in Texture. Per gli alberi, prova rotrBLOCKS 3D o la variante 2D più leggera.",
    ),
    ("preset", "ultra_realistic"): (
        "Vue plus lointaine et effets de destruction avec Physics Mod. Choisis le pack de ce profil sur la ligne Textures. Les vagues Ocean V3 nécessitent Physics Pro.",
        "Longer views and destruction effects with Physics Mod. Choose this preset’s pack under Textures. Ocean V3 waves require Physics Pro.",
        "Weitere Sicht und Zerstörungseffekte mit Physics Mod. Wähle unter Texturen das Paket für dieses Profil. Ocean V3 erfordert Physics Pro.",
        "Mayor distancia y efectos de destrucción con Physics Mod. Elige el pack del perfil en Texturas. Las olas Ocean V3 requieren Physics Pro.",
        "Vista più lontana ed effetti di distruzione con Physics Mod. Scegli il pacchetto del profilo in Texture. Le onde Ocean V3 richiedono Physics Pro.",
    ),
    ("fps_limit", "default"): (
        "Chaque mode reprend sa propre limite de FPS. Les joueurs en écran partagé ont le même plafond. La VSync et le compteur restent réglables séparément.",
        "Each mode uses its own frame rate limit. All split-screen players share that limit. VSync and the FPS counter are separate settings.",
        "Jeder Spielmodus verwendet sein bisheriges FPS-Limit. Bei geteiltem Bildschirm gilt es für alle. VSync und FPS-Anzeige bleiben separat einstellbar.",
        "Cada modo recupera su límite de FPS. A pantalla dividida, el límite es común para todos. La VSync y el contador se ajustan por separado.",
        "Ogni modalità ripristina il proprio limite di FPS. A schermo condiviso il limite vale per tutti. VSync e contatore si regolano separatamente.",
    ),
    ("fps_limit", "30"): (
        "Limite le jeu à 30 images par seconde. Essaie ce plafond à quatre si le PC ne tient pas 60 FPS. Les mouvements de caméra seront moins fluides.",
        "Cap the game at 30 frames per second. Try this with four players if your PC struggles to maintain 60 FPS. Camera movement will look less smooth.",
        "Begrenzt das Spiel auf 30 Bilder pro Sekunde. Probiere das, wenn dein PC zu viert keine 60 FPS hält. Kameraschwenks wirken weniger flüssig.",
        "Limita el juego a 30 fotogramas por segundo. Prueba este límite si tu PC no mantiene 60 FPS con cuatro jugadores. La cámara se moverá con menos fluidez.",
        "Limita il gioco a 30 fotogrammi al secondo. Prova così se il PC non mantiene 60 FPS con quattro giocatori. I movimenti della visuale saranno meno fluidi.",
    ),
    ("fps_limit", "60"): (
        "Bon point de départ sur une TV à 60 Hz. Le jeu calcule au maximum 60 images par seconde, ce qui peut réduire la charge de la carte graphique.",
        "A good starting point on a 60 Hz TV. The game renders at most 60 frames per second, which can reduce GPU load.",
        "Ein guter Ausgangspunkt für einen Fernseher mit 60 Hz. Das Spiel berechnet höchstens 60 Bilder pro Sekunde. Das kann die Grafikkarte entlasten.",
        "Un buen punto de partida para un televisor de 60 Hz. El juego genera hasta 60 fotogramas por segundo y puede reducir la carga de la tarjeta gráfica.",
        "Un buon punto di partenza per una TV a 60 Hz. Il gioco genera al massimo 60 fotogrammi al secondo e può ridurre il carico della scheda video.",
    ),
    ("fps_limit", "90"): (
        "Jusqu’à 90 images par seconde. Essaie ce réglage sur un écran à 90 Hz, ou si tu veux dépasser 60 FPS sans demander au PC de tenir 120 FPS.",
        "Render up to 90 frames per second. Try this on a 90 Hz screen or to go above 60 FPS without asking your PC to sustain 120 FPS.",
        "Bis zu 90 Bilder pro Sekunde. Probiere das auf einem 90-Hz-Bildschirm oder wenn du mehr als 60 FPS möchtest, dein PC aber keine 120 FPS hält.",
        "Hasta 90 fotogramas por segundo. Pruébalo en una pantalla de 90 Hz o si quieres superar los 60 FPS sin exigirle al PC que mantenga 120 FPS.",
        "Fino a 90 fotogrammi al secondo. Prova questa opzione con uno schermo a 90 Hz o per superare i 60 FPS senza chiedere al PC di mantenerne 120.",
    ),
    ("fps_limit", "120"): (
        "Jusqu’à 120 images par seconde. Sur un écran à 120 Hz ou plus, les mouvements peuvent paraître plus fluides. À quatre avec des shaders, surveille les FPS réels.",
        "Up to 120 frames per second. Motion can look smoother on screens running at 120 Hz or higher. Check your actual FPS when using shaders with four players.",
        "Bis zu 120 Bilder pro Sekunde. Ab 120 Hz können Bewegungen flüssiger wirken. Prüfe bei vier Spielern mit Shadern die tatsächlichen FPS.",
        "Hasta 120 fotogramas por segundo. El movimiento puede verse más fluido en pantallas de 120 Hz o más. Comprueba los FPS reales al jugar entre cuatro con shaders.",
        "Fino a 120 fotogrammi al secondo. Con uno schermo da almeno 120 Hz il movimento può sembrare più fluido. Controlla gli FPS effettivi se giochi in quattro con gli shader.",
    ),
    ("fps_limit", "unlimited"): (
        "Retire le plafond de Minecraft en jeu. La VSync ou le pilote peut encore limiter les FPS. La carte graphique peut chauffer davantage et les ventilateurs accélérer.",
        "Remove Minecraft’s frame rate cap during play. VSync or your driver can still limit FPS. The GPU may run hotter and the fans may speed up.",
        "Hebt das FPS-Limit von Minecraft beim Spielen auf. VSync oder der Treiber können die FPS weiter begrenzen. Die Grafikkarte kann wärmer und der Lüfter lauter werden.",
        "Quita el límite de Minecraft durante la partida. La VSync o el controlador aún pueden limitar los FPS. La tarjeta gráfica puede calentarse más y los ventiladores acelerar.",
        "Rimuove il limite di Minecraft durante la partita. VSync o driver possono ancora limitare gli FPS. La scheda video può scaldarsi di più e le ventole accelerare.",
    ),
    ("vsync", "default"): (
        "Reprend le réglage de Minecraft pour chaque mode. La VSync synchronise les images avec le rafraîchissement de l’écran. Le pilote graphique peut imposer son propre réglage.",
        "Use each mode’s Minecraft setting. VSync times frames to match the screen’s refresh cycle. Your graphics driver can override this setting.",
        "Nutzt die Minecraft-Einstellung des jeweiligen Modus. VSync stimmt die Bildausgabe auf die Bildwiederholrate des Monitors ab. Der Grafiktreiber kann die Einstellung übersteuern.",
        "Recupera el ajuste de Minecraft de cada modo. VSync sincroniza las imágenes con el refresco de la pantalla. El controlador gráfico puede imponer su propio ajuste.",
        "Ripristina l’impostazione di Minecraft per ogni modalità. VSync sincronizza le immagini con l’aggiornamento dello schermo. Il driver video può imporre la propria impostazione.",
    ),
    ("vsync", "on"): (
        "Cale les images sur le rythme de l’écran pour éviter les déchirures quand tu tournes la caméra. Le défilement peut être plus fluide, mais la manette peut répondre un peu plus tard.",
        "Match frames to the screen’s refresh cycle to prevent tearing when you turn the camera. Motion may look smoother, but controls may feel slightly delayed.",
        "Passt die Bildausgabe an den Bildschirm an, damit das Bild bei Kameraschwenks nicht reißt. Bewegungen können flüssiger wirken, Eingaben aber etwas verzögert ankommen.",
        "Sincroniza las imágenes con la pantalla para evitar cortes al girar la cámara. El movimiento puede verse más fluido, pero el mando puede responder con algo de retraso.",
        "Sincronizza le immagini con lo schermo per evitare strappi quando ruoti la visuale. Il movimento può risultare più fluido, ma i comandi possono rispondere con un lieve ritardo.",
    ),
    ("vsync", "off"): (
        "Demande au jeu d’afficher les images sans attendre l’écran. La manette peut gagner en réactivité, mais des déchirures peuvent apparaître. Le pilote peut ignorer ce choix.",
        "Ask the game to display frames without waiting for the screen to refresh. Controls may feel more responsive, but you may see tearing. The driver can override this choice.",
        "Das Spiel soll Bilder ohne Warten auf den Monitor ausgeben. Eingaben können schneller wirken, aber das Bild kann reißen. Der Treiber kann diese Einstellung ignorieren.",
        "Pide al juego que muestre las imágenes sin esperar al refresco de la pantalla. El mando puede responder antes, pero pueden aparecer cortes. El controlador puede ignorar esta opción.",
        "Chiede al gioco di mostrare le immagini senza attendere lo schermo. I comandi possono rispondere prima, ma l’immagine può presentare strappi. Il driver può ignorare la scelta.",
    ),
    ("fps", "default"): (
        "Laisse Minecraft gérer le compteur de chaque mode. Après un essai, reviens ici pour retrouver ton affichage précédent. Les FPS mesurent le nombre d’images par seconde.",
        "Let Minecraft control the counter in each mode. Choose this again to restore your previous display after a test. FPS is the number of frames drawn each second.",
        "Minecraft steuert die Anzeige je Spielmodus. Wähle diese Option nach einem Test, um zur bisherigen Anzeige zurückzukehren. FPS gibt die Anzahl der Bilder pro Sekunde an.",
        "Minecraft controla el contador en cada modo. Vuelve a esta opción tras una prueba para recuperar tu ajuste anterior. Los FPS indican los fotogramas por segundo.",
        "Minecraft gestisce il contatore per ogni modalità. Dopo una prova, torna qui per ripristinare la visualizzazione precedente. Gli FPS indicano i fotogrammi al secondo.",
    ),
    ("fps", "on"): (
        "Affiche les images par seconde en jeu sans ouvrir F3. En écran partagé, la mesure est commune à tous les joueurs. Compare les réglages au même endroit.",
        "Show frames per second in game without opening F3. In split screen all players share the same frame rate. Compare settings in the same spot.",
        "Zeigt die Bilder pro Sekunde im Spiel ohne F3 an. Bei geteiltem Bildschirm gilt derselbe Wert für alle. Vergleiche die Einstellungen am selben Ort.",
        "Muestra los fotogramas por segundo sin abrir F3. En pantalla dividida, la medida es común a todos los jugadores. Compara los ajustes en el mismo sitio.",
        "Mostra i fotogrammi al secondo senza aprire F3. A schermo condiviso il valore è lo stesso per tutti. Confronta le impostazioni nello stesso punto.",
    ),
    ("fps", "overlay"): (
        "Masque le compteur pendant la partie. Pour vérifier les FPS ponctuellement au clavier, ouvre les informations de débogage avec F3. Avec Omega, plusieurs pressions peuvent être nécessaires.",
        "Hide the counter during play. To check FPS occasionally, open the debug screen with F3 on the keyboard. With Omega you may need to press it several times.",
        "Blendet den Zähler beim Spielen aus. Drücke F3 auf der Tastatur, um die FPS in der Debug-Anzeige zu prüfen. Bei Omega musst du eventuell mehrmals drücken.",
        "Oculta el contador durante la partida. Para consultar los FPS, abre la pantalla de depuración con F3 en el teclado. Con Omega quizá debas pulsar varias veces.",
        "Nasconde il contatore durante la partita. Per controllare gli FPS apri la schermata di debug con F3 sulla tastiera. Con Omega potresti dover premere più volte.",
    ),
    ("engine", "classic"): (
        "Garde le rendu habituel de Couchcraft, sans Iris ni Sodium. Ce choix coupe les shaders et remplace Vulkan par OpenGL. Essaie-le en cas de souci à quatre.",
        "Keep standard Couchcraft rendering without Iris or Sodium. This turns off shaders and switches Vulkan to OpenGL. Try it if four-player mode gives you trouble.",
        "Die gewohnte Couchcraft-Grafik ohne Iris und Sodium. Shader werden ausgeschaltet und Vulkan durch OpenGL ersetzt. Probiere das bei Problemen zu viert.",
        "Usa los gráficos habituales de Couchcraft sin Iris ni Sodium. Desactiva los shaders y cambia Vulkan por OpenGL. Pruébalo si hay problemas con cuatro jugadores.",
        "Usa la grafica originale di Couchcraft senza Iris e Sodium. Disattiva gli shader e sostituisce Vulkan con OpenGL. Provalo se hai problemi in quattro.",
    ),
    ("engine", "omega"): (
        "Sodium optimise l’affichage du terrain et Iris permet d’ajouter des effets de lumière. Tu peux garder les shaders désactivés pour tester la fluidité à quatre.",
        "Sodium optimizes terrain rendering and Iris lets you add lighting effects. You can leave shaders off to see how smoothly the game runs with four players.",
        "Sodium optimiert die Geländedarstellung und Iris ermöglicht Lichteffekte. Lass die Shader zunächst aus, um zu sehen, wie flüssig das Spiel zu viert läuft.",
        "Sodium optimiza el dibujo del terreno e Iris permite añadir efectos de luz. Puedes dejar los shaders desactivados para probar la fluidez con cuatro jugadores.",
        "Sodium ottimizza la visualizzazione del terreno e Iris permette di aggiungere effetti di luce. Puoi lasciare gli shader disattivati per provare la fluidità in quattro.",
    ),
    ("shader", "off"): (
        "Retire les effets de lumière, les ombres et les reflets ajoutés par Complementary. Essaie ce choix pour gagner des FPS à quatre tout en gardant tes textures.",
        "Turn off the lighting, shadows and reflections added by Complementary. Try this for a higher frame rate with four players while keeping your textures.",
        "Schaltet die Beleuchtung, Schatten und Spiegelungen von Complementary aus. Das kann zu viert mehr FPS bringen. Deine Texturen bleiben erhalten.",
        "Quita los efectos de luz, las sombras y los reflejos de Complementary. Prueba esta opción para ganar FPS con cuatro jugadores sin cambiar las texturas.",
        "Rimuove luci, ombre e riflessi aggiunti da Complementary. Prova questa opzione per guadagnare FPS in quattro senza cambiare le texture.",
    ),
    ("shader", "reimagined"): (
        "Garde les nuages cubiques et le style de Minecraft, avec des ombres et des reflets sur l’eau. Active Omega. Rule Zero garde les shaders désactivés.",
        "Keep Minecraft’s blocky clouds and familiar style, with shadows and reflections on water. This enables Omega. Shaders stay off in Rule Zero.",
        "Behält die eckigen Wolken und den Minecraft-Stil bei und ergänzt Schatten und Spiegelungen auf dem Wasser. Aktiviert Omega. In Rule Zero bleiben Shader aus.",
        "Mantiene las nubes cúbicas y el estilo de Minecraft, con sombras y reflejos en el agua. Activa Omega. En Rule Zero los shaders siguen desactivados.",
        "Mantiene le nuvole squadrate e lo stile di Minecraft, con ombre e riflessi sull’acqua. Attiva Omega. In Rule Zero gli shader restano disattivati.",
    ),
    ("shader", "unbound"): (
        "Donne un aspect plus réaliste aux nuages, aux vagues et aux reflets. Active Omega. Si le jeu ralentit, baisse la qualité des shaders. Rule Zero les désactive.",
        "Give clouds, waves and reflections a more realistic look. This enables Omega. Lower shader quality if the game slows down. Rule Zero disables shaders.",
        "Wolken, Wellen und Spiegelungen wirken realistischer. Aktiviert Omega. Senke die Shader-Qualität, wenn das Spiel ruckelt. In Rule Zero bleiben Shader aus.",
        "Da un aspecto más realista a las nubes, las olas y los reflejos. Activa Omega. Si el juego se ralentiza, baja la calidad de los shaders. Rule Zero los desactiva.",
        "Rende più realistici nuvole, onde e riflessi. Attiva Omega. Se il gioco rallenta, riduci la qualità degli shader. Rule Zero li disattiva.",
    ),
    ("night", "natural"): (
        "Retrouve l’éclairage nocturne d’origine de ton shader, y compris tes réglages personnels. Le même choix s’applique à toutes les vues.",
        "Restore your shader’s original night lighting, including any personal settings. All views share this choice.",
        "Stellt die ursprüngliche Nachtbeleuchtung deines Shaders samt eigenen Einstellungen wieder her. Die Auswahl gilt für alle Ansichten.",
        "Recupera la iluminación nocturna original del shader, incluidos tus ajustes personales. La opción se aplica a todas las vistas.",
        "Ripristina l’illuminazione notturna originale dello shader, incluse le tue impostazioni. La scelta vale per tutte le visuali.",
    ),
    ("night", "soft"): (
        "Éclaircis un peu le paysage pour mieux distinguer les silhouettes tout en gardant une nuit sombre.",
        "Brighten the landscape a little so silhouettes are easier to see while the night stays dark.",
        "Hellt die Landschaft leicht auf. Umrisse sind besser zu erkennen und die Nacht bleibt dunkel.",
        "Aclara un poco el paisaje para distinguir mejor las siluetas sin perder la oscuridad de la noche.",
        "Illumina leggermente il paesaggio per distinguere meglio i contorni mantenendo la notte buia.",
    ),
    ("night", "bright"): (
        "Essaie ce niveau en écran partagé pour repérer les autres joueurs la nuit. Il s’applique à toutes les vues sans changer le gamma du jeu.",
        "Try this in split screen to spot other players at night. It applies to all views without changing the game’s gamma.",
        "Probiere diese Stufe im Splitscreen, um andere Spieler nachts besser zu sehen. Sie gilt für alle Ansichten und lässt den Gammawert des Spiels unverändert.",
        "Prueba este nivel a pantalla dividida para ver mejor a los demás jugadores de noche. Se aplica a todas las vistas sin cambiar el gamma del juego.",
        "Prova questo livello a schermo condiviso per vedere meglio gli altri giocatori di notte. Vale per tutte le visuali senza cambiare la gamma del gioco.",
    ),
    ("night", "very_bright"): (
        "Éclaircis la nuit au maximum si les joueurs restent difficiles à voir dehors. Dans une grotte, une torche reste utile.",
        "Use the brightest night setting if players are still hard to see outdoors. A torch is still useful in caves.",
        "Wähle die hellste Nachtstufe, wenn du andere Spieler draußen noch schlecht erkennst. In Höhlen hilft weiterhin eine Fackel.",
        "Elige el brillo nocturno máximo si aún cuesta ver a los jugadores al aire libre. En las cuevas sigue siendo útil una antorcha.",
        "Scegli la luminosità notturna massima se gli altri giocatori sono ancora poco visibili all’aperto. Nelle grotte resta utile una torcia.",
    ),
    ("dof", "off"): (
        "Désactive le flou de profondeur à toutes les distances. Les autres effets du shader restent actifs.",
        "Turn off depth-of-field blur at all distances. The other shader effects stay on.",
        "Schaltet die Tiefenunschärfe in allen Entfernungen aus. Die anderen Shader-Effekte bleiben aktiv.",
        "Desactiva el desenfoque por profundidad a cualquier distancia. Los demás efectos del shader siguen activos.",
        "Disattiva la sfocatura di profondità a tutte le distanze. Gli altri effetti dello shader restano attivi.",
    ),
    ("dof", "light"): (
        "La mise au point suit ton viseur. Le flou devant et derrière la cible passe à 20 % de l’intensité du mode Cinématique.",
        "Focus follows your crosshair. Blur in front of and behind the target drops to 20% of the Cinematic setting.",
        "Der Fokus folgt deinem Fadenkreuz. Die Unschärfe vor und hinter dem Ziel sinkt auf 20 % der Stärke des Modus „Filmisch“.",
        "El enfoque sigue la mira. El desenfoque delante y detrás del objetivo se reduce al 20 % de la intensidad de la opción Cinematográfica.",
        "La messa a fuoco segue il mirino. La sfocatura davanti e dietro al bersaglio scende al 20% dell’intensità dell’opzione Cinematografica.",
    ),
    ("dof", "foreground"): (
        "Chaque vue mesure la distance en neuf points autour du viseur. La mise au point suit le décor en douceur. Les cinq premiers blocs restent nets et le flou au loin reste léger.",
        "Each view samples nine points around the crosshair. Focus shifts smoothly with the scene. The first five blocks stay sharp and distant blur stays subtle.",
        "Jede Ansicht misst die Entfernung an neun Punkten um das Fadenkreuz. Der Fokus folgt der Szene sanft. Die ersten fünf Blöcke bleiben scharf, die Ferne wird leicht unscharf.",
        "Cada vista mide la distancia en nueve puntos alrededor de la mira. El enfoque cambia suavemente. Los primeros cinco bloques se ven nítidos y el fondo se desenfoca ligeramente.",
        "Ogni visuale misura la distanza in nove punti attorno al mirino. Il fuoco si sposta gradualmente. I primi cinque blocchi restano nitidi e lo sfondo si sfoca leggermente.",
    ),
    ("dof", "cinematic"): (
        "Retrouve le rendu d’origine de Derivative. La mise au point suit ton viseur et le flou s’applique devant et derrière la cible. Ton arme peut aussi devenir floue.",
        "Use Derivative’s original autofocus. Objects in front of and behind your target blur as you aim. Your weapon can blur too.",
        "Der ursprüngliche Autofokus von Derivative folgt deinem Fadenkreuz. Objekte vor und hinter dem Ziel werden unscharf. Das kann auch deine Waffe betreffen.",
        "Recupera el enfoque automático original de Derivative. Se difuminan los objetos delante y detrás del objetivo. El arma también puede verse borrosa.",
        "Ripristina la messa a fuoco automatica originale di Derivative. Gli oggetti davanti e dietro al bersaglio si sfocano. Anche l’arma può apparire sfocata.",
    ),
    ("quality", "low"): (
        "Les ombres sont moins détaillées et portent jusqu’à 96 blocs. Essaie ce niveau à quatre si les FPS chutent.",
        "Shadows are less detailed and reach up to 96 blocks. Try this with four players if your frame rate drops.",
        "Schatten sind gröber und reichen bis zu 96 Blöcke weit. Probiere diese Stufe, wenn die FPS zu viert sinken.",
        "Las sombras tienen menos detalle y llegan hasta 96 bloques. Prueba este nivel si bajan los FPS al jugar entre cuatro.",
        "Le ombre sono meno dettagliate e arrivano fino a 96 blocchi. Prova questo livello se gli FPS calano in quattro.",
    ),
    ("quality", "medium"): (
        "Les ombres portent jusqu’à 128 blocs et les contours sont plus lisses. Bon point de départ à quatre.",
        "Shadows reach up to 128 blocks and edges look smoother. A good starting point for four players.",
        "Schatten reichen bis zu 128 Blöcke weit und Kanten wirken glatter. Ein guter Einstieg zu viert.",
        "Las sombras llegan hasta 128 bloques y los bordes se suavizan. Un buen punto de partida para cuatro jugadores.",
        "Le ombre arrivano fino a 128 blocchi e i bordi sono più lisci. Un buon punto di partenza in quattro.",
    ),
    ("quality", "high"): (
        "Les ombres portent jusqu’à 192 blocs. Les créatures projettent une ombre et les reflets sur les blocs gagnent en détail.",
        "Shadows reach up to 192 blocks. Mobs cast shadows and reflections on blocks look more detailed.",
        "Schatten reichen bis zu 192 Blöcke weit. Kreaturen werfen Schatten und Spiegelungen auf Blöcken zeigen mehr Details.",
        "Las sombras llegan hasta 192 bloques. Las criaturas proyectan sombras y los reflejos en los bloques ganan detalle.",
        "Le ombre arrivano fino a 192 blocchi. Le creature proiettano ombre e i riflessi sui blocchi sono più dettagliati.",
    ),
    ("quality", "ultra"): (
        "Ajoute des lumières colorées, des flaques de pluie et des ombres jusqu’à 224 blocs. C’est le niveau le plus exigeant à quatre.",
        "Adds colored lighting, rain puddles and shadows up to 224 blocks away. This is the most demanding setting for four players.",
        "Fügt farbiges Licht, Regenpfützen und Schatten bis zu 224 Blöcke weit hinzu. Diese Stufe belastet die Grafikkarte zu viert am stärksten.",
        "Añade luces de colores, charcos de lluvia y sombras hasta 224 bloques. Es el nivel más exigente para cuatro jugadores.",
        "Aggiunge luci colorate, pozzanghere e ombre fino a 224 blocchi. È il livello più impegnativo in quattro.",
    ),
    ("texture", "patrix"): (
        "Pack d’origine des deux profils réalistes. Retrouve les blocs, les animaux et les créatures de Patrix.",
        "Original pack for both realistic presets. Restores Patrix blocks, animals and mobs.",
        "Standardpaket beider realistischer Profile. Stellt Blöcke, Tiere und Kreaturen von Patrix wieder her.",
        "Pack original de ambos perfiles realistas. Recupera los bloques, animales y criaturas de Patrix.",
        "Pacchetto originale dei due profili realistici. Ripristina blocchi, animali e creature di Patrix.",
    ),
    ("texture", "default"): (
        "Reprend tes packs personnels dans Minecraft classique et les textures d’origine dans les autres modes.",
        "Use your own resource packs in Classic Minecraft and the original textures in other modes.",
        "Nutzt in klassischem Minecraft deine eigenen Pakete und in anderen Modi die Originaltexturen.",
        "Usa tus packs personales en Minecraft clásico y las texturas originales en los demás modos.",
        "Usa i tuoi pacchetti in Minecraft classico e le texture originali nelle altre modalità.",
    ),
    ("texture", "vanilla"): (
        "Affiche les textures d’origine de Minecraft. Tes packs personnels restent sur le disque.",
        "Show Minecraft’s original textures. Your own packs stay on disk.",
        "Zeigt die Originaltexturen von Minecraft. Deine eigenen Pakete bleiben gespeichert.",
        "Muestra las texturas originales de Minecraft. Tus packs personales siguen en el disco.",
        "Mostra le texture originali di Minecraft. I tuoi pacchetti restano sul disco.",
    ),
    ("texture", "faithful"): (
        "Passe de 16 à 32 pixels par côté de bloc. Le bois et la pierre gagnent en détail sans changer de style.",
        "Increases each block face from 16 to 32 pixels per side. Wood and stone look sharper in the same style.",
        "Erhöht die Auflösung von 16 auf 32 Pixel pro Blockkante. Holz und Stein wirken im vertrauten Stil detailreicher.",
        "Pasa de 16 a 32 píxeles por lado del bloque. La madera y la piedra ganan detalle sin cambiar de estilo.",
        "Passa da 16 a 32 pixel per lato del blocco. Legno e pietra hanno più dettagli nello stile originale.",
    ),
    ("texture", "staytrue"): (
        "Varie les motifs du bois, des feuilles et des plantes en gardant la résolution d’origine de 16 × 16 pixels.",
        "Adds variety to wood, leaves and plants at the original 16 × 16 pixel resolution.",
        "Bringt mehr Abwechslung in Holz, Laub und Pflanzen bei der ursprünglichen Auflösung von 16 × 16 Pixeln.",
        "Varía los diseños de la madera, las hojas y las plantas con la resolución original de 16 × 16 píxeles.",
        "Varia i motivi di legno, foglie e piante mantenendo la risoluzione originale di 16 × 16 pixel.",
    ),
    ("texture", "faithful64"): (
        "Garde le style de Minecraft avec des détails plus fins. Essaie ce pack en premier à quatre.",
        "Keep the Minecraft look with finer details. Try this pack first with four players.",
        "Behält den Minecraft-Stil mit feineren Details bei. Teste zu viert zuerst dieses Paket.",
        "Conserva el estilo de Minecraft con detalles más finos. Si sois cuatro, prueba primero este pack.",
        "Mantiene lo stile di Minecraft con dettagli più fini. In quattro, prova prima questo pacchetto.",
    ),
    ("texture", "optimum"): (
        "Donne un aspect réaliste aux blocs. Certains effets avancés nécessitent des mods non inclus.",
        "Gives blocks a realistic look. Some advanced effects require extra mods that are not included.",
        "Lässt Blöcke realistischer wirken. Einige Effekte erfordern zusätzliche, nicht enthaltene Mods.",
        "Da un aspecto realista a los bloques. Algunos efectos avanzados requieren mods adicionales no incluidos.",
        "Rende i blocchi più realistici. Alcuni effetti avanzati richiedono mod aggiuntive non incluse.",
    ),
    ("texture", "rotrblocks"): (
        "Feuillage 2D, plus léger à quatre. Confirme les conditions de l’auteur avant l’installation.",
        "2D foliage is lighter for four players. Accept the author’s terms before installing.",
        "2D-Laub braucht zu viert weniger Leistung. Bestätige vor der Installation die Bedingungen des Autors.",
        "El follaje 2D consume menos recursos. Acepta las condiciones del autor antes de instalarlo.",
        "Il fogliame 2D è più leggero in quattro. Accetta le condizioni dell’autore prima dell’installazione.",
    ),
    ("texture", "rotrblocks3d"): (
        "Le feuillage 3D donne du volume aux arbres. Si le jeu ralentit en forêt, choisis la variante 2D.",
        "3D foliage gives trees more volume. Switch to 2D if the game slows down in forests.",
        "3D-Laub gibt Bäumen mehr Volumen. Wenn das Spiel im Wald ruckelt, wähle die 2D-Variante.",
        "El follaje 3D da volumen a los árboles. Si el juego se ralentiza en el bosque, elige la versión 2D.",
        "Il fogliame 3D dà volume agli alberi. Se il gioco rallenta nei boschi, scegli la variante 2D.",
    ),
    ("texture", "modernarch"): (
        "Donne un aspect réaliste aux constructions modernes. À quatre, surveille les FPS.",
        "Gives modern builds a realistic finish. Check your FPS with four players.",
        "Lässt moderne Bauten realistischer wirken. Achte zu viert auf die FPS.",
        "Da un acabado realista a las construcciones modernas. Si sois cuatro, vigila los FPS.",
        "Dà un aspetto realistico agli edifici moderni. In quattro, tieni d’occhio gli FPS.",
    ),
    ("distance", "default"): (
        "Chaque mode reprend sa distance d’affichage dans Minecraft. Un chunk fait 16 blocs de côté. Ce réglage ne change pas la distance de simulation.",
        "Each mode uses its own Minecraft render distance. A chunk is 16 blocks wide. Simulation distance stays the same.",
        "Jeder Modus nutzt seine eigene Sichtweite aus Minecraft. Ein Chunk ist 16 Blöcke breit. Die Simulationsdistanz bleibt gleich.",
        "Cada modo usa su propia distancia de renderizado de Minecraft. Un chunk mide 16 bloques de lado. La distancia de simulación no cambia.",
        "Ogni modalità usa la propria distanza di visualizzazione di Minecraft. Un chunk è largo 16 blocchi. La distanza di simulazione resta invariata.",
    ),
    ("distance", "8"): (
        "Affiche environ 128 blocs autour de chaque joueur. C’est la vue la plus courte du menu. Essaie-la à quatre si l’image saccade.",
        "Show about 128 blocks around each player. This is the shortest distance in the menu. Try it if the game stutters with four players.",
        "Zeigt etwa 128 Blöcke um jeden Spieler. Das ist die kürzeste Sichtweite im Menü. Probiere sie bei Rucklern zu viert.",
        "Muestra unos 128 bloques alrededor de cada jugador. Es la distancia más corta del menú. Pruébala si hay tirones al jugar entre cuatro.",
        "Mostra circa 128 blocchi intorno a ciascun giocatore. È la distanza più breve del menu. Provala se il gioco scatta in quattro.",
    ),
    ("distance", "12"): (
        "Affiche environ 192 blocs autour de chaque joueur. Commence ici à quatre pour voir les villages voisins sans trop charger la carte graphique.",
        "Show about 192 blocks around each player. Start here with four players to spot nearby villages while keeping the graphics load moderate.",
        "Zeigt etwa 192 Blöcke um jeden Spieler. Starte zu viert mit dieser Sichtweite, um nahe Dörfer bei mäßiger Grafiklast zu erkennen.",
        "Muestra unos 192 bloques alrededor de cada jugador. Empieza aquí con cuatro jugadores para ver aldeas cercanas con una carga gráfica moderada.",
        "Mostra circa 192 blocchi intorno a ciascun giocatore. In quattro, inizia da qui per vedere i villaggi vicini con un carico grafico moderato.",
    ),
    ("distance", "16"): (
        "Affiche environ 256 blocs autour de chaque joueur. Tu vois plus loin en exploration. Si les FPS chutent à quatre, repasse à 12 chunks.",
        "Show about 256 blocks around each player. See farther when exploring. Go back to 12 chunks if FPS drop with four players.",
        "Zeigt etwa 256 Blöcke um jeden Spieler. So siehst du beim Erkunden weiter. Sinken die FPS zu viert, gehe auf 12 Chunks zurück.",
        "Muestra unos 256 bloques alrededor de cada jugador. Verás más lejos al explorar. Si bajan los FPS con cuatro jugadores, vuelve a 12 chunks.",
        "Mostra circa 256 blocchi intorno a ciascun giocatore. Vedi più lontano durante l’esplorazione. Se gli FPS calano in quattro, torna a 12 chunk.",
    ),
    ("distance", "24"): (
        "Affiche environ 384 blocs autour de chaque joueur. Pratique pour repérer les montagnes au loin. Les quatre vues demandent davantage de mémoire.",
        "Show about 384 blocks around each player. Useful for spotting distant mountains. Four views need more memory at this distance.",
        "Zeigt etwa 384 Blöcke um jeden Spieler. Gut für den Blick auf ferne Berge. Vier Ansichten brauchen bei dieser Sichtweite mehr Speicher.",
        "Muestra unos 384 bloques alrededor de cada jugador. Útil para divisar montañas lejanas. Las cuatro vistas necesitan más memoria a esta distancia.",
        "Mostra circa 384 blocchi intorno a ciascun giocatore. Utile per scorgere montagne lontane. Le quattro visuali richiedono più memoria a questa distanza.",
    ),
    ("distance", "32"): (
        "Affiche environ 512 blocs autour de chaque joueur. C’est le panorama le plus large du menu et le plus lourd à quatre. En réseau, le serveur peut limiter la vue.",
        "Show about 512 blocks around each player. This is the widest view in the menu and the most demanding with four players. Servers may limit it.",
        "Zeigt etwa 512 Blöcke um jeden Spieler. Das ist die größte und zu viert aufwendigste Sichtweite im Menü. Server können die Sichtweite begrenzen.",
        "Muestra unos 512 bloques alrededor de cada jugador. Es la vista más amplia del menú y la más exigente con cuatro jugadores. El servidor puede limitarla.",
        "Mostra circa 512 blocchi intorno a ciascun giocatore. È la visuale più ampia del menu e la più impegnativa in quattro. Il server può limitarla.",
    ),
    ("backend", "default"): (
        "Laisse Minecraft utiliser sa préférence pour communiquer avec la carte graphique. Si le jeu affiche un écran noir, essaie OpenGL.",
        "Let Minecraft use its preferred way to communicate with your graphics card. Try OpenGL if the screen goes black.",
        "Minecraft nutzt seine bevorzugte Schnittstelle zur Grafikkarte. Probiere bei einem schwarzen Bildschirm OpenGL.",
        "Deja que Minecraft use su método preferido para comunicarse con la tarjeta gráfica. Si la pantalla se queda en negro, prueba OpenGL.",
        "Lascia che Minecraft usi il proprio metodo per comunicare con la scheda video. Se lo schermo diventa nero, prova OpenGL.",
    ),
    ("backend", "opengl"): (
        "Demande à Minecraft d’utiliser OpenGL pour dessiner l’image. Essaie cette option en premier à quatre ou si Vulkan provoque des défauts d’affichage.",
        "Ask Minecraft to draw the scene using OpenGL. Try this first with four players or if Vulkan causes visual glitches.",
        "Fordert OpenGL für die Bildausgabe an. Probiere diese Option zuerst zu viert oder wenn Vulkan Grafikfehler verursacht.",
        "Pide a Minecraft que dibuje la imagen con OpenGL. Prueba esta opción primero con cuatro jugadores o si Vulkan produce fallos gráficos.",
        "Chiede a Minecraft di disegnare la scena con OpenGL. Provalo per primo in quattro o se Vulkan causa difetti grafici.",
    ),
    ("backend", "vulkan"): (
        "Active Omega et demande à Minecraft d’utiliser Vulkan. Le résultat dépend du pilote graphique. Compare les FPS avec OpenGL au même endroit et avec le même nombre de joueurs.",
        "Enable Omega and ask Minecraft to use Vulkan. Results depend on the graphics driver. Compare FPS with OpenGL in the same spot with the same number of players.",
        "Aktiviert Omega und fordert Vulkan an. Das Ergebnis hängt vom Grafiktreiber ab. Vergleiche die FPS mit OpenGL am selben Ort mit derselben Spielerzahl.",
        "Activa Omega y pide a Minecraft que use Vulkan. El resultado depende del controlador gráfico. Compara los FPS con OpenGL en el mismo sitio con el mismo número de jugadores.",
        "Attiva Omega e chiede a Minecraft di usare Vulkan. Il risultato dipende dal driver video. Confronta gli FPS con OpenGL nello stesso punto e con lo stesso numero di giocatori.",
    ),
}

_SANS_SHADER = (
    "Ce choix prendra effet si tu actives les shaders.",
    "This takes effect when you turn shaders on.",
    "Wirkt erst, wenn du Shader einschaltest.",
    "Se aplica al activar los shaders.",
    "Ha effetto quando attivi gli shader.",
)
_CARTES = (
    "Anaglyph, Tales of Silta, Rule Zero et City of the Dead gardent leurs propres textures.",
    "Anaglyph, Tales of Silta, Rule Zero and City of the Dead keep their own textures.",
    "Anaglyph, Tales of Silta, Rule Zero und City of the Dead behalten ihre Texturen.",
    "Anaglyph, Tales of Silta, Rule Zero y City of the Dead conservan sus texturas.",
    "Anaglyph, Tales of Silta, Rule Zero e City of the Dead mantengono le proprie texture.",
)
_CREATURES = (
    "Choisis les créatures sur la ligne suivante.",
    "Choose your mobs on the next line.",
    "Wähle die Kreaturen in der nächsten Zeile.",
    "Elige las criaturas en la siguiente línea.",
    "Scegli le creature nella riga successiva.",
)


def explication(champ, valeurs, code="fr"):
    """Retourner le conseil du choix affiché ou laisser le menu utiliser son aide habituelle."""
    if champ == "texture":
        champ = realisme.texture_field(valeurs)
    pack_realiste = champ in realisme.TEXTURE_FIELDS.values()
    valeur = valeurs.get(champ)
    if champ in graphismes.PLAYER_EFFECTS and valeur is not None:
        valeur = "on" if "1" in graphismes.effect_mask(valeur) else "off"
    textes = _AIDE.get(("texture" if pack_realiste else champ, valeur))
    if not textes:
        return ""
    index = _LANGUES.index(code) if code in _LANGUES else 0
    texte = textes[index]
    if champ == "quality" and valeurs.get("shader", "off") == "off":
        return texte + " " + _SANS_SHADER[index]
    if champ == "texture":
        return texte + " " + _CARTES[index]
    if pack_realiste and valeurs[champ] != "patrix":
        return texte + " " + _CREATURES[index]
    return texte
