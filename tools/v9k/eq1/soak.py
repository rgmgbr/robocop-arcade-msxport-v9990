#!/usr/bin/env python3
"""The verdicts of the player that never tires (eq1f, 2026-12-21): reads what tools/v9k/eq1/soak.tcl's runs wrote, one folder a seed.

    soak.py --judge RUN...             each run's faults, whole; exit 1 if any has one
    soak.py --list BUILDS OUT FROM TO  writes OUT/list.tcl, which plays the runs of known.txt (they found something once) and then the seeds FROM to TO when an
                                       openMSX sources it. BUILDS holds the three D4 builds of a test ROM, each with its labels: plain/, cf5/ (CHEAT=1),
                                       cinv/ (CHEAT=1 INVULN=1)
    soak.py --watch OUT [--quiet S] [--until HH:MM] [--beat WHO LANE]
                                       judges every run of OUT as it ends, a line each on the screen and in OUT/soak.log, until the list is over (OUT/ALL)
                                       or nothing has ended for S seconds (default 900: exit 4, the openMSX has stopped). A clean run keeps its soak.txt
                                       alone; one with a fault keeps its logs and a picture (fault_*.png), and OUT/faults.txt says how to play it again.
                                       --until ends the list after the run that goes at that time (OUT/STOP), as a disk with under 10 GB free does;
                                       --beat keeps the emulators' lock (tools/emulock.py) for its holder
                                       Exit 0: every run right; 1: some with a fault; 4: stalled
    soak.py --again RUN OUT [PREFIX]   writes OUT/list.tcl, which plays one run of a list again with pictures about its first fault (PREFIX: on another build)
    soak.py --sum OUT                  the list so far: runs, hours of play, each round's deepest stack, the longest silence, the faults by kind, and every
                                       place where one was met with the number of its runs and the first (OUT/places.json; soak.log says NEW at the first)
    soak.py --learn RUN...             the tunes' own levels from runs that are known to be right, into tools/v9k/eq1/levels.json

A night on one lane (WHO holds it; the soak, the maps' data in build/v9k and the ROMs from one clone):
    tools/emulock.py acquire WHO --lane any
    soak.py --list W/t60_runs/rom W/night60 1 5000
    msx_local_boot (config_mode overlay, no window), then msx_local_cmd "source W/night60/list.tcl", of that lane's server
    soak.py --watch W/night60 --until 06:30 --beat WHO b        (in the background; W/night60/soak.log, faults.txt)
    msx_local_shutdown; tools/emulock.py release WHO --lane b
After a stall (exit 4) or for more: a new list from the next seed on. Some five seconds of the game's time a second: 40 runs an hour and a lane.

What a run is held against (a fault's word stands first):
  still    the V9990 without a frame for 3 s (5 while a round is loaded), or the play without a tick for 12 s (soak.tcl's own watch); nothing at all done for
           40 s; a run cut short
  reset    the cartridge's start, or address 0, run again
  stack    under 32 bytes left under the stack's deepest byte (msx/ram.inc STK_DEEP's rule; soak.tcl's SK_S0: what lies there on map 1)
  rule N   a rule of the V9990 broken (tools/v9k/hv1/chip.py's, all that it knows; docs/HW_V9990.md)
  picture  palette bytes in the drawn picture; a name of the two layers that is not the map's (rounds 1, 2, 4 and 5, in the play); on round 1 a cell of the
           sprites' store that is not the converter's
  lost     a piece with no slot, an object with no picture (msx/v9k/v9ram.inc v9_miss)
  silent   no note of the music in the play for longer than round 1 ever is: LIMITS, by what was asked last
  low      a tune whose operators' levels are not its own (levels.json), a fade or a lowered level left over, the wave part's mix not round 1's
  script   an error of the soak itself
"""
import collections
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
T = HERE.parent
sys.path[:0] = [str(HERE), str(T / "hv1"), str(T / "bn2"), str(T.parent), str(T)]
import chip  # noqa: E402

LEVELS = HERE / "levels.json"
KNOWN = HERE / "known.txt"
NAMES = {"0": "the front", "1": "round 1", "2": "round 2", "3": "the range", "4": "round 4", "5": "round 5"}
MACH = {"GTM": "GT with OPL4", "GT": "GT", "STM": "ST with OPL4", "ST": "ST"}
MIX = {0xF8: 0x1B, 0xF9: 0x00}
FADE, STOP, CLEAR = 0xFE, 0xFF, 11
# seconds without a note in the play, by the last request: round 1's own fade to its boss's tune takes 2.2 s, the stop after its boss's death to STAGE CLEAR's
# 3.8 s; after STAGE CLEAR's tune, which only an OPL has, the play stands (without one the same request, 11, is the arrest's tune, and that one plays on);
# a tune that plays has no rest of its own over 1.5 s
LIMITS = {FADE: 3.0, STOP: 5.0, CLEAR: 99.0, 0: 3.0}
STACK = 32
NAP = 5             # seconds between two looks at the list


