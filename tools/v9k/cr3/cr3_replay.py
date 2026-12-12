#!/usr/bin/env python3
"""tools/v9k/cr3/cr3_replay.py (CR3, 2026-12-12): CR1's logged gate decisions (tools/v9k/cr1/cr1_go.tcl: cr1_parts.txt) and
pictures (k4m_pics.txt) replayed offline under the exact-reserve rule in place of the margins.

    cr3_replay.py RUN [RUN ...] [--bul A,B,C] [--props]

Each evaluation's rooms (the head's, ED-209's when kept, every live enemy's with its landing, the motorcycle ahead) are
s0 + (s4 - s2): the logged GWORK less the last picture's non-enemy counts. The rule adds, on each line, in place of the
last picture's non-enemy counts and the margin:
- the HUD's entries of the last picture (they do not move);
- RoboCop's room (cr1-robo's V9_ENVT 3Fh: 1 at dy -127..-112, 3 -111..-49, 4 -48..-33, 5 -32..-22, 3 -21..-14, 2 -13..9)
  at his y (his lowest cell's first line + 6, at most the street's line 187) and at the street's line while above it;
- his shots: NSHOTS (3) on every line at least 26 above his y (msx/shots.asm muzzle: dy -64..-44, +11 crouched, a cell
  centred; they only rise or go across), and above the street's line likewise while he is in the air;
- the bullets of the last picture (ED-209 and its shells with them), plus a reserve by band of the street's lines
  (--bul A,B,C: the lying band 172-187, the low band 188-200, every other line; default 0,0,0);
- the explosions (boom) of the last picture; the props: none (rule (c) takes them out), or as shown (--props);
- (--shoot) the shooters' bullets to come, as rooms of their shooters on the window in the last picture: each $01 (on the
  street) 4 (a burst of the submachine gun) on lines 131-196 (dy -56..+9: its muzzles' cells, standing -48, the
  diagonal's -25 falling to the street, straight down -10, crouched +2, and the spark on the street); each $02 2 on every
  line from its lowest cell down to 195 (its shots fall to the street);
- (--bodies) the dead drawn into layer A from their last pose: each walker's room on the lying band less what its lying
  frame alone needs (4 -> 2 on lines 172-173, 4 -> 3 on 174-187: frame 7's 3), for the head and each walker of the last
  picture;
- (--maxtick N) only the evaluations up to tick N (L1's first pass against MAME: 713);
the gain: the ticks each refused head would have come earlier, by the camera's stretch at its refusal (cr1_ana.py's).
A head comes when every line of its span is 16 or less. Printed: the evaluations replayed, the refusals that would come
in, and per refused head (queue, record order) the first tick the rule lets it in against the tick it came.
"""
import sys
from bisect import bisect_right
from collections import defaultdict
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from cr3_lines import parse, parts  # noqa: E402

GL = 187
ROBO = [(-127, -112, 1), (-111, -49, 3), (-48, -33, 4), (-32, -22, 5), (-21, -14, 3), (-13, 9, 2)]
MARGIN = {0: 6}


def counts(h):
    s, out = 0, []
    for i in range(0, len(h), 2):
        s = (s + int(h[i:i + 2], 16)) & 255
        out.append(s if s < 128 else s - 256)
    return out


def robo_room(y):
    r = [0] * 212
    for a, b, v in ROBO:
        for d in range(a, b + 1):
            if 0 <= y + d < 212:
                r[y + d] = max(r[y + d], v)
    return r


def reserve(pic, bul, props, shoot=False, bodies=False):
    t, tick, lc, objs, ys = pic
    per = defaultdict(lambda: [0] * 212)
    sh = [0] * 212
    nwk = 1
    for p, ty, lines, ent in parts(objs, ys):
        if p == "walker" and lines:
            nwk += 1
        for l in lines:
            per[p][l] += 1
        if shoot and lines and ty == 0x01:
            for l in range(131, 197):
                sh[l] += 4
        elif shoot and lines and ty == 0x02:
            for l in range(max(lines), 196):
                sh[l] += 2
    res = [0] * 212
    rl = [i for i, v in enumerate(per["robo"]) if v]
    yr = min(GL, rl[-1] - 15 + 6 + 15) if rl else GL      # (his lowest line is his lowest cell's first + 15)
    yr = min(GL, (rl[-1] - 15) + 6) if rl else GL
    rr = robo_room(yr)
    if yr < GL:
        rg = robo_room(GL)
        rr = [max(a, b) for a, b in zip(rr, rg)]
    for l in range(212):
        band = 0 if 172 <= l <= 187 else 1 if 188 <= l <= 200 else 2
        res[l] = (per["hud"][l] + rr[l] + (3 if l <= max(yr, GL if yr < GL else yr) - 26 else 0) + per["bullet"][l]
                  + bul[band] + per["boom"][l] + (per["prop"][l] if props else 0) + per["pre0"][l] + sh[l]
                  - ((2 if l <= 173 else 1) * nwk if bodies and 172 <= l <= 187 else 0))
    return res


