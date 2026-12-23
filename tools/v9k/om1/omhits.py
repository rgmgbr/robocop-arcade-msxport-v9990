#!/usr/bin/env python3
"""omhits.py: how map 5's objects are hit, punched and touched: the arcade's numbers by type, the port's records of its map 5
beside them (msx/far6.asm ty_m5), and what MAME's runs show (sections c and the rules of step om1's survey; 2026-12-22).

    omhits.py RUN [RUN ...]

jyhits.py's tables and method (its docstring), with round 7's types, as step nf1's nfhits.py."""
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omcom import J  # noqa: E402
import jyhits as H  # noqa: E402

TYPES = (0x01, 0x02, 0x08, 0x0A, 0x0F, 0x17, 0x19, 0x1B, 0x1C, 0x1D, 0x1E, 0x1F, 0x2B, 0x2D)


def records():
    """The types with a record of their own on map 5: ty_m5's list."""
    src = (J.REPO / "msx" / "far6.asm").read_text()
    m = re.search(r"\nty_m5:(.*?)(?=\nty_|\n\n\w)", src, re.S)
    return sorted({int(a, 16) for a in re.findall(r"^\s+db 0([0-9A-F]{2})h, \d", m[1], re.M)}) if m else []


def plain():
    """msx/far6.asm as map 5 has it (msx/far48.asm: J4B 0, J5B 1, J7B 1, J78 1, J8B 0, J5S 0): the other maps' lines out."""
    flags = {"J4B": 0, "J5B": 1, "J7B": 1, "J78": 1, "J8B": 0, "J5S": 0}
    out, keep = [], []
    for ln in (J.REPO / "msx" / "far6.asm").read_text().splitlines():
        code = ln.split(";")[0].strip()
        if code.startswith("if "):
            names = set(re.findall(r"[A-Za-z_]\w*", code[3:]))
            keep.append(bool(eval(code[3:], {"__builtins__": {}}, flags)) if names and names <= set(flags) else None)
        elif code == "else" and keep and keep[-1] is not None:
            keep[-1] = not keep[-1]
        elif code == "endif" and keep:
            keep.pop()
        if False not in keep:
            out.append(ln)
    return "\n".join(out)


def port():
    """jyhits.py's reading of the records, over that text."""
    repo = J.REPO
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "msx").mkdir()
        (Path(d) / "msx" / "far6.asm").write_text(plain())
        J.REPO = Path(d)
        try:
            return H.port()
        finally:
            J.REPO = repo


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    p = J.prog()
    print("the arcade's numbers by type (his punch reaches it, armoured, damaged at all, its own loss, his loss, knock, bounce, points):")
    for t in TYPES:
        a = H.arcade(p, t)
        print(f"  ${t:02X} {J.TYPES[t].rsplit(' ', 1)[0]:<20} punch {a['punched']} armour {a['armoured']} damage {a['damaged']} own {a['own loss']}"
              f" his {a['his loss']:3} knock {a['knock']:2} bounce {a['bounce'] / 256:4.1f} points {a['points']}")
    H.RECORDS = tuple(t for t in records() if t in TYPES)
    print("the port's records of map 5 (msx/far6.asm ty_m5:", ", ".join(f"${t:02X}" for t in H.RECORDS) + ") against them:")
    try:
        for t, q in port().items():
            a = H.arcade(p, t)
            bad = [f"{k} {q[k]} (arcade {a[k]})" for k in ("punched", "armoured", "his loss", "own loss", "knock", "bounce", "points", "margins") if q[k] != a[k]]
            hit, touch = ([f for f, b in enumerate(q["boxes"], 1) if H.boxes(p, table, t, f) not in (None, b)] for table in (0xD334, 0xCCD0))
            print(f"  ${t:02X}: {'; '.join(bad) or 'the same'}; hit boxes {'other in frames ' + str(hit) if hit else 'the same'}, "
                  f"touch boxes {'other in frames ' + str(touch) if touch else 'the same'} ({len(q['boxes'])} frames)")
    except Exception as ex:                     # noqa: BLE001 (a record of another form: said, not hidden)
        print("  a record could not be read:", repr(ex))
    for run in argv[1:]:
        n, first = Counter(), {}
        for t, ty, v, at, a, b, why in H.falls(run, p):
            if why != "a shot" or ty in (0x11, 0x12, 0x13, 0x16):
                n[ty, why] += 1
                first.setdefault((ty, why), []).append(f"{t}: {a} to {b}")
        print(f"{run}: " + "; ".join(f"${ty:02X} by {why} {c} ({', '.join(first[ty, why][:4])})" for (ty, why), c in sorted(n.items())))


if __name__ == "__main__":
    main(sys.argv)
