title: Install DaemoxCP Web on FreeBSD, step by step
description: The complete installation of DaemoxCP Web on a clean FreeBSD: name, certificate, firewall, commands to copy, the menu's questions and the first site. With Cloudflare or without.
name: DaemoxCP Web, step by step

# Install DaemoxCP Web

> From a clean FreeBSD to web hosting run from the browser: nginx, PHP in jails, MySQL and the panel, which comes back by itself after every restart.

Take the steps in this order: each rests on those before it. On the server it takes about half an hour, almost all of it downloads. In the examples the panel is `web1.example.net`, the server is `203.0.113.10` and you come from `198.51.100.7`: put yours.

## What you need {#needs}

- **A server**, from the provider you like. It must have FreeBSD 15.1 or later, on ZFS, and nothing else installed: if FreeBSD is not on it yet, here is [how to install it](page:install-freebsd).
- **A domain name** for the panel. Signing in with a passkey needs a name, not an address.
- **Your user on the server**, with its SSH key, and root's password for `su -`.

## 1. With Cloudflare or without? {#cloudflare}

**Cloudflare is not required.** It is the way we recommend, and the free plan is enough. Here is what really changes:

| | With Cloudflare | Without |
|---|---|---|
| Who sees the panel | only your addresses, with a rule at Cloudflare | only your addresses, with a rule in your provider's firewall |
| The panel's certificate | a free one from Cloudflare, valid for up to 15 years | one of yours, from an authority the browser trusts: when it expires you change it |
| The sites' DNS records | the panel can write them | you write them |
| The sites' certificates | Let's Encrypt, asked for and renewed by the panel | one of yours for each site: when it expires you change it |
| `http://` that leads to `https://` | Cloudflare does it, with *Always Use HTTPS* turned on there | the server does it: turn on *Port 80* in *Settings* |

Keep for the panel a domain, or at least a name, that is not a site's.

## 2. The panel's name and certificate {#name}

### With Cloudflare {#name-cloudflare}

1. In your domain, *DNS*: add an **A** record, name `web1`, content `203.0.113.10`, proxy status **Proxied** (orange cloud).
2. *SSL/TLS*: the encryption mode **Full (strict)**.
3. *SSL/TLS* › *Origin Server* › *Create Certificate*: the name is `web1.example.net`, the rest is fine as it is. Cloudflare shows the private key **only here, never again**: save certificate and key in two files. You will paste them into the menu, in step 6.

### Without Cloudflare {#name-direct}

1. Where you keep the DNS, an **A** record, name `web1`, content `203.0.113.10`.
2. A certificate for `web1.example.net`, with its key and its chain, from an authority browsers trust.

If you do not have the certificate yet you can go on: the panel makes one by itself. But the browser warns, and until you put a trusted one passkeys do not work: you sign in with a code taken from the server.

## 3. The firewall {#firewall}

There are two places where whoever must not come in can be stopped, and they are not the same thing:

| Firewall | Where it stops the requests | Who has it |
|---|---|---|
| The provider's | **before** they reach the server | it depends: Hetzner Cloud has one (*Firewalls*), other providers do not |
| The server's own, pf | **on** the server: the request arrives, and is dropped there | everyone: it is inside FreeBSD. The panel turns it on, and keeps its rules in order by itself |

If the provider has one, use both. If it does not, the panel works all the same.

### If the provider has a firewall {#provider-firewall}

These are the **inbound** rules. Leave the outbound ones as they are.

| What | TCP port | From where |
|---|---|---|
| SSH | 22 | **only your address**, `198.51.100.7` |
| The sites | 443 | everyone, IPv4 and IPv6 |
| The panel, with Cloudflare | 2096 | **only Cloudflare's addresses**: [IPv4](https://www.cloudflare.com/ips-v4), [IPv6](https://www.cloudflare.com/ips-v6) |
| The panel, without Cloudflare | 2096 | **only your address**, `198.51.100.7` |
| Only if you turn on *Port 80* | 80 | everyone, IPv4 and IPv6 |
| Ping, recommended | none: the protocol is ICMP | everyone, IPv4 and IPv6 |

Of the panel's two lines put only one, that of your way.

On Hetzner Cloud it goes like this:

1. In the menu on the left open **Firewalls** and press **Create Firewall**.
2. Under **Inbound** write one rule for each line of the table; **Add rule** adds another. "Everyone" is written there as **Any IPv4** and **Any IPv6**.
3. In **Resources**, with **Apply to**, choose your server. When **Fully applied** shows next to the firewall's name, the rules are on.

### If the provider has no firewall {#no-firewall}

You do not have to write any rule: go on, pf takes care of it. But know this:

