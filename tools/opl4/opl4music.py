#!/usr/bin/env python3
"""S1a (docs/OPL4_STUDY.md section 8): the arcade's tunes for an OPL4's FM or an OPL3's, from MAME's capture
(tools/opl4/mameopl.lua, `make opl4tunes`): each tune's YM3812 writes as a stream of sequencer ticks with its
loop, played at the VBL by msx/opl4/player.asm.

  opl4music.py build <opl.txt> <out dir>
      <out dir>/opl4.bin, blob OPL (read at A000h-B7FFh: 6 KiB a bank, the MSX Pico+'s rule as the music's),
      <out dir>/opl4_tab.inc (the F-number tables for the OPL4's FM and an OPL3's, the constants) and
      <out dir>/opl4_report.txt; then the check below.
  opl4music.py check <opl.txt> <out dir>
      decodes opl4.bin as the player does and compares the chip's state after every tick with the
      arcade's YM3812 in the capture, over the intro and two passes of the loop.

What is kept (exact in the chip's state): every tick's writes but those that change nothing (the driver
rewrites a note's patch and its levels; an OPL register has no side effect but its value) and, within a
tick, but the last write of a register (writes 1 ms apart at most: the TL's 0, volume, level triple);
a channel's key changes all kept, in their order. Each tune's first tick writes the whole state (the
YM3812's at the command in MAME: the tune never depends on the one before it); at the loop's start the
registers whose value differs from the loop's end are written again.

The streams: a tune has one a channel (the YM3812's 9: its writes are each a channel's), so each voice's
repeats are found apart. A channel's items:
  00h          the end: on from its loop (the header's), else the channel is over
  01h-7Fh      0wwwnnnn: after w ticks (0-7; w 0: this tick) its n writes (1-15), then the tick ends
  80h n        n writes (1-255) now, the tick goes on
  81h-BFh      (A - 80h) ticks with no writes, this one included
  C0h-FFh w    a reference: the (A - BFh) items at w (a word: their linear position in the blob), then on
               after it (two levels at most: msx/opl4/player.asm keeps a channel's two returns)
A write: 00h-08h v: the channel's register (20h, 40h, 60h, 80h of its first operator, of its second;
C0h) = v; E0h-EFh: its key and block (B0h = low nibble << 2 | the F-number's high bits as written);
F0h-FFh i: its key and block, and F-number i of the chip's table (A0h its low bits, then B0h).
The F-numbers are the arcade's scaled for the chip's sample rate, the block kept (opl4cap.py Conv).
The blob is linear: tools/mkrom.py --opl puts it in the ROM's free room (empty banks, then free tails),
read at A000h-B7FFh, and gives the player the pages' table (opl4_pages.inc). Its header: a tune 40 bytes
in mus_q's order: the 9 channels' starts, their loops (FFFFh: none), the ticks a VBL x 4096 at 60 Hz and
at 50 Hz.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from opl4cap import ARC_FS, DEV_FS, parse, segments, opl_state  # noqa: E402

TUNES = [0x33, 0x38, 0x32, 0x3C, 0x31, 0x35, 0x37, 0x3A, 0x39, 0x3D, 0x3B]   # mus_q 1-10 (tools/msxmusic.py); (S1f) 11 the clear's jingle $3B (an effect without an OPL)
KNOWN_LOOP = {0x33: 2496, 0x38: 624, 0x31: 768, 0x35: 3432, 0x39: 2496, 0x37: 6240}
PAGE = 6144                     # A000h-B7FFh a bank
HDR = 40 * len(TUNES)
VBL = {60: 262 * 228 / 3_579_545, 50: 313 * 228 / 3_579_545}
MAX_DEPTH = 2                   # the player's returns a channel
MAX_ITEMS = 64


def tune_ticks(ev, cmds):
    """Each tune's ticks (lists of (reg, value)) from its first write, its init state and tick period."""
    out = {}
    for cmd, t0, tick0, irq0, seg, j in segments(ev, cmds):
        if cmd not in TUNES or cmd in out:
            continue
        opl = [e for e in seg if e[4] == "opl"]
        first = opl[0][2]
        n = opl[-1][2] - first          # (the last tick dropped: the next command may cut it)
        key = {}                        # (jy9) but not where it lets a key go and no command is near: $3C, the game over's, whose
        for e in opl:                   # last note (880 Hz, channel 1) rang on an OPL4 until the stop, 2.5 s after the arcade's
            if 0xB0 <= e[5] <= 0xB8:
                key.setdefault(e[2] - first < n, {})[e[5]] = e[6] & 0x20
        if any(key.get(True, {}).get(r) and not v for r, v in key.get(False, {}).items()) and not any(opl[-1][0] < c[0] < opl[-1][0] + 0.5 for c in cmds):
            n += 1
        ticks = [[] for _ in range(n)]
        for e in opl:
            if e[2] - first < n:
                ticks[e[2] - first].append((e[5], e[6]))
        tl = sorted({(e[2], e[0]) for e in seg if e[3] == 1})
        per = (tl[-1][1] - tl[0][1]) / (tl[-1][0] - tl[0][0])
        out[cmd] = (ticks, opl_state(ev, j), per)
    return out


