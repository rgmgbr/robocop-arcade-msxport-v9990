#!/usr/bin/env python3
"""The Z80's time a logic tick, by part (SPD1, 2026-11-28), from a run of tools/gate/spd.tcl's sampler.

A run's OUT/TAG_prof.txt (a sample every DT of emulated time: PC, banks, time, the VDP's CE bit, the frame's phase
mark, ED_PH, 0, the logic ticks so far) and OUT/TAG_st.txt (a line a tick: tick, time, ...; tools/gate/tr.tcl) give,
over a range of ticks [K0, K1):
  - the ms a tick and the ticks a second (the range's time over its ticks), the pictures a second (OUT/TAG_pics.txt);
  - each part's ms a tick: the share of the samples in the range that fall in the part, times the ms a tick;
  - the VDP's busy share (CE set in the samples).
The parts, by routine (tools/msxprof.py's names: the top label before the PC, in its bank):
  int:pcm     the effects' PCM in the interrupts (msx/sound.asm ps_*, x_pcm_*, pcm_sync folded into bt_vbl's label)
  int:music   the tunes in the VBL (mus_*, map_sa, ch_bit, x_snd_tick)
  int:isr     the VBL and split handlers (isr_vbl, iv_vert, sw_arm, cmd_kick, band_grow, the ISR in RAM)
  vdp:wait    the Z80 polling the VDP (vdp_busy, vdp_wait, vdp_cmd's wait): it waits on the VDP
  vdp:jobs    the VDP's queue and the objects' VDP jobs (feed_step, vdp_cmd, outi_b, band_cut, pump, vpoll, *vdp.asm,
              fojob, gncopy, ed25pic, rbjob)
  scroll      the scroll's builders (scroll.asm but feed_step, vscroll_far, swfar, tiles, scrinit_far, mcell_far)
  sprites     the sprites' budget and uploads (robosprites, budget, bud_far, ebkind, rs_upload, sprinit*)
  hud         msx/hud.asm
  pieces      msx/pieces.asm (map 2's scenery in front)
  banks       the bank switches and far-call stubs (map8, far4_go, bb_call, cold_jp)
  idle        wait_tick's own loop and cad_set (frame.asm, mark 3)
  logic:FILE  the rest, by source file (the far banks' .inc files under their bank's name)
--split TSV --per-tick (K1, 2026-11-30): each tick's time by the edition's four parts (tools/renderlint.py --tsv's
routine classes: the logic, what the V9990 build keeps; the renderer; the holds' waits; the interrupt and the sound;
plus the free time), as the median, the 90th percentile and the worst tick, and the objects live a tick (TAG_st.txt's
slots and bullets). --worst S: also the range of S seconds (on this run) with the fewest ticks, and the same split there; --ticks K0 K1
sets the range (default: all the run's ticks from the first sample on). Several TAGs: one column each, the range taken
from the first (a replay has the same ticks: the same course).

--routines N (K1b): with --per-tick, the logic's top N routines (the mean a tick, and at the 10 % most crowded ticks),
and the worst mean over 8 ticks in a row (a tick's split carries about +-2 ms of sampling noise at 0.5 ms a sample).

usage: spdprof.py OUT STEM TAG [TAG ...] [--ticks K0 K1] [--worst S] [--min PCT] [--split TSV --per-tick [--routines N]]
"""

import argparse
import bisect
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import msxprof  # noqa: E402

