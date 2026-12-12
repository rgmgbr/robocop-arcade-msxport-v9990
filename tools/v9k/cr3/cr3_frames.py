#!/usr/bin/env python3
"""tools/v9k/cr3/cr3_frames.py (CR3, 2026-12-12): each street walker's room by frame, the converter's own way.

    cr3_frames.py SET MAINCPU CAP MAP1DIR SCRATCHDIR OUT.json

Runs tools/v9k/mkv9game.py (unchanged on disk) into SCRATCHDIR with one hook after its rooms (V9_ENVT) are made: for the
types $01, $1D, $2B, $02 and $05, every ENTAB record of the type (frame f = 1.., kind 0-2, facing 0-1, palette variant) as
rec_lines gives it (cells a line by dy from its y) goes to OUT.json, with ety's (base, frames, own). Nothing of the build is
written outside SCRATCHDIR.
"""
import os
import sys
from pathlib import Path

HOOK = '''
    import json as _cr3j
    _cr3 = {}
    for _t in (0x01, 0x1D, 0x2B, 0x02, 0x05):
        if _t in ety:
            _b, _nf, _own = ety[_t]
            _r = []
            for _i in range(_b, _b + 6 * _nf * (3 if _own else 1)):
                _k = _i - _b
                _v, _f, _kd, _fc = _k // (6 * _nf), _k % (6 * _nf) // 6 + 1, _k % 6 // 2, _k % 2
                _ok = _i < len(en_tab) and en_tab[_i] not in (None, 0xFFFF)
                _r.append([_v, _f, _kd, _fc, {str(y): c for y, c in rec_lines(en_tab[_i], 0).items()} if _ok else None])
            _cr3["%02X" % _t] = {"base": _b, "frames": _nf, "own": _own, "recs": _r}
    open(_CR3_OUT, "w").write(_cr3j.dumps(_cr3))
'''


def main(argv):
    if len(argv) != 7:
        sys.exit(__doc__)
    src_path = Path(__file__).resolve().parent.parent / "mkv9game.py"
    src = src_path.read_text()
    anchor = "    envs = {t: type_env(t) for t in ety}\n"
    assert src.count(anchor) == 1, "mkv9game.py's rooms line moved"
    src = src.replace(anchor, anchor + HOOK)
    sys.path.insert(0, str(src_path.parent))
    sys.path.insert(0, str(src_path.parent.parent))
    g = {"__name__": "cr3_mkv9game", "__file__": str(src_path), "_CR3_OUT": argv[6]}
    exec(compile(src, str(src_path), "exec"), g)
    return g["main"]([str(src_path)] + argv[1:6])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
