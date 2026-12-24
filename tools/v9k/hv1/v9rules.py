#!/usr/bin/env python3
"""The rules of docs/HW_V9990.md that the source and the built ROM show by themselves (hv1, 2026-12-20). tests/test_v9990_rules.py runs both.

    v9rules.py --src [ROOT]       the sources under ROOT/msx
    v9rules.py --rom PREFIX...    builds (PREFIX.code.bin, PREFIX.far*.bin ...: the code banks as assembled)
Exit 1 with a line for each fault. What they refuse:
- a command table (SX, SY, DX, DY, NX, NY, ARG, LOP, WM, FC, BC, OP) or a constant put into a command block's write mask that opens
  another layer than the destination's: only 00FFh (layer A) and FF00h (layer B), and the one that DX asks for (a place whose code puts
  it there is in STORES with the layer its destinations are in; one that stores the mask a byte at a time is in BYTES);
- a fill whose colour is not one nibble four times (a table's);
- code that sends a command (R#32 on), reads the VRAM (P#0), writes or reads the palette (P#1) or resets the chip (P#7) at a place that is
  not in the lists below: a new place is judged against docs/HW_V9990.md first, then added with its reason;
- a read and a write of the VRAM in turn, with no address set between them;
- (EQ1) the turbo R's system timer read as two bytes with no guard: E6h then E7h, or the other way round, without E7h read again and compared (rule 19);
- (EQ1) a bank of the cartridge mapped by what the V9990's interrupt runs, followed from ROOTS through every call, jump and hook (rule 17).
In the build (EQ1): a routine of a bank that the V9990's interrupt runs at B800h or above (INTERRUPT, rule 18); a map whose Y scrolls are over the 9 bits
that P1 uses (its table MT, rule 8).
In the ROM: every 21-byte command in the code banks and every `ld hl,FFFFh / ld (a block's WM),hl`. (What the ROM's bytes alone do not tell: a mask
that comes by another register, a byte at a time or through (hl). Those places are the sources' above, and tools/v9k/hv1/chip.py sees each command go out.)
"""
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BENCH = {"msx/v9k/v9test.asm", "msx/v9k/v9view.asm"}        # (the benches: never in the product)
MASKS = {0x00FF: "A", 0xFF00: "B"}
# the places that send a command (they select R#32 on): how the mask of what they send is made
SENDERS = {
    ("v9r.asm", "mp_nst"): "CMDB: v9lmmm's (rounds 1, 2), R4_WM's (rounds 4, 5)",
    ("v9r4.asm", "m4_cut"): "CMDB with R4_WM; three parts, each with its selection",
    ("v9r4.asm", "m4cut1"): "CMDB with R4_WM; three parts, each with its selection",
    ("v9r5.asm", "m4_cut"): "as v9r4.asm's",
    ("v9r5.asm", "m4cut1"): "as v9r4.asm's",
    ("v9draw.asm", "ov_cmd"): "CMD2: v9lmmm's",
    ("v9front.asm", "fvea"): "by DX's bit 9 (fve9)",
    ("v9boot.asm", "vfb1"): "vfc_b's own",
    ("v9boot.asm", "vfr1"): "the tables vfc_f, vfc_p, vfc_q's own",
    ("v9boot.asm", "vo_go"): "00FFh: the opening and closing windows of rounds 1, 2, 4 and 5 are in layer A's half",
    ("v9text.asm", "fl_cmd"): "fl_cmdt's 00FFh: the text page is layer A's",
    ("v9text.asm", "m2_go"): "00FFh: map 2's windows are in layer A's half",
    ("v9text.asm", "m2rsg1"): "m2_wset's 00FFh",
    ("v9bonus.asm", "b9_cmd"): "b9_tblk's 00FFh",
    ("v9map4.asm", "r4_names"): "r4_ncmd's FF00h",
    ("v9map5.asm", "r4_names"): "r4_ncmd's FF00h", ("v9map7.asm", "r4_names"): "r4_ncmd's FF00h",
    ("v9shut4.asm", "s4wc3"): "S4_CB with R4_WM",
    ("v9shut4.asm", "s4t8"): "S4_CB with R4_WM",
    ("v9shut4.asm", "s4g1"): "by DX's bit 9 (s4_go)",
    ("v9boss4.asm", "m7cm1"): "m7_ccb's FF00h, m7_cbt's R4_WM, m7_lyb's FF00h",
    ("v9boss7.asm", "b7cl1"): "b7_ccb's FF00h, m7_ccb's command; three parts, each with its selection",
    ("v9van.asm", "lb_send"): "LAB 62-64 only",
    ("v9van.asm", "vs6"): "LAB 62-64 only",
}
# the places whose code puts a write mask into a command block: the layers its destinations are in, as read there
STORES = {
    ("v9boot.asm", "vo_go"): ("A", "the windows' cells at DX 0-255"),
    ("v9front.asm", "fvea"): ("AB", "by DX's bit 9 (fve9)"),
    ("v9map4.asm", "r4_rs"): ("A", "the sprites' cells"),
    ("v9map5.asm", "r4_rs"): ("A", "the sprites' cells"), ("v9map7.asm", "r4_rs"): ("A", "the sprites' cells"),
    ("v9shut4.asm", "s4_spr"): ("A", "the sprites' cells on the windows' lines"),
    ("v9shut4.asm", "s4g1"): ("AB", "by DX's bit 9 (s4_go)"),
    ("v9text.asm", "m2_go"): ("A", "map 2's windows"),
    ("v9text.asm", "m2_wset"): ("A", "map 2's windows: the sprites' cells"),
}
# the places that store a mask a byte at a time
BYTES = {
    ("v9boss4.asm", "m7x14"): "FFh into the high byte, the low one 0 as the block was cleared: FF00h, DX 512 on (round 4's end machine)",
    ("v9van.asm", "lb_def"): "LAB 62-64 only",
    ("v9van.asm", "vs_cmd"): "LAB 62-64 only",
}
# the places that read the VRAM: R#3-R#5 whole with R#5 last, no command running
READERS = {
    ("v9boot.asm", "vb_tr"): "power-on: is there a V9990",
    ("v9shut4.asm", "s4_rd"): "rounds 4 and 5's windows: the names they are composed from",
    ("v9text.asm", "m2cr3"): "map 2's windows: the names they are composed from, a row whole",
    ("v9van.asm", "vv_rdn"): "map 2's arena made before the van's fight",
    ("v9vanr.asm", "vs1r"): "as vv_rdn: a row of names whole into RAM",
    ("v9vanr.asm", "vtn"): "as vv_rdn: 128 bytes of patterns into RAM",
    ("v9van.asm", "lb_rrow"): "LAB 63 and 64 only",
    ("far8.asm", "vd_row"): "map 2's van's door: a row of names whole into RAM",
    ("van.asm", "vd_cell"): "map 2's van's door: the names and the patterns it is drawn into",
    ("van.asm", "vdk1"): "as vd_cell",
    ("fvmac.inc", "v_ind"): "release 1.0.0's own instruction (V9K 0): the V9938's port",
}
# the places that write the palette, or call a writer that waits for no blank: when they do it
PALETTE = {
    ("v9r.asm", "sw1"): "the frame's blank (swap asks VR first)", ("v9r.asm", "bw_run"): "a line's blank (HR), an entry a line",
    ("v9bflow.asm", "scr1"): "a line's blank, as bw_run (STAGE CLEAR)",
    ("v9map4.asm", "r4_p17"): "a set-up: the display off",
    ("v9map5.asm", "r4_p17"): "a set-up: the display off", ("v9map7.asm", "r4_p17"): "a set-up: the display off", ("v9rset.asm", "mpr0"): "a set-up: the display off",
    ("v9rset.asm", "mpr1h"): "as mpr0 (round 8's label before the same writes)",
    ("v9pic8.asm", "m8k0"): "round 8's windows (m8_win 4 and 5): a whole frame after the display's end, the lines off (msx/v9k/v9shut4.asm s8_win; chip.py rule 7 sees it)",
    ("v9boot.asm", "vo4"): "the frame's blank (the opening's end)", ("v9boot.asm", "vbp4"): "the frame's blank (vb_palw waits for VR)",
    ("v9pal2.inc", "v9_pald"): "black over black, the display off: the openings and GAME OVERs of rounds 2, 4 and 5",
    ("v9pal2.inc", "v9_1pal"): "a line's blank (bw_run's own line); past its cap at once: the display is off, or (READY?'s end) nothing shows the two entries",
    ("v9text.asm", "fl_paln"): "the callers' own time: flt2, fl_treg, sqr1 (below)", ("v9text.asm", "fl_pals"): "as fl_paln",
    ("v9text.asm", "flt2"): "a text's set-up: the display off", ("v9text.asm", "fl_treg"): "a text's end: the display off",
    ("v9text.asm", "sqr1"): "STAGE CLEAR's end, after the closing: the display off",
    ("v9front.asm", "fv_ent"): "the front's own: the frame's blank, or the display off (chip.py rule 7 sees each)",
    ("v9bonus.asm", "b9_in"): "the round's first picture, before it: the display off", ("v9bonus.asm", "b9in1"): "as b9_in",
    ("v9bonus.asm", "b9t2"): "a text's set-up: the display off", ("v9bonus.asm", "b9p2"): "the frame's blank (by line 227's interrupt, VR asked, since EQ1; till test ROM 59 16 lines from the VI by the timer)",
    ("v9bonus.asm", "b9c1"): "a line's blank, as bw_run",
    ("v9end.asm", "ez_hi"): "the frame's blank (line 227's interrupt, VR asked)", ("v9end.asm", "ezh3"): "a line's blank, as bw_run (the ending)",
}
# (rules 17, 18) the V9990's frame and line interrupt, by the sources: where its work starts, by file. The tables that give one of its calls another target
# (`dw X31_vqt2+3+1, 2, ROUTINE`, `dw H4_VBL, 3` or `dw H8_ROB, 3` and a jump) are followed by themselves; so are the operands of the maps' tables that this list names
ROOTS = [("v9r.asm", "v9_irq", "the play of every round"), ("v9front.asm", "fv_vbl", "the front, the story, the end"),
         ("v9bonus.asm", "b9_vi", "the bonus round"), ("v9bonus.asm", "b9_v9", "the bonus round"),
         ("v9end.asm", "ez_vi", "the ending"), ("v9end.asm", "ez_v9", "the ending"), ("v9end.asm", "ee_swr", "the last round's fade before it"),
         ("v9winv.asm", "av_s", "a window's change of view, behind V9_ILH (rounds 4 to 9)")]