BY_NAME = {
    "int:music": {"mus_cmd", "mus_adv", "mus_fd", "mus_out", "map_sa", "ch_bit", "x_snd_tick", "x_snd_init"},
    "int:pcm": {"bt_vbl", "pcm_sync", "PCM_ISR"},   # bt_vbl (~150 T a VBL) folds pcm_sync, the line events, below it
    "int:isr": {"isr_vbl", "iv_vert", "sw_arm", "cmd_kick", "band_grow", "cmd_stopg", "isr_rom", "sw_isr_rom",
                "isr8_rom", "isr8v_rom", "pcm_vbl_go", "ISR_RAM", "ISR8_AT", "SW_RAM"},
    "vdp:wait": {"vdp_busy", "vdp_wait"},
    "vdp:jobs": {"feed_step", "vdp_cmd", "outi_b", "band_cut", "pump", "vpoll", "pv_chk", "vram_at", "wrreg",
                 "show_set", "rb_drain"},
    "sprites": {"rs_upload"},
    "banks": {"map8", "far4_go", "bb_call", "cold_jp"},
    "pieces": {"pc_get", "pc_fuse", "pc_mask"},
}
BY_FILE = {
    "vdp:jobs": {"vdp.asm", "cagevdp.asm", "liftvdp.asm", "bikevdp.asm", "drumvdp.asm", "magvdp.asm", "pressvdp.asm",
                 "pvdp.asm", "fojob.asm", "gncopy.asm", "ed25pic.asm", "rbjob.inc", "cgmeet.inc"},
    "scroll": {"scroll.asm", "vscroll_far.asm", "swfar.asm", "tiles.asm", "scrinit_far.asm", "mcell_far.asm"},
    "sprites": {"robosprites.asm", "budget.asm", "bud_far.asm", "ebkind.asm", "sprinit.asm", "sprinit_far.asm"},
    "hud": {"hud.asm"},
    "pieces": {"pieces.asm"},
}
ORDER = ["int:pcm", "int:music", "int:isr", "vdp:wait", "vdp:jobs", "scroll", "sprites", "hud", "pieces",
         "banks", "idle"]


def tops_all() -> dict[str, str]:
    """msxprof's top labels, the .inc files' too (FAR28's fighters.inc, the dome robots' rb*.inc)."""
    out = msxprof.tops()
    for src in sorted((msxprof.ROOT / "msx").glob("*.inc")):
        lines = src.read_text(errors="replace").splitlines()
        for i, line in enumerate(lines):
            if line.split(":")[0].strip() and ":" in line and not line.startswith((";", " ", "\t")):
                name = line.split(":")[0]
                if name.isidentifier() and "equ" not in line.split(":", 1)[1][:8] and (
                        i == 0 or lines[i - 1].startswith(";") or not lines[i - 1].strip()):
                    out.setdefault(name, src.name)
    return out


def namer(stem: Path, top: dict[str, str]):
    lab = msxprof.labels
    main_l = lab(Path(str(stem) + ".labels"), top, 0x4000, 0x8000)
    snd_l = lab(Path(str(stem) + ".snd.labels"), top, 0x8000, 0xA000)
    ram = sorted(set(zip(*lab(Path(str(stem) + ".ram2.labels"), top, 0xC000, 0x10000)))
                 | set(zip(*lab(Path(str(stem) + ".ramx.labels"), top, 0xC000, 0x10000))))
    # (SPD5) the interrupt code copied into RAM (PCM_ISR CE10h, ISR_RAM, ISR8_AT, SW_RAM): no labels file names it, and
    # its samples went to the last RAM routine below it (ramx's x_sd_in: 4.2 of its 4.4 ms a tick on map 6)
    for n in ("PCM_ISR", "ISR_RAM", "ISR8_AT", "SW_RAM"):
        a = msxprof.equ(Path(str(stem) + ".labels"), n)
        if a is not None:
            ram.append((a, n))
    ram.sort()
    ram_l = ([x for x, _ in ram], [n for _, n in ram])
    far_l = {}
    for k in [""] + [str(n) for n in range(2, 40)]:
        b = msxprof.equ(Path(str(stem) + ".labels"), f"FAR{k}_BANK")
        if b is not None:
            far_l[b] = (f"far{k}", lab(Path(str(stem) + f".far{k}.labels"), top, 0xA000, 0xC000))

    def nm(table, pc, area):
        i = bisect.bisect_right(table[0], pc) - 1
        return (area, table[1][i]) if i >= 0 else (area, f"?{pc:04x}")

    def name(pc: int, sh_a: int) -> tuple[str, str]:
        if pc < 0x4000:
            return "bios", "(BIOS)"
        if pc < 0x8000:
            return nm(main_l, pc, "")
        if pc < 0xA000:
            return nm(snd_l, pc, "snd")
        if pc < 0xC000:
            if sh_a in far_l:
                area, t = far_l[sh_a]
                return nm(t, pc, area)
            return f"bank{sh_a}", "?"
        return nm(ram_l, pc, "ram")
    return name


