"""Step HV1 (2026-12-20): what docs/HW_V9990.md asks of the code that works the V9990, as far as the sources and the built ROM show it by themselves
(tools/v9k/hv1/v9rules.py). A player's photos of test ROM 56 on a real machine showed map 2 and the bonus round full of stripes: commands with
the write mask FFFFh, which openMSX forgives. Such code cannot come back:

- the sources, and with a build tree (BUILD, else build/) the newest build's code banks, keep the rules;
- each way of leaving them is put into the sources and into the ROM's bytes here once, and is found: the check does not pass for a wrong reason;
- the older way, as test ROM 56 had it (tests/data has none of its bytes: the lines are written again here), is refused.

The rules that only a running game shows are tools/v9k/hv1/chipq.tcl's and chip.py's (docs/HW_V9990.md)."""
import contextlib
import io
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
sys.path[:0] = [str(ROOT / "tools/v9k/hv1"), str(ROOT / "tools/v9k/nf0")]
import v9rules  # noqa: E402
import z80mini  # noqa: E402


def newest():
    """the prefix of the build that HS1_BUILD names, or of the newest one with its label files, or None"""
    if os.environ.get("HS1_BUILD"):
        return os.environ["HS1_BUILD"]
    p = [q for q in (BUILD / "rom").glob("game_v9k*.code.bin") if Path(str(q)[:-9] + ".labels").exists() and Path(str(q)[:-9] + ".far34.bin").exists()]
    return str(max(p, key=lambda q: q.stat().st_mtime))[:-9] if p else None