LAST = "v9_pic"                         # (v9r.asm: v9_irq's own labels end here)
# the calls and jumps on the interrupt's way whose operand v9_mapset writes from the map's table (`mp_NAME:` before the instruction; tools/v9k/m2d/v9mt.py SITES): where
# round 2's leads. One that is not here is a fault
SITES = {"mp_scw": ("v9ovf.asm", "scroll_w2"), "mp_wxo": ("v9ovf.asm", "m2_wxo")}
# names whose code stands under another label: a routine's copy in RAM, or its place told by an equ (page 0's jump table: msx/v9k/v9rjt.inc). A call of a name that is
# neither here nor a label is a fault: the walk would be blind there. (None: what may stand there is followed by the tables that put it there)
ALIAS = {"V9_ILH": "ilh_rom", "H4_VBL": None, "M5_MID": "h5_mid", "M7_VI": "h7_vi", "r0_setil": "set_il", "r0_wadr": "wadr", "r0_wadri": "wadr_i",
         "M8_VBL": "h8_vbl", "M8_SEND": "h8_snd", "H8_ROB": "h8_rob", "M8_VI": "h8_vi"}                        # (round 8's: msx/v9k/v9pic8.asm m8_ovl)
# what the interrupt runs and may map a bank, each with why that is right
MAY_MAP = {
    "snd_isr": "the music that a V9958's VBL left meanwhile (V9_BUSY): that VBL cannot come amid a refill (V9_GATE sends it back), so the driver's banks lie over none",
}
# pieces that a map lays over a whole routine which round 1's interrupt runs (`dw X31_NAME, END-START`): (the file, the routine) -> why its code need not be walked
LAID = {
    ("v9r4.asm", "lt_cnt"): "its one call, before vq_s, is m4_vi's on that map (the hook at vq_s-9)", ("v9r5.asm", "lt_cnt"): "as v9r4.asm's",
    ("v9r4.asm", "lt_vbl"): "its one call, at vqt2+6, is H4_VBL's on that map (the hook there)", ("v9r5.asm", "lt_vbl"): "as v9r4.asm's",
}
# the routines and data of the banks that test ROM 59's frame interrupt used by itself (rule 18): the bank's number, the routine of page 0 that called them,
# the labels. In a build that still has that caller they must lie below B800h: an MSX Pico+ cartridge shows the SCC there while the sound's bank is at 8000h
INTERRUPT = {
    "35": ("m4_vbl", {"r4_wpv": "round 4: weapon 3's colour, STAGE CLEAR's entries", "h4_pal": "as r4_wpv", "m4_wp3c": "r4_wpv's colours", "m4_wp0c": "r4_wpv's colours"}),
    "41": ("m4_vbl", {"r4_wpv": "round 5: weapon 3's colour, STAGE CLEAR's entries", "h4_pal": "as r4_wpv", "m4_wp3c": "r4_wpv's colours", "m4_wp0c": "r4_wpv's colours"}),
    "39": ("m7_vbl", {"m7_vbl": "round 4's last fight: R#13", "m7_pen": "the arrest's talk: its two pens", "m7_pe1": "as m7_pen", "m7_tkp": "as m7_pen, their colours",
                      "m7_txt5": "the arrest's talk: a row of names"}),
}
TAILS = {0x10, 0x20, 0x30, 0x40, 0x50, 0x60, 0x70, 0x80, 0x90, 0xA0, 0xB0, 0xC0, 0xD0, 0xE0, 0xF0}
BLOCKS = r"\w*(?:CMDB|CMD2|LB_CMD|RTX_CB|S4_CB|M7_CB|vo_cb|fv_9c|_cb|_CB)\w*"