def part(area: str, routine: str, mark: int, top: dict[str, str]) -> str:
    for p, names in BY_NAME.items():
        if routine in names:
            return p
    if area == "snd":
        return "int:pcm"            # the sound bank's rest: the effects' slots, refills and 50 Hz copies
    f = top.get(routine, "")
    if routine == "wait_tick" or (f == "frame.asm" and mark == 3) or routine == "cad_set":
        return "idle"
    for p, files in BY_FILE.items():
        if f in files:
            return p
    if f == "isr.asm":
        return "logic:isr.asm helpers"
    return f"logic:{f or area or '?'}"


def load(out: Path, tag: str):
    st = []
    for line in (out / f"{tag}_st.txt").read_text().splitlines():
        f = line.split()
        if len(f) > 2 and f[0].isdigit():
            st.append((int(f[0]), float(f[1])))
    pics = []
    p = out / f"{tag}_pics.txt"
    if p.exists():
        pics = [float(x.split()[0]) for x in p.read_text().splitlines() if x.strip()]
    prof = []
    for line in (out / f"{tag}_prof.txt").read_text().splitlines():
        f = line.split()
        if len(f) >= 9:
            prof.append((int(f[0], 16), int(f[1]), float(f[3]), int(f[4]), int(f[5]), int(f[8])))
    return dict(st), pics, prof


def split(name, top, prof, k0, k1):
    c = Counter()
    ce = n = 0
    for pc, sh_a, t, cebit, mark, k in prof:
        if k0 <= k < k1:
            area, r = name(pc, sh_a)
            c[part(area, r, mark, top)] += 1
            ce += cebit
            n += 1
    return c, ce, n


def worst(st: dict[int, float], secs: float) -> tuple[int, int]:
    ks = sorted(st)
    best = None
    j = 0
    for i, k in enumerate(ks):
        while j < len(ks) and st[ks[j]] - st[k] < secs:
            j += 1
        if j >= len(ks):
            break
        if best is None or j - i < best[1] - best[0]:
            best = (i, j)
    return (ks[best[0]], ks[best[1]]) if best else (ks[0], ks[-1])


HOLDS = {"vdp_busy", "vdp_wait", "sd_meet", "fr_wait", "hold_go"}   # (K1) the CPU's waits on the VDP and the holds'
GROUPS = ("logic", "renderer", "holds", "int+sound", "free")       # checks


def group(area: str, r: str, mark: int, top: dict[str, str], cls: dict[str, str]) -> str:
    """(K1) a sample's part in the edition's terms."""
    p = part(area, r, mark, top)
    if r in HOLDS or p == "vdp:wait":
        return "holds"
    if p.startswith("int:"):
        return "int+sound"
    if p == "idle":
        return "free"
    if p.startswith("logic:") or p == "banks":
        return "renderer" if cls.get(r) == "R" else "logic"
    return "renderer"


def objects(line: str) -> int:
    """(K1) the objects live at a tick's start: the sprite slots and the field slots on, the bullets (TAG_st.txt)."""
    sec = line.split("|")
    n = 0
    for s in sec[1:3]:                  # (tr.tcl's tr_slot: on/type/x/y/dead/air/variant, one word a slot)
        n += sum(1 for w in s.split() if w.split("/")[0] not in ("0", "00"))
    if len(sec) > 3:
        n += sum(1 for x in sec[3].split() if x not in ("0", "00"))
    return n


