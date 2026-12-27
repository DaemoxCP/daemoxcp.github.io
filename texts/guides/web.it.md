title: Installare DaemoxCP Web su FreeBSD, passo per passo
description: L'installazione completa di DaemoxCP Web su un FreeBSD pulito: nome, certificato, firewall, comandi da copiare, le domande del menu e il primo sito. Con Cloudflare o senza.
name: DaemoxCP Web, passo per passo

# Installare DaemoxCP Web

> Da un FreeBSD pulito a un hosting web gestito dal browser: nginx, PHP in jail, MySQL e il pannello, che torna da solo dopo ogni riavvio.

Fai i passi in quest'ordine: ognuno si appoggia a quelli prima. Sul server ci vuole circa mezz'ora, quasi tutta di download. Negli esempi il pannello si chiama `web1.example.net`, il server è `203.0.113.10` e tu arrivi da `198.51.100.7`: metti i tuoi.

## Che cosa serve {#needs}

- **Un server**, dal fornitore che vuoi. Deve avere FreeBSD 15.1 o successivo, su ZFS, e nient'altro installato: se FreeBSD non c'è ancora, ecco [come installarlo](page:install-freebsd).
- **Un nome di dominio** per il pannello. L'accesso con una passkey vuole un nome, non un indirizzo.
- **Il tuo utente sul server**, con la chiave SSH e la password di root per `su -`.

## 1. Con Cloudflare o senza? {#cloudflare}

**Cloudflare non è obbligatorio.** È la strada che consigliamo, e basta il piano gratuito. Ecco che cosa cambia davvero:

| | Con Cloudflare | Senza |
|---|---|---|
| Chi vede il pannello | solo i tuoi indirizzi, con una regola di Cloudflare | solo i tuoi indirizzi, con una regola nel firewall del fornitore |
| Il certificato del pannello | uno gratuito di Cloudflare, valido fino a 15 anni | uno tuo, di un'autorità che il browser riconosce: quando scade lo cambi tu |
| I record DNS dei siti | li può scrivere il pannello | li scrivi tu |
| I certificati dei siti | Let's Encrypt, chiesti e rinnovati dal pannello | uno tuo per ogni sito: quando scade lo cambi tu |
| `http://` che porta a `https://` | lo fa Cloudflare, con *Always Use HTTPS* acceso lì | lo fa il server: si accende *Porta 80* nelle *Impostazioni* |

Tieni per il pannello un dominio, o almeno un nome, che non sia quello di un sito.

## 2. Il nome e il certificato del pannello {#name}

### Con Cloudflare {#name-cloudflare}

1. Nel tuo dominio, *DNS*: aggiungi un record **A**, nome `web1`, contenuto `203.0.113.10`, stato del proxy **Proxy** (nuvola arancione).
2. *SSL/TLS*: la modalità di cifratura **Full (strict)**.
3. *SSL/TLS* › *Origin Server* › *Create Certificate*: il nome è `web1.example.net`, il resto va bene com'è. Cloudflare mostra la chiave privata **solo qui, mai più**: salva certificato e chiave in due file. Li incollerai nel menu, al passo 6.

### Senza Cloudflare {#name-direct}

1. Dove tieni il DNS, un record **A**, nome `web1`, contenuto `203.0.113.10`.
2. Un certificato per `web1.example.net`, con la sua chiave e la sua catena, di un'autorità che i browser riconoscono.

Se il certificato non ce l'hai ancora puoi andare avanti: il pannello se ne fa uno da solo. Il browser però avvisa, e finché non ne metti uno riconosciuto le passkey non funzionano: entri con un codice preso dal server.

## 3. Il firewall {#firewall}

Ci sono due posti dove fermare chi non deve entrare, e non sono la stessa cosa:

| Firewall | Dove ferma le richieste | Chi ce l'ha |
|---|---|---|
| Del fornitore | **prima** che arrivino al server | dipende: Hetzner Cloud sì (*Firewalls*), altri fornitori no |
| Del server, pf | **sul** server: la richiesta arriva, e viene scartata lì | tutti: è dentro FreeBSD. Lo accende il pannello, e tiene le regole in ordine da solo |

Se il fornitore ne ha uno, usali tutti e due. Se non ce l'ha, il pannello funziona lo stesso.

### Se il fornitore ha un firewall {#provider-firewall}

Queste sono le regole **in ingresso**. Quelle in uscita lasciale come sono.

