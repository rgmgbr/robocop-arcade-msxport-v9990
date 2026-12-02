"""K4e check (a), part 2: what layer B shows through layer A's holes (A index 0) on each window line, over map 1's cameras.
B's x = 256 + (camxw - 256) / 4 (K3a's parallax); B's index 0 is the backdrop's black (K10b)."""
import sys
import numpy as np
L = np.load(sys.argv[1] + "/layers.npz", allow_pickle=True)
fi, box = L["front_idx"], [int(v) for v in L["front_box"]]
bi, bbox = L["back_idx"], [int(v) for v in L["back_box"]]
b0 = L["bank0"]
print("bank0 (B):", b0.tolist())
SY = 292
tot = np.zeros(212, int); camsn = {}
for c in range(256, 1537):
    bx = 256 + (c - 256) // 4
    for ln in range(60, 212):
        r = SY + ln - box[1]
        a = fi[r, c - box[0]: c - box[0] + 256]
        hole = a == 0
        if not hole.any():
            continue
        xs = (bx + np.arange(256)) - bbox[0]
        xs = xs % bi.shape[1]
        b = bi[SY + ln - bbox[1], xs]
        nz = int((hole & (b != 0)).sum())
        if nz:
            tot[ln] += nz
            camsn.setdefault(ln, []).append(c)
for ln in range(60, 212, 4):
    cs = camsn.get(ln, [])
    print(ln, "B non-black px through A's holes (sum over cameras):", tot[ln], "cameras:", (cs[0], cs[-1], len(cs)) if cs else None)
# the colours B shows there
cnt = np.zeros(16, int)
for c in range(513, 1024, 8):
    bx = 256 + (c - 256) // 4
    for ln in range(128, 188):
        r = SY + ln - box[1]
        a = fi[r, c - box[0]: c - box[0] + 256]
        xs = ((bx + np.arange(256)) - bbox[0]) % bi.shape[1]
        b = bi[SY + ln - bbox[1], xs]
        np.add.at(cnt, b[a == 0], 1)
print("B's entries seen through the hole, lines 128-187, cameras 513-1023 (every 8th):", cnt.tolist())
