#!/usr/bin/env python3
"""jyhits.py: how map 4's objects are hit, punched and touched: the arcade's numbers by type, the port's records beside
them, and what MAME's runs show (step jy1).

    python jyhits.py [run ...]        (default j4n j4b j4h j4s j4d2 j4f) -> $JY_OUT/hits.txt and the screen

- The arcade's numbers: obj_step3 (his shots, $4A40), obj_step4 (his punch, $54F2) and obj_step5 (its touch, $560E) read
  them in tables by type: punch_ok $4CF6, armour $4B74, sound class $4C90, its own loss $4D24, his loss $599C, the
  knock-back or the bounce $585A, $596E, $58B6, the points $1DBA; the hit boxes $D334 and the touch boxes $CCD0 by
  type, then by frame.
- The port's: the records tr_* of msx/far6.asm (queue, flags, boxes, losses, knock-back, bounce, points, margins).
- The runs: every fall of an object's energy with its cause: his punch (he is punching, it loses 4 or all it has, no shot
  of his near), its touch (1, and he loses energy in the same tick), else a shot.
"""
import re
import struct
import sys
from collections import Counter

import jycom as J

TYPES = (0x01, 0x02, 0x03, 0x04, 0x05, 0x08, 0x09, 0x0F, 0x12, 0x1A, 0x1D, 0x1E, 0x21, 0x22, 0x23, 0x24, 0x2B)
RECORDS = (0x03, 0x04, 0x08, 0x09, 0x0F, 0x12)          # map 4's types with a record (msx/far6.asm ty_m4)
NOPUNCH, ARMOUR = 4, 2


def arcade(p, t):
    """The numbers of type t, as the port's records hold them."""
    w = lambda a: struct.unpack_from(">h", p, a)[0]  # noqa: E731
    l = lambda a: struct.unpack_from(">i", p, a)[0]  # noqa: E731,E741
    word = w(0x585A + 2 * t)                            # < 0 the bounce alone, 0 both, > 0 the knock-back alone
    return {"punched": p[0x4CF6 + t], "armoured": p[0x4B74 + t], "sound": p[0x4C90 + t], "damaged": p[0x4CC8 + t],
            "his loss": p[0x599C + t], "own loss": 0 if t == 9 else p[0x4D24 + t],      # ($09: the code skips it)
            "knock": p[0x596E + t] if word >= 0 else 0, "bounce": l(0x58B6 + 4 * t) >> 8 if word <= 0 else 0,
            "points": int(f"{l(0x1DBA + 4 * (t + (0x30 if t >= 0x20 else 0))):x}"),
            "margins": (w(0x78EA + 4 * t), w(0x78EA + 4 * t + 2))}


def boxes(p, table, t, frame):
    """The boxes (dx, dy, half w, half h) of type t in a frame; None where its list has ended (a dying frame: never tested)."""
    at = struct.unpack_from(">I", p, struct.unpack_from(">I", p, table + 4 * (t - 1))[0] + 4 * (frame - 1))[0]
    if not 0xC000 <= at < 0xE000:
        return None
    n = struct.unpack_from(">H", p, at)[0] + 1
    return [struct.unpack_from(">4h", p, at + 2 + 8 * i) for i in range(n)]


def port():
    """{type: its record} of msx/far6.asm's map 4 types."""
    src = (J.REPO / "msx" / "far6.asm").read_text().splitlines()
    lab, at = {}, None
    for ln in src:
        code = ln.split(";")[0].rstrip()
        m = re.match(r"(\w+):", code)
        if m:
            at = m[1]
            lab.setdefault(at, [])
            code = code[m.end():]
        m = re.match(r"\s+(db|dw)\s+(.+)", code)
        if m and at:
            lab[at] += [(m[1], v.strip()) for v in m[2].split(",")]
    num = lambda v: int(v[:-1], 16) if v.endswith("h") else int(v)  # noqa: E731
    flag = {"TF_CLASS": 1, "TF_ARMOUR": 2, "TF_NOPUNCH": 4, "TF_NOTOUCH": 8, "TF_WALL": 16, "TF_OWNY": 32, "TF_GRAV": 64}
    out = {}
    for t in RECORDS:
        v = [x for _, x in lab[f"tr_{t:02x}"]]
        fl = sum(flag[f] if f in flag else int(f) for f in v[1].split("|"))
        lists = [[num(x) for _, x in lab[name]] for name in (x for _, x in lab[v[4]])]
        bx = [[tuple(b[1 + 4 * i:5 + 4 * i]) for i in range(b[0])] for b in lists]
        out[t] = {"punched": 0 if fl & NOPUNCH else 1, "armoured": 1 if fl & ARMOUR else 0,
                  "his loss": int(v[7].split("*")[0]), "own loss": int(v[8]), "knock": int(v[9]), "bounce": num(v[10]),
                  "points": int(f"{num(v[14]):x}"), "margins": (int(v[15]), int(v[16])), "boxes": bx, "touch": v[5]}
    return out


