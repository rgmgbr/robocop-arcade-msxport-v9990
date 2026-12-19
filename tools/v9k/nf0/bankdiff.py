#!/usr/bin/env python3
"""Two builds bank by bank (nf0, 2026-12-19): which banks differ, where, and what each of them holds.

For a step that makes room in the ROM: every byte that a closed round reads must lie where it lay, so each changed place is named.

usage: bankdiff.py OLD.rom NEW.rom [--gap N]
prints a line for each bank that differs: its number, the owners by the two builds' equates (NAME_BANK of OLD.far.labels or rom.inc
beside the ROM), and the changed ranges ("old" bytes that are not empty, "new" ones); ranges less than N bytes apart (32) are one.
"""
import argparse
import re
from pathlib import Path

BANK = 8192


def owners(rom: Path) -> dict[int, list[str]]:
    """bank -> the names whose NAME_BANK it is, from the labels that mkrom wrote beside the ROM"""
    out: dict[int, list[str]] = {}
    for f in (rom.with_suffix(".labels"), rom.parent / f"{rom.stem}.labels"):
        if f.exists():
            for m in re.finditer(r"^(\w+)_BANK:\s+equ\s+\$([0-9a-fA-F]+)", f.read_text(), re.M):
                out.setdefault(int(m[2], 16), []).append(m[1])
            break
    return out


def ranges(a: bytes, b: bytes, gap: int) -> list[tuple[int, int]]:
    at = [i for i in range(len(a)) if a[i] != b[i]]
    r: list[list[int]] = []
    for i in at:
        if r and i - r[-1][1] <= gap:
            r[-1][1] = i
        else:
            r.append([i, i])
    return [(x, y + 1) for x, y in r]


def diff(old: bytes, new: bytes, gap: int = 32) -> dict[int, list[tuple[int, int, int, int]]]:
    """bank -> [(from, to, the old bytes there that are not 0 or FFh, the new ones)]"""
    assert len(old) == len(new) and len(old) % BANK == 0
    out = {}
    for b in range(len(old) // BANK):
        x, y = old[b * BANK:(b + 1) * BANK], new[b * BANK:(b + 1) * BANK]
        if x != y:
            live = lambda d: sum(v not in (0, 255) for v in d)
            out[b] = [(i, j, live(x[i:j]), live(y[i:j])) for i, j in ranges(x, y, gap)]
    return out


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("old", type=Path)
    p.add_argument("new", type=Path)
    p.add_argument("--gap", type=int, default=32)
    a = p.parse_args()
    o, n = owners(a.old), owners(a.new)
    d = diff(a.old.read_bytes(), a.new.read_bytes(), a.gap)
    for b, rs in d.items():
        txt = ", ".join(f"{i:04X}h-{j - 1:04X}h ({j - i} B{', emptied' if not new else ', was empty' if not old else ''})" for i, j, old, new in rs[:12])
        print(f"bank {b:3d} [{' '.join(o.get(b, ['-']))} -> {' '.join(n.get(b, ['-']))}]: {len(rs)} ranges: {txt}{' ...' if len(rs) > 12 else ''}")
    print(f"{len(d)} banks differ, {a.old.stat().st_size // BANK - len(d)} are the same")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
