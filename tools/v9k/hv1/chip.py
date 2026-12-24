#!/usr/bin/env python3
"""Whole games judged by the real V9990's rules (hv1, 2026-12-20): reads what tools/v9k/hv1/chip.tcl wrote (tools/v9k/hv1/chipq.tcl's courses).

    chip.py --check FOLDER ROM...      pass or fail (exit 1): every course under FOLDER against docs/HW_V9990.md's rules. ROM: the prefixes
                                       of the builds that played (their labels name the places). A default course of chipq.tcl that is not
                                       there, or a run cut short, fails too; --only a,b: these courses are asked for alone
    chip.py --same REF FOLDER          the courses of two folders picture by picture: the CRCs of the VRAM, the palette and the registers
                                       at every picture's first line (exit 1 at any difference). REF: openMSX's own picture (::ch_rule 0)
    chip.py --load FOLDER              a frame's work on every round: commands, dots, bytes of P#0, pictures shown
    chip.py --sites FOLDER ROM...      every place that sends a command, writes a register, the palette or reads, by round
    chip.py --events FOLDER ROM...     when it happened: each display-off and what changed after it, a backdrop not black, a palette byte in a drawn line
The rules checked have docs/HW_V9990.md's numbers (sources and reasons are there):
    1 the write mask opens the destination's layer alone     8 no scroll, layer or display register while the picture is drawn, but at ALLOW's places;
    2 a command is written only after CE was read as 0         the scrolls and R#13 in the run right after the VI, before P#0's bytes; a scroll's
    3 P#4 and P#3 never where an interrupt's routine that      high byte within the 9 bits that P1 uses
      selects registers can come (chip.tcl ch_ei)            9 a fill's colour repeats its pixel (outside the names)
    4 the mode's registers change only with the display off; 10 the VRAM read only at READS' places, no command running (from the address on), never in
      no port of the system or the kanji ROM in play           turn with writes or commands
    7 no palette byte while a line is drawn, the borders     14 no byte into the turbo R's own V9958 after the boot, but the test ROMs' sound monitor's
      included, and none in the frame's blank with the
      CPU's interrupts on, but at BORDER's places
  (EQ1, 2026-12-21: 7's borders, 8's run and high byte, 10's address, and 15 to 18)
   15 after a display-off nothing of the page shown changes 17 what the V9990's interrupt runs maps no bank of the cartridge while a sound effect's refill
      before the chip's next frame; no display-on while a      may be under it (V9_GATE's mask 2 keeps the frame's interrupt out), and none in the line's
      command runs                                          18 nor does it run code of a bank above B800h
   16 the backdrop is black while the display is off
   21 (kn1, 2026-12-22) every command is of a kind that a real machine has shown right: tools/v9k/sim/proven.txt (kinds.py has the other accesses' kinds)
A place that leaves one of them and is right as it is stands in a list below with its reason. The E lines of a chip.sites tell when each happened (--events)
"""
import collections
import re
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / d) for d in ("jy10", "sim")]
import proven  # noqa: E402

ROUND = {"0.0": "the front", "1.1": "round 1", "2.2": "round 2", "255.3": "the bonus round", "4.4": "round 4", "3.5": "round 5",
         "255.6": "the second shooting range"}


def read(p):
    out = {}
    for ln in Path(p).read_text().splitlines():
        m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
        if m:
            out[m[1]] = int(m[2], 16)
    return out