class Sources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = dict(v9rules.sources(ROOT))
        cls.own = set(v9rules.src(ROOT))            # (what the tree itself is told is test_the_sources_keep_the_rules' matter, not the other tests')

    def found(self, name, old, new, what, n=1, all_=True):
        """`old` in msx/`name` changed to `new`: the check tells it, and nothing else"""
        t = dict(self.t)
        k = next(x for x in t if x.endswith("/" + name))
        self.assertEqual(t[k].count(old), n, f"{name}: this test's text is not in it once: {old!r}")
        t[k] = t[k].replace(old, new)
        bad = [b for b in v9rules.src(texts=list(t.items())) if re.sub(r":\d+", "", b) not in {re.sub(r":\d+", "", o) for o in self.own}]
        self.assertTrue(bad, f"{name}: {what}: not found")
        self.assertTrue((all if all_ else any)(what in b for b in bad), bad)

    def test_the_sources_keep_the_rules(self):
        self.assertEqual(v9rules.src(ROOT), [])
        for n in ("v9r.asm", "v9boot.asm", "v9text.asm", "v9bonus.asm", "v9shut4.asm", "v9van.asm", "van.asm", "game.asm", "far8.asm"):
            self.assertTrue(any(k.endswith("/" + n) for k in self.t), f"{n} is not read")

    def test_an_open_mask_in_a_table_is_found(self):
        self.found("v9text.asm", "dw 000FFh, 01111h, 0    ; WM", "dw 0FFFFh, 01111h, 0    ; WM", "leaves the other layer open")
        self.found("v9bonus.asm", "dw 000FFh, 01111h, 0    ; WM", "dw 0FFFFh, 01111h, 0    ; WM", "leaves the other layer open")
        self.found("game.asm", "dw 000FFh, 0, 0", "dw 0FFFFh, 0, 0", "leaves the other layer open")

    def test_the_other_layers_mask_is_found(self):
        self.found("v9bonus.asm", "dw 000FFh, 01111h, 0    ; WM", "dw 0FF00h, 01111h, 0    ; WM", "is layer B's, the destination")

    def test_an_open_mask_put_into_a_block_is_found(self):
        self.found("v9boot.asm", "ld hl,000FFh", "ld hl,0FFFFh", "leaves the other layer open")

    def test_the_other_layers_mask_put_into_a_block_is_found(self):
        self.found("v9boot.asm", "ld hl,000FFh", "ld hl,0FF00h", "this place's destinations are in the other one")

    def test_a_new_place_that_puts_a_mask_is_found(self):
        k = "vs1r:                           ; A:DE"
        self.found("v9vanr.asm", k, "vs9r:   ld hl,000FFh\n        ld (CMDB+14),hl\n" + k, "a new place puts a write mask")
        self.found("v9vanr.asm", k, "vs9r:   ld a,0FFh\n        ld (CMDB+15),a\n" + k, "is stored by itself")
        self.found("v9vanr.asm", k, "vs9r:   dec a\n        ld (S4_CB+14),a\n" + k, "is stored by itself")

    def test_a_fill_of_two_colours_is_found(self):
        self.found("v9bonus.asm", "dw 000FFh, 01111h, 0    ; WM", "dw 000FFh, 01110h, 0    ; WM", "not one nibble four times")

    def test_a_new_place_is_found(self):
        k = "        call sc_pal "
        self.found("v9text.asm", k, "        call fl_paln", "a new place writes the palette")
        k = "vs1r:                           ; A:DE"
        self.found("v9vanr.asm", k, "vs9r:   in a,(V9_VRAM)\n" + k, "a new place reads the V9990's memory")
        self.found("v9vanr.asm", k, "vs9r:   ld a,32\n        out (V9_SEL),a\n" + k, "a new place writes a command's registers")
        self.found("v9vanr.asm", k, "vs9r:   ld a,2\n        out (067h),a\n" + k, "reset or clock")
        self.found("v9vanr.asm", k, "vs9r:   ld a,2\n        out (V9_SYS),a\n" + k, "reset or clock")
        self.found("v9vanr.asm", k, "vs9r:   ld a,2\n        out (V9P_PAL),a\n" + k, "a new place writes the palette")
        self.found("v9vanr.asm", k, "vs9r:   ld hl,0FFFFh\n        ld (CMDB + 14),hl\n" + k, "rule 1)", all_=False)

    def test_reads_and_writes_in_turn_are_found(self):
        # (test ROM 56's own lines of map 2's arena: msx/v9k/v9van.asm vs1b)
        k = "vs1r:                           ; A:DE"
        old = "vs1r:   ld bc,64*256+V9_VRAM\nvs1q:   in a,(c)\n        out (c),a\n        djnz vs1q\n"
        t = dict(self.t)
        n = next(x for x in t if x.endswith("/v9vanr.asm"))
        self.assertEqual(t[n].count(k), 1)
        t[n] = t[n].replace(k, old)
        self.assertTrue(any("in turn" in b for b in v9rules.src(texts=list(t.items()))))


    def test_a_bank_mapped_by_the_interrupt_is_found(self):
        """rule 17 (EQ1): in rounds 4 and 5 the frame's work mapped FAR35, FAR39 and FAR41: amid a sound effect's refill, whose banks stand there without a shadow, the refill
        went on in the wrong bank (a crackle; a freeze after round 4's STAGE CLEAR). The walk really goes everywhere the interrupt does"""
        reached = set()
        v9rules.interrupt(list(self.t.items()), reached)
        self.assertLessEqual({"v9_irq", "set_il", "swap", "bandw", "bw_run", "scn_apply", "scroll_w", "scroll_w2", "wadr_i", "cols_write", "car_vbl", "lt_vbl", "ovr_write", "m7p_vbl",
                              "h6_vbl", "fv_vbl", "b9_vi", "b9_v9", "av_s"}, reached)
        self.found("v9r.asm", "vqt2:   call cols_write\n", "vqt2:   call cols_write\n        call mapa\n", "maps a bank of the cartridge")
        self.found("v9r.asm", "vq_nd:\n", "vq_nd:  ld (BANK_A000),a\n", "maps a bank of the cartridge")
        self.found("v9winv.asm", "av_w:   ld hl,av_v\n", "av_w:   ld hl,av_v\n        call mapa\n", "maps a bank of the cartridge")          # (a window's change of view, behind V9_ILH)
        self.found("v9mach4.asm", "        dw H4_VBL, 3\n        jp h6_vbl\n", "        dw H4_VBL, 3\n        jp fx_far\n", "maps a bank of the cartridge")
        k = "        dw X31_vqt2+9+1, 2, m4_ret      ; (ovr_write's)\n"                                      # (a hook before a label, as well as after one)
        self.found("v9r4.asm", k, k + "        dw X31_vq_s-9, 2, fx_far\n", "maps a bank of the cartridge")
        self.found("v9r4.asm", k, k + "        dw X31_vq_s-9, 2, M4_FAR9\n", "does not know M4_FAR9")      # (a routine that the walk cannot follow is told, never passed over)
        self.assertEqual([b for b in v9rules.src(texts=[(k, t.replace("vqt2:   call cols_write\n", "vqt2:   call cols_write\n        call nz,snd_isr\n")) for k, t in self.t.items()])
                          if "maps a bank" in b and "snd_isr" in b], [], "the deferred music is right as it is (MAY_MAP)")

    def test_no_way_of_the_interrupt_is_passed_over(self):
        """rule 17: what the walk's first form passed over in silence: a hook laid at a routine that v9_irq calls (it knew those at v9_irq's own labels alone, and
        an operand's two bytes alone), a call whose operand a map's table gives, a bank register by its number or in a pair, a jump through a register, what stands behind
        another build's ret"""
        v, k = "vqt2:   call cols_write\n", "        dw X31_vqt2+9+1, 2, m4_ret      ; (ovr_write's)\n"
        maps, blind = "maps a bank of the cartridge", "cannot follow"
        for name, at, more, what in (("v9r4.asm", k, "        dw X31_cols_write+1, 2, fx_far\n", maps), ("v9r4.asm", k, "        dw X31_wadr_x+3+1, 2, fx_far\n", maps),
                                     ("v9r4.asm", k, "        dw X31_bandw, 3\n        jp fx_far\n", maps), ("v9r4.asm", k, "        dw X31_vq_s, 3\n        db 0CDh\n        dw fx_far\n", maps),
                                     ("v9r4.asm", k, "        dw X31_bandw, zz_e-zz_s\n", blind), ("v9r4.asm", k, "        dw X31_vq_s, 6\n        db 1,2,3,4,5,6\n", blind),
                                     ("v9r.asm", v, "mp_zz:\n        call wadr_x\n", "sends mp_zz"), ("v9ovf.asm", "sw2a:   ld a,17\n", "        call mapa\n", maps),
                                     ("v9r.asm", v, "        ld (0B000h),a\n", maps), ("v9r.asm", v, "        ld hl,BANK_8000\n        ld (hl),a\n", maps),
                                     ("v9r.asm", v, "        ld hl,h6_vbl\n        call jp_hl\n", blind), ("v9r.asm", v, "        rst 30h\n", blind),
                                     ("v9r.asm", v, "        push hl\n        ret\n", blind), ("v9r.asm", v, "        if LAB == 99\n        ret\n        endif\n        call mapa\n", maps)):
            with self.subTest(more):
                self.found(name, at, at + more, what)

    def test_the_timer_read_without_its_guard_is_found(self):
        """rule 19 (EQ1): the shooting range timed its palette by E6h and E7h read once each: one frame in ten wrote it 16 lines early, in the drawn border"""
        k = "vs1r:                           ; A:DE"
        self.found("v9vanr.asm", k, "vs9r:   in a,(0E6h)\n        ld l,a\n        in a,(0E7h)\n        ld h,a\n" + k, "no guard")
        self.found("v9vanr.asm", k, "vs9r:   in a,(0E7h)\n        ld h,a\n        in a,(0E6h)\n        ld l,a\n" + k, "no guard")
        self.found("v9boot.asm", "        cp h\n        jr nz,vb_tmr\n", "", "no guard")             # (map 1's own reading without its comparison)


