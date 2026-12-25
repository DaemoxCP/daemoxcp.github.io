title: Install FreeBSD 15.2 on your server, step by step
description: How to put FreeBSD 15.2 on a web or mail server: which file to download, every screen of the installer with the answer to give, and the first sign-in with an SSH key.
name: FreeBSD 15.2 on your server

# Install FreeBSD 15.2 on your server

> You get the server from the provider you like. Some give FreeBSD ready to use; if yours does not, here is how to install it: every screen, with the answer to give.

The screens below come from a real installation of FreeBSD 15.2, made on a virtual machine in UTM to write this guide. Does your server already have FreeBSD 15.1 or later, on ZFS, and nothing else installed? Then you do not need this page: go to the guide of [DaemoxCP Web](page:install-web) or of [DaemoxCP Mail](page:install-mail).

## What you need {#needs}

| What | How much |
|---|---|
| The version of FreeBSD | **15.2-RELEASE**, the latest, out on 15 December 2026. DaemoxCP wants 15.1 or a later one, and only "RELEASE" versions |
| A server | physical or virtual, amd64 (Intel or AMD) or arm64. A real server needs a public address; to try it, a virtual machine on your computer is enough |
| Memory | at least 2 GB for DaemoxCP Web, 4 GB for DaemoxCP Mail |
| Disk | 20 GB to begin with, plus your sites or your mail |
| Your computer | Mac, Linux or Windows, with the `ssh` program, which all three already have |

One server is enough for the panel you want. Only if you want both do you need two, virtual ones included: DaemoxCP Web and DaemoxCP Mail do not live on the same machine.