class Names:
    """a place in the code (PC, the bank at A000h, the map) -> its routine, from one build's label files"""
    def __init__(self, prefix):
        self.main = read(prefix + ".labels")
        self.far, self.p0, self.ram, self.mon = {}, {}, [], None
        code = re.compile(r"[a-z]")
        for f in sorted(Path(prefix).parent.glob(Path(prefix).name + ".far*.labels")):
            n = re.search(r"\.far(\d*)\.labels$", f.name)
            if not n:
                continue
            n = n[1]
            bank = self.main.get(f"FAR{n}_BANK")
            own = {k: a for k, a in read(f).items() if k not in self.main and not re.match(r"X\d*_|X[0-9]", k) and code.search(k)}
            if bank is not None:
                self.far[bank] = sorted((a, f"{k}") for k, a in own.items() if 0xA000 <= a < 0xC000)
                if "mn_ftab" in own and "mn_wv" in own:       # a test ROM's sound monitor, msx/opl4/pwmon.asm, up to its last V9958 access
                    self.mon = (bank, own["mn_ftab"], own["mn_wv"])
            self.p0[n] = sorted((a, k) for k, a in own.items() if 0x100 <= a < 0x2000)
        self.p1 = sorted((a, k) for k, a in self.main.items() if 0x4000 <= a < 0x8000 and code.search(k))
        f = Path(prefix + ".snd.labels")                       # (the sound's bank at 8000h)
        self.snd = sorted((a, k) for k, a in read(f).items() if 0x8000 <= a < 0xA000 and k not in self.main) if f.exists() else []
        self.r = sorted((a, k) for k, a in self.main.items() if a >= 0xC000)

    @staticmethod
    def near(t, pc):
        best = None
        for a, k in t:
            if a > pc:
                break
            best = (a, k)
        return best

    def monitor(self, pc, bank):
        return self.mon is not None and bank == self.mon[0] and self.mon[1] <= pc < self.mon[2]

    def name(self, pc, bank, m):
        if pc < 0x4000:
            t, pre = self.p0.get({"4": "35", "3": "41"}.get(m, "31"), []), "p0 "
            b = self.near(t, pc)
            if b is None or b[1].endswith("_e"):           # (EQ1) behind the end of one of the map's pieces: round 1's own code (msx/v9k/v9r.asm)
                t = self.p0.get("31", [])
        elif pc < 0x8000:
            t, pre = self.p1, ""
        elif pc < 0xA000:
            t, pre = self.snd, "sound "
        elif pc < 0xC000:
            t, pre = self.far.get(bank, []), ""
        else:
            t, pre = self.r, "RAM "
        b = self.near(t, pc)
        return f"{pre}{b[1]}+{pc - b[0]}" if b else f"{pre}{pc:04X}"


def sites(folder):
    out = {"C": [], "G": [], "P": [], "E": []}
    head = ""
    for ln in (folder / "chip.sites").read_text().splitlines():
        if ln[:2] in ("C ", "G ", "P "):
            k, v = ln[2:].rstrip("\n").split(" : ")
            out[ln[0]].append((k.split(), v))
        elif ln[:2] == "E ":
            out["E"].append(ln[2:])
        else:
            head = ln.split()
    return head, out


def courses(folder):
    folder = Path(folder)
    if (folder / "chip.sites").exists():
        return [folder]
    return sorted(p.parent for p in folder.glob("*/chip.sites") if p.parent.name != "zero")


def rnd(w):
    return ROUND.get(w, f"map {w.split('.')[0]} round {w.split('.')[1]}")


def pick(names, course):
    """the build that played the course: the cheat's for f5, f5d and bn, the invulnerable one's for i5, else the first"""
    want = {"f5": "_cheat", "f5d": "_cheat", "bn": "_cheat", "i5": "_cheatinv"}.get(course)
    for p, n in names:
        if want and p.endswith(want):
            return n
    return names[0][1]


