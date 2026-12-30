"""Guide hors ligne. Les versions et contraintes de chaque fiche suivent le catalogue."""
import re
import survie
from catalogue import CARDS, MC
from guide_contenus import DETAILS


INSTALL = ("curl -fsSL https://raw.githubusercontent.com/Thomson67/"
           "minecraft-couchcraft-batocera/main/install.sh | bash")
SYSTEM = "/userdata/system/minecraft-couchcraft"
FILES = "/userdata/saves/minecraft"
TEXTURES_HD = ("Textures des profils réalistes", "Dans Profil graphique, choisis Réaliste ou Ultra réaliste. "
               "Sur la ligne Textures, garde Patrix 32x par défaut ou essaie rotrBLOCKS 128x pour la végétation, "
               "Optimum Realism 64x pour les blocs ou ModernArch 128x pour les constructions modernes. "
               "Valide avec A / croix ou Entrée. Chaque profil mémorise son propre pack.")
PATRIX_MOBS = ("Créatures de Patrix", "Avec Réaliste ou Ultra réaliste, choisis un autre pack que Patrix pour afficher cette ligne sous Textures. "
               "« Oui » donne la priorité aux modèles, textures et variantes de créatures disponibles dans Patrix. Le lanceur les prépare localement sans changer tes blocs ni les ZIP. "
               "« Non » garde les créatures du pack choisi ou du jeu. Ce choix vaut pour les deux profils. Patrix complet inclut déjà ses créatures.")
ROTRBLOCKS = ("Feuillage de rotrBLOCKS", "Dans Textures, choisis rotrBLOCKS 128x · 2D pour un feuillage léger "
              "ou rotrBLOCKS 128x · 3D pour plus de volume. La 3D est plus exigeante. Pour cette variante, "
              "privilégie Couchcraft Omega Iris. Confirme les conditions de l’auteur avant l’installation "
              "pour un usage personnel. Le lanceur télécharge uniquement la variante validée.")


def page(key, title, group, *sections):
    return {"id": key, "title": title, "category": group, "sections": sections}


