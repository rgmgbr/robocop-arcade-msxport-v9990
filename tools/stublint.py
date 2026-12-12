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
  delta's heads, tools/mkrom.py),
- and every reference to the pictures' bank variables (bm_b, gn_b, fld_b, fld8_b, bk_b, spr_hb: msx/far4.asm
  x_map_set's row; a store `ld (NAME),a` is not a read)
lies inside `if V9K == 0` (or the `else` of `if V9K`), where the V9K build does not assemble it. The exceptions are
two explicit lists below, each entry with its reason:
- DEAD: routines proven dead in the V9K build (never run: their callers are gated, or the V9K flow never reaches
  them); the dynamic proof is the poison build's courses (tools/v9k/m2a/, 0 maps of the poison bank);
- REFS: references that are no read of a stub (the setter's store, a pointer whose one reader is gated).
A list entry that no longer matches a hit is an error too (the lists stay exact).

Its limits: a condition other than V9K's is taken as assembled (its both branches); macros are read as plain
lines; the generated includes (build/rom/*.inc: mapset.inc's ms_b27, taker_tab.inc's tk_bank) are data whose
readers are the linted code; a read through a register holding a variable's address (vm_ctab's pointers) is
followed by hand (REFS names the reader).

usage: stublint.py [--src DIR] [--makefile FILE] [-v]   prints each hit as "FILE:LINE: ROUTINE TOKEN" and exits 1
if there is one (or a stale list entry, or a stub the m2a set expects is missing from the Makefile).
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
STUB_RE = re.compile(r"--blob(?:hi)?\s+(\w+)=\$\(if \$\(filter 1,\$\(V9K_ROM\)\),@\)")
SRC_RE = re.compile(r"--(?:far|farx|ram2|ramx|snd)\s+(msx/[\w/]+\.asm)")
LABEL_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):")
TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
INCLUDE_RE = re.compile(r'^\s*include\s+"([^"]+)"', re.I)

# Routines that never run in the V9K build: (file, routine) -> the reason
DEAD = {
    ("robosprites.asm", "rec_of"): "his V9958 record (spr_hb); its callers are robo_sprites' (msx/frame.asm picture returns "
                                   "before robo_sprites with V9K)",
    ("bud_far.asm", "pj_pix"): "the projectiles' V9958 rows (x_bud, from robo_sprites' budget: skipped with V9K)",
    ("bud_far.asm", "pjc0"): "pj_pix's tail (the same)",
    ("far10.asm", "x_tip10"): "robo_sprites' (rs_rm): skipped with V9K",
    ("far10.asm", "x_flg10"): "robo_sprites' rs_rm: skipped with V9K",
    ("budget.asm", "en_rec"): "the V9958 budget (ENE): msx/budget.asm runs from robo_sprites only (skipped with V9K, K5)",
    ("budget.asm", "er_l92"): "the same budget's enemies' records (ENE): robo_sprites only",
    ("hud.asm", "hud_draw"): "the HUD's V9958 characters (HUD, K5): reached only from hud_update, skipped with V9K",
    ("far9.asm", "bn_type"): "the bonus round (BON): never entered with V9K (msx/rsclr_far.asm's V9K block starts round 1 "
                             "again at every round's end)",
    ("far9.asm", "bi2"): "the bonus round's pictures (BON): never entered with V9K (the same)",
    ("far15.asm", "zjs_end"): "the ending's zero-run streams (END, msx/far13.asm x_ending): no ending with V9K (the same)",
    ("far15.asm", "zjs_bon"): "the bonus round's zero-run streams (BON, msx/far9.asm x_bonus): never entered with V9K",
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
    ("bikevdp.asm", "kd_bank", "KD27_BANK"): "a class's bank byte, read by vm_home only (as vm_ctab's)",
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


def v9k_kind(expr: str) -> str:
    """'off': assembled only without V9K; 'on': only with V9K; '': either."""
    e = expr.replace(" ", "")
    if re.fullmatch(r"V9K(==|=)0|!V9K|V9K==0", e):
        return "off"
    if re.fullmatch(r"V9K(!=0)?|V9K[&*].*|.*[&*]V9K", e):
        return "on"
    return ""


class Lint:
    def __init__(self, src: Path, makefile: Path):
        self.src = src
        self.mk = makefile.read_text()
        self.stubs = sorted(set(STUB_RE.findall(self.mk)))
        self.tokens = {f"{n}_BANK" for n in self.stubs}
        if "SPD" in self.stubs:
            self.tokens |= {"SPD_S3B", "SPD_W3B"}
        self.roots = ["game.asm"] + [p[len("msx/"):] for p in SRC_RE.findall(self.mk)]
        self.hits = []                          # (file, line, routine, token)
        self.seen = set()

    def run(self) -> list:
        for r in dict.fromkeys(self.roots):
            self.scan(r, False)
        return self.hits

    def find(self, name: str, here: Path) -> Path | None:
        for d in (here.parent, self.src, self.src / "v9k"):
            p = d / name
            if p.exists():
                return p
        return None

    def scan(self, rel: str, off: bool):
        path = self.find(rel, self.src / "x")
        if path is None:
            return
        key = (path, off)
        if key in self.seen:
            return
        self.seen.add(key)
        name = path.relative_to(self.src).as_posix()
        stack = []                              # each: [kind of the branch now, kind of the if]
        routine = "-"
        for n, raw in enumerate(path.read_text(errors="replace").splitlines(), 1):
            code = strip_comment(raw)
            m = LABEL_RE.match(code)
            if m and not re.match(r"^\w+:\s*equ\b", code, re.I):
                routine = m.group(1)
            s = code.strip()
            low = s.lower()
            if low.startswith("if ") or low.startswith("if("):
                k = v9k_kind(s[2:].strip())
                stack.append([k, k])
                continue
            if low == "else":
                if stack:
                    k = stack[-1][1]
                    stack[-1][0] = {"off": "on", "on": "off"}.get(k, "")
                continue
            if low == "endif":
                if stack:
                    stack.pop()
                continue
            here_off = off or any(f[0] == "off" for f in stack)
            mi = INCLUDE_RE.match(raw)
            if mi:
                self.scan(mi.group(1), here_off)
                continue
            if here_off or not s:
                continue
            if re.match(r"^\s*[A-Za-z_]\w*:\s*equ\b", code, re.I) or low.startswith("error"):
                continue
            body = code[m.end():] if m else code
            toks = set(TOKEN_RE.findall(body))
            for t in sorted(toks & self.tokens):
                self.hits.append((name, n, routine, t))
            for v in VARS:
                if v in toks and not re.fullmatch(rf"\s*ld\s*\(\s*{v}\s*\)\s*,\s*a\s*", body, re.I):
                    self.hits.append((name, n, routine, v))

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
        stale = [("D",) + k for k in DEAD if ("D",) + k not in used] + \
                [("R",) + k for k in REFS if ("R",) + k not in used]
        missing = [s for s in M2A_STUBS if s not in self.stubs]
        return bad, stale, missing


def main(argv: list) -> int:
    src, mk = ROOT / "msx", ROOT / "Makefile"
    if "--src" in argv:
        src = Path(argv[argv.index("--src") + 1])
    if "--makefile" in argv:
        mk = Path(argv[argv.index("--makefile") + 1])
    lt = Lint(src, mk)
    lt.run()
    bad, stale, missing = lt.verdict()
    for f, n, r, t in bad:
        print(f"{f}:{n}: {r} {t} outside `if V9K == 0`")
    for s in stale:
        print(f"stale list entry (no such hit): {' '.join(s[1:])}")
    for s in missing:
        print(f"the Makefile does not stub {s} in V9K builds (m2a)")
    if "-v" in argv:
        print(f"stubs: {' '.join(lt.stubs)}; tokens {len(lt.tokens)}; files {len(lt.seen)}; hits {len(lt.hits)} "
              f"({len(lt.hits) - len(bad)} on the lists)")
    return 1 if bad or stale or missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