# the places that may read the VRAM (rule 10): the routine's label -> why. A copy in page 0's RAM has no label of its own: by its map
READS = {
    "vb_tr": "power-on: is there a V9990", "m2ct1": "map 2's windows: the names they are composed from",
    "m2cr3": "as m2ct1, a row whole (EQ1)",
    "vv_rdn": "map 2's arena, made before the van's fight", "vs1s": "as vv_rdn", "vs1r": "as vv_rdn", "vd_row": "the van's door", "vd_cell": "as vd_row",
    "vdk1": "as vd_row",
}
READS_P0 = {"2": "the van's arena (msx/v9k/v9vanr.asm vtn)", "4": "the windows (msx/v9k/v9shut4.asm s4_rd)", "3": "as round 4's", "5": "as round 4's", "6": "as round 4's", "7": "as round 4's"}
# (rule 8) registers written while the picture is drawn: (register, the round or None, the routine's label or None) -> why that is right
ALLOW = {
    (13, "255.3", None): "the shooting range's lower half: on lines that look the same in both banks; shown right by a real machine (test ROM 56)",
    (13, "255.0", None): "the same: the range's last picture, when the round's number is 0 already",
    (13, "255.6", None): "the same range in round 6 (r6): one code",
    (8, None, "vo_r8"): "a window's or GAME OVER's display on or off: all black there; map 1's own", (8, None, "flr8"): "a text's: all black there",
    (8, None, "b9_r8"): "the bonus round's display on (b9_don): all black there, T's cells and pens (seen: 0 dots lit in the first picture after it)",
    (8, None, "FF_OWN"): "the front's own", (8, None, "vlo"): "map 1's windows",
}
FREE = {9, 10, 11, 12, 14}                  # the interrupts' own registers and the palette's pointer: map 1 writes them amid the picture
RUN = {13, 17, 18, 19, 20, 21, 22, 23, 24}  # (rule 8) the registers of the run right after the VI


KINDS = proven.commands()


def right(table, w, who):
    """does this list hold the place? (the round or None, the routine's label or None) -> why it is right as it is"""
    return any((b is None or b == w) and (c is None or who.split("+")[0].endswith(c)) for b, c in table)


# (rule 7) palette bytes in the drawn borders, or in the blank with the interrupts on: (the round, the routine) -> why that is right (none is: round 1 has none)
BORDER = {
}
# (rule 15) places that change the page after a display-off within the frame
OFF = {
    (None, "vf_p1"): "the way to the front after GAME OVER: R#6-R#24 in one run, the display's bit among them. Round 1's own and every round's: in the vertical blank, both banks' "
                     "black black (HW61: till then at any line, and round 1's screen turned light for the frame), the front's first page comes black",
}
# (HW61) the same, by a cheat build's F5 alone (the courses that press it): the game itself never goes there with the picture on
OFF_F5 = {
    ("255.3", "b9_r8"): "F5 amid the shooting range (msx/v9k/v9bonus.asm b9_off): the colours by lines stop with the display bit, so that one frame may stand in one band's colours. "
                        "The range's own end goes by b9_black, a whole frame before anything changes",
    ("255.6", "b9_r8"): "the same range in round 6",
}
F5_RUNS = ("f5", "f5d", "i5")
# (rule 16) a backdrop that is not black while the display is off
BACK = {
    ("0.0", "vbp4"): "the power-on: map 1's palette goes in whole before the first picture, then entry 0 black (2 ms): right on real machines since test ROM 20",
    ("0.0", "v9s_init"): "as vbp4", ("0.0", "mpr0"): "as vbp4", ("0.0", "mpr1h"): "mpr0's place, behind a label of its own since round 8 has a head of its own (oc2b)",
}
# (rule 8) R#13 or a scroll written in the blank behind P#0's bytes (none is right by itself)
LATE = {
}
# (rule 17) the interrupt's own bank changes (the sources' walk: v9rules.py MAY_MAP)
BANKS = {
    (None, "snd_isr"): "the music that a V9958's VBL left to the end of the blank's work (v9_irq, V9_BUSY): that VBL cannot come amid a refill, so none is under it",
    (None, "pcm_back"): "as snd_isr: its end", (None, "map_sa"): "as snd_isr: the driver's own",
    (None, "ps_ref60"): "as snd_isr: the refill that this tick makes itself (msx/sound.asm sr_due, sr_end; HW61): the V9990's frame, at whose end it stands, waits for a refill's end",
}


