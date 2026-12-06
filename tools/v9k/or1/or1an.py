#!/usr/bin/env python3
"""OR1 (2026-12-06): a summary of tools/v9k/or1/or1io.tcl's log of the OPL4's ports (DIR/TAG.io).

  or1an.py TAG.io [--start N] [--slots N] [--from T] [--to T]

- the start-up: the first N events decoded (FM bank 0/1 register = value, wave register = value, status reads, the
  memory's data blocks), with time, PC, slot, ROM block and IFF;
- the PCs: accesses per PC and kind (the routines), with the share done with the interrupts off;
- the pairs: for each register write (a select, then its data), the time from the select to the data and from the
  data to the next access, and the status reads before the select and between select and data;
- the wave slots: each key-on (68h-7Fh bit 7) with that slot's writes in the 20 ms before it, in their order, the
  time from its wave number (08h-1Fh) to the key-on and the status reads between them; key-offs, damps, LD;
- the registers' values written: 02h, F8h, F9h, FM 105h, 104h, 01h, BDh, 08h; the count of every wave register.
openMSX's status values are its model's, not a real chip's.
"""
import sys, collections, statistics

def main():
    a = sys.argv[1:]
    path = a[0]
    opt = {"--start": 160, "--slots": 12, "--from": 0.0, "--to": 1e9}
    for k in opt:
        if k in a:
            opt[k] = type(opt[k])(a[a.index(k) + 1])
    ev = []                      # (t0, t1, n, d, port, val, pc, slot, blk, iff, dmin, dmax) or ("MEM", ...)
    cpu = []
    for ln in open(path):
        p = ln.split()
        if not p or p[0] == "#":
            continue
        if p[0] == "CPU":
            cpu.append((float(p[2]), p[1])); continue
        if p[0] == "MEM":
            ev.append(("MEM", float(p[1]), float(p[2]), ln.strip())); continue
        if len(p) < 12 or p[3] not in ("r", "w"):
            continue                     # the header's continuation lines
        t0, t1, n, d, port, val, pc, slot, blk, iff = p[:10]
        ev.append((float(t0), float(t1), int(n), d, int(port, 16) & 0xFF, int(val, 16) if val != "-1" else -1, pc, slot, blk,
                   iff, p[10], p[11]))
    ev = [e for e in ev if opt["--from"] <= (e[1] if e[0] == "MEM" else e[0]) <= opt["--to"]]
    print("events %d (runs merged), CPU changes: %s" % (len(ev), ", ".join("%.4f %s" % c for c in cpu[:12])))
    sel = {0xC4: None, 0xC6: None, 0x7E: None}
    dpart = {0xC5: (0xC4, "FM0"), 0xC7: (0xC6, "FM1"), 0x7F: (0x7E, "WV")}
    # decoded register writes: (t_sel, t_data, part, reg, val, pc_sel, pc_data, iff_sel, iff_data, st_before, st_between)
    writes = []
    last_st = []                 # status reads since the last write
    pend = {}
    out = []
    for e in ev:
        if e[0] == "MEM":
            out.append("%.6f MEM %s" % (e[1], e[3].split(" ", 3)[3][:150]))
            continue
        t0, t1, n, d, port, val, pc, slot, blk, iff = e[:10]
        if d == "r":
            kind = "ST" if port == 0xC4 else ("RD%02X" % port)
            reg = sel.get(0x7E) if port == 0x7F else None
            out.append("%.6f %s%s x%d =%02X pc %s %s/%s iff %s" % (t0, kind, "" if reg is None else "(r%02X)" % reg, n,
                                                                  val & 0xFF, pc, slot, blk, iff))
            last_st.append((t0, t1, n, port))
            continue
        if port in sel:
            sel[port] = val
            pend[port] = (t0, pc, iff, list(last_st))
            last_st = []
            continue
        sp, part = dpart[port]
        reg = sel[sp]
        if sp in pend:
            ts, pcs, iffs, stb = pend.pop(sp)
        else:
            ts, pcs, iffs, stb = t0, "-", "-", []
        if part == "WV" and reg == 6:
            out.append("%.6f WV 06 data x%d pc %s" % (t0, n, pc)); continue
        writes.append((ts, t0, part, reg, val, pcs, pc, iffs, iff, stb, list(last_st)))
        out.append("%.6f %s %02X=%02X sel@%s data@%s %s/%s iff %s/%s st %d/%d" % (t0, part, reg if reg is not None else 0xFF,
                   val, pcs, pc, slot, blk, iffs, iff, sum(s[2] for s in stb), sum(s[2] for s in last_st)))
        last_st = []
    print("\n== the first %d events" % opt["--start"])
    for o in out[:opt["--start"]]:
        print(o)
    print("\n== PCs: accesses (merged runs count their accesses)")
    pcc = collections.Counter(); pcoff = collections.Counter(); pcw = {}
    for e in ev:
        if e[0] == "MEM":
            continue
        k = (e[6], e[3], "%02X" % e[4], e[7], e[8])
        pcc[k] += e[2]
        if e[9] in ("0", "4"):
            pcoff[k] += e[2]
        pcw.setdefault(k, e[0])
    for k, c in sorted(pcc.items(), key=lambda x: pcw[x[0]]):
        print("pc %s %s port %s slot %s blk %s: %d (interrupts off %d) first %.4f" % (k + (c, pcoff[k], pcw[k])))
    print("\n== pairs: select -> data (us), data -> next access (us)")
    byp = collections.defaultdict(list)
    for i, w in enumerate(writes):
        nxt = writes[i + 1][0] if i + 1 < len(writes) else None
        byp[w[2]].append(((w[1] - w[0]) * 1e6, (nxt - w[1]) * 1e6 if nxt else None, len(w[9]) > 0, len(w[10]) > 0,
                          w[7], w[8]))
    for part, l in sorted(byp.items()):
        sd = [x[0] for x in l]; dn = [x[1] for x in l if x[1] is not None]
        print("%s: %d writes; select->data min %.2f median %.2f max %.1f; data->next min %.2f median %.2f; status read "
              "before the select %d, between %d; iff at select %s" % (part, len(l), min(sd), statistics.median(sd), max(sd),
              min(dn) if dn else -1, statistics.median(dn) if dn else -1, sum(x[2] for x in l), sum(x[3] for x in l),
              dict(collections.Counter(x[4] for x in l))))
    print("\n== registers")
    keyreg = [("WV", 0x02), ("WV", 0xF8), ("WV", 0xF9), ("WV", 0x00), ("WV", 0x01), ("FM1", 0x05), ("FM1", 0x04),
              ("FM0", 0x01), ("FM0", 0xBD), ("FM0", 0x08), ("FM0", 0x04), ("FM0", 0x02), ("FM0", 0x03)]
    for part, reg in keyreg:
        v = [(w[1], w[4]) for w in writes if w[2] == part and w[3] == reg]
        if v:
            print("%s %02X: %d writes: %s" % (part, reg, len(v), ", ".join("%.4f=%02X" % x for x in v[:10])))
    cnt = collections.Counter((w[2], w[3] if w[2] != "WV" or w[3] is None or w[3] < 8 or w[3] > 0xF7 else
                               (w[3] - 8) // 24 * 24 + 8 if w[3] < 0x80 else (w[3] - 0x80) // 24 * 24 + 0x80) for w in writes)
    print("wave register groups (first slot's address): " + ", ".join("%02X:%d" % (r, c) for (p, r), c in
          sorted(cnt.items(), key=lambda x: (x[0][0], x[0][1] or 0)) if p == "WV"))
    print("FM writes: bank 0 %d, bank 1 %d" % (sum(c for (p, r), c in cnt.items() if p == "FM0"),
                                              sum(c for (p, r), c in cnt.items() if p == "FM1")))
    print("\n== wave slots: key-ons and what precedes them (20 ms)")
    wv = [w for w in writes if w[2] == "WV" and w[3] is not None]
    shown = 0; ko = 0; damp = 0; kon = 0
    for i, w in enumerate(wv):
        r = w[3]
        if 0x68 <= r <= 0x7F:
            if w[4] & 0x40:
                damp += 1
            if not w[4] & 0x80:
                ko += 1; continue
            kon += 1
            if shown >= opt["--slots"]:
                continue
            s = r - 0x68
            seq = []
            for x in wv[max(0, i - 80):i]:
                rr = x[3]
                if w[1] - x[1] > 0.02:
                    continue
                for base, name in ((0x08, "WN"), (0x20, "FN"), (0x38, "OCT"), (0x50, "TL"), (0x68, "KEY"), (0x80, "LFO"),
                                   (0x98, "AR"), (0xB0, "DL"), (0xC8, "RR"), (0xE0, "AM")):
                    if base <= rr < base + 24 and rr - base == s:
                        seq.append("%s=%02X(-%.0fus st%d)" % (name, x[4], (w[1] - x[1]) * 1e6, len(x[9]) + len(x[10])))
            print("%.6f slot %d KEY=%02X pc %s iff %s <- %s" % (w[1], s, w[4], w[6], w[8], " ".join(seq)))
            shown += 1
    print("key-ons %d, key-offs %d, writes with DAMP %d" % (kon, ko, damp))

main()