def timer(texts):
    """the reads of the system timer's two bytes that no third read guards (rule 19): [text]. The count moves between two reads (the turbo R's handbook, PDF 23-24): the
    low byte turning over between E6h and E7h makes the count 256 too high. Right: E7h, E6h, E7h, compared with the first, and again if it moved"""
    bad = []
    for rel, t in texts:
        lines = [strip(x) for x in t.split("\n")]
        lab, got = "", []                               # (line, label, the byte read)
        for i, ln in enumerate(lines):
            m = re.match(r"^(\w+):", ln)
            lab = m[1] if m else lab
            m = re.search(r"\bin a,\((?:0?(E[67])h|(\w+))\)", ln, re.I)
            if m and (m[1] or m[2] in ("E6_LO", "E6_HI")):
                got.append((i, lab, m[1].upper() if m[1] else {"E6_LO": "E6", "E6_HI": "E7"}[m[2]]))
        k = 0
        while k < len(got):
            n = k + 1
            while n < len(got) and got[n][0] - got[n - 1][0] <= 6:
                n += 1
            g = got[k:n]
            if len({x[2] for x in g}) == 2:
                after = " ".join(re.sub(r"^\w+:", "", x).strip() for x in lines[g[-1][0] + 1:g[-1][0] + 4])
                if [x[2] for x in g] != ["E7", "E6", "E7"] or not re.match(r"\s*(?:cp|xor|sub) \w+\s+jr nz,", after):
                    bad.append(f"{rel}:{g[0][0] + 1} ({g[0][1]}): the system timer's two bytes are read with no guard (rule 19: as msx/v9k/v9boot.asm vb_tmr)")
            k = n
    return bad