class Rom(unittest.TestCase):
    def setUp(self):
        self.p = newest()
        if not self.p:
            self.skipTest("no build")

    def test_the_rom_keeps_the_rules(self):
        bad, n = v9rules.rom(self.p)
        self.assertEqual(bad, [])
        self.assertGreaterEqual(n, 20, "the command tables of the ROM are not found")

    def test_an_open_mask_in_the_rom_is_found(self):
        """the newest build with one table's mask opened, then with one constant's: as test ROM 56's code had them"""
        with tempfile.TemporaryDirectory(dir=BUILD) as d:
            for q in Path(self.p).parent.glob(Path(self.p).name + ".*"):
                if q.suffix in (".bin", ".labels"):
                    shutil.copy(q, d)
            c = str(Path(d) / Path(self.p).name)
            f = Path(c + ".far34.bin")
            b = f.read_bytes()
            t = bytes.fromhex("000cff0011110000" "20")                 # fl_cmdt: ARG, LOP, WM 00FFh, FC 1111h, BC 0, LMMV
            self.assertEqual(b.count(t), 1)
            f.write_bytes(b.replace(t, bytes.fromhex("000cffff11110000" "20")))
            self.assertEqual(len([x for x in v9rules.rom(c)[0] if "mask" in x]), 1)
            k = bytes.fromhex("21ff0022")                            # ld hl,00FFh / ld (RTX_CB+14),hl: m2_go's, m2_wset's
            self.assertGreaterEqual(b.count(k), 1)
            f.write_bytes(b.replace(k, bytes.fromhex("21ffff22"), 1))
            self.assertEqual(len([x for x in v9rules.rom(c)[0] if "mask" in x]), 1)

    def changed(self, over):
        """what the check tells of the newest build with some of its files' text or bytes changed: {name's end: function}"""
        with tempfile.TemporaryDirectory(dir=BUILD) as d:
            for q in Path(self.p).parent.glob(Path(self.p).name + ".*"):
                if q.suffix in (".bin", ".labels", ".rom"):
                    shutil.copy(q, d)
            for k, f in over.items():
                q = Path(d) / (Path(self.p).name + k)
                b = f(q.read_bytes())
                self.assertNotEqual(b, q.read_bytes(), k)
                q.write_bytes(b)
            return v9rules.rom(str(Path(d) / Path(self.p).name))[0]

    def test_an_interrupts_routine_above_b800_is_found(self):
        """rule 18 (EQ1): test ROM 59 had r4_wpv at B98Ah and round 4's fight's at BC28h: an MSX Pico+ shows the SCC there while the music plays"""
        def f(b, more):
            return re.sub(rb"(?m)^(?:m4_vbl|r4_wpv):.*\n", b"", b) + more
        bad = self.changed({".far35.labels": lambda b: f(b, b"m4_vbl:\tequ $0b7d\nr4_wpv:\tequ $b98c\n")})
        self.assertEqual(sum("r4_wpv at B98Ch" in x for x in bad), 1, bad)
        bad = self.changed({".far35.labels": lambda b: f(b, b"r4_wpv:\tequ $b98c\n")})                     # (no caller in the interrupt any more: the main program's)
        self.assertEqual(sum("r4_wpv" in x and "far35" in x for x in bad), 0, bad)

    def test_a_scroll_over_nine_bits_is_found(self):
        """rule 8 (EQ1): test ROM 59's tables of maps 4 and 3 held 548 and 788"""
        def f(b):
            o = next(o for o in range(0x1F80, len(b), 0x2000) if b[o:o + 2] == b"MT" and b[o + 2] == 4)
            return b[:o + 27] + (549).to_bytes(2, "little") + b[o + 29:]
        bad = self.changed({".rom": f})
        self.assertEqual(sum("map 4's SCROLL_Y is 549" in x for x in bad), 1, bad)

    def test_round_2s_bottom_band_has_three_lines_to_spare(self):
        """rule 7 (EQ1): each entry in force three lines before the HUD's bottom group shows it, as round 1's: test ROM 59's stretches D and E gave the white one"""
        sys.path.insert(0, str(ROOT / "tools/v9k/m2k3"))
        import json
        import m2k3_low
        f = BUILD / "v9k/game2/m2k3_low.json"
        if not f.exists():
            self.skipTest("no build")
        low, far = json.loads(f.read_text()), Path(self.p + ".far33.bin").read_bytes()
        self.assertEqual(sorted(low), list("ABCDEF"))
        for s, v in low.items():
            pen = {tuple(b): int(p) for p, b in v["ent"].items()}
            spare = {pen[b, e]: m2k3_low.FIRST[pen[b, e]] - (m2k3_low.LOW_LINE + 1 + k) for k, (b, e, _) in enumerate(v["writes"]) if (b, e) in pen}
            self.assertEqual(len(spare), len(pen), s)
            self.assertGreaterEqual(min(spare.values()), 3, (s, spare))
            self.assertGreaterEqual(min(v["slack"].values()), 2, s)            # (and not before the play's last line that wears it)
            self.assertEqual(far.count(m2k3_low.run_bytes(v["runs"])), 1, f"stretch {s}'s run is not in the ROM")


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text(), re.M)}


