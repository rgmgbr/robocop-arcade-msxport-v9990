#!/usr/bin/env python3
"""tools/v9k/m2tf/tf_vram.py (m2tf, 2026-12-14): item 1's verdict on tools/v9k/m2tf/tf_vram.tcl's samples.

    tf_vram.py COURSE_DIR [DOOR_P0]      (DOOR_P0: the door's first pattern, msx/van.asm VD_P0; default 2048)

From the first tick Way A's step 3 is over (VV_PH >= 4: the composites 1952 to VV_NC - 1 made) to the round's last
sample: (1) the composites' 32 bytes each equal to that tick's; (2) the door's 40 patterns (DOOR_P0 on) changed only
at the samples after its steps 5-6 (VV_DS 5-7 at the sample); (3) layer B's names in 1952-2111: the composites', the
door's, and none else. Prints one verdict line per check and "item1 PASS|FAIL"."""
import sys
from pathlib import Path

P0, NPAT = 1952, 160            # the blocks: patterns 1952-2111 (rows 61-65)


def pat(blob, n):
    r, c = n // 32 - 61, n % 32
    return b"".join(blob[r * 1024 + y * 128 + c * 4: r * 1024 + y * 128 + c * 4 + 4] for y in range(8))


def main(argv):
    d = Path(argv[1]) / "tf_vram"
    door0 = int(argv[2]) if len(argv) > 2 else 2048
    door = range(door0, door0 + 40)
    rows = []
    for ln in (d / "tf_vram.txt").read_text().splitlines():
        f = ln.split()
        rows.append({f[i]: int(f[i + 1]) for i in range(0, len(f) - 1, 2)})
    setup = next((r for r in rows if r["ph"] >= 4), None)
    if setup is None:
        print("no sample with VV_PH >= 4"); return 1
    nc = setup["nc"]
    comps = range(P0, nc)
    print(f"samples {len(rows)} ticks {rows[0]['n']}-{rows[-1]['n']}; set-up at tick {setup['n']}: VV_NC {nc} "
          f"({nc - P0} composites, {P0}-{nc - 1}); the door's patterns {door0}-{door0 + 39}")
    if any(r["nc"] != nc for r in rows if r["n"] >= setup["n"]):
        print("VV_NC moved after the set-up:", sorted({r["nc"] for r in rows if r["n"] >= setup["n"]}))
    blobs = sorted((int(p.stem[1:]), p.read_bytes()) for p in d.glob("p*.bin"))
    names = sorted((int(p.stem[1:]), p.read_bytes()) for p in d.glob("n*.bin"))
    base = None
    for n, b in blobs:
        if n <= setup["n"]:
            base = b
    ok = True
    bad_c, door_ch = [], []
    prev = base
    byn = {r["n"]: r for r in rows}
    for n, b in blobs:
        if n <= setup["n"]:
            continue
        cc = [k for k in comps if pat(b, k) != pat(base, k)]
        if cc:
            bad_c.append((n, cc[:8], len(cc)))
        dc = [k for k in door if pat(b, k) != pat(prev, k)]
        if dc:
            door_ch.append((n, byn[n]["ds"], len(dc)))
        prev = b
    print(f"(1) composites changed after the set-up: {len(bad_c)} samples" + (f" first {bad_c[:4]}" if bad_c else ""))
    ok &= not bad_c
    print(f"(2) door patterns changed at samples (tick, VV_DS, patterns): {door_ch}")
    ok &= all(ds in (5, 6, 7) for _, ds, _ in door_ch)
    first_door = next((n for n, ds, _ in door_ch), None)
    stray, door_names, comp_names = [], 0, 0
    first = max((n for n, _ in names if n <= setup["n"]), default=None)  # the names at the set-up, then each change
    for n, b in names:
        if first is not None and n < first:
            continue
        used = {}
        for i in range(0, 8192, 2):
            v = (b[i] | b[i + 1] << 8) & 0x1FFF
            if P0 <= v < P0 + NPAT or v >= door0:
                used[v] = used.get(v, 0) + 1
        s = [v for v in used if not (v in comps or v in door)]
        if s:
            stray.append((n, sorted(s)[:8]))
        door_names = max(door_names, sum(c for v, c in used.items() if v in door))
        comp_names = max(comp_names, sum(c for v, c in used.items() if v in comps))
    print(f"(3) names past 1951: composites' at most {comp_names}, the door's at most {door_names}; others: "
          f"{len(stray)} samples" + (f" first {stray[:3]}" if stray else ""))
    ok &= not stray
    ends = rows[-1]
    print(f"the round's last sample: tick {ends['n']} VV_PH {ends['ph']} VV_DS {ends['ds']}; door's first change "
          f"{first_door}")
    print("item1", "PASS" if ok else "FAIL")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
