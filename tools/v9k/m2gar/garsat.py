#!/usr/bin/env python3
"""tools/v9k/m2gar/garsat.py (m2gar, 2026-12-17): the sprites a dump shows past the last table's entries.

    garsat.py PICS [--list]                    one line a series: its dumps, those that show such entries
    garsat.py BASE_PICS AFTER_PICS --cmp       base against after, pair by pair (tools/v9k/m2dth2/dthcmp.py's pairs and
                                               true raster): the pixels that differ, and those outside the base's own
                                               such sprites (16 x 16 at their places)
    (~/.venvs/msxports python for --cmp; the first form needs only the standard library)

A dump (tools/v9k/m2v46's .v9vram, .v9vars: VARS9's bytes) shows table entry i when its Y is not 211-239 and its byte
3's bit 4 is clear (msx/v9k/v9boot.asm vo_shown's rule). The picture's table is SATBUF's first sat_top entries, then
hidden ones up to sat_n (msx/v9k/v9r.asm sat_close); the blank sends sat_n entries. An entry at or past
max(sat_top, sat_n) that VRAM's table (3FE00h) shows was never sent by a picture: "past" below. Through a shutter no
picture is built, so the bound is the shutter's own table's. --list prints each such dump: time, the bound, the entries
(i:Y,x)."""
import re
import sys
from pathlib import Path


def shown(e):
    return not (211 <= e[0] < 240 or e[3] & 0x10)


def dump_info(d, n):
    v = [int(x) for x in (d / (n + ".v9vars")).read_text().split()]
    t = float((d / (n + ".v9")).read_text().split()[1])
    b = (d / (n + ".v9vram")).read_bytes()[0x3FE00:0x3FE00 + 500]
    ents = [b[4 * i:4 * i + 4] for i in range(125)]
    bound = max(v[191], v[192])
    past = [i for i in range(bound, 125) if shown(ents[i])]
    return t, bound, ents, past


def names(d):
    out = []
    for p in sorted(d.glob("*.v9vram")):
        n = p.name[:-7]
        m = re.match(r"(\d+)_(.+)$", n)
        if m and (d / (n + ".v9")).exists() and (d / (n + ".v9vars")).exists():
            out.append((n, m.group(2)))
    return out


def ex(e):
    return e[2] + 256 * (e[3] & 3)


def list_run(d, verbose):
    tags = {}
    for n, tag in names(d):
        tags.setdefault(tag, []).append(n)
    tot = [0, 0]
    for tag in sorted(tags, key=lambda k: tags[k][0]):
        bad = []
        for n in tags[tag]:
            t, bound, ents, past = dump_info(d, n)
            if past:
                bad.append((n, t, bound, [(i, ents[i][0], ex(ents[i])) for i in past]))
        tot[0] += len(tags[tag])
        tot[1] += len(bad)
        s = f"{tag}: {len(tags[tag])} dumps, {len(bad)} with entries past the table's"
        if bad:
            s += f" ({bad[0][0]} {bad[0][1]:.3f} s to {bad[-1][0]} {bad[-1][1]:.3f} s; at most {max(len(b[3]) for b in bad)})"
        print(s)
        if verbose:
            for n, t, bound, p in bad:
                print(f"  {n} {t:.3f} bound {bound}: " + " ".join(f"{i}:{y},{x}" for i, y, x in p))
    print(f"total: {tot[0]} dumps, {tot[1]} with entries past the table's")


def cmp_runs(db, da):
    import numpy as np
    root = Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(root / "tools" / "v9k" / "m2dth2"))
    import dthcmp as C
    sb, sa = C.series(db), C.series(da)
    swb, swa = C.switches(db), C.switches(da)
    tot = [0, 0, 0, 0]
    for tag in sorted(set(sb) & set(sa), key=lambda k: sb[k][0]):
        nb, na = sb[tag], sa[tag]
        k = min(len(nb), len(na))
        eq = inside = 0
        other = []
        for i in range(k):
            pb, _ = C.render(db, nb, i, swb)
            pa, _ = C.render(da, na, i, swa)
            m = (pb != pa).any(axis=2)
            px = int(m.sum())
            if px == 0:
                eq += 1
                continue
            _, _, ents, past = dump_info(db, nb[i])
            cover = np.zeros(m.shape, bool)
            for j in past:
                e = ents[j]
                x = ex(e)
                x = x - 1024 if x >= 512 else x
                for r in range(16):
                    y = (e[0] + 1 + r) & 255
                    if y < m.shape[0]:
                        cover[y, max(x, 0):max(min(x + 16, m.shape[1]), 0)] = True
            out = int((m & ~cover).sum())
            if out == 0:
                inside += 1
            else:
                other.append((i, px, out, nb[i], na[i]))
        tot[0] += k
        tot[1] += eq
        tot[2] += inside
        tot[3] += len(other)
        ol = " ".join(f"{i}:{px}/{out}({b}|{a})" for i, px, out, b, a in other[:8])
        print(f"{tag}: pairs {k} (base {len(nb)}, after {len(na)}) equal {eq}, differ only inside the base's sprites"
              f" past its table {inside}, differ elsewhere {len(other)} {ol}")
    print(f"total: pairs {tot[0]} equal {tot[1]} only-inside {tot[2]} elsewhere {tot[3]}")


def main(argv):
    if "--cmp" in argv:
        a = [x for x in argv[1:] if not x.startswith("--")]
        cmp_runs(Path(a[0]), Path(a[1]))
    else:
        list_run(Path(argv[1]), "--list" in argv)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
