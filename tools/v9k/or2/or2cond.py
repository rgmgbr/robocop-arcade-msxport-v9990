#!/usr/bin/env python3
"""tools/v9k/or2/or2cond.py (OR2, 2026-12-06): tools/v9k/or2/or2cond.tcl's log summed up, one line a run.

Usage: or2cond.py DIR/or2.log
Per run: the 105h writes' times (snd_init), the music requests (MQ), the FM's data writes in the attract (from the
first snd_init to the run's end), the seconds after the first tune request with no FM write, the median a second,
the wave part's writes, the state at the end (opl_on, op_fix, op_on, SND_RUN, V9_BUSY) and the registers that decide
what is heard: F8h/F9h (the mix), 00h-01h (the wave test bits), the wave slots keyed on (68h-7Fh bit 7), 105h (NEW,
NEW2), the FM channels keyed on (B0h-B8h bit 5, both banks) and the outputs (C0h-C8h bits 5-4, bank 0).
"Music" is "yes" when the FM is written in every whole second while a tune is asked for (from a request 01h-EFh
to the next stop or fade, F0h-FFh), F8h does not mute it and the outputs are on; "effects only" otherwise. "0-s"
counts the seconds of those spans with no FM write.
"""
import statistics
import sys


def runs(path):
    cur = None
    for line in open(path):
        w = line.split()
        if not w:
            continue
        if w[0] == "RUN":
            if cur:
                yield cur
            cur = {"tag": w[1], "ram": w[3], "chip": line.split("chip", 1)[1].split("ramsize")[0].strip(),
                   "new": [], "mq": []}
        elif cur is None:
            continue
        elif w[0] == "NEW":
            cur["new"].append(float(w[1]))
        elif w[0] == "MQ":
            cur["mq"].append((float(w[1]), w[2]))
        elif w[0] in ("FMS", "WVS"):
            cur[w[0]] = [int(x) for x in w[1:]]
        elif w[0] == "END":
            cur["end"] = dict(zip(w[2::2], w[3::2]))
        elif w[0] in ("WVR", "FMR"):
            cur[w[0]] = bytes.fromhex(w[1])
    if cur:
        yield cur


def main():
    print("tag   ram chip            snd_init(s)          first MQ  FM-attract  0-s  med  wave  "
          "opl_on fix on run busy  F8 F9 t00 t01 wkey 105 fmkey out  music")
    for r in runs(sys.argv[1]):
        fms, wvs = r.get("FMS", []), r.get("WVS", [])
        t0 = int(r["new"][0]) if r["new"] else 0
        spans, on = [], None
        for tq, v in r["mq"] + [(float(len(fms)), "FF")]:
            if on is not None and int(v, 16) >= 0xF0:
                spans.append((on, tq)); on = None
            elif int(v, 16) < 0xF0 and on is None:
                on = tq
        secs = [s for a, b in spans for s in range(int(a) + 1, min(int(b), len(fms)))]
        zero = sum(1 for s in secs if fms[s] == 0)
        med = statistics.median([fms[s] for s in secs]) if secs else 0
        wv, fm = r.get("WVR", bytes(256)), r.get("FMR", bytes(512))
        wkey = sum(1 for s in range(24) if wv[0x68 + s] & 0x80)
        fkey = sum(1 for b in (0, 0x100) for c in range(9) if fm[b + 0xB0 + c] & 0x20)
        outs = sum(1 for c in range(9) if fm[0xC0 + c] & 0x30)
        e = r.get("end", {})
        muted = (wv[0xF8] & 7) == 7 and (wv[0xF8] >> 3 & 7) == 7
        music = "yes" if r["mq"] and zero == 0 and not muted and outs else "EFFECTS ONLY"
        print(f"{r['tag']:5} {r['ram']:3} {r['chip'][:15]:15} {' '.join(f'{x:.2f}' for x in r['new'])[:20]:20} "
              f"{(r['mq'][0][0] if r['mq'] else 0):8.2f} {sum(fms[t0:]):10} {zero:4} {med:4.0f} {sum(wvs):5}  "
              f"{e.get('opl_on', '?'):6} {e.get('op_fix', '?'):3} {e.get('op_on', '?'):2} {e.get('SND_RUN', '?'):3} "
              f"{e.get('V9_BUSY', '?'):4}  {wv[0xF8]:02X} {wv[0xF9]:02X} {wv[0]:02X}  {wv[1]:02X}  {wkey:4} "
              f"{fm[0x105]:02X}  {fkey:5} {outs:3}  {music}")
        print("      MQ:", " ".join(f"{t:.1f}:{v}" for t, v in r["mq"][:12]))


if __name__ == "__main__":
    main()
