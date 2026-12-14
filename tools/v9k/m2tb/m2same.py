#!/usr/bin/env python3
"""tools/v9k/m2tb/m2same.py (m2tb, 2026-12-14): compare a chain's outputs with a reference, by content.

    ~/.venvs/msxports/bin/python -I tools/v9k/m2tb/m2same.py [--ignore KEY,...] REF NEW [NAME ...]

REF and NEW are two files, or two folders whose NAMEs (default: every file of REF, recursively) are compared. A .npz is
the same when it has the same arrays (names, dtypes, shapes, values: numpy's zip members carry the time they were
written, so their bytes always differ); a .json when it parses to the same value; a .pkl when it unpickles to the same
value (numpy arrays inside compared by value); any other file by its bytes. One line a file: `same`, `SAME-BYTES`
(identical files), `DIFF` (with the first difference) or `MISSING`; the exit status is the count of DIFF and MISSING.
--ignore leaves out the dict keys named (a run's own timings, such as the sprite fits' "seconds")."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

IGNORE = set()


def eq(a, b, where=""):
    """None when a == b (numpy arrays by value, containers recursively), else where they first differ."""
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        a, b = np.asarray(a), np.asarray(b)
        if a.dtype != b.dtype or a.shape != b.shape:
            return f"{where}: {a.dtype}{a.shape} vs {b.dtype}{b.shape}"
        same = np.array_equal(a, b, equal_nan=a.dtype.kind in "fc")
        return None if same else f"{where}: {int((a != b).sum())} of {a.size} values differ"
    if type(a) is not type(b):
        return f"{where}: {type(a).__name__} vs {type(b).__name__}"
    if isinstance(a, dict):
        a = {k: v for k, v in a.items() if k not in IGNORE}
        b = {k: v for k, v in b.items() if k not in IGNORE}
        if set(a) != set(b):
            return (f"{where}: keys only in REF {sorted(map(str, set(a) - set(b)))[:5]}, "
                    f"only in NEW {sorted(map(str, set(b) - set(a)))[:5]}")
        for k in a:
            r = eq(a[k], b[k], f"{where}/{k}")
            if r:
                return r
        return None
    if isinstance(a, (list, tuple)):
        if len(a) != len(b):
            return f"{where}: length {len(a)} vs {len(b)}"
        for i, (x, y) in enumerate(zip(a, b)):
            r = eq(x, y, f"{where}[{i}]")
            if r:
                return r
        return None
    if hasattr(a, "__dict__") and not isinstance(a, type):
        return eq(vars(a), vars(b), where)
    return None if a == b or (a != a and b != b) else f"{where}: {str(a)[:60]} vs {str(b)[:60]}"


def compare(ref, new):
    if not new.exists():
        return "MISSING"
    rb, nb = ref.read_bytes(), new.read_bytes()
    if rb == nb:
        return "SAME-BYTES"
    if ref.suffix == ".npz":
        with np.load(ref, allow_pickle=True) as a, np.load(new, allow_pickle=True) as b:
            r = eq({k: a[k] for k in a.files}, {k: b[k] for k in b.files})
    elif ref.suffix == ".json":
        r = eq(json.loads(rb), json.loads(nb))
    elif ref.suffix == ".pkl":
        r = eq(pickle.loads(rb), pickle.loads(nb))
    else:
        r = f"bytes differ ({len(rb)} vs {len(nb)})"
    return "same" if r is None else "DIFF " + r


def main(argv):
    if len(argv) > 2 and argv[1] == "--ignore":
        IGNORE.update(argv[2].split(","))
        argv = argv[:1] + argv[3:]
    if len(argv) < 3:
        sys.exit(__doc__)
    ref, new = Path(argv[1]), Path(argv[2])
    if ref.is_file():
        pairs = [(ref.name, ref, new)]
    else:
        names = argv[3:] or sorted(str(p.relative_to(ref)) for p in ref.rglob("*") if p.is_file())
        pairs = [(n, ref / n, new / n) for n in names]
    bad = 0
    for n, a, b in pairs:
        v = compare(a, b)
        bad += v.startswith(("DIFF", "MISSING"))
        print(f"{v.split()[0]:10s} {n}" + (f"  {v.split(None, 1)[1]}" if " " in v else ""))
    return min(bad, 125)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
