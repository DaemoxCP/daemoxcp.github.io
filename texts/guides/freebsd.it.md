title: Installare FreeBSD 15.2 sul tuo server, passo per passo
description: Come mettere FreeBSD 15.2 su un server web o di posta: quale file scaricare, ogni schermata dell'installatore con la risposta da dare, e il primo accesso con la chiave SSH.
name: FreeBSD 15.2 sul tuo server

# Installare FreeBSD 15.2 sul tuo server

> Il server lo prendi dal fornitore che vuoi. Alcuni danno FreeBSD già pronto; se il tuo non lo fa, qui c'è come installarlo: ogni schermata, con la risposta da dare.

Le schermate qui sotto vengono da un'installazione vera di FreeBSD 15.2, fatta su una macchina virtuale in UTM per scrivere questa guida. Il tuo server ha già FreeBSD 15.1 o successivo, su ZFS, e nient'altro installato? Allora questa pagina non ti serve: vai alla guida di [DaemoxCP Web](page:install-web) o di [DaemoxCP Mail](page:install-mail).

## Che cosa serve {#needs}

| Che cosa | Quanto serve |
|---|---|
| La versione di FreeBSD | **15.2-RELEASE**, l'ultima, uscita il 15 dicembre 2026. DaemoxCP vuole la 15.1 o una successiva, e solo versioni «RELEASE» |
| Un server | fisico o virtuale, amd64 (Intel o AMD) oppure arm64. Per un server vero serve un indirizzo pubblico; per provare basta una macchina virtuale sul tuo computer |
| Memoria | almeno 2 GB per DaemoxCP Web, 4 GB per DaemoxCP Mail |
| Disco | 20 GB per cominciare, più i tuoi siti o la tua posta |
| Il tuo computer | Mac, Linux o Windows, col programma `ssh`, che c'è già su tutti e tre |

Ti basta un server per il pannello che vuoi. Solo se li vuoi tutti e due te ne servono due, anche virtuali: DaemoxCP Web e DaemoxCP Mail non stanno sulla stessa macchina.

