#!/usr/bin/env python3
"""tools/v9k/m2pf/m2pf_lab.py (m2pf, 2026-12-13): labs 63 and 64 (m2j2's rubble in front of the van, form (e): the
pixel strip and the 12-cell composite) rebased on the product's van (m2j3's, main b07d2a9), in a scratch copy of the
clone. Never applied to the repository's msx/: the product's files stay as they are.

Usage: m2pf_lab.py LABDIR (a copy of the clone, e.g. cp -cR), then in LABDIR: make rom TAG=63 LAB=63 (or 64).

Why: at b07d2a9 the lab block of msx/v9k/v9van.asm (`if (LAB == 63) | (LAB == 64)`) no longer links. It replaced the
van's code of m2j2's time, and FAR33's v9draw.asm now calls the product's vv_hook, vv_spr, vv_front and vv_part
(m2j2's Way A, m2j3's riders), which the lab path leaves out. FAR33 has 99 bytes free, too few for the block.
So the block moves to FAR34 (msx/v9k/v9flow.asm's end, at FAR_AT+1800h; FAR34 has 3,549 bytes free), the product's
van code assembles in labs 63 and 64 too, and its vv_pic (d3_scl3's jump in the lab builds, after ds_car) far-calls
the block's entry through isr.asm's fx_far. The block is m2j2's as it stands: from the van's arrival (Tcl writes 5Ah
into LB_ON at D296h: tools/v9k/m2j/m2j_lab.tcl) each picture whose van x or wheel frame differs from the shown
buffer's draws the hidden buffer's strip with the product's command sizes; nothing of it is shown.
"""
import pathlib
import sys


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    d = pathlib.Path(argv[1]) / "msx" / "v9k"
    van = (d / "v9van.asm").read_text().split("\n")
    start = van.index("        if (LAB == 63) | (LAB == 64)")
    depth, end = 0, None
    for i in range(start, len(van)):
        s = van[i].split(";")[0].strip()
        if s.startswith("if ") or s.startswith("if("):
            depth += 1
        elif s == "endif":
            depth -= 1
        if depth == 0:
            end = i
            break
    if end is None:
        print("m2pf_lab: the lab block's endif not found", file=sys.stderr)
        return 1
    block = van[start + 1:end]
    prod = van.index("        if (LAB != 62) & (LAB != 63) & (LAB != 64)", end)
    if van[prod + 1] != "vv_pic: ret":
        print("m2pf_lab: the product's vv_pic stub moved", file=sys.stderr)
        return 1
    stub = [
        "        if LAB != 62            ; (m2pf lab: labs 63 and 64 keep the product's van, tools/v9k/m2pf/m2pf_lab.py)",
        "vv_pic:",
        "        if (LAB == 63) | (LAB == 64)",
        "        ld a,FAR34_BANK         ; (m2pf lab) the strip's block in FAR34 (msx/v9k/v9flow.asm's end)",
        "        ld hl,FAR_AT+1800h",
        "        jp fx_far",
        "        else",
        "        ret",
        "        endif",
    ]
    new = van[:start] + van[end + 1:prod] + stub + van[prod + 2:]
    (d / "v9van.asm").write_text("\n".join(new))
    (d / "m2pf_lab.inc").write_text(
        "; (m2pf lab) msx/v9k/v9van.asm's lab 63/64 block, moved to FAR34 by tools/v9k/m2pf/m2pf_lab.py\n"
        + "\n".join(block) + "\n")
    flow = (d / "v9flow.asm").read_text()
    if "m2pf_lab.inc" not in flow:
        flow = flow.rstrip("\n") + (
            "\n\n        if (LAB == 63) | (LAB == 64)    ; (m2pf lab, tools/v9k/m2pf/m2pf_lab.py)\n"
            "        ds FAR_AT+1800h-$\n"
            "        include \"m2pf_lab.inc\"\n"
            "        endif\n")
        (d / "v9flow.asm").write_text(flow)
    print(f"m2pf_lab: block lines {start + 2}-{end} ({len(block)} lines) moved to FAR34; product vv_pic at {prod + 2}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