| Che cosa | Porta TCP | Da dove |
|---|---|---|
| SSH | 22 | **solo il tuo indirizzo**, `198.51.100.7` |
| I siti | 443 | tutti, IPv4 e IPv6 |
| Il pannello, con Cloudflare | 2096 | **solo gli indirizzi di Cloudflare**: [IPv4](https://www.cloudflare.com/ips-v4), [IPv6](https://www.cloudflare.com/ips-v6) |
| Il pannello, senza Cloudflare | 2096 | **solo il tuo indirizzo**, `198.51.100.7` |
| Solo se accendi *Porta 80* | 80 | tutti, IPv4 e IPv6 |
| Il ping, consigliato | nessuna: il protocollo è ICMP | tutti, IPv4 e IPv6 |

Delle due righe del pannello mettine una sola, quella della tua strada.

Su Hetzner Cloud si fa così:

1. Nel menu a sinistra apri **Firewalls** e premi **Create Firewall**.
2. Sotto **Inbound** scrivi una regola per ogni riga della tabella; **Add rule** ne aggiunge un'altra. «Tutti» lì si scrive **Any IPv4** e **Any IPv6**.
3. In **Resources**, con **Apply to**, scegli il tuo server. Quando accanto al nome del firewall c'è **Fully applied**, le regole sono accese.

### Se il fornitore non ha un firewall {#no-firewall}

Non devi scrivere nessuna regola: vai avanti, ci pensa pf. Sappi però queste cose:

- **Il pannello, con Cloudflare.** pf fa entrare sulla 2096 solo gli indirizzi di Cloudflare: chi prova con l'indirizzo del server non riceve risposta.
- **Il pannello, senza Cloudflare.** La 2096 resta aperta a tutti: chiunque può vedere la pagina di accesso, ma senza la tua passkey, o un codice preso dal server, non entra. Per non farla vedere a nessun altro, metti il nome del pannello dietro Cloudflare e aggiungi la regola del passo 8: basta il piano gratuito.
- **SSH.** La porta 22 la vedono tutti: per questo si deve entrare [solo con la chiave](page:install-freebsd#ssh), con le password spente.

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

1. **Una cartella per i file:**

   ```
   install -d -m 700 /root/panel-release && cd /root/panel-release
   ```

2. **Scarica l'ultima versione**, quattro file:

   ```
   fetch https://github.com/DaemoxCP/DaemoxCP-web/releases/latest/download/daemoxcp-web.jar https://github.com/DaemoxCP/DaemoxCP-web/releases/latest/download/daemoxcp-web-release.txt https://github.com/DaemoxCP/DaemoxCP-web/releases/latest/download/daemoxcp-web-release.txt.sig https://github.com/DaemoxCP/DaemoxCP-web/releases/latest/download/daemoxcp-web-update.sh
   ```

3. **Controlla il programma che installa.** Il numero deve essere uguale a quello scritto per `daemoxcp-web-update.sh` nelle [note dell'ultima versione](https://github.com/DaemoxCP/DaemoxCP-web/releases/latest):

   ```
   sha256 daemoxcp-web-update.sh
   ```

4. **Installa.** Il pannello finisce in `/home/panel`, e solo se la sua firma è quella del progetto:

   ```
   sh daemoxcp-web-update.sh install --source /root/panel-release
   ```

!note GitHub non ha indirizzi IPv6. Su un server che ha **solo** IPv6 scarica i quattro file sul tuo computer, copiali in `/root/panel-release`, e prosegui dal punto 3.

## 6. Il menu {#menu}

```
cd /home/panel && java -jar daemoxcp-web.jar --lang it
```

@image web-terminal-menu | Il menu di DaemoxCP Web nel terminale, con le opzioni da 1 a 9

**Segui la riga in alto**: dopo l'opzione 1, che fai per prima, dice il prossimo passo ancora da fare. Frecce per muoverti, Invio per scegliere, Tab per passare al pulsante o al campo successivo, Esc per uscire senza cambiare niente. Quando qualcosa sta per cambiare è selezionato *Annulla* o *No*: Tab fino a *OK* o *Sì*, poi Invio.

1. **1) Fuso orario e DNS di Cloudflare.** Scegli il fuso dalla lista: la zona, poi la città. Accende anche l'orologio sincronizzato (NTP) e mette i resolver DNS di Cloudflare, che sono pubblici e non chiedono nessun account.
2. **2) Modifica i dati del pannello.** Scegli *Una domanda alla volta*: il nome `web1.example.net`, il certificato, la chiave, e tu: un nome utente e, se vuoi, la tua email. Il certificato e la chiave li incolli. Ogni risposta viene controllata subito: un nome che non è nel DNS, un certificato per un altro nome, una chiave che non è la sua. Senza Cloudflare il menu dice che il nome porta dritto al server: è giusto così, scegli *Vai avanti lo stesso*.
3. **3) Installa Nginx (+ PHP 8.4 nella sua jail)**, poi **4) Installa MySQL 8.4.** Qualche minuto di download ciascuno.
4. **5) Installa Kafka (KRaft) + Debezium** solo se sai che ti serve: altrimenti saltalo.
5. **7) Codice di accesso di emergenza.** Mostra un **codice di 12 cifre** per l'utente che hai scritto nell'opzione 2, valido 15 minuti. Se scade, la stessa opzione ne dà un altro.
6. **8) Avvia il server web del pannello.** Resta acceso in questa finestra: lasciala aperta.

