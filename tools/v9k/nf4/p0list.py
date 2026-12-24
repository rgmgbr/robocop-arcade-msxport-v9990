#!/usr/bin/env python3
"""Every routine that a tick of round 5 or 7 can reach and that touches page 0 (nf4, 2026-12-19; round 7: om4): a static list, with why each is right (WHY).

In a tick page 0 is the rules' page (msx/v9k/v9rul5.inc), in a picture the renderer's. Shared code that a tick calls and that reads,
patches or calls the renderer's page 0 finds the rules' there: STAGE CLEAR's letters were lost that way. tools/v9k/jy10/p0chk.tcl tells
what a run does; this tells what no run has done yet.

    p0list.py [--round 5|7] [--from LABEL ...] [--lines]   (the newest build in build/rom, D4 or not, for the addresses; --lines: the source lines too)

Exit 1 when a routine is in the list that WHY does not know: read it, then mend it or write there why it is right.

How: the sources of the V9K build as tools/stublint.py follows them, label by label; an edge to every label that a routine names (a call,
a jump, an address loaded, a table's row) and to the label that follows it, so that nothing reachable is missed; what is reached beside (the
other maps' rooms, the renderer called by the picture) is in the list too and is for the reader to leave out. The way in: tk_go (the tick) and what
round 5 puts into page 1's copy (msx/v9k/v9gate5.asm j5_img, t5_img, j5_hook). The way stops at `picture` and at the labels of STOP.
Listed: a name or a number of 0100h-3FFFh used as an address, a call or a jump there, the slot and the mapper's ports (0A8h, 0FCh)."""
import argparse
import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/v9k")]
import rul4                                                     # noqa: E402
import stublint as S                                            # noqa: E402

ROUNDS = {5: ("FAR43", "FAR44", "FAR25", rul4.SPEC5),             # a round's own code for page 1 (msx/v9k/v9gate5.asm; round 7's is it with J7B 1), its type bank
          7: ("FAR47", "FAR48", "FAR26", rul4.SPEC7),            # and its boss's rules': every entry of theirs is a way in too; its rules' page
          8: ("FAR51", "FAR52", "FAR53", rul4.SPEC8)}            # (oc4) round 8's: v9gate5.asm with J8B 1; its fight's frame (the robots' logic is in FAR29: MORE)
MORE = {8: ("FAR29",)}                                          # (banks whose entries are ways in too)
BOSS_IN = {8: 0xA009}                                           # (a boss's bank that holds the picture's routines too: a tick comes in by its first three entries, msx/far25.asm's order)
OWN8 = {"FAR50", "FAR51", "FAR52", "FAR53"}
TYPE5, TYPE, BOSS = ROUNDS[5][:3]
ROOTS = {"v9k/v9gate5.asm": "FAR43", "v9k/v9gate7.asm": "FAR47", "v9k/v9gate8.asm": "FAR51", "v9k/v9map8.asm": "FAR50"}   # (one source in several banks; the Makefile's FARn=!msx/... say it for the others)
FLAGS = {"FAR6": (0, 0, 0, 0, 0), "FAR40": (1, 0, 0, 0, 0), "FAR44": (0, 1, 0, 0, 0), "FAR48": (0, 1, 1, 0, 1), "FAR43": (0, 1, 0, 0, 0), "FAR47": (0, 1, 1, 0, 1), "FAR51": (0, 0, 0, 1, 1), "FAR52": (0, 1, 0, 1, 1)}     # J4B, J5B, J7B, J8B, J78 (tools/mkrom.py jxb)
R8 = {"FAR50", "FAR51", "FAR53"}                                  # (V9R8 1: tools/mkrom.py)
R9 = {"FAR54", "FAR55", "FAR58"}                                  # (ot2b: V9R8 and V9R9 1)
WAYS = {"j5_img", "t5_img", "j5_hook", "t5_ec"}                   # (its own labels that a build of these sources has)
OTHERS = {"FAR6", "FAR40", "FAR24", "FAR36", "FAR46", "FAR50", "FAR51", "FAR52", "FAR53",
          "FAR54", "FAR55", "FAR56", "FAR57", "FAR58"}                # the other rounds' type banks and gates (oc2: round 8's four banks; ot2b: round 9's and the ending's), and the drawing of round 7's boss: never at A000h in this round's ticks
