#!/usr/bin/env python3
"""tools/v9k/m2i/m2i_objchk.py (m2i, 2026-12-13): each drawn character's palette and hit flash on a V9990 dump against
the game's state and MAME's record of the same object. Used by tools/v9k/m2k/m2k_caps.py when the dump folder holds
m2i_pics.txt (tools/v9k/m2i/m2i_obj.tcl).

- The shown picture: the m2i_pics.txt record whose sprite table equals the dump's (VRAM 3FE00h) entry for entry from
  hud_n on (the attribute's bit 5 left out: sat_close sets it), among the records within 8 ticks of the dump's.
- Each object of it (an enemy slot's, os_one): its entries found by content in the dump's table (y, pattern, x and the
  attribute but bit 5), its pixels by v9990screen's rules (m2k_caps.sprite_tags): the count by bank, and the count
  that shows palette 15's greens (bank 2's entries 7, 8 and 12, m2f's fit: penmap[15]).
- MAME: the drawn object of the same type nearest its place in the run's raw.txt at the picture's tick T, T - 1 or
  T + 1, and the palettes of the MXC06 entries the run's v9k_sprites.txt gives it (tools/v9k/m2i/m2i_flash.py's
  rule: the nearest anchor, |dx|, |dy| < 112). The MAME verdicts only for the same object (|dx| + |dy| <= SAME): a
  course drifts from the MAME run as it goes (its walk is the run's, its fights are not tick for tick).
Verdicts by object:
- "flash": the game flashes it (en_flash != 0, a type MAME draws in palette 15 when hit) and all its pixels are the
  greens, or it does not (a flashing $01 or $1E, or a type of GREEN_TYPES not flashing) and none of them is a green;
- "mame_flash": MAME's record flashes it (+$2B after the tick or the tick before: obj_draw $7BBC draws every cell in
  palette 15 then) as the dump shows it, all greens or none;
- "mame_banks_ok": the banks its pixels show are among the banks of MAME's cells' palettes (fit.npz bank_of; 15: 2);
- "mame_pal": en_pal is MAME's +$13.
"""
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m2i_flash as MF  # noqa: E402

GREENS = {7, 8, 12}
SAME = 16                                                   # |dx| + |dy| to MAME's object: the same object
GREEN_TYPES = {0x03, 0x05, 0x09, 0x0C, 0x11, 0x1D, 0x2B}    # MAME m2n/m2q: palette 15 while +$2B (not $01, $1E)


def load_pics(path):
    pics = []
    for ln in Path(path).read_text().splitlines():
        w = ln.split()
        if not w or w[0] != "pic":
            continue
        f = {w[i]: w[i + 1] for i in range(0, 10, 2)}
        sat = bytes.fromhex(f["sat"])
        objs = []
        for o in w[w.index("objs") + 1:]:
            p = o.split(":")
            ent = bytes.fromhex(p[10]) if len(p) > 10 and p[10] else b""
            objs.append({"type": int(p[0], 16), "flash": int(p[1]), "pal": int(p[2]), "b": int(p[3]), "c": int(p[4]),
                         "g": int(p[5]), "x": MF.s16(int(p[6])), "y": MF.s16(int(p[7])), "s0": int(p[8]),
                         "s1": int(p[9]), "ent": [ent[i:i + 4] for i in range(0, len(ent), 4)]})
        pics.append({"pic": int(f["pic"]), "n": int(f["n"]), "hud": int(f["hud"]), "nsat": int(f["nsat"]),
                     "sat": sat, "objs": objs})
    return pics


