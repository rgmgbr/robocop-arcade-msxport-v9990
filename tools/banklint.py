#!/usr/bin/env python3
"""The far banks' bank-safety lint (LINT1, after map 3's crash: build/archive/m2/int/cr1.md).

Code in a far bank (msx/far*.asm and what each includes) runs mapped at A000h-BFFFh. A routine of the
fixed code (msx/game.asm, msx/ram2.asm, msx/ramx.asm and their includes) that leaves another bank at
A000h on its way out must never be called or jumped to plainly from a far bank: its return would run
that other bank's bytes at the caller's address. FAR17's o13_free did so (en_damage's score_add and hop
end in msx/enemies.asm tyx, which leaves the type bank FAR6 at A000h). Such routines are reached through
fx_keep or fx_far (msx/isr.asm), which put the caller's bank back.

The rule checked:
- every routine's exit banks are found by following its code from its label (fall-through, jp, jr, djnz,
  call, ret; conditional ones both ways) with a small model of the A000h bank, registers A, B and H, the
  label HL holds, and the pushed values: mapa and `ld (BANK_A000),a` map A's value; `ld a,(sh_a)` and
  `ld hl,(sh_8)` (H) read the bank mapped now; `ld a,NAME_BANK` is a bank by name; `ld a,(st_xbank)` the
  type bank (FAR6_BANK in maps 2-7, tools/mkrom.py); push/pop of AF, BC and HL, `ld a,b`, `ld b,a`,
  `ld a,h` carry them, and a code byte patched with `ld (LABEL+1),a` (msx/ramx.asm f10c) is read back
  (fx_keep's, fx_far's, pv_fix_w's and f10c's restores are found that way, not assumed). A called routine's
  exits come back as its summary, iterated to a fixed point: A as its caller gave it is ARG (mapa's
  summary is "A's bank"), and a `jp (hl)` on the HL its caller gave (kb_map, far_go, cold_jp, jp_hl) takes
  the caller's `ld hl,LABEL` target's own exits;
- then, in each far bank, every plain `call` (to its own code or out) must come back with that bank or an
  unchanged one; a tail `jp` out that leaves another bank makes the routine's own exits so, and its callers
  are checked (-v lists those tail jumps);
- and anywhere, a call into a far bank's jump table (equ.inc's FAR_AT entries) is flagged when another bank
  is known to be mapped there (from a far bank: always, unless it is its own table).

Its limits (each errs towards silence; the hits it prints are real paths in the source):
- `jp (ix)`, `jp (iy)`, and a `jp (hl)` whose HL is not a known label are taken to keep the bank (the
  dispatch through a table is not followed); registers B and H are taken as kept across calls, A and HL
  across mapa and map8 only;
- macro bodies (msx/budget.asm, msx/enemies.asm ldi8) are skipped; their invocations are no-ops;
- conditional assembly is read for the product build (LAB 0, CHEAT 0, INVULN 0; --def NAME=V changes it), and
  twice for RBV, 0 and 1 (BM1b: FAR27, added by the lab builds only, and its callers under `if RBV`);
  a condition it cannot evaluate takes its first branch (`error` lines are no-ops);
- the interrupt routine and the sound (bank 3Fh at 8000h) are not followed: they restore their banks.

usage: banklint.py [--src DIR] [--def NAME=VALUE ...] [-v]
       prints each hit as "FILE:LINE: FARn call routine (exits: ...)" and exits 1 if there is one.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

FIXED = ("game.asm", "ram2.asm", "ramx.asm")       # the fixed code: the main ROM pages and the RAM code
DEFS = {"LAB": 0, "CHEAT": 0, "INVULN": 0}          # the product build (unknown names: the first branch)
CONDS = {"z", "nz", "c", "nc", "po", "pe", "p", "m"}
XBANK = "FAR6_BANK"                                  # st_xbank: tools/mkrom.py's st_tab rows, maps 2-7
XBANK4 = "FAR40_BANK"                                # (jy5) map 4's type bank, msx/far6.asm again: its code runs on map 4
                                                     # alone, where st_xbank names it and msx/v9k/v9gate4.asm r4_ram writes
                                                     # it over the RAM code's ld a,FAR6_BANK: what leaves the type bank at
                                                     # A000h leaves FAR40 there
XBANK3 = "FAR44_BANK"                                # (nf2) map 3's, the same way (msx/v9k/v9gate5.asm r5_ram)
XBANK5 = "FAR48_BANK"                                # (om2) map 5's (msx/v9k/v9gate7.asm r7_ram)
XBANK6 = "FAR52_BANK"                                # (oc2) map 6's (msx/v9k/v9gate8.asm r8_ram)
KEEP = "KEEP"
UNK = "UNK"
ARG = "ARG"
HLARG = "HLARG"                                      # HL as given by the caller
HLJ = "HLJ"                                          # an exit through that HL
LABEL_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_.]*)\s*:(.*)$")


def strip_comment(line: str) -> str:
    out, q = [], None
    for ch in line:
        if q:
            if ch == q:
                q = None
        elif ch in "'\"":
            q = ch
        elif ch == ";":
            break
        out.append(ch)
    return "".join(out).strip()


def eval_cond(expr: str, defs: dict) -> bool | None:
    e = re.sub(r"(?<![<>!=])=(?!=)", "==", expr)
    e = re.sub(r"\b0([0-9A-Fa-f]+)h\b|\b([0-9][0-9A-Fa-f]*)h\b", lambda m: str(int(m.group(1) or m.group(2), 16)), e)
    names = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", e))
    if "$" in e or not names <= set(defs):
        return None
    try:
        return bool(eval(e, {"__builtins__": {}}, dict(defs)))
    except Exception:
        return None


class Unit:
    """One assembled source: its code as a list of (file, line, mnemonic, operands) and its labels."""

    def __init__(self, name: str, top: Path, defs: dict):
        self.name, self.ins, self.labels, self.equs = name, [], {}, {}
        self.bank = None
        m = re.fullmatch(r"far(\d*)\.asm", top.name)
        if m:
            self.bank = f"FAR{m.group(1)}_BANK"
        self._read(top, defs, set())

    def _read(self, path: Path, defs: dict, seen: set) -> None:
        if not path.is_file() or path in seen:
            return                                   # (generated includes: build/ files, not code)
        seen.add(path)
        stack = []                                   # per `if`: (taking now, a branch taken already)
        in_macro = False
        for n, raw in enumerate(path.read_text(errors="replace").splitlines(), 1):
            line = strip_comment(raw)
            if not line:
                continue
            low = line.lower()
            word = low.split()[0]
            if in_macro:
                if word == "endm":
                    in_macro = False
                continue
            if word in ("if", "else", "endif"):
                if word == "if":
                    v = eval_cond(line[2:].strip(), defs)
                    take = True if v is None else v
                    on = all(t for t, _ in stack)
                    stack.append((on and take, take))
                elif word == "else":
                    t, was = stack.pop()
                    on = all(t for t, _ in stack)
                    stack.append((on and not was, True))
                else:
                    stack.pop()
                continue
            if stack and not stack[-1][0]:
                continue
            m = LABEL_RE.match(line)
            if m:
                name, rest = m.group(1), m.group(2).strip()
                if rest.lower().startswith("macro"):
                    in_macro = True
                    continue
                if rest.lower().startswith("equ"):
                    self.equs[name] = rest[3:].strip()
                    continue
                self.labels.setdefault(name, len(self.ins))
                line = rest
                if not line:
                    continue
                low = line.lower()
                word = low.split()[0]
            if word == "include":
                inc = line.split(None, 1)[1].strip().strip('"')
                self._read(path.parent / inc, defs, seen)
                continue
            ops = line[len(word):].strip()
            self.ins.append((path.name, n, word, [o.strip() for o in split_ops(ops)] if ops else []))


def split_ops(s: str) -> list:
    out, depth, cur, q = [], 0, "", None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in "'\"":
            q = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            out.append(cur)
            cur = ""
            continue
        cur += ch
    out.append(cur)
    return out


class Lint:
    def __init__(self, src: Path, defs: dict):
        self.units = {}
        for f in FIXED:
            self.units[f] = Unit(f, src / f, defs)
        for p in sorted(src.glob("far*.asm")):
            if re.fullmatch(r"far\d*\.asm", p.name):
                self.units[p.name] = Unit(p.name, p, defs)
        self.jtab = {}                               # NAME -> [(unit, index of j_NAME)]
        for u in self.units.values():
            for lab, i in u.labels.items():
                if lab.startswith("j_"):
                    self.jtab.setdefault(lab[2:], []).append((u, i))
        self.summ = {}                               # (unit, index) -> frozenset of exit banks
        self.hits = []
        self.tails = []                              # (the far units' tail jumps that leave another bank: not hits)

    def resolve(self, unit: Unit, name: str):
        """(unit, index) of the code a name reaches from `unit`, or None (data, a constant, unknown)."""
        if name in unit.labels:
            return unit, unit.labels[name]
        main = self.units["game.asm"]
        if unit.bank is not None or unit.name != "game.asm":
            if name in main.labels:
                return main, main.labels[name]
        js = self.jtab.get(name, [])
        own = [j for j in js if j[0] is unit]
        if own:
            return own[0]
        if len(js) >= 1:
            return js[0]
        return None

    def apply(self, unit: Unit, res, bank, a, hl) -> list:
        """A callee's exits seen from its caller (bank, A and HL there): KEEP is the caller's bank, ARG its A;
        an exit through HL (a jp (hl) on the HL it was given: kb_map, far_go, jp_hl) takes the caller's HL
        target's own exits when the caller loaded HL with a label, stays such an exit when the caller passes its
        own HL on, and is taken to keep the bank when HL is not known."""
        sub = lambda v, bk, av: bk if v == KEEP else av if v == ARG else v
        outs = []
        for s in res:
            if not isinstance(s, tuple):
                outs.append(sub(s, bank, a))
                continue
            bv, av = sub(s[1], bank, a), sub(s[2], bank, a)
            t = self.resolve(unit, hl) if hl not in (None, HLARG) else None
            if hl == HLARG:
                outs.append((HLJ, bv, av))
            elif t is not None:
                outs.extend(sub(s2[1] if isinstance(s2, tuple) else s2, bv, av) for s2 in self.summary(*t))
            else:
                outs.append(bv)
        return outs

    def exits(self, unit: Unit, start: int, check: bool = False) -> frozenset:
        """The banks at A000h where the code from `start` returns (the summary), following it with the model;
        with check, the far units' calls are checked (and the far entries' banks everywhere)."""
        out = set()
        seen = set()
        own = (KEEP, unit.bank) if unit.bank else (KEEP,)
        if unit.bank in (XBANK4, XBANK3, XBANK5, XBANK6):
            own += (XBANK,)
        work = [(start, KEEP, ARG, UNK, UNK, HLARG, (), ())]
        while work:
            st = work.pop()
            if st in seen or len(seen) > 40000:
                continue
            seen.add(st)
            i, bank, a, b, h, hl, stk, pat = st
            if i >= len(unit.ins):
                continue
            f, n, w, ops = unit.ins[i]
            nxt = i + 1

            def go(j, bank=bank, a=a, b=b, h=h, hl=hl, stk=stk, pat=pat):
                work.append((j, bank, a, b, h, hl, stk[-8:], pat))

            if w in ("db", "dw", "ds", "defb", "defw", "defs", "dm", "org", "incbin", "seek", "end"):
                continue                             # (code ran into data: no path on)
            if w in ("ret", "reti", "retn"):
                out.add(bank)
                if ops and ops[0].lower() in CONDS:
                    go(nxt)
                continue
            if w in ("jp", "jr", "djnz", "call"):
                cond = len(ops) == 2 and ops[0].lower() in CONDS
                tgt = ops[-1] if ops else ""
                if w == "djnz":
                    cond, b = True, UNK
                if tgt.lower() == "(hl)" and hl not in (None, HLARG):
                    tgt = hl                         # (HL loaded with a label here: that label's code)
                elif tgt.lower() == "(hl)" and hl == HLARG:
                    out.add((HLJ, bank, a))          # (the jump through the HL it was given: its caller's)
                    continue
                elif tgt.lower() in ("(hl)", "(ix)", "(iy)"):
                    out.add(bank)                    # (a computed jump: taken to keep the bank)
                    continue
                r = self.resolve(unit, tgt)
                local = r is not None and r[0] is unit
                if check and r is not None and r[0].bank and r[0] is not unit and \
                        (bank == KEEP and unit.bank or bank not in (KEEP, UNK, r[0].bank) and not
                         isinstance(bank, tuple)):
                    self.hits.append((f, n, unit.name, w, tgt, f"{r[0].name}'s entry with "
                                      f"{unit.bank if bank == KEEP else bank} mapped"))
                if w == "call" or not local:
                    outs = [KEEP] if r is None else self.apply(unit, self.summary(*r), bank, a, hl)
                    if w == "call":
                        bad = sorted({o[1] if isinstance(o, tuple) else o for o in outs} - set(own))
                        if check and unit.bank and bad:
                            self.hits.append((f, n, unit.name, w, tgt, ", ".join(bad)))
                        for o in outs:
                            nb = o[1] if isinstance(o, tuple) else o
                            if check and unit.bank and nb not in own:
                                nb = bank            # (flagged: go on as if it were kept)
                            keep = tgt in ("mapa", "map8")      # (they keep every register but F)
                            go(nxt, bank=nb, a=a if keep else UNK, hl=hl if keep else None)    # (B and H: kept)
                    else:
                        if check and unit.bank:
                            bad = sorted({o[1] if isinstance(o, tuple) else o for o in outs} - set(own))
                            if bad:
                                self.tails.append((f, n, unit.name, w, tgt, ", ".join(bad)))
                        out.update(outs)             # (a tail jump out: its exits are ours)
                    if cond:
                        go(nxt)
                    continue
                go(r[1])
                if cond:
                    go(nxt)
                continue
            if w == "rst":
                go(nxt, a=UNK, b=UNK, h=UNK, hl=None)
                continue
            # the model's registers
            dst = ops[0].lower() if ops else ""
            src = ops[1] if len(ops) > 1 else ""
            sl = src.lower()
            if w == "ld" and dst in ("(bank_a000)", "(0b000h)"):
                go(nxt, bank=a)
                continue
            m = re.fullmatch(r"\(([A-Za-z_][A-Za-z0-9_]*)\+1\)", dst) if w == "ld" else None
            if m and m.group(1) in unit.labels and sl == "a":
                go(nxt, pat=tuple(sorted(dict(pat, **{m.group(1): a}).items())))
                continue                             # (a code byte patched: msx/ramx.asm f10c's ld a,0)
            if w == "ld" and dst == "a":
                here = [v for k, v in pat if unit.labels.get(k) == i]
                if here:
                    na = here[0]
                elif sl == "(sh_a)":
                    na = bank
                elif sl == "(st_xbank)":
                    na = XBANK
                elif re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*_BANK", src):
                    na = src
                else:
                    na = {"b": b, "h": h}.get(sl, UNK)
                go(nxt, a=na)
                continue
            if w == "ld" and dst == "b":
                go(nxt, b=a if sl == "a" else UNK)
                continue
            if w == "ld" and dst == "hl":
                go(nxt, h=bank if sl == "(sh_8)" else UNK,
                   hl=src if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", src) and self.resolve(unit, src) else None)
                continue
            if w == "ld" and dst in ("h", "l"):
                go(nxt, h=a if dst == "h" and sl == "a" else h if dst == "l" else UNK, hl=None)
                continue
            if w == "push":
                v = (a, None) if dst == "af" else (b, None) if dst == "bc" else (h, hl) if dst == "hl" else (UNK, None)
                go(nxt, stk=stk + (v,))
                continue
            if w == "pop":
                v, s2 = (stk[-1], stk[:-1]) if stk else ((UNK, None), ())
                if dst == "af":
                    go(nxt, a=v[0], stk=s2)
                elif dst == "bc":
                    go(nxt, b=v[0], stk=s2)
                elif dst == "hl":
                    go(nxt, h=v[0], hl=v[1], stk=s2)
                else:
                    go(nxt, stk=s2)
                continue
            if w == "ex" and dst == "(sp)":
                if sl == "hl":
                    top = stk[-1] if stk else (UNK, None)
                    go(nxt, h=top[0], hl=top[1], stk=stk[:-1] + ((h, hl),) if stk else ())
                else:
                    go(nxt, stk=stk[:-1] + ((UNK, None),) if stk else ())
                continue
            if w == "ex":
                go(nxt, a=UNK if dst == "af" else a, h=UNK if dst == "de" else h, hl=None if dst == "de" else hl)
                continue
            na = a
            if (w in ("xor", "sub", "add", "adc", "sbc", "inc", "dec", "cpl", "neg", "rla", "rra", "rlca", "rrca",
                      "daa", "in", "rl", "rr", "rlc", "rrc", "sla", "sra", "srl", "res", "set", "ld", "exx")
                    and (dst == "a" or w in ("cpl", "neg", "rla", "rra", "rlca", "rrca", "daa")
                         or (w in ("xor", "sub") and len(ops) == 1 and dst != "a"))):
                na = UNK
            if w in ("and", "or") and len(ops) == 1 and dst != "a":
                na = UNK
            nb = b
            if w in ("ld", "inc", "dec", "in", "rl", "rr", "rlc", "rrc", "sla", "sra", "srl", "res", "set") and \
                    dst in ("b", "bc") or w == "exx":
                nb = UNK
            nh, nhl = h, hl
            if w in ("inc", "dec", "add", "adc", "sbc", "rl", "rr", "sla", "sra", "srl", "res", "set") and \
                    dst in ("h", "hl", "l") or w == "exx":
                nh, nhl = UNK, None
            go(nxt, a=na, b=nb, h=nh, hl=nhl)
        return frozenset(out)

    def summary(self, unit: Unit, i: int) -> frozenset:
        return self.summ.get((unit.name, i), frozenset())

    def run(self) -> list:
        entries = [(u, i) for u in self.units.values() for i in sorted(set(u.labels.values()))]
        for _ in range(50):                          # every unit's summaries grow to their fixed point
            changed = False
            for u, i in entries:
                s = self.exits(u, i)
                if s != self.summ.get((u.name, i), frozenset()):
                    self.summ[(u.name, i)] = s
                    changed = True
            if not changed:
                break
        else:
            raise SystemExit("banklint: the summaries did not settle")
        for u, i in entries:                         # then each far unit's calls out
            if u.bank is not None:
                self.exits(u, i, check=True)
        return sorted(set(self.hits), key=lambda h: (h[0], h[1]))

    def leaky(self) -> list:
        """The fixed code's labels whose exits are not all KEEP (for -v)."""
        out = []
        for f in FIXED:
            u = self.units[f]
            for lab, i in u.labels.items():
                s = self.summ.get((f, i), frozenset())
                if s - {KEEP}:
                    out.append((f, lab, sorted(map(str, s))))
        return out


