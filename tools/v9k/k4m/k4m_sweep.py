#!/usr/bin/env python3
"""K4m (2026-12-03): the crowd gate's predictions against the pictures that follow them (tools/v9k/k4m/k4m_go.tcl's logs).

usage: k4m_sweep.py OUT [OUT ...] [--detail N]
For every "it comes" decision through the full count (OUT/k4m_yes.txt's Y lines) the window is the pictures from its tick
to the tick before the next entry of any queue (OUT/k4f_log.txt's E lines: a held head or a never-held one, the
motorcycle's too) or ED-209's next phase (k4j_ed.txt's P lines). In the window each of the decision's lines' counts (LINECNT, OUT/k4m_pics.txt) is compared with the
prediction for that line (the most of the decisions of that tick that cover it). Prints per run the decisions, those
with a picture above their prediction (shown less predicted: the deficit), the pictures over 16, and with --detail N the
N worst cases with the objects on the line (id:type:cells).
"""
import sys
from collections import defaultdict


def counts(h):
    s, out = 0, []
    for i in range(0, len(h), 2):
        s = (s + int(h[i:i + 2], 16)) & 255
        out.append(s if s < 128 else s - 256)
    return out


def objects(p, line):
    """the objects of picture record p covering window line `line`: id:type:cells"""
    objt, obji = bytes.fromhex(p["objt"]), bytes.fromhex(p["obji"])
    ys = p["ys"]
    nob = len(objt) // 2
    res = []
    hud = sum(1 for y in ys[:objt[0] if nob else len(ys)] if (line - y - 1) & 255 < 16)
    if hud:
        res.append("hud:%d" % hud)
    for c in range(nob):
        f = objt[2 * c]
        nx = objt[2 * c + 2] if c + 1 < nob else len(ys)
        k = sum(1 for y in ys[f:nx] if (line - y - 1) & 255 < 16)
        if k:
            oid = obji[2 * c] | obji[2 * c + 1] << 8
            res.append("%04X:%02X:%d" % (oid, p["types"][c] if c < len(p["types"]) else 255, k))
    return " ".join(res)


def run(out, detail):
    pics = []
    for ln in open(out + "/k4m_pics.txt"):
        f = ln.rstrip("\n").split(" | ")
        h = f[0].split()
        pics.append({"t": float(h[1]), "tick": int(h[2]), "lc": bytes.fromhex(f[1]), "objt": f[2], "obji": f[3],
                     "types": [int(v) for v in f[4].split(",") if v], "ys": [int(v) for v in f[5].split(",") if v]})
    ents = [int(ln.split()[2]) for ln in open(out + "/k4f_log.txt") if ln.startswith("E ")]
    try:                                    # (ED-209's phases end a window too: its arrival is decided apart, v9g_edin)
        ents += [int(ln.split()[2]) for ln in open(out + "/k4j_ed.txt") if ln.startswith("P ")]
    except FileNotFoundError:
        pass
    ents = sorted(ents)
    dec = defaultdict(dict)                 # tick -> line -> predicted
    info = {}
    try:
        yl = open(out + "/k4m_yes.txt").read().splitlines()
    except FileNotFoundError:
        yl = []
    for ln in yl:
        h, g = ln.split(" | ")
        p = h.split()
        tick, q, ty, top, n = int(p[2]), int(p[4]), int(p[5]), int(p[6]), int(p[7])
        for i, c in enumerate(counts(g)):
            dec[tick][top + i] = max(dec[tick].get(top + i, -99), c)
        info.setdefault(tick, []).append((float(p[1]), q, ty, top, n))
    t0 = pics[0]["tick"] if pics else 0
    worst = []
    nbad = 0
    for tick in sorted(dec):
        if tick < t0:
            continue
        nxt = next((e for e in ents if e > tick), 1 << 30)
        win = [p for p in pics if tick <= p["tick"] < nxt]
        most = None
        for p in win:
            for line, pr in dec[tick].items():
                if 0 <= line < 212:
                    d = p["lc"][line] - pr
                    if most is None or d > most[0]:
                        most = (d, line, p, pr)
        if most and most[0] > 0:
            nbad += 1
            worst.append((most[0], tick, nxt, info[tick], most))
    over = [(p["t"], max(p["lc"]), p["lc"].index(max(p["lc"]))) for p in pics if max(p["lc"]) > 16]
    print("%s: decisions %d (from tick %d), above the prediction %d, most deficit %s; pictures %d, over 16 %d%s" % (
        out.rstrip("/").split("/")[-1], sum(1 for t in dec if t >= t0), t0, nbad, max([w[0] for w in worst], default=0),
        len(pics), len(over), (" (first %.2f s %d at %d)" % over[0]) if over else ""))
    for d, tick, nxt, inf, (dd, line, p, pr) in sorted(worst, key=lambda w: -w[0])[:detail]:
        print("   deficit %d: decision tick %d (%s), window to %d; picture %.3f tick %d line %d shown %d predicted %d | %s" % (
            d, tick, ",".join("q%d ty%02X top%d n%d" % i[1:] for i in inf), nxt - 1, p["t"], p["tick"], line,
            p["lc"][line], pr, objects(p, line)))
    return nbad, len(over)


if __name__ == "__main__":
    args = sys.argv[1:]
    detail = 0
    if "--detail" in args:
        i = args.index("--detail")
        detail = int(args[i + 1])
        del args[i:i + 2]
    tb = to = 0
    for o in args:
        try:
            b, v = run(o, detail)
            tb += b
            to += v
        except FileNotFoundError as e:
            print(o, "missing", e.filename)
    print("all: decisions above their prediction %d, pictures over 16 %d" % (tb, to))
