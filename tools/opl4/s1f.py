#!/usr/bin/env python3
"""S1f: tools/opl4/s1f.tcl's logs read (stdlib only).

  s1f.py proof SNDLABELS LOG...       each tune's window (mus_q 1-10, then J: $3B in the effects' ring): the SCC's
                                      writes by channel, the PSG's by register, the PCM's, the FM's count, the
                                      game's own requests, and the sound bank's routines that wrote
  s1f.py course DIR SNDLABELS MAINSND
                                      the courses: main against none (every PSG, SCC and PCM write, frame-exact:
                                      PCs left out, the code moved), then each OPL's against none: the music's writes
                                      (v1.0.0's player: the SCC's channels 0, 1, 3, 4, its routines' PSG writes) and
                                      the effects' (the SCC's channel 2, the PCM) in order, with their frame offsets
  s1f.py pair MAMEWAV START MSXWAV SECS OUT
                                      a preview: MAME's SECS from START, 0.5 s of silence, then the recording's SECS
                                      from its onset (the first 10 ms over -40 dB of its peak), RMS-matched; mono
SNDLABELS: build/rom/game_v9k.snd.labels (the sound bank's labels; the sources say which are the bank's own).
"""
from __future__ import annotations

import bisect
import re
import sys
from collections import Counter
from pathlib import Path

SRC = ["msx/sound.asm", "msx/opl4/player.asm", "msx/opl4/oki.asm"]


def labels(path, root):
    names = set()
    for f in SRC:
        for line in (Path(root) / f).read_text().splitlines():
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):", line)
            if m and " equ " not in line.split(";")[0]:
                names.add(m.group(1))
    out = []
    for line in Path(path).read_text().splitlines():
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*equ\s*\$([0-9A-Fa-f]+)", line)
        if m and m.group(1) in names:
            out.append((int(m.group(2), 16), m.group(1)))
    out.sort()
    return [a for a, _ in out], [n for _, n in out]


def where(lab, pc):
    addrs, names = lab
    if not 0x8000 <= pc < 0x9800:
        return f"main:{pc:04X}"
    i = bisect.bisect_right(addrs, pc - 1) - 1
    return names[i] if i >= 0 else f"{pc:04X}"


def scc_target(a):
    if 0x9800 <= a < 0x9880:
        return f"wave{min((a - 0x9800) // 32, 3)}"
    r = a & 0x988F if 0x9880 <= a < 0x98A0 else None
    if r is not None:
        if r < 0x988A:
            return f"freq{(r - 0x9880) // 2}"
        if r < 0x988F:
            return f"vol{r - 0x988A}"
        return "enable"
    if a >= 0x98E0:
        return "deform"
    return f"other{a:04X}"


