#!/usr/bin/env python3
"""tools/v9k/hs1/hsvol.py (hs2, 2026-12-21): every volume that a played game sets, passage by passage, held against map 1's
(tools/v9k/hs1/hsvol.tcl's OUT/COURSE/vol.txt and opl4.wav; docs/HW_OPL4.md, the rules E), and the stretches without music (its G4).

    hsvol.py DIR...              a line a passage (a tune's request): the OPL4's mix, the music's attenuation, its level as recorded;
                                 then the voices and the effects each round played, with the volume they were written at;
                                 then each stretch of a round with no tune, and the longest of it with nothing of the OPL4's struck
    hsvol.py DIR... --check      exit 1 when a passage's volumes are not map 1's, or a round goes on without music longer than map 1 does
                                 (verdict() names each way)
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

try:
    import numpy as np
except ImportError:                                 # (the levels as recorded only: the volumes as written need none)
    np = None

NAMES = {0: "the front", 1: "map 1", 2: "map 2", 3: "the bonus round", 4: "round 4", 5: "round 5", 6: "the second range", 7: "round 7"}
TUNES = {1: "$33", 2: "$38", 3: "$32", 4: "$3C", 5: "$31", 6: "$35", 7: "$37", 8: "$3A", 9: "$39", 10: "$3D", 11: "$3B"}
MIX = {0xF8: 0x1B, 0xF9: 0x00}                      # map 1's: the FM at the chip's own -9 dB, the wave part at 0 dB
UP = [0, 7, 13] + [15] * 13                         # msx/sound.asm fx_up: an effect's volume with an OPL4 (+16.5 dB, 15 at most)
FULL = 0x01                                         # a phrase's TL register: 0 dB, the level at once
LEVEL = {0x28: 0x21}                                # but ED-209's shell's: 6 dB below it (fx72: tools/v9k/fx72/mkshell.py; tests/test_fx72.py holds the two together)
FADED = 2.5                                         # seconds from a round's fade to the boss's tune: the arcade's 63 ticks are 2.10, map 1's 64 2.14 (docs/HW_OPL4.md G4)
STOPPED = 4.0                                      # and from the stop at the boss's end to the jingle: map 1's 3.75
CARRIERS = {0x43, 0x44, 0x45, 0x4B, 0x4C, 0x4D, 0x53, 0x54, 0x55}


def st(s, k):
    m = re.search(rf"\b{k} (\w+)", s)
    return m.group(1) if m else None


def where(s):
    r = int(st(s, "round") or 0)
    return NAMES.get(r, f"round {r}")


class Run:
    def __init__(self, d):
        self.d = Path(d)
        self.ev = []
        text = (self.d / "vol.txt").read_text()
        for line in text[:text.rindex("\n") + 1].splitlines():             # (a run still going: its last line may be cut)
            t, k, *r = line.split(" ")
            self.ev.append((float(t), k, r))
        self.t0 = next((t for t, k, r in self.ev if k == "M" and r[0] == "wav"), None)
        self.end = self.ev[-1][0]
        p = self.d / "opl4.wav"
        self.fs, self.a = (None, None)
        if np and p.exists() and self.t0 is not None:
            b = np.memmap(p, np.uint8, "r")
            head = bytes(b[:4096])
            i = head.index(b"data") + 8
            self.fs = int.from_bytes(head[24:28], "little")
            n = (len(b) - i) // 4
            self.a = np.frombuffer(b, "<i2", n * 2, i).reshape(-1, 2)

    def level(self, t, dur, ch):
        """the RMS and the peak in dBFS of dur seconds from t: ch 0 the FM, 1 the wave part"""
        if self.a is None:
            return None, None
        i, j = int((t - self.t0) * self.fs), int((t - self.t0 + dur) * self.fs)
        x = self.a[max(0, i):max(0, j), ch].astype(np.float64) / 32768
        return (db(np.sqrt((x ** 2).mean())), db(np.abs(x).max())) if len(x) else (None, None)

    def median(self, t, dur, ch=0):
        if self.a is None:
            return None
        i, j = int((t - self.t0) * self.fs), int((t - self.t0 + dur) * self.fs)
        x = self.a[max(0, i):max(0, j), ch].astype(np.float64) / 32768
        w = int(self.fs * 0.05)
        return db(np.median(np.sqrt((x[:len(x) // w * w].reshape(-1, w) ** 2).mean(1)))) if len(x) >= w else None


def db(x):
    return 20 * np.log10(max(float(x), 1e-6))


def passages(run):
    """each tune asked for: time, place, request, its end (the next request), the mix and the driver's levels at its first note, its carriers' TLs of six seconds"""
    out, reg, cur = [], {}, None
    for t, k, r in run.ev:
        if k in "01w" and len(r) == 2:
            a, v = int(r[0], 16), int(r[1], 16)
            reg[k, a] = v
            if cur and k in "01":
                if 0xB0 <= a <= 0xB8 and v & 0x20 and cur["note"] is None:
                    cur["note"] = t
                    cur["mix"] = {m: reg.get(("w", m)) for m in MIX}
                if k == "0" and a in CARRIERS and t < cur["t"] + 6:
                    cur["tl"].append((a, v))
        elif k == "M" and r[0] == "cmd":
            if cur:
                cur["end"] = t
                cur["why"] = r[1]
                cur = None
            q = int(r[1], 16)
            if 1 <= q <= 11:
                s = " ".join(r)
                cur = {"t": t, "place": where(s), "round": int(st(s, "round") or 0), "q": q, "note": None, "mix": {}, "tl": [], "end": run.end, "state": [], "why": "end"}
                out.append(cur)
        elif k == "M" and r[0] == "state" and cur:
            cur["state"].append(" ".join(r[1:]))
    return out


def phrases(run):
    """the OKI's phrases: time, place, code, the TL written with its key on, the peak recorded"""
    out, cur, place = [], None, "the front"
    for t, k, r in run.ev:
        if k == "M" and st(" ".join(r), "round"):
            place = where(" ".join(r))
        if k == "M" and r[0] == "phrase":
            cur = {"t": t, "place": place, "code": int(r[1], 16), "tl": None}
            out.append(cur)
        elif k == "w" and cur and len(r) == 2:
            a, v = int(r[0], 16), int(r[1], 16)
            if 0x50 <= a < 0x68 and v != 0xFF:
                cur["tl"] = v
            elif 0x68 <= a < 0x80 and v & 0x80:
                cur = None
    for p in out:
        p["peak"] = run.level(p["t"], 0.6, 1)[1]
    return out


