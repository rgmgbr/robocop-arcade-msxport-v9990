#!/usr/bin/env python3
"""TM3A (2026-12-03): a run's V9990 and OPL4 accesses (tools/v9k/tm3a/tm3a_io.tcl's io.txt) summed by phase and by
where the beam was, for the comparison of the game with the reference game.

    iocmp.py IO.TXT [--phases name:t0-t1,...] [--timeline]

The beam: P#5's VR/HR bits at each access (P picture: VR 0 and HR 0; H the horizontal non-display period; V the
vertical one, borders included); the line from the last calibration's VR rise (VR rises at the end of picture line
211; NTSC frames of 262 lines of 1,368 master clocks). Per phase: each port's accesses (read/write) by region, P#3's
registers by number and region (the values of the mode, interrupt and palette-control registers), the VDP commands
(R#52's opcodes), P#2's data, the OPL4's writes with the status polls before each, the line numbers of the writes
made in the picture and in the horizontal blanks.
"""
import collections
import sys

LINE = 1368 / 21477270.0
CMD = {0: "STOP", 1: "LMMC", 2: "LMMV", 3: "LMCM", 4: "LMMM", 5: "CMMC", 6: "CMMK", 7: "CMMM", 8: "BMXL", 9: "BMLX",
       10: "BMLL", 11: "LINE", 12: "SRCH", 13: "POINT", 14: "PSET", 15: "ADVN"}
PORT = {0x60: "P#0 VRAM", 0x61: "P#1 palette", 0x62: "P#2 command data", 0x63: "P#3 register data",
        0x64: "P#4 register select", 0x65: "P#5 status", 0x66: "P#6 interrupt flags", 0x67: "P#7 system control",
        0xC4: "OPL4 FM status/addr 0", 0xC5: "OPL4 FM data 0", 0xC6: "OPL4 FM addr 1", 0xC7: "OPL4 FM data 1",
        0x7E: "OPL4 wave addr", 0x7F: "OPL4 wave data"}
REG_WATCH = {6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 26, 27, 52}


def load(path):
    recs, cal_v, cal_h = [], [], []
    for ln in open(path):
        p = ln.split()
        if not p:
            continue
        if p[0] == "A" and len(p) >= 11:
            recs.append((float(p[1]), float(p[2]), int(p[3]), p[4], int(p[5]), int(p[6]), p[7], int(p[8]),
                         int(p[9]), int(p[10])))
        elif p[0] == "V" and len(p) == 2:
            cal_v.append(float(p[1]))
        elif p[0] == "H" and len(p) == 2:
            cal_h.append(float(p[1]))
    return recs, cal_v, cal_h


def beam(t, cal_v):
    """(line, clocks after the last picture end) from the last VR rise before t."""
    import bisect
    i = bisect.bisect_right(cal_v, t) - 1
    if i < 0:
        return None, None
    d = (t - cal_v[i]) / LINE
    k = int(d)
    return (212 + k) % 262, int((d - k) * 1368)


def region(vrhr):
    return "V" if vrhr & 2 else "H" if vrhr & 1 else "P"


def summarize(recs, cal_v, t0, t1):
    out = collections.OrderedDict()
    rs = [r for r in recs if t0 <= r[0] < t1]
    ports = collections.Counter()
    regs = collections.Counter()
    vals = collections.defaultdict(collections.Counter)
    cmds = collections.Counter()
    pal_lines = collections.Counter()
    reg_lines = collections.defaultdict(collections.Counter)
    vram_p = collections.Counter()
    opl = []
    for r in rs:
        ta, tb, n, d, port, pc, x, vrhr, v0, v1 = r
        rg = region(vrhr)
        if 0x60 <= port <= 0x6F or port in (0xC4, 0xC5, 0xC6, 0xC7, 0x7E, 0x7F):
            ports[(port, d, rg)] += n
        if port == 0x63 and x.startswith("R"):
            reg = int(x[1:])
            regs[(reg, d, rg)] += 1 if n == 1 else n
            if d == "w" and (reg in REG_WATCH or n == 1):
                vals[reg][v0] += 1
                if n > 1:
                    vals[reg][v1] += 1
            if d == "w" and reg == 52:
                cmds[(CMD[v0 >> 4], rg)] += 1
            if d == "w" and rg != "V":
                ln, ph = beam(ta, cal_v)
                reg_lines[reg][ln] += 1
        if port == 0x61 and d == "w" and rg != "V":
            ln, ph = beam(ta, cal_v)
            pal_lines[(rg, ln)] += n
        if port == 0x60 and rg == "P":
            vram_p[pc] += n
        if port in (0xC4, 0xC5, 0xC6, 0xC7, 0x7E, 0x7F):
            opl.append(r)
    # the OPL4: status polls (C4h reads) before each write burst
    polls_before = collections.Counter()
    nopoll = collections.Counter()
    pend = 0
    for r in opl:
        ta, tb, n, d, port, pc, x, vrhr, v0, v1 = r
        if d == "r" and port == 0xC4:
            pend += n
        elif d == "w":
            polls_before[min(pend, 9)] += 1
            if pend == 0:
                nopoll[port] += 1
            if n > 1:
                polls_before[0] += n - 1
                nopoll[port] += n - 1
            pend = 0
    return dict(n=len(rs), ports=ports, regs=regs, vals=vals, cmds=cmds, pal_lines=pal_lines, reg_lines=reg_lines,
                vram_p=vram_p, polls=polls_before, nopoll=nopoll)


