#!/usr/bin/env python3
"""The logic/render split of msx/ and its lint (K1, 2026-11-30; docs/V9990_SPLIT.md).

The turbo R + V9990 edition keeps v1.0.0's logic and replaces its V9938/V9958 renderer. This tool holds the map:
  - every module's class (MODULES): L the arcade's logic, P the platform, S the sound, T the turbo R's switch (kept),
    R the old-VDP renderer (replaced), M logic and its drawing (mixed), B labs and benchmarks (out of the edition);
  - the routines of the M and P modules, each the logic's (K) or the renderer's (R): a routine is a chunk from a
    label that is called, x_/j_ named, or follows an exit or data (V9K-D's chunking). It is the renderer's when it
    touches the VDP (its ports, its API, the sprite tables: HARD) or only render state (jobs, pictures, holds, the
    VDP's variables: SOFT), or when FIX says so; else the logic's. Equates are D (definitions);
  - the renderer's entry points: the renderer's labels that a logic routine names (call, jp, ld, dw);
  - the RAM (--labels): a RAM name that only renderer routines name is the renderer's (tools/gate/mask_render.txt);
    one that both name is a render input (what the renderer reads of the logic: K3's interface).
The lint (the default): a logic routine (an L module's, or an M or P module's routine recorded as the logic's)
must not touch the VDP (ports 98h-9Bh or the VDP's API), and may name the renderer only at the entry points recorded
in tools/renderlint_known.txt (v1.0.0's). Exit 1 on any other finding. --write-known records the current map.

usage: renderlint.py [--src DIR] [--known FILE] [--write-known] [--labels BASE --mask OUT] [--doc FILE]
                     [--tsv OUT] [--selftest]
"""
import argparse
import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES = {
    'P': 'game frame equ.inc ram.inc far far4 far5 far7 far8 far11 far14 far18 far19 far20 far21 far22 far25 far26 '
         'far28 far29 ram2 ramx guard input rsclr_far gameinit_far cold_far isr isrfar',
    'S': 'sound', 'T': 'turbor',
    'B': 'lab lab6 bench/bobbench bench/bobrects bench/framesim',
    'R': 'vdp scroll vscroll_far tiles props fieldnb fojob budget bud_far enrows_far robosprites swfar sprinit '
         'sprinit_far scrinit_far pvdp pvload_far pvw2.inc bikevdp bike_ram.inc boom gren gncopy gren_ram.inc drumvdp '
         'drum6 liftvdp cagevdp cagetrim magvdp magfast magfast.inc magfast12 pressvdp press16 press_ram.inc mcell_far ed25pic '
         'b5rob.inc rbjob.inc rbf23.inc rbfight.inc pieces pieces_r8 b4load10 omirror ebkind vqm10',
    'M': 'field crates fighters.inc far23 cgmeet.inc rjcmeet.inc far9 far13 far15 far17 far10 far16 far24 far2 far3 '
         'rtext m1far boss4 boss5 boss6 crane van ed209 hud far27',
    'L': 'robocop knock st3 pground_far shots weapons enemies obj01 bullets thrower bike bike2 ed25 kid27 kid27e '
         'kid27.inc e5_eq.inc boss6l boss6_eq.inc magnet press solids sdinit_far lift_far pjfire.inc flames.inc far6 far12 far40 far44 far48 far52 gren4 arrest9k'}
