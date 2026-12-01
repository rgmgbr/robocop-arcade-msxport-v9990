# S1e: the 8 FM effects' release-1.0.0 PCM (build/conv/sfx.bin, sfx_tab.inc) as Tcl data for openMSX's MoonSound
import re, sys, pathlib
C = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
sys.path.insert(0, str(C / "tools"))
import msxsfx
BN = msxsfx.BANK_NEW
blob = (C / "build/conv/sfx.bin").read_bytes()
rows = {}
for ln in (C / "build/conv/sfx_tab.inc").read_text().splitlines():
    m = re.match(r"\s*db\s+([\d,\s]+);\s*\$([0-9A-F]{2})", ln)
    if m:
        rows[int(m.group(2), 16)] = [int(x) for x in m.group(1).split(",")]
FX = [0x07, 0x18, 0x09, 0x0B, 0x0F, 0x10, 0x25, 0x20]
lines = [f"set ::wt_fx {{{' '.join('0x%02X' % c for c in FX)}}}"]
tot = 0
for c in FX:
    b, lo, hi, llo, lhi = rows[c][:5]
    off = lo + 256 * hi - 0xA000
    n = llo + 256 * lhi
    q0 = b * BN + off
    data = bytes(blob[(q // BN) * 8192 + q % BN] for q in range(q0, q0 + n))
    tot += n
    print(f"${c:02X}: bank {b} off {off:04X} len {n} ({n/msxsfx.RATE:.2f} s) tail {data[-4:].hex()} row {rows[c]}")
    lines.append(f"set ::wt_d(0x{c:02X}) {{{' '.join(str(x) for x in data)}}}")
out.write_text("\n".join(lines) + "\n")
print("BANK_NEW", BN, "rate", msxsfx.RATE, "total", tot)
