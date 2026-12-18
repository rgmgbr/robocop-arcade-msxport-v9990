"""Step bn2: the shooting bonus round (round 3) on the V9990: msx/far9.asm's rules with msx/v9k/v9bonus.asm's pictures.
What can be checked without an emulator (the rounds themselves: tools/v9k/bn2/bnrun.py against MAME's):

- the MSX2 half of msx/far9.asm is the released one, line by line;
- the rating's three texts are picked as the arcade's $1A806 does;
- a build without D4 holds no 3 key;
- the tune's speeds by TIME go where the engines read their own;
- the data stays within what the sprite table's code relies on (with a build tree: BUILD, else build/): the pieces' lines in
  the table's 8 bits, the targets' and the box's and the gun's sides, the entries of the fullest table;
- the round's sounds are in the effects' table, each whole within a bank's A000h-B7BFh with its 64 zeros."""
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
BON = BUILD / "v9k" / "bonus"
BASE = "13e62ac2"                               # main before bn1 and bn2


def code(text: str, env: dict) -> list:
    """The source's lines that an assembly with the symbols of env takes, without comments; an `if` on other symbols is
    kept, both halves of it."""
    out, stack = [], []
    for ln in text.splitlines():
        ln = re.sub(r"\s*;.*$", "", ln).rstrip()
        if not ln:
            continue
        m = re.match(r"\s*(if|else|endif)\b\s*(.*)", ln)
        if m and m.group(1) == "if":
            names = set(re.findall(r"[A-Za-z_]\w*", re.sub(r"\b[0-9][0-9A-Fa-f]*h\b", "", m.group(2))))
            stack.append(bool(eval(re.sub(r"(?<![=!<>])=(?!=)", "==", m.group(2)), {}, dict(env))) if names and names <= set(env) else None)
            if stack[-1] is not None or False in stack:
                continue
        elif m and stack:
            top = stack[-1]
            if m.group(1) == "else":
                stack[-1] = None if top is None else not top
            else:
                stack.pop()
            if top is not None or False in stack:
                continue
        if False not in stack:
            out.append(ln)
    return out


class SourceTests(unittest.TestCase):
    far9 = (ROOT / "msx" / "far9.asm").read_text()

    def test_the_filter(self):
        s = " if V9K\n a\n else\n b\n endif\n if V9K == 0\n c\n if D4_ON\n d\n endif\n endif\n if LAB == 9\n e\n else\n f\n endif\n g ; x\n"
        self.assertEqual([v.strip() for v in code(s, {"V9K": 1, "D4_ON": 0})], ["a", "if LAB == 9", "e", "else", "f", "endif", "g"])
        self.assertEqual([v.strip() for v in code(s, {"V9K": 0, "D4_ON": 0})], ["b", "c", "if LAB == 9", "e", "else", "f", "endif", "g"])

    def test_msx2_half_as_released(self):
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE}:msx/far9.asm"], capture_output=True, text=True)
        if r.returncode:
            self.skipTest(f"no commit {BASE} here")
        def bytes_of(src):                      # (a label alone or an equate makes no byte)
            return [ln for ln in code(src, {"V9K": 0}) if not re.match(r"\w+:\s*(equ\b.*)?$", ln)]
        self.assertEqual(bytes_of(self.far9), bytes_of(r.stdout))
        self.assertNotEqual(code(self.far9, {"V9K": 1}), code(r.stdout, {"V9K": 1}))

    def test_rating(self):
        """$1A806: 100h or more text 7, 50h or more text 8, else 9; RTX_BONUS + 2, + 4, + 6 in this order."""
        src = code(self.far9, {"V9K": 1})
        at = next(i for i, ln in enumerate(src) if ln.startswith("bn_over:"))
        part = " | ".join(v.strip() for v in src[at:at + 60])
        texts = re.findall(r"ld de,RTX_BONUS\+(\d)", part)
        self.assertEqual(texts, ["2", "4", "6"], part)
        self.assertLess(part.index("RTX_BONUS+4"), part.index("cp 050h"))
        self.assertLess(part.index("cp 050h"), part.index("RTX_BONUS+6"))

    def test_test_key(self):
        """The 3 key at START: only in a build with D4."""
        src = (ROOT / "msx" / "gameinit_far.asm").read_text()
        self.assertNotIn("fb_d4", "\n".join(code(src, {"V9K": 1, "D4_ON": 0})))
        self.assertIn("fb_d4", "\n".join(code(src, {"V9K": 1, "D4_ON": 1})))

    def test_tune_speed(self):
        """b9_tmp's table: a step a TIME, the last for every later one; its OPL4 word is the player's op_step."""
        v9, pl = ((ROOT / "msx" / f).read_text() for f in ("v9k/v9bonus.asm", "opl4/player.asm"))
        tab = [int(v) for v in re.search(r"^b9_tps:\s+db ([\d,]+)", v9, re.M).group(1).split(",")]
        self.assertEqual(len(tab), int(re.search(r"^B9_TPN:\s+equ (\d+)", v9, re.M).group(1)))
        self.assertTrue(all(0 < v < 256 for v in tab))
        self.assertEqual(re.search(r"^B9_OPS:\s+equ (\S+)", v9, re.M).group(1), re.search(r"^op_step:\s+equ (\S+)", pl, re.M).group(1))
        self.assertEqual("\n".join(code(self.far9, {"V9K": 1})).count("call b9_tmp"), 1)


