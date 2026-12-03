#!/usr/bin/env python3
"""Every V9990 palette write's place on the beam (TM2A, 2026-12-02): tools/v9k/paltime.tcl's log.

    paltime.py OUT/paltime.txt [LABELS ...] [--margin MCLK] [--from S] [--to S] [--bands L,L,...] [--isr]
    paltime.py --isr-at LABELS      (TM2E) the Tcl list {ENTRY EXIT} for paltime.tcl's ::pt_isr

--isr (TM2E; the log with paltime.tcl's ::pt_isr markers): each band's line interrupt from its line's start to the
V9990's dispatcher (D), in lines; for the bands that began a line late or more, what ran between: isr8_rom's V9958
path ("8" .. "9": the VBL, the split's FH and its refill), PCM_ISR (the effects' line interrupts), else "other" (the
main program's or the V9990's own interrupts-off code).

The rule (docs/V9990_PLAN.md, TM2A): no write to P#1 while the V9990 draws, the border included; writes only in the
vertical blank or in a line's true horizontal blank. The beam, in master clocks (21.477 MHz, 1,368 a line) and lines,
from Yamaha's datasheet (p. 102-103) and openMSX 22 (V9990DisplayTiming, R#16 0 = its -1 adjust):
- a line from its picture's end (HR's rise): the right border 0-60 (the datasheet 56, openMSX 60), the true blank
  60-288 (the right erase 32, the sync 100, the left erase 100: openMSX 60-292), the left border 288-344 (openMSX
  292-344), the picture 344-1368 (1,024);
- the frame from the display's end (VR's rise): the bottom border lines 0-14 (the datasheet 14, openMSX 15), the
  vertical blank 15-35 (the datasheet 14-35, openMSX 15-36), the top border 36-49, the picture 50-261 (display lines
  0-211; display line = k - 50, or 212 + k).
--bands: the bands' first lines (msx/v9k/v9r.asm bandw's, build/v9k/game/v9k.inc V9_BL_*): each burst of line writes
(writes on lines at most 2 apart) is matched to the nearest first line at or above it, and its lateness (lines) counted:
the worst is the line interrupt's worst latency in whole lines (0: every band began on its line).
So the strict window: vertical-blank lines k 15-35 (display lines 227-247), else u 60-288 on the line. MARGIN (default
21 = 1 us) marks the writes closer than that to a window's edge ("near", counted apart: the real R800's pace may
differ from openMSX's).
The phase: openMSX's frame is free-running, so V's and H's first sightings (each at most one instruction late) give it:
the earliest of each modulo the frame and the line. Each write's P#5 (HR, VR) must agree with the place computed (a
check of the phase: "disagree" counts them).
"""
import re
import sys
from collections import Counter, defaultdict

UC = 3579545 * 12                   # openMSX's V9990 clock (42.95 MHz): 2 UC ticks a master clock
L = 2736 / UC                       # a line, s
F = 262 * L                         # an NTSC frame, s
MCLK = 1368 / L                     # master clocks a second
PEND = 1276 / MCLK                  # (TM2E) a line's picture end after the line's start (openMSX, R#16 0)


def phase(times, period):
    """The earliest sighting's phase (each sighting is at or after its edge)."""
    t0 = times[0] - period / 2
    return t0 + min((t - t0) % period for t in times)


def isr_at(labels):
    """isr8_rom's V9958 path (past the V9990's test: push bc) and its last EI, in its RAM copy at ISR8_AT."""
    lab = {}
    for line in open(labels):
        m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", line)
        if m:
            lab[m.group(1)] = int(m.group(2), 16)
    base = 0xD000 - lab["isr8_rom"]
    return f"{{{base + lab['isr8_rom'] + 8} {base + lab['i8_wait'] - 3}}}"


