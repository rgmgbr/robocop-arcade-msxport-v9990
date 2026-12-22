#!/usr/bin/env python3
"""The shooting range's interrupt routine (msx/v9k/v9bonus.asm b9_isr), run from a built ROM in a small Z80 beside a model of the V9990's frame
(eq1b, 2026-12-21): where every palette byte falls. For tests/test_eq1b.py, and by hand:

    rangesim.py PREFIX [FRAMES]      PRE.rom with PRE.labels, PRE.far9.bin and PRE.far9.labels: a report (exit 1: a byte where the chip draws)

The frame, in lines of 1,368 clocks (21.477 MHz) from the display's end (docs/V9990_PLAN.md TM2A; Yamaha's manual, p. 102-103): 0-13 the bottom
border, 14-35 the true vertical blank, 36-49 the top border, 50-261 the picture; the display line = k - 50, or 212 + k. In a line the picture's
part ends at clock 1276 (HR rises); from there 0-59 the right border, 60-287 the true blank, 288-343 the left border, then the next picture.
P#5's VR is 1 over lines 0-49, the borders included. The turbo R's system timer (E6h, E7h) counts beside it, 3.911 us a count, so that its two
bytes can disagree as on the machine. The times of the instructions are rough (a mean from RAM on the R800, an I/O's cost, an OTIR's byte): they
only have to spread the timer's phases over the frames. Of the V9958 only its status bytes are here (Machine.s0, s1), for a call of the routine at
its frame (Range.dead), and its interrupts at any phase to the V9990's (Both, Range.both); an OTIR is one instruction here, so an interrupt waits for
its end, up to 8 lines. tools/v9k/eq1b/bnline.tcl plays the whole round in openMSX."""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nf0"))
import z80mini  # noqa: E402

LINE = 1368 / 21.47727                  # us
STEP, IO, OTIR, COUNT = 0.36, 0.9, 1.95, 3.911
LOOP = 0x0100                           # the main program: JR $


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text(), re.M)}


class Ram:
    def __init__(self):
        self.raw = bytearray(65536)

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        self.raw[a & 0xFFFF] = v & 255


