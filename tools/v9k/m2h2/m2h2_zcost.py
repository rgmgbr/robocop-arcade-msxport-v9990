#!/usr/bin/env python3
"""tools/v9k/m2h2/m2h2_zcost.py (m2h2, 2026-12-13): map 1's zero cost of m2h's and m2h2's changes, byte by byte, in every
bank: tools/v9k/m2h/m2h_zcost.py with m2h2's sites added.
Usage: m2h2_zcost.py REF_PRE NEW_PRE   (as m2h_zcost.py; REF_PRE 3eb797ef, m2k3's build, or 123a6da6, the merged one)
m2h2's same-size replacements, each on a path map 1 never runs:
  fixed  sm_m27 (msx/shots.asm): ld l,(ix+2) on the maps 2-7 path after `jr nz,sm_one` becomes jp sm2x (RAMX)
  FAR6   j_sm_two6 (FAR_AT+36, F5x3's spare entry) and j_sd_tick6's operand (msx/far6.asm: FAR6's solids run on maps 2-7)
m2h2's code is in RAMX (class ramx) and in FAR6's tail after m2h's (class tail, from hq_put).
Prints m2h_zcost's verdict line (N must be 0)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "m2h"))
import m2h_zcost as Z  # noqa: E402

Z.SITES = Z.SITES + (("", "sm_m27+3", 3), (".far6", "j_sm_two6+3", 3), (".far6", "j_sd_tick6+3", 3))

if __name__ == "__main__":
    sys.exit(Z.main(sys.argv))