Se la connessione cade a metà di un'installazione, rientra e scegli di nuovo la stessa opzione.

## 7. Il primo accesso {#sign-in}

1. Nel browser apri `https://web1.example.net:2096`. Scegli **Codice dalla console del server** e scrivi il codice.
2. In **Account** registra una passkey: l'impronta, il volto, il PIN del dispositivo o una chiave hardware. Meglio due, su due dispositivi.
3. Nella pagina **Server**, riquadro **Avvio automatico del pannello**: premi **Installa**, poi **Installa e abilita**. Prima ti chiede di confermare chi sei.
4. Torna nel terminale e premi Invio: il pannello si ferma, e con lui si chiude anche il menu. Poi avvialo come servizio:

   ```
   service daemoxcp_web start
   ```

Rientra nel pannello col browser. Da adesso torna da solo dopo ogni riavvio: provalo con `shutdown -r now`, e dopo un minuto o due risponde di nuovo.

## 8. Il pannello solo per te {#door}

**Con Cloudflare**, una regola fa vedere il pannello solo ai tuoi indirizzi: tutti gli altri trovano la pagina di blocco di Cloudflare. La scrive il pannello:

1. *Impostazioni* › **Chi può aprire questo pannello**: il tuo indirizzo c'è già, aggiungi gli altri da cui lavori.
2. Copia la regola e incollala su Cloudflare, dove dice la pagina.
3. Premi **Controlla da fuori**: dice che cosa trova chi non è nell'elenco.

**Senza Cloudflare** ci hai già pensato al passo 3, col firewall del fornitore. Se il fornitore non ne ha uno, la pagina di accesso la vedono tutti, ma entra solo chi ha la passkey o un codice.

!warn Se il tuo indirizzo di casa cambia, resterai fuori anche tu. Lo aggiorni nell'elenco di Cloudflare, o nel firewall del fornitore: le loro pagine le raggiungi da ovunque.

## 9. Il primo sito {#site}

1. **Con Cloudflare**, se vuoi che il pannello scriva il DNS e chieda i certificati: pagina *Cloudflare*, aggiungi il tuo account con un **token API**. La pagina dice come crearlo: modello *Edit zone DNS*, permessi **Zone › DNS › Edit** e **Zone › Zone › Read**, solo per i domini dei tuoi siti.
2. Pagina **Virtual host**: crea il sito col suo nome, la versione di PHP e il certificato. Tutto viene controllato prima di creare qualcosa.
3. I file del sito li carichi dalla pagina *Gestione dei file*.

**Senza Cloudflare** crea prima il record **A** del sito, dove tieni il DNS, e tieni pronto il suo certificato.

## 10. Controlla tutto {#check}

L'opzione **9)** del menu, o questo comando, ripassa tutto dall'inizio e non cambia niente. Per ogni cosa che non va dice perché e che cosa fare:

```
cd /home/panel && java -jar daemoxcp-web.jar --check --lang it
```

## Se qualcosa non va {#wrong}

| Che cosa vedi | Che cosa fare |
|---|---|
| Il pannello non si apre | lancia il controllo del passo 10: dice in quale punto si ferma |
| Errore 521 o 522 di Cloudflare | il pannello è fermo, oppure il firewall del fornitore non fa entrare Cloudflare sulla 2096 |
| Errore 525 o 526 di Cloudflare | il certificato dato al pannello non è per il suo nome, o è scaduto: rifai l'opzione 2 del menu, poi `service daemoxcp_web restart` |
| La pagina di blocco di Cloudflare, e sei tu | l'indirizzo scritto in quella pagina non è nell'elenco: aggiungilo. Se è IPv6 aggiungi la tua rete, che finisce in `::/64` |
| Il codice è scaduto, o hai perso la passkey | sul server: `cd /home/panel && java -jar daemoxcp-web.jar --access-code` |
| Neanche SSH risponde più | dopo troppi accessi sbagliati il tuo indirizzo resta bloccato su tutte le porte per un'ora: entra da un'altra connessione, o dalla console del fornitore |

Tutti i dettagli, e le emergenze, sono nella [guida completa su GitHub](https://github.com/DaemoxCP/DaemoxCP-web/blob/main/README.it.md).
