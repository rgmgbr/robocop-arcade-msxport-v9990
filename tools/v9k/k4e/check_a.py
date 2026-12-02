"""K4e check (a): layer A's transparent pixels (index 0) per window line, over every camera of map 1 (camxw 256-1536)."""
import sys, json
import numpy as np
L = np.load(sys.argv[1] + "/layers.npz", allow_pickle=True)
fi, box = L["front_idx"], [int(v) for v in L["front_box"]]
bi, bbox = L["back_idx"], [int(v) for v in L["back_box"]]
print("front box", box, "shape", fi.shape, "back box", bbox, bi.shape)
SY = 292
holes = {}
for ln in range(212):
    r = SY + ln - box[1]
    if not (0 <= r < fi.shape[0]):
        holes[ln] = "off"; continue
    row = fi[r]                                  # world x box[0] .. box[2]
    z = (row == 0)
    # cameras c (256..1536) with a zero in [c, c+256)
    cz = np.concatenate([[0], np.cumsum(z)])
    cams = []
    for c in range(256, 1537):
        a, b = c - box[0], c - box[0] + 256
        if cz[min(b, len(z))] - cz[max(a, 0)] > 0:
            cams.append(c)
    if cams:
        # ranges
        rng, s, p = [], cams[0], cams[0]
        for c in cams[1:]:
            if c != p + 1:
                rng.append((s, p)); s = c
            p = c
        rng.append((s, p))
        holes[ln] = (int(z.sum()), rng)
last = max([l for l, v in holes.items() if v != "off"], default=None)
print("lines with a hole at some camera:", len(holes), "last:", last)
for ln in sorted(holes):
    if ln >= 60:
        v = holes[ln]
        print(ln, v if v == "off" else (v[0], v[1][:6], len(v[1])))
# which world x hold zeros on lines >= 90
for ln in range(90, 212):
    r = SY + ln - box[1]
    if 0 <= r < fi.shape[0]:
        xs = np.nonzero(fi[r] == 0)[0] + box[0]
        if len(xs):
            print("line", ln, "zero x:", xs.min(), xs.max(), len(xs))