def basics(base):
    return [
        page("classic", "Installer Minecraft", "Premiers pas",
             ("1   Ouvre le jeu classique",
              "Ouvre Ports → Minecraft. Au premier lancement, le mode actif est Minecraft classique. "
              "Pour commencer, reviens à l’accueil avec B / rond ou Échap, puis valide JOUER avec A / croix ou Entrée."),
             ("2   Laisse le lanceur préparer le jeu",
              f"Prévois Internet pour l’installation. Le port fournit Java 25 et prépare Minecraft Java {MC} et Fabric "
              "avec le profil choisi. Si CLauncher s’ouvre, garde ces versions puis appuie sur Start / Options ou Play."),
             ("3   Commence une partie",
              "Choisis Solo, puis crée un monde. Pour jouer à deux, attends de voir ton personnage dans le monde "
              "avant d’appuyer sur Start / Options avec la seconde manette. Pour une aventure guidée à deux, essaie Anaglyph."),
             ("Sur une autre Batocera", "La rubrique Installer le port donne la commande à utiliser sur un autre PC.")),
        page("menu", "Menu principal", "Premiers pas",
             ("JOUER", "Lance le mode actif avec A / croix, Entrée ou Start / Options. "
              "À l’ouverture, JOUER est sélectionné. Aucun monde ni salon ne s’ouvre automatiquement."),
             ("MODE DE JEU", "Parcours les fiches avec Haut et Bas. Si la fiche indique « À installer », appuie sur A / croix "
              "ou Entrée et attends la fin de l’installation. Sur une fiche prête, A / croix ou Entrée sélectionne le mode "
              "et te ramène sur JOUER. Start / Options lance la fiche directement. B / rond ou Échap garde le mode précédent."),
             ("ONLINE", "Choisis Online Microsoft pour rejoindre un serveur Minecraft Java ou Online VoxLink pour partager "
              "un monde entre amis. X / carré ouvre les comptes. Le profil local reste disponible pour les salons qui l’acceptent."),
             ("PARAMÈTRES", "Dans Comptes, choisis Profil local ou Compte Microsoft. Choisis la langue du menu et du jeu. "
              "Ouvre Lancement et graphismes pour régler le démarrage et le rendu de tous les modes. "
              "Dans Skins, choisis une tenue par pseudo pour tous les modes. Ouvre Réseau pour héberger ou rejoindre une partie en LAN."),
             ("AIDE", "Les icônes de manette indiquent les commandes disponibles comme dans Mode de jeu. "
              "Haut et Bas changent de rubrique. Gauche et Droite font défiler le texte. "
              "Dans Mode de jeu, Gauche ou F3 ouvre le guide de la fiche affichée."),
             ("Dernier mode joué", "Le lanceur retrouve le dernier mode lancé sur ce PC, y compris ta combinaison d’activités dans Survie à la carte. "
              "Parcourir les fiches ou en sélectionner une sans jouer ne change pas le mode mémorisé. "
              "Si ce mode n’est plus jouable, le lanceur revient à Minecraft classique."),
             ("Personnaliser l’accueil", "Dans Paramètres, Musique du menu et Fond animé sont activés par défaut. "
              "Sur chaque ligne, valide ou appuie sur Gauche ou Droite pour changer le réglage. "
              "Le fond animé fait défiler le jour, la nuit et les saisons, avec des reflets sur l’eau et de la fumée."),
             ("Musique du menu", f"Le lecteur mpv utilise les pistes du menu déjà installées avec Minecraft {MC}. "
              f"Tes fichiers .ogg dans {FILES}/catalogue/musique/ ont priorité. "
              "Le lecteur ne télécharge aucune musique. Sans mpv ou sans piste locale, le menu reste silencieux."),
             ("Retour et sortie", "B / rond ou Échap remonte d’un écran. À l’accueil, cette commande quitte le lanceur.")),
        page("accounts", "Comptes", "Premiers pas",
             ("Quel profil choisir ?", "Dans Paramètres → Comptes, Profil local utilise par défaut ton pseudo CLauncher. "
              "Pour Online Microsoft ou un salon VoxLink qui vérifie les sessions, choisis Compte Microsoft. "
              "Il te faut un compte avec accès à Minecraft Java Edition et un profil Java."),
             ("1   Choisis ton mode",
              "Dans MODE DE JEU, installe la fiche si nécessaire et sélectionne-la. Tu peux te connecter à Microsoft "
              "dès la première partie."),
             ("2   Choisis la durée de connexion", "Dans Paramètres → Comptes, choisis Compte Microsoft puis Mémorisation avant de demander le QR code. "
              "Valide une durée avec A / croix ou Entrée. Après connexion, change ce choix dans Paramètres → Comptes → Mémorisation."),
             ("Cette fois", "C’est le choix par défaut. La connexion vaut pour cette ouverture du lanceur et la partie lancée. "
              "Garde ce réglage sur un PC partagé."),
             ("Jusqu’au redémarrage", "Toute personne qui ouvre le lanceur sur ce PC peut utiliser ton compte jusqu’au prochain redémarrage de Batocera."),
             ("Sur ce PC", "Valide « Mémoriser sur ce PC » uniquement sur ton ordinateur personnel. "
              "Même après un redémarrage, toute personne qui utilise ce PC pourra jouer avec ton compte."),
             ("3   Connecte ton compte", "Valide Connexion par QR code. Scanne le QR code ou ouvre l’adresse affichée. "
              "Sur la page Microsoft, saisis le code affiché à côté et confirme. Utilise seulement un code demandé par toi sur ce PC. Garde-le secret."),
             ("4   Vérifie le récapitulatif", "Après l’accord Microsoft, le lanceur remplace le QR code par les vérifications Xbox, Minecraft, accès Java et profil. "
              "Vérifie ton pseudo Java, l’état de la connexion et la durée retenue. Continuer te ramène aux paramètres ou à ONLINE."),
             ("Si la connexion échoue", "L’étape et le motif restent affichés. Si l’accès Java n’est pas confirmé, vérifie que le même compte ouvre Minecraft Java Edition "
              "dans le lanceur officiel. Choisis Réessayer ou Retour. Ne partage jamais de QR code, code de connexion ou jeton."),
             ("Compte mémorisé", "À la réouverture, le lanceur affiche le pseudo mémorisé. Il vérifie la session au lancement du jeu. "
              "Si Microsoft le demande, reconnecte-toi par QR code."),
             ("Ton pseudo et ton inventaire", "Ton pseudo Java remplace le pseudo invité en LAN et dans VoxLink. "
              "Si ton inventaire a changé dans un monde, reprends le profil utilisé lors de ta première visite."),
             ("Déconnecter et oublier", "Revenir au profil local garde la connexion. Pour l’effacer de ce PC, ouvre Paramètres → Comptes, "
              "choisis Déconnecter et oublier puis confirme."),
             ("Qui peut rejoindre mon salon ?", "Ton choix de compte ne change pas les règles du salon. L’hôte choisit à chaque création "
              "si les invités doivent avoir une session vérifiée. Consulte Online VoxLink.")),
        page("language", "Changer de langue", "Premiers pas",
             ("Choisir la langue", "À l’accueil, ouvre Paramètres → Langue avec A / croix ou Entrée. "
              "Avec Haut et Bas, choisis le français (par défaut), l’anglais, l’allemand, l’espagnol ou l’italien. "
              "Valide à nouveau pour enregistrer. B / rond ou Échap annule."),
             ("Quand le changement s’applique", "Le menu et l’aide changent de langue immédiatement. "
              "Minecraft reprend ton choix dans tous les modes au prochain lancement."),
             ("Langue des aventures", "Les dialogues et les objectifs des cartes restent dans leur langue d’origine. "
              "Consulte la ligne Langues de la fiche avant de commencer. L’écran de version de CLauncher 1.0.3 "
              "reste en anglais car il propose uniquement l’anglais et le russe.")),
        page("launch", "Lancement direct et sortie", "Premiers pas",
             ("Passer l’écran de version", "À l’accueil, ouvre Paramètres → Lancement et graphismes ou utilise L3, R3 ou F6. "
              "Sur la première ligne, choisis Lancement direct → Oui avec Droite. Valide avec A / croix ou Entrée. "
              "Choisis ensuite JOUER à l’accueil. Le menu principal reste accessible à chaque démarrage."),
             ("Première partie sur une fiche",
              "Le lanceur réutilise les fichiers compatibles de Minecraft classique ou d’un autre mode. Il télécharge "
              f"et vérifie les fichiers manquants de Minecraft {MC} et de Fabric. Prévois Internet pour cette étape."),
             ("Changer ton pseudo local ou la mémoire",
              "Pour ouvrir CLauncher avec JOUER en profil local, règle Lancement direct sur Non et valide avec "
              "A / croix. Ce choix vaut pour tous les modes. Avec Microsoft, en invité LAN et dans ONLINE, le lancement "
              "reste direct."),
             ("Revenir dans Ports", "Sauvegarde et quitte le monde pour revenir au menu de Minecraft. Choisis ensuite "
              "Quitter le jeu. CLauncher se ferme automatiquement après la sortie normale du jeu. "
              "Hotkey + Start / Options reste disponible pour fermer la session."),
             ("Si « Sauvegarde du monde » reste affiché", "Patiente sans répéter Hotkey + Start. En solo ou si tu héberges la partie, "
              "le diagnostic est automatique. Si le jeu reste bloqué après la fermeture du monde, le lanceur crée et vérifie "
              "une copie de secours avant de forcer la sortie en dernier recours. Au moindre doute, il laisse le jeu ouvert. "
              "La rubrique Résoudre un problème indique où trouver le rapport.")),
        page("survie", "Survie à la carte", "Premiers pas",
             ("1   Choisis tes activités", "À l’accueil, ouvre Mode de jeu → Survie à la carte. "
              "Commence avec Cuisine et potager et Donjons et tavernes, déjà cochés. Haut et bas déplacent la sélection. "
              "A / croix ou Entrée coche ou décoche chaque activité."),
             ("2   Prépare ta partie", "Start / Options ou le bouton en bas de la liste installe les mods ensemble et ouvre la fiche. "
              "Appuie sur A / croix pour choisir cette fiche puis valide JOUER. Si CLauncher s’ouvre, appuie sur Start / Options. "
              "Dans Solo, crée un monde en survie. Une fois J1 dans le monde, les invités rejoignent avec Start / Options."),
             ("3   Reprends ton monde", "Choisis directement la fiche préparée ou coche les mêmes activités dans le menu. "
              "Une seule activité retrouve la fiche d’origine du mod. Les choix différents ont des sauvegardes séparées. "
              "En LAN, coche les mêmes activités sur les deux PC."),
             ("Pourquoi choisir avant de jouer ?", "Fabric charge les mods au lancement. Retirer un mod qui ajoute des blocs ou "
              "du terrain peut endommager un monde. Quitte le jeu et reviens au catalogue pour changer la sélection. "
              "Les skins et les graphismes peuvent changer sans créer une autre sauvegarde.")),
        page("filtres", "Combien de joueurs ?", "Premiers pas",
             ("Filtrer les fiches", "Dans Mode de jeu, utilise F4, Tab ou Hotkey + Select pour changer de filtre. "
              "Si Select est la Hotkey, utilise Hotkey + R1. Tu peux aussi cliquer directement sur un filtre. "
              "Tous montre les fiches prêtes à jouer ou à installer. Imports regroupe BetterEnd et Rule Zero."),
             ("Campagnes à 4", "Ce filtre affiche les récits prévus ou envisagés pour quatre joueurs locaux. "
              "Les lettres de minuit et La boussole des brumes attendent quatre participants. "
              "Le phare de Brume et La fête du moulin proposent des objectifs individuels à réaliser ensemble."),
             ("Comprendre les indications", "Le nombre vise un seul écran. Le filtre ne connecte aucune manette. "
              "« À confirmer » signifie que le split de ce profil reste à essayer en jeu. Les essais de Couchcraft "
              "par son auteur concernent le jeu de base. La rubrique de chaque aventure explique les vérifications disponibles."),
             ("Pour la famille", "Les durées précédées de ≈ sont des estimations. La difficulté et les conseils familiaux "
              "sont indicatifs. Lis les avertissements concernant les flashs, les combats et la langue avant de choisir.")),
        page("controls", "Manette et clavier", "Commandes",
             ("Icônes de manette", "Le lanceur affiche les boutons Sony ou Xbox de la dernière manette utilisée. "
              "Une manette détectée en XInput affiche les boutons Xbox."),
             ("Dans le lanceur", "Haut et Bas déplacent la sélection. A / croix ou Entrée valide. B / rond ou Échap revient "
              "en arrière. Depuis l’accueil ou Paramètres, L1 / LB ou F1 ouvre les skins, L3 / R3 ou F6 ouvre "
              "Lancement et graphismes. Dans Mode de jeu, Droite fait défiler le texte et Gauche ou F3 ouvre le guide de la fiche."),
             ("Dans CLauncher", "Déplace le pointeur avec le stick gauche ou la croix directionnelle. "
              "A sur Xbox ou croix sur PlayStation clique. Start / Options ou F8 déclenche Play."),
             ("Écrire avec J1", "Clique dans le champ de texte. Hotkey + Select ouvre le clavier virtuel. "
              "Si Select est aussi ta Hotkey, utilise Hotkey + R1. Les invités ont le clavier de Couchcraft."),
             ("Sur le clavier virtuel", "Déplace-toi avec le stick gauche ou la croix directionnelle. "
              "A / croix saisit, X / carré efface, Y / triangle ajoute un espace. L1 bascule les majuscules, "
              "R1 affiche les chiffres, Start / Options valide et B / rond ferme le clavier."),
             ("Si les touches ne répondent pas", "Vérifie les affectations Hotkey, Start, Select et R1 dans EmulationStation. "
              "Le menu accepte aussi le clavier et la souris.")),
        page("split", "Écran partagé", "Jouer à plusieurs",
             ("Sur le même PC", "Lance un seul profil. J1 ouvre Solo et entre dans le monde de la fiche. "
              "Pour une aventure sans carte fournie, crée un monde. Pour une carte installée, ouvre la sauvegarde proposée."),
             ("De J2 à J4", "Attends la fin du chargement. Chaque invité appuie à son tour sur Start / Options sur sa "
              "manette puis choisit son profil Couchcraft. View / Create affecte une manette libre à J1. À quatre, "
              "l’écran se divise en quatre vues. En cas de ralentissements, réduis la distance d’affichage."),
             ("Manette déconnectée", "Si ta vue reste ouverte, rallume la manette et attends une seconde sans appuyer sur Start / Options, "
              "qui peut ajouter J2. Tu reprends ta place si le jeu reconnaît ta manette. En cas de doute entre deux manettes identiques, "
              "J1 peut appuyer sur Select / View (Create sur PlayStation) sur une manette libre."),
             ("Ce qui est partagé", "Les joueurs locaux utilisent le même monde, les mêmes mods et le même pack de textures. "
              "Pas de deuxième lancement à effectuer. Le rendu de certaines interfaces reste à vérifier en écran partagé.")),
        page("lan", "Réseau local", "Jouer à plusieurs",
             ("1   Prépare les deux PC",
              "Sur chaque PC du réseau, choisis la même fiche et les mêmes versions des mods, puis ouvre "
              "Paramètres → Réseau. Prévois Internet pour les fichiers manquants."),
             ("2   Sur le PC hôte", "Active Ouverture LAN automatique. Repère l’adresse IP locale de l’hôte sur le réseau partagé. "
              "Sur Port LAN, utilise Gauche ou Droite pour choisir Auto ou Fixe. "
              "En mode Fixe, garde le port proposé (25565) ou appuie sur A / croix pour saisir un numéro de 1024 à 65535. "
              "Enregistre avec Start / Options ou F8. Choisis JOUER puis ouvre ton monde dans Solo. En mode Auto, lis le port dans le chat."),
             ("3   Sur le PC invité", "Avec Profil local, choisis un pseudo différent de celui des autres joueurs. VoxLink reprend le même pseudo invité. "
              "Avec Compte Microsoft, le jeu utilise ton nom Minecraft Java. Valide Lancer en invité LAN pour ouvrir le mode actif sans VoxLink. "
              "Dans Minecraft, choisis Rejoindre LAN avec Omega ou Multijoueur avec Couchcraft classique, puis le monde de l’hôte."),
             ("Si le monde reste invisible", "Dans Multijoueur, choisis Connexion directe. Saisis l’IP du PC hôte et son port, "
              "par exemple 192.168.1.20:25565. Remplace ces deux valeurs par celles de l’hôte. Le monde reste sur son PC."),
             ("Désactiver le partage automatique", "Au départ, le lanceur reprend l’état du mod LAN installé. "
              "Dans Paramètres → Réseau, désactive Ouverture LAN automatique et enregistre avec Start / Options ou F8. "
              "Ce choix vaut pour tous les modes, sans renommer de fichier. Tu peux toujours rejoindre une partie. "
              "Pour héberger avec VoxLink, réactive cette option sur le PC hôte."),
             ("Réglages réseau", f"{FILES}/catalogue/reseau.json")),
        page("servers", "Online Microsoft", "Jouer à plusieurs",
             ("1   Connecte ton profil Java",
              "Ouvre ONLINE → Online Microsoft et connecte-toi par QR code si nécessaire. Dans le récapitulatif, "
              "vérifie ton pseudo Java et valide Continuer. De retour dans Online Microsoft, choisis Voir les serveurs."),
             ("2   Choisis ton serveur", "Minecraft ouvre la liste des serveurs sans passer par VoxLink. Si tu restes sur l’écran titre, "
              "choisis Jouer online avec Omega ou Multijoueur avec Couchcraft classique. Sélectionne un serveur ou ajoute son adresse."),
             ("Trouver un serveur avec Omega", "Dans Serveurs publics, filtre par langue ou par pays. L’étoile ajoute un serveur aux Favoris. "
              "Dans Historique, retrouve les derniers serveurs rejoints. Les serveurs consultés peuvent voir ton adresse IP."),
             ("Un joueur par PC", "Seul J1 peut rejoindre un serveur Internet. Pour jouer à plusieurs sur le même écran, "
              "reviens à JOUER puis ouvre un monde dans Solo."),
             ("Si tu ne peux pas rejoindre", f"Vérifie que ton compte autorise le multijoueur et que le serveur accepte Minecraft Java {MC} "
              "et tes mods. Chaque serveur fixe ses propres règles.")),
        page("online", "Online VoxLink", "Jouer à plusieurs",
             ("1   Prépare chaque PC",
              "Dans MODE DE JEU, sélectionne la même fiche sur chaque PC. Pour Survie à la carte, coche les mêmes "
              "activités. Le lanceur prépare Minecraft et Fabric automatiquement avec le profil choisi."),
             ("2   Vérifie le mode de jeu",
              "Vérifie que tous les PC affichent le même mode, puis choisis ONLINE → Online VoxLink. Le lanceur charge "
              f"VoxLink Fabric 1.2.4 pour Minecraft {MC} uniquement pour les salons. Vérifie que les versions des mods "
              "correspondent. VoxLink ne publie pas la liste des mods de l’hôte et ne vérifie pas les mods requis chez "
              "l’invité."),
             ("3   Héberge une partie", "Sur le PC hôte, active Ouverture LAN automatique dans Paramètres → Réseau. "
              "Enregistre avec Start / Options ou F8, puis choisis ONLINE → Online VoxLink → Créer un salon. "
              "Privilégie un salon privé avec mot de passe sur un réseau local de confiance. Pour un salon public, choisis Public et laisse le mot de passe vide."),
             ("Profils locaux VoxLink",
              "Laisse Non pour exiger une session vérifiée des invités. Pour accepter aussi les profils locaux, choisis "
              "Oui à chaque création. Si une confirmation s’affiche, lis l’avertissement, descends sur Autoriser et "
              "jouer ou Publier et jouer, puis valide. Dans Solo, ouvre le monde à partager ou la sauvegarde de la "
              "campagne. Transmets le code du chat aux invités."),
             ("À qui faire confiance ?", "L’option s’applique uniquement à ce monde pendant le salon, y compris aux connexions LAN directes. "
              "Le mot de passe protège seulement l’entrée par VoxLink. Les pseudos locaux ne sont pas vérifiés. "
              "Un autre joueur peut reprendre ton pseudo et accéder à ton inventaire. Évite cette option avec des inconnus."),
             ("4   Rejoins un ami", "Dans ONLINE → Online VoxLink, choisis Rejoindre par code. Saisis le code de l’hôte et le mot de passe éventuel. "
              "Vérifie ton nom de joueur puis valide Rejoindre. La connexion démarre automatiquement. "
              f"Dans le lanceur, Salons publics affiche uniquement les parties du même mode sous Minecraft {MC} avec Fabric."),
             ("« Session non valide »", "Si l’hôte exige une session vérifiée, utilise Compte Microsoft dans Paramètres → Comptes. "
              "Si tu utilises déjà ce compte, déconnecte-le puis reconnecte-le. Pour accueillir des amis de confiance en profil local, "
              "l’hôte peut recréer le salon avec Profils locaux VoxLink sur Oui et partager le nouveau code."),
             ("Favoris et historique", "Les salons enregistrés restent accessibles dans Favoris et historique. "
              "Pour remplacer un ancien code, l’hôte doit recréer le salon et partager le nouveau code avec les invités."),
             ("Pseudo de l’invité", "Avec Profil local, le lanceur propose ton pseudo local ou un nom comme Invite_A4B2C7 si tu utilises Joueur1. "
              "A / croix ouvre le clavier, X / carré efface un caractère et Start / Options valide. Utilise 1 à 16 caractères parmi A–Z, a–z, 0–9 et _. "
              "Ce PC mémorise ton pseudo invité pour tous les modes. Ton pseudo local et celui de l’hôte restent inchangés."),
             ("« Ce nom est déjà pris »", "Avec Microsoft, chaque PC doit utiliser un profil Java distinct. Avec Profil local, "
              "reviens dans Online VoxLink et choisis un pseudo différent de celui de l’hôte et des autres joueurs. "
              "Pour retrouver ton inventaire dans un monde, reprends exactement ton ancien pseudo, majuscules comprises. "
              "Une fois le pseudo mémorisé, choisis sa tenue dans Paramètres → Skins."),
             ("PC et joueurs", "VoxLink compte les PC. L’écran partagé est réservé au PC hôte. Compte une personne par PC invité. "
              "Anaglyph demande deux personnes en tout. Les lettres de minuit et La boussole des brumes en demandent exactement quatre. "
              "VoxLink ne copie aucun mod depuis un autre PC."),
             ("Avant de rendre un salon public", "Des inconnus peuvent modifier ton monde. Préfère un monde d’essai. "
              "Après confirmation, le lanceur sauvegarde les mondes du profil dans catalogue/sauvegardes/ avant le démarrage. "
              "Prévois assez de place."),
             ("Confidentialité", "VoxLink et les joueurs connectés peuvent voir ton adresse IP. Masque les codes des salons avant de partager tes journaux. "
              "Le lanceur désactive l’envoi des journaux, la recherche de mises à jour de VoxLink, l’ouverture automatique de ports par UPnP "
              "et le relais par d’autres joueurs. Un serveur relais TURN reste possible.")),
        page("voice", "Chat vocal", "Jouer à plusieurs",
             ("1   Active le vocal",
              "Le vocal est désactivé par défaut. Sur le PC hôte et ceux des invités qui veulent parler, ouvre Paramètres → "
              "Chat vocal et active-le. Le lanceur installe la même version de Simple Voice Chat sur chaque PC à la "
              "première activation. Un invité peut jouer sans activer le vocal."),
             ("2   Vérifie ton micro",
              "Les joueurs en écran partagé utilisent un seul micro par PC. X / carré ou F5 actualise la liste. Choisis "
              "l’entrée avec Gauche et Droite, puis valide Tester le micro avec A / croix ou Entrée. Parle pendant 5 secondes."
              " La jauge indique le niveau local, sans enregistrer ni transmettre ta voix."),
             ("3   Maintenir pour parler",
              "Par défaut, maintiens Hotkey + L3 pour parler en jeu. L3 correspond au clic du stick gauche. Relâche "
              "pour couper le micro. Tu peux choisir un autre bouton. Si tu désactives le raccourci manette, attribue "
              "une touche à cette action dans les commandes de Minecraft."),
             ("4   Parler sans appuyer",
              "En mode « À la voix », les autres joueurs peuvent entendre les conversations dans la pièce. Le raccourci coupe ou réactive "
              "le micro. Commence à 60 % de sensibilité. Augmente si des mots sont coupés, baisse si le bruit ambiant "
              "déclenche le micro. « Volume des voix » ajuste le niveau sonore des autres joueurs."),
             ("5   Choisis la discussion et enregistre",
              "L’hôte choisit Proximité pour entendre les personnages proches ou Groupe pour réunir les participants "
              "dans un groupe temporaire, même à distance. Valide les réglages sur chaque PC avec Start / Options ou F8. Ils "
              "s’appliquent à tous les modes à la prochaine partie."),
             ("Vocal avec VoxLink",
              "Active Simple Voice Chat dans Paramètres → Chat vocal sur le PC hôte et sur chaque PC invité qui veut parler. "
              "VoxLink utilise son transport vocal natif (UDP 24454) uniquement si le vocal est activé. "
              "Si tu n’entends rien, teste les deux micros, vérifie le "
              "volume et rapproche les personnages en mode Proximité.")),
        page("mods", "Installer des mods", "Contenus",
             ("Choisir ses mods", "Mode de jeu → Survie à la carte réunit jusqu’à quatre activités dans une même partie. "
              "Les autres aventures ont leurs propres mondes. Une carte apporte un monde prêt à ouvrir. "
              "Un datapack ajoute des règles ou des objectifs. Un pack de textures seul ne fournit pas de campagne."),
             ("Versions à conserver",
              f"Utilise Minecraft Java {MC}, Fabric Loader 0.19.5 ou supérieur et Couchcraft 0.2.x. Si tu utilises "
              "CLauncher, garde Fabric et décoche Performance Mods pour éviter des téléchargements inutiles. Couchcraft "
              "classique désactive Sodium et Iris. Pour les shaders, choisis Omega dans Paramètres → Lancement et "
              "graphismes. Évite un second gestionnaire de manettes."),
             ("Avant de modifier un monde", "Pour les nouveaux biomes, dimensions et structures, commence de préférence un monde neuf. "
              "Ne recharge pas un monde avec des mods essentiels manquants. Fais une copie du dossier du monde avant de changer de version."),
             ("Pour chaque mod", "Les rubriques qui suivent les conseils généraux indiquent les fichiers prévus, "
              "les dépendances, les options et les limites de chaque profil.")),
        page("imports", "Fichiers des auteurs", "Contenus",
             ("Où copier les fichiers", "Ouvre Mode de jeu → Imports pour trouver BetterEnd et Rule Zero. "
              "Utilise le partage Batocera, puis saves → minecraft → catalogue → imports. "
              f"Le chemin local est {FILES}/catalogue/imports/. Garde les ZIP et JAR intacts."),
             ("Rule Zero", "Utilise le ZIP de la page de l’auteur et le nom indiqué. Sélectionne Attendre le fichier avant de copier, "
              "ou Installer après la copie. Le lanceur vérifie la structure et la version du monde. Sans empreinte de référence, "
              "il ne peut pas authentifier ce ZIP."),
             ("City of the Dead", "Choisis Installer pour récupérer la carte sur le Google Drive d’UpsetNoodles. Si tu as déjà le ZIP "
              "original, copie Ultimate Warrior [1.1.5].zip dans imports. Le lanceur vérifie son empreinte et conserve tout monde commencé."),
             ("BetterEnd", "Sur sa fiche, choisis A / croix pour attendre le JAR, puis copie l’original indiqué dans le guide. "
              "Le lanceur vérifie le fichier et installe les dépendances. B / rond ou Échap annule l’attente. "
              "Si le fichier est déjà reconnu, choisis directement Installer."),
             ("The Twilight Forest", "Dans Mode de jeu → Tous, choisis The Twilight Forest puis Installer avec A / croix. "
              "Le lanceur récupère le portage non officiel Re26 4.8.4219 pour Fabric 26.3 avec les bruitages et le complément français, "
              "sans les neuf morceaux. Pour les musiques, copie le JAR complet dans imports avant l’installation ou mets à jour "
              "la fiche avec X / F5 après la copie. Le lanceur conserve un original déjà installé."),
             ("Tales of Silta", "Le lanceur récupère les visuels sur Modrinth sans télécharger les musiques du pack. "
              "Le datapack de Silta est aussi installé. Si le serveur refuse le téléchargement partiel, "
              "réessaie plus tard ou utilise ton ZIP original de la version indiquée."),
             ("Si tu disposes du ZIP complet", "Copie-le sous le nom indiqué dans la rubrique du contenu, "
              "puis installe ou actualise le profil. Le lanceur vérifie la taille et l’empreinte SHA-512 de l’original. "
              "Un autre fichier portant le même nom peut bloquer cette opération.")),
        page("look", "Skins et textures", "Contenus",
             ("1   Ouvre le vestiaire", "Ouvre Paramètres → Skins ou appuie sur L1 / LB ou F1 à l’accueil ou dans Paramètres. "
              "Le premier pseudo est sélectionné. Choisis le joueur avec Haut / Bas, puis ouvre la grille avec A / croix ou Entrée."),
             ("2   Parcours la grille", "Chaque page affiche jusqu’à 24 skins (8 × 3). Déplace-toi avec la croix directionnelle "
              "ou les flèches. Change de page avec L1 / R1, LB / RB ou F1 / F2. X / carré ou F5 passe au pack suivant."),
             ("3   Choisis une tenue", "A / croix ou Entrée choisit la tenue, active les skins et te ramène à la liste. "
              "B / rond ou Échap ferme la grille sans changer la tenue."),
             ("4   Enregistre les choix", "Dans la liste, appuie sur Start / Options ou F8 pour appliquer les tenues sur cette Batocera. "
              "Tous les joueurs en écran partagé les voient. Ton profil Java reste inchangé. B / rond ou Échap abandonne les choix locaux non enregistrés."),
             ("5   Regarde ton personnage", "Dans le monde, appuie sur Haut de la croix directionnelle ou F5 pour passer "
              "à la troisième personne. Un deuxième appui montre le visage, le troisième revient à la vue normale. "
              "Chaque invité choisit le pseudo correspondant à sa tenue. Si tu as changé de pseudo dans CLauncher, "
              "ferme le jeu puis reviens au vestiaire pour ce nouveau nom."),
             ("Personnages 3D dans le vestiaire",
              "Depuis la liste des pseudos, appuie sur Y / triangle ou F7. L1 / R1 ou F1 / F2 choisit J1 à J4. Choisis avec A / croix ou Entrée, puis enregistre avec Start ou F8. Ces modèles restent sur ce PC. Ton profil Java ne change pas."),
             ("Collection YSM incluse",
              "Dans Personnages 3D, appuie sur R3 / RS ou F6 pour afficher la collection YSM. Les aperçus montrent les personnages en entier, même hors connexion. Retour rétablit la grille complète. Start ou F8 enregistre tes choix pour J1 à J4."),
             ("Miniature du joueur en jeu",
              "Avec un modèle 3D, la miniature en haut à gauche est masquée par défaut. Pour la retrouver, va dans Paramètres → Lancement et graphismes → Miniature du joueur, choisis Oui puis applique. Les portraits du vestiaire et les FPS restent indépendants."),
             ("Wine Fox & Friends",
              "Dans Personnages 3D, valide Wine Fox & Friends en bas à droite de la première page. Le lanceur prépare 22 portraits. Choisis chaque personnage avec A / croix ou Entrée, puis enregistre avec Start ou F8. Les animations et bruitages sont inclus. Les musiques nécessitent le JAR complet local."),
             ("Retrouver les skins et les animations",
              "Pour garder les modèles 3D avec leurs animations d’origine, choisis Classiques dans Animations du joueur. "
              "Pour retrouver un PNG, choisis Skin classique pour ce joueur dans la grille 3D. X / carré ou F5 retire tous les modèles. Enregistre avec Start ou F8."),
             ("Importer un personnage 3D",
              "Dépose ton .ysm (16 Mio maximum) dans /userdata/saves/minecraft/skins/mes-modeles-3d/ avec un PNG du même nom pour son aperçu. Rouvre le vestiaire. Le mod est installé au premier enregistrement d’un choix 3D."),
             ("Skins et compte Microsoft", "Avec ton compte actif, choisis la ligne Microsoft de J1 avec ton pseudo Java. "
              "La première case, Skin du compte, utilise ton skin officiel en jeu par défaut. Pour le retrouver après une tenue locale, "
              "choisis cette case puis Appliquer en local. Les autres joueurs gardent leurs tenues."),
             ("Changer ton skin en ligne", "Choisis une tenue dans la grille de J1. De retour sur la ligne Microsoft, "
              "ouvre Profil Java avec X / carré ou F5. Vérifie ton pseudo et l’aperçu. Choisis les bras classiques ou fins avec Gauche / Droite. "
              "Les anciens PNG 64 × 32 utilisent les bras classiques."),
             ("Confirmer l’envoi", "Garde le PNG de ton ancien skin. Annuler est présélectionné à chaque fois. "
              "Pour changer ton skin sur tous tes appareils et les serveurs qui affichent les skins officiels, choisis Envoyer avec Haut / Bas, puis valide avec A / croix ou Entrée. "
              "L’affichage peut prendre du temps. L’envoi n’enregistre pas tes choix locaux."),
             ("Après la mise à jour", "Le vestiaire de Minecraft classique est prioritaire. Vérifie les tenues de chaque pseudo "
              "dans Paramètres → Skins et valide une seule fois pour tous les modes."),
             ("Choix rapide sans la grille", "Sur un pseudo, Gauche / Droite change la tenue. R1 ou F2 passe au pack suivant. "
              "Sur la ligne au-dessus du premier pseudo, Gauche / Droite active ou désactive les skins pour tous les joueurs."),
             ("129 skins inclus", "Avec les 18 skins téléchargés à la première ouverture, tu peux choisir parmi 147 modèles "
              "en 14 collections. La première activation télécharge CustomSkinLoader."),
             ("Packs de skins", "À la première ouverture, le vestiaire télécharge aussi les collections Classiques, Fantastique, Agents, Animaux et Ville. "
              f"Pour ajouter ton pack, copie le ZIP intact dans {FILES}/skins.zip puis rouvre le vestiaire. "
              "Il apparaîtra sous Mon pack."),
             ("Tes propres skins", f"Copie tes PNG Java 64 × 64 ou 64 × 32 ou tes autres ZIP dans {FILES}/skins/mes-skins/. "
              "Rouvre le vestiaire et cherche la collection Mes skins. Tu peux garder les noms des fichiers. "
              "Les anciens PNG portant le pseudo exact dans skins/ restent disponibles. En LAN, choisis tes skins sur chaque PC."),
             ("Textures du monde", "Ouvre Paramètres → Lancement et graphismes → Textures. "
              "Avec le profil Personnalisé, choisis Vanilla, Faithful 32x ou 64x pour plus de détails ou Stay True Updated pour changer la végétation et les blocs. "
              "« Packs du jeu » garde tes packs dans Minecraft classique et applique Vanilla aux autres modes."),
             TEXTURES_HD,
             PATRIX_MOBS,
             ROTRBLOCKS,
             ("Ressources des aventures", "Anaglyph, Tales of Silta, Rule Zero et City of the Dead gardent toujours "
              "leurs ressources pour que les éléments de l’aventure restent visibles.")),
        page("graphics", "Améliorations graphiques", "Contenus",
             ("Un réglage commun", "Ouvre Paramètres → Lancement et graphismes pour régler le rendu de tous les modes. "
              "Depuis l’accueil ou Paramètres, tu peux aussi utiliser L3, R3 ou F6. Si un clic de stick sert de Hotkey, "
              "utilise l’autre. Haut et bas changent de ligne. "
              "Gauche et droite modifient la valeur. B / rond ou Échap annule."),
             ("Profils réalistes", "À quatre, commence par Réaliste (16 chunks en solo, 12 en écran partagé). Ultra réaliste passe de 32 à 16 chunks et ajoute Physics Mod. "
              "Les deux gardent Derivative et OpenGL quand tu changes de pack. "
              "Personnalisé rétablit tes réglages manuels."),
             ("Luminosité nocturne", "Si J2 apparaît tout noir la nuit, essaie « Claire » puis valide Appliquer. "
              "Par défaut, « Naturelle » garde la luminosité du shader. Pour un effet plus discret, choisis « Légèrement éclaircie » et pour plus de lumière, « Très claire ». "
              "Ce réglage commun aux vues conserve le gamma du jeu. Il apparaît dans les deux profils réalistes et dans Personnalisé avec Complementary Reimagined ou Unbound. "
              "Les modes sans shaders comme Rule Zero l’ignorent."),
             ("Profondeur de champ", "Avec Réaliste et Ultra réaliste, « Premier plan net » (par défaut) ajuste la mise au point en douceur sur neuf points par vue. Les cinq premiers blocs restent nets. Le flou au loin est limité. "
              "Tu peux garder le corps et ses animations. « Cinématique » fait le point sur ta cible et floute ce qui se trouve devant et derrière. "
              "« Légère » réduit l’intensité du flou à 20 %. « Désactivée » coupe cet effet."),
             TEXTURES_HD,
             PATRIX_MOBS,
             ROTRBLOCKS,
             ("Animations du joueur", "Choisis Fluides et valide avec A / croix ou Entrée. Change de vue avec Haut de la croix ou F5. Les skins PNG gardent leurs mouvements fluides. "
              "Sur les modèles 3D compatibles, essaie la marche et la course, puis frappe avec un outil ou mine un bloc à l’arrêt et en marchant. "
              "En vue subjective, le geste s’applique aussi aux mains si Better Player Model les dessine séparément. Le résultat est expérimental et varie selon le modèle. "
              "Manger, boire et tirer à l’arc gardent leurs animations d’origine."),
             ("Conflit d’animations", "Le lanceur télécharge Smooth Player Animations et Fabric API si nécessaire. "
              "Si Minecraft classique signale un conflit, ferme le jeu et déplace les anciens JAR concernés hors de mods/. "
              "Cherche les identifiants smoothplayeranimations, smoothplayeranimations_lv2 ou mc_motion_matching."),
             ("Corps en vue subjective", "Avec First-person Model, regarde vers le bas pour voir ton corps. F6 agit sur toutes les vues activées. Avec "
              "YSM, cet effet expérimental masque ta tête uniquement dans ta propre vue subjective. Les autres te voient en "
              "entier. Si un accessoire gêne, désactive cet effet pour ta place."),
             ("Skins en relief", "3D Skin Layers donne du volume aux détails de la couche externe des skins PNG. Si cette couche est vide, le "
              "skin reste plat. Les modèles YSM ont déjà leur propre volume. Pour voir la différence de près, appuie sur Haut "
              "de la croix ou F5."),
             ("Effets par joueur", "Les deux effets sont sur Non par défaut. Sur chaque ligne, Gauche / Droite change le choix pour tous. Pour "
              "régler une seule place, ouvre Par joueur avec Y / triangle ou F2. Haut / Bas choisit J1 à J4, Gauche / Droite "
              "change son réglage. Y / triangle ou F2 revient à la liste. B / rond ou Échap annule la modification de la "
              "ligne. Applique avec A / croix ou Entrée pour tous les modes."),
             ("Aperçu du réglage sélectionné", "Sur le profil, les shaders, les textures, la distance ou la qualité (shader actif), appuie sur Y / triangle ou F2. "
              "Gauche / Droite compare les valeurs sans les appliquer. B / rond ou Échap revient aux réglages. "
              "Les exemples des auteurs et de Darknior peuvent différer du rendu sur ton PC. La distance et la qualité ont des schémas indicatifs. Les autres réglages restent sans aperçu."),
             ("Vagues en Ultra réaliste", "L’édition publique de Physics Mod est automatique. Pour Ocean V3, place ta copie de physics-mod-pro-v190b-fabric-mc-26.3.jar dans saves/minecraft/catalogue/imports/ puis applique Ultra réaliste. Pour revenir à l’édition publique, retire le fichier et applique à nouveau le profil."),
             ("Relief et reflets", "Les effets de matière (PBR) dépendent du shader et de ses réglages. "
              "Certaines fonctions avancées d’Optimum Realism exigent des mods que le lanceur n’installe pas. "
              "À quatre, teste d’abord Faithful 64x sans shaders et vérifie les FPS avant de passer au 128x."),
             ("Afficher les FPS", "Choisis Toujours pour afficher les images par seconde sans ouvrir le panneau de débogage. Avec F3 "
              "réserve le compteur à ce panneau. Réglage du jeu rétablit le choix précédent du mode. En écran partagé, "
              "les FPS sont communs, même si le chiffre apparaît dans plusieurs vues. Avec Omega, regarde d’abord la "
              "vue de J1."),
             ("Synchronisation verticale (VSync)", "Si l’image semble coupée en deux quand tu tournes la caméra, essaie Activée. Si les commandes te "
              "paraissent lentes, compare avec Désactivée. Le pilote ou le système peut maintenir la synchronisation. "
              "La limite de FPS de Minecraft reste indépendante."),
             ("Limite de FPS", "Choisis 30, 60, 90 ou 120 FPS, puis valide avec A / croix ou Entrée. Ce plafond vaut pour tout l’écran. Sur "
              "une TV à 60 Hz, commence à 60 FPS. Si le jeu ralentit à quatre, essaie 30 FPS. Illimité retire le "
              "plafond du jeu. La VSync ou le pilote peut encore limiter les FPS. Réglage du jeu rétablit la valeur "
              "précédente de chaque mode."),
             ("Comparer tes captures", "Dans Minecraft, appuie sur F2 au même endroit pour chaque pack. Au prochain lancement, ta dernière capture illustre le profil, le pack, "
              "les animations et les effets du joueur choisis sur ce PC. Pour Personnalisé, les autres réglages visuels doivent aussi correspondre. "
              "Les originaux restent dans screenshots/."),
             ("Après la mise à jour", "Le lanceur reprend les graphismes de Minecraft classique pour tous les modes. "
              "Les anciennes préférences des aventures restent sur le disque. Chaque aventure conserve ses mondes."),
             ("Essai à quatre", "Choisis Reimagined pour garder le style de Minecraft ou Unbound pour un éclairage plus réaliste. "
              "Le choix active Couchcraft Omega Iris. Essaie d’abord la qualité moyenne, 12 chunks et OpenGL. "
              "A / croix ou Entrée télécharge et vérifie les fichiers. Choisis ensuite JOUER à l’accueil. "
              "Si CLauncher s’ouvre, garde Fabric et 26.3 puis appuie sur Start / Options. Une fois J1 dans le monde, les invités appuient chacun sur Start / Options."),
             ("Limites", "Les quatre vues partagent le même profil graphique. La limite de joueurs de la fiche reste valable. Le lanceur "
              "désactive les shaders pour Rule Zero et rétablit ton choix sur les autres modes. Anaglyph, Tales of Silta, "
              "Rule Zero et City of the Dead conservent leurs propres textures. Le rendu Omega est expérimental. Les mods "
              "personnels du jeu classique peuvent aussi changer le résultat. Évite d’ajouter toi-même Iris, Sodium ou une "
              "deuxième version de Couchcraft."),
             ("En cas de ralentissements", "Essaie 8 chunks et la qualité faible, puis désactive les shaders si nécessaire. "
              "Vulkan est une préférence qui active Omega. Le pilote et le jeu déterminent le rendu disponible. "
              "Sur un autre PC du LAN, règle les graphismes séparément."),
             ("Revenir en arrière", "Dans Paramètres → Lancement et graphismes, appuie sur X / carré ou F5, puis valide "
              "avec A / croix ou Entrée. Les graphismes de tous les modes reviennent aux valeurs par défaut. "
              "Tes mondes, tes skins et le lancement direct restent inchangés. "
              "Sur une fiche installée, X / F5 sert à mettre à jour le profil."),
             ("Fichiers utilisés", "Les versions de Darknior associent Couchcraft Omega lab.8, Iris lab.2 et Sodium lab.2. "
              "Iris affiche ComplementaryUnbound r5.10.1 pour les deux styles. Le lanceur change le réglage de style "
              "dans le fichier voisin du ZIP. Il réapplique tes choix au lancement du profil.")),
        page("storage", "Mondes et fichiers", "Maintenance",
             ("Jeu classique", f"Dans {FILES}/, saves/ contient les mondes, mods/ les JAR et resourcepacks/ les packs de ressources. "
              "Pour un datapack manuel, utilise saves/<monde>/datapacks/. Ferme le jeu avant toute copie."),
             ("Anciens mondes", "Retrouve les parties de Skins locaux, Faithful 32x, Stay True Updated et Super Mario Mash-up dans Minecraft classique → Solo. "
              "La mise à jour copie chaque monde une fois. Le nom du dossier indique son ancien profil. "
              "Les originaux restent dans catalogue/profils/ et la progression continue sur la copie."),
             ("Aventures du catalogue", f"Chaque fiche utilise {FILES}/catalogue/profils/<id>/. "
              "Les dossiers saves/ et config/ contiennent ses mondes et ses réglages. "
              "Le profil classique garde ses propres mondes et ses mods."),
             ("Si un monde semble absent", "Vérifie le profil sélectionné. Ne déplace pas les dossiers .session et .actif. "
              "Le lanceur les prépare à chaque installation ou lancement. Garde tes ajouts manuels dans le profil classique.")),
        page("maintenance", "Mettre à jour ou retirer", "Maintenance",
             ("Actualiser le catalogue", "Au lancement, le port vérifie chaque jour les mises à jour de son canal. Une installation de test suit test/catalogue. "
              "Sans Internet, la version installée reste disponible. Tu peux couper cette recherche dans Paramètres → Mises à jour automatiques. Java et Couchcraft classique sont gérés séparément."),
             ("Vérifier maintenant en SSH", f"python3 {SYSTEM}/bibliotheque/catalogue_port.py mettre-a-jour"),
             ("Vérifier un profil", "Dans Mode de jeu, ouvre une fiche installée. X / carré ou F5 puis A / croix applique la version du catalogue local et répare les fichiers. "
              "Une copie des mondes et réglages est créée dans catalogue/sauvegardes/. Prévois assez de place. "
              "Les cartes déjà commencées gardent leur progression."),
             ("Retirer les extensions", "Y / triangle ou Suppr, puis A / croix retire les extensions. B / rond ou Échap annule la confirmation. "
              "Les mondes, réglages et skins restent disponibles. Réinstalle le même profil pour reprendre ta partie."),
             ("Revenir au port classique", "Pour enlever le menu en conservant les profils, ferme le jeu et le lanceur. "
              "Exécute cette commande en SSH."),
             ("Commande de retrait", f"python3 {SYSTEM}/bibliotheque/catalogue_port.py retirer")),
        page("help", "Résoudre un problème", "Maintenance",
             ("Échec d’installation", "Vérifie Internet, l’espace libre et la version du fichier. "
              "Si l’empreinte d’un import est incorrecte, retire la copie incomplète du dossier imports et vérifie la version indiquée. "
              "Une mise à jour interrompue garde le profil précédent."),
             ("Le jeu ne démarre plus", f"Vérifie Fabric et Minecraft {MC}. Essaie le jeu classique. "
              "Sur une fiche installée, utilise X / F5 pour réparer. Note le nom du profil et le message d’erreur."),
             ("Journaux", f"Jeu classique · {FILES}/logs/latest.log\n"
              f"Profil · {FILES}/catalogue/profils/<id>/logs/latest.log\n"
              f"Sortie du jeu · {SYSTEM}/diagnostic-sortie.log\n"
              f"Manette · {SYSTEM}/manette-clauncher.log\nClavier · {SYSTEM}/clavier-virtuel.log")),
        page("port", "Installer le port", "Installation sur un autre PC",
             ("Avant de commencer",
              "Le port autonome cible Batocera x86-64. Il installe CLauncher, Java 25 et Couchcraft. Prévois Internet "
              "pour l’installation et le téléchargement des fichiers manquants. PartyDeck est facultatif. Garde cette "
              "commande sur un autre appareil, puis ferme Minecraft et le launcher avant de l’exécuter via SSH."),
             ("Commande SSH de la version stable", INSTALL),
             ("Après l’installation",
              "Actualise la liste des jeux dans EmulationStation. Ouvre Ports → Minecraft et choisis JOUER. Le lanceur "
              "prépare Minecraft et Fabric automatiquement.")),
    ]


