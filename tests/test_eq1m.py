"""Step EQ1 (2026-12-21): the V9990's frame interrupt of rounds 4 and 5 works the chips as round 1's does.

A sound effect's refill (msx/sound.asm rfi_on) runs with the interrupts on and the sound's bank at 8000h, the samples' at A000h: written to the
cartridge's registers alone, no shadow byte says so. The V9990's frame comes in amid it (msx/v9k/v9boot.asm v9_gate). Round 1's work there maps no
bank. Till test ROM 59 that of rounds 4 and 5 did: at a change to or from weapon 3 and at round 4's end (r4_wpv, by FAR35 or FAR41), in round 4's
fight at each flash and letter (m7_vbl, by FAR39). The refill went on in the wrong bank: a crackle, or a machine that stands still.

Here the routine runs from the ROM's own bytes in a small Z80, the whole cartridge behind its bank registers, page 0 as each round's set-up lays it,
amid a refill. It must write no bank register, nothing to the palette before line 227, R#13 before the scrolls, and the colours that the picture
changes must go out with that same blank's runs. HS1_BUILD names a build to look at (test ROM 59's fails every one of these)."""
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
sys.path[:0] = [str(ROOT / "tools/v9k/nf0")]
import z80mini  # noqa: E402

SRC = ROOT / "msx/v9k"


def newest():
    """the prefix of the build that HS1_BUILD names, or of the newest one with its label files, or None"""
    if os.environ.get("HS1_BUILD"):
        return os.environ["HS1_BUILD"]
    p = [q for q in (BUILD / "rom").glob("game_v9k*.code.bin") if Path(str(q)[:-9] + ".labels").exists() and Path(str(q)[:-9] + ".far34.bin").exists()]
    return str(max(p, key=lambda q: q.stat().st_mtime))[:-9] if p else None


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text(), re.M)}


def word(b, at):
    return b[at] | b[at + 1] << 8


class Cart:
    """the memory: RAM in page 0 and from C000h, the resident code at 4000h, the cartridge's two windows by their registers"""

    def __init__(self, rom, code):
        self.raw, self.rom, self.bank, self.maps = bytearray(65536), rom, {8: 0, 10: 0}, []
        self.raw[0x4000:0x4000 + len(code)] = code

    def rd(self, a):
        a &= 0xFFFF
        return self.rom[self.bank[a >> 12 & 14] * 8192 + (a & 0x1FFF)] if 0x8000 <= a < 0xC000 else self.raw[a]

    def wr(self, a, v):
        a &= 0xFFFF
        if not 0x4000 <= a < 0xC000:
            self.raw[a] = v
        elif a & 0xD800 == 0x9000:                      # 9000h-97FFh, B000h-B7FFh
            self.bank[a >> 12 & 14] = v
            self.maps.append((a, v))
        else:
            raise ValueError(f"a write to {a:04X}h")


