#!/usr/bin/env python3
"""tools/v9k/m2d/mkv9map2.py (m2d): map 2's set for the V9990 (the arcade's round 2), from m2f's sprite set (ii).

Usage: mkv9map2.py V9K M2F [D2S] -- V9K is build/v9k (map 1's set in V9K/game, map 2's written to V9K/game2), M2F
m2f's folder (sprites2.npz, fit.npz). D2S (d2s's runs, for map 2's layers) is not read yet: map 2's layers are open
(m2d's priority 3), so its MT keeps map 1's layer fields and patterns.

Writes V9K/game2: v9h.bin (the head, 7 banks at most: ED's old banks 16-22, tools/v9k/m2d/v9mt.py's lo7.bin),
v9c5.bin.. (map 2's own cells, 512 a blob, as map 1's v9c*.bin), v9k.inc and v9k_scenes.inc (what v9mt.py reads),
m2d_map2.json (the figures).

The head, as tools/v9k/mkv9game.py lays out map 1's, with the records in every bank's free tail (the head fits 7
banks): bank 0 the palette (at map 1's V9_PAL: msx/v9k/v9boot.asm reads READY?'s colours there), the swaps' runs (map
1's, until m2e), ROBO, BODY, ETYPE, records, and the MT at 1F80h (v9mt.py); bank 1 ENTAB from its start; bank 2 the
index from its start; bank 3 the store's keys from its start; then records. ENTAB keeps map 1's shared numbers
(ED_BASE to EDFL: immediates in page 0 and FAR33) and the explosions at EXPL_BASE; map 2's enemy types around them.

Cells: a map 2 cell that equals one of map 1's (any flips) is shown from map 1's blobs (cblob slots 0-3: V9C1-V9C4,
the store's key gets map 1's cell id and the flips that make it); the others are map 2's own (slots 4 on: V9C5..).
RoboCop's tables (ROBO, BODY and his flash's ROBOG, BODYG) and ENTAB's shared numbers come from map 1's by matching
the records' shown pieces (cell pixels after flips, bank and flash bits, offsets).
"""
import ast
import collections
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "v9k"))
import v9conv as V  # noqa: E402
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2k3"))
import m2k3_low as M3  # noqa: E402
from msxlevel import lab as cielab  # noqa: E402

BANK = 8192
GREEN_FIX = (0x03, 0x09, 0x11, 0x1D)  # (m2i) the types whose hit flash is drawn by remap (ETYPE bit 5)
CUTS = (512, 768, 1144)         # (m2k) L5c's scene cuts on the course s (d2s, tools/v9k/m2b/d2s/d2scommon.py)
KEY0 = 548                      # (m2k) scn_check's key camxw + camyw = s + 512 + 36 (camyw = cam_y + 36)
MT_AT = 0x1F80
OWN0 = 2048                     # map 2's own cells from cblob slot 4 (16 slots: msx/v9k/v9r.asm cell_send)
LO_BANKS = 7                    # ED's old banks 16-22


def equates(path):
    e = {}
    for ln in Path(path).read_text().splitlines():
        m = re.match(r"^(\w+):\s*equ\s+(.+?)\s*(;.*)?$", ln)
        if m:
            v = m.group(2)
            try:
                e[m.group(1)] = int(v[:-1], 16) if v.lower().endswith("h") else int(v, 0)
            except ValueError:
                pass
    return e


def unpack(cb):
    a = np.frombuffer(cb, np.uint8)
    return np.stack([a >> 4, a & 15], 1).reshape(16, 16)


def pack(px):
    return bytes(int(px[r, i]) << 4 | int(px[r, i + 1]) for r in range(16) for i in range(0, 16, 2))


def flip(px, f):                # key flips: bit 1 fx, bit 0 fy (m2f: keys 4 x cell + 2 fx + fy)
    if f & 2:
        px = px[:, ::-1]
    if f & 1:
        px = px[::-1, :]
    return np.ascontiguousarray(px)


def pieces(r):
    r = bytes(r)
    return [struct.unpack_from("<Hbb", r, 1 + 4 * i) for i in range(r[0])]


def near(src5, dst5):
    """(m2k) each source colour's nearest destination entry (v9scenes.py's remap rule: CIELAB of the shown colours)."""
    return V.cost(cielab(V.shown(np.asarray(src5))), cielab(V.shown(np.asarray(dst5)))).argmin(1)


