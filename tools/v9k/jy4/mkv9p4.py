#!/usr/bin/env python3
"""tools/v9k/jy4/mkv9p4.py (jy4, 2026-12-18): map 4's data in the ROM's banks.

Reads build/v9k/game4 (tools/v9k/jy3/mkv9map4.py's files, its head with the MT of tools/v9k/m2d/v9mt.py in it) and places
what map 4's code reads (msx/v9k/v9map4.asm, v9load4.asm, v9r4.asm), each item within one bank:
- V4TA.bin-V4TF.bin: what fits at the ends of six blobs' last banks (TAILS: tools/mkrom.py --blobtail, V4TA-V4TF), so
  that the free banks last for the steps after this one;
- v4a.bin: the low banks after map 4's head (blob V4A: the head and V4A fill banks 4-13, ROOMA's old room, so FAR35 stays
  in bank 14);
- v4b.bin: the rest, in the high room (blob V4B, banks 155 on);
- v9p4.inc: each item's bank (V4_<item>_B) and address at 8000h (V4_<item>_A), map 4's own values of the equates that the
  engine knows by map 1's (P4_<name>: v9k.inc of map 1 is the one the banks are assembled with), the store's groups,
  the scenes' keys;
- v9k4e.inc: v9k4.inc's equates alone, and its tables one by one (T4_<name>.inc), so that a bank takes only those it uses.

Usage: mkv9p4.py GAME4 [--high BANKS]
"""
import hashlib
import json
import re
import sys
from pathlib import Path

BANK = 8192
HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "m2d"))
sys.path.insert(0, str(HERE.parents[2]))
import v9mt  # noqa: E402
import zx0  # noqa: E402

LOW = 10                    # ROOMA's banks (4-13): the head, then V4A
ARA_N = 14336               # the arena's layer A patterns: 28 rows of 32 at 32 B, a half
# the ends of blobs' last banks that nothing else uses: (our name, the blob, the bytes free there in the merged ROM of
# 2026-12-18; tools/mkrom.py checks each again)
# (nf0) V4TD lies at the end of far bank FAR38 now (--fartail; 6,080 bytes free there): M7's bank went to round 5. It is given no
# more than M7's 5,191 here, so that every item of the closed round stays at its place
TAILS = [("V4TA", "M4", 6724), ("V4TB", "S3", 6187), ("V4TC", "M3", 5327), ("V4TD", "FAR38", 5191), ("V4TE", "FILM2", 5149),
         ("V4TF", "RTX", 4993)]


def place(items, nlow):
    """each item into one bin, the ends of the blobs (TAILS) and as few whole banks as hold them all: {name: (place, offset)}
    (place "V4TA" ... or a bank's index), the tails' bytes, the banks'"""
    it = sorted(items, key=lambda t: (-len(t[1]), t[0]))
    for name, data in it:
        assert len(data) <= BANK, f"{name}: {len(data)} B, over a bank"

    def fit(k, free, of):                   # the largest first, the fullest bin that holds it first; back on a dead end
        if k == len(it):
            return True
        seen = set()
        for b in sorted(range(len(free)), key=lambda b: (free[b], b)):
            if free[b] >= len(it[k][1]) and free[b] not in seen:
                seen.add(free[b])
                free[b] -= len(it[k][1])
                of.append(b)
                if sum(free) >= sum(len(d) for _, d in it[k + 1:]) and fit(k + 1, free, of):
                    return True
                of.pop()
                free[b] += len(it[k][1])
        return False
    for n in range(nlow, 99):
        of = []
        if fit(0, [cap for _, _, cap in TAILS] + [BANK] * n, of):
            break
    tails, banks, at = {t: bytearray() for t, _, _ in TAILS}, [bytearray() for _ in range(n)], {}
    for (name, data), b in zip(it, of):
        t = TAILS[b][0] if b < len(TAILS) else b - len(TAILS)
        to = tails[t] if b < len(TAILS) else banks[t]
        at[name] = (t, len(to))
        to += data
    return at, tails, banks


