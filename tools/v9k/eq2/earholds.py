"""tools/v9k/eq2/earholds.py (eq2a, 2026-12-22): how long the interrupts that the effects' ring lives on have to wait, what runs meanwhile, and when a refill's bytes are written.
    earholds.py RUN... [-v]     RUN: a folder of tools/v9k/eq2/ears.tcl recorded with ::ea_hold 1 (ears.txt; the build's labels beside its ROM)
Everything in lines of 63.7 microseconds, for the interrupts that came while an effect held the slot. The frames of 313 lines that the drift tool puts in, and the
frame after each, are left out."""
import bisect
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

LINE = 1368 / 21.477270
VBL = 262 * LINE


class Names:
    """an address with the cartridge's blocks -> the routine: the label at or below it, from the listing of the bank that is there"""
    def __init__(self, pre):
        self.pre, self.main = pre, self.read(Path(pre + ".labels"))
        self.bank = {}                                          # block -> its own listing (the labels that no other bank has)
        for n, v in self.main.items():
            m = re.fullmatch(r"FAR(\d*)_BANK", n)
            f = Path(f"{pre}.far{m[1]}.labels") if m else None
            if m and f.exists():
                self.bank.setdefault(v, (f"FAR{m[1]}", self.read(f)))
        self.snd = self.read(Path(pre + ".snd.labels"))
        self.tab = {}

    @staticmethod
    def read(p):
        return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", p.read_text(), re.M)}

    def table(self, k):
        if k not in self.tab:
            if k == "main":
                l = [(v, n) for n, v in self.main.items() if (0x4000 <= v < 0x8000 or v >= 0xC000) and not n.isupper()]
            elif k == "v9r":                                    # (the V9990's renderer in the RAM of page 0, msx/v9k/v9r.asm: FAR31's listing)
                f = Path(self.pre + ".far31.labels")
                l = [(v, n) for n, v in self.read(f).items() if 0x100 <= v < 0x4000 and self.main.get(n) != v and not n.isupper()] if f.exists() else []
            elif k == "snd":
                l = [(v, n) for n, v in self.snd.items() if 0x8000 <= v < 0xA000 and self.main.get(n) != v]
            else:
                l = [(v, n) for n, v in self.bank[k][1].items() if 0xA000 <= v < 0xC000 and self.main.get(n) != v]
            self.tab[k] = sorted(l)
        return self.tab[k]

    def __call__(self, look):
        a, b8, ba = (int(x, 16) for x in look.split(":"))
        if a < 0x4000:
            k, w = "v9r", "V9990"
        elif 0x8000 <= a < 0xA000:
            k, w = ("snd", "sound") if b8 == self.main.get("SND_BANK") else (None, f"block {b8:02X}h")
        elif 0xA000 <= a < 0xC000:
            k, w = (ba, self.bank[ba][0]) if ba in self.bank else (None, f"block {ba:02X}h")
        else:
            k, w = "main", "main" if a < 0x8000 else "RAM"
        if k is None:
            return f"{w} {a:04X}h"
        t = self.table(k)
        i = bisect.bisect(t, (a, "~")) - 1
        return f"{w} {t[i][1]}" if i >= 0 else f"{w} {a:04X}h"


def pct(l, p):
    l = sorted(l)
    return l[min(len(l) - 1, int(len(l) * p / 100))] if l else float("nan")


def read(run):
    """[(place, kind, moment, wait, looks)], [(place, event, wait of its interrupt, lines from the interrupt to the refill, its first byte, its last byte, samples)],
    [(place, lines to its last byte, samples)] of the refills that no interrupt asked for"""
    ev = [l.split() for l in (Path(run) / "ears.txt").read_text().splitlines()]
    t = [float(e[0]) for e in ev if e[1:3] == ["i", "v"]]
    long_ = [(a, b) for a, b in zip(t, t[1:]) if 275 < (b - a) * 1e6 / LINE < 330]      # (the drift tool's frame of 313 lines makes two long ones, blank to blank: 289 and 286)
    la = [a for a, _ in long_]

    def odd(x):
        i = bisect.bisect(la, x) - 1
        return i >= 0 and x < long_[i][1] + VBL / 1e6 or i + 1 < len(la) and x > la[i + 1] - 0.004
    pre = next(e[-1] for e in ev if e[1:3] == ["M", "machine"])
    place, up, holds, fills, extra, last, wait = "?", {}, [], [], [], None, {}
    for e in ev:
        x, k = float(e[0]), e[1]
        if k == "s":
            m, r = int(e[2]), int(e[3])                         # (as ears.py's Run.place)
            place = "the range" if m == 255 or r == 3 else f"round {r}" if r else "the name entry" if e[5] == "4" else "the front"
        elif place == "?":                                      # (before the game's first tick the RAM is what the power-on left)
            continue
        elif k == "i":
            up[e[2]] = x
            wait[e[2]] = None
        elif k == "o" and e[2] in up:
            w = (x - up[e[2]]) * 1e6 / LINE
            wait[e[2]] = (up[e[2]], w)
            if not odd(x):
                holds.append([place, e[2], up[e[2]], w, ()])
            else:
                holds.append(None)
        elif k == "h" and holds and holds[-1]:
            holds[-1][4] = tuple(e[4:])
        elif k == "R":
            kind = "h" if int(e[2]) else "v"
            last = (x, int(e[2]), wait.get(kind))
            wait[kind] = None                                   # (test ROM 61 fills the ring once more at the music tick's end: those are no interrupt's)
        elif k == "b" and last:
            x0, n, w = last
            last = None
            if w:
                d = (x0 - w[0]) * 1e6
                if 0 <= d < 20000 and not odd(x0):
                    fills.append((place, n, w[1], d / LINE, (d + float(e[3])) / LINE, (d + float(e[4])) / LINE, int(e[2])))
            else:
                extra.append((place, float(e[4]) / LINE, int(e[2])))
    return pre, [h for h in holds if h], fills, extra