OTHER = OTHERS | {"FAR47", "FAR48", "FAR26"}
STOP = {"v9b_lclose": "maps 1 and 2's closing (sd_life asks for the map)", "pump": "a ret in round 5 (j5_hook)", "robo_sprites": "never run in this edition", "x_mg_tick": "map 4's magnets",
        "picture": "the picture itself: page 0 is put back before it (t4_to)",
        "r4_lcl": "round 4's closing (r4t_g)",
        "main": "the loop around the ticks", "restart": "a round's or a life's set-up, by the loop", "x_rt_intro": "a round's text",
        "spawner": "maps 1, 2 and 4: round 5 has J5_SP (j5_hook)", "g4_gate": "round 4's gate", "g2_gate": "map 2's", "v9g_gate": "maps 1 and 2's",
        "r4_on": "round 4's set-up", "j4_hook": "round 4's", "r4t_g": "round 4's", "m4_rs": "round 4's", "x_ar_tick": "round 4's end",
        "ovb_tab": "the set-ups by map", "vn_want": "maps 1 and 2's van", "m2_rnd": "map 2's", "m2_van": "map 2's"}
KEPT = [k[:2] for k in rul4.keeps(rul4.SPEC5)]                   # (the rules' page's own places: no piece lies there)
WHY = [                                                          # (the bank, the routine's name, why it may touch page 0 in a tick; "kept": and only these places)
    ("", r"eux3", "kept: the crowd's second run of slots (XS_BB); t4_t0 and t4_pi carry it over"),
    ("TYPE", r"tyq_m2|x_sd_tk2|x7_one|t5a1|t5_runs", "kept: the crowd's second run of slots"),
    ("GATE", r"s5_one|g5u1|g5b1|j5x5", "kept: the crowd's second run of slots"),
    ("FAR53", r"m8_bck", "kept: the crowd's second run of slots, in the tick that makes round 8's two big robots (x_b6_vt): the rules' page is there (tests/test_oc7.py)"),
    ("GATE", r"s5\w+|g[589]\w+", "kept: the gate's own work (GWORK, 3FC0h on), only ticks use it; round 9's (g9, ot4) the crowd's second run of slots too"),
    ("FAR19", r"sdl_st", "kept: maps 1 and 2's count of pictures for a new life's blink, that nothing of round 5 reads"),
    ("", r"picture", "the picture: t4_to has put its page back"),
    ("GATE", r"t4_15|t4_09|t4_iq|t4_\w+|t5_\w+", "the change of page itself"),
    ("FAR45", r"r4_lcl", "a life's closing: r7t_lcl, its one caller, has put the picture's page there (T5_09)"),
    ("FAR25", r"cw3", "no address: the camera's place less the crane's, a number"),
    ("FAR26", r"rfq1|bt1", "no address: the camera's place at round 7's boss, a number"),
    ("TYPE", r"xsm1|w3t1", "no address: the world's first column, a number"),
    ("", r"sm_one", "no address: the world's first column and line, numbers"),
]
TOK = re.compile(r"\b[A-Za-z_]\w*\b")
NUM = re.compile(r"\(\s*0?([0-3][0-9A-F]{3})h\s*[),+]", re.I)
JNUM = re.compile(r"\b(?:call|jp)\s+(?:\w+\s*,\s*)?0?([0-3][0-9A-F]{3})h", re.I)
PORT = re.compile(r"\(\s*0?(A8|FC)h\s*\)", re.I)
ENDS = re.compile(r"^\s*(?:(ret|jp\s+[^,]+|jr\s+[^,]+|reti|retn)\s*$|d[bws]\b)", re.I)         # (a table's end is no way on)


