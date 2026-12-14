#!/usr/bin/env python3
"""tools/v9k/m2ts2/snd_cmp.py (m2ts2, 2026-12-14): tools/v9k/m2ts2/snd_pl.tcl's snapshots read: for each course, from
fl_rs's entry on, each snapshot's audible state (PSG: a channel with volume > 0 and its tone or noise on, or in envelope
mode; SCC: enabled with volume > 0; MSX-MUSIC: key on with volume < 15; the MoonSound's FM: B0h-B8h key on in either
array; its wave: 68h-7Fh key on), then course against course (A B pairs): the snapshots of the same tag after fl_rs
in order, register for register (the chips' whole state; the wave RAM by its CRC).

Usage: snd_cmp.py SND.TXT [A:B ...]"""
import sys


def parse(path):
    out = {}
    for ln in open(path):
        p = [x.strip() for x in ln.split("|")]
        h = p[0].split()
        if len(h) < 4 or h[0] != "N":
            continue
        d = {"tag": h[1], "t": float(h[3])}
        for f in p[1:]:
            k, _, v = f.partition(" ")
            d[k] = v.strip()
        out.setdefault(int(h[2]), []).append(d)
    return out


def hb(s):
    return None if s in ("-", "") else bytes.fromhex(s)


def audible(d):
    a = []
    p = hb(d["psg"])
    if p:
        for c in range(3):
            v = p[8 + c]
            on = not (p[7] >> c) & 1 or not (p[7] >> (c + 3)) & 1
            if (v & 0x10) or (v & 0x0F and on):
                a.append(f"PSG{c} v{v:02x}{'' if on else ' dc'}")
            elif v & 0x0F:
                a.append(f"PSG{c} dc{v & 15}")
    s = hb(d["scc"])
    if s:
        for c in range(5):
            if (s[0x0F] >> c) & 1 and s[0x0A + c] & 0x0F:
                a.append(f"SCC{c} v{s[0x0A + c] & 15}")
    m = hb(d["mm"])
    if m:
        for c in range(9):
            if m[0x20 + c] & 0x10 and (m[0x30 + c] & 0x0F) != 15:
                a.append(f"MM{c}")
    f = hb(d["fm"])
    if f:
        for arr in (0, 256):
            for c in range(9):
                if f[arr + 0xB0 + c] & 0x20:
                    a.append(f"FM{arr // 256}.{c}")
    w = hb(d["wv"])
    if w:
        for c in range(24):
            if w[0x68 + c] & 0x80:
                a.append(f"WV{c}")
    return a


def main(argv):
    snaps = parse(argv[0])
    for cn, ss in sorted(snaps.items()):
        i0 = next((i for i, d in enumerate(ss) if d["tag"] == "fl_rs"), None)
        if i0 is None:
            continue
        print(f"course {cn}:")
        for d in ss[i0:]:
            a = audible(d)
            print(f"  {d['tag']:7s} {d['t']:9.4f} s  {(d['t'] - ss[i0]['t']) * 1000:7.1f} ms  "
                  f"{'silent' if not a else 'sounding: ' + ' '.join(a)}")
    for pair in argv[1:]:
        a, b = (int(x) for x in pair.split(":"))
        sa = [d for d in snaps[a] if d["t"] >= next(x["t"] for x in snaps[a] if x["tag"] == "fl_rs")]
        sb = [d for d in snaps[b] if d["t"] >= next(x["t"] for x in snaps[b] if x["tag"] == "fl_rs")]
        print(f"course {a} against {b}:")
        for tag in ("si_out", "s30", "tick1"):
            xa = [d for d in sa if d["tag"] == tag]
            xb = [d for d in sb if d["tag"] == tag]
            if not xa or not xb:
                print(f"  {tag}: missing ({len(xa)}, {len(xb)})")
                continue
            da, db = xa[-1], xb[-1]
            diff = [k for k in ("psg", "scc", "mm", "fm", "wv", "wram") if da.get(k) != db.get(k)]
            print(f"  {tag} (the last after fl_rs: {len(xa)} and {len(xb)} of them): "
                  f"{'every chip equal' if not diff else 'differ: ' + ' '.join(diff)}")
            for k in diff:
                x, y = hb(da[k]) or b"", hb(db[k]) or b""
                print(f"    {k}: " + " ".join(f"{i:02x}:{x[i]:02x}/{y[i]:02x}" for i in range(min(len(x), len(y))) if x[i] != y[i])[:300])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