class Round:
    """a round's page 0 and variables, for v9_irq and for the main program's routines"""
    OTHER = (0x51, 0x52)                                # the main program's banks (sh_8, sh_a)
    REFILL = (0x3F, 0x61)                               # the sound's and the samples', by the registers alone

    def __init__(self, p, n):
        self.n, self.far = n, {2: 34, 4: 35, 5: 41}[n]
        self.g = labels(p + ".labels")
        lab = {k: labels(f"{p}.far{k}.labels") for k in (30, 31, self.far, *{2: (), 4: (38, 39), 5: (37, 42)}[n])}
        bank = {k: Path(f"{p}.far{k}.bin").read_bytes() for k in lab}
        self.l, self.lab = lab[self.far], lab
        self.m = m = Cart(Path(p + ".rom").read_bytes(), Path(p + ".code.bin").read_bytes())
        m.raw[0x100:0x100 + len(bank[31])] = bank[31]
        e, f = lab[31], self.l
        self.head = f[{2: "V9H2_BANK", 4: "V9H4_BANK", 5: "V9H3_BANK"}[n]]
        mt = m.rom[self.head * 8192 + e["MT_AT"]:][:e["MT_LEN"]]
        at = self.head * 8192 + word(mt, e["MTO_SW_BLANK"])     # the map's runs in RAM, as the set-up leaves them
        self.runs = m.rom[at:at + 256]
        m.raw[f["SWRAM"]:f["SWRAM"] + 256] = self.runs
        for i in range(e["MP_N"]):                      # the map's sites (msx/v9k/v9rset.asm mp_patch): a byte, one + the head's or the patterns' bank, a word
            to, off, kind = word(m.raw, e["mp_sites"] + 2 * i), m.raw[e["mp_desc"] + 2 * i], m.raw[e["mp_desc"] + 2 * i + 1]
            m.raw[to:to + (2 if kind == 3 else 1)] = (mt[off:off + 2] if kind == 3 else
                                                      bytes([mt[off] + (0, self.head, f["V9P2_BANK" if n == 2 else "V9P_BANK"])[kind] & 255]))
        assert word(m.raw, e["mp_scw"] + 1) == e["M2JT"] + 18 and m.raw[e["mp_nbl"] + 1] == self.runs[0] and m.raw[e["mp_nr4"] + 1] == 64
        if n != 2:
            i = 1                                       # the run of the scene's entries 1 and 2 (V9_SW_DIRD, each map's own)
            while self.runs[i] != 4 * e["SC_DIR0"]:
                i += 2 + self.runs[i + 1]
            assert self.runs[i + 1] == 3 * e["SC_DIRN"] and word(m.raw, e["mp_dir"] + 1) == f["SWRAM"] + i + 2
            self.lists(bank, lab)                       # its pieces over the sites
        self.out = []
        self.c = c = z80mini.Z80(m, lambda q, v: self.out.append((q, v)))
        c.inp = lambda q: 0
        c.sp = 0xCFCE
        self.page3(lab[30])
        self.poke("sh_8", self.OTHER[0])
        self.poke("sh_a", self.OTHER[1])
        self.poke("v9_hbank", self.head)
        m.raw[f["COLQ"]] = 0
        if n != 2:
            self.poke("m4_wpo", 0)
        self.free()

    def lists(self, bank, lab):
        """page 0's pieces in r4_set's order (msx/v9k/v9lay4.inc: a place, a length, the bytes; 0 ends)"""
        m = self.m.raw

        def lay(k, name):
            d, i, n = bank[k], lab[k][name] - 0xA000, 0
            while word(d, i):
                at, size = word(d, i), word(d, i + 2)
                m[at:at + size] = d[i + 4:i + 4 + size]
                i, n = i + 4 + size, n + 1
            assert n, name
        lay(self.far, "r4_ovl")
        if self.n == 5:
            lay(37, "m5_ovl")
            lay(42, "c5_ovl")
            return
        lay(38, "m6_ovl")
        b = lab[39]
        held = [bytes(m[b[k]:b[k] + 3]) for k in ("H4_END", "H4_VBL")]
        lay(39, "m7_ovl")
        m[b["m7_oe"]:b["m7_oe"] + 6] = held[0] + held[1]

    def page3(self, b):
        """the V9990's part of page 3, copied by the round's set-up itself (msx/v9k/v9boot.asm v9b_isr)"""
        self.m.bank[10] = self.g["FAR30_BANK"]
        self.c.traps = {b[k]: (lambda z: None) for k in ("v9b_ram0", "v9b_rclr")}
        self.c.traps[b["V9R_AT"] + 9] = lambda z: None  # (v9_round)
        self.c.call(b["v9b_isr"])
        self.c.traps = {}
        self.out.clear()

    def at(self, name):
        for t in (self.l, self.g, *self.lab.values()):
            if name in t:
                return t[name]
        raise KeyError(name)

    def poke(self, name, *v):
        a = self.at(name)
        self.m.raw[a:a + len(v)] = bytes(v)

    def peek(self, name, n=1):
        a = self.at(name)
        return bytes(self.m.raw[a:a + n])

    def free(self):
        """the main program's own banks at the windows"""
        self.m.bank.update({8: self.OTHER[0], 10: self.OTHER[1]})
        self.m.maps.clear()
        self.out.clear()

    def main(self, name):
        """a routine of the picture's making (page 0's)"""
        self.free()
        self.c.traps = {self.l["r4_wpx"]: lambda z: None}               # (the icon's pixels)
        self.c.call(self.at(name))
        self.c.traps = {}
        assert (self.m.bank[8], self.m.bank[10]) == self.OTHER, name
        self.out.clear()

    def irq(self, flags, ready=1):
        """v9_irq by its jump, amid a refill: what it writes to the ports"""
        self.m.bank.update({8: self.REFILL[0], 10: self.REFILL[1]})
        self.m.maps.clear()
        self.out.clear()
        self.poke("V9_HOLD", 0)
        self.m.raw[self.lab[31]["v9_ready"]] = ready
        hr = [0]

        def inp(q):
            if q == 0x66:
                return flags
            hr[0] ^= 0x20
            return 0x40 | hr[0] if q == 0x65 else 0     # VR 1, HR in turn
        self.c.inp = inp
        self.c.call(self.lab[30]["V9R_AT"] + 6)
        return list(self.out)

    def pens(self, name, n=3):
        a = self.at(name)
        return bytes(self.m.raw[a:a + n])


