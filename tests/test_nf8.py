"""Step nf8 (2026-12-19): what the check of round 5's crane, its end and its sound beside the arcade's every tick mended, run in a small Z80
(tools/v9k/nf0/z80mini.py) from the newest build's own banks. Every check here is also given a wrong input, and must refuse it.

- the enemies' bullets (msx/v9k/v9r5.asm m4_bul): the last slot in front, each bullet's muzzle flash in front of it (MAME n5q, n5n 3816);
- the cells of the bullets, their flashes and their sparks one pixel right and down of round 4's (tools/v9k/nf3/nf3_sprites.py BULLETS), his own
  shots' star where it was;
- a shot of his spent in the tick of the picture is drawn at its last place, every weapon's with a star (msx/v9k/v9mach5.asm m5_sh);
- his shot's star at the shot's place and not a step on (msx/v9k/v9gate5.asm j5i_pk);
- his green: what his parts take from the arcade's count of 8 (msx/v9k/v9r5.asm m4r_g);
- tools/v9k/nf8/e8arc.py's boxes round what differs; tools/v9k/nf8/e8last.py's judgement of the three runs."""
import importlib.util
import random
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


N4 = load("nf8_test_nf4", ROOT / "tests" / "test_nf4.py")
Case = N4.Shots.__mro__[1]                                                  # (the pieces of round 5's page 0 in the small Z80)


class Bullets(Case):
    def slots(self, r, w):
        """EB_N slots in use or free: [(slot, type, direction, x, y, spark, steps)]"""
        L, out = self.L, []
        for i in range(L["EB_N"]):
            a = L["eb_tab"] + L["EB_LEN"] * i
            t = r.choice((0, 1, 2, 2, 5, 3, 7))
            w.wr(a, t)
            if not t:
                continue
            d, x, y, sp = r.randrange(0, 18), r.randrange(300, 1700), r.randrange(300, 900), r.random() < 0.3
            for k, v in ((1, d), (3, x), (4, x >> 8), (6, y), (7, y >> 8), (12, 3 * sp), (13, 1)):
                w.wr(a + k, v)
            out.append((i, t, d, x, y, sp))
        return out

    def want(self, slots, flash_first=True, last_first=True):
        g, out = self.g, []
        for i, t, d, x, y, sp in (reversed(slots) if last_first else slots):
            if t in (3, 7):
                out.append(["past the gunmen's", i])
            elif sp:
                out.append([g["M4_SPARK"] + (5 <= d <= 8), x, y, 0])
            elif d < 16:
                q = [["its flash", i]] * (t < 3) + [[g["P4_EBD_BASE"] + d + 16 * (t == 5), x, y, 0]]
                out += q if flash_first else q[::-1]
        return out

    def test_the_last_slot_and_the_flash_in_front(self):
        r, g, L, told = random.Random(8), self.g, self.L, [0, 0]
        for _ in range(400):
            w = self.world()
            slots = self.slots(r, w)
            c = self.cpu(w)
            at = lambda: (c.ix - L["eb_tab"]) // L["EB_LEN"]                                                  # noqa: E731
            own = lambda k: w.rd(c.ix + k)                                                                    # noqa: E731
            c.traps[g["X31_obu_flash"]] = lambda _: c.log.extend([["its flash", at()]] * (own(0) < 3 and not own(12) and own(1) < 16))   # (its own tests)
            c.traps[g["H4_EB"]] = lambda _: c.log.append(["past the gunmen's", at()])
            c.call(g["m4_bul"])
            self.assertEqual(c.log, self.want(slots))
            told[0] += c.log != self.want(slots, flash_first=False)
            told[1] += c.log != self.want(slots, last_first=False)
        self.assertGreater(min(told), 390)

    def test_their_cells_stand_a_pixel_right_and_down(self):
        e, o, d = self.c.e, self.c.o, self.c.d
        place = lambda n: {(ox, oy) for _, _, _, ox, oy in d.rec(d.ent[n])}                                   # noqa: E731
        for base, n in ((e["V9_EBD_BASE"], 32), (e["V9_EBF_BASE"], 16), (o["N3_SPARK"], 4)):
            for k in range(n):
                q = place(base + k)
                self.assertTrue(q)
                self.assertTrue(all(x % 16 == 9 and y % 16 == 9 for x, y in q), (base + k, q))                 # (-7 and not -8)
        self.assertEqual(place(e["V9_EB_BASE"] + 8), {(-8, -8)})                                           # his own shots' star


