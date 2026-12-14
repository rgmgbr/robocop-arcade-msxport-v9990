#!/usr/bin/env python3
"""tools/v9k/m2pf3/p3_keys.py (m2pf3, 2026-12-13): map 2's store order from the courses' key uses.

    p3_keys.py GAME2 OUT.json PROBE.txt ...

PROBE: tools/v9k/m2pf3/p3_probe.tcl's logs of the m2c courses on the base build ("C key cpu": cell_up's calls). The store
(keys 0 to V9_NSTORE - 1) is loaded at each round's start; a key past it is uploaded by the CPU at each slot miss (about
0.85 ms against the store's LMMM copy). The swaps: the keys past the store with the most CPU uploads over the courses
take the places of store keys no course loaded, each pair with the same flips (STKEY's low 2 bits: cell_send's path, so
st_load's time stays the same), never a key under the front's pages (msx/v9k/v9boot.asm VS_KF: reloaded after the
front). Writes OUT
(the pairs as [hot, cold, hot's STKEY, cold's STKEY]) for tools/v9k/m2d/mkv9map2.py and prints the figures."""
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path

BANK = 8192


def main(argv):
    g2, out = Path(argv[1]), Path(argv[2])
    inc = (g2 / "v9k.inc").read_text()
    E = {m.group(1): int(m.group(2)) for m in re.finditer(r"^(\w+):\s*equ\s+(-?\d+)\s*$", inc, re.M)}
    nst, nkey, stk_b = E["V9_NSTORE"], E["V9_NKEY"], E["V9_STK_B"]
    vs_kf = (512 - E["V9_ST_Y1"]) // 16 * 16       # msx/v9k/v9boot.asm VS_KF
    h = (g2 / "v9h.bin").read_bytes()
    stk = list(struct.unpack_from(f"<{nkey}H", h, stk_b * BANK))
    cpu, st = Counter(), Counter()
    for p in argv[3:]:
        for ln in open(p):
            w = ln.split()
            if len(w) == 3 and w[0] == "C":
                k = int(w[1])
                (cpu if k >= nst else st)[k] += 1
    hot = [k for k, n in cpu.most_common() if n >= 2]
    cold = {f: [k for k in range(vs_kf, nst) if k not in st and stk[k] & 3 == f] for f in range(4)}
    pairs = []
    for k in hot:
        f = stk[k] & 3
        if cold[f]:
            c = cold[f].pop(0)
            pairs.append([k, c, stk[k], stk[c]])
    moved = sum(cpu[k] for k, _, _, _ in pairs)
    out.write_text("{\"nstore\": %d, \"nkey\": %d, \"vs_kf\": %d, \"pairs\": [\n%s\n]}\n" % (
        nst, nkey, vs_kf, ",\n".join(json.dumps(p) for p in pairs)))
    print(f"p3_keys: store {nst} of {nkey} keys; CPU uploads {sum(cpu.values())} ({len(cpu)} keys), store copies "
          f"{sum(st.values())} ({len(st)} keys); hot keys (2 uploads or more) {len(hot)}; pairs {len(pairs)}: "
          f"{moved} CPU uploads moved into the store, {sum(cpu.values()) - moved} left")


if __name__ == "__main__":
    main(sys.argv)