CLASS = {(n if n.endswith('.inc') else n + '.asm'): c for c, ns in MODULES.items() for n in ns.split()}
KEPT, ROUTINED = set('LSTP'), set('MP')
FIX = {'fs_dark': 'R', 'fsd_k': 'R', 'x_bk_rows': 'R', 'bkr': 'R', 'bkw': 'R',
       'x_si_h2': 'R',     # (jy2) sprites_init's end on maps 3-7 (msx/sprinit_far.asm), in msx/far7.asm
       'sih4': 'R',        # (jy5) as x_si_h2, its map 4 part
       'sih5': 'R',        # (nf2) and its map 3 part
       'sih7': 'R',        # (om2) and its map 5 part
       'x_game_init': 'R', # (oc2) a game's start: the renderer's as before, now that the jump to x_gi_d7 cuts its first part from the rest
       'x_gi_d7': 'R',     # (oc2) its test keys 7 and 8, in msx/far2.asm's end
       'x_gi_d0': 'R',     # (ote) and the 0 key behind them
       'x_b5_vt': 'K',     # (om2) map 5's boss comes: his pictures' set-up in it is the MSX2 edition's alone (if V9K == 0)
       'ffh1': 'K',        # (om4) his shot on a turret or a spike: it reads the record's place (FF_REC) for the marks of weapons 2 and 3
       'nim_rom': 'K',     # (hr1) the neutral interrupt routine (msx/far19.asm): it reads S#0 and returns; nim_on copies it
       'x_hit_s': 'K',     # (jy5) map 4's pump in x_xs_loop2, with the shots' marks by slot before it
       'x_xs_loop2': 'K'}  # routine -> 'K' or 'R': overrides of the heuristic; (m2h2) map 2's crowd loop (msx/ramx.asm) is the logic's: it names pump, an entry point, as map 1's loop does
# (TM3H: the V9990 front's fs_dark, fsd_k and cursor routines draw through fx_go and the V9938 layer's calls)
HARD = re.compile(
    r'(?i)\b(vdp_(data|ctrl|pal|ind|busy|wait|cmd|cmd_go|issue)|wrreg|vram_ati?|outi(_b|64|32|16)?|otir|otdr|outd|'
    r'inir|indr|band_(cut|next|fast|grow)|cmd_(kick|stopg?|page|go)|feed_(step|one)|issue_tile(_m)?|tc_(get|load)|'
    r'pump|vpoll|vaddr|vm_copy|fx_hmmv|gn_copy|gc_go|show_set|col_(start|now)|v58_\w+|v38_\w+|line_addr|satf|sb_\w+|'
    r'sw_\w+|en_rows|robo_rows|rs_upload|en_upload|scan_bands|pv_gcopy|pv_cache|iv_spr|'
    r'v_(oc|od|ocd|op|ic|otd|ind|otp|busy|wait|jwait|cmd|jcmd|wrreg|vat|jvati))\b')   # (K10a: msx/v9k/fvmac.inc)
PORT = re.compile(r'(?i)\b(out|in)\b[^;]*\(\s*(0?9[89ab]h|#9[89ab]|\$9[89ab]|0x9[89ab])\s*\)')
PORTC = re.compile(r'(?i)\b(out|in)\b[^;]*\(c\)')
SOFT = re.compile(r'(?i)\b(\w*job\w*|\w*_pic\w*|pv_\w+|cg_hold|cg_hld|cam_ready38|camv_rdy_w|cya_held|tk_more|st_edh|'
                  r'sd_mo|rb_lend|\w*vdp\w*|ff_sh|ff_rec|ff_q)\b')
PICWORDS = re.compile(r'(?i)\b(vdp|vram|hmmm|lmmm|ymmm|hmmv|page|pages|sprite|sprites|sat|drawn|draw|draws|picture|'
                      r'pictures|band|bands|blob|copy|copies|cache)\b')
LAB = re.compile(r'^([A-Za-z_][\w.]*):?(\s|$)')
EQU = re.compile(r'(?i)^([A-Za-z_]\w*):?\s+equ\b')
EXIT = re.compile(r'(?i)^\s*(ret|reti|retn|jp\s+\(hl\)|jp\s+\(i[xy]\)|jp\s+[A-Za-z_]\w*|jr\s+[A-Za-z_]\w*)\s*$')
DATA = re.compile(r'(?i)^\s*(db|dw|ds|defb|defw|defs|defm|incbin|byte|word)\b')
DEFL = re.compile(r'(?i)\bequ\b|^\s*(if|else|endif|include|org|macro|endm|error)\b')
TOK = re.compile(r'[A-Za-z_]\w*')
KW = set('a b c d e h l af bc de hl ix iy sp i r nz z nc p m po pe ixl ixh iyl iyh af. ld jp jr call ret djnz push pop '
         'inc dec add adc sub sbc and or xor cp ex exx rst out in db dw ds equ if else endif macro endm include org '
         'error'.split())


