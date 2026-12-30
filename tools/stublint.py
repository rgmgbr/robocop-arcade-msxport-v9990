#!/usr/bin/env python3
"""The V9990 edition's stub lint (m2a, 2026-12-12): the V9K build never reads a stubbed blob.

The V9990 edition (`make rom`, V9K_ROM=1) leaves out the MSX2 edition's V9958 pictures: each such blob is an "@"
stub in the Makefile's rom recipe (`--blob NAME=$(if $(filter 1,$(V9K_ROM)),@)...`, `--blobhi` likewise), so
tools/mkrom.py gives it no bank and NAME_BANK 1 (a code bank), or the poison bank in a `make rom V9K_POISON=1`
build. A stub read would show code (or the poison) as a picture, and a stub's bank read in the logic's time would
change the logic's timing.

The rule checked, on the sources the V9K build assembles (msx/game.asm, the Makefile's --ram2, --ramx, --far,
--farx and --snd files, and what each includes, followed with their conditions): every use of
- a stub's bank (NAME_BANK of every V9K stub the Makefile names; with SPD a stub, also SPD_S3B and SPD_W3B, the
  delta's heads, tools/mkrom.py), or of an equate that names one (`X: equ VAN27_BANK+1`: any expression);
- and every reference to the pictures' bank variables (bm_b, gn_b, fld_b, fld8_b, bk_b, spr_hb: msx/far4.asm
  x_map_set's row; a store `ld (NAME),a` is not a read), or to an equate that is one of them (`X: equ bk_b`; an
  expression such as `bk_b+1` is another variable and is not followed)
- (jy2) and every `add a,SPR_BANK`: a record or a pool entry of RoboCop's V9958 blob, whose banks past its head the
  V9K build leaves out (tools/v9k/jy2/sprhead.py; a plain `ld a,SPR_BANK` maps the head or puts the sound chip away)
- (nf0) and every use of a bank that the V9K build leaves out with the maps nobody plays yet (the Makefile's V9LATER: their
  grids' and lists' M<n>_BANK and S<n>_BANK, and the boss banks of its `$(if $(call V9OUT,<n>),--far -,--far msx/far<k>.asm)`),
  which round 5's data may hold now
lies inside `if V9K == 0` (or the `else` of `if V9K`), where the V9K build does not assemble it. The exceptions are
explicit lists below, each entry with its reason:
- DEAD: routines proven dead in the V9K build (never run: their callers are gated, or the V9K flow never reaches
  them); the dynamic proof is the poison build's courses (tools/v9k/m2a/, 0 maps of the poison bank);
- REFS: references that are no read of a stub (the setter's store, a pointer whose one reader is gated);
- GENERATED: the includes that are build products (build/rom, build/conv, build/conv/m27, build/conv/bonus,
  build/conv/ending, build/v9k/game to game9: tables and equates of tools/mkrom.py, the converters and
  tools/v9k/mkv9game.py). Any other include that resolves nowhere in the source tree is an error;
- TABLES: the generated tables' rows that name a stub's bank, with the code that reads the row. When a build is
  there, every generated table the V9K build includes is scanned for the tokens; without one, they are not.
A list entry that no longer matches is an error too (the lists stay exact; TABLES only when a build is there).

The conditions (m2a's review): `if V9K == 0` (`!V9K`) is assembled only without V9K and its `else` only with it;
`if V9K` (`V9K != 0`) the other way round. A product with V9K (`if V9K * X`, `if V9K & X`) is assembled only with
V9K, but its `else` in both builds (X may be 0); `if (V9K == 0) & X` likewise, only without V9K and its `else` in
both. Any other condition is taken as assembled, both branches.

Its limits: macros are read as plain lines; a read through a register holding a variable's address (vm_ctab's
pointers) is followed by hand (REFS names the reader); a bank number that reaches the code as a number, or a row
built at run time, is invisible here: the poison build's courses are the proof for those (tools/v9k/m2a/
m2a_watch.tcl; e.g. okl4's load of SM7 through the effects' table, TABLES' entry, is the one the watch sees).

usage: stublint.py [--src DIR] [--makefile FILE] [--build DIR] [-v]   prints each hit as "FILE:LINE: ROUTINE TOKEN"
and exits 1 if there is one (or a stale list entry, an include it cannot follow, or a stub the m2a set expects is
missing from the Makefile).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VARS = ("bm_b", "gn_b", "fld_b", "fld8_b", "bk_b", "spr_hb")
# (m2a) the blobs the V9K build must leave out (rom.md (e)); the older stubs (K3c, K5) are read from the Makefile too
# (map 1's BIKE and ED stay: their loads time ED-209's arrival, msx/ed209.asm et_w0 and el_line)
M2A_STUBS = ("VAN27", "DF27", "BK27", "FL27", "FL28", "BM27", "GN27", "SPD", "FLD", "BM", "GN")
# (jy2) the later maps' V9958 pictures: map 4's boss, map 3's, map 5's robots, their bombs, map 5's boss, map 7's missile
JY2_STUBS = ("BS4", "CRN3", "RB5", "BMB", "BS5", "M26")
# (jy2) RoboCop's blob SPR is cut to its head in the V9K build (tools/v9k/jy2/sprhead.py): its records and pool are
# reached by a bank counted from SPR_BANK, always as this instruction; each site must be a routine of DEAD
SPR_CUT_RE = re.compile(r"--blob\s+SPR=\$\(if \$\(filter 1,\$\(V9K_ROM\)\),\S*spr_head\.bin --blob \$\(if \$\(filter 55,\$\(LAB\)\),ROOMA=~11,"
                        r"V9H4=\S+ --blob V4A=\S+ --blob FAR35=!msx/v9k/v9map4\.asm\),")     # (jy4: map 4's data in the cut's banks)
SPR_POOL_RE = re.compile(r"\s*add\s+a\s*,\s*SPR_BANK\s*", re.I)
SPR_POOL = "SPR_BANK+"
STUB_RE = re.compile(r"--blob(?:hi)?\s+(\w+)=\$\(if \$\(filter 1,\$\(V9K_ROM\)\),@\)")
SRC_RE = re.compile(r"--(?:far|farx|ram2|ramx|snd)\s+(msx/[\w/]+\.asm)|\bFAR\d+=!(msx/[\w/]+\.asm)")      # (a blob's place, or a name of V9R5BANKS)
LATER_RE = re.compile(r"^V9LATER\s*\?=\s*([\d,]*)", re.M)      # (nf0) the maps left out, and their boss banks
LATER_FAR_RE = re.compile(r"\$\(if \$\(call V9OUT,(\d)\),--far -,--far msx/far(\d+)\.asm\)")
LABEL_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):")
EQU_RE = re.compile(r"^\s*([A-Za-z_]\w*):\s*equ\b(.*)$", re.I)
TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
INCLUDE_RE = re.compile(r'^\s*include\s+"([^"]+)"', re.I)
GEN_DIRS = ("rom", "conv", "conv/m27", "conv/bonus", "conv/ending", "v9k/game")     # (in build/)

# Routines that never run in the V9K build: (file, routine) -> the reason
DEAD = {
    ("robosprites.asm", "rec_of"): "his V9958 record (spr_hb); its callers are robo_sprites' (msx/frame.asm picture returns "
                                   "before robo_sprites with V9K)",
    ("bullets.asm", "pool_src"): "(jy2) a pool entry of SPR (the banks the V9990 edition cuts): rs_upload and his colour "
                                 "rows (robo_sprites only), msx/isr.asm pc_get and pc_fuse (the scenery pieces' masks: "
                                 "PCMAPS 0 and PCR8 empty with V9K)",
    ("bud_far.asm", "ppa2"): "(jy2) his one-layer row's pool entry (SPR's cut banks): the V9958 budget, robo_sprites only",
    ("far10.asm", "xtc1"): "(jy2) x_tipc10's colour rows (SPR's cut banks): msx/swfar.asm sat_rows, robo_sprites only",
    ("bud_far.asm", "bv4"): "(jy2) the bombs' ball's patterns (BMB): bb_v7, x_pjc's start, robo_sprites only",
    ("bud_far.asm", "pj_pix"): "the projectiles' V9958 rows (x_bud, from robo_sprites' budget: skipped with V9K)",
    ("bud_far.asm", "pjc0"): "pj_pix's tail (the same)",
    ("far10.asm", "x_tip10"): "robo_sprites' (rs_rm): skipped with V9K",
    ("far10.asm", "x_flg10"): "robo_sprites' rs_rm: skipped with V9K",
    ("budget.asm", "en_rec"): "the V9958 budget (ENE): msx/budget.asm runs from robo_sprites only (skipped with V9K, K5)",
    ("budget.asm", "er_l92"): "the same budget's enemies' records (ENE): robo_sprites only",
    ("far15.asm", "zjs_end"): "the ending's zero-run streams (END, msx/far13.asm x_ending): no ending with V9K "
                              "(msx/rsclr_far.asm's V9K block goes back to the front after the bonus round)",
    ("far15.asm", "zjs_bon"): "the bonus round's V9958 zero-run streams (BON): with V9K msx/far9.asm x_bonus draws through "
                              "msx/v9k/v9bonus.asm from its own blobs (V9BT, V9B1-V9B3), its V9958 half not assembled",
    ("boss6.asm", "b6_piece"): "map 6's boss pictures (B6A): map 6 is never reached with V9K (x_rs_clr's round 1)",
    ("boss6.asm", "b6p_c"): "map 6's boss pictures (B6C): the same",
    ("ed25pic.asm", "e7_bk"): "map 7's ED-209 pictures (ED7): map 7 is never reached with V9K (x_rs_clr's round 1)",
    ("rbf23.inc", "k5ru1"): "map 5's dome robots' pictures (RBF): map 5 is never reached with V9K (x_rs_clr's round 1)",
}

# a token that is no read of a stub's bytes: a number stored, a row of numbers, a kept blob mapped
REFS = {
    ("far4.asm", "mss2", "spr_hb"): "x_map_set's store: ldir's destination (spr_hb..bk_b from ms_b1 or ms_b27; ms_b27's "
                                    "head is SPR_BANK when SPD is a stub, tools/mkrom.py)",
    ("far4.asm", "ms_b1", "BM_BANK"): "x_map_set's row of map 1's banks: numbers copied into bm_b.. (their reads gated)",
    ("far4.asm", "ms_b1", "GN_BANK"): "the same row",
    ("far4.asm", "ms_b1", "FLD_BANK"): "the same row",
    ("pvdp.asm", "x_pv_pics", "spr_hb"): "maps spr_hb: SPR_BANK with V9K (x_map_set; ft_aim's and s3_frame's writes gated), "
                                         "a kept blob; pvi_kind returns at once with V9K",
    ("gameinit_far.asm", "ss_cut", "ENE_BANK"): "stage_set's store of the number into ene_b: its reader is budget.asm "
                                                "pool_src_e (the V9958 budget, robo_sprites only)",
    ("bikevdp.asm", "vm_ctab", "bk_b"): "a class's pointer, read by vm_home into vm_bk; vm_bk is mapped by bk_seta alone, "
                                        "whose callers return first with V9K on maps 2-7 (bk_load and bk_srng on ms_set "
                                        "bit 0, tk_load always; bj51 after bk_srng's empty range); on map 1 it is BIKE's "
                                        "bank, a kept blob",
    ("isr.asm", "b6_spg", "FAR20_BANK"): "(nf0) map 6's split hook: pointed at by map 6's spawn alone (msx/boss6.asm b6_isrp), never "
                                        "reached without map 6",
    ("scroll.asm", "camv_rdy_w", "FAR20_BANK"): "(nf0) the number compared with st_bbank (the stage's boss bank), and mapped only when it is "
                                                "that: map 6's",
    ("m1far.asm", "mk_col", "FAR22_BANK"): "(nf0) the number compared with st_bbank: map 7's",
    ("boss6.asm", "x_b6_sk", "FAR20_BANK"): "(nf0) FAR20's own code (the bank that is out): compared with st_bbank",
    ("bikevdp.asm", "kd_bank", "KD27_BANK"): "a class's bank byte, read by vm_home only (as vm_ctab's)",
}

# the includes that are build products (none is in msx/): tables and equates, never scanned as code
GENERATED = frozenset("""
T4_M4_GMAP1 T4_M4_GMAP2 T4_M4_GMAP3 T4_m4_clawf T4_m4_hudq T4_m4_lift T4_m4_nop0 T4_m4_nop1 T4_m4_vcov00 T4_m4_vcov01 T4_m4_vcov10 T4_m4_vcov11
T4_m4_vfront T4_r4_gt0 T4_r4_gtt jy3hud jy3low v9k4e v9p4
T5_M4_GMAP1 T5_M4_GMAP2 T5_M4_GMAP3 T5_cab3 T5_ld_zt T5_low T5_lownib T5_m4_lift T5_n3 T5_pens T5_r4_gt0 T5_r4_gtt v9p5
T7_M4_GMAP1 T7_M4_GMAP2 T7_M4_GMAP3 T7_M7_GMAP1L T7_boss T7_cov T7_hudq T7_ld_zt T7_low T7_lownib T7_pens T7_r4_gt0 T7_r4_gtt v9p7
T8_M4_GMAP1 T8_M4_GMAP2 T8_M4_GMAP3 T8_M7_GMAP1L T8_flash T8_grid T8_hudq T8_ld_zt T8_low T8_lownib T8_pens T8_r4_gt0 T8_r4_gtt T8_rgreen T8_rob v9p8
T9_M4_GMAP1 T9_M4_GMAP2 T9_M4_GMAP3 T9_M7_GMAP1L T9_M7_GMAP3L T9_bob T9_city T9_grid T9_hudq T9_ld_zt T9_low T9_lownib T9_pens T9_r4_gt0 T9_r4_gtt T9_rob T9_talk v9p9
anim bike_tab bikeh_tab bomb5_col bonus_tab boss4_tab boss5_tab boss6_cells bpp0_tab cagepic camlocks clamppic crane_tab crates ed209_tab
ending_tab far10x far12x far14x far17x far18x far23x far24x far27x far28x far29x far2x far30x far31x far33x far34x far37x far55x far6x ff_tab field_tab film flow front ground kid_tab liftpic lifts m2i m2i3w m2j2 m2k3 magnetpic main_labels mapset mark mark_pat
music_tab oki_shell oki_tab opl4_tab p1shp pal pieces pieces1 presspic pvw3 rifle robot5_homes6 robot5_pcs rom sclr sfx_tab sfx_tabv slabpic solids
stages stages2 strips tag talk talk7 tkpics v9bonus v9bonus_z v9cls v9end v9endq v9k v9k_scenes v9mt v9mtd v9mts v9zx van_tab w2_pv w2_tab w3_pv
w3_tab
""".split())
GENERATED = frozenset(f"{n}.inc" for n in GENERATED)

# a generated table's row that names a stub's bank: (include, token) -> the code that reads it
TABLES = {
    ("mapset.inc", "BM27_BANK"): "ms_b27, maps 2-7's banks: copied by x_map_set (msx/far4.asm mss2) into bm_b..bk_b, "
                                 "whose reads are gated (VARS)",
    ("mapset.inc", "GN27_BANK"): "the same row",
    ("mapset.inc", "FL27_BANK"): "the same row",
    ("mapset.inc", "FL28_BANK"): "the same row",
    ("mapset.inc", "BK27_BANK"): "the same row",
    ("sfx_tab.inc", "SM7_BANK"): "effect 4Bh's row (map 7's, the high blob SM7, a stub since K5): msx/opl4/okiload.asm "
                                 "okl4 loads every effect into the OPL4 at power-on, so with a MoonSound it maps the "
                                 "stub's bank once (pre-existing, harmless before map 7; the poison watch's one map). Only the "
                                 "probe ROM reads this table (msx/probe5/p5_opl.asm): the game's own, sfx_tabv.inc, has the "
                                 "voice since step ots (tools/v9k/ots/mkr9sfx.py)",
}


def strip_comment(line: str) -> str:
    out, q = [], None
    for ch in line:
        if q:
            if ch == q:
                q = None
            continue
        if ch in "'\"":
            q = ch
            continue
        if ch == ";":
            break
        out.append(ch)
    return "".join(out)


def _strip(e: str) -> str:
    while e.startswith("(") and e.endswith(")") and _balanced(e[1:-1]):
        e = e[1:-1]
    return e


def _balanced(e: str) -> bool:
    d = 0
    for ch in e:
        d += {"(": 1, ")": -1}.get(ch, 0)
        if d < 0:
            return False
    return d == 0


def _pure(e: str) -> str:
    """'off' for V9K == 0, 'on' for V9K (!= 0), '' for anything else (outer brackets dropped)."""
    e = _strip(e)
    if re.fullmatch(r"V9K(==|=)0|!V9K|0==V9K", e):
        return "off"
    if re.fullmatch(r"V9K(!=0)?|0!=V9K", e):
        return "on"
    return ""


def _factors(e: str) -> list:
    """The top-level factors of a product or a conjunction (*, &, &&), outer brackets dropped first."""
    e = _strip(e)
    out, d, cur, i = [], 0, "", 0
    while i < len(e):
        ch = e[i]
        d += {"(": 1, ")": -1}.get(ch, 0)
        if d == 0 and ch in "*&":
            out.append(cur)
            cur = ""
            i += 2 if e[i:i + 2] == "&&" else 1
            continue
        cur += ch
        i += 1
    out.append(cur)
    return out


def v9k_kind(expr: str) -> tuple:
    """(the kind of the `if` branch, the kind of its `else`): 'off' assembled only without V9K, 'on' only with
    V9K, '' in both. A product or conjunction is read as one only when each factor is a pure V9K test, a name, a
    number or a bracket (`V9K * X == 0` is no product of V9K: both branches)."""
    e = expr.replace(" ", "").replace("\t", "")
    k = _pure(e)
    if k:
        return k, {"off": "on", "on": "off"}[k]
    fs = _factors(e)
    if len(fs) > 1 and all(_pure(f) or re.fullmatch(r"\w+", f) or (f.startswith("(") and f.endswith(")") and
                                                                   _balanced(f[1:-1])) for f in fs):
        kinds = {_pure(f) for f in fs}
        if "off" in kinds:
            return "off", ""
        if "on" in kinds:
            return "on", ""
    return "", ""


class Lint:
    def __init__(self, src: Path, makefile: Path, build: Path | None = None):
        self.src = src
        self.build = (ROOT / "build") if build is None else build
        self.mk = makefile.read_text()
        self.stubs = sorted(set(STUB_RE.findall(self.mk)))
        self.sprcut = bool(SPR_CUT_RE.search(self.mk))
        self.tokens = {f"{n}_BANK" for n in self.stubs}
        if "SPD" in self.stubs:
            self.tokens |= {"SPD_S3B", "SPD_W3B"}
        later = [m for m in (LATER_RE.findall(self.mk) or [""])[0].split(",") if m]         # (nf0)
        self.later = {f"{k}{m}_BANK" for m in later for k in "MS"}
        self.later |= {f"FAR{f}_BANK" for m, f in LATER_FAR_RE.findall(self.mk) if m in later}
        self.tokens |= self.later
        self.roots = ["game.asm"] + [(p or q)[len("msx/"):] for p, q in SRC_RE.findall(self.mk)]
        self.hits = []                          # (file, line, routine, token)
        self.seen = set()
        self.files = {}                         # path -> its text, every file scanned
        self.unresolved = {}                    # include name -> its first site
        self.gen_used = set()                   # the generated includes the V9K build assembles
        self.alias = {}                         # equate -> the stub token or variable it names
        self.tables = []                        # (include, line, token): a generated table's row naming a stub
        self.built = False

    def run(self) -> list:
        for r in dict.fromkeys(self.roots):
            p = self.src / r
            if p.exists():
                self.collect(p, p)
        self.aliases()
        self.seen = set()
        for r in dict.fromkeys(self.roots):
            p = self.src / r
            if p.exists():
                self.scan(p, p, False)
        self.scan_tables()
        return self.hits

    def find(self, name: str, here: Path, root: Path) -> Path | None:
        """As the assembler's -I list: beside the including file, the root's folder (tools/mkrom.py's -I), msx/ and
        msx/v9k."""
        for d in (here.parent, root.parent, self.src, self.src / "v9k"):
            p = d / name
            if p.exists():
                return p
        return None

    def collect(self, path: Path, root: Path):
        """Pass 1: every file reached (both branches of every condition) and its equates."""
        if path in self.files:
            return
        self.files[path] = path.read_text(errors="replace")
        for n, raw in enumerate(self.files[path].splitlines(), 1):
            mi = INCLUDE_RE.match(raw)
            if mi:
                q = self.find(mi.group(1), path, root)
                if q is None:
                    self.unresolved.setdefault(mi.group(1), f"{path.relative_to(self.src).as_posix()}:{n}")
                else:
                    self.collect(q, root)

    def aliases(self):
        """Equates that name a stub's bank (any expression with its token) or a variable (exactly)."""
        eqs = []
        for text in self.files.values():
            for raw in text.splitlines():
                m = EQU_RE.match(strip_comment(raw))
                if m:
                    eqs.append((m.group(1), m.group(2).strip()))
        changed = True
        while changed:
            changed = False
            for name, expr in eqs:
                if name in self.alias or name in self.tokens or name in VARS:
                    continue
                stubs = sorted(t for t in TOKEN_RE.findall(expr) if t in self.tokens or self.alias.get(t) in self.tokens)
                if stubs:
                    self.alias[name] = self.alias.get(stubs[0], stubs[0])
                    changed = True
                elif expr in VARS or self.alias.get(expr) in VARS:
                    self.alias[name] = self.alias.get(expr, expr)
                    changed = True

    def scan(self, path: Path, root: Path, off: bool):
        key = (path, off)
        if key in self.seen:
            return
        self.seen.add(key)
        if path not in self.files:
            self.files[path] = path.read_text(errors="replace")
        name = path.relative_to(self.src).as_posix()
        stub_names = self.tokens | {a for a, t in self.alias.items() if t in self.tokens}
        var_names = set(VARS) | {a for a, t in self.alias.items() if t in VARS}
        stack = []                              # each: [kind of the branch now, kind of the else]
        routine = "-"
        for n, raw in enumerate(self.files[path].splitlines(), 1):
            code = strip_comment(raw)
            m = LABEL_RE.match(code)
            if m and not re.match(r"^\w+:\s*equ\b", code, re.I):
                routine = m.group(1)
            s = code.strip()
            low = s.lower()
            if re.match(r"if\b", low):
                stack.append(list(v9k_kind(s[2:].strip())))
                continue
            if low == "else":
                if stack:
                    stack[-1][0] = stack[-1][1]
                continue
            if low == "endif":
                if stack:
                    stack.pop()
                continue
            here_off = off or any(f[0] == "off" for f in stack)
            mi = INCLUDE_RE.match(raw)
            if mi:
                q = self.find(mi.group(1), path, root)
                if q is not None:
                    self.scan(q, root, here_off)
                elif not here_off:
                    self.gen_used.add(mi.group(1))
                continue
            if here_off or not s:
                continue
            if EQU_RE.match(code) or low.startswith("error"):
                continue
            body = code[m.end():] if m else code
            if self.sprcut and SPR_POOL_RE.fullmatch(body):
                self.hits.append((name, n, routine, SPR_POOL))
            toks = set(TOKEN_RE.findall(body))
            for t in sorted(toks & stub_names):
                self.hits.append((name, n, routine, t))
            for v in sorted(toks & var_names):
                if not re.fullmatch(rf"\s*ld\s*\(\s*{v}\s*\)\s*,\s*a\s*", body, re.I):
                    self.hits.append((name, n, routine, v))

    def scan_tables(self):
        """The generated tables the V9K build includes, when a build is there: their rows' stub tokens."""
        for inc in sorted(self.gen_used):
            for d in GEN_DIRS:
                p = self.build / d / inc
                if not p.exists():
                    continue
                self.built = True
                for n, raw in enumerate(p.read_text(errors="replace").splitlines(), 1):
                    code = strip_comment(raw)
                    if EQU_RE.match(code):
                        continue
                    for t in sorted(set(TOKEN_RE.findall(code)) & self.tokens):
                        self.tables.append((inc, n, t))

    def verdict(self) -> tuple[list, list, list]:
        bad, used = [], set()
        for h in self.hits:
            f, _, r, t = h
            base = f.split("/")[-1]
            if (base, r) in DEAD:
                used.add(("D", base, r))
            elif (base, r, t) in REFS:
                used.add(("R", base, r, t))
            else:
                bad.append(h)
        for inc, n, t in self.tables:
            if (inc, t) in TABLES:
                used.add(("T", inc, t))
            else:
                bad.append((inc, n, "(table)", t))
        for inc, site in sorted(self.unresolved.items()):
            if inc in GENERATED:
                used.add(("G", inc))
            else:
                bad.append((site.rsplit(":", 1)[0], int(site.rsplit(":", 1)[1]), "(include)", inc))
        stale = [("D",) + k for k in DEAD if ("D",) + k not in used] + \
                [("R",) + k for k in REFS if ("R",) + k not in used] + \
                [("G", k) for k in sorted(GENERATED) if ("G", k) not in used]
        if self.built:
            stale += [("T",) + k for k in TABLES if ("T",) + k not in used]
        missing = [s for s in M2A_STUBS + JY2_STUBS if s not in self.stubs] + ([] if self.sprcut else ["SPR's cut"])
        return bad, stale, missing


def main(argv: list) -> int:
    src, mk, build = ROOT / "msx", ROOT / "Makefile", ROOT / "build"
    if "--src" in argv:
        src = Path(argv[argv.index("--src") + 1])
    if "--makefile" in argv:
        mk = Path(argv[argv.index("--makefile") + 1])
    if "--build" in argv:
        build = Path(argv[argv.index("--build") + 1])
    lt = Lint(src, mk, build)
    lt.run()
    bad, stale, missing = lt.verdict()
    for f, n, r, t in bad:
        if r == "(include)":
            print(f'{f}:{n}: include "{t}" found nowhere in {src} (a source the lint cannot follow, or a new '
                  f"generated table: add it to GENERATED)")
        elif r == "(table)":
            print(f"{f}:{n}: a generated table's row names {t} (add its reader to TABLES, or gate the reader)")
        else:
            via = f" (an equate of {lt.alias[t]})" if t in lt.alias else ""
            print(f"{f}:{n}: {r} {t}{via} outside `if V9K == 0`")
    for s in stale:
        print(f"stale list entry (no such hit): {' '.join(s[1:])}")
    for s in missing:
        print(f"the Makefile does not stub {s} in V9K builds (m2a)")
    if "-v" in argv:
        nbad = len([b for b in bad if not b[2].startswith("(")])
        print(f"the later maps' banks: {' '.join(sorted(lt.later)) or 'none'}")
        print(f"stubs: {' '.join(lt.stubs)}; tokens {len(lt.tokens)}; equates naming them {len(lt.alias)}; files "
              f"{len(lt.files)}; hits {len(lt.hits)} ({len(lt.hits) - nbad} on the lists); generated includes "
              f"{len(lt.unresolved)}; generated tables "
              f"{'scanned: ' + str(len(lt.tables)) + ' rows naming a stub' if lt.built else 'not built: not scanned'}")
    return 1 if bad or stale or missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
