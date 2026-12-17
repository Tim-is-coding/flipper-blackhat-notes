#!/usr/bin/env python3
"""Helper for a noisy serial console (Flipper Blackhat R2, J5 / CH340).

Commands:
  capture  Read raw console output for N seconds.
  run      Send a command byte by byte, check the echo, retry, print cleaned output.
  poll     Run the same command several times and print the most common answer.

Needs pyserial (pip install pyserial).
"""

from __future__ import annotations

import argparse
import collections
import re
import sys
import time

DEFAULT_PORT = "/dev/cu.usbserial-10"
BAUD = 115200

# OSC: ESC ] ... terminated by BEL or ST (ESC \). Covers systemd's OSC 3008 context markers.
_OSC = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
# CSI: ESC [ params final-byte, e.g. colors, bracketed paste ESC[?2004h
_CSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
# Anything that is not printable text after decoding
_JUNK = re.compile(r"[^\x09\x0a\x20-\x7e -￿]|�")

MARK_START = "__BH_START__"
MARK_END = "__BH_END__"


def clean(raw: bytes) -> str:
    """Decode console bytes and strip escape sequences, carriage returns and junk."""
    text = raw.decode("utf-8", "replace")
    text = _OSC.sub("", text)
    text = _CSI.sub("", text)
    text = text.replace("\r", "")
    return _JUNK.sub("", text)


def extract(text: str) -> str | None:
    """Return the command output between the markers, ignoring the echoed command line.

    The echo contains the markers too ("echo __BH_START__; ..."), so the real output is the part
    after a line that consists of the start marker alone.
    """
    m = re.search(rf"(?m)^{MARK_START}\n(.*?)^{MARK_END}$", text, re.DOTALL)
    return m.group(1).rstrip("\n") if m else None


def _open(port: str):
    import serial  # imported here so clean()/extract() can be tested without pyserial

    return serial.Serial(port, BAUD, timeout=0.2)


def _read_for(s, seconds: float, stop: str | None = None) -> bytes:
    buf = b""
    end = time.time() + seconds
    while time.time() < end:
        chunk = s.read(4096)
        if chunk:
            buf += chunk
            if stop and clean(buf).count(stop) >= 2:
                break
    return buf


def _drain(s) -> None:
    s.reset_input_buffer()
    _read_for(s, 0.4)


def _send_paced(s, line: str, delay: float) -> None:
    for b in line.encode():
        s.write(bytes([b]))
        s.flush()
        time.sleep(delay)


def run(s, cmd: str, settle: float = 3.0, attempts: int = 5, delay: float = 0.005) -> str | None:
    """Send cmd wrapped in markers; retry until the echo matches and markers come back."""
    line = f"echo {MARK_START}; {cmd}; echo {MARK_END}"
    for _ in range(attempts):
        _drain(s)
        _send_paced(s, line + "\n", delay)
        text = clean(_read_for(s, settle, stop=MARK_END))
        if line in text:
            out = extract(text)
            if out is not None:
                return out
        s.write(b"\x03")  # Ctrl-C: drop a garbled line before retrying
        s.flush()
        time.sleep(0.3)
    return None


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--port", default=DEFAULT_PORT)
    sub = p.add_subparsers(dest="mode", required=True)

    c = sub.add_parser("capture")
    c.add_argument("--seconds", type=float, default=15)
    c.add_argument("--raw", action="store_true", help="do not strip escape sequences")

    r = sub.add_parser("run")
    r.add_argument("cmd")
    r.add_argument("--settle", type=float, default=3.0)
    r.add_argument("--attempts", type=int, default=5)

    q = sub.add_parser("poll")
    q.add_argument("cmd")
    q.add_argument("--times", type=int, default=8)

    a = p.parse_args(argv)
    s = _open(a.port)
    try:
        if a.mode == "capture":
            data = _read_for(s, a.seconds)
            if not data:
                print("[no bytes received - is D1 on? see docs/02-power.md]", file=sys.stderr)
                return 1
            if a.raw:
                sys.stdout.buffer.write(data)
            else:
                print(clean(data))
            return 0

        if a.mode == "run":
            out = run(s, a.cmd, settle=a.settle, attempts=a.attempts)
            if out is None:
                print(f"[no clean echo after {a.attempts} attempts]", file=sys.stderr)
                return 2
            print(out)
            return 0

        answers = collections.Counter()
        for _ in range(a.times):
            out = run(s, a.cmd, attempts=2)
            if out is not None:
                answers[out.strip()] += 1
        if not answers:
            print("[no clean answer]", file=sys.stderr)
            return 2
        best, n = answers.most_common(1)[0]
        print(best)
        print(f"[{n}/{a.times} identical answers]", file=sys.stderr)
        return 0
    finally:
        s.close()


if __name__ == "__main__":
    sys.exit(main())
