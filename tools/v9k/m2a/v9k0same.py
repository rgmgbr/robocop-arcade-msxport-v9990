#!/usr/bin/env python3
"""tools/v9k/m2a/v9k0same.py (m2a, 2026-12-12): the MSX2 edition's text (V9K = 0) of every changed msx/ file is unchanged.

  v9k0same.py REV        (in the repository) each msx/ file that differs from REV: both versions read with V9K = 0
                         (`if V9K`, `if V9K == 0` and their `else` resolved as tools/stublint.py reads them; any other
                         `if` kept with both branches), comments and blanks dropped; the instructions left must match.
Exit 1 if a file's V9K = 0 text differs. A V9K = 0 build (make rom V9K_ROM=0) then assembles these files as before;
the Makefile's stubs and tools/mkrom.py's changes apply to V9K_ROM=1 builds only."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from stublint import strip_comment, v9k_kind  # noqa: E402


def v9k0(text: str) -> list:
    out, stack = [], []          # stack: (kind, in_else, its else's kind); "on"/"off" (V9K conditions), "other" or ""

    def live(frames):            # (jy2: an `if` inside a branch that V9K = 0 drops is dropped with it, its own lines too)
        return all(k == "other" or (k2 != "on" if e else k == "off") for k, e, k2 in frames)

    for raw in text.splitlines():
        line = strip_comment(raw).strip()
        if not line:
            continue
        w = line.split(None, 1)
        op = w[0].lower()
        if op == "if":
            k = v9k_kind(w[1] if len(w) > 1 else "")    # (jy2) stublint's (the `if` branch's kind, its `else`'s)
            stack.append([k[0] if k[0] in ("on", "off") else "other", False, k[1]])
            if stack[-1][0] == "other" and live(stack[:-1]):
                out.append(line)
            continue
        if op == "else" and stack:
            stack[-1][1] = True
            if stack[-1][0] == "other" and live(stack[:-1]):
                out.append(line)
            continue
        if op == "endif" and stack:
            if stack.pop()[0] == "other" and live(stack):
                out.append(line)
            continue
        if live(stack):
            out.append(" ".join(line.split()))
    return out


def main(argv: list) -> int:
    rev = argv[1] if len(argv) > 1 else "HEAD"
    names = subprocess.run(["git", "diff", "--name-only", rev, "--", "msx"], cwd=ROOT, capture_output=True,
                           text=True, check=True).stdout.split()
    bad = 0
    for n in names:
        old = subprocess.run(["git", "show", f"{rev}:{n}"], cwd=ROOT, capture_output=True, text=True).stdout
        new = (ROOT / n).read_text() if (ROOT / n).exists() else ""
        a, b = v9k0(old), v9k0(new)
        same = a == b
        bad += not same
        print(f"{n}: V9K=0 text {'same' if same else 'DIFFERENT'} ({len(a)} -> {len(b)} lines)")
    print(f"{len(names)} files, {bad} different")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
