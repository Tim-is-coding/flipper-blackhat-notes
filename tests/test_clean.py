import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from bhserial import MARK_END, MARK_START, clean, extract  # noqa: E402

# Synthetic sample modeled on what the BlackhatOS v1.6 console sent: bracketed-paste CSI,
# systemd OSC 3008 markers terminated with ST, and a burst of line noise. IDs are dummies.
SAMPLE = (
    b"\x1b[?2004l\x1b]3008;start=00000000-0000-0000-0000-000000000000;type=command;"
    b"machineid=0123456789abcdef;user=root;hostname=bh;pid=1316;cwd=/root\x1b\\"
    b"\x9a\xfe\x00\x13Linux 7.1.13-edge-sunxi\r\n"
    b"\x1b]3008;end=00000000-0000-0000-0000-000000000000;exit=success\x1b\\"
    b"\x1b[?2004hroot@bh:~# "
)


class CleanTest(unittest.TestCase):
    def test_strips_osc_3008_and_ids(self):
        out = clean(SAMPLE)
        self.assertNotIn("3008", out)
        self.assertNotIn("machineid", out)
        self.assertNotIn("\x1b", out)

    def test_keeps_text_and_prompt(self):
        out = clean(SAMPLE)
        self.assertIn("Linux 7.1.13-edge-sunxi", out)
        self.assertIn("root@bh:~# ", out)

    def test_removes_noise_bytes(self):
        out = clean(b"ab\x00\x13\xfe\xffcd\r\n")
        self.assertEqual(out, "abcd\n")

    def test_osc_with_bel_terminator(self):
        self.assertEqual(clean(b"x\x1b]0;title\x07y"), "xy")


class ExtractTest(unittest.TestCase):
    def test_ignores_echoed_command(self):
        text = (
            f"root@bh:~# echo {MARK_START}; uname -sr; echo {MARK_END}\n"
            f"{MARK_START}\n"
            "Linux 7.1.13-edge-sunxi\n"
            f"{MARK_END}\n"
            "root@bh:~# "
        )
        self.assertEqual(extract(text), "Linux 7.1.13-edge-sunxi")

    def test_multiline_output(self):
        text = f"{MARK_START}\nline1\nline2\n{MARK_END}\n"
        self.assertEqual(extract(text), "line1\nline2")

    def test_missing_end_marker(self):
        self.assertIsNone(extract(f"{MARK_START}\npartial"))


if __name__ == "__main__":
    unittest.main()