class Mame:
    def __init__(self, run):
        self.objs, self.spr = {}, {}
        for line in open(Path(run) / "raw.txt"):
            if line.startswith("T "):
                self.objs[int(line.split()[1])] = MF.objs_of(line)
        for line in open(Path(run) / "v9k_sprites.txt"):
            if line.startswith("T "):
                f = line.split()
                self.spr[int(f[1])] = (int(f[2]), int(f[3]), f[4:])

    def pals(self, t):
        """slot -> Counter of the palettes of its MXC06 cells at tick t."""
        cx, cy, ents = self.spr.get(t, (0, 0, []))
        out = collections.defaultdict(collections.Counter)
        os_ = self.objs.get(t, [])
        for e in ents:
            w0, w2, codes = e.split(":")
            w0, w2 = int(w0, 16), int(w2, 16)
            sx, sy, pal = w2 & 0x1FF, w0 & 0x1FF, w2 >> 12
            best = None
            for o in os_:
                ax, ay = (cx + 0xFF - o["x"]) & 0x1FF, (cy + 0xFF - o["y"]) & 0x1FF
                dx, dy = (sx - ax + 256) % 512 - 256, (sy - ay + 256) % 512 - 256
                if abs(dx) < 112 and abs(dy) < 112 and (best is None or abs(dx) + abs(dy) < best[0]):
                    best = (abs(dx) + abs(dy), o["slot"])
            if best:
                out[best[1]][pal] += len(codes.split(","))
        return out

    def find(self, t, typ, x, y):
        """The drawn object of type typ nearest (x, y) at ticks t - 1, t, t + 1 (MAME's objects with no MXC06 cell
        left out: the arcade's hidden and waiting ones), with its tick and its cells' palettes."""
        best = None
        for tt in (t - 1, t, t + 1):
            ps = self.pals(tt)
            for o in self.objs.get(tt, []):
                if o["type"] == typ and ps.get(o["slot"]):
                    k = abs(o["x"] - x) + abs(o["y"] - y)
                    if best is None or k < best[0]:
                        best = (k, tt, o, ps[o["slot"]])
        return (None, None, None) if best is None else best[1:]


    def flash(self, t, o):
        """MAME's record: the object's +$2B after tick t or after t - 1 (its cells palette 15 in lists t and t + 1)."""
        if o["flash"]:
            return True
        prev = [q for q in self.objs.get(t - 1, []) if q["slot"] == o["slot"] and q["type"] == o["type"]]
        return bool(prev and prev[0]["flash"])


def drawn_green(o):
    """The renderer's choice for an object of a picture: a remap type's green copies (G_ON), or pv 2's records."""
    return bool(o["g"]) or (o["type"] in (0x05, 0x0C, 0x2B) and o["b"] == 2 * o["c"] and o["c"] > 0)


