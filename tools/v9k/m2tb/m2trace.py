#!/usr/bin/env python3
"""tools/v9k/m2tb/m2trace.py (m2tb, 2026-12-14): run a Python tool as `python -I TOOL ARGS...` would, and log the files it
opens, for the inventory of map 2's data chain (docs/V9990_PLAN.md, M2TB).

    M2TB_TRACE=LOG ~/.venvs/msxports/bin/python -I tools/v9k/m2tb/m2trace.py TOOL ARGS...   (from the clone's root)

Python's audit hook (sys.addaudithook) sees every open(), os.open() and directory listing of the tool and of the modules
it imports. At the tool's exit one line a path goes to LOG (appended): `R path`, `W path` (opened for writing) or
`D path` (a directory listed), paths relative to the clone's root, only those under build/ and arcade/ and the tools'
own data. The tool runs unchanged (runpy, __name__ == "__main__"); its exit status is kept."""
import atexit
import os
import runpy
import sys

ROOT = os.getcwd()
LOG = os.environ.get("M2TB_TRACE")
SEEN = {}


def _rel(p):
    try:
        p = os.fsdecode(p)
    except TypeError:
        return None
    a = os.path.abspath(p)
    if not a.startswith(ROOT + os.sep):
        # the arcade link resolves outside the clone: keep it by its link name
        return None if "/arcade/" not in a else "arcade/" + a.split("/arcade/", 1)[1]
    return os.path.relpath(a, ROOT)


def _hook(event, args):
    if event == "open":
        path, mode, flags = args
        if isinstance(path, int):
            return
        r = _rel(path)
        if r is None:
            return
        w = (isinstance(mode, str) and any(c in mode for c in "wax+")) or \
            (mode is None and isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR))
        kind = "W" if w else "R"
        if SEEN.get(r) != "W":
            SEEN[r] = kind
    elif event in ("os.listdir", "os.scandir", "glob.glob"):
        r = _rel(args[0]) if args and args[0] is not None else None
        if r is not None and r not in SEEN:
            SEEN[r] = "D"


def _dump():
    if LOG and SEEN:
        tool = os.path.relpath(os.path.abspath(sys.argv[0]), ROOT)
        with open(LOG, "a") as f:
            for p in sorted(SEEN):
                if not p.endswith(".py") and "__pycache__" not in p:
                    f.write(f"{SEEN[p]} {p}\t{tool}\n")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.argv = sys.argv[1:]
    atexit.register(_dump)
    sys.addaudithook(_hook)
    runpy.run_path(sys.argv[0], run_name="__main__")


if __name__ == "__main__":
    main()
