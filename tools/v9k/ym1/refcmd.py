import sys, collections
regs = [0]*64
ops = collections.Counter(); ex = {}
r6 = collections.Counter()
for line in open(sys.argv[1]):
    if not line.startswith('A '): continue
    p = line.split()
    if p[5] != '99' or p[4] != 'w' or not p[7].startswith('R'): continue
    r = int(p[7][1:]); v = int(p[10])
    regs[r] = v
    if r == 6: r6[v] += 1
    if r == 52:
        sx = regs[32] | regs[33] << 8; sy = regs[34] | regs[35] << 8
        dx = regs[36] | regs[37] << 8; dy = regs[38] | regs[39] << 8
        nx = regs[40] | regs[41] << 8; ny = regs[42] | regs[43] << 8
        wm = regs[46] | regs[47] << 8; op = v >> 4
        key = (op, (sx >> 9) & 1 if op in (4,) else '-', (dx >> 9) & 1, (sx >> 8) & 1 if op == 4 else '-', (dx >> 8) & 1, hex(wm), hex(regs[45]), regs[6])
        ops[key] += 1
        ex.setdefault(key, (float(p[1]), sx, sy, dx, dy, nx, ny, regs[44]))
print('R#6 writes', dict(r6))
print('key = (op, SX9, DX9, SX8, DX8, WM, LOP, R#6): count, first (t, sx, sy, dx, dy, nx, ny, arg)')
for k, n in ops.most_common(): print(k, n, ex[k])