def effects(run):
    """{place: {code: [times, {table's volume: written}]}}"""
    out, place = defaultdict(dict), "the front"
    for t, k, r in run.ev:
        if k == "M" and st(" ".join(r), "round"):
            place = where(" ".join(r))
        elif k == "V":
            e = out[place].setdefault(int(r[0], 16), [0, {}])
            e[0] += 1
            e[1].setdefault(int(r[1]), set()).add(int(r[2]))
    return out


def stretches(run):
    """a round's stretches with no tune, from a fade's or a stop's request to the next tune's in the same round: [time, place, FE or FF, its length, its longest
    part with no key struck, FM or wave]; one that the log's end cuts too"""
    out, cur, on = [], None, set()
    for t, k, r in run.ev + [(run.end, "M", ["cmd", "00", "round", "-1"])]:
        if k in "01w" and len(r) == 2:
            a, v = int(r[0], 16), int(r[1], 16)
            if 0xB0 <= a <= 0xB8 and k != "w" or 0x68 <= a < 0x80 and k == "w":
                new = v & (0x80 if k == "w" else 0x20) and (k, a) not in on
                (on.add if v & (0x80 if k == "w" else 0x20) else on.discard)((k, a))
                if new and cur:
                    cur[5].append(t)
        elif k == "M" and r[0] == "cmd":
            q, rd = int(r[1], 16), int(st(" ".join(r), "round") or 0) if r[1] != "00" else -1
            if cur and q not in (0xFE, 0xFF):
                if rd in (cur[4], -1):
                    e = [cur[0], *cur[5], t]
                    out.append((cur[0], cur[1], cur[2], t - cur[0], max(b - a for a, b in zip(e, e[1:]))))
                cur = None
            elif q in (0xFE, 0xFF) and rd > 0 and not cur:
                cur = [t, NAMES.get(rd, f"round {rd}"), q, None, rd, []]
    return out


