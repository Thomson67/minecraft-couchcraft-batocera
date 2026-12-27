# Pont Online de Couchcraft

Le port charge `couchcraft-online.jar` pour les sessions Online avec VoxLink Fabric **1.2.4-26.3**. Le JAR contient le point d’entrée de Couchcraft, un mixin pour le démarrage du pont TCP hôte et leurs deux fichiers de configuration. Le JAR officiel de VoxLink reste intact.

## Démarrage

- Le lanceur envoie une demande de lancement dans un tube anonyme sous Linux. Il ferme l’écriture avant de démarrer la JVM. Seule la JVM reçoit le descripteur de lecture, dont le numéro figure dans `COUCHCRAFT_ONLINE_FD`. Le jeu doit avoir accès à `/proc/self/fd`.
- Côté hôte, le pont attend que le serveur intégré du premier monde ait ouvert son port LAN. Il appelle alors `RoomManager.createRoom` une seule fois avec ce port, la visibilité choisie et les règles d’accès du serveur. Un mot de passe impose une partie privée. Quitter ce monde ferme le salon, même si sa création se termine tardivement.
- Côté invité, le pont ouvre `AttemptingJoinScreen` sur l’écran titre. Le mod pilote la connexion. Le pont vérifie le repère du profil quand les informations du salon sont disponibles. Si le profil diffère pendant la tentative, il ferme cet écran. Après l’entrée dans le monde, le pont dépose le code, le nom et un indicateur de protection dans le répertoire temporaire privé `COUCHCRAFT_ONLINE_DIR`. Le lanceur valide ces données, actualise l’historique à la sortie du jeu et supprime le répertoire.
- Le nom annoncé comporte un repère de profil, un espace et le nom choisi par l’hôte. La première lettre indique la présence du vocal. Les sept caractères suivants identifient la version, le mode et les mods de jeu. Ce filtre facilite la recherche et ne garantit ni la compatibilité des imports personnels ni l’identité des participants.
- La [passerelle vocale](voice/README.md) utilise le transport natif de VoxLink quand le vocal est activé.

## Choix des profils locaux par l’hôte

Par défaut, le pont conserve la politique du monde. Si l’hôte choisit **Profils locaux VoxLink → Oui** puis confirme, le lanceur ajoute à la demande sa portée privée ou publique et deux messages traduits. Le pont refuse cette extension pour un invité ou si la visibilité diffère. L’option ne modifie aucun fichier de comptes ou de configuration. Un refus explicite dans la configuration de VoxLink reste prioritaire.

L’ouverture LAN automatique précède la création du salon. Le pont attend donc le succès de la création avant d’appliquer au serveur intégré le réglage de profils locaux prévu par VoxLink. Il vérifie le monde, le port, la propriété du salon, sa visibilité et la présence éventuelle d’un mot de passe. Le message en jeu précède l’affichage du code.

Ce réglage s’applique aussi aux connexions LAN directes. Un pseudo ne garantit aucune identité et un mot de passe VoxLink ne couvre pas le LAN. Le pont rétablit le réglage initial s’il l’a changé, à la fermeture ou au remplacement du salon, au changement de monde ou à la perte des conditions confirmées. La restauration concerne les nouvelles connexions. Quitte le monde pour déconnecter tous les joueurs.

## Démarrage du pont TCP hôte

VoxLink 1.2.4 peut lancer la tâche qui accepte les connexions avant d’avoir signalé que le pont est actif. La tâche quitte alors sa boucle et le système garde les connexions en attente. Le salon reste visible et Minecraft finit par afficher un délai de connexion expiré.

À l’entrée de `P2PBridge.acceptHostConnections`, le mixin attend que VoxLink indique un pont actif et le port correspondant au socket. Cette attente se déroule sur la tâche d’écoute et dure au maximum deux secondes. Elle cesse si le socket se ferme ou si la tâche est interrompue. VoxLink conserve sa propre boucle d’acceptation, ses ports et ses délais réseau.

Sur l’hôte, cherche ces messages dans le `game.log` de la session en cours.

- `Host TCP listener ready` indique que la boucle peut démarrer. `P2P client connected` confirme ensuite que le pont a accepté une connexion.
- `Host TCP startup timed out` indique que le pont n’a pas annoncé son état à temps. Ferme le monde et recrée le salon depuis Online.
- `P2P->MC first data` puis `MC->P2P first data` indiquent des échanges dans les deux sens. Seule l’entrée du joueur dans le monde valide la jonction.

## Vérification hors jeu

Exécute ces commandes depuis la racine du dépôt sous Linux avec un JDK 21.

```sh
python3 bridge/build.py
python3 bridge/check.py
```

Le contrôle reconstruit le JAR et exécute ses scénarios sur des doubles locaux. Il vérifie les deux ordres de démarrage, la fermeture, l’interruption et l’expiration de l’attente sans ouvrir de port réseau. Les classes de simulation restent dans un dossier temporaire. Après une modification, mets à jour l’empreinte SHA-256 du JAR dans `online.py`.

Pour contrôler aussi les signatures des API et celle de la méthode ciblée par le mixin, ajoute les chemins des deux JAR officiels. Le contrôle utilise `javap` en lecture seule.

```sh
python3 bridge/check.py /chemin/voxlink.jar /chemin/fabric-api.jar
```

Un essai en jeu sur deux Batocera reste nécessaire pour valider la connexion et le vocal.
