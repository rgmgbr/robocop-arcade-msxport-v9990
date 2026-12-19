#!/usr/bin/env python3
"""ptest.py CLONE [WORKERS] [PYTHON]: the clone's whole test suite, a process a test file, WORKERS (3) at a time, the longest files first
(their last times in CLONE/build/ptest.json). The same tests as `make test`'s discover: the count is checked against a discovery of the
whole folder. Exit 1 on a failure, an error or a count that differs. PYTHON: ~/.venvs/msxports/bin/python, else the tests that need numpy
are skipped. `make test`'s four lints are not here: run them beside it (make banklint ramlint renderlint stublint)."""
import concurrent.futures as cf, json, os, re, subprocess, sys, time
from pathlib import Path
clone = Path(sys.argv[1]).resolve()
n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
py = sys.argv[3] if len(sys.argv) > 3 else "python3"
cache = clone / "build" / "ptest.json"
was = json.loads(cache.read_text()) if cache.exists() else {}
files = sorted((p.name for p in (clone / "tests").glob("test_*.py")), key=lambda f: -was.get(f, 999))


def one(f):
    t = time.time()
    r = subprocess.run([py, "-I", "-m", "unittest", "discover", "-s", "tests", "-p", f], cwd=clone, capture_output=True, text=True, timeout=1500)
    m = re.search(r"Ran (\d+) tests?", r.stderr)
    s = re.search(r"skipped=(\d+)", r.stderr)
    return f, r.returncode, int(m[1]) if m else 0, int(s[1]) if s else 0, time.time() - t, r.stderr


t0 = time.time()
cnt = subprocess.Popen([py, "-I", "-c", "import unittest;s=unittest.defaultTestLoader.discover('tests');print(s.countTestCases())"], cwd=clone, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
tot = skip = bad = 0
with cf.ThreadPoolExecutor(n) as ex:
    for f, rc, k, s, t, err in ex.map(one, files):
        tot += k; skip += s; was[f] = round(t, 1)
        if rc:
            bad += 1
            print(f"FAILED {f} rc={rc}\n" + "\n".join(err.splitlines()[-40:]))
want = int(cnt.communicate(timeout=300)[0].split()[-1])
cache.write_text(json.dumps(was, indent=0))
print(f"{tot} tests in {len(files)} files ({want} by discovery), {skip} skipped, {bad} files failed, {time.time() - t0:.0f} s; longest:",
      ", ".join(f"{f} {t}" for f, t in sorted(was.items(), key=lambda x: -x[1])[:5]))
sys.exit(1 if bad or tot != want else 0)