def registers(out):
    """(register, value) in order, out of the ports' writes (R#n goes on with each byte)"""
    r, res = 0, []
    for q, v in out:
        if q == 0x64:
            r = v & 63
        elif q == 0x63:
            res.append((r, v))
            r += 1
    return res


def palette(out):
    """{entry: the last 3 bytes written to it} at P#1, from R#14's entry on"""
    r, at, one, res = 0, 0, b"", {}
    for q, v in out:
        if q == 0x64:
            r = v & 63
        elif q == 0x63:
            if r == 14:
                at, one = v >> 2, b""
            r += 1
        elif q == 0x61:
            one += bytes([v])
            if len(one) == 3:
                res[at], at, one = one, at + 1, b""
    return res


class Blank(unittest.TestCase):
    def setUp(self):
        self.p = newest()
        if not self.p:
            self.skipTest("no build")

    def vi(self, r):
        """the VI that shows a picture, amid a refill"""
        out = r.irq(1)
        self.assertEqual(r.m.maps, [], "the frame's work wrote a bank register")
        self.assertEqual((r.m.bank[8], r.m.bank[10]), r.REFILL)
        self.assertEqual([v for q, v in out if q == 0x61], [], "a palette byte before line 227 (the drawn border)")
        return out

    def line227(self, r):
        """the same blank's line: the counted runs"""
        out = r.irq(2, 0)
        self.assertEqual(r.m.maps, [])
        return palette(out)

    def test_weapon_3_s_pen(self):
        """to weapon 3 and back: pen 8 of the HUD's top band with the picture's own blank"""
        for n in (4, 5):
            with self.subTest(n):
                r = Round(self.p, n)
                e = r.l["M4_WPENT"]
                for weapon, src in ((3, "m4_wp3c"), (0, "m4_wp0c"), (3, "m4_wp3c")):
                    r.poke("wp_cur", weapon)
                    r.main("m4_wpx")
                    self.vi(r)
                    want = r.m.rom[r.g[f"FAR{r.far}_BANK"] * 8192 + r.l[src] - 0xA000:][:3]
                    self.assertEqual(self.line227(r)[e], want)
                    self.vi(r)
                    self.assertEqual(self.line227(r)[e], want)          # (and it stays)

    def test_stage_clear_s_entries_back(self):
        """round 4's end, the picture without STAGE CLEAR: bank 2's entries 7 and 12 as the map has them, with and without weapon 3"""
        for weapon in (0, 3):
            r = Round(self.p, 4)
            r.poke("m4_wpc", int(weapon == 3))
            places, i = {}, 1                           # {an entry: where the counted runs have it}
            for _ in range(r.runs[0]):
                for k in range(r.runs[i + 1] // 3):
                    places.setdefault((r.runs[i] >> 2) + k, []).append(i + 2 + 3 * k)
                i += 2 + r.runs[i + 1]
            self.assertEqual((places[39], places[44]), ([61], [76]))
            self.assertEqual(r.runs[61:64], r.m.rom[r.head * 8192 + r.l["V9_PAL"] + 3 * 39:][:3])
            self.assertEqual(r.runs[76:79], r.m.rom[r.head * 8192 + r.l["V9_PAL"] + 3 * 44:][:3])
            for k in (61, 76):
                r.m.raw[r.l["SWRAM"] + k:r.l["SWRAM"] + k + 3] = b"\x55\x55\x55"
            was = r.pens("SWRAM", 256)
            r.poke("wp_cur", weapon)
            r.poke("m4_scr", 4)
            r.main("m4_wpx")
            self.vi(r)
            self.assertEqual(r.pens("SWRAM", 256), was.replace(b"\x55\x55\x55", b"\0\0\0")[:61] + r.runs[61:64] + was[64:76] + r.runs[76:79] + was[79:])
            p = self.line227(r)
            self.assertEqual((p[39], p[44]), (r.runs[61:64], r.runs[76:79]))
            r.main("m4_wpx")
            self.assertEqual(r.peek("m4_wpn"), b"\0")

    def test_r13_before_the_scrolls(self):
        """layer A's bank in a vehicle's or the crane's flash, the roof's crate: with the scrolls, and only when it changes"""
        for n, name, on in ((4, "m7_r13", 2), (5, "c5_r13", 2), (5, "c5_r13", 3)):
            with self.subTest((n, on)):
                r = Round(self.p, n)
                r.m.raw[r.g["ED_PH"]] = 2               # (the fight)
                t = r.lab[{4: 39, 5: 42}[n]]
                for want, wrote in ((0, []), (on, [on]), (on, []), (0, [0])):
                    r.m.raw[t[name]] = want
                    regs = registers(self.vi(r))
                    self.assertEqual([v for k, v in regs if k == 13], wrote)
                    if wrote:
                        order = [k for k, v in regs if k in (13, 17, 19, 21, 23)]
                        self.assertEqual(order[0], 13, "R#13 past the scrolls")

    def test_the_talk_s_row(self):
        """round 4's talk: the row's 28 names in the blank, out of RAM, as the line's letters ask"""
        r = Round(self.p, 4)
        t = r.lab[39]
        r.m.raw[r.g["ED_PH"]] = 3
        for line, n, cur in ((1, 5, 0), (1, 6, 1), (2, 1, 0), (0, 0, 0)):
            for k, v in (("AR_LN", line), ("AR_NC", n), ("AR_CU", cur), ("m7_r13", 0)):
                r.m.raw[t[k]] = v
            r.free()                                    # the picture's making, by FAR39
            r.m.bank[10] = r.g["FAR39_BANK"]
            r.c.call(t["m7_txt4"])
            self.assertEqual(r.m.raw[t["m7_r13"]] & 0x40, 0x40)
            out = self.vi(r)
            sent = [v for q, v in out if q == 0x60][:]
            table = 4 * r.m.raw[r.lab[31]["sat_n"]]
            row = bytes(sent[table:])
            self.assertEqual(len(row), 56)
            text = r.m.rom[r.g["FAR39_BANK"] * 8192 + t[f"tk_line{max(1, line)}"] - 0xA000:][:n]
            col = {0: 28, 1: t["TK_X1"] // 8 - 2, 2: t["TK_X2"] // 8 - 2}[line]
            glyphs = ([0] * col + list(text) + [cur & 1] + [0] * 28)[:28] if line else [0] * 28
            names = [t["M7_TKN"] + (g & 7) + 4 * (g & 0xF8) for g in glyphs]
            self.assertEqual([word(row, 2 * i) for i in range(28)], names)

    def test_the_talk_s_two_pens(self):
        """the box's white and black with the picture that has the box, by the blank's runs"""
        r = Round(self.p, 4)
        t = r.lab[39]
        rec = 0x2F00                                    # (a scene's record, anywhere free)
        old = bytes(range(1, 84))
        r.m.raw[rec:rec + 83] = old
        r.m.raw[t["X31_scn_ptr"]:t["X31_scn_ptr"] + 2] = rec.to_bytes(2, "little")
        r.m.raw[t["X31_scn_pend"]] = 1
        self.vi(r)
        self.line227(r)
        r.free()
        r.m.bank[10] = r.g["FAR39_BANK"]
        for k in ("r0_cewait", "m7_cmd", "m7_clb"):
            if k in t:
                r.c.traps[t[k]] = lambda z: None
        r.c.call(t["m7_bxd"])
        r.c.traps = {}
        self.vi(r)
        p = self.line227(r)
        w, k = t["M7_TKW"], t["M7_TKK"]
        self.assertEqual((p[w], p[k]), (bytes([28] * 3), bytes(3)))
        for e in range(1, 16):
            if e not in (w, k):
                self.assertEqual(p[e], old[35 + 3 * (e - 1):38 + 3 * (e - 1)], e)

    def test_round_5_s_scene_whole_at_its_picture(self):
        """a new scene's two entries under the HUD's top group come with its picture's VI, not while the picture is made"""
        r = Round(self.p, 5)
        t, rec = r.lab[37], 0x2F00
        r.m.raw[rec:rec + 256] = bytes(255 - k for k in range(256))
        r.m.raw[r.l["X31_scn_ptr"]:r.l["X31_scn_ptr"] + 2] = rec.to_bytes(2, "little")
        r.m.raw[r.l["X31_scn_pend"]] = 1
        a = t["SWRAM"] + t["N3_SC_MIDAT"]
        self.assertNotEqual(bytes(r.m.raw[a:a + 6]), bytes(r.m.raw[rec + t["N3_SC_MID"]:rec + t["N3_SC_MID"] + 6]))
        self.vi(r)
        self.assertEqual(bytes(r.m.raw[a:a + 6]), bytes(r.m.raw[rec + t["N3_SC_MID"]:rec + t["N3_SC_MID"] + 6]))
        self.assertEqual(r.m.raw[r.l["X31_scn_pend"]], 0)

    def test_line_227_amid_the_columns(self):
        """a V9958 interrupt amid the frame's columns with a sound's refill under them: V9_GATE sends it back with the interrupts off, and line 227's
        colours go out at the next row all the same (test ROM 59: after the last of the 128, from line 248 on). Round 2 by its site, rounds 4 and 5
        by their pieces"""
        for n in (2, 4, 5):
            for off, hi in ((1, 1), (9, 14), (30, 100), (70, 127)):         # the names written when the interrupts go off, and when line 227 comes
                with self.subTest(round=n, off=off, hi=hi):
                    r = Round(self.p, n)
                    c, q = r.c, r.at("COLQ")
                    r.m.raw[q:q + 1 + 2 * 129] = bytes([2]) + b"".join(bytes([k]) + bytes(range(128)) for k in (0x12, 0x92))
                    r.poke("sat_n", 0)                                      # (no sprite: the names are the first bytes of P#0)
                    r.poke("V9_HOLD", 0)
                    r.m.raw[r.lab[31]["v9_ready"]] = 1
                    r.m.bank.update({8: r.REFILL[0], 10: r.REFILL[1]})
                    log, st = [], {"flags": 1, "hr": 0}

                    def out(port, v):
                        log.append((port, v))
                        if port == 0x66:
                            st["flags"] &= ~v
                        elif port == 0x60:
                            k = sum(1 for x in log if x[0] == 0x60)
                            if k == 2 * off:
                                c.iff = 0
                            if k == 2 * hi:
                                st["flags"] |= 2

                    def inp(port):
                        st["hr"] ^= 0x20
                        return st["flags"] if port == 0x66 else 0x40 | st["hr"] if port == 0x65 else 0
                    c.inp, c.out = inp, out
                    c.call(r.lab[30]["V9R_AT"] + 6)
                    names = [i for i, x in enumerate(log) if x[0] == 0x60]
                    pal = [i for i, x in enumerate(log) if x[0] == 0x61]
                    self.assertEqual([log[i][1] for i in names][:256], 2 * list(range(128)))
                    self.assertGreater(len(pal), 60, "line 227's colours not written in the frame's work")
                    self.assertLessEqual(sum(1 for i in names if i < pal[0]), 2 * hi + 2, "the colours waited for more than a row of a column")
                    self.assertEqual(st["flags"], 0)
                    if hi < 127:                                            # (the row they cut goes on where it was)
                        self.assertEqual([v for k, v in log[pal[-1] + 1:pal[-1] + 6] if k == 0x64], [0])

    def test_the_calls_places(self):
        """v9_irq's and ovf_round's calls that the two rounds' lists change (msx/v9k/v9r4.asm, v9r5.asm: X31_vq_s-9, X31_vq_s-2, X31_jt_sap+1)"""
        t = labels(self.p + ".far31.labels")
        d = Path(self.p + ".far31.bin").read_bytes()
        at = lambda k: word(d, k - 0x100)                                                                   # noqa: E731
        self.assertEqual((d[t["vq_s"] - 10 - 0x100], at(t["vq_s"] - 9)), (0xCD, t["lt_cnt"]))
        self.assertEqual((d[t["vq_s"] - 3 - 0x100], at(t["vq_s"] - 2)), (0xC4, t["scn_apply"]))
        self.assertEqual((d[t["jt_sap"] - 0x100], at(t["jt_sap"] + 1)), (0xC3, t["scn_apply"]))
        self.assertGreater(t["jt_sap"], 0x100)

    def test_no_bank_s_routine_in_the_blank(self):
        """the sources: nothing under H4_VBL, at the VI or in the row's sending goes to a far bank or to the palette port"""
        for name, first, last in (("v9r4.asm", "m4_vi:", "m4_ret:"), ("v9r5.asm", "m4_vi:", "m4_ret:"), ("v9r4.asm", "m4_r13:", "error"),
                                  ("v9r5.asm", "m4_r13:", "error"), ("v9r4.asm", "m4_row:", "ret\n"), ("v9r4.asm", "m4_vsc:", "error"),
                                  ("v9r5.asm", "m5_sce:", "error"), ("v9boss4.asm", "m7p_vbl:", "jp M4_ROW")):
            s = (SRC / name).read_text()
            i = s.index("\n" + first)
            code = "\n".join(q.split(";")[0] for q in s[i:s.index(last, i + 1) + len(last)].splitlines())
            for bad in ("fx_far", "map8", "mapa", "m4_f35", "m7p_go", "BANK", "V9_PALP", "ei\n"):
                self.assertNotIn(bad, code + "\n", (name, first))


if __name__ == "__main__":
    unittest.main()
