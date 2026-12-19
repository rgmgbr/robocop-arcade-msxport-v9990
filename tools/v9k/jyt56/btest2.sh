#!/bin/sh
# tools/v9k/jyt56/btest2.sh CLONE OUT N (jyt56, 2026-12-19): tools/v9k/m2t54/btest.sh's work in less time: test ROM N from CLONE's main after
# a fast-forward pull, and its two cheat twins at the same time in CLONE's twin (CLONEb: a copy made here, cp -cR, and removed at the end).
# OUT/plain, OUT/cf5 and OUT/cinv as btest.sh leaves them, far24g labels too; `make test` in CLONE once its own build is done, its files side
# by side (OUT/test.log). OUT/plain.done appears when the plain ROM is there with its labels (the play check can start).
C=$1; O=$2; N=$3; set -e
cd "$C"; git pull -q --ff-only; git log --oneline -1; H=$(git rev-parse HEAD)
. ~/.venvs/msxports/bin/activate
mkdir -p "$O/plain" "$O/cf5" "$O/cinv"; rm -f "$O/plain.done"
[ ! -e "${C}b" ] || { echo "btest2: ${C}b is there"; exit 1; }
cp -cR "$C" "${C}b"
(
    cd "${C}b"; [ "$(git rev-parse HEAD)" = "$H" ]
    make rom TAG=$N D4=1 CHEAT=1 > "$O/build_cf5.log" 2>&1; cp -p build/rom/game_v9k_test${N}_d4_cheat.* "$O/cf5/"
    make rom TAG=$N D4=1 CHEAT=1 INVULN=1 > "$O/build_cinv.log" 2>&1
    for f in build/rom/game_v9k_test${N}_d4_cheat.*; do b=$(basename "$f"); cp -p "$f" "$O/cinv/${b%%_cheat.*}_cheatinv.${b#*_cheat.}"; done
) & T=$!
make rom TAG=$N D4=1 > "$O/build_plain.log" 2>&1; cp -p build/rom/game_v9k_test${N}_d4.* "$O/plain/"
L="$O/plain/game_v9k_test${N}_d4"
B=$(sed -n 's/^FAR24_BANK:[[:space:]]*equ \$\(....\)$/\1/p' "$L.far24.labels")
[ -n "$B" ] || { echo "btest2: no FAR24_BANK in $L.far24.labels"; exit 1; }
sed "s/^FAR30_BANK:\([[:space:]]*\)equ \\\$....\$/FAR30_BANK:\1equ \$$B/" "$L.far24.labels" > "$L.far24g.labels"
grep -q "^FAR30_BANK:[[:space:]]*equ \$$B\$" "$L.far24g.labels" || { echo "btest2: FAR30_BANK not set in far24g"; exit 1; }
touch "$O/plain.done"; shasum -a 256 "$L.rom"; date '+%H:%M:%S the plain ROM'
for t in banklint ramlint renderlint stublint; do make $t > "$O/$t.log" 2>&1 & done
for t in $(jobs -p); do [ "$t" = "$T" ] || wait "$t" || { echo "a lint FAILED"; exit 1; }; done
python3 -I - "$C" > "$O/test.log" 2>&1 <<'P' && echo "tests OK" || echo "tests FAILED"
import concurrent.futures as cf, re, subprocess, sys
from pathlib import Path
c = Path(sys.argv[1])
def one(f):
    r = subprocess.run([sys.executable, "-I", "-m", "unittest", "discover", "-s", "tests", "-p", f.name], cwd=c, capture_output=True, text=True, timeout=1500)
    m, s = re.search(r"Ran (\d+) tests?", r.stderr), re.search(r"skipped=(\d+)", r.stderr)
    return f.name, r.returncode, int(m[1]) if m else 0, int(s[1]) if s else 0, r.stderr
with cf.ThreadPoolExecutor(4) as ex:
    rs = list(ex.map(one, sorted((c / "tests").glob("test_*.py"))))
n = subprocess.run([sys.executable, "-I", "-c", "import unittest;print(unittest.defaultTestLoader.discover('tests').countTestCases())"], cwd=c, capture_output=True, text=True)
for f, rc, k, s, e in rs:
    if rc:
        print("FAILED", f, e)
k, s, want = sum(r[2] for r in rs), sum(r[3] for r in rs), int(n.stdout.split()[-1])
print(f"Ran {k} tests of {want}, {s} skipped, {sum(1 for r in rs if r[1])} files failed")
sys.exit(1 if k != want or any(r[1] for r in rs) else 0)
P
tail -1 "$O/test.log"
wait $T
shasum -a 256 "$O/cf5/game_v9k_test${N}_d4_cheat.rom" "$O/cinv/game_v9k_test${N}_d4_cheatinv.rom"
rm -rf "${C}b"
echo btest2 done
