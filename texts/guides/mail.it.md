title: Installare DaemoxCP Mail su FreeBSD, passo per passo
description: Un server di posta completo su un FreeBSD pulito: DNS inverso, porta 25, record, certificati, firewall, comandi da copiare, il menu e la prima casella. Con Cloudflare o senza.
name: DaemoxCP Mail, passo per passo

# Installare DaemoxCP Mail

> Da un FreeBSD pulito a un server di posta completo, con webmail, antispam e un pannello per gestirlo.

Fai i passi in quest'ordine: ognuno si appoggia a quelli prima. Sul server ci vuole circa mezz'ora. La porta 25 in uscita dipende dal fornitore e può volerci di più: comincia da lì. Negli esempi il dominio della posta è `example.com`, il server è `203.0.113.10` e tu arrivi da `198.51.100.7`: metti i tuoi.

## Che cosa serve {#needs}

- **Un server**, dal fornitore che vuoi, con 4 GB di memoria e almeno 20 GB di disco. Deve avere FreeBSD 15.1 o successivo, su ZFS, e nient'altro installato: se FreeBSD non c'è ancora, ecco [come installarlo](page:install-freebsd). Se sul server c'è già una posta, l'installazione la cancella.
- **Un indirizzo IPv4 pubblico**, e anche uno IPv6 se vuoi, di cui puoi impostare il DNS inverso. Col solo IPv6 la posta da e verso i tanti server che hanno solo IPv4 non passa.
- **Il tuo utente sul server**, con la chiave SSH e la password di root per `su -`.
- **Tre nomi**, ognuno col suo compito:

| Nome d'esempio | A che cosa serve |
|---|---|
| `mail.example.com` | il server di posta: è il nome che vedono gli altri server |
| `webmail.example.com` | la webmail, dove le persone leggono la posta dal browser |
| `mail1.example.net` | il pannello, solo per te: meglio in un dominio tenuto apposta |

Il nome della posta deve essere diverso dagli altri due.

## 1. Con Cloudflare o senza? {#cloudflare}

**Cloudflare non è obbligatorio.** È la strada che consigliamo, e basta il piano gratuito. Ecco che cosa cambia davvero:

| | Con Cloudflare | Senza |
|---|---|---|
| I record DNS della posta | li scrive il pannello, con un pulsante | il pannello mostra ogni record col valore da scrivere: lo copi dove tieni il DNS, e lui controlla che sia giusto |
| I certificati di pannello e webmail | gratuiti di Cloudflare, validi fino a 15 anni | tuoi, di un'autorità che il browser riconosce: quando scadono li cambi tu |
| Il certificato della posta | Let's Encrypt, rinnovato da solo | Let's Encrypt, rinnovato da solo, con la porta 80 aperta |
| Chi vede il pannello | solo i tuoi indirizzi, con una regola di Cloudflare | solo i tuoi indirizzi, con una regola nel firewall del fornitore |
| Le chiavi DKIM | possono cambiare da sole, ogni quanti giorni vuoi | quando le cambi scrivi tu il record nuovo |
| MTA-STS (facoltativo) | lo prepara il pannello | il pannello non lo prepara |

## 2. Dal tuo fornitore {#provider}

1. **Il DNS inverso.** Imposta il DNS inverso (PTR) dell'indirizzo del server su `mail.example.com`, e anche quello dell'IPv6 se lo usi. Su Hetzner Cloud: il server, *Networking*, il pulsante accanto all'indirizzo. Senza, molti server rifiutano la tua posta o la segnano come spam.

2. **Le porte 25 e 465 in uscita.** Molti fornitori le tengono chiuse. Hetzner Cloud le apre su richiesta, dopo un mese da cliente e con la prima fattura pagata: nella richiesta scrivi che è un server di posta. Fino ad allora la posta arriva, ma quella che spedisci resta in coda.

### Il firewall {#firewall}

