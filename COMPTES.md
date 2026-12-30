# Activer la connexion Microsoft sur Batocera

Le port démarre en **Profil local**. Depuis la **v0.5.0**, le lanceur inclut l’identifiant public de l’application. Tu peux te connecter par QR code sans créer d’application dans Microsoft Entra. Pour utiliser **Online Microsoft**, il te faut un compte avec accès à Minecraft Java Edition, un profil Java et l’autorisation de jouer en multijoueur.

## Choisir sa connexion

1. Dans **MODE DE JEU**, sélectionne la fiche voulue sur chaque PC. Tu peux te connecter dès la première partie. Le lanceur prépare Minecraft 26.3 et Fabric avec le profil choisi. Prévois Internet pour les fichiers manquants.
2. Ouvre **ONLINE → Online Microsoft** ou **Paramètres → Comptes → Compte Microsoft**. Sur ton PC personnel, tu peux choisir **Mémorisation → Sur ce PC** et confirmer. Valide **Connexion par QR code**. Scanne le QR code avec ton téléphone. Saisis sur le site Microsoft le code indiqué sur ta TV. Vérifie le nom de l’application et le compte avant de confirmer.
3. Reviens à la TV et laisse le lanceur ouvert. Dès qu’il reçoit l’accord de Microsoft, il remplace le QR code par les vérifications Xbox, Minecraft, accès Java et profil. Vérifie ton **pseudo Java**, l’**état** de la connexion et la **durée** retenue dans le récapitulatif. Choisis **Continuer** pour revenir au menu d’origine. Depuis **Online Microsoft**, valide ensuite **Voir les serveurs**. Seul J1 rejoint le serveur avec ce compte.
4. Avec **Online VoxLink**, l’hôte peut demander des sessions vérifiées en laissant **Profils locaux VoxLink → Non**. Dans ce cas, utilise un compte Java différent pour chaque PC. Pour accepter des invités locaux, l’hôte doit confirmer ce choix à la création du salon.
5. Pour reprendre ton profil local, appuie sur **X / carré / F5** sur l’écran de choix Online puis sélectionne **Profil local**. Pour effacer la connexion sur ce PC, choisis **Déconnecter et oublier**. Les mondes sont conservés. Une autre identité peut changer l’inventaire visible.

## Changer le skin de J1

Avec **Compte Microsoft** actif, ouvre **Paramètres → Skins** et choisis la ligne **Microsoft** avec ton pseudo Java. **Skin du compte** est le choix initial. Tu peux aussi sélectionner une tenue du vestiaire pour J1 sans modifier les tenues des autres joueurs.

- **Appliquer en local** avec **Start / Options** ou **F8** enregistre uniquement les tenues de cette Batocera. Les joueurs en écran partagé les voient sur leur écran. Le lanceur n’envoie aucune tenue à Minecraft avec cette commande.
- **Profil Java** avec **X / carré** ou **F5** ouvre une confirmation après le choix d’une tenue, une fois revenu à la liste. Vérifie le compte et l’aperçu, puis choisis le modèle de bras avec **Gauche / Droite**. Les PNG 64 × 64 acceptent les bras classiques ou fins. Les anciens PNG 64 × 32 utilisent les bras classiques.

**Annuler** est présélectionné à chaque fois. Si tu choisis **Envoyer** avec **Haut / Bas** puis confirmes avec **A / croix** ou **Entrée**, le lanceur transmet le PNG choisi et le modèle de bras aux services Minecraft. Le skin de ce profil Java change sur tous tes appareils et sur les serveurs qui affichent les skins officiels. Conserve le PNG précédent pour pouvoir le remettre. Sur un PC partagé, pense à déconnecter ton compte après usage.

L’envoi laisse tes sélections locales en attente. Pour afficher le skin officiel sur cette Batocera, choisis la première case **Skin du compte** et valide **Appliquer en local**. Si la mise à jour tarde ou si le lanceur ne peut pas confirmer le résultat, vérifie ton profil sur minecraft.net avant de refaire un envoi.