def main(argv):
    bul, props, shoot, bodies, maxtick, runs = (0, 0, 0), False, False, False, 1 << 30, []
    i = 0
    while i < len(argv):
        if argv[i] == "--bul":
            bul = tuple(int(v) for v in argv[i + 1].split(","))
            i += 2
        elif argv[i] == "--bodies":
            bodies, i = True, i + 1
        elif argv[i] == "--maxtick":
            maxtick, i = int(argv[i + 1]), i + 2
        elif argv[i] == "--shoot":
            shoot, i = True, i + 1
        elif argv[i] == "--props":
            props, i = True, i + 1
        else:
            runs.append(argv[i])
            i += 1
    for run in runs:
        pics = [parse(ln) for ln in open(run + "/k4m_pics.txt") if ln.startswith("P ")]
        pt = [p[1] for p in pics]
        came = defaultdict(list)
        for ln in open(run + "/k4f_log.txt"):
            p = ln.split()
            if p and p[0] == "E":
                came[int(p[4])].append(int(p[2]))
        n = ny = nr = 0
        first_ok = {}
        cache = {}
        stat = defaultdict(int)
        for ln in open(run + "/cr1_parts.txt"):
            f = ln.rstrip("\n").split(" | ")
            h = f[0].split()
            tick, q, ty, top, nn, v = int(h[2]), int(h[4]), int(h[5]), int(h[6]), int(h[7]), h[8]
            if len(f) < 7 or tick > maxtick:
                continue
            s = [counts(x) for x in f[1:6]]
            k = bisect_right(pt, tick) - 1
            if k < 0:
                continue
            if k not in cache:
                cache[k] = reserve(pics[k], bul, props, shoot, bodies)
            res = cache[k]
            pred = [s[0][j] + s[4][j] - s[2][j] + res[top + j] for j in range(nn) if top + j < 212]
            ok = max(pred, default=0) <= 16
            lim = 17 - MARGIN.get(q, 3)
            now_ok = max(s[4][:nn], default=0) < lim
            n += 1
            stat[(q, v, ok)] += 1
            if v == "n":
                nr += 1
                if ok:
                    ny += 1
                    nxt = min([e for e in came.get(q, []) + ([e for qq in range(3, 7) for e in came.get(qq, [])] if q == 2 else [])
                               if e > tick], default=None)
                    key = (q, nxt)
                    if key not in first_ok:
                        first_ok[key] = (tick, ty)
            if (v == "y") != now_ok:
                stat["verdict mismatch"] += 1
        print(f"{run} (bullets' reserve {bul}, shooters {'counted' if shoot else 'not counted'}, bodies {'in layer A' if bodies else 'sprites'}, props {'kept' if props else 'give way'}): {n} evaluations, {nr} refusals; "
              f"under the rule {ny} of them would come in")
        for (q, v, ok), c in sorted((k, c) for k, c in stat.items() if isinstance(k, tuple)):
            print(f"    queue {q} logged {v}: rule {'comes' if ok else 'waits'} {c}")
        if stat.get("verdict mismatch"):
            print(f"    (logged verdicts the margin rule does not reproduce: {stat['verdict mismatch']})")
        saved = defaultdict(list)
        pcam = {}
        for ln in open(run + "/k4i_keys.txt"):
            p = ln.split()
            if len(p) == 3:
                pcam[int(p[0])] = int(p[2]) + 256
        cams = sorted(pcam)
        bystr = defaultdict(int)
        for (q, nxt), (tick, ty) in sorted(first_ok.items(), key=lambda kv: (kv[0][0], kv[0][1] or 1 << 30)):
            if nxt is not None:
                saved[q].append((nxt - tick, ty, tick))
                c = pcam[cams[max(0, bisect_right(cams, tick) - 1)]] if cams else 0
                bystr["before" if c - 256 < 560 else "cross" if c - 256 < 1000 else "after" if c < 1536 else "fight"] += nxt - tick
        if bystr:
            print("    enemy-ticks gained (each earlier head's ticks saved), by the camera's stretch at its refusal: "
                  + ", ".join(f"{k} {v}" for k, v in bystr.items()))
        for q in sorted(saved):
            w = saved[q]
            print(f"    queue {q}: {len(w)} heads earlier, by {sum(x[0] for x in w)} ticks summed (mean {sum(x[0] for x in w) / len(w):.0f}, "
                  f"most {max(x[0] for x in w)}); types {dict((t, sum(1 for x in w if x[1] == t)) for t in set(x[1] for x in w))}")
            print("      (ticks saved, type, tick) " + " ".join(f"{a}/{b:02x}@{c}" for a, b, c in w[:40]))


if __name__ == "__main__":
    main(sys.argv[1:])