def choose(rnd):
    """the round whose ticks are followed"""
    global TYPE5, TYPE, BOSS, OTHER, KEPT
    TYPE5, TYPE, BOSS, spec = ROUNDS[rnd]
    OTHER = OTHERS | {b for r, v in ROUNDS.items() if r != rnd for b in v[:3]}
    if rnd == 8:
        OTHER = (OTHER | {"FAR45", "FAR49"}) - OWN8               # (round 7's map and its boss's picture)
    KEPT = [k[:2] for k in rul4.keeps(spec)]


def kind(expr, bank):
    """S.v9k_kind, and the parts by a round's flag in a source that several banks are built from"""
    v = {"V9R8": int(bank in R8 | R9), "V9R9": int(bank in R9)}
    if bank in FLAGS:
        v.update(zip(("J4B", "J5B", "J7B", "J8B", "J78"), FLAGS[bank]))
        v["J5S"] = v["J5B"] - v["J78"]
    names = set(re.findall(r"[A-Za-z_]\w*", expr))
    if names and names <= set(v) and re.fullmatch(r"[\w\s()+|&=!-]+", expr):
        return ("", "off") if eval(re.sub(r"(?<![=!])=(?!=)", "==", expr), {"__builtins__": {}}, v) else ("off", "")           # noqa: S307 (these names and numbers alone)
    return S.v9k_kind(expr)


class NoBuild(Exception):
    """no build in build/rom whose addresses are these sources'"""


def newest(build):
    """One build's ROM, the newest (D4 or not): a clone keeps the builds of many steps, and labels of two of them together are wrong."""
    roms = [p for p in ((build / "rom").glob("game_v9k_test*.rom") if (build / "rom").is_dir() else [])
            if re.fullmatch(r"game_v9k_test\d+(_d4)?\.rom", p.name) and p.with_suffix(".labels").exists()]
    if not roms:
        raise NoBuild(f"no ROM with its labels in {build / 'rom'}: make rom")
    return max(roms, key=lambda p: p.stat().st_mtime)


def values(rom):
    out, at = collections.defaultdict(dict), rom.stat().st_mtime        # bank's name ("" the fixed code) -> label -> value
    for p in sorted(rom.parent.glob(rom.stem + ".*labels")):
        m = re.fullmatch(re.escape(rom.stem) + r"(?:\.(\w+))?\.labels", p.name)
        if m and at - p.stat().st_mtime < 1800:                 # (an older one: a bank that an earlier build of that name had)
            for ln in p.read_text().splitlines():
                q = re.match(r"(\w+):\s+equ \$([0-9a-fA-F]+)", ln)
                if q:
                    out[(m.group(1) or "").upper()][q.group(1)] = int(q.group(2), 16)
    return out


def page0_names(src, val):
    """Names that are addresses in page 0: the maps' equates and the labels of code assembled there."""
    names = {"V9R_AT", "V9P_HUDC", "XS_BB", "GWORK", "G_V9", "sp_ap", "V9_HOLD", "V9_MARK"}
    for f in src.glob("v9k/*.inc"):
        if re.match(r"v9(ram|rul)", f.name):
            names |= {m.group(1) for m in map(S.EQU_RE.match, map(S.strip_comment, f.read_text().splitlines())) if m}
    return {n for n in names if any(0x100 <= v.get(n, 0) < 0x4000 for v in val.values())} | {"XS_BB"}


