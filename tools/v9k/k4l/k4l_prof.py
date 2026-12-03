#!/usr/bin/env python3
"""K4l (2026-12-03): the R800's time a picture by part and routine, from tools/v9k/k4l/k4l_prof.tcl's samples.

usage: k4l_prof.py STEM OUT [STEM OUT ...] [--win T0 T1 ...] [--top N]
STEM: a build's file stem (build/rom/game_v9k_testNN: its .labels, .farNN.labels, .ram2/.ramx.labels); OUT: the run.
Each sample is named by the label below its PC in the bank it was in (page 0 in slot 3-0's RAM: the V9990 renderer,
far31's labels; A000h: the far bank in sh_a; tools/spdprof.py's namer otherwise) and put in a part by its source file:
  render    msx/v9k/v9r.asm and its includes (the sprite table, the pattern uploads, the VDP commands)
  gate      msx/v9k/v9gate.asm (g_live, the landings, g_join, v9g_more)
  enemies   the enemies' logic (enemies.asm, obj01.asm, field.asm, bullets.asm, bike.asm, ed209.asm, ...)
  wait      wait_tick's loop (the time left before the picture's VBL)
  isr       the interrupt code and the sound (ISR in RAM, sound bank, OPL4)
  other     the rest of the logic, by file
Prints, per window: pictures, ms a picture by part, the sprites and records drawn a picture, and the top routines.
"""
import bisect
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import spdprof  # noqa: E402

LAB = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):")


def src_files() -> dict:
    """label -> source file (msx/**/*.asm, *.inc): the routine heads (a label after a blank or comment line) and all."""
    head, every = {}, {}
    for f in sorted((ROOT / "msx").rglob("*")):
        if f.suffix not in (".asm", ".inc"):
            continue
        prev = ""
        for line in f.read_text(errors="replace").splitlines():
            m = LAB.match(line)
            if m and "equ" not in line.split(":", 1)[1][:6]:
                every.setdefault(m.group(1), f.name)
                if not prev.strip() or prev.lstrip().startswith(";"):
                    head.setdefault(m.group(1), f.name)
            prev = line
    return head, every


def labels(path: Path, keep, lo: int, hi: int):
    out = []
    for line in path.read_text().splitlines():
        p = line.split()
        if len(p) == 3 and p[1] == "equ" and p[0].endswith(":"):
            n, a = p[0][:-1], int(p[2].lstrip("$"), 16)
            if lo <= a < hi and n in keep:
                out.append((a, n))
    out.sort()
    return [a for a, _ in out], [n for _, n in out]


DT = 0.0002
RENDER = {"v9r.asm", "v9ovf.asm", "v9sat.asm", "v9cmd.asm", "v9pat.asm"}
ENEMY = {"enemies.asm", "obj01.asm", "field.asm", "bullets.asm", "bike.asm", "ed209.asm", "boom.asm", "gren.asm",
         "budget.asm", "props.asm", "en_far.asm"}


BANKS = {"map8", "far4_go", "bb_call", "cold_jp", "fx_far", "mapa", "far_go", "fxf_ret"}


def part(area, routine, f):
    if routine in ("wait_tick", "cad_set"):
        return "wait"
    if routine in BANKS:
        return "banks"
    if area.startswith("render"):
        return "render"
    if f == "v9gate.asm":
        return "gate"
    if f in RENDER:
        return "render"
    if f in ENEMY:
        return "enemies"
    if area in ("snd",) or f in ("isr.asm", "isrfar.asm", "sound.asm", "opl4.asm") or routine in (
            "ISR_RAM", "PCM_ISR", "ISR8_AT", "SW_RAM") or f.startswith("opl4"):
        return "isr"
    return "other:" + (f or area or "?")


def namer(stem: Path, every: dict):
    """(area, routine) of a sample: every source label (spdprof's namer keeps msx/*.asm's routine heads only)."""
    keep = set(every)
    main_l = labels(Path(str(stem) + ".labels"), keep, 0x4000, 0x8000)
    snd_l = labels(Path(str(stem) + ".snd.labels"), keep, 0x8000, 0xA000)
    ram = list(zip(*labels(Path(str(stem) + ".ram2.labels"), keep, 0xC000, 0x10000))) + \
        list(zip(*labels(Path(str(stem) + ".ramx.labels"), keep, 0xC000, 0x10000)))
    for n in ("PCM_ISR", "ISR_RAM", "ISR8_AT", "SW_RAM"):
        a = spdprof.msxprof.equ(Path(str(stem) + ".labels"), n)
        if a is not None:
            ram.append((a, n))
            every.setdefault(n, "isr.asm")
    ram.sort()
    ram_l = ([a for a, _ in ram], [n for _, n in ram])
    far = {}
    for k in [""] + [str(n) for n in range(2, 40)]:
        b = spdprof.msxprof.equ(Path(str(stem) + ".labels"), f"FAR{k}_BANK")
        f = Path(str(stem) + f".far{k}.labels")
        if b is not None and f.exists():
            far[b] = (f"far{k}", labels(f, keep, 0xA000, 0xC000))
    r31 = labels(Path(str(stem) + ".far31.labels"), keep, 0x0100, 0x4000)

    def nm(t, pc, area):
        i = bisect.bisect_right(t[0], pc) - 1
        return (area, t[1][i]) if i >= 0 else (area, f"?{pc:04x}")

    def name(pc, ram0, sha):
        if pc < 0x4000:
            return nm(r31, pc, "render") if ram0 == 1 else ("bios", "(BIOS)")
        if pc < 0x8000:
            return nm(main_l, pc, "main")
        if pc < 0xA000:
            return nm(snd_l, pc, "snd")
        if pc < 0xC000:
            return nm(far[sha][1], pc, far[sha][0]) if sha in far else (f"bank{sha}", "?")
        return nm(ram_l, pc, "ram")
    return name