def code_of(line):
    c = line.split(';')[0]
    return re.sub(r'"[^"]*"|\'[^\']*\'', '', c).rstrip()


class Chunk:
    def __init__(self, path, start):
        self.path, self.start, self.lines, self.labels = path, start, [], []

    @property
    def name(self):
        return self.labels[0] if self.labels else f'{self.path}:{self.start}'


def chunks_of(files):
    """files: {relpath: [lines]} -> [Chunk] with .kind (CODE, DATA, DEF), .flag (HARD, SOFT, PORT or ''), .cls."""
    calls = set()
    for lines in files.values():
        for l in lines:
            m = re.search(r'(?i)\bcall\s+(?:\w+\s*,\s*)?([A-Za-z_]\w*)', code_of(l))
            if m:
                calls.add(m.group(1))
    rdef = {m.group(1) for p, lines in files.items() if CLASS.get(p) == 'R' for l in lines
            for m in [LAB.match(code_of(l))] if m}

    def hard(c):                # (sw_ and sb_ name the renderer's switch and bands only where the renderer defines
        return any(not (m.group(0).lower().startswith(('sw_', 'sb_')) and m.group(0) not in rdef)  # them: far6's
                   for m in HARD.finditer(c))                               # sw_walk, enemies' sb_across are logic)
    out = []
    for p, lines in sorted(files.items()):
        cur, prev = Chunk(p, 1), ''
        for i, l in enumerate(lines, 1):
            c = code_of(l)
            m = LAB.match(c)
            if m and not EQU.match(c) and cur.lines and (m.group(1) in calls or m.group(1).startswith(('x_', 'j_'))
                                                         or EXIT.match(prev) or DATA.match(prev)):
                out.append(cur)
                cur = Chunk(p, i)
            cur.lines.append((i, l, c))
            if m and not EQU.match(c):
                cur.labels.append(m.group(1))
            if c.strip() and not (m and c.strip().endswith(':')):
                prev = c.split(':', 1)[-1] if m else c
        out.append(cur)
    for ch in out:
        code = [c for _, _, c in ch.lines if c.strip()]
        body = [c.split(':', 1)[-1] if LAB.match(c) else c for c in code]
        ch.kind = ('DEF' if all(DEFL.search(c) for c in code) else
                   'DATA' if sum(1 for c in body if DATA.match(c)) >= 0.6 * len(code) else 'CODE')
        port = any(PORT.search(c) or (PORTC.search(c) and ch.path != 'sound.asm') for c in code)
        ch.flag = 'PORT' if port else 'HARD' if any(hard(c) for c in code) else \
            'SOFT' if any(SOFT.search(c) for c in code) else ''
        mc = CLASS.get(ch.path, '?')
        if ch.name in FIX:
            ch.cls = FIX[ch.name]
        elif mc in ROUTINED:
            if ch.kind == 'DEF':
                ch.cls = 'D'
            elif ch.kind == 'DATA':
                com = [l.split(';', 1)[1] for _, l, _ in ch.lines if ';' in l]
                ch.cls = 'R' if ch.flag or (com and sum(1 for x in com if PICWORDS.search(x)) >= 0.25 * len(com)) \
                    else 'K'
            else:
                ch.cls = 'R' if ch.flag else 'K'
        else:
            ch.cls = {'R': 'R', 'B': 'B', '?': '?'}.get(mc, 'K')
        ch.refs = set()
        for c in code:
            body = c.split(':', 1)[-1] if LAB.match(c) and not EQU.match(c) else ('' if EQU.match(c) else c)
            ch.refs.update(t for t in TOK.findall(body) if t.lower() not in KW)
    return out


