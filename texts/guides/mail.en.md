title: Install DaemoxCP Mail on FreeBSD, step by step
description: A complete mail server on a clean FreeBSD: reverse DNS, port 25, records, certificates, firewall, commands to copy, the menu and the first mailbox. With Cloudflare or without.
name: DaemoxCP Mail, step by step

# Install DaemoxCP Mail

> From a clean FreeBSD to a complete mail server, with webmail, antispam and a panel to run it.

Take the steps in this order: each rests on those before it. On the server it takes about half an hour. Outgoing port 25 depends on your provider and can take longer: start from there. In the examples the mail domain is `example.com`, the server is `203.0.113.10` and you come from `198.51.100.7`: put yours.

## What you need {#needs}

- **A server**, from the provider you like, with 4 GB of memory and at least 20 GB of disk. It must have FreeBSD 15.1 or later, on ZFS, and nothing else installed: if FreeBSD is not on it yet, here is [how to install it](page:install-freebsd). If the server already holds mail, the installation erases it.
- **A public IPv4 address**, and an IPv6 one too if you like, whose reverse DNS you can set. With IPv6 alone the mail to and from the many servers that have only IPv4 does not get through.
- **Your user on the server**, with its SSH key, and root's password for `su -`.
- **Three names**, each with its job:

| Example name | What it is for |
|---|---|
| `mail.example.com` | the mail server: the name the other servers see |
| `webmail.example.com` | the webmail, where people read their mail from the browser |
| `mail1.example.net` | the panel, only for you: better in a domain kept for it |

The mail name must be different from the other two.

## 1. With Cloudflare or without? {#cloudflare}

**Cloudflare is not required.** It is the way we recommend, and the free plan is enough. Here is what really changes:

| | With Cloudflare | Without |
|---|---|---|
| The mail's DNS records | the panel writes them, with one button | the panel shows each record with the value to write: you copy it where you keep the DNS, and it checks that it is right |
| The certificates of panel and webmail | free ones from Cloudflare, valid for up to 15 years | yours, from an authority the browser trusts: when they expire you change them |
| The mail's certificate | Let's Encrypt, renewed by itself | Let's Encrypt, renewed by itself, with port 80 open |
| Who sees the panel | only your addresses, with a rule at Cloudflare | only your addresses, with a rule in your provider's firewall |
| The DKIM keys | they can change by themselves, every as many days as you like | when you change them you write the new record |
| MTA-STS (optional) | the panel sets it up | the panel does not set it up |

## 2. At your provider {#provider}

1. **The reverse DNS.** Set the reverse DNS (PTR) of the server's address to `mail.example.com`, and the IPv6 one's too if you use it. At Hetzner Cloud: the server, *Networking*, the button next to the address. Without it, many servers refuse your mail or mark it as spam.

2. **Outgoing ports 25 and 465.** Many providers keep them closed. Hetzner Cloud opens them on request, after a month as a customer and with the first invoice paid: say in the request that it is a mail server. Until then mail arrives, but what you send stays in the queue.

### The firewall {#firewall}

There are two places where whoever must not come in can be stopped, and they are not the same thing:

| Firewall | Where it stops the requests | Who has it |
|---|---|---|
| The provider's | **before** they reach the server | it depends: Hetzner Cloud has one (*Firewalls*), other providers do not |
| The server's own, pf | **on** the server: the request arrives, and is dropped there | everyone: it is inside FreeBSD. The panel turns it on, and keeps its rules in order by itself |

If the provider has one, use both. If it does not, the panel works all the same.

### If the provider has a firewall {#provider-firewall}

These are the **inbound** rules. Leave the outbound ones as they are.

