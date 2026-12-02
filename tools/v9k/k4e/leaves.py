"""K4e: decode k4e_leave.txt (k4e_go.tcl): each leave of rule (c), the object's entries (SATBUF: y-1, pattern, x low,
attribute: bits 7-6 palette bank, 5 back, 4 marked, 1-0 x high), its top and bottom lines, banks, the camera's zone."""
import sys
from collections import Counter
def zone(c):
    z = []
    if c <= 400: z.append("car-cams(256-400)")
    if 513 <= c <= 1023: z.append("gap-cams(513-1023)")
    if c >= 1153: z.append("hole2-cams(1153-1536)")
    return "+".join(z) or "front-opaque"
rows = []
for line in open(sys.argv[1]):
    p = line.split()
    if not p or p[0] != "L":
        continue
    head, objt, obji, sat = line.split("|")
    _, t, cam, c, nobj, nsat = head.split()
    t, cam, c, nobj, nsat = float(t), int(cam), int(c), int(nobj), int(nsat)
    ot, oi, sb = bytes.fromhex(objt.strip()), bytes.fromhex(obji.strip()), bytes.fromhex(sat.strip())
    first, cls = ot[2 * c], ot[2 * c + 1]
    last = nsat if c == nobj - 1 else ot[2 * c + 2]
    ys, banks, backs, xs = [], set(), 0, []
    for e in range(first, last):
        y0, pat, xl, at = sb[4 * e:4 * e + 4]
        y = (y0 + 1) & 255
        if y >= 0xF0: y -= 256
        x = xl | ((at & 3) << 8)
        if (at & 3) == 3: x = xl - 256
        ys.append(y); xs.append(x); banks.add(at >> 6); backs += (at >> 5) & 1
    rows.append((t, cam, c, cls & 0x3F, oi[2 * c] | oi[2 * c + 1] << 8, last - first, min(ys) if ys else None,
                 max(ys) + 15 if ys else None, sorted(banks), backs, (min(xs), max(xs) + 15) if xs else None))
print(f"{len(rows)} leaves")
print("t camxw obj class id entries top bottom banks back_entries x-range zone")
for r in rows:
    print(f"{r[0]:.2f} {r[1]} {r[2]} {r[3]} {r[4]:04X} {r[5]} {r[6]} {r[7]} {r[8]} {r[9]} {r[10]} {zone(r[1])}")
print("zones:", Counter(zone(r[1]) for r in rows))
print("banks:", Counter(tuple(r[8]) for r in rows))
print("tops above line 128:", sum(1 for r in rows if r[6] is not None and r[6] < 128), "(above 124:",
      sum(1 for r in rows if r[6] is not None and r[6] < 124), ")")
print("with back-bit entries:", sum(1 for r in rows if r[9]))
backs = [l for l in open(sys.argv[1]) if l.startswith("B ")]
print("returns:", len(backs))
# each leave's picture: the lines' sprite counts before (c) (every entry of the table, 16 lines each, window lines 0-211)
print("\nper leave: the lines over 16 before (c) (first-last, the most), the objects (class) on the most-loaded line")
for line in open(sys.argv[1]):
    if not line.startswith("L "):
        continue
    head, objt, obji, sat = line.split("|")
    _, t, cam, c, nobj, nsat = head.split()
    nobj, nsat = int(nobj), int(nsat)
    ot, sb = bytes.fromhex(objt.strip()), bytes.fromhex(sat.strip())
    cnt = [0] * 212
    owner = {}
    for o in range(nobj):
        f, l = ot[2 * o], (nsat if o == nobj - 1 else ot[2 * o + 2])
        for e in range(f, l):
            owner[e] = (o, ot[2 * o + 1] & 0x3F)
    rows = []
    for e in range(nsat):
        y = (sb[4 * e] + 1) & 255
        if y >= 0xF0: y -= 256
        if sb[4 * e] == 0xE0 - 1 or y >= 212: continue
        for k in range(16):
            if 0 <= y + k < 212: cnt[y + k] += 1
        rows.append((e, y))
    over = [i for i in range(212) if cnt[i] > 16]
    m = max(cnt)
    lm = cnt.index(m)
    on = sorted({owner.get(e, ("?", "?")) for e, y in rows if y <= lm < y + 16}, key=lambda v: str(v))
    print(f"t {float(t):.2f} cam {cam}: entries {nsat}, objects {nobj}; over 16 on lines {over[0] if over else '-'}-{over[-1] if over else '-'}"
          f" ({len(over)} lines), most {m} on line {lm}; objects there (index, class): {on}")