def load(src):
    files = {}
    for f in sorted(Path(src).rglob('*')):
        if f.suffix in ('.asm', '.inc'):
            files[str(f.relative_to(src))] = f.read_text(errors='replace').split('\n')
    return files


def analyse(files):
    chs = chunks_of(files)
    owner = {}                              # code label -> its chunk
    for ch in chs:
        for n in ch.labels:
            owner.setdefault(n, ch)
    logic = [ch for ch in chs if ch.cls == 'K' and CLASS.get(ch.path) in KEPT | {'M'}]
    entries = collections.defaultdict(set)  # renderer label -> the logic routines that name it
    for ch in logic:
        for t in ch.refs:
            o = owner.get(t)        # (a renderer routine's name, or any label of another module's renderer: a jump
            if o is not None and o.cls == 'R' and (o.path != ch.path or t == o.labels[0]):  # to an inner label of
                entries[t].add(ch.name)                 # the same module joins two chunks of one routine)
    rdef = {n for ch in chs if ch.cls == 'R' for n in ch.labels}
    ports = [(ch, i, l.strip()) for ch in logic for i, l, c in ch.lines
             if CLASS.get(ch.path) == 'L' and (PORT.search(c) or PORTC.search(c) or any(
                 not (m.group(0).lower().startswith(('sw_', 'sb_')) and m.group(0) not in rdef)
                 for m in HARD.finditer(c)))]
    return chs, owner, logic, entries, ports


def read_known(path):
    k = {'entry': set(), 'logic': set(), 'port': set()}
    if path.exists():
        for l in path.read_text().splitlines():
            f = l.split('#')[0].split()
            if len(f) >= 2 and f[0] in k:
                k[f[0]].add(f[1])
    return k


# (K3h) The V9958-only work the V9990 build (V9K 1) must skip: each routine of V9K_OUT begins with "if V9K / ret /
# endif", and each call of V9K_CALLS_OUT sits in an "if V9K == 0" block (or an "if V9K" block's else).
V9K_OUT = [('budget.asm', 'en_prep'), ('ed209.asm', 'ed_want')]
V9K_CALLS_OUT = [('ed209.asm', 'gn_tick')]
# (K3i) not here, logic waits for them (trram on map 1, test 9 against K3i's first try): the V9958's columns (the crates'
# redraw waits for them, and the crates' explosion for that: it never started) and ED-209's V9958 load (its fight began at
# count 64, the arcade's, against count 90 in test 9).


def v9k_out(files):
    bad = []
    for path, name in V9K_OUT:
        ls = files.get(path, [])
        i = next((k for k, l in enumerate(ls) if l.startswith(name + ':')), None)
        code = [] if i is None else [c.split() for c in (code_of(l) for l in ls[i + 1:i + 12]) if c]
        if code[:2] != [['if', 'V9K'], ['ret']] or code[2:3] not in ([['endif']], [['else']]):  # (D1: or the MSX2 body in else)
            bad.append(f'{path}: {name} must begin with "if V9K / ret / endif" or "if V9K / ret / else" (V9958-only work '
                       f'in the V9990 build)')
    for path, name in V9K_CALLS_OUT:
        st = []                                 # [kind, in its else]: kind 0 "if V9K == 0", 1 "if V9K", 2 another
        for k, l in enumerate(files.get(path, [])):
            c = (code_of(l) or '').split()
            if c[:1] == ['if']:
                st.append([0 if c[1:] == ['V9K', '==', '0'] else 1 if c[1:] == ['V9K'] else 2, False])
            elif c[:1] == ['else'] and st:
                st[-1][1] = True
            elif c[:1] == ['endif'] and st:
                st.pop()
            elif c[:1] == ['call'] and len(c) > 1 and c[1].split(',')[-1] == name and not any((kd == 0 and not e) or (kd == 1 and e) for kd, e in st):
                bad.append(f'{path}:{k + 1}: call {name} outside "if V9K == 0" (V9958-only work in the V9990 build)')
    return bad


