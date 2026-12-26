# Passerelle vocale de Couchcraft

Le port charge `couchcraft-voice.jar` avec Simple Voice Chat **2.6.28+26.3** lorsque le joueur active le vocal. Le JAR contient uniquement la passerelle. Il ne contient ni Minecraft ni Simple Voice Chat.

Depuis la racine du dépôt, un JDK 21 suffit pour reconstruire le JAR puis exécuter les essais hors jeu.

```sh
python3 bridge/voice/build.py
python3 bridge/voice/check.py
```

Pour vérifier aussi les signatures de la version de Simple Voice Chat installée, ajoute le chemin du JAR Fabric officiel après `check.py`. Le script utilise alors `javap` en lecture seule. La compilation utilise des déclarations minimales et les essais des doubles locaux. Un essai avec Fabric et le matériel audio reste nécessaire. Si le binaire change, actualise son empreinte SHA-256 dans le lanceur.

## Contrat avec le lanceur

- `COUCHCRAFT_VOICE_CONFIG` désigne le dossier absolu des fichiers de paramètres. La passerelle redirige uniquement le dossier de Simple Voice Chat.
- `COUCHCRAFT_VOICE_DIR` désigne un dossier temporaire privé neuf pour la session. Le lanceur crée le fichier `toggle` pour inverser une fois la sourdine, puis la passerelle le supprime. En mode « Appuyer pour parler », le lanceur actualise la date de modification du fichier `ptt` pendant l’appui et le supprime au relâchement. Après 500 ms sans actualisation, cette commande expire. La sourdine coupe aussi la transmission en mode PTT.
- `COUCHCRAFT_VOICE_LANG` sélectionne la langue des messages de la passerelle parmi `fr`, `en`, `de`, `es` et `it`.
- `COUCHCRAFT_VOICE_GROUP=1` crée un groupe temporaire sur le serveur intégré à la première connexion vocale. Les invités sans groupe le rejoignent. Le groupe est réinitialisé à l’arrêt du serveur. Sans ce choix, Simple Voice Chat conserve son fonctionnement de proximité.
- Avec `COUCHCRAFT_ONLINE_DIR` et `COUCHCRAFT_VOICE_PORT=24456` chez l’hôte, la passerelle demande le port UDP local 24456 à Simple Voice Chat pour le premier monde partagé. Elle signale le résultat au lanceur par `port-ready` ou `port-error` et affiche une erreur dans le jeu en cas d’échec. Le port TCP du monde et la publication LAN ordinaire restent gérés par Minecraft.