!note Hetzner, UTM e Cloudflare compaiono in queste pagine perché DaemoxCP viene provato su macchine virtuali in [UTM](https://mac.getutm.app), che è open source, e il suo autore lo usa su server di Hetzner dietro Cloudflare. **Non te ne serve nessuno**: va bene qualunque fornitore, qualunque macchina virtuale e qualunque gestore del DNS.

## 1. Prendi l'installatore {#get}

Se il tuo fornitore ha già FreeBSD fra i sistemi da scegliere, o ha i file ISO nel suo elenco, non scarichi niente: vai al [passo 2](#start).

| Il processore | Il file | Da dove |
|---|---|---|
| Intel o AMD | `FreeBSD-15.2-RELEASE-amd64-disc1.iso` | [download.freebsd.org, amd64](https://download.freebsd.org/releases/amd64/amd64/ISO-IMAGES/15.2/) |
| ARM a 64 bit, compresi i Mac con Apple Silicon | `FreeBSD-15.2-RELEASE-arm64-aarch64-disc1.iso` | [download.freebsd.org, arm64](https://download.freebsd.org/releases/arm64/aarch64/ISO-IMAGES/15.2/) |

- **Per una chiavetta USB** prendi, dalla stessa pagina, il file che finisce in `memstick.img`.
- **Su Hetzner Cloud** non scarichi niente: il file lo scegli dal loro elenco, al passo 2.

Quando il file è arrivato, controlla che sia intero. Il numero che ottieni deve essere uguale a quello scritto accanto al nome del tuo file, nella stessa pagina, dentro il file che comincia con `CHECKSUM.SHA256-FreeBSD`. Su Mac e Linux:

```
shasum -a 256 FreeBSD-15.2-RELEASE-*-disc1.iso
```

Su Windows, col nome del tuo file:

```
certutil -hashfile FreeBSD-15.2-RELEASE-amd64-disc1.iso SHA256
```

## 2. Fai partire la macchina dall'installatore {#start}

**Questo è il passo che cambia da un fornitore all'altro**: ognuno ha le sue pagine e i suoi nomi. Dal passo 3 in poi, invece, le schermate sono uguali dappertutto. Leggi solo il caso tuo.

### Dal tuo fornitore {#other}

Guarda che cosa ti dà, nelle sue pagine o nella sua guida:

- **Ha FreeBSD fra i sistemi da scegliere.** Crea il server con la 15.1 o una successiva. Poi entra e controlla con `freebsd-version`, che dice la versione, e con `zpool list`, che con ZFS mostra il disco. Se tutti e due vanno bene, hai finito: passa alla guida del tuo pannello. Se `zpool list` risponde `no pools available`, il server non è su ZFS: va installato da capo, con uno dei modi qui sotto.
- **Fa montare un file ISO.** Scegli quello del passo 1 dal suo elenco, oppure caricalo, poi riavvia il server e apri la sua console: il passo 3 comincia lì.
- **Nessuna delle due.** Chiedi al supporto come si installa FreeBSD da loro. Se non si può, serve un altro fornitore.

### Un esempio: Hetzner Cloud {#hetzner}

1. Crea un server con un sistema qualsiasi: verrà cancellato. Segnati se il tipo che scegli è **x86** (amd64) o **Arm64**.
2. Nel menu del server apri **ISO Images** e monta il FreeBSD 15 più nuovo dell'elenco, per lo stesso tipo di processore. Se la 15.2 non c'è, la 15.1 va bene: alla 15.2 passi dopo, dalla pagina *Aggiornamenti* del pannello.
3. Riavvia il server e apri la sua console, dal pulsante in alto a destra nella pagina del server.

Se nell'elenco non c'è nessun FreeBSD 15, chiedi al loro supporto di aggiungerlo, col collegamento al file del passo 1.

### Un computer tuo {#own}

Scrivi `memstick.img` su una chiavetta e fai partire il computer da lì.

### Per provare: una macchina virtuale con UTM, sul Mac {#utm}

1. Apri UTM e crea una nuova macchina virtuale, col pulsante **+**.
2. Scegli **Virtualizza**, poi **Altro** come sistema operativo.
3. Per l'avvio scegli l'**immagine ISO** e, con **Scegli…**, il file del passo 1.
4. **Hardware**: 4096 MB di memoria. I core lasciali come sono.
5. **Archiviazione**: 64 GB. Sul Mac il disco occupa solo quello che viene usato davvero.
6. Se chiede una **Cartella condivisa**, lasciala vuota. Alla fine **Salva**.
7. Avvia la macchina.

Con la rete condivisa, quella che UTM propone, la macchina è raggiungibile solo dal tuo Mac: giusto per provare, non per un server vero.

## 3. L'installatore, schermata per schermata {#installer}

L'installatore è in inglese, per tutti. Ci si muove così: **frecce** per scegliere una riga, **Tab** per passare ai pulsanti in basso, **Spazio** per mettere o togliere una crocetta, **Invio** per confermare.

1. **Il menu d'avvio.** Non toccare niente: parte da solo dopo qualche secondo.

2. **Welcome.** Scegli **Install**.

3. **Keymap Selection**, la tastiera. Scendi fino alla tua, per esempio *Italian*, e premi Invio; poi torna sulla prima riga, `>>> Continue with … keymap`, e premi Invio.

4. **Set Hostname**, il nome del server. Per un server di posta il nome della posta, per esempio `mail.example.com`; per un server web un nome tuo, per esempio `web1.example.net`.

5. **Select Installation Type.** Scegli **Distribution Sets**.

   @screen installation-type | La finestra Select Installation Type, con Distribution Sets selezionato

   !warn **È la scelta più importante di tutte.** Con alcuni file è già selezionato *Packages*: spostati con Tab prima di premere Invio. Con *Packages* DaemoxCP funziona, ma gli aggiornamenti di FreeBSD resterebbero a carico tuo.

6. **Distribution Select.** Lascia le crocette come sono: Invio.

   @screen components | L'elenco dei componenti, con kernel-dbg e lib32 già scelti

7. **Network.** Scegli la scheda di rete e **Auto**. Con alcuni file questa schermata arriva qui, con altri dopo la password: la risposta è la stessa.

   @screen network | La scelta della scheda di rete, con Auto selezionato

8. **Partitioning.** Scegli **Auto (ZFS)**. DaemoxCP usa ZFS per tornare indietro da un aggiornamento.

   @screen partitioning | La finestra Partitioning, con Auto (ZFS) selezionato

9. **ZFS Configuration.** Lascia tutto com'è: `>>> Install`, Invio.

   @screen zfs | Le opzioni di ZFS, con la riga Install selezionata

10. **Select Virtual Device type.** Con un disco solo: **stripe**, Invio. Con due dischi uguali *mirror* li tiene in copia uno dell'altro.

11. **Il disco.** Premi **Spazio** per mettere la crocetta sul disco, poi Invio. Senza la crocetta non si va avanti.

    @screen disk | L'elenco dei dischi, con la crocetta sul disco scelto

12. **Last Chance!** Tutto quello che c'è su quel disco viene **cancellato**. Se il disco è quello giusto: Tab fino a **YES**, poi Invio.

    @screen last-chance | L'ultima domanda prima di cancellare il disco, con YES selezionato

13. **Mirror Selection.** Compare solo se i file vanno scaricati: la prima riga, *Main Site*, va bene. Poi l'installatore scarica, controlla e copia il sistema: qualche minuto.

14. **Set root password.** La password di root, scritta due volte: con Tab passi alla seconda riga, e da lì a **OK**. Mentre scrivi non si vede niente, oppure asterischi. Falla lunga, di sole lettere e cifre: nella console di un fornitore i simboli possono finire su altri tasti. Tienila nel tuo gestore di password.

    @screen root-password | La finestra della password di root, con le due righe

15. **Time Zone Selector.** La zona, poi il paese: per l'Italia *Europe*, poi *Italy*, e conferma.

16. **Time & Date.** Due finestre, la data e l'ora: **Skip** a tutte e due. L'orologio lo mette a posto il menu di DaemoxCP.

17. **I servizi da avviare.** Lascia **sshd** con la crocetta, e il resto com'è: Invio.

    @screen services | L'elenco dei servizi, con sshd e dumpdev già scelti

18. **System Hardening.** Lascia tutto vuoto: Invio. DaemoxCP è provato così.

19. **Firmware.** Va avanti da solo; se resta fermo, Invio.

20. **Add User Accounts.** Rispondi **Yes**: è l'utente con cui entrerai nel server. Le domande arrivano una alla volta:

    | Domanda | Risposta |
    |---|---|
    | Username | un nome tuo in minuscolo, per esempio `anna` |
    | Full name, Uid, Login group | solo Invio |
    | Invite … into other groups? | `wheel`: è il gruppo di chi può diventare root |
    | Login class, Shell, Home directory, le due domande dopo | solo Invio |
    | Use password-based authentication? | Invio (yes) |
    | Use an empty password? | Invio (no) |
    | Use a random password? | Invio (no), poi scrivi due volte la password di questo utente |
    | Lock out the account after creation? | Invio (no) |
    | OK? | `yes` |
    | Add another user? | Invio (no) |

21. **Final Configuration.** **Finish**, Invio.

22. **Manual Configuration.** **No**.

23. **Complete.** Scegli **Shutdown**: la macchina si spegne. Adesso togli l'installatore, altrimenti riparte da capo: in UTM svuota l'unità CD/DVD della macchina, su Hetzner smonta l'ISO da *ISO Images*, altrove togli la chiavetta. Poi riaccendila.

!note **Due domande in più**, solo se sul disco c'era già un FreeBSD: se dice che il nome `zroot` è già usato, premi Invio; se dice che esistono già delle voci d'avvio «FreeBSD», rispondi **Yes**.

## 4. Entra con la tua chiave {#ssh}

Negli esempi il server è `203.0.113.10` e l'utente è `anna`: metti i tuoi.

Prima di tutto, se il tuo fornitore ha un firewall, fai entrare la porta 22 **solo dal tuo indirizzo**: così nessun altro può nemmeno provarci.

1. **L'indirizzo del server.** Un fornitore te lo mostra nella sua pagina. In UTM entra nella finestra della macchina col tuo utente e la sua password, e scrivi:

   ```
   ifconfig | grep "inet "
   ```

   È quello che non comincia con `127`.

2. **La tua chiave.** Sul tuo computer, solo se non ne hai già una:

   ```
   ssh-keygen -t ed25519
   ```

3. **Mettila sul server.** Ti chiede la password dell'utente, per l'ultima volta. Da Mac e Linux:

   ```
   ssh-copy-id anna@203.0.113.10
   ```

   Da Windows, in PowerShell:

   ```
   Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub | ssh anna@203.0.113.10 "mkdir -p .ssh && cat >> .ssh/authorized_keys"
   ```

4. **Entra.** Adesso non chiede più la password del server:

   ```
   ssh anna@203.0.113.10
   ```

5. **Diventa root**, con la password di root. La riga dei comandi adesso finisce con `#`:

   ```
   su -
   ```

6. **Spegni le password in SSH**, così si entra solo con la chiave. Da root:

   ```
   echo 'KbdInteractiveAuthentication no' >> /etc/ssh/sshd_config
   ```

   ```
   sshd -t && service sshd reload
   ```

   Tieni aperta questa finestra, e prova a entrare da un'altra col comando del punto 4. Se funziona, hai finito.

Root non entra mai direttamente da fuori: è l'impostazione di FreeBSD, e la più sicura. Entri col tuo utente, poi `su -`. Tutti i comandi delle guide dei pannelli si danno da root, così.

## 5. Controlla {#check}

Da root:

```
freebsd-version -ku
```

```
bectl list
```

```
ping -c 2 freebsd.org
```

Il primo dice due volte `15.2-RELEASE`, il secondo mostra una riga `default` con `NR`, e il terzo riceve due risposte. Se `bectl` dà un errore il sistema non è su ZFS: rifai l'installazione, col punto 8.

## IPv6 su Hetzner Cloud {#ipv6}

Facoltativo. L'indirizzo IPv4 arriva da solo; quello IPv6 no. Da root, col tuo indirizzo al posto dell'esempio (Hetzner ti dà una rete che finisce in `::/64`: usa quella con `::1` alla fine):

```
sysrc ifconfig_vtnet0_ipv6="inet6 2001:db8:1:2::1 prefixlen 64"
```

```
sysrc ipv6_defaultrouter="fe80::1%vtnet0"
```

Poi riavvia, `shutdown -r now`, e prova:

```
ping6 -c 2 freebsd.org
```

## Adesso il pannello {#next}

Il server è pronto. Scegli che cosa deve fare:

- **Siti**: [installa DaemoxCP Web, passo per passo](page:install-web)
- **Posta**: [installa DaemoxCP Mail, passo per passo](page:install-mail)