def equates(p):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(p).read_text(), re.M)}


class Run:
    def __init__(self, d):
        self.d = Path(d)
        self.plan, self.ev, self.s = {}, collections.defaultdict(list), []
        for ln in (self.d / "soak.txt").read_text().splitlines():
            f = ln.split()
            if len(f) < 2:
                continue
            t, k = float(f[0]), f[1]
            if k == "P":
                self.plan = dict(zip(f[2::2], f[3::2]))
            elif k == "s":
                self.s.append((t, *f[2:]))
            else:
                self.ev[k].append((t, f[2:]))
            self.end = t
        self.opl = self.plan.get("machine", "").endswith("M")
        self.whole = bool(self.ev["E"])

    def where(self, t):
        """(map, round, flow) at a time, by the line of the second before"""
        r = ("0", "0", "0")
        for x in self.s:
            if x[0] > t:
                break
            r = x[1:4]
        return r

    def place(self, t):
        m, r, fl = self.where(t)
        return NAMES.get(r, f"map {m} round {r}") if m != "255" else NAMES["3"]

    def play(self):
        """[(from, to)]: the play goes (no window, no death, no round's end)"""
        out, on = [], None
        for t, (v, *_) in self.ev["A"]:
            if v == "1" and on is None:
                on = t
            elif v == "0" and on is not None:
                out.append((on, t))
                on = None
        if on is not None:
            out.append((on, self.end))
        return out

    def asked(self):
        """the music's requests: [(time, value)]"""
        return [(t, int(v[0])) for t, v in self.ev["C"]]

    # --- the OPL4's log
    def fm(self):
        if not hasattr(self, "_fm"):
            self._fm = []
            p = self.d / "fm.txt"
            if p.exists():
                for ln in p.read_text().splitlines():
                    f = ln.split()
                    if len(f) == 4:
                        self._fm.append((float(f[0]), f[1], int(f[2], 16), int(f[3], 16)))
        return self._fm

    def silences(self):
        """[(from, to)] over a second with no note of the music on: the FM's keys (an OPL4), or every voice's volume and the driver's mus_on (without one)"""
        out = []
        if self.opl:
            on, last = set(), 0.0
            for t, k, a, v in self.fm():
                if k == "w":
                    continue
                if 0xB0 <= a <= 0xB8:
                    key, down = (k, a), bool(v & 0x20)
                elif a == 0xBD and k == "0":
                    key, down = (k, a), bool(v & 0x20 and v & 0x1F)
                else:
                    continue
                if down:
                    if not on and t - last > 1:
                        out.append((last, t))
                    on.add(key)
                elif key in on:
                    on.discard(key)
                    last = t
            if not on and self.end - last > 1:
                out.append((last, self.end))
        else:
            last = 0.0
            for t, (v, *_) in self.ev["N"]:
                if v == "0":
                    last = t
                elif last is not None:
                    if t - last > 1:
                        out.append((last, t))
                    last = None
            if last is not None and self.end - last > 1:
                out.append((last, self.end))
        return out

    def tunes(self):
        """each tune asked for, with an OPL4: [time, number, its end, {a channel: the levels of its operators at its first note}]"""
        out, tl, cur = [], {}, None
        req = self.asked()
        i = 0
        for t, k, a, v in self.fm() + [(self.end, "end", 0, 0)]:
            while i < len(req) and req[i][0] <= t:
                if cur:
                    cur[2] = req[i][0]
                    cur = None
                if 1 <= req[i][1] <= 11:
                    cur = [req[i][0], req[i][1], self.end, {}]
                    out.append(cur)
                i += 1
            if k == "w" or k == "end":
                continue
            if 0x40 <= a <= 0x55:
                tl[k, a] = v
            elif 0xB0 <= a <= 0xB8 and v & 0x20 and cur and t - cur[0] < 20:
                c = a - 0xB0
                key = f"{k}{c}"
                if key not in cur[3]:
                    cur[3][key] = [tl.get((k, 0x40 + o)) for o in ops(c)]
        return out


def ops(c):
    """the operators' registers of an FM channel (0-8), the modulator first"""
    b = (0, 1, 2, 8, 9, 10, 16, 17, 18)[c]
    return b, b + 3


