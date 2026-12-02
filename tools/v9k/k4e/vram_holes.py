"""K4e check (a) on real dumps: layer A's transparent pixels per line, read from the V9990's VRAM (tools/v9990screen.py's
layer_index, its scroll), and how many of them show a non-black pixel of layer B (what the canvas would cover)."""
import sys, glob
sys.path.insert(0, "tools")
import v9990screen as S
for pre in sys.argv[1:]:
    d = S.load(pre)
    ax, ay, bx, by = S.scroll(d.regs)
    holes, bvis = {}, {}
    for y in range(212):
        n = nb = 0
        for x in range(256):
            a = S.layer_index(d, 0x7C000, 0x00000, (x + ax) & 511, (y + ay) & 511)
            if a == 0:
                n += 1
                b = S.layer_index(d, 0x7E000, 0x40000, (x + bx) & 511, (y + by) & 511)
                nb += b != 0
        if n:
            holes[y] = n; bvis[y] = nb
    info = open(pre + ".v9").read().strip()
    ls = sorted(holes)
    print(pre.split("/")[-1], info, "A x", ax, "B x", bx, "| lines with A holes:", (ls[0], ls[-1], len(ls)) if ls else None,
          "| holes on 120-211:", sum(holes.get(y, 0) for y in range(120, 212)), "B non-black there:",
          sum(bvis.get(y, 0) for y in range(120, 212)), "| last hole line:", ls[-1] if ls else None)
