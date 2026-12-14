#!/usr/bin/env python3
"""tools/v9k/m2tg2/m2tg2_17.py (m2tg2, 2026-12-14): the sprites a line over 16 leaves out, by owner.

    m2tg2_17.py COURSE [COURSE ...]

COURSE: a course folder with k4m_pics.txt (tools/v9k/m2tg/m2tg_over.py's input: "P t tick | LINECNT | OBJT | OBJI |
types | SAT y"). The V9990 shows the first 16 sprites of a line in the table's order, so on each line over 16 the 17th
entry on and those after it are the ones left out. For each such picture and line: the left-out entries' owners
(class, id, and the id's block: a character's slot, RoboCop and his shots, the bullets, a solid, the van's RAM), and a
verdict line: how many left-out entries belong to characters (a character's slot block)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "m2tg"))
import m2tg_over  # noqa: E402

BLOCKS = [  # (name, first, past the last) from build/rom/game_v9k_test44.labels (SL_LEN 41)
    ("sl_blk", 0xE225, 0xE225 + 2 * 41, True), ("fo_blk", 0xE900, 0xE900 + 5 * 41, True),
    ("XS_B2", 0xC760, 0xC760 + 9 * 41, True), ("XS_BB", 0x0004, 0x0004 + 6 * 41, True),
    ("H_BLK", 0xC178, 0xC178 + 41, True), ("H2_BLK", 0xC079, 0xC079 + 41, True),
    ("shots/RoboCop", 0xE0C8, 0xE0C8 + 25, False), ("bullets", 0xE480, 0xE480 + 20 * 16, False),
    ("solid", 0xC900 + 0x60, 0xC900 + 0x230 + 16, False), ("rider (VR_BLK)", 0xD244, 0xD244 + 41, True),
    ("van", 0xD100, 0xD244, False)]


def block(i):
    for n, a, b, ch in BLOCKS:
        if a <= i < b:
            return n, ch
    return ("prop" if i >> 8 == 0xFF else "?%04X" % i), False


def main():
    for d in sys.argv[1:]:
        lost = lost_ch = pics = 0
        for t, tick, lc, objt, ty, ys in m2tg_over.parse(os.path.join(d, "k4m_pics.txt")):
            if not lc or max(lc[:212]) <= 16:
                continue
            pics += 1
            line = open(os.path.join(d, "k4m_pics.txt"))
            ids = None
            for ln_ in line:
                if ln_.startswith("P ") and int(ln_.split()[2]) == tick and abs(float(ln_.split()[1]) - t) < 1e-3:
                    ids = m2tg_over.words(ln_.split("|")[3].strip())
                    break
            line.close()
            for ln in range(212):
                if lc[ln] <= 16:
                    continue
                on = [e for e, y in enumerate(ys) if 1 <= ((ln - y) & 255) <= 16]
                out = []
                comp = {}
                for e in on:
                    k = max([i for i, w in enumerate(objt) if (w & 255) <= e], default=None)
                    n = "HUD" if k is None else block(ids[k] if ids and k < len(ids) else -1)[0]
                    comp[n] = comp.get(n, 0) + 1
                for e in on[16:]:
                    k = max([i for i, w in enumerate(objt) if (w & 255) <= e], default=None)
                    if k is None:
                        out.append("HUD")
                        continue
                    c = objt[k] >> 8
                    i = ids[k] if ids and k < len(ids) else -1
                    n, ch = block(i)
                    lost += 1
                    lost_ch += ch
                    out.append(f"c{c & 63} {n} {i:04X}")
                print(f"  {os.path.basename(d)} tick {tick} line {ln} ({lc[ln]}): left out " + "; ".join(out) +
                      "  | on it: " + ", ".join(f"{k} {v}" for k, v in sorted(comp.items())))
        print(f"{d}: pictures over 16 {pics}, entries left out {lost}, of them characters' {lost_ch}")


if __name__ == "__main__":
    main()
