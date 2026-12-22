#!/usr/bin/env python3
"""mkfront.py CONV OUT (om0, 2026-12-22): the front's two large pictures as ZX0 streams for the ends of the effects' banks (msx/v9k/v9zt.asm unpacks them into segments of the machine's
memory mapper, 16 KiB each):
- the attract's film, CONV/film1.bin and film2.bin one after the other (tools/msxfilm.py), cut into pieces of 16 KiB: OUT/ztF0.zx0 to ztF5.zx0;
- the title, CONV/title.bin (tools/msxfront.py: 212 lines of 128 bytes, three quarters of them 0), as a film of its own: a run of bytes (msx/far3.asm fr_film's command 03) wherever it is
  not black, the rest left to the VDP's clear: OUT/ztT0.zx0. It is unpacked while the front's clock waits (msx/v9k/v9boot.asm v9b_ftw), so the packer takes fewer and longer copies
  (PENALTY): 4.9 KB in place of 3.1, in half the time.
Every stream is unpacked again here and held against its bytes, the title's runs against its picture."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import zx0  # noqa: E402

SEG = 0x4000
FILM_N = 6                                                                  # (msx/v9k/v9zt.asm zt_tf)
GAP = 12                                                                    # so many bytes of 0 end a run: as long to write as a new run is to begin
PENALTY = {"F": 0, "T": 36}                                                 # (tools/zx0.py: bits a copy costs more)


def runs(pic, gap=GAP):
    """[(address, bytes)] wherever PIC is not 0, at most 255 bytes each"""
    out, i = [], 0
    while True:
        while i < len(pic) and not pic[i]:
            i += 1
        if i == len(pic):
            return out
        end = k = i
        while k < len(pic) and k - end < gap:
            k += 1
            if pic[k - 1]:
                end = k
        out += [(a, pic[a:min(a + 255, end)]) for a in range(i, end, 255)]
        i = end


def title_film(pic):
    """the title as the film's commands: 03, A16-A14, A13-A8, A7-A0, n, the n bytes; 00 the end"""
    return b"".join(bytes((3, a >> 14, a >> 8 & 0x3F, a & 0xFF, len(b))) + b for a, b in runs(pic)) + b"\0"


def played(film, size):
    """the picture that such a film leaves on black"""
    pic, i = bytearray(size), 0
    while film[i] == 3:
        a, n = film[i + 1] << 14 | film[i + 2] << 8 | film[i + 3], film[i + 4]
        pic[a:a + n] = film[i + 5:i + 5 + n]
        i += 5 + n
    if film[i] or i + 1 != len(film) or len(pic) != size:
        raise ValueError("the title's film: not runs and an end")
    return bytes(pic)


def pieces(film, title):
    """{name: bytes}, each for a segment"""
    cut = [film[i:i + SEG] for i in range(0, len(film), SEG)]
    if len(cut) != FILM_N:
        raise ValueError(f"the film: {len(film)} bytes are {len(cut)} pieces, not {FILM_N} (msx/v9k/v9zt.asm zt_tf)")
    t = title_film(title)
    if played(t, len(title)) != title or len(t) > SEG:
        raise ValueError(f"the title's runs ({len(t)} bytes) do not give its picture, or are over a segment")
    return {**{f"ztF{i}": c for i, c in enumerate(cut)}, "ztT0": t}


def packed(a):
    name, data = a
    z = zx0.pack(data, penalty=PENALTY[name[2]])
    if zx0.unpack(z) != data:
        raise ValueError(f"{name}: the stream does not give its bytes back")
    return name, z


def main():
    conv, out = Path(sys.argv[1]), Path(sys.argv[2])
    p = pieces((conv / "film1.bin").read_bytes() + (conv / "film2.bin").read_bytes(), (conv / "title.bin").read_bytes())
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        got = dict(ex.map(packed, p.items()))
    for name, z in got.items():
        (out / f"{name}.zx0").write_bytes(z)
    print(f"{out}: the film {sum(len(p[n]) for n in p if n[2] == 'F')} bytes in {sum(len(got[n]) for n in p if n[2] == 'F')}, the title "
          f"{(conv / 'title.bin').stat().st_size} as {len(p['ztT0'])} in {len(got['ztT0'])}")


if __name__ == "__main__":
    main()
