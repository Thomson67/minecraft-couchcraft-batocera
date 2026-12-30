# Guida completa a Minecraft Couchcraft per Batocera

[Torna al progetto](README.it.md) · [Français](../GUIDE.md) · [English](GUIDE.en.md) · [Deutsch](GUIDE.de.md) · [Español](GUIDE.es.md) · **Italiano**

| Vuoi… | Collegamenti rapidi |
| --- | --- |
| Iniziare | [Installazione](#installare-o-aggiornare-la-versione-stabile) · [Prima partita](#prima-partita) · [Comandi](#comandi-del-controller) · [Lingua](#cambiare-lingua) |
| Giocare in compagnia | [Schermo condiviso](#schermo-condiviso-e-lan) · [LAN](#rete-locale) · [VoxLink](#giocare-online-con-voxlink) · [Server Java](#online-microsoft) · [Chat vocale](#chat-vocale) |
| Scegliere un’avventura | [Sopravvivenza su misura](#sopravvivenza-su-misura) · [Campagne per quattro](#scegliere-unavventura-per-quattro) · [The Twilight Forest](#the-twilight-forest) |
| Personalizzare il gioco | [Skin](#scegliere-le-skin) · [Personaggi 3D](#personaggi-3d) · [Grafica](#impostazioni-grafiche-comuni-a-tutte-le-modalità) · [Texture](#texture-dettagliate) |
| Risolvere un problema | [Accesso con Microsoft](#profilo-locale-o-account-microsoft) · [Salvataggio bloccato](#salvataggio-del-mondo-bloccato) · [File di gioco](#mondi-mod-e-pacchetti) · [Log](#aggiornamenti-e-risoluzione-dei-problemi) |

Launcher autonomo per **Batocera x86-64**, Minecraft Java 26.3, Fabric e Couchcraft. Gioca con il controller a schermo condiviso, in LAN, in una stanza VoxLink o sui server Java con un account Microsoft. [Novità della v0.6.0 (FR)](../releases/v0.6.0.md) · [Guida al launcher](#catalogo-e-schermo-condiviso) Le schermate mostrano l’interfaccia in francese.

**Novità della v0.6.0** · Apri **Impostazioni → Skin** e premi **Y / Triangolo** o **F7** per [scegliere un personaggio 3D](#personaggi-3d) per ogni giocatore. Il guardaroba offre 34 modelli già inclusi nell’installazione e altri 22 con Wine Fox & Friends. Per animare i colpi di piccone, scegli **Impostazioni → Avvio e grafica → Animazioni del giocatore → Fluide**.

In **MODALITÀ DI GIOCO** puoi scoprire [The Twilight Forest in francese](#the-twilight-forest). Puoi anche avviare subito una campagna con il profilo che preferisci, in singolo, in [LAN](#rete-locale) o con [VoxLink](#giocare-online-con-voxlink). Il launcher riutilizza i file compatibili e prepara i componenti mancanti di Minecraft e Fabric.

## Installare o aggiornare la versione stabile

Chiudi Minecraft, CLauncher e il menu del port. Esegui questo comando nel terminale SSH di ogni PC con Batocera.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

**Se usi `test/catalogue`**, esegui il comando una volta per passare al canale stabile. L’aggiornamento automatico mantiene il canale in uso. **Se hai già una versione stabile con gli aggiornamenti attivi**, puoi anche attendere la prossima verifica automatica. Mondi, profili, account memorizzati, skin e impostazioni vengono conservati. Se hai personalizzato lo script di base o la voce in Ports, l’installazione si interrompe per preservare le tue modifiche.

Per l’installazione e il download dei file mancanti serve Internet. Il catalogo riutilizza il motore del port v0.2.0 o lo installa se manca. Aggiorna l’elenco dei giochi in EmulationStation, apri **Ports → Minecraft** e scegli **GIOCA**. Se si apre CLauncher, lascia **26.3** e **Fabric**, poi premi **Start / Options** o fai clic su **Play**.

Puoi anche copiare [install.sh](https://github.com/Thomson67/minecraft-couchcraft-batocera/blob/main/install.sh) in `/userdata` tramite la condivisione di rete di Batocera ed eseguire `bash /userdata/install.sh` via SSH. Per installare tutto da un unico file Python, usa il pacchetto autonomo `install-minecraft-couchcraft.py` della [release](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest). Il file omonimo nella cartella principale dei sorgenti contiene solo il motore di base.

### Aggiornamenti del launcher

Se attivi **Impostazioni → Aggiornamenti automatici**, all’apertura del menu il port verifica una volta al giorno l’ultima versione disponibile sul suo canale. Ogni PC mantiene il proprio canale. Prima di sostituire il launcher, il port confronta i file con il manifesto Git. Se GitHub è irraggiungibile, puoi continuare a usare la versione installata. Dopo un errore il port attende almeno 15 minuti. Una modifica manuale al launcher sospende l’aggiornamento automatico. Mondi, account, skin e impostazioni si trovano fuori dalla cartella sostituita.

Per verificare subito la disponibilità di aggiornamenti, chiudi il gioco e il launcher ed esegui il comando via SSH, anche se hai disattivato gli aggiornamenti automatici.

```bash
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py mettre-a-jour
```

### Installare il ramo di prova

Questo canale facoltativo segue i nuovi commit di `test/catalogue`. Per provare le prossime novità, chiudi il gioco e il launcher ed esegui questo comando.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/test/catalogue/install-catalogue.sh | bash
```

## Catalogo e schermo condiviso

Il menu è disponibile in cinque lingue. Tutte le modalità condividono le impostazioni grafiche e il guardaroba. Ogni modalità conserva i propri mondi. Il port usa Minecraft Java **26.3**, Fabric Loader **0.19.5 o successivo**, Couchcraft **0.2.x** e Temurin **25**. Funziona indipendentemente da PartyDeck.

All’avvio il port riutilizza i file compatibili di **Minecraft classico** o di un’altra modalità. Se ne mancano, scarica i file di Minecraft Java 26.3 e Fabric da Mojang e Fabric e ne verifica l’integrità. Per questo passaggio serve Internet. Durante i download le credenziali di accesso non vengono trasmesse. Le musiche e i dischi restano locali e sono esclusi dal download. Ogni scheda conserva i propri mondi, le mod e le impostazioni.

### Menu principale

![Schermata iniziale del launcher su uno schermo 16:9 prima del primo download](../interface/accueil.jpg)

Apri **Ports → Minecraft**. All’apertura è già selezionato **GIOCA**. La prima volta il launcher propone **Minecraft classico**. In seguito ricorda l’ultima modalità avviata su questo PC, compresa la combinazione di attività scelta in **Sopravvivenza su misura**. Se la modalità non è più giocabile, torna a **Minecraft classico**.

Puoi scorrere le schede o selezionarne una senza cambiare la modalità memorizzata. Il launcher la aggiorna quando avvii il gioco. Al ritorno nel launcher nessun mondo o stanza si apre automaticamente.

| Menu | Come usarlo |
| --- | --- |
| **GIOCA** | Avvia la modalità attiva con **A / Croce**, **Invio** o **Start**. |
| **MODALITÀ DI GIOCO** | Qui trovi Minecraft classico, Sopravvivenza su misura, le campagne e le altre avventure. Ogni modalità conserva i propri mondi. |
| **ONLINE** | Apri i [server Java con Microsoft](#online-microsoft) o le [stanze VoxLink](#giocare-online-con-voxlink) per la modalità attiva. Cambia account con **X / Quadrato / F5**. |
| **IMPOSTAZIONI** | Apri [**Account**](#profilo-locale-o-account-microsoft), scegli la **Lingua**, regola l’avvio e la resa visiva in **Avvio e grafica**, assegna una tenuta a ogni nome utente in **Skin**, configura la [**Chat vocale**](#chat-vocale) e apri [**Rete**](#rete-locale) per giocare in LAN. |
| **AIUTO** | Consulta le guide all’installazione, i comandi, i consigli per giocare in compagnia e le schede delle avventure. |

Per cambiare modalità, apri **MODALITÀ DI GIOCO** e scorri le schede con **Su / Giù**. Le icone del controller indicano i tasti disponibili. Se la scheda riporta **Da installare**, conferma con **A / Croce** o **Invio** e attendi la fine dell’installazione. Quando è pronta, conferma la scheda per tornare alla schermata iniziale e scegli **GIOCA**. Puoi anche avviare direttamente una modalità pronta con **Start / Options**.

**B / Cerchio** o **Esc** ti riporta alla schermata precedente. Dall’elenco delle modalità torni indietro mantenendo quella attiva. Dalla schermata iniziale esci dal launcher.

| Modalità di gioco | Aiuto |
| --- | --- |
| ![Scheda di Minecraft classico con i comandi del controller](../interface/modes.jpg) | ![Guida del menu principale](../interface/aide.jpg) |

### Aspetto e comandi della schermata iniziale

![Impostazioni e comandi PlayStation](../interface/ambiance.jpg)

Con **Impostazioni → Sfondo animato**, sulla baita si alternano giorno e notte. Il lago riflette le luci, il camino emette fumo e le stagioni cambiano. L’animazione rimane visibile nelle impostazioni della schermata iniziale. Si mette in pausa negli altri menu e si ferma prima dell’avvio del gioco. Scegli **No** per mantenere lo sfondo statico.

Il launcher include i livelli dello sfondo in formato PNG. Se compare **Non disponibile**, chiudi il launcher e ripeti l’installazione del catalogo per ripristinare questi file. La tua preferenza viene conservata.

**Impostazioni → Musica del menu** usa mpv al 45% del volume. Riproduce le tracce del menu già installate con Minecraft 26.3 o, in via prioritaria, i tuoi file `.ogg` in `/userdata/saves/minecraft/catalogue/musique/`. Il lettore non scarica musica. Senza tracce o senza mpv il launcher rimane silenzioso. La riproduzione si ferma prima dell’avvio del gioco.

Entrambe le opzioni sono attive per impostazione predefinita. Conferma o usa **Sinistra / Destra** per modificare l’opzione. Il launcher memorizza la scelta su questo PC.

I pulsanti mostrati corrispondono all’ultimo controller usato nei menu del catalogo, comprese le tastiere per l’inserimento del testo. Se viene riconosciuto un DualSense o un DualShock, vedi i simboli PlayStation. Per i controller rilevati come XInput vedi i pulsanti Xbox, anche se il modello fisico è diverso. I comandi di CLauncher e del gioco restano indipendenti.

### Cambiare lingua

![Scelta della lingua nelle impostazioni](../interface/langue.jpg)

Al primo avvio apri **PARAMÈTRES → Langue** e conferma con **A / Croce** o **Invio**. Seleziona **Italiano** con **Su / Giù** e conferma di nuovo per salvare. In seguito puoi scegliere fra francese (predefinito), inglese, tedesco, spagnolo e italiano in **IMPOSTAZIONI → Lingua**. Per annullare premi **B / Cerchio** o **Esc**.

Menu e guida cambiano lingua immediatamente. A ogni avvio il catalogo applica la lingua scelta a Minecraft, anche se l’avevi modificata nel gioco. I dialoghi, gli obiettivi delle mappe e le mod dipendono dalle traduzioni fornite dagli autori. La schermata della versione di CLauncher 1.0.3 rimane in inglese perché questa versione offre solo inglese e russo.

### Prima partita

1. Scegli **GIOCA**. Se si apre CLauncher, lascia **26.3** e **Fabric**. Scegli il tuo nome utente e premi **Start**. Puoi deselezionare *Performance Mods* per evitare download inutili.
2. In **Giocatore singolo**, apri il mondo fornito con l’avventura o creane uno in modalità Sopravvivenza. Una volta che G1 è nel mondo, G2, G3 e G4 premono **Start** a turno e scelgono il profilo. In quattro, Couchcraft divide lo schermo in quattro riquadri.
3. Per tornare a EmulationStation, salva ed esci dal mondo e seleziona **Esci dal gioco** nel menu principale di Minecraft. CLauncher si chiude automaticamente dopo un’uscita normale. Puoi sempre usare **Hotkey + Start**.

### Salvataggio del mondo bloccato

Lascia aperto il gioco ed evita di premere più volte **Hotkey + Start**. Il monitoraggio è automatico per i mondi aperti su questo PC, in singolo, a schermo condiviso o come host LAN o VoxLink. Funziona sia con l’avvio diretto sia con CLauncher. Non si applica al mondo di un altro PC a cui ti connetti.

1. Il launcher identifica il mondo dal file `session.lock` aperto dal server integrato della sessione. Non sceglie mai un salvataggio in base alla data. Una semplice pausa o il ritorno al menu non bastano a far scattare la chiusura.
2. Se l’uscita sembra bloccata da 60 secondi, il launcher salva una diagnosi locale. Finché il server o i file del mondo sono aperti, si limita alla diagnosi. Se non è già in corso una richiesta di arresto, attende due tracce Java concordanti che mostrino il rendering bloccato durante la disconnessione.
3. Verifica che non ci sia attività per 15 secondi, blocca l’accesso al mondo appena rilasciato e copia i file escluso `session.lock`. Controlla la copia byte per byte, la decompressione di `level.dat` e diversi indicatori della struttura dei dati. Mantiene almeno 1 GiB libero. Se rileva un errore di salvataggio, una scrittura, un file mancante o un dubbio sull’identità della JVM, annulla l’intervento.
4. Il launcher chiede prima a Java di chiudersi e attende 30 secondi. Se una richiesta è già bloccata, evita di ripeterla. Forza la chiusura di quella JVM solo dopo aver accertato il blocco all’arresto e ricontrollato l’inattività, il mondo e la copia. L’intervento può richiedere più di due minuti. La copia protegge i dati scritti su disco. I progressi ancora in memoria potrebbero andare persi.

Le copie si trovano in `/userdata/saves/minecraft/catalogue/sauvegardes/secours-…/saves/<monde>/`. Restano separate dalle partite e non vengono mai ripristinate o eliminate automaticamente. All’avvio successivo controlla il mondo originale prima di tentare un ripristino.

All’avvio successivo apri **AIUTO → Risoluzione dei problemi**. Se è stato registrato un incidente, vedrai la data, l’intervento del launcher e il percorso dell’eventuale copia. Per leggere il rapporto filtrato via SSH, usa il comando seguente. Il rapporto viene conservato tra una sessione e l’altra e può essere vuoto se non sono stati rilevati incidenti.

```bash
tail -40 /userdata/system/minecraft-couchcraft/diagnostic-sortie.log
```

Se la schermata rimane bloccata senza interventi, puoi anche richiedere una traccia durante il blocco, prima di premere **Hotkey + Start**. Questo comando lascia aperto il gioco. Condividi solo l’output filtrato e conserva il log completo `game.log` sul tuo PC.

```bash
python3 /userdata/system/minecraft-couchcraft/bibliotheque/diagnostic_sortie.py --trace
```

### Profilo locale o account Microsoft

Apri **IMPOSTAZIONI → Account**. **Profilo locale** è attivo per impostazione predefinita. Usa il tuo nome utente di CLauncher per **GIOCA** e per le partite che ospiti. Per entrare nelle partite altrui puoi scegliere un nome ospite comune alla LAN e a Online.

**Puoi accedere direttamente con un codice QR.** Il launcher include l’ID pubblico dell’applicazione e verifica l’accesso a Minecraft Java Edition e il profilo Java dell’account. Se presente, il file facoltativo `microsoft-client-id.txt` rimane prioritario. Per i dettagli consulta [COMPTES.md (FR)](../COMPTES.md).

1. **Scegli la modalità.** In **MODALITÀ DI GIOCO**, installa se necessario la modalità desiderata e seleziona la scheda. Puoi accedere a Microsoft prima della prima partita.
2. **Apri Impostazioni → Account → Account Microsoft.** Sul tuo PC personale, scegli **Memorizza accesso → Su questo PC** e conferma se vuoi ritrovare il tuo account all’avvio successivo. Su un PC condiviso lascia **Questa volta**. Conferma **Accedi con codice QR**.
3. **Scansiona il codice QR** con il telefono o apri l’indirizzo visualizzato in un browser. Il QR contiene solo l’indirizzo Microsoft. Sulla pagina Microsoft inserisci il codice accanto al QR, verifica account e applicazione e conferma. Usa solo un codice che hai appena richiesto su questo PC. Tienilo segreto.
4. **Torna alla TV.** Quando il launcher riceve la conferma, il codice QR lascia spazio alle verifiche di Xbox, Minecraft, accesso Java e profilo. Nel riepilogo trovi il nome Java, lo stato della connessione e la durata di memorizzazione effettiva. Conferma **Continua** per tornare alle impostazioni, poi scegli **GIOCA**, **Gioca come ospite LAN** o **ONLINE**. Finché l’account Microsoft è attivo, il nome Java sostituisce il nome ospite. Ogni PC che partecipa alla stessa partita deve usare un’identità distinta.

**Ritrovare i progressi.** Minecraft identifica ogni giocatore tramite un identificativo univoco (UUID). Passando dal profilo locale all’account Microsoft potresti quindi vedere un inventario diverso nello stesso mondo, anche se il nome utente è identico. Per ritrovare l’inventario precedente, usa lo stesso profilo e le stesse regole di accesso della prima visita.

**Ritrovare l’account.** Se il tuo nome Java è già visibile, puoi cambiare la durata direttamente in **Impostazioni → Account → Memorizza accesso** senza scansionare di nuovo il QR. La durata scelta rimane visibile accanto a **Memorizza accesso**.

| Scelta | Dopo la chiusura del launcher | Dopo il riavvio di Batocera |
| --- | --- | --- |
| Questa volta (predefinita) | Nuovo accesso | Nuovo accesso |
| Fino al riavvio | Account memorizzato | Nuovo accesso |
| Su questo PC (con conferma) | Account memorizzato | Account memorizzato |

Con **Su questo PC**, dopo un riavvio il launcher mostra **Account memorizzato**. Verifica e rinnova la sessione all’avvio del gioco. Se Microsoft richiede un nuovo accesso, usa **Disconnetti e dimentica** e accedi di nuovo tramite QR. Chiunque avvii Minecraft su questo PC può usare un account memorizzato. Controlla la durata indicata nel riepilogo. Se Microsoft non autorizza il rinnovo, il launcher mostra **Questa volta**. Consulta le [condizioni di memorizzazione (FR)](../COMPTES.md#données-de-connexion).

**Uscire o cambiare account.** Se torni a **Profilo locale**, l’account Microsoft rimane disponibile per la durata impostata. Seleziona di nuovo **Account Microsoft** per riutilizzarlo. Per rimuoverlo da questo PC, scegli **Disconnetti e dimentica** e conferma. I tuoi mondi vengono conservati. Ora puoi accedere con un altro account.

### Rete locale

![Schermata Rete con un esempio di indirizzo locale e porta fissa](../interface/reseau.jpg)

Sui PC della stessa rete seleziona la stessa scheda, con le stesse versioni e le stesse mod. Controlla la modalità nella schermata iniziale e apri **Impostazioni → Rete**. Il launcher prepara i file mancanti all’avvio della partita su ogni PC.

1. **Sul PC che ospita la partita**, attiva **Apri in LAN automaticamente**. Annota l’indirizzo che compare sotto **IP locale di questo PC**. Se ne vedi più di uno, scegli quello della rete condivisa con l’ospite.
2. Alla voce **Porta LAN**, usa **Sinistra / Destra** per scegliere **Auto** o **Fissa**. Per la porta fissa, lascia il valore proposto, `25565`, oppure premi **A** per inserire un altro numero tra `1024` e `65535`. Salva con **Start / F8**.
3. Scegli **GIOCA** e apri il tuo mondo in **Giocatore singolo**. Se hai scelto **Auto**, leggi nella chat la porta assegnata alla partita.
4. **Sul PC ospite**, apri **Impostazioni → Rete**. Con il profilo locale, scegli un **Nome dell’ospite** diverso dai nomi degli altri giocatori. Con Microsoft il gioco usa il tuo nome Java. Seleziona **Gioca come ospite LAN** per avviare la modalità attiva. In Minecraft scegli **Multigiocatore** e poi il mondo dell’host.
5. Se il mondo non compare, scegli **Connessione diretta** e inserisci l’indirizzo IP dell’host seguito dalla porta, per esempio `192.168.1.20:25565`. Sostituisci entrambi i valori con quelli del PC host.

All’inizio il launcher riprende lo stato della mod LAN installata. Disattiva **Apri in LAN automaticamente** e salva con **Start / F8** per evitare che i tuoi mondi vengano aperti automaticamente alla rete. La scelta vale per tutte le modalità e non richiede di rinominare file. Puoi sempre entrare in una partita. Per ospitare una stanza VoxLink, riattiva l’opzione.

Se la porta fissa è occupata, il gioco segnala che la condivisione non è riuscita. Torna su **Auto** oppure scegli un altro numero prima di riavviare. Dopo un cambio di connessione, aggiorna gli indirizzi visualizzati con **X / F5**.

### Online Microsoft

1. **Scegli la modalità.** Per una prima prova, seleziona **Minecraft classico**. Quando giochi su un server remoto, il mondo e le regole dipendono dal server. Verifica che accetti il client Java 26.3 e le mod del tuo profilo.
2. **Apri ONLINE → Online Microsoft** e conferma **Accedi con codice QR** se non hai ancora effettuato l’accesso. Se hai già memorizzato un account, selezionalo. Il profilo attivo compare in alto. Puoi tornare in qualunque momento al profilo locale con **X / Quadrato / F5 → Profilo locale**.
3. **Verifica il nome Java** nel riepilogo dopo l’accesso con il QR e conferma **Continua**. Tornato in **Online Microsoft**, scegli **Sfoglia server**. Il launcher apre Minecraft con il profilo verificato. Accetta gli avvisi del gioco se vuoi proseguire. Se il gioco resta nella schermata del titolo, scegli **Gioca online** con Omega o **Multigiocatore** in modalità classica. Si apre l’elenco, ma sarai tu a decidere a quale server connetterti.
4. **Scegli un server o aggiungine l’indirizzo.** [Omega](https://github.com/Darknior/CouchcraftOmegaIris/blob/lab-v0.4.4/docs/network/README.md) offre filtri per lingua o Paese, preferiti e cronologia. I gestori dei server possono vedere il tuo indirizzo IP quando invii richieste. Se hai dubbi, lascia attiva la richiesta di conferma per i pacchetti di risorse.

**Un giocatore per PC sui server Internet.** Solo il giocatore che ha effettuato l’accesso entra nel server. I controller aggiuntivi non creano altre sessioni Microsoft. Rimangono valide le autorizzazioni multigiocatore dell’account. Non viene effettuata alcuna iscrizione a una stanza VoxLink. L’accesso a Realms non è stato provato.

Se l’accesso fallisce, restano visibili il passaggio e il motivo dell’errore. Se l’accesso a Java non viene confermato, verifica di poter aprire Minecraft Java Edition con lo stesso account dal launcher ufficiale. Scegli **Riprova** o **Indietro**. Per chiedere aiuto, indica [il passaggio e il messaggio (FR)](../COMPTES.md#si-la-connexion-sarrête-après-laccord-microsoft) senza condividere codici QR, codici di accesso o token.

Quando scade una sessione Microsoft, il launcher non passa mai automaticamente a un nome locale. Per cambiare account, apri **Account → Disconnetti e dimentica**. Il [modulo di navigazione (FR)](../bridge/servers/README.md) viene caricato solo per questo avvio.

### Giocare online con VoxLink

![Menu delle stanze VoxLink in Minecraft classico](../interface/online.jpg)

**ONLINE → Online VoxLink** usa [VoxLink Fabric 1.2.4](https://modrinth.com/mod/voxlink/version/1yxkyz6M) per Minecraft Java 26.3. **GIOCA** e le normali partite LAN rimangono indipendenti. Per iniziare prova una stanza privata in un mondo di prova. Non devi configurare l’inoltro delle porte sul router.

**Aggiornamento dalla versione CLI** — Chiudi Minecraft e CLauncher e aggiorna il port su ogni PC. Ricrea la stanza da **ONLINE → Online VoxLink** e usa il nuovo codice. I mondi, il nome ospite, le impostazioni e i preferiti rimangono invariati. I vecchi codici potrebbero essere scaduti. Il vecchio eseguibile può rimanere nella cache, ma il launcher non lo usa più.

1. **Su ogni PC**, installa la stessa versione del catalogo. In **MODALITÀ DI GIOCO**, seleziona la stessa scheda con **A** o **Invio**. Per **Sopravvivenza su misura**, seleziona le stesse attività.
2. **Verifica il profilo attivo** in **Impostazioni → Account**, poi scegli **ONLINE → Online VoxLink**. Anche per una nuova campagna il launcher prepara i file e avvia direttamente Minecraft con questo profilo. Sul PC host, lascia attiva l’opzione [Apri in LAN automaticamente](#rete-locale) in **Impostazioni → Rete**.
3. **Sul PC host**, apri **Crea stanza**, scegli un nome di massimo 11 caratteri e imposta **PC massimi** includendo l’host. Preferisci una stanza **Privata** con password su una rete locale fidata. Per richiedere agli ospiti una sessione verificata, lascia **Profili locali VoxLink** su **No**. Per accogliere anche amici fidati con un profilo locale, scegli **Sì**. Se la stanza è pubblica o accetti profili locali, la scelta iniziale è **Annulla**. Leggi l’avviso, scendi su **Pubblica e gioca** o **Consenti e gioca** e conferma. In **Giocatore singolo**, apri il mondo da condividere o il salvataggio della campagna. Comunica agli amici il **codice di sei caratteri** che compare nella chat e l’eventuale password.
4. **Sul PC ospite**, apri **Entra con codice** o seleziona una stanza in **Stanze pubbliche** o **Preferiti e cronologia**. Se necessario, inserisci la password. Verifica il **Nome dell’ospite** o il tuo nome Minecraft Java e conferma **Entra**. Quando Minecraft arriva alla schermata del titolo, la mod apre la propria schermata di connessione e prova a entrare nella stanza. Se Minecraft richiede un’impostazione al primo avvio, completala per raggiungere la schermata del titolo. La partita rimane salvata sul PC host.
5. **Per interrompere la condivisione**, l’host salva ed esce dal mondo. Aprire un altro mondo nella stessa sessione non crea una nuova stanza. Per condividerlo, esci da Minecraft e torna in **ONLINE → Online VoxLink**.

Se torni al modulo con il messaggio **Avvio non riuscito**, leggi il motivo in alto a destra. Se il download o il salvataggio è fallito, verifica la connessione e lo spazio libero e riprova con **Start / Options**. I dati inseriti vengono conservati.

La scelta dell’account e le regole di accesso alla stanza sono indipendenti. **Profili locali VoxLink** torna su **No** ogni volta che crei una stanza, pubblica o privata. Scegliendo **Sì**, l’opzione vale solo per il mondo condiviso durante quella sessione e si applica anche alle connessioni LAN dirette. La password protegge solo l’accesso tramite VoxLink. Minecraft non verifica a chi appartenga un nome locale. Un altro giocatore potrebbe usare il tuo nome e accedere al tuo inventario. Evita questa opzione con gli sconosciuti.

![Scelta del nome ospite per entrare in una stanza](../interface/invite.jpg)

Con **Profilo locale**, il launcher propone il nome locale personalizzato o un nome come `Invite_A4B2C7` se usi ancora `Joueur1`. Scegli un nome da 1 a 16 caratteri usando `A–Z`, `a–z`, `0–9` e `_`. Questo PC memorizza un solo nome ospite per tutte le modalità, comune a **Online** e **Gioca come ospite LAN**. Puoi poi assegnargli una tenuta in **Impostazioni → Skin**. CLauncher, **GIOCA** e le partite che ospiti mantengono il tuo nome locale.

Su un campo di testo, **A / Croce** apre la tastiera del menu Online. La croce direzionale seleziona un tasto, **A / Croce** lo inserisce, **X / Quadrato** elimina un carattere, **Start / Options** conferma il testo e **B / Cerchio** annulla l’inserimento.

| Se vuoi… | Come procedere |
| --- | --- |
| Trovare una partita | Scegli la stessa modalità dell’host prima di aprire **Online → Online VoxLink → Stanze pubbliche**. L’elenco mostra le stanze compatibili con questo profilo su Minecraft 26.3 Fabric. Se è vuoto, il launcher riprova fino a sei volte a intervalli di dieci secondi. **X / F5** riavvia la ricerca. |
| Trovare una stanza che manca dall’elenco | Sul PC host, verifica di aver scelto **Pubblica** senza password e di aver confermato con **Pubblica e gioca**. Apri il mondo in **Giocatore singolo**. Appena il codice compare nella chat, l’ospite può usare **Online → Online VoxLink → Entra con codice**, anche se l’elenco è vuoto. |
| Ritrovare una stanza | In **Preferiti e cronologia**, usa **X / Quadrato** per aggiungere o rimuovere un preferito. I codici vengono conservati su questo PC senza le password. Possono scadere anche nei preferiti. In tal caso chiedi un nuovo codice all’host. |
| Risolvere l’errore «Questo nome è già in uso» | Con Microsoft, verifica che ogni PC usi un profilo Java distinto. Con un profilo locale, cambia il **Nome dell’ospite** in **Online** o **Impostazioni → Rete**. Scegli un nome diverso da quelli dell’host e di tutti gli altri giocatori, anche a schermo condiviso. Per ritrovare il tuo inventario in un mondo già visitato, usa esattamente il nome precedente, incluse le maiuscole. |
| Risolvere l’errore «Sessione non valida» | Se la stanza richiede una sessione verificata, usa [**Account Microsoft**](#profilo-locale-o-account-microsoft). Se lo usi già, disconnettiti e accedi di nuovo. Per accogliere amici fidati con profili locali, l’host può ricreare la stanza con **Profili locali VoxLink → Sì** e comunicare il nuovo codice. |
| Rendere visibile una partita su VoxLink | Lascia vuoto il campo **Password**, imposta **Visibilità** su **Pubblica** e conferma con **Pubblica e gioca**. Una password rende automaticamente privata la stanza. Prima dell’avvio il launcher salva una copia dei mondi del profilo in `/userdata/saves/minecraft/catalogue/sauvegardes/`. Verifica di avere spazio sufficiente. I mondi creati successivamente non saranno inclusi nella copia. |
| Risolvere un’incompatibilità del profilo | Verifica la scheda e le versioni su ogni PC, aggiorna il profilo con **X / F5** se necessario e riprova direttamente in **Online VoxLink**. VoxLink non installa mod fornite dall’host. Controlla separatamente le mod personali e le importazioni. |

**PC massimi indica il numero di computer.** Couchcraft consente lo schermo condiviso sull’host. Su ogni PC ospite può giocare una sola persona. I limiti delle mappe includono tutti i giocatori, anche quelli che condividono lo schermo. Anaglyph richiede due giocatori in totale. Les lettres de minuit e La boussole des brumes richiedono esattamente quattro partecipanti. L’uso simultaneo di schermo condiviso e Internet resta da verificare su Batocera.

**Accesso e privacy.** Una stanza privata non viene pubblicata nell’elenco. Usa una password dedicata alla partita. Uno sconosciuto potrebbe modificare un mondo pubblico. Il codice mostrato nella chat può comparire nei log locali di Minecraft. Oscuralo prima di condividerli.

Al primo avvio di Online VoxLink il port scarica il JAR ufficiale di VoxLink e aggiunge Fabric API se manca nel profilo attivo. Controlla dimensioni, impronta SHA-512 e metadati dei file scaricati. I JAR rimangono nella cache, fuori dalle cartelle `mods` personali. Se hai installato VoxLink manualmente, rimuovi la tua copia prima di avviare Online. Il launcher legge le stanze pubbliche dall’elenco HTTPS di VoxLink. Il [ponte Fabric (FR)](../bridge/README.md) trasmette la richiesta alla mod dentro Minecraft. Le password inserite nel launcher non compaiono negli argomenti Java né nella cronologia.

VoxLink è un servizio di terzi. La qualità della connessione dipende dalle reti e dalla disponibilità del servizio. Il servizio e i partecipanti possono vedere il tuo indirizzo IP. Il launcher disattiva l’UPnP automatico, l’inoltro del traffico per altri giocatori, l’invio automatico dei log, la ricerca di aggiornamenti di VoxLink, la pubblicazione dell’elenco delle mod e la loro verifica alla connessione. È comunque possibile usare un relay TURN. Online mantiene le regole di accesso a Minecraft.

### Chat vocale

![Impostazioni predefinite della chat vocale](../interface/vocal.jpg)

La chat vocale è **disattivata per impostazione predefinita**. Per parlare tra due PC, aggiorna il launcher su entrambi. A schermo condiviso, i giocatori sullo stesso PC condividono **un microfono e una voce**. Se giocate insieme sul divano, la modalità **Gruppo** vi permette di sentirvi anche quando i personaggi si allontanano.

1. Sul PC host e su ogni PC da cui vuoi parlare, apri **Impostazioni → Chat vocale** e seleziona **Attiva**. Le impostazioni valgono per tutte le modalità dalla partita successiva.
2. Scegli il **Microfono** con Sinistra e Destra. **X / F5** aggiorna l’elenco. Su **Prova microfono**, conferma con **A / Invio** e parla per cinque secondi. L’indicatore misura il livello su questo PC senza registrare né trasmettere il suono. Se il microfono selezionato è stato scollegato, ricollegalo o scegli un altro ingresso prima di giocare.
3. Sul PC host, scegli **Conversazione → Prossimità** per sentire i personaggi vicini o **Gruppo** per riunire i partecipanti in un gruppo temporaneo indipendentemente dalla distanza.
4. Salva con **Start / F8** su ogni PC. Alla prima attivazione, il launcher scarica [Simple Voice Chat 2.6.28 per Fabric 26.3](https://modrinth.com/plugin/simple-voice-chat/version/6mgv79ZZ) e ne verifica l’impronta SHA-512. La mod rimane nella cache per le partite successive.
5. Per parlare in una stanza, passa da **Online → Online VoxLink** e scegli la stessa modalità di gioco sui due PC. Nell’elenco, le stanze con voce attiva riportano la dicitura **Chat vocale**. Un ospite che lascia la chat vocale disattivata può comunque entrare nel mondo. Sulla stessa rete usa la LAN come al solito.

| Impostazione | Uso in gioco |
| --- | --- |
| **Premi per parlare** | Per impostazione predefinita, tieni premuti **Hotkey + L3** (clic sulla levetta sinistra) mentre parli. Rilascia per interrompere la trasmissione. |
| **A voce** | I suoni dell’ambiente possono essere trasmessi appena superano la soglia. Usa la scorciatoia per disattivare o riattivare il microfono durante la partita. Se mantieni questa modalità, il rilevamento si riattiva a ogni avvio. |
| **Scorciatoia pad** | Abbina Hotkey a L3, R3, L2 o R2. Se disattivi la scorciatoia, assegna un tasto della tastiera nei comandi di Minecraft per parlare in modalità manuale. |
| **Sensibilità** | In modalità automatica parti dal 60%. Aumenta il valore se l’inizio delle frasi viene tagliato, riducilo se i rumori ambientali attivano il microfono. |
| **Volume delle voci** | Regola il volume degli altri giocatori indipendentemente dalla sensibilità del tuo microfono. |

Le impostazioni si trovano in `/userdata/saves/minecraft/catalogue/vocal.json`. Il launcher conserva la mod e la configurazione in `/userdata/system/minecraft-couchcraft/vocal/`. Carica la mod e il [ponte per la chat vocale (FR)](../bridge/voice/README.md) solo se la funzione è attiva. Se hai già installato Simple Voice Chat manualmente nella cartella `mods` di Minecraft classico, evita i duplicati rimuovendo la tua copia o lasciando disattivata la chat vocale nel launcher.

**Con VoxLink**, attiva la chat vocale su entrambi i PC per parlare. La mod usa la porta UDP **24454**. Se è già occupata, chiudi la partita che la usa o disattiva la chat vocale. Sul router non serve configurare l’inoltro di altre porte. Il server LAN dell’host resta accessibile sulla sua rete. Una connessione sovraccarica o un relay lontano possono causare ritardi nella voce.

### Saltare la schermata della versione di CLauncher

Questa impostazione riguarda **GIOCA** con il **profilo locale**. L’account Microsoft attivo, l’avvio come ospite LAN e i due servizi Online usano sempre l’avvio diretto.

Dalla schermata iniziale apri **IMPOSTAZIONI → Avvio e grafica** oppure premi **L3**, **R3** o **F6**. Sulla prima riga premi **Destra** per scegliere **Avvio diretto → Sì**. Conferma con **A / Croce** o **Invio** e scegli **GIOCA** nella schermata iniziale.

Il catalogo rimane disponibile per scegliere profilo, skin e grafica. L’avvio diretto è disattivato per impostazione predefinita e la scelta vale per tutte le schede. Per cambiare il nome locale o la memoria in CLauncher, torna su **No**. Puoi cambiare il **Nome dell’ospite** direttamente in **Online**.

Se mantieni la schermata della versione, il port prepara Minecraft e Fabric prima di aprire CLauncher. Verifica il tuo nome utente, lascia **26.3** e **Fabric**, poi premi **Start** o **Play**. La chiusura automatica attende che il gioco termini normalmente, dando a Minecraft il tempo di salvare il mondo.

### Comandi del catalogo

| Nel catalogo | Controller Xbox / PlayStation | Tastiera |
| --- | --- | --- |
| Scorrere il menu o le schede | Su o Giù | ↑ o ↓ |
| Confermare una voce, installare o selezionare una modalità | A / Croce | Invio |
| Avviare la modalità attiva da GIOCA | A / Croce o Start / Options | Invio |
| Avviare una scheda pronta senza tornare al menu principale | Start / Options | — |
| Cambiare il filtro dei giocatori | Hotkey + Select, oppure Hotkey + RB / R1 se Select è la Hotkey | F4 o Tab |
| Aprire la guida dalla schermata iniziale | AIUTO | F3 |
| Aprire la guida della scheda visualizzata | Sinistra | ← o F3 |
| Scorrere la descrizione | Destra | → o Pag giù |
| Cambiare sezione della guida | Su o Giù | ↑ o ↓ |
| Proseguire la lettura o risalire nella guida | Destra o Sinistra | → o ← |
| Scegliere le skin dal menu principale o dalle Impostazioni | LB / L1 | F1 |
| Aprire la griglia su un nome utente o scegliere la skin visualizzata | A / Croce | Invio |
| Cambiare pagina nella griglia delle skin | LB e RB / L1 e R1 | F1 e F2 |
| Passare al pacchetto successivo nella griglia | X / Quadrato | F5 |
| Passare al pacchetto successivo nell’elenco dei nomi | RB / R1 | F2 |
| Salvare le tenute su questo PC dall’elenco dei nomi | Start / Options | F8 |
| Aprire la conferma di invio dalla riga Microsoft, fuori dalla griglia | X / Quadrato | F5 |
| Aprire Avvio e grafica dal menu principale o dalle Impostazioni | Clic su L3 o R3 | F6 |
| Ingrandire l’anteprima dell’impostazione grafica selezionata | Y / Triangolo | F2 |
| Regolare il corpo in prima persona o il rilievo per giocatore | Y / Triangolo | F2 |
| Confrontare i valori nell’anteprima senza applicarli | Sinistra o Destra | ← o → |
| Salvare le impostazioni di Rete o Chat vocale | Start / Options | F8 |
| Ripristinare solo le impostazioni di rendering in Avvio e grafica | X / Quadrato poi A / Croce | F5 poi Invio |
| Verificare e aggiornare il profilo | X / Quadrato | F5 |
| Rimuovere le estensioni dal profilo | Y / Triangolo | Canc |
| Annullare, tornare indietro o uscire dal menu principale | B / Cerchio | Esc |

Il menu supporta anche il mouse. Se GTK 3 non è disponibile, viene usato l’avvio classico.

Lo sfondo e il carattere [Jersey 10](../interface/OFL.txt) sono inclusi nel catalogo. Il launcher legge il logo dal gioco installato sul PC. Se il logo manca, usa il titolo in stile pixel visibile nell’immagine.

### Sopravvivenza su misura

Vuoi esplorare e cucinare nello stesso mondo? Apri **MODALITÀ DI GIOCO → Sopravvivenza su misura**. La fattoria e i sotterranei sono già selezionati.

| Attività | Estensione | Per iniziare |
| --- | --- | --- |
| Cucina e orto | Farmer’s Delight Refabricated | Avvia le prime coltivazioni e prepara un pasto. |
| Sotterranei e taverne | Dungeons and Taverns | Cerca una taverna e il suo cartografo. |
| Nuovi paesaggi | Terralith | Esplora le montagne e i nuovi biomi. |
| Obiettivi da completare | BlazeandCave’s Advancements | Apri **Progressi** per scegliere una sfida. I testi sono in inglese. |

1. Spostati con **Su / Giù**. Usa **A / Croce** o **Invio** per selezionare o deselezionare un’attività. Scegline almeno una.
2. Premi **Start** o scendi fino al pulsante di conferma. Il launcher prepara insieme le mod e ti riporta alla scheda corrispondente.
3. Seleziona la scheda con **A** e scegli **GIOCA**. Se si apre CLauncher, premi **Start**. In **Giocatore singolo** crea un mondo in modalità Sopravvivenza. Una volta che G1 è nel mondo, gli ospiti entrano con **Start**.

**Riprendere la partita.** Ciascuna delle 15 combinazioni ha i propri mondi. Seleziona la scheda già installata oppure scegli di nuovo le stesse attività in qualsiasi ordine. Se scegli una sola attività ritrovi la scheda originale con i vecchi salvataggi. Se aggiungi o togli un’attività, passi a una combinazione diversa. In LAN prepara la stessa combinazione su ogni PC.

Fabric carica le mod all’avvio. Rimuovere una mod che aggiunge blocchi o modifica la generazione del terreno può rendere un mondo inutilizzabile. Per cambiare attività, esci da Minecraft e torna al catalogo. Le campagne seguono regole proprie e rimangono separate.

### Scegliere le skin

**Con un account Microsoft attivo**, vai in **Impostazioni → Skin**. Sulla riga **Microsoft** di G1, verifica il tuo nome Java, apri la griglia con **A / Croce** o **Invio** e scegli una tenuta. Gli altri profili conservano le proprie scelte, anche se il tuo nome CLauncher è identico.

| Dove vuoi usare questa skin? | Quando torni sulla riga Microsoft di G1 |
| --- | --- |
| Solo su questo PC con Batocera | Conferma **Applica in locale** con **Start / Options** o **F8**. I giocatori a schermo condiviso vedono la tua tenuta. Il profilo Java rimane invariato. |
| Su tutti i tuoi dispositivi e sui server che mostrano le skin ufficiali | Premi **X / Quadrato** o **F5** per aprire **Profilo Java**. Controlla l’anteprima e il nome utente. Scegli le braccia con **Sinistra / Destra**. La scelta iniziale è **Annulla**. Seleziona **Invia** con **Su / Giù**, poi conferma con **A / Croce** o **Invio**. |

Conserva il PNG della vecchia skin se vuoi ripristinarla in seguito. **Invia** modifica il profilo Java e lascia inalterate le impostazioni locali. La modifica può richiedere un po’ di tempo prima di diventare visibile. [Dettagli sull’invio (FR)](../COMPTES.md#changer-le-skin-de-j1)

**Per mostrare la skin ufficiale su questo PC con Batocera**, apri la griglia di G1, scegli la prima casella **Skin dell’account** e poi **Applica in locale**. È la scelta predefinita. Se avevi scelto una tenuta locale, potrebbe nascondere la nuova skin finché non torni a questa casella.

#### Scegliere le tenute locali dei giocatori

Una skin cambia l’aspetto del tuo personaggio. Le texture cambiano l’aspetto del mondo. Su questo PC **a ogni nome utente corrisponde la stessa tenuta in tutte le modalità**. Dopo l’aggiornamento il launcher riprende il guardaroba di Minecraft classico. Se non ne avevi uno, usa il più recente tra quelli delle modalità installate. I file precedenti rimangono al loro posto.

1. Apri **IMPOSTAZIONI → Skin** o premi **LB / L1** o **F1** nella schermata iniziale o in **IMPOSTAZIONI**. Il primo nome utente è già selezionato. Scegli il giocatore con **Su / Giù**, poi apri la griglia con **A / Croce** o **Invio**.
2. Scorri le **24 anteprime per pagina** (8 colonne × 3 righe) con la croce direzionale o le frecce della tastiera. Cambia pagina con **LB / RB** su Xbox, **L1 / R1** su PlayStation o **F1 / F2** sulla tastiera. Con **X / Quadrato** o **F5** passi al pacchetto successivo.
3. Premi **A / Croce** o **Invio** per scegliere la tenuta, attivare le skin e tornare all’elenco. Con **B / Cerchio** o **Esc** chiudi la griglia senza cambiare tenuta. Ripeti l’operazione per gli altri giocatori.
4. Nell’elenco dei nomi utente premi **Start / Options** o **F8** per salvare le scelte locali di tutti i giocatori. Con **B / Cerchio** o **Esc** annulli le scelte locali non salvate. Alla prima attivazione il launcher scarica CustomSkinLoader.
5. Scegli **GIOCA** nella schermata iniziale, poi premi **Start** se si apre CLauncher. Ogni ospite deve scegliere il nome utente giusto quando entra in partita. Una volta nel mondo, premi **Su sulla croce direzionale** o **F5** per vedere il tuo personaggio di spalle, poi di fronte. Premi una terza volta per tornare alla visuale abituale.

**Scelta rapida senza aprire la griglia** — Su un nome utente, cambia tenuta con **Sinistra / Destra** e passa al pacchetto successivo con **RB / R1** o **F2**. Sulla riga sopra il primo nome, usa **Sinistra / Destra** per attivare o disattivare le skin per tutti i giocatori.

Il catalogo propone **147 modelli in 14 collezioni**. Il launcher installa direttamente 129 skin. Il guardaroba conserva le scelte precedenti e i tuoi PNG personali. Per passare da Mario a Spider-Man, seleziona il nome del giocatore che indossa la skin di Mario e premi una volta **R1 / F2**.

| Collezione inclusa | Skin |
| --- | --- |
| Videogiochi | Mario, Bowser, Link, Yoshi, Zelda, Toad, Wario, Waluigi, Shy Guy, Donkey Kong, Samus Aran, Mega Man, Sonic, Reimu Hakurei, Ayano Aishi, Yuri (DDLC), Link con scudo, Link in blu |
| Fumetti | Spider-Man, Batman, Iron Man, Captain America, Deadpool, Groot, Joker, Miles Morales, Loki, Venom, Ciclope, Wolverine, Captain America 2 |
| Manga e giochi | Goku Super Saiyan, Luffy, Ash, Yoshi rétro, Cavaliere, Mago azzurro, Hu Tao, Son Goku, Naruto Uzumaki, Itachi Uchiha, Roronoa Zoro, Zenitsu Agatsuma, Ayanokoji, Scolara in rosso, Abito scarlatto, Saber in armatura |
| Cartoni animati | Homer Simpson, Taz, Winnie, Minion, Rick Sanchez, Peter Griffin |
| Avventura | Stormtrooper, Pirata scheletro, Aviatore, Zombie, Herobrine elegante, Armatura di cuoio, Rana pirata, Ghostface, Capitano pirata, Re del Nether, Soldato mascherato, Fabbro, Boscaiolo, Ombra dorata, Esploratore, Eroe col mantello, Volpe maga, Vecchio saggio, Saggio in toga, Maschera notturna, Ufficiale in kaki |
| Animali e feste | Babbo Natale, Elfa di Natale, Pinguino natalizio, Ronald, Panda gigante, Doge, Neko, Neko rosa, Pupazzo di neve, Gorilla, Gatto nero, Pinguino con sciarpa, Papero natalizio, Grinch, Steve natalizio, Sciarpa grigia, Berretto di Natale, Scimmia con occhiali |
| Stili | Giacca rossa, Rosa pastello, Gentleman, Cravatta rossa, Catena d’oro, Awesome Boy, Galaxy Girl, GamerFleet, Jazzghost, Jenny Belle, Verity, Papillon, Vestito rosa, Cardigan beige, Capelli rosa, Grembiule nero, Giacca crema |
| Stravaganze | Gatto in abito, Zombie pollo, Volpe elegante, Pigiama da volpe, Zombie rosa, Steve in toga, Zucca, Papero pilota, Steve pollo, Agente Pollo |
| Moda urbana | Abito nero, Felpa blu, Occhiali da sole, Maglietta bianca, Felpa con ragno, Stile gotico, Creeper al neon, Abito arancione, Trecce verdi, Portogallo n. 7 |

Se hai già copiato `Skins-26.zip`, puoi lasciarlo al suo posto. Il guardaroba nasconde i duplicati noti negli ZIP e conserva la tenuta già indossata da ogni giocatore. Per tenere da parte una variante, aggiungi il suo PNG in `skins/mes-skins/`.

Alla prima apertura il guardaroba scarica gli altri 18 PNG dagli autori, li verifica e li conserva nella cache. **Classici**, **Fantasy** e **Agenti** usano le creazioni di [Alexander Tkachev](https://github.com/sasha-tkachev/minecraft-skins) e l’[ingegnere di Melanie Meier](https://github.com/MelanieMeier/minecraft-wardrobe). **Animali** e **Città** provengono da [SkinStash](https://handmadeskins.com/about/). Il launcher carica le tenute con [CustomSkinLoader](https://modrinth.com/mod/customskinloader).

**Aggiungere i tuoi modelli.** Copia il pacchetto senza decomprimerlo in `/userdata/saves/minecraft/skins.zip`. Puoi anche copiare PNG o più ZIP in `/userdata/saves/minecraft/skins/mes-skins/`. Sono ammessi i PNG Java da 64 × 64 e i vecchi PNG da 64 × 32. Riapri il selettore. Ogni collezione prende il nome dal relativo ZIP e `skins.zip` compare come **Il mio pacchetto**.

I vecchi file `/userdata/saves/minecraft/skins/<pseudo>.png` restano disponibili come **PNG personale**. Il launcher conserva le copie selezionate in `catalogue/vestiaire/` senza modificare gli originali. Se cambi nome utente in CLauncher o aggiungi un nuovo ospite durante la partita, chiudi il gioco e riapri il guardaroba per scegliere la sua tenuta. Ogni PC usa i propri file.

### Personaggi 3D

Questa opzione sperimentale usa [Better Player Model 1.1.6](https://github.com/Zhop0rez/BetterPlayerModel/releases/tag/v1.1.6) per Fabric 26.3. Il guardaroba propone **34 modelli fin dall’installazione** (quattro creazioni del progetto e 30 modelli YSM) e **22 personaggi aggiuntivi** in **Wine Fox & Friends**. La griglia e l’anteprima grande mostrano ogni personaggio a figura intera in una posa fissa, senza gli effetti degli shader.

| Cavaliere | Raminga | Mago | Esploratore |
| --- | --- | --- | --- |
| ![Cavaliere](../modeles-3d/chevalier.png) | ![Raminga](../modeles-3d/rodeuse.png) | ![Mago](../modeles-3d/mage.png) | ![Esploratore](../modeles-3d/explorateur.png) |

1. In **Impostazioni → Skin** apri **Personaggi 3D** con **Y / Triangolo** o **F7**.
2. Per aggiungere i personaggi bonus scegli **Wine Fox & Friends** in basso a destra nella prima pagina e conferma con **A / Croce** o **Invio**. Il launcher scarica la collezione una volta sola (circa 10 MiB), crea i ritratti su questo PC e apre la prima pagina della collezione. Puoi tornarci dalla stessa casella.
3. Scegli la posizione da G1 a G4 con **LB / RB**, **L1 / R1** o **F1 / F2**. Scorri le pagine con la croce direzionale, poi conferma il personaggio con **A / Croce** o **Invio**. Puoi mantenere la skin abituale per alcune posizioni. Il modello resta associato alla posizione in Couchcraft, anche con un account Microsoft.
4. Salva con **Start / Options** o **F8**. Alla prima attivazione il launcher prepara la mod e Fabric API. Avvia un mondo e guarda il personaggio in terza persona con **F5**. Il caricamento del modello può richiedere qualche secondo.
5. Per ripristinare le skin e gli effetti originali, torna alla griglia 3D, premi **X / Quadrato** o **F5**, poi salva. Puoi anche scegliere **Skin classica** per una sola posizione.

**Compatibilità.** Puoi combinare modelli YSM e skin PNG nella stessa partita. In **Impostazioni → Avvio e grafica**, l’opzione **Animazioni del giocatore → Fluide** conserva le animazioni fluide dei giocatori con skin PNG e adatta la camminata, la corsa, i colpi con gli attrezzi e lo scavo ai modelli 3D compatibili. Il risultato è sperimentale e varia a seconda del modello. L’opzione **Classiche** ripristina le animazioni originali di ciascun modello senza cambiare le tenute. Puoi regolare il corpo in prima persona e il rilievo per ogni giocatore.

I modelli del guardaroba vengono caricati sul client. Il launcher non li invia né al server né al profilo Java. Gli altri PC possono quindi mostrare le skin abituali. Resta valido il limite di giocatori della mappa.

**Miniatura del giocatore in partita.** Better Player Model può mostrare una piccola copia del personaggio in alto a sinistra. Il launcher la nasconde per impostazione predefinita. Per rivederla vai in **Impostazioni → Avvio e grafica → Miniatura del giocatore**, scegli **Sì** e applica. La scelta vale per tutte le modalità con un modello 3D e si applica di nuovo all’avvio del gioco. Gli FPS, la visuale in terza persona e i ritratti del guardaroba si regolano separatamente.

**Collezione YSM inclusa.** Nella griglia 3D premi la levetta destra (**R3 / RS** o **F6**) per visualizzare i 30 modelli YSM su cinque pagine. Premi di nuovo o usa Indietro per rivedere tutti i modelli. Il filtro conserva le quattro scelte attuali. All’avvio vengono caricati solo i personaggi selezionati.

- **Per fare una prova in quattro**, seleziona Mili, AnAn, Vivi e Gemini Glace. Per distinguere due giocatori prova la volpe nera e quella bianca. Gemini Glace usa una texture da 256 px e Gemini Étoiles una da 1.024 px.
- **Star Bai (Sta)** si trova in Wine Fox & Friends, fuori dal filtro YSM. Se la collezione è già installata, alla prima apertura il launcher ricrea in locale le 22 immagini a figura intera senza scaricare di nuovo i modelli.
- **Senza connessione** hai accesso a tutte le anteprime incluse fin dall’installazione. Se in una vecchia installazione manca la miniatura di Changli, Escanor, Sun Wukong o Tokai Teio, il launcher può caricare un’immagine di riserva da 9Minecraft e conservarla su questo PC.
- [Le 30 schede esaminate e le anteprime (FR)](../modeles-3d/SELECTION.md) · [Crediti e condizioni di ridistribuzione (FR)](../modeles-3d/ysm/CREDITS.md). Diversi modelli sono riservati all’uso non commerciale.

**Importare un modello personale.** Copia un file `.ysm` proveniente da una fonte attendibile, di massimo 16 MiB, in `/userdata/saves/minecraft/skins/mes-modeles-3d/`. Per l’anteprima aggiungi un PNG con lo stesso nome. Chiudi e riapri il guardaroba. La mod legge il file all’avvio della partita. Se il formato non viene riconosciuto, mantieni la skin abituale.

**Wine Fox & Friends.** I personaggi provengono dalla versione Pure Java della mod. I file della collezione restano sul PC. Il launcher verifica ogni parte prima di creare la cache. Conserva i modelli, le texture, le animazioni, 28 effetti sonori, i crediti e le licenze degli autori. Il download esclude i 26 file musicali e in un’animazione di MoMo viene disattivata la riproduzione di un disco del gioco. I balli restano disponibili. Gli effetti sonori dipendono dalla tenuta e dall’azione. Il launcher prepara per la sessione solo i personaggi selezionati.

**JAR completo facoltativo.** Se hai già il file completo, copialo in `/userdata/saves/minecraft/catalogue/imports/better-player-model-pure-java-1.1.6-26.3.jar`. Il launcher ne controlla l’impronta SHA-256 e lo carica per primo senza modificarlo, anche se la versione automatica è nella cache. I personaggi sono subito disponibili con i suoni del file locale.

**Prova su Batocera.** Inizia con un mondo classico, assegna i quattro modelli diversi e fai entrare ogni giocatore premendo Start sul suo controller. Metti i giocatori uno accanto all’altro, passa alla visuale esterna e fai camminare e saltare ogni giocatore. Controlla le altre tre visuali, poi fai uscire e rientrare un ospite. Ripeti la prova con Omega Iris se lo usi. La simulazione con quattro visuali verifica le assegnazioni e il mantenimento delle animazioni. La resa grafica e le prestazioni sull’hardware reale restano da confermare.

### Impostazioni grafiche comuni a tutte le modalità

Apri **IMPOSTAZIONI → Avvio e grafica**. Puoi anche premere **L3**, **R3** o **F6** nella schermata iniziale o in **IMPOSTAZIONI**. Se il clic di una levetta funge da Hotkey, usa l’altra. Le scelte valgono per tutte le modalità di questo PC. Le visuali condividono lo stesso profilo grafico. Puoi regolare **Corpo in prima persona** e **Skin in 3D** separatamente per ogni giocatore da G1 a G4. Resta valido il limite di giocatori di ogni avventura.

La seconda riga, **Profilo grafico**, offre tre scelte. Conferma con **A / Croce** o **Invio**. Puoi mantenere le tue impostazioni degli FPS e del VSync per tutti i profili.

| Profilo | Resa grafica | Distanza in singolo | Distanza in 2–4 | Simulazione |
| --- | --- | --- | --- | --- |
| Personalizzato | Riprende le tue scelte di motore, texture e shader | Come da impostazioni | Come da impostazioni | Secondo il gioco |
| Realistico | Texture a scelta, Derivative 26.5 e OpenGL | 16 chunk | 12 chunk | 8 chunk |
| Ultrarealistico | Texture a scelta, visuale più ampia ed effetti di distruzione con Physics Mod | 32 chunk | 16 chunk | 12 chunk |

**Cambiare alberi, erba e blocchi**

1. In **Impostazioni → Avvio e grafica → Profilo grafico** scegli **Realistico** o **Ultrarealistico**.
2. Scendi fino a **Texture**. Prova **rotrBLOCKS 128x · 3D** per dare volume al fogliame. Se giocate in quattro, inizia con **Realistico** e **rotrBLOCKS 128x · 2D**, più leggero. **ModernArch 128x** è adatto alle costruzioni moderne e **Optimum Realism 64x** ai blocchi dettagliati.
3. Se hai scelto un pacchetto diverso da Patrix, regola **Creature di Patrix** subito sotto **Texture**. Lascia **Sì** (impostazione predefinita) per combinare, ad esempio, gli animali di Patrix con il fogliame di rotrBLOCKS. Con **No** mantieni le creature del pacchetto scelto o del gioco.
4. Conferma con **A / Croce** o **Invio**. Per rotrBLOCKS accetta le condizioni dell’autore. Il launcher memorizza un pacchetto distinto per **Realistico**, **Ultrarealistico** e **Personalizzato**.

**Creature di Patrix** è una scelta comune ai due profili realistici. Con **Sì** il launcher dà la precedenza ai modelli, alle texture e alle varianti delle creature disponibili nell’archivio di Patrix. Li prepara sul tuo PC e lascia intatti gli ZIP originali. I blocchi e la vegetazione restano quelli del pacchetto scelto. Il risultato in partita è ancora da verificare. Il pacchetto completo [Patrix 32× Basic](https://www.curseforge.com/minecraft/texture-packs/patrix-32x/files/9400829), proposto per impostazione predefinita, include già le sue creature. Quando lo selezioni, quindi, la riga scompare. Per la tenuta del tuo personaggio apri [**Impostazioni → Skin**](#scegliere-le-skin).

A prescindere dal pacchetto, entrambi i profili realistici mantengono [Derivative](https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166), Lithium, Continuity (correzione dei vetri), Entity Model Features (EMF) ed Entity Texture Features (ETF). Le distanze, le animazioni del giocatore e la fisica del profilo restano invariate.

Derivative mantiene le mappe delle normali per i dettagli delle superfici. Le mappe speculari e la parallasse restano disattivate per evitare gli artefatti rossi segnalati da [Darknior](https://github.com/Darknior/Bato-Minecraft/blob/v0.5.1/docs/ultra-realism.md). Il [modulo della distanza](../bridge/distance/RenderDistance.java) si adatta al passaggio da una a più visuali locali e viceversa. I soli giocatori in rete non provocano questo cambiamento. Il server può limitare la distanza. Le prestazioni in quattro restano da misurare su Batocera.

**Animazioni del giocatore.** Apri **Impostazioni → Avvio e grafica → Animazioni del giocatore**, scegli **Fluide**, poi conferma **Applica** con **A / Croce** o **Invio**. Una volta nel mondo, premi **Su sulla croce direzionale** o **F5** e muoviti per vedere il personaggio in movimento. Per disattivare la mod torna a **Classiche** (valore predefinito) e applica la scelta.

Se necessario, il launcher scarica [Smooth Player Animations 2.1.0+26.3 per Fabric](https://modrinth.com/mod/smoothplayeranimations/version/F86g7aQe) (`spa_packs`) e Fabric API. Il port non distribuisce questi JAR. L’impostazione agisce sul client per tutte le visuali e le modalità di questo PC, con o senza Patrix.

- **Skin PNG** · Smooth Player Animations anima la camminata, la corsa e i salti anche se un altro giocatore usa un modello 3D.
- **Modello 3D** · Se almeno una posizione usa un modello, con **Fluide** il launcher aggiunge anche `couchcraft-motion.jar`. Questo modulo sperimentale di compatibilità anima le braccia e le gambe durante la camminata e la corsa. Anima anche il braccio che colpisce con un attrezzo o scava un blocco, da fermo e in movimento. In prima persona il gesto si applica anche alle mani che Better Player Model disegna separatamente. Il risultato dipende dal modello. Mangiare, bere, tirare con l’arco e le altre azioni speciali mantengono le animazioni originali, così come i modelli incompatibili.

Con **Fluide** il launcher carica anche [Couchcraft Animations](../bridge/animations/SharedViews.java). Questa correzione mantiene i movimenti in ogni visuale quando Couchcraft passa da un giocatore all’altro. Se avevi già scelto **Fluide**, basta aggiornare il launcher. Per verificare il risultato, fai correre G1 mentre G2 scava con un piccone. Osserva le due visuali, poi cambia inquadratura con **F5** e riprova invertendo i ruoli. La resa a schermo condiviso resta da confermare su Batocera.

Se Minecraft classico segnala un conflitto fra animazioni, chiudi il gioco e sposta i vecchi JAR interessati fuori da `/userdata/saves/minecraft/mods/` per conservarli a parte. Gli identificativi da cercare sono `smoothplayeranimations`, `smoothplayeranimations_lv2` e `mc_motion_matching`. Riavvia quindi il gioco.

**Corpo in prima persona e skin in 3D.** I due effetti sono indipendenti e il valore predefinito per entrambi è **No**. In **Impostazioni → Avvio e grafica** usa **Sinistra / Destra** su una di queste righe per cambiare l’impostazione per tutti i giocatori. Per personalizzare un effetto in base alla posizione, segui questi passaggi.

1. Seleziona la riga dell’effetto e apri **Per giocatore** con **Y / Triangolo** o **F2**.
2. Scegli la posizione da **G1** a **G4** con **Su / Giù**. Modifica il valore con **Sinistra / Destra**. Se usi il mouse, fai clic sulla posizione desiderata.
3. Torna all’elenco con **Y / Triangolo** o **F2** per regolare l’altro effetto. Nel pannello, **B / Cerchio** o **Esc** annulla le modifiche della riga.
4. Premi **A / Croce** o **Invio** per applicare le scelte a tutte le modalità. Ad esempio, puoi attivare il corpo per G1 e G2 e il rilievo solo per G2.

**Corpo in prima persona** ti permette di vedere il tuo personaggio quando guardi in basso. Con un modello YSM questo effetto è sperimentale. Nasconde la tua testa solo nella tua visuale in prima persona. Gli altri giocatori continuano a vedere il tuo personaggio per intero. Se un accessorio ti ostacola la visuale, disattiva l’effetto per la tua posizione. La resa in quattro resta da confermare su Batocera.

**Skin in 3D** dà volume ai dettagli disegnati sullo strato esterno di una skin PNG. I modelli YSM mantengono il volume originale indipendentemente da questa impostazione. Premi **Su sulla croce direzionale** o **F5** e osserva da vicino il tuo personaggio di tre quarti. In **Videogiochi** confronta, ad esempio, la tunica di Link con la salopette di Mario. La tunica copre una parte maggiore del busto. Una skin priva di secondo strato resta piatta.

Su Fabric 26.3, CustomSkinLoader 15.2 fornisce già una texture leggibile da 3D Skin Layers 1.12.0. Quando attivi insieme **Skin in 3D** e **Animazioni del giocatore → Fluide**, il launcher aggiunge automaticamente [Couchcraft Relief](../bridge/relief/AnimatedLayers.java) per far sì che i rilievi delle skin PNG seguano i movimenti, anche se altri giocatori usano un modello 3D. Funziona sul client senza modificare i PNG né le mod originali. Per confrontare la resa mantieni la stessa skin e cambia solo le animazioni in **Classiche**. La resa in partita resta da confermare su Batocera.

**Confrontare le anteprime.** In **Avvio e grafica** seleziona **Profilo grafico**, **Shader Complementary**, **Texture**, **Distanza di rendering** o, se è attivo uno shader, **Qualità degli shader**. Premi **Y / Triangolo** o **F2** per ingrandire l’anteprima della riga. In questa schermata usa **Sinistra / Destra** per scorrere i valori di quella sola impostazione senza applicarli. Con **B / Cerchio** o **Esc** torni alla schermata delle impostazioni.

Le immagini degli autori e di Darknior danno un’idea della resa, che può variare sul tuo PC. Il paesaggio di esempio di **Realistico** illustra lo shader Derivative. L’autore non specifica quali texture abbia usato nell’immagine. Per la distanza e la qualità alcuni schemi illustrano le differenze. Le altre impostazioni, come il limite degli FPS, mantengono la spiegazione senza anteprima.

**Vedere le tue schermate.** In Minecraft premi **F2**. La prossima volta che apri il launcher, l’ultima schermata acquisita illustra il profilo, il pacchetto, le animazioni e gli effetti del giocatore scelti su questo PC. Con **Personalizzato** devono corrispondere anche le altre impostazioni grafiche. Per confrontare due pacchetti, acquisisci le schermate nello stesso luogo.

Gli originali restano in `screenshots/` e nessuna schermata viene inviata online. Il launcher salva le copie in `/userdata/saves/minecraft/catalogue/graphismes/` e conserva le otto più recenti per **Personalizzato** (`custom-<empreinte>.png`). La vecchia copia `custom.png` resta sul disco. Premi di nuovo F2 in partita per associare un’immagine alle impostazioni attuali.

**Onde e fisica.** Ultrarealistico usa [la versione pubblica di Physics Mod 3.2.8](https://modrinth.com/mod/physicsmod/version/jTBmURC6). Per le onde Ocean V3 dell’esempio devi avere una tua copia di `physics-mod-pro-v190b-fabric-mc-26.3.jar` in `/userdata/saves/minecraft/catalogue/imports/`. Applica di nuovo Ultrarealistico. Il launcher verifica il file, prepara la variante Ocean V3 di Derivative sul tuo PC e conserva l’archivio originale. Per ripristinare l’edizione pubblica, togli il JAR Pro dalla cartella delle importazioni e conferma di nuovo il profilo. Il launcher non distribuisce l’edizione Pro.

**Eccezioni.** Anaglyph, Tales of Silta, Rule Zero e City of the Dead mantengono le proprie risorse e non attivano i due profili realistici. Per le altre modalità scegli **Personalizzato** per tornare alle impostazioni manuali descritte di seguito. I JAR aggiunti da questi due profili restano nelle sessioni temporanee.

Il pannello di destra spiega il valore selezionato appena premi **Sinistra / Destra**. Puoi confrontare le opzioni prima di confermare. L’aggiornamento mantiene le impostazioni comuni. Se usavi ancora impostazioni specifiche per ogni avventura, il launcher riprende quelle di **Minecraft classico**.

| Contatore FPS | Sincronizzazione verticale |
| --- | --- |
| ![Visualizzazione permanente degli FPS](../interface/fps.jpg) | ![Attivazione del VSync](../interface/vsync.jpg) |

1. Scegli un’impostazione con **Su / Giù** e modifica il valore con **Sinistra / Destra**. Per una prima prova in quattro seleziona **Reimagined**, **Media**, **12 chunk** e **OpenGL**.
2. Premi **A / Croce** o **Invio** per scaricare e verificare i componenti. Con **B / Cerchio** o **Esc** annulli le modifiche in corso. Se il download fallisce, resta valida la selezione precedente.
3. Scegli **GIOCA** nella schermata iniziale. Se si apre CLauncher, mantieni **26.3** e **Fabric**, poi premi **Start**. Una volta che G1 ha caricato il mondo, ogni ospite preme **Start**. Per ridurre il carico prova 8 chunk, la qualità bassa o Omega senza shader.
4. Per reimpostare la grafica di tutte le modalità riapri **IMPOSTAZIONI → Avvio e grafica** e premi **X / Quadrato** o **F5**, poi **A**. La tua scelta di avvio diretto rimane invariata. Sulla scheda di una modalità installata, X / F5 serve per l’aggiornamento.

| Impostazione | Scelte e limiti |
| --- | --- |
| Motore | Couchcraft classico usa il rendering abituale. Omega aggiunge Sodium per il terreno e Iris per gli shader. Prova Omega senza shader per confrontare le prestazioni in quattro. |
| Shader | [Reimagined](../interface/shaders.jpg) mantiene le nuvole cubiche. Unbound dà un aspetto più realistico al cielo e all’acqua. Entrambi attivano Omega. Rule Zero mantiene gli shader disattivati. |
| Qualità | Riguarda solo gli shader. Le ombre arrivano fino a 96 blocchi con qualità Bassa, 128 con Media, 192 con Alta e 224 con Ultra. Alta aggiunge le ombre delle creature. Ultra aggiunge, fra le altre cose, luci colorate e pozzanghere. |
| Luminosità notturna | **Naturale** (predefinita) conserva la luminosità dello shader. Prova **Poco più luminosa**, **Luminosa** o **Molto luminosa** per distinguere meglio i giocatori di notte. |
| Profondità di campo | Solo con **Realistico** e **Ultrarealistico**. **Primo piano nitido** (predefinito) misura la distanza in nove punti per visuale. Il personaggio e i primi cinque blocchi restano a fuoco. La messa a fuoco segue il paesaggio con gradualità e la sfocatura in lontananza è limitata. **Cinematografica** mette a fuoco il bersaglio e sfoca ciò che gli sta davanti e dietro. **Leggera** mantiene questa messa a fuoco con un’intensità della sfocatura pari al 20%. **Disattivata** elimina l’effetto. |
| Texture | Vanilla, Faithful 32x e 64x, Stay True Updated, Optimum Realism 64x, rotrBLOCKS 128x in 2D o 3D e ModernArch 128x. «Pacchetti del gioco» conserva i tuoi pacchetti in Minecraft classico e applica Vanilla alle altre modalità. Anaglyph, Tales of Silta, Rule Zero e City of the Dead mantengono sempre le proprie risorse. |
| Distanza di rendering | Come nel gioco, 8, 12, 16, 24 o 32 chunk. La distanza di simulazione resta invariata. |
| Animazioni del giocatore | La scelta **Classiche** (predefinita) conserva i movimenti del gioco e dei modelli 3D. **Fluide** attiva Smooth Player Animations per i PNG e adatta la camminata, la corsa, i colpi con gli attrezzi e lo scavo ai modelli 3D compatibili (sperimentale). |
| Corpo in prima persona | [First-person Model 2.8.0](https://modrinth.com/mod/first-person-model/version/habJ03jb) con Not Enough Animations 1.12.8 e Fabric API. Premi **Y / Triangolo** o **F2** per scegliere i giocatori. In partita **F6** agisce su tutte le visuali abilitate. Supporto sperimentale per i modelli YSM. |
| Skin in 3D | [3D Skin Layers 1.12.0](https://modrinth.com/mod/3dskinlayers/version/Dt9uLOmM) dà volume allo strato esterno delle skin PNG. Premi **Y / Triangolo** o **F2** per scegliere i giocatori. I modelli YSM hanno già un volume proprio. |
| API grafica | Come nel gioco, OpenGL o Vulkan. Vulkan attiva Omega. Il gioco tiene conto della preferenza in base all’hardware e al driver. Il port mantiene la gestione dei comandi tramite X11 / XWayland. |
| Mostra FPS | **Sempre** mostra il contatore nativo di Minecraft durante la partita. **Con F3** lo mostra solo nel pannello di debug. **Come nel gioco** ripristina la scelta della modalità. |
| VSync (sinc. verticale) | **Attiva** riduce le interruzioni orizzontali dell’immagine quando ruoti la visuale. **Disattivata** può ridurre il tempo di risposta. **Come nel gioco** ripristina la preferenza della modalità. |
| [Limite FPS](../interface/limite-fps.jpg) | **30, 60, 90 o 120 FPS** limitano il numero di fotogrammi calcolati al secondo. **Senza limite** rimuove il limite di Minecraft. **Come nel gioco** ripristina il valore precedente di ogni modalità. |

**Se G2 appare completamente nero di notte**, prova **Impostazioni → Avvio e grafica → Luminosità notturna → Luminosa**, poi conferma **Applica**. La riga compare con **Realistico** e **Ultrarealistico** (Derivative o Derivative-Pro). In **Personalizzato** attiva prima **Complementary Reimagined** o **Unbound**. Tutte le visuali condividono questa impostazione, che lascia invariata la gamma del gioco. Non ha effetto nelle modalità senza shader come Rule Zero.

**Se l’arma è sfocata in prima persona**, scegli **Impostazioni → Avvio e grafica → Profondità di campo → Primo piano nitido**, poi conferma **Applica**. Puoi mantenere First-person Model e le tue animazioni. Per questa impostazione comune a tutte le visuali, il launcher prepara una variante di Derivative sul tuo PC a partire dallo ZIP verificato. L’originale resta intatto e non occorrono altri download. Nella visuale di spalle, lo shader usa anche le distanze ai due lati del personaggio per evitare che la testa attiri la messa a fuoco. Lo shader limita il raggio di sfocatura a due pixel e conserva nitida una parte dell’immagine. Per isolare questo effetto, confronta il risultato con **Disattivata** mirando allo stesso blocco dopo aver riavviato il gioco.

Il contatore, il VSync e il limite degli FPS sono indipendenti. Tutti e tre usano **Come nel gioco** per impostazione predefinita, così da conservare le preferenze di ogni modalità. Il port usa `debug-profile.json` per il contatore e le voci `enableVsync` e `maxFps` in `options.txt` per la sincronizzazione e il limite. Dopo la conferma, le scelte si applicano al prossimo avvio della modalità.

**Su una TV a 60 Hz** inizia con [60 FPS](../interface/limite-fps.jpg). In quattro, il limite vale per tutta la finestra. Se la frequenza oscilla molto tra 30 e 60 FPS, prova 30 FPS per ottenere un ritmo più regolare. Anche in modalità **Senza limite**, il VSync o il driver può comunque limitare il numero di fotogrammi visualizzati.

**Per confrontare due impostazioni** attiva **Mostra FPS → Sempre**. Attendi che il terreno sia caricato. Annota i fotogrammi al secondo e ruota la visuale. Esci dal gioco, cambia una sola opzione e torna nello stesso luogo con lo stesso numero di giocatori. A schermo condiviso gli FPS misurano la fluidità dell’intera finestra. Con Couchcraft classico il contatore può comparire in più visuali. Con Omega guarda prima la visuale di G1.

Con **Personalizzato** scegli [Faithful 32x](https://modrinth.com/resourcepack/faithful-32x) sulla riga **Texture** per aumentare il livello di dettaglio o [Stay True Updated](https://www.curseforge.com/minecraft/texture-packs/stay-true-updated/files/10464448) per cambiare i tipi di legno e la vegetazione. Nel port 16× di Stay True realizzato da SuwLeBalai, Minecraft 26.3 ignora sette file di blocchi i cui nomi contengono spazi. Il profilo Personalizzato non aggiunge né OptiFine né Continuity. Le texture connesse restano da provare.

#### Texture dettagliate

![Scelta del fogliame 3D di rotrBLOCKS in Avvio e grafica](../interface/textures.jpg)

Scegli **Impostazioni → Avvio e grafica → Texture**. Scorri le opzioni con **Sinistra / Destra**, poi conferma con **A / Croce** o **Invio**. Il launcher scarica il pacchetto scelto dall’autore, ne verifica le dimensioni e l’impronta, poi lo conserva nella cache. Se attivi **Creature di Patrix**, scarica anche Patrix se necessario. La modifica si applica al prossimo avvio. Non crea modalità di gioco né copie del mondo.

| Pacchetto gratuito per Java 26.3 | Download | Consigli |
| --- | ---: | --- |
| [Faithful 64x, Release 15](https://modrinth.com/resourcepack/faithful-64x/version/6QfM0mZq) | 18,5 MiB | Solo per il profilo Personalizzato. Conserva lo stile originale con dettagli più fini. Una buona prima prova in quattro. |
| [Optimum Realism 64x, R4.2.3](https://modrinth.com/resourcepack/optimum-realism/version/7L50ruc8) | 74,5 MiB | Blocchi realistici. Alcuni [effetti avanzati](https://optimumrealism.com/installation) richiedono mod aggiuntive che il port non installa. |
| [rotrBLOCKS 128x, V89 2D](https://modrinth.com/resourcepack/rotrblocks/version/gYECQJlq) | 188,6 MiB | Fogliame piatto, consigliato per iniziare a schermo condiviso. |
| [rotrBLOCKS 128x, V89 3D](https://modrinth.com/resourcepack/rotrblocks/version/QKS1LuEc) | 189,4 MiB | Fogliame tridimensionale, più impegnativo nelle foreste. Prova Omega Iris. |
| [ModernArch 128x, v5.0.1](https://modrinth.com/resourcepack/modernarch/version/HeRGAuwe) | 243,7 MiB | Materiali dettagliati per costruzioni moderne. Se il gioco non riesce a caricare le texture, torna al formato 64x. |

Le texture funzionano indipendentemente dagli shader scelti. Con **Complementary Reimagined** o **Unbound** il launcher seleziona il formato di materiali labPBR per Optimum Realism, rotrBLOCKS e ModernArch. La parallasse rimane disattivata con qualità **Bassa** e **Media**. I livelli superiori riprendono la tua impostazione della parallasse o il comportamento predefinito dello shader. Gli effetti e la fluidità in quattro restano da verificare sulla tua macchina.

Gli ZIP rimangono nei repository degli autori. [Faithful Resource Pack](https://faithfulpack.net/) pubblica Faithful 64x con la propria [licenza](https://faithfulpack.net/license). Usa le edizioni gratuite per uso personale. Prima di installare una variante di rotrBLOCKS il launcher ti chiede di accettare le [condizioni di illystray](https://illystray.com/terms/).

#### Motore Omega

La modalità Omega usa le versioni di [Darknior](https://github.com/Darknior/Bato-Minecraft/tree/v0.5.1) per [CouchcraftOmegaIris lab.8](https://github.com/Darknior/CouchcraftOmegaIris/releases/tag/lab-v0.4.4), [Iris lab.2](https://github.com/Darknior/Iris/releases/tag/lab-v0.2.0) e [Sodium lab.2](https://github.com/Darknior/Bato-Minecraft/releases/tag/v0.2.0). Il port carica questi tre JAR con Fabric API nella cartella della sessione. Il JAR originale di Couchcraft resta al suo posto. In Minecraft classico gli altri JAR personali vengono inclusi in questa sessione e possono influire sulla compatibilità. Evita di combinare più motori o più mod per i controller.

I due stili usano lo stesso [ZIP ufficiale di Complementary Unbound r5.10.1](https://modrinth.com/shader/complementary-unbound/version/6R8q1g3h). Il menu di Iris mostrerà quindi questo nome anche in modalità Reimagined. Il port imposta `SHADER_STYLE` e le opzioni di qualità nel file `.zip.txt` accanto all’archivio. A ogni avvio vengono riapplicate le scelte esplicite del launcher.

La cartella `/userdata/saves/minecraft/catalogue/graphismes/` contiene i download verificati e, dopo la conferma, le impostazioni comuni in `global.json`. I file `*.origine.json` memorizzano i valori da ripristinare per ogni modalità. Lasciali al loro posto. Per riparare la cache apri **Avvio e grafica** e conferma di nuovo. Se lo schermo resta nero dopo una modifica, prova OpenGL o reimposta la grafica. A gioco chiuso puoi ripristinare le impostazioni grafiche predefinite di tutte le modalità con questo comando via SSH.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py graphismes classic --defaut
```

### Guida integrata

Nella schermata iniziale scegli **AIUTO** o premi **F3**. Ritrovi la stessa disposizione e le stesse icone dei controller di **MODALITÀ DI GIOCO**. Usa **Su / Giù** per scegliere una sezione e **Sinistra / Destra** per scorrere il testo. La prima sezione spiega come installare Minecraft ed entrare nel tuo primo mondo. Le altre trattano i comandi, lo schermo condiviso, la LAN, **Online con VoxLink**, la **Chat vocale**, i file, gli aggiornamenti e la risoluzione dei problemi. La sezione **Installare il port** contiene il comando SSH per un’altra macchina.

In **MODALITÀ DI GIOCO** premi **Sinistra** o **F3** per aprire la guida della scheda visualizzata. Puoi consultare le condizioni di installazione, le dipendenze, i primi obiettivi e i limiti di ogni profilo anche prima del download. Il catalogo propone i contenuti previsti per Minecraft Java 26.3 con Fabric. Con **B / Cerchio** o **Esc** torni alla schermata da cui hai aperto la guida. Puoi consultarla anche offline.

### Scegliere un’avventura per quattro

In **MODALITÀ DI GIOCO** fai clic su **Campagne per 4** o usa la scorciatoia del filtro. I pulsanti **Solo**, **2 giocatori**, **3 giocatori** e **4 giocatori** coprono tutti i generi. Il filtro **Importa** riunisce Rule Zero e BetterEnd. Le relative schede compaiono anche in **Tutti** quando il file richiesto è presente o la modalità è installata. Il filtro resta selezionato durante la consultazione della guida e l’installazione. Non collega alcun controller.

Ogni scheda indica il numero di giocatori locali previsto, il supporto per lo schermo condiviso e la LAN, la durata, la lingua dei contenuti, la difficoltà e i consigli per giocare in famiglia. Le durate stimate, la difficoltà e i consigli per le famiglie sono indicativi. La compatibilità «Da confermare» richiede ancora una partita reale su Batocera. La guida precisa quali verifiche sono state fatte.

| Campagna | Come iniziare e progredire | Installazione |
| --- | --- | --- |
| **Les lettres de minuit** | FR · Servono quattro giocatori. Decifrate le lettere di Léonie associando gli oggetti alle quattro postazioni di smistamento. Circa 25–50 min. | Automatica |
| **La boussole des brumes** | FR · Servono quattro giocatori. Seguite le tracce di Nori, attraversate un guado e risalite le gallerie fino alla cima. Circa 45–90 min. | Automatica |
| [The Last Adventure](https://github.com/jannispkz/mc-the-last-adventure) | EN · Sei porte, sei prove e due combattimenti contro i boss. Il gruppo deve avanzare insieme. | Automatica |
| [New in Town](https://modrinth.com/datapack/new-in-town) | EN · Fondate e difendete una colonia. Raccogliete un tronco e aprite il libro *Town Charter* in uno spazio aperto, lontano dall’acqua. | Automatica, versione 2.27.1 |
| [Rule Zero](https://www.curseforge.com/minecraft/worlds/rule-zero/files/10306543) | EN · Cinque capitoli, 20–30 min. Lampi di luce e visuale invertita. Il launcher disattiva gli shader per questa mappa. Aspettate tutti gli ospiti prima di suonare la campana. | ZIP locale 1.0.1 |
| [Ultimate Warrior · City of the Dead](https://www.planetminecraft.com/project/ultimate-warrior-city-of-the-dead/) | EN da confermare · Esplorate una città infestata dagli zombi. Scegliete la campagna cooperativa. | Automatica, versione 1.1.5 |
| **Le phare de Brume** | FR · Riaccendete il faro. Ogni giocatore completa i propri sei obiettivi. | Automatica |
| **La fête du moulin** | FR · Condividete il raccolto per salvare il banchetto. Progressi individuali. | Automatica |

**Per le due storie riservate ai gruppi di quattro**, create un mondo normale in modalità Sopravvivenza. Va bene la difficoltà Pacifica. Leggete la chat e avvicinatevi tutti e quattro. Ogni giocatore tiene il proprio oggetto nella mano principale. Il capitolo si completa quando tutte e quattro le condizioni sono soddisfatte nello stesso istante. Nessun oggetto viene consumato. La partita attende se i giocatori, esclusi gli spettatori, non sono esattamente quattro. Il capitolo resta salvato nel mondo. Per ricominciare dopo l’epilogo, create un altro mondo.

**City of the Dead** si scarica dal Google Drive di UpsetNoodles. Scegli **Installa**, poi avvia la modalità dalla scheda con **Start**. In Giocatore singolo apri **Ultimate Warrior [1.1.5]** e scegli la campagna cooperativa. Se hai già lo ZIP originale, copialo in `/userdata/saves/minecraft/catalogue/imports/` con il nome `Ultimate Warrior [1.1.5].zip`. Il launcher accetta anche il vecchio nome `ultimate-warrior-city-of-the-dead-52463-v1.1.5.zip` se il file è identico. Verifica le dimensioni e l’impronta SHA-512 prima dell’estrazione. Se hai già iniziato un mondo, resta al suo posto.

In **MODALITÀ DI GIOCO → Importa**, **Rule Zero** richiede lo ZIP originale con la colonna sonora e le risorse. Apri la scheda e seleziona **Attendi file**. Copia `RuleZero-26.3.zip` dalla pagina dell’autore in `/userdata/saves/minecraft/catalogue/imports/`. Se è già presente, scegli **Installa**. Il launcher verifica i percorsi, la presenza di un solo mondo Java 26.3 e il pacchetto integrato per gli ospiti in LAN. Non dispone di un’impronta di riferimento per questo ZIP.

### Altri contenuti su richiesta

| Profilo | Punto di partenza |
| --- | --- |
| [Anaglyph](https://github.com/Ctarron/Anaglyph/releases/tag/v1.1.4) | Mappa per due, 30–45 min di enigmi. Include il pacchetto di risorse utile in LAN. |
| [BlazeandCave’s Advancements](https://modrinth.com/datapack/blazeandcaves-advancements-pack) | Oltre 1.000 obiettivi. La versione 1.21.1 del pacchetto di Cavinator1 corrisponde qui a Minecraft 26.3. |
| [Advancement Recipes](https://modrinth.com/datapack/advancement-recipes) | Sblocca le ricette completando le missioni. |
| [Dungeons and Taverns](https://modrinth.com/datapack/dungeons-and-taverns) | Esplora sotterranei e cerca tesori. |
| [Qraftyfied](https://modrinth.com/datapack/qraftyfied) | Scopri strutture inedite. |
| [Terralith](https://modrinth.com/mod/terralith) | Parti alla scoperta dei biomi con Lithostitched. |
| [BetterNether](https://modrinth.com/mod/betternether) | Attraversa il portale del Nether. WunderLib, WorldWeaver e BCLib vengono installati con il profilo. |
| [Farmer’s Delight Refabricated](https://modrinth.com/mod/farmers-delight-refabricated) | Coltiva e cucina in compagnia. |
| [Tales of Silta 2.2](https://modrinth.com/datapack/tales-of-silta/version/ToS-2.2-for26.3) | Incantesimi e scontri con i boss in Sopravvivenza. Il launcher installa Fabric API, il pacchetto dati e le risorse grafiche necessarie. |
| [The Twilight Forest](#the-twilight-forest) | Installazione automatica con effetti sonori e traduzione integrativa in francese. Apri un portale verso una nuova dimensione, esplora i sotterranei e sconfiggi i boss per accedere a nuove regioni. |

In **Le phare de Brume** e **La fête du moulin** segui la chat e il menu **Progressi**. Se hai già un oggetto, riponilo in un baule e riprendilo. Fabric API carica i dati nei profili interessati appena crei il mondo.

### The Twilight Forest

Il [port non ufficiale Re26 per Fabric 26.3, versione 4.8.4219](https://github.com/Lonmo0208/Twilightforest-Re26/releases/tag/Fabric-26.3-4.8.4219) aggiunge una dimensione al tuo mondo. Vi accedi tramite un portale che costruisci in Sopravvivenza.

1. In **MODALITÀ DI GIOCO → Tutti → The Twilight Forest** scegli **Installa** con **A / Croce** o **Invio**. Il launcher prepara la mod con gli effetti sonori, Fabric API e Fabric Loader **0.20.0 o successivo**. Forge Config API Port è già incluso.
2. Seleziona **Français** nelle impostazioni della lingua per usare il pacchetto integrativo che traduce in francese il taccuino dell’esploratore, gli obiettivi, i menu, i nomi e i sottotitoli della mod.
3. In **Giocatore singolo** crea un mondo in Sopravvivenza. Scava una vasca di **2 × 2** profonda un blocco e riempila d’acqua. Pianta un fiore su ciascuno dei **12 blocchi di terra** lungo il bordo, angoli compresi. Getta **un diamante** nell’acqua. Dopo il fulmine entra nel portale.
4. Cerca il **Naga** nel suo cortile, poi segui gli obiettivi in **Progressi**. Riapri sempre questo mondo dalla stessa scheda.

**Download automatico.** Il launcher richiede solo le parti del JAR che escludono i nove brani musicali. Se il server rifiuta la lettura parziale, l’installazione si interrompe. Riprova più tardi o usa la tua copia originale completa.

**Per mantenere la musica**, copia il [JAR originale](#file-degli-autori) intatto in `/userdata/saves/minecraft/catalogue/imports/`, poi scegli **Installa**. Se la modalità è già installata, scegli **Aggiorna** con **X / Quadrato** o **F5**. Il launcher verifica le dimensioni e l’impronta SHA-256 del JAR. Dà la precedenza a un originale valido, anche se lo hai rinominato mantenendo l’estensione `.jar` o se è già nella cartella `mods/` del profilo classico. Gli aggiornamenti conservano il JAR completo già installato e i tuoi mondi.

Lo schermo condiviso, la LAN e VoxLink restano da provare su Batocera. Per giocare in rete installa la stessa versione su ogni PC.

Il [pacchetto integrativo in francese](../twilightforest-fr.json) adatta e completa i [testi di TeamTwilight e dei collaboratori di Re26](https://github.com/Lonmo0208/Twilightforest-Re26/tree/Fabric-26.3-4.8.4219/src/main/resources/assets/twilightforest/lang). Mantiene la [licenza CC BY-NC-SA 4.0 delle risorse](https://github.com/Lonmo0208/Twilightforest-Re26/blob/Fabric-26.3-4.8.4219/ASSET_LICENSE). Si applica solo a questa scheda, con priorità rispetto alle texture selezionate.

### File degli autori

Installa **Tales of Silta** da Modrinth premendo A. Per il pacchetto grafico, il launcher richiede solo le parti contenenti le risorse visive, senza le tracce musicali. Verifica la risposta parziale del server, la versione, le impronte delle singole parti e lo ZIP preparato su Batocera. Se il server rifiuta la lettura parziale, l’installazione si interrompe. Riprova più tardi o usa il tuo ZIP originale.

**[BetterEnd 26.303.0](https://modrinth.com/mod/betterend/version/bJL5FcNQ)** usa un JAR che include brani musicali. Le [condizioni di Team BetterX](https://github.com/quiqueck/BetterEnd/blob/release/26.3/LICENSE.ASSETS) prevedono di conservare le risorse nel JAR ufficiale intatto. Il download resta manuale.

1. In **MODALITÀ DI GIOCO → Importa → BetterEnd** scegli **A · Attendi file**. Puoi annullare con **B** o **Esc**.
2. Copia il JAR indicato sotto in `/userdata/saves/minecraft/catalogue/imports/`, accessibile dalla condivisione **saves → minecraft → catalogue → imports**. Lascia il file intatto. Il catalogo può anche riutilizzare una copia già presente nella cartella `mods/` del profilo classico.
3. Il launcher verifica le dimensioni e l’impronta SHA-512, poi installa il profilo con Fabric API, WunderLib, WorldWeaver e BCLib. Se il JAR è già presente all’apertura del menu, premi semplicemente **Installa**.

| Profilo | Originale in `catalogue/imports/` | Uso |
| --- | --- | --- |
| BetterEnd | `better-end-26.303.0-fabric.jar` | Necessario. Il launcher riconosce anche una copia rinominata con estensione .jar. |
| The Twilight Forest | `twilightforest.re26-26.3-4.8.4219-fabric.jar` | Facoltativo per la musica. Port Re26 solo per Fabric. |
| Tales of Silta | `resourcepack_tales_of_silta_26.3.zip` | Facoltativo. Il pacchetto dati si installa sempre in automatico. |

Se hai lo ZIP completo di Tales of Silta, mantieni il nome indicato e copialo prima dell’installazione o dell’aggiornamento con **X / F5**. Gli originali già installati restano utilizzabili. Il launcher rifiuta i file modificati o di un’altra versione.

### Dati, aggiornamenti e LAN

**Ritrovare i vecchi mondi.** L’aggiornamento copia una volta sola i mondi delle vecchie schede Skin locali, Faithful 32x, Stay True Updated e Super Mario Mash-up in **Minecraft classico → Giocatore singolo**. Il nome della cartella di ogni copia inizia con il nome della vecchia scheda tra parentesi quadre. Il mondo conserva il nome che gli hai dato in Minecraft. In caso di conflitto, un numero distingue le cartelle. Continua la partita sulla copia.

Gli originali restano sotto `/userdata/saves/minecraft/catalogue/profils/`, nelle cartelle `skins/saves/`, `faithful/saves/`, `staytrue/saves/` e `mario/saves/`. Assicurati di avere spazio sufficiente per le copie. Il programma segnala via SSH le cartelle che non riesce a copiare, ad esempio se un mondo contiene un collegamento simbolico. Dopo aver corretto il problema, ripeti l’installazione. La cartella `catalogue/mondes-repris/` tiene traccia delle copie completate per evitare di ricrearle a ogni aggiornamento.

- Ogni profilo usa `/userdata/saves/minecraft/catalogue/profils/<id>/`. I mondi si trovano in `saves/`, le impostazioni in `config/` e il log in `logs/latest.log`. I profili degli ospiti del gioco classico vengono copiati alla prima preparazione. Le modifiche successive sono indipendenti.
- Le mappe esistenti non vengono mai sovrascritte durante un aggiornamento o una reinstallazione. L’aggiornamento salva una copia di mondi, impostazioni e manifesto in `catalogue/sauvegardes/`. Assicurati di avere lo spazio necessario. La rimozione delle estensioni lascia intatti i mondi e le impostazioni.
- I file scaricati provengono dai progetti originali. Trovi le versioni, le licenze dichiarate e le impronte in [catalogue.lock.json](../catalogue.lock.json). Gli ZIP dei dati vengono adattati in locale come moduli di risorse. Questo repository non ridistribuisce i JAR né le mappe degli autori.
- Un aggiornamento del launcher può proporre nuovi contenuti. Usa **X / F5** per applicare la versione proposta o riparare un profilo. Il catalogo non sceglie automaticamente l’ultima versione pubblicata di una mod.
- Le impostazioni della JVM dei profili isolano i JAR di `.session/mods` dalle ottimizzazioni di CLauncher. Il port gestisce le cartelle `.session` e `.actif` e le relative destinazioni. Conserva le aggiunte personali nel profilo classico.
- Le [impostazioni della rete locale](#rete-locale) si trovano in `/userdata/saves/minecraft/catalogue/reseau.json`. I mondi restano sul PC che ospita la partita e ogni PC installa le proprie mod.

### Tornare all’avvio abituale

Chiudi Minecraft e CLauncher, poi usa questo comando. Ripristina la voce classica conservando i profili.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py retirer
```

Per consultare l’elenco o installare un profilo via SSH usa lo stesso programma con `lister` o `ajouter anaglyph`. Per aprire un profilo direttamente via SSH usa `jouer anaglyph` o `jouer classic`.

### Verifiche

Il comando `python3 -m unittest discover -s tests -v` verifica senza accesso alla rete il menu, i filtri, la guida, gli eventi del controller, le storie, le dipendenze, le impronte, le importazioni e il ripristino. Il catalogo comprende 17 profili automatici, 2 importazioni e 11 combinazioni aggiuntive di più attività. Le quattro storie in francese e New in Town hanno superato la verifica del caricamento dei dati in Java Edition 26.3. I menu e i cambi di lingua sono stati provati in GTK nelle cinque lingue, a 720p e 1080p con quattro controller simulati. I test sui dati e sulla risoluzione delle dipendenze di Fabric non verificano la resa grafica, i mixin o i controller fisici. Per provare le quattro visuali scegli Les lettres de minuit e verifica che la partita riprenda dal capitolo raggiunto dopo l’uscita e il rientro di G4.

Con un JDK 21, `python3 bridge/animations/check.py` ricompila il modulo aggiuntivo delle animazioni, confronta il JAR e simula gli ingressi e le uscite dei giocatori da G2 a G4. Aggiungi come argomento il percorso del JAR ufficiale di Smooth Player Animations per verificarne anche l’impronta e i due metodi interessati. Dopo una modifica, ricompila con `python3 bridge/animations/build.py` e riporta l’impronta SHA-256 del JAR in `graphismes.py`.

Per il rilievo, `python3 bridge/relief/check.py` controlla il JAR e le sei parti della skin su quattro visuali simulate. Passa come argomento il percorso del JAR di Smooth Player Animations per verificare anche la firma del secondo passaggio di rendering. Per ricompilare questo modulo usa `python3 bridge/relief/build.py`, poi aggiorna `RELIEF_HASH` in `graphismes.py`.

#### Prova della chat vocale su due PC con Batocera

1. Controlla l’indicatore di ogni microfono, poi avvia una stanza privata in **Minecraft classico** con **Gruppo** sul PC host. Tieni premuto **Hotkey + L3** e verifica che l’audio passi in entrambe le direzioni e si interrompa quando rilasci i pulsanti.
2. Aggiungi un controller sul PC host. Verifica che i giocatori di quel PC condividano lo stesso microfono. Allontana i personaggi delle due macchine e verifica che la conversazione continui.
3. Riavvia con **Prossimità** e **A voce**. Prova a silenziare il microfono, poi verifica che il volume diminuisca con la distanza. Concludi con una connessione con la chat vocale disattivata sul PC ospite.

#### Prova di Online su due PC con Batocera

1. Usa due connessioni Internet distinte. Seleziona **Minecraft classico** su entrambi i PC, poi crea una stanza privata con password in un mondo di prova. Per **Profili locali VoxLink** verifica che sia selezionato **No**, scegli **Sì** e conferma con **Consenti e gioca**. Se entrambi i PC usano `Joueur1`, verifica che il modulo proponga un nome ospite diverso.
2. Sul PC ospite controlla che la stanza non compaia nell’elenco pubblico. Prova una password errata, poi riavvia **Online VoxLink** con quella corretta. Verifica che la mod mostri il tentativo di connessione in Minecraft. Controlla che l’ospite entri nel mondo dell’host e che i due giocatori si vedano. Prova quindi un secondo controller sul PC host.
3. Esci dal mondo sul PC host e verifica che l’ospite venga disconnesso. Apri un altro mondo nella stessa sessione e verifica che il vecchio codice non consenta di entrarvi.
4. Ripeti la prova con una combinazione di **Sopravvivenza su misura** mai avviata su questi PC. Passa direttamente dalla scheda a **ONLINE → Online VoxLink**. Prima di scegliere di nuovo **Sì**, controlla che **Profili locali VoxLink** sia tornato su **No**. Verifica che il nome ospite sia stato conservato e che **GIOCA** abbia mantenuto il nome locale. Controlla che una stanza pubblica di un’altra combinazione resti nascosta, poi prova la stessa selezione su entrambi i PC.
5. Se vuoi provare l’elenco pubblico, usa esclusivamente il mondo di prova. Annulla la prima pubblicazione e conferma la successiva. Controlla il salvataggio, la presenza della stanza sul secondo PC e la sua scomparsa dopo la chiusura.

## Comandi del controller

| Azione | Comando |
| --- | --- |
| Spostare il puntatore in CLauncher | Levetta sinistra o croce direzionale |
| Spostare il puntatore nei menu di Minecraft | Levetta sinistra |
| Fare clic | **A** su Xbox o **✕** su PlayStation |
| Avviare **Play** da CLauncher | **Start / Options** |
| Aprire o chiudere la tastiera virtuale | **Hotkey + Select** o **Hotkey + R1** se Hotkey e Select sono assegnati allo stesso pulsante |
| Tornare a EmulationStation | **Hotkey + Start / Options** chiude Minecraft e CLauncher |

Per usare la tastiera virtuale, seleziona prima il campo di testo con G1. Spostati con la croce direzionale o la levetta sinistra, conferma con **A / ✕** e chiudi con **B / ○**. Couchcraft mostra la propria tastiera per i profili degli ospiti.

## Schermo condiviso e LAN

- **Sulla stessa macchina**. Con G1 crea o apri un mondo in **Giocatore singolo**. Una volta nel mondo, premi **Start / Options** sul controller di G2 e seleziona il suo profilo. Se devi assegnare un controller libero a G1, premi **View / Create** su quel controller.
- **Se un controller si spegne durante la partita**, riaccendilo e attendi un secondo. Se la sua visuale è ancora presente e il controller viene riconosciuto, riprende la propria posizione. Se due controller sono indistinguibili, il ripristino automatico potrebbe non essere possibile. Per riprendere il controllo di G1 con un controller libero usa **Select / View** o **Create**. **Start / Options** può aprire la selezione di un nuovo ospite.
- **Da un’altra macchina**. I mondi in singolo si aprono automaticamente alla LAN. Entra nel mondo da **Multigiocatore** su una macchina della stessa rete con una versione compatibile di Minecraft. Se il mondo non compare nell’elenco, usa **Connessione diretta** con l’indirizzo IP dell’host e la porta indicata nella chat.
- **Disattivare l’apertura automatica alla LAN**. In **Impostazioni → Rete** seleziona **Apri in LAN automaticamente → No** e salva. Riattiva l’opzione per ospitare una stanza VoxLink.

## Mondi, mod e pacchetti

I dati del gioco si trovano in **`/userdata/saves/minecraft`**. Puoi accedervi dalla condivisione **saves → minecraft** e aggiungere i tuoi contenuti quando Minecraft è chiuso.

| Percorso relativo | Contenuto |
| --- | --- |
| `saves/` | Mondi di Minecraft |
| `saves/<monde>/datapacks/` | Pacchetti dati di un mondo |
| `mods/` | Mod compatibili con Fabric e con la versione installata di Minecraft |
| `resourcepacks/` | Pacchetti di risorse da attivare nel gioco |
| `config/` | Impostazioni delle mod |
| `screenshots/` | Schermate acquisite |

Il launcher e Java sono installati in `/userdata/system/minecraft-couchcraft`. Il port usa una cartella e una versione di Java proprie.

## Aggiornamenti e risoluzione dei problemi

Il [launcher e il suo catalogo](#aggiornamenti-del-launcher) seguono il canale scelto durante l’installazione. Il port verifica separatamente, al massimo una volta al giorno, la disponibilità di correzioni compatibili per **Couchcraft 0.2.x** e **Temurin 25**. Le versioni di Minecraft e CLauncher sono fissate dalla release.

Per verificare l’installazione o avviare manualmente la ricerca di correzioni, chiudi Minecraft e CLauncher e usa i comandi seguenti.

```sh
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py verifier
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py mettre-a-jour
```

| Log | Percorso |
| --- | --- |
| Minecraft | `/userdata/saves/minecraft/logs/latest.log` |
| CLauncher | `/userdata/system/minecraft-couchcraft/home/.clauncher/logs/` |
| Controller in CLauncher | `/userdata/system/minecraft-couchcraft/manette-clauncher.log` |
| Tastiera virtuale | `/userdata/system/minecraft-couchcraft/clavier-virtuel.log` |

Couchcraft classico disattiva Sodium e Iris. La modalità Omega del catalogo carica le versioni adattate. Se le scorciatoie del controller non rispondono, verifica l’assegnazione di **Hotkey**, **Start** e **Select** o **R1** in EmulationStation.

## Progetti utilizzati

- [CLauncher](https://github.com/chepupel123/CLauncher)
- [Couchcraft](https://github.com/zortos293/Couchcraft)
- [VoxLink Fabric](https://modrinth.com/mod/voxlink/version/1yxkyz6M) per le stanze Online VoxLink
- [Fabric](https://fabricmc.net/)
- [Eclipse Temurin](https://adoptium.net/)