class Ram:
    def __init__(self):
        self.raw = bytearray(65536)

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        self.raw[a & 0xFFFF] = v


class Frame(unittest.TestCase):
    """Rule 3 (HW59, 2026-12-21): the play's frame routine (msx/v9k/v9r.asm v9_irq), run from the ROM in a small Z80. The chip sets P#6's VI with R#9 0 too, and the
    V9958's interrupt then brings that routine; rounds 2 and 5 are set up with the interrupts on. So out of the play (V9_HOLD 2) it must select no register: one
    selected between a set-up's selection and its data sent the data to another register for the whole round. On the renderer's page 0 as rounds 1 and 2 run it, and
    with round 4's and round 5's pieces over it"""
    VI = [(0x66, 1), (0x64, 10), (0x63, 227), (0x63, 0)]        # in the play: acknowledged, then R#10 = V9_IL_BLK and R#11 = 0

    def setUp(self):
        self.p = newest()
        if not self.p:
            self.skipTest("no build")
        self.lab, self.bank = labels(self.p + ".labels"), {}
        for n in (30, 31, 35, 41):
            self.lab[n], self.bank[n] = labels(f"{self.p}.far{n}.labels"), Path(f"{self.p}.far{n}.bin").read_bytes()

    def page0(self, over=None):
        """the renderer's page 0, with a round's pieces (r4_ovl: a place, a length, the bytes; 0 ends)"""
        b = bytearray(0x4000)
        b[0x100:0x100 + len(self.bank[31])] = self.bank[31]
        if over:
            d, i, n = self.bank[over], self.lab[over]["r4_ovl"] - 0xA000, 0
            while int.from_bytes(d[i:i + 2], "little"):
                at, size = (int.from_bytes(d[i + k:i + k + 2], "little") for k in (0, 2))
                b[at:at + size] = d[i + 4:i + 4 + size]
                i, n = i + 4 + size, n + 1
            self.assertGreater(n, 10)
        return b

    def frame(self, page, hold, flags=1, spoil=None):
        """what the routine writes to the chip's ports, its page 3 part copied by the round's set-up itself (msx/v9k/v9boot.asm v9b_isr)"""
        m, out = Ram(), []
        m.raw[0:0x4000] = page
        m.raw[0xA000:0xA000 + len(self.bank[30])] = self.bank[30]
        c = z80mini.Z80(m, lambda p, v: out.append((p, v)))
        c.inp = lambda p: flags if p == 0x66 else 0
        c.traps = {self.lab[30][k]: (lambda z: None) for k in ("v9b_ram0", "v9b_rclr")}
        c.traps[self.lab[30]["V9R_AT"] + 9] = lambda z: None            # (v9_round)
        c.sp = 0xCFCE
        c.call(self.lab[30]["v9b_isr"])
        c.traps = {}
        out.clear()
        if spoil:
            m.raw[spoil[0]] = spoil[1]
        m.raw[self.lab["V9_HOLD"]] = hold
        c.call(self.lab[30]["V9R_AT"] + 6)                              # (v9_irq by its jump, as the dispatcher calls it)
        return out

    def test_nothing_is_selected_out_of_the_play(self):
        for over in (None, 35, 41):
            with self.subTest(over):
                p = self.page0(over)
                self.assertEqual(self.frame(p, 2), [(0x66, 1)])
                self.assertEqual(self.frame(p, 2, 3), [(0x66, 2), (0x66, 1)])       # (the line's flag too)
                for hold in (0, 1, 0x85):                       # the play, a round's opening, a new life's
                    self.assertEqual(self.frame(p, hold), self.VI)

    def test_the_old_call_is_found(self):
        p = self.page0()
        i = self.lab[31]["vq_v"] + 13
        self.assertEqual(p[i:i + 3], b"\xCD" + self.lab["V9_ILH"].to_bytes(2, "little"))
        p[i + 1:i + 3] = self.lab[31]["set_il"].to_bytes(2, "little")   # (as test ROMs 23 to 58 had it)
        self.assertEqual(self.frame(p, 2), self.VI)


