#!/usr/bin/env python3
"""tools/v9k/m2a/m2a_romdiff.py (m2a, 2026-12-12): a V9K build (B) against its baseline (A), after blobs became stubs.

  m2a_romdiff.py A_PRE A_LOG B_PRE B_LOG
A_PRE, B_PRE: the ROM's path less ".rom" (its parts PRE.*.bin and labels PRE*.labels beside it, build/rom's);
A_LOG, B_LOG: the `make rom` logs (tools/mkrom.py's report: "NAME from bank N", "far code N bytes in bank B",
"OPL streams: ...", "stubs (no data): ...").
It prints:
- blobs: each blob both builds hold, its bytes at its bank in B against A's (its file's length, from the mkrom
  command in the log; a --map blob up to the next blob);
- banks 254 and 255 (the guard banks) and the stubs' banks;
- parts: each assembled part (code.bin, farN.bin, ram2, ramx, snd) identical, or its differences aligned
  (difflib): a byte pair in the bank map (a far bank, a blob or an OPL stream that moved, a stub's bank -> 1) is a
  bank number; a word that moved with the labels (the part's labels, A against B) a relocation; the rest code,
  named by B's label before it.
Exit 0; the reader judges the code list (the gates only)."""
import bisect
import difflib
import os
import re
import sys

BANK = 8192


def report(log):
    t = open(log, errors="replace").read()
    starts = dict((n, int(b)) for n, b in re.findall(r"\b([A-Z][A-Z0-9]*) from bank (\d+)", t))
    far = [int(b) for b in re.findall(r"far code \d+ bytes in bank (\d+)", t)]
    ram = re.findall(r"RAM code \d+ bytes in bank (\d+)", t)
    opl = [int(b) for b in re.findall(r"bank (\d+) [0-9A-F]{4}h-[0-9A-F]{4}h", t.split("OPL streams:")[-1].split("\n")[0])]
    stubs = re.findall(r"stubs \(no data\): (.*)", t)
    files = dict(re.findall(r"--blob(?:hi)? ([A-Z0-9]+)=(?!@)(\S+)", t))
    return starts, far, (int(ram[-1]) if ram else None), opl, (stubs[-1].split() if stubs else []), files


def labels(path):
    d = {}
    if os.path.exists(path):
        for ln in open(path):
            m = re.match(r"(\S+):\s+equ \$([0-9A-Fa-f]+)", ln)
            if m:
                d[m.group(1)] = int(m.group(2), 16)
    return d


def main(argv):
    apre, alog, bpre, blog = argv[1:5]
    ra, rb = open(apre + ".rom", "rb").read(), open(bpre + ".rom", "rb").read()
    sa, fa, rama, oa, sta, files = report(alog)
    sb, fb, ramb, ob, stb, _ = report(blog)
    root = os.getcwd()
    bmap = {}
    for x, y in zip(fa, fb):
        bmap[x] = y
    if rama is not None:
        bmap[rama] = ramb
    for x, y in zip(oa, ob):
        bmap[x] = y
    oa_, ob_ = sorted(set(sa.values()) | {254}), sorted(set(sb.values()) | {254})

    def span(starts, order, n):
        i = bisect.bisect_right(order, starts[n])
        return (order[i] if i < len(order) else 254) - starts[n]

    for n in sa:
        k = span(sa, oa_, n)
        if n in sb:
            k = min(k, span(sb, ob_, n))
        f = files.get(n)
        if f and os.path.exists(os.path.join(root, f)):
            k = min(k, -(-os.path.getsize(os.path.join(root, f)) // BANK))
        for d in range(max(k, 1)):
            if n in sb:
                bmap.setdefault(sa[n] + d, sb[n] + d)
            elif n in stb:
                bmap.setdefault(sa[n] + d, 1)
    print(f"bank map ({len(bmap)} moved or stubbed): " + " ".join(f"{a}->{b}" for a, b in sorted(bmap.items()) if a != b))
    print(f"stubs: A {len(sta)} {' '.join(sta)}; B {len(stb)} {' '.join(stb)}")
    order = sorted(sb.values())
    bad = 0
    for n in sorted(set(sa) & set(sb), key=lambda k: sb[k]):
        f = files.get(n)
        if f and os.path.exists(os.path.join(root, f)):
            ln = os.path.getsize(os.path.join(root, f))
        else:
            ln = min(span(sa, oa_, n), span(sb, ob_, n)) * BANK
        same = ra[sa[n] * BANK:sa[n] * BANK + ln] == rb[sb[n] * BANK:sb[n] * BANK + ln]
        bad += not same
        print(f"blob {n:6s} bank {sa[n]:3d} -> {sb[n]:3d}, {ln:7d} bytes: {'same' if same else 'DIFFERENT'}")
    for k in (254, 255):
        same = ra[k * BANK:(k + 1) * BANK] == rb[k * BANK:(k + 1) * BANK]
        bad += not same
        print(f"bank {k}: {'same' if same else 'DIFFERENT'}")
    print(f"blobs and guard banks: {bad} different")
    parts = sorted(set(p[len(os.path.basename(apre)):] for p in os.listdir(os.path.dirname(apre))
                       if p.startswith(os.path.basename(apre) + ".") and p.endswith(".bin")))
    for k in parts:
        pa, pb = apre + k, bpre + k
        if not os.path.exists(pb):
            print(f"part {k}: only in A")
            continue
        a, b = open(pa, "rb").read(), open(pb, "rb").read()
        if a == b:
            print(f"part {k}: identical ({len(a)} bytes)")
            continue
        lk = k[:-4] + ".labels"
        la, lb = labels(apre + lk) or labels(apre + ".labels"), labels(bpre + lk) or labels(bpre + ".labels")
        common = sorted((la[n], lb[n] - la[n]) for n in la if n in lb)
        keys = [c[0] for c in common]
        byb = sorted((v, n) for n, v in lb.items())
        bkeys = [v for v, _ in byb]
        org = 0x4000 if k == ".code.bin" else 0x8000 if k == ".snd.bin" else 0xA000 if k.startswith(".far") else None

        def shift(x):
            i = bisect.bisect_right(keys, x) - 1
            return common[i][1] if i >= 0 else None

        def name(off):
            if org is None:
                return "?"
            i = bisect.bisect_right(bkeys, off + org) - 1
            return byb[i][1] if i >= 0 else "?"

        nbank = nrel = 0
        code = []
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            if op == "replace" and i2 - i1 == j2 - j1:
                rest = []
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    if bmap.get(a[i]) == b[j] and a[i] != b[j]:
                        nbank += 1
                        continue
                    ok = False
                    for d in (0, -1):
                        if 0 <= i + d and i + d + 1 < len(a) and 0 <= j + d and j + d + 1 < len(b):
                            wa = a[i + d] | a[i + d + 1] << 8
                            wb = b[j + d] | b[j + d + 1] << 8
                            s = shift(wa)
                            if s is not None and wa + s == wb and s != 0:
                                ok = True
                    if ok:
                        nrel += 1
                    else:
                        rest.append(j)
                if rest:
                    code.append((op, i1, i2, j1, j2, name(rest[0])))
                continue
            code.append((op, i1, i2, j1, j2, name(j1)))
        print(f"part {k}: {len(a)} -> {len(b)} bytes; bank numbers {nbank}, relocated bytes {nrel}, code regions "
              f"{len(code)}")
        for op, i1, i2, j1, j2, n in code:
            print(f"    {op:7s} A {i1:04X}+{i2 - i1} B {j1:04X}+{j2 - j1} near {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