class Machine(z80mini.Z80):
    """the CPU, its clock, the V9990's frame with its two interrupts, its registers and its palette"""
    def __init__(self, mem):
        super().__init__(mem)
        self.t, self.k, self.flags, self.shadow, self.isr = 0.0, 0, 0, False, None
        self.reg, self.sel, self.inc = [0] * 64, 0, True
        self.pal = [[0, 0, 0] for _ in range(64)]
        self.held = None                # (the main program holds the interrupts until this line count)
        self.log = []                   # P#1: (frame, k, clock since the picture's end, entry)
        self.regs = []                  # P#3: (time in lines, register, value)
        self.vram = []                  # P#0: time in lines of each run's first byte
        self.lines = {}                 # (frame, display line) -> a copy of the palette as that line's picture begins, where asked
        self.want, self.seen = (), 0
        self.quiet = False              # True: a V9990 that raises no flag
        self.s0, self.s1, self.r15, self.latch = 0, 0, 0, None
        self.fill, self.ce, self.cmds = 0.0, 0.0, []    # a command's time (us), the end of the one that runs, when each began (in lines)
        self.late = 0.0                 # lines from the VI's flag to VR's rise (openMSX: 0; the chip's: not known)
        self.out, self.inp = self.write, self.read

    # --- the frame
    def lt(self):
        return self.t / LINE

    def ill(self):
        n = self.reg[10] + 256 * (self.reg[11] & 3)
        return n + 50 if n < 212 else n - 212 if n < 262 else None

    def passing(self, dt):
        self.t += dt
        while int(self.t / LINE - 252 / 1368) > self.seen:      # (a line's picture begins)
            self.seen += 1
            if self.seen % 262 - 50 in self.want:
                self.lines[self.seen // 262, self.seen % 262 - 50] = [tuple(c) for c in self.pal]
        while int(self.t / LINE) > self.k:
            self.k += 1
            k = self.k % 262
            if k == 0 and not self.quiet:
                self.flags |= 1
            if k == self.ill() and not self.quiet:
                self.flags |= 2

    def read(self, p):
        self.passing(IO)
        if p == 0x65:
            k, c = self.k % 262, (self.t / LINE % 1) * 1368
            return (0x40 if k < 50 and self.lt() % 262 >= self.late else 0) | (0x20 if c >= 1276 or c < 252 else 0) | (self.t < self.ce)
        if p == 0x66:
            return self.flags
        if p in (0xE6, 0xE7):
            return int(self.t / COUNT) >> (8 if p == 0xE7 else 0) & 255
        if p == 0x99:
            return (self.s0, self.s1)[self.r15 & 1]
        return 0xFF

    def write(self, p, v):
        self.passing(IO)
        if p == 0x66:
            self.flags &= ~v
        elif p == 0x64:
            self.sel, self.inc = v & 63, not v & 128
        elif p == 0x63:
            self.reg[self.sel] = v
            self.regs.append((self.lt(), self.sel, v))
            if self.sel == 52:
                self.ce = self.t + self.fill * (2.2 if self.reg[8] & 0x80 else 1)
                self.cmds.append(self.lt())
            if self.inc:
                self.sel = (self.sel + 1) & 63
        elif p == 0x61:
            e, c = self.reg[14] >> 2, self.reg[14] & 3
            clk = ((self.t / LINE % 1) * 1368 - 1276) % 1368
            k = int((self.t / LINE - 1276 / 1368) % 262 + 1) % 262 if clk < 92 else self.k % 262
            self.log.append((self.k // 262, k, clk, e))
            self.pal[e][c] = v
            self.reg[14] = (e + 1 & 63) << 2 if c == 2 else self.reg[14] + 1
        elif p == 0x60:
            self.vram.append(self.lt())
        elif p == 0x99:
            if self.latch is None:
                self.latch = v
            else:
                self.r15, self.latch = self.latch if v == 0x8F else self.r15, None

    # --- the instructions z80mini has not, the interrupts
    def ed(self, op):
        if op in (0xA3, 0xB3):          # OUTI, OTIR
            while True:
                v = self.m.rd(self.pair("HL"))
                self.setp("HL", self.pair("HL") + 1)
                self.r["B"] = (self.r["B"] - 1) & 255
                self.passing(OTIR - IO)
                self.out(self.r["C"], v)
                if op == 0xA3 or not self.r["B"]:
                    break
            self.zf = int(not self.r["B"])
        elif op == 0x4D:                # RETI
            self.pc = self.pop()
        else:
            super().ed(op)

    def one(self):
        """an instruction, or the interrupt's call before it"""
        if self.held is not None and self.lt() >= self.held:
            self.held, self.iff = None, 1
        if self.iff and not self.shadow and self.flags & self.reg[9]:
            self.iff = 0
            self.push(self.pc)
            self.pc = self.isr
            self.passing(2)
            return
        if self.pc == LOOP and (self.shadow is False):
            # the main program waits: on to the next line that can bring anything
            nxt = min(x for x in (self.held, self.k + 1) if x is not None)
            self.passing(max(nxt * LINE - self.t, 0) + 0.01)
            return
        ei = self.m.rd(self.pc) == 0xFB
        self.step()
        self.passing(STEP)
        self.shadow = ei


class Both(Machine):
    """the same machine with the V9958's interrupts: its blank and the effects' refill lines (msx/sound.asm pcm_schf), `phase` lines after the V9990's
    frame (on a real machine each chip has its own crystal: every phase comes)"""
    LINES = (2, 43, 86, 128, 170)                               # (Range puts the build's own there)

    def __init__(self, mem):
        super().__init__(mem)
        self.phase, self.vb, self.fh, self.line, self.on = 0.0, 0, 0, None, False

    def passing(self, dt):
        super().passing(dt)
        n = int(self.t / LINE - self.phase)
        for i in range(n if self.line is None else self.line, n) if self.on else ():
            self.vb |= (i + 1) % 262 == 212
            self.fh |= (i + 1) % 262 in self.LINES
        self.line = n

    def read(self, p):
        if p != 0x99:
            return super().read(p)
        self.passing(IO)
        if self.r15 & 1:
            v, self.fh = int(self.fh), 0
        else:
            v, self.vb = 0x80 if self.vb else 0, 0
        return v

    def one(self):
        if self.iff and not self.shadow and (self.vb or self.fh):
            self.iff = 0
            self.push(self.pc)
            self.pc = self.isr
            self.passing(2)
        elif self.pc == LOOP and not self.shadow:
            self.passing(LINE / 8)
            if self.iff and self.flags & self.reg[9]:
                super().one()
        else:
            super().one()


class Range:
    """the round's state as the range shows it, from the ROM's own code and tables"""
    def __init__(self, prefix, play=1, machine=Machine):        # play 0: the texts' state (READY, TIME OVER), one change amid the picture
        self.main, self.l = labels(prefix + ".labels"), labels(prefix + ".far9.labels")
        rom = Path(prefix + ".rom").read_bytes()
        m = self.m = Ram()
        b = self.l["V9BT_BANK"] * 8192
        m.raw[0x8000:0xA000] = rom[b:b + 8192]
        far = Path(prefix + ".far9.bin").read_bytes()
        m.raw[0xA000:0xA000 + len(far)] = far
        c = self.c = machine(m)
        l = self.l
        at, n = l["b9r_rom"], l["B9R_LEN"]
        m.raw[l["B9R_AT"]:l["B9R_AT"] + n] = m.raw[at:at + n]
        m.raw[LOOP:LOOP + 2] = b"\x18\xFE"
        if machine is Both:
            snd = labels(prefix + ".snd.labels")
            t = rom[self.main["SND_BANK"] * 8192 + snd["pcm_schf"] - 0x8000:][:2 * self.main["PCM_NEV"]]
            c.LINES = tuple(sorted({v or self.main["FR_R19S"] for v in t[1::2]}))
        c.isr = l["B9R_AT"]
        for k in ("snd_isr", "pcm_fline", "pcm_vbl_go", "map8"):
            c.traps[self.main[k]] = lambda z: None
        c.sp = 0xCF00
        c.iff = 0
        c.call(l["b9_mkr"])
        m.raw[l["b9_spt"]] = l["B9_S0"] >> 8
        m.raw[l["b9_pst"]] = play
        c.call(l["b9_ptr"])
        m.raw[l["b9_cur"]:l["b9_cur"] + 8] = m.raw[l["b9_nxt"]:l["b9_nxt"] + 8]
        m.raw[l["b9_ras"]] = 1
        m.raw[l["b9_nsat"]] = 60
        c.reg[9] = 3
        c.reg[10] = 0
        m.raw[l["b9_hn"]] = 4           # (as b9_in leaves it; test ROM 59: the same as three)
        c.t, c.k, c.seen, c.log, c.regs, c.vram = 252 * LINE, 252, 251, [], [], []

    def rows(self, n):
        a = self.l["B9_RL"]
        self.m.raw[a] = n
        for i in range(n):
            self.m.raw[a + 1 + 3 * i:a + 4 + 3 * i] = bytes((i, 0, self.l["B9_NA"] >> 8))

    def picture(self, rows=1, colours=None):
        """a new picture ready for the next blank: its rows, 192 bytes of colours where asked"""
        a = self.l["B9_PL"]
        self.rows(rows)
        self.m.raw[a] = 0
        if colours:
            self.m.raw[a:a + 195] = bytes((1, 0, 192)) + bytes(colours)
        self.m.raw[self.l["b9_rdy"]] = 1

    def run(self, frames, new=lambda i: 1, hold=lambda i: 0):
        """frames of the V9990 with the main program waiting; hold(i): the lines for which it holds the interrupts from 2 lines before the VI"""
        c = self.c
        c.pc = LOOP
        c.iff, c.shadow = 1, False
        for i in range(frames):
            if new(i):
                self.picture(*(new(i) if isinstance(new(i), tuple) else (1,)))
            end = (c.k // 262 + 1) * 262 + 252
            while c.lt() < end or c.pc != LOOP:
                if hold(i) and c.held is None and c.k % 262 == 260 and c.pc == LOOP and c.k < end - 200:
                    c.iff, c.held = 0, c.k + hold(i)
                c.one()
        return c


    def go(self, at, stop, frames=12):
        """the main program from the label `at` to the label `stop`, the interrupts on; False: not there after so many frames"""
        c, end = self.c, self.c.k + 262 * frames
        c.pc, c.iff, c.shadow = self.l[at], 1, False
        while c.pc != self.l[stop] and c.k < end:
            c.one()
        return c.pc == self.l[stop]

    def way_in(self, fill):
        """b9_in from the text's display-off (just after a frame's interrupt, frame 0) to the round's first step, a command taking `fill` ms (twice
        as long with the display on: openMSX's fill of the text page takes 18 and about 40): when, in frames, came the first change of the page (its
        names, colours, registers; the fill of the black text page with black is none), the display on, and the blank that wrote the range's 144
        bytes of colours (None: not yet there at the first step, whose picture then takes their place: they are lost)"""
        c, l, m = self.c, self.l, self.m
        for k in ("b9_ras", "b9_rdy", "b9_ldg", "b9_hn"):
            m.raw[l[k]] = 0
        c.reg[8], c.reg[9], c.fill, c.ce = 2, 1, fill * 1000, 0.0
        c.t, c.k, c.seen, c.flags = (262 + 0.7) * LINE, 262, 261, 0
        c.log, c.regs, c.vram, c.cmds = [], [], [], []
        if not self.go("b9_in", "bn_init", 40):
            raise RuntimeError("b9_in: no end")
        on = [t for t, r, v in c.regs if r == 8 and v & 0x80]
        first = min([c.vram[0], min(t for t, r, v in c.regs if r != 8 and r < 32)] + [f * 262 + k for f, k, clk, e in c.log[:1]])
        n = Counter(f for f, k, clk, e in c.log if k < 50 and f * 262 + k > on[0])
        own = min((f for f in n if n[f] >= 144), default=None)
        return first / 262 - 1, on[0] / 262 - 1, None if own is None else own - 1

    def both(self, phase, frames=6, refill=900, blank=420, music=5700):
        """frames with a picture each and both chips' interrupts (machine Both), the V9958's `phase` lines after the V9990's; its refill, the effects at its
        blank and the music burn so many us, the music with the interrupts on (msx/isr.asm snd_isr), the others as the round's routine leaves them. The
        longest stretch with the interrupts off, in lines; whether the main program, its stack and the routine's own state are left as they were; how
        many of the pictures were shown"""
        c, l, m = self.c, self.l, self.m.raw

        def burn(us):                           # LD BC,n; DEC BC; LD A,B; OR C; JR NZ
            n = max(1, int(us / 4 / STEP))
            return bytes((1, n & 255, n >> 8, 0x0B, 0x78, 0xB1, 0x20, 0xFB))
        for k, at, code in (("pcm_fline", 0x6000, burn(refill)), ("pcm_vbl_go", 0x6020, burn(blank)),
                            ("snd_isr", 0x6040, bytes((0x21, 0xF0, 0x5F, 0x7E, 0x34, 0xB7, 0xC0, 0xFB)) + burn(music) + bytes((0xF3, 0xAF, 0x32, 0xF0, 0x5F)))):
            del c.traps[self.main[k]]
            m[self.main[k]:self.main[k] + 3] = bytes((0xC3, at & 255, at >> 8))
            m[at:at + len(code) + 1] = code + b"\xC9"
        c.isr = self.main["ISR_RAM"]
        m[c.isr:c.isr + 3] = bytes((0xC3, l["B9R_AT"] & 255, l["B9R_AT"] >> 8))
        c.phase, c.on, c.line = phase, True, None
        c.pc, c.iff, c.shadow = LOOP, 1, False
        for r, v in (("BC", 0x1234), ("DE", 0x5678), ("HL", 0x9ABC)):
            c.setp(r, v)
        c.r["A"] = 0x5A
        sp, n, since, worst = c.sp, m[l["b9_shn"]], None, 0.0
        for i in range(frames):
            self.picture(1 + i % 4)
            end = (c.k // 262 + 1) * 262 + 200
            while c.k < end or c.pc != LOOP or c.sp != sp:
                was = c.iff
                c.one()
                if was and not c.iff:
                    since = c.t
                elif c.iff and since is not None:
                    worst, since = max(worst, (c.t - since) / LINE), None
                if c.k > end + 524:
                    raise RuntimeError(f"phase {phase}: the main program does not go on")
        kept = [c.pair(r) for r in ("BC", "DE", "HL")] == [0x1234, 0x5678, 0x9ABC] and c.r["A"] == 0x5A and c.iff == 1
        kept = kept and m[c.isr + 1] + 256 * m[c.isr + 2] == l["B9R_AT"] and not m[l["b9_busy"]] and not m[l["b9_rdy"]]
        return worst, kept, m[l["b9_shn"]] - n & 255

    def dead(self, frames):
        """a V9990 that raises no interrupt flag any more: the round's clock (vbl_count) after each of so many V9958 frames"""
        c, out = self.c, []
        c.quiet, c.flags, c.s0, c.s1 = True, 0, 0x80, 0
        for _ in range(frames):
            c.iff = 0
            c.call(c.isr)
            out.append(self.m.raw[self.main["vbl_count"]])
            c.passing(262 * LINE)
        return out


def timer(prefix, far, label, skip, stop):
    """The word that the code of `label` (its first `skip` bytes left out) reads from the system timer, run to the bytes `stop`, at 512 phases
    around a carry from the low byte into the high one: the worst error in counts"""
    l = labels(f"{prefix}.{far}.labels")
    m = Ram()
    b = Path(f"{prefix}.{far}.bin").read_bytes()
    m.raw[0xA000:0xA000 + len(b)] = b
    worst = 0
    for i in range(512):
        c = Machine(m)
        c.sp, c.iff, c.pc = 0xCF00, 0, l[label] + skip
        c.t = (0x3500 - 4) * COUNT + i * 6 * COUNT / 512
        n = 0
        while m.raw[c.pc:c.pc + len(stop)] != stop:
            c.step()
            c.passing(STEP)
            n += 1
            if n > 200:
                raise RuntimeError(f"{label}: no end")
        worst = max(worst, abs(c.pair("HL") - int(c.t / COUNT)))
    return worst


def drawn(k, clk):
    """a palette byte at the frame's line k, clk clocks after the last picture's end: does the chip draw then"""
    return not (14 <= k <= 35 or 60 <= clk < 288)


def display(k):
    return k - 50 if k >= 50 else k + 212


def report(prefix, frames=400):
    r = Range(prefix)
    c = r.run(frames, new=lambda i: (1, None) if i % 23 else 0)
    first, bad = {}, Counter()
    for f, k, clk, e in c.log:
        if k < 50:
            first.setdefault(f, k)
        if drawn(k, clk):
            bad[f] += 1
    e = [k for k in first.values() if k < 14]
    print(f"{prefix}: {frames} frames; the blank's palette begins at display line {display(min(first.values()))} to {display(max(first.values()))}; "
          f"{len(e)} frames ({100 * len(e) / len(first):.1f} %) begin in the drawn border; {len(bad)} frames with a byte where the chip draws")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    raise SystemExit(report(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 400))
