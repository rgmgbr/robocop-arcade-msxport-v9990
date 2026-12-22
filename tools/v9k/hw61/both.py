"""An effect's ring under both video chips' interrupts, nested as in the game (hw61xs, 2026-12-22): the sound bank's own code of a build, in ring.py's small Z80 with
a clock, and round it a model of what ring.py leaves out:

- the V9990's frame interrupt and its blank's work (vi_work lines with the interrupts on, every second frame of a picture's), nested where msx/v9k/v9boot.asm v9_gate
  or a phrase lets it in; its line interrupts (bands: the line, its lines with the interrupts off) as ring.py's;
- the music left to that work's end (V9_BUSY: msx/isr.asm iv_clock), its tick's length frame by frame (tick), its refills between two channels and at both ends;
- the OPL4's phrases ($3E-$4F): at the VBL as test ROM 60 and 7dd79632 have them (their own code, a register 57 us), or in the music's tick (ok_play: 9.3 lines each);
- the V9958's line interrupts by the line that R#19 names: one armed for a line that has gone by comes a frame later;
- the V9958's other interrupts sent back by the gate with the interrupts off.

Every sample that the ring gets keeps its place in the ROM, so a sample heard that is not its forerunner's next is told: old (played before) or left out. Not modelled:
the main program's own stretches with the interrupts off, 50 Hz, the front.

  both.py PREFIX [--round 1|2] [--step 4] [--voices 1] [--work 60] [--tick 20] [--opl 0|1]"""
import argparse
import bisect
import random
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "nf0")]
import ring  # noqa: E402
import z80mini  # noqa: E402

LINE, SAMPLE, FRAME = ring.LINE, ring.SAMPLE, 262
BANDS = {1: ((30, 17), (196, 13), (227, 2)), 2: ((30, 11), (183, 13), (227, 2))}      # round 1's; rounds 2, 4 and 5's
VOICE = 9.3                                                     # lines: an OPL4 phrase's start (seven registers)


class Mem:
    def __init__(s, c): s.raw, s.c, s.last = bytearray(65536), c, 0
    def rd(s, a):
        s.last = a & 0xFFFF
        return s.raw[a & 0xFFFF]
    def wr(s, a, v): s.c.write(a & 0xFFFF, v)