def lint(files, known):
    chs, owner, logic, entries, ports = analyse(files)
    bad = []
    for ch, i, l in ports:
        if f'{ch.path}:{ch.name}' not in known['port']:
            bad.append(f'{ch.path}:{i}: a logic routine ({ch.name}) touches the VDP: {l}')
    for t, users in sorted(entries.items()):
        if t not in known['entry']:
            bad.append(f'{owner[t].path}: the renderer\'s {t} named by the logic ({", ".join(sorted(users))}): '
                       'not an entry point')
    for ch in chs:     # a routine recorded as the logic's that now touches the VDP or names a non-entry renderer label
        if f'{ch.path}:{ch.name}' in known['logic'] and ch.cls == 'R' and CLASS.get(ch.path) in ROUTINED:
            bad.append(f'{ch.path}:{ch.start}: {ch.name}, the logic\'s in the map, now touches the VDP ({ch.flag})')
    bad += v9k_out(files)
    return bad, chs, entries, ports


def write_known(path, chs, entries, ports):
    lines = ['# tools/renderlint_known.txt: v1.0.0\'s map (tools/renderlint.py --write-known; docs/V9990_SPLIT.md).',
             '# entry NAME: a renderer label the logic may name (the V9990 build provides each, or drops the call);',
             '# logic NAME: an M or P module\'s routine that is the logic\'s; port FILE:ROUTINE: an accepted VDP touch.']
    lines += [f'entry {t}' for t in sorted(entries)]
    lines += [f'logic {ch.path}:{ch.name}' for ch in chs if ch.cls == 'K' and CLASS.get(ch.path) in ROUTINED and ch.labels]
    lines += sorted({f'port {ch.path}:{ch.name}' for ch, _, _ in ports})
    path.write_text('\n'.join(lines) + '\n')


def labels(base):
    """name -> address from BASE.labels and the far banks' BASE.*.labels (lines 'name: equ 0ABCDh' or 'name equ $X')."""
    out = {}
    for f in sorted(Path(base).parent.glob(Path(base).name + '*.labels')):
        for l in f.read_text(errors='replace').splitlines():
            m = re.match(r'\s*([A-Za-z_]\w*):?\s+(?:equ\s+)?(?:\$|0x)?([0-9A-Fa-f]+)h?\s*$', l, re.I)
            if m:
                out.setdefault(m.group(1), int(m.group(2), 16))
    return out


def ram_split(files, chs, labs):
    """RAM names (equates at C000h-FFFFh that no chunk defines as code) -> (render-only, render inputs)."""
    code = {n for ch in chs for n in ch.labels}
    ram = {n for n, a in labs.items() if a >= 0xC000 and n not in code}
    who = collections.defaultdict(set)
    for ch in chs:
        for t in ch.refs & ram:
            who[t].add(ch.cls)
    render = sorted((n for n, s in who.items() if s == {'R'}), key=lambda n: labs[n])
    inputs = sorted((n for n, s in who.items() if 'R' in s and 'K' in s), key=lambda n: labs[n])
    return render, inputs


def comment_of(files, name):
    for p, lines in files.items():
        for l in lines:
            if re.match(rf'{re.escape(name)}:?\s+equ\b', l, re.I):
                return p, (l.split(';', 1)[1].strip() if ';' in l else '')
    return '?', ''


def write_mask(path, render):
    head = (ROOT / 'tools/gate/mask_logic.txt').read_text()
    body = ['# tools/gate/mask_render.txt (K1, tools/renderlint.py --mask): mask_logic.txt\'s words (the time, the sound,',
            '# the cadence, the picture) and the renderer\'s RAM: the names that only the renderer\'s routines name',
            '# (docs/V9990_SPLIT.md). trram.py --mask tools/gate/mask_render.txt compares the logic alone between',
            '# v1.0.0 and a V9990 build. Regenerate it with the tool; mask_logic.txt\'s header gives the syntax.', '',
            '# --- mask_logic.txt ---', *[l for l in head.splitlines() if not l.startswith('# tools/gate/mask_logic')],
            '', '# --- the renderer\'s RAM (renderlint.py) ---']
    for i in range(0, len(render), 8):
        body.append(' '.join(render[i:i + 8]))
    path.write_text('\n'.join(body) + '\n')


