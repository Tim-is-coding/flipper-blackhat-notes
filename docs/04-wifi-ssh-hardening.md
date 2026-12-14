# 4. Wi-Fi, SSH and first hardening steps

## Wi-Fi

The onboard `wlan0` only does **2.4 GHz**. A 5 GHz-only hotspot will not show up.

```bash
nmcli device wifi list ifname wlan0
nmcli device wifi connect "<SSID>" password "<PASSWORD>" ifname wlan0
nmcli -t -f GENERAL.STATE dev show wlan0
hostname -I
```

Alternative from the docs: put a `blackhat.conf` on the FAT boot partition of the SD card and run
`bh wifi connect wlan0`. I used `nmcli` over the serial console (see the workaround in
[03-serial-console.md](03-serial-console.md)).

Check from the host:

```bash
ping -c 2 <board-ip>
nc -z -G 3 <board-ip> 22 && echo "ssh open"
```

## What I noticed from a security point of view

As soon as the board joined my network:

- **sshd was already listening on port 22.** I did not enable it.
- The **serial console auto-logs in as root** without a password.
- I don't know the root password of the image. If the image ships with a default password that is
  the same for everyone, anyone on the same network can log in over SSH.

For a device that is meant to be carried around and joined to networks, that is an
attack surface worth closing before anything else.

## Hardening checklist

Done over the console or SSH, on the board:

```bash
# 1. Own SSH key, then key-only login
mkdir -p /root/.ssh && chmod 700 /root/.ssh
printf '%s\n' '<your ed25519 public key>' > /root/.ssh/authorized_keys
chmod 600 /root/.ssh/authorized_keys

# 2. Set a strong root password
passwd

# 3. Disable password login over SSH
sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config
sed -i 's/^#\?PermitRootLogin.*/PermitRootLogin prohibit-password/' /etc/ssh/sshd_config
systemctl restart ssh

# 4. Check what else is listening
ss -tulpn
```

Copying the key over a noisy console is error-prone. Check the result with
`sha256sum /root/.ssh/authorized_keys` and compare it to the hash of the local `.pub` file.

Status: steps 1–4 are still open on my board. The console dropped out (USB hub, see
[03-serial-console.md](03-serial-console.md)) before the key was written. I'll update this page
once they're done.

## Open questions

- Does BlackhatOS v1.6 ship with a fixed default root password? If so, it should be documented,
  or better, forced to change on first boot.
- Should sshd be enabled by default on an image intended for wireless security testing?