def signed(v):
    return v - 256 if v > 127 else v


@unittest.skipUnless((BON / "v9bonus.json").exists() and (BON / "v9bt.bin").exists(), "no build tree with build/v9k/bonus")
class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e = json.loads((BON / "v9bonus.json").read_text())["eq"]
        cls.t = (BON / "v9bt.bin").read_bytes()

    def pieces(self, at):
        out = []
        while self.t[at] != 0x80:
            out.append((signed(self.t[at]), signed(self.t[at + 1])))
            at += 4
        return out

    def word(self, at):
        return self.t[at] | self.t[at + 1] << 8

    def lists(self):
        e = self.e
        poses = [[p for p in self.pieces_of(e["V9B_PO"] + 16 * k)] for k in range(120)]
        box = [self.pieces(e["V9B_LB"] + self.word(e["V9B_LB"] + 2 * f)) for f in range(7)]
        edge = [self.pieces(e["V9B_LB"] + self.word(e["V9B_LE"] + 8 * f + 4)) if self.t[e["V9B_LE"] + 8 * f] else [] for f in range(7)]
        return poses, box, edge, [self.pieces(e["V9B_GI"]), self.pieces(e["V9B_GF"])]

    def pieces_of(self, at):
        return [(signed(self.t[at + 4 * i]), signed(self.t[at + 4 * i + 1])) for i in range(4) if self.t[at + 4 * i] != 0x80]

    def test_sides(self):
        poses, box, edge, gun = self.lists()
        dx = [x for p in poses for _, x in p]
        self.assertTrue(min(dx) >= -10 and max(dx) <= 7, (min(dx), max(dx)))       # (ob6b: 10 <= x < 249 needs no sides)
        dx = [x for p in box + edge + gun for _, x in p]
        self.assertTrue(min(dx) >= -49 and max(dx) <= 47, (min(dx), max(dx)))      # (ob_c: 49 <= x < 209)

    def test_lines(self):
        """A piece's line, y + dy, goes into 8 bits: right from -45 (shown as 211: below the picture) to 239. The crosshair's
        y is 40-208 and the gun's 208; the targets' lines in the rounds played are bnrun.py's (and tests/test_bn1.py's)."""
        poses, box, edge, gun = self.lists()
        for f, (p, q) in enumerate(zip(box, edge)):
            for dy, _ in p:
                self.assertTrue(40 + dy >= -45 and 208 + dy <= 239, (f, dy))
            ks = [k for k in self.t[self.e["V9B_LE"] + 8 * f:][:2] if k]
            for dy, _ in q:                     # (ob_e: only the edges whose line is 0-15 or 200-215)
                for k in ks:
                    for y in [v + s * 8 * k for v in range(40, 209) for s in (-1, 1)]:
                        if 0 <= y - 25 < 16 or 0 <= y - 225 < 16:
                            self.assertTrue(-45 <= y + dy <= 239, (f, k, y, dy))
        for dy, _ in gun[0] + gun[1]:
            self.assertTrue(0 <= 208 + dy < 240)

    def test_table(self):
        """The fullest table there can be, and its hidden entries, within the 125 of a page."""
        poses, box, edge, gun = self.lists()
        nt = int(re.search(r"^NT:\s+equ\s+(\d+)", (ROOT / "msx" / "far9.asm").read_text(), re.M).group(1))
        most = 12 + max(len(a) + 4 * len(b) for a, b in zip(box, edge)) + max(map(len, gun)) + nt * max(map(len, poses))
        self.assertLessEqual(most, 125)

    def test_sounds(self):
        inc, old = BON / "sfx_tabv.inc", BUILD / "conv" / "sfx_tab.inc"
        if not inc.exists() or not old.exists():
            self.skipTest("no sfx_tabv.inc (make v9inc)")
        a, b = old.read_text().splitlines(), inc.read_text().splitlines()
        i = a.index("sfx_tab:") + 1
        self.assertEqual(len(a), len(b))
        self.assertEqual([k - i for k in range(1, len(a)) if a[k] != b[k]], [0x02, 0x0C, 0x23, 0x2B])
        row = lambda ln: ln.split(";")[0].split("db", 1)[1].strip().split(",")  # noqa: E731
        gun, shot = row(b[i + 0x02]), row(a[i + 0x0F])
        self.assertEqual(gun, shot[:6] + ["0", "15"])
        bins = {"V9F1": BON / "bnf1.bin", "V9F2": BON / "bnf2.bin"}
        for cmd in (0x0C, 0x23, 0x2B):
            r = b[i + cmd].split(";")[0].split("db", 1)[1].strip()
            name, off = re.search(r"\((V9F\d)_AT\+(\d+)\)&255", r).groups()
            n = int(row(b[i + cmd])[3]) + 256 * int(row(b[i + cmd])[4])
            data, off = bins[name].read_bytes(), int(off)
            at = 8192 - len(data) + off
            self.assertIn(f"({name}_AT+{off + 8192})/256", r)
            self.assertLessEqual(at + n, 6080, f"${cmd:02X} past B7C0h")
            self.assertFalse(any(data[off + n - 64:off + n]), f"${cmd:02X}: no zeros at its end")
            self.assertTrue(any(data[off:off + 64]))
            self.assertFalse(any(data[6080 - 8192:]), f"{name}: bytes past B7C0h")


if __name__ == "__main__":
    unittest.main()