# a store into the cartridge's registers of 8000h and A000h, by name or by number, or their address put into a pair for one
BANKREG = r"\bld \((?:BANK_[8A]000|09[0-7][0-9A-Fa-f]{2}h|0B[0-7][0-9A-Fa-f]{2}h)\)|\bld (?:hl|de|bc|ix|iy),(?:BANK_[8A]000|09000h|0B000h)\b"
BLIND = r"\b(?:jp|call|jr) \(?(?:hl|ix|iy)\)?\s*$|\brst\b"      # a way on that the text does not tell


def laid(n, i, ls, m, way, bad):
    """what a hook of a map's table (file n, line i: `dw X31_LABEL+k, LENGTH ...`) puts into the interrupt's way: [(the file, the routine, the way)]"""
    at, rest = m[1] + m[2], [x.strip() for x in m[3].split(",")]
    if rest[0] == "2" and len(rest) == 2:                     # an operand
        return [(n, rest[1], f"{way} hook at {at}: {rest[1]}")]
    if (n, m[1]) in LAID:
        return []
    c = re.match(r"\s*(?:\w+:)?\s*(?:(?:jp|call|jr)\s+(?:\w+\s*,\s*)?|db 0C[3D]h\s+dw )(\w+)\b", " ".join(ls[i + 1:i + 3])) if rest[0] == "3" else None
    if c:                                                     # a call or a jump
        return [(n, c[1], f"{way} hook at {at}: {c[1]}")]
    bad.append(f"the walk from the V9990's interrupt cannot follow what is laid at {at} (rule 17: LAID of tools/v9k/hv1/v9rules.py): {way} table")
    return []


