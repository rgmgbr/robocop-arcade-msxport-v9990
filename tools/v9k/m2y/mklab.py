#!/usr/bin/env python3
"""tools/v9k/m2y/mklab.py FAR6_ASM [N] (m2y, 2026-12-13): the timing-only lab (m2pf2's d1): a delay loop of N turns
(default 2000, about 1.7 ms of the R800 a tick) put into x_sd_tk2's map 2 path (msx/far6.asm), in place; no logic
changed (AF and BC kept). Build the lab, copy it out (tools/v9k/m2y/mkp.sh), then put the file back (git checkout)."""
import sys

p = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
s = open(p).read()
old = """x_sd_tk2:                       ; (j_sd_tick6) BC, DE, HL kept for x_sd_tick
        ld a,(st_map)
        cp 2
        jp nz,x_sd_tick
        push bc
        push de
        push hl
"""
new = old + f"""        push af                 ; (m2y's timing-only lab: a delay, no logic)
        push bc
        ld bc,{n}
m2y_dl: dec bc
        ld a,b
        or c
        jr nz,m2y_dl
        pop bc
        pop af
"""
assert s.count(old) == 1, "x_sd_tk2's entry not found"
open(p, "w").write(s.replace(old, new))
print(f"{p}: the delay loop ({n} turns) in x_sd_tk2")