def show(name, s, dur):
    fr = max(dur / (262 * LINE), 1e-9)
    print(f"\n## {name}: {dur:.2f} s ({fr:.0f} V9990 frames)")
    by = collections.defaultdict(dict)
    for (port, d, rg), c in s["ports"].items():
        by[(port, d)][rg] = c
    for (port, d) in sorted(by):
        c = by[(port, d)]
        print(f"  {PORT.get(port, f'{port:02X}h')} {d}: " + ", ".join(f"{rg} {c.get(rg, 0)}" for rg in "PHV" if rg in c)
              + f"  ({sum(c.values()) / fr:.1f}/frame)")
    rr = collections.defaultdict(dict)
    for (reg, d, rg), c in s["regs"].items():
        rr[(reg, d)][rg] = c
    print("  registers (P#3): " + "; ".join(f"R#{reg}{'r' if d == 'r' else ''} " + "/".join(
        f"{rg}{c[rg]}" for rg in "PHV" if rg in c) for (reg, d), c in sorted(rr.items())))
    for reg in sorted(s["vals"]):
        if reg in REG_WATCH:
            print(f"  R#{reg} values: " + ", ".join(f"{v:02X}h x{c}" for v, c in sorted(s["vals"][reg].items())[:16]))
    if s["cmds"]:
        print("  commands (R#52): " + ", ".join(f"{k} {rg} x{c}" for (k, rg), c in sorted(s["cmds"].items())))
    if s["pal_lines"]:
        pl = s["pal_lines"]
        print("  P#1 writes outside the vertical blank: " + ", ".join(
            f"{rg} line {ln}: {c}" for (rg, ln), c in sorted(pl.items(), key=lambda kv: -kv[1])[:14]))
    for reg, c in sorted(s["reg_lines"].items()):
        print(f"  R#{reg} written outside the vertical blank, lines: " + ", ".join(
            f"{ln}x{n}" for ln, n in sorted(c.items(), key=lambda kv: -kv[1])[:10]))
    if s["vram_p"]:
        print("  P#0 accesses during the picture by PC: " + ", ".join(
            f"{pc:04X}x{n}" for pc, n in s["vram_p"].most_common(8)))
    if s["polls"]:
        print("  OPL4 writes by the status polls before them: " + ", ".join(
            f"{k}{'+' if k == 9 else ''}: {c}" for k, c in sorted(s["polls"].items()))
              + "; with none, by port: " + ", ".join(f"{p:02X}h {c}" for p, c in sorted(s["nopoll"].items())))


def timeline(recs):
    last = {}
    print("# timeline: mode, display, interrupt, palette-control and system-control writes (changes only)")
    for r in recs:
        ta, tb, n, d, port, pc, x, vrhr, v0, v1 = r
        if d != "w":
            continue
        key = None
        if port == 0x63 and x.startswith("R") and int(x[1:]) in (6, 7, 8, 9, 13, 15, 10, 11, 12):
            key = f"R#{int(x[1:])}"
        elif port == 0x67:
            key = "P#7"
        if key and last.get(key) != v1:
            print(f"  {ta:9.4f} {key} = {v0:02X}h" + (f"..{v1:02X}h x{n}" if n > 1 else "") + f" pc {pc:04X} {region(vrhr)}")
            last[key] = v1


def main(argv):
    recs, cal_v, cal_h = load(argv[1])
    recs.sort()
    print(f"# {argv[1]}: {len(recs)} records, {sum(r[2] for r in recs)} accesses, t {recs[0][0]:.3f}-{recs[-1][1]:.3f} s,"
          f" {len(cal_v)} VR rises calibrated")
    if "--timeline" in argv:
        timeline(recs)
    if "--phases" in argv:
        for ph in argv[argv.index("--phases") + 1].split(","):
            name, span = ph.split(":")
            a, b = (float(v) for v in span.split("-"))
            show(name, summarize(recs, cal_v, a, b), b - a)


if __name__ == "__main__":
    main(sys.argv)
