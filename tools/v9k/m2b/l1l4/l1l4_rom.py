#!/usr/bin/env python3
"""Step m2b, part l1l4: the ROM banks designs L1 and L4 take for map 2's layers (raw, and packed with tools/zx0.py).

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/l1l4/l1l4_rom.py      (after l1l4_layers.py, l1l4_bands.py)

The layout is map 1's V9P (build/archive/m2p/rom.md (b)): the patterns as a VRAM image, 32 bytes a pattern (8 x 8 at 4
bits, the left pixel in the high nibble), rows of 32 patterns, 1 KiB a row; the name-table columns of 64 entries (map
2's 64 x 64 ring holds its 512 lines), 2 bytes an entry (the pattern number, low byte first), 128 bytes a column; banks
of 8 KiB. Layer A's columns are also given as the prop columns only (the others are empty).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l1l4common as L  # noqa: E402

A, V = L.A, L.V
sys.path.insert(0, str(L.ROOT / "tools"))
import zx0  # noqa: E402

X0, Y0 = 256, 256
H, W = 512, 1280
BANK = 8192


def patterns(idx, keep):
    """Unique 8 x 8 patterns of an index image over the cells where keep is true (pattern 0 = empty, first), and the
    (64 x 160) name grid [world row 8r, world column 8c] -> pattern number."""
    cells = idx.reshape(H // 8, 8, W // 8, 8).transpose(0, 2, 1, 3)        # (64, 160, 8, 8)
    pats = {bytes(64): 0}
    names = np.zeros((H // 8, W // 8), np.int64)
    for r in range(H // 8):
        for c in range(W // 8):
            if not keep[r, c]:
                continue
            b = cells[r, c].astype(np.uint8).tobytes()
            if b not in pats:
                pats[b] = len(pats)
            names[r, c] = pats[b]
    return [np.frombuffer(b, np.uint8).reshape(8, 8) for b in pats], names


def vram_rows(pats):
    """The patterns as VRAM rows: pattern n at row n // 32, line y: 128 * y + 4 * (n % 32), 4 bytes a line."""
    n = len(pats)
    rows = (n + 31) // 32
    out = bytearray(rows * 1024)
    for i, p in enumerate(pats):
        base = (i // 32) * 1024 + (i % 32) * 4
        for y in range(8):
            for k in range(4):
                out[base + 128 * y + k] = (int(p[y, 2 * k]) << 4) | int(p[y, 2 * k + 1])
    return bytes(out)


def columns(names, cols=None):
    """64 entries a column (world rows 0-63 of the column), 2 bytes each, low byte first."""
    cs = range(names.shape[1]) if cols is None else cols
    out = bytearray()
    for c in cs:
        for r in range(64):
            v = int(names[r, c])
            out += bytes((v & 0xFF, v >> 8))
    return bytes(out)


def banks(n):
    return (n + BANK - 1) // BANK


def packed(data):
    return len(zx0.pack(data))


def main():
    L.progress("rom: start")
    world = A.load_world()
    Ld = np.load(L.OUT / "layers.npz")
    L4 = np.load(L.OUT / "layers_L4.npz")
    lj = json.load(open(L.OUT / "layers.json"))
    seen = world["seen"]
    keep_seen = seen.reshape(H // 8, 8, W // 8, 8).any((1, 3))
    # layer B (both designs): the scenery's base indices with the car's (entries 11-14 swapped on its lines)
    bank0 = Ld["bank0"].astype(np.int64)
    carbank = bank0.copy()
    sw = lj["car"]["L1_in_B_swap"]
    for e, c in zip(sw["entries"], sw["colours5"]):
        carbank[e] = c
    idx0 = world["idx"].astype(np.int64).copy()
    car_m = Ld["car_mask"]
    u, inv = np.unique(Ld["car_rgb"][car_m], axis=0, return_inverse=True)
    idx0[car_m] = V.nearest(u, carbank)[inv.reshape(-1)]
    pb_pats, pb_names = patterns(idx0, keep_seen)
    # the light's three phases (2 x 2 patterns each, written by names: K3p's way)
    light_pats = 0
    for ph, pm in zip(Ld["light_img"], Ld["light_mask"]):
        li = np.zeros((16, 16), np.int64)
        uu, iv = np.unique(ph[pm], axis=0, return_inverse=True)
        li[pm] = V.nearest(uu, carbank)[iv.reshape(-1)]
        light_pats += len({li[a:a + 8, b:b + 8].tobytes() for a in (0, 8) for b in (0, 8)})
    res = {"layer_B": {"patterns": len(pb_pats) + light_pats, "light_phase_patterns": light_pats}}
    bB = vram_rows(pb_pats + [np.zeros((8, 8), np.uint8)] * light_pats)
    cB = columns(pb_names)
    res["layer_B"].update({"pattern_bytes": len(bB), "pattern_banks": banks(len(bB)), "pattern_zx0": packed(bB),
                           "column_bytes": len(cB), "column_banks": banks(len(cB)), "column_zx0": packed(cB)})
    res["layer_B"]["pattern_zx0_banks"] = banks(res["layer_B"]["pattern_zx0"])
    res["layer_B"]["column_zx0_banks"] = banks(res["layer_B"]["column_zx0"])
    # layer A: L1 (the props, 15 entries) and L4 (k = 8: the props and the moved cells)
    prop_m = Ld["prop_mask"]
    for dn, b1key, extra in (("L1", "bank1_k15", None), ("L4", "bank1_k8", "moved_k8")):
        b1 = np.array(L4[b1key], np.int64)
        k = 15 if dn == "L1" else 8
        i1 = np.zeros((H, W), np.int64)
        uu, iv = np.unique(Ld["prop_rgb"][prop_m], axis=0, return_inverse=True)
        i1[prop_m] = V.nearest(uu, b1[1:1 + k])[iv.reshape(-1)] + 1
        keep = prop_m.reshape(H // 8, 8, W // 8, 8).any((1, 3))
        if extra:
            show1, show4 = Ld["show1"].astype(np.int64), L4["show4_k8"].astype(np.int64)
            mvc = L4[extra]
            mv = np.repeat(np.repeat(mvc, 8, 0), 8, 1)
            apix = mv & (show4 != show1).any(-1)
            match = (show4[apix][:, None, :] == b1[None, 1:, :]).all(-1)
            i1[apix] = match.argmax(1) + 1
            keep = keep | mvc
        pa, na = patterns(i1, keep)
        bA = vram_rows(pa)
        cA = columns(na)
        used_cols = [c for c in range(W // 8) if na[:, c].any()]
        cAs = columns(na, used_cols)
        res[f"layer_A_{dn}"] = {"patterns": len(pa), "cells": int(keep.sum()), "pattern_bytes": len(bA),
                                "pattern_banks": banks(len(bA)), "pattern_zx0": packed(bA),
                                "column_bytes": len(cA), "column_banks": banks(len(cA)), "column_zx0": packed(cA),
                                "used_columns": len(used_cols), "used_column_bytes": len(cAs),
                                "used_column_banks": banks(len(cAs)), "names_nonzero": int((na > 0).sum())}
        res[f"layer_A_{dn}"]["pattern_zx0_banks"] = banks(res[f"layer_A_{dn}"]["pattern_zx0"])
        res[f"layer_A_{dn}"]["column_zx0_banks"] = banks(res[f"layer_A_{dn}"]["column_zx0"])
        tot_raw = res["layer_B"]["pattern_banks"] + res["layer_B"]["column_banks"] + \
            res[f"layer_A_{dn}"]["pattern_banks"] + res[f"layer_A_{dn}"]["used_column_banks"]
        tot_zx0 = banks(res["layer_B"]["pattern_zx0"] + res["layer_B"]["column_zx0"] +
                        res[f"layer_A_{dn}"]["pattern_zx0"] + res[f"layer_A_{dn}"]["column_zx0"])
        res[f"total_{dn}"] = {"raw_banks": tot_raw, "zx0_banks_one_blob": tot_zx0,
                              "raw_bytes": len(bB) + len(cB) + len(bA) + len(cAs),
                              "zx0_bytes": res["layer_B"]["pattern_zx0"] + res["layer_B"]["column_zx0"] +
                              res[f"layer_A_{dn}"]["pattern_zx0"] + res[f"layer_A_{dn}"]["column_zx0"]}
    json.dump(res, open(L.OUT / "rom.json", "w"), indent=1)
    L.progress("rom: done")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
