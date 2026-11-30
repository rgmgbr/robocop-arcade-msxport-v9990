#!/usr/bin/env python3
"""K4b: a picture's sprites re-cut to its pixels (tools/v9k/mkv9game.py calls recut_all).

A V9990 sprite counts on all 16 of its lines, pixels or none ([PM]: "Up to 16 sprites can be displayed on one
horizontal line"), and the arcade's cells sit on a 16-pixel grid from the object's anchor, so many of them carry
empty rows and columns. Here each picture (a record: its pieces in the V9990's order, the front first) is drawn as
it shows, then cut again into 16 x 16 sprites placed where its opaque pixels are, so that a line carries as few
sprites as its pixels need:
- the same pixels: every opaque pixel of the picture as it shows (the front piece's where pieces overlap) goes into
  exactly one new sprite, at its place; nothing else does;
- the same banks and the same flash: a new sprite holds the pixels of one class (P1's palette bank, 2 or 3, and
  MXC06's flash bit) only. A picture's pieces are put into layers of one class each, a piece joining an earlier
  layer of its class only when no opaque pixel of a layer between them meets one of its own: the depth order of
  every pixel is kept;
- the same depth order between groups: RoboCop's parts (legs, torso, the muzzle flash) are re-cut each on its own
  (group), in the order they are drawn, so his compositions share their cells as before.
The cut of a layer: the best of a few placements (16-wide strips then bands from each strip's first or last
opaque row, bands then strips, and a top-down greedy of sprites placed at the first uncovered pixel), all with
offsets and vertical trimming (a band starts at the next opaque row: empty rows are skipped), and the original
pieces; the best has the fewest sprites on its fullest line, then the fewest sprites, then the least waste (the
sprite-lines with no pixel under them). A layer is cut in the orientation whose image comes first (it or its mirror),
so that a picture and its mirror get mirrored cuts and share their cells (a piece's flip bits).
"""
import numpy as np


def _need(mask):
    """The sprites each line's own pixels need (16-wide intervals, greedy from the left)."""
    out = np.zeros(mask.shape[0], int)
    for r in range(mask.shape[0]):
        xs = np.nonzero(mask[r])[0]
        n, end = 0, -1
        for x in xs:
            if x > end:
                n += 1
                end = x + 15
        out[r] = n
    return out


def _intervals(cols, right=False):
    """Greedy 16-wide intervals over the sorted column indices cols (from the left, or from the right)."""
    out = []
    if right:
        end = None
        for x in cols[::-1]:
            if end is None or x < end - 15:
                out.append(x - 15)
                end = x
        return out[::-1]
    end = -10 ** 9
    for x in cols:
        if x > end:
            out.append(x)
            end = x + 15
    return out


def _bands(rows, bottom=False):
    """Bands of 16 rows over the sorted row indices rows: each from the next row not yet covered (from the top,
    or from the bottom up)."""
    out = []
    if bottom:
        top = None
        for r in rows[::-1]:
            if top is None or r < top:
                out.append(r - 15)
                top = r - 15
        return out[::-1]
    end = -10 ** 9
    for r in rows:
        if r > end:
            out.append(r)
            end = r + 15
    return out


def _strips_bands(mask, right, bottom):
    cols = np.nonzero(mask.any(0))[0]
    out = []
    for x0 in _intervals(cols, right):
        sub = mask[:, max(x0, 0):x0 + 16]
        rows = np.nonzero(sub.any(1))[0]
        out += [(x0, y0) for y0 in _bands(rows, bottom)]
    return out


def _bands_strips(mask, right, bottom):
    rows = np.nonzero(mask.any(1))[0]
    out = []
    for y0 in _bands(rows, bottom):
        sub = mask[max(y0, 0):y0 + 16]
        cols = np.nonzero(sub.any(0))[0]
        out += [(x0, y0) for x0 in _intervals(cols, right)]
    return out


