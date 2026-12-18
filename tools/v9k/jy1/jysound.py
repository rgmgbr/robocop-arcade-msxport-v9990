#!/usr/bin/env python3
"""jysound.py: every command round 4 sends to the sound CPU (section h of step jy1's survey, 2026-12-18).

    jysound.py OUT.json RUN [RUN ...]

By command: what it is and who sends it (timeline.txt), how often in each run, its first ticks in the first run; what this
edition plays for it: the effects' table (build/conv/sfx_tab.inc, with the four rows of build/v9k/bonus/sfx_tabv.inc),
the voices on an OPL4 (build/conv/oki_tab.txt), the tunes of both paths (tools/msxmusic.py MUSIC + MUSIC_MAPS,
build/conv/opl4_report.txt); for a command the edition has no samples for, its length, its channels and its peak in
MAME's capture of the command alone (build/mame/sfx, tools/msxsfx.py's rules)."""
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402
import msxsfx as M  # noqa: E402

CTRL = {0x01: "stop", 0x02: "", 0x03: "the fade's end", 0x05: "stop"}


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    b = J.REPO / "build"
    rows = {}
    cur = None
    for f in (b / "conv/sfx_tab.inc", b / "v9k/bonus/sfx_tabv.inc"):
        for ln in open(f):
            m = re.match(r"\s+db (.+?)\s*;\s*\$(\w\w)(?!.*\+)", ln)
            if m:
                v = m[1].split(",")
                rows[int(m[2], 16)] = (int(v[-5]) + 256 * int(v[-4]), int(v[-3]))
    oki = {int(m[1], 16) for m in re.finditer(r"^\$(\w\w): voice", (b / "conv/oki_tab.txt").read_text(), re.M)}
    opl = {int(m[1], 16) for m in re.finditer(r"^\$(\w\w): \d+ ticks", (b / "conv/opl4_report.txt").read_text(), re.M)}
    src = (J.V9K.parent / "msxmusic.py").read_text()
    mus = {int(x, 16) for k in ("MUSIC", "MUSIC_MAPS") for x in re.findall(r"0x(\w\w)", re.search(rf"^{k} = \[(.*?)\]", src, re.M)[1])}
    cnt = collections.defaultdict(collections.Counter)
    what, by = {}, collections.defaultdict(collections.Counter)
    first = {}
    for name in argv[2:]:
        for ln in open(J.RUNS / name / "timeline.txt"):
            p = ln.rstrip("\n").split("\t")
            if len(p) < 5 or p[3] != "sound":
                continue
            m = re.match(r"\$(\w\w)\s*(.*?)\s*\(by ([^)]+)\)", p[4])
            if not m:
                continue
            c = int(m[1], 16)
            cnt[c][name] += 1
            what[c] = m[2] or what.get(c, "")
            by[c][m[3]] += 1
            if name == argv[2]:
                first.setdefault(c, []).append(int(p[0]))
    cap = b / "mame/sfx"
    spans = M.capture(cap)
    x, fs = M.read_wav(cap / "sound.wav")
    out = {}
    print("command | what | sent by | times: " + ", ".join(argv[2:]) + f" | first ticks in {argv[2]} | this edition")
    for c in sorted(cnt):
        n, ch = rows.get(c, (0, 0))
        if c in CTRL or 0xC0 <= c:
            ed = "a control (the sound engine's own)"
        elif c in mus:
            ed = "a tune, both paths" if c in opl else "a tune, without an OPL4 only"
        elif c in oki:
            ed = f"a voice, {n / M.RATE:.2f} s; on an OPL4's wavetable too"
        elif n:
            ed = f"an effect, {n / M.RATE:.2f} s" + (", both paths" if c != 0x3B else "; the OPL4's own tune")
        elif ch & 0x80:
            ed = "a stop of an FM voice"
        else:
            s = M.sound_of(x, fs, spans[c][0], min(spans[c][1], spans[c][0] + 4.0)) if c in spans else None
            ed = ("**no sound**: " + (f"{len(s[0]) / M.RATE:.2f} s ({len(s[0])} samples), channels {spans[c][2]:07b}, peak {s[2]:.0f} of 32767"
                                      if s else "silent in MAME's capture too"))
        out[f"{c:02X}"] = {"what": what[c], "by": dict(by[c]), "runs": dict(cnt[c]), "first": first.get(c, [])[:6], "edition": ed}
        print(f"${c:02X} | {what[c]} | {', '.join(f'{k}' for k, _ in by[c].most_common(4))} | " + ", ".join(str(cnt[c][r]) for r in argv[2:])
              + f" | {', '.join(map(str, first.get(c, [])[:5]))} | {ed}")
    json.dump(out, open(argv[1], "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv)
