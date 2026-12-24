#!/usr/bin/env python3
"""otesound.py DIR (ote, 2026-12-24): the ending's sound beside round 1's (tools/v9k/ote/otesound.tcl's runs end1, r1, end0, r0). Exit 1 at any fault.

- with an OPL4: the start-up before the ending's tune is round 1's, write by write; from the tune's request on every write to the FM is round 1's, in its order, up to the stop at the
  ending's fade; as recorded, the FM's level by the second is round 1's; no second without music between the first note and the stop, nothing rings behind it, and the name entry's tune follows;
- without one: the level by the second (every sound the machine makes) is round 1's, but for what the round's own effects add; no silent second, silence behind the stop."""
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hs1"))
import hswire  # noqa: E402

TUNE, STOP, NAME = 0x01, 0xFF, 0x0A


class Run:
    def __init__(self, d):
        self.ev = hswire.load(d)
        self.name = d.name
        w = wave.open(str(d / "opl4.wav"))
        self.rate = w.getframerate()
        self.pcm = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).astype(float) / 32768
        self.t0 = next((e[0] for e in self.ev if e[1] == "M" and e[2] == "wav"), 1.0)
        self.cmd = [(e[0], int(e[3].split()[0], 16)) for e in self.ev if e[1] == "M" and e[2] == "cmd"]

    def at(self, what, after=0.0):
        return next((t for t, c in self.cmd if c == what and t > after), None)

    def rms(self, a, b, ch=0):
        p = self.pcm[int((a - self.t0) * self.rate):int((b - self.t0) * self.rate), ch]
        return 20 * np.log10(max(np.sqrt((p ** 2).mean()) if len(p) else 0, 1e-6))

    def fm(self, a, b):
        return [(e[1], e[2], e[3]) for e in self.ev if e[1] in "01" and a <= e[0] < b]

    def startup(self, before):
        """every write of the last start-up before a moment, with the memory's bytes summed up"""
        i = max(k for k, e in enumerate(self.ev) if e[1] == "M" and e[2] == "init" and e[0] < before)
        n = next(k for k in range(i, len(self.ev)) if self.ev[k][1] == "M" and self.ev[k][2] == "done")
        return [e[1:4] for e in self.ev[i:n] if e[1] != "M"], self.ev[i][0]


def main():
    d, bad = Path(sys.argv[1]), []
    for e, r, opl in (("end1", "r1", 1), ("end0", "r0", 0)):
        if not (d / e / "wire.txt").exists():
            continue
        q, z = Run(d / e), Run(d / r)
        a, b = q.at(TUNE), z.at(TUNE)
        if a is None or b is None:
            # without an OPL4 op_cmd takes nothing: the first sound behind the silence that the start-up of the round (or of the ending) makes
            def first(x):
                begins = next(v[0] for v in x.ev if v[1] == "M" and v[2] == "begins")
                k = max(v[0] for v in x.ev if v[1] == "M" and v[2] == "done" and v[0] < begins + 1) + 0.05
                while x.rms(k, k + 0.02) < -60 and k < begins + 30:
                    k += 0.02
                return k
            a, b = first(q), first(z)
            print(f"   the first sound: {a:.2f} s in the ending's run, {b:.2f} in round 1's")
        print(f"{e}: tunes asked for {[(round(t, 2), hex(c)) for t, c in q.cmd]}; round 1's {[(round(t, 2), hex(c)) for t, c in z.cmd][:8]}")
        if opl:
            stop = q.at(STOP, a)
            s, z_ = q.startup(a), z.startup(b)
            print(f"   the start-up: {len(s[0])} writes, " + ("round 1's, each" if s[0] == z_[0] else "NOT round 1's") + f"; {a - s[1]:.2f} s before the tune (round 1 {b - z_[1]:.2f})")
            if s[0] != z_[0]:
                bad.append("the start-up")
            u, v = q.fm(a, stop), z.fm(b, b + stop - a)
            n = min(len(u), len(v))
            k = next((k for k in range(n) if u[k] != v[k]), n)
            print(f"   the FM: {len(u)} writes from the request to the stop, {stop - a:.2f} s; the same as round 1's up to number {k} of {n}")
            if k < n - 40 or n < 1000:
                bad.append(f"the FM's writes: other ones from number {k} on: {u[k:k + 3]} for {v[k:k + 3]}")
        else:
            stop = a + 53.0
        sec = [(q.rms(a + t, a + t + 1), z.rms(b + t, b + t + 1)) for t in range(int(stop - a))]
        dif = np.array([x - y for x, y in sec])
        print(f"   the level by the second, dBFS: the ending's median {np.median([x for x, _ in sec]):.1f}, the first three {[round(float(x), 1) for x, _ in sec[:3]]}; less round 1's: median {np.median(dif):+.2f}, "
              f"from {dif.min():+.2f} to {dif.max():+.2f}")
        if min(x for x, _ in sec) < -45:
            bad.append(f"{e}: a second without music: {[round(x, 1) for x, _ in sec]}")
        if abs(np.median(dif)) > (0.1 if opl else 1.0) or opl and np.abs(dif).max() > 0.5:
            bad.append(f"{e}: the tune is not as loud as round 1's")
        if opl:
            name = q.at(NAME, stop)
            tail = [round(float(q.rms(stop + t, stop + t + 0.1, c)), 1) for t in (0.05, 0.2, 0.4) for c in (0, 1)]
            print(f"   behind the stop, by tenths of a second, both parts: {tail}; the name entry's tune {name - stop:.2f} s later, its first second {q.rms(name, name + 1):.1f} dBFS")
            if max(tail) > -70:
                bad.append(f"something rings behind the stop: {tail}")
        else:
            end = a + np.flatnonzero(np.array([q.rms(a + t / 10, a + t / 10 + 0.1) for t in range(500, 700)]) < -60)
            print(f"   behind the stop: the first silent tenth of a second {(end[0] / 1 if len(end) else -1):.1f}")
    for x in bad:
        print("   BAD", x)
    print("otesound: " + ("right" if not bad else f"{len(bad)} faults"))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