def per_tick(out: Path, tag: str, name, top, cls, k0: int, k1: int, routines: int = 0) -> None:
    st, _, prof = load(out, tag)
    lines = {int(x.split()[0]): x for x in (out / f"{tag}_st.txt").read_text().splitlines()
             if x.split() and x.split()[0].isdigit()}
    cnt: dict[int, Counter] = {}
    rcnt: dict[int, Counter] = {}
    for pc, sh_a, t, cebit, mark, k in prof:
        if k0 <= k < k1:
            area, r = name(pc, sh_a)
            g = group(area, r, mark, top, cls)
            cnt.setdefault(k, Counter())[g] += 1
            if routines and g == "logic":
                rcnt.setdefault(k, Counter())[f"{r} ({top.get(r, area or '?')})"] += 1
    rows = {g: [] for g in GROUPS + ("tick",)}
    for k, c in cnt.items():
        if k + 1 not in st:
            continue
        d = 1000.0 * (st[k + 1] - st[k])
        n = sum(c.values())
        for g in GROUPS:
            rows[g].append((d * c[g] / n, k))
        rows["tick"].append((d, k))
    if not rows["tick"]:
        print(f"## {tag}: no ticks")
        return
    def q(v, f):
        v = sorted(v)
        return v[min(len(v) - 1, int(f * len(v)))]
    ob = [(objects(lines[k]), k) for k in cnt if k in lines]
    print(f"## {tag}: ticks {k0}-{k1}, {len(rows['tick'])} ticks, ms a tick (median / p90 / p99 / worst at tick)")
    print("| part | median | p90 | p99 | worst |")
    print("|---|---|---|---|---|")
    for g in ("tick",) + GROUPS:
        v = rows[g]
        w = max(v)
        print(f"| {g} | {q(v, .5)[0]:.2f} | {q(v, .9)[0]:.2f} | {q(v, .99)[0]:.2f} | {w[0]:.2f} (tick {w[1]}) |")
    if ob:
        w = max(ob)
        print(f"| objects live | {q(ob, .5)[0]} | {q(ob, .9)[0]} | {q(ob, .99)[0]} | {w[0]} (tick {w[1]}) |")
        lg = dict((k, v) for v, k in rows["logic"])
        top5 = sorted(ob, reverse=True)[:max(1, len(ob) // 100)]
        print(f"| logic at the 1 % most crowded ticks | {sum(lg.get(k, 0) for _, k in top5) / len(top5):.2f} "
              f"(mean, {len(top5)} ticks, {min(v for v, _ in top5)}+ objects) | | | |")
    # (K1b) a tick's split comes from ~70 samples (0.5 ms apart), so one tick's part carries about +-2 ms of sampling
    # noise: the worst mean over W ticks in a row is the robust peak (W = 8: about +-0.7 ms)
    ks = sorted(k for k in cnt if k + 1 in st)
    win = 8
    if len(ks) >= win:
        print(f"| worst {win} ticks in a row (mean) | " + " | ".join(
            f"{g} {max(sum(dict((k, v) for v, k in rows[g])[x] for x in ks[i:i + win]) / win for i in range(len(ks) - win + 1)):.2f}"
            for g in ("tick", "logic", "int+sound")) + " | | |")
    if routines and ks:
        dk = {k: 1000.0 * (st[k + 1] - st[k]) / sum(cnt[k].values()) for k in ks}
        crowd = sorted(((objects(lines[k]), k) for k in ks if k in lines), reverse=True)[:max(1, len(ks) // 10)]
        cset = {k for _, k in crowd}
        tot, tc = Counter(), Counter()
        for k in ks:
            for r, x in rcnt.get(k, {}).items():
                tot[r] += x * dk[k]
                if k in cset:
                    tc[r] += x * dk[k]
        print()
        print(f"The logic's top {routines} routines, ms a tick: the mean over the {len(ks)} ticks, and over the "
              f"{len(cset)} most crowded (10 %, {min(v for v, _ in crowd)}+ objects)")
        print()
        print("| routine (file) | mean | crowded 10 % |")
        print("|---|---|---|")
        for r, v in tot.most_common(routines):
            print(f"| {r} | {v / len(ks):.2f} | {tc[r] / len(cset):.2f} |")
    print()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("stem")
    ap.add_argument("tags", nargs="+")
    ap.add_argument("--ticks", nargs=2, type=int)
    ap.add_argument("--worst", type=float, default=0.0)
    ap.add_argument("--min", type=float, default=0.3, help="logic files under this share go into logic:other")
    ap.add_argument("--split", help="(K1) tools/renderlint.py --tsv's routine classes")
    ap.add_argument("--per-tick", action="store_true")
    ap.add_argument("--routines", type=int, default=0, help="(K1b) with --per-tick: the logic's top N routines")
    a = ap.parse_args()
    top = tops_all()
    name = namer(Path(a.stem), top)
    if a.per_tick:
        cls = {}
        if a.split:
            for x in Path(a.split).read_text().splitlines():
                f = x.split("\t")
                if len(f) == 3:
                    cls.setdefault(f[0], f[2])
        for t in a.tags:
            st, _, prof = load(Path(a.out), t)
            k_first = min(k for *_, k in prof if k > 0)
            k0, k1 = (a.ticks[0], a.ticks[1]) if a.ticks else (k_first, max(st))
            per_tick(Path(a.out), t, name, top, cls, k0, k1, a.routines)
        return 0
    runs = [(t, *load(Path(a.out), t)) for t in a.tags]
    st0, prof0 = runs[0][1], runs[0][3]
    k_first = min(k for *_, k in prof0 if k > 0)
    ranges = [("all", (a.ticks[0], a.ticks[1]) if a.ticks else (k_first, max(st0)))]
    if a.worst:
        sub = {k: t for k, t in st0.items() if k >= k_first}
        ranges.append((f"worst {a.worst:g} s", worst(sub, a.worst)))
    for label, (k0, k1) in ranges:
        cols = []
        for tag, st, pics, prof in runs:
            if k0 not in st or k1 not in st:
                cols.append((tag, None))
                continue
            dt = st[k1] - st[k0]
            ms = 1000.0 * dt / (k1 - k0)
            npic = sum(1 for p in pics if st[k0] <= p < st[k1])
            c, ce, n = split(name, top, prof, k0, k1)
            cols.append((tag, (ms, (k1 - k0) / dt, npic / dt, c, ce, n)))
        print(f"## ticks {k0}-{k1} ({label})")
        print("| part | " + " | ".join(t for t, _ in cols) + " |")
        print("|---|" + "---|" * len(cols))
        print("| ms a tick | " + " | ".join(f"{v[0]:.1f}" if v else "-" for _, v in cols) + " |")
        print("| ticks a second | " + " | ".join(f"{v[1]:.2f}" if v else "-" for _, v in cols) + " |")
        print("| pictures a second | " + " | ".join(f"{v[2]:.2f}" if v else "-" for _, v in cols) + " |")
        print("| VDP busy | " + " | ".join(f"{100 * v[4] / v[5]:.1f} %" if v and v[5] else "-" for _, v in cols) + " |")
        logic = Counter()
        for _, v in cols:
            if v:
                for p, x in v[3].items():
                    if p.startswith("logic:"):
                        logic[p] += x / v[5]
        keep = [p for p, s in logic.most_common() if s / len(cols) * 100 >= a.min]
        rows = ORDER + keep + ["logic:other"]
        for p in rows:
            cells = []
            for _, v in cols:
                if not v:
                    cells.append("-")
                    continue
                ms, _, _, c, _, n = v
                x = c[p] if p != "logic:other" else sum(
                    y for q, y in c.items() if q.startswith("logic:") and q not in keep)
                cells.append(f"{ms * x / n:.1f} ({100 * x / n:.0f} %)")
            print(f"| {p} | " + " | ".join(cells) + " |")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
