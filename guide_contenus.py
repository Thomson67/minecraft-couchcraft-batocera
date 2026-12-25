"""Conseils de départ et contraintes propres à chaque profil du catalogue."""

import narrations

DETAILS = {
    **{story["id"]: (story["start"], story["limits"]) for story in narrations.campaigns()},
    "town": (
        "En survie, ramassez une bûche. Lisez le livre Town Charter et cliquez sur le texte pour fonder la colonie. "
        "Choisissez un terrain dégagé loin des étendues d’eau. À quatre, commencez dans la même ville.",
        "Campagne de kanokarob en anglais. Le téléchargement de Modrinth inclut les données du jeu. "
        "Le pack visuel supplémentaire est facultatif. Prévoyez des pauses pendant les constructions et gardez "
        "la même version du profil pour poursuivre votre monde.",
    ),
    "rulezero": (
        "Copiez le ZIP 1.0.1 de jannispkz dans imports. Dans Solo, ouvrez RULE ZERO sans shaders. "
        "Si l’avertissement de monde expérimental s’affiche, confirmez une seule fois puis attendez. "
        "J2 à J4 rejoignent avant que J1 sonne la cloche.",
        "Voix et sous-titres anglais. Flashs, changements soudains de couleur et vue inversée. "
        "Le pack de ressources du monde est nécessaire sur chaque PC en LAN. Ses effets visuels peuvent gêner le split.",
    ),
    "city": (
        "Choisissez Installer pour télécharger la carte depuis le Google Drive d’UpsetNoodles. Dans Solo, ouvrez "
        "« Ultimate Warrior [1.1.5] ». Les invités rejoignent avec Start. Sélectionnez la campagne coop.",
        "Le lanceur vérifie la taille, l’empreinte SHA-512 et la version du monde. Il conserve votre partie. "
        "Le JcJ et la survie sans fin sont des modes distincts. Les quatre vues restent à tester.",
    ),
    "anaglyph": (
        "Dans Solo, ouvre « Anaglyph ». Fais rejoindre J2 dès le hall de départ. "
        "Décrivez-vous les indices que chacun voit de son côté.",
        "La carte se joue à deux. Garde son pack de ressources actif. En LAN, "
        "installe le profil sur les deux PC pour que chacun voie les bons indices.",
    ),
    "last-adventure": (
        "Ouvre « The Last Adventure » dans Solo. Retrouvez-vous sous la cloche du village "
        "et choisissez une porte. Revenez sonner la cloche après les six épreuves.",
        "Le lanceur installe la carte principale en anglais. Créer un monde vide ne lance "
        "aucune épreuve. Une réinstallation garde votre progression dans le village.",
    ),
    "phare": (
        "Crée un monde en survie. Assemble quatre planches en établi. Suis les messages "
        "du chat et consulte Progrès pour retrouver l’étape en cours.",
        "Le lanceur crée les objectifs sur place. Il n’y a pas de phare à chercher sur la carte. "
        "Chacun valide ses étapes dans l’ordre. Si tu as déjà l’objet, range-le puis reprends-le.",
    ),
    "moisson": (
        "En survie, casse de l’herbe pour obtenir des graines de blé. Installe ton champ près "
        "de l’eau et garde du blé pour le dessert.",
        "L’histoire se déroule dans le monde que tu crées. Vous pouvez partager les récoltes, "
        "mais chacun doit semer puis poser son propre gâteau à l’étape indiquée dans Progrès.",
    ),
    "bacap": (
        "Crée un monde en survie et ouvre Progrès. Commence par les objectifs de l’onglet "
        "BlazeandCave, puis choisis un thème comme la construction ou la mine.",
        "Le numéro 1.21.1 désigne ici la version du pack. Garde Minecraft 26.3. "
        "Le lanceur adapte le ZIP pour Fabric. Inutile de le recopier dans le monde.",
    ),
    "recipes": (
        "Ouvre le tutoriel dans Progrès. Récupère cinq bûches, fabrique un établi, plante "
        "une pousse et creuse seize blocs de terre pour débloquer les outils en bois.",
        "Une recette absente peut être encore verrouillée. Certaines demandent un seul défi, "
        "d’autres une série complète. Le profil applique ces règles à tous ses mondes.",
    ),
    "dungeons": (
        "Cherche une taverne. Fais des échanges avec son cartographe jusqu’au rang d’apprenti "
        "pour accéder aux premières cartes d’exploration.",
        "Les bâtiments apparaissent à la génération du terrain. Explore des zones inédites. "
        "La version Fabric charge aussi les textures des clés, sans pack à ajouter.",
    ),
    "qraftyfied": (
        "Crée un monde et varie les biomes au fil de l’expédition. Cherche un moulin dans "
        "les plaines de tournesols ou un bunker sous une chaîne de montagnes.",
        "Ce profil installe la version standard pour la génération classique. "
        "Les mondes Terralith demandent une autre édition de Qraftyfied.",
    ),
    "terralith": (
        "Crée un monde dédié pour générer les nouveaux reliefs dès le départ. "
        "Garde tes anciennes sauvegardes dans leur profil d’origine.",
        "Conserve Terralith et Lithostitched pour rouvrir ce monde. Retirer le mod ou le "
        "remplacer par son édition datapack peut endommager la sauvegarde.",
    ),
    "nether": (
        "Crée un monde, prépare ton équipement et construis un portail du Nether. "
        "Explore les cavernes à plusieurs hauteurs pour découvrir les différents biomes.",
        "Le profil ajoute des blocs et des créatures. Garde le mod et ses bibliothèques sur "
        "chaque PC en LAN. BetterEnd s’installe dans un profil séparé.",
    ),
    "ferme": (
        "En survie, ouvre Progrès pour suivre les premières étapes de cuisine. "
        "À deux, l’un peut faire pousser les ingrédients pendant que l’autre prépare les ustensiles.",
        "Le catalogue utilise l’édition Refabricated pour Fabric. Évite le JAR Forge. "
        "Pour retrouver tes cultures et ustensiles, rouvre ce monde avec le même profil.",
    ),
    "skins": (
        "Cette fiche garde les mondes créés avec les anciens skins. Tu peux maintenant aussi sélectionner "
        "Minecraft classique ou toute fiche installée. Appuie sur L1 ou F1 pour choisir une tenue.",
        "Descends sur le pseudo, change la tenue avec gauche ou droite, puis valide avec A. "
        "En jeu, appuie sur Haut de la croix directionnelle pour voir le personnage.",
    ),
    "faithful": (
        "Crée un monde pour essayer les textures. Pour les utiliser dans une aventure déjà "
        "installée, active l’option Faithful sur sa fiche si elle est proposée.",
        "Faithful est le choix initial de ce profil. Dans Graphismes, tu peux aussi le sélectionner "
        "sur les fiches qui permettent de changer de pack.",
    ),
    "staytrue": (
        "Choisis Installer puis crée un monde dans ce profil. Les textures de bois, de feuillage et de blocs "
        "s’appliquent à toutes les vues locales. En LAN, installe le pack sur chaque PC qui doit en profiter.",
        "Portage communautaire de SuwLeBalai. Minecraft 26.3 reconnaît le pack mais ignore sept noms de textures de blocs "
        "contenant des espaces. Les shaders sont facultatifs dans Graphismes. Le port n’ajoute aucun mod de textures connectées.",
    ),
    "mario": (
        "Crée un monde dans Solo pour voir les textures du portage. La partie conserve les "
        "règles de Minecraft. Le profil ne fournit ni monde Mario ni skins de joueurs.",
        "Le lanceur récupère les visuels sans les musiques. Legacy4J et le modpack Deluxe ne sont pas inclus. "
        "Pour utiliser ton ZIP d’origine, dépose-le à l’emplacement indiqué avant d’installer ou d’actualiser le profil.",
    ),
    "end": (
        "Dans la bibliothèque, choisis « Attendre le fichier » et dépose le JAR indiqué ci-dessous. "
        "B annule l’attente. S’il est déjà présent, choisis « Installer ». Crée ensuite un monde dédié et rejoins l’End par son portail.",
        "L’auteur demande de garder les ressources dans le JAR officiel intact. Le lanceur ne le télécharge pas. "
        "Il vérifie ton exemplaire puis récupère Fabric API, WunderLib, WorldWeaver et BCLib.",
    ),
    "silta": (
        "Crée un monde en survie. Suis les indications à l’arrivée et ouvre l’onglet "
        "Tales of Silta dans Progrès pour guider tes premiers pas en magie.",
        "Le pack visuel est requis. Le lanceur l’installe avec le datapack, sans les musiques. "
        "Pour utiliser ton ZIP original, dépose-le à l’emplacement indiqué puis actualise le profil.",
    ),
}
