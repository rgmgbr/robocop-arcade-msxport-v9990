#!/usr/bin/env python3
"""tools/v9k/cr6/cr6_room.py (CR6, 2026-12-12): the exact count for map 1's record 48 ($02 v2, gun 2, y 359), the last
gunman up high, on every window line of his whole life, from the gate's own reserves (CR4).

    cr6_room.py BUILD_V9K_GAME_DIR

Reads build/v9k/game/v9game.json (cr4.cls: tools/v9k/mkv9game.py write_cr4_reserves, the lists the gate sums) and v9h.bin
with v9k.inc (V9_EDENV: ED-209's most sprites a line over its real frames, body 1-8 and facings, gun 1-3 or none, smoke
1-4 or none, normal or flashing; msx/v9k/v9gate.asm g_edadd adds its 3 shells on every line from dy -83 down). Window
line = world y - camyw 292 (map 1's street at window line 187). The HUD as drawn: 7 sprites a line on lines 0-15 and 6 on
16-31 (the play's pictures, k4m_pics.txt LINECNT at the street's end), plus G_HUDM 2 (gc_chud) on 0-31 and 196-211.
Prints, for each case, the most a line over his lines (4-211) and where a line passes 16."""
import json
import re
import sys

CAMYW, G = 292, 479


def lines(pr, y=G):
    """a reserve's counts by window line (anchors: 0 the object's y, 1 the street's ground, 2 the window's top)"""
    ch = {}
    for a, dy, c in pr:
        w = (y if a == 0 else G if a == 1 else CAMYW) + dy - CAMYW
        ch[w] = ch.get(w, 0) + c
    out, run = {}, 0
    for w in range(min(ch), max(ch) + 1):
        run += ch.get(w, 0)
        out[w] = run
    return {w: v for w, v in out.items() if 0 <= w < 212}


def main(argv):
    d = argv[1]
    js = json.load(open(d + "/v9game.json"))
    cls = js["cr4"]["cls"]
    inc = open(d + "/v9k.inc").read()
    off = int(re.search(r"V9_EDENV: equ (\d+)", inc).group(1))
    dy0 = int(re.search(r"V9_EDENV_DY: equ (-?\d+)", inc).group(1))
    n = int(re.search(r"V9_EDENV_N: equ (\d+)", inc).group(1))
    env = open(d + "/v9h.bin", "rb").read()[off:off + n]
    ed = {G + dy0 + i - CAMYW: env[i] for i in range(n)}
    shells = {w: 3 for w in range(G - 83 - CAMYW, 212)}
    hud = {w: (7 if w < 16 else 6) for w in range(32)}
    grow = lines(cls["chud"])
    robo, shot0, shot1 = lines(cls["cr0"]), lines(cls["cs0"]), lines(cls["cs1"])
    me = lines(cls["c02_359_2"], 359)
    other = lines(cls["c02_359_1"], 359)
    walker = lines(cls["c2b"])
    span = sorted(me)
    print(f"record 48's reserve: window lines {span[0]}-{span[-1]}, most {max(me.values())} "
          f"({', '.join(f'{a}-{b}: {v}' for a, b, v in runs(me))})")
    print(f"ED-209's room: lines {min(ed)}-{max(ed)}, most {max(ed.values())}; its shells 3 from line {min(shells)}")

    def case(name, parts):
        tot = {w: sum(p.get(w, 0) for p in parts) for w in range(212)}
        own = {w: tot[w] + me.get(w, 0) for w in me}
        over = [w for w in me if own[w] > 16]
        base = max(tot[w] for w in me)
        wmax = max(own, key=lambda w: own[w])
        print(f"  {name}: without him most {base} a line on his lines; with him most {own[wmax]} (line {wmax}); "
              f"lines over 16: {len(over)}{' (' + ', '.join(f'{a}-{b}' for a, b, _ in runs({w: 1 for w in over})) + ')' if over else ''}")
    for k in range(4):
        print(f"with {k} other gunmen up high alive (gun 1, y 359):")
        o = [other] * k
        case("ED-209's fight (its room kept), weapon 0", [ed, shells, robo, shot0, hud, grow] + o)
        case("ED-209's fight, ED-209 drawn without sprites (its shells as sprites)", [shells, robo, shot0, hud, grow] + o)
        case("ED-209's fight, ED-209 and the HUD's top group without sprites", [shells, robo, shot0, grow_bottom(grow)] + o)
        case("before ED-209 (the street's end), no walker", [robo, shot0, hud, grow] + o)
        case("before ED-209, one street walker ($2B)", [robo, shot0, hud, grow, walker] + o)
        case("ED-209's fight, weapon 1's fan", [ed, shells, robo, shot1, hud, grow] + o)
    return 0


def grow_bottom(grow):
    return {w: v for w, v in grow.items() if w >= 196}


def runs(m):
    out, prev = [], None
    for w in sorted(m):
        if prev and prev[1] == w - 1 and prev[2] == m[w]:
            prev = (prev[0], w, m[w])
        else:
            if prev:
                out.append(prev)
            prev = (w, w, m[w])
    if prev:
        out.append(prev)
    return out


if __name__ == "__main__":
    sys.exit(main(sys.argv))
