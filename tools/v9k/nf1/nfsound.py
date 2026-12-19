#!/usr/bin/env python3
"""nfsound.py: every sound command of map 3's runs and what this edition plays for it (section 10 of step nf1's survey; 2026-12-19).

    nfsound.py OUT.json RUN [RUN ...]

jy1's jysound.py on round 5's runs, with the effects' table that the ROM is built with (build/rom/sfx_tabv.inc: round 4's two sounds are
in it, as rows with an expression for their bank), and after it, for every command, all its ticks in the first two runs."""
import contextlib
import io
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J  # noqa: E402
import jysound  # noqa: E402


# jysound.py's words are round 4's; these are what the same commands are on map 3 (by their senders)
ON_MAP3 = {0x05: "the coin", 0x0E: "the grip of the clamps: his struggle's phase changes (one a clamp)", 0x19: "the clamps closing in (one a clamp, every 5 ticks)",
           0x1B: "the chain let out (its radius at 96)", 0x1C: "the ball's change of side", 0x26: "a slab's bounce or hop",
           0x3C: "tune: GAME OVER", 0x3D: "tune: the table of the best players"}


def edition():
    """{command: samples} of the rows of build/rom/sfx_tabv.inc that the conversion table of release 1.0.0 leaves empty."""
    out = {}
    for ln in open(J.REPO / "build/rom/sfx_tabv.inc"):
        m = re.match(r"\s+db (.+?)\s*;\s*\$(\w\w)(?!.*\+)", ln)
        if m:
            v = m[1].split(",")
            out[int(m[2], 16)] = int(v[-5]) + 256 * int(v[-4])
    return out


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        jysound.main(argv)
    have = edition()
    for ln in buf.getvalue().splitlines():
        m = re.match(r"\$(\w\w) \|", ln)
        if m and int(m[1], 16) in ON_MAP3:
            f = ln.split(" | ")
            f[1] = ON_MAP3[int(m[1], 16)]
            f[0] = f[0].split(" |")[0]
            ln = " | ".join(f)
        if m and "**no sound**" in ln and have.get(int(m[1], 16)):
            n = have[int(m[1], 16)]
            ln = ln.split("**no sound**")[0] + f"an effect, {n / jysound.M.RATE:.2f} s, both paths (round 4's, build/rom/sfx_tabv.inc)"
        print(ln)
    for name in argv[2:4]:
        print(f"\nevery command of {name}: its ticks")
        ticks = {}
        for ln in open(J.RUNS / name / "timeline.txt"):
            p = ln.rstrip("\n").split("\t")
            m = re.match(r"\$(\w\w)", p[4]) if len(p) > 4 and p[3] == "sound" else None
            if m:
                ticks.setdefault(int(m[1], 16), []).append(int(p[0]))
        for c in sorted(ticks):
            print(f"${c:02X} {len(ticks[c])}: " + " ".join(map(str, ticks[c])))


if __name__ == "__main__":
    main(sys.argv)
