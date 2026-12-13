#!/usr/bin/env python3
"""tools/v9k/m2j4/m2j4_vsmame.py (m2j4, 2026-12-13): every character's colours on the V9990 against MAME's pixels at the
same tick, not against our own palette's choice.

    m2j4_vsmame.py COURSE MAME OUT [--bands] [--from TICK] [--pics NAME...]   (~/.venvs/msxports python; clone's root)

COURSE: a course's folder with m2j3_lab's dumps at MAME's ticks (m2j3.txt's "D n tNNNNN" lines, the dumps m2j3_tNNNNN and
their PREFIX.v9pw: tools/v9k/m2j4/m2j4_lab.tcl); MAME: build/v9k/mame2/m2n (snap/tNNNNN.png). Each dump is rendered
with the frame's true raster (tools/v9k/m2j4/m2j4_raster.py; --bands: the dump's bands as they are, the positive
control: tools/v9990screen.py's model, which showed RoboCop's feet red). Then, for each character (the sprite table's
entries past the HUD's, clustered by their 16 x 16 boxes touching):
- its offset on MAME's picture: the (dx, dy) in +-24 px that makes its pixels nearest MAME's (mean RGB distance);
- matched: 85 % of its pixels within 72 (RGB, 8 bits a channel) of MAME's there; else it is reported as not matched
  (not on MAME's picture at that place: the course's play), not as a fault;
- a suspect (matched characters only): one of its shown colours (12 pixels or more) stands where MAME shows mostly one
  colour (three quarters of its pixels or more) that is over 72 away from it (MAME's HUD lines 0-35 and 192-211 left
  out): a pose's or a frame's difference as often as a colour's, so its pictures are looked at (vs_NAME.png, yellow);
- a fault, a foreign colour (whatever the pose): one of its shown colours (4 pixels or more) that is over 56 from every
  colour of the sprite palettes MAME draws at that tick and of palette 15, the hit flash's (MAME's own palette RAM;
  class MameCols). The red feet of the bands' model were such colours: (230, 16, 107), (90, 230, 206) and
  (230, 74, 206) on RoboCop's pens 2:3, 2:11 and 2:4.
Prints a line a dump and the totals; OUT/vsmame.json; OUT/vs_NAME.png (MAME | V9990 | the faults in red, 3x) for the
dumps with a fault and for --pics."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2k"))
sys.path.insert(0, str(HERE))
import m2k_caps as C  # noqa: E402
import m2j4_raster as TR  # noqa: E402
import v9990screen as V  # noqa: E402

R_OFF, THR, MATCH, MIN_PX = 24, 72.0, 0.85, 4
THR2 = 56.0


class MameCols:
    """MAME m2n's sprite colours at a tick: the palettes its sprite list uses (v9k_sprites.txt's w2 >> 12), each pen
    1-15 from the palette RAM's sprite part (entries 256 + 16 p + k: tools/levelmap.py palette()) at the capture
    nearest before the tick (v9k_pal_TTTTT.bin, every 400 ticks)."""

    def __init__(self, run):
        import struct
        self.pals = {}
        for f in sorted(Path(run).glob("v9k_pal_*.bin")):
            t = int(f.stem.split("_")[-1])
            fx = Path(run) / f"v9k_palx_{t:05d}.bin"
            a = struct.unpack(">1024H", f.read_bytes())
            b = struct.unpack(">1024H", fx.read_bytes())
            self.pals[t] = np.array([(x & 0xFF, x >> 8, y & 0xFF) for x, y in zip(a, b)], np.int64)
        self.used = {}
        for ln in open(Path(run) / "v9k_sprites.txt"):
            if ln.startswith("T "):
                w = ln.split()
                self.used[int(w[1])] = sorted({int(e.split(":")[1], 16) >> 12 for e in w[4:]})

    def colours(self, t):
        cap = max([k for k in self.pals if k <= t] or [min(self.pals)])
        pal = self.pals[cap]
        ps = sorted(set(self.used.get(t, [])) | {15})   # palette 15: the hit flash, whose tick is the course's play
        return np.array([pal[256 + 16 * p + k] for p in ps for k in range(1, 16)], np.int64).reshape(-1, 3), ps
HUD_TOP, HUD_LOW = 36, 192


def rgb8(pic5):
    return ((np.asarray(pic5, np.int64) * 255 + 15) // 31).astype(np.int64)


def clusters(tags, d, hud_n):
    """The characters: the shown entries past the HUD's, joined when their 16 x 16 boxes touch."""
    ents = sorted({sn for sn, _ in tags.values() if sn >= hud_n})
    box = {}
    for sn in ents:
        a = 0x3FE00 + 4 * sn
        y = (d.v(a) + 1) & 0xFF
        y = y - 256 if y > 240 else y
        x = d.v(a + 2) + 256 * (d.v(a + 3) & 3)
        x = x - 1024 if x > 1008 else x
        box[sn] = (x, y)
    par = {sn: sn for sn in ents}

    def root(s):
        while par[s] != s:
            par[s] = par[par[s]]
            s = par[s]
        return s
    for i, a in enumerate(ents):
        for b in ents[i + 1:]:
            (xa, ya), (xb, yb) = box[a], box[b]
            if abs(xa - xb) <= 17 and abs(ya - yb) <= 17:
                par[root(a)] = root(b)
    out = {}
    for (y, x), (sn, idx) in tags.items():
        if sn >= hud_n:
            out.setdefault(root(sn), []).append((y, x, sn, idx))
    return list(out.values())


