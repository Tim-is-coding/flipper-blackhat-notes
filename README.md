# flipper-blackhat-notes

[![tests](https://github.com/Tim-is-coding/flipper-blackhat-notes/actions/workflows/tests.yml/badge.svg)](https://github.com/Tim-is-coding/flipper-blackhat-notes/actions/workflows/tests.yml)

Field notes and small tools from bringing up a **Flipper Blackhat R2** (Allwinner A33 add-on board
for the Flipper Zero) with **BlackhatOS v1.6** (Armbian, kali-rolling) from a macOS host.

The goal is a reproducible, documented home lab for learning wireless security on my own devices
and my own network. These notes cover what the official docs did not, and the problems I ran into
along the way.

> **Scope:** Everything here was done on hardware I own, on my own network. Nothing in this repo
> targets third-party networks or devices. Using Wi-Fi attack tooling against networks you do not
> own or have written permission to test is illegal in most countries (in Germany: §§ 202a ff. StGB).

## Hardware and software

| Part | Details |
|---|---|
| Flipper Zero | Momentum firmware, Blackhat app v0.8 (Apps → GPIO → Blackhat) |
| Flipper Blackhat R2 | Allwinner A33, J5 = USB-C serial console (CH340, `1a86:7523`), J2 = USB for a Wi-Fi dongle |
| OS | BlackhatOS v1.6, `Armbian-unofficial_26.11.0-trunk_Flipper-blackhat_kali-rolling_edge_7.1.13.img`, from [o7-machinehum/flipper-blackhat-os](https://github.com/o7-machinehum/flipper-blackhat-os) releases |
| SD card | SanDisk Extreme 128 GB (the card the board's developer recommends) |
| Host | macOS, Python 3.12 + pyserial 3.5 |

## Status

| Step | State |
|---|---|
| Flash image to SD, verify partitions | done |
| Boot, root shell on the serial console | done |
| Onboard Wi-Fi (`wlan0`, 2.4 GHz) connected via `nmcli` | done |
| SSH reachable from the host (port 22 open) | done, key-based login pending |
| Root password changed, auto-login on the console disabled | open |
| Serial console noise: root cause | open, see [docs/03-serial-console.md](docs/03-serial-console.md) |

## Notes

1. [Flashing the image on macOS](docs/01-flashing.md)
2. [Power: what feeds the A33, and the brownout I hit](docs/02-power.md)
3. [Serial console on J5: noise, byte insertions, and a workaround](docs/03-serial-console.md)
4. [Wi-Fi, SSH and first hardening steps](docs/04-wifi-ssh-hardening.md)

## Tools

[`tools/bhserial.py`](tools/bhserial.py) is a small pyserial helper for a noisy console. It sends
commands byte by byte with pacing, checks that the echo matches, retries, and strips the
terminal escape sequences (including systemd's `OSC 3008` shell markers) from the output.
It consolidates the throwaway scripts I used during bring-up. This consolidated version has not
been run against the board yet.

```bash
python3 tools/bhserial.py capture --seconds 15
python3 tools/bhserial.py run 'uname -sr; nmcli -t dev status'
```

Tests for the output filtering run without hardware:

```bash
python3 -m unittest discover -s tests
```

## Disclaimer

Personal project. Not affiliated with Flipper Devices or with the Flipper Blackhat project.

## License

MIT, see [LICENSE](LICENSE).