def doc(path, files, chs, entries, ports, labs, render, inputs):
    by = collections.defaultdict(collections.Counter)
    for ch in chs:
        by[ch.path][ch.cls] += len(ch.lines)
    t = collections.Counter()
    out = ['<!-- renderlint:begin (generated by tools/renderlint.py --doc; do not edit by hand) -->', '',
           '### The modules (V: the sources; the routines\' classes are the tool\'s heuristic, I)', '',
           '| Class | Modules | Lines | Logic (K) | Renderer (R) | Definitions (D) |', '|---|---|---|---|---|---|']
    for c in 'LPSTMRB?':
        ms = [p for p in by if CLASS.get(p, '?') == c]
        if not ms:
            continue
        k = sum((by[p] for p in ms), collections.Counter())
        t[c] = sum(k.values())
        out.append(f'| {c} | {len(ms)} | {sum(k.values()):,} | {k["K"]:,} | {k["R"]:,} | {k["D"]:,} |')
    out += ['', '| Module | Class | Lines | Logic | Renderer | Definitions |', '|---|---|---|---|---|---|']
    for p in sorted(by, key=lambda p: ('LPSTMRB?'.index(CLASS.get(p, '?')), p)):
        k = by[p]
        out.append(f'| {p} | {CLASS.get(p, "?")} | {sum(k.values()):,} | {k["K"]:,} | {k["R"]:,} | {k["D"]:,} |')
    out += ['', '### The mixed (M) and platform (P) modules, routine by routine (I: the heuristic)', '',
            'Each routine: its name, its first line, its lines; R the renderer\'s (its flag: PORT, HARD, SOFT, or a data',
            'table of pictures), K the logic\'s. Definitions (equates) are left out.', '']
    for p in sorted(by, key=lambda p: ('MP'.index(CLASS[p]), p) if CLASS.get(p) in ROUTINED else (9, p)):
        if CLASS.get(p) not in ROUTINED:
            continue
        rs = [ch for ch in chs if ch.path == p and ch.cls in 'KR' and ch.labels]
        kk = ', '.join(f'{ch.name}:{ch.start} ({len(ch.lines)})' for ch in rs if ch.cls == 'K')
        rr = ', '.join(f'{ch.name}:{ch.start} ({len(ch.lines)}{", " + ch.flag if ch.flag else ""})'
                       for ch in rs if ch.cls == 'R')
        out += [f'- **{p}** ({CLASS[p]}): logic {by[p]["K"]:,} lines, renderer {by[p]["R"]:,}.',
                f'  - K: {kk or "none"}', f'  - R: {rr or "none"}']
    out += ['', f'### The renderer\'s entry points: {len(entries)} renderer labels the logic names (V: the sources)', '',
            '| Entry | Its module | Named by (logic routines) |', '|---|---|---|']
    own = {n: ch for ch in chs for n in ch.labels}
    for n in sorted(entries, key=lambda n: (own[n].path, n)):
        us = sorted(entries[n])
        out.append(f'| {n} | {own[n].path} | {", ".join(us[:6])}{" ..." if len(us) > 6 else ""} ({len(us)}) |')
    out += ['', f'### The logic modules\' (L) own VDP touches: {len(ports)}', '']
    out += [f'- {ch.path}:{i} {ch.name}: `{l}`' for ch, i, l in ports] or ['- none']
    if labs:
        out += ['', f'### The render inputs: {len(inputs)} logic RAM names the renderer reads (V: the sources and the '
                'labels of the profiled build; K3\'s interface)', '', '| Name | Address | Defined in | Its comment |',
                '|---|---|---|---|']
        for n in inputs:
            p, c = comment_of(files, n)
            out.append(f'| {n} | {labs[n]:04X}h | {p} | {c[:110].replace("|", "/")} |')
        out += ['', f'### The renderer\'s RAM: {len(render)} names (tools/gate/mask_render.txt)', '',
                ', '.join(render), '']
    out += ['<!-- renderlint:end -->']
    text = path.read_text() if path.exists() else ''
    a, b = text.find('<!-- renderlint:begin'), text.find('<!-- renderlint:end -->')
    text = (text[:a] + '\n'.join(out) + text[b + len('<!-- renderlint:end -->'):]) if a >= 0 <= b else \
        text + '\n' + '\n'.join(out) + '\n'
    path.write_text(text)
    return t