def judge(folder, names):
    head, s = sites(folder)
    nm = pick(names, folder.name)
    bad = collections.defaultdict(list)
    ncmd = 0

    def at(w, pc, bank):
        return nm.name(int(pc, 16), int(bank), w.split(".")[0])
    for k, v in s["C"]:
        w, pc, bank, seg, op, h, wm, arg, lop, sx, ce, ei, p = k
        e = v.split("{")[0].split()
        n = int(e[0])
        ncmd += n
        who = f"{rnd(w)}: {at(w, pc, bank)}"
        m = int(wm[2:], 16)
        half, other = (m >> 8, m & 255) if h == "h1" else (m & 255, m >> 8)
        o = int(op[2:], 16) >> 4
        kind = proven.command(o, int(sx[1:]), int(h[1:]), int(lop[3:], 16), int(arg[3:]))
        if p == "p1" and kind not in KINDS and not any(x.startswith(kind) for x in proven.LISTED):
            bad[21].append((n, f"{who}: {kind}, which no real machine has shown"))
        if p == "p1" and other and o not in (0, 3, 5, 13, 14, 15):
            bad[1].append((n, f"{who} {op} mask {wm[2:]} to layer {'B' if h == 'h1' else 'A'}, lines {e[2]}-{e[3]}, x {e[4]}-{e[5]}"))
        if ce == "ce0":
            bad[2].append((n, f"{who} {op}"))
        if ei == "ei2":
            bad[3].append((n, f"{who} {op}: a command with the interrupts on"))
        if o == 2 and int(e[2]) < 1920:
            fc = v.split("{")[1][:4]
            if len(set(fc)) != 1:
                bad[9].append((n, f"{who} FC {fc}"))
    for k, v in s["G"]:
        r, w, pc, bank, seg, beam, ch, d = k[:8]
        i = int(r[1:])
        if d != "d1" or ch != "ch" or i in FREE:
            continue
        who = at(w, pc, bank)
        if i in RUN and beam == "b2" and k[8:] == ["n1"] and not right(LATE, w, who):
            bad[8].append((int(v), f"{rnd(w)}: {who} {r} in the blank behind the table and the names, not in the run right after the VI"))
        if i in (6, 7) or i > 25:
            bad[4].append((int(v), f"{rnd(w)}: {who} {r} beam {beam[1]}"))
        elif beam != "b2" and not any(i == a and (b is None or b == w) and (c is None or c in who) for a, b, c in ALLOW):
            bad[8].append((int(v), f"{rnd(w)}: {who} {r} beam {beam[1]}"))
    for k, v in s["P"]:
        if k[0] == "ei4" and "." not in k[1]:
            bad[0] = [(0, "")]                  # the hook's first form (hv1_runs/ref58, bad58): P#4's rows tell no round and no interrupts' state,
            continue                            # and P#0's reads neither a running command nor their turn with the writes
        t, w, pc, bank = k[:4]
        n = int(v)
        who = f"{rnd(w)}: {at(w, pc, bank)}"
        if t == "ei4":
            if k[-1] == "i2":
                bad[3].append((n, f"{who}: P#4 with the interrupts on, {k[5]}"))
        elif t == "w1" and k[-1] in ("b0", "b3", "b4", "b5"):
            if k[-1] == "b0" or not right(BORDER, w, at(w, pc, bank)):
                bad[7].append((n, f"{who}{'' if k[-1] == 'b0' else ': in the drawn ' + {'b3': 'lower border', 'b4': 'upper border', 'b5': 'border of a line'}[k[-1]]}"))
        elif t == "w1" and k[-1] == "b2" and k[5] == "ei1" and not right(BORDER, w, at(w, pc, bank)):
            bad[7].append((n, f"{who}: in the frame's blank with the interrupts on (a sound's refill may push it into the border)"))
        elif t == "ra" and k[5] == "c1":
            bad[10].append((n, f"{who}: a read address set while a command runs"))
        elif t == "sy":
            bad[8].append((n, f"{who}: {k[5]} = {k[6][1:]}, above the 9 bits that P1 uses"))
        elif t == "of" and not right(OFF, w, at(w, pc, bank)) and not (folder.name in F5_RUNS and right(OFF_F5, w, at(w, pc, bank))):
            bad[15].append((n, f"{who}: the display off amid the frame, then {k[5]} changed before the chip's next one"))
        elif t == "dn" and k[5] == "c1":
            bad[15].append((n, f"{who}: the display on while a command still runs"))
        elif t == "bt" and n and not right(BACK, w, at(w, pc, bank)):
            bad[16].append((n, f"microseconds: {who}: the backdrop is entry {k[5][1:]}, {k[6][1:]}, with the display off"))
        elif t == "bk" and (k[6] == "i2" or k[8] == "f1" or k[7] == "g3") and not right(BANKS, w, at(w, pc, bank)):
            bad[17].append((n, f"{who}: the V9990's {'frame' if k[6] == 'i1' else 'line'} interrupt maps a bank at {k[5]}000h" +
                            (" amid a refill" if k[8] == "f1" else ", and the gate lets it in amid a refill")))
        elif t == "hi":
            bad[18].append((n, f"{who}: the V9990's interrupt runs code at {pc}h"))
        elif t[0] in "wr" and t[1:] in ("2", "7", "8", "9", "A", "B", "C", "D", "E", "F") and w != "0.0" and not (t == "wF" and k[5] == "v0"):
            bad[4].append((n, f"{who} port 6{t[1:]}h"))
        elif t == "r0":
            m = w.split(".")[0]
            lab = at(w, pc, bank)
            ok = READS_P0.get(m) if lab.startswith("p0 ") else READS.get(lab.split("+")[0])
            if not ok:
                bad[10].append((n, f"{who}: a new place reads the VRAM"))
            if k[7:8] == ["c1"]:
                bad[10].append((n, f"{who}: read while a command runs"))
            if k[6] == "a0":
                bad[10].append((n, f"{who}: reads and writes in turn on P#0"))
            if k[6] == "a2":
                bad[10].append((n, f"{who}: reads on after a command, with no address of its own"))
        elif t == "v58" and not nm.monitor(int(pc, 16), int(bank)):
            bad[14].append((n, f"{who} writes into the V9958 (its message, or the monitor's screen, is spoiled)"))
    for e in s["E"]:
        if " ERROR " in e:
            bad[15].append((1, f"the probe failed: {e}"))
    if "cal" in head and "none" in head[-1]:
        bad[7].append((1, "the probe did not find the V9990's phase: the borders are not judged"))
    return head, ncmd, bad