class Courses(unittest.TestCase):
    """tools/v9k/hv1/chip.py --check on small folders written here: it passes a whole run that keeps the rules, and nothing less"""
    HEAD = "rule 1 v 0x30 frames 100 end 290.000 open 0"
    GOOD = ["C 2.2 6010 0 8 op20 h0 wm00FF arg0 lop0C s0 ce1 ei0 p1 : 2 8.661 16 231 0 255 55296 0 {1111 0}",
            "G R8 255.0 A010 35 8 b0 ch d1 : 1", "G R13 255.0 C1F1 35 8 b0 ch d1 : 1", "P w7 0.0 6010 0 8 v2 b2 : 1",
            "P v58 4.4 B5E3 35 8 : 12", "P v58 4.4 B69A 35 8 : 12"]

    def judged(self, rows, names=("f5",), done=("f5",), only="f5", head=HEAD + " cal 0,0.02"):
        import chip
        with tempfile.TemporaryDirectory() as d:
            pre = str(Path(d) / "game")
            Path(pre + ".labels").write_text("vo_go:\tequ $6000\nFAR9_BANK:\tequ $0023\nH_BLK:\tequ $c178\n")
            Path(pre + ".far9.labels").write_text("b9_r8:\tequ $a006\npm_ovl:\tequ $aa62\nmn_ftab:\tequ $b200\nmln5:\tequ $b5e3\nmn_wv:\tequ $b6cc\n")
            for n in names:
                c = Path(d) / "runs" / n
                c.mkdir(parents=True)
                (c / "chip.sites").write_text("\n".join([head, *rows]) + "\n")
                if n in done:
                    (c / "bn.done").touch()
            (Path(d) / "runs").mkdir(exist_ok=True)
            with contextlib.redirect_stdout(io.StringIO()) as out:
                rc = chip.main(["chip.py", "--check", str(Path(d) / "runs"), pre, *(["--only", only] if only else [])])
            return rc, out.getvalue()

    def test_a_whole_run_that_keeps_the_rules_passes(self):
        self.assertEqual(self.judged(self.GOOD), (0, "f5: 100 frames, 2 commands, to 290.000 s: every rule kept\n"))

    def test_nothing_a_missing_course_and_a_run_cut_short_fail(self):
        self.assertEqual(self.judged(self.GOOD, names=(), only=None)[0], 1)
        rc, out = self.judged(self.GOOD, only="f5,r2")
        self.assertEqual((rc, "r2: not played" in out), (1, True))
        rc, out = self.judged(self.GOOD, done=())
        self.assertEqual((rc, "f5: cut short" in out), (1, True))

    def test_a_log_of_the_first_probe_does_not_pass(self):
        """(EQ1) it has no beam by the clock and none of the rows that rules 15 to 18 want"""
        rc, out = self.judged(self.GOOD, head=self.HEAD)
        self.assertEqual((rc, "every rule kept" in out, "a log from before EQ1" in out), (1, False, True))

    def test_the_events_are_told_with_their_place(self):
        import chip
        with tempfile.TemporaryDirectory() as d:
            pre = str(Path(d) / "game")
            Path(pre + ".labels").write_text("vo_go:\tequ $6000\n")
            (Path(d) / "runs/f5").mkdir(parents=True)
            (Path(d) / "runs/f5/chip.sites").write_text(f"{self.HEAD} cal 0,0.02\nE 9.10000 by the next frame: colours 3: 3.4 6010 0 8\n")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(chip.main(["chip.py", "--events", str(Path(d) / "runs"), pre]), 0)
            self.assertIn("9.10000 by the next frame: colours 3: map 3 round 4: vo_go+16", out.getvalue())

    def test_eq1s_rules(self):
        """each fault that test ROM 59 had and the first form of the check did not see (EQ1, 2026-12-21), as chip.tcl writes it; and the forms that are right"""
        for n, row in ((7, "P w1 255.3 6010 0 8 ei0 b3 : 6972"), (7, "P w1 2.2 6010 0 8 ei0 b4 : 120"), (7, "P w1 2.2 6010 0 8 ei0 b5 : 1"),
                       (7, "P w1 255.3 6010 0 8 ei1 b2 : 99"), (8, "G R13 4.4 6010 0 8 b2 ch d1 n1 : 38"), (8, "P sy 4.4 6010 0 8 R22 v2 : 1"),
                       (10, "P ra 2.2 6010 0 8 c1 : 2"), (10, "P r0 2.2 A67B 34 0 ei0 a2 c0 b2 : 2145"), (15, "P of 3.4 6010 0 8 colours : 3"), (15, "P dn 2.2 6010 0 8 c1 : 1"),
                       (16, "P bt 2.2 6010 0 8 e17 c180301 : 66"), (17, "P bk 4.4 6010 0 8 A i1 g3 f0 : 2"), (17, "P bk 4.4 6010 0 8 A i1 g2 f1 : 1"),
                       (17, "P bk 4.4 6010 0 8 8 i2 g2 f0 : 1"), (18, "P hi 4.4 BC35 35 8 R13 : 107")):
            with self.subTest(row):
                rc, out = self.judged([*self.GOOD, row], head=self.HEAD + " cal 0,0.02")
                self.assertEqual((rc, f"rule {n}" in out), (1, True), out)
        for head, row in ((self.HEAD + " cal 0,none", self.GOOD[0]), (self.HEAD + " cal 0,0.02", "E 9.1 ERROR no such variable: 2.2 6010 0 8")):
            with self.subTest(row):
                self.assertEqual(self.judged([*self.GOOD, row], head=head)[0], 1, "the probe's own fault passes as a kept rule")
        right = ["P w1 2.2 6010 0 8 ei0 b2 : 99", "P w1 2.2 6010 0 8 ei0 b1 : 39", "P w1 2.2 6010 0 8 ei1 b6 : 48", "G R13 4.4 6010 0 8 b2 ch d1 n0 : 38",
                 "G R10 2.2 6010 0 8 b2 ch d1 n1 : 1", "P ra 2.2 6010 0 8 c0 : 2", "P do 3.4 6010 0 8 l1 : 1", "P dn 2.2 6010 0 8 c0 : 1",
                 "P bd 0.0 6010 0 8 e0 c1A1510 : 3", "P bt 2.2 6010 0 8 e17 c180301 : 0", "P bk 4.4 6010 0 8 A i1 g2 f0 : 2", "E 5.05614 the display off, line 214: 0.0 6010 0 8"]
        self.assertEqual(self.judged([*self.GOOD, *right], head=self.HEAD + " cal 0,0.02"), (0, "f5: 100 frames, 2 commands, to 290.000 s: every rule kept\n"))

    def test_f5_amid_the_range(self):
        """(HW61) the frame that a cheat build's F5 may leave in one band's colours is right in the courses that press it, and nowhere else"""
        for run, row, rc in (("f5d", "P of 255.3 A010 35 8 colours : 31", 0), ("f5", "P of 255.3 A010 35 8 colours : 31", 0), ("bn", "P of 255.3 A010 35 8 colours : 31", 1),
                             ("f5d", "P of 4.4 A010 35 8 colours : 31", 1), ("f5d", "P of 255.3 6010 0 8 colours : 31", 1)):
            with self.subTest(run, row=row):
                got, out = self.judged([*self.GOOD, row], names=(run,), done=(run,), only=run)
                self.assertEqual((got, "rule 15" in out), (rc, bool(rc)), out)

    def test_a_place_of_round_1s_code_has_its_name_on_every_map(self):
        """rounds 4 and 5 keep most of round 1's page 0 under their pieces: a palette run that came late there was told as `m4q_e+183`, the end of a piece, not as swap's"""
        import chip
        with tempfile.TemporaryDirectory() as d:
            pre = str(Path(d) / "game")
            for k, x in (("", "main:\tequ $4100\n"), (".far31", "sw1:\tequ $035a\ncw1:\tequ $02b0\n"), (".far35", "m4q_s:\tequ $02ae\nm4q_e:\tequ $02b1\nm4_x:\tequ $0800\n")):
                Path(f"{pre}{k}.labels").write_text(x)
            n = chip.Names(pre)
            self.assertEqual([n.name(a, 9, m) for a, m in ((0x368, "4"), (0x2AF, "4"), (0x803, "4"), (0x368, "1"), (0x2AF, "1"))],
                             ["p0 sw1+14", "p0 m4q_s+1", "p0 m4_x+3", "p0 sw1+14", "p0 02AF"])

    def test_what_changes_behind_a_display_off(self):
        """rule 15: until HW61 GAME OVER of round 1 (v9b_over) moved the scroll right behind the display's bit, at whatever line the V9958's blank stood: with the two chips
        out of step in the picture. It waits for a whole frame now, as rounds 2, 4 and 5: the old form is a fault there as anywhere; the way to the front alone is told (OFF)"""
        import chip
        for w, who, ok in (("1.1", "v9b_over+37", False), ("0.0", "vf_p1+15", True), ("2.2", "m2_over+40", False), ("1.1", "vcl7+23", False), ("4.4", "flr8+6", False)):
            self.assertEqual(chip.right(chip.OFF, w, who), ok, (w, who))

    def test_the_courses_out_of_step_are_the_documents(self):
        """the five courses that run with the two video chips out of step: on openMSX's one clock GAME OVER's display-off stands under the picture for ever, and g1 and g2
        passed what round 1's does amid it"""
        q, doc = ((ROOT / p).read_text(encoding="utf-8") for p in ("tools/v9k/hv1/chipq.tcl", "docs/HW_V9990.md"))
        m = re.search(r"five courses \(([\w, ]+)\) run with the two video chips out of step", doc)
        self.assertEqual(m[1].split(", "), ["f5d", "g1", "g2", "g4", "g5"])
        self.assertEqual(re.findall(r"cq_run (\w+) .*\$cq_drift.*\$cq_dset", q), m[1].split(", "))

    def test_each_rule_left_is_told(self):
        for n, row in ((1, self.GOOD[0].replace("wm00FF", "wmFFFF")), (2, self.GOOD[0].replace("ce1", "ce0")), (4, "P w7 2.2 6010 0 8 v2 b2 : 1"),
                       (8, "G R19 2.2 6010 0 8 b0 ch d1 : 1"), (7, "P w1 2.2 6010 0 8 ei0 b0 : 3"), (9, self.GOOD[0].replace("{1111", "{1110")),
                       (14, "P v58 4.4 AA70 35 8 : 1208"),
                       (21, "C 3.5 6010 0 8 op40 h1 wmFF00 arg0 lop1E s0 ce1 ei0 p1 : 2 8.661 16 231 512 767 55296 0 {0000 0}"),
                       (21, "C 5.7 6010 0 8 op40 h0 wm00FF arg4 lop0C s0 ce1 ei0 p1 : 2 8.661 16 231 0 255 55296 0 {0000 0}")):
            with self.subTest((n, row)):
                rc, out = self.judged([*self.GOOD, row])
                self.assertEqual((rc, f"rule {n}" in out), (1, True), out)

    def test_the_wrecks_copy_has_been_shown(self):
        """(kn1) from layer A's half to layer B's with transparent dots: round 4's end, which a real machine ran with test ROM 56"""
        row = "C 4.4 6010 0 8 op40 h1 wmFF00 arg0 lop1C s0 ce1 ei0 p1 : 46 115.443 352 399 518 757 640 42 {0000 1992}"
        self.assertEqual(self.judged([*self.GOOD, row])[0], 0)


if __name__ == "__main__":
    unittest.main()
