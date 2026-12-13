#!/usr/bin/env python3
"""m2a (2026-12-12): two builds' tick-locked runs compared (tools/v9k/m2a/m2a_tl.tcl's tlc and tle; the integration's
R/tlc2.py, kept here).

usage: m2a_tlc.py A_DIR B_DIR LABELS_A LABELS_B [--pictures]
A_DIR, B_DIR: the runs' folders (OUT/TLC or OUT/TLE: tl.txt and the dumps p1tNNNNN.*); LABELS_x: each build's main
labels (build/rom/<rom>.labels), to name the RAM bytes.
- the courses' own faults first: an "E" line (an error in m2a_tl.tcl's key handler) or a tick with no "T" line, where
  the game read its own keys: from there on the runs' logic need not match;
- logic: at each common (play, tick), the logged RAM bytes (E020h-E03Fh, D620h-D67Fh, E9F8h-E9FFh, E040h-E3FFh) that
  differ, apart from the bank numbers and pointers into moved code (RELOC; ED-209's cell bank ed_sbk as ED_BANK + k,
  each build's ED_BANK from its labels) and the V9958 feed's state, which no picture shows (FEED: the V9958's jobs,
  named one by one; each name's bytes up to the next label, 16 at most); the first such ticks with their bytes and
  labels, then every such byte with its count of ticks and its first and last;
- ED-209 (ED_PH, D663h, not 0 while it is in its fight): its first and last ticks in each run;
- frames: "C t play tick A" (A = the frames the last picture took, before the forcing): per play the sum of A in
  both, the pictures where B took more frames than A or fewer, and the histogram of (A, B);
- with --pictures: every dump p1tNNNNN present in both, compared as VRAM, registers, palette and the bands' palettes
  (.v9vram, .v9regs, .v9pal, .v9bands' "band" lines), and as the picture tools/v9990screen.py renders (PNG beside
  the dump, made when missing); the dumps of pictures with his punch's spark (tle's "K" lines) counted apart.
  A dump that differs may show the next picture in one run (the dump's moment: .v9vars' v9_shown against its tick)
  or bytes no rendered pixel uses: equal PNGs with the same v9_shown mean the same picture shown.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FIELDS = ((0xE020, 32), (0xD620, 96), (0xE9F8, 8), (0xE040, 960))
RELOC = {"st_sbank", "pal_base", "bm_b", "gn_b", "fld_b", "bk_b", "vm_bk", "vm_pics", "vm_rdr"}
# the V9958's jobs (msx/ram.inc): the tile block and the last command, the field objects' job (field.asm fo_cur to
# fo_jcap), the crates' redraw job (crates.asm cr_jc to cr_tile, cr_sh, cr_jk), the patches' job (fieldnb.asm fo_pj to
# xf_v0) and the feed's steps (fo_wpic to fo_si). They run in wait_tick's idle time, so they follow the timing; no
# V9990 picture reads them. The crates' and the objects' logic (cr_st, cr_ptm, cr_tk, cr_prx, cr_qx, cr_qy, ...) is
# not here: it compares.
FEED = frozenset("""cmd_t last_cmd fo_cur fo_jpic fo_jdy fo_sn fo_s0 fo_x0 fo_pg fo_pgv fo_side fo_cb fo_jcap cr_jc cr_js
cr_jst cr_cb cr_strip cr_row cr_tile cr_sh cr_jk fo_pj fo_nj xf_j xf_d xf_mx xf_a xf_w xf_f0 xf_a2 xf_r0 xf_v0 fo_wpic
fo_wdy fo_busy fo_dirty fo_st fo_si""".split())
ED_PH = 0xD663
ED_SBK = ED_PH + 11      # msx/ed209.asm ed_sbk (EDR+11, EDR = ED_PH): the bank of the cell being loaded, ED_BANK + k


def load(d: Path):
    T, C, E = {}, {}, []
    for ln in open(d / "tl.txt"):
        w = ln.split()
        if not w:
            continue
        if w[0] == "T":
            T[(int(w[2]), int(w[3]))] = (float(w[1]), w[4:8])
        elif w[0] == "C":
            C[(int(w[2]), int(w[3]))] = int(w[4])
        elif w[0] == "E":
            E.append(ln.strip())
    return T, C, E


def harness(name: str, T: dict, E: list) -> int:
    """The course's own faults: m2a_tl.tcl's "E" lines (an error in its key handler: the game's own keys at that
    tick) and the ticks of a play with no "T" line. Either makes the runs' logic differ from there on."""
    n = len(E)
    for ln in E[:3]:
        print(f"  HARNESS {name}: {ln[:200]}")
    for play in sorted({p for p, _ in T}):
        ks = {k for p, k in T if p == play}
        gaps = [k for k in range(1, max(ks) + 1) if k not in ks]
        if gaps:
            n += len(gaps)
            print(f"  HARNESS {name}: play {play}: {len(gaps)} ticks with no T line (keys not set): {gaps[:12]}")
    return n


