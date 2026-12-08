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
  5. (PR5b's fixes, the verifiers' deadline-2) No VBL to calibrate by (CAL 0: P5_SIN 0EEDh, 3.58 MHz's step) on a Z80 at
     2.0, 3.58 and 8.0 MHz: each loop's real time against its limit, and p5_w1's turn (the run's waits: about 9,100 of
     them at 60 Hz). An estimate's, as 1's real time.
  6. (PR5b's fixes, the verifiers' deadline-1, U1) A held /INT on a Z80 at 2.0-8.0 MHz, 50 and 60 Hz, the sound off and on
     (the VBL's work 2,000-15,000 T): from the main program's EI, every phase of the frame, the time until it runs again.
     p5_isr's rule: P5_SPL (64) other devices' entries with the main program not run between (a VBL's entry does not
     clear the count, so the nested runs from snd_isr's EI add up), then back with the interrupts off (INT STUCK), and
     once STUCK every other device's entry back so at once: each later EI costs one entry.
Exit 0 when 1-3 and 6 hold (6: the main program runs again within 4 frames from every phase).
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
    rworst = (0.0, "", 0)                               # the worst real time against its limit: x, loop, CAL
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
        if worst / nominal > rworst[0]:
            rworst = (worst / nominal, name, wcal)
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
    print("5. No VBL (CAL 0: P5_SIN 0EEDh, 3.58 MHz's step), the status held: the real time against the limit "
          "(an estimate's):")
    nworst = (0.0, "", 0.0)
    w1turn = {}
    for name, kind, limit, turn, where in LOOPS:
        unit = 256 if kind == "t7" else 1
        nominal = limit * unit * COUNT_US
        line = []
        for mhz in (2.0, 3.58, 8.0):
            f = mhz * 1e6
            t = 0.0
            for p in (range(256) if kind != "t7" else range(0, 65536, 61)):
                k, _ = reads(kind, limit, 0x0EED, p)
                t = max(t, (T6_T + k * turn) / f * 1e6)
            line.append(f"{mhz:4.2f} MHz {t / nominal:4.2f} x")
            if t / nominal > nworst[0]:
                nworst = (t / nominal, name, mhz)
            if name == "p5_w1":
                w1turn[mhz] = t / 1000.0
        print(f"   {name:8s} " + ", ".join(line))
    print("   p5_w1's turn with no VBL: " + ", ".join(f"{m:4.2f} MHz {w1turn[m]:.1f} ms" for m in (2.0, 3.58, 8.0))
          + f" (against a frame's 16.7 ms: the run's ~9,100 waits take {9100 * w1turn[3.58] / 1000:.0f} s at 3.58 MHz, "
          f"{9100 * w1turn[2.0] / 1000:.0f} s at 2.0 MHz)")
    print("6. U1, a held /INT on a Z80 (P5_SPL 64): from the main program's EI, the time until it runs again "
          "(the interrupts off, INT STUCK):")
    uok, uworst = True, 0.0
    for snd, work in ((False, 0), (True, 2000), (True, 7000), (True, 15000)):
        for hz in (60, 50):
            line = []
            for mhz in (2.0, 2.5, 3.0, 3.58, 4.0, 5.37, 7.16, 8.0):
                frame = 1.0 / (59.92 if hz == 60 else 50.16)
                most = 0.0
                for i in range(40):
                    t = held_int(mhz * 1e6, frame, snd, work, frame * i / 40)
                    if t is None or t > 4 * frame:
                        uok = False
                        t = t if t is not None else 99.0
                    most = max(most, t)
                uworst = max(uworst, most / frame)
                line.append(f"{mhz:4.2f}:{most * 1000:5.1f}")
            tag = f"sound {'on, its work ' + format(work, '6,d') + ' T' if snd else 'off' + ' ' * 20}"
            print(f"   {tag} {hz} Hz, ms at MHz: " + " ".join(line))
    print(f"   the longest: {uworst:.2f} frames; then each EI costs one entry ({E_FOREIGN + E_STUCK_D} T)")
    ok = ok and uok
    print("result:", (f"every deadline ends within 2 x its limit in its timer's counts (the Z80's soft timer at 2.0-8.0 "
                       f"MHz, the turbo R's E6h and E7h), and at any P5_SIN, no count wrapping first. In real time on a "
                       f"Z80 (an estimate's: a soft read stands for 220 T) within {rworst[0]:.2f} x its limit at worst "
                       f"({rworst[1]} at CAL {rworst[2]}); with no VBL (CAL 0) within {nworst[0]:.2f} x ({nworst[1]} at "
                       f"{nworst[2]:.1f} MHz); on the turbo R within its limit and a count. A held /INT: the main "
                       f"program runs again within {uworst:.2f} frames") if ok else "FAILED")
    return 0 if ok else 1


# --- 6. U1: a held /INT on a Z80 ---------------------------------------------------------------------------------------
# p5_isr's other device's entry (msx/probe5/p5_tb.asm, S1_GAP 6), T with the M1 waits: the acknowledge and jp 25, six
# pushes 82, S#0 30, R#15 = 1, S#1 and the gap 144, R#15 = 0 and FH 60, p5v_sp 59, the STUCK test 27, p5v_spr and its
# compare 52, six pops, EI and RET 92: 571 (the verifiers' 544 before the STUCK test). Once STUCK: the test taken (+5),
# no p5v_spr (-52), p5v_stk + 1 (+36), no EI (-5): 16 T less. The 64th: its compare not taken (-5), p5v_stk + 1, no EI.
E_FOREIGN = 571
E_STUCK_D = -16
E_LAST_D = 26
E_VBL0 = 300                    # the VBL's entry with the sound off: count, EI, RET


def held_int(f, frame, snd, work, phase):
    """Seconds from the main program's EI at `phase` (after a VBL) till it runs again, with a held /INT. work: the
    VBL's own work with the sound on (pcm_vbl_go, snd_isr, snd_tick), split around snd_isr's EI."""
    tf = frame * f
    t = phase * f
    nxt = tf                    # the next VBL's flag
    spr = 0
    while t < 60 * tf:
        if t >= nxt:            # an entry that finds the VBL's flag: its count; the run's count stays (U1)
            nxt += tf
            if not snd:
                t += E_VBL0
                continue
            t += work // 3      # pcm_vbl_go, snd_isr up to its EI: the nested entries count on
            due = 1
            while spr < 64:
                if t >= nxt:    # a VBL inside: snd_isr's guard (SND_RUN + 1), EI again
                    nxt += tf
                    t += E_VBL0 + 600
                    due += 1
                    continue
                t += E_FOREIGN
                spr += 1
            t += E_LAST_D       # the 64th: back into snd_tick with the interrupts off
            t += due * (2 * work // 3) + (due - 1) * (E_FOREIGN + E_STUCK_D)   # the ticks due, an entry at each EI
            t += 92 + E_FOREIGN + E_STUCK_D     # p5_isr's EI and RET: one entry, back at once
            return (t - phase * f) / f
        t += E_FOREIGN
        spr += 1
        if spr >= 64:
            return (t + E_LAST_D - phase * f) / f
    return None


if __name__ == "__main__":
    sys.exit(main())
