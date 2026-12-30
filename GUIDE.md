# Guide complet de Minecraft Couchcraft pour Batocera

[Retour à l’accueil du projet](README.md) · **Français** · [English](docs/GUIDE.en.md) · [Deutsch](docs/GUIDE.de.md) · [Español](docs/GUIDE.es.md) · [Italiano](docs/GUIDE.it.md)

| Tu veux… | Accès direct |
| --- | --- |
| Démarrer | [Installation](#installation-ou-mise-à-jour-de-la-version-stable) · [Première partie](#première-partie) · [Commandes](#commandes-à-la-manette) · [Langue](#changer-de-langue) |
| Jouer à plusieurs | [Écran partagé](#écran-partagé-et-lan) · [LAN](#réseau-local) · [VoxLink](#online-avec-voxlink) · [Serveurs Java](#online-microsoft) · [Chat vocal](#chat-vocal) |
| Choisir une aventure | [Survie à la carte](#survie-à-la-carte) · [Campagnes à quatre](#choisir-une-aventure-à-quatre) · [The Twilight Forest](#the-twilight-forest) |
| Personnaliser le jeu | [Skins](#choisir-mes-skins) · [Personnages 3D](#personnages-3d) · [Graphismes](#graphismes-communs-à-tous-les-modes) · [Textures](#textures-détaillées) |
| Résoudre un problème | [Connexion Microsoft](#profil-local-ou-compte-microsoft) · [Sauvegarde bloquée](#sauvegarde-du-monde-bloquée) · [Fichiers du jeu](#mondes-mods-et-packs) · [Journaux](#mises-à-jour-et-dépannage) |

Lanceur autonome pour **Batocera x86-64**, Minecraft Java 26.3, Fabric et Couchcraft. Joue à la manette en écran partagé, en LAN, en salon VoxLink ou sur les serveurs Java avec un compte Microsoft. [Nouveautés de la v0.6.0](releases/v0.6.0.md) · [Guide du lanceur](#catalogue-et-écran-partagé)

**Nouveau en v0.6.0** · Ouvre **Paramètres → Skins** puis appuie sur **Y / triangle** ou **F7** pour [choisir un personnage 3D](#personnages-3d) pour chaque joueur. Le vestiaire propose 34 modèles dès l’installation et 22 autres avec Wine Fox & Friends. Pour animer les coups de pioche, choisis **Paramètres → Lancement et graphismes → Animations du joueur → Fluides**.

Dans **MODE DE JEU**, découvre [The Twilight Forest en français](#the-twilight-forest). Tu peux aussi démarrer une campagne directement avec le profil de ton choix, en solo, en [LAN](#réseau-local) ou avec [VoxLink](#online-avec-voxlink). Le lanceur réutilise les fichiers compatibles et prépare les éléments manquants de Minecraft et de Fabric.

## Installation ou mise à jour de la version stable

Ferme Minecraft, CLauncher et le menu du port. Dans le terminal SSH de chaque Batocera, lance la commande suivante.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

**Depuis `test/catalogue`**, exécute cette commande une fois pour passer sur le canal stable. La mise à jour automatique conserve le canal actuel. **Depuis une version stable avec les mises à jour activées**, tu peux aussi attendre la prochaine vérification automatique. Tes mondes, profils, comptes mémorisés, skins et réglages restent en place. Si tu as personnalisé le script de base ou l’entrée Ports, l’installation s’arrête pour préserver tes modifications.

Internet est nécessaire pour l’installation et le téléchargement des fichiers manquants. Le catalogue réutilise le moteur du port v0.2.0 ou l’installe s’il est absent. Actualise la liste des jeux dans EmulationStation, ouvre **Ports → Minecraft** puis choisis **JOUER**. Si CLauncher s’ouvre, conserve **26.3** et **Fabric**, puis appuie sur **Start / Options** ou clique sur **Play**.

Depuis le partage Batocera, tu peux aussi copier [install.sh](https://github.com/Thomson67/minecraft-couchcraft-batocera/blob/main/install.sh) dans `/userdata` et exécuter `bash /userdata/install.sh` en SSH. Pour une installation depuis un seul fichier Python, utilise le paquet autonome `install-minecraft-couchcraft.py` de la [release](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest). À la racine des sources, le fichier du même nom contient seulement le moteur de base.

### Mises à jour du lanceur

Le port consulte la dernière version de son canal une fois par jour à l’ouverture du menu si **Paramètres → Mises à jour automatiques** est activé. Chaque PC conserve son canal. Les fichiers sont vérifiés avec le manifeste Git avant de remplacer le lanceur. Si GitHub est inaccessible, la version installée reste disponible. Après un échec, le port attend au moins 15 minutes. Une modification personnelle du lanceur suspend la mise à jour automatique. Les mondes, comptes, skins et réglages restent hors du dossier remplacé.

Pour vérifier immédiatement, ferme le jeu et le lanceur puis exécute en SSH, même si les mises à jour automatiques sont désactivées.

```bash
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py mettre-a-jour
```

### Installer la branche de test

Ce canal facultatif suit les nouveaux commits de `test/catalogue`. Pour essayer les prochaines nouveautés, ferme le jeu et le lanceur puis exécute cette commande.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/test/catalogue/install-catalogue.sh | bash
```

## Catalogue et écran partagé

Le menu propose cinq langues. Tous les modes partagent les mêmes réglages graphiques et le même vestiaire. Chaque mode garde ses propres mondes. Le port utilise Minecraft Java **26.3**, Fabric Loader **0.19.5 ou supérieur**, Couchcraft **0.2.x** et Temurin **25**. Il reste indépendant de PartyDeck.

Au lancement, le port réutilise les fichiers compatibles de **Minecraft classique** ou d’un autre mode. S’il en manque, il télécharge les fichiers de Minecraft Java 26.3 et de Fabric auprès de Mojang et de Fabric, puis les vérifie. Prévois Internet pour cette étape. Ces téléchargements ne transmettent pas les identifiants de connexion et excluent les musiques et les disques, qui restent locaux. Chaque fiche garde ses mondes, ses mods et ses réglages.

### Menu principal

![Accueil du lanceur sur un écran 16:9 avant le premier téléchargement](interface/accueil.jpg)

Ouvre **Ports → Minecraft**. À l’accueil, **JOUER** est déjà sélectionné. La première fois, le lanceur propose **Minecraft classique**. Ensuite, il retrouve le dernier mode lancé sur ce PC, y compris ta combinaison d’activités dans **Survie à la carte**. Si ce mode n’est plus jouable, il revient à **Minecraft classique**.

Tu peux parcourir les fiches ou en sélectionner une sans changer le mode mémorisé. Le lanceur le met à jour quand tu lances le jeu. Aucun monde ni salon ne s’ouvre automatiquement au retour dans le lanceur.

| Menu | Utilisation |
| --- | --- |
| **JOUER** | Lance le mode actif avec **A / croix**, **Entrée** ou **Start**. |
| **MODE DE JEU** | Retrouve Minecraft classique, Survie à la carte, les campagnes et les autres aventures. Chaque mode garde ses mondes. |
| **ONLINE** | Ouvre les [serveurs Java avec Microsoft](#online-microsoft) ou les [salons VoxLink](#online-avec-voxlink) pour le mode actif. **X / carré / F5** permet de changer de compte. |
| **PARAMÈTRES** | Ouvre [**Comptes**](#profil-local-ou-compte-microsoft), choisis la **Langue**, règle le démarrage et le rendu dans **Lancement et graphismes**, attribue une tenue à chaque pseudo dans **Skins**, configure le [**Chat vocal**](#chat-vocal) et ouvre [**Réseau**](#réseau-local) pour jouer en LAN. |
| **AIDE** | Consulte les guides d’installation, les commandes, les conseils pour jouer à plusieurs et les fiches des aventures. |

Pour changer de mode, ouvre **MODE DE JEU** et parcours les fiches avec **Haut / Bas**. Les icônes de manette indiquent les touches disponibles. Si la fiche indique **À installer**, valide avec **A / croix** ou **Entrée** et attends la fin de l’installation. Une fois la fiche prête, valide-la pour revenir à l’accueil, puis choisis **JOUER**. Tu peux aussi lancer une fiche prête directement avec **Start / Options**.

**B / rond** ou **Échap** revient à l’écran précédent. Dans la liste des modes, ce retour conserve le mode actif. À l’accueil, il quitte le lanceur.

| Mode de jeu | Aide |
| --- | --- |
| ![Fiche de Minecraft classique avec commandes à la manette](interface/modes.jpg) | ![Guide du menu principal](interface/aide.jpg) |

### Ambiance et commandes de l’accueil

![Paramètres et commandes PlayStation](interface/ambiance.jpg)

**Paramètres → Fond animé** fait passer le chalet du jour à la nuit. Le lac reflète les lumières, la cheminée fume et les saisons alternent. L’animation reste visible dans les paramètres de l’accueil. Elle se met en pause dans les autres menus et s’arrête avant le lancement du jeu. Choisis **Non** pour conserver le paysage fixe.

Le lanceur inclut les calques du décor au format PNG. Si le réglage affiche **Indisponible**, ferme le lanceur et relance l’installation du catalogue pour restaurer ces fichiers. Ton choix est conservé.

**Paramètres → Musique du menu** utilise mpv à 45 % du volume. Il lit les pistes du menu déjà installées avec Minecraft 26.3 ou, en priorité, tes fichiers personnels `.ogg` dans `/userdata/saves/minecraft/catalogue/musique/`. Le lecteur ne télécharge aucune musique. Sans piste ou sans mpv, le lanceur reste silencieux. La lecture s’arrête avant le lancement du jeu.

Les deux options sont activées par défaut. Valide ou utilise **Gauche / Droite** pour changer une option. Le lanceur mémorise le choix sur ce PC.

Les boutons affichés suivent la dernière manette utilisée dans les menus du catalogue, y compris les claviers de saisie. Une DualSense ou une DualShock reconnue affiche les symboles PlayStation. Les manettes présentées en XInput affichent les boutons Xbox, même si la manette physique est différente. Les commandes de CLauncher et du jeu restent indépendantes.

### Changer de langue

![Choix de la langue dans Paramètres](interface/langue.jpg)

Ouvre **PARAMÈTRES → Langue**. Valide avec **A / croix** ou **Entrée** pour afficher les choix. Sélectionne le français (par défaut), l’anglais, l’allemand, l’espagnol ou l’italien avec **Haut / Bas**, puis valide une seconde fois pour enregistrer. **B / rond** ou **Échap** annule.

Le menu et l’aide changent de langue immédiatement. À chaque démarrage, le catalogue applique la langue choisie à Minecraft, même si tu l’avais modifiée en jeu. Les dialogues, les objectifs des cartes et les mods dépendent des traductions fournies par leurs auteurs. L’écran de version de CLauncher 1.0.3 reste en anglais car cette version propose uniquement l’anglais et le russe.

### Première partie

1. Choisis **JOUER**. Si CLauncher s’ouvre, garde **26.3** et **Fabric**. Choisis ton pseudo et appuie sur **Start**. Tu peux décocher *Performance Mods* pour éviter des téléchargements inutiles.
2. Dans **Solo**, ouvre le monde fourni avec l’aventure ou crée un monde de survie. Une fois J1 dans le monde, J2, J3 et J4 appuient chacun à leur tour sur **Start** et choisissent leur profil. À quatre, Couchcraft divise l’écran en quatre vues.
3. Pour revenir à EmulationStation, sauvegarde et quitte le monde, puis sélectionne **Quitter le jeu** dans le menu principal de Minecraft. CLauncher se ferme automatiquement après une sortie normale. **Hotkey + Start** reste disponible.

### Sauvegarde du monde bloquée

Laisse le jeu ouvert et évite de répéter **Hotkey + Start**. La surveillance est automatique pour les mondes ouverts sur ce PC, en solo, en écran partagé ou comme hôte LAN ou VoxLink. Elle fonctionne en lancement direct et via CLauncher. Elle ne s’applique pas au monde d’un autre PC que tu rejoins.

1. Le lanceur repère le monde à partir du fichier `session.lock` ouvert par le serveur intégré de la session. Il ne choisit jamais une sauvegarde à partir de sa date. Une simple pause ou le retour au menu ne suffisent pas à déclencher une fermeture.
2. Après 60 secondes de sortie suspecte, il enregistre un diagnostic local. Tant que le serveur ou les fichiers du monde restent ouverts, il se limite au diagnostic. Sans demande d’arrêt en cours, il attend deux traces Java concordantes montrant le rendu bloqué dans la déconnexion.
3. Il contrôle l’absence d’activité pendant 15 secondes, prend un verrou sur le monde libéré et en copie les fichiers hors `session.lock`. Il vérifie la copie octet par octet, la décompression de `level.dat` et plusieurs marqueurs de structure. Il conserve au moins 1 Gio libre. Une erreur de sauvegarde reconnue, une écriture, un fichier manquant ou un doute sur la JVM annule l’intervention.
4. Le lanceur demande d’abord à Java de se fermer et lui laisse 30 secondes. Si une demande reste déjà bloquée, il évite de la répéter. Il ne force la fermeture de cette JVM qu’après avoir constaté son arrêt bloqué et revérifié l’inactivité, le monde et la copie. Le délai total peut dépasser deux minutes. La copie protège ce qui a été écrit sur disque. Une progression encore en mémoire peut être perdue.

Les copies se trouvent dans `/userdata/saves/minecraft/catalogue/sauvegardes/secours-…/saves/<monde>/`. Elles restent séparées des parties et ne sont jamais restaurées ni supprimées automatiquement. Au prochain lancement, vérifie le monde d’origine avant toute restauration.

Au prochain lancement, ouvre **AIDE → Résoudre un problème**. Si un incident a été enregistré, tu verras sa date, l’intervention du lanceur et le chemin de la copie éventuelle. Pour lire le rapport filtré en SSH, utilise la commande suivante. Il est conservé d’une session à l’autre et peut rester vide si aucun incident n’a été détecté.

```bash
tail -40 /userdata/system/minecraft-couchcraft/diagnostic-sortie.log
```

Si l’écran reste bloqué sans intervention, tu peux aussi demander une trace pendant le blocage, avant **Hotkey + Start**. Cette commande ne ferme pas le jeu. Partage uniquement sa sortie filtrée et garde le journal brut `game.log` sur ton PC.

```bash
python3 /userdata/system/minecraft-couchcraft/bibliotheque/diagnostic_sortie.py --trace
```

### Profil local ou compte Microsoft

Ouvre **PARAMÈTRES → Comptes**. **Profil local** est actif par défaut. Il reprend ton pseudo CLauncher pour **JOUER** et les parties que tu héberges. Pour rejoindre une partie, tu peux choisir un pseudo invité commun au LAN et à Online.

**Tu peux te connecter directement par QR code.** Le lanceur inclut l’identifiant public de l’application et vérifie l’accès à Minecraft Java Edition ainsi que le profil Java du compte. Le fichier facultatif `microsoft-client-id.txt` reste prioritaire s’il existe. Consulte [COMPTES.md](COMPTES.md) pour les détails.

1. **Choisis ton mode.** Dans **MODE DE JEU**, installe la fiche voulue si nécessaire et sélectionne-la. Tu peux te connecter à Microsoft avant ta première partie.
2. **Ouvre Paramètres → Comptes → Compte Microsoft.** Sur ton PC personnel, choisis **Mémorisation → Sur ce PC** et confirme si tu veux retrouver ton compte au prochain démarrage. Sur un PC partagé, laisse **Cette fois**. Valide **Connexion par QR code**.
3. **Scanne le QR code** avec ton téléphone ou ouvre l’adresse affichée dans un navigateur. Le QR code contient uniquement l’adresse Microsoft. Sur la page Microsoft, saisis le code affiché à côté du QR code, vérifie le compte et l’application puis confirme. Utilise seulement un code que tu viens de demander sur ce PC. Garde-le secret.
4. **Reviens à la TV.** Quand le lanceur reçoit ton accord, les vérifications Xbox, Minecraft, accès Java et profil remplacent le QR code. Le récapitulatif indique ton pseudo Java, l’état de la connexion et la durée de mémorisation retenue. Valide **Continuer** pour revenir aux paramètres, puis choisis **JOUER**, **Lancer en invité LAN** ou **ONLINE**. Ton nom Java remplace le pseudo invité tant que le compte Microsoft est actif. Chaque PC connecté à la même partie doit utiliser une identité distincte.

**Retrouver sa progression.** Minecraft identifie le joueur par un identifiant unique (UUID). Un passage du profil local au compte Microsoft peut donc afficher un autre inventaire dans le même monde, même à pseudo identique. Pour retrouver le précédent, reprends le même profil et les mêmes règles de connexion que lors de ta première visite.

**Retrouver ton compte.** Si ton nom Java apparaît déjà, tu peux changer la durée directement dans **Paramètres → Comptes → Mémorisation**, sans rescanner le QR code. La durée choisie reste affichée à côté de **Mémorisation**.

| Choix | Après fermeture du lanceur | Après redémarrage de Batocera |
| --- | --- | --- |
| Cette fois (par défaut) | Nouvelle connexion | Nouvelle connexion |
| Jusqu’au redémarrage | Compte conservé | Nouvelle connexion |
| Sur ce PC (avec confirmation) | Compte conservé | Compte conservé |

Avec **Sur ce PC**, le lanceur affiche **Compte mémorisé** après un redémarrage. Il vérifie et renouvelle la session au lancement du jeu. Si Microsoft demande une nouvelle connexion, utilise **Déconnecter et oublier** puis refais la connexion par QR code. Toute personne qui lance Minecraft sur ce PC peut utiliser un compte mémorisé. Vérifie la durée affichée dans le récapitulatif. Si Microsoft n’autorise pas le renouvellement, le lanceur indique **Cette fois**. Consulte [les conditions de stockage](COMPTES.md#données-de-connexion).

**Quitter ou changer de compte.** Repasser sur **Profil local** garde le compte Microsoft avec sa durée. Sélectionne de nouveau **Compte Microsoft** pour le réutiliser. Pour l’effacer de ce PC, choisis **Déconnecter et oublier** et confirme. Tes mondes sont conservés. Tu peux ensuite connecter un autre compte.

### Réseau local

![Écran Réseau avec un exemple d’adresse locale et un port fixe](interface/reseau.jpg)

Sur le même réseau, sélectionne la même fiche avec les mêmes versions et les mêmes mods sur chaque PC. Vérifie le mode affiché à l’accueil et ouvre **Paramètres → Réseau**. Le lanceur prépare les fichiers manquants au démarrage de la partie sur chaque PC.

1. **Sur le PC hôte**, active **Ouverture LAN automatique**. Note l’adresse affichée sous **IP locale de ce PC**. Si plusieurs adresses apparaissent, prends celle du réseau partagé avec l’invité.
2. Sur **Port LAN**, utilise **Gauche / Droite** pour choisir **Auto** ou **Fixe**. En mode fixe, garde le port proposé, `25565`, ou appuie sur **A** pour saisir un autre numéro entre `1024` et `65535`. Enregistre avec **Start / F8**.
3. Choisis **JOUER** puis ouvre ton monde dans **Solo**. En mode **Auto**, relève dans le chat le port attribué à cette partie.
4. **Sur le PC invité**, ouvre **Paramètres → Réseau**. Avec le profil local, choisis un **Pseudo de l’invité** distinct de ceux des autres joueurs. Avec Microsoft, le jeu utilise ton nom Java. Sélectionne **Lancer en invité LAN** pour ouvrir le mode actif. Dans Minecraft, choisis **Multijoueur** puis le monde de l’hôte.
5. Si le monde n’apparaît pas, choisis **Connexion directe** et entre l’adresse IP de l’hôte suivie du port, par exemple `192.168.1.20:25565`. Remplace ces deux valeurs par celles du PC hôte.

Le lanceur reprend au départ l’état du mod LAN installé. Désactive **Ouverture LAN automatique** et enregistre avec **Start / F8** pour que tes mondes ne s’ouvrent plus automatiquement au réseau. Ce choix vaut pour tous les modes, sans renommer de fichier. Tu peux toujours rejoindre une partie. Pour héberger un salon VoxLink, réactive cette option.

Si le port fixe est occupé, le jeu signale l’échec du partage. Reviens à **Auto** ou choisis un autre numéro avant de relancer. Le bouton **X / F5** actualise les adresses affichées après un changement de connexion.

### Online Microsoft

1. **Choisis ton mode.** Pour un premier essai, sélectionne **Minecraft classique**. Sur un serveur distant, le monde et les règles de jeu sont ceux du serveur. Vérifie que le serveur accepte le client Java 26.3 et les mods de ton profil.
2. **Ouvre ONLINE → Online Microsoft** et valide **Connexion par QR code** si tu n’as pas encore de compte connecté. Si tu as déjà enregistré un compte, sélectionne-le. Le profil actif apparaît en haut de l’écran. Reviens au profil local à tout moment avec **X / carré / F5 → Profil local**.
3. **Vérifie ton nom Java** dans le récapitulatif après la connexion par QR code et valide **Continuer**. De retour dans **Online Microsoft**, choisis **Voir les serveurs**. Le lanceur ouvre Minecraft avec le profil vérifié. Accepte les avertissements du jeu si tu souhaites continuer. Si le jeu reste au titre, choisis **Jouer online** avec Omega ou **Multijoueur** en classique. La liste s’ouvre sans rejoindre de serveur à ta place.
4. **Choisis un serveur ou ajoute son adresse.** [Omega](https://github.com/Darknior/CouchcraftOmegaIris/blob/lab-v0.4.4/docs/network/README.md) propose des filtres par langue ou pays, des favoris et un historique. Les serveurs sont gérés par leurs exploitants, qui peuvent voir ton adresse IP lors des requêtes. Garde les packs de ressources sur demande en cas de doute.

**Un joueur par PC sur les serveurs Internet.** Seul le joueur connecté rejoint le serveur. Les manettes supplémentaires ne créent pas de nouvelles sessions Microsoft. Les autorisations multijoueur du compte restent applicables. Aucune inscription à un salon VoxLink n’est effectuée. L’accès à Realms n’est pas testé.

Si la connexion échoue, l’étape et le motif restent affichés. Si l’accès Java n’est pas confirmé, vérifie que le même compte ouvre Minecraft Java Edition dans le lanceur officiel. Choisis **Réessayer** ou **Retour**. Pour demander de l’aide, indique [l’étape et le message](COMPTES.md#si-la-connexion-sarrête-après-laccord-microsoft) sans partager de QR code, code de connexion ni jeton.

Une session Microsoft expirée ne bascule jamais automatiquement sur un pseudo local. Pour changer de compte, ouvre **Comptes → Déconnecter et oublier**. Le [module de navigation](bridge/servers/README.md) n’est chargé que pour ce lancement.

### Online avec VoxLink

![Menu des salons VoxLink de Minecraft classique](interface/online.jpg)

**ONLINE → Online VoxLink** utilise [VoxLink Fabric 1.2.4](https://modrinth.com/mod/voxlink/version/1yxkyz6M) pour Minecraft Java 26.3. **JOUER** et les parties LAN habituelles restent indépendants. Pour commencer, essaie un salon privé sur un monde d’essai. Aucune redirection de port n’est à configurer sur la box.

**Mise à jour depuis la version CLI** — Ferme Minecraft et CLauncher puis mets à jour le port sur chaque PC. Recrée le salon depuis **ONLINE → Online VoxLink** et utilise le nouveau code. Tes mondes, ton pseudo invité, tes réglages et tes favoris restent en place. Les anciens codes peuvent être périmés. L’ancien exécutable peut rester en cache, le lanceur ne l’utilise plus.

1. **Sur chaque PC**, installe la même version du catalogue. Dans **MODE DE JEU**, sélectionne la même fiche avec **A** ou **Entrée**. Pour **Survie à la carte**, coche les mêmes activités.
2. **Vérifie le profil actif** dans **Paramètres → Comptes**, puis choisis **ONLINE → Online VoxLink**. Même pour une campagne neuve, le lanceur prépare les fichiers et démarre directement Minecraft avec ce profil. Sur le PC hôte, garde [l’ouverture LAN automatique](#réseau-local) activée dans **Paramètres → Réseau**.
3. **Chez l’hôte**, ouvre **Créer un salon**, donne-lui un nom de 11 caractères maximum et règle **PC maximum**, hôte compris. Privilégie **Privé** avec un mot de passe sur un réseau local de confiance. Pour demander une session vérifiée aux invités, laisse **Profils locaux VoxLink** sur **Non**. Pour accueillir aussi des amis de confiance avec un profil local, choisis **Oui**. En public ou si tu acceptes les profils locaux, **Annuler** est présélectionné. Lis l’avertissement, descends sur **Publier et jouer** ou **Autoriser et jouer**, puis valide. Dans **Solo**, ouvre le monde à partager ou la sauvegarde de la campagne. Transmets à tes amis le **code de six caractères** affiché dans le chat et le mot de passe éventuel.
4. **Chez l’invité**, ouvre **Rejoindre par code** ou sélectionne un salon dans **Salons publics** ou **Favoris et historique**. Entre le mot de passe si nécessaire, vérifie le **Pseudo de l’invité** ou ton nom Minecraft Java, puis valide **Rejoindre**. Dès que Minecraft arrive à l’écran titre, le mod ouvre son écran de connexion et tente de rejoindre le salon. Si Minecraft demande un réglage au premier démarrage, termine-le pour atteindre l’écran titre. La partie reste enregistrée chez l’hôte.
5. **Pour arrêter le partage**, l’hôte sauvegarde et quitte le monde. Ouvrir un autre monde dans la même session ne crée pas de nouveau salon. Pour le partager, quitte Minecraft et repasse par **ONLINE → Online VoxLink**.

Si tu reviens au formulaire avec **Lancement impossible**, lis le motif en haut à droite. Vérifie Internet et l’espace libre si le téléchargement ou la sauvegarde a échoué, puis réessaie avec **Start / Options**. Les champs saisis sont conservés.

Le choix de ton compte et les règles d’accès à ton salon sont indépendants. **Profils locaux VoxLink** revient sur **Non** à chaque création, que le salon soit privé ou public. Si tu choisis **Oui**, l’option s’applique uniquement au monde partagé pendant ce salon, y compris aux connexions LAN directes. Le mot de passe protège seulement l’accès par VoxLink. Minecraft ne vérifie pas à qui appartient un pseudo local. Un autre joueur pourrait reprendre ton pseudo et accéder à ton inventaire. Évite cette option avec des inconnus.

![Choix du pseudo invité pour rejoindre un salon](interface/invite.jpg)

Avec **Profil local**, le lanceur propose ton pseudo local personnalisé ou un nom comme `Invite_A4B2C7` si tu utilises encore `Joueur1`. Choisis un pseudo de 1 à 16 caractères parmi `A–Z`, `a–z`, `0–9` et `_`. Ce PC mémorise un seul pseudo invité pour tous les modes, commun à **Online** et à **Lancer en invité LAN**. Tu peux ensuite lui attribuer une tenue dans **Paramètres → Skins**. CLauncher, **JOUER** et les parties que tu héberges gardent ton pseudo local.

Sur un champ de texte, **A / croix** ouvre le clavier du menu Online. La croix directionnelle sélectionne une touche, **A / croix** la saisit, **X / carré** efface un caractère, **Start / Options** valide la saisie et **B / rond** l’annule.

| Si tu veux… | Marche à suivre |
| --- | --- |
| Trouver une partie | Choisis le même mode de jeu que l’hôte avant d’ouvrir **Online → Online VoxLink → Salons publics**. La liste affiche les salons compatibles avec ce profil sous Minecraft 26.3 Fabric. Si elle est vide, le lanceur réessaie jusqu’à six fois à dix secondes d’intervalle. **X / F5** relance la recherche. |
| Salon absent de la liste | Chez l’hôte, vérifie que **Public** a été choisi sans mot de passe puis confirmé avec **Publier et jouer**. Ouvre le monde dans **Solo**. Dès que le code apparaît dans le chat, l’invité peut utiliser **Online → Online VoxLink → Rejoindre par code**, même si la liste est vide. |
| Retrouver un salon | Dans **Favoris et historique**, **X / carré** ajoute ou retire un favori. Les codes sont conservés sur ce PC sans les mots de passe. Ils peuvent expirer, même dans les favoris. Demande alors un nouveau code à l’hôte. |
| Résoudre « Ce nom est déjà pris » | Avec Microsoft, vérifie que chaque PC utilise un profil Java distinct. Avec un profil local, change le **Pseudo de l’invité** dans **Online** ou **Paramètres → Réseau**. Choisis un nom différent de ceux de l’hôte et de tous les autres joueurs, y compris en écran partagé. Pour retrouver ton inventaire dans un monde déjà visité, reprends exactement ton ancien pseudo, majuscules comprises. |
| Résoudre « Session non valide » | Si le salon exige une session vérifiée, utilise [**Compte Microsoft**](#profil-local-ou-compte-microsoft). Si tu l’utilises déjà, déconnecte-toi puis reconnecte-toi. Pour accueillir des amis de confiance en profil local, l’hôte peut recréer le salon avec **Profils locaux VoxLink → Oui** et communiquer le nouveau code. |
| Rendre une partie visible sur VoxLink | Laisse le champ **Mot de passe** vide, passe **Visibilité** sur **Public** et confirme avec **Publier et jouer**. Un mot de passe rend automatiquement le salon privé. Avant le démarrage, le lanceur sauvegarde les mondes du profil dans `/userdata/saves/minecraft/catalogue/sauvegardes/`. Prévois l’espace nécessaire. Un monde créé ensuite ne figure pas dans cette copie. |
| Corriger un profil incompatible | Vérifie la fiche et les versions sur chaque PC, actualise le profil si nécessaire avec **X / F5**, puis réessaie directement dans **Online VoxLink**. VoxLink n’installe aucun mod fourni par l’hôte. Vérifie séparément les mods personnels et les imports. |

**PC maximum compte les machines.** Couchcraft permet l’écran partagé chez l’hôte. Chaque PC invité apporte un seul joueur. Les limites des cartes comptent toutes les personnes, y compris celles qui partagent le même écran. Anaglyph demande deux joueurs au total. Les lettres de minuit et La boussole des brumes exigent exactement quatre participants. La combinaison écran partagé et Internet reste à valider sur Batocera.

**Accès et confidentialité.** Un salon privé reste hors de l’annuaire. Ajoute un mot de passe propre à la partie. Un inconnu peut modifier un monde public. Le code affiché dans le chat peut apparaître dans les journaux locaux de Minecraft. Masque-le avant de les partager.

Au premier lancement d’Online VoxLink, le port télécharge le JAR officiel de VoxLink et ajoute Fabric API si elle manque au profil actif. Il vérifie la taille, l’empreinte SHA-512 et les métadonnées des téléchargements. Les JAR restent en cache, hors des dossiers `mods` personnels. Si tu as déjà installé VoxLink à la main, retire ta copie avant de lancer Online. Les salons publics sont lus depuis l’annuaire HTTPS de VoxLink. Le [pont Fabric](bridge/README.md) transmet la demande au mod dans Minecraft. Un mot de passe saisi dans le lanceur ne figure ni dans les arguments Java ni dans l’historique.

VoxLink est un service tiers. La qualité de la connexion dépend des réseaux et de la disponibilité du service. Le service et les participants peuvent voir ton adresse IP. Le lanceur désactive l’UPnP automatique, le relais pour d’autres joueurs, l’envoi automatique des journaux, la vérification des mises à jour de VoxLink, la publication de la liste de mods et leur vérification à la connexion. Un relais TURN reste possible. Online conserve les règles d’accès à Minecraft.

### Chat vocal

![Paramètres du chat vocal avec les réglages par défaut](interface/vocal.jpg)

Le vocal est **désactivé par défaut**. Pour discuter entre deux PC, mets le lanceur à jour sur les deux machines. En écran partagé, les joueurs d’un même PC partagent **un micro et une voix**. Pour une partie à plusieurs sur le canapé, le mode **Groupe** évite de perdre le contact si les personnages s’éloignent.

1. Sur l’hôte et chaque PC qui souhaite discuter, ouvre **Paramètres → Chat vocal** et sélectionne **Activé**. Les réglages s’appliquent à tous les modes à la prochaine partie.
2. Choisis le **Microphone** avec Gauche et Droite. **X / F5** actualise la liste. Sur **Tester le micro**, valide avec **A / Entrée**, puis parle pendant cinq secondes. La jauge mesure le niveau sur ce PC sans conserver ni transmettre le son. Si le micro sélectionné a été débranché, reconnecte-le ou choisis une autre entrée avant de jouer.
3. Sur l’hôte, choisis **Discussion → Proximité** pour entendre les personnages proches ou **Groupe** pour réunir les participants dans un groupe temporaire, quelle que soit la distance.
4. Enregistre avec **Start / F8** sur chaque PC. À la première activation, le lanceur télécharge [Simple Voice Chat 2.6.28 pour Fabric 26.3](https://modrinth.com/plugin/simple-voice-chat/version/6mgv79ZZ) et vérifie son empreinte SHA-512. Le mod reste en cache pour les prochaines parties.
5. Pour discuter dans un salon, passe par **Online → Online VoxLink** et choisis le même mode de jeu sur les deux PC. Les salons avec vocal portent la mention **Chat vocal** dans la liste. Un invité qui laisse le vocal désactivé peut quand même rejoindre le monde. Sur le même réseau, utilise le LAN habituel.

| Réglage | Utilisation en jeu |
| --- | --- |
| **Maintenir pour parler** | Par défaut, maintiens **Hotkey + L3** (clic sur le stick gauche) pendant que tu parles. Relâche pour couper la transmission. |
| **À la voix** | Le son de la pièce peut être transmis dès qu’il dépasse le seuil. Appuie sur le raccourci pour couper ou réactiver le micro pendant la partie. Chaque nouveau lancement réactive la détection si tu conserves ce mode. |
| **Raccourci manette** | Choisis Hotkey avec L3, R3, L2 ou R2. Si tu désactives le raccourci, attribue une touche clavier dans les commandes de Minecraft pour parler en mode manuel. |
| **Sensibilité** | Commence à 60 % en mode automatique. Augmente si le début des phrases est coupé, baisse si les bruits de la pièce activent le micro. |
| **Volume des voix** | Règle le niveau des autres joueurs, indépendamment de la sensibilité de ton micro. |

Les réglages se trouvent dans `/userdata/saves/minecraft/catalogue/vocal.json`. Le lanceur garde le mod et sa configuration dans `/userdata/system/minecraft-couchcraft/vocal/`. Il charge le mod et la [passerelle vocale](bridge/voice/README.md) uniquement quand le vocal est activé. Si tu as déjà installé Simple Voice Chat à la main dans le dossier `mods` classique, évite le doublon en retirant ta copie ou en laissant le vocal du lanceur désactivé.

**Avec VoxLink**, active le vocal sur les deux PC pour discuter. Le transport UDP du mod utilise le port **24454**. S’il est déjà utilisé, ferme la partie qui l’occupe ou désactive le vocal. Aucune redirection de port supplémentaire n’est à configurer sur la box. Le serveur LAN de l’hôte reste accessible sur son réseau. Une liaison chargée ou un relais distant peut retarder la voix.

### Passer l’écran de version de CLauncher

Ce réglage concerne **JOUER** en **profil local**. Un compte Microsoft actif, le lancement en invité LAN et les deux services Online utilisent toujours le lancement direct.

Depuis l’accueil, ouvre **PARAMÈTRES → Lancement et graphismes** ou appuie sur **L3**, **R3** ou **F6**. Sur la première ligne, appuie sur **Droite** pour choisir **Lancement direct → Oui**. Valide avec **A / croix** ou **Entrée**, puis choisis **JOUER** à l’accueil.

Le catalogue reste accessible pour choisir ton profil, tes skins et tes graphismes. Le lancement direct est désactivé par défaut et le choix s’applique à toutes les fiches. Pour changer ton pseudo local ou la mémoire dans CLauncher, repasse sur **Non**. Tu peux modifier le **Pseudo de l’invité** directement dans **Online**.

Le port prépare Minecraft et Fabric avant d’ouvrir CLauncher si tu as gardé cet écran. Vérifie ton pseudo, garde **26.3** et **Fabric**, puis appuie sur **Start** ou **Play**. La fermeture automatique attend une sortie normale du jeu, le temps que Minecraft enregistre le monde.

### Commandes du catalogue

| Dans le catalogue | Manette Xbox / PlayStation | Clavier |
| --- | --- | --- |
| Parcourir le menu ou les fiches | Haut ou bas | ↑ ou ↓ |
| Valider une entrée, installer ou choisir un mode | A / croix | Entrée |
| Lancer le mode actif depuis JOUER | A / croix ou Start / Options | Entrée |
| Lancer une fiche prête sans revenir à l’accueil | Start / Options | — |
| Changer le filtre de joueurs | Hotkey + Select, ou Hotkey + RB / R1 si Select est la Hotkey | F4 ou Tab |
| Ouvrir le guide depuis l’accueil | AIDE | F3 |
| Ouvrir le guide sur la fiche affichée | Gauche | ← ou F3 |
| Faire défiler le descriptif | Droite | → ou Page suivante |
| Changer de rubrique dans le guide | Haut ou bas | ↑ ou ↓ |
| Lire la suite ou remonter dans le guide | Droite ou gauche | → ou ← |
| Choisir les skins depuis l’accueil ou Paramètres | LB / L1 | F1 |
| Ouvrir la grille sur un pseudo ou choisir le skin affiché | A / croix | Entrée |
| Changer de page dans la grille des skins | LB et RB / L1 et R1 | F1 et F2 |
| Aller au pack suivant dans la grille | X / carré | F5 |
| Aller au pack suivant dans la liste des pseudos | RB / R1 | F2 |
| Enregistrer les tenues sur ce PC depuis la liste des pseudos | Start / Options | F8 |
| Ouvrir la confirmation d’envoi depuis la ligne Microsoft, hors de la grille | X / carré | F5 |
| Ouvrir Lancement et graphismes depuis l’accueil ou Paramètres | Clic sur L3 ou R3 | F6 |
| Agrandir l’aperçu du réglage graphique sélectionné | Y / triangle | F2 |
| Régler le corps en vue subjective ou le relief par joueur | Y / triangle | F2 |
| Comparer les valeurs dans l’aperçu sans les appliquer | Gauche ou droite | ← ou → |
| Enregistrer les réglages de Réseau ou de Chat vocal | Start / Options | F8 |
| Réinitialiser uniquement le rendu dans Lancement et graphismes | X / carré puis A / croix | F5 puis Entrée |
| Vérifier et mettre à jour le profil | X / carré | F5 |
| Retirer les extensions du profil | Y / triangle | Suppr |
| Annuler, revenir ou quitter depuis l’accueil | B / rond | Échap |

Le menu accepte aussi la souris. Si GTK 3 est indisponible, le démarrage classique prend le relais.

Le fond et la police [Jersey 10](interface/OFL.txt) sont fournis avec le catalogue. Le lanceur lit le logo dans le jeu installé sur ta machine. Si le logo est absent, il affiche le titre pixelisé visible sur la capture.

### Survie à la carte

Tu veux explorer et cuisiner dans le même monde ? Ouvre **MODE DE JEU → Survie à la carte**. La ferme et les donjons sont déjà cochés.

| Activité | Extension | Pour commencer |
| --- | --- | --- |
| Cuisine et potager | Farmer’s Delight Refabricated | Plante tes premières cultures et prépare un repas. |
| Donjons et tavernes | Dungeons and Taverns | Cherche une taverne et son cartographe. |
| Nouveaux paysages | Terralith | Explore les montagnes et les nouveaux biomes. |
| Objectifs à réaliser | BlazeandCave’s Advancements | Ouvre **Progrès** pour choisir un défi. Les textes sont en anglais. |

1. Déplace-toi avec **Haut / Bas**. **A / croix** ou **Entrée** coche ou décoche une activité. Choisis-en au moins une.
2. Appuie sur **Start** ou descends jusqu’au bouton de validation. Le lanceur prépare les mods ensemble et te ramène sur la fiche correspondante.
3. Sélectionne la fiche avec **A**, puis choisis **JOUER**. Si CLauncher s’ouvre, appuie sur **Start**. Dans **Solo**, crée un monde en survie. Une fois J1 dans le monde, les invités rejoignent avec **Start**.

**Reprendre sa partie.** Les 15 combinaisons ont chacune leurs propres mondes. Sélectionne la fiche déjà installée ou coche de nouveau les mêmes activités dans n’importe quel ordre. Une activité seule retrouve sa fiche d’origine et ses anciennes sauvegardes. Une activité ajoutée ou retirée ouvre une autre sélection. En LAN, prépare la même combinaison sur chaque machine.

Fabric charge les mods au lancement. Retirer un mod qui ajoute des blocs ou change la génération du terrain peut rendre un monde inutilisable. Pour changer les activités, quitte Minecraft puis reviens au catalogue. Les campagnes suivent leurs propres règles et restent séparées.

### Choisir mes skins

**Avec un compte Microsoft actif**, va dans **Paramètres → Skins**. Sur la ligne **Microsoft** de J1, vérifie ton pseudo Java, ouvre la grille avec **A / croix** ou **Entrée** et choisis une tenue. Les autres profils gardent leurs propres choix, même si ton pseudo CLauncher est identique.

| Où veux-tu porter ce skin ? | De retour sur la ligne Microsoft de J1 |
| --- | --- |
| Sur cette Batocera seulement | Valide **Appliquer en local** avec **Start / Options** ou **F8**. Les joueurs en écran partagé voient ta tenue. Ton profil Java reste inchangé. |
| Sur tous tes appareils et les serveurs qui affichent les skins officiels | Appuie sur **X / carré** ou **F5** pour ouvrir **Profil Java**. Vérifie l’aperçu et le pseudo. Choisis les bras avec **Gauche / Droite**. **Annuler** est présélectionné. Sélectionne **Envoyer** avec **Haut / Bas**, puis valide avec **A / croix** ou **Entrée**. |

Garde le PNG de ton ancien skin si tu veux le remettre plus tard. **Envoyer** modifie le profil Java et laisse les réglages locaux tels quels. Le changement peut prendre un peu de temps à apparaître. [Détails sur l’envoi](COMPTES.md#changer-le-skin-de-j1)

**Pour afficher le skin officiel sur cette Batocera**, ouvre la grille de J1, choisis la première case **Skin du compte** puis **Appliquer en local**. C’est le choix par défaut. Si tu avais choisi une tenue locale, elle peut masquer ton nouveau skin tant que tu ne reviens pas à cette case.

#### Choisir les tenues locales des joueurs

Un skin change l’apparence de ton personnage. Les textures changent l’aspect du monde. **Un pseudo garde sa tenue dans tous les modes** sur ce PC. Après la mise à jour, le lanceur reprend le vestiaire de Minecraft classique. Si tu n’en avais pas, il utilise le plus récent parmi les modes installés. Les anciens fichiers restent en place.

1. Ouvre **PARAMÈTRES → Skins** ou appuie sur **LB / L1** ou **F1** à l’accueil ou dans **PARAMÈTRES**. Le premier pseudo est déjà sélectionné. Choisis le joueur avec **Haut / Bas**, puis ouvre la grille avec **A / croix** ou **Entrée**.
2. Parcours les **24 aperçus par page** (8 colonnes × 3 lignes) avec la croix directionnelle ou les flèches du clavier. Change de page avec **LB / RB** sur Xbox, **L1 / R1** sur PlayStation ou **F1 / F2** au clavier. **X / carré** ou **F5** passe au pack suivant.
3. Appuie sur **A / croix** ou **Entrée** pour choisir la tenue, activer les skins et revenir à la liste. **B / rond** ou **Échap** ferme la grille sans changer la tenue. Répète l’opération pour les autres joueurs.
4. Dans la liste des pseudos, appuie sur **Start / Options** ou **F8** pour enregistrer les choix locaux de tous les joueurs. **B / rond** ou **Échap** abandonne les choix locaux non enregistrés. La première activation télécharge CustomSkinLoader.
5. Choisis **JOUER** à l’accueil, puis appuie sur **Start** si CLauncher s’ouvre. Chaque invité doit choisir le bon pseudo en rejoignant la partie. Dans le monde, appuie sur **Haut de la croix directionnelle** ou **F5** pour voir ton personnage de dos, puis de face. Un troisième appui rétablit la vue habituelle.

**Choix rapide sans ouvrir la grille** — Sur un pseudo, **Gauche / Droite** change la tenue et **RB / R1** ou **F2** passe au pack suivant. Sur la ligne au-dessus du premier pseudo, **Gauche / Droite** active ou désactive les skins pour tous les joueurs.

Le catalogue propose **147 modèles en 14 collections**. Le lanceur installe directement 129 skins. Le vestiaire conserve tes choix précédents et tes PNG personnels. Pour passer de Mario à Spider-Man, sélectionne le pseudo qui porte Mario et appuie une fois sur **R1 / F2**.

| Collection incluse | Skins |
| --- | --- |
| Jeux vidéo | Mario, Bowser, Link, Yoshi, Zelda, Toad, Wario, Waluigi, Shy Guy, Donkey Kong, Samus Aran, Mega Man, Sonic, Reimu Hakurei, Ayano Aishi, Yuri (DDLC), Link au bouclier, Link en bleu |
| Comics | Spider-Man, Batman, Iron Man, Captain America, Deadpool, Groot, Joker, Miles Morales, Loki, Venom, Cyclope, Wolverine, Captain America 2 |
| Mangas et jeux | Goku Super Saiyan, Luffy, Sacha, Yoshi rétro, Chevaucheur, Mage azur, Hu Tao, Son Goku, Naruto Uzumaki, Itachi Uchiha, Roronoa Zoro, Zenitsu Agatsuma, Ayanokoji, Écolière rubis, Tenue écarlate, Saber en armure |
| Dessins animés | Homer Simpson, Taz, Winnie, Minion, Rick Sanchez, Peter Griffin |
| Aventure | Stormtrooper, Pirate squelette, Aviateur, Zombie, Herobrine chic, Armure de cuir, Grenouille pirate, Ghostface, Capitaine pirate, Roi du Nether, Soldat masqué, Forgeron, Bûcheron, Ombre dorée, Explorateur, Héros à la cape, Renard mage, Vieux sage, Sage en toge, Masque de nuit, Officier kaki |
| Animaux et fêtes | Père Noël, Lutine de Noël, Manchot de Noël, Ronald, Panda géant, Doge, Neko, Neko rose, Bonhomme de neige, Gorille, Chat noir, Manchot à écharpe, Canard de Noël, Grinch, Steve de Noël, Écharpe grise, Bonnet de Noël, Singe à lunettes |
| Styles | Veste rouge, Rose pastel, Gentleman, Cravate rouge, Chaîne en or, Awesome Boy, Galaxy Girl, GamerFleet, Jazzghost, Jenny Belle, Verity, Nœud papillon, Robe rose, Cardigan sable, Cheveux roses, Tablier noir, Veste crème |
| Insolites | Chat en costume, Zombie poulet, Renard chic, Pyjama renard, Zombie rose, Steve en toge, Citrouille, Canard pilote, Steve poulet, Poulet agent |
| Mode urbaine | Costume noir, Sweat bleu, Lunettes noires, T-shirt blanc, Sweat araignée, Style gothique, Creeper néon, Tenue orange, Tresses vertes, Portugal n° 7 |

Si tu as déjà copié `Skins-26.zip`, tu peux le laisser en place. Le vestiaire masque les doublons connus dans les ZIP et conserve la tenue déjà portée par chaque joueur. Pour garder une variante à part, ajoute son PNG dans `skins/mes-skins/`.

À la première ouverture, le vestiaire récupère les 18 autres PNG auprès des auteurs, les vérifie et les garde en cache. **Classiques**, **Fantastique** et **Agents** utilisent les créations d’[Alexander Tkachev](https://github.com/sasha-tkachev/minecraft-skins) et l’[ingénieur de Melanie Meier](https://github.com/MelanieMeier/minecraft-wardrobe). **Animaux** et **Ville** proviennent de [SkinStash](https://handmadeskins.com/about/). Le lanceur charge les tenues avec [CustomSkinLoader](https://modrinth.com/mod/customskinloader).

**Ajouter tes modèles.** Copie ton pack sans le décompresser dans `/userdata/saves/minecraft/skins.zip`. Tu peux aussi copier des PNG ou plusieurs ZIP dans `/userdata/saves/minecraft/skins/mes-skins/`. Les PNG Java 64 × 64 et les anciens 64 × 32 sont acceptés. Rouvre le sélecteur. Le nom de chaque ZIP sert de nom de collection et `skins.zip` apparaît sous **Mon pack**.

Les anciens fichiers `/userdata/saves/minecraft/skins/<pseudo>.png` restent disponibles sous **PNG personnel**. Le lanceur garde les exemplaires sélectionnés dans `catalogue/vestiaire/` sans modifier les originaux. Si tu changes de pseudo dans CLauncher ou ajoutes un nouvel invité en jeu, ferme le jeu puis rouvre le vestiaire pour choisir sa tenue. Chaque PC utilise ses propres fichiers.

### Personnages 3D

Cette option expérimentale utilise [Better Player Model 1.1.6](https://github.com/Zhop0rez/BetterPlayerModel/releases/tag/v1.1.6) pour Fabric 26.3. Le vestiaire propose **34 modèles dès l’installation** (quatre créations du projet et 30 choix YSM) et **22 personnages supplémentaires** dans **Wine Fox & Friends**. La grille et le grand aperçu montrent chaque personnage en entier dans une pose fixe, sans les effets des shaders.

| Chevalier | Rôdeuse | Mage | Explorateur |
| --- | --- | --- | --- |
| ![Chevalier](modeles-3d/chevalier.png) | ![Rôdeuse](modeles-3d/rodeuse.png) | ![Mage](modeles-3d/mage.png) | ![Explorateur](modeles-3d/explorateur.png) |

1. Dans **Paramètres → Skins**, ouvre **Personnages 3D** avec **Y / triangle** ou **F7**.
2. Pour ajouter les personnages bonus, choisis **Wine Fox & Friends** en bas à droite de la première page et valide avec **A / croix** ou **Entrée**. Le lanceur récupère la collection une seule fois (environ 10 Mio), crée les portraits sur ce PC puis ouvre leur première page. La même case permet d’y revenir.
3. Choisis la place J1 à J4 avec **LB / RB**, **L1 / R1** ou **F1 / F2**. Parcours les pages avec la croix directionnelle, puis valide le personnage avec **A / croix** ou **Entrée**. Tu peux garder le skin habituel sur certaines places. Le modèle suit la place dans Couchcraft, même avec un compte Microsoft.
4. Enregistre avec **Start / Options** ou **F8**. La première activation prépare le mod et Fabric API. Lance ensuite un monde et regarde le personnage à la troisième personne avec **F5**. Le chargement du modèle peut prendre quelques secondes.
5. Pour retrouver les skins et les effets d’origine, retourne dans la grille 3D, choisis **X / carré** ou **F5**, puis enregistre. Tu peux aussi choisir **Skin classique** pour une seule place.

**Compatibilité.** Tu peux mélanger les modèles YSM et les skins PNG dans une même partie. Dans **Paramètres → Lancement et graphismes**, le réglage **Animations du joueur → Fluides** conserve les animations fluides des joueurs en PNG et adapte la marche, la course, les coups d’outil et le minage aux modèles 3D compatibles. Le résultat est expérimental et varie selon le modèle. Le choix **Classiques** rétablit les animations d’origine de chaque modèle sans changer les tenues. Le corps en vue subjective et le relief se règlent par joueur.

Les modèles du vestiaire sont chargés côté client. Le lanceur ne les envoie ni au serveur ni au profil Java. Les autres PC peuvent donc afficher les skins habituels. La limite de joueurs de la carte s’applique toujours.

**Miniature du joueur en jeu.** Better Player Model peut afficher une petite copie du personnage en haut à gauche. Le lanceur la masque par défaut. Pour la retrouver, va dans **Paramètres → Lancement et graphismes → Miniature du joueur**, choisis **Oui** puis applique. Ce choix vaut pour tous les modes avec un modèle 3D. Il se réapplique au démarrage du jeu. Les FPS, la vue à la troisième personne et les portraits du vestiaire se règlent indépendamment.

**Collection YSM incluse.** Dans la grille 3D, un clic sur le stick droit (**R3 / RS** ou **F6**) affiche les 30 modèles YSM sur cinq pages. Appuie à nouveau ou utilise Retour pour revoir tous les modèles. Le filtre conserve les quatre choix en cours. Seuls les personnages choisis sont chargés au lancement.

- **Pour essayer à quatre**, sélectionne Mili, AnAn, Vivi et Gemini Glace. Pour différencier deux joueurs, essaie les renards noir et blanc. Gemini Glace utilise une texture de 256 px et Gemini Étoiles une texture de 1 024 px.
- **Star Bai (Sta)** se trouve dans Wine Fox & Friends, hors du filtre YSM. Si la collection est déjà installée, les 22 vues en pied sont recréées localement à la première ouverture sans télécharger de nouveau les modèles.
- **Hors connexion**, tous les aperçus fournis sont disponibles dès l’installation. Si une ancienne installation a perdu la vignette de Changli, Escanor, Sun Wukong ou Tokai Teio, une vue de secours de 9Minecraft peut être chargée puis conservée sur ce PC.
- [Les 30 fiches examinées et les aperçus](modeles-3d/SELECTION.md) · [Crédits et conditions de redistribution](modeles-3d/ysm/CREDITS.md). Plusieurs modèles sont réservés aux usages non commerciaux.

**Importer un modèle personnel.** Dépose un fichier `.ysm` de confiance de 16 Mio maximum dans `/userdata/saves/minecraft/skins/mes-modeles-3d/`. Pour l’aperçu, ajoute un PNG du même nom. Ferme et rouvre le vestiaire. Le mod lit le fichier au démarrage de la partie. Un format non reconnu laisse le skin habituel.

**Wine Fox & Friends.** Les personnages viennent de la version Pure Java du mod. Les fichiers de la collection restent sur le PC. Le lanceur vérifie chaque portion avant de constituer le cache. Il conserve les modèles, textures, animations, 28 bruitages, crédits et licences des auteurs. Les 26 fichiers musicaux sont exclus du téléchargement et l’appel à un disque du jeu dans une animation de MoMo est désactivé. Les danses restent présentes. Les effets sonores dépendent de la tenue et de l’action. Seuls les personnages choisis sont préparés pour la session.

**JAR complet en option.** Si tu as déjà le fichier complet, copie-le dans `/userdata/saves/minecraft/catalogue/imports/better-player-model-pure-java-1.1.6-26.3.jar`. Le lanceur contrôle son SHA-256 et le charge intact en priorité, même si la variante automatique est en cache. Les personnages sont alors accessibles directement, avec les sons du fichier local.

**Test sur Batocera.** Commence par un monde classique, assigne les quatre modèles différents et fais entrer chaque manette avec Start. Place les joueurs côte à côte, passe en vue extérieure, puis fais marcher et sauter chaque joueur. Vérifie les trois autres vues, puis fais partir et revenir un invité. Recommence avec Omega Iris si tu l’utilises. Le test simulé de quatre vues vérifie les attributions et la conservation des animations. Le rendu et les performances sur machine restent à confirmer.

### Graphismes communs à tous les modes

Ouvre **PARAMÈTRES → Lancement et graphismes**. Tu peux aussi appuyer sur **L3**, **R3** ou **F6** à l’accueil ou dans **PARAMÈTRES**. Si un clic de stick sert de Hotkey, utilise l’autre. Les choix s’appliquent à tous les modes de ce PC. Les vues partagent le même profil graphique. Tu peux régler **Corps en vue subjective** et **Skins en relief** séparément pour J1 à J4. La limite de joueurs de chaque aventure reste valable.

La deuxième ligne **Profil graphique** propose trois choix. Valide avec **A / croix** ou **Entrée**. Tu peux conserver ton réglage de FPS et de VSync pour tous les profils.

| Profil | Rendu | Distance solo | Distance à 2–4 | Simulation |
| --- | --- | --- | --- | --- |
| Personnalisé | Retrouve tes choix de moteur, textures et shaders | Selon ton réglage | Selon ton réglage | Selon le jeu |
| Réaliste | Textures au choix, Derivative 26.5 et OpenGL | 16 chunks | 12 chunks | 8 chunks |
| Ultra réaliste | Textures au choix, vue plus lointaine et effets de destruction avec Physics Mod | 32 chunks | 16 chunks | 12 chunks |

**Changer les arbres, l’herbe et les blocs**

1. Dans **Paramètres → Lancement et graphismes → Profil graphique**, choisis **Réaliste** ou **Ultra réaliste**.
2. Descends sur **Textures**. Essaie **rotrBLOCKS 128x · 3D** pour donner du volume au feuillage. À quatre, commence par **Réaliste** avec **rotrBLOCKS 128x · 2D**, plus léger. **ModernArch 128x** convient aux constructions modernes et **Optimum Realism 64x** aux blocs détaillés.
3. Si tu as choisi un autre pack que Patrix, règle **Créatures de Patrix** juste sous **Textures**. Laisse **Oui** (par défaut) pour garder les animaux de Patrix avec le feuillage de rotrBLOCKS, par exemple. **Non** conserve les créatures du pack choisi ou du jeu.
4. Valide avec **A / croix** ou **Entrée**. Pour rotrBLOCKS, confirme les conditions de l’auteur. Le lanceur mémorise un pack distinct pour **Réaliste**, **Ultra réaliste** et **Personnalisé**.

**Créatures de Patrix** est un choix commun aux deux profils réalistes. Avec **Oui**, le lanceur charge en priorité les modèles, textures et variantes de créatures disponibles dans l’archive de Patrix. Il les prépare sur ton PC et laisse les ZIP d’origine intacts. Les blocs et la végétation restent ceux du pack choisi. Le résultat en jeu reste à vérifier. Le pack complet [Patrix 32× Basic](https://www.curseforge.com/minecraft/texture-packs/patrix-32x/files/9400829), proposé par défaut, inclut déjà ses créatures. La ligne est donc masquée quand tu le sélectionnes. Pour la tenue de ton joueur, ouvre [**Paramètres → Skins**](#choisir-mes-skins).

Quel que soit le pack, les deux profils réalistes conservent [Derivative](https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166), Lithium, Continuity (correction des vitres), Entity Model Features (EMF) et Entity Texture Features (ETF). Les distances, les animations du joueur et la physique du profil restent inchangées.

Derivative conserve les cartes de normales pour les détails de surface. Les cartes spéculaires et la parallaxe restent désactivées pour éviter les artefacts rouges signalés par [Darknior](https://github.com/Darknior/Bato-Minecraft/blob/v0.5.1/docs/ultra-realism.md). Le [module de distance](bridge/distance/RenderDistance.java) réagit au passage entre une et plusieurs vues locales. Les joueurs réseau seuls ne déclenchent pas ce changement. Le serveur peut limiter la distance. Les performances à quatre restent à mesurer sur Batocera.

**Animations du joueur.** Ouvre **Paramètres → Lancement et graphismes → Animations du joueur**, choisis **Fluides**, puis valide **Appliquer** avec **A / croix** ou **Entrée**. Dans le monde, appuie sur **Haut de la croix directionnelle** ou **F5** et déplace-toi pour voir ton personnage en mouvement. Pour désactiver le mod, reviens à **Classiques** (valeur par défaut) et applique ce choix.

Le lanceur télécharge [Smooth Player Animations 2.1.0+26.3 pour Fabric](https://modrinth.com/mod/smoothplayeranimations/version/F86g7aQe) (`spa_packs`) et Fabric API si nécessaire. Le port ne distribue pas ces JAR. Le réglage agit côté client pour toutes les vues et tous les modes de ce PC, avec ou sans Patrix.

- **Skin PNG** · Smooth Player Animations anime la marche, la course et les sauts, même si un autre joueur utilise un modèle 3D.
- **Modèle 3D** · Quand au moins une place utilise un modèle, le lanceur ajoute aussi `couchcraft-motion.jar` avec **Fluides**. Cette passerelle expérimentale anime les bras et les jambes pendant la marche et la course. Elle anime aussi le bras qui frappe avec un outil ou mine un bloc, à l’arrêt comme en marchant. En vue subjective, le geste s’applique aussi aux mains que Better Player Model dessine séparément. Le résultat dépend du modèle. Manger, boire, tirer à l’arc et les autres actions spéciales gardent leurs animations d’origine, tout comme les modèles incompatibles.

Avec **Fluides**, le lanceur charge aussi [Couchcraft Animations](bridge/animations/SharedViews.java). Ce correctif conserve les mouvements de chaque vue quand Couchcraft passe d’un joueur à l’autre. Si tu avais déjà choisi **Fluides**, il suffit de mettre à jour le lanceur. Pour vérifier le résultat, fais courir J1 pendant que J2 mine avec une pioche. Observe les deux vues, puis change de caméra avec **F5** et recommence en inversant les rôles. Le rendu en écran partagé reste à confirmer sur Batocera.

Si Minecraft classique signale un conflit d’animations, ferme le jeu et mets de côté les anciens JAR concernés en les déplaçant hors de `/userdata/saves/minecraft/mods/`. Les identifiants à rechercher sont `smoothplayeranimations`, `smoothplayeranimations_lv2` et `mc_motion_matching`. Relance ensuite le jeu.

**Corps en vue subjective et skins en relief.** Les deux effets sont indépendants et sur **Non** par défaut. Dans **Paramètres → Lancement et graphismes**, **Gauche / Droite** sur l’une de ces lignes change son réglage pour tous les joueurs. Pour personnaliser un effet par place, suis ces étapes.

1. Sélectionne la ligne de l’effet et ouvre **Par joueur** avec **Y / triangle** ou **F2**.
2. Choisis la place de **J1** à **J4** avec **Haut / Bas**. Change sa valeur avec **Gauche / Droite**. À la souris, clique sur la place voulue.
3. Reviens à la liste avec **Y / triangle** ou **F2** pour régler l’autre effet. Dans le panneau, **B / rond** ou **Échap** annule les changements de la ligne.
4. Appuie sur **A / croix** ou **Entrée** pour appliquer tes choix à tous les modes. Par exemple, tu peux activer le corps pour J1 et J2 et réserver le relief à J2.

**Corps en vue subjective** permet de voir ton personnage en regardant vers le bas. Avec un modèle YSM, cet effet est expérimental. Il masque ta tête uniquement dans ta propre vue subjective. Les autres joueurs continuent de voir ton personnage en entier. Si un accessoire te gêne, désactive l’effet pour ta place. Le rendu à quatre reste à confirmer sur Batocera.

**Skins en relief** donne du volume aux détails dessinés sur la couche externe d’un skin PNG. Les modèles YSM gardent leur volume d’origine quel que soit ce réglage. Appuie sur **Haut de la croix directionnelle** ou **F5** et regarde ton personnage de près, de trois quarts. Dans **Jeux vidéo**, compare par exemple la tunique de Link à la salopette de Mario. La tunique couvre une plus grande partie du torse. Un skin sans seconde couche reste plat.

Sur Fabric 26.3, CustomSkinLoader 15.2 fournit déjà une texture lisible par 3D Skin Layers 1.12.0. Quand **Skins en relief** et **Animations du joueur → Fluides** sont activés ensemble, le lanceur ajoute automatiquement [Couchcraft Relief](bridge/relief/AnimatedLayers.java) pour que les reliefs des skins PNG suivent les mouvements, même si d’autres joueurs utilisent un modèle 3D. Il fonctionne côté client, sans modifier les PNG ni les mods d’origine. Pour comparer le rendu, garde le même skin et passe uniquement les animations sur **Classiques**. Le rendu en jeu reste à confirmer sur Batocera.

**Comparer les aperçus.** Dans **Lancement et graphismes**, sélectionne **Profil graphique**, **Shaders Complementary**, **Textures**, **Distance de rendu** ou **Qualité des shaders** si un shader est actif. Appuie sur **Y / triangle** ou **F2** pour agrandir l’aperçu de la ligne. Dans cette vue, **Gauche / Droite** parcourt les valeurs de ce seul réglage sans les appliquer. **B / rond** ou **Échap** revient au formulaire.

Les images des auteurs et de Darknior donnent une idée du rendu, qui peut varier sur ton PC. L’exemple de paysage de **Réaliste** illustre le shader Derivative. L’auteur ne précise pas les textures utilisées sur cette image. Pour la distance et la qualité, des schémas illustrent les différences. Les autres réglages, comme la limite de FPS, gardent leur explication sans aperçu.

**Voir tes propres captures.** Dans Minecraft, appuie sur **F2**. À la prochaine ouverture du lanceur, ta dernière capture illustre le profil, le pack, les animations et les effets du joueur choisis sur ce PC. Avec **Personnalisé**, les autres réglages visuels doivent aussi correspondre. Pour comparer deux packs, prends tes captures au même endroit.

Les originaux restent dans `screenshots/` et aucune capture n’est envoyée en ligne. Le lanceur place les copies dans `/userdata/saves/minecraft/catalogue/graphismes/` et conserve les huit plus récentes pour **Personnalisé** (`custom-<empreinte>.png`). L’ancienne copie `custom.png` reste sur le disque. Appuie à nouveau sur F2 en jeu pour associer une image à tes réglages actuels.

**Vagues et physique.** Ultra réaliste utilise [Physics Mod 3.2.8 public](https://modrinth.com/mod/physicsmod/version/jTBmURC6). Les vagues Ocean V3 de l’exemple nécessitent ta propre copie de `physics-mod-pro-v190b-fabric-mc-26.3.jar` dans `/userdata/saves/minecraft/catalogue/imports/`. Applique à nouveau Ultra réaliste. Le lanceur vérifie le fichier, prépare la variante Ocean V3 de Derivative sur ton PC et conserve l’archive originale. Pour retrouver l’édition publique, retire le JAR Pro des imports et valide à nouveau le profil. Le lanceur ne distribue pas l’édition Pro.

**Exceptions.** Anaglyph, Tales of Silta, Rule Zero et City of the Dead conservent leurs propres ressources et n’activent pas les deux profils réalistes. Pour les autres modes, choisis **Personnalisé** pour revenir aux réglages manuels ci-dessous. Les JAR ajoutés par ces deux profils restent dans les sessions temporaires.

Le volet de droite explique la valeur sélectionnée dès que tu appuies sur **Gauche / Droite**. Tu peux comparer les choix avant de valider. La mise à jour conserve tes réglages communs. Si tu utilisais encore des réglages par aventure, le lanceur reprend ceux de **Minecraft classique**.

| Compteur FPS | Synchronisation verticale |
| --- | --- |
| ![Affichage permanent des FPS](interface/fps.jpg) | ![Activation de la VSync](interface/vsync.jpg) |

1. Choisis un réglage avec **Haut / Bas** et change sa valeur avec **Gauche / Droite**. Pour un premier essai à quatre, sélectionne **Reimagined**, **Moyenne**, **12 chunks** et **OpenGL**.
2. Appuie sur **A / croix** ou **Entrée** pour télécharger et vérifier les composants. **B / rond** ou **Échap** annule les changements en cours. Une erreur de téléchargement conserve la sélection précédente.
3. Choisis **JOUER** à l’accueil. Si CLauncher s’ouvre, garde **26.3** et **Fabric** puis appuie sur **Start**. Une fois le monde chargé par J1, chaque invité appuie sur **Start**. Pour réduire la charge, essaie 8 chunks, la qualité faible ou Omega sans shaders.
4. Pour réinitialiser les graphismes de tous les modes, rouvre **PARAMÈTRES → Lancement et graphismes** et appuie sur **X / carré** ou **F5**, puis **A**. Ton choix de lancement direct reste inchangé. Sur une fiche installée, X / F5 sert à la mise à jour.

| Réglage | Choix et limites |
| --- | --- |
| Moteur | Couchcraft classique utilise le rendu habituel. Omega ajoute Sodium pour le terrain et Iris pour les shaders. Essaie Omega sans shaders pour comparer les performances à quatre. |
| Shaders | [Reimagined](interface/shaders.jpg) garde les nuages cubiques. Unbound privilégie un aspect plus réaliste pour le ciel et l’eau. Les deux activent Omega. Rule Zero garde les shaders désactivés. |
| Qualité | Affecte uniquement les shaders. Les ombres portent jusqu’à 96 blocs en Faible, 128 en Moyenne, 192 en Haute et 224 en Ultra. Haute ajoute les ombres des créatures. Ultra ajoute notamment des lumières colorées et des flaques. |
| Luminosité nocturne | **Naturelle** (par défaut) conserve la luminosité du shader. Essaie **Légèrement éclaircie**, **Claire** ou **Très claire** pour mieux distinguer les joueurs la nuit. |
| Profondeur de champ | Uniquement avec **Réaliste** et **Ultra réaliste**. **Premier plan net** (par défaut) mesure la distance en neuf points par vue. Le personnage et les cinq premiers blocs restent dans la zone nette. La mise au point suit le décor en douceur et le flou lointain est limité. **Cinématique** fait le point sur ta cible et floute ce qui se trouve devant et derrière. **Légère** conserve cette mise au point avec 20 % de l’intensité du flou. **Désactivée** coupe cet effet. |
| Textures | Vanilla, Faithful 32x et 64x, Stay True Updated, Optimum Realism 64x, rotrBLOCKS 128x en 2D ou 3D et ModernArch 128x. « Packs du jeu » conserve tes packs dans Minecraft classique et applique Vanilla aux autres modes. Anaglyph, Tales of Silta, Rule Zero et City of the Dead gardent toujours leurs propres ressources. |
| Distance de rendu | Réglage du jeu, 8, 12, 16, 24 ou 32 chunks. La distance de simulation reste inchangée. |
| Animations du joueur | **Classiques** (par défaut) conserve les mouvements du jeu et des modèles 3D. **Fluides** active Smooth Player Animations pour les PNG et adapte la marche, la course, les coups d’outil et le minage aux modèles 3D compatibles (expérimental). |
| Corps en vue subjective | [First-person Model 2.8.0](https://modrinth.com/mod/first-person-model/version/habJ03jb) avec Not Enough Animations 1.12.8 et Fabric API. **Y / triangle** ou **F2** pour choisir les joueurs. En jeu, **F6** agit sur toutes les vues activées. Prise en charge expérimentale des modèles YSM. |
| Skins en relief | [3D Skin Layers 1.12.0](https://modrinth.com/mod/3dskinlayers/version/Dt9uLOmM) donne du volume à la couche externe des skins PNG. **Y / triangle** ou **F2** pour choisir les joueurs. Les modèles YSM ont déjà leur propre volume. |
| API graphique | Réglage du jeu, OpenGL ou Vulkan. Vulkan active Omega. Le choix reste une préférence du jeu, selon le matériel et le pilote. Le port conserve la gestion X11 / XWayland des commandes. |
| Afficher les FPS | **Toujours** affiche le compteur natif de Minecraft pendant la partie. **Avec F3** le réserve au panneau de débogage. **Réglage du jeu** restaure le choix du mode. |
| VSync (synchro verticale) | **Activée** limite les déchirures de l’image quand tu tournes la caméra. **Désactivée** peut réduire le délai de réponse. **Réglage du jeu** restaure la préférence du mode. |
| [Limite de FPS](interface/limite-fps.jpg) | **30, 60, 90 ou 120 FPS** plafonnent le nombre d’images calculées par seconde. **Illimité** retire le plafond de Minecraft. **Réglage du jeu** restaure la valeur précédente de chaque mode. |

**Si J2 apparaît tout noir la nuit**, essaie **Paramètres → Lancement et graphismes → Luminosité nocturne → Claire**, puis valide **Appliquer**. La ligne apparaît avec **Réaliste** et **Ultra réaliste** (Derivative ou Derivative-Pro). En **Personnalisé**, active d’abord **Complementary Reimagined** ou **Unbound**. Toutes les vues partagent ce réglage, qui laisse le gamma du jeu intact. Il reste sans effet dans les modes sans shaders comme Rule Zero.

**Si ton arme est floue en vue subjective**, choisis **Paramètres → Lancement et graphismes → Profondeur de champ → Premier plan net**, puis valide **Appliquer**. Tu peux garder First-person Model et tes animations. Pour ce réglage commun à toutes les vues, le lanceur prépare une variante de Derivative sur ton PC à partir du ZIP vérifié. L’original reste intact et aucun téléchargement supplémentaire n’est nécessaire. En vue de dos, le shader utilise aussi les distances de part et d’autre du personnage pour éviter que sa tête attire la mise au point. Le shader limite le rayon de flou à deux pixels et conserve une partie de l’image nette. Pour isoler cet effet, compare avec **Désactivée** en visant le même bloc après avoir relancé le jeu.

Le compteur, la VSync et la limite de FPS sont indépendants. Les trois utilisent **Réglage du jeu** par défaut pour conserver les préférences de chaque mode. Le port utilise `debug-profile.json` pour le compteur, puis `enableVsync` et `maxFps` dans `options.txt` pour la synchronisation et la limite. Après validation, les choix s’appliquent au prochain lancement du mode.

**Sur une TV à 60 Hz**, commence par [60 FPS](interface/limite-fps.jpg). À quatre, le plafond vaut pour la fenêtre entière. Si la fréquence varie beaucoup entre 30 et 60 FPS, essaie 30 FPS pour obtenir un rythme plus régulier. Même en mode **Illimité**, la VSync ou le pilote peut encore limiter le nombre d’images affichées.

**Pour comparer deux réglages**, active **Afficher les FPS → Toujours**. Attends que le terrain soit chargé. Note les images par seconde et tourne la caméra. Quitte le jeu, change une seule option et reviens au même endroit avec le même nombre de joueurs. En écran partagé, les FPS mesurent la fluidité de la fenêtre entière. Le compteur peut se répéter dans plusieurs vues avec Couchcraft classique. Avec Omega, regarde d’abord la vue de J1.

Avec **Personnalisé**, choisis [Faithful 32x](https://modrinth.com/resourcepack/faithful-32x) sur la ligne **Textures** pour augmenter le niveau de détail ou [Stay True Updated](https://www.curseforge.com/minecraft/texture-packs/stay-true-updated/files/10464448) pour changer les bois et la végétation. Dans le portage 16× de Stay True par SuwLeBalai, Minecraft 26.3 ignore sept fichiers de blocs dont les noms contiennent des espaces. Le profil Personnalisé n’ajoute ni OptiFine ni Continuity. Les textures connectées restent à tester.

#### Textures détaillées

![Choix du feuillage 3D de rotrBLOCKS dans Lancement et graphismes](interface/textures.jpg)

Choisis **Paramètres → Lancement et graphismes → Textures**. Fais défiler les choix avec **Gauche / Droite**, puis valide avec **A / croix** ou **Entrée**. Le lanceur récupère le pack choisi auprès de l’auteur, vérifie sa taille et son empreinte, puis le conserve en cache. Si tu actives **Créatures de Patrix**, il récupère aussi Patrix si nécessaire. Le changement s’applique au prochain lancement. Il ne crée ni mode de jeu ni copie du monde.

| Pack gratuit pour Java 26.3 | Téléchargement | Conseils |
| --- | ---: | --- |
| [Faithful 64x, Release 15](https://modrinth.com/resourcepack/faithful-64x/version/6QfM0mZq) | 18,5 Mio | Profil Personnalisé uniquement. Garde le style d’origine avec des détails plus fins. Bon premier essai à quatre. |
| [Optimum Realism 64x, R4.2.3](https://modrinth.com/resourcepack/optimum-realism/version/7L50ruc8) | 74,5 Mio | Blocs réalistes. Certains [effets avancés](https://optimumrealism.com/installation) nécessitent des mods supplémentaires que le port n’installe pas. |
| [rotrBLOCKS 128x, V89 2D](https://modrinth.com/resourcepack/rotrblocks/version/gYECQJlq) | 188,6 Mio | Feuillage plat, préférable pour commencer en écran partagé. |
| [rotrBLOCKS 128x, V89 3D](https://modrinth.com/resourcepack/rotrblocks/version/QKS1LuEc) | 189,4 Mio | Feuillage en volume, plus exigeant dans les forêts. Essaie Omega Iris. |
| [ModernArch 128x, v5.0.1](https://modrinth.com/resourcepack/modernarch/version/HeRGAuwe) | 243,7 Mio | Matériaux détaillés pour les constructions modernes. Si le jeu n’arrive pas à charger ses textures, reviens au 64x. |

Les textures fonctionnent indépendamment du choix des shaders. Avec **Complementary Reimagined** ou **Unbound**, le lanceur sélectionne le format de matériaux labPBR pour Optimum Realism, rotrBLOCKS et ModernArch. La parallaxe reste coupée en qualité **Faible** et **Moyenne**. Les niveaux supérieurs reprennent ton réglage de parallaxe ou le comportement par défaut du shader. Les effets et la fluidité à quatre restent à vérifier sur ta machine.

Les ZIP restent sur les dépôts des auteurs. [Faithful Resource Pack](https://faithfulpack.net/) publie Faithful 64x sous sa [licence](https://faithfulpack.net/license). Utilise les éditions gratuites à titre personnel. Avant d’installer une variante de rotrBLOCKS, le lanceur demande d’accepter les [conditions d’illystray](https://illystray.com/terms/).

#### Moteur Omega

Le mode Omega reprend les versions de [Darknior](https://github.com/Darknior/Bato-Minecraft/tree/v0.5.1) pour [CouchcraftOmegaIris lab.8](https://github.com/Darknior/CouchcraftOmegaIris/releases/tag/lab-v0.4.4), [Iris lab.2](https://github.com/Darknior/Iris/releases/tag/lab-v0.2.0) et [Sodium lab.2](https://github.com/Darknior/Bato-Minecraft/releases/tag/v0.2.0). Le port charge ces trois JAR avec Fabric API dans le dossier de la session. Le JAR original de Couchcraft reste en place. Dans Minecraft classique, les autres JAR personnels sont repris dans cette session et peuvent affecter la compatibilité. Évite de cumuler les moteurs ou les mods de manette.

Les deux styles utilisent le même [ZIP officiel Complementary Unbound r5.10.1](https://modrinth.com/shader/complementary-unbound/version/6R8q1g3h). Le menu Iris affichera donc ce nom même en mode Reimagined. Le port définit `SHADER_STYLE` et les options de qualité dans le fichier `.zip.txt` adjacent. Les choix explicites du lanceur sont réappliqués au lancement.

Le dossier `/userdata/saves/minecraft/catalogue/graphismes/` contient les téléchargements vérifiés et, après validation, tes réglages communs dans `global.json`. Les fichiers `*.origine.json` mémorisent les valeurs à restaurer dans chaque mode. Garde-les en place. Pour réparer le cache, ouvre **Lancement et graphismes** et valide à nouveau. Si le jeu reste noir après un changement, essaie OpenGL ou réinitialise les graphismes. Depuis SSH, jeu fermé, cette commande rétablit les graphismes par défaut de tous les modes.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py graphismes classic --defaut
```

### Guide intégré

Depuis l’accueil, choisis **AIDE** ou appuie sur **F3**. Tu retrouves la même présentation et les icônes de manette que dans **MODE DE JEU**. Utilise **Haut / Bas** pour choisir une rubrique et **Gauche / Droite** pour faire défiler le texte. La première rubrique explique comment installer Minecraft et entrer dans ton premier monde. Les suivantes couvrent les commandes, l’écran partagé, le LAN, **Online avec VoxLink**, le **Chat vocal**, les fichiers, les mises à jour et le dépannage. La rubrique **Installer le port** contient la commande SSH pour une autre machine.

Dans **MODE DE JEU**, appuie sur **Gauche** ou **F3** pour ouvrir le guide de la fiche affichée. Tu peux consulter les conditions d’installation, les dépendances, les premiers objectifs et les limites de chaque profil, même avant le téléchargement. Le catalogue propose les contenus prévus pour Minecraft Java 26.3 avec Fabric. **B / rond** ou **Échap** revient à l’écran depuis lequel tu as ouvert le guide. La consultation fonctionne hors ligne.

### Choisir une aventure à quatre

Dans **MODE DE JEU**, clique sur **Campagnes à 4** ou utilise le raccourci de filtre. Les boutons **Solo**, **2 joueurs**, **3 joueurs** et **4 joueurs** couvrent tous les genres. Le filtre **Imports** réunit Rule Zero et BetterEnd. Ces fiches apparaissent aussi dans **Tous** quand le fichier requis est présent ou que la fiche est installée. Le filtre reste sélectionné pendant la consultation du guide et l’installation. Il ne connecte aucune manette.

Chaque fiche indique le nombre de joueurs locaux visé, le split, le LAN, la durée, la langue du contenu, la difficulté et des conseils pour jouer en famille. Les durées estimées, la difficulté et les recommandations familiales sont indicatives. Une compatibilité « À confirmer » demande encore une partie réelle sur Batocera. Le guide précise ce qui a été vérifié.

| Campagne | Départ et progression | Installation |
| --- | --- | --- |
| **Les lettres de minuit** | FR · Quatre joueurs requis. Déchiffrez les lettres de Léonie en associant des objets aux quatre postes de tri. Environ 25 à 50 min. | Automatique |
| **La boussole des brumes** | FR · Quatre joueurs requis. Suivez la piste de Nori, traversez un gué puis remontez des galeries au sommet. Environ 45 à 90 min. | Automatique |
| [The Last Adventure](https://github.com/jannispkz/mc-the-last-adventure) | EN · Six portes, six épreuves et deux combats de boss. Le groupe doit progresser ensemble. | Automatique |
| [New in Town](https://modrinth.com/datapack/new-in-town) | EN · Fondez et défendez une colonie. Ramassez une bûche et ouvrez le livre *Town Charter* sur un terrain dégagé, loin de l’eau. | Automatique, version 2.27.1 |
| [Rule Zero](https://www.curseforge.com/minecraft/worlds/rule-zero/files/10306543) | EN · Cinq chapitres, 20 à 30 min. Flashs et vue inversée. Le lanceur désactive les shaders pour cette carte. Attendez tous les invités avant de sonner la cloche. | ZIP local 1.0.1 |
| [Ultimate Warrior · City of the Dead](https://www.planetminecraft.com/project/ultimate-warrior-city-of-the-dead/) | EN à confirmer · Explorez une ville infestée de zombies. Choisissez la campagne coop. | Automatique, version 1.1.5 |
| **Le phare de Brume** | FR · Rallumez le phare. Chaque joueur valide ses six objectifs. | Automatique |
| **La fête du moulin** | FR · Partagez les récoltes pour sauver le banquet. Progression individuelle. | Automatique |

**Pour les deux histoires à quatre uniquement**, créez un monde normal en survie. Le mode Paisible convient. Lisez le chat et rapprochez-vous à quatre. Chaque joueur tient sa pièce en main principale. Le chapitre se valide lorsque les quatre conditions sont réunies au même instant. Aucun objet n’est consommé. La partie attend si le nombre de joueurs hors spectateurs est différent de quatre. Le chapitre reste enregistré dans le monde. Créez un autre monde pour recommencer après l’épilogue.

**City of the Dead** se télécharge depuis le Google Drive d’UpsetNoodles. Sélectionnez **Installer** puis lancez la fiche avec **Start**. En Solo, ouvrez **Ultimate Warrior [1.1.5]** et choisissez la campagne coop. Si vous avez déjà le ZIP original, déposez-le dans `/userdata/saves/minecraft/catalogue/imports/` sous le nom `Ultimate Warrior [1.1.5].zip`. Le lanceur accepte aussi le nom précédent `ultimate-warrior-city-of-the-dead-52463-v1.1.5.zip` si le fichier est identique. Il vérifie la taille et l’empreinte SHA-512 avant l’extraction. Un monde déjà commencé reste en place.

Dans **MODE DE JEU → Imports**, **Rule Zero** nécessite le ZIP original avec sa bande-son et ses ressources. Ouvrez la fiche et sélectionnez **Attendre le fichier**. Copiez `RuleZero-26.3.zip` depuis la page de l’auteur dans `/userdata/saves/minecraft/catalogue/imports/`. S’il est déjà présent, choisissez **Installer**. Le lanceur vérifie les chemins, la présence d’un seul monde Java 26.3 et le pack intégré pour les invités LAN. Il ne dispose pas d’une empreinte de référence pour ce ZIP.

### Autres contenus à la demande

| Profil | Point de départ |
| --- | --- |
| [Anaglyph](https://github.com/Ctarron/Anaglyph/releases/tag/v1.1.4) | Carte pour deux, 30 à 45 min d’énigmes. Le pack de ressources utile en LAN est inclus. |
| [BlazeandCave’s Advancements](https://modrinth.com/datapack/blazeandcaves-advancements-pack) | Plus de 1 000 objectifs. Le numéro 1.21.1 du pack de Cavinator1 correspond ici à Minecraft 26.3. |
| [Advancement Recipes](https://modrinth.com/datapack/advancement-recipes) | Débloque les recettes en terminant des quêtes. |
| [Dungeons and Taverns](https://modrinth.com/datapack/dungeons-and-taverns) | Explore des donjons et cherche des trésors. |
| [Qraftyfied](https://modrinth.com/datapack/qraftyfied) | Découvre des structures inédites. |
| [Terralith](https://modrinth.com/mod/terralith) | Pars explorer les biomes avec Lithostitched. |
| [BetterNether](https://modrinth.com/mod/betternether) | Franchis le portail du Nether. WunderLib, WorldWeaver et BCLib sont installés avec le profil. |
| [Farmer’s Delight Refabricated](https://modrinth.com/mod/farmers-delight-refabricated) | Cultive et cuisine à plusieurs. |
| [Tales of Silta 2.2](https://modrinth.com/datapack/tales-of-silta/version/ToS-2.2-for26.3) | Sorts et combats de boss en survie. Le lanceur installe Fabric API, le datapack et les visuels requis. |
| [The Twilight Forest](#the-twilight-forest) | Installation automatique avec bruitages et complément français. Ouvre un portail vers une nouvelle dimension, explore ses donjons et bats des boss pour accéder à de nouvelles régions. |

Dans **Le phare de Brume** et **La fête du moulin**, suis le chat et le menu **Progrès**. Si un objet est déjà en ta possession, dépose-le dans un coffre et reprends-le. Fabric API charge les données dans les profils concernés dès la création du monde.

### The Twilight Forest

Le [portage non officiel Re26 pour Fabric 26.3, version 4.8.4219](https://github.com/Lonmo0208/Twilightforest-Re26/releases/tag/Fabric-26.3-4.8.4219) ajoute une dimension à ton monde. Tu y accèdes par un portail que tu construis en survie.

1. Dans **MODE DE JEU → Tous → The Twilight Forest**, choisis **Installer** avec **A / croix** ou **Entrée**. Le lanceur prépare le mod avec ses bruitages, Fabric API et Fabric Loader **0.20.0 ou supérieur**. Forge Config API Port est déjà inclus.
2. Sélectionne **Français** dans les paramètres de langue pour profiter du complément qui traduit le carnet d’explorateur, les objectifs, les menus, les noms et les sous-titres du mod.
3. Dans **Solo**, crée un monde en survie. Creuse un bassin de **2 × 2** sur un bloc de profondeur et remplis-le d’eau. Plante une fleur sur chacun des **12 blocs de terre** du pourtour, y compris les coins. Jette **un diamant** dans l’eau. Après l’éclair, entre dans le portail.
4. Cherche le **Nâga** dans sa cour, puis suis les objectifs dans **Progrès**. Rouvre toujours ce monde avec cette fiche.

**Téléchargement automatique.** Le lanceur demande uniquement les portions du JAR qui excluent les neuf morceaux de musique. Si le serveur refuse la lecture partielle, l’installation s’arrête. Réessaie plus tard ou utilise ton original complet.

**Pour garder les musiques**, copie le [JAR original](#fichiers-des-auteurs) intact dans `/userdata/saves/minecraft/catalogue/imports/`, puis choisis **Installer**. Si la fiche est déjà installée, choisis **Mettre à jour** avec **X / carré** ou **F5**. Le lanceur vérifie la taille et l’empreinte SHA-256 du JAR. Il privilégie un original valide, même si tu l’as renommé en gardant l’extension `.jar` ou s’il se trouve déjà dans le dossier `mods/` du profil classique. Une mise à jour conserve le JAR complet déjà installé et tes mondes.

L’écran partagé, le LAN et VoxLink restent à tester sur Batocera. En réseau, installe la même version sur chaque PC.

Le [complément français](twilightforest-fr.json) adapte et complète les [textes de TeamTwilight et des contributeurs de Re26](https://github.com/Lonmo0208/Twilightforest-Re26/tree/Fabric-26.3-4.8.4219/src/main/resources/assets/twilightforest/lang). Il reprend la [licence CC BY-NC-SA 4.0 des ressources](https://github.com/Lonmo0208/Twilightforest-Re26/blob/Fabric-26.3-4.8.4219/ASSET_LICENSE). Il s’applique uniquement à cette fiche, par-dessus les textures sélectionnées.

### Fichiers des auteurs

**Tales of Silta** s’installe avec A depuis Modrinth. Pour le pack graphique, le lanceur demande uniquement les portions contenant les visuels, sans les pistes musicales. Il vérifie la réponse partielle du serveur, la version, les empreintes des portions et le ZIP préparé sur Batocera. Si le serveur refuse une lecture partielle, l’installation s’arrête. Réessaie plus tard ou utilise ton ZIP original.

**[BetterEnd 26.303.0](https://modrinth.com/mod/betterend/version/bJL5FcNQ)** utilise un JAR qui inclut des musiques. Les [conditions de Team BetterX](https://github.com/quiqueck/BetterEnd/blob/release/26.3/LICENSE.ASSETS) prévoient de conserver ses ressources dans le JAR officiel intact. Son téléchargement reste manuel.

1. Dans **MODE DE JEU → Imports → BetterEnd**, choisis **A · Attendre le fichier**. Tu peux annuler avec **B** ou **Échap**.
2. Copie le JAR indiqué ci-dessous dans `/userdata/saves/minecraft/catalogue/imports/`, accessible par le partage **saves → minecraft → catalogue → imports**. Garde le fichier intact. Le catalogue peut également réutiliser un exemplaire déjà présent dans le dossier `mods/` du profil classique.
3. Le lanceur vérifie la taille et le SHA-512, puis installe le profil avec Fabric API, WunderLib, WorldWeaver et BCLib. Si le JAR est déjà présent à l’ouverture du menu, appuie simplement sur **Installer**.

| Profil | Original dans `catalogue/imports/` | Utilisation |
| --- | --- | --- |
| BetterEnd | `better-end-26.303.0-fabric.jar` | Requis. Un exemplaire renommé en .jar est aussi reconnu. |
| The Twilight Forest | `twilightforest.re26-26.3-4.8.4219-fabric.jar` | Facultatif pour les musiques. Portage Re26 pour Fabric uniquement. |
| Tales of Silta | `resourcepack_tales_of_silta_26.3.zip` | Facultatif. Le datapack reste automatique. |

Si tu disposes du ZIP complet de Tales of Silta, garde le nom indiqué et dépose-le avant l’installation ou la mise à jour avec **X / F5**. Les originaux déjà installés restent utilisables. Les fichiers d’une autre version ou modifiés sont refusés.

### Données, mises à jour et LAN

**Retrouver les anciens mondes.** La mise à jour copie une fois les mondes des anciennes fiches Skins locaux, Faithful 32x, Stay True Updated et Super Mario Mash-up dans **Minecraft classique → Solo**. Le dossier de chaque copie commence par le nom de l’ancienne fiche entre crochets. Le nom donné au monde dans Minecraft reste identique. Un numéro distingue les dossiers en cas de conflit. Continue ta partie sur la copie.

Les originaux restent sous `/userdata/saves/minecraft/catalogue/profils/`, dans `skins/saves/`, `faithful/saves/`, `staytrue/saves/` et `mario/saves/`. Prévois assez de place pour les copies. Le programme signale en SSH les dossiers qu’il ne peut pas copier, par exemple si un monde contient un lien symbolique. Après correction, relance l’installation. Le dossier `catalogue/mondes-repris/` garde la trace des copies terminées pour ne pas les recréer à chaque mise à jour.

- Chaque profil utilise `/userdata/saves/minecraft/catalogue/profils/<id>/`. Les mondes sont dans `saves/`, les paramètres dans `config/` et le journal dans `logs/latest.log`. Les profils invités du jeu classique sont copiés à la première préparation. Les modifications ultérieures sont indépendantes.
- Les cartes existantes ne sont jamais réécrites lors d’une mise à jour ou d’une réinstallation. Une mise à jour sauvegarde les mondes, les paramètres et le manifeste dans `catalogue/sauvegardes/`. Prévois l’espace nécessaire. Le retrait des extensions laisse les mondes et réglages en place.
- Les fichiers téléchargés proviennent des projets d’origine. Les versions, les licences déclarées et les empreintes sont dans [catalogue.lock.json](catalogue.lock.json). Les ZIP de données sont adaptés localement en modules de ressources. Les JAR et les cartes des auteurs ne sont pas redistribués dans ce dépôt.
- Une mise à jour du lanceur peut proposer de nouveaux contenus. Utilise **X / F5** pour appliquer la version proposée ou réparer un profil. Le catalogue ne choisit pas automatiquement le dernier mod paru.
- Les paramètres JVM des profils isolent les JAR de `.session/mods` des optimisations de CLauncher. Les dossiers `.session`, `.actif` et leurs cibles sont gérés par le port. Garde tes ajouts personnels dans le profil classique.
- Les [réglages du réseau local](#réseau-local) se trouvent dans `/userdata/saves/minecraft/catalogue/reseau.json`. Les mondes restent sur le PC hôte et chaque PC installe ses propres mods.

### Retour au lancement habituel

Ferme Minecraft et CLauncher puis utilise cette commande. Elle rétablit l’entrée classique en conservant les profils.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py retirer
```

Pour consulter la liste ou installer un profil par SSH, utilise le même programme avec `lister` ou `ajouter anaglyph`. Pour ouvrir un profil directement depuis SSH, utilise `jouer anaglyph` ou `jouer classic`.

### Vérifications

La commande `python3 -m unittest discover -s tests -v` couvre le menu, les filtres, le guide, les événements de la manette, les histoires, les dépendances, les empreintes, les imports et le retour arrière, sans réseau. Le catalogue comporte 17 profils automatiques, 2 imports et 11 combinaisons supplémentaires de plusieurs activités. Les quatre histoires en français et New in Town ont passé le contrôle de chargement des données sous Java Edition 26.3. Les menus et les changements de langue ont été essayés sous GTK dans les cinq langues, en 720p et 1080p avec quatre manettes simulées. Les tests de données et de résolution Fabric ne valident pas le rendu, les mixins ou les manettes physiques. Pour essayer les quatre vues, choisissez Les lettres de minuit et vérifiez la reprise du chapitre après le départ puis le retour de J4.

Avec un JDK 21, `python3 bridge/animations/check.py` reconstruit le complément d’animations, compare le JAR et simule les arrivées et les départs de J2 à J4. Ajoute le chemin du JAR officiel de Smooth Player Animations en argument pour vérifier aussi son empreinte et les deux méthodes ciblées. Après une modification, reconstruis avec `python3 bridge/animations/build.py` et reporte le SHA-256 du JAR dans `graphismes.py`.

Pour le relief, `python3 bridge/relief/check.py` vérifie le JAR et les six parties du skin sur quatre vues simulées. Passe le chemin du JAR de Smooth Player Animations en argument pour contrôler aussi la signature du second passage de rendu. Pour reconstruire ce complément, utilise `python3 bridge/relief/build.py` puis actualise `RELIEF_HASH` dans `graphismes.py`.

#### Essai vocal à réaliser sur deux Batocera

1. Vérifie la jauge de chaque micro, puis démarre un salon privé dans **Minecraft classique** avec **Groupe** chez l’hôte. Vérifie que le son passe dans les deux sens en maintenant **Hotkey + L3** et que le silence revient au relâchement.
2. Ajoute une manette chez l’hôte. Vérifie que les joueurs de ce PC partagent le même micro. Éloigne les personnages sur les deux machines et vérifie que la discussion continue.
3. Relance avec **Proximité** et **À la voix**. Essaie la sourdine, puis vérifie que le volume diminue avec la distance. Termine par une connexion avec le vocal désactivé sur le PC invité.

#### Essai Online à réaliser sur deux Batocera

1. Utilise deux connexions Internet distinctes. Sélectionne **Minecraft classique** sur les deux PC, puis crée un salon privé avec mot de passe sur un monde d’essai. Pour **Profils locaux VoxLink**, vérifie que **Non** est sélectionné, choisis **Oui** et confirme avec **Autoriser et jouer**. Si les deux PC utilisent `Joueur1`, vérifie que le formulaire propose un pseudo invité différent.
2. Sur le PC invité, vérifie que le salon n’apparaît pas dans la liste publique. Essaie un mauvais mot de passe puis relance **Online VoxLink** avec le bon. Vérifie que le mod affiche la tentative de connexion dans Minecraft. Vérifie que le jeu rejoint le monde de l’hôte et que les deux joueurs se voient. Essaie ensuite une deuxième manette chez l’hôte.
3. Quitte le monde hôte et vérifie que l’invité est déconnecté. Ouvre un autre monde dans la même session et vérifie que l’ancien code ne permet pas de le rejoindre.
4. Recommence avec une combinaison de **Survie à la carte** jamais lancée sur ces PC. Passe directement de la fiche à **ONLINE → Online VoxLink**. Vérifie que **Profils locaux VoxLink** est revenu sur **Non** avant de choisir de nouveau **Oui**. Vérifie que le pseudo invité est conservé et que **JOUER** a gardé le pseudo local. Vérifie qu’un salon public d’une autre combinaison reste masqué, puis teste la même sélection des deux côtés.
5. Si tu souhaites tester la liste publique, utilise uniquement le monde d’essai. Annule une première publication, puis confirme la suivante. Vérifie la sauvegarde, la présence du salon sur le second PC et sa disparition après fermeture.

## Commandes à la manette

| Action | Commande |
| --- | --- |
| Déplacer le pointeur dans CLauncher | Stick gauche ou croix directionnelle |
| Déplacer le pointeur dans les menus Minecraft | Stick gauche |
| Cliquer | **A** sur Xbox ou **✕** sur PlayStation |
| Lancer **Play** depuis CLauncher | **Start / Options** |
| Ouvrir ou fermer le clavier virtuel | **Hotkey + Select** ou **Hotkey + R1** si Hotkey et Select sont associés au même bouton |
| Revenir à EmulationStation | **Hotkey + Start / Options** ferme Minecraft et CLauncher |

Pour utiliser le clavier virtuel, sélectionne d’abord le champ de texte avec J1. Déplace-toi avec la croix ou le stick gauche, valide avec **A / ✕**, ferme avec **B / ○**. Couchcraft affiche son propre clavier pour les profils invités.

## Écran partagé et LAN

- **Sur la même machine**. Avec J1, crée ou ouvre un monde en **Solo**. Une fois dans le monde, appuie sur **Start / Options** sur la manette de J2 et sélectionne son profil. Si tu dois attribuer une manette libre à J1, appuie sur **View / Create** sur cette manette.
- **Si une manette s’éteint en jeu**, rallume-la et attends une seconde. Si sa vue est toujours là et que la manette est reconnue, elle reprend sa place. Si deux manettes ne peuvent pas être distinguées, la reprise automatique peut être impossible. Pour reprendre J1 avec une manette libre, utilise **Select / View** ou **Create**. **Start / Options** peut ouvrir le choix d’un nouvel invité.
- **Depuis une autre machine**. Les mondes solo s’ouvrent automatiquement au LAN. Rejoins le monde dans **Multijoueur** sur une machine du même réseau avec une version Minecraft compatible. Si le monde ne s’affiche pas dans la liste, utilise **Connexion directe** avec l’adresse IP de l’hôte et le port indiqué dans le chat.
- **Désactiver l’ouverture automatique au LAN**. Dans **Paramètres → Réseau**, sélectionne **Ouverture LAN automatique → Non** et enregistre. Réactive-la pour héberger un salon VoxLink.

## Mondes, mods et packs

Les données du jeu sont dans **`/userdata/saves/minecraft`**. Tu peux y accéder depuis le partage **saves → minecraft** et y ajouter tes contenus quand Minecraft est fermé.

| Chemin relatif | Contenu |
| --- | --- |
| `saves/` | Mondes Minecraft |
| `saves/<monde>/datapacks/` | Datapacks d’un monde |
| `mods/` | Mods compatibles avec Fabric et la version de Minecraft installée |
| `resourcepacks/` | Packs de ressources à activer dans le jeu |
| `config/` | Réglages des mods |
| `screenshots/` | Captures d’écran |

Le lanceur et Java sont installés dans `/userdata/system/minecraft-couchcraft`. Le port utilise son propre dossier et son propre Java.

## Mises à jour et dépannage

Le [lanceur et son catalogue](#mises-à-jour-du-lanceur) suivent le canal choisi lors de l’installation. Le port vérifie séparément, au maximum une fois par jour, les correctifs compatibles de **Couchcraft 0.2.x** et de **Temurin 25**. La version de Minecraft et celle de CLauncher sont fixées par la release.

Pour vérifier l’installation ou déclencher manuellement la recherche de correctifs, utilise les commandes suivantes, avec Minecraft et CLauncher fermés.

```sh
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py verifier
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py mettre-a-jour
```

| Journal | Emplacement |
| --- | --- |
| Minecraft | `/userdata/saves/minecraft/logs/latest.log` |
| CLauncher | `/userdata/system/minecraft-couchcraft/home/.clauncher/logs/` |
| Manette dans CLauncher | `/userdata/system/minecraft-couchcraft/manette-clauncher.log` |
| Clavier virtuel | `/userdata/system/minecraft-couchcraft/clavier-virtuel.log` |

Couchcraft classique désactive Sodium et Iris. Le mode Omega du catalogue charge ses versions adaptées. Si les raccourcis manette ne répondent pas, vérifie l’affectation de **Hotkey**, **Start** et **Select** ou **R1** dans EmulationStation.

## Projets utilisés

- [CLauncher](https://github.com/chepupel123/CLauncher)
- [Couchcraft](https://github.com/zortos293/Couchcraft)
- [VoxLink Fabric](https://modrinth.com/mod/voxlink/version/1yxkyz6M) pour les salons Online VoxLink
- [Fabric](https://fabricmc.net/)
- [Eclipse Temurin](https://adoptium.net/)