def labels(path: str) -> list:
    out = []
    for ln in open(path):
        w = ln.replace(":", " ").split()
        if len(w) >= 3 and w[1] == "equ" and w[2].startswith("$"):
            v = int(w[2][1:], 16)
            if 0xC000 <= v <= 0xFFFF:
                out.append((v, w[0]))
    return sorted(out)


def equ_of(path: str, name: str):
    """A label's value in a build's labels file (any range), None when absent."""
    for ln in open(path):
        w = ln.replace(":", " ").split()
        if len(w) >= 3 and w[0] == name and w[1] == "equ" and w[2].startswith("$"):
            return int(w[2][1:], 16)
    return None


def namer(labs: list):
    def lab(a):
        best = (a, "?")
        for v, n in labs:
            if v <= a:
                best = (v, n)
            else:
                break
        return best
    return lab


def bytesof(f) -> dict:
    out = {}
    for (base, n), hx in zip(FIELDS, f):
        for i in range(n):
            out[base + i] = hx[2 * i:2 * i + 2]
    return out


def skip_set(labs_a: list, labs_b: list) -> tuple:
    """The addresses whose bytes are relocation (RELOC's names, 2 bytes each) or the V9958 feed's (FEED's), and the
    logged ranges' labels whose places differ between the builds (none expected: then its bytes compare apart)."""
    reloc, feed = set(), set()
    for i, (v, n) in enumerate(labs_a):
        end = min(labs_a[i + 1][0] if i + 1 < len(labs_a) else v + 2, v + 16)     # (the name's bytes: to the next)
        end = max(end, v + 1)
        if n in RELOC:
            reloc |= set(range(v, max(end, v + 2) if end - v < 2 else end))
        if n in FEED:
            feed |= set(range(v, end))
    da, db = {n: v for v, n in labs_a}, {n: v for v, n in labs_b}
    logged = lambda v: any(base <= v < base + n for base, n in FIELDS)
    moved = sorted(n for n in da if n in db and da[n] != db[n] and (logged(da[n]) or logged(db[n])))
    return reloc, feed, moved


def main(argv: list) -> int:
    if len(argv) < 5:
        print(__doc__)
        return 2
    a, b = Path(argv[1]), Path(argv[2])
    la, lb = labels(argv[3]), labels(argv[4])
    lab = namer(la)
    reloc, feed, moved = skip_set(la, lb)
    print(f"labels of the logged RAM whose places differ between the builds: {' '.join(moved) or 'none'}")
    eda, edb = equ_of(argv[3], "ED_BANK"), equ_of(argv[4], "ED_BANK")
    if eda is not None and edb is not None:
        print(f"ED-209's cell bank (ed_sbk, {ED_SBK:04X}h) compared as ED_BANK + k: ED_BANK A {eda:02X}h, B {edb:02X}h")

    def same_bank(q, u, v):
        return q == ED_SBK and eda is not None and edb is not None and (int(u, 16) - eda) % 256 == (int(v, 16) - edb) % 256
    ta, ca, ea = load(a)
    tb, cb, eb = load(b)
    nh = harness("A", ta, ea) + harness("B", tb, eb)
    print(f"the courses' own faults: {nh}" + (" (the logic compares only up to the first)" if nh else ""))
    for play in sorted({p for p, _ in ta}):
        ks = sorted(k for p, k in ta if p == play and (p, k) in tb)
        bad, fed = [], set()
        for k in ks:
            x = bytesof(ta[(play, k)][1])
            y = bytesof(tb[(play, k)][1])
            d = [q for q in x if x[q] != y[q] and q not in reloc and not same_bank(q, x[q], y[q])]
            fed |= {lab(q)[1] for q in d if q in feed}
            d = [q for q in d if q not in feed]
            if d:
                bad.append((k, d, x, y))
        print(f"play {play}: common ticks {len(ks)} (A {sum(1 for p, _ in ta if p == play)}, "
              f"B {sum(1 for p, _ in tb if p == play)}); ticks whose logic bytes differ outside RELOC and FEED: {len(bad)}")
        print(f"  the V9958 feed's bytes that differ (FEED): {' '.join(sorted(fed)) or 'none'}")
        for k, d, x, y in bad[:3]:
            print(f"  tick {k}: " + ", ".join(f"{q:04X}h {lab(q)[1]}+{q - lab(q)[0]} A {x[q]} B {y[q]}"
                                              for q in sorted(d)[:8]))
        per = {}
        for k, d, x, y in bad:
            for q in d:
                n, f, _ = per.get(q, (0, k, k))
                per[q] = (n + 1, f, k)
        for q, (n, f, l) in sorted(per.items()):
            print(f"  byte {q:04X}h {lab(q)[1]}+{q - lab(q)[0]}: {n} ticks, {f}-{l}")
        for name, t in (("A", ta), ("B", tb)):
            ed = [k for p, k in sorted(t) if p == play and int(bytesof(t[(p, k)][1])[ED_PH], 16) != 0]
            print(f"  ED-209 (ED_PH not 0) in {name}: {len(ed)} ticks" + (f", ticks {ed[0]}-{ed[-1]}" if ed else ""))
        kc = sorted(k for p, k in ca if p == play and (p, k) in cb)
        if kc:
            more = [k for k in kc if cb[(play, k)] > ca[(play, k)]]
            less = [k for k in kc if cb[(play, k)] < ca[(play, k)]]
            sa = sum(ca[(play, k)] for k in kc)
            sb = sum(cb[(play, k)] for k in kc)
            print(f"  frames: pictures {len(kc)}, frames A {sa} B {sb}; B more in {len(more)} pictures, fewer in "
                  f"{len(less)}; first more at ticks {more[:12]}; first fewer {less[:12]}")
            hist = {}
            for k in kc:
                hist[(ca[(play, k)], cb[(play, k)])] = hist.get((ca[(play, k)], cb[(play, k)]), 0) + 1
            print("  (A, B) frames a picture:", ", ".join(f"{x}->{y}: {n}" for (x, y), n in sorted(hist.items())))
    if "--pictures" in argv:
        pictures(a, b, sparks(a) | sparks(b))
    return 0