def course_flash(pics, mame, tol=3):
    """Every picture of the course: the renderer's choice against the game's flash state, and the flashes (a run of
    pictures with en_flash) against MAME's (+$2B set: the same type within SAME 24 of its place, within tol ticks of
    the picture's tick less 1, the pictures' lag behind the run's records)."""
    bad, ev, last = [], [], {}
    for p in pics:
        cur = {}
        for o in p["objs"]:
            if o["type"] not in GREEN_TYPES:
                continue
            want = bool(o["flash"])
            if drawn_green(o) != want:
                bad.append((p["n"], f"{o['type']:02X}", o["x"], o["y"], o["flash"], o["b"], o["c"], o["g"]))
            k = (o["type"], o["x"] // 32, o["y"] // 32)
            cur[k] = want
            if want and not any(v for (t, x, y), v in last.items() if t == o["type"] and abs(x - k[1]) <= 1
                                and abs(y - k[2]) <= 1):
                ev.append((p["n"], o["type"], o["x"], o["y"]))
        last = cur
    mev = []
    for t in sorted(mame.objs):
        for o in mame.objs[t]:
            if o["type"] in GREEN_TYPES and o["flash"]:
                prev = [q for q in mame.objs.get(t - 1, []) if q["slot"] == o["slot"]]
                if not (prev and prev[0]["flash"]):
                    mev.append((t, o["type"], o["x"], o["y"]))
    matched, lone = 0, []
    for n, typ, x, y in ev:
        if any(typ == t2 and abs(n - 1 - t) <= tol and abs(x - x2) + abs(y - y2) <= 24 for t, t2, x2, y2 in mev):
            matched += 1
        else:
            lone.append((n, f"{typ:02X}", x, y))
    seen = {(p["n"], o["type"], o["x"] // 32, o["y"] // 32) for p in pics for o in p["objs"]}
    m_in = [e for e in mev if any((e[0] + 1 + dt, e[1], e[2] // 32 + i, e[3] // 32 + j) in seen
                                  for dt in (-1, 0, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))]
    m_lone = [(t, f"{typ:02X}", x, y) for t, typ, x, y in m_in
              if not any(typ == t2 and abs(n - 1 - t) <= tol and abs(x - x2) + abs(y - y2) <= 24 for n, t2, x2, y2 in ev)]
    return {"pictures": len(pics), "choices_bad": len(bad), "choices_bad_first": bad[:10], "flashes": len(ev),
            "flashes_matched_in_mame": matched, "flashes_not_in_mame": lone[:20],
            "mame_flashes_of_objects_shown": len(m_in), "mame_flashes_not_shown_as_flash": m_lone[:20]}


def shown(d, pics, n, hud_n):
    tab = [bytes(d.v(0x3FE00 + 4 * s + k) for k in range(4)) for s in range(125)]

    def same(a, b):
        return a[:3] == b[:3] and (a[3] & 0xDF) == (b[3] & 0xDF)
    for p in reversed([p for p in pics if abs(p["n"] - n) <= 8]):
        ent = [p["sat"][i:i + 4] for i in range(0, len(p["sat"]), 4)]
        if all(same(ent[s], tab[s]) for s in range(hud_n, len(ent))):
            return p, tab
    return None, tab


def check(d, tags, hud_n, pics, n, mame, bank_of):
    p, tab = shown(d, pics, n, hud_n)
    if p is None:
        return {"picture": None}
    by_sn = collections.defaultdict(collections.Counter)
    for (_, _), (sn, idx) in tags.items():
        by_sn[sn][(idx // 16, idx % 16)] += 1
    res = []
    for o in p["objs"]:
        sns = [s for s in range(hud_n, p["nsat"]) if any(e[:3] == tab[s][:3] and (e[3] & 0xDF) == (tab[s][3] & 0xDF)
                                                         for e in o["ent"])]
        px = collections.Counter()
        for s in sns:
            px.update(by_sn[s])
        tot = sum(px.values())
        green = sum(v for (b, e), v in px.items() if b == 2 and e in GREENS)
        banks = sorted({b for (b, _), v in px.items()})
        r = {"type": f"{o['type']:02X}", "x": o["x"], "y": o["y"], "en_flash": o["flash"], "en_pal": o["pal"],
             "pv_b": o["b"], "g_on": o["g"], "entries": len(o["ent"]), "shown": len(sns), "pixels": tot,
             "green": green, "banks": banks}
        want = bool(o["flash"]) and o["type"] in GREEN_TYPES
        if tot and (want or o["flash"] or o["type"] in GREEN_TYPES):
            r["flash"] = (green == tot) if want else green == 0
        tt, mo, mp = mame.find(p["n"], o["type"], o["x"], o["y"])
        if mo is not None:
            mb = sorted({2 if q == 15 else int(bank_of[q]) for q in mp})
            r.update({"mame_tick": tt, "mame_dxy": abs(mo["x"] - o["x"]) + abs(mo["y"] - o["y"]),
                      "mame_pals": dict(sorted(mp.items())), "mame_pal13": mo["pal"], "mame_2b": mo["flash"],
                      "mame_banks": mb})
            if r["mame_dxy"] <= SAME:                   # the same object (farther: the course has drifted from the run)
                if tot:
                    mfl = o["type"] in GREEN_TYPES and mame.flash(tt, mo)
                    r["mame_flash"] = mfl == (green == tot)
                    r["mame_banks_ok"] = set(banks) <= set(mb) | {-1}
                r["mame_pal"] = mo["pal"] == o["pal"]
        res.append(r)
    return {"picture": p["pic"], "picture_tick": p["n"], "objects": res}


def summary(results):
    """Per type: objects checked, and those failing each verdict."""
    s = collections.defaultdict(collections.Counter)
    for name, rr in results.items():
        for r in rr.get("objects", []):
            k = s[r["type"]]
            k["seen"] += 1
            for v in ("flash", "mame_flash", "mame_banks_ok", "mame_pal"):
                if v in r:
                    k[v + "_checked"] += 1
                    if not r[v]:
                        k[v + "_bad"] += 1
            if r["en_flash"]:
                k["flashing"] += 1
    return {t: dict(v) for t, v in sorted(s.items())}