- **The panel, with Cloudflare.** pf lets only Cloudflare's addresses in on 2096: whoever tries with the server's address gets no answer.
- **The panel, without Cloudflare.** 2096 stays open to everyone: anyone can see the sign-in page, but without your passkey, or a code taken from the server, nobody gets in. To show it to nobody else, put the panel's name behind Cloudflare and add the rule of step 8: the free plan is enough.
- **SSH.** Everyone sees port 22: that is why you must get in [only with the key](page:install-freebsd#ssh), with passwords turned off.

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

1. **A folder for the files:**

   ```
   install -d -m 700 /root/panel-release && cd /root/panel-release
   ```

2. **Download the latest version**, four files:

   ```
   fetch https://github.com/DaemoxCP/DaemoxCP-web/releases/latest/download/daemoxcp-web.jar https://github.com/DaemoxCP/DaemoxCP-web/releases/latest/download/daemoxcp-web-release.txt https://github.com/DaemoxCP/DaemoxCP-web/releases/latest/download/daemoxcp-web-release.txt.sig https://github.com/DaemoxCP/DaemoxCP-web/releases/latest/download/daemoxcp-web-update.sh
   ```

3. **Check the program that installs.** The number must be the one written for `daemoxcp-web-update.sh` in the [notes of the latest version](https://github.com/DaemoxCP/DaemoxCP-web/releases/latest):

   ```
   sha256 daemoxcp-web-update.sh
   ```

4. **Install.** The panel goes into `/home/panel`, and only if its signature is the project's:

   ```
   sh daemoxcp-web-update.sh install --source /root/panel-release
   ```

!note GitHub has no IPv6 addresses. On a server that has **only** IPv6 download the four files on your computer, copy them into `/root/panel-release`, and go on from point 3.

!note Every release is signed. This is the project's public key, the same for both panels: `MCowBQYDK2VwAyEAqyVRBNQWvAPJCBsgKh47187HhHlOu/x0nLzqeFv0WDA=`. It is also in [SECURITY.md](https://github.com/DaemoxCP/DaemoxCP-web/blob/main/SECURITY.md) on GitHub, with the way to check a release by yourself: if the two are not the same, do not install.

## 6. The menu {#menu}

```
cd /home/panel && java -jar daemoxcp-web.jar
```

@image web-terminal-menu | The menu of DaemoxCP Web in the terminal: the four steps of the installation in order, each with its state, then what is needed later

The first time it asks which language it should speak; **L** changes it whenever you like.

**The next step is already selected: press Enter**, one step after the other, until the panel is on. Arrows to move, the space bar to put a mark on or take it off, Tab to reach the buttons, Esc to go back without changing anything. Before something is deleted or installed again the menu asks, and the answer already selected is *No*.

1. **Time zone, clock and DNS.** It shows what the server has now, and changes only what you choose. The time zone is in a list: the area, then the city. The DNS is who tells the server the address of a name: the server itself (recommended), Cloudflare, Google, Quad9, your provider's or others. After a change it checks that names are found, and if they are not it puts back the DNS of before.
2. **The panel's name, certificate and administrator.** Choose *One question at a time*: the name `web1.example.net`, the certificate, the key, and you: a user name and, if you like, your email. The certificate and the key you paste. Each answer is checked at once: a name that is not in the DNS, a certificate for another name, a key that is not its own. Without Cloudflare the menu says that the name leads straight to the server: that is right, choose *Go on anyway*.
3. **Install the web server.** Nginx, PHP 8.4 in a jail of its own, fail2ban and MySQL 8.4, one after the other: some minutes. If your sites use no database, take the mark off MySQL: you can add it later.
4. **Turn on the panel.** First it says what its start changes on the server. Then it turns it on as a service of FreeBSD, now and every time the server starts, and shows the address and a **12-digit code** to sign in, valid for 15 minutes. If it expires, number 6 gives another.

Number 5, Kafka and Debezium, is only for those who know they need it.

If the connection drops halfway through an installation, the installation goes on: come back in, open the menu, and you find it there.

## 7. The first sign-in {#sign-in}

1. In the browser open `https://web1.example.net:2096`. Choose **Code from the server console** and type the code.
2. In **Account** register a passkey: your fingerprint, your face, the device's PIN or a hardware key. Better two, on two devices.
3. Try a restart, now that nobody uses the server yet: after a minute or two the panel answers again by itself.

   ```
   shutdown -r now
   ```

## 8. The panel only for you {#door}

**With Cloudflare**, a rule shows the panel only to your addresses: everyone else finds Cloudflare's block page. The panel writes it:

1. *Settings* › **Who can open this panel**: your address is there already, add the others you work from.
2. Copy the rule and paste it at Cloudflare, where the page says.
3. Press **Check from outside**: it says what someone who is not in the list finds.

**Without Cloudflare** you have already done it in step 3, with your provider's firewall. If the provider has none, everyone sees the sign-in page, but only whoever has the passkey or a code gets in.

!warn If your home address changes, you will be left out too. You update it in Cloudflare's list, or in your provider's firewall: you reach their pages from anywhere.

## 9. The first site {#site}

1. **With Cloudflare**, if you want the panel to write the DNS and ask for the certificates: *Cloudflare* page, add your account with an **API token**. The page says how to make it: *Edit zone DNS* template, permissions **Zone › DNS › Edit** and **Zone › Zone › Read**, only for your sites' domains.
2. **Virtual hosts** page: create the site with its name, its PHP version and its certificate. Everything is checked before anything is made.
3. You upload the site's files from the *File manager* page.

**Without Cloudflare** first make the site's **A** record, where you keep the DNS, and have its certificate ready.

## 10. Check everything {#check}

Number **7** of the menu, or this command, goes through everything from the beginning and changes nothing. For each thing that is not right it says why and what to do:

```
cd /home/panel && java -jar daemoxcp-web.jar --check --lang en
```

## If something is not right {#wrong}

| What you see | What to do |
|---|---|
| The panel does not open | run the check of step 10: it says at which point it stops |
| Cloudflare's error 521 or 522 | the panel is stopped, or your provider's firewall does not let Cloudflare in on 2096 |
| Cloudflare's error 525 or 526 | the certificate given to the panel is not for its name, or has expired: do step 2 of the menu again, then `service daemoxcp_web restart` |
| Cloudflare's block page, and it is you | the address written on that page is not in the list: add it. If it is IPv6 add your network, which ends in `::/64` |
| The code has expired, or you lost the passkey | on the server: `cd /home/panel && java -jar daemoxcp-web.jar --access-code` |
| Not even SSH answers any more | after too many wrong sign-ins your address is blocked on every port for an hour: enter from another connection, or from your provider's console |

Every detail, and the emergencies, are in the [complete guide on GitHub](https://github.com/DaemoxCP/DaemoxCP-web/blob/main/README.md).