class Graph:
    def __init__(self, src, makefile, build):
        rom = newest(build)
        self.src, self.val = src, values(rom)
        if not WAYS <= set(self.val[TYPE5]):
            raise NoBuild(f"{rom.name}, the newest build, is older than these sources ({', '.join(sorted(WAYS - set(self.val[TYPE5])))}): make rom")
        self.lint = S.Lint(src, makefile, build)
        self.lint.run()
        self.zero = page0_names(src, self.val)
        # (ot2b: round 9's bank FAR54 has more of v9map7.asm's labels than round 7's FAR45, whose source it is)
        self.made = {path: b for b, path in re.findall(r"\b(FAR\d+)=!msx/([\w/]+\.asm)", Path(makefile).read_text())}
        self.lines, self.where, self.order = collections.defaultdict(list), {}, []
        self.by_name = collections.defaultdict(list)
        self.placed = {}                                        # (om4) (a bank, `J5_SP: equ J5_AT+j5i_sp-j5_img`'s name) -> the label that it is the place in RAM of
        for r in dict.fromkeys(self.lint.roots):
            p = src / r
            if p.exists():
                b = self.bank(r, p)
                self.cur = (b, "-")
                self.scan(p, p, b, False)
                self.order.append(None)
        self.entry = collections.defaultdict(list)              # (a bank, an address of its jump table) -> its labels, or its jump's target's
        rom = rom.read_bytes()
        for b, v in self.val.items():
            at = collections.defaultdict(list)
            for n, x in v.items():
                at[x].append(n)
            k = self.val[""].get(f"{b}_BANK")
            for x in range(0xA000, 0xA100):
                self.entry[b, x] += at[x]
                if k and rom[k * 8192 + x - 0xA000] == 0xC3:
                    self.entry[b, x] += at[rom[k * 8192 + x - 0xA000 + 1] + 256 * rom[k * 8192 + x - 0xA000 + 2]]

    def bank(self, root, path):
        """The bank that a source is assembled in: the one whose labels are its own."""
        m = re.fullmatch(r"far(\d*)\.asm", root)
        if m:
            return f"FAR{m.group(1)}"
        if root in ROOTS:
            return ROOTS[root]
        if self.made.get(root) in self.val:
            return self.made[root]
        if root == "v9k/v9r.asm":
            return "PAGE0"                                      # (the renderer itself, assembled at 0100h)
        own = [x.group(1) for x in map(S.LABEL_RE.match, map(S.strip_comment, path.read_text(errors="replace").splitlines())) if x]
        if not root.startswith("v9k/"):
            return ""
        n = {b: sum(x in v and v[x] >= 0xA000 for x in own) for b, v in self.val.items() if b.startswith("FAR")}
        return max(n, key=n.get)

    def hooks(self):
        """round 5's records for page 1's copy (j5_hook: a place, the three bytes there, the new ones): the calls that they take away."""
        rows = [b for _, _, b in self.lines[TYPE5, "j5_hook"]]
        for i, b in enumerate(rows[:-4]):
            m, old = re.fullmatch(r"dw (\w+)(?:[+-]\d+)?", b), re.fullmatch(r"dw (\w+)", rows[i + 2])
            if m and old and rows[i + 1] in ("db 0CDh", "db 0C3h", "db 0C2h") and rows[i + 3].startswith("db"):
                yield m.group(1), old.group(1)

    def scan(self, path, root, bank, off):
        stack = []
        for n, raw in enumerate(path.read_text(errors="replace").splitlines(), 1):
            code = S.strip_comment(raw)
            m = S.LABEL_RE.match(code)
            equ = re.match(r"^\w+:?\s*equ\b", code, re.I)
            s = code.strip()
            lw = s.lower()
            if re.match(r"if\b", lw):
                stack.append(list(kind(s[2:].strip(), bank)))
                continue
            if lw == "else" and stack:
                stack[-1][0] = stack[-1][1]
                continue
            if lw == "endif" and stack:
                stack.pop()
                continue
            gone = off or any(x[0] == "off" for x in stack)
            if m and not equ and not gone:
                self.cur = (bank, m.group(1))
                self.where.setdefault(self.cur, f"{path.relative_to(self.src).as_posix()}:{n}")
                self.by_name[m.group(1)].append(self.cur)
                self.order.append(self.cur)
            mi = S.INCLUDE_RE.match(raw)
            if mi:
                q = self.lint.find(mi.group(1), path, root)
                if q is not None and not (q.suffix == ".inc" and q.name.startswith("v9rul")):
                    self.scan(q, root, bank, gone)
                continue
            if equ and not gone:
                p = re.match(r"(\w+):?\s*equ\s+\w+_AT\s*\+\s*(\w+)\s*-\s*\w+_img\s*$", s, re.I)
                if p:
                    self.placed[bank, p.group(1)] = p.group(2)
            if gone or not s or equ or lw.startswith("error"):
                continue
            body = code[m.end():] if m and not equ else code
            if body.strip():
                self.lines[self.cur].append((path.relative_to(self.src).as_posix(), n, body.strip()))

    def target(self, name, bank):
        name = self.placed.get((bank, name), name)
        c = self.by_name.get(name)
        if not c:
            x = re.fullmatch(r"X(\d+)_(\w+)", name)
            c = [k for k in self.by_name.get(x.group(2), []) if k[0] == f"FAR{x.group(1)}"] if x else []
        own = [k for k in c if k[0] == bank]
        fixed = [k for k in c if k[0] == ""]
        return own or fixed or c

    def entries(self, body):
        """The far calls of a routine: `ld hl,FAR_AT+k` (or an equate of the jump tables': msx/equ.inc) with the nearest `ld a,FARn_BANK`."""
        banks = [(i, f"FAR{m.group(1)}") for i, (_, _, b) in enumerate(body) for m in [re.search(r"\bld\s+a\s*,\s*FAR(\d*)_BANK", b)] if m]
        for _, _, b in body:                                    # (msx/enemies.asm tyx: the map's type bank)
            for n in re.findall(r"\b(\w+)-FAR_AT", b):
                for q in self.entry.get((TYPE, self.val[""].get(n, 0)), []):
                    yield from (k for k in self.by_name.get(q, []) if k[0] == TYPE)
        for i, (_, _, b) in enumerate(body):
            m = re.search(r"\bld\s+(?:hl|de|bc)\s*,\s*(\w+)(?:\+(\d+))?", b) or re.search(r"\b(?:call|jp)\s+(?:\w+\s*,\s*)?(\w+)()\s*$", b)
            if not m or (m.group(1) in self.by_name):
                continue
            x = 0xA000 if m.group(1) == "FAR_AT" else self.val[""].get(m.group(1), 0)
            if not 0xA000 <= x < 0xA100:
                continue
            x += int(m.group(2) or 0)
            near = sorted((abs(i - k), b) for k, b in banks)
            for b in ([near[0][1]] if near else [b for b in self.val if b not in OTHER]):        # (a helper may name the bank: then every bank that has the equate's name)
                for n in self.entry.get((b, x), []):
                    if near or n.endswith(m.group(1)):
                        yield from (k for k in self.by_name.get(n, []) if k[0] == b)

    def reach(self, roots):
        follow = {a: b for a, b in zip(self.order, self.order[1:]) if a and b and a[0] == b[0]}
        gone = set(self.hooks())
        self.wrapped = []
        seen, todo = {}, [(r, None) for r in roots]
        while todo:
            k, frm = todo.pop()
            if k in seen:
                continue
            seen[k] = frm
            if k[1] in STOP:
                continue
            body, page = [], True
            for r in self.lines.get(k, []):                     # (what runs between T5_09 and T5_15 has the picture's page 0: told, not followed)
                if re.search(r"\bcall\s+t[45]_09\b", r[2], re.I):
                    page = False
                elif re.search(r"\b(?:call|jp)\s+t[45]_15\b", r[2], re.I):
                    page = True
                elif page:
                    body.append(r)
                    continue
                if k not in self.wrapped:
                    self.wrapped.append(k)
            for _, _, b in body:
                for t in set(TOK.findall(b)) - {o for p, o in gone if p == k[1]}:
                    todo += [(x, k) for x in self.target(t, k[0]) if x not in seen]
            cut = {o for p, o in gone if p == k[1]}
            todo += [(x, k) for x in self.entries([r for r in body if not cut & set(TOK.findall(r[2]))]) if x not in seen]
            if k in follow and not (body and ENDS.match(body[-1][2])):
                todo.append((follow[k], k))
        return seen

    def touches(self, k):
        out = []
        for f, n, b in self.lines.get(k, []):
            own = {t for t in TOK.findall(b) if t in self.zero and not any(x[0] == k[0] and 0x4000 <= self.val[k[0]].get(t, 0) for x in self.by_name.get(t, []))}
            own |= {t for t in re.findall(r"\(\s*([A-Za-z_]\w*)(?:[+-][^()]*)?\)", b) if 0x100 <= self.val[k[0]].get(t, self.val[""].get(t, 0)) < 0x4000}
            nums = [x for x in NUM.findall(b) + JNUM.findall(b) if int(x, 16) >= 0x100]
            if own or nums or PORT.search(b):
                at = {self.val[k[0]].get(t, self.val[""].get(t, max(v.get(t, -1) for v in self.val.values()))) for t in own} | {int(x, 16) for x in nums}
                out.append((f, n, b, at))
        return out


