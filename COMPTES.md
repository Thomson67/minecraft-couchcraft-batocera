# Activer la connexion Microsoft sur Batocera

Le port démarre en **Profil local**. Sur `test/catalogue`, l’identifiant public de l’application est inclus. L’authentification de l’application auprès de Minecraft a réussi lors du test du mainteneur. Chaque joueur doit encore disposer d’un accès à Minecraft Java Edition et d’un profil Java pour jouer sur un serveur avec Microsoft.

## Choisir sa connexion

1. Prépare le mode voulu sur chaque PC avec **Profil local → JOUER**, puis **Play** dans CLauncher. Si tu l’as déjà lancé sur ce PC, passe à la suite.
2. Ouvre **ONLINE → Online Microsoft → Connexion par QR code** ou **Paramètres → Comptes → Compte Microsoft**. Scanne le QR code avec ton téléphone. Saisis sur le site Microsoft le code indiqué sur ta TV. Vérifie le nom de l’application et le compte avant de confirmer. Ne communique ce code à personne.
3. Dans **Online Microsoft**, vérifie ton nom Java et valide **Voir les serveurs**. Le compte concerne uniquement J1. Le jeu reste maître des autorisations de connexion et du choix du serveur.
4. Avec **Online VoxLink**, l’hôte peut demander des sessions vérifiées en laissant **Profils locaux VoxLink → Non**. Dans ce cas, utilise un compte Java différent pour chaque PC. Pour accepter des invités locaux, l’hôte doit confirmer ce choix à la création du salon.
5. Pour reprendre ton profil local, appuie sur **X / carré / F5** sur l’écran de choix Online puis sélectionne **Profil local**. Pour effacer la connexion sur ce PC, choisis **Déconnecter et oublier**. Les mondes sont conservés. Une autre identité peut changer l’inventaire visible.

**Diagnostic.** Un refus de l’application au niveau de Minecraft, un refus générique du service et l’absence de licence ont des messages distincts. Un QR code affiché confirme seulement le début de la connexion. Si le profil est incomplet, lance le mode une fois avec CLauncher avant de réessayer.

## Pour les mainteneurs d’une autre distribution