Ci sono due posti dove fermare chi non deve entrare, e non sono la stessa cosa:

| Firewall | Dove ferma le richieste | Chi ce l'ha |
|---|---|---|
| Del fornitore | **prima** che arrivino al server | dipende: Hetzner Cloud sì (*Firewalls*), altri fornitori no |
| Del server, pf | **sul** server: la richiesta arriva, e viene scartata lì | tutti: è dentro FreeBSD. Lo accende il pannello, e tiene le regole in ordine da solo |

Se il fornitore ne ha uno, usali tutti e due. Se non ce l'ha, il pannello funziona lo stesso.

### Se il fornitore ha un firewall {#provider-firewall}

Queste sono le regole **in ingresso**. Quelle in uscita lasciale come sono.

| Che cosa | Porte TCP | Da dove |
|---|---|---|
| SSH | 22 | **solo il tuo indirizzo**, `198.51.100.7` |
| La posta | 25, 80, 143, 443, 465, 587, 993 | tutti, IPv4 e IPv6 |
| Il pannello e la webmail, con Cloudflare | 2096, 8443 | **solo gli indirizzi di Cloudflare**: [IPv4](https://www.cloudflare.com/ips-v4), [IPv6](https://www.cloudflare.com/ips-v6) |
| Il pannello, senza Cloudflare | 2096 | **solo il tuo indirizzo**, `198.51.100.7` |
| La webmail, senza Cloudflare | 8443 | tutti, IPv4 e IPv6 |
| Solo se accendi POP3 | 110, 995 | tutti, IPv4 e IPv6 |
| Il ping, consigliato | nessuna: il protocollo è ICMP | tutti, IPv4 e IPv6 |

Per pannello e webmail metti solo le righe della tua strada.

Su Hetzner Cloud si fa così:

1. Nel menu a sinistra apri **Firewalls** e premi **Create Firewall**.
2. Sotto **Inbound** scrivi una regola per ogni riga della tabella; **Add rule** ne aggiunge un'altra. «Tutti» lì si scrive **Any IPv4** e **Any IPv6**.
3. In **Resources**, con **Apply to**, scegli il tuo server. Quando accanto al nome del firewall c'è **Fully applied**, le regole sono accese.

### Se il fornitore non ha un firewall {#no-firewall}

Non devi scrivere nessuna regola: vai avanti, ci pensa pf. Sappi però queste cose:

- **Il pannello, con Cloudflare.** pf fa entrare sulla 2096 solo gli indirizzi di Cloudflare: chi prova con l'indirizzo del server non riceve risposta.
- **Il pannello, senza Cloudflare.** La 2096 resta aperta a tutti: chiunque può vedere la pagina di accesso, ma senza la tua passkey, o un codice preso dal server, non entra. Per non farla vedere a nessun altro, metti il nome del pannello dietro Cloudflare e aggiungi la regola del passo 9: basta il piano gratuito.
- **La webmail.** È aperta a tutti, così chi ha una casella può entrarci.
- **SSH.** La porta 22 la vedono tutti: per questo si deve entrare [solo con la chiave](page:install-freebsd#ssh), con le password spente.

## 3. I nomi e i certificati {#names}

I record da scrivere sono questi, dove tieni il DNS:

| Dominio | Tipo | Nome | Contenuto | Su Cloudflare |
|---|---|---|---|---|
| `example.com` | A | `mail` | `203.0.113.10` | **Solo DNS** (nuvola grigia) |
| `example.com` | AAAA | `mail` | il tuo IPv6, solo se il server ce l'ha | **Solo DNS** |
| `example.com` | MX | `@` | `mail.example.com`, priorità 10 | |
| `example.com` | A | `webmail` | `203.0.113.10` | **Proxy** (nuvola arancione) |
| `example.net` | A | `mail1` | `203.0.113.10` | **Proxy** (nuvola arancione) |

Il record MX va in ogni dominio di cui ricevi la posta. Gli altri record, SPF, DKIM, DMARC e quelli per i programmi di posta, arrivano al passo 8: adesso non scriverli.

### Con Cloudflare {#names-cloudflare}

1. *SSL/TLS*: la modalità di cifratura **Full (strict)**, in tutti e due i domini.
2. *SSL/TLS* › *Origin Server* › *Create Certificate*, una volta in ogni dominio: uno per `mail1.example.net` e uno per `webmail.example.com`. Cloudflare mostra la chiave privata **solo qui, mai più**: salva certificato e chiave di ognuno in due file.
3. *My Profile* › *API Tokens* › *Create Token*, modello **Edit zone DNS**: aggiungi il permesso **Zone › Zone › Read** e scegli solo i tuoi domini di posta. Salva il token: ti serve al passo 8. Mai la *Global API Key*.

### Senza Cloudflare {#names-direct}

Prepara due certificati, uno per `mail1.example.net` e uno per `webmail.example.com`, ognuno con la sua chiave e la sua catena, di un'autorità che i browser riconoscono. Quello della posta no: lo chiede il pannello, al passo 8.

## 4. FreeBSD aggiornato e Java {#java}

Entra nel server e diventa root: `ssh anna@203.0.113.10`, poi `su -`. I comandi da qui in poi si danno così.

1. **Aggiorna FreeBSD.** Mostra l'elenco dei file che cambia: premi `q` per andare avanti.

   ```
   freebsd-update fetch install
   ```

   Se ha installato qualcosa, riavvia con `shutdown -r now` e rientra. Se dice «No updates are available», va già bene così.

2. **I pacchetti.** `pkg` chiede prima di cambiare qualcosa, qui e nel punto dopo; la prima volta chiede anche di installarsi. Rispondi `y` ogni volta.

   ```
   pkg update && pkg upgrade
   ```

3. **Java**, il linguaggio del pannello:

   ```
   pkg install openjdk25
   ```

4. **`/proc`**, che a Java serve. Il primo comando lo aggiunge per i prossimi riavvii, il secondo lo accende adesso:

   ```
   grep -q '^proc' /etc/fstab || echo 'proc /proc procfs rw 0 0' >> /etc/fstab
   ```

   ```
   mount | grep -q ' on /proc ' || mount /proc
   ```

5. **Prova.** Deve dire `25`:

   ```
   java -version
   ```

## 5. Il pannello {#panel}

1. **Scarica il programma che installa:**

   ```
   fetch https://github.com/DaemoxCP/DaemoxCP-mail/releases/latest/download/daemoxcp-mail-update.sh
   ```

2. **Controllalo.** Il numero deve essere uguale a quello scritto per `daemoxcp-mail-update.sh` nelle [note dell'ultima versione](https://github.com/DaemoxCP/DaemoxCP-mail/releases/latest):

   ```
   sha256 daemoxcp-mail-update.sh
   ```

3. **Installa.** Scarica l'ultima versione in `/home/panel`, e la installa solo se la sua firma è quella del progetto:

   ```
   sh daemoxcp-mail-update.sh install
   ```

!note Ogni versione è firmata. Questa è la chiave pubblica del progetto, la stessa per i due pannelli: `MCowBQYDK2VwAyEAqyVRBNQWvAPJCBsgKh47187HhHlOu/x0nLzqeFv0WDA=`. È anche in [SECURITY.it.md](https://github.com/DaemoxCP/DaemoxCP-mail/blob/main/SECURITY.it.md) su GitHub, insieme al modo di controllare una versione da soli: se le due non sono uguali, non installare.

## 6. Il menu {#menu}

```
cd /home/panel && java -jar daemoxcp-mail.jar
```

La prima volta chiede in che lingua deve parlare; con **L** la cambi quando vuoi.

**Il prossimo passo è già selezionato: premi Invio**, un passo dopo l'altro, finché il pannello è acceso. Frecce per muoverti, barra spaziatrice per mettere o togliere un segno, Tab per arrivare ai pulsanti, Esc per tornare indietro senza cambiare niente. Prima di cancellare o reinstallare qualcosa il menu chiede, e la risposta già selezionata è *No*.

1. **Fuso orario, orologio e DNS.** Mostra quello che il server ha adesso, e cambia solo quello che scegli tu. Il fuso orario è in un elenco: l'area, poi la città. Per il DNS tieni il server da solo, che è quello consigliato: gli elenchi contro lo spam non rispondono ai servizi pubblici.
2. **Nomi di pannello e webmail, certificati, amministratore.** Scegli *Una domanda alla volta*: il nome `mail1.example.net`, il suo certificato e la sua chiave; poi lo stesso per la webmail, `webmail.example.com`; poi tu, un nome utente e la tua email. Certificati e chiavi li incolli. Ogni risposta viene controllata subito. Senza Cloudflare il menu dice che il nome porta dritto al server: è giusto così, scegli *Vai avanti lo stesso*.
3. **Installa il server di posta.** Chiede il nome della posta, `mail.example.com`, e controlla che porti qui. Poi installa tutto da solo, in qualche minuto, e va avanti anche se la connessione cade.
4. **Accendi il pannello.** Prima dice che cosa cambia sul server il suo avvio. Poi lo accende come servizio di FreeBSD, adesso e ogni volta che il server parte, e mostra l'indirizzo e un **codice di 12 cifre** per entrare, valido 15 minuti. Se scade, il numero 5 ne dà un altro.

!warn Il passo 3 su un server che riceve già posta **cancella quella posta**. Il menu lo dice e prima chiede. Su un server nuovo non c'è niente da perdere.

## 7. Il primo accesso {#sign-in}

1. Nel browser apri `https://mail1.example.net:2096`. Scegli **Codice dalla console del server** e scrivi il codice.
2. In **Account** registra una passkey: l'impronta, il volto, il PIN del dispositivo o una chiave hardware. Meglio due, su due dispositivi.
3. Prova un riavvio, adesso che il server non lo usa ancora nessuno: dopo un minuto o due il pannello risponde di nuovo da solo.

   ```
   shutdown -r now
   ```

## 8. I domini e i certificati {#domains}

1. **Con Cloudflare**: pagina *Cloudflare*, aggiungi l'account col token del passo 3, premi prima **Verifica token**, poi scegli quell'account per il certificato del server di posta.
2. Pagina **Certificati SSL**: scrivi la tua email per Let's Encrypt e premi **Installa acme.sh**.
3. Pagina **Domini**: **Aggiungi dominio**, una volta per ogni dominio di posta.
4. Pagina **Caselle**: **Aggiungi casella**, la tua: lì leggerai quello che ti scrivono gli altri server di posta.
5. Pagina **DNS**, col dominio scelto in alto:
   - **con Cloudflare** premi **Configura tutto**: scrive i record e chiede i certificati. Ogni passo ha una riga col suo esito, e se uno non riesce dice che cosa gli serve. Crea anche `postmaster@` e `abuse@`, a cui le regole della posta vogliono che ogni dominio risponda, e `dmarc@`, per i rapporti degli altri server, e li consegna alla tua casella; se ne hai create più di una, scegli tu quale: per `dmarc@` nella stessa pagina, per gli altri due in *Domini*, poi premi di nuovo **Configura tutto**;
   - **senza Cloudflare** copia ogni record mostrato dove tieni il DNS, e ricontrolla finché sono tutti a posto. Poi, in **Certificati SSL**, chiedi quello di `mail.example.com`, e in **Domini** premi **Creali** per `postmaster@` e `abuse@`.

Se il dominio ha già un record SPF, DKIM o DMARC, il pannello non lo sovrascrive: ti dice che cosa cambiare.

## 9. Il pannello solo per te {#door}

**Con Cloudflare**, una regola fa vedere il pannello solo ai tuoi indirizzi: tutti gli altri trovano la pagina di blocco di Cloudflare. La scrive il pannello:

1. *Impostazioni* › **Chi può aprire questo pannello**: il tuo indirizzo c'è già, aggiungi gli altri da cui lavori.
2. Copia la regola e incollala su Cloudflare, dove dice la pagina.
3. Premi **Controlla da fuori**: dice che cosa trova chi non è nell'elenco.

La webmail resta fuori da questa regola: chi ha una casella deve poterla aprire da ovunque.

**Senza Cloudflare** ci hai già pensato al passo 2, col firewall del fornitore. Se il fornitore non ne ha uno, la pagina di accesso la vedono tutti, ma entra solo chi ha la passkey o un codice.

!warn Se il tuo indirizzo di casa cambia, resterai fuori anche tu. Lo aggiorni nell'elenco di Cloudflare, o nel firewall del fornitore: le loro pagine le raggiungi da ovunque.

## 10. Il primo messaggio {#mailbox}

1. Crea le altre caselle, se ti servono: pagina *Caselle*, **Aggiungi casella**.
2. Apri la webmail, `https://webmail.example.com:8443`, ed entra con l'indirizzo completo e la password della casella.
3. Manda un messaggio a un tuo indirizzo altrove, per esempio Gmail o iCloud, e rispondi da lì. Di solito arrivano tutti e due entro un minuto; la prima volta un messaggio può metterci qualche minuto in più, perché l'antispam chiede al server di chi spedisce di riprovare.

Per telefoni e programmi di posta: il server è `mail.example.com`, il nome utente è l'indirizzo completo, e le porte sono 993 per ricevere (IMAP) e 465 per spedire, tutte e due con SSL/TLS.

## 11. Controlla tutto {#check}

Nel pannello, **Diagnostica** › **Controlla tutto**. Oppure sul server, con questo comando, che non cambia niente e per ogni cosa che non va dice perché e che cosa fare:

```
cd /home/panel && java -jar daemoxcp-mail.jar --check --lang it
```

## Se qualcosa non va {#wrong}

| Che cosa vedi | Che cosa fare |
|---|---|
| Il pannello non si apre | lancia il controllo del passo 11: dice in quale punto si ferma |
| La posta arriva ma non parte | la porta 25 in uscita è ancora chiusa dal fornitore: passo 2 |
| La tua posta finisce nello spam | guarda la pagina *DNS*: DNS inverso, SPF, DKIM e DMARC devono essere tutti a posto |
| Errore 521 o 522 di Cloudflare | il pannello è fermo, oppure il firewall del fornitore non fa entrare Cloudflare sulla 2096 o sulla 8443 |
| Errore 525 o 526 di Cloudflare | il certificato non è per quel nome, o è scaduto. Quello del pannello: rifai il passo 2 del menu, poi `service daemoxcp_mail restart`. Quello della webmail: nel pannello, *Impostazioni*, *Dominio Roundcube (Webmail)* |
| La pagina di blocco di Cloudflare, e sei tu | l'indirizzo scritto in quella pagina non è nell'elenco: aggiungilo. Se è IPv6 aggiungi la tua rete, che finisce in `::/64` |
| Il codice è scaduto, o hai perso la passkey | sul server: `cd /home/panel && java -jar daemoxcp-mail.jar --access-code` |
| Neanche SSH risponde più | dopo troppi accessi sbagliati al pannello il tuo indirizzo resta bloccato su tutte le porte per un'ora, o per una settimana se succede tre volte in un giorno: entra da un'altra connessione, o dalla console del fornitore |

Tutti i dettagli, e le emergenze, sono nella [guida completa su GitHub](https://github.com/DaemoxCP/DaemoxCP-mail/blob/main/README.it.md).
