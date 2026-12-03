#!/usr/bin/env python3
"""Builds the map 1 viewer ROM (K3a, 2026-11-30): `make v9view`.

    mkv9view.py VIEW.asm V9TEST.asm CAPTURE MAP1DIR OUTDIR

The viewer replays MAME's run of map 1 (tools/v9k/mamev9k.lua's capture) on the V9990 in P1, one arcade frame a
V9990 frame, from the round's first tick to TICK_LAST (the street, then ED-209 at the boss point):
- layer A = the front, layer B = the back (tools/v9k/v9layers.py), their columns streamed into the 64 x 64 name
  tables (a world column at (column mod 64), rows ROW0..ROW0+NROWS-1: the window's), each frame's scroll the
  arcade's own registers (9 bits, the back at a quarter of the front's moves: the parallax);
- the sprites: each tick's whole MXC06 list as V9990 sprites (tools/v9k/v9sprites.py's cells; the arcade's last
  entry on top becomes sprite 0; a cell drawn flipped is its flipped copy), the cells kept in the 256-cell window at
  30000h by a cache (the farthest next use goes first, never a cell the screen shows or the next tick needs), each
  upload done a frame before the table that uses it;
- the window: the V9990's line 0 is the arcade's raster line 36 (tools/v9k/v9conv.py WIN_TOP).
K0's routines (msx/v9k/v9test.asm, p2_slot to frames: the datasheet's rules) are taken from V9TEST.asm as they are.
The ROM: 2 MiB Konami SCC; code and tables in banks 0-1 (4000h-7FFFh); the stores (patterns, columns, cells) in
banks from 3, read at 8000h (never bank 3Fh there: the SCC's); the stream of frame records read at A000h.
The dumps (game_v9view.frames: the ROM's v9_frame = record + 1): the previews' frames and every GIF_STEP-th frame of
GIF_FRAMES from the first move. Writes OUTDIR/game_v9view.rom, .labels, .frames, v9view_full.asm, v9view.json.
"""
import bisect
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v9conv as V  # noqa: E402
from mkv9test import pack4, regs  # noqa: E402

ROM_SIZE = 2 * 1024 * 1024
BANK = 8192
FIRST_STORE_BANK = 3
ROW0 = (V.CAM_Y + V.WIN_TOP) // 8                     # A: world rows 36-63, the window's lines 292-503
NROWS = (V.CAM_Y + V.WIN_TOP + V.WIN_H - 1) // 8 - ROW0 + 1
ROW0_B = ROW0 - 32                                    # (TM3F) B: name rows 4-30, its scroll Y 36 (bit 8 clear: a core
                                                      # that drops SCBY's bit 8 shows them right); A keeps rows 36-62
TICK_LAST = 1400
SLOTS = 256
HIDDEN = [0xE0, 0, 0, 0x10]                             # lines 225-240 (off the 212), disabled
TARGETS = (256, 512, 768, 1024, 1280, 1536)             # the previews' camera x
GIF_FRAMES, GIF_STEP = int(os.environ.get("V9K_GIF", "0")), 4   # K3a's parallax GIF: V9K_GIF=900
SHUTTER = 60                                            # the previews start after the round's shutter (66 frames)