def packed(g4, name, data):
    """data as a ZX0 stream (the window 16 KB), kept in g4/zc for the next run"""
    c = g4 / "zc" / f"{name}_{hashlib.sha1(data).hexdigest()[:16]}.zx0"
    if not c.exists():
        c.parent.mkdir(exist_ok=True)
        for o in c.parent.glob(f"{name}_*.zx0"):
            o.unlink()
        c.write_bytes(zx0.pack(data))
        assert zx0.unpack(c.read_bytes()) == data, name
    return c.read_bytes()


def main(argv):
    g4 = Path(argv[1])
    high = int(argv[argv.index("--high") + 1]) if "--high" in argv else 10
    js = json.loads((g4 / "v9game4.json").read_text())
    E = v9mt.equates(g4 / "v9k.inc", g4 / "v9k_scenes.inc")
    M = v9mt.equates(g4 / "v9k4.inc")
    head = (g4 / "v9h.bin").read_bytes()
    assert head[v9mt.MT_AT:v9mt.MT_AT + 2] == b"MT", "map 4's head has no MT (tools/v9k/m2d/v9mt.py first)"
    nhead = (len(head) + BANK - 1) // BANK

    # what the code takes for granted of jy3's data
    stk = head[E["V9_STK_B"] * BANK:]
    nst = E["V9_NSTORE"]
    assert int.from_bytes(stk[:2], "little") >> 2 < 4096, "the store's first key is map 4's own (v9_mapset sends it)"
    assert (E["V9_KA1"], E["V9_KA2"], E["V9_KB2"], E["V9_KB1"]) == (0, 1104, 1328, 1456), "the store's groups moved"
    assert (E["V9_ST_AROW"], E["V9_ST_BROW"], E["V9_ST_R1"], E["V9_ST_Y1"]) == (28, 18, 68, 448), "the store's rows moved"
    assert nst <= 2960 and 2 * nst <= BANK, "the store's keys"
    assert (E["V9_FC_C0"], E["V9_FC_N"], E["V9_BC_C0"], E["V9_BC_N"]) == (32, 224, 32, 80), "the maps' columns"
    assert (E["V9_NSCN"], E["SC_MID_OFF"], E["SC_BLK_OFF"], E["SC_DIR0"], E["SC_DIRN"]) == (4, 159, 3, 1, 2), "the scenes' form"
    scn = v9mt.scn_bytes(g4 / "v9k_scenes.inc")
    keys = [int.from_bytes(scn[80 * k:80 * k + 2], "little") for k in range(4)]

    def f(name):
        return (g4 / name).read_bytes()
    items, pages = [], []
    for k, p in enumerate(js["cells"]["pages"]):
        items.append((f"CEL{k}", f(p["file"])))
        pages.append(p)
    assert js["cells"]["first_id"] == 4096 and js["cells"]["page_cells"] == 127 and len(pages) == 5, "the own cells' pages"
    for nm, key in (("front4", "FRO"), ("back4", "BAC")):
        ss = js["patterns"][nm]["streams"]
        assert len(ss) == {"FRO": 2, "BAC": 1}[key], f"{nm}: {len(ss)} streams"
        for k, s in enumerate(ss):
            items.append((f"{key}{k}", f(s["file"])))
    fr, ba = js["patterns"]["front4"], js["patterns"]["back4"]
    items += [("FMAP", f("front4map.bin")), ("FTIL", f("front4tile.bin")),
              ("BACK", f("back4tile.bin").ljust(1024, b"\0") + f("back4map.bin"))]
    ara, arb = f("arena4a.bin"), f("arena4b.bin")       # the arena's patterns (step jy7's): a stream a segment, so layer A's
    assert len(ara) == 2 * ARA_N and len(arb) == 8192, "the arena's patterns"       # in two halves
    items += [("ARA0", packed(g4, "ara0", ara[:ARA_N])), ("ARA1", packed(g4, "ara1", ara[ARA_N:])), ("ARB0", f("arena4b_0.zx0"))]
    items += [("ARAN", f("arena4an.bin")), ("ARBN", f("arena4bn.bin"))]
    nlow = LOW - nhead
    at, tails, banks = place(items, nlow)
    nhigh = max(1, len(banks) - nlow)
    assert nhigh <= high, f"map 4's data takes {nhigh} high banks, {high} free"
    blob = [bytes(b) + bytes(BANK - len(b)) for b in banks]
    (g4 / "v4a.bin").write_bytes(b"".join(blob[:nlow]).ljust(nlow * BANK, b"\0"))
    (g4 / "v4b.bin").write_bytes(b"".join(blob[nlow:]) or bytes(BANK))
    for n, _, _ in TAILS:
        (g4 / f"{n}.bin").write_bytes(bytes(tails[n]) or b"\0")
    used = sum(len(d) for _, d in items)

    inc = ["; build/v9k/game4/v9p4.inc: generated by tools/v9k/jy4/mkv9p4.py: map 4's data in the ROM (V4_<item>_B its bank, _A its",
           "; address at 8000h), map 4's values of map 1's names (P4_)"]
    for name, _ in sorted(items):
        k, o = at[name]
        if isinstance(k, str):                              # (in a blob's last bank: tools/mkrom.py gives NAME_BANK, NAME_AT)
            inc += [f"V4_{name}_B: equ {k}_BANK", f"V4_{name}_A: equ {k}_AT+{o}"]
            continue
        blobn, kk = ("V4A", k) if k < nlow else ("V4B", k - nlow)
        inc += [f"V4_{name}_B: equ {blobn}_BANK+{kk}", f"V4_{name}_A: equ {0x8000 + o}"]
    inc += [f"V4_BTIL_A: equ V4_BACK_A          ; back4tile.bin, then back4map.bin 1 KB on",
            f"V4_BMAP_A: equ V4_BACK_A+1024",
            f"V4_FRO0_N: equ {fr['streams'][0]['raw']}", f"V4_FRO1_N: equ {fr['streams'][1]['raw']}",
            f"V4_BAC0_N: equ {ba['streams'][0]['raw']}",
            f"V4_ARA_N: equ {ARA_N}", f"V4_ARB_N: equ {len(arb)}",
            f"V4_SCN1: equ {keys[1]}            ; the scenes' keys (camxw); the arena's is the engine's switch",
            f"V4_SCN2: equ {keys[2]}", f"V4_SCN3: equ {keys[3]}"]
    low = (g4 / "jy3low.inc").read_text().splitlines()      # the HUD's stretches' first cameras, for page 0
    frm = low[low.index("jy3low_from:") + 1].split("dw")[1].split(",")
    inc += [f"JY3LOW_F{k}: equ {int(v)}" for k, v in enumerate(frm)]
    inc += [f"V4_NLOW: equ {next(int(ln.split()[2]) for ln in low if ln.startswith('JY3LOW_N:'))}"]
    inc += [f"P4_{k[3:]}: equ {v}" for k, v in E.items() if k.startswith("V9_") and v >= 0
            and not re.match(r"V9_(RM1|LT|BL_|IL_|BAND|GLYPH|SM|ED|ENV|CZ)", k)]
    (g4 / "v9p4.inc").write_text("\n".join(inc) + "\n")

    # the quick HUD's (msx/v9k/v9hud4q.asm): the blocks' first characters' places in HUDG, from the shared head (map 1's) that
    # msx/v9k/v9hud.asm reads them from; the stretches whose bottom group has a part 1 (a nibble table not all 0)
    e1 = v9mt.equates(g4.parent / "game/v9k.inc")
    h1 = (g4.parent / "game/v9h.bin").read_bytes()
    nb, b0 = h1[e1["V9_BLOCKS"]], e1["V9_BLOCKS"] + 1
    assert nb == e1["V9_NBLK"] == 20, "the HUD's blocks"
    ro = [32 * h1[b0 + 4 * k] + h1[b0 + 4 * k + 1] for k in range(nb)]
    k0 = next(k for k, ln in enumerate(low) if ln.startswith("jy3low_nib:")) + 1
    nib = [[int(v) for v in ln.split("db")[1].split(",")] for ln in low[k0:k0 + 4 * len(frm)]]
    p2 = sum(1 << s for s in range(len(frm)) if any(nib[4 * s + 2] + nib[4 * s + 3]))
    wpb = int(re.search(r"^M4_WPBLK:\s*equ (\d+)", (g4 / "jy3hud.inc").read_text(), re.M).group(1))
    (g4 / "T4_m4_hudq.inc").write_text("; build/v9k/game4/T4_m4_hudq.inc: generated by tools/v9k/jy4/mkv9p4.py, for msx/v9k/v9hud4q.asm\n"
                                       f"M4_LOWP2: equ {p2}\nH4Q_WPB: equ {wpb}\nh4q_ro: db " + ",".join(map(str, ro)) + "\n")

    # v9k4.inc in two: its equates, its tables one by one
    eq, tab, cur, out = [], {}, None, None
    for ln in (g4 / "v9k4.inc").read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9]+):\s*(equ)?(.*)$", ln)
        if m and m.group(2):
            eq.append(ln)
            cur = None
        elif m:
            cur = m.group(1)
            tab[cur] = [ln]
        elif ln.startswith(";") or not ln.strip():
            if cur is None:
                eq.append(ln)
        elif cur:
            tab[cur].append(ln)
    (g4 / "v9k4e.inc").write_text("; build/v9k/game4/v9k4e.inc: generated by tools/v9k/jy4/mkv9p4.py: v9k4.inc's equates alone (its tables: T4_*.inc)\n"
                                  + "\n".join(eq) + "\n")
    for k, v in tab.items():
        (g4 / f"T4_{k}.inc").write_text(f"; build/v9k/game4/T4_{k}.inc: generated by tools/v9k/jy4/mkv9p4.py, from v9k4.inc\n" + "\n".join(v) + "\n")
    for k, src in (("r4_gt0", "M4_GMAP0"), ("r4_gtt", "M4_TMAP")):          # (msx/v9k/v9pic4.asm q4g_0: 16 pens for a byte's two at once)
        m = [int(x) for x in re.findall(r"\d+", " ".join(tab[src]).split("db", 1)[1])]
        assert len(m) == 16, (src, m)
        t = [m[b >> 4] << 4 | m[b & 15] for b in range(256)]
        (g4 / f"T4_{k}.inc").write_text(f"; build/v9k/game4/T4_{k}.inc: generated by tools/v9k/jy4/mkv9p4.py: {src} for a byte's two pens\n{k}:\n"
                                        + "\n".join("        db " + ", ".join(map(str, t[i:i + 16])) for i in range(0, 256, 16)) + "\n")
    tl = ", ".join(f"{n} {len(tails[n])} of {cap} ({bl})" for n, bl, cap in TAILS)
    print(f"mkv9p4: map 4's head {len(head)} B in {nhead} banks, {used} B of data: {len(banks)} banks ({nlow} low, {nhigh} high, "
          f"{len(banks) * BANK - sum(map(len, banks))} B free in them) and the tails {tl}; tables {' '.join(sorted(tab))}")
    (g4 / "v9p4.json").write_text(json.dumps({"head_banks": nhead, "low": nlow, "high": nhigh, "tails": {n: len(b) for n, b in tails.items()},
                                              "items": {n: [at[n][0], at[n][1], len(d)] for n, d in items}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