class Sim(z80mini.Z80):
    def __init__(self, build, phase=0, bands=((30, 17), (196, 13), (227, 2)), vi_off=2.5, vi_work=60, pics=2, tick=lambda n: 8.0, req=lambda n: (), opl=0, seed=1, drift=0.0, din=0.0):
        super().__init__(Mem(self), self.port)
        self.b, self.L = build, build.lab
        self.t = 0.0; self.bands, self.vi_off, self.vi_work, self.pics = bands, vi_off, vi_work, pics
        self.phase, self.drift, self.tickf, self.reqf, self.opl = phase, drift, tick, req, opl
        self.rnd = random.Random(seed); self.din = din
        L, r = self.L, self.m.raw
        s = L["SND_BANK"] * 8192
        r[0x8000:0x9800] = build.rom[s:s + 0x1800]
        self.bank = 0
        self.inp = self.look
        self.traps = {L["pcm_back"]: lambda c: None, L["x_snd_tick"]: lambda c: None}
        if "wv_w" in L and opl: self.traps[L["wv_w"]] = self.wvw
        self.reg = None; self.r19 = None; self.fh = False; self.vb = False; self.dfm = 0; self.copy = False
        self.v9q = []; self.vk = -1; self.vi = False; self.hi = []          # V9990's pending
        self.depth = 0; self.busy = 0; self.due = False
        self.w = [[] for _ in range(32)]; self.zeros = []; self.vol = []
        self.late = []; self.log = []; self.nframe = 0; self.old = self.skip = 0
        p = L["pcm_s"]
        r[p + 9:p + 13], r[p + 17], r[p + 8] = bytes([2, 0, 0, 4]), 5, 0x40
        r[L["pcm_tab"]:L["pcm_tab"] + 2] = L["pcm_sch"].to_bytes(2, "little")
        r[L["r19_adj"]], r[L["cpu_r8"]] = 256 - 34, 1
        r[L["opl_on"]] = opl
        for a in ("ISR_RAM", "isr_head"): r[L[a]:L[a] + 3] = bytes([0xC3, 0, 0xD0])
        self.gmsk = L.get("V9_GMSK")
        if self.gmsk: r[self.gmsk] = 3
        self.sp = 0xC800
        self.nextv = 212 * LINE; self.arm = None; self.inref = False
        self.gen_v9(0)
        self.iff = 1
    # --- time
    def gen_v9(self, k):
        """the V9990's frame k: its events (time, kind, lines)"""
        ph = self.phase + self.drift * k
        base = (k * FRAME + ph) * LINE
        ev = [(base + a * LINE, "H", n) for a, n in self.bands] + [(base + 212 * LINE, "V", k)]
        self.v9q += sorted(ev); self.vk = k
    def look(self, p):
        n = int(self.t * 3.579545 / 14)
        self.t += 0.6
        return n >> {0xE6: 0, 0xE7: 8}.get(p, 24) & 255
    def port(self, p, v):
        if p == 0x99:
            self.t += 8.7
            if self.reg is None: self.reg = v; return
            if v == 0x80 + 19: self.arm_line(self.reg)
            self.reg = None
    def arm_line(self, v):
        line = (v + 0) & 255                                    # (R#19 = the line + r19_adj's: the ROM's own sum; r19_adj 256 - 34 as in play: the V9958's own line)
        t = (int(self.t // (FRAME * LINE)) * FRAME + line + 0.9) * LINE
        if t <= self.t:
            t += FRAME * LINE
        self.arm, self.armv = t, line
    def poll(self):
        """what has come by now"""
        while self.v9q[0][0] <= self.t:
            t, k, n = self.v9q.pop(0)
            if k == "H": self.hi.append(n)
            else: self.vi = n + 1
            if len(self.v9q) < 3: self.gen_v9(self.vk + 1)
        if self.nextv <= self.t: self.vb, self.vbt, self.nextv = True, self.nextv, self.nextv + FRAME * LINE
        if self.arm is not None and self.arm <= self.t:
            self.fh, self.fht = True, self.arm; self.arm += FRAME * LINE
    def next_ev(self):
        return min(self.v9q[0][0], self.nextv, self.arm if self.arm is not None else 1e18)
    # --- inside the sound bank's code: an instruction at a time
    def hold(self):
        if not self.iff or not self.inref: return
        self.poll()
        gated = self.m.raw[self.L["ISR_RAM"] + 1] | self.m.raw[self.L["ISR_RAM"] + 2] << 8 == self.L["V9_GATE"]
        if not gated: return
        m = self.m.raw[self.gmsk] if self.gmsk else 2 if "sr_now" in self.L else 3     # (38a7a2ba: the gate lets the line alone in, always)
        while self.hi or self.vi:
            if not (self.hi and m & 2 or self.vi and m & 1): break
            self.t += 8                                         # the entry and the gate
            while self.hi: self.t += self.hi.pop(0) * LINE
            if self.vi:                                         # (with the line's flag the frame's too: v9_irq serves both)
                n, self.vi = self.vi, False
                self.t += self.vi_off * LINE
                if n % self.pics == 0:
                    t1 = self.t + self.vi_work * LINE
                    self.log.append(("work inside", self.t, m))
                    while self.t < t1:                          # its line interrupts nest; the V9958's come back with them off
                        self.t = min(t1, max(self.t, self.next_ev())); self.poll()
                        while self.hi and self.t < t1: d = self.hi.pop(0) * LINE; self.t += d; t1 += d
            self.poll()
        if (self.fh or self.vb) or (self.vi and not m & 1):     # V9_GATE sends any other back with the interrupts off
            self.t += 4; self.iff = 0
    def step(self):
        self.hold()
        self.t += 1
        r = self.m.raw
        self.copy = r[self.pc] == 0xED and r[self.pc + 1 & 0xFFFF] in (0xB0, 0xA0)
        super().step()
        self.copy = False
    def ed(self, op):
        if op != 0xC3: return super().ed(op)
        v = self.pair("HL") * self.pair("BC")
        self.setp("DE", v >> 16); self.setp("HL", v); self.cf = int(v > 0xFFFF); self.t += 5
    def wvw(self, c):
        self.t += 0.9 * LINE                                    # a register's select and data (57 us), the interrupts off
    def write(self, a, v):
        r = self.m.raw
        if self.copy: self.t += 1.5; self.hold()
        if 0x9840 <= a < 0x9860:
            self.w[a - 0x9840].append((self.t, self.bank * 6080 + self.m.last - 0xA000 if self.copy else -1))
        elif a in (0x9884, 0x9885) and self.dfm & 0x20:
            if a == 0x9885: self.zeros.append(self.t)
        elif a == 0x988C: self.vol.append((self.t, v))
        elif a == 0x98E0: self.dfm = v
        elif a == 0xB000:
            r[0xA000:0xC000] = self.b.rom[v * 8192:v * 8192 + 8192]; self.bank = v; return
        if a < 0x8000 or a >= 0xC000 or 0x9800 <= a < 0x9900: r[a] = v
    # --- the contexts
    def refill(self, entry):
        self.inref = True; self.iff = 0
        old = self.sp
        self.call(self.L[entry])
        self.sp = old
        self.inref = False; self.iff = 0
    def serve(self):
        """interrupts on: everything that waits, the V9990's first"""
        while True:
            self.poll()
            if self.hi or self.vi:
                self.t += 8
                while self.hi: self.t += self.hi.pop(0) * LINE
                if self.vi:
                    n, self.vi = self.vi, False
                    self.t += self.vi_off * LINE
                    if n % self.pics == 0 and not self.busy:
                        self.busy = 1
                        self.run(self.vi_work * LINE)
                        self.busy = 0
                        if self.due: self.due = False; self.music()
                continue
            if self.fh:
                self.fh = False
                r = self.m.raw; L = self.L
                ours = r[L["ISR_RAM"] + 1] | r[L["ISR_RAM"] + 2] << 8 == L["PCM_ISR"]
                self.t += 35 if ours else 25
                if self.on(): self.late.append(((self.t - self.fht) / LINE, "line" if ours else "split"))
                self.refill("x_pcm_lf" if ours else "j_pcm_split")
                self.t += 20
                continue
            if self.vb:
                self.vb = False; self.nframe += 1
                self.t += 25
                r, L = self.m.raw, self.L
                for c in self.reqf(self.nframe):
                    q = r[L["sfx_qt"]]; r[L["sfx_qb"] + q] = c; r[L["sfx_qt"]] = q + 1 & 7
                if self.on(): self.late.append(((self.t - self.vbt) / LINE, "vbl"))
                self.refill("j_pcm_vbl")
                self.t += 10
                if self.busy: self.due = True
                else: self.music()
                continue
            return
    def on(self): return self.m.raw[self.L["pcm_s"]] in (1, 4)
    def run(self, us):
        """a stretch of code with the interrupts on (the blank's work, a part of the music, the main program): nested interrupts make it longer"""
        left = us
        while left > 0:
            self.serve()
            e = self.next_ev()
            d = min(left, max(e - self.t, 0) + 0.01)
            self.t += d; left -= d
        self.serve()
    def music(self):
        if self.m.raw[self.L["SND_RUN"]]:                       # a tick runs: one more due
            self.m.raw[self.L["SND_RUN"]] += 1; return
        self.m.raw[self.L["SND_RUN"]] = 1
        n = self.tickf(self.nframe) * LINE
        r = self.m.raw; x = self.L.get("x_snd_run")
        first = x and r[x] == 0xCD and r[x + 1] | r[x + 2] << 8 in (self.L.get("sr_due"), self.L.get("sr_now"))
        fl = r[x + 1] | r[x + 2] << 8 if x else 0
        while True:
            if first:                                           # (the mend: the tick begins with a refill if one is due)
                self.serve(); self.inref = True; self.iff = 1; self.call(fl); self.inref = False; self.iff = 1
            if self.opl and "ok_play" in self.L:                # (38a7a2ba) the phrases that the VBL took, here: 9.3 lines each with the interrupts on, a refill behind each
                q, h = self.L["ok_qh"], self.L["sfx_qh"]
                while r[q] != r[h]:
                    c = r[self.L["sfx_qb"] + (r[q] & 7)]; r[q] = r[q] + 1 & 7
                    if 0x3E <= c < 0x50: self.run(VOICE * LINE)
                    self.serve(); self.inref = True; self.iff = 1; self.call(self.L["sr_now"]); self.inref = False; self.iff = 1
            for k in range(9):
                self.run(n / 9)
                if self.opl and k < 8 and n > 3 * LINE and "sr_due" in self.L:
                    self.inref = True; self.iff = 1; self.call(self.L["sr_due"]); self.inref = False; self.iff = 1
            again = self.m.raw[self.L["SND_RUN"]] > 1
            if again: self.m.raw[self.L["SND_RUN"]] -= 1; continue
            break
        if "sr_end" in self.L:
            self.inref = True; self.iff = 0; self.m.raw[self.L["SND_RUN"]] = 1
            self.call(self.L["x_snd_run"]); self.inref = False
        self.m.raw[self.L["SND_RUN"]] = 0
        self.t += 10
    def play(self, frames):
        self.t = 100 * LINE
        while self.nframe < frames:
            self.run(FRAME * LINE / 4)
        return self.breaks()
    # --- what was heard
    def breaks(self):
        """[(sound's start us, samples heard, [(slot, line of the frame, jump)])]"""
        out = []
        vols = self.vol
        for zi, z in enumerate(self.zeros):
            on = next((t for t, v in vols if v and t >= z), None)
            if on is None: continue
            off = min([t for t, v in vols if not v and t > on][:1] + [self.t])
            ptr = [0] * 32; val = [None] * 32
            for p in range(32):
                lst = self.w[p]
                lo = 0
                lo = bisect.bisect_right(lst, (z - 1, 1 << 60))
                ptr[p] = lo
            prev, bad, n, top, old, skip = None, [], 0, -1, 0, 0
            for i in range(int((off - z) / SAMPLE)):
                t0, p = z + i * SAMPLE, i & 31
                lst = self.w[p]
                while ptr[p] < len(lst) and lst[ptr[p]][0] <= t0 + 2:
                    val[p] = lst[ptr[p]][1]; ptr[p] += 1
                mid = ptr[p] < len(lst) and lst[ptr[p]][0] < t0 + SAMPLE
                if t0 >= on:
                    n += 1
                    if prev is not None and (val[p] != prev + 1 or mid):
                        bad.append((i, round(t0 / LINE % FRAME, 1), None if val[p] is None else val[p] - prev, mid))
                    if val[p] is not None:
                        old += val[p] <= top
                        skip += max(0, val[p] - top - 1) if top >= 0 else 0
                        top = max(top, val[p])
                prev = val[p]
            out.append((z, n, bad))
            self.old += old; self.skip += skip
        return out


def lost(build, phase, frames=24, cmd=0x12, voices=(), at=(9, 16), **k):
    """(old samples, samples left out, samples heard) of an effect asked for at the second VBL, with OPL4 voices asked for at the VBLs `at`; of a sound's end only what is
    not in its last 40 samples (its zeros)"""
    s = Sim(build, phase=phase, req=lambda n: (cmd,) if n == 2 else tuple(voices) if n in at else (), **k)
    heard = sum(n for _, n, _ in s.play(frames))
    return s.old, s.skip, heard


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("--round", type=int, default=1, choices=(1, 2))
    ap.add_argument("--step", type=float, default=4)
    ap.add_argument("--voices", type=int, default=1)
    ap.add_argument("--work", type=float, default=60)
    ap.add_argument("--tick", type=float, default=20)
    ap.add_argument("--opl", type=int, default=1, choices=(0, 1))
    a = ap.parse_args()
    b, p, bad, tot = ring.Build(a.prefix), 0.0, {}, 0
    while p < FRAME:
        o, k, n = lost(b, p, voices=(0x45, 0x48, 0x3F)[:a.voices] if a.opl else (), bands=BANDS[a.round], vi_work=a.work, tick=lambda n: a.tick, opl=0x0A * a.opl)
        tot += n
        if o or k:
            bad[p] = (o, k)
        p += a.step
    print(f"{len(bad)} phases with samples old or left out, {sum(map(sum, bad.values()))} of {tot} samples: {bad}")


if __name__ == "__main__":
    main()
