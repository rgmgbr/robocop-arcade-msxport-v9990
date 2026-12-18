#!/bin/sh
# tools/v9k/m2t54/btest.sh CLONE OUT N [test] (m2t54, 2026-12-18; the scratchpad's b53.sh made a tool): test ROM N and
# its two cheat twins (F5 alone; INVULN with F5) from CLONE's main after a fast-forward pull, each build's files copied
# at once into OUT/plain, OUT/cf5 and OUT/cinv (the two cheat builds share their file names: the INVULN one is renamed
# _cheatinv). With "test", `make test` after the three builds. Also OUT/plain/game_v9k_testN_d4.far24g.labels for the
# play check's pilot (tools/v9k/m2c/m2c_pilot.tcl; tools/v9k/m2t45/mkp45.sh keeps a far24g file it finds in the
# prefix): the build's own FAR24 labels with FAR30_BANK set to FAR24's bank, the gate's labels named as FAR30's for
# the harness (tools/v9k/cr1/cr1_go.tcl), so the pilot's gate probes read this build's FAR24 and not an older one's.
C=$1; O=$2; N=$3; set -e
cd "$C"; git pull -q --ff-only; git log --oneline -1
. ~/.venvs/msxports/bin/activate
mkdir -p "$O/plain" "$O/cf5" "$O/cinv"
make rom TAG=$N D4=1 > "$O/build_plain.log" 2>&1; cp -p build/rom/game_v9k_test${N}_d4.* "$O/plain/"
make rom TAG=$N D4=1 CHEAT=1 > "$O/build_cf5.log" 2>&1; cp -p build/rom/game_v9k_test${N}_d4_cheat.* "$O/cf5/"
make rom TAG=$N D4=1 CHEAT=1 INVULN=1 > "$O/build_cinv.log" 2>&1
for f in build/rom/game_v9k_test${N}_d4_cheat.*; do b=$(basename "$f"); cp -p "$f" "$O/cinv/${b%%_cheat.*}_cheatinv.${b#*_cheat.}"; done
L="$O/plain/game_v9k_test${N}_d4"
B=$(sed -n 's/^FAR24_BANK:[[:space:]]*equ \$\(....\)$/\1/p' "$L.far24.labels")
[ -n "$B" ] || { echo "btest: no FAR24_BANK in $L.far24.labels"; exit 1; }
sed "s/^FAR30_BANK:\([[:space:]]*\)equ \\\$....\$/FAR30_BANK:\1equ \$$B/" "$L.far24.labels" > "$L.far24g.labels"
grep -q "^FAR30_BANK:[[:space:]]*equ \$$B\$" "$L.far24g.labels" || { echo "btest: FAR30_BANK not set in far24g"; exit 1; }
shasum -a 256 "$O/plain/game_v9k_test${N}_d4.rom" "$O/cf5/game_v9k_test${N}_d4_cheat.rom" "$O/cinv/game_v9k_test${N}_d4_cheatinv.rom"
if [ "${4:-}" = test ]; then make test > "$O/test.log" 2>&1 && echo "make test OK" || echo "make test FAILED"; grep -E "^Ran|^OK|FAILED" "$O/test.log"; fi
echo btest done
