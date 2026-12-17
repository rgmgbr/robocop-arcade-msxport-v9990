#!/usr/bin/env python3
"""tools/v9k/m2dth2/dthchase.py (m2dth2, 2026-12-17): every opening end's D rows against the beam, in both views.

    dthchase.py PROBE.txt [...] [--rows]

For each switch to the play's view (m2_rap in tools/v9k/m2dth/dth_probe.tcl's probe.txt, with nyreg) the D rows zeroed
around it (m2_drz and m2_drzd: row C at their start time), from m2_chase (msx/v9k/v9text.asm, D's last frame) or 40 ms
before the switch to 30 ms after it. A row's writes end when the next row starts, however long after (an interrupt in a
row holds its writes: after m2_dclv's rows with the interrupts off, the pending ones run at the first EI, m2_wadr's, in
the next row), the last one's 0.29 ms after its start (64 OUTs). The V9990's frame (openMSX 22, the datasheet's NTSC frame):
262 lines of 1,368 master clocks (21,477,270 Hz), display line 0 50 lines after the VI. Checks:
- "ahead": a row zeroed before the switch's VI must start after D's view (SCAY 224: row C at display lines 8 (C - 28) to
  8 (C - 28) + 7) has shown its last line in that frame, and that frame must be the last one before the switch (the
  next VI is the switch's): else D's view shows the zeroed row (a hole);
- "late": a row zeroed after the switch's VI must end before the play's view (R0 = nyreg / 8 mod 64, fine nyreg mod 8:
  row C at display line 8 ((C - R0) mod 64) - fine) reaches it, when that view shows it (lines 0-211);
- the switch (m2_rap) in the vertical blank: under 50 lines after its VI;
- every D row 28-54 zeroed once.
One line an opening end: the course, the switch's time and ms after its VI, R0, the rows before and after the VI, the
least margins (ms) of both checks, and the faults. --rows: each row's figures too."""
import sys

L = 1368 / 21477270.0
D0 = 50 * L
ROW_T = 0.29e-3


def load(path):
    vis, ev = [], []
    for ln in open(path):
        w = ln.split()
        if not w:
            continue
        if w[0] == "V":
            vis.append(float(w[1]))
        elif w[0] == "S":
            ev.append(w[1:])
    vis.sort()
    return vis, ev


def vi_before(vis, t):
    lo, hi = 0, len(vis)
    while lo < hi:
        m = (lo + hi) // 2
        if vis[m] <= t:
            lo = m + 1
        else:
            hi = m
    return lo - 1


def ends(path, show_rows):
    vis, ev = load(path)
    course = path.split("/")[-3]
    out = []
    for i, w in enumerate(ev):
        if w[0] != "m2_rap":
            continue
        ts = float(w[1])
        ny = int(w[3]) if len(w) > 3 and w[2] == "nyreg" else 292
        r0, fine = (ny >> 3) & 63, ny & 7
        ks = vi_before(vis, ts)
        vs = vis[ks]
        # the chase's start (the last m2_chase within 40 ms before), else 40 ms before
        t_lo = ts - 0.040
        chase = None
        for w2 in ev[max(0, i - 80):i]:
            if w2[0] == "m2_chase" and ts - 0.040 <= float(w2[1]) < ts:
                chase = float(w2[1])
        if chase is not None:
            t_lo = chase
        rows = []
        for w2 in ev[max(0, i - 80):i + 80]:
            if w2[0] in ("m2_drz", "m2_drzd"):
                t = float(w2[1])
                if t_lo <= t <= ts + 0.030:
                    rows.append((t, int(w2[2]), w2[0]))
        rows.sort()
        faults, before, after = [], 0, 0
        m_ahead, m_late = None, None
        seen = {}
        lines = []
        for k, (t, c, nm) in enumerate(rows):
            seen[c] = seen.get(c, 0) + 1
            done = rows[k + 1][0] if k + 1 < len(rows) else t + ROW_T
            if t < vs:
                before += 1
                kx = vi_before(vis, t)
                if kx + 1 != ks:
                    faults.append(f"{c}:frame")
                passed = vis[kx] + D0 + (8 * (c - 28) + 8) * L
                mg = t - passed
                m_ahead = mg if m_ahead is None else min(m_ahead, mg)
                if mg < 0:
                    faults.append(f"{c}:ahead{-mg * 1e3:.2f}ms")
                lines.append(f"  {c} before +{(t - vis[kx]) * 1e3:.3f} ms of its frame, past D's beam by {mg * 1e3:.3f} ms")
            else:
                after += 1
                ln = 8 * ((c - r0) % 64) - fine
                if ln < 212:
                    due = vs + D0 + max(ln, 0) * L
                    mg = due - done
                    m_late = mg if m_late is None else min(m_late, mg)
                    if mg < 0:
                        faults.append(f"{c}:late{min(8, int(-mg / L) + 1)}lines")
                    lines.append(f"  {c} after +{(t - vs) * 1e3:.3f} ms, play line {ln}, margin {mg * 1e3:.3f} ms")
                else:
                    lines.append(f"  {c} after +{(t - vs) * 1e3:.3f} ms, not in the play's view")
        miss = [c for c in range(28, 55) if c not in seen]
        dup = [c for c, n in seen.items() if n > 1]
        if miss:
            faults.append("missing " + ",".join(map(str, miss)))
        if dup:
            faults.append("twice " + ",".join(map(str, dup)))
        if ts - vs >= D0:
            faults.append(f"switch at +{(ts - vs) * 1e3:.2f} ms")
        f = lambda x: "-" if x is None else f"{x * 1e3:.2f}"
        out.append(f"{course} {ts:.6f} +{(ts - vs) * 1e3:.3f} ms R0 {r0} fine {fine} chase {'yes' if chase else 'no'} "
                   f"rows {before}+{after} margin ahead {f(m_ahead)} late {f(m_late)} faults {' '.join(faults) if faults else 'none'}")
        if show_rows:
            out.extend(lines)
    return out


def main(argv):
    show = "--rows" in argv
    for p in argv[1:]:
        if p.startswith("--"):
            continue
        for ln in ends(p, show):
            print(ln)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
