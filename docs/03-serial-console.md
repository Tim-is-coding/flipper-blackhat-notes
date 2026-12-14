# 3. Serial console on J5

## Basics

| | |
|---|---|
| Chip | CH340 (USB `1a86:7523`), no driver needed on current macOS |
| Device | `/dev/cu.usbserial-10` (the suffix depends on the USB port) |
| Settings | 115200 8N1 |
| Login | auto-login to `root@bh:~#` |

`picocom` blocked in my setup, so I used small pyserial scripts instead
(now consolidated in [`tools/bhserial.py`](../tools/bhserial.py)).

## Problem: the line is noisy

Once the board was up, the console worked, but it was unreliable:

1. **Garbage blocks.** Runs of non-printable bytes appear between normal output, both while idle
   and around command output.
2. **Inserted bytes in what I send.** A command sent in one write arrived with extra characters.
   The board echoed

   ```
   echo __M1__; un ame -sr; grep PRETTY /etc/os-release; echo __M2_
   ```

   for the input `echo __M1__; uname -sr; grep PRETTY /etc/os-release; echo __M2__`: a space was
   inserted into `uname` and the end of the line was cut off.
3. **Bash history expansion triggered by noise.** One garbled line ended up containing a `!`, and
   bash answered `-bash: !…: event not found`.

What I ruled out or tried:

- Baud rate: 115200 is correct. Plain text and the prompt come through fine between the noise.
- The Blackhat app on the Flipper was not running, so it was not sharing the UART.
- Sending byte by byte with a short delay (4–5 ms per byte) made the echo correct much more often,
  but not always.

Root cause is still open. Candidates I have not been able to check yet: a ground or power issue
(see the brownout in [02-power.md](02-power.md)), a cable that is too long, or a second process
writing to the console UART on the board.

## Workaround that worked

The tool in [`tools/bhserial.py`](../tools/bhserial.py) does three things:

1. **Paced writes:** one byte at a time, about 5 ms apart.
2. **Echo check with retry:** after sending, it reads back and checks that the exact command
   appears in the echo. If not, it sends Ctrl-C and tries again (up to N times).
3. **Output cleanup:** it strips CSI sequences (`ESC [ … X`) and OSC sequences (`ESC ] … BEL/ST`).
   The OSC part matters because the image's shell emits systemd `OSC 3008` context markers
   (`]3008;start=…;type=command;…;hostname=bh;…`) around every command. They contain the machine ID
   and boot ID, which you don't want in logs you paste somewhere.

With this in place, a longer `nmcli device wifi connect …` command arrived intact and the board
joined the network. From then on I moved to SSH and only use the console as a fallback.

To read values reliably despite the noise, I also query the same thing several times and take the
majority answer. For example, the board's IP address came back identical in 8 of 8 reads, and the
connection state as `connected` in 7 of 8.

## Side note: USB hub dropout

During the session the serial device disappeared, although J5 was still plugged in. It turned out
that **every** device on that USB hub (card reader, USB Ethernet, CH340) had dropped off the Mac at
the same time. The board kept running and stayed reachable over Wi-Fi. If `/dev/cu.usbserial-*`
vanishes, check the hub or dock before blaming the board.