def music(r, faults, fig):
    play, req = r.play(), r.asked()
    worst = (0.0, 0.0, 0.0, 0)
    for a, b in r.silences():
        for p0, p1 in play:
            x, y = max(a, p0), min(b, p1)
            if y - x < 1:
                continue
            why = next((v for t, v in reversed(req) if t <= x + 0.1), 0)
            lim = LIMITS[0] if why == CLEAR and not r.opl else LIMITS.get(why, LIMITS[0])
            if lim < 90 and y - x > worst[0]:
                worst = (y - x, x, y, why)
            if y - x > lim:
                faults.append(("silent", x, f"{r.place(x + 0.1)}: no music for {y - x:.1f} s in the play, after {'the fade' if why == FADE else 'a stop' if why == STOP else f'tune {why}'}"))
    fig["silence"] = worst[0]
    if not r.opl:
        return
    ref = json.loads(LEVELS.read_text()) if LEVELS.exists() else {}
    for t, q, end, first in r.tunes():
        want = ref.get(str(q))
        if want is None:
            continue
        bad = [f"{c}: {tl(first[c])} for {tl(want[c]['all'][0])}" for c in first if c in want and first[c] not in want[c]["all"]]
        if bad:
            faults.append(("low", t, f"{r.place(t + 0.5)}: tune {q}'s first notes are not at its own levels: " + ", ".join(bad[:4])))
        if end - t > 6 and not first:
            faults.append(("low", t, f"{r.place(t + 0.5)}: tune {q} has no note"))
    for t, k, a, v in r.fm():
        if k == "w" and a in MIX and v not in (0, MIX[a]):
            faults.append(("low", t, f"the mix's register {a:02X}h written {v:02X}h"))
            break
    last = None
    for x in r.s:                               # op_on, op_tune, op_fade, op_lvl by the second
        t, on, fade, lvl = x[0], x[20], x[22], x[23]
        why = next((v for tt, v in reversed(req) if tt <= t), 0)
        if on == "1" and why not in (FADE, STOP, 0) and t - next(tt for tt, v in reversed(req) if tt <= t) > 1.5 and (fade != "0" or lvl != "0") and last != why:
            faults.append(("low", t, f"{r.place(t)}: tune {why} plays with fade {fade}, level {lvl}"))
            last = why


def tl(v):
    return "/".join("--" if x is None else f"{x:02X}" for x in v)


def learn(dirs):
    out = {}
    for d in dirs:
        r = Run(d)
        if not r.opl:
            continue
        for t, q, end, first in r.tunes():
            if end - t < 21:                    # (whole, or its first notes may be another's)
                first = {c: v for c, v in first.items()} if end - t > 5 else {}
            for c, v in first.items():
                e = out.setdefault(str(q), {}).setdefault(c, {"all": []})
                if v not in e["all"]:
                    e["all"].append(v)
    for q, cs in sorted(out.items(), key=lambda x: int(x[0])):
        print(f"tune {q}: " + "; ".join(f"{c} {' or '.join(tl(v) for v in e['all'])}" for c, e in sorted(cs.items())))
    LEVELS.write_text(json.dumps({q: dict(sorted(cs.items())) for q, cs in sorted(out.items(), key=lambda x: int(x[0]))}, indent=None, separators=(",", ":")) + "\n")
    return 0


def life(r, faults, fig):
    for t, v in r.ev["X"]:
        w = v[0] if v[0] in ("still", "reset", "stack", "script") else "still"
        if v[0] != "end":
            faults.append((w, t, " ".join(v[1:]) + f" ({r.place(t)})"))
    if not (r.d / "bn.done").exists() or not r.whole:
        faults.append(("still", r.end, "the run did not come to its end"))
    # nothing done at all: no tick, no step of the range, no command, no byte of P#0 (chip.frames), but for the first seconds
    p = r.d / "chip.frames"
    if p.exists():
        last, gap, at = 12.0, 0.0, 0.0
        n = 0
        for ln in p.read_text().splitlines():
            f = ln.split()
            t = float(f[0])
            n += 1
            if int(f[5]) or int(f[10]) or int(f[11]):
                if t - last > gap:
                    gap, at = t - last, last
                last = max(last, t)
        if r.end - last > gap:
            gap, at = r.end - last, last
        fig["idle"] = gap
        fig["frames"] = n
        if gap > 40:
            faults.append(("still", at, f"nothing sent to the V9990 for {gap:.0f} s ({r.place(at)})"))
    deep = {}
    for t, (a, n, m, rd, *_) in r.ev["K"]:
        k = "3" if m == "255" else rd
        n = int(n)
        if n < deep.get(k, (9999,))[0]:
            deep[k] = (n, t)
        if n < STACK and not any(f[0] == "stack" for f in faults):
            faults.append(("stack", t, f"{NAMES.get(k, k)}: {n} bytes left under the stack's deepest"))
    fig["stack"] = {k: v[0] for k, v in deep.items()}
    prev, lost = None, {}
    for x in r.s:
        v, key = int(x[18]), x[1:3]
        if prev and prev[1] == key and x[3] == "0" and key[1] in ("1", "2", "4", "5") and 0 < (v - prev[0]) & 0xFFFF < 2000:
            e = lost.setdefault(key, [0, x[0]])
            e[0] += (v - prev[0]) & 0xFFFF
        prev = (v, key)
    for key, (n, t) in lost.items():
        faults.append(("lost", t, f"{r.place(t)}: {n} pieces or objects with no picture"))