class Spent(Case):
    def test_the_shot_of_the_tick_that_spent_it(self):
        L, g, e, r, n = self.L, self.g, self.c.e, random.Random(3), 0
        for code in range(32):
            for f in (0x00, 0x03, 0x43, 0x4B, 0x83, 0xC3, 0xCB):                                           # (bits 7 and 6: spent in this very tick)
                w = self.world()
                for k in range(32):
                    w.wr(L["shot_kind3"] + k, k % 5)
                x, y = r.randrange(300, 1700), r.randrange(300, 900)
                w.wr(L["pk_f"], f)
                w.ww(L["pk_x"], x)
                w.ww(L["pk_y"], y)
                w.wr(L["sk_c"], code)
                c = self.cpu(w)
                c.call(g["H4_SH"])
                rec = e["V9_W1_BASE"] + code - 16 if code >= 16 else e["V9_SH_BASE"] + code % 5
                want = [[rec, x, y, 0]] if f >= 0xC0 else []
                self.assertEqual(c.log, want, (code, f))
                self.assertNotEqual(c.log, [[rec + 1, x, y, 0]])
                n += len(want)
        self.assertEqual(n, 64)

    def test_the_star_at_the_shots_place(self):
        pre, L = N4.built(), self.L
        rom = Path(f"{pre}.rom").read_bytes()
        bank = rom[L["FAR43_BANK"] * 8192:][:8192]
        word = lambda v: bytes((v & 255, v >> 8))                                                             # noqa: E731
        code = re.compile(re.escape(b"\x21" + word(L["pk_f"]) + b"\xCB\x9E") + b"(?s:.{19})" + re.escape(b"\xCD" + word(L["pk_tick"]) + b"\xCD" + word(L["shots_move"])))
        self.assertEqual(len(code.findall(bank)), 1)                                                        # ld hl,pk_f / res 3,(hl) / (hw63p: the turned star's
        #                                                                                                     mark, 19 bytes: tests/test_hw63p.py) / call pk_tick
        self.assertEqual(len(code.findall(bank.replace(b"\xCB\x9E", b"\xCB\x96"))), 0)
        for f in (0xCB, 0xC3, 0x8B, 0):                                                                     # what pk_tick is given, then: bit 3 a step on
            w = N4.World()
            at = code.search(bank).start()
            w.raw[0x8000:0x8006] = bank[at:at + 6]
            w.wr(0x8005, 0xC9)
            w.wr(L["pk_f"], f)
            c = N4.z80mini.Z80(w)
            c.sp = 0xF000
            c.call(0x8000)
            self.assertEqual(w.rd(L["pk_f"]), f & 0xF7)


