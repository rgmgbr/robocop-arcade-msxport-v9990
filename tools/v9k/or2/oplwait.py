#!/usr/bin/env python3
"""OR2 (2026-12-06): the OPL4's accesses in a walk's io.txt (tools/v9k/tm3j's trace: "A T0 T1 N DIR PORT PC ...", a run of
N accesses of one port from one PC): every register access with its BUSY poll before it, the polls' waits, the timeouts.

    oplwait.py IO.TXT SND.LABELS FAR16.LABELS

- The polls: the reads of C4h (196) by site (the labels op_s1-op_s4, fbz1, ordy1, okl_s1, okl_s2, okb1).
- A wait: a poll at op_s4 (okl_s1) that found BUSY set goes on at fbz1 (okl_s2); its length is from the first read to
  the last of the run; a timeout is a wait at the deadline (fm_bz 26 counts of the system timer, about 100 us; okl_bz
  103, about 400 us; oi_rdy 255, about 1 ms).
- The accesses: each write to 7Eh, 7Fh, C4h-C7h and each read of 7Fh, with the OPL4 port access just before it: a
  C4h read (polled) or not. The wave memory's bytes (a run of 7Fh writes from one PC, the phrases' load) are left out:
  they go at a fixed pace with no poll, as the reference game loads its own.
"""
import collections
import re
import sys


def labels(path):
    d = {}
    for ln in open(path):
        m = re.match(r'^(\w+):\s+equ \$([0-9a-fA-F]+)', ln)
        if m:
            d[m.group(1)] = int(m.group(2), 16)
    return d


io, snd, far = sys.argv[1], labels(sys.argv[2]), labels(sys.argv[3])
site = {}
for n in ("op_s1", "op_s2", "op_s3", "op_s4", "fbz1", "ordy1"):
    if n in snd:
        site[snd[n]] = n
for n in ("okl_s1", "okl_s2", "okb1"):
    if n in far:
        site[far[n]] = n
OPL = {126, 127, 196, 197, 198, 199}
reads = collections.Counter()
waits = collections.defaultdict(list)
acc = collections.Counter()
nopoll = collections.Counter()
mem = 0
prev = None            # the last OPL4 access: (dir, port, pc, t1)
pending = None         # a poll that found BUSY set: (site, t0)
first_t = last_t = None
for ln in open(io):
    if not ln.startswith("A "):
        continue
    p = ln.split()
    port = int(p[5])
    if port not in OPL:
        continue
    t0, t1, n, d, pc = float(p[1]), float(p[2]), int(p[3]), p[4], int(p[6])
    first_t = first_t if first_t is not None else t0
    last_t = t1
    if d == "r" and port == 196:
        s = site.get(pc, "%04X" % pc)
        reads[s] += n
        if s in ("fbz1", "okb1", "okl_s2", "ordy1"):
            start = pending[1] if pending else t0
            waits[s].append((t1 - start) * 1e6)
            pending = None
        elif s in ("op_s4", "okl_s1"):
            pending = (s, t0)
        prev = (d, port, pc, t1)
        continue
    pending = None
    if d == "w" and port == 127 and n > 1:
        mem += n
        prev = (d, port, pc, t1)
        continue
    kind = "%s %02Xh" % (d, port)
    acc[kind] += n
    if not (prev and prev[0] == "r" and prev[1] == 196):
        nopoll["%s pc %04X" % (kind, pc)] += 1
    if n > 1:
        nopoll["%s pc %04X (a run of %d)" % (kind, pc, n)] += 1
    prev = (d, port, pc, t1)
print("the trace: %.3f-%.3f s" % (first_t or 0, last_t or 0))
print("C4h reads by site:", dict(reads))
for s, w in sorted(waits.items()):
    dl = {"fbz1": 98, "okb1": 400, "okl_s2": 400, "ordy1": 990}.get(s, 1e9)
    print("waits at %s: %d, the longest %.2f us, at the deadline (timeouts) %d" % (s, len(w), max(w), sum(1 for x in w if x >= dl)))
print("accesses:", dict(acc), "; wave memory bytes at a fixed pace:", mem)
print("accesses with no C4h poll just before:", sum(nopoll.values()))
for k, v in nopoll.most_common(12):
    print("  ", k, v)