def main(argv: list) -> int:
    src = Path(__file__).resolve().parent.parent / "msx"
    defs = dict(DEFS)
    verbose = "-v" in argv
    args = [a for a in argv if a != "-v"]
    while args:
        a = args.pop(0)
        if a == "--src":
            src = Path(args.pop(0))
        elif a == "--def":
            k, v = args.pop(0).split("=", 1)
            defs[k] = int(v, 0)
        else:
            print(__doc__.split("usage:")[1].strip(), file=sys.stderr)
            return 2
    runs = [defs] if "RBV" in defs else [dict(defs, RBV=0), dict(defs, RBV=1)]   # (BM1b) the product and the lab
    hits = []                                       # builds: FAR27 (RBV 1 only) and every caller under `if RBV`
    for d in runs:
        lint = Lint(src, d)
        hits += [h for h in lint.run() if h not in hits]
    if verbose:
        for f, lab, s in lint.leaky():
            print(f"leaky {f} {lab}: {' '.join(s)}")
    if verbose:
        for f, n, u, w, tgt, why in sorted(set(lint.tails), key=lambda h: (h[0], h[1])):
            print(f"tail {f}:{n}: {u[:-4].upper()} {w} {tgt} (exits: {why}; its callers are checked)")
    for f, n, u, w, tgt, why in hits:
        print(f"{f}:{n}: {u[:-4].upper()} {w} {tgt} (exits: {why})")
    print(f"banklint: {len(hits)} hit(s) in {sum(1 for u in lint.units.values() if u.bank)} far units")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