class Green(Case):
    def after(self, body, flash, count, hurt):
        """m4r_g with the count that the drawer found, the rules' count now: (is he green, A, the rules' count, the drawer's)"""
        g, w = self.g, self.world()
        w.wr(self.L["r_body"], body)
        w.wr(self.L["r_flh"], flash)
        w.wr(self.L["r_hurt"], hurt)
        w.wr(g["hurt9"], 0xEE)
        c = self.cpu(w)
        c.r["A"] = count
        c.call(g["m4r_g"])
        return not c.zf, c.r["A"], w.rd(self.L["r_hurt"]), w.rd(g["hurt9"])

    def test_what_his_parts_take(self):
        self.assertEqual(self.after(0xFF, 0, 0, 0)[0], False)                                              # no hit: not green, nothing touched
        for count in range(1, 9):
            self.assertEqual(self.after(0x1C, 1, count, count - 1), (True, 1, count - 1, 0xEE))            # a whole body: the rules' one a tick
            for flash, more in ((0, 1), (2, 1), (1, 2), (3, 2)):                                           # legs and torso, and his gun's flash (bit 0)
                left = max(0, count - 1 - more)
                self.assertEqual(self.after(0xFF, flash, count, count - 1), (True, 1, left, left))
            self.assertEqual(self.after(0xFF, 1, count, 8), (True, 1, 8, 0xEE) if count != 9 else None)    # a hit in this very tick: its own count

    def test_how_long_he_is_green(self):
        """a tick a picture, from the hit on: the arcade's count less one for each part that it draws, while it is over 0"""
        def ticks(parts):
            """the arcade's: PARTS(t) drawn in tick t"""
            n, t = 8, 0
            while n > 0:
                n -= parts(t)
                t += 1
            return t

        def port(body, flash):
            hurt, t = 8, 0
            while hurt:
                count, hurt = hurt, hurt - 1                                                              # (the rules' tick; the drawer's count is the old one)
                green, _, hurt, _ = self.after(body(t), flash(t), count, hurt)
                self.assertTrue(green)
                t += 1
            return t
        whole, two, shot = (lambda t: 0x1C), (lambda t: 0xFF), (lambda t: 1 if t == 0 else 0)
        self.assertEqual(port(whole, lambda t: 0), ticks(lambda t: 1))
        self.assertEqual(port(two, lambda t: 0), ticks(lambda t: 2))
        self.assertEqual(port(two, shot), ticks(lambda t: 3 if t == 0 else 2))
        for k in range(1, 8):                                                                             # thrown back for K ticks, then on his feet
            self.assertEqual(port(lambda t, k=k: 0x1C if t < k else 0xFF, lambda t: 0), ticks(lambda t, k=k: 1 if t < k else 2), k)
        self.assertNotEqual(port(two, lambda t: 0), 8)


class Boxes(unittest.TestCase):
    @unittest.skipIf(N4.np is None, "no numpy")
    def test_one_box_for_what_lies_together(self):
        np = N4.np
        sys.path[:0] = [str(ROOT / "tools/v9k/nf8")]
        if not N4.READY:
            self.skipTest("no build tree with map 3")
        E = load("nf8_e8arc", ROOT / "tools/v9k/nf8/e8arc.py")
        d = np.zeros((212, 256), bool)
        d[10:20, 30:34] = True
        d[21:23, 35:40] = True                                                                              # within 8 px: the same one
        d[100, 200] = True
        self.assertEqual(E.blobs(d), [(50, 30, 10, 40, 23), (1, 200, 100, 201, 101)])
        self.assertEqual(E.blobs(d & False), [])



class Last(unittest.TestCase):
    """tools/v9k/nf8/e8last.py: what it takes for right, and what it must not"""

    def test_the_judge(self):
        j = load("nf8_e8last", ROOT / "tools/v9k/nf8/e8last.py").judge
        arc = "RUN beside n5q (the crane at 2488): {} ticks compared, {} the same in every pixel"
        row = "{} {{'frames': {}, 'torn': 0}} | frames that are no picture of the play: []\n   the last picture 1-1 (1) | faults: {} {}\n"
        win = "{}: 171 frames, 19 before; closing 62, black 17, opening 64, after 9; he in the opening: body FFh; {}\n"
        right = {"n5q": arc.format(1437, 1437), "sounds": "ticks 1-3926: the arcade sends 715, the port asks 760; 0 asked with the ring full",
                 "n5n": "".join(row.format(n, k, "[]", 0) for n, k in (("switch", 170), ("death", 262), ("clear", 830))),
                 "e_crowd": "".join(win.format(n, "every frame right") for n in ("crowd1", "crowd2", "crowdh"))}
        for k, v in right.items():
            self.assertTrue(j(k, v)[0], k)
            self.assertFalse(j(k, "")[0], k)                                # (a run that is not there)
        for k, v in (("n5q", arc.format(1437, 1436)), ("n5q", arc.format(900, 900)), ("sounds", right["sounds"].replace("; 0 asked", "; 10 asked")),
                     ("n5n", right["n5n"].replace("[] 0\n", "[('torn', 12)] 1\n", 1)), ("n5n", right["n5n"].replace("830", "400")),
                     ("e_crowd", right["e_crowd"].replace("every frame right", "he in black\n  WRONG 3: []", 1))):
            self.assertFalse(j(k, v)[0], (k, v))


del Case                                                                    # (it holds no test of its own)

if __name__ == "__main__":
    unittest.main()
