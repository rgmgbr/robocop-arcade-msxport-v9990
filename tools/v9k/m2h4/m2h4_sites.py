#!/usr/bin/env python3
"""tools/v9k/m2h4/m2h4_sites.py (m2h4, 2026-12-13): the sites whose runs tools/v9k/m2h/m2h_cov.tcl counts: m2h3's
(tools/v9k/m2h3/m2h3_sites.py: m2h's, m2h2's and m2h3's) and m2h4's, from a build's labels:
- FAR6's tail (kind 2, bank FAR6): m4_tk, m4_w1on, m4_sbx, m4_brk, m4_bfl, m4_pc;
- page 1 (kind 1): W1_GO (5800h on: w1_img's copy in the turbo R's RAM copy of page 1, msx/far6.asm) and robo_sprites
  (57E7h: that room's routine, never run in the V9990 edition: msx/frame.asm's picture returns before its call).
A build without m2h4's labels (the baseline) gets m2h3's sites only.
Usage: m2h4_sites.py PRE OUT.tcl   (PRE: the build's prefix; its PRE.labels, PRE.far6.labels and its folder's rom.inc)"""
import importlib.util
import re
import sys
from pathlib import Path


def main(pre, out):
    p = Path(__file__).resolve().parent.parent / "m2h3" / "m2h3_sites.py"
    spec = importlib.util.spec_from_file_location("m2h3_sites", p)
    m3 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m3)
    m3.main(pre, out)
    f, s6 = m3.labels(pre + ".labels"), m3.labels(pre + ".far6.labels")
    b6 = None
    for ln in (Path(pre).parent / "rom.inc").read_text().splitlines():
        m = re.match(r"^FAR6_BANK:?\s+equ\s+(\d+)\s*$", ln)
        if m:
            b6 = int(m.group(1))
    add = []
    for n in ("m4_tk", "m4_w1on", "m4_sbx", "m4_brk", "m4_bfl", "m4_pc"):
        if n in s6:
            add.append((n, s6[n], 2, b6))
    if "W1_GO" in s6:
        add.append(("W1_GO", s6["W1_GO"], 1, 0))
    add.append(("robo_spr", f["robo_sprites"], 1, 0))
    body = "".join(f" {n} 0x{a:04X} {k} {b}" for n, a, k, b in add)
    with open(out, "a") as fo:
        fo.write(f"# m2h4's\nappend ::m2h_cp {{{body}}}\n")
    print(f"+{len(add)} m2h4 sites -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