def runs_of(h, a, e):
    """(m2k) a swap list's runs (bank, entry, [rgb]) from a head's bytes a..e (count byte first)."""
    p, out = a + 1, []
    while p < e and len(out) < h[a]:
        r14, ln = h[p], h[p + 1]
        out.append((r14 // 64, (r14 % 64) // 4, [list(h[p + 2 + 3 * i:p + 5 + 3 * i]) for i in range(ln // 3)]))
        p += 2 + ln
    return out


def run_bytes(rs, count=None):
    d = bytearray([len(rs) if count is None else count])
    for b, e0, c in rs:
        d += bytes([((b * 16 + e0) * 4) & 0xFF, 3 * len(c)]) + bytes(int(v) for rgb in c for v in rgb)
    return d


def time_pen(d, E1):
    """(jytime) the blank's runs' bytes d (from SWRAM on) hold TIME's yellow where map 1's do (E1's V9_TCOL: its G)"""
    g = d[E1["V9_TCOL"]] + 256 * d[E1["V9_TCOL"] + 1]
    assert g == E1["V9_TYEL"], ("TIME's pen is not at V9_TCOL in the blank's runs", g, E1["V9_TCOL"])


def store_swaps(stk2, recs2, lab, path):
    """(m2pf3) Swap each pair [hot, cold, hot's STKEY, cold's STKEY] of PATH in stk2 (in place) and rename the keys in
    recs2's pieces (in place); a pair whose STKEY values or ranges no longer hold is skipped. Returns the pairs swapped."""
    if not path.exists():
        return 0
    js = json.loads(path.read_text())
    nst, kf = js["nstore"], js["vs_kf"]          # (tools/v9k/m2g/mkv9p2.py sets V9_NSTORE after this tool: checked there)
    perm = {}
    for hot, cold, sh, sc in js["pairs"]:
        ok = cold < nst <= hot and kf <= cold and hot < len(stk2)
        if not ok or stk2[hot] != sh or stk2[cold] != sc or (sh & 3) != (sc & 3) or hot in perm or cold in perm:
            continue
        perm[hot], perm[cold] = cold, hot
    for a, b in list(perm.items()):
        if a < b:
            stk2[a], stk2[b] = stk2[b], stk2[a]
    for i, r in enumerate(recs2):
        rb = bytearray(r)
        for k in range(rb[0]):
            w = rb[1 + 4 * k] | rb[2 + 4 * k] << 8
            key = w & 0xFFF
            if key in perm:
                w = (w & 0xF000) | perm[key]
                rb[1 + 4 * k], rb[2 + 4 * k] = w & 255, w >> 8
        recs2[i] = bytes(rb)
    return len(perm) // 2


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    v9k, m2f = Path(argv[1]), Path(argv[2])
    g1, g2 = v9k / "game", v9k / "game2"
    if not (m2f / "sprites2.npz").exists():
        print("mkv9map2: no m2f set (make v9m2f): map 2's set not made")
        return 0
    g2.mkdir(parents=True, exist_ok=True)
    E1 = equates(g1 / "v9k.inc")
    h1 = (g1 / "v9h.bin").read_bytes()
    # map 1's cells by id (512 a blob), its keys and records (the head's index and store)
    blobs1 = [(g1 / f"v9c{i}.bin").read_bytes() for i in range(1, E1["V9_NCBLOB"] + 1)]
    cell1 = {}
    for b, blob in enumerate(blobs1):
        for j in range(len(blob) // 128):
            cell1[512 * b + j] = blob[128 * j:128 * j + 128]
    assert len(cell1) == E1["V9_NCELL"], (len(cell1), E1["V9_NCELL"])
    keys1 = [struct.unpack_from("<H", h1, E1["V9_STK_B"] * BANK + 2 * k)[0] for k in range(E1["V9_NKEY"])]
    recs1 = []
    for r in range(E1["V9_NREC"]):
        b, a = struct.unpack_from("<BH", h1, E1["V9_INDEX_B"] * BANK + 3 * r)
        at = b * BANK + a - 0x8000
        recs1.append(h1[at:at + 1 + 4 * h1[at]])
    shown1 = {}                                     # (id, flips) -> the shown pixels' bytes

    def show1(key):
        cid, f = key >> 2, key & 3
        if (cid, f) not in shown1:
            shown1[(cid, f)] = flip(unpack(cell1[cid]), f).tobytes()
        return shown1[(cid, f)]

    def sig1(r):
        return tuple((show1(keys1[w & 0xFFF]), w & 0xF000, ox, oy) for w, ox, oy in pieces(recs1[r]))

    # map 2's set (ii)
    z = np.load(m2f / "sprites2.npz", allow_pickle=True)
    cells2 = z["cells"].astype(np.uint8)
    keys2 = [int(k) for k in z["keys"]]
    recs2 = [bytes(r) for r in z["recs"]]
    index2 = json.loads(str(z["index"]))
    fit = np.load(m2f / "fit.npz")
    # its cells: map 1's where equal (any flips), else its own
    by_px = {}
    for cid in sorted(cell1):
        px = unpack(cell1[cid])
        for f in range(4):
            by_px.setdefault(flip(px, f).tobytes(), (cid, f))
    place, own = [], []
    for c in range(len(cells2)):
        hit = by_px.get(np.ascontiguousarray(cells2[c]).tobytes())
        if hit:
            place.append(hit)
        else:
            place.append((OWN0 + len(own), 0))
            own.append(pack(cells2[c]))
    shared = sum(1 for p in place if p[0] < OWN0)
    stk2 = []
    for k in keys2:
        cid, f = place[k >> 2]
        stk2.append(4 * cid + (f ^ (k & 3)))
    # (m2k) EBD and EBF (the enemies' bullets by direction and their muzzle flash, not in m2f's set): map 1's records,
    # each cell's pens moved into the map 2 sprite bank nearest their colours (v9scenes.py's rule); a cell then equal to
    # one of map 1's (any flips) is shown from map 1's blobs, else it is map 2's own; new keys at the store's end
    pal1 = np.frombuffer(h1[E1["V9_PAL"]:E1["V9_PAL"] + 192], np.uint8).reshape(4, 16, 3).astype(np.int64)
    fb = fit["banks"].astype(np.int64)
    eb_lo, eb_hi = E1["V9_EBD_BASE"], E1["V9_W1_BASE"]
    ent1 = struct.unpack_from(f"<{eb_hi}H", h1, E1["V9_ENTAB_B"] * BANK)
    eb_recs = {i: ent1[i] for i in range(eb_lo, eb_hi) if ent1[i] != 0xFFFF}
    eb_pens = {}
    for r in set(eb_recs.values()):
        for w, ox, oy in pieces(recs1[r]):
            px = unpack(cell1[keys1[w & 0xFFF] >> 2])
            eb_pens.setdefault(3 if w & 0x1000 else 2, set()).update(int(v) for v in np.unique(px) if v)
    eb_map, eb_fig = {}, {}
    for b1, ps in sorted(eb_pens.items()):
        ps = sorted(ps)
        best = None
        for b2 in (1, 2, 3):
            c = V.cost(cielab(V.shown(pal1[b1][ps])), cielab(V.shown(fb[b2][1:])))
            if best is None or float(c.min(1).sum()) < best[0]:
                best = (float(c.min(1).sum()), b2, c.argmin(1) + 1, c.min(1))
        pm = np.arange(16)
        pm[ps] = best[2]
        eb_map[b1] = (best[1], pm)
        eb_fig[b1] = {"to_bank": best[1], "pens": {int(a): int(b) for a, b in zip(ps, best[2])},
                      "dE": [round(float(x), 2) for x in best[3]]}
    eb_px, eb_rec2, eb_new = {}, {}, 0
    for r in sorted(set(eb_recs.values())):
        out = bytearray([recs1[r][0]])
        for w, ox, oy in pieces(recs1[r]):
            b2, pm = eb_map[3 if w & 0x1000 else 2]
            k1 = keys1[w & 0xFFF]
            px = flip(pm[unpack(cell1[k1 >> 2])].astype(np.uint8), k1 & 3)
            hit = by_px.get(px.tobytes()) or eb_px.get(px.tobytes())
            if hit is None:
                own.append(pack(px))
                eb_new += 1
                for f in range(4):
                    eb_px.setdefault(flip(px, f).tobytes(), (OWN0 + len(own) - 1, f))
                hit = (OWN0 + len(own) - 1, 0)
            stk2.append(4 * hit[0] + hit[1])
            assert len(stk2) <= 0x1000
            out += struct.pack("<Hbb", (len(stk2) - 1) | (w & 0x2000) | {1: 0x4000, 2: 0, 3: 0x1000}[b2], ox, oy)
        eb_rec2[r] = len(recs2)
        recs2.append(bytes(out))
    # (m2i2) the records m2f's set lacks (tools/v9k/m2i2/m2i2_extra.py): the HELP bubble and the ITEM marker's five
    # steps. Each cell from map 1's blobs or map 2's own where equal (any flips), else map 2's own; a key the store
    # holds already is used again, else a new key at its end
    sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2i2"))
    import m2i2_extra as X2  # noqa: E402
    own_px = {}
    for i, c in enumerate(own):
        px = unpack(c)
        for f in range(4):
            own_px.setdefault(flip(px, f).tobytes(), (OWN0 + i, f))
    key_at = {}
    for i, k in enumerate(stk2):
        key_at.setdefault(k, i)
    xrec, x_new, x_keys = {}, 0, 0
    for name, recs_ in X2.records(ROOT, z["penmap"].astype(np.int64), z["bank_of"],
                                           np.load(m2f / "fit.npz")["banks"].astype(np.int64)).items():
        xrec[name] = []
        for rec_ in recs_:
            out = bytearray([len(rec_)])
            for px, b2, fl, ox, oy in rec_:
                hit = by_px.get(px.tobytes()) or own_px.get(px.tobytes())
                if hit is None:
                    own.append(pack(px))
                    x_new += 1
                    for f in range(4):
                        own_px.setdefault(flip(px, f).tobytes(), (OWN0 + len(own) - 1, f))
                    hit = (OWN0 + len(own) - 1, 0)
                k = 4 * hit[0] + hit[1]
                if k not in key_at:
                    key_at[k] = len(stk2)
                    stk2.append(k)
                    x_keys += 1
                assert len(stk2) <= 0x1000
                out += struct.pack("<Hbb", key_at[k] | (0x2000 if fl else 0) | {1: 0x4000, 2: 0, 3: 0x1000}[b2], ox, oy)
            xrec[name].append(len(recs2))
            recs2.append(bytes(out))
    # (m2i3) the police car $19 and its light (m2f's car.npz: frames 1-4 of frame_set($19) as map 1's generator reads
    # them, the light the first piece, in front): every piece in bank 3, whose 6 entries car.npz swaps go in from map
    # 1's car band (V9_BL_CAR) on the pictures that show it (FAR33's ds_car); its cells map 2's own where new
    car = np.load(m2f / "car.npz")
    car_rec, car_new = [], 0
    for fr in json.loads(str(car["recs"])):
        out = bytearray([len(fr)])
        for cid, fx, fy, fl, ox, oy in fr:
            px = flip(car["cells"][cid].astype(np.uint8), (2 if fx else 0) | (1 if fy else 0))
            hit = by_px.get(px.tobytes()) or own_px.get(px.tobytes())
            if hit is None:
                own.append(pack(px))
                car_new += 1
                for f in range(4):
                    own_px.setdefault(flip(px, f).tobytes(), (OWN0 + len(own) - 1, f))
                hit = (OWN0 + len(own) - 1, 0)
            k = 4 * hit[0] + hit[1]
            if k not in key_at:
                key_at[k] = len(stk2)
                stk2.append(k)
                x_keys += 1
            assert len(stk2) <= 0x1000
            out += struct.pack("<Hbb", key_at[k] | (0x2000 if fl else 0) | 0x1000, ox, oy)
        car_rec.append(len(recs2))
        recs2.append(bytes(out))
    # (m2j3) the van's own sprites (tools/v9k/m2j3/m2j3_extra.py): the window gunman's two frames, his muzzle flash and
    # the smoke's four frames, list 3's parts over the body (FAR33's vv_spr draws them at the van's x, y); each cell
    # map 1's or map 2's own where equal (any flips), else map 2's own; a key the store holds used again
    sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2j3"))
    import m2j3_extra as X3  # noqa: E402
    vrec, v_new = {}, 0
    for name, recs_ in X3.records(ROOT, z["penmap"].astype(np.int64), z["bank_of"]).items():
        vrec[name] = []
        for rec_ in recs_:
            out = bytearray([len(rec_)])
            for px, b2, fl, ox, oy in rec_:
                hit = by_px.get(px.tobytes()) or own_px.get(px.tobytes())
                if hit is None:
                    own.append(pack(px))
                    v_new += 1
                    for f in range(4):
                        own_px.setdefault(flip(px, f).tobytes(), (OWN0 + len(own) - 1, f))
                    hit = (OWN0 + len(own) - 1, 0)
                k = 4 * hit[0] + hit[1]
                if k not in key_at:
                    key_at[k] = len(stk2)
                    stk2.append(k)
                    x_keys += 1
                assert len(stk2) <= 0x1000
                out += struct.pack("<Hbb", key_at[k] | (0x2000 if fl else 0) | {1: 0x4000, 2: 0, 3: 0x1000}[b2], ox, oy)
            vrec[name].append(len(recs2))
            recs2.append(bytes(out))
    # (fx71) weapon 2's shot, the double one, whole in every direction (tools/v9k/fx71/fx71_w2.py): m2f's eight records (the
    # slopes' three directions share one) hold its first cell alone. In their places, and the new cells first in the places
    # of the old ones that nothing shows any more: every other record and cell stays
    sys.path.insert(0, str(ROOT / "tools" / "v9k" / "fx71"))
    import fx71_w2 as X71  # noqa: E402
    w2_at = [e[6] for e in index2 if e[0] == "weapon 2's shot"]
    assert len(w2_at) == 16 and len(set(w2_at)) == 8 and [w2_at[d] for d in X71.SAME] == w2_at, w2_at
    w2_recs = X71.records(ROOT, z["penmap"].astype(np.int64), z["bank_of"])
    w2_cells = lambda rs: {stk2[w & 0xFFF] >> 2 for r in rs for w, ox, oy in pieces(r)}  # noqa: E731
    w2_keep = w2_cells(r for i, r in enumerate(recs2) if i not in w2_at) | \
        {h[0] for r in w2_recs for px, *_ in r for h in (by_px.get(px.tobytes()) or own_px.get(px.tobytes()),) if h}
    w2_free = sorted(c for c in w2_cells(recs2[i] for i in w2_at) - w2_keep if c >= OWN0)
    w2_new, w2_over = 0, len(w2_free)
    for k in [k for k, v in own_px.items() if v[0] in w2_free]:
        del own_px[k]
    for d, rec_ in enumerate(w2_recs):
        if X71.SAME[d] != d:
            continue
        out = bytearray([len(rec_)])
        for px, b2, fl, ox, oy in rec_:
            hit = by_px.get(px.tobytes()) or own_px.get(px.tobytes())
            if hit is None:
                w2_new += 1
                if w2_free:
                    c = w2_free.pop(0)
                    own[c - OWN0] = pack(px)
                else:
                    c = OWN0 + len(own)
                    own.append(pack(px))
                for f in range(4):
                    own_px.setdefault(flip(px, f).tobytes(), (c, f))
                hit = (c, 0)
            k = 4 * hit[0] + hit[1]
            if k not in key_at:
                key_at[k] = len(stk2)
                stk2.append(k)
                x_keys += 1
            assert len(stk2) <= 0x1000
            out += struct.pack("<Hbb", key_at[k] | (0x2000 if fl else 0) | {1: 0x4000, 2: 0, 3: 0x1000}[b2], ox, oy)
        recs2[w2_at[d]] = bytes(out)
    car_runs = []                                   # the swapped entries as runs of consecutive entries (SW_CAR)
    for e in sorted(int(v) for v in car["swapped"]):
        c = [int(v) for v in car["bank3"][e]]
        if car_runs and car_runs[-1][1] + len(car_runs[-1][2]) == e:
            car_runs[-1][2].append(c)
        else:
            car_runs.append((3, e, [c]))
    nblob = -(-len(own) // 512)
    assert 4 + nblob <= 16 and nblob <= 3, nblob
    for i in range(nblob):
        (g2 / f"v9c{5 + i}.bin").write_bytes(b"".join(own[512 * i:512 * i + 512]))
    for i in range(nblob, 3):
        (g2 / f"v9c{5 + i}.bin").unlink(missing_ok=True)

    def show2(key):
        cid, f = stk2[key] >> 2, stk2[key] & 3
        return show1(4 * cid + f) if cid < OWN0 else flip(unpack(own[cid - OWN0]), f).tobytes()

    sig2 = {}
    for r, rb in enumerate(recs2):
        sig2.setdefault(tuple((show2(w & 0xFFF), w & 0xF000, ox, oy) for w, ox, oy in pieces(rb)), r)

    # RoboCop's tables in map 1's order (tools/v9k/mkv9game.py robo_tab, body_tab), from m2f's index; his flash (+$13
    # 15) at ENTAB's ROBOG and BODYG
    LEGS, BODIES = list(range(0x0A, 0x15)), list(range(0x1E, 0x48))
    TORSOS = [0x48, 0x00, 0x01, 0x02, 0x03, 0x04, 0x15, 0x16, 0x17]
    rob, groups = {}, {}
    for g, typ, pal, fr, kind, face, rec in index2:
        if g == "RoboCop":
            rob[(pal, ast.literal_eval(fr), face)] = rec
        elif g != "enemies":
            groups.setdefault((g, typ), []).append(rec)
    missing = {}

    def robo(pal, keys_, what):
        for k in keys_:
            if (pal, k[0], k[1]) in rob:
                return rob[(pal, k[0], k[1])]
        missing[what] = missing.get(what, 0) + 1
        return 0xFFFF
    robo2, robog = [], []
    for legs in LEGS:
        for t in TORSOS:
            for fl in (0, 1):
                for left in (0, 1):
                    lg = 0x12 if t == 0x04 and legs != 0x14 else legs
                    if legs == 0x12:
                        robo2.append(0xFFFF)
                        robog.append(0xFFFF)
                        continue
                    ks = [((legs, t, fl), left), ((lg, t, fl), left)]
                    robo2.append(robo(0, ks, "ROBO"))
                    robog.append(robo(15, ks, "ROBOG"))
    body2 = [robo(0, [(b, left)], "BODY") for b in BODIES for left in (0, 1)]
    bodyg = [robo(15, [(b, left)], "BODYG") for b in BODIES for left in (0, 1)]
    nrobo, nbody = (E1["V9_BODY"] - E1["V9_ROBO"]) // 2, (E1["V9_ETYPE"] - E1["V9_BODY"]) // 2
    assert (len(robo2), len(body2)) == (nrobo, nbody), (len(robo2), len(body2))
    robo1 = struct.unpack_from(f"<{nrobo}H", h1, E1["V9_ROBO"])
    same = sum(1 for r1, r2 in zip(robo1, robo2) if r1 != 0xFFFF and r2 != 0xFFFF
               and sig2.get(sig1(r1)) == r2)
    # ENTAB: map 1's shared numbers (ED_BASE to EDFL: page 0's and FAR33's immediates), the explosions at EXPL_BASE,
    # map 2's types around them
    shared_lo, shared_hi, expl = E1["V9_ED_BASE"], E1["V9_EDFL"], E1["V9_EXPL_BASE"]
    ent2 = [0xFFFF] * shared_hi
    sh = groups.get(("shots", 0x101), [])
    blocks = [("EB", sh[:9]), ("SH", sh[9:14]), ("GR", groups.get(("shots", 0x1E), [])),
              ("W1", groups.get(("weapon 1's shot", 0x101), [])), ("ROBOG", robog), ("BODYG", bodyg)]
    sizes = {"EB": E1["V9_SH_BASE"] - E1["V9_EB_BASE"], "SH": E1["V9_GR_BASE"] - E1["V9_SH_BASE"],
             "GR": E1["V9_SM_BASE"] - E1["V9_GR_BASE"], "W1": E1["V9_CAR_BASE"] - E1["V9_W1_BASE"],
             "ROBOG": E1["V9_BODYG"] - E1["V9_ROBOG"], "BODYG": E1["V9_EDFL"] - E1["V9_BODYG"]}
    for name, recs_ in blocks:
        assert len(recs_) == sizes[name], (name, len(recs_), sizes[name])
        at = E1[f"V9_{name}_BASE"] if name not in ("ROBOG", "BODYG") else E1[f"V9_{name}"]
        ent2[at:at + len(recs_)] = recs_
    assert E1["V9_ROBOG"] - E1["V9_CAR_BASE"] == len(car_rec) == 4, "(m2i3) the car's ENTAB numbers: its light's 4 phases"
    ent2[E1["V9_CAR_BASE"]:E1["V9_CAR_BASE"] + 4] = car_rec
    for i, r in eb_recs.items():                    # (m2k) EBD and EBF
        ent2[i] = eb_rec2[r]
    empty = {"ED-209 (none on map 2)": E1["V9_EB_BASE"] - shared_lo, "SM (ED-209's smoke)":
             E1["V9_EBD_BASE"] - E1["V9_SM_BASE"]}
    types, skipped = {}, {}
    for g, typ, pal, fr, kind, face, rec in index2:
        if g == "enemies":
            types.setdefault(typ, []).append((pal, int(fr), kind, face, rec))
    ety, free, filled = {}, [0], {}

    def alloc(n, at=None):
        if at is None:
            at = free[0]
            while not all(at + i >= len(ent2) or (ent2[at + i] == 0xFFFF and not shared_lo <= at + i < shared_hi
                                                      and not expl <= at + i < expl + 36) for i in range(n)):
                at += 1
            free[0] = at + n
        ent2.extend([0xFFFF] * max(0, at + n - len(ent2)))
        return at
    for typ in sorted(types, key=lambda t: (t != 0x0E, t)):
        es = types[typ]
        nf = max(e[1] for e in es)
        pals = collections.Counter(e[0] for e in es)
        own_12 = bool(set(pals) & {12, 15})         # msx/v9k/v9r.asm obj_slots: pv 2 the flash, 1 +$13 12, else 0
        rest = [v for v, n in pals.most_common() if v not in (12, 15)]
        v0 = 10 if 10 in rest else (rest[0] if rest else None)
        extra = [v for v in rest if v != v0]        # (m2k) T10: +$13 8 or 9, a fourth set (pv 3: os0, own's bit 6 and
        assert len(extra) <= 1 and all(0 < v < 16 for v in extra), (typ, extra)     # its +$13 in bits 1-4)
        pv3 = extra[0] if extra else None
        own_p = own_12 or pv3 is not None
        nset = 4 if pv3 is not None else (3 if own_p else 1)
        pv_of = {v0: 0, 12: 1, 15: 2} if own_p else {v0: 0}
        if pv3 is not None:
            pv_of[pv3] = 3
        assert typ != 0x0E or 6 * nf * nset <= 36, nf
        base = alloc(6 * nf * nset)                 # (m2i) $0E off EXPL_BASE: obj_boom's records (V9_EXPL_BASE + 6n, map
                                                    # 1's immediate in FAR33's db_go) stay empty on map 2, where FAR33's
                                                    # ds_boom draws msx/boom.asm's explosion at its world y (M2_EXPL)
        for pal, f, kind, face, rec in es:
            if pal not in pv_of:
                skipped[f"{typ:02X}/{pal}"] = skipped.get(f"{typ:02X}/{pal}", 0) + 1
                continue
            ent2[base + ((pv_of[pal] * nf + f - 1) * 3 + kind) * 2 + face] = rec
        for pv in ([1, 2, 3] if not own_12 else [3]) if pv3 is not None else []:     # (m2k) a set's missing pictures:
            for i in range(6 * nf):                                                 # pv 0's (never none)
                if ent2[base + pv * 6 * nf + i] == 0xFFFF:
                    ent2[base + pv * 6 * nf + i] = ent2[base + i]
                    filled[f"{typ:02X}/pv{pv}"] = filled.get(f"{typ:02X}/pv{pv}", 0) + 1
        if typ == 0x03:                             # (m2i2) the taker: the logic's +$1E is round 2's spawn record's
            for i in range(nset * nf):              # (1), the arcade's pictures all kind 0's: kinds 1-2 as kind 0
                for kind in (1, 2):
                    for face in (0, 1):
                        if ent2[base + (i * 3 + kind) * 2 + face] == 0xFFFF:
                            ent2[base + (i * 3 + kind) * 2 + face] = ent2[base + i * 6 + face]
        ety[typ] = (base, nf, (1 if own_p else 0) | (0x40 | pv3 << 1 if pv3 is not None else 0)
                    | (0x20 if typ in GREEN_FIX and own_12 else 0))
    # (m2i) the hit flash by remap: obj_draw ($7BBC) gives every piece palette 15 while +$2B (MAME m2n/m2q: the taker
    # $03, the chainsaw thug $09, $11 and the thrower $1D turn green for 2 ticks), but these types' pieces have fixed
    # palettes (ARCADE_ANALYSIS: $03 8, $09 11, $11 12, $1D 12), so m2f's +$13 15 records are their own colours and
    # the same records as +$13 10's. Their ETYPE byte gets bit 5: page 0's put_s2 then draws each piece in bank 2
    # through a green copy of its cell (FAR33 d3_green: cell_send through a byte table built from GMAP1/GMAP3, each
    # bank's pen to the green palette 15 gives the same arcade pens: m2f's penmap, the majority where pens merge).
    for typ in GREEN_FIX:
        for g, t, pal, fr, kind, face, rec in index2:
            if g == "enemies" and t == typ and pal == 15:
                for k in range(recs2[rec][0]):
                    w = recs2[rec][1 + 4 * k] | recs2[rec][2 + 4 * k] << 8
                    assert w & 0x5000, (typ, "a bank-2 piece in a remapped flash record")
    pm = z["penmap"].astype(np.int64)
    gmaps = {}
    # (m2k5) bank 3's entries that palettes 8 and 12 never take (1, 5, 6, 13) by the other bank-3 palettes drawn through
    # these copies: the crates' 6 (the solids' flash, m2j4's ds_sol) and the thugs' 10 (the van's riders and gunman,
    # m2j3's crew), the same rule (palette 15's green of the same pen; MAME m2n's palette 15: pens 5, 6, 9, 14, 15 at
    # (0,159,0) and (0,142,0), nearest 2:7): entries 6 and 13 to 2:7 (the crate's pen 9, MAME's (0,159,0)), 1 and 5 kept
    for bank, pals_, pals2 in ((1, (11,), ()), (3, (8, 12), (6, 10))):
        votes = collections.defaultdict(collections.Counter)
        for P in pals_:
            for p in range(1, 16):
                votes[int(pm[P][p])][int(pm[15][p])] += 1
        votes2 = collections.defaultdict(collections.Counter)
        for P in pals2:
            for p in range(1, 16):
                votes2[int(pm[P][p])][int(pm[15][p])] += 1
        allv = collections.Counter(int(pm[15][p]) for p in range(1, 16))
        gmaps[bank] = [0] + [(votes[q] or votes2[q] or allv).most_common(1)[0][0] for q in range(1, 16)]
        assert all(v in (7, 8, 12) for v in gmaps[bank][1:]), gmaps[bank]
    (g2 / "m2i.inc").write_text(
        "; build/v9k/game2/m2i.inc: generated by tools/v9k/m2d/mkv9map2.py (m2i): a bank's pen to palette 15's green\n"
        "; (bank 2's entries 7, 8, 12) for the hit flash by remap (msx/v9k/v9draw.asm d3_green)\n"
        + "".join(f"GMAP{b}:  db {', '.join(str(v) for v in gmaps[b])}\n" for b in (1, 3))
        + f"M2_EXPL:  equ {ety[0x0E][0]}           ; the explosion $0E's records (frame f, kind 0, facing 0: + (f - 1) x 6)\n")
    assert all(ent2[expl + i] == 0xFFFF for i in range(36)), "(m2i) obj_boom's records must stay empty on map 2"
    w2 = groups.get(("weapon 2's shot", 0x101), [])
    w2_base = alloc(len(w2))                        # (FAR33's ds_w2 reads the even ones, twice his aim)
    ent2[w2_base:w2_base + len(w2)] = w2
    # (m2i2) the solids by their type (m2f's "solids" group: 16 numbers, solid types 0-15), the HELP bubble, the ITEM
    # marker by its step k (0-4): FAR33's d3_scl2 draws them (m2i.inc's M2_SOL, M2_HELP, M2_MARK, M2_W2, M2_T11)
    sol = {int(g[3]): g[6] for g in index2 if g[0] == "solids"}
    for name in xrec:                               # (m2i2) a solid whose colours a bank loses: m2i2_extra's record
        if name.startswith("SOL"):                  # with its overlay pieces
            sol[int(name[3:], 16)] = xrec[name][0]
    sol_base = alloc(16)
    for t, r in sol.items():
        ent2[sol_base + t] = r
    help_base = alloc(1)
    ent2[help_base] = xrec["HELP"][0]
    mark_base = alloc(5)
    ent2[mark_base:mark_base + 5] = xrec["MARK"]
    van_base = alloc(7)                             # (m2j3) the van's sprites: gunman 1-2, his flash, smoke 1-4
    ent2[van_base:van_base + 7] = vrec["VGUN"] + vrec["VFLA"] + vrec["VSMK"]
    assert ety[0x11][2] & 1, "(m2i2) the bar's pictures are its +$13 12 set (pv 1)"
    with open(g2 / "m2i.inc", "a") as f:
        f.write(f"M2_SOL:   equ {sol_base}           ; (m2i2) the solids' records by type (0-15; FFFFh none)\n"
                f"M2_HELP:  equ {help_base}           ; (m2i2) the HELP bubble's record\n"
                f"M2_MARK:  equ {mark_base}           ; (m2i2) the ITEM marker's records by step k (0-4)\n"
                f"M2_W2:    equ {w2_base}           ; (m2i2) weapon 2's shot by direction (0-15)\n"
                f"M2_T11:   equ {ety[0x11][0] + 6 * ety[0x11][1]}           ; (m2i2) the bar $11's records, its +$13 12 set "
                f"(frame f: + (f - 1) x 6)\n"
                f"M2_VAN:   equ {van_base}           ; (m2j3) the van's sprites: + 0-1 the gunman's frames, + 2 his "
                f"flash, + 3-6 the smoke's frames\n")
    # the head
    head = bytearray(h1[:E1["V9_GLYPH"]])           # the palette run and the swaps' runs at map 1's places
    pal = bytes(int(v) for b in fit["banks"] for rgb in b for v in rgb)
    assert len(pal) == 192 and max(pal) < 32
    head[E1["V9_PAL"]:E1["V9_PAL"] + 192] = pal
    lab = {"PAL": E1["V9_PAL"], "GLYPH": E1["V9_GLYPH"], "W2_BASE": w2_base}
    # (m2k) map 2's swap runs at map 1's place (SWRAM, v9_irq). Every play band: bank 0 the scene's L5c bank (the blank's
    # first two runs, scn_apply's copies at a cut), the sprite banks map 2's (fit.npz). The HUD: map 1's glyphs and
    # colours; the top group's two cells both in bank 2 (free on the top band in every stretch: m2f's lists; its
    # bank-1 cell's pens 14-15 moved to 2-3, msx/v9k/v9hud.asm hc_rm), put back from line 27 (MID); the bottom group
    # in bank 1's 3-15 from line 183 (map 1's LOW), put back in the blank. m2f's per-stretch lists: open (m2k.md).
    # (m2k5) the top group off the hit flash's entries (bank 2's 7, 8 and 12, the greens of every character's flash:
    # m2j4's open item 1), as map 1 keeps its top group off its flash's bank: part 0 (map 1's bank-0 cell, pens 4-15)
    # in bank 2 with its pens 7, 8 and 12 at entries 1, 2 and 3 (RoboCop's 1 and part 1's old 2-3: none of them
    # drawn on the top band), the flash's greens never written; part 1 (pens 14-15, the blues) in bank 1 at entries 4
    # and 8, the hostage's only (palette 9: window line 142 and down in MAME m2n and m2q). msx/v9k/v9draw.asm m3_top
    # remaps both parts' cells (M5_T0); MID puts back bank 2's 1-3, 5-6, 9-11 and 13-15 first (RoboCop's: 2:4 is
    # black in both), then bank 1's 4 and 8 (the hostage's); the blank's runs keep their places (scn_apply's offsets).
    d2s = Path(argv[3]) if len(argv) > 3 else None
    banks_c = np.load(d2s / "bank0.npz")["banks_c"].astype(np.int64)
    assert banks_c.shape == (4, 16, 3)
    sw0 = E1["V9_SW_BLANK"]
    b1runs = runs_of(h1, sw0, E1["V9_SW_MID"])
    top0 = [c for b, e, c in b1runs if (b, e) == (0, 4)]
    top1 = [c for b, e, c in b1runs if (b, e) == (1, 14)]
    assert len(top0) == 1 and len(top0[0]) == 12 and len(top1) == 1 and len(top1[0]) == 2, b1runs
    low1r = runs_of(h1, E1["V9_SW_LOW"], E1["V9_SW_CAR"])
    assert [r[:2] for r in low1r] == [(1, 7), (1, 13), (1, 3), (1, 12)]
    # (m2k3) the bottom group by stretch (tools/v9k/m2k3/m2k3_low.py): LOW is stretch A's here (the round's first
    # pictures'); msx/v9k/v9ovf.asm scn_chk2 copies each stretch's run from FAR33 into M2_LOW0 or M2_LOW1 at a change,
    # put in at the blank that shows the picture with its cells (scroll_w2). The blank puts back every entry a stretch's
    # LOW writes: bank 0's 1-15 and bank 1's 3-15 (as before), bank 2's 1 and bank 3's 1-15 (new), bank 2's 2-15 by MID.
    # Bank 0's 14-15 twice: its second run's colours are SC_MID_OFF's 6 bytes (scn_apply writes the scene's 14-15 there,
    # map 1's mid line's place). MIDL is MID (map 2 has no traffic light).
    k3 = M3.write(M3.plan(m2f / "hud_swaps.json", low1r, fb[1][1]), g2)
    low_a = M3.run_bytes(k3["A"]["runs"])
    tp = {4 + i: c for i, c in enumerate(top0[0])}         # (m2k5) part 0's colours by pen (map 1's bank-0 entries)
    p0 = {7: 1, 8: 2, 12: 3}                                # part 0's pens off the flash's greens (M5_T0)
    p1 = {14: 4, 15: 8}                                     # part 1's pens 14-15 in bank 1 (M5_T0 + 2)
    assert tp[4] == fb[2][4].tolist() == [0, 0, 0], "(m2k5) part 0's pen 4 is bank 2's own black"
    users = {int(q) for q in range(16) for pen in range(1, 16)
             if fit["bank_of"][q] == 1 and int(fit["penmap"][q][pen]) in p1.values()}
    assert users == {9}, ("(m2k5) bank 1's 4 and 8: the hostage's only (tools/v9k/m2k5/m2k5_pens.py)", users)
    b2 = [None] + [tp[e] if e in tp and e not in p0 else None for e in range(1, 16)]
    for pen, e in p0.items():
        b2[e] = tp[pen]
    b2 = [b2[e] if b2[e] is not None else fb[2][e].tolist() for e in range(1, 16)]
    assert [b2[e - 1] for e in (7, 8, 12)] == [fb[2][e].tolist() for e in (7, 8, 12)], "(m2k5) the greens kept"
    b1 = fb[1][3:16].tolist()
    for pen, e in p1.items():
        b1[e - 3] = top1[0][pen - 14]
    # (jytime) the top group's run third, so that TIME's pen stands where map 1's runs hold it (V9_TCOL: hud_build writes
    # its red and its yellow there on every map)
    blank = [(0, 3, banks_c[0][3:16].tolist()), (0, 1, banks_c[0][1:3].tolist()), (2, 4, b2[3:15]), (1, 3, b1),
             (2, 1, b2[0:3]), (3, 1, fb[3][1:6].tolist()),
             (0, 14, banks_c[0][14:16].tolist()), (3, 6, fb[3][6:16].tolist())]
    time_pen(run_bytes(blank), E1)
    mid = [(2, 1, fb[2][1:4].tolist()), (2, 5, fb[2][5:7].tolist()), (2, 9, fb[2][9:12].tolist()),
           (2, 13, fb[2][13:16].tolist()), (1, 4, [fb[1][4].tolist()]), (1, 8, [fb[1][8].tolist()])]
    m2k5_top = {"part0": {str(k): v for k, v in p0.items()}, "part1_bank1": {str(k): v for k, v in p1.items()},
                "bank2_top": b2, "bank1_top_4_8": [b1[1], b1[5]], "mid_entries": sum(len(c) for _, _, c in mid)}
    sw_at = sw0
    for name, d in (("BLANK", run_bytes(blank)), ("MID", run_bytes(mid)),
                    ("LOW", low_a + bytes(M3.LOW_MAX - len(low_a))), ("CAR", run_bytes(car_runs)), ("LT", bytes([0]))):
        lab["SW_" + name] = sw_at
        head[sw_at:sw_at + len(d)] = d
        sw_at += len(d)
    lab["SW_MIDL"] = lab["SW_MID"]
    assert sw_at <= E1["V9_GLYPH"], sw_at
    head[sw_at:E1["V9_GLYPH"]] = bytes(E1["V9_GLYPH"] - sw_at)
    lab["SW_DIRD"] = sw0 + 1 + 2 + 39 + 2
    lab["NBLANK"] = len(blank)
    sq = equates(g1 / "v9k_scenes.inc")
    lt_d1, lt_n = E1["V9_LT_D1"], E1["V9_LT_N1"]
    assert sq["SC_BLK_OFF"] == 3 and sq["SC_DIR0"] == 1 and sq["SC_DIRN"] == 2       # scn_apply: entries 3-15, 1-2
    b14 = 1 + sum(2 + 3 * len(c) for _, _, c in blank[:6]) + 2           # (m2k3) the (0, 14) run's colours
    assert blank[6][:2] == (0, 14) and sq["SC_MID_OFF"] == b14 and sq["SC_MID_N"] == 2, ("SC_MID_OFF", b14)
    assert lt_d1 >= sw_at - sw0 and lt_d1 + lt_n + 2 + 6 <= 0x3C00 - 0x3A80, "scn_apply's LT copy past map 2's runs"
    lab.update(PWMASK=5, SCY=0, HPB0=2, HPB1=1, HPB2=k3["A"]["banks"][0], HPB3=k3["A"]["banks"][1], HUDRM=1)
    # (m2k) the scenes: L5c's banks_c, cut at s 512, 768, 1144; the key camxw + camyw = s + KEY0; (c) as map 1's
    # (flags 0); each sprite colour of banks 2, 3 to the scene's nearest entry (v9scenes.py's remap)
    scl = ["; build/v9k/game2/v9k_scenes.inc: generated by tools/v9k/m2d/mkv9map2.py (m2k), map 2's scenes (L5c's"
           " banks_c; cuts at s " + ", ".join(map(str, CUTS)) + f"; the key camxw + camyw = s + {KEY0})"]
    for ln in (g1 / "v9k_scenes.inc").read_text().splitlines():
        if ": equ " in ln:
            scl.append(f"V9_NSCN: equ {len(banks_c)}" if ln.startswith("V9_NSCN:") else ln)
    scl.append("scn_tab:")
    for n, bank in enumerate(banks_c):
        maps = {bk: [0] + [int(v) + 1 for v in near(fb[bk][1:], bank[1:])] for bk in (2, 3)}
        rgb = [int(v) for e in range(1, 16) for v in bank[e]]
        scl += [f"        dw {KEY0 + (CUTS[n - 1] if n else 0)}", "        db 0",
                "        db " + ",".join(map(str, maps[2])), "        db " + ",".join(map(str, maps[3])),
                "        db " + ",".join(map(str, rgb[:24])), "        db " + ",".join(map(str, rgb[24:]))]
    # (m2k) RM1: each bank-1 colour (map 2's) to its nearest entry among those every scene shares (REMAP1, path (b))
    shared_e = [e for e in range(1, 16) if (banks_c[:, e] == banks_c[0, e]).all()]
    rm1 = [0] + [shared_e[i] for i in near(fb[1][1:], banks_c[0][shared_e])]
    lab.update({f"RM1_{i}": v for i, v in enumerate(rm1)})
    lab["ROBO"] = len(head)
    head += b"".join(struct.pack("<H", v) for v in robo2)
    lab["BODY"] = len(head)
    head += b"".join(struct.pack("<H", v) for v in body2)
    et = bytearray(4 * 64)
    for typ, (base, nf, own_p) in ety.items():
        struct.pack_into("<HBB", et, 4 * typ, base, nf, own_p | 0x80)
    lab["ETYPE"] = len(head)
    head += et
    ent = b"".join(struct.pack("<H", v) for v in ent2)
    # (m2pf3) the store's order: the keys past the store that the courses upload most take the places of store keys no
    # course loads, flips with flips (tools/v9k/m2pf3/p3_keys.py's pairs; the records' pieces renamed to match)
    swaps = store_swaps(stk2, recs2, lab, ROOT / "tools/v9k/m2pf3/p3_keys.json")
    idx_len, stk = 3 * len(recs2), b"".join(struct.pack("<H", v) for v in stk2)
    assert len(ent) <= BANK and idx_len <= BANK and len(stk) <= BANK
    banks = [bytearray(head), bytearray(ent), bytearray(idx_len), bytearray(stk)]
    limits = [MT_AT, BANK, BANK, BANK]
    index = []
    for rb in recs2:                                # each record in the first tail that holds it (none across a bank)
        for b in range(len(banks) + 1):
            if b == len(banks):
                banks.append(bytearray())
                limits.append(BANK)
            if len(banks[b]) + len(rb) <= limits[b]:
                index.append((b, 0x8000 + len(banks[b])))
                banks[b] += rb
                break
    banks[2][:idx_len] = b"".join(struct.pack("<BH", b, a) for b, a in index)
    v9h = bytearray()
    for b in banks[:-1]:
        v9h += b + bytes(BANK - len(b))
    v9h += banks[-1]
    assert len(v9h) + 240 <= LO_BANKS * BANK, f"map 2's head {len(v9h)} B: past ED's {LO_BANKS} banks"
    (g2 / "v9h.bin").write_bytes(bytes(v9h))
    # (m2i) KEYMAP's bytes past map 2's keys hold the green copies' state (v9ovf.inc G_RAM = KEYMAP + 0BE0h)
    assert len(stk2) <= 0xBE0, f"map 2's {len(stk2)} keys reach G_RAM"
    lab.update(ENTAB_B=1, INDEX_B=2, STK_B=3, NREC=len(recs2), NKEY=len(stk2), NCELL=OWN0 + len(own),
               NCBLOB=4 + nblob, R13=0, MAP=2)
    inc = ["; build/v9k/game2/v9k.inc: generated by tools/v9k/m2d/mkv9map2.py (m2d), map 2's equates for v9mt.py",
           "; (map 1's layer fields and scenes until map 2's layers and scn_check land)"]
    ov = {f"V9_{k}": v for k, v in lab.items()}
    for ln in (g1 / "v9k.inc").read_text().splitlines():
        m = re.match(r"^(\w+):\s*equ\b", ln)
        if not (m and m.group(1) in ov):
            inc.append(ln)
    inc += [f"{k}: equ {v}" for k, v in ov.items()]
    (g2 / "v9k.inc").write_text("\n".join(inc) + "\n")
    (g2 / "v9k_scenes.inc").write_text("\n".join(scl) + "\n")
    info = {"cells": len(cells2), "shared_cells": shared, "own_cells": len(own), "own_blobs": nblob,
            "own_cell_banks": sum(-(-min(512, len(own) - 512 * i) // 64) for i in range(nblob)),
            "records": len(recs2), "keys": len(keys2), "head_bytes": len(v9h), "head_banks": -(-len(v9h) // BANK),
            "entab": len(ent2), "types": {f"{t:02X}": v for t, v in ety.items()}, "skipped_t10": skipped,
            "robocop_missing": missing, "robo_same_pieces_as_map1": same, "empty_shared": empty,
            "w2_base": w2_base, "m2i2_extra": {"solids": {f"{t:X}": r for t, r in sorted(sol.items())},
                                             "overlays": {f"{t:X}": {f"{pl}/{pn}": v for (pl, pn), v in o.items()}
                                                          for t, o in X2.OVERLAYS.items()},
                                               "records": xrec, "new_cells": x_new, "new_keys": x_keys,
                                               "bases": [sol_base, help_base, mark_base]}, "m2k_ebd_ebf": {"records": len(eb_rec2), "entab": len(eb_recs), "new_cells": eb_new,
                                                "banks": eb_fig}, "m2k_t10_filled": filled, "m2k_rm1": rm1,
            "m2k_runs": {k: lab[k] for k in lab if k.startswith("SW_")}, "m2k_shared_entries": shared_e,
            "bank_fill": [len(b) for b in banks], "m2i_gmaps": gmaps,
            "m2i3_car": {"records": car_rec, "new_cells": car_new, "runs": [[b, e, c] for b, e, c in car_runs]},
            "m2j3_van": {"records": vrec, "new_cells": v_new, "entab": van_base}, "m2k5_top": m2k5_top}
    (g2 / "m2d_map2.json").write_text(json.dumps(info, indent=1))
    print(f"mkv9map2: {len(cells2)} cells ({shared} shown from map 1's, {len(own)} own in {nblob} blobs, "
          f"{info['own_cell_banks']} banks), head {len(v9h)} B ({info['head_banks']} banks), {len(recs2)} records, "
          f"ENTAB {len(ent2)}, RoboCop missing {missing}, same pieces as map 1's {same}, T10 skipped {skipped}; "
          f"(m2k) EBD/EBF {len(eb_recs)} entries, {len(eb_rec2)} records, {eb_new} new cells, banks {eb_fig}; "
          f"T10 filled {filled}; RM1 {rm1}; runs {sw_at - sw0} B; (m2i3) the car: records {car_rec}, {car_new} new cells; "
          f"(fx71) weapon 2's shot: records {sorted(set(w2_at))}, {w2_new} new cells, {w2_over} in old ones' places; "
          f"(m2pf3) the store's swaps {swaps}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