def falls(run, p):
    """(tick, type, variant, place, energy before, after, cause) of every object whose energy fell."""
    prev = {}
    for ln in open(J.RUNS / run / "trace.txt"):
        if not ln.startswith("T "):
            continue
        part = [q.strip() for q in ln.split(" | ")]
        r = part[2].split()
        x, y, lost, punch = int(r[1]), int(r[2]), int(r[10].split("/")[0]) < int(r[10].split("/")[1]), int(r[18], 16) & 2
        objs = {q[0]: q for q in (e.split() for e in part[4][2:].split(";")) if q}
        shots = [tuple(map(int, e.split()[1:3])) for p in part if p.startswith("H ") for e in p[2:].split(";") if e.strip()]
        for s, q in objs.items():
            a, b = prev.get(s), int(q[9])
            if not a or a[0] != q[1] or b >= a[1]:
                continue
            ox, oy = int(q[3]), int(q[4])
            near = any(abs(u - ox) < 70 and abs(v - oy) < 120 for u, v in shots)
            if lost and a[1] - b == 1 and abs(ox - x) < 70 and p[0x4D24 + int(q[1], 16)]:
                why = "its touch"
            elif punch and a[1] - b == min(4, a[1]) and abs(ox - x) < 60 and not near:
                why = "his punch"
            else:
                why = "a shot"
            yield int(ln.split()[1]), int(q[1], 16), int(q[2]), (ox, oy), a[1], b, why
        prev = {s: (q[1], int(q[9])) for s, q in objs.items()}


def main():
    runs = sys.argv[1:] or ["j4n", "j4b", "j4h", "j4s", "j4d2", "j4f"]
    p, out = J.prog(), ["the arcade's numbers by type (his punch reaches it, armoured, damaged at all, its own loss, his loss, knock, bounce, points):"]
    for t in TYPES:
        a = arcade(p, t)
        out.append(f"  ${t:02X} {J.TYPES[t].rsplit(' ', 1)[0]:<20} punch {a['punched']} armour {a['armoured']} damage {a['damaged']} own {a['own loss']}"
                   f" his {a['his loss']:3} knock {a['knock']:2} bounce {a['bounce'] / 256:4.1f} points {a['points']}")
    out.append("the port's records (msx/far6.asm) against them:")
    for t, q in port().items():
        a = arcade(p, t)
        bad = [f"{k} {q[k]} (arcade {a[k]})" for k in ("punched", "armoured", "his loss", "own loss", "knock", "bounce", "points", "margins")
               if q[k] != a[k]]
        hit, touch = ([f for f, b in enumerate(q["boxes"], 1) if boxes(p, table, t, f) not in (None, b)] for table in (0xD334, 0xCCD0))
        out.append(f"  ${t:02X}: {'; '.join(bad) or 'the same'}; hit boxes {'other in frames ' + str(hit) if hit else 'the same'}, "
                   f"touch boxes {'other in frames ' + str(touch) if touch else 'the same'} ({len(q['boxes'])} frames)")
    for run in runs:
        n, first = Counter(), {}
        for t, ty, v, at, a, b, why in falls(run, p):
            if why != "a shot" or ty in (0x1A, 0x21):
                n[ty, why] += 1
                first.setdefault((ty, why), []).append(f"{t}: {a} to {b}")
        out.append(f"{run}: " + "; ".join(f"${ty:02X} by {why} {c} ({', '.join(first[ty, why][:4])})" for (ty, why), c in sorted(n.items())))
    J.OUT.mkdir(parents=True, exist_ok=True)
    (J.OUT / "hits.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
