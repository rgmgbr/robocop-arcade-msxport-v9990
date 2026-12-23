"""The effects' ring under the V9990's interrupts (hw61, 2026-12-22): msx/sound.asm's own code of a build, in the small Z80 (tools/v9k/nf0/z80mini.py) with a
clock, for every phase of the V9990's frames against the V9958's.

  ring.py PREFIX [--cmd 12] [--frames 14] [--step 2] [--bands 30:17,196:13] [--frame-work 212:63] [--tick 8]

PREFIX: a build's (PREFIX.rom, PREFIX.labels, PREFIX.snd.labels). A real machine's two video chips drift against each other through every phase; in openMSX they
keep one. A V9990 interrupt whose routine runs with the interrupts off (--bands: the line it begins on, its lines) holds the V9958's off, or cuts a refill in two.
What is told: the samples of an effect that the SCC plays otherwise than the ROM has them, phase by phase.

The clock: an instruction 1 us (the R800 from the cartridge's ROM), a byte of LDIR 1.5 us, an access to the V9958 8.7 us (the S1990), the interrupt's entry
25 us: a refill then takes 3 to 5 lines, as measured in openMSX. The turbo R's timer (E6h, E7h) counts 14 clocks of 3.579545 MHz."""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nf0"))
import z80mini  # noqa: E402

LINE = 228 / 3.579545                                           # us
SAMPLE = 2 * LINE
FRAME = 262
BANDS = ((30, 17), (196, 13))                                   # the HUD's: the top band's and the bottom band's palette lines, the longest of any round


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text(), re.M)}


class Build:
    def __init__(self, prefix):
        self.rom = Path(prefix + ".rom").read_bytes()
        self.lab = {**labels(prefix + ".labels"), **labels(prefix + ".snd.labels")}

    def pcm(self, cmd):
        """a command's samples as the ROM has them"""
        s = self.lab["SND_BANK"] * 8192 + self.lab["sfx_tab"] - 0x8000 + 8 * cmd
        row = self.rom[s:s + 8]
        at, n = (row[0] + self.lab["SFX_BANK"] & 255) * 8192 + (row[1] | row[2] << 8) - 0xA000, row[3] | row[4] << 8
        out = bytearray()
        while len(out) < n:                                     # (6,080 new bytes a bank, its next 64 the next bank's first)
            out.append(self.rom[at])
            at += 1
            if at % 8192 >= 0x17C0:
                at += 8192 - 6080
        return bytes(out)


class _Mem:
    def __init__(self, ear):
        self.raw, self.ear = bytearray(65536), ear

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        self.ear.write(a & 0xFFFF, v)


class Ear(z80mini.Z80):
    """the sound's bank with a clock (us); holds: [(when a V9990 routine is due, how long it runs)]"""

    def __init__(self, build, holds):
        super().__init__(_Mem(self), self.port)
        self.b, self.t, self.holds, self.k = build, 0.0, holds, 0
        self.ring, self.zeros, self.vol, self.reg, self.r19, self.dfm, self.copy = [], [], [], None, None, 0, False
        s = build.lab["SND_BANK"] * 8192
        self.m.raw[0x8000:0x9800] = build.rom[s:s + 0x1800]
        self.inp = lambda p: int(self.t * 3.579545 / 14) >> {0xE6: 0, 0xE7: 8}.get(p, 24) & 255
        self.traps = {build.lab["pcm_back"]: lambda c: None, build.lab["x_snd_tick"]: lambda c: None}

    def port(self, p, v):
        if p == 0x99:
            self.t += 8.7
            if self.reg is None:
                self.reg = v
                return
            if v == 0x80 + 19:
                self.r19 = (self.reg, self.t)
            self.reg = None

    def write(self, a, v):
        r = self.m.raw
        if self.copy:
            self.t += 1.5
            self.hold()
        if 0x9840 <= a < 0x9860:
            self.ring.append((self.t, a - 0x9840, v))
        elif a in (0x9884, 0x9885) and self.dfm & 0x20:
            self.zeros.append(self.t)                           # position 0 from here
        elif a == 0x988C:
            self.vol.append((self.t, v))
        elif a == 0x98E0:
            self.dfm = v
        elif a == 0xB000:
            r[0xA000:0xC000] = self.b.rom[v * 8192:v * 8192 + 8192]
            return
        if a < 0x8000 or a >= 0xC000 or 0x9800 <= a < 0x9900:
            r[a] = v

    def hold(self):
        while self.iff and self.k < len(self.holds) and self.holds[self.k][0] <= self.t:
            self.t += self.holds[self.k][1]
            self.k += 1

    def step(self):
        self.hold()
        self.t += 1
        self.copy = self.m.raw[self.pc] == 0xED and self.m.raw[self.pc + 1 & 0xFFFF] in (0xB0, 0xA0)
        super().step()
        self.copy = False

    def ed(self, op):
        if op != 0xC3:
            return super().ed(op)
        v = self.pair("HL") * self.pair("BC")                   # MULUW HL,BC (the R800's)
        self.setp("DE", v >> 16)
        self.setp("HL", v)
        self.cf = int(v > 0xFFFF)
        self.t += 5


class Heard:
    """one effect played: bad (the samples heard otherwise), heard (how many), late (lines from position 0 to its volume), shift (the samples by which all of
    it comes later: an interrupt between position 0 and its first refill), events [(kind, due, begun, over)]"""


