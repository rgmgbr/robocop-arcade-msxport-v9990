#!/usr/bin/env python3
"""tools/v9k/pr5b/p5bdl.py (PR5b, 2026-12-08): probe 5B's status-poll deadlines modelled (the review's D1).

usage: p5bdl.py
On a Z80 the probe reads no E6h or E7h: its soft timer (msx/probe5/p5_tb.asm p5_t6s) adds P5_SIN, 8.8 counts of
3.911 us, to a 24-bit accumulator at every read of P5J_T6, P5J_T7 or P5J_TMR. p5_cal sets P5_SIN = 11,520,327 / CAL,
CAL being the turns of its 250 T loop in 0.2 s (f / 1,250 on an MSX's Z80 at f Hz, the M1 waits counted), so that a
read stands for 220 T; PR5b clamps it to 100h-E500h (1 to 229 counts a read). On a turbo R (the R800, cpu_detect's)
the system timer counts by itself (E6h, 3.911 us a count; E7h its high byte, 1.0 ms a step). Every loop below is
modelled with its status bit held for good (the worst case), from every phase the count can have at the loop's first
read (its reference). A deadline's limit is in its timer's counts (E7h's in steps of 256 counts); "elapsed" is the
timer's own measure from the reference read to the read the loop leaves on. Checked:
  1. A Z80 at 2.0-8.0 MHz (CAL 1,600-6,400) on the soft timer: every loop leaves with at most 2 x its limit elapsed.
     Beside it the real time, from the loop's turn (an MSX Z80's T, M1 waits counted): the soft timer's counts stand
     for 220 T a read, the turns take 185-374 T, so the real time is an estimate's (N9) and may run past 2 x.
  2. The turbo R's R800 on its system timer, turns of 0.3-7.8 us (0-2 counts a read): every E6h loop leaves with at
     most its limit + 1 count elapsed (p5_dl's at 255 or a wrap), every E7h loop at its limit's step, with at most one
     count over (and from as little as one count past its limit's last step but one: E7h's first step may come at
     once).
  3. Every P5_SIN the clamp lets through (100h-E500h, whatever CAL gave it: an R800's too, should a turbo R's E7h not be
     seen counting, or 0EEDh with no VBL): every loop ends, and no 8-bit count wraps before its threshold (a threshold
     of 128 counts or less is met by a count under max(230, 2 x the threshold); the 255-count ones end on 255 or a
     wrap, p5_dl).
  4. The old rule ("sub b / cp 255 / jr c": PR5's oi_rdy and p5_okb, an exact 255): its worst time over the band of
     3.58 MHz machines (CAL 2,835-2,875, the review's) and the calibrations at 2.0-8.0 MHz where it never ends (P5_SIN a
     multiple of 512: an even whole step).
Exit 0 when 1-3 hold.
"""
import sys

COUNT_US = 3.911
# (name, kind, limit, the turn's T on an MSX Z80, where): kind "lt" leaves at a count >= limit (8 bits), "dl" at p5_dl's
# 255 or wrap, "t7" at limit steps of the high byte (P5J_T7: 1.0 ms each)
LOOPS = [
    ("fm_bz", "lt", 26, 307, "msx/opl4/player.asm fbz1 (P5J_BZM included)"),
    ("p5_wbz", "lt", 26, 210, "msx/probe5/p5_opl.asm q5oa"),
    ("oi_t", "lt", 100, 185, "msx/opl4/player.asm oi_t (FM timer 1, opl_init)"),
    ("p5_ftc", "lt", 100, 286, "msx/probe5/p5_tb.asm q5fc1 (D4)"),
    ("okl_bz", "lt", 103, 268, "msx/opl4/okiload.asm okb1 (P5_WVM's lines included)"),
    ("oi_rdy", "dl", 255, 374, "msx/opl4/player.asm ordy1 (P5J_RDY: p5_rdyh, p5_dl)"),
    ("p5_okb", "dl", 255, 300, "msx/probe5/p5_opl.asm q5o1 (way B's LD wait)"),
    ("oi_ms", "t7", 1, 245, "msx/opl4/player.asm oms1 (a step of E7h)"),
    ("p5_w1", "t7", 25, 303, "msx/probe5/p5_tb.asm q5wm1 (a VBL's 25 ms)"),
]
T6_T = 159          # a P5J_T6 read on the soft timer, the call included (its T are in the turns above)


def step(cal):
    """P5_SIN for a calibration (p5_cal, PR5b's clamp)."""
    if cal == 0:
        return 0x0EED
    s = 11520327 // cal
    if s >= 0xE500:
        s = 0xE500
    if s < 0x100:
        s = 0x100 | (s & 0xFF)
    return s


