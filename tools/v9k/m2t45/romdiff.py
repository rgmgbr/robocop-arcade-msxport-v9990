#!/usr/bin/env python3
"""m2t45 (2026-12-14): two ROMs' differing bytes, by 8 KB bank, as runs (offset, bank, offset in the bank, bytes).

    romdiff.py A.rom B.rom [LABELS_DIR PREFIX]

With LABELS_DIR and PREFIX (B's build/rom and its game_v9k_testNN[_d4]), each run gets B's nearest far-bank label
when its bank is a far bank of rom.inc (FARn_BANK); the bytes printed as hex and as text where printable."""
import re
import sys
from pathlib import Path

BANK = 8192


def runs(a, b):
    out, s = [], None
    for i in range(min(len(a), len(b))):
        if a[i] != b[i] and s is None:
            s = i
        if a[i] == b[i] and s is not None:
            out.append((s, i))
            s = None
    if s is not None:
        out.append((s, min(len(a), len(b))))
    return out


def far_banks(inc):
    d = {}
    for ln in Path(inc).read_text().splitlines():
        m = re.match(r"^(FAR[0-9]*)_BANK:\s*equ\s+([0-9]+|\$[0-9A-Fa-f]+|[0-9A-Fa-f]+h)\b", ln)
        if m:
            v = m.group(2)
            d[int(v[1:], 16) if v[0] == "$" else int(v[:-1], 16) if v[-1] in "hH" else int(v)] = m.group(1)
    return d


def labels(p):
    d = {}
    if not Path(p).exists():
        return d
    for ln in Path(p).read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9.]+):\s*equ\s+(\$[0-9A-Fa-f]+|[0-9][0-9A-Fa-f]*h|[0-9]+)\b", ln)
        if m:
            v = m.group(2)
            d[m.group(1)] = int(v[1:], 16) if v[0] == "$" else int(v[:-1], 16) if v[-1] in "hH" else int(v)
    return d


def main(argv):
    a, b = Path(argv[1]).read_bytes(), Path(argv[2]).read_bytes()
    fb, ldir, pre = {}, None, None
    if len(argv) > 4:
        ldir, pre = Path(argv[3]), argv[4]
        fb = far_banks(ldir / "rom.inc")
    rr = runs(a, b)
    nb = sorted({s // BANK for s, e in rr})
    print("sizes %d %d; %d runs, %d bytes; banks %s" % (len(a), len(b), len(rr), sum(e - s for s, e in rr), nb))
    for s, e in rr:
        bank, off = s // BANK, s % BANK
        name = fb.get(bank, "")
        lab = ""
        if name and ldir is not None:
            ext = name.lower() if name != "FAR" else "far"
            L = labels(ldir / ("%s.%s.labels" % (pre, ext)))
            addr = 0xA000 + off             # a far bank is mapped at A000h
            best = None
            for n, v in L.items():
                if 0xA000 <= v <= addr and (best is None or v > best[1]):
                    best = (n, v)
            lab = " %s+%Xh" % best if best else ""
        txt = "".join(chr(c) if 32 <= c < 127 else "." for c in b[s:e][:40])
        print("  %06X-%06X bank %3d +%04X %-6s%s  A: %s  B: %s  B text: %s" % (s, e - 1, bank, off, name, lab,
              a[s:e][:24].hex(), b[s:e][:24].hex(), txt))


if __name__ == "__main__":
    main(sys.argv)