def compare(pic8, mame8, tags, d, hud_n, mcols=None):
    res = []
    H, W = mame8.shape[:2]
    for cl in clusters(tags, d, hud_n):
        ys = np.array([p[0] for p in cl])
        xs = np.array([p[1] for p in cl])
        col = pic8[ys, xs]
        best = None
        for dy in range(-R_OFF, R_OFF + 1):
            yy = ys + dy
            okY = (yy >= 0) & (yy < H)
            for dx in range(-R_OFF, R_OFF + 1):
                xx = xs + dx
                ok = okY & (xx >= 0) & (xx < W)
                if ok.sum() < 0.8 * len(cl):
                    continue
                dist = np.sqrt(((col[ok] - mame8[yy[ok], xx[ok]]) ** 2).sum(1))
                m = float(dist.mean())
                if best is None or m < best[0]:
                    best = (m, dx, dy)
        r = {"entries": sorted({p[2] for p in cl}), "pixels": len(cl), "banks": sorted({p[3] // 16 for p in cl}),
             "x": int(xs.min()), "y": int(ys.min()), "x1": int(xs.max()), "y1": int(ys.max())}
        foreign, ffx = [], []
        if mcols is not None and len(mcols):            # every shown colour near one of MAME's sprite colours
            keys = [tuple(c) for c in col]
            for c in sorted(set(keys)):
                sel = np.array([k == c for k in keys])
                if sel.sum() < MIN_PX:
                    continue
                dmin = float(np.sqrt(((mcols - np.array(c)) ** 2).sum(1)).min())
                r.setdefault("dmin_max", 0.0)
                r["dmin_max"] = round(max(r["dmin_max"], dmin), 1)
                if dmin > THR2:
                    foreign.append({"v9990": list(map(int, c)), "pixels": int(sel.sum()), "dmin": round(dmin, 1),
                                    "pens": sorted({f"{p[3] // 16}:{p[3] % 16}" for p, s_ in zip(cl, sel) if s_})})
                    ffx += [(int(y), int(x)) for y, x, s_ in zip(ys, xs, sel) if s_]
        r["foreign"] = foreign
        if best is None:
            r["matched"] = False
            r["faults"] = [dict(f, kind="foreign") for f in foreign]
            r["fault_px"] = ffx
            res.append(r)
            continue
        m, dx, dy = best
        yy, xx = ys + dy, xs + dx
        ok = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
        mc = np.zeros_like(col)
        mc[ok] = mame8[yy[ok], xx[ok]]
        dist = np.sqrt(((col - mc) ** 2).sum(1))
        near = float((dist[ok] <= THR).mean()) if ok.any() else 0.0
        r.update({"dx": dx, "dy": dy, "mean_dist": round(m, 1), "near": round(near, 3), "matched": near >= MATCH})
        faults, fpx = [], []
        if r["matched"]:
            use = ok & (yy >= HUD_TOP) & (yy < HUD_LOW)
            keys = [tuple(c) for c in col]
            for c in sorted(set(k for k, u in zip(keys, use) if u)):
                sel = np.array([k == c and u for k, u in zip(keys, use)])
                if sel.sum() < MIN_PX:
                    continue
                mm = [tuple(v) for v in mc[sel]]
                top = max(set(mm), key=mm.count)
                share = mm.count(top) / len(mm)
                gap = float(np.sqrt(((np.array(c) - np.array(top)) ** 2).sum()))
                if share >= 0.75 and gap > THR and sel.sum() >= 3 * MIN_PX:
                    faults.append({"v9990": list(map(int, c)), "mame": list(map(int, top)), "pixels": int(sel.sum()),
                                   "share": round(share, 2), "dist": round(gap, 1),
                                   "pens": sorted({f"{p[3] // 16}:{p[3] % 16}" for p, s in zip(cl, sel) if s})})
                    fpx += [(int(y), int(x)) for y, x, s in zip(ys, xs, sel) if s]
        r["suspects"] = faults                     # (tier 1: the pose's place; a look at the picture decides)
        r["faults"] = [dict(f, kind="foreign") for f in foreign]
        r["fault_px"] = ffx
        r["suspect_px"] = fpx
        res.append(r)
    return res


def main(argv):
    if len(argv) < 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    course, mame, out = Path(argv[1]), Path(argv[2]), Path(argv[3])
    bands_model = "--bands" in argv
    t_from = int(argv[argv.index("--from") + 1]) if "--from" in argv else 0
    pics = argv[argv.index("--pics") + 1:] if "--pics" in argv else []
    out.mkdir(parents=True, exist_ok=True)
    dumps = []
    for ln in (course / "m2j3.txt").read_text().splitlines():
        w = ln.split()
        if len(w) >= 3 and w[0] == "D" and w[2].startswith("t") and w[2][1:].isdigit() and int(w[2][1:]) >= t_from:
            dumps.append((int(w[1]), w[2]))
    tot = {"dumps": 0, "characters": 0, "matched": 0, "not_matched": 0, "pixels_matched": 0, "faults": 0,
           "fault_pixels": 0, "dumps_with_faults": [], "suspects": 0, "suspect_pixels": 0, "dumps_with_suspects": []}
    allr = {}
    mc = MameCols(mame)
    for n, name in dumps:
        pre = course / f"m2j3_{name}"
        snap = mame / "snap" / f"{name}.png"
        if not Path(str(pre) + ".v9vram").exists() or not snap.exists():
            continue
        d0 = V.load(str(pre))
        if bands_model:
            d = d0
        else:
            d = V.Dump(d0.vram, d0.regs, d0.pal, d0.info, TR.true_bands(pre))
        C.FRONT.clear()
        pic5 = C.render(d, d.bands)
        tags = C.sprite_tags(d)
        hud_n = 0
        while hud_n < 125 and d.v(0x3FE00 + 4 * hud_n + 1) >= 176:
            hud_n += 1
        pic8 = rgb8(pic5)[:212]
        m8 = np.asarray(Image.open(snap).convert("RGB").crop((0, 28, 256, 240)), dtype=np.int64)
        mcols, mps = mc.colours(int(name[1:]))
        res = compare(pic8, m8, tags, d, hud_n, mcols)
        nf = sum(len(r["faults"]) for r in res)
        fpx = [p for r in res for p in r["fault_px"]]
        tot["dumps"] += 1
        tot["characters"] += len(res)
        tot["matched"] += sum(1 for r in res if r["matched"])
        tot["not_matched"] += sum(1 for r in res if not r["matched"])
        tot["pixels_matched"] += sum(r["pixels"] for r in res if r["matched"])
        tot["faults"] += nf
        tot["fault_pixels"] += len(fpx)
        if nf:
            tot["dumps_with_faults"].append(name)
        ns = sum(len(r.get("suspects", [])) for r in res)
        spx = [p for r in res for p in r.get("suspect_px", [])]
        tot["suspects"] += ns
        tot["suspect_pixels"] += len(spx)
        if ns:
            tot["dumps_with_suspects"].append(name)
        allr[name] = {"tick": n, "characters": [{k: v for k, v in r.items() if k not in ("fault_px", "suspect_px")}
                                                for r in res]}
        brief = [f"{r['entries'][0]}..{r['entries'][-1]} b{''.join(map(str, r['banks']))} {r['pixels']}px "
                 + (f"({r['dx']:+d},{r['dy']:+d}) near {r['near']:.2f}" if r.get("matched") else "unmatched")
                 + f" dmin {r.get('dmin_max', '-')}"
                 + (f" FAULT {[(f['v9990'], f['pixels'], f['pens']) for f in r['faults']]}" if r["faults"] else "")
                 + (f" suspect {[(f['v9990'], f['mame'], f['pixels'], f['pens']) for f in r['suspects']]}" if r.get("suspects") else "")
                 for r in res]
        print(f"{name} n {n}: " + "; ".join(brief))
        if nf or ns or name in pics:
            dm = (pic8 // 3).astype(np.uint8)
            for y, x in spx:
                dm[y, x] = (255, 230, 0)
            for y, x in fpx:
                dm[y, x] = (255, 40, 40)
            gap = np.full((212, 4, 3), 255, np.uint8)
            img = np.concatenate([m8.astype(np.uint8), gap, pic8.astype(np.uint8), gap, dm], 1)
            Image.fromarray(img).resize((3 * img.shape[1], 3 * img.shape[0]), Image.NEAREST).save(out / f"vs_{name}.png")
    (out / "vsmame.json").write_text(json.dumps({"model": "bands" if bands_model else "raster", "totals": tot,
                                                 "dumps": allr}, indent=1) + "\n")
    print("totals", json.dumps(tot))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