def profile_page(manager, row):
    key, title = row["id"], row["title"]
    if key in survie.COMBINATIONS:
        start = "Dans Solo, ouvre ta sauvegarde ou crée un monde en survie. " + " ".join(
            survie.MODS[mod][3] for mod in survie.COMBINATIONS[key])
        limits = "Pour retrouver cette partie, conserve cette fiche. En LAN, sélectionne les mêmes activités sur chaque PC."
    else:
        start, limits = DETAILS[key]
    card = row["fiche"]
    sections = [("Bien démarrer", start), ("Conditions et limites", limits),
                (card.joueurs + "  ·  Écran partagé  ·  " + card.ecran, card.validation + "\n" + card.preuve),
                ("Repères", "\n".join(f"{label}  ·  {value}" for label, value in card.lignes()[2:]))]
    try:
        plan = manager.plan(key, [])
    except (OSError, ValueError, KeyError) as error:
        sections.append(("Profil indisponible", str(error)))
        return page(key, title, "Contenus", *sections)
    if row["status"] != "waiting":
        action = ("X / F5 permet de vérifier les fichiers. " if row["status"] == "installed" else
                  "Appuie sur A / croix ou Entrée pour installer ce mode. Attends la fin de l’installation. ")
        sections.insert(0, ("Dans Mode de jeu", action + "Sur la fiche prête, valide avec A / croix ou Entrée pour "
                            "revenir sur JOUER. Tu peux aussi lancer le jeu directement avec Start / Options."))
    for spec in plan.values():
        if spec.get("local") or "visual" in spec or spec.get("sans_musique"):
            label = ("ZIP de la carte requis" if spec["kind"] == "world-import" else
                     "JAR original facultatif" if spec.get("sans_musique") else
                     "JAR original requis" if spec.get("local") else "ZIP original facultatif")
            sections.append((label, spec["file"] + "\n" + str(manager.imports) + "/"))
    files = []
    for spec in plan.values():
        if spec["kind"] not in ("license", "skin"):
            files.append(spec["file"])
    main = CARDS[key][4] if key in CARDS else None
    version = plan[main]["version"] if main else ""
    suffix = "  ·  Version du contenu " + version if version and len(version) <= 24 else ""
    sections.append(("Fichiers et dépendances" + suffix, "\n".join(files)))
    sections.append(("Mondes de ce profil", f"{FILES}/catalogue/profils/{key}/saves/"))
    if row["url"]:
        sections.append(("Page du projet", row["url"]))
    return page(key, title, "Contenus  ·  " + row["category"], *sections)


