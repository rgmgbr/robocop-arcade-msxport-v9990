"""K4e, what would work instead: the back's colours seen through the front's gap (lines 128-187, cameras 513-1023) in the
other banks (sprite banks 2 and 3; layer A's bank 1), CIE76 dE of the shown colours, weighted by the pixels seen."""
import sys
import numpy as np
sys.path.insert(0, "tools/v9k"); sys.path.insert(0, "tools")
import v9conv as V
L = np.load(sys.argv[1] + "/layers.npz", allow_pickle=True)
S = np.load(sys.argv[1] + "/sprites.npz")
fi, box = L["front_idx"], [int(v) for v in L["front_box"]]
bi, bbox = L["back_idx"], [int(v) for v in L["back_box"]]
cnt = np.zeros(16, np.int64)
for c in range(513, 1024):
    bx = 256 + (c - 256) // 4
    for ln in range(124, 188):
        a = fi[292 + ln - box[1], c - box[0]: c - box[0] + 256]
        xs = ((bx + np.arange(256)) - bbox[0]) % bi.shape[1]
        b = bi[292 + ln - bbox[1], xs]
        np.add.at(cnt, b[a == 0], 1)
b0 = np.asarray(L["bank0"], float)
banks = {"sprite bank 2": np.asarray(S["banks"][2], float), "sprite bank 3": np.asarray(S["banks"][3], float),
         "layer A's bank 1": np.asarray(L["bank1"], float)}
src = V.lab(V.shown(b0))
for name, bk in banks.items():
    dst = V.lab(V.shown(bk[1:]))
    d = np.sqrt(((src[:, None, :] - dst[None, :, :]) ** 2).sum(-1))
    near = d.argmin(1); dmin = d.min(1)
    w = cnt.astype(float); w[0] = 0
    m = (dmin * w).sum() / w.sum()
    over = w[dmin > 5].sum() / w.sum() * 100
    over15 = w[dmin > 15].sum() / w.sum() * 100
    print(f"{name}: mean dE {m:.2f}, {over:.1f} % of the px over dE 5, {over15:.1f} % over 15;",
          "per entry (entry: dE):", {i: round(float(dmin[i]), 1) for i in range(1, 16) if cnt[i]})
print("B's entries seen (px):", cnt.tolist())