def read(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        p = line.split()
        rows.append((int(p[0]), p[1], p[2], int(p[3]) if p[3].lstrip("-").isdigit() else p[3], int(p[4]), int(p[5])))
    return rows


def writes(rows, lab):
    """(frame, kind, target, value, routine, caller) for the PSG (its data by register), the SCC and the PCM."""
    out, reg = [], None
    for fr, kind, addr, val, pc, top in rows:
        if kind == "io":
            if int(addr) & 0xFF == 0xA0:
                reg = val
                out.append((fr, "psgsel", f"r{val}", val, where(lab, pc), where(lab, top)))
            else:
                out.append((fr, "psg", f"r{reg}", val, where(lab, pc), where(lab, top)))
        elif kind == "scc":
            out.append((fr, "scc", scc_target(int(addr)), val, where(lab, pc), where(lab, top)))
        elif kind == "pcm":
            out.append((fr, "pcm", f"p{int(addr) & 0xFF:02X}", val, where(lab, pc), where(lab, top)))
    return out


def proof(log, sndlab, root="."):
    lab = labels(sndlab, root)
    rows = read(log)
    wins, cur = [], None
    for r in rows:
        if r[1] == "mark":
            cur = {"k": r[3], "rows": []}
            wins.append(cur)
        elif cur is not None:
            cur["rows"].append(r)
    print(f"== {Path(log).name}")
    music_any = []
    for w in wins:
        ws = writes(w["rows"], lab)
        fm = sum(r[3] for r in w["rows"] if r[1] == "fm")
        req = [f"{r[3]:02X}" for r in w["rows"] if r[1] == "req"]
        mq = [f"{r[3]}@{where(lab, r[4])}" for r in w["rows"] if r[1] == "mq"]
        scc = Counter(t for _, k, t, *_ in ws if k == "scc")
        psg = Counter(t for _, k, t, *_ in ws if k == "psg")
        pcm = sum(1 for _, k, *_ in ws if k == "pcm")
        notes = sum(n for t, n in scc.items() if t[:4] in ("wave", "freq") or t.startswith("vol"))
        notes += sum(n for t, n in psg.items() if t not in ("r7", "r14", "r15"))
        rout = Counter(f"{k}:{r}" for _, k, t, v, r, c in ws if k in ("scc", "psg", "pcm") and t not in ("enable",))
        print(f"window {w['k']}: FM writes {fm}; SCC {dict(scc)}; PSG data {dict(psg)}; PCM {pcm}; "
              f"note writes {notes}; the game's requests {req}; mus_q writes {mq}")
        if rout:
            print("   routines:", dict(rout.most_common(8)))
        if notes or pcm:
            music_any.append(w["k"])
    print(f"windows with SCC/PSG note writes or PCM: {music_any or 'none'}")


def course(d, sndlab, mainlab, root="."):
    lab, labm = labels(sndlab, root), labels(mainlab, root)
    d = Path(d)
    m = read(d / "course_main.trace")
    n = read(d / "course_none.trace")
    km = [(r[0], r[1], r[2], r[3]) for r in m if r[1] in ("io", "scc", "pcm")]
    kn = [(r[0], r[1], r[2], r[3]) for r in n if r[1] in ("io", "scc", "pcm")]
    same = km == kn
    print(f"no OPL: main {len(km)} writes (PSG, SCC, PCM), S1f {len(kn)}; the same in order and frames: {same}")
    if not same:
        i = next((i for i, (a, b) in enumerate(zip(km, kn)) if a != b), min(len(km), len(kn)))
        print("   first difference at", i, km[i:i + 2], kn[i:i + 2])

    def snd(w):                         # a write by the sound bank's code (the BIOS's and the game's memory clears
        return not w[4].startswith("main:")   # at power-on also pass 9800h-98FFh: no SCC there then)

    def music(w):                       # v1.0.0's music player: the SCC's channels 0, 1, 3, 4, its routines' PSG writes
        if not snd(w):
            return False
        if w[1] == "scc":
            return w[2][-1:] in "0134" and w[2][:4] in ("wave", "freq") or w[2] in ("vol0", "vol1", "vol3", "vol4") and w[3]
        return w[1] in ("psg", "psgsel") and w[4].startswith(("mus_", "mo_", "mop_", "mc_", "mf_", "pf", "spo"))

    def eff(ws):                        # the effects': the SCC's channel 2 and its deformation, the PCM (A4h-A5h)
        return [(k, t, v) for fr, k, t, v, r, c in ws if snd((fr, k, t, v, r, c)) and
                (k == "scc" and t in ("wave2", "freq2", "vol2", "deform", "other98C0") or k == "pcm")]

    def frames(ws):
        return [fr for fr, k, t, v, r, c in ws if snd((fr, k, t, v, r, c)) and
                (k == "scc" and t in ("wave2", "freq2", "vol2", "deform", "other98C0") or k == "pcm")]
    wn = writes(n, lab)
    en, fn = eff(wn), frames(wn)
    reqn = [r[3] for r in n if r[1] == "req"]
    mn = Counter(w[4] for w in wn if music(w))
    print(f"   none: the music's writes {sum(mn.values())} ({dict(mn.most_common(6))}); the effects' {len(en)}; "
          f"the game's requests {len(reqn)}")
    for tag in ("moon", "opl3m", "opl3c"):
        p = d / f"course_{tag}.trace"
        if not p.exists():
            continue
        rows = read(p)
        wo = writes(rows, lab)
        eo, fo = eff(wo), frames(wo)
        mo = Counter(w[4] for w in wo if music(w))
        fm = sum(r[3] for r in rows if r[1] == "fm")
        reqo = [r[3] for r in rows if r[1] == "req"]
        k = min(len(en), len(eo))
        off = sorted({b - a for a, b in zip(fn[:k], fo[:k])})
        first = next((i for i in range(k) if en[i] != eo[i]), None)
        print(f"{tag}: FM writes {fm}; the music's PSG/SCC writes {sum(mo.values())} {dict(mo)}; the effects' writes "
              f"{len(eo)} (none: {len(en)}), the same in order: {en == eo}" + (f" (first difference at {first})" if first is not None else "")
              + f"; frame offsets against none: {off[:3]}{'...' if len(off) > 3 else ''}; the game's requests "
              + ("the same" if reqo == reqn else f"{len(reqo)} against {len(reqn)}"))
        if reqo != reqn:
            print("   requests none:", " ".join(f"{x:02X}" for x in reqn), "/ this:", " ".join(f"{x:02X}" for x in reqo))


def pair(mame, start, msx, secs, out):
    import math
    import struct
    import wave
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from opl4cap import read_wav
    a, fa = read_wav(mame)
    b, fb = read_wav(msx)
    a = list(a[int(start * fa):int((start + secs) * fa)])
    pk = max(abs(x) for x in b) or 1
    on = next(i for i in range(len(b)) if abs(b[i]) > pk * 0.01)
    b = list(b[on:on + int(secs * fb)])
    ra = math.sqrt(sum(x * x for x in a) / len(a))
    rb = math.sqrt(sum(x * x for x in b) / len(b))
    g = ra / rb if rb else 1.0
    y = a + [0.0] * int(0.5 * fa) + [x * g for x in b]
    m = max(abs(x) for x in y) or 1.0
    k = 0.89 * 32767 / m
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(fa)
        w.writeframes(b"".join(struct.pack("<h", int(round(x * k))) for x in y))
    print(f"{out}: MAME {secs} s from {start} s, then the recording from {on / fb:.3f} s; gain {20 * math.log10(g):+.2f} dB")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "proof":
        for log in a[2:]:
            proof(log, a[1])
    elif a and a[0] == "pair":
        pair(a[1], float(a[2]), a[3], float(a[4]), a[5])
    elif a and a[0] == "course":
        course(a[1], a[2], a[3])
    else:
        sys.exit(__doc__)