def interrupt(texts, reached=None):
    """the banks that the V9990's interrupt maps (rule 17; and so the code of a bank that it runs, rule 18): [text]. From ROOTS through every call and jump"""
    code, lab = {}, {}
    for rel, t in texts:
        n = rel.split("/")[-1]
        code[n] = [strip(x) for x in t.split("\n")]
        for i, ln in enumerate(code[n]):
            m = re.match(r"^(\w+):(?!\s+equ\b)", ln)
            if m:
                lab.setdefault(m[1], []).append((n, i))
    if not any(k == "v9r.asm" for k in code):
        return []
    here, own = False, set()                                  # v9_irq's own labels
    for ln in code["v9r.asm"]:
        m = re.match(r"^(\w+):", ln)
        if m:
            here = m[1] == "v9_irq" or here and m[1] != LAST
            if here:
                own.add(m[1])
    todo = [(n, k, f"{why}: {k}") for n, k, why in ROOTS]
    bad, hooks = [], {}
    for n, ls in code.items():                                # the hooks: what the maps' tables lay at a label of page 0, or beside it
        for i, ln in enumerate(ls):
            m = re.search(r"\bdw X31_(\w+)((?:[+-]\d+)*),\s*(.+?)\s*$", ln)
            if m and m[1] in own:
                todo += laid(n, i, ls, m, f"{n}'s", bad)
            elif m:
                hooks.setdefault(m[1], []).append((n, i, ls, m))
            if h := re.search(r"\bdw (H4_VBL|H8_ROB),\s*3", ln):  # (H8_ROB: round 8's second hook in the same blank)
                m = re.search(r"(?:jp|dw) (\w+)", " ".join(ls[i + 1:i + 3]))
                todo.append((n, m[1], f"{n}'s {h[1]}: {m[1]}"))
    for start in todo:                                        # (each start by itself: the fault tells its own way)
        go, seen = [start], set()
        while go:
            n, k, way = go.pop()
            k = re.sub(r"^X31_", "", k)
            if k in ALIAS and ALIAS[k] is None:
                continue
            k = ALIAS.get(k, k)
            at = [x for x in lab.get(k, []) if x[0] == n] or lab.get(k, []) or lab.get(k.lower(), [])       # (its own file's first; M4_ROW: m4_row)
            if not at:
                bad.append(f"the walk from the V9990's interrupt does not know {k} (rule 17: ALIAS of tools/v9k/hv1/v9rules.py): {way}")
            for f, i in at:
                if (f, i) in seen:
                    continue
                seen.add((f, i))
                if reached is not None:
                    reached.add(k)
                depth = 0
                for j, ln in enumerate(code[f][i:], i):
                    depth += bool(re.match(r"\s*if\b", ln)) - bool(re.match(r"\s*endif\b", ln))
                    m = re.match(r"^(\w+):", ln)
                    for h in hooks.get(m[1], []) if m else []:
                        go += laid(*h, f"{way} > {h[0]}'s", bad)
                    if m and m[1].startswith("mp_") and re.match(r"\s*(?:call|jp|jr)\b", next((x for x in (ln[m.end():], *code[f][j + 1:]) if x.strip()), "")):
                        if m[1] in SITES:
                            go.append((*SITES[m[1]], f"{way} > {m[1]}'s {SITES[m[1]][1]}"))
                        else:
                            bad.append(f"the walk from the V9990's interrupt does not know where a map's table sends {m[1]} (rule 17: SITES of tools/v9k/hv1/v9rules.py): {way}")
                    if re.search(BANKREG, ln):                # (told: what is run with that bank there is not looked at)
                        bad.append(f"the V9990's interrupt maps a bank of the cartridge, which may lie over a sound effect's refill (rule 17): {way}")
                        break
                    if re.search(BLIND, ln) or re.search(r"\bpush \w+\s*$", ln) and re.match(r"(?:\w+:)?\s*ret\b", next((x for x in code[f][j + 1:] if x.strip()), "").strip()):
                        bad.append(f"the walk from the V9990's interrupt cannot follow `{ln.split(':')[-1].strip()}` (rule 17: call the routine by its name): {way}")
                    for m in re.finditer(r"\b(?:call|jp|jr|djnz)\s+(?:(?:n?[zc]|p[oe]?|m)\s*,\s*)?(\w+)", ln):
                        if m[1] not in MAY_MAP and not re.fullmatch(r"n?[zc]|p[oe]?|m|hl|ix|iy", m[1]):
                            go.append((f, m[1], f"{way} > {m[1]}"))
                    if depth <= 0 and re.search(r"(?::|^)\s*(?:ret|reti|retn|(?:jp|jr)\s+(?!(?:n?[zc]|p[oe]?|m)\s*,)\S+)\s*$", ln):
                        break                                 # (one inside an `if` ends that build's way alone)
    return sorted({b.split(" > fk_go")[0].split(" > fk_map")[0] for b in bad})


def num(s, sym=None):
    s = s.strip()
    neg = s.startswith("-")
    t = s[1:] if neg else s
    v = None
    if re.fullmatch(r"[0-9][0-9A-Fa-f]*[hH]", t):
        v = int(t[:-1], 16)
    elif re.fullmatch(r"\d+", t):
        v = int(t)
    elif sym and t in sym:
        v = sym[t]
    return None if v is None else -v if neg else v