def verdict(runs):
    """every way in which a passage's volumes are not map 1's, and every fade or stop amid a round that the next tune does not follow as soon as map 1's"""
    bad, first = [], {}
    for run in runs:
        bad += [f"{run.d.name} {t:.2f} s, {place}: {n:.1f} s with no tune between its fade and the boss's (the longest with nothing struck {q:.1f} s), map 1's 2.1"
                for t, place, c, n, q in stretches(run) if c == 0xFE and n > FADED]
        bad += [f"{run.d.name} {t:.2f} s, {place}: {n:.1f} s with no tune between its stop and the next one's, map 1's 3.75"
                for t, place, c, n, q in stretches(run) if c == 0xFF and n > STOPPED and t + n < run.end]
        for t, k, r in run.ev:
            if k == "w" and len(r) == 2 and int(r[0], 16) in MIX and int(r[1], 16) not in (0, MIX[int(r[0], 16)]):
                bad.append(f"{run.d.name} {t:.2f} s: the mix's register {r[0]}h written {r[1]}h, not map 1's {MIX[int(r[0], 16)]:02X}h")
        for p in passages(run):
            n = f"{run.d.name} {p['t']:.2f} s, {p['place']}, {TUNES[p['q']]}"
            if p["note"] is None:
                if p["end"] - p["t"] > 1:
                    bad.append(f"{n}: no note")
                continue
            if p["mix"] != MIX:
                bad.append(f"{n}: the mix at its first note is F8h {p['mix'].get(0xF8)}, F9h {p['mix'].get(0xF9)}")
            for s in p["state"]:
                if st(s, "op_lvl") != "00":
                    bad.append(f"{n}: the music's carriers lowered (op_lvl {st(s, 'op_lvl')})")
                    break
            if p["state"] and st(p["state"][0], "op_fade") != "0" and p["end"] - p["t"] > 3:
                bad.append(f"{n}: it starts faded (op_fade {st(p['state'][0], 'op_fade')})")
            whole = p["end"] - p["t"] >= 6
            if whole and p["q"] in first and first[p["q"]][1] != p["tl"]:
                bad.append(f"{n}: its first six seconds' levels are not those of {first[p['q']][0]}")
            if whole:
                first.setdefault(p["q"], (n, p["tl"]))
        for p in phrases(run):
            if p["tl"] != LEVEL.get(p["code"], FULL):
                bad.append(f"{run.d.name} {p['t']:.2f} s, {p['place']}: the voice ${p['code']:02X} at TL {p['tl']}, not full")
        for place, es in effects(run).items():
            for c, (_, v) in es.items():
                for o, f in v.items():
                    if f != {UP[o]}:
                        bad.append(f"{run.d.name}, {place}: the effect ${c:02X} (volume {o} in the table) written at {sorted(f)}, map 1's rule gives {UP[o]}")
    return bad


def fm(x):
    return "    -" if x is None else f"{x:6.1f}"


def main(argv):
    dirs = [a for a in argv if not a.startswith("--")]
    runs = [Run(d) for d in dirs]
    print("run    time     passage          tune  F8h F9h lowered  1st second   3 seconds    median  peak   length")
    print("                                                      RMS   peak   RMS   peak")
    for run in runs:
        for p in passages(run):
            d = p["end"] - p["t"]
            t = p["note"] or p["t"]
            r1, r3 = run.level(t, min(1, d), 0), run.level(t, min(3, d), 0)
            low = sorted({st(s, "op_lvl") for s in p["state"]}) or ["-"]
            print(f"{run.d.name:6s} {p['t']:7.2f}  {p['place']:16s} {TUNES[p['q']]}   {p['mix'].get(0xF8, 0) or 0:02X}  {p['mix'].get(0xF9, 0) or 0:02X}  {','.join(low):5s} "
                  f"{fm(r1[0])} {fm(r1[1])} {fm(r3[0])} {fm(r3[1])}  {fm(run.median(t, d))} {fm(run.level(t, d, 0)[1])}  {d:6.1f} s, then {p['why']}")
    ph = defaultdict(lambda: defaultdict(list))
    for run in runs:
        for p in phrases(run):
            ph[p["place"]][p["code"]].append((p["tl"], p["peak"]))
    print("\nthe voices (the wave part): times, the TL register (01 = full), the peaks recorded in dBFS")
    for place, cs in ph.items():
        print(f"  {place}: " + "; ".join(f"${c:02X} x{len(v)} TL {'/'.join(sorted({format(x[0] if x[0] is not None else 255, '02X') for x in v}))} "
                                         f"{fm(max((x[1] for x in v if x[1] is not None), default=None)).strip()}" for c, v in sorted(cs.items())))
    print("\nthe effects (the SCC): times, the table's volume -> the one written")
    ef = defaultdict(dict)
    for run in runs:
        for place, es in effects(run).items():
            for c, (n, v) in es.items():
                e = ef[place].setdefault(c, [0, {}])
                e[0] += n
                for o, f in v.items():
                    e[1].setdefault(o, set()).update(f)
    for place, es in ef.items():
        print(f"  {place}: " + "; ".join(f"${c:02X} x{n} " + ",".join(f"{o}->{'/'.join(map(str, sorted(f)))}" for o, f in v.items()) for c, (n, v) in sorted(es.items())))
    print("\nthe rounds' stretches with no tune: from the fade (before the boss) or the stop (its end), to the next tune; the longest part with nothing struck")
    for run in runs:
        for t, place, c, n, q in stretches(run):
            print(f"  {run.d.name:6s} {t:7.2f}  {place:16s} {'the fade' if c == 0xFE else 'the stop'}  {n:6.2f} s  {q:6.2f} s")
    bad = verdict(runs)
    print()
    for b in bad:
        print("NOT MAP 1'S: " + b)
    print(f"hsvol: {len(bad)} departures from map 1" if bad else "hsvol: every passage has map 1's volumes, no round goes on without music longer than map 1")
    return 1 if bad and "--check" in argv else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