WANT = ("idle", "f5", "bn", "f5d", "r1", "r2", "o1", "o2", "o4", "o5", "g1", "g2", "g4", "g5", "r4c", "r5c", "bn6")        # chipq.tcl's default courses (i5 wants the invulnerable build)


def lacking(folder, only=None):
    """the courses that are not there and the runs that did not come to their own end: [text]. A check of nothing proves nothing"""
    cs = {c.name: c for c in courses(folder)}
    want = only if only is not None else [Path(folder).name] if (Path(folder) / "chip.sites").exists() else WANT
    return [f"{n}: not played" for n in want if n not in cs] + \
        [f"{n}: cut short (its run has no bn.done, no c54.done)" for n, c in cs.items() if not any((c / x).exists() for x in ("bn.done", "c54.done"))]


def check(folder, names, rules=(1, 2, 3, 4, 7, 8, 9, 10, 14, 15, 16, 17, 18, 21), only=None):
    no = lacking(folder, only)
    print("".join(f"{x}\n" for x in no), end="")
    rc = int(bool(no))
    for c in courses(folder):
        head, ncmd, bad = judge(c, names)
        n = {r: sum(x for x, _ in bad[r]) for r in rules if bad[r]}
        print(f"{c.name}: {head[5]} frames, {ncmd} commands, to {head[7]} s: " + (", ".join(f"rule {r}: {n[r]}" for r in n) if n else "every rule kept" if "cal" in head else "the older rules kept") +
              (" (the log's first form: rule 3 on P#4 and rule 10's order not judged)" if bad[0] else "") +
              ("" if "cal" in head else " (a log from before EQ1: the borders, the run after the VI and rules 15 to 18 not judged)"))
        for r in rules:
            for x, t in sorted(bad[r], reverse=True)[:14]:
                print(f"    rule {r}  {x:7d}  {t}")
        rc |= bool(n) or "cal" not in head            # (what was not judged has not passed)
    return rc


