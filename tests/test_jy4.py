"""Map 4's picture on the V9990 (step jy4): the rules its own code must keep where no emulator shows a fault.

The write mask (docs/V9990_PLAN.md, YM2; the V9990's application manual, p. 53): in P1 a command's mask is the low byte for a
destination in layer A's half of the memory (x 0-255) and the high byte for one in layer B's (x 512-767). openMSX looks only at
the destination's own byte, so a copy from layer B's store into the sprites' slots with FF00h, or into layer B with 00FFh, is
right there and draws nothing on the real chip. Here: every place of map 4's files that sends a command is known, with the mask
it writes; a new one fails until it is looked at and written down. tools/v9k/jy4/wmtrace.tcl checks the commands of a run."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V9 = ROOT / "msx" / "v9k"
FILES = ("v9map4.asm", "v9r4.asm", "v9pic4.asm", "v9hud4.asm", "v9hud4q.asm", "v9shut4.asm", "v9load4.asm", "v9mach4.asm", "v9boss4.asm")
# (file, label): where the command's mask comes from. m4_cut: CMDB's, the round's set-up writes it once (R4_WM); r4_names: its own
# block; the three of v9shut4.asm: S4_CB's, written by s4_spr (the slots) and by s4_go (by the destination's half) before them;
# m7_cmd: jy7's blocks, each with its own
SENDERS = {("v9map4.asm", "r4_names"), ("v9r4.asm", "m4_cut"), ("v9shut4.asm", "s4wc3"), ("v9shut4.asm", "s4t8"),
           ("v9shut4.asm", "s4g1"), ("v9boss4.asm", "m7_cmd")}
# who may write a block's mask word
MASKS = {("v9map4.asm", "CMDB+14"): 1, ("v9shut4.asm", "S4_CB+14"): 2}


def code(name):
    """a source file's lines: (line number, the last label, the code without its comment, one space between words)"""
    lab, out = "", []
    for n, ln in enumerate((V9 / name).read_text().splitlines(), 1):
        ln = ln.split(";")[0]
        m = re.match(r"^([A-Za-z_]\w*):(?!\s*equ)", ln)
        if m:
            lab, ln = m.group(1), ln[m.end():]
        c = " ".join(ln.split())
        if c:
            out.append((n, lab, c))
    return out


class WriteMask(unittest.TestCase):
    def test_the_masks_value(self):
        self.assertRegex((V9 / "v9ram4.inc").read_text(), r"(?m)^R4_WM:\s+equ 00FFh\b")

    def test_every_sender_is_known(self):
        got = set()
        for f in FILES:
            rows = code(f)
            for i, (n, lab, c) in enumerate(rows):
                if c == "ld a,32" and any(x[2].startswith(("out (V9_SEL),a", "call m7cm1")) for x in rows[i + 1:i + 4]):
                    got.add((f, lab))
        self.assertEqual(got - SENDERS, set(), "a new V9990 command in map 4's files: its write mask is R4_WM (00FFh) for a "
                         "destination in layer A's half (the sprites' slots too), FF00h in layer B's; then add it to SENDERS")
        self.assertEqual({x for x in SENDERS if x[0] != "v9boss4.asm"} - got, set())

    def test_the_blocks_masks_are_written_where_they_should(self):
        got = {}
        for f in FILES:
            for n, lab, c in code(f):
                m = re.match(r"ld \(((?:CMDB|S4_CB|RTXRAM)\s*\+\s*1[45])\),", c)
                if m:
                    k = (f, m.group(1).replace(" ", ""))
                    got[k] = got.get(k, 0) + 1
        self.assertEqual(got, MASKS)

    def test_the_set_up_writes_the_slots_mask(self):
        rows = [c for _, _, c in code("v9map4.asm")]
        i = rows.index("ld (CMDB+14),hl")
        self.assertEqual(rows[i - 1], "ld hl,R4_WM")

    def test_the_shutters_mask_follows_the_destination(self):
        rows = [c for _, _, c in code("v9shut4.asm")]
        at = [k for k, c in enumerate(rows) if c == "ld (S4_CB+14),hl"]
        self.assertEqual(rows[at[0] - 1], "ld hl,R4_WM")                        # s4_spr: the slots
        self.assertEqual(rows[at[1] - 6:at[1]],                                 # s4_go: by DX's bit 9
                         ["ld hl,R4_WM", "ld a,(S4_CB+5)", "and 2", "jr z,s4g1", "ld h,l", "ld l,0"])

    def test_the_names_mask(self):
        src = (V9 / "v9map4.asm").read_text()
        blk = src[src.index("r4_ncmd:"):].splitlines()[1:5]
        self.assertTrue(blk[0].split(";")[0].split() == ["dw", "0,0,", "512,1920,", "256,128"], blk[0])     # layer B's half
        self.assertIn("dw 0FF00h", blk[2])


if __name__ == "__main__":
    unittest.main()