_names = {}


def first_times(d, names):
    """{rule: the second at which its first place was met}: every place of the tables judged by itself, with its time from chip.first"""
    p, out, real = d / "chip.first", {}, chip.sites
    if not p.exists():
        return out
    first = {}
    for ln in p.read_text().splitlines():
        t, a, k = ln.split(" ", 2)
        first[a.upper(), tuple(k.split())] = float(t)
    head, tables = real(d)
    try:
        for kind in "CGP":
            for k, v in tables.get(kind, ()):
                t = float(v.split("{")[0].split()[1]) if kind == "C" else first.get((kind, tuple(k)))
                if t is None:
                    continue
                one = collections.defaultdict(list, {kind: [(k, v)]})
                chip.sites = lambda f, one=one: (head, one)
                for n in chip.judge(d, names)[2]:
                    out[n] = min(t, out.get(n, 1e9))
    finally:
        chip.sites = real
    return out


def rules(r, faults, fig):
    if not (r.d / "chip.sites").exists():
        return
    pre = r.plan["prefix"]
    if pre not in _names:
        _names[pre] = chip.Names(pre)
    head, ncmd, bad = chip.judge(r.d, [(pre, _names[pre])])[:3]
    fig["commands"] = ncmd
    when = first_times(r.d, [(pre, _names[pre])]) if any(bad.values()) else {}
    for n in sorted(bad, key=str):
        if n == 0 or not bad[n]:
            continue
        w = sorted(bad[n], reverse=True)
        fig.setdefault("places", set()).update(f"rule {n}: {t}" for _, t in w)
        faults.append((f"rule {n}", when.get(n), f"{sum(x for x, _ in w)} times: " + "; ".join(t for _, t in w[:3])))


# --- the pictures: the two layers' names against the maps, by the frame's own scroll registers
class Models:
    def __init__(self):
        self.m = {}

    def get(self, k):
        if k not in self.m:
            self.m[k] = getattr(self, "_" + k)()
        return self.m[k]

    @staticmethod
    def _tiles(game):
        import v9check as C
        g = T.parents[1] / "build" / "v9k" / game
        e = C.equates(g / "v9k.inc")
        if (g / "v9k_scenes.inc").exists():
            e.update(C.equates(g / "v9k_scenes.inc"))
        return C, e, (g / "v9p.bin").read_bytes()

    def _r1(self):
        C, e, data = self._tiles("game")
        return C, e, data, C.store_ref(str(T.parents[1] / "build" / "v9k" / "game"), e)

    def _r2(self):
        return self._tiles("game2")

    def _r4(self):
        sys.path[:0] = [str(T / "jy3")]
        import v9pic4
        return v9pic4.Data()

    def _r5(self):
        sys.path[:0] = [str(T / "nf3"), str(T / "nf2")]
        import r5lay
        import v9pic5
        return r5lay, v9pic5.Data()


MODELS = Models()