1. Dans le [centre d’administration Microsoft Entra](https://entra.microsoft.com/), ouvre **Entra ID → Inscriptions d’applications → Nouvelle inscription** avec un compte qui peut enregistrer une application. Utilise par exemple **Couchcraft Batocera par Thomson**. Choisis **Comptes personnels uniquement** pour les profils Xbox, laisse le champ **URI de redirection** vide et valide avec **S’inscrire**. Si tu n’as pas accès aux inscriptions, vérifie que tu es dans un annuaire Entra où tu as au moins le rôle de développeur d’applications ou une permission équivalente. Un achat de Minecraft ne donne pas cette permission.
2. Dans **Authentification → Paramètres avancés**, règle **Autoriser les flux de clients publics** sur **Oui** puis enregistre. L’application utilise le [flux par code d’appareil](https://learn.microsoft.com/fr-fr/entra/identity-platform/v2-oauth2-device-code) avec un navigateur sur le téléphone. Elle ne demande ni serveur de redirection ni secret client. Voir aussi les [réglages des applications de bureau](https://learn.microsoft.com/fr-fr/entra/identity-platform/scenario-desktop-app-registration).
3. Dans **Vue d’ensemble**, copie l’**ID d’application (client)**. C’est un identifiant public au format UUID. Vérifie que tu as bien l’ID de cette application et non celui du répertoire ou de l’objet.
4. [Demande la validation pour les services Minecraft Java](https://aka.ms/mce-reviewappid). Indique l’identifiant public, le lien du dépôt et le fonctionnement réel du lanceur, y compris les profils locaux, Fabric, Couchcraft et VoxLink. L’inscription Microsoft et l’autorisation des services Minecraft sont deux étapes distinctes. Attends l’accord avant d’activer l’intégration.

### Exemple de présentation pour le formulaire

Adapte le texte au nom déclaré et aux questions du formulaire. Utilise [le dépôt public](https://github.com/Thomson67/minecraft-couchcraft-batocera) pour le lien du projet. Renseigne toi-même tes coordonnées dans le formulaire.

> Couchcraft Batocera is an independent launcher with publicly available source code for Minecraft Java Edition on Batocera Linux. It uses CLauncher to prepare the game files, Fabric and Couchcraft for local split-screen play, and optional VoxLink rooms for multiplayer. The launcher supports local profiles and lets hosts explicitly allow unverified profiles for individual sessions. We are requesting Minecraft Java API access to add verified sign-in for players who have access to Java Edition.
>
> Our public desktop client uses the Microsoft device code flow. The QR code opens the Microsoft verification page. Players enter the displayed code there. The launcher does not collect Microsoft passwords. It requests Xbox sign-in and renewal, exchanges Xbox credentials for a Minecraft session, checks Java entitlements and reads the player's Java profile. By default the session stays in memory. Players can opt to keep a refresh token in a private runtime file until sign-out or reboot.

Si le formulaire demande les détails techniques, le code utilise le point de terminaison Microsoft `consumers`, les étendues `XboxLive.SignIn XboxLive.offline_access`, Xbox Live, XSTS, puis les services Minecraft pour la connexion, la vérification des droits et le profil. Le client est dans [microsoft_auth.py](microsoft_auth.py). Ne joins aucun code de connexion ni jeton.

## Remplacer l’identifiant d’application sur une machine de test

Cette étape ne concerne que les mainteneurs qui testent une autre application approuvée. Ferme le jeu et le lanceur. Sur Batocera, exécute ce bloc en SSH et saisis uniquement l’identifiant public de l’application quand il est demandé.

```bash
cd /userdata/system/minecraft-couchcraft && python3 -c '
import os
from pathlib import Path
from uuid import UUID
value = input("ID public de l’application Microsoft > ").strip()
try:
    app = UUID(value)
    if not app.int or str(app) != value.lower():
        raise ValueError
except ValueError:
    raise SystemExit("Identifiant invalide. Aucun changement.")
target = Path("microsoft-client-id.txt")
temp = target.with_name(target.name + ".nouveau")
with temp.open("x", encoding="ascii") as output:
    output.write(str(app) + "\n")
os.replace(temp, target)
print("Identifiant enregistré. Rouvre Ports → Minecraft.")
'
```

Le fichier `/userdata/system/minecraft-couchcraft/microsoft-client-id.txt` est conservé pendant les mises à jour du catalogue. Il a priorité sur la valeur distribuée. Un fichier incorrect désactive la connexion. Garde le contrôle de cette configuration et des accès en écriture à Batocera.

Pour une diffusion générale, le mainteneur peut renseigner `CLIENT_ID` dans [comptes.py](comptes.py) avec l’identifiant public approuvé puis republier. Les joueurs n’auront pas à créer un fichier sur chaque PC. Ne publie jamais un mot de passe, un secret d’application, un code temporaire ou un jeton.

## Données de connexion

Le lanceur contacte les services Microsoft, Xbox et Minecraft en HTTPS lors de la connexion ou du renouvellement. Il demande les autorisations Xbox de connexion et de renouvellement, vérifie le droit de jouer et récupère le profil Java. Le mot de passe se saisit chez Microsoft. Le QR est calculé localement.

Par défaut, la session reste en mémoire pour cette ouverture du lanceur et la partie lancée. Avec **Mémoriser jusqu’au redémarrage**, un fichier privé sous `/run/minecraft-couchcraft-<uid>/` contient le jeton de renouvellement, le nom, l’UUID du profil, l’identifiant d’application et le choix actif. Le fichier est limité à son propriétaire. Tout utilisateur de cette Batocera qui ouvre le port peut alors reprendre le compte. Sur un PC partagé, laisse la mémorisation désactivée.

Le pont [Java](bridge/session/Launch.java) reçoit le jeton du jeu par un tube anonyme. Le lanceur ne le place ni dans la commande du processus, ni dans ses variables d’environnement, ni dans les réglages CLauncher. Les mods chargés dans Minecraft ont accès à la session de jeu. Des programmes fonctionnant avec les mêmes droits peuvent aussi accéder au fichier temporaire. Utilise des mods et des machines de confiance.

Si la session ne peut plus être renouvelée, le lancement s’arrête. Vérifie la connexion Internet et l’heure du PC, puis déconnecte le compte et recommence la connexion. Consulte aussi le [guide des profils et des salons](README.md#profil-local-ou-compte-microsoft).

## Vérifications hors ligne

Les tests simulent les services distants. Ils ne remplacent pas un essai sur deux PC avec l’application approuvée.

```bash
python3 -m unittest discover -s tests
python3 bridge/session/check.py
python3 bridge/servers/check.py
```

La deuxième commande utilise un JDK 21 sous Linux et compare le JAR recompilé à celui du dépôt. Pour vérifier le démarrage avec Java 25, ajoute en argument le chemin de son exécutable `java`.