def sparks(d: Path) -> set:
    """m2a_tl.tcl's "K t play tick" lines: the dumps of pictures that show his punch's spark (play 1)."""
    return {f"p1t{int(w[3]):05d}" for w in (ln.split() for ln in open(d / "tl.txt")) if w and w[0] == "K" and w[2] == "1"}


def bands(p: Path) -> list:
    if not p.exists():
        return []
    return [ln for ln in p.read_text().splitlines() if ln.startswith("band")]


def render(stem: Path) -> Path:
    png = stem.with_suffix(".png")
    if not png.exists():
        subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "v9990screen.py"), str(stem), str(png)],
                       capture_output=True, timeout=120)
    return png


def shown(stem: Path):
    """The renderer's v9_shown (VARS9+6, a word: the pictures shown) in the dump's .v9vars (3900h-3AFFh), or None."""
    p = stem.parent / (stem.name + ".v9vars")
    if not p.exists():
        return None
    b = [int(x) for x in p.read_text().split()]
    return b[6] | (b[7] << 8)


def pictures(a: Path, b: Path, spk: set = frozenset()):
    """Each dump of both runs: equal; "next" (the runs' v9_shown less the tick differ: one dump caught another
    picture); "unseen" (bytes differ, the rendered pictures are equal); "SHOWN" (the same picture, other pixels)."""
    na = {p.name[:-len(".v9vram")] for p in a.glob("p1t*.v9vram")}
    nb = {p.name[:-len(".v9vram")] for p in b.glob("p1t*.v9vram")}
    cls = {"equal": [], "next": [], "unseen": [], "SHOWN": []}
    for n in sorted(na & nb):
        sa, sb = a / n, b / n
        parts = []
        for ext in (".v9vram", ".v9regs", ".v9pal"):
            if (sa.parent / (n + ext)).read_bytes() != (sb.parent / (n + ext)).read_bytes():
                parts.append(ext[1:])
        if bands(a / (n + ".v9bands")) != bands(b / (n + ".v9bands")):
            parts.append("bands")
        pa, pb = render(sa), render(sb)
        png = not (pa.exists() and pb.exists()) or pa.read_bytes() != pb.read_bytes()
        if png:
            parts.append("png")
        t = int(n[3:])
        va, vb = shown(sa), shown(sb)
        if not parts:
            c = "equal"
        elif va is not None and vb is not None and va - t != vb - t:
            c = "next"
        elif not png:
            c = "unseen"
        else:
            c = "SHOWN"
        cls[c].append((n, parts, va, vb))
    print(f"pictures: {len(na & nb)} pairs: {len(cls['equal'])} equal (VRAM, registers, palette, bands, PNG); "
          f"{len(cls['next'])} where one dump shows the next picture (v9_shown); {len(cls['unseen'])} with bytes "
          f"no rendered pixel shows; {len(cls['SHOWN'])} SHOWN differences; only in A {len(na - nb)}, only in B "
          f"{len(nb - na)}")
    for c in ("next", "unseen", "SHOWN"):
        for n, parts, va, vb in cls[c][:30]:
            t = int(n[3:])
            extra = f"; shown - tick A {va - t} B {vb - t}" if va is not None and vb is not None else ""
            print(f"  {c} {n}: {' '.join(parts)}{extra}")
    if spk:
        ks = sorted(spk & na & nb)
        eq = sum(1 for n, *_ in cls["equal"] if n in spk)
        sh = [n for n, *_ in cls["SHOWN"] if n in spk]
        print(f"  his punch's spark shown (K lines): {len(ks)} pairs, {eq} equal, SHOWN {len(sh)}; "
              f"ticks {' '.join(str(int(k[3:])) for k in ks[:24])}")
    if na - nb:
        print(f"  only in A: {' '.join(sorted(na - nb)[:20])}")
    if nb - na:
        print(f"  only in B: {' '.join(sorted(nb - na)[:20])}")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
