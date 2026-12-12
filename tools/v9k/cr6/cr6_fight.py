#!/usr/bin/env python3
"""tools/v9k/cr6/cr6_fight.py (CR6, 2026-12-12): map 1's record 48 against ED-209's fight in the port's runs
(tools/v9k/cr5/cr5_kr.tcl: k4f_log.txt's Q and E lines "t tick camxw queue record", cr2_log.txt, k4m_pics.txt).

    cr6_fight.py RUN [RUN ...]

By round (cr2_log.txt's PH lines: ED_PH 1 its arrival counted, 2 its fight, 3 gone; D its energy 0): when record 48
came (k4f_log.txt's E line for record 48: time, tick), against the camera's end (the first PH 0 at camxw 1536 is not
logged: the first k4f_log line with camxw 1536), ED_PH 1 and ED_PH 2; the fight's length (ED_PH 2 to its energy 0);
and over the pictures from his entry (or ED_PH 2, if later) to ED_PH 3: the most sprites on a line, on all 212 lines and
on lines 0-90 (the HUD's top group and the gunmen's ledge, y 359 at window line 67), from k4m_pics.txt's LINECNT."""
import os
import sys


def rows(path):
    return [ln.split() for ln in open(path)] if os.path.exists(path) else []


def main(argv):
    for run in argv[1:]:
        ph = [(float(p[1]), int(p[4])) for p in rows(run + "/cr2_log.txt") if p and p[0] == "PH"]
        dd = [float(p[1]) for p in rows(run + "/cr2_log.txt") if p and p[0] == "D"]
        log = rows(run + "/k4f_log.txt")
        came = [(float(p[1]), int(p[2])) for p in log if len(p) > 5 and p[0] == "E" and p[5] == "48"]   # E t tick camxw q rec
        queued = [(float(p[1])) for p in log if len(p) > 5 and p[0] == "Q" and p[5] == "48"]
        pics = []
        for ln in open(run + "/k4m_pics.txt"):
            f = ln.split(" | ")
            t = float(f[0].split()[1])
            c = bytes.fromhex(f[1].strip())
            pics.append((t, max(c), max(c[:91])))
        print(f"### {os.path.basename(run.rstrip('/'))}: record 48 queued at {', '.join(f'{q:.1f}' for q in queued)} s; "
              f"came at {', '.join(f'{t:.1f}' for t, _ in came) or 'never'}")
        p1 = [t for t, v in ph if v == 1]
        for i, t1 in enumerate(p1):
            t2 = next((t for t, v in ph if v == 2 and t > t1), None)
            t3 = next((t for t, v in ph if v == 3 and t > t1), None)
            d0 = next((t for t in dd if t2 and t > t2), None)
            q = next((x for x in queued if x < t1 and (i == 0 or x > p1[i - 1])), None)
            c = next((t for t, _ in came if q is not None and t > q and (t3 is None or t < t3)), None)
            rel = f"{c - t2:+.1f} s from ED_PH 2" if c and t2 else ""
            fl = f"{d0 - t2:.1f} s" if d0 and t2 else "-"
            a = max(c or 0, t2 or 0)
            sel = [p for p in pics if t3 and a <= p[0] < t3] if c else []
            m = f"most a line {max(p[1] for p in sel)}, on lines 0-90 {max(p[2] for p in sel)} ({len(sel)} pictures)" if sel else ""
            print(f"  round {i + 1}: ED_PH 1 {t1:.1f} s, 2 {t2 if t2 else '-'}, energy 0 {d0 if d0 else '-'}, 3 {t3 if t3 else '-'}; "
                  f"the fight {fl}; 48 came {f'{c:.1f} s ' + rel if c else 'no'}; {m}")
        allf = [p for p in pics if any(t2 <= p[0] < t3 for t2, t3 in fights(ph))]
        if allf:
            print(f"  all fight pictures: most a line {max(p[1] for p in allf)}, on lines 0-90 {max(p[2] for p in allf)} ({len(allf)})")
    return 0


def fights(ph):
    out = []
    for i, (t, v) in enumerate(ph):
        if v == 2:
            t3 = next((u for u, w in ph[i:] if w == 3), None)
            if t3:
                out.append((t, t3))
    return out


if __name__ == "__main__":
    sys.exit(main(sys.argv))
