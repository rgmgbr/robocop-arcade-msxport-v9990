#!/usr/bin/env python3
"""tools/v9k/m2k2/zcost.py (m2k2, 2026-12-13): map 1's zero cost, byte by byte, against a reference ROM.

Usage: zcost.py REF_PRE NEW_PRE  (each PRE: PRE.rom, PRE.far30/31/33.labels; build/rom/rom.inc beside it)
Lists every 8 KB bank that differs, and in the renderer's code banks (FAR30, FAR31 = page 0's image from 0100h, FAR33)
every run of differing bytes with the nearest label before it (the new build's) and its class:
  site      an operand of a map site (mp_*): v9_mapset writes it; map 1's MT value is checked by tools/v9k/m2d/m2d_sites.py
  map2      page 0 from M2JT up (map 2's code and the tables past map 1's code end)
  setup     FAR30's mp_patch/v9_mapset table operands and mp_desc's old room; (jy2) mp_set's first 3 bytes, the choice of a
            map's set (a round's start, the restart and the set's load call it, never a picture): map 4's is the third
  m2k3      (m2k3) FAR33 from d3_m2k3 (msx/v9k/v9ram.inc): map 2's bottom HUD group, called only from map 2's page 0
  vmap      (m2e) the V9990 edition's code of the vertical maps only, in the fixed code (bank 0: msx/isr.asm ivv1, iv_fh)
            and FAR2 (msx/isrfar.asm xic_r8's vertical path, msx/vscroll_far.asm cya3's jump): behind st_flags bit 0,
            which map 1 never sets; tools/v9k/m2e/m2e_probe.tcl m2e_vmap_on counts their runs on map 1's courses (0)
  other     anything else (map 1's code would differ: must be 0)
Prints one verdict line: "zcost: map 1 code differs at N bytes outside sites" (N must be 0)."""
import re
import sys
from pathlib import Path

BANK = 8192


def labels(p):
    d = {}
    for ln in Path(p).read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9]+):\s*equ\s+(\$[0-9A-Fa-f]+|[0-9][0-9A-Fa-f]*h|[0-9]+)\b", ln)
        if m:
            v = m.group(2)
            d[m.group(1)] = int(v[1:], 16) if v[0] == "$" else int(v[:-1], 16) if v[-1] in "hH" else int(v)
    return d


def near(lab, a, lo, hi):
    best = None
    for n, v in lab.items():
        if lo <= v <= a and (best is None or v > best[1] or (v == best[1] and n < best[0])):
            best = (n, v)
    return f"{best[0]}+{a - best[1]:X}h" if best else "?"


def runs(a, b):
    out, s = [], None
    for i in range(min(len(a), len(b))):
        if a[i] != b[i] and s is None:
            s = i
        if a[i] == b[i] and s is not None:
            out.append((s, i))
            s = None
    if s is not None:
        out.append((s, len(a)))
    return out


def main(argv):
    ref, new = Path(argv[1]), Path(argv[2])
    ra, rb = ref.with_suffix(".rom").read_bytes(), new.with_suffix(".rom").read_bytes()
    inc = labels(new.parent / "rom.inc")
    bank_of = {}
    for n, v in inc.items():
        if n.endswith("_BANK"):
            bank_of.setdefault(v, []).append(n[:-5])
    diff_banks = [k for k in range(len(ra) // BANK) if ra[k * BANK:(k + 1) * BANK] != rb[k * BANK:(k + 1) * BANK]]
    print("banks that differ:", ", ".join(f"{k}({'/'.join(bank_of.get(k, ['-']))})" for k in diff_banks))
    other = 0
    for far, base in (("far30", 0xA000), ("far31", 0x0100), ("far33", 0xA000)):
        bk = inc[far.upper() + "_BANK"]
        la, lb = labels(str(ref) + f".{far}.labels"), labels(str(new) + f".{far}.labels")
        A, B = ra[bk * BANK:(bk + 1) * BANK], rb[bk * BANK:(bk + 1) * BANK]
        lo, hi = base, base + BANK
        own = {n: v for n, v in lb.items() if lo <= v < hi}
        sites = {v + 1: n for n, v in lb.items() if n.startswith("mp_") and lo <= v < hi}
        cls_n = {}
        for s, e in runs(A, B):
            a0, a1 = base + s, base + e
            if far == "far31" and a0 >= lb.get("M2JT", 0x15B0):
                c = "map2"
            elif far == "far33" and a0 >= lb.get("d3_m2k3", 0xB800):
                c = "m2k3"              # (m2k3) FAR33's part past the drawers' room: map 2's page-0 code calls it only
            elif any(a0 >= x and a1 <= x + 2 for x in sites):
                c = "site " + sites[max(x for x in sites if x <= a0)]
            elif far == "far30" and (lb.get("mp_patch", -1) <= a0 < lb.get("mp_patch", -1) + 12 or
                                     lb.get("v9_mapset", -1) <= a0 < lb.get("mp_unz", 0x10000) or
                                     lb.get("mp_set", -9) <= a0 and a1 <= lb.get("mp_set", -9) + 3 or
                                     lb.get("mpp4", -1) < a0 < lb.get("v9s_stop", -1)):
                c = "setup"
            else:
                c = "other"
                other += e - s
            cls_n[c.split()[0]] = cls_n.get(c.split()[0], 0) + e - s
            print(f"  {far} {a0:04X}h-{a1 - 1:04X}h ({e - s} B) {near(own, a0, lo, hi)}: {c}; "
                  f"{A[s:e][:8].hex()} -> {B[s:e][:8].hex()}")
        print(f" {far}: bytes that differ by class {cls_n}")
    # (m2e) the fixed code (bank 0, at 4000h) and FAR2 (at A000h): only m2e's vertical-map places may differ
    # (jy5) st_tab + 41h: map 4's type bank in the maps' table (msx/far40.asm), read on map 4 alone; cs_n1 + 0Eh: CAD_B4, its
    # boss fight's most ticks a picture (msx/far2.asm x_cad_set), behind the test for map 4
    VMAP = {"ivv1": (0, 3), "iv_fh": (0, 2), "xic_r8": (0x0C, 0x12), "cya3": (4, 6), "st_tab": (0x41, 0x42), "cs_n1": (0x0E, 0x0F)}
    for far, bk, base, lab in (("code", 0, 0x4000, ".labels"), ("far2", inc["FAR2_BANK"], 0xA000, ".far2.labels")):
        lb = labels(str(new) + lab)
        A, B = ra[bk * BANK:(bk + 1) * BANK], rb[bk * BANK:(bk + 1) * BANK]
        own = {n: v for n, v in lb.items() if base <= v < base + BANK}
        cls_n = {}
        for s, e in runs(A, B):
            a0, a1 = base + s, base + e
            c = "other"
            for n, (o0, o1) in VMAP.items():
                if n in own and own[n] + o0 <= a0 and a1 <= own[n] + o1:
                    c = "vmap " + n
            if c == "other":
                other += e - s
            cls_n[c.split()[0]] = cls_n.get(c.split()[0], 0) + e - s
            print(f"  {far} {a0:04X}h-{a1 - 1:04X}h ({e - s} B) {near(own, a0, base, base + BANK)}: {c}; "
                  f"{A[s:e][:8].hex()} -> {B[s:e][:8].hex()}")
        print(f" {far}: bytes that differ by class {cls_n}")
    print(f"zcost: map 1 code differs at {other} bytes outside sites, map 2's page 0, the set-up's tables and vmap")
    return 1 if other else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