def crcs(p):
    return [ln.split() for ln in (p / "chip.crc").read_text().splitlines()]


def same(ref, folder):
    no = lacking(folder, [])
    print("".join(f"{x}\n" for x in no), end="")
    rc = int(bool(no) or not courses(folder))
    tot = [0, 0]
    for c in courses(folder):
        r = Path(ref) / c.name
        if not (r / "chip.crc").exists():
            print(f"{c.name}: no reference")
            rc = 1
            continue
        a, b = crcs(r), crcs(c)
        n = min(len(a), len(b))
        eq = sum(1 for x, y in zip(a, b) if x == y)
        first = next((x[0] for x, y in zip(a, b) if x != y), None)
        ok = eq == n and len(a) == len(b) and n > 0
        tot[0] += eq
        tot[1] += max(len(a), len(b))
        print(f"{c.name}: {eq} of {max(len(a), len(b))} pictures' memory, palette and registers the same" + ("" if ok else f"; the first other one at {first} s"))
        rc |= not ok
    print(f"{'PASS' if not rc else 'FAIL'}: {tot[0]} of {tot[1]}")
    return rc


TV, TM, BV, BM = 56, 115, 9, 18              # openMSX's P1 tables: ticks of 42.95 MHz a dot, LMMV and LMMM, in the picture (the sprites on) and in the blank


def spread(v):
    s = sorted(v)
    return sum(s) / len(s), s[int(len(s) * 0.99)], s[-1]


def frames(folder):
    """(round, time, flow, shown, [chip.frames' counts], layer A's scroll or None, course) of each frame"""
    for c in courses(folder):
        for ln in (c / "chip.frames").read_text().splitlines():
            f = ln.split()
            yield f"{f[1]}.{f[2]}", float(f[0]), int(f[3]), int(f[4]), list(map(int, f[5:18])), int(f[18]) if len(f) > 18 else None, c.name


def engine(v):
    return (v[1] * TM + v[3] * TV + v[2] * BM + v[4] * BV) / 42954.54


def load(folder):
    """what each frame, and each picture shown in play, asks of the chip on every round (openMSX's times), how many frames a picture stays, how far
    layer A moves a picture. The windows and texts (a fill in the frame, or no picture for half a second) stand apart"""
    fr, pics = collections.defaultdict(list), collections.defaultdict(list)
    acc, last, lsh, lx, n = None, None, None, None, 0
    win = 0.0
    for w, t, flow, sh, v, x, c in frames(folder):
        if last != (w, flow, c):
            acc, lsh, n, last, lx = None, sh, 0, (w, flow, c), x
            win = t + 4.0                       # (the round's set-up and its opening)
            continue
        if v[3] or v[4]:
            win = max(win, t + 0.5)
        if flow or w not in ROUND or w == "0.0":
            continue
        if t < win:
            acc, lsh, n, lx = None, sh, 0, x
            continue
        fr[w].append((v[0], engine(v), v[5], v[6], v[9], t, c))
        if w in ("255.3", "255.6"):
            continue
        n += 1
        acc = v if acc is None else [p + q for p, q in zip(acc, v)]
        if sh != lsh:
            d = None if x is None or lx is None else abs((x - lx + 256) % 512 - 256)
            if n <= 30:
                pics[w].append((n, acc[0], acc[1] + acc[2], acc[5] + acc[6], engine(acc), d, t, c))
            acc, lsh, lx, n = None, sh, x, 0
    order = [k for k in ROUND if k in fr]
    print("a frame in play: frames | commands: mean, 99% under, most | the engine, ms | P#0 bytes in the picture | P#0 bytes in the blank | palette bytes in line blanks")
    for k in order:
        v = fr[k]
        print(f"{ROUND[k]:16s} {len(v):7d} | " + " | ".join(("%.2f %.2f %.2f" if i == 1 else "%.1f %d %d") % spread([y[i] for y in v]) for i in range(5)))
    print("a picture in play: pictures, a second | frames each: 2 or less, 3, 4, 5 or more | commands: mean, 99% under, most | the engine, ms | P#0 bytes")
    for k in order:
        v = pics.get(k, [])
        if len(v) < 60:
            continue
        f = sum(y[0] for y in v)
        n = [sum(1 for y in v if y[0] <= 2), sum(1 for y in v if y[0] == 3), sum(1 for y in v if y[0] == 4), sum(1 for y in v if y[0] >= 5)]
        print(f"{ROUND[k]:16s} {len(v):7d} {len(v) / f * 59.92:5.1f} | " + " ".join(f"{100 * z / len(v):.1f}%" for z in n) +
              " | %.1f %d %d" % spread([y[1] for y in v]) + " | %.2f %.2f %.2f" % spread([y[4] for y in v]) + " | %.0f %d %d" % spread([y[3] for y in v]))
    print("the scroll in play (pictures in which layer A moves): how far a picture jumps, in dots")
    for k in order:
        v = [y for y in pics.get(k, []) if y[5] and y[5] < 64]
        if len(v) < 30:
            continue
        h = collections.Counter(y[5] for y in v)
        f = sum(y[0] for y in v)
        print(f"{ROUND[k]:16s} {len(v):6d} pictures, {len(v) / f * 59.92:5.1f} a second; frames each " +
              " ".join(f"{n}:{100 * sum(1 for y in v if y[0] == n) / len(v):.0f}%" for n in range(1, 8)) +
              "; dots " + " ".join(f"{d}:{100 * c / len(v):.0f}%" for d, c in sorted(h.items()) if c * 50 > len(v)))
    return 0


