#!/usr/bin/env python3
"""tools/v9k/m2j4/m2j4_meta.py (m2j4, 2026-12-13): m2k_dumps.txt lines for m2j3_lab's dumps at MAME's ticks, so that
tools/v9k/m2k/m2k_caps.py checks them (its --mamepx reads "mame M").

    m2j4_meta.py COURSE [--append]      (python3; COURSE: a course's folder with m2j3.txt and its m2j3_* dumps)

Each "D n tNNNNN" dump: "dump m2j3_tNNNNN n N t T camxw X camyw Y cam_y 0 s S scn K mame NNNNN slots", camxw and camyw
from the dump's .v9vars (page 0's 3900h-3AFFh: camxw 3911h, camyw 3913h, scn_cur 3947h); s = camxw + camyw - 548."""
import sys
from pathlib import Path


def main(argv):
    course = Path(argv[1])
    out = []
    for ln in (course / "m2j3.txt").read_text().splitlines():
        w = ln.split()
        if len(w) < 4 or w[0] != "D" or not (w[2].startswith("t") and w[2][1:].isdigit()):
            continue
        pre = course / f"m2j3_{w[2]}"
        vf = Path(str(pre) + ".v9vars")
        if not vf.exists():
            continue
        v = [int(x) for x in vf.read_text().split()]
        cx, cy = v[0x11] | v[0x12] << 8, v[0x13] | v[0x14] << 8
        out.append(f"dump m2j3_{w[2]} n {w[1]} t {w[3]} camxw {cx} camyw {cy} cam_y 0 s {cx + cy - 548} scn {v[0x47]} "
                   f"mame {int(w[2][1:])} slots")
    mode = "a" if "--append" in argv else "w"
    with open(course / "m2k_dumps.txt", mode) as f:
        f.write("\n".join(out) + "\n")
    print(f"{course}: {len(out)} dumps")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