def selftest(files, known):
    """Negative controls: a fake L routine with a port write and a non-entry renderer call must fail twice."""
    f = dict(files)
    r = next(n for ch in chunks_of({'vdp.asm': files['vdp.asm']}) for n in ch.labels if n not in known['entry'])
    f['enemies.asm'] = files['enemies.asm'] + ['x_rlneg:', '        out (98h),a', f'        call {r}', '        ret']
    bad = lint(f, known)[0]
    hit = [b for b in bad if 'x_rlneg' in b]
    ok = any('touches the VDP' in b for b in hit) and any('not an entry point' in b for b in hit)
    print(f'selftest: the port write and the call of {r} from a logic routine: {"caught" if ok else "MISSED"}')
    g = dict(files)                             # (K3h) en_prep's V9K guard and gn_tick's taken away: both caught
    g['budget.asm'] = [l for l in files['budget.asm'] if not l.startswith('        if V9K                  ; (K3h)')]
    g['ed209.asm'] = files['ed209.asm'] + ['        call gn_tick']
    bad2 = v9k_out(g)
    ok2 = any('en_prep' in b for b in bad2) and any('gn_tick' in b for b in bad2) and not v9k_out(files)
    print(f'selftest: the V9958-only work back in the V9990 build: {"caught" if ok2 else "MISSED"}')
    return 0 if ok and ok2 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--src', default=str(ROOT / 'msx'))
    ap.add_argument('--known', default=str(ROOT / 'tools/renderlint_known.txt'))
    ap.add_argument('--write-known', action='store_true')
    ap.add_argument('--labels')
    ap.add_argument('--mask')
    ap.add_argument('--doc')
    ap.add_argument('--tsv')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    files = load(a.src)
    known = read_known(Path(a.known))
    if a.selftest:
        return selftest(files, known)
    bad, chs, entries, ports = lint(files, known)
    unk = sorted({ch.path for ch in chs if ch.cls == '?'})
    if unk:
        print('renderlint: modules with no class: ' + ', '.join(unk))
    if a.write_known:
        write_known(Path(a.known), chs, entries, ports)
        print(f'renderlint: wrote {a.known}: {len(entries)} entry points, {len(ports)} accepted VDP touches')
        bad = []
    labs = labels(a.labels) if a.labels else {}
    render, inputs = ram_split(files, chs, labs) if labs else ([], [])
    if a.mask:
        write_mask(Path(a.mask), render)
    if a.tsv:
        Path(a.tsv).write_text(''.join(f'{n}\t{ch.path}\t{ch.cls}\n' for ch in chs for n in ch.labels))
    if a.doc:
        t = doc(Path(a.doc), files, chs, entries, ports, labs, render, inputs)
        print('renderlint: lines by class ' + ', '.join(f'{c} {n:,}' for c, n in t.items()))
    for b in bad:
        print(b)
    k = collections.Counter()
    for ch in chs:
        k[ch.cls] += len(ch.lines)
    print(f'renderlint: {len(files)} files; logic {k["K"]:,} renderer {k["R"]:,} definitions {k["D"]:,} labs {k["B"]:,} '
          f'lines; {len(entries)} entry points; render RAM {len(render)}, render inputs {len(inputs)}; '
          f'{"FAIL " + str(len(bad)) if bad else "PASS"}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
