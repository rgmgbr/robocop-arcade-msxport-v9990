#!/usr/bin/env python3
"""tools/v9k/m2y/m2y_wsum.py (m2y, 2026-12-13): a course's write watch (tools/v9k/m2y/m2y_wp.tcl: wp_cnt.txt,
wp_for.txt) summed: the writers of the tile cache's tables by zone (0 tc_slot+0-63, 1 tc_slot+64-511 the van's, 2
tc_tile) with their labels; tc_get's callers; the foreign tc_slot writes (tc_get's, bk_slot's) before vn_init, from
vn_init on (the van's state lives), by zone and by writer; the column job's ticks.

    m2y_wsum.py PREFIX COURSE [COURSE ...]     (PREFIX: the build's, e.g. W/m2y_runs/b0/game_v9k_test44)"""
import bisect
import glob
import os
import re
import sys

LAB = re.compile(r"^([A-Za-z_][\w.]*):\s+equ \$([0-9a-fA-F]+)")


def labels(path):
    d = {}
    for ln in open(path):
        m = LAB.match(ln)
        if m:
            d[m.group(1)] = int(m.group(2), 16)
    return d


class Names:
    def __init__(self, pre):
        main = labels(pre + ".labels")
        self.main = self._index(main, 0x4000, 0x8000)
        self.far = {}
        for f in glob.glob(pre + ".far*.labels"):
            m = re.search(r"\.far(\d+)\.labels$", f)
            if not m:
                continue
            bank = main.get(f"FAR{m.group(1)}_BANK")
            if bank is not None:
                self.far[bank] = self._index(labels(f), 0x8000, 0xC000)

    @staticmethod
    def _index(d, lo, hi):
        v = sorted((a, n) for n, a in d.items() if lo <= a < hi and not n.isupper())
        return ([a for a, _ in v], [n for _, n in v])

    def name(self, pc, bank):
        idx = self.main if pc < 0x8000 else self.far.get(bank)
        if idx is None:
            return f"{pc:04X}(bank {bank})"
        i = bisect.bisect_right(idx[0], pc) - 1
        if i < 0:
            return f"{pc:04X}"
        return f"{idx[1][i]}+{pc - idx[0][i]}"


def course(nm, c):
    cnt = [ln.split() for ln in open(os.path.join(c, "wp_cnt.txt"))]
    fo = [ln.split() for ln in open(os.path.join(c, "wp_for.txt"))]
    v = {w[2]: int(w[1]) for w in fo if w[0] == "V"}
    vi = v.get("vn_init")
    print(f"=== {c}: vn_init at {vi}, vn_vinit at {v.get('vn_vinit')}")
    zone = {0: [], 1: [], 2: []}
    for w in cnt:
        if w[0] == "C":
            pc, b, z = w[1].split(":")
            zone[int(z)].append((int(w[3]), nm.name(int(pc, 16), int(b)), int(w[5]), int(w[7]), w[9]))
    for z, tag in ((0, "tc_slot+0-63"), (1, "tc_slot+64-511 (the van's)"), (2, "tc_tile")):
        tot = sum(x[0] for x in zone[z])
        print(f"  zone {z} {tag}: {tot} writes, {len(zone[z])} writers")
        for n, name, f, l, a in sorted(zone[z], reverse=True)[:14]:
            print(f"    {n:8d}  {name:28s} ticks {f}-{l} first addr {a}")
    g = [(int(w[3]), w[1]) for w in cnt if w[0] == "G"]
    print("  tc_get's callers: " + ", ".join(f"{nm.name(int(k.split(':')[0], 16), int(k.split(':')[1]))} {n}"
                                             for n, k in sorted(g, reverse=True)))
    ws = [w for w in fo if w[0] == "W"]
    def split(lst):
        pre = [w for w in lst if vi is None or int(w[1]) < vi]
        post = [w for w in lst if vi is not None and int(w[1]) >= vi]
        return pre, post
    for tag, lst in (("tc_slot+0-63", [w for w in ws if int(w[2], 16) < 0xD140]),
                     ("tc_slot+64-511", [w for w in ws if int(w[2], 16) >= 0xD140])):
        pre, post = split(lst)
        print(f"  foreign writes into {tag}: {len(pre)} before vn_init, {len(post)} from vn_init on")
        by = {}
        for w in post:
            k = nm.name(int(w[5], 16), int(w[6]))
            by.setdefault(k, []).append(int(w[1]))
        for k, t in sorted(by.items()):
            print(f"    {k}: {len(t)} writes, ticks {t[0]}-{t[-1]}; first: " +
                  "; ".join([" ".join(w[1:4]) for w in post if nm.name(int(w[5], 16), int(w[6])) == k][:4]))
        if post:
            stk = {}
            for w in post:
                s = " ".join(nm.name(int(x, 16), -1) if int(x, 16) < 0x8000 else x for x in w[7:11])
                stk[s] = stk.get(s, 0) + 1
            for s, n in sorted(stk.items(), key=lambda x: -x[1])[:4]:
                print(f"      stack {n}: {s}")
    j = [w for w in fo if w[0] == "J"]
    pre, post = split(j)
    print(f"  the column job's ticks: {len(pre)} before vn_init, {len(post)} from vn_init on" +
          (f" ({post[0][1]}-{post[-1][1]}; first: {' '.join(post[0][1:])}; last: {' '.join(post[-1][1:])})" if post else ""))
    k = [w for w in fo if w[0] == "K"]
    if k:
        print(f"  the hook's code ran in {len(k)} ticks ({k[0][1]}-{k[-1][1]})")


def main():
    nm = Names(sys.argv[1])
    for c in sys.argv[2:]:
        course(nm, c)


if __name__ == "__main__":
    main()