def main(argv):
    if argv[1:2] == ["--isr-at"]:
        print(isr_at(argv[2]))
        return 0
    args = [a for a in argv[1:]]
    want_isr = "--isr" in args
    if want_isr:
        args.remove("--isr")
    margin, t_from, t_to = 21, 0.0, 1e9
    bands = []
    if "--bands" in args:
        i = args.index("--bands")
        bands = sorted(int(v) for v in args[i + 1].split(","))
        del args[i:i + 2]
    for opt in ("--margin", "--from", "--to"):
        if opt in args:
            i = args.index(opt)
            v = float(args[i + 1])
            del args[i:i + 2]
            if opt == "--margin":
                margin = int(v)
            elif opt == "--from":
                t_from = v
            else:
                t_to = v
    log, labs = args[0], args[1:]
    names = {}
    for p in labs:
        for line in open(p):
            m = re.match(r"\s*([A-Za-z_][\w.]*)\s*[:=]?\s*(?:equ)?\s*0?([0-9A-Fa-f]+)h?\b", line)
            if m:
                try:
                    names.setdefault(int(m.group(2), 16), m.group(1))
                except ValueError:
                    pass
    addrs = sorted(names)
    H, V, W, M = [], [], [], []
    for line in open(log):
        p = line.split()
        if not p or len(p) < (4 if p[0] == "W" else 2):   # (a run's last line may be cut short)
            continue
        if p[0] == "H":
            H.append(float(p[1]))
        elif p[0] == "V":
            V.append(float(p[1]))
        elif p[0] == "W":
            W.append((float(p[1]), int(p[2], 16), int(p[3])))
        elif p[0] in ("D", "8", "9", "Q", "G"):
            M.append((float(p[1]), p[0], int(p[2]) if len(p) > 2 else 0))
    if len(H) < 20 or len(V) < 2:
        sys.exit(f"paltime: too few edges for the phase (H {len(H)}, V {len(V)})")
    ph, pv = phase(H, L), phase(V, F)
    # the V edge is a line's start (openMSX: VR from the line count): its picture end is 1,276 clocks in (R#16 0)
    off = ((ph - pv) % L) * MCLK
    print(f"paltime: {len(H)} H and {len(V)} V sightings; the picture's end {off:.1f} clocks after the line's start "
          f"(openMSX 1,276); {len(W)} palette writes")

    def where(pc):
        i = max((a for a in addrs if a <= pc), default=None)
        return f"{names[i]}+{pc - i}" if i is not None and pc - i < 0x400 else f"{pc:04X}"
    faults, near, ok, disagree = Counter(), Counter(), 0, 0
    per_frame = defaultdict(int)
    frames_seen = set()
    by_line = Counter()
    allw, us, lw = Counter(), [], []                  # every write's display line; the line writes' clocks, lines
    samples = {}
    for t, pc, st in W:
        if not t_from <= t < t_to:
            continue
        k = int(((t - pv) % F) // L)                  # lines since the display's end (0: the bottom border's first)
        u = ((t - ph) % L) * MCLK                     # clocks since the line's picture end
        fr = int((t - pv) // F)
        frames_seen.add(fr)
        dl = 212 + k if k < 50 else k - 50            # display line (212-261: the borders and the blank)
        hr, vr = (st >> 5) & 1, (st >> 6) & 1
        if (min(u, abs(u - 344), 1368 - u) > 3 and hr != int(u < 344)) or (min(k % 262, abs(k - 50)) > 0
                                                                          and vr != int(k < 50)):
            disagree += 1
        allw[dl] += 1
        if 15 <= k <= 35:
            ok += 1
            continue
        us.append(u)
        lw.append((fr, dl))
        if 60 <= u < 288:
            if u < 60 + margin or u >= 288 - margin:
                near[where(pc)] += 1
            else:
                ok += 1
            continue
        src = where(pc)
        faults[src] += 1
        per_frame[fr] += 1
        by_line[dl] += 1
        samples.setdefault(src, (round(t, 4), dl, round(u)))
    nf = len(frames_seen)
    tot = sum(faults.values())
    print(f"paltime: writes in the drawn area (picture or border) {tot}, in {len(per_frame)} of {nf} frames with writes"
          f" (most in one frame {max(per_frame.values(), default=0)}); near a window's edge {sum(near.values())}; "
          f"in the blanks {ok}; status disagreeing with the phase {disagree}")
    for src, n in faults.most_common(20):
        t, dl, u = samples[src]
        print(f"  fault {src}: {n} (first at {t} s, display line {dl}, {u} clocks after the picture's end)")
    for src, n in near.most_common(10):
        print(f"  near {src}: {n}")
    if us:
        print(f"  writes in the lines' horizontal blanks: clocks after the picture's end {min(us):.0f}-{max(us):.0f} "
              f"(the true blank {60}-{288})")
    if bands and lw:
        late, prev = Counter(), None
        for fr, dl in lw:
            if prev is None or fr != prev[0] or not 0 <= dl - prev[1] <= 2:
                start = max((b for b in bands if b <= dl), default=None)
                late[(start, dl - start if start is not None else None)] += 1
            prev = (fr, dl)
        print("  bursts (first line, lines late): count:", ", ".join(f"{a}:{b}" for a, b in sorted(late.items(), key=str)))
    if bands and lw and want_isr:
        isr_report(W, M, bands, pv, ph, t_from, t_to)
    print("  writes by display line:", ", ".join(f"{a}:{b}" for a, b in sorted(allw.items())))
    if by_line:
        print("  faults by display line:", ", ".join(f"{a}:{b}" for a, b in sorted(by_line.items())[:60]))
    return 1 if tot else 0


def isr_report(W, M, bands, pv, ph, t_from, t_to):
    """(TM2E) Each band burst's lateness and its line interrupt's way to the dispatcher (paltime.tcl's markers)."""
    import bisect
    mt = [m[0] for m in M]
    bursts, prev = [], None
    for t, _pc, _st in W:
        if not t_from <= t < t_to:
            continue
        k = int(((t - pv) % F) // L)
        if 15 <= k <= 35:
            continue
        kb = int(((t - pv - PEND) % F) // L)            # the line whose picture's end precedes the write (its blank)
        dl = 212 + kb if kb < 50 else kb - 50
        fr = int((t - pv - PEND) // F)
        if prev is None or fr != prev[0] or not 0 <= dl - prev[1] <= 2:
            start = max((b for b in bands if b <= dl), default=None)
            if start is not None:
                bursts.append((t, fr, start, dl - start))
        prev = (fr, dl)
    worst, cause = Counter(), Counter()
    lat = []
    for t, fr, start, late in bursts:
        t_il = pv + fr * F + (50 + start) * L                 # the band's line's start (openMSX's IX 0: its sync)
        i = bisect.bisect_left(mt, t_il - L)
        d = next((m for m in M[i:] if m[1] == "D" and m[0] >= t_il - L / 4 and m[2] & 2), None)
        if d is None or d[0] > t:
            continue
        held = (d[0] - t_il) / L
        lat.append(held)
        if late < 1:
            continue
        between = {m[1] for m in M[i:bisect.bisect_left(mt, d[0])] if m[0] >= t_il - L}
        why = "isr8_rom (the V9958's VBL or FH)" if "8" in between else "PCM_ISR" if "Q" in between else "other"
        cause[(late, why)] += 1
        worst[why] = max(worst[why], late)
    if lat:
        lat.sort()
        print(f"  the bands' line interrupts to the dispatcher (lines from the line's start): median {lat[len(lat) // 2]:.2f},"
              f" 99 % {lat[int(len(lat) * 0.99)]:.2f}, 99.9 % {lat[int(len(lat) * 0.999)]:.2f}, most {lat[-1]:.2f}"
              f" ({len(lat)} bands)")
    print("  late bands (lines late, held by): count:", ", ".join(f"{a}:{b}" for a, b in sorted(cause.items())) or "none")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
