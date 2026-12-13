#!/usr/bin/env python3
"""tools/v9k/m2h3/m2h3_sites.py (m2h3, 2026-12-13; from m2h2's m2h2_sites.py): the sites whose runs tools/v9k/m2h/m2h_cov.tcl counts, from a build's
labels: m2h's 22 (its hooks, tails and RAMX entries, named as m2h_cov.tcl names them), m2h2's 6 and m2h3's 10 (its five
hooks in FAR6 and their five entries in FAR6's tail), at that build's
addresses (m2h2 moved RAMX's code: m2h_cov.tcl's table is m2h's build's).
Usage: m2h3_sites.py PRE OUT.tcl   (PRE: the build's prefix, PRE.labels, PRE.far6/.far7/.far8/.ramx.labels, PRE's rom.inc)
OUT.tcl: `set ::m2h_cp {NAME PC KIND BANK ...}` (kind 1 the cartridge's page 1, 2 page 2 with bank BANK at A000h,
3 RAM), to source after m2h_cov.tcl. On map 1's courses every count must be 0."""
import re
import sys
from pathlib import Path


def labels(p):
    d = {}
    for ln in Path(p).read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9]+):\s*equ\s+\$([0-9A-Fa-f]+)", ln)
        if m:
            d[m.group(1)] = int(m.group(2), 16)
    return d


def main(pre, out):
    lab = {u: labels(pre + u + ".labels") for u in ("", ".far6", ".far7", ".far8", ".ramx")}
    inc = {}
    for ln in (Path(pre).parent / "rom.inc").read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9]+):?\s+equ\s+(\d+)\s*$", ln)
        if m:
            inc[m.group(1)] = int(m.group(2))
    b6, b7, b8 = inc["FAR6_BANK"], inc["FAR7_BANK"], inc["FAR8_BANK"]
    f, r, s6, s7, s8 = lab[""], lab[".ramx"], lab[".far6"], lab[".far7"], lab[".far8"]
    sites = [
        ("eux_h", f["eux1"] - 9, 1, 0), ("xst_h", f["xs_t1"] - 4, 1, 0), ("xs_psp", f["xs_psp"], 1, 0),
        ("xs_step", f["xs_step"], 1, 0),
        ("outm32", r["x_outm32"], 3, 0), ("xs_loop2", r["x_xs_loop2"], 3, 0), ("xs_turn2", r["x_xs_turn2"], 3, 0),
        ("tk_now", r["x_tk_now"], 3, 0), ("h_step", r["x_h_step"], 3, 0),
        ("tyq_h4", s6["tyq1"] - 5, 2, b6), ("tyq_h3", s6["tyq1"], 2, b6), ("tkt_h1", s6["tk_tick"], 2, b6),
        ("tkt_h2", s6["tkt7"] - 12, 2, b6),
        ("hq_put", s6["hq_put"], 2, b6), ("tyq_m2", s6["tyq_m2"], 2, b6), ("tqm_mv", s6["tqm_mv"], 2, b6),
        ("tk_first", s6["tk_first"], 2, b6), ("tk_hq", s6["tk_hq"], 2, b6),
        ("si_h", s7["si_xs"] - 9, 2, b7), ("vu_h", s8["vue_e1"] - 14, 2, b8), ("vue_x", s8["vue_x"], 2, b8),
        # m2h2's
        ("sm_m27", f["sm_m27"], 1, 0), ("sm2x", r["x_sm2x"], 3, 0), ("sm_two", s6["x_sm_two"], 2, b6),
        ("sd_tk2", s6["x_sd_tk2"], 2, b6), ("x7_one", s6["x7_one"], 2, b6), ("x7_put", s6["x7o1"], 2, b6),
        # m2h3's
        ("m3h_sbx", s6["m3h_sbx"], 2, b6), ("m3h_tk", s6["m3h_tk"], 2, b6), ("m3h_brk", s6["m3h_brk"], 2, b6),
        ("m3h_pk", s6["m3h_pk"], 2, b6), ("m3h_bfl", s6["m3h_bfl"], 2, b6),
        ("m3_sbx", s6["m3_sbx"], 2, b6), ("m3_tk", s6["m3_tk"], 2, b6), ("m3_brk", s6["m3_brk"], 2, b6),
        ("m3_pk1", s6["m3_pk1"], 2, b6), ("m3_bfl", s6["m3_bfl"], 2, b6),
    ]
    body = "\n".join(f"  {n} 0x{a:04X} {k} {b}" for n, a, k, b in sites)
    Path(out).write_text(f"# {Path(__file__).name} {pre}\nset ::m2h_cp {{\n{body}\n}}\n")
    print(f"{len(sites)} sites -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
