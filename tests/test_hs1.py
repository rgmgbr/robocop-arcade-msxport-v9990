"""Step hs1 (2026-12-20): every passage of the game starts its sound as map 1 does (docs/HW_OPL4.md). With a build tree, on its newest V9990 build
(or on the build HS1_BUILD names: a prefix):

- Startup: msx/sound.asm x_snd_init, run from the ROM in a small Z80 against a model of the chip, writes the standard's registers in the standard's
  order (tests/data/hs1_startup.txt), with the phrases there or loaded now, and gives the right outcome for each wrong answer of the chip;
- Ways: each of the three set-ups that a restart leads to (the front, a round, the bonus round), the front's end and the restarts that end a round run
  that whole start-up, from below B800h, before anything else of the sound; restart leads to those three only.
And on the source:
- Places: every restart, every start-up and every request for a tune stands in the tables below. A new one is refused until docs/HW_OPL4.md section 2 says
  which start-up comes before it and it is added here;
- Ports: nothing but the driver (msx/opl4) has the chip's ports.
Verdict: tools/v9k/hs1/hswire.py --check, the played passages' check, on small logs with each fault put in."""
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools/v9k/hs1"))
import hswire  # noqa: E402
import startup  # noqa: E402

DATA = ROOT / "tests/data/hs1_startup.txt"


def built():
    """the build's prefix, or None"""
    if os.environ.get("HS1_BUILD"):
        return os.environ["HS1_BUILD"]
    d = ROOT / "build" / "rom"
    f = [p for p in d.glob("game_v9k*.far34.labels") if p.with_name(p.name[:-len(".far34.labels")] + ".rom").exists()] if d.is_dir() else []
    return str(max(f, key=lambda p: p.stat().st_mtime))[:-len(".far34.labels")] if f else None


def standard():
    return DATA.read_text().split()


@unittest.skipUnless(built(), "no build tree")
class Startup(unittest.TestCase):
    def test_the_standard(self):
        chip, m, c, main = startup.run(built())
        self.assertEqual(startup.runs(startup.registers(chip.w)), standard(), "the start-up is not the standard's: docs/HW_OPL4.md section 4")
        self.assertEqual(m.raw[main["opl_on"]] & 3, 2)
        self.assertGreaterEqual(m.raw[main["opl_on"]], 0x0A)
        self.assertEqual([chip.reg[a] for a in (0xF8, 0xF9, 2)], [0x1B, 0, 0x10])
        self.assertEqual(m.raw[startup.labels(built() + ".snd.labels")["op_lvl"]], 0)        # (E5: the tunes' carriers as the arcade wrote them)
        self.assertEqual({v for a, v in m.scc if a >= 0x988A and a < 0x988F}, {0})           # the SCC's volumes, the PSG's
        self.assertEqual([x for x in chip.other if x[0] in (0xA0, 0xA1)], [(0xA0, 8), (0xA1, 0), (0xA0, 9), (0xA1, 0), (0xA0, 10), (0xA1, 0), (0xA0, 7), (0xA1, 0xBF)])

    def test_the_load(self):
        chip = startup.run(built(), phrases=False)[0]
        self.assertEqual(startup.runs(startup.registers(chip.w)), standard())
        self.assertEqual(bytes(chip.ram[0xF8:0xFD]), startup.SIGN + bytes([startup.LAST]))
        for i in range(18):                             # each header: 8 bits, its data past the headers, its loop on the last byte, a quiet one
            h = chip.ram[12 * i:12 * i + 12]
            at, loop, end = h[0] << 16 | h[1] << 8 | h[2], h[3] << 8 | h[4], (h[5] << 8 | h[6]) ^ 0xFFFF
            self.assertTrue(0x200100 <= at < 0x400000 and end == loop > 0, f"phrase {0x3E + i:02X}h")
            self.assertLess((chip.ram[at - 0x200000 + loop] ^ 128) - 128, 16, f"phrase {0x3E + i:02X}h")         # (zeros)
            self.assertEqual(h[7:], bytes.fromhex("00F000FF00"), f"phrase {0x3E + i:02X}h")

    def test_wrong_answers(self):
        std, on = standard(), {}
        k = max(i for i, x in enumerate(std) if x == "1:05=03")                         # (from the proof's end: the registers' own)
        for f in ("ffh", "id", "timer", "ram0"):
            chip, m, c, main = startup.run(built(), f)
            on[f], w = m.raw[main["opl_on"]], startup.runs(startup.registers(chip.w))
            if f == "timer":                            # unproven, after its attempts: all the same registers
                self.assertEqual(w[k - len(std):], std[k:])
            elif f == "ram0":                           # no memory for the phrases: no look for them, all the others
                i = max(i for i, x in enumerate(std) if x == "w:F8=1B")
                self.assertEqual(w, std[:i] + std[i + 4:])
        self.assertEqual(on["ffh"], 0)                  # nothing at C4h: the MSX2 edition's sound
        self.assertEqual(on["id"], 1)                   # an OPL3's FM
        self.assertGreaterEqual(on["timer"], 0x0A)
        self.assertEqual(on["ram0"], 2)                 # the voices on the SCC


