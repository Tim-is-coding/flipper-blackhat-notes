# 2. Power

## What feeds what

- The **A33 / Linux side** is powered by the Flipper through the GPIO header. On the Flipper:
  **GPIO → 5V on GPIO → ON**.
- **J5** (USB-C on the narrow tab) only powers the CH340 USB-serial chip. Plugging J5 into the Mac
  makes `/dev/cu.usbserial-*` appear, but it does **not** boot the board.
- **LED D1** next to the A33 is a rough power indicator. D1 off means the A33 has no power.

This tripped me up at first: the serial port showed up, but nothing came out of it at any baud
rate. The A33 simply wasn't on.

## Brownout with a Wi-Fi dongle on J2

With a USB Wi-Fi dongle in J2 and the Flipper running on its battery, D1 stayed off and the board
did not boot. What fixed it:

1. Connect the Flipper itself to USB power.
2. Remove the Wi-Fi dongle from J2 for the first boot.

After that D1 lit up and the board booted to a root shell. I have not measured the current draw.
My guess is that the battery-backed 5V rail can't supply the A33 plus a dongle during boot, but I
haven't confirmed this.

## Checklist when nothing comes out of the console

1. Is D1 on? If not: 5V on GPIO enabled? Flipper on USB power? Dongle removed?
2. Does `/dev/cu.usbserial-*` exist? If not: cable or hub problem (see the USB hub note in
   [03-serial-console.md](03-serial-console.md)).
3. Only then think about baud rates. The console runs at 115200.