def last_exit(base):
    """Ne reprendre du rapport que la date et le nom généré de la copie."""
    path = base.ROOT / "diagnostic-sortie.log"
    try:
        if path.is_symlink() or not path.is_file():
            return None
        with path.open("rb") as stream:
            stream.seek(max(0, path.stat().st_size - 65536))
            log = stream.read(65536).decode(errors="replace")
    except OSError:
        return None
    incidents = list(re.finditer(r"(?m)^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) · sortie prolongée · PID \d+$", log))
    if not incidents:
        return None
    last = log[incidents[-1].end():]
    copy = re.search(r"(?m)^Copie vérifiée · (catalogue/sauvegardes/secours-\d{8}-\d{6}-[a-z0-9_]{8})$", last)
    if "\nArrêt de secours envoyé à la seule JVM du jeu." in last:
        result = "Fermeture forcée après vérification de la copie. Vérifie ta progression."
    elif "\nJava a répondu à la demande de fermeture." in last:
        result = "Java a répondu à la demande de fermeture."
    else:
        result = "Le lanceur n’a pas forcé la fermeture du jeu."
    lines = [incidents[-1][1], result]
    if copy:
        lines.extend(["Copie vérifiée lors de cette session", f"{FILES}/{copy[1]}/saves/"])
    return "Dernier diagnostic de sortie", "\n".join(lines)


class Guide:
    """Navigation en lecture seule. La sélection du catalogue reste inchangée."""
    def __init__(self, manager, rows, selected):
        self.entries = basics(manager.base)
        if incident := last_exit(manager.base):
            help_page = next(item for item in self.entries if item["id"] == "help")
            help_page["sections"] = (incident, *help_page["sections"])
        self.entries.extend(profile_page(manager, row) for row in rows if row["id"] not in ("classic", "survie"))
        self.index = next((i for i, item in enumerate(self.entries) if item["id"] == selected), 0)

    @property
    def item(self):
        return self.entries[self.index]

    def command(self, key):
        if key in ("back", "guide"):
            return "return"
        if key == "exit":
            return "exit"
        if key in ("up", "down"):
            self.index = (self.index + (1 if key == "down" else -1)) % len(self.entries)
            return "select"
        if key in ("left", "right", "page_up", "page_down", "activate"):
            return "previous" if key in ("left", "page_up") else "next"
