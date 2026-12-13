#!/usr/bin/env python3
"""tools/v9k/m2d/m2d_sites.py (m2d, 2026-12-13): the map sites' check on a built ROM.

For each map with a set (1, and 2 when the ROM holds it): v9_mapset's values for page 0's sites (msx/v9k/v9rset.asm
mp_patch: the head's MT, from MTO_SITE, by mp_desc's kinds) against the operands the renderer was assembled with
(FAR31's image, copied into page 0). Map 1's must be equal at every site: then v9_mapset leaves map 1's code as it was.
Map 2's differences are listed.

Usage: m2d_sites.py PRE  (PRE.rom, PRE.labels' rom equates via build/rom/rom.inc, PRE.far30.labels, PRE.far31.labels)
Prints a verdict line; exit 1 when map 1's values differ anywhere.
"""
import re
import sys
from pathlib import Path

BANK = 8192


def labels(p):
    d = {}
    for ln in Path(p).read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9]+):\s*equ\s+(\S+)", ln)
        if m:
            v = m.group(2)
            try:
                d[m.group(1)] = int(v[1:], 16) if v.startswith("$") else int(v[:-1], 16) if v.endswith("h") else int(v)
            except ValueError:
                pass
    return d


def main(argv):
    pre = Path(argv[1])
    rom = pre.with_suffix(".rom").read_bytes()
    inc = labels(pre.parent / "rom.inc")
    l30, l31 = labels(str(pre) + ".far30.labels"), labels(str(pre) + ".far31.labels")
    mt = labels(pre.parent / "v9mt.inc")
    n = mt["MP_N"]
    f31 = rom[inc["FAR31_BANK"] * BANK:(inc["FAR31_BANK"] + 1) * BANK]
    page0 = lambda a: f31[a - 0x100]                                    # noqa: E731
    tab = l31["mp_sites"]
    sites = [page0(tab + 2 * i) | page0(tab + 2 * i + 1) << 8 for i in range(n + 1)]
    d0 = l31["mp_desc"]                             # (m2k2) mp_desc: page 0's copy (MPD_TAB), no longer FAR30's
    desc = [(page0(d0 + 2 * i), page0(d0 + 2 * i + 1)) for i in range(n)]
    names = {v: k for k, v in l31.items() if k.startswith("mp_") and k != "mp_sites"}
    maps = [(1, inc["V9H_BANK"], inc["V9P_BANK"])]
    if "V9C5_BANK" in inc:                          # (map 2: its patterns are map 1's until V9P2 lands)
        maps.append((2, inc["V9H2_BANK"], inc.get("V9P2_BANK", inc["V9P_BANK"])))
    bad = 0
    for m, hb, pb in maps:
        h = rom[hb * BANK + mt["MT_AT"]:hb * BANK + mt["MT_AT"] + mt["MT_LEN"]]
        assert h[:2] == b"MT" and h[2] == m, f"map {m}: no MT at its head's bank {hb}"
        diff = []
        for i, (off, kind) in enumerate(desc):
            a = sites[i]
            got = page0(a + 0) | (page0(a + 1) << 8 if kind == 3 else 0)
            v = h[off] | (h[off + 1] << 8 if kind == 3 else 0)
            v = (v + (hb if kind == 1 else pb if kind == 2 else 0)) & (0xFFFF if kind == 3 else 0xFF)
            if v != got:
                diff.append(f"{names.get(a - 1, hex(a))} {got:#x}->{v:#x}")
        if m == 1:
            bad = len(diff)
        print(f"m2d_sites: map {m}: {n} sites, {len(diff)} differ from the assembled operands" + (f": {', '.join(diff)}" if diff else ""))
    print(f"m2d_sites: scn_tab at {sites[n]:04X}h; verdict {'map 1 unchanged' if not bad else 'MAP 1 DIFFERS'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