def layer2(d, q, vars_):
    """round 2's two layers: both at the camera's x and y, their columns' 64 rows whole (msx/v9k/v9ovf.asm cam_regs2); the rows on the screen"""
    C, e, data = q
    r = d.regs
    cv, bad = C.canvas(e), []
    x = C.nearest(vars_[17] + 256 * vars_[18], (r[19] & 7) + 8 * (r[20] & 63))
    for layer, base, x, y in (("A", 0x7C000, x, r[17] + 256 * (r[18] & 1)), ("B", 0x7E000, C.nearest(x, (r[23] & 7) + 8 * (r[24] & 63)), r[21] + 256 * (r[22] & 1))):
        rows = sorted({(y + k) // 8 & 63 for k in range(212)})
        for w in range(x // 8, (x + 255) // 8 + 1):
            exp = C.column(data, e, layer, w)
            for rr in rows if exp else ():
                a = base + rr * 128 + (w & 63) * 2
                got = d.vram[a] + 256 * d.vram[a + 1]
                if got != exp[rr] and not (layer == "A" and got in cv):
                    bad.append((layer, w, rr, got, exp[rr]))
    return bad


def layer4(d, data, s):
    """round 4's two layers (not the arena's, whose layer A holds a vehicle)"""
    import numpy as np
    import v9990screen as V
    sys.path[:0] = [str(T / "nf2"), str(T / "nf3")]
    import r5lay
    vram = bytes(d.vram)
    ax, ay, bx, by = V.scroll(d.regs)
    cx, cy = int(s["cam"][0]) + 256, int(s["cam"][1])
    cx += ((ax & 511) - cx + 256) % 512 - 256
    cy += ((ay & 511) - (cy + 36) + 256) % 512 - 256
    ga, gb = r5lay.layer(vram, 0x7C000, 0, ax, ay & 511), r5lay.layer(vram, 0x7E000, 0x40000, bx, by & 511)
    best = None
    for nop in ((), (0,), (1,), (0, 1)):
        a, b = data.layers((cx, cy), nop)
        e = (ga != a, gb != b)
        n = int(e[0].sum()), int(e[1].sum())
        if best is None or sum(n) < sum(best[0]):
            best = n, e
    out = []
    for nm, n, e in zip("AB", *best):
        if n:
            y, x = np.nonzero(e)
            out.append(f"layer {nm}: {n} pixels, lines {y.min()}-{y.max()}, x {x.min()}-{x.max()}")
    return out


def layer5(p, d, q, s):
    """round 5's two layers (tools/v9k/nf2/r5lay.py); on the roof layer A holds the crate, then the crane's cab, and scrolls by itself"""
    import v9990screen as V
    r5lay, data = q
    bad = r5lay.look(data, str(p)) or []
    ax, ay, bx, by = V.scroll(d.regs)
    if (ax & 511, ay & 511) == (bx & 511, by & 511) or s["late"][0] == "0" or int(s["cam"][1]) != 256:
        return bad
    bad = [b for b in bad if not b.startswith(("scroll A", "layer A"))]
    if (ax - bx) & 511 == 0 and (ay - by) & 511 == 256 and s["cab"][0] == "-":
        cx, cy = int(s["cam"][0]) + 256, int(s["cam"][1])
        cx, cy = cx + ((bx & 511) - cx + 256) % 512 - 256, cy + ((by & 511) - (cy + 36) + 256) % 512 - 256
        got = r5lay.layer(bytes(d.vram), 0x7C000, 0, ax, ay & 511)
        e = got != data.layers((cx, cy), late=True, crate=True)[0] & 15
        if e.any() and got.any():
            bad.append(f"layer A: {int(e.sum())} pixels are not the roof's crate's")
    return bad


def picture(prefix):
    """(its time, what is wrong in it, whether it was held against a map)"""
    import v9990screen as V
    p = Path(prefix)
    st = p.with_name(p.name + ".v9state").read_text().split()
    s = {k: st[st.index(k) + 1:] for k in ("cam", "map", "win", "late", "scn", "cab", "arena", "round", "t", "vars") if k in st}
    t = float(s["t"][0])
    bad = []
    for ln in p.with_name(p.name + ".v9r13").read_text().splitlines():
        f = ln.split()
        if f[0] == "bad" and int(f[1]):
            bad.append(f"{f[1]} palette bytes in the drawn picture")
    m, rd = s["map"][0], s["round"][0]
    if s["win"][0] == "1" or (m, rd) not in (("1", "1"), ("2", "2"), ("4", "4"), ("3", "5")):
        return t, bad, False
    d = V.load(str(p))
    if not d.regs[8] & 0x80:
        return t, bad, False
    if m == "3":
        return t, bad + layer5(p, d, MODELS.get("r5"), s), True
    vars_ = [int(x) for x in s["vars"][:512]]
    if m == "2" and int(s["cam"][0]) >= 1024 and (d.regs[17:19] != d.regs[21:23] or d.regs[19:21] != d.regs[23:25]):
        return t, bad, False                    # (the van's place after its switch: the van in layer A, a copy of the scenery in layer B, msx/v9k/v9van.asm)
    if m in "12":
        q = MODELS.get("r" + m)
        C, e, data = q[:3]
        w = C.tiles(d, vars_, data, e)[2] if m == "1" else layer2(d, q, vars_)
        if w:
            bad.append(f"{len(w)} names of the layers are not the map's: " + ", ".join(f"{a} column {b} row {c}: {g:04X} for {x:04X}" for a, b, c, g, x in w[:3]))
        if m == "1":
            k = C.store_bad(d, q[3])
            if k:
                bad.append(f"{len(k)} cells of the sprites' store are not the converter's: {k[:5]}")
        return t, bad, True
    if s["arena"][0] != "0":                    # (the last fight's layer A holds a vehicle: its picture is tools/v9k/jy7/j7cmp.py's)
        return t, bad, False
    return t, bad + layer4(d, MODELS.get("r4"), s), True


def pictures(r, faults, fig):
    n = ok = 0
    for f in sorted(r.d.glob("*.v9r13")):
        pre = f.with_suffix("")
        pre = f.parent / f.name[:-len(".v9r13")]
        if not (f.parent / (pre.name + ".v9state")).exists():
            continue
        try:
            t, bad, held = picture(pre)
        except Exception as e:                  # a check that cannot read its picture is a fault of the soak
            faults.append(("script", None, f"{pre.name}: {type(e).__name__}: {e}"))
            continue
        n += 1
        ok += held
        for b in bad:
            faults.append(("picture", t, f"{r.place(t)}: {b} ({pre.name})"))
    fig["pictures"] = (ok, n)


def judge(d):
    r = Run(d)
    faults, fig = [], {}
    for f in (life, rules, music, pictures):
        try:
            f(r, faults, fig)
        except Exception as e:
            import traceback
            faults.append(("script", None, f"{f.__name__}: {type(e).__name__}: {e} at {traceback.extract_tb(e.__traceback__)[-1].lineno}"))
    fig["rounds"] = [v[1] for _, v in r.ev["R"]]
    fig["bonus"] = any(x[1] == "255" for x in r.s)
    fig["ticks"] = int(r.s[-1][5]) if r.s else 0
    fig["deaths"] = sum(1 for a, b in zip(r.s, r.s[1:]) if a[14] != "6" and b[14] == "6")
    fig["f5"], fig["pause"], fig["weapons"] = len(r.ev["5"]), sum(v[0] == "on" for _, v in r.ev["Z"]), len(r.ev["W"])
    fig["games"] = len(r.ev["G"])
    fig["seconds"] = r.end
    fig["drift"] = int(r.ev["D"][-1][1][0]) if r.ev["D"] else 0
    at = lambda t: next((v[1] for x, v in reversed(r.ev["R"]) if x <= t), "0")  # noqa: E731
    fig["places"] = sorted(fig.get("places", set()) | {f"{k}: {NAMES.get(at(t), at(t)) if t is not None else 'the run'}" for k, t, _ in faults if not k.startswith("rule ")})
    return r, faults, fig


def line(r, faults, fig):
    p = r.plan
    deep = min(fig.get("stack", {"-": 999}).items(), key=lambda x: x[1], default=("-", 999))
    pic = fig.get("pictures", (0, 0))
    s = (f"{r.d.name} {'ok   ' if not faults else 'FAULT'} {p.get('machine', '?'):3s} {p.get('build', '?'):5s} {p.get('style', '?'):5s} rounds {' '.join(fig['rounds']) or '-'}"
         f"{' and the range' if fig['bonus'] else ''} | {fig['seconds']:.0f} s, {fig['ticks']} ticks, {fig['deaths']} deaths, F5 {fig['f5']}, PAUSE {fig['pause']}, weapons {fig['weapons']}, "
         f"drift {p.get('drift', '?')} {fig['drift'] * 51} lines | stack {deep[1]} left ({NAMES.get(deep[0], deep[0])}) | no music for {fig.get('silence', 0):.1f} s | "
         f"{fig.get('commands', 0)} commands | pictures {pic[0]} of {pic[1]} held")
    kinds = collections.Counter(f[0] for f in faults)
    if faults:
        s += " | " + ", ".join(f"{k} x{n}" if n > 1 else k for k, n in kinds.items())
    return s


def show(faults, n=12):
    out = []
    for k, t, s in faults[:n]:
        out.append(f"    {k:8s} {'' if t is None else format(t, '8.2f') + ' s'}  {s}")
    if len(faults) > n:
        out.append(f"    ... and {len(faults) - n} more")
    return "\n".join(out)


def again(r, faults):
    """how to play a run again, with pictures about its first fault: the seed and the whole of its plan, whatever soak.tcl's shares are by then"""
    p = r.plan
    plan = " ".join(f"{k} {p[k]}" for k in ("machine", "build", "style", "round", "end", "drift", "lines", "period", "f5", "pause", "weapon") if k in p)
    plan += "".join(f" {k} {p[k]}" for k, usual in (("speed", "100"), ("fill", "rand")) if p.get(k, usual) != usual)
    t = next((f[1] for f in faults if f[1] is not None), None)
    shots = "" if t is None else "; set ::sk_shots {" + " ".join(f"{x:.2f}" for x in (max(0.1, t - 0.5), t, t + 0.5, t + 2)) + "}"
    d = Path(p.get("prefix", "?"))
    return f"set ::sk_seeds {{{{{p.get('seed', '?')} {plan}}}}}{shots}    (the ROM {d.name}, {d.parent})"


def replay(run, out, prefix=None):
    """OUT/list.tcl: one run of a list played again, on its own ROM or another's build, with pictures about its first fault"""
    r, out = Run(run), Path(out).resolve()
    v = Path(run) / "verdict.json"
    line_ = again(r, json.loads(v.read_text())["faults"] if v.exists() else []).split("    (")[0]
    out.mkdir(parents=True, exist_ok=True)
    pre = prefix or r.plan["prefix"]
    (out / "list.tcl").write_text("".join(f"set ::{n} {{{pre}}}\n" for n in ("sk_p", "sk_f5", "sk_inv")) + f"set ::sk_o {{{out}}}\n"
                                  "foreach n {sk_force sk_shots sk_spoil sk_then} { set ::$n {} }; set ::sk_more 0\n" + line_ + f"\nsource {{{HERE / 'soak.tcl'}}}\n")
    print(f"source {out / 'list.tcl'}")
    return 0


def png(r, faults):
    """the picture nearest to the first fault of each kind, drawn; the others' memory goes"""
    import numpy as np
    from PIL import Image
    import shot
    have = {}
    for f in r.d.glob("*.v9state"):
        q = f.read_text().split()
        have[f.name[:-len(".v9state")]] = float(q[q.index("t") + 1])
    out, kinds = [], set()
    for k, t, s in faults:
        if k in kinds or not have:
            continue
        kinds.add(k)
        m = re.search(r"\((\S+)\)$", s)
        n = m[1] if m and m[1] in have else min(have, key=lambda x: abs(have[x] - (t if t is not None else 0)))
        if n in out or len(out) > 3:
            continue
        out.append(n)
        try:
            pic = shot.frame(str(r.d / n))[0]
            Image.fromarray((pic * 255 // 31).astype(np.uint8)).save(r.d / f"fault_{k.replace(' ', '')}_{n}.png")
        except Exception as e:
            print(f"    (no picture of {n}: {e})")
    return out


def tidy(r, faults, keep=()):
    for f in r.d.iterdir():
        stem = f.name.split(".v9")[0]
        if f.suffix in (".v9vram", ".v9", ".v9regs", ".v9pal", ".v9bands", ".v9r13", ".v9state") and stem not in keep:
            f.unlink()
        elif not faults and f.name in ("chip.frames", "chip.crc", "chip.sites", "chip.first", "fm.txt", "bn_log.txt"):
            f.unlink()


def one(d, out):
    r, faults, fig = judge(d)
    s = line(r, faults, fig)
    met = out / "places.json"
    seen = json.loads(met.read_text()) if met.exists() else {}
    new = [p for p in fig["places"] if p not in seen]
    for p in fig["places"]:
        seen[p] = [seen.get(p, [r.d.name])[0], seen.get(p, [0, 0])[1] + 1]
    met.write_text(json.dumps(seen, indent=0))
    if new:
        s += f" | NEW in {len(new)} place{'s' if len(new) > 1 else ''}"
    with open(out / "soak.log", "a") as f:
        f.write(s + "\n")
    (d / "verdict.json").write_text(json.dumps({"line": s, "faults": faults, "fig": fig, "plan": r.plan}))
    print(s, flush=True)
    if faults:
        text = show(faults, 40)
        keep = png(r, faults)
        with open(out / "faults.txt", "a") as f:
            f.write(f"{s}\n{text}\n    again: {again(r, faults)}\n")
        print(show(faults, 6) + f"\n    again: {again(r, faults)}", flush=True)
        tidy(r, faults, keep)
    else:
        tidy(r, faults)
    return faults


def lists(builds, out, first, last):
    """OUT/list.tcl: the runs of the seeds FIRST to LAST over the three builds of a test ROM"""
    b, out = Path(builds).resolve(), Path(out).resolve()
    pre = []
    for d in ("plain", "cf5", "cinv"):
        roms = sorted((b / d).glob("*.rom"))
        if len(roms) != 1:
            raise SystemExit(f"{b / d}: {len(roms)} ROMs, one is wanted")
        p = roms[0].with_suffix("")
        for e in (".labels", ".snd.labels"):
            if not Path(str(p) + e).exists():
                raise SystemExit(f"{p}{e} is not there")
        pre.append(p)
    out.mkdir(parents=True, exist_ok=True)
    known = [ln.split("|")[0].strip() for ln in KNOWN.read_text().splitlines() if ln.strip() and ln[0] != "#"]
    (out / "list.tcl").write_text(f"""# {pre[0].name}: the {len(known)} runs of tools/v9k/eq1/known.txt, then the seeds {first} to {last} (tools/v9k/eq1/soak.py --list)
set ::sk_p {{{pre[0]}}}
set ::sk_f5 {{{pre[1]}}}
set ::sk_inv {{{pre[2]}}}
set ::sk_o {{{out}}}
set ::sk_from {int(first)}; set ::sk_to {int(last)}; set ::sk_more 1; set ::sk_force {{}}; set ::sk_shots {{}}; set ::sk_spoil {{}}; set ::sk_then {{}}
set ::sk_seeds {{
{chr(10).join("    {" + k + "}" for k in known)}
}}
source {{{HERE / 'soak.tcl'}}}
""")
    print(f"source {out / 'list.tcl'}")
    return 0


def watch(out, quiet, until=None, beat=None):
    out = Path(out)
    last = beaten = time.time()
    end = None
    if until:
        h, m = map(int, until.split(":"))
        now = time.localtime()
        end = time.mktime(now[:3] + (h, m, 0) + now[6:])
        end += 86400 if end <= time.time() else 0
    over = 0
    while True:
        new = sorted(p.parent for p in out.glob("s*/bn.done") if not (p.parent / "verdict.json").exists())
        for d in new:
            one(d, out)
            last = time.time()
        now = time.time()
        if beat and now - beaten > 300:
            beaten = now
            subprocess.run([sys.executable, "-I", str(T.parents[1] / "tools" / "emulock.py"), "beat", beat[0], "--lane", beat[1]], timeout=60, stdout=subprocess.DEVNULL)
        if not (out / "STOP").exists() and ((end and now > end) or shutil.disk_usage(out).free < 10e9):
            (out / "STOP").write_text("the time is up\n" if end and now > end else "the disk is nearly full\n")
            print(f"no further run: {(out / 'STOP').read_text().strip()}", flush=True)
        if not new:
            if (out / "ALL").exists():          # (written a moment before the last run's bn.done)
                over += 1
                if over > 2:
                    return total(out)
            if now - last > quiet:
                print(f"nothing has ended for {quiet:.0f} s: the openMSX stands still or is gone")
                total(out)
                return 4
            time.sleep(NAP)


def total(out):
    vs = [json.loads(p.read_text()) for p in sorted(Path(out).glob("s*/verdict.json"))]
    if not vs:
        print("no run judged")
        return 2
    bad = [v for v in vs if v["faults"]]
    kinds = collections.Counter(k for v in bad for k in {f[0] for f in v["faults"]})
    deep, rounds = {}, collections.Counter()
    for v in vs:
        rounds.update(v["fig"]["rounds"] + (["3"] if v["fig"]["bonus"] else []))
        for k, n in v["fig"].get("stack", {}).items():
            deep[k] = min(deep.get(k, 999), n)
    print(f"{len(vs)} runs, {sum(v['fig']['seconds'] for v in vs) / 3600:.1f} hours of the machine's time, {sum(v['fig']['ticks'] for v in vs)} ticks, "
          f"{sum(v['fig']['deaths'] for v in vs)} deaths, {sum(v['fig'].get('commands', 0) for v in vs)} commands, {sum(v['fig'].get('pictures', (0, 0))[0] for v in vs)} pictures held against the maps")
    print("rounds played: " + ", ".join(f"{NAMES.get(k, k)} {n}" for k, n in sorted(rounds.items())))
    print("the stack's room left at the deepest: " + ", ".join(f"{NAMES.get(k, k)} {n}" for k, n in sorted(deep.items())))
    print(f"the longest silence of the music in the play: {max(v['fig'].get('silence', 0) for v in vs):.1f} s")
    print(f"{len(bad)} runs with a fault" + (": " + ", ".join(f"{k} in {n}" for k, n in kinds.most_common()) if bad else ""))
    met = Path(out) / "places.json"
    if met.exists():
        for p, (seed, n) in sorted(json.loads(met.read_text()).items(), key=lambda x: (-x[1][1], x[0])):
            print(f"  in {n:3d} run{'s' if n > 1 else ' '}, first {seed}: {p}")
    return 1 if bad else 0


def main(a):
    if len(a) > 2 and a[1] == "--judge":
        rc = 0
        for d in a[2:]:
            r, faults, fig = judge(d)
            print(line(r, faults, fig))
            if faults:
                print(show(faults, 60) + f"\n    again: {again(r, faults)}")
                rc = 1
        return rc
    if len(a) == 6 and a[1] == "--list":
        return lists(*a[2:])
    if len(a) > 2 and a[1] == "--watch":
        def opt(k, n=1):
            return a[a.index(k) + 1:a.index(k) + 1 + n] if k in a else None
        return watch(a[2], float((opt("--quiet") or [900])[0]), (opt("--until") or [None])[0], opt("--beat", 2))
    if len(a) in (4, 5) and a[1] == "--again":
        return replay(*a[2:])
    if len(a) > 2 and a[1] == "--sum":
        return total(a[2])
    if len(a) > 2 and a[1] == "--learn":
        return learn(a[2:])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