def main():
    runs = [a for a in sys.argv[1:] if a[0] != "-"]
    H, F, X, names = defaultdict(list), defaultdict(list), defaultdict(list), {}
    for run in runs:
        pre, h, f, x2 = read(run)
        names.setdefault(pre, Names(pre))
        for p, k, x, w, looks in h:
            H[p, k].append((w, x, run, tuple(names[pre](q) for q in looks), looks))
        for p, n, *v in f:
            F[p, n].append(v)
        for p, *v in x2:
            X[p].append(v)
    print("HOLDS. The V9958's interrupts that came while an effect held the slot: how many lines each waited until its flag was read")
    print(f"  {'place':12s} {'of':6s} {'interrupts':>10s} {'half':>6s} {'99 %':>6s} {'99.9 %':>6s} {'longest':>7s}   longer than 2 / 5 / 10 / 14 / 18 / 21 / 28 / 40 lines")
    for (p, k), l in sorted(H.items()):
        w = [x[0] for x in l]
        print(f"  {p:12s} {'line' if k == 'h' else 'blank':6s} {len(w):10d} {pct(w, 50):6.1f} {pct(w, 99):6.1f} {pct(w, 99.9):6.1f} {max(w):7.1f}   " + " / ".join(str(sum(x > n for x in w)) for n in (2, 5, 10, 14, 18, 21, 28, 40)))
    print("\nWHAT RAN. Every wait of two lines and more, by the routine that most of its looks (one a line) fell in: how many, the usual (half), the longest, where")
    by = defaultdict(list)
    for (p, k), l in H.items():
        for w, x, run, nm, looks in l:
            if nm:
                by[Counter(nm).most_common(1)[0][0]].append((w, p, k, x, run, nm))
    for n, l in sorted(by.items(), key=lambda x: -max(y[0] for y in x[1])):
        w = [x[0] for x in l]
        a = max(l)
        c = Counter(f"{x[1]}, its {'lines' if x[2] == 'h' else 'blank'}" for x in l)
        print(f"  {n:28s} {len(w):6d}  usual {pct(w, 50):5.1f}  longest {max(w):5.1f} ({a[4]} at {a[3]:.4f})   " + ", ".join(f"{q} {m}" for q, m in c.most_common(5)))
        if "-v" in sys.argv:
            print("        all that ran in the longest: " + ", ".join(f"{q} {m}" for q, m in Counter(a[5]).most_common(8)))
    print("\nREFILLS. From the interrupt's coming up to the refill's start, its first byte and its last, in lines (half of them / 99 % / the longest), and its samples")
    for (p, n), l in sorted(F.items()):
        s = [f"{pct([x[i] for x in l], 50):5.1f} /{pct([x[i] for x in l], 99):5.1f} /{max(x[i] for x in l):5.1f}" for i in (1, 2, 3)]
        print(f"  {p:12s} event {n} {len(l):7d}   start {s[0]}   first {s[1]}   last {s[2]}   samples {pct([x[4] for x in l], 50)} (most {max(x[4] for x in l)})")
    for p, l in sorted(X.items()):
        print(f"  {p:12s} no interrupt's {len(l):6d}   from its start to its last byte {pct([x[0] for x in l], 50):.1f} / {pct([x[0] for x in l], 99):.1f} / {max(x[0] for x in l):.1f}   samples {pct([x[1] for x in l], 50)} (most {max(x[1] for x in l)})")


if __name__ == "__main__":
    main()
