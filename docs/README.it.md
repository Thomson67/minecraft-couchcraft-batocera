# Minecraft Couchcraft per Batocera

[Français](../README.md) · [English](README.en.md) · [Deutsch](README.de.md) · [Español](README.es.md) · **Italiano**

Gioca a **Minecraft Java 26.3** con il controller su **Batocera x86-64**, da solo o in **2, 3 o 4 a schermo condiviso** su un unico PC. Il launcher prepara Minecraft, Fabric e Couchcraft. Funziona anche senza PartyDeck.

[Ultima versione stabile](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest) · [Guida completa](GUIDE.it.md) · [Risoluzione dei problemi](GUIDE.it.md#aggiornamenti-e-risoluzione-dei-problemi)

## Installazione e aggiornamento

Chiudi Minecraft, CLauncher e il launcher. Assicurati di avere una connessione Internet ed esegui questo comando via SSH su Batocera.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

Aggiorna l’elenco dei giochi in EmulationStation, poi apri **Ports → Minecraft**. Se usi `test/catalogue`, il comando ti fa passare al canale stabile. I mondi, gli account memorizzati, le skin e le impostazioni restano invariati.

Al primo avvio il menu è in francese. Scegli **PARAMÈTRES → Langue → Italiano** per impostare la lingua del launcher, della guida e di Minecraft. Puoi cambiarla in **IMPOSTAZIONI → Lingua**.

## Giocare insieme sullo stesso schermo

1. Seleziona **GIOCA** con **A / ✕**. Al primo avvio il launcher propone **Minecraft classico** con un profilo locale. Se si apre CLauncher, lascia **26.3** e **Fabric**, poi premi **Start / Options**.
2. Con il primo controller, seleziona **Giocatore singolo** e crea un mondo o carica un salvataggio.
3. Quando il primo giocatore è entrato nel mondo, gli altri premono a turno **Start / Options** sul proprio controller e scelgono il profilo. Lo schermo si divide automaticamente.

Per terminare la partita, salva ed esci dal mondo, poi seleziona **Esci dal gioco** nel menu di Minecraft.

<p align="center"><img src="../interface/accueil.jpg" width="600" alt="Schermata iniziale del launcher Minecraft Couchcraft su Batocera in francese"></p>

## Scegliere come giocare

| Come vuoi giocare? | Dove andare |
| --- | --- |
| [Una campagna in quattro](GUIDE.it.md#scegliere-unavventura-per-quattro) | **MODALITÀ DI GIOCO → Campagne per 4**. Premi **←** o **F3** sulla scheda per consultare la guida e verificare il numero di giocatori e i requisiti. |
| [Con le tue mod preferite](GUIDE.it.md#sopravvivenza-su-misura) | **MODALITÀ DI GIOCO → Sopravvivenza su misura**. Spunta le attività che ti interessano. Ogni combinazione ha i propri mondi. |
| [Sulla stessa rete](GUIDE.it.md#rete-locale) | **IMPOSTAZIONI → Rete**. Attiva **Apri in LAN automaticamente** sul PC che ospita la partita e scegli **Gioca come ospite LAN** sull’altro PC. |
| [Con gli amici su Internet](GUIDE.it.md#giocare-online-con-voxlink) | **ONLINE → Online VoxLink**. Crea una stanza privata, apri il mondo in **Giocatore singolo** e condividi il codice che appare nella chat. Per la voce, vai in [**IMPOSTAZIONI → Chat vocale**](GUIDE.it.md#chat-vocale). |
| [Su un server Java](GUIDE.it.md#online-microsoft) | **ONLINE → Online Microsoft**. Scansiona il codice QR e accedi con un account abilitato a Minecraft Java. Può entrare un solo giocatore per PC. |

In LAN e con VoxLink, scegli la stessa modalità e le stesse mod su ogni PC. Consenti l’uso dei profili locali solo a persone di fiducia, perché i nomi dei giocatori non vengono verificati.

## Personalizzare la partita

- In [**IMPOSTAZIONI → Skin**](GUIDE.it.md#scegliere-le-skin), premi **Y / △** o **F7** per [scegliere un personaggio 3D](GUIDE.it.md#personaggi-3d) per ogni giocatore, poi **Start / Options** per salvare. Hai 34 modelli inclusi e puoi aggiungerne altri 22 con **Wine Fox & Friends**. I modelli 3D restano su questo PC.
- In [**IMPOSTAZIONI → Avvio e grafica**](GUIDE.it.md#impostazioni-grafiche-comuni-a-tutte-le-modalità) puoi regolare texture, shader e FPS. Seleziona **Animazioni del giocatore → Fluide** per animare la camminata e i colpi di piccone sui modelli compatibili.

Trovi i mondi e i file di gioco in `/userdata/saves/minecraft/`. Premi **F3** per aprire **AIUTO** e consultare la guida in italiano anche senza connessione.

[Comandi del controller](GUIDE.it.md#comandi-del-controller) · [Account Microsoft](GUIDE.it.md#profilo-locale-o-account-microsoft) · [The Twilight Forest](GUIDE.it.md#the-twilight-forest) · [Crediti dei modelli 3D (FR)](../modeles-3d/ysm/CREDITS.md)