def play(build, cmd=0x12, frames=14, phase=0, bands=BANDS, tick=8.0, chans=True):
    """an effect asked for at the first frame, under the V9990's holds `phase` lines later than the V9958's own lines (its frame's
    interrupt is none of them: V9_GATE keeps it out of a refill). tick: the lines that the music's tick takes, with an OPL4 (chans) nine channels long"""
    L = build.lab
    holds = sorted(((f * FRAME + a + phase) * LINE, n * LINE) for f in range(-1, frames + 2) for a, n in bands)
    c = Ear(build, holds)
    r, s = c.m.raw, L["pcm_s"]
    r[s + 9:s + 13], r[s + 17], r[s + 8] = bytes([2, 0, 0, 4]), 5, 0x40                                          # (x_snd_init's)
    r[L["pcm_tab"]:L["pcm_tab"] + 2] = L["pcm_sch"].to_bytes(2, "little")
    r[L["r19_adj"]], r[L["cpu_r8"]] = 256 - 34, 1
    for a in ("ISR_RAM", "isr_head"):
        r[L[a]:L[a] + 3] = bytes([0xC3, 0, 0xD0])               # (the R800's routine at D000h)
    r[L["sfx_qb"]] = cmd
    c.sp, vbl, end, music = 0xC800, 212 * LINE, (212 + FRAME * frames) * LINE, [1e18]
    c.t = vbl - 1000
    while holds[c.k:] and holds[c.k][0] < c.t:
        c.k += 1
    last, first, h = 0.0, True, Heard()
    h.events = []

    def match():
        """the line interrupt that R#19 raises next: past the end of its line"""
        t = (int(last // (FRAME * LINE)) * FRAME + c.r19[0] + 0.9) * LINE
        while t <= max(last, c.r19[1]):
            t += FRAME * LINE
        return t

    while vbl < end:
        line = match() if c.r19 else 1e18
        t = min(vbl, line, *music)
        while c.k < len(holds) and holds[c.k][0] <= max(t, c.t):                    # the main program till then: the V9990's routines by themselves
            c.t = max(c.t, holds[c.k][0]) + holds[c.k][1]
            c.k += 1
        c.t = max(c.t, t)
        if t == music[0]:                                       # a channel's end in the music's tick, or the tick's end; its interrupts are on
            music.pop(0)
            c.iff, r[L["SND_RUN"]] = 1, 1
            c.call(L["x_snd_run" if len(music) == 1 else "sr_due"])
            c.iff = 1
            continue
        c.iff, at, last = 0, c.t, t
        c.t += 25
        if t == vbl:
            vbl += FRAME * LINE
            if first:
                r[L["sfx_qt"]], first = 1, False
            c.call(L["j_pcm_vbl"])
            h.events.append(("frame", t, at, c.t))
            music = [c.t + tick * LINE * (k + 1) / 9 for k in range(8) if "sr_due" in L and chans] + [c.t + tick * LINE, 1e18]
        else:
            ours = r[L["ISR_RAM"] + 1] | r[L["ISR_RAM"] + 2] << 8 == L["PCM_ISR"]
            c.call(L["x_pcm_lf"] if ours else L["j_pcm_split"])
            h.events.append(("line" if ours else "split", t, at, c.t))
        c.iff = 1
    # what the SCC played
    pcm, z = build.pcm(cmd), c.zeros[-1]
    on = next(t for t, v in c.vol if v and t >= z)
    off = min([t for t, v in c.vol if not v and t > on][:1] + [end - FRAME * LINE])
    w = [[(t, v) for t, p, v in c.ring if p == k] for k in range(32)]
    h.late, h.ear = (on - z) / LINE, c
    slots = []                                                  # (sample by sample from position 0: what the SCC plays; more than one when it changes amid it)
    ptr, val = [0] * 32, [0] * 32
    for i in range(int((off - z) / SAMPLE)):
        t0, p = z + i * SAMPLE, i & 31
        while ptr[p] < len(w[p]) and w[p][ptr[p]][0] <= t0:
            val[p] = w[p][ptr[p]][1]
            ptr[p] += 1
        slots.append((t0 >= on, {val[p]} | {v for t, v in w[p][ptr[p]:ptr[p] + 2] if t < t0 + SAMPLE}))
    h.bad = None
    for n in range(48):
        bad = [i for i, (o, got) in enumerate(slots) if o and i >= n and i - n < len(pcm) and got != {pcm[i - n]}]
        if h.bad is None or len(bad) < len(h.bad):
            h.bad, h.shift = bad, n
        if len(bad) < 40:
            break
    h.heard = sum(o for o, _ in slots)
    return h


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("prefix")
    a.add_argument("--cmd", type=lambda v: int(v, 16), default=0x12)
    a.add_argument("--frames", type=int, default=14)
    a.add_argument("--step", type=int, default=2)
    a.add_argument("--tick", type=float, default=8)
    a.add_argument("--no-opl4", action="store_true")
    a.add_argument("--bands", type=lambda v: tuple(tuple(map(float, q.split(":"))) for q in v.split(",") if q), default=BANDS)
    o = a.parse_args()
    b, wrong, all_, ph = Build(o.prefix), 0, 0, []
    for p in range(0, FRAME, o.step):
        h = play(b, o.cmd, o.frames, p, o.bands, tick=o.tick, chans=not o.no_opl4)
        wrong, all_ = wrong + len(h.bad), all_ + h.heard
        if h.bad:
            ph.append(p)
            print(f"phase {p:3d}: {len(h.bad)} of {h.heard} samples wrong, the first {h.bad[0]}; heard {h.late:.1f} lines after its start")
    print(f"${o.cmd:02X}, bands {o.bands}: {len(ph)} of {len(range(0, FRAME, o.step))} phases with wrong samples, {100 * wrong / max(all_, 1):.2f} % of all samples")
    return bool(ph)


if __name__ == "__main__":
    sys.exit(main())