WAYS = [("far3", "x_front", True, "the front, the name entry (the set-up)"), ("far2", "x_game_init", False, "a round (the set-up)"),
        ("far9", "b9_go", True, "the bonus round (the set-up)"), ("far3", "fr_out", False, "START"), ("far2", "fx_restart_m", False, "a round's end, GAME OVER"),
        ("far15", "bt_restart", False, "the record after GAME OVER"), ("far34", "fl_rs", False, "a later round's end")]


@unittest.skipUnless(built(), "no build tree")
class Ways(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pre = built()
        cls.rom = Path(cls.pre + ".rom").read_bytes()
        cls.main = startup.labels(cls.pre + ".labels")

    def bank(self, far):
        lab = startup.labels(f"{self.pre}.{far}.labels")
        n = lab[far.upper() + "_BANK"] if far.upper() + "_BANK" in lab else self.main[far.upper() + "_BANK"]
        return self.rom[n * 8192:][:8192], lab

    def call(self, name):
        return b"\xCD" + self.main[name].to_bytes(2, "little")

    def test_each_way(self):
        m = self.main
        for far, name, front, what in WAYS:
            with self.subTest(what):
                code, lab = self.bank(far)
                a = lab[name] - 0xA000
                want = bytes([0x3E, m["SND_BANK"]]) + self.call("map8") + self.call("snd_init") + (self.call("pcm_front") if front else b"")
                back = bytes([0x3E, m["SPR_BANK"]]) + self.call("map8")
                if name == "x_game_init":               # (a round's: the one that its first picture follows; the test builds' 3 key has another)
                    if "gi_d42" in lab:
                        self.assertGreater(code.find(want, a, lab["gi_d42"] - 0xA000), 0, "the 3 key (D4)")
                    want += back + b"\xCD" + lab["x_st_prep"].to_bytes(2, "little")
                i = code.find(want, a, a + (1024 if name == "x_game_init" else 64))
                self.assertGreater(i, 0, f"{what} ({name}): its sound does not begin with the whole start-up")
                self.assertLess(0xA000 + i + len(want), 0xB800, name)
                self.assertIn(back, code[i + 8:i + len(want) + 12], name)
                self.assertNotIn(b"\x32" + m["mus_q"].to_bytes(2, "little"), code[a:i], name)          # no request before it

    def test_restart_leads_to_the_three(self):
        m = self.main
        code = self.rom[m["rs_det"] - 0x4000:m["rs_round"] - 0x4000 + 8]
        word = lambda n: m[n].to_bytes(2, "little")
        self.assertIn(bytes([0x3E, m["FAR9_BANK"]]) + self.call("mapa") + b"\xC3" + word("bn_entry"), code)
        self.assertIn(bytes([0x3E, m["FAR3_BANK"]]) + self.call("mapa") + self.call("front"), code)
        self.assertIn(bytes([0x3E, m["FAR2_BANK"]]) + self.call("mapa") + self.call("game_init"), code)
        self.assertEqual(sum(code[i] in (0xC3, 0xCD) and code[i + 1:i + 3] not in (word("mapa"), word("vdp_det19")) for i in range(len(code) - 2)), 3)
        for far, entry, name in (("far9", "bn_entry", "x_bonus"), ("far3", "front", "x_front"), ("far2", "game_init", "x_game_init")):
            bank, lab = self.bank(far)
            self.assertEqual(bank[m[entry] - 0xA000:][:3], b"\xC3" + lab[name].to_bytes(2, "little"), name)


# every place of the source that restarts, that runs the start-up, that asks for a tune (not a stop, not the fade), and what comes before it (docs/HW_OPL4.md 2)
RESTARTS = {"far2.asm fx_restart_m", "far15.asm bt_restart", "v9k/v9text.asm fl_rs", "v9k/v9bflow.asm fb_rs"}
STARTUPS = {"far3.asm x_front", "far3.asm fr_out", "far2.asm fx_restart_m", "far15.asm bt_restart", "gameinit_far.asm x_game_init", "v9k/v9text.asm fl_rs",
            "v9k/v9bonus.asm b9_go", "far9.asm x_bonus", "far13.asm x_ending", "v9k/v9end.asm end_in"}
TUNES = {"far3.asm fr_cycle": "x_front", "far3.asm fr_story": "x_front", "far15.asm q15_bdo2": "x_front (the name entry's $3D)",
         "far2.asm x_st_open": "x_game_init", "far2.asm x_st_after": "x_game_init", "v9k/v9boot.asm vo_sh1": "x_game_init",
         "far9.asm s01": "b9_go", "far13.asm ns1": "x_ending (the MSX2 edition's)", "v9k/v9end.asm ezx1": "end_in (the ending's $33)",
         "ed209.asm etc1": "in a round", "van.asm vts_go": "in a round", "ed25.asm e5v_on": "in a round", "ed25.asm e5f_die": "in a round", "crane.asm vts1": "in a round",
         "boss4.asm btw2": "in a round", "boss5.asm b5v_t": "in a round", "boss6.asm b6v_on": "in a round", "v9k/v9boss8.asm b6v_on": "in a round", "arrest9k.asm as32": "in a round (round 4's end; without an OPL the tune of its own, 11)",
         "far12.asm ar_s3": "in a round (the MSX2 edition's)", "opl4/oki.asm ok_jg": "in a round (the clear's jingle)", "opl4/pwdet.asm pwt_pf": "the watch: the tune playing, again",
         "opl4/pwmon.asm mky1": "a test build's sound key F3: the tune playing, again",
         "far2.asm x_flow_go": "in a round (the last life)", "far2.asm fg_over": "in a round (the MSX2 edition's)", "v9k/v9text.asm m2_over": "in a round (the last life)",
         "v9k/v9shut4.asm sh_over": "in a round (the last life)", "v9k/v9ed9.asm e9_tune": "in a round (round 9's $38 at T + 63, $39 behind ED-209's end; the fade by it too)"}


# every place that asks for a tune's fade, and who waits behind it (docs/HW_OPL4.md G4: map 1's order, nobody; tests/test_eq1s.py runs the three others)
FADES = {"v9k/v9end.asm end_go": "the last round's end: nobody and no tune of its own comes behind it (the ending's start-up does)",
         "v9k/v9ed9.asm e9_t": "round 9's boss point: nobody is waited for, the tune comes 63 ticks later whoever still waits (msx/v9k/v9ed9.asm x9_tick counts them)",
         "ed209.asm etw_go": "map 1's ED-209, after et_wait's records", "far8.asm vt_fade": "map 2's van, van.asm vt_set after vt_who's", "far11.asm b4_wait": "round 4's vehicles, after b4_who's",
         "far25.asm kr_wait": "round 5's crane, after W5_N's", "ed25.asm x_e25_vt": "not in this edition yet", "boss5.asm b5wt1": "round 7's boss, after W7_N's, 600 ticks at the most: whoever waits longer comes in with the boss's own tune on", "v9k/v9boss8.asm b6wt1": "round 8's robots, the same", "boss6.asm x_b6_vt": "not in this edition yet"}


def sources():
    for p in sorted([*(ROOT / "msx").rglob("*.asm"), *(ROOT / "msx").rglob("*.inc")]):
        n = p.relative_to(ROOT / "msx").as_posix()
        if "probe" not in n:
            yield n, p.read_text(errors="replace").splitlines()


def places(pattern, routines=()):
    """{file label: the line before} of each line that the pattern finds; the label the last one, or the last of routines"""
    out = {}
    for n, lines in sources():
        lab, prev = "-", ""
        for l in lines:
            m = re.match(r"^(\w+):\s*(.*)", l)
            if m and (not routines or f"{n} {m[1]}" in routines):
                lab = m[1]
            t = (m[2] if m else l).split(";")[0].strip()
            if re.fullmatch(pattern, t):
                out[f"{n} {lab}"] = prev
            prev = t or prev
    return out


class Places(unittest.TestCase):
    def test_restarts(self):
        self.assertEqual(set(places(r"jp\s+(\w+,)?(restart|rs_det)", RESTARTS)), RESTARTS, "a new way between two passages: docs/HW_OPL4.md section 2")

    def test_startups(self):
        self.assertEqual(set(places(r"call\s+snd_init", STARTUPS)), STARTUPS, "a start-up gone or new: docs/HW_OPL4.md section 2")

    def test_tunes(self):
        got = {k for k, before in places(r"ld\s+\(mus_q\),a").items() if not re.search(r"MQ_(STOP|FADE)", before)}
        self.assertEqual(got, set(TUNES), "a tune asked for at a new place: which start-up comes before it? docs/HW_OPL4.md section 2, then TUNES here")

    def test_fades(self):
        """a fade asked before the wait for whoever still comes leaves the round without music (test ROM 59: up to 62 s in round 2)"""
        got, v9k = {}, None
        for n, lines in sources():
            lab = "-"
            for i, l in enumerate(lines):
                m = re.match(r"^(\w+):", l)
                lab = m[1] if m else lab
                if re.match(r"\s+if V9K\b(?! == 0)", l):
                    v9k = 1
                elif re.match(r"\s+else\b", l) and v9k == 1:
                    v9k = 0                         # the MSX2 edition's half of an `if V9K`
                elif re.match(r"\s+endif\b", l):
                    v9k = None
                if v9k != 0 and re.search(r"\bld\s+a,\s*MQ_FADE\b", l.split(";")[0]):
                    got[f"{n} {lab}"] = i
        self.assertEqual(set(got), set(FADES), "a fade asked at a new place: who still waits then? docs/HW_OPL4.md G4, then FADES here")

    def test_ports(self):
        bad = [f"{n}:{i}" for n, lines in sources() if not n.startswith("opl4/") for i, l in enumerate(lines, 1)
               if re.search(r"\b(out|in)\b.*\((0?C[0-7]h|0?7[EF]h)\)|\bld\s+(bc|c),\s*0?(C[4-7]|7[EF])h\b", l.split(";")[0], re.I)]
        self.assertEqual(bad, [], "the OPL4's ports outside msx/opl4")


class Verdict(unittest.TestCase):
    """hswire.py on small logs: a right one, then each fault"""
    G = "8D6F 41904 1 22907 1"

    def log(self, skip=(), change=lambda l: l):
        st = lambda r, m: f"opl_on 42 op_fix 00 op_on 0 op_tune 0 op_fade 0 op_lvl 00 mus_q 00 snd_run 00 v9_busy 00 round {r} map {m} im 1 iff 0"
        t, out = 8.0, []
        for r, m, q in ((0, 0, 5), (1, 1, 1), (2, 2, 6), (3, 255, 8), (4, 4, 6), (5, 3, 7), (6, 255, 8), (7, 5, 1), (8, 6, 6), (9, 7, 7), (0, 0, 10)):
            t += 10
            if r not in skip:
                out.append(f"{t:.6f} M init from A18C bank 1D {st(r, m)}")
                out += [f"{t + 0.001 * k:.6f} {p} {a:02X} {v:02X} 0 {self.G}" for k, (p, a, v) in enumerate((("1", 5, 3), ("w", 0xF8, 0x1B), ("0", 0xB0, 0)), 1)]
                out.append(f"{t + 0.1:.6f} M done {st(r, m)}")
            out += [f"{t + 3:.6f} M cmd {q:02X} {st(r, m)}", f"{t + 3.01:.6f} 0 B0 2A 7 {self.G}", f"{t + 8:.6f} M cmd FF {st(r, m)}", f"{t + 8.01:.6f} 0 B0 00 7 {self.G}"]
        return [change(l) for l in out]

    def verdict(self, lines):
        return hswire.verdict(hswire.parse("\n".join(lines)))

    def test_right(self):
        self.assertEqual(self.verdict(self.log()), [])

    def test_faults(self):
        self.assertTrue(any("start-up of its own" in b and "bonus" in b for b in self.verdict(self.log(skip=(3,)))))       # test ROM 56
        for r in (4, 6, 7, 8, 9):
            self.assertTrue(any(f"round {r}" in b for b in self.verdict(self.log(skip=(r,)))))
        self.assertTrue(self.verdict(self.log(change=lambda l: l.replace(" w F8 1B", " w F8 36") if l.startswith("48.") else l)))    # another level in one of them
        self.assertTrue(self.verdict(self.log(change=lambda l: l.replace("22907", "1200"))))                                 # under the chip's wait
        self.assertTrue(self.verdict(self.log(change=lambda l: l.replace("41904 1", "41904 0"))))                            # no status read before an access
        self.assertTrue(self.verdict(self.log(change=lambda l: l.replace("op_fix 00", "op_fix 01") if "cmd 06" in l else l)))       # a deadline passed
        self.assertTrue(self.verdict([l for l in self.log() if "cmd 0A" not in l]))                                          # a passage missing from the run
        self.assertTrue(any("silent for 15.0 s" in b for b in self.verdict([l for l in self.log() if not l.startswith("61.01")])))   # a way over G1's 9.8 s


if __name__ == "__main__":
    unittest.main()
