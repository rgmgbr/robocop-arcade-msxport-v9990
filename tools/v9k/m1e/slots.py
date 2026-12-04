#!/usr/bin/env python3
"""M1E (2026-12-04): the sprites' cells against their keys in a run's dumps (SP harness hE.tcl: .v9slot beside each dump).

    slots.py RUNDIR GAMEDIR LABELS [T0 T1]

For each dump RUNDIR/dSSS.SSS that has a .v9slot (msx/v9k/v9ram.inc SLOTKEY, 3100h-32FFh of the renderer's RAM, read at
the dump's VI exit, with the VRAM): every sprite of the V9990's table (3FE00h, 125 x 4 bytes) with its D bit (4th byte,
bit 4) clear uses slot = its pattern number (msx/v9k/v9r.asm cu_cpu: 30000h + (slot mod 16) x 8 + (slot / 16) x 2048,
16 lines of 8 bytes 128 apart); its key is SLOTKEY's word (the low 12 bits), and the key's cell (GAMEDIR/v9h.bin's key
table and GAMEDIR/v9c*.bin, flipped as cell_send flips it: tools/v9k/v9check.py store_ref) must equal those 16 lines.
A slot with no key (SLOTKEY FFFFh: patterns the cache does not manage) is compared with the window's first dump
instead (fixed: its 16 lines must not change). A line a dump: the sprites shown, those whose slot differs from their key's cell (bad), the slots given a new key since
the dump before (misses) and how many of those keys lie in the store's rows under D (msx/v9k/v9boot.asm VS_KD0-VS_KD1,
from LABELS' V9_ST_Y1 and VO_D), and the renderer's camxw (3911h). With T0 T1 only the dumps in that time window.
"""
import glob, os, re, struct, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from v9check import equates  # noqa: E402


def labels(path):
    d = {}
    for ln in open(path):
        m = re.match(r"(\w+):\s+equ \$([0-9a-fA-F]+)", ln)
        if m:
            d[m.group(1)] = int(m.group(2), 16)
    return d


def cell(keys, cells, k):
    cid, fl = keys[k] >> 2, keys[k] & 3
    rows = [cells[cid * 128 + 8 * r:cid * 128 + 8 * r + 8] for r in range(16)]
    if fl & 1:
        rows = rows[::-1]
    if fl & 2:
        rows = [bytes(((b >> 4) | ((b & 15) << 4)) for b in r[::-1]) for r in rows]
    return rows


def main(a):
    run, game, lab = a[0], a[1], labels(a[2])
    t0, t1 = (float(a[3]), float(a[4])) if len(a) > 4 else (0.0, 1e9)
    E = equates(os.path.join(game, "v9k.inc"))
    head = open(os.path.join(game, "v9h.bin"), "rb").read()
    keys = struct.unpack_from("<%dH" % E["V9_NKEY"], head, E["V9_STK_B"] * 8192)
    cells = b"".join(open(f, "rb").read() for f in sorted(glob.glob(os.path.join(game, "v9c[0-9].bin"))))
    y1 = lab.get("V9_ST_Y1", E.get("V9_ST_Y1"))
    kd0, kd1 = (lab["VO_D"] - y1) // 16 * 16, (lab["VO_D"] + 212 - y1 + 15) // 16 * 16
    names = sorted(f[:-7] for f in os.listdir(run) if f.endswith(".v9slot"))
    prev, tot, totbad, ref, nfix = None, 0, 0, None, 0
    print("keys under D: %d-%d" % (kd0, kd1 - 1))
    for n in names:
        t = float(re.search(r"d(\d+\.\d+)", n).group(1))
        if not t0 <= t <= t1:
            continue
        p = os.path.join(run, n)
        vram = open(p + ".v9vram", "rb").read()
        sk = [int(x) for x in open(p + ".v9slot").read().split()]
        sk = [sk[2 * i] | sk[2 * i + 1] << 8 for i in range(256)]
        vv = [int(x) for x in open(p + ".v9vars").read().split()]
        cam = vv[0x11] | vv[0x12] << 8
        shown, bad = 0, []
        for s in range(125):
            y, pat, x, at = vram[0x3FE00 + 4 * s:0x3FE04 + 4 * s]
            if at & 0x10:
                continue
            shown += 1
            k = sk[pat]
            base = 0x30000 + (pat % 16) * 8 + (pat // 16) * 2048
            if k == 0xFFFF:
                nfix += 1
                if ref is not None and any(vram[base + 128 * r:base + 128 * r + 8] != ref[base + 128 * r:base + 128 * r + 8]
                                           for r in range(16)):
                    bad.append("%d:fixed" % pat)
                continue
            if (k & 0xFFF) >= E["V9_NKEY"]:
                bad.append("%d:%04X?" % (pat, k))
                continue
            exp = cell(keys, cells, k & 0xFFF)
            if any(vram[base + 128 * r:base + 128 * r + 8] != exp[r] for r in range(16)):
                bad.append("%d:%03X" % (pat, k))
        new = [sk[i] for i in range(256) if prev is not None and sk[i] != prev[i] and sk[i] != 0xFFFF]
        nd = sum(1 for k in new if kd0 <= (k & 0xFFF) < kd1)
        tot += shown
        totbad += len(bad)
        print("%s: shown %d bad %d %s; misses %d (under D %d); camxw %d" % (n, shown, len(bad), bad[:6], len(new), nd, cam))
        prev = sk
        if ref is None:
            ref = vram
    print("TOTAL sprites shown %d (fixed patterns %d), bad %d" % (tot, nfix, totbad))


if __name__ == "__main__":
    main(sys.argv[1:])
