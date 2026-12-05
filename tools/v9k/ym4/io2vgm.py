#!/usr/bin/env python3
"""tools/v9k/ym4/io2vgm.py (YM4, 2026-12-05): FM register writes into a VGM file (v1.71) for MAME's vgmplay, which
plays them on its ymfm chips (-wavwrite): the same writes heard through another model than the one that recorded them.
  io2vgm.py arc SOUND.TXT OUT.vgm ym3812   the arcade's YM3812 writes (the 'opl' lines of tools/mamesound.lua's or
                                           tools/mameplayer.lua's sound.txt; offset 0 the select, 1 the data) on a
                                           YM3812 at the arcade's 3 MHz: the control
  io2vgm.py arc SOUND.TXT OUT.vgm ymf278b  the same writes on a YMF278B's FM (33.8688 MHz) as msx/opl4/player.asm sets
                                           it: 105h = 03h (NEW, NEW2) first, C0h-C8h with the outputs A and B (| 30h),
                                           only 20h-95h, A0h-B8h and C0h-C8h passed (01h-08h, BDh and E0h-F5h dropped,
                                           as the port's streams drop them); the F-numbers as written (the pitch about
                                           3 semitones high: the OPL4's FM runs at 49,516 Hz, the arcade's at 41,667)
  io2vgm.py msx IO.LOG OUT.vgm             the port's writes to C4h-C7h (tools/v9k/ym4/h4io.tcl's log) on a YMF278B
(YM4: MAME 0.289's vgmplay machine does not start here: it requires chip ROMs that are not present, ym2413_instruments.bin,
ym2608_adpcm_rom.bin and dl-1425.bin; the VGM files wait for a model that runs.)"""
import sys


def arc_events(path, chip):
    ev, sel = [], 0
    if chip == "ymf278b":
        ev.append((0.0, 1, 0x05, 0x03))
    for line in open(path):
        p = line.split()
        if len(p) < 5 or p[2] != "opl":
            continue
        t, off, v = float(p[0]), int(p[3]), int(p[4], 16)
        if off == 0:
            sel = v
            continue
        if chip == "ym3812":
            ev.append((t, 0, sel, v))
        elif 0x20 <= sel <= 0x95 or 0xA0 <= sel <= 0xB8:
            ev.append((t, 0, sel, v))
        elif 0xC0 <= sel <= 0xC8:
            ev.append((t, 0, sel, v | 0x30))
    return ev


def msx_events(path):
    ev, sel = [], [0, 0]
    for line in open(path):
        p = line.split()
        if len(p) != 3:
            continue
        t, port, v = float(p[0]), int(p[1], 16) & 0xFF, int(p[2], 16)  # the log has OUT (C)'s 16-bit address
        if port in (0xC4, 0xC6):
            sel[(port - 0xC4) // 2] = v
        elif port in (0xC5, 0xC7):
            ev.append((t, (port - 0xC5) // 2, sel[(port - 0xC5) // 2], v))
    return ev


def wait(data, n):
    while n > 0:
        k = min(0xFFFF, n)
        data += bytes([0x61]) + k.to_bytes(2, "little")
        n -= k


def write_vgm(ev, out, chip):
    data, cur = bytearray(), 0
    for t, port, r, v in ev:
        s = max(0, int(round(t * 44100)))
        if s > cur:
            wait(data, s - cur)
            cur = s
        data += bytes([0x5A, r, v]) if chip == "ym3812" else bytes([0xD0, port, r, v])
    wait(data, 44100)
    cur += 44100
    data += b"\x66"
    hdr = bytearray(0x100)
    hdr[0:4] = b"Vgm "
    def put(o, x): hdr[o:o + 4] = x.to_bytes(4, "little")
    put(0x08, 0x171); put(0x18, cur); put(0x34, 0x100 - 0x34)
    if chip == "ym3812":
        put(0x50, 3000000)
    else:
        put(0x60, 33868800)
    put(0x04, len(hdr) + len(data) - 4)
    open(out, "wb").write(hdr + data)
    print("%s: %d writes, %.1f s" % (out.split("/")[-1], len(ev), cur / 44100))


if __name__ == "__main__":
    mode, src, out = sys.argv[1:4]
    if mode == "arc":
        chip = sys.argv[4]
        write_vgm(arc_events(src, chip), out, chip)
    else:
        write_vgm(msx_events(src), out, "ymf278b")