def run(stem: Path, out: Path, wins, top_n, head, every):
    name0 = namer(stem, every)
    rows = [l.split() for l in (out / "k4l_prof.txt").read_text().splitlines()]
    res = []
    for t0, t1 in wins:
        smp = [r for r in rows if r[0] not in ("P", "G", "I") and t0 <= float(r[4]) < t1]
        pics = [r for r in rows if r[0] == "P" and t0 <= float(r[1]) < t1]
        if not smp:
            res.append(None)
            continue
        dt = DT
        miss = round((float(smp[-1][4]) - float(smp[0][4])) / DT) + 1 - len(smp)
        parts, rout = Counter(), Counter()
        for r in smp:
            area, rt = name0(int(r[0], 16), int(r[1]), int(r[2]))
            f = every.get(rt, "")
            p = part(area, rt, f)
            parts[p] += 1
            rout[(p, rt)] += 1
        if miss > 0:          # (K4l's first runs: page 0's samples lost, pc_in_slot's 'true' in a %d)
            parts["render (lost samples)"] += miss
        npic = len(pics)
        span = float(smp[-1][4]) - float(smp[0][4])
        ms = lambda c: c * dt * 1000.0 / max(1, npic)
        ns = sum(int(p[3]) for p in pics) / max(1, npic)
        nr = sum(int(p[4]) for p in pics) / max(1, npic)
        res.append(dict(npic=npic, span=span, parts={k: ms(v) for k, v in parts.items()},
                        rout={k: ms(v) for k, v in rout.items()}, nsat=ns, recs=nr,
                        hist=Counter(int(p[3]) for p in pics), pics=pics))
    return res


def main() -> int:
    a = sys.argv[1:]
    wins = [(32, 46), (60, 72), (74, 86)]
    top_n = 25
    if "--top" in a:
        i = a.index("--top"); top_n = int(a[i + 1]); a = a[:i] + a[i + 2:]
    if "--win" in a:
        i = a.index("--win"); w = [float(x) for x in a[i + 1:]]; a = a[:i]
        wins = list(zip(w[::2], w[1::2]))
    head, every = src_files()
    runs = [(Path(a[i]), Path(a[i + 1])) for i in range(0, len(a), 2)]
    allres = [run(s, o, wins, top_n, head, every) for s, o in runs]
    for wi, (t0, t1) in enumerate(wins):
        print(f"=== {t0:g}-{t1:g} s")
        rs = [r[wi] for r in allres]
        print("".ljust(28) + "".join(o.name.rjust(12) for _, o in runs))
        print("pictures/s".ljust(28) + "".join((f"{r['npic'] / r['span']:12.2f}" if r else "-".rjust(12)) for r in rs))
        print("sprites a picture".ljust(28) + "".join((f"{r['nsat']:12.1f}" if r else "-".rjust(12)) for r in rs))
        print("records a picture".ljust(28) + "".join((f"{r['recs']:12.1f}" if r else "-".rjust(12)) for r in rs))
        keys = sorted({k for r in rs if r for k in r["parts"]}, key=lambda k: -max(r["parts"].get(k, 0) for r in rs if r))
        for k in keys:
            print(f"  ms/pic {k}".ljust(28) + "".join((f"{r['parts'].get(k, 0):12.2f}" if r else "-".rjust(12)) for r in rs))
        print("  ms/pic all".ljust(28) + "".join((f"{sum(r['parts'].values()):12.2f}" if r else "-".rjust(12)) for r in rs))
        rk = Counter()
        for r in rs:
            if r:
                for k, v in r["rout"].items():
                    rk[k] = max(rk[k], v)
        for (p, rt), _ in rk.most_common(top_n):
            print(f"    {p[:8]} {rt}"[:28].ljust(28) + "".join((f"{r['rout'].get((p, rt), 0):12.2f}" if r else "-".rjust(12)) for r in rs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