!note Hetzner, UTM and Cloudflare appear in these pages because DaemoxCP is tested on virtual machines in [UTM](https://mac.getutm.app), which is open source, and its author runs it on servers at Hetzner behind Cloudflare. **You need none of them**: any provider, any virtual machine and any DNS service is fine.

## 1. Get the installer {#get}

If your provider already has FreeBSD among the systems to choose, or has the ISO files in its list, you download nothing: go to [step 2](#start).

| The processor | The file | Where |
|---|---|---|
| Intel or AMD | `FreeBSD-15.2-RELEASE-amd64-disc1.iso` | [download.freebsd.org, amd64](https://download.freebsd.org/releases/amd64/amd64/ISO-IMAGES/15.2/) |
| 64-bit ARM, Macs with Apple Silicon included | `FreeBSD-15.2-RELEASE-arm64-aarch64-disc1.iso` | [download.freebsd.org, arm64](https://download.freebsd.org/releases/arm64/aarch64/ISO-IMAGES/15.2/) |

- **For a USB stick** take, from the same page, the file that ends in `memstick.img`.
- **At Hetzner Cloud** you download nothing: you choose the file from their list, in step 2.

When the file has arrived, check that it is whole. The number you get must be the one written next to your file's name, on the same page, inside the file that begins with `CHECKSUM.SHA256-FreeBSD`. On Mac and Linux:

```
shasum -a 256 FreeBSD-15.2-RELEASE-*-disc1.iso
```

On Windows, with your file's name:

```
certutil -hashfile FreeBSD-15.2-RELEASE-amd64-disc1.iso SHA256
```

## 2. Start the machine from the installer {#start}

**This is the step that changes from one provider to another**: each has its own pages and its own names. From step 3 on, instead, the screens are the same everywhere. Read only your case.

### At your provider {#other}

Look at what it offers, in its pages or in its own guide:

- **It has FreeBSD among the systems to choose.** Create the server with 15.1 or a later one. Then sign in and check with `freebsd-version`, which says the version, and with `zpool list`, which on ZFS shows the disk. If both are right, you are done: go on to your panel's guide. If `zpool list` answers `no pools available`, the server is not on ZFS: it has to be installed again, in one of the ways below.
- **It lets you mount an ISO file.** Choose the one of step 1 from its list, or upload it, then restart the server and open its console: step 3 begins there.
- **Neither.** Ask their support how FreeBSD is installed there. If it cannot be done, you need another provider.

### An example: Hetzner Cloud {#hetzner}

1. Create a server with any system: it will be erased. Note whether the type you choose is **x86** (amd64) or **Arm64**.
2. In the server's menu open **ISO Images** and mount the newest FreeBSD 15 of the list, for the same kind of processor. If 15.2 is not there, 15.1 is fine: you move to 15.2 later, from the panel's *Updates* page.
3. Restart the server and open its console, with the button at the top right of the server's page.

If the list has no FreeBSD 15, ask their support to add it, with the link to the file of step 1.

### A computer of yours {#own}

Write `memstick.img` on a USB stick and start the computer from it.

### To try it: a virtual machine with UTM, on a Mac {#utm}

1. Open UTM and create a new virtual machine, with the **+** button.
2. Choose **Virtualize**, then **Other** as the operating system.
3. To boot, choose the **ISO image** and, with **Browse…**, the file of step 1.
4. **Hardware**: 4096 MB of memory. Leave the cores as they are.
5. **Storage**: 64 GB. On the Mac the disk takes only what is really used.
6. If it asks for a **Shared Directory**, leave it empty. At the end **Save**.
7. Start the machine.

With the shared network, the one UTM proposes, only your Mac can reach the machine: right for trying, not for a real server.

## 3. The installer, screen by screen {#installer}

The installer speaks English. You move like this: **arrows** to choose a line, **Tab** to go to the buttons at the bottom, **Space** to put or take a tick, **Enter** to confirm.

1. **The boot menu.** Touch nothing: it starts by itself after a few seconds.

2. **Welcome.** Choose **Install**.

3. **Keymap Selection**, the keyboard. Go down to yours, for example *United Kingdom*, and press Enter; then go back to the first line, `>>> Continue with … keymap`, and press Enter. With a US keyboard, just the first line.

4. **Set Hostname**, the server's name. For a mail server the mail name, for example `mail.example.com`; for a web server a name of yours, for example `web1.example.net`.

5. **Select Installation Type.** Choose **Distribution Sets**.

   @screen installation-type | The window Select Installation Type, with Distribution Sets selected

   !warn **This is the most important choice of all.** With some files *Packages* is already selected: move with Tab before you press Enter. With *Packages* DaemoxCP works, but FreeBSD's updates would be yours to install.

6. **Distribution Select.** Leave the ticks as they are: Enter.

   @screen components | The list of components, with kernel-dbg and lib32 already chosen

7. **Network.** Choose the network card and **Auto**. With some files this screen comes here, with others after the password: the answer is the same.

   @screen network | The choice of the network card, with Auto selected

8. **Partitioning.** Choose **Auto (ZFS)**. DaemoxCP uses ZFS to go back from an update.

   @screen partitioning | The window Partitioning, with Auto (ZFS) selected

9. **ZFS Configuration.** Leave everything as it is: `>>> Install`, Enter.

   @screen zfs | The options of ZFS, with the Install line selected

10. **Select Virtual Device type.** With one disk: **stripe**, Enter. With two equal disks *mirror* keeps each a copy of the other.

11. **The disk.** Press **Space** to put the tick on the disk, then Enter. Without the tick you cannot go on.

    @screen disk | The list of disks, with the tick on the chosen one

12. **Last Chance!** Everything on that disk is **erased**. If it is the right disk: Tab to **YES**, then Enter.

    @screen last-chance | The last question before the disk is erased, with YES selected

13. **Mirror Selection.** It appears only if the files must be downloaded: the first line, *Main Site*, is fine. Then the installer downloads, checks and copies the system: a few minutes.

14. **Set root password.** Root's password, written twice: Tab takes you to the second line, and from there to **OK**. While you type you see nothing, or asterisks. Make it long, of letters and digits only: in a provider's console the symbols may be on other keys. Keep it in your password manager.

    @screen root-password | The window of root's password, with its two lines

15. **Time Zone Selector.** The region, then the country: for the United Kingdom *Europe*, then *United Kingdom*, and confirm.

16. **Time & Date.** Two windows, the date and the time: **Skip** to both. DaemoxCP's menu sets the clock right.

17. **The services to start.** Leave **sshd** ticked, and the rest as it is: Enter.

    @screen services | The list of services, with sshd and dumpdev already chosen

18. **System Hardening.** Leave everything empty: Enter. DaemoxCP is tested this way.

19. **Firmware.** It goes on by itself; if it waits, Enter.

20. **Add User Accounts.** Answer **Yes**: it is the user you will enter the server with. The questions come one at a time:

    | Question | Answer |
    |---|---|
    | Username | a name of yours in lowercase, for example `anna` |
    | Full name, Uid, Login group | just Enter |
    | Invite … into other groups? | `wheel`: the group of those who may become root |
    | Login class, Shell, Home directory, the two questions after | just Enter |
    | Use password-based authentication? | Enter (yes) |
    | Use an empty password? | Enter (no) |
    | Use a random password? | Enter (no), then write this user's password twice |
    | Lock out the account after creation? | Enter (no) |
    | OK? | `yes` |
    | Add another user? | Enter (no) |

21. **Final Configuration.** **Finish**, Enter.

22. **Manual Configuration.** **No**.

23. **Complete.** Choose **Shutdown**: the machine turns off. Now take the installer away, or it starts again from the beginning: in UTM clear the machine's CD/DVD drive, at Hetzner unmount the ISO from *ISO Images*, elsewhere take the USB stick out. Then turn it on again.

!note **Two more questions**, only if the disk already held a FreeBSD: if it says that the name `zroot` is already taken, press Enter; if it says that "FreeBSD" boot entries already exist, answer **Yes**.

## 4. Enter with your key {#ssh}

In the examples the server is `203.0.113.10` and the user is `anna`: put yours.

First of all, if your provider has a firewall, let port 22 in **only from your address**: nobody else can then even try.

1. **The server's address.** A provider shows it on its page. In UTM sign in, in the machine's window, with your user and its password, and write:

   ```
   ifconfig | grep "inet "
   ```

   It is the one that does not begin with `127`.

2. **Your key.** On your computer, only if you do not have one already:

   ```
   ssh-keygen -t ed25519
   ```

3. **Put it on the server.** It asks for the user's password, for the last time. From Mac and Linux:

   ```
   ssh-copy-id anna@203.0.113.10
   ```

   From Windows, in PowerShell:

   ```
   Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub | ssh anna@203.0.113.10 "mkdir -p .ssh && cat >> .ssh/authorized_keys"
   ```

4. **Enter.** Now it no longer asks for the server's password:

   ```
   ssh anna@203.0.113.10
   ```

5. **Become root**, with root's password. The command line now ends with `#`:

   ```
   su -
   ```

6. **Turn passwords off in SSH**, so that only the key opens it. As root:

   ```
   echo 'KbdInteractiveAuthentication no' >> /etc/ssh/sshd_config
   ```

   ```
   sshd -t && service sshd reload
   ```

   Keep this window open, and try to enter from another one with the command of point 4. If it works, you are done.

Root never enters directly from outside: it is how FreeBSD comes, and the safest way. You enter with your user, then `su -`. Every command in the panels' guides is given as root, this way.

## 5. Check {#check}

As root:

```
freebsd-version -ku
```

```
bectl list
```

```
ping -c 2 freebsd.org
```

The first says `15.2-RELEASE` twice, the second shows a line `default` with `NR`, and the third gets two answers. If `bectl` gives an error the system is not on ZFS: install again, with point 8.

## IPv6 at Hetzner Cloud {#ipv6}

Optional. The IPv4 address comes by itself; the IPv6 one does not. As root, with your address in place of the example (Hetzner gives you a network that ends in `::/64`: use it with `::1` at the end):

```
sysrc ifconfig_vtnet0_ipv6="inet6 2001:db8:1:2::1 prefixlen 64"
```

```
sysrc ipv6_defaultrouter="fe80::1%vtnet0"
```

Then restart, `shutdown -r now`, and try:

```
ping6 -c 2 freebsd.org
```

## Now the panel {#next}

The server is ready. Choose what it must do:

- **Sites**: [install DaemoxCP Web, step by step](page:install-web)
- **Mail**: [install DaemoxCP Mail, step by step](page:install-mail)