def strip(ln):
    out, q = [], None
    for c in ln:
        if q:
            q = None if c == q else q
        elif c in "\"'":
            q = c
        elif c == ";":
            break
        out.append(c)
    return "".join(out).rstrip()


def sources(root):
    for p in sorted((root / "msx").rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.suffix in (".asm", ".inc") and "/probe" not in rel and "/lab" not in rel and rel not in BENCH and "/v9k/" in "/" + rel:
            yield rel, p.read_text(encoding="utf-8", errors="replace")
    for n in ("game.asm", "far2.asm", "far3.asm", "far8.asm", "far15.asm", "rtext.asm", "van.asm", "isr.asm", "turbor.asm"):
        p = root / "msx" / n
        if p.exists():
            yield f"msx/{n}", p.read_text(encoding="utf-8", errors="replace")


def src(root=ROOT, texts=None):
    """the faults of the sources: [text]"""
    own = [] if texts is not None else [(p.relative_to(root).as_posix(), p.read_text(encoding="utf-8", errors="replace")) for p in sorted((Path(root) / "msx/opl4").glob("*.asm"))]
    texts = list(sources(Path(root))) if texts is None else texts
    bad = timer(texts + own) + interrupt(texts)
    sym = {}
    for rel, t in texts:
        for m in re.finditer(r"^(\w+):\s+equ\s+([0-9][0-9A-Fa-f]*h?)\s*(?:;|$)", t, re.M):
            sym.setdefault(m[1], num(m[2]))
    seen = set()
    for rel, t in texts:
        name = rel.rsplit("/", 1)[-1]
        lines = [strip(x) for x in t.split("\n")]
        lab = ""
        dws, tail = None, None                          # the last six words, then ARG and LOP
        sel = None
        for i, ln in enumerate(lines):
            m = re.match(r"^(\w+):", ln)
            if m:
                lab = m[1]
            body = re.sub(r"^\w+:", "", ln).strip()
            at = f"{rel}:{i + 1} ({lab})"
            # 1. the tables
            m = re.match(r"dw\s+(.*)$", body)
            if m:
                w = [x.strip() for x in m[1].split(",")]
                if len(w) >= 6:
                    dws = (i, w)
                elif len(w) == 3 and tail and i - tail <= 2:
                    wm = num(w[0], sym)
                    j = i + 1
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    op = re.match(r"(?:\w+:)?\s*db\s+(\S+)", lines[j].strip()) if j < len(lines) else None
                    if op and (num(op[1], sym) in TAILS or num(op[1], sym) == 0):
                        if wm not in MASKS:
                            bad.append(f"{at}: a command's write mask {w[0]} leaves the other layer open (docs/HW_V9990.md rule 1)")
                        elif dws and i - dws[0] <= 3:
                            dx, dy = num(dws[1][2], sym), num(dws[1][3], sym)
                            if dx is not None and MASKS[wm] != ("B" if dx & 512 else "A"):
                                bad.append(f"{at}: the write mask {w[0]} is layer {MASKS[wm]}'s, the destination (DX {dx}) the other's (rule 1)")
                            fc = num(w[1], sym)
                            if num(op[1], sym) == 0x20 and fc is not None and dy is not None and dy < 1920 and fc != (fc & 15) * 0x1111:
                                bad.append(f"{at}: the fill's colour {w[1]} is not one nibble four times (rule 9)")
                        elif num(op[1], sym) == 0x20:
                            fc = num(w[1], sym)
                            if fc is not None and fc != (fc & 15) * 0x1111:
                                bad.append(f"{at}: the fill's colour {w[1]} is not one nibble four times (rule 9)")
                    tail = None
            m = re.match(r"db\s+([^,]+),\s*([^,]+)$", body)
            tail = i if m and num(m[1], sym) is not None and num(m[2], sym) is not None and num(m[2], sym) < 32 else tail
            # 2. a constant put into a block's mask: the last one before the store and, where the store has a label that a
            #    conditional jump goes to, the last one before that jump
            if re.match(rf"ld \({BLOCKS}\s*\+\s*14\),(hl|de|bc)$", body):
                r = re.match(r".*,(\w+)$", body)[1]
                got, own, want = [], re.match(r"^(\w+):", ln), True
                for j in range(i - 1, max(-1, i - 14), -1):
                    k = re.sub(r"^\w+:", "", lines[j]).strip()
                    c = re.match(rf"ld {r},([^(].*)$", k)
                    if c and want:
                        got.append(c[1].strip())
                        want = False
                    if own and re.match(rf"(jr|jp) (nz|z|c|nc),{own[1]}$", k):
                        want = True
                    if re.match(r"(ret|jp|jr)\b(?!\s+(nz|z|c|nc),)", k):
                        break
                if not got:
                    bad.append(f"{at}: what goes into the write mask is not seen here (rule 1)")
                for x in got:
                    if num(x, sym) not in MASKS:
                        bad.append(f"{at}: the write mask {x} leaves the other layer open (rule 1)")
                    elif (name, lab) in STORES and MASKS[num(x, sym)] not in STORES[name, lab][0]:
                        bad.append(f"{at}: the write mask {x} is layer {MASKS[num(x, sym)]}'s, this place's destinations are in the other one (rule 1)")
                if (name, lab) not in STORES:
                    bad.append(f"{at}: a new place puts a write mask into a command's block: rule 1, then STORES of tools/v9k/hv1/v9rules.py")
            if re.match(rf"ld \({BLOCKS}\s*\+\s*1[45]\),a$", body) and (name, lab) not in BYTES:
                bad.append(f"{at}: a byte of a write mask is stored by itself: rule 1, then BYTES of tools/v9k/hv1/v9rules.py")
            # 3. the places
            m = re.search(r"\bld a,([^;]+)$", body)
            if m:
                sel = (i, num(m[1], sym), m[1].strip())
            elif re.match(r"(xor a)\b", body):
                sel = (i, 0, "0")
            if re.search(r"\bout \((V9_SEL|V9P_SEL|V9B_SEL|0?64h)\),a", body) and sel and i - sel[0] <= 8:
                v = sel[1]
                if v is not None and (v & 63) >= 32:
                    seen.add((name, lab))
                    if (name, lab) not in SENDERS:
                        bad.append(f"{at}: a new place writes a command's registers (R#{v & 63}): rules 1 to 3, then SENDERS of tools/v9k/hv1/v9rules.py")
            if re.search(r"\bin a,\((V9_VRAM|V9P_VRAM|V9B_VRAM|0?60h)\)", body) or \
                    (re.match(r"(inir|ini|in \w,\(c\))$", body) and vram_c(lines, i) is not False and "/v9k/" in rel or
                     re.match(r"(inir|ini|in \w,\(c\))$", body) and vram_c(lines, i)):
                k = next((x for x in ((name, lab), (name, enclosing(lines, i, READERS, name))) if x in READERS), None)
                if not k:
                    bad.append(f"{at}: a new place reads the V9990's memory: rule 10, then READERS of tools/v9k/hv1/v9rules.py")
                if not re.match(r"inir$", body):        # (one byte: what comes next, up to the next address or a loop's end)
                    for j in range(i + 1, min(len(lines), i + 9)):
                        k = re.sub(r"^\w+:", "", lines[j]).strip()
                        if re.match(r"out \((c|V9\w*_VRAM|0?60h)\),", k) and (not k.startswith("out (c)") or vram_c(lines, j) is not False):
                            bad.append(f"{at}: the V9990's memory is read and written in turn (rule 10)")
                            break
                        if re.match(r"(call|ret|jp|jr|djnz)\b", k):
                            break
            if re.match(r"(?:(ld (c|bc),|in \w,\(|out \()).*(V9_PALP|V9P_PAL\b|V9B_PAL\b|\b0?61h)", body) or re.match(r"(call|jp|jr) (\w+,)?(fl_paln|fl_pals)$", body):
                if (name, lab) not in PALETTE and (name, lab) != ("v9boot.asm", "vbi4"):
                    bad.append(f"{at}: a new place writes the palette: rule 7, then PALETTE of tools/v9k/hv1/v9rules.py")
            if re.search(r"\bin a,\((V9_PALP|V9P_PAL|V9B_PAL|0?61h)\)", body) and (name, lab) != ("v9boot.asm", "vbi4"):
                bad.append(f"{at}: the palette is read (rule 11)")
            if re.search(r"\bout \((0?67h|V9_SYS)\),a", body) and (name, lab) != ("v9boot.asm", "vb_init"):
                bad.append(f"{at}: the chip's reset or clock is written (P#7: rule 4)")
    return bad


def vram_c(lines, i):
    """the last thing C was given before line i is P#0 (None: not seen in the 14 lines before)"""
    for j in range(i - 1, max(-1, i - 14), -1):
        k = re.sub(r"^\w+:", "", lines[j]).strip()
        m = re.match(r"ld (?:c|bc),(.*)$", k)
        if m:
            return bool(re.search(r"V9\w*_VRAM|(?<!\w)0?60h", m[1]))
    return None


def enclosing(lines, i, table, name):
    """the nearest label above line i that the table knows for this file"""
    for j in range(i, max(-1, i - 40), -1):
        m = re.match(r"^(\w+):", lines[j])
        if m and (name, m[1]) in table:
            return m[1]
    return ""


def rom(prefix):
    """the faults of a build's code banks: [text]"""
    bad, n = [], 0
    prefix = Path(prefix)
    main = {}
    for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(f"{prefix}.labels").read_text(), re.M):
        main[m[1]] = int(m[2], 16)
    for f, (caller, labs) in INTERRUPT.items():
        p = Path(f"{prefix}.far{f}.labels")
        got = {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", p.read_text() if p.exists() else "", re.M)}
        if caller not in got:                                  # (EQ1: the interrupt maps no bank any more)
            continue
        for k, why in labs.items():
            if k not in got:
                bad.append(f"{p.name}: {k} is not there: INTERRUPT of tools/v9k/hv1/v9rules.py is not this build's ({why})")
            elif not 0xA000 <= got[k] < 0xB800:
                bad.append(f"{p.name}: the V9990's interrupt runs {k} at {got[k]:04X}h, above B7FFh (rule 18: {why})")
    r = Path(f"{prefix}.rom")
    r = r.read_bytes() if r.exists() else b""
    for o in range(0x1F80, len(r) - 128, 0x2000):              # (a map's table: tools/v9k/m2d/v9mt.py MT_AT)
        if r[o:o + 2] == b"MT":
            for at, k in ((27, "SCROLL_Y"), (29, "SCROLL_YB")):
                v = int.from_bytes(r[o + at:o + at + 2], "little")
                if v > 511:
                    bad.append(f"{Path(prefix).name}.rom bank {o >> 13}: map {r[o + 2]}'s {k} is {v}: P1 uses 9 bits (rule 8)")
    files = [Path(f"{prefix}.code.bin")] + sorted(p for p in prefix.parent.glob(prefix.name + ".far*.bin") if re.search(r"\.far\d*\.bin$", p.name))
    for p in files:
        d = p.read_bytes()
        base = 0x4000 if p.name.endswith(".code.bin") else 0xA000
        for o in range(12, len(d) - 8):
            # ARG, LOP, WM, FC, BC, OP with DX..NY before them
            if d[o + 8] in TAILS and d[o + 1] in (0x0C, 0x0E, 0x1C, 0x06, 0x1E) and d[o] in (0, 4, 8, 12):
                sx, sy, dx, dy, nx, ny = struct.unpack_from("<6H", d, o - 12)
                wm, fc, bc = struct.unpack_from("<3H", d, o + 2)
                full = max(sx, dx) < 1024 and max(sy, dy) < 2048 and nx <= 512 and ny <= 2048 and bc == 0
                if wm == 0xFFFF and bc == 0 and fc == (fc & 15) * 0x1111:
                    bad.append(f"{p.name} {base + o - 12:04X}h: a command with the write mask FFFFh")
                    n += 1
                elif wm in MASKS and full and (sx, sy, dx, dy) != (0, 0, 0, 0) and nx:
                    n += 1
                    if MASKS[wm] != ("B" if dx & 512 else "A"):
                        bad.append(f"{p.name} {base + o - 12:04X}h: DX {dx} with layer {MASKS[wm]}'s mask")
        for m in re.finditer(rb"\x21\xff\xff\x22(..)", d, re.S):
            a = struct.unpack("<H", m[1])[0]
            if block(a, prefix, p):
                bad.append(f"{p.name} {base + m.start():04X}h: FFFFh put into the write mask at {a:04X}h")
    return bad, n


def block(a, prefix, p):
    """is this address the write mask of a command block (its label + 14) in that bank's labels?"""
    lab = p.with_name(p.name[:-len(".bin")] + ".labels")
    t = lab.read_text() if lab.exists() else Path(f"{prefix}.labels").read_text()
    for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", t, re.M):
        if int(m[2], 16) + 14 == a and re.fullmatch(BLOCKS, m[1]):
            return True
    return False


def main(a):
    if len(a) >= 2 and a[1] == "--src":
        bad = src(a[2] if len(a) > 2 else ROOT)
        print("\n".join(bad) if bad else "the sources keep the rules")
        return 1 if bad else 0
    if len(a) >= 3 and a[1] == "--rom":
        rc = 0
        for p in a[2:]:
            bad, n = rom(p)
            print("\n".join(bad))
            print(f"{Path(p).name}: {len(bad)} faults; {n} command tables read")
            rc |= bool(bad)
        return rc
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