| What | TCP ports | From where |
|---|---|---|
| SSH | 22 | **only your address**, `198.51.100.7` |
| The mail | 25, 80, 143, 443, 465, 587, 993 | everyone, IPv4 and IPv6 |
| The panel and the webmail, with Cloudflare | 2096, 8443 | **only Cloudflare's addresses**: [IPv4](https://www.cloudflare.com/ips-v4), [IPv6](https://www.cloudflare.com/ips-v6) |
| The panel, without Cloudflare | 2096 | **only your address**, `198.51.100.7` |
| The webmail, without Cloudflare | 8443 | everyone, IPv4 and IPv6 |
| Only if you turn on POP3 | 110, 995 | everyone, IPv4 and IPv6 |
| Ping, recommended | none: the protocol is ICMP | everyone, IPv4 and IPv6 |

For the panel and the webmail put only the lines of your way.

On Hetzner Cloud it goes like this:

1. In the menu on the left open **Firewalls** and press **Create Firewall**.
2. Under **Inbound** write one rule for each line of the table; **Add rule** adds another. "Everyone" is written there as **Any IPv4** and **Any IPv6**.
3. In **Resources**, with **Apply to**, choose your server. When **Fully applied** shows next to the firewall's name, the rules are on.

### If the provider has no firewall {#no-firewall}

You do not have to write any rule: go on, pf takes care of it. But know this:

- **The panel, with Cloudflare.** pf lets only Cloudflare's addresses in on 2096: whoever tries with the server's address gets no answer.
- **The panel, without Cloudflare.** 2096 stays open to everyone: anyone can see the sign-in page, but without your passkey, or a code taken from the server, nobody gets in. To show it to nobody else, put the panel's name behind Cloudflare and add the rule of step 9: the free plan is enough.
- **The webmail.** It is open to everyone, so that the owners of the mailboxes can enter.
- **SSH.** Everyone sees port 22: that is why you must get in [only with the key](page:install-freebsd#ssh), with passwords turned off.

## 3. The names and the certificates {#names}

These are the records to write, where you keep the DNS:

| Domain | Type | Name | Content | At Cloudflare |
|---|---|---|---|---|
| `example.com` | A | `mail` | `203.0.113.10` | **DNS only** (grey cloud) |
| `example.com` | AAAA | `mail` | your IPv6, only if the server has it | **DNS only** |
| `example.com` | MX | `@` | `mail.example.com`, priority 10 | |
| `example.com` | A | `webmail` | `203.0.113.10` | **Proxied** (orange cloud) |
| `example.net` | A | `mail1` | `203.0.113.10` | **Proxied** (orange cloud) |

The MX record goes in every domain whose mail you receive. The other records, SPF, DKIM, DMARC and those for mail programs, come in step 8: do not write them now.

### With Cloudflare {#names-cloudflare}

1. *SSL/TLS*: the encryption mode **Full (strict)**, in both domains.
2. *SSL/TLS* › *Origin Server* › *Create Certificate*, once in each domain: one for `mail1.example.net` and one for `webmail.example.com`. Cloudflare shows the private key **only here, never again**: save certificate and key of each in two files.
3. *My Profile* › *API Tokens* › *Create Token*, template **Edit zone DNS**: add the permission **Zone › Zone › Read** and choose only your mail domains. Save the token: you need it in step 8. Never the *Global API Key*.

### Without Cloudflare {#names-direct}

Prepare two certificates, one for `mail1.example.net` and one for `webmail.example.com`, each with its key and its chain, from an authority browsers trust. Not the mail's: the panel asks for it, in step 8.

## 4. FreeBSD up to date, and Java {#java}

Enter the server and become root: `ssh anna@203.0.113.10`, then `su -`. From here on the commands are given this way.

1. **Update FreeBSD.** It shows the list of the files it changes: press `q` to go on.

   ```
   freebsd-update fetch install
   ```

   If it installed something, restart with `shutdown -r now` and come back in. If it says "No updates are available", it is already fine.

2. **The packages.** `pkg` asks before it changes anything, here and in the next point; the first time it asks to install itself too. Answer `y` each time.

   ```
   pkg update && pkg upgrade
   ```

3. **Java**, the panel's language:

   ```
   pkg install openjdk25
   ```

4. **`/proc`**, which Java needs. The first command adds it for the next restarts, the second turns it on now:

   ```
   grep -q '^proc' /etc/fstab || echo 'proc /proc procfs rw 0 0' >> /etc/fstab
   ```

   ```
   mount | grep -q ' on /proc ' || mount /proc
   ```

5. **Try it.** It must say `25`:

   ```
   java -version
   ```

## 5. The panel {#panel}

1. **Download the program that installs:**

   ```
   fetch https://github.com/DaemoxCP/DaemoxCP-mail/releases/latest/download/daemoxcp-mail-update.sh
   ```

2. **Check it.** The number must be the one written for `daemoxcp-mail-update.sh` in the [notes of the latest version](https://github.com/DaemoxCP/DaemoxCP-mail/releases/latest):

   ```
   sha256 daemoxcp-mail-update.sh
   ```

3. **Install.** It downloads the latest version into `/home/panel`, and installs it only if its signature is the project's:

   ```
   sh daemoxcp-mail-update.sh install
   ```

!note Every release is signed. This is the project's public key, the same for both panels: `MCowBQYDK2VwAyEAqyVRBNQWvAPJCBsgKh47187HhHlOu/x0nLzqeFv0WDA=`. It is also in [SECURITY.md](https://github.com/DaemoxCP/DaemoxCP-mail/blob/main/SECURITY.md) on GitHub, with the way to check a release by yourself: if the two are not the same, do not install.

## 6. The menu {#menu}

```
cd /home/panel && java -jar daemoxcp-mail.jar
```

The first time it asks which language it should speak; **L** changes it whenever you like.

**The next step is already selected: press Enter**, one step after the other, until the panel is on. Arrows to move, the space bar to put a mark on or take it off, Tab to reach the buttons, Esc to go back without changing anything. Before something is deleted or installed again the menu asks, and the answer already selected is *No*.

1. **Time zone, clock and DNS.** It shows what the server has now, and changes only what you choose. The time zone is in a list: the area, then the city. For the DNS keep the server itself, which is the recommended one: the lists against spam do not answer the public services.
2. **Names of panel and webmail, certificates, administrator.** Choose *One question at a time*: the name `mail1.example.net`, its certificate and its key; then the same for the webmail, `webmail.example.com`; then you, a user name and your email. Certificates and keys you paste. Each answer is checked at once. Without Cloudflare the menu says that the name leads straight to the server: that is right, choose *Go on anyway*.
3. **Install the mail server.** It asks for the mail name, `mail.example.com`, and checks that it leads here. Then it installs everything by itself, in a few minutes, and goes on even if the connection drops.
4. **Turn on the panel.** First it says what its start changes on the server. Then it turns it on as a service of FreeBSD, now and every time the server starts, and shows the address and a **12-digit code** to sign in, valid for 15 minutes. If it expires, number 5 gives another.

!warn Step 3 on a server that already receives mail **erases that mail**. The menu says so and asks first. On a new server there is nothing to lose.

## 7. The first sign-in {#sign-in}

1. In the browser open `https://mail1.example.net:2096`. Choose **Code from the server console** and type the code.
2. In **Account** register a passkey: your fingerprint, your face, the device's PIN or a hardware key. Better two, on two devices.
3. Try a restart, now that nobody uses the server yet: after a minute or two the panel answers again by itself.

   ```
   shutdown -r now
   ```

## 8. The domains and the certificates {#domains}

1. **With Cloudflare**: *Cloudflare* page, add the account with the token of step 3, press **Test token** first, then choose that account for the mail server's certificate.
2. **SSL certificates** page: write your email for Let's Encrypt and press **Install acme.sh**.
3. **Domains** page: **Add domain**, once for each mail domain.
4. **Mailboxes** page: **Add mailbox**, yours: there you will read what other mail servers write to you.
5. **DNS** page, with the domain chosen at the top:
   - **with Cloudflare** press **Set up everything**: it writes the records and asks for the certificates. Each step has a line with its outcome, and if one does not work it says what it needs. It also makes `postmaster@` and `abuse@`, which the rules of the mail want answered in every domain, and `dmarc@`, for the reports of the other servers, and delivers them to your mailbox; if you have made more than one, choose which: for `dmarc@` on the same page, for the other two in *Domains*, then press **Set up everything** again;
   - **without Cloudflare** copy each record it shows where you keep the DNS, and check again until all of them are right. Then, in **SSL certificates**, ask for the one of `mail.example.com`, and in **Domains** press **Create them** for `postmaster@` and `abuse@`.

If the domain already has an SPF, DKIM or DMARC record, the panel does not overwrite it: it tells you what to change.

## 9. The panel only for you {#door}

**With Cloudflare**, a rule shows the panel only to your addresses: everyone else finds Cloudflare's block page. The panel writes it:

1. *Settings* › **Who can open this panel**: your address is there already, add the others you work from.
2. Copy the rule and paste it at Cloudflare, where the page says.
3. Press **Check from outside**: it says what someone who is not in the list finds.

The webmail stays out of this rule: those who have a mailbox must be able to open it from anywhere.

**Without Cloudflare** you have already done it in step 2, with your provider's firewall. If the provider has none, everyone sees the sign-in page, but only whoever has the passkey or a code gets in.

!warn If your home address changes, you will be left out too. You update it in Cloudflare's list, or in your provider's firewall: you reach their pages from anywhere.

## 10. The first message {#mailbox}

1. Make the other mailboxes, if you need them: *Mailboxes* page, **Add mailbox**.
2. Open the webmail, `https://webmail.example.com:8443`, and sign in with the mailbox's full address and its password.
3. Send a message to an address of yours elsewhere, for example Gmail or iCloud, and answer from there. Both usually arrive within a minute; the first time a message may take a few minutes longer, because the antispam asks the sender's server to try again.

For phones and mail programs: the server is `mail.example.com`, the user name is the full address, and the ports are 993 to receive (IMAP) and 465 to send, both with SSL/TLS.

## 11. Check everything {#check}

In the panel, **Diagnostics** › **Check everything**. Or on the server, with this command, which changes nothing and for each thing that is not right says why and what to do:

```
cd /home/panel && java -jar daemoxcp-mail.jar --check --lang en
```

## If something is not right {#wrong}

| What you see | What to do |
|---|---|
| The panel does not open | run the check of step 11: it says at which point it stops |
| Mail arrives but does not leave | outgoing port 25 is still closed at your provider: step 2 |
| Your mail ends up in spam | look at the *DNS* page: reverse DNS, SPF, DKIM and DMARC must all be right |
| Cloudflare's error 521 or 522 | the panel is stopped, or your provider's firewall does not let Cloudflare in on 2096 or 8443 |
| Cloudflare's error 525 or 526 | the certificate is not for that name, or has expired. The panel's: do step 2 of the menu again, then `service daemoxcp_mail restart`. The webmail's: in the panel, *Settings*, *Roundcube domain (webmail)* |
| Cloudflare's block page, and it is you | the address written on that page is not in the list: add it. If it is IPv6 add your network, which ends in `::/64` |
| The code has expired, or you lost the passkey | on the server: `cd /home/panel && java -jar daemoxcp-mail.jar --access-code` |
| Not even SSH answers any more | after too many wrong sign-ins to the panel your address is blocked on every port for an hour, or for a week if it happens three times in a day: enter from another connection, or from your provider's console |

Every detail, and the emergencies, are in the [complete guide on GitHub](https://github.com/DaemoxCP/DaemoxCP-mail/blob/main/README.md).
