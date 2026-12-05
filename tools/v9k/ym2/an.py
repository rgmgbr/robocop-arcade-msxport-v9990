#!/usr/bin/env python3
"""YM2 (2026-12-05): tools/v9k/ym1's V9990 port log (ym1run.tcl) read for the CPU's VRAM writes (P#0) and what
runs between them: the write-address set-ups (R#0-R#2), the commands (R#32-R#52, their end), the frame interrupt's
writes (P#4/P#3 scroll R#17-R#24, palette R#14 + P#1, P#6), per window.
Usage: an.py LOG T0 T1 [cmds]   (T0, T1 seconds)"""
import sys, statistics as st

def load(path):
    ev = []
    for ln in open(path):
        p = ln.split()
        if not p:
            continue
        ev.append(p)
    return ev

def main():
    path, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    showc = len(sys.argv) > 4
    ev = load(path)
    reg = [0] * 64
    wa = 0
    cmd_on = None          # (t, regs) of a running command
    setups = []            # [t, addr, nbytes, nruns, first_t, last_t]
    runs = []              # (t, addr, n, t_next)
    others = {}            # kind -> count, between the window's D runs
    cmds = []
    lastD = None
    for i, p in enumerate(ev):
        k, t = p[0], float(p[1])
        if k == 'R':
            r, v = int(p[2]), int(p[3], 16)
            reg[r] = v
            if r <= 2:
                wa = reg[0] | reg[1] << 8 | (reg[2] & 7) << 16
                if r == 2 and t0 <= t <= t1:
                    setups.append([t, wa, 0, 0, None, None])
            if r == 52:
                cmd_on = (t, list(reg[32:53]))
            if t0 <= t <= t1 and lastD is not None:
                kind = 'R%d' % r if r < 32 else ('cmd' if r == 52 else None)
                if kind:
                    others[kind] = others.get(kind, 0) + 1
        elif k == 'E':
            if cmd_on and t0 - 1 <= cmd_on[0] <= t1 + 8:
                cmds.append((cmd_on[0], float(p[2]), cmd_on[1]))
            cmd_on = None
        elif k == 'P':
            if t0 <= t <= t1 and lastD is not None:
                kk = 'P' + p[2]
                others[kk] = others.get(kk, 0) + 1
        elif k == 'D':
            n = len(p[2]) // 2
            tn = float(ev[i + 1][1]) if i + 1 < len(ev) else t
            if t0 <= t <= t1:
                runs.append((t, wa, n, tn, cmd_on is not None))
                if setups:
                    s = setups[-1]
                    s[2] += n; s[3] += 1
                    s[4] = s[4] or t; s[5] = t
                lastD = t
            wa = (wa + n) & 0x7FFFF
    nb = sum(r[2] for r in runs)
    print(f'window {t0}-{t1}: {len(runs)} D runs, {nb} bytes, {len(setups)} address set-ups')
    if runs:
        lo = min(r[1] for r in runs); hi = max(r[1] + r[2] for r in runs)
        print(f'  addresses {lo:05X}-{hi - 1:05X}; bytes while a command ran: {sum(r[2] for r in runs if r[4])}')
        full = [(r[3] - r[0]) / r[2] * 1e6 for r in runs if r[2] >= 1000 and r[3] > r[0]]
        allp = [(r[3] - r[0]) / r[2] * 1e6 for r in runs if r[2] >= 8 and r[3] > r[0]]
        if full:
            print(f'  us/byte over runs of 1000+ (exact for capped runs): min {min(full):.2f} median {st.median(full):.2f}')
        if allp:
            print(f'  us/byte over runs of 8+ (an upper bound): min {min(allp):.2f} median {st.median(allp):.2f}'
                  f' runs under 0.5: {sum(1 for x in allp if x < 0.5)}')
        sz = [s[2] for s in setups]
        if sz:
            print(f'  bytes after each set-up: min {min(sz)} median {st.median(sz)} max {max(sz)}; '
                  f'runs a set-up median {st.median([s[3] for s in setups])}')
    print('  other writes between the D runs:', ' '.join(f'{k}:{v}' for k, v in sorted(others.items())))
    if showc:
        for (t, d, r) in cmds:
            w = lambda j: r[j] | r[j + 1] << 8
            print(f'  C {t:.4f} {d * 1e3:6.2f}ms S({w(0)},{w(2)}) D({w(4)},{w(6)}) N({w(8)},{w(10)}) '
                  f'ARG {r[12]:02X} LOP {r[13]:02X} WM {w(14):04X} FC {w(16):04X} OP {r[20]:02X}')

main()
