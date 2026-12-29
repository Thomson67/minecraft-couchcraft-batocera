# Raccourci vers les serveurs Java

Le lanceur ajoute `couchcraft-servers.jar` à la session **Online Microsoft**. Ce mod client Fabric 26.3 n’utilise ni VoxLink ni Fabric API. Il ne lit aucun identifiant, ne choisit aucun serveur et n’établit aucune connexion.

Au premier écran titre, après le chargement, le mod vérifie que Minecraft autorise le multijoueur et cherche un seul bouton Internet visible et actif. Il reconnaît les clés `menu.multiplayer` et `couchcraft.network.internet` dans toutes les langues. Il appelle le bouton existant une fois. Le jeu garde ses avertissements et les restrictions du compte, puis affiche sa liste de serveurs. [Omega Iris lab-v0.4.4](https://github.com/Darknior/CouchcraftOmegaIris/blob/lab-v0.4.4/src/main/java/dev/couchcraft/mixin/NetworkTitleMixin.java) ouvre ainsi son propre navigateur.

Si l’interface diffère ou si le bouton est désactivé, le menu reste sous le contrôle du joueur. Sur l’écran titre, choisis **Jouer online** avec Omega ou **Multijoueur** avec le moteur classique si le bouton est disponible. Revenir au titre ne déclenche aucune réouverture.

## Contrôle hors jeu

Depuis la racine du dépôt, avec le JDK 21, lance `python3 bridge/servers/check.py`. Le script recompile le mod dans un dossier temporaire, compare le JAR puis simule le premier affichage et le retour au menu, les restrictions de compte, le changement d’écran et les boutons absents, ambigus ou inaccessibles. Le test en jeu reste nécessaire pour vérifier les menus sur Batocera.

Pour reconstruire le fichier distribué, lance `python3 bridge/servers/build.py` puis actualise l’empreinte SHA-256 dans le lanceur.