def _bands_phase(rows, phase):
    """Bands of 16 rows on a grid of the given phase, those with a row of rows."""
    return sorted({phase + 16 * ((r - phase) // 16) for r in rows})


def _strips_phased(mask, right, phase):
    cols = np.nonzero(mask.any(0))[0]
    out = []
    for x0 in _intervals(cols, right):
        rows = np.nonzero(mask[:, max(x0, 0):x0 + 16].any(1))[0]
        out += [(x0, y0) for y0 in _bands_phase(rows, phase)]
    return out


def _phased_strips(mask, right, phase):
    out = []
    for y0 in _bands_phase(np.nonzero(mask.any(1))[0], phase):
        cols = np.nonzero(mask[max(y0, 0):y0 + 16].any(0))[0]
        out += [(x0, y0) for x0 in _intervals(cols, right)]
    return out


def _greedy(mask):
    """Top-down: a sprite at the first uncovered opaque row, its left at that row's first uncovered pixel."""
    left = mask.copy()
    out = []
    while left.any():
        r = int(np.nonzero(left.any(1))[0][0])
        x = int(np.nonzero(left[r])[0][0])
        out.append((x, r))
        left[r:r + 16, x:x + 16] = False
    return out


def _score(places, mask, need, hot=()):
    """(the most sprites on a hot line, on any line, the sprites, the waste): hot lines are the rows of a scene's
    crowded band (mkv9game's HOT: ED-209's fight), weighed first."""
    h = mask.shape[0]
    cnt = np.zeros(h + 32, int)
    for x0, y0 in places:
        cnt[max(y0, 0):y0 + 16] += 1
    cnt = cnt[:h]
    hm = max((int(cnt[r]) for r in hot if 0 <= r < h), default=0)
    return (hm, int(cnt.max()) if len(places) else 0, len(places), int((cnt - need).sum()))


PAD = 16


def cut_layer(img, orig, hot=()):
    """img: the layer's picture (H x W pens, 0 transparent) with PAD columns and rows of margin; orig: the original
    pieces' top-left places in img. Returns [(x0, y0)] (the best placement) and whether it is the original."""
    mask = img > 0
    need = _need(mask)
    cands = [(_score(orig, mask, need, hot), 1, orig)]
    for right in (False, True):
        for bottom in (False, True):
            for f in (_strips_bands, _bands_strips):
                p = f(mask, right, bottom)
                cands.append((_score(p, mask, need, hot), 2, p))
        if hot:                                     # (a crowded band's records) every grid phase too
            for phase in range(16):
                for f in (_strips_phased, _phased_strips):
                    p = f(mask, right, phase)
                    cands.append((_score(p, mask, need, hot), 2, p))
    p = _greedy(mask)
    cands.append((_score(p, mask, need, hot), 2, p))
    best = min(cands, key=lambda c: (c[0], c[1]))
    return best[2], best[1] == 1


def layers_of(pieces):
    """pieces: [(img16, cls, ox, oy)] front first -> layers [(cls, [piece index...])] front first (the depth kept)."""
    layers = []
    masks = []
    for i, (img, cls, ox, oy) in enumerate(pieces):
        m = {(ox + x, oy + y) for y, x in zip(*np.nonzero(img))}
        k = None
        for j in range(len(layers)):
            if layers[j][0] != cls:
                continue
            if all(not (m & masks[q]) for q in range(j + 1, len(layers))):
                k = j
                break
        if k is None:
            layers.append((cls, [i]))
            masks.append(set(m))
        else:
            layers[k][1].append(i)
            masks[k] |= m
    return layers


class Cells:
    """The new cells: (bank, image bytes) -> id, one orientation each (a piece's flips give the others)."""

    def __init__(self):
        self.ids = {}
        self.imgs = []
        self.banks = []

    def get(self, img, bank):
        for fx in (False, True):
            for fy in (False, True):
                v = img[:, ::-1] if fx else img
                v = v[::-1] if fy else v
                k = (bank, v.tobytes())
                if k in self.ids:
                    return self.ids[k], fx, fy
        self.ids[(bank, img.tobytes())] = len(self.imgs)
        self.imgs.append(img.copy())
        self.banks.append(bank)
        return len(self.imgs) - 1, False, False


def recut_group(pieces, cells, stats, hot=()):
    """pieces: [(img16, bank, flash, ox, oy)] front first -> [(cell id, fx, fy, flash, ox, oy)] front first."""
    out = []
    for (bank, fl), idx in layers_of([(p[0], (p[1], p[2]), p[3], p[4]) for p in pieces]):
        x0 = min(pieces[i][3] for i in idx) - PAD
        y0 = min(pieces[i][4] for i in idx) - PAD
        w = max(pieces[i][3] for i in idx) + 16 + PAD - x0
        h = max(pieces[i][4] for i in idx) + 16 + PAD - y0
        img = np.zeros((h, w), np.uint8)
        for i in idx:                               # the front first: a pixel taken stays
            p, ox, oy = pieces[i][0], pieces[i][3] - x0, pieces[i][4] - y0
            tgt = img[oy:oy + 16, ox:ox + 16]
            tgt[:] = np.where((tgt == 0) & (p > 0), p, tgt)
        orig = [(pieces[i][3] - x0, pieces[i][4] - y0) for i in idx]
        mir = img[:, ::-1]
        flip = mir.tobytes() < img.tobytes()
        work = mir if flip else img
        worig = [(w - 16 - x, y) for x, y in orig] if flip else orig
        hrows = [r - y0 for r in hot]
        places, is_orig = cut_layer(work, worig, hrows)
        before = _score(orig, img > 0, _need(img > 0), hrows)
        if flip:
            places = [(w - 16 - x, y) for x, y in places]
        after = _score(places, img > 0, _need(img > 0), hrows)
        stats.append((before, after, is_orig))
        taken = np.zeros_like(img, bool)
        for x, y in places:
            sub = np.zeros((16, 16), np.uint8)
            ys, xs = slice(max(y, 0), y + 16), slice(max(x, 0), x + 16)
            src = img[ys, xs]
            free = (src > 0) & ~taken[ys, xs]
            sub[ys.start - y:ys.start - y + src.shape[0], xs.start - x:xs.start - x + src.shape[1]] = np.where(free, src, 0)
            taken[ys, xs] |= free
            if not sub.any():
                continue
            cid, fx, fy = cells.get(sub, bank)
            out.append((cid, fx, fy, fl, x + x0, y + y0))
        assert taken.sum() == (img > 0).sum(), "a pixel left out"
    return out


def shown(pieces, phase):
    """What pieces [(img16, bank, flash, ox, oy)] (the front first) show in a picture of the given phase (flash pieces
    only in phase 1): {(x, y): (pen, bank)}."""
    out = {}
    for img, bank, fl, ox, oy in pieces:
        if fl and not phase:
            continue
        for y, x in zip(*np.nonzero(img)):
            out.setdefault((ox + int(x), oy + int(y)), (int(img[y, x]), bank))
    return out


def check(before, after, cells):
    """The re-cut's own check: a record shows the same pixels in the same banks in both phases."""
    new = []
    for cid, fx, fy, fl, ox, oy in after:
        img = cells.imgs[cid]
        img = img[:, ::-1] if fx else img
        new.append((img[::-1] if fy else img, cells.banks[cid], fl, ox, oy))
    for phase in (0, 1):
        assert shown(before, phase) == shown(new, phase), "the re-cut changed a picture"


def recut_all(raw, piece_img, bank_of, enabled=True, hot=None):
    """raw: each record's pieces [(code, pal, fx, fy, ox, oy, flash, group)] in the V9990's order. piece_img(code, pal,
    fx, fy) -> 16 x 16 V9990 pens. Returns (records [[(cell id, fx, fy, flash, ox, oy)]], Cells, stats)."""
    cells = Cells()
    recs, stats = [], []
    for ri, pcs in enumerate(raw):
        out = []
        k = 0
        while k < len(pcs):                         # each group (contiguous in the order) on its own
            g = pcs[k][7]
            grp = []
            while k < len(pcs) and pcs[k][7] == g:
                code, pal, fx, fy, ox, oy, fl, _ = pcs[k]
                grp.append((piece_img(code, pal, fx, fy), int(bank_of[pal]), bool(fl), ox, oy))
                k += 1
            if enabled:
                part = recut_group(grp, cells, stats, sorted((hot or {}).get(ri, ())))
                check(grp, part, cells)
                out += part
            else:
                for img, bank, fl, ox, oy in grp:
                    cid, cfx, cfy = cells.get(img, bank)
                    out.append((cid, cfx, cfy, fl, ox, oy))
        recs.append(out)
    return recs, cells, stats
