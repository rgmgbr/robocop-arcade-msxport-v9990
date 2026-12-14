#!/usr/bin/env python3
"""tools/v9k/m2k5/m2k5_low.py (m2k5, 2026-12-13): the bottom HUD group's first lines against LOW's writes on map 2.
    m2k5_low.py JSON DUMPDIR...   (~/.venvs/msxports python; JSON: build/v9k/game2/m2k3_low.json)
DUMPDIR: courses' m2k_hooks folders (m2k_dumps.txt; the dumps with their PREFIX.v9pw from tools/v9k/m2j4/m2j4_lab.tcl).
Each dump's stretch is the one whose LOW run its frame wrote (its 13 entries in order; a stretch's switch takes effect
by frames, so s alone misplaces the frames at a switch). For each stretch (A-F), from its dumps:
- the first window line on which the group's sprites (the table's entries before hud_n) show each of map 1's glyph
  pens (by the stretch's entries, ent), and the pens shown on its first line (m2k3_low.py's FIRST_ROW);
- LOW's writes: write k in force from line 184 + k (msx/v9k/v9r.asm bandw); a write whose pen the group shows on line
  184 + k is late (none may be: one line's margin, as a write's last byte may fall past its blank);
- on the true raster (tools/v9k/m2j4/m2j4_raster.py writes_by_line): each LOW write's bytes' line positions; a byte
  past the end of its line (position >= the line of its first byte + 1) is in force a line later. Counted by write k.
Prints a line a stretch and the totals."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2k"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2j4"))
import m2k_caps as C  # noqa: E402
import m2j4_raster as TR  # noqa: E402
import v9990screen as V  # noqa: E402

LOW_LINE = 183


def main(argv):
    low = json.loads(Path(argv[1]).read_text())
    first = {k: {} for k in low}
    slips = {k: {} for k in low}
    nd = {k: 0 for k in low}
    for dd in argv[2:]:
        dd = Path(dd)
        for ln in (dd / "m2k_dumps.txt").read_text().splitlines():
            w = ln.split()
            if not w or w[0] != "dump":
                continue
            pre = dd / w[1]
            if not Path(str(pre) + ".v9vars").exists() or not Path(str(pre) + ".v9pw").exists():
                continue
            _, ws = TR.writes_by_line(pre)
            lw = [w_ for w_ in ws if w_[3] is not None and LOW_LINE <= w_[3] < LOW_LINE + 15]
            seq = [w_[1] // 4 for w_ in lw if w_[1] % 4 == 0]
            st = [k for k in low if [16 * b + e for b, e, _ in low[k]["writes"]] == seq[:13]]
            if len(st) != 1:            # the stretch whose LOW run the frame wrote (a switch's frame: by its writes)
                continue
            st = st[0]
            inv = {tuple(v): int(p) for p, v in low[st]["ent"].items()}
            d = V.load(str(pre))
            hud = 0
            while hud < 125 and d.v(0x3FE00 + 4 * hud + 1) >= 176:
                hud += 1
            nd[st] += 1
            for (y, x), (sn, idx) in C.sprite_tags(d).items():
                if sn < hud and y > LOW_LINE and (idx // 16, idx % 16) in inv:
                    p = inv[(idx // 16, idx % 16)]
                    first[st][p] = min(first[st].get(p, 999), y)
            k, i = 0, 0
            while i + 2 < len(lw) and k < 13:
                trio = lw[i:i + 3]
                if trio[0][1] % 4 != 0:
                    i += 1
                    continue
                if int(trio[2][3]) > int(trio[0][3]):
                    slips[st][k] = slips[st].get(k, 0) + 1
                k += 1
                i += 3
    tot_late = 0
    for st in sorted(low):
        writes = low[st]["writes"]
        inv = {tuple(v): int(p) for p, v in low[st]["ent"].items()}
        late = []
        for k, (b, e, _) in enumerate(writes):
            p = inv.get((b, e))
            if p is not None and first[st].get(p, 999) <= LOW_LINE + 1 + k:
                late.append((k, f"{b}:{e}", p, first[st][p]))
        tot_late += len(late)
        row = sorted(p for p, y in first[st].items() if y == min(first[st].values(), default=0))
        print(f"{st}: {nd[st]} dumps; first line by pen {dict(sorted(first[st].items()))}; first row pens {row}; "
              f"late writes (k, entry, pen, its first line) {late}; byte slips by write k {dict(sorted(slips[st].items()))}")
    print(f"m2k5_low: {tot_late} late writes")
    return 1 if tot_late else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