def table(folder, names):
    for c in courses(folder):
        head, s = sites(c)
        nm = pick(names, c.name)
        print("==", c.name, " ".join(head))
        agg = collections.Counter()
        for k, v in s["C"]:
            w, pc, bank = k[0], k[1], k[2]
            agg[("C", rnd(w), nm.name(int(pc, 16), int(bank), w.split(".")[0]), " ".join(k[4:]))] += int(v.split()[0])
        for k, v in s["G"]:
            r, w, pc, bank, seg, beam, ch, d = k
            agg[("G", rnd(w), nm.name(int(pc, 16), int(bank), w.split(".")[0]), f"{r} {beam} {ch} {d}")] += int(v)
        for k, v in s["P"]:
            if k[0] == "ei4" and "." not in k[1]:
                # (the hook's first form, as in hv1_runs/ref58: "ei4 PC BANK SEGMENT R#n", no round and no interrupts' state)
                agg[("P", "", nm.name(int(k[1], 16), int(k[2]), "0"), f"ei4 {k[4]}")] += int(v)
            else:
                # every other row, ei4's of chip.tcl today too: "TYPE ROUND PC BANK SEGMENT ..."
                agg[("P", rnd(k[1]), nm.name(int(k[2], 16), int(k[3]), k[1].split(".")[0]), f"{k[0]} {' '.join(k[5:])}")] += int(v)
        for k, n in sorted(agg.items()):
            print(f"{k[0]} {k[1]:16s} {k[2]:26s} {k[3]:60s} {n}")
    return 0


def events(folder, names):
    for c in courses(folder):
        head, s = sites(c)
        nm = pick(names, c.name)
        print("==", c.name, " ".join(head))
        for e in s["E"]:
            t, k = e.rsplit(": ", 1)
            k = k.split()
            print(f"{t}: {rnd(k[0])}: {nm.name(int(k[1], 16), int(k[2]), k[0].split('.')[0])} {' '.join(k[4:])}")
    return 0


def main(a):
    only = None
    if "--only" in a:
        i = a.index("--only")
        only, a = a[i + 1].split(","), a[:i] + a[i + 2:]
    if len(a) >= 3 and a[1] == "--same":
        return same(a[2], a[3])
    if len(a) >= 3 and a[1] == "--load":
        return load(a[2])
    if len(a) >= 4 and a[1] in ("--check", "--sites", "--events"):
        names = [(p, Names(p)) for p in a[3:]]
        return check(a[2], names, only=only) if a[1] == "--check" else (table if a[1] == "--sites" else events)(a[2], names)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
