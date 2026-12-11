#!/usr/bin/env python3
"""MN1: tools/v9k/mn1/mnrun.tcl's dumps of the V9958's TEXT1 name table (40 columns, rows 0-26) as text.
    mntxt.py OUT/txt_SSS.bin ..."""
import sys
for p in sys.argv[1:]:
    b = open(p, 'rb').read()
    print('=====', p.split('/')[-1])
    for r in range(len(b) // 40):
        print('%2d|%s|' % (r, ''.join(chr(c) if 32 <= c < 127 else '.' for c in b[r * 40:(r + 1) * 40])))