def why(k, lines):
    w = next((w for b, n, w in WHY if {"GATE": TYPE5, "TYPE": TYPE}.get(b, b) == k[0] and re.fullmatch(n, k[1])), None)
    if w and w.startswith("kept:") and not all(any(x <= a < y for x, y in KEPT) for r in lines for a in r[3]):
        return None
    return w


def run(src, makefile, build, names=("tk_go", "j5_img", "t5_img", "j5_hook", "isr_vbl"), rnd=5):
    """The graph, what a tick reaches (a routine -> the one that names it) and what of it touches page 0."""
    choose(rnd)
    g = Graph(src, makefile, build)
    roots = [k for r in names for k in g.by_name.get(r, []) if k[0] not in OTHER]
    few = BOSS_IN.get(rnd, 0)
    for n in [n for n, x in g.val[BOSS].items() if x < few]:    # (each a jump alone: the picture's jumps stand behind the last one with no name between)
        g.lines[BOSS, n] = g.lines[BOSS, n][:1]
    roots += [k for b in (TYPE, BOSS, *MORE.get(rnd, ())) for x in range(0xA000, few if few and b == BOSS else 0xA100)
              for n in g.entry.get((b, x), []) for k in g.by_name.get(n, []) if k[0] == b]
    seen = g.reach(roots)
    return g, seen, {k: v for k, v in ((k, g.touches(k)) for k in seen) if v}


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lines", action="store_true")
    ap.add_argument("--round", type=int, choices=sorted(ROUNDS), default=5)
    ap.add_argument("--from", dest="roots", nargs="*", default=["tk_go", "j5_img", "t5_img", "j5_hook", "isr_vbl"])
    a = ap.parse_args(argv[1:])
    g, seen, hits = run(ROOT / "msx", ROOT / "Makefile", ROOT / "build", a.roots, a.round)
    print("stopped at: " + "; ".join(f"{n} ({STOP[n]})" for n in sorted({k[1] for k in seen} & set(STOP))))
    print("with the picture's page 0 put back (T5_09, T5_15) around their calls: " + ", ".join(f"{b or 'fixed'} {n}" for b, n in sorted(g.wrapped)))
    print(f"{len(seen)} routines reached of {len(g.where)}; {len(hits)} touch page 0, its ports or its mapper")
    unknown = 0
    for k in sorted(hits, key=lambda k: g.where[k]):
        way, x, w = [], k, why(k, hits[k])
        while x is not None and len(way) < 6:
            way.append(x[1])
            x = seen[x]
        unknown += w is None
        print(f"{k[0] or 'fixed'} {k[1]}: {w or 'NOT KNOWN: read it'}  (<- {' <- '.join(way[1:])})")
        for f, n, b, _ in hits[k]:
            if a.lines or w is None:
                print(f"    {f}:{n}: {b}")
    print(f"{unknown} not known")
    return 1 if unknown else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