def reads(kind, limit, s, p):
    """The reads after the loop's first (its reference) till it leaves, and the count it leaves on. p: the fraction
    (0-255) at the reference read, or for "t7" the 16 bits under the high byte."""
    if kind == "lt":
        k = -(-(256 * limit - p) // s)          # the first u_k >= limit
        return k, (p + k * s) >> 8
    if kind == "dl":
        k = -(-(255 * 256 - p) // s)            # the first u_k >= 255: 255 itself, or a wrap (u_k - 256 < u_(k-1))
        u = (p + k * s) >> 8
        prev = (p + (k - 1) * s) >> 8
        assert u == 255 or (u - 256) < prev, (s, p)
        return k, u
    k = -(-(limit * 65536 - p) // s)           # "t7": the high byte limit steps on (it moves 0 or 1 a read)
    return k, (p + k * s) >> 16


def old_reads(s, p, cap):
    """PR5's "cp 255": the reads till (p + k s) >> 8 is 255 mod 256 exactly (a lap of 65,536 at a time); None past
    cap."""
    k, x = 0, p
    while k <= cap:
        n = max(1, -(-(65280 - x) // s))
        y = x + n * s
        k += n
        if y < 65536:
            return k if k <= cap else None
        x = y - 65536
    return None


def main():
    ok = True
    print("1. A Z80 at 2.0-8.0 MHz (CAL 1,600-6,400) on the soft timer, the status held, every starting phase:")
    print(f"   {'loop':8s} {'limit':>9s} {'elapsed':>9s} {'x limit':>7s} | {'nominal':>8s} {'real':>8s} {'x':>5s} "
          f"{'at CAL':>6s}  where")
    for name, kind, limit, turn, where in LOOPS:
        unit = 256 if kind == "t7" else 1                # E7h's limit: steps of 256 counts
        nominal = limit * unit * COUNT_US
        most, worst, wcal = 0.0, 0.0, 0
        for cal in range(1600, 6401):
            s, f = step(cal), cal * 1250.0
            phases = range(256) if kind != "t7" else range(0, 65536, 61)
            for p in phases:
                k, last = reads(kind, limit, s, p)
                if kind == "lt" and not (limit <= last <= 255):
                    ok = False
                    print(f"   FAIL {name} CAL {cal} phase {p}: leaves on {last}")
                most = max(most, k * s / 256.0)           # the counts elapsed since the reference read
                t = (T6_T + k * turn) / f * 1e6
                if t > worst:
                    worst, wcal = t, cal
        lim = limit * unit
        if most > 2 * lim:
            ok = False
        lt = f"{limit} st" if kind == "t7" else f"{limit}"
        print(f"   {name:8s} {lt:>9s} {most:9.2f} {most / lim:7.3f} | {nominal:7.0f}u {worst:7.0f}u {worst / nominal:5.2f} "
              f"{wcal:6d}  {where}")
    print("   (elapsed: counts of 3.911 us by the soft timer; real: the longest real time, an estimate's, at CAL)")
    print("2. The turbo R's R800 on its system timer (E6h, E7h), turns of 0.3-7.8 us (0-2 counts a read):")
    for name, kind, limit, turn, where in LOOPS:
        unit = 256 if kind == "t7" else 1
        most, least = 0, 1 << 30
        for d in (1, 2):                        # walks of 1 count a read, and of 2 from an even or an odd count
            for q in range(256 if kind == "t7" else 1):  # (a still count changes nothing): the most a read can overshoot
                for start in range(d):
                    ref, prev = q, None             # ref: the count at the reference read (E7h's: its low byte q)
                    u = q + start - d
                    while True:
                        u += d
                        if kind == "lt":
                            if (u - ref) & 0xFF >= limit and u - ref <= 255:
                                break
                            if u - ref > 255:
                                ok = False
                                print(f"   FAIL {name}: wraps")
                                break
                        elif kind == "dl":
                            c = (u - ref) & 0xFF
                            if c == 255 or (prev is not None and c < prev):
                                break
                            prev = c
                        else:
                            if (u >> 8) - (ref >> 8) >= limit:
                                break
                    most = max(most, u - ref)
                    least = min(least, u - ref)
        lim = limit * unit
        if most > 2 * lim:
            ok = False
        extra = (f", from {least} count{'s' if least != 1 else ''} ({least * COUNT_US:.0f} us)" if kind == "t7"
                 else "")
        print(f"   {name:8s} leaves with {most} counts elapsed at most ({most * COUNT_US:.0f} us, {most / lim:.2f} x its "
              f"limit){extra}")
    print("3. Every P5_SIN the clamp lets through (100h-E500h: 1-229 counts a read): every loop ends, no count wraps first:")
    most = {}
    for s in range(0x100, 0xE501):
        for name, kind, limit, turn, where in LOOPS:
            k = 0
            for p in ((0, 1, 127, 128, 255) if kind != "t7" else (0, 0xFFFF)):
                kk, last = reads(kind, limit, s, p)
                k = max(k, kk)
                if kind == "lt" and not (limit <= last <= 255):
                    ok = False
                    print(f"   FAIL {name} P5_SIN {s:04X}h phase {p}: leaves on {last}")
            most[name] = max(most.get(name, 0), k)
    print("   " + "; ".join(f"{n} {most[n]}" for n, *_ in LOOPS) + " reads at most")
    print("4. PR5's rule, an exact 255 (oi_rdy, p5_okb: 300-374 T a turn), the status held:")
    worst, wcal, per = 0.0, 0, {}
    for cal in range(2835, 2876):
        s, f = step(cal), cal * 1250.0
        cap = int(3.0 * f / 300) + 1            # 3 s of 300 T turns
        w = 0.0
        for p in range(256):
            k = old_reads(s, p, cap)
            t = (k if k is not None else cap) * 300 / f
            w = max(w, t)
        per[cal] = w
        if w > worst:
            worst, wcal = w, cal
    print(f"   CAL 2,835-2,875: the longest {worst * 1000:.0f} ms (CAL {wcal}; 3 s = never within 3 s); "
          + ", ".join(f"CAL {c} {per[c] * 1000:.0f} ms" for c in (2844, 2854, 2856)))
    never = [c for c in range(1600, 6401) if step(c) % 512 == 0]
    print(f"   at 2.0-8.0 MHz it never ends at CAL {never or 'none'}; PR5b's rule ends at every one (1 above)")
    print("result:", "every deadline ends within 2 x its limit (the Z80's soft timer at 2.0-8.0 MHz, the turbo R's E6h "
          "and E7h), and at any P5_SIN, no count wrapping first" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