## Si la connexion s’arrête après l’accord Microsoft

L’écran garde l’étape et le motif de l’échec. Choisis **Réessayer** pour relancer la connexion ou **Retour** pour quitter cet écran. Pour demander de l’aide, indique seulement l’étape et le message. Ne partage jamais le QR code, un code de connexion ou un jeton.

- **Accès Java non confirmé ou profil absent**. Ouvre le lanceur officiel Minecraft avec le même compte. Vérifie que tu peux lancer **Minecraft Java Edition** et que le pseudo Java est celui attendu. Reviens ensuite sur Batocera et réessaie.
- **Échec réseau**. Vérifie la connexion Internet et l’heure de Batocera.
- Si la préparation du jeu échoue après la connexion, garde le même compte. Vérifie Internet et l’espace libre, puis réessaie. Le lanceur réutilise les fichiers compatibles des autres modes et vérifie les téléchargements de Mojang et de Fabric sans leur transmettre tes identifiants.

## Pour les mainteneurs d’une autre distribution

1. Dans le [centre d’administration Microsoft Entra](https://entra.microsoft.com/), ouvre **Entra ID → Inscriptions d’applications → Nouvelle inscription** avec un compte qui peut enregistrer une application. Utilise par exemple **Couchcraft Batocera par Thomson**. Choisis **Comptes personnels uniquement** pour les profils Xbox, laisse le champ **URI de redirection** vide et valide avec **S’inscrire**. Si tu n’as pas accès aux inscriptions, vérifie que tu es dans un annuaire Entra où tu as au moins le rôle de développeur d’applications ou une permission équivalente. Un achat de Minecraft ne donne pas cette permission.
2. Dans **Authentification → Paramètres avancés**, règle **Autoriser les flux de clients publics** sur **Oui** puis enregistre. L’application utilise le [flux par code d’appareil](https://learn.microsoft.com/fr-fr/entra/identity-platform/v2-oauth2-device-code) avec un navigateur sur le téléphone. Elle ne demande ni serveur de redirection ni secret client. Voir aussi les [réglages des applications de bureau](https://learn.microsoft.com/fr-fr/entra/identity-platform/scenario-desktop-app-registration).
3. Dans **Vue d’ensemble**, copie l’**ID d’application (client)**. C’est un identifiant public au format UUID. Vérifie que tu as bien l’ID de cette application et non celui du répertoire ou de l’objet.
4. [Demande la validation pour les services Minecraft Java](https://aka.ms/mce-reviewappid). Indique l’identifiant public, le lien du dépôt et le fonctionnement réel du lanceur, y compris les profils locaux, Fabric, Couchcraft et VoxLink. L’inscription Microsoft et l’autorisation des services Minecraft sont deux étapes distinctes. Attends l’accord avant d’activer l’intégration.

### Exemple de présentation pour le formulaire

Adapte le texte au nom déclaré et aux questions du formulaire. Utilise [le dépôt public](https://github.com/Thomson67/minecraft-couchcraft-batocera) pour le lien du projet. Renseigne toi-même tes coordonnées dans le formulaire.

> Couchcraft Batocera is an independent launcher with publicly available source code for Minecraft Java Edition on Batocera Linux. It reuses compatible Minecraft and Fabric files or downloads missing files from Mojang and Fabric. The CLauncher screen is optional for local play. Couchcraft provides local split-screen play and VoxLink supports multiplayer rooms. The launcher supports local profiles and lets hosts explicitly allow unverified profiles for individual sessions. We are requesting Minecraft Java API access to add verified sign-in for players who have access to Java Edition.
>
> Our public desktop client uses the Microsoft device code flow. The QR code opens the Microsoft verification page. Players enter the displayed code there. The launcher does not collect Microsoft passwords. It requests Xbox sign-in and renewal, exchanges Xbox credentials for a Minecraft session, checks Java entitlements and reads the player's Java profile. By default the session stays in memory. Players can opt to keep a refresh token until reboot or explicitly allow encrypted local storage across reboots on their personal device. They can remove the saved account at any time.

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

Dans **Paramètres → Comptes**, la ligne **Mémorisation** permet de vérifier et de changer la durée même après connexion. Si Microsoft n’autorise pas le renouvellement, le récapitulatif affiche **Cette fois** et précise pourquoi. À la réouverture, un compte mémorisé affiche son pseudo Java. Le lanceur vérifie sa session au lancement du jeu. Si tu es repassé sur **Profil local**, le compte reste disponible sans être actif.

- **Cette fois** est le choix initial. La session reste en mémoire pour cette ouverture du lanceur et la partie lancée.
- **Jusqu’au redémarrage** conserve la connexion dans un fichier privé sous `/run/minecraft-couchcraft-<uid>/`. Les anciens réglages temporaires conservent cette durée.
- **Sur ce PC** nécessite une confirmation. Vérifie que cette valeur s’affiche, puis redémarre Batocera pour tester. Au prochain lancement du jeu, le port renouvelle la session sans nouveau QR code si Microsoft l’autorise. Sur un PC partagé, toute personne ayant accès au lanceur peut jouer avec ce compte. Choisis **Déconnecter et oublier** avant de céder la machine.

Le fichier durable est `/userdata/system/minecraft-couchcraft/.compte-microsoft/compte.bin`, hors des mondes et du dossier du lanceur remplacé lors des mises à jour. Le [module de stockage](compte_memoire.py) utilise le [Java du port](bridge/memory/Vault.java) pour chiffrer le jeton de renouvellement, le nom, l’UUID du profil, l’identifiant d’application et le choix actif en AES-256-GCM. Chaque écriture remplace le fichier avec une nouvelle clé aléatoire dans un attribut Linux `trusted.*` du fichier, réservé aux processus disposant de la capacité `CAP_SYS_ADMIN`. Le dossier est privé (0700) et le fichier aussi (0600). Une copie ordinaire du contenu du fichier ne suffit pas pour l’ouvrir.

Le système de fichiers de `/userdata` doit gérer les droits Linux et ces attributs étendus. En cas d’échec du contrôle, le lanceur refuse le stockage durable. Tu peux alors garder **Cette fois** ou **Jusqu’au redémarrage**. Une copie, une restauration ou une migration qui perd les attributs rend le compte illisible. Dans ce cas, déconnecte le compte enregistré et reconnecte-toi. Le chiffrement ne protège pas contre un administrateur de la machine ou une copie complète du disque avec ses attributs. Protège les accès SSH et les partages réseau. Évite de transmettre ce dossier, même pour un dépannage.

Le pont [Java](bridge/session/Launch.java) reçoit le jeton du jeu par un tube anonyme. Le lanceur ne le place ni dans la commande du processus, ni dans ses variables d’environnement, ni dans les réglages CLauncher. Les mods chargés dans Minecraft ont accès à la session de jeu. Des programmes fonctionnant avec les mêmes droits peuvent aussi accéder au fichier temporaire. Utilise des mods et des machines de confiance.

Si la session ne peut plus être renouvelée, le lancement s’arrête. Vérifie la connexion Internet et l’heure du PC, puis déconnecte le compte et recommence la connexion. Consulte aussi le [guide des profils et des salons](README.md#profil-local-ou-compte-microsoft).

## Vérifications hors ligne

Les tests simulent les services distants. Ils ne remplacent pas un essai sur deux PC avec l’application approuvée.

```bash
python3 -m unittest discover -s tests
python3 bridge/session/check.py
python3 bridge/servers/check.py
python3 bridge/memory/check.py
```

Les contrôles Java utilisent un JDK 21 sous Linux et comparent les JAR recompilés à ceux du dépôt. Les tests de reconnexion emploient des comptes fictifs, des processus distincts et des attributs de test sous `user.*` pour fonctionner sans privilèges. Pour vérifier le démarrage avec Java 25, ajoute en argument le chemin de son exécutable `java`.
