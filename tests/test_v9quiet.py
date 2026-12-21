"""K3g (2026-11-30): the V9990 edition's V9958 keeps the boot's message ("THE PICTURE IS ON THE V9990").

tools/v9k/v9quiet.tcl found every V9958 write that still ran in the V9990 build after the boot (FS-A1GT+gfx9000,
the shooting walk, two game overs: release 1.0.0's screen set-up, VRAM uploads, commands, the VBL's and the
split's registers and colours). Each site below must stay out of the V9K build: an `if V9K` exit (ret or jp)
within three lines of its anchor, or its port writes assembled only without V9K (`if V9K == 0`, or the `else`
of an `if V9K`). A new site shows in v9quiet.tcl's report (every V9958 write after the boot but R#15 and R#19)."""
import re
import shutil
import tempfile
import unittest
from pathlib import Path

MSX = Path(__file__).resolve().parent.parent / 'msx'
EXITS = [('vdp.asm', r'^wrreg:'), ('vdp.asm', r'^vdp_issue:'), ('vdp.asm', r'^vram_at:'), ('vdp.asm', r'^vram_ati:'),
         ('isr.asm', r'ld \(vf_win\),a'), ('tiles.asm', r'^tc_load:'), ('hud.asm', r'^hc_page:'),
         ('pvdp.asm', r'^pvi_kind:'), ('far2.asm', r'^tdr_w:'), ('far15.asm', r'^x_zr_vram:'),
         ('scrinit_far.asm', r'^screen_init:'), ('sprinit_far.asm', r'^si_mark:'),
         ('sprinit_far.asm', r'^si_shots:'), ('sprinit_far.asm', r'^si_sat:'), ('pvload_far.asm', r'^w2v0:'),
         # (HW59) round 4's lifts, presses and magnets: missed when round 4 came in, they wrote over the monitor's letters
         ('pvload_far.asm', r'^lvl0:'), ('far16.asm', r'^x_pm_load:'), ('magvdp.asm', r'^x_mv_load:')]
SPANS = [('vdp.asm', r'^outi64:', r'^\s+ret$'), ('isrfar.asm', r'^i8_late:', r'^i8_s0:'),
         ('props.asm', r'^anu5:', r'^anu6:')]
DEAD = [('far2.asm', r'^fx_restart_m:', r'^\s+ld a,006h$'), ('far2.asm', r'^fx_restart_m:', r'^\s+ld a,022h$'),
        ('gameinit_far.asm', r'^isr_install:', r'^\s+ld a,016h$'),
        ('gameinit_far.asm', r'^isr_install:', r'^\s+ld a,080h\+16$')]
WRITE = re.compile(r'(?i)^\s*(out|outi|otir|otdr|outd)\b')


def code(line):
    return line.split(';')[0].rstrip()


def dead_map(lines):
    """Per line: True when it is assembled only without V9K (inside `if V9K == 0` or an `if V9K`'s else)."""
    stack, out = [], []
    for line in lines:
        c = code(line).strip().lower()
        if re.match(r'^if\b', c):
            stack.append({'v9k==0': 'dead', 'v9k': 'v9k'}.get(re.sub(r'\s+', '', c[2:]), 'other'))
        elif c == 'else' and stack:
            stack[-1] = {'dead': 'v9k', 'v9k': 'dead'}.get(stack[-1], stack[-1])
        elif c == 'endif' and stack:
            stack.pop()
        out.append('dead' in stack)
    return out


def problems(msx=MSX):
    bad, files = [], {}

    def get(name):
        if name not in files:
            files[name] = (msx / name).read_text(errors='replace').split('\n')
        return files[name]

    def idx(lines, rx, start=0):
        return next((i for i in range(start, len(lines)) if re.search(rx, code(lines[i]))), None)

    for name, rx in EXITS:
        lines = get(name)
        i = idx(lines, rx)
        k = None if i is None else next((n for n in range(i + 1, i + 4)
                                         if re.fullmatch(r'if\s+v9k', code(lines[n]).strip().lower())), None)
        body = []
        if k is not None:
            for n in range(k + 1, min(k + 14, len(lines))):
                if code(lines[n]).strip().lower() == 'endif':
                    break
                body.append(code(lines[n]).strip().lower())
        if not any(re.match(r'^(ret|jp)\b', b) for b in body):
            bad.append(f'{name}: {rx} has no V9K exit')
    for name, a, b in SPANS:
        lines = get(name)
        i = idx(lines, a)
        j = None if i is None else idx(lines, b, i + 1)
        if j is None:
            bad.append(f'{name}: no span {a} .. {b}')
            continue
        dead = dead_map(lines)
        bad += [f'{name}:{n + 1} writes the V9958 in the V9K build' for n in range(i, j)
                if WRITE.match(code(lines[n])) and not dead[n]]
    for name, routine, rx in DEAD:
        lines = get(name)
        i = idx(lines, routine)
        k = None if i is None else idx(lines, rx, i + 1)
        if k is None or not dead_map(lines)[k]:
            bad.append(f'{name}: {rx} after {routine} is assembled in the V9K build')
    return bad


class TestV9Quiet(unittest.TestCase):
    def test_sites_stubbed(self):
        self.assertEqual(problems(), [])

    def test_negative_control(self):
        """A stub taken out (vdp_issue's exit, the VBL's jump, the split's guard) is reported."""
        with tempfile.TemporaryDirectory() as tmp:
            for name in {s[0] for s in EXITS + SPANS + DEAD}:
                shutil.copy(MSX / name, Path(tmp) / name)
            vdp = Path(tmp) / 'vdp.asm'
            text = vdp.read_text()
            vdp.write_text(text.replace('if V9K                  ; (K3g) the V9990 edition\'s V9958 keeps the boot\'s '
                                        'message: no command', '        if V9K == 2', 1))
            isrf = Path(tmp) / 'isrfar.asm'
            isrf.write_text(isrf.read_text().replace('if V9K == 0             ; (K3g)', 'if 1 ; (K3g)', 1)
                            .replace('if V9K                  ; (TM2E)', 'if 0 ; (TM2E)', 1))   # (TM2E: its split's path)
            got = problems(Path(tmp))
            self.assertTrue(any('vdp_issue' in g for g in got), got)
            self.assertTrue(any('isrfar.asm:' in g for g in got), got)


if __name__ == '__main__':
    unittest.main()