def vram_image(pats):
    """Patterns in P1's layout: 32 a row of 8 lines of 128 bytes."""
    rows = (len(pats) + 31) // 32
    img = bytearray(rows * 1024)
    for p, pat in enumerate(pats):
        for ln in range(8):
            a = (p // 32) * 1024 + ln * 128 + (p % 32) * 4
            img[a:a + 4] = bytes(pack4([int(v) for v in pat[ln]]))
    return bytes(img)


class Stores:
    """The 8000h-page stores: data placed in banks from FIRST_STORE_BANK, nothing crossing a bank."""

    def __init__(self):
        self.banks = [bytearray()]

    def put(self, data):
        if len(self.banks[-1]) + len(data) > BANK:
            self.banks.append(bytearray())
        b = self.banks[-1]
        at = len(b)
        b += data
        return FIRST_STORE_BANK + len(self.banks) - 1, 0x8000 + at

    def blob(self, data, vram):
        """A big upload: whole banks of its own; (bank, A, DE, count) records."""
        if self.banks[-1]:
            self.banks.append(bytearray())
        recs = []
        for i in range(0, len(data), BANK):
            if i:
                self.banks.append(bytearray())
            chunk = data[i:i + BANK]
            self.banks[-1] += chunk
            a = vram + i
            recs.append((FIRST_STORE_BANK + len(self.banks) - 1, a >> 16, a & 0xFFFF, len(chunk)))
        self.banks.append(bytearray())
        return recs


def main(argv):
    if len(argv) != 6:
        sys.exit(__doc__)
    asm, v9test, cap, m1, out = argv[1], argv[2], Path(argv[3]), Path(argv[4]), Path(argv[5])
    out.mkdir(parents=True, exist_ok=True)
    L = np.load(m1 / "layers.npz")
    S = np.load(m1 / "sprites.npz")
    H = np.load(m1 / "hud.npz", allow_pickle=True)         # K3b: the HUD's sprites and swaps (tools/v9k/v9hud.py)
    hud_t = [int(t) for t in H["dumps"]]
    swaps = json.loads(str(H["swaps"][0]))
    cam = V.camera(cap)
    ticks = V.read_ticks(cap)
    keys = {tuple(int(v) for v in k): i for i, k in enumerate(S["keys"])}
    bank_of = S["bank_of"]
    frames = cam[(cam[:, 1] >= 0) & (cam[:, 1] <= TICK_LAST)]
    st = Stores()
    blobs = st.blob(vram_image(L["front_pat"]), 0x00000) + st.blob(vram_image(L["back_pat"]), 0x40000)
    colref = {}
    for layer, cols, box in ((0, L["front_cols"], L["front_box"]), (1, L["back_cols"], L["back_box"])):
        c0 = int(box[0]) // 8
        r0 = ROW0 - int(box[1]) // 8
        for c in range(cols.shape[0]):
            data = b"".join(int(cols[c, r0 + i]).to_bytes(2, "little") for i in range(NROWS))
            colref[(layer, c0 + c)] = st.put(data)
    # the sprites: each tick's table and the cells it needs
    seq = sorted({int(t) for t in frames[:, 1]})
    sat, need = {}, {}
    over16 = 0
    for t in seq:
        spr = []
        for cid, x, y, b in H["sprites"][max(0, bisect.bisect_right(hud_t, t) - 1)]:   # the HUD first: on top
            spr.append((("H", int(cid), int(b)), int(x), int(y)))
        for code, p, fx, fy, x, y in reversed(V.cells_of(ticks[t][2])):
            line = y - V.WIN_TOP
            if line <= -16 or line >= V.WIN_H or x <= -16 or x >= 256:
                continue
            spr.append(((code % 4096, p, int(fx), int(fy)), x, line))
        over16 += max(0, len(spr) - 125)
        sat[t] = spr[:125]
        need[t] = {k for k, _, _ in sat[t]}
    uses = {}
    for i, t in enumerate(seq):
        for k in need[t]:
            uses.setdefault(k, []).append(i)
    cellref, slot_of, slots, uploads = {}, {}, [None] * SLOTS, {}
    for i, t in enumerate(seq):
        keep = need[t] | (need[seq[i - 1]] if i else set())
        for k in sorted(need[t] - set(slot_of), key=str):
            if None in slots:
                s = slots.index(None)
            else:
                def nxt(s):
                    u = uses[slots[s]]
                    j = bisect.bisect_right(u, i)
                    return u[j] if j < len(u) else 1 << 30
                s = max((s for s in range(SLOTS) if slots[s] not in keep), key=nxt)
                del slot_of[slots[s]]
            slots[s] = k
            slot_of[k] = s
            if k not in cellref and k[0] == "H":
                c = H["cells"][k[1]]
                cellref[k] = st.put(bytes(b for row in c for b in pack4([int(v) for v in row])))
            if k not in cellref:
                code, p, fx, fy = k
                c = S["v9"][keys[(code, p)]]
                c = c[::-1] if fy else c
                c = c[:, ::-1] if fx else c
                cellref[k] = st.put(bytes(b for row in c for b in pack4([int(v) for v in row])))
            uploads.setdefault(i, []).append((s, k))
        sat[t] = [(slot_of[k], x, line, k) for k, x, line in sat[t]]
    # the stream
    first = {}
    for r, f in enumerate(frames):
        first.setdefault(int(f[1]), r)
    up_at = {}
    for i, ups in uploads.items():           # a tick's cells a record before its first frame
        up_at.setdefault(first[seq[i]] - 1 if i else 0, []).extend(ups)
    ring = {0: [None] * 64, 1: [None] * 64}
    stream, cur, prev_n, cur_tick = [], bytearray(), 125, None
    ncols = nups = 0
    for r, (fr, t, fx, bx, fxw, bxw) in enumerate(frames):
        rec = bytearray([1, fx & 7, fx >> 3, bx & 7, bx >> 3])
        if t != cur_tick:
            ents = []
            for s, x, line, k in sat[t]:
                bk = k[2] if k[0] == "H" else int(bank_of[k[1]])
                ents += [(line - 1) & 0xFF, s, x & 0xFF, (bk << 6) | ((x >> 8) & 3)]
            n = len(ents) // 4
            ents += HIDDEN * max(0, prev_n - n)
            prev_n, cur_tick = n, t
            rec += bytes([len(ents) // 4]) + bytes(ents)
        else:
            rec += bytes([0xFF])
        cw = []
        for layer, w in ((0, int(fxw)), (1, int(bxw))):
            for c in range(w // 8 - 1, (w + 255) // 8 + 3):
                if (layer, c) in colref and ring[layer][c % 64] != c:
                    ring[layer][c % 64] = c
                    bank, addr = colref[(layer, c)]
                    cw += [(c % 64) | (0x80 if layer else 0), bank, addr & 0xFF, addr >> 8]
        rec += bytes([len(cw) // 4]) + bytes(cw)
        ncols += len(cw) // 4
        ul = []
        for s, k in up_at.get(r, []):
            bank, addr = cellref[k]
            ul += [s, bank, addr & 0xFF, addr >> 8]
        assert len(ul) // 4 < 256
        rec += bytes([len(ul) // 4]) + bytes(ul)
        nups += len(ul) // 4
        if len(cur) + len(rec) + 1 > BANK:
            cur.append(2)
            stream.append(cur)
            cur = bytearray()
        cur += rec
    cur.append(0)
    stream.append(cur)
    store_banks = [bytes(b) for b in st.banks]
    while store_banks and not store_banks[-1]:
        store_banks.pop()
    last_store = FIRST_STORE_BANK + len(store_banks) - 1
    assert last_store < 0x3F, f"the stores reach bank {last_store}: 3Fh at 9000h is the SCC's"
    s_bank0 = last_store + 1
    # the previews and the GIF's frames
    snap_ticks = [t for t in seq if t % 20 == 0 and t >= SHUTTER and (cap / "snap" / f"t{t:05d}.png").exists()]
    camx = {t: ticks[t][0] for t in seq}
    picks = []
    for tx in TARGETS:
        if tx == TARGETS[-1]:
            boss = [t for t in snap_ticks if camx[t] == tx and any(p == 1 for _, p, *_ in V.cells_of(ticks[t][2]))]
            t = boss[-1] if boss else min(snap_ticks, key=lambda t: abs(camx[t] - tx))
        else:
            t = min(snap_ticks, key=lambda t: (abs(camx[t] - tx), t))
        rs = [r for r, f in enumerate(frames) if f[1] == t]
        cand = [r for r in (rs[0] - 1, rs[0], rs[-1], rs[-1] + 1) if 0 <= r < len(frames)]
        picks.append({"target": tx, "tick": t, "cam_x": camx[t], "records": cand, "dumps": [r + 1 for r in cand],
                      "arcade_frames": [int(frames[r, 0]) for r in cand]})
    moving = int(np.nonzero(np.diff(frames[:, 4]))[0][0])
    gif = list(range(moving + 1, min(len(frames), moving + 1 + GIF_FRAMES), GIF_STEP))
    dumps = sorted({d for p in picks for d in p["dumps"]} | {r + 1 for r in gif})
    # the source
    lib = open(v9test).read()
    lib = lib[lib.index("p2_slot:"):lib.index("b1_draw:")]
    # K3b: the line interrupt's handler writes R#14 through P#4 and P#3, so the main code's register runs are kept
    # whole: v9_wadr with interrupts off (K0's rule 8). The bench's copy is untouched.
    i = lib.index("v9_wadr:")
    j = lib.index("\n", i) + 1
    k = lib.index("        ret\n", j)
    lib = lib[:j] + "        di\n" + lib[j:k] + "        ei\n" + lib[k:]
    f0, b0 = int(frames[0, 2]), int(frames[0, 3])
    banks = np.array(S["banks"])
    banks[0], banks[1] = L["bank0"], L["bank1"]          # K3b: the layers' banks as this window's v9layers ordered them
    pal = banks.reshape(64, 3)
    scene = dict(mode="P1", scroll_a=(f0, V.CAM_Y + V.WIN_TOP), scroll_b=(b0, V.CAM_Y + V.WIN_TOP), bank_a=1,
                 bank_b=0, backdrop=0, prx=0, pry=0)
    D = ["", "; --- generated by tools/v9k/mkv9view.py", f"S_BANK0: equ {s_bank0}", f"NROWS:   equ {NROWS}",
         f"NT_A_HI: equ 0{(0x7C000 + ROW0 * 128) >> 8 & 0xFF:02X}h", f"NT_B_HI: equ 0{(0x7E000 + ROW0_B * 128) >> 8 & 0xFF:02X}h",
         "", "; --- K0's routines (msx/v9k/v9test.asm, taken by the build)", lib]
    D += ["pal_tab: db " + ",".join(str(int(v)) for v in pal.reshape(-1))]
    D += [f"IL_MID:  equ {int(H['il'][0])}", f"IL_LOW:  equ {int(H['il'][1])}"]
    for name in ("blank", "mid", "low"):                    # the swaps: runs of (R#14, 3n, the bytes)
        rs = swaps[name]
        D += [f"sw_{name}: db {len(rs)}"]
        D += [f"        db {((b * 16 + e0) * 4) & 0xFF},{3 * len(c)}," + ",".join(str(int(v)) for rgb in c for v in rgb)
              for b, e0, c in rs]
    D += ["rg_off:  db " + ",".join(str(v) for v in regs(scene, False))]
    D += ["rg_on:   db " + ",".join(str(v) for v in regs(scene, True))]
    D += ["blobs:"] + [f"        db {b},{a}\n        dw 0{de:04X}h,{n}" for b, a, de, n in blobs] + ["        db 0"]
    full = out / "v9view_full.asm"
    full.write_text(open(asm).read() + "\n".join(D) + "\n")
    binp, labels = out / "v9view.bin", out / "game_v9view.labels"
    r = subprocess.run(["z80asm", "-o", str(binp), "--label=" + str(labels), str(full)], capture_output=True, text=True)
    if r.returncode:
        sys.exit("mkv9view: z80asm failed:\n" + r.stdout + r.stderr)
    code = binp.read_bytes()
    assert len(code) <= 2 * BANK, f"the code takes {len(code)} bytes, over banks 0-1"
    rom = bytearray(b"\xff" * ROM_SIZE)
    rom[:len(code)] = code
    for i, b in enumerate(store_banks):
        rom[(FIRST_STORE_BANK + i) * BANK:(FIRST_STORE_BANK + i) * BANK + len(b)] = b
    for i, b in enumerate(stream):
        assert len(b) <= BANK
        rom[(s_bank0 + i) * BANK:(s_bank0 + i) * BANK + len(b)] = b
    assert s_bank0 + len(stream) <= ROM_SIZE // BANK
    (out / "game_v9view.rom").write_bytes(bytes(rom))
    (out / "game_v9view.frames").write_text(" ".join(str(d) for d in dumps) + "\n")
    info = {"records": len(frames), "ticks": [seq[0], seq[-1]], "arcade_frames": [int(frames[0, 0]), int(frames[-1, 0])],
            "code_bytes": len(code), "store_banks": [FIRST_STORE_BANK, last_store], "stream_banks": [s_bank0, s_bank0 + len(stream) - 1],
            "stream_bytes": sum(len(b) for b in stream), "cells_in_store": len(cellref), "uploads": nups, "column_writes": ncols,
            "sprites_over_125": over16, "rom_banks_used": s_bank0 + len(stream), "previews": picks, "gif_dumps": [r + 1 for r in gif],
            "gif_step": GIF_STEP, "dumps": len(dumps), "window_rows": [ROW0, ROW0 + NROWS - 1], "window": V.WIN,
            "win_top": V.WIN_TOP, "hud_lines": [V.HUD_TOP, V.HUD_BOT], "il": [int(v) for v in H["il"]],
            "hud_cells": int(len(H["cells"])), "swaps": {k: [(b, e0, len(c)) for b, e0, c in v] for k, v in swaps.items()}}
    (out / "v9view.json").write_text(json.dumps(info, indent=1))
    print(f"mkv9view: {out}/game_v9view.rom: {len(frames)} frames (ticks {seq[0]}-{seq[-1]}), code {len(code)} bytes, "
          f"stores banks {FIRST_STORE_BANK}-{last_store}, stream banks {s_bank0}-{s_bank0 + len(stream) - 1}, "
          f"{len(cellref)} cells, {nups} uploads, {ncols} column writes, {len(dumps)} dumps; previews "
          f"{[(p['tick'], p['cam_x'], p['dumps']) for p in picks]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