def find_loop(cmd, ticks):
    seq = [tuple(t) for t in ticks]
    n = len(seq)
    cands = [KNOWN_LOOP[cmd]] if cmd in KNOWN_LOOP else range(16, n // 2)
    for c in cands:
        if c >= n:
            continue
        m = 0
        while m < n - c and seq[n - c - 1 - m] == seq[n - 1 - m]:
            m += 1
        if m >= min(n - c, 300) - 1 and m >= 40:
            return n - c - m, c
    return None, None


class Enc:
    """The arcade's writes to tokens, keeping only what changes the chip's state (see the docstring). A
    channel's F-number: FREQ (A0h and B0h) when it changes; KEY (B0h alone, the chip's F-number kept) when
    only the key or the block does: where the chip's F-number is known to be the arcade's (track: after the
    channel's first FREQ, as every change of it is written), also when the state is unknown (the loop's
    start: the same token is right after the intro and after the loop's end)."""

    def __init__(self, fidx):
        self.fidx = fidx
        self.st = {}                    # plain registers; ("f", ch) -> (F-number index or None, kb or None)
        self.a, self.b = [0] * 9, [0] * 9
        self.track = [False] * 9

    def tick(self, ws):
        ev, pend, fdirty = [], {}, {}
        cur = {ch: self.st.get(("f", ch), (None, None)) for ch in range(9)}
        f0 = [self.a[c] | (self.b[c] & 3) << 8 for c in range(9)]

        def emit(ch, pos):
            F = self.a[ch] | (self.b[ch] & 3) << 8
            idx, kb = self.fidx[F], self.b[ch] & 0xFC
            if cur[ch][0] == idx or (self.track[ch] and F == f0[ch]):
                ev.append((pos, bytes((0xA0 + ch, kb))))
                cur[ch] = (cur[ch][0], kb)
            else:
                ev.append((pos, bytes((0xB0 + ch, kb, idx))))
                cur[ch] = (idx, kb)
                self.track[ch] = True
            f0[ch] = F if cur[ch][0] is not None else f0[ch]

        for pos, (r, v) in enumerate(ws):
            if 0xA0 <= r <= 0xA8:
                self.a[r - 0xA0] = v
                fdirty[r - 0xA0] = pos
            elif 0xB0 <= r <= 0xB8:
                ch = r - 0xB0
                self.b[ch] = v
                if cur[ch][1] is None or (v ^ cur[ch][1]) & 0x20:
                    emit(ch, pos)
                    fdirty.pop(ch, None)
                else:
                    fdirty[ch] = pos
            elif r <= 0x04 or 0xE0 <= r <= 0xF5:
                continue                # (register 1, the timers; E0-F5 ignored by the YM3812 with WSE 0)
            else:
                pend[r] = (pos, v)
        for ch, pos in fdirty.items():
            new = (self.fidx[self.a[ch] | (self.b[ch] & 3) << 8], self.b[ch] & 0xFC)
            if new != cur[ch]:
                emit(ch, pos)
        for r, (pos, v) in pend.items():
            if self.st.get(r) != v:
                ev.append((pos, bytes((r, v))))
                self.st[r] = v
        for ch in range(9):
            if cur[ch] != (None, None):
                self.st[("f", ch)] = cur[ch]
        ev.sort(key=lambda e: e[0])
        return [t for _, t in ev]


def items_of(ticks_w):
    """Ticks' writes to items (bytes); the index of each tick's first item."""
    items, run = [], 0
    for ws in ticks_w + [None]:
        if ws is not None and not ws:
            run += 1
            continue
        while run:
            k = min(run, 63)
            items.append(bytes((0x80 + k,)))
            run -= k
        if ws is None:
            break
        while len(ws) > 127:
            items.append(bytes((0x80, 120)) + b"".join(ws[:120]))
            ws = ws[120:]
        items.append(bytes((len(ws),)) + b"".join(ws))
    return items


class LZ:
    """References to earlier tokens (nested up to MAX_DEPTH, MAX_ITEMS a reference), all tunes in one window."""

    def __init__(self):
        self.L = []                     # the literal items' ids, all tunes
        self.ids = {}
        self.tok = []                   # (start in L, end in L, bytes, depth)
        self.first = {}                 # an item's id -> the tokens starting with it

    def add(self, items):
        """Items (bytes) encoded from a token boundary; returns the index of the first token."""
        t0 = len(self.tok)
        base = len(self.L)
        for it in items:
            self.L.append(self.ids.setdefault(it, len(self.ids)))
        i = base
        n = len(self.L)
        while i < n:
            best = None
            for a in self.first.get(self.L[i], ()):
                s = self.tok[a][0]
                t = 0
                while i + t < n and s + t < base + (i - base) and self.L[s + t] == self.L[i + t]:
                    t += 1
                    if s + t >= i:
                        break
                end = s + t                     # the longest token boundary in reach
                b, saved, dep, k = a, 0, 0, 0
                bb = None
                while b < len(self.tok) and self.tok[b][1] <= end and k < MAX_ITEMS:
                    dep = max(dep, self.tok[b][3])
                    if dep >= MAX_DEPTH:
                        break
                    saved += len(self.tok[b][2])
                    k += 1
                    bb = (b, saved - 3, dep)
                    b += 1
                if bb and bb[1] > 0 and (best is None or bb[1] > best[1]):
                    best = (a,) + bb
            if best:
                a, b, gain, dep = best
                length = self.tok[b][1] - self.tok[a][0]
                self.tok.append((i, i + length, ("ref", a, b - a + 1), dep + 1))
                self.first.setdefault(self.L[i], []).append(len(self.tok) - 1)
                i += length
            else:
                self.tok.append((i, i + 1, self.Lbytes(i), 0))
                self.first.setdefault(self.L[i], []).append(len(self.tok) - 1)
                i += 1
        return t0

    def Lbytes(self, i):
        return self.items_by_id[self.L[i]]


KIND = {0x20: 0, 0x40: 2, 0x60: 4, 0x80: 6}


def chan_of(tok):
    r = tok[0]
    if 0xA0 <= r <= 0xC8:
        return r & 0x0F
    off = r & 0x1F
    return off // 8 * 3 + off % 8 % 3


def cw(tok):
    """A token of Enc (the chip's register, its value; FREQ, KEY) as a channel's write."""
    r = tok[0]
    if 0xA0 <= r <= 0xA8:
        return bytes((0xE0 | tok[1] >> 2 & 15,))
    if 0xB0 <= r <= 0xB8:
        return bytes((0xF0 | tok[1] >> 2 & 15, tok[2]))
    if 0xC0 <= r <= 0xC8:
        return bytes((8, tok[1]))
    if r & 0xE0 not in KIND or (r & 0x1F) % 8 > 5 or (r & 0x1F) > 0x15:
        raise SystemExit(f"register {r:02X}h: not a channel's")
    return bytes((KIND[r & 0xE0] + ((r & 0x1F) % 8 >= 3), tok[1]))


def items_ch(ticks):
    """A channel's ticks (lists of writes) to items."""
    items, w = [], 0
    for ws in ticks + [None]:
        if ws is not None and not ws:
            w += 1
            continue
        if ws is None:
            while w:
                k = min(w, 63)
                items.append(bytes((0x80 + k,)))
                w -= k
            break
        while w > 7:
            k = min(w - 7, 63)
            items.append(bytes((0x80 + k,)))
            w -= k
        if w and len(ws) > 15:
            items.append(bytes((0x80 + w,)))
            w = 0
        if len(ws) > 15:
            items.append(bytes((0x80, len(ws) - 1)) + b"".join(ws[:-1]))
            ws = ws[-1:]
        items.append(bytes((w << 4 | len(ws),)) + b"".join(ws))
        w = 0
    return items


def ftable(tunes, extra=()):
    fs = set(extra)
    for cmd, (ticks, init, per) in tunes.items():
        a, b = [init.get(0xA0 + c, 0) for c in range(9)], [init.get(0xB0 + c, 0) for c in range(9)]
        fs.update(a[c] | (b[c] & 3) << 8 for c in range(9))
        for ws in ticks:
            for r, v in ws:
                if 0xA0 <= r <= 0xA8:
                    a[r - 0xA0] = v
                elif 0xB0 <= r <= 0xB8:
                    b[r - 0xB0] = v
                else:
                    continue
                fs.add(a[r & 15] | (b[r & 15] & 3) << 8)
    return sorted(fs)


def chan_rows(part, c, st, extra=None):
    """A channel's writes a tick (bytes); (S1d) operator 1's TL in a CNT 1 channel (both operators carriers) as
    0Bh (the player adds the voices' level offset), written again when the CNT changes; extra: bank 1's writes."""
    rows = []
    for k, ws in enumerate(part):
        row = []
        for t in ws:
            if chan_of(t) != c:
                continue
            b = cw(t)
            if b[0] == 2:
                st["tl1"] = b[1]
                if st["cnt"]:
                    b = bytes((0x0B, b[1]))
            row.append(b)
            if b[0] == 8 and (b[1] & 1) != st["cnt"]:
                st["cnt"] = b[1] & 1
                if "tl1" in st:
                    row.append(bytes((0x0B if st["cnt"] else 2, st["tl1"])))
        rows.append(row + (extra[k] if extra else []))
    return rows


def b1_bytes(toks, fidx):
    """(S1d) bank-1 tokens of tools/opl4/opnvoice.py: 09h r v, 0Ah r v (a carrier's TL), 0Ch-0Eh kb i (a voice's
    key and block, F-number i of the table)."""
    return [bytes((0x0C + t[1], t[2], fidx[t[3]])) if t[0] == "f" else bytes((9 if t[0] == "r" else 0x0A, t[1], t[2]))
            for t in toks]


def build(cap, out_dir):
    import opnvoice
    ev, cmds = parse(cap)
    tunes = tune_ticks(ev, cmds)
    b1 = {}                             # (S1d) the YM2203's voices: bank-1 tokens a tick, the state at the loop
    for cmd, t0, tick0, irq0, seg, j in segments(ev, cmds):
        if cmd in opnvoice.OPN_TUNES and cmd in tunes and cmd not in b1:
            first = [e for e in seg if e[4] == "opl"][0][2]
            I, L = find_loop(cmd, tunes[cmd][0])
            b1[cmd] = opnvoice.tune_ticks(seg, first, len(tunes[cmd][0]), cmd, I if L else None)
    ftab = ftable(tunes, {t[3] for tt, stt in b1.values() for ws in tt + [stt or []] for t in ws if t[0] == "f"})
    if len(ftab) > 256:
        sys.exit(f"{len(ftab)} F-numbers: over the table's 256")
    fidx = {f: i for i, f in enumerate(ftab)}
    lz = LZ()
    lz.items_by_id = {}
    rep, heads = [], []
    for cmd in TUNES:
        ticks, init, per = tunes[cmd]
        I, L = find_loop(cmd, ticks)
        if L and I < 1:
            sys.exit(f"${cmd:02X}: a loop from the first tick (its writes hold the whole state)")
        end = I + L if L else len(ticks)
        while not L and end and not ticks[end - 1]:
            end -= 1
        regs = [o + c // 3 * 8 + c % 3 + k for o in (0x20, 0x40, 0x60, 0x80) for c in range(9) for k in (0, 3)]
        first = [(r, init.get(r, 0)) for r in sorted(regs + [0xA0 + c for c in range(9)] + [0xC0 + c for c in range(9)])]
        first += [(0xB0 + c, init.get(0xB0 + c, 0) & 0xDF) for c in range(9)]
        enc = Enc(fidx)
        tw = [enc.tick(first + ticks[0])] + [enc.tick(ws) for ws in ticks[1:I if L else end]]
        lw = []
        if L:                           # the loop's start: what differs from its end written again
            probe = Enc(fidx)
            probe.st, probe.a, probe.b = dict(enc.st), list(enc.a), list(enc.b)
            for ws in ticks[I:end]:
                probe.tick(ws)
            for k in list(enc.st):
                if probe.st.get(k) != enc.st[k]:
                    del enc.st[k]
            lw = [enc.tick(ws) for ws in ticks[I:end]]
        starts, loops, raw = [], [], 0
        host = min(range(9), key=lambda c: sum(1 for ws in tw + lw for t in ws if chan_of(t) == c))
        ex = [[[bytes((0x0C + v, 0, 0)) for v in range(3)]] + [[] for _ in tw[1:]]] + ([[[] for _ in lw]] if L else [])
        if cmd in b1:                   # (S1d) bank 1's writes in the quietest channel's stream
            bt, bst = b1[cmd]
            ex[0] = [ex[0][k] + b1_bytes(bt[k], fidx) for k in range(len(tw))]
            if L:
                ex[1] = [(b1_bytes(bst, fidx) if k == 0 else []) + b1_bytes(bt[I + k], fidx) for k in range(len(lw))]
        for c in range(9):
            parts = []
            st = {"cnt": 0}
            for pi, part in enumerate([tw, lw] if L else [tw]):
                its = items_ch(chan_rows(part, c, st, ex[pi] if c == host else None))
                raw += sum(map(len, its))
                for it in its:
                    lz.items_by_id[lz.ids.setdefault(it, len(lz.ids))] = it
                parts.append(lz.add(its))
            lz.tok.append((len(lz.L), len(lz.L), b"\x00", 99))   # (never inside a reference)
            starts.append(parts[0])
            loops.append(parts[1] if L else None)
        steps = [round(4096 * VBL[hz] / per) for hz in (60, 50)]
        heads.append((starts, loops, steps))
        nw = sum(len(w) for w in tw + lw)
        rep.append(f"${cmd:02X}: {len(ticks)} ticks captured, tick {per * 1000:.3f} ms; "
                   + (f"intro {I} + loop {L} ticks" if L else f"no loop, {end} ticks")
                   + f"; {sum(len(ws) for ws in ticks[:end])} writes in MAME, {nw} kept; items {raw} B")
    pos, at = [], HDR
    for t in lz.tok:
        pos.append(at)
        at += 3 if isinstance(t[2], tuple) else len(t[2])
    body = bytearray()
    for t in lz.tok:
        if isinstance(t[2], tuple):
            _, a, k = t[2]
            body += bytes((0xBF + k, pos[a] & 0xFF, pos[a] >> 8))
        else:
            body += t[2]
    hdr = bytearray()
    for starts, loops, steps in heads:
        for w in [pos[t] for t in starts] + [pos[t] if t is not None else 0xFFFF for t in loops] + steps:
            hdr += bytes((w & 0xFF, w >> 8))
    data = bytes(hdr) + bytes(body)
    if len(data) > 0xFFFF:
        sys.exit(f"the blob takes {len(data)} bytes: over a reference's 64 KiB")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "opl4.bin").write_bytes(data)
    inc = ["; generated by tools/opl4/opl4music.py: the arcade's F-numbers scaled (never committed)",
           f"OPL_TUNES:  equ {len(TUNES)}",
           f"OPL_FN:     equ {len(ftab)}"]
    for dev, lab in (("opl4", "op_ft4"), ("opl3", "op_ft3")):
        k = ARC_FS / DEV_FS[dev]
        vals = [min(1023, int(round(f * k))) for f in ftab]
        inc.append(f"{lab}:                 ; the {dev.upper()}'s FM: the arcade's F-numbers x {k:.5f}")
        for i in range(0, len(vals), 12):
            inc.append("        dw " + ",".join(f"{v:03X}h" for v in vals[i:i + 12]))
    (out / "opl4_tab.inc").write_text("\n".join(inc) + "\n")
    nref = sum(1 for t in lz.tok if isinstance(t[2], tuple))
    rep.append(f"F-numbers: {len(ftab)} ({ftab[0]:03X}h-{ftab[-1]:03X}h); tokens {len(lz.tok)}, references {nref}")
    rep.append(f"blob OPL: {len(data)} bytes (header {HDR})")
    (out / "opl4_report.txt").write_text("\n".join(rep) + "\n")
    print("\n".join(rep))


def decode(blob, ftab, start, loop, nticks):
    """A channel as the player walks it: its registers (the arcade's domain) after each tick."""
    p, stack, cnt, wait, waited = start, [], 0, 0, False
    st, states = {}, []
    while len(states) < nticks:
        if wait:
            wait -= 1
            if wait or not waited:
                states.append(dict(st))
                continue
        while True:
            if stack and cnt == 0:
                p, cnt = stack.pop()
                continue
            x = blob[p]
            if x == 0:
                if loop == 0xFFFF:
                    states.append(dict(st))
                    return states + [dict(st)] * (nticks - len(states))
                p, stack = loop, []
                continue
            if x >= 0xC0:
                stack.append((p + 3, cnt - 1))
                if len(stack) > MAX_DEPTH:
                    raise SystemExit("a channel's references nest too deep")
                p, cnt = blob[p + 1] | blob[p + 2] << 8, x - 0xBF
                continue
            if 0x80 < x:
                wait, p, cnt = x - 0x81, p + 1, cnt - 1
                break
            ends = x < 0x80
            if x == 0x80:
                n, p = blob[p + 1], p + 2
            else:
                n, w = x & 15, x >> 4
                if w and not waited:
                    wait, waited = w, True
                    break
                waited, p = False, p + 1
            for _ in range(n):
                k = blob[p]
                if k <= 8:
                    st[k] = blob[p + 1]
                    p += 2
                elif k == 0x0B:                 # (S1d) operator 1's TL, a carrier's
                    st[2] = blob[p + 1]
                    p += 2
                elif k < 0xE0:                  # (S1d) bank 1's writes: not the YM3812's
                    p += 3
                elif k >= 0xF0:
                    st["kb"], st["f"] = (k & 15) << 2, ftab[blob[p + 1]]
                    p += 2
                else:
                    st["kb"] = (k & 15) << 2
                    p += 1
            cnt -= 1
            if ends:
                break
        states.append(dict(st))
    return states


def check(cap, out_dir):
    ev, cmds = parse(cap)
    tunes = tune_ticks(ev, cmds)
    ftab = ftable(tunes)
    blob = (Path(out_dir) / "opl4.bin").read_bytes()
    bad = 0
    for k, cmd in enumerate(TUNES):
        h = [blob[40 * k + 2 * i] | blob[40 * k + 2 * i + 1] << 8 for i in range(20)]
        ticks, init, per = tunes[cmd]
        I, L = find_loop(cmd, ticks)
        n = I + 2 * L if L else len(ticks)
        chs = [decode(blob, ftab, h[c], h[9 + c], n) for c in range(9)]
        arc = dict(init)
        mism = 0
        for t in range(n):
            src = ticks[t] if t < len(ticks) else ticks[I + (t - I) % L]
            for r, v in src:
                arc[r] = v
            for c in range(9):
                s = chs[c][t]
                fa = arc.get(0xA0 + c, 0) | (arc.get(0xB0 + c, 0) & 3) << 8
                if (s.get("f"), s.get("kb")) != (fa, arc.get(0xB0 + c, 0) & 0xFC):
                    mism += 1
                o1 = c // 3 * 8 + c % 3
                for kd, reg in enumerate((0x20 + o1, 0x23 + o1, 0x40 + o1, 0x43 + o1, 0x60 + o1, 0x63 + o1,
                                          0x80 + o1, 0x83 + o1, 0xC0 + c)):
                    if s.get(kd) != arc.get(reg, 0):
                        mism += 1
        print(f"${cmd:02X}: {n} ticks compared ({'intro + 2 loops' if L else 'whole'}): {mism} register mismatches")
        bad += mism
    print("check:", "every tick's state equals the arcade's" if not bad else f"{bad} mismatches")
    return 1 if bad else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "build":
        build(a[1], a[2])
        sys.exit(check(a[1], a[2]))
    elif a and a[0] == "check":
        sys.exit(check(a[1], a[2]))
    else:
        sys.exit(__doc__)
