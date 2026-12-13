#!/usr/bin/env python3
"""tools/v9k/m2h3/m2h3_zcost.py (m2h3, 2026-12-13): map 1's zero cost of m2h's, m2h2's and m2h3's changes, byte by byte,
in every bank: tools/v9k/m2h2/m2h2_zcost.py with m2h3's sites added.
Usage: m2h3_zcost.py REF_PRE NEW_PRE   (REF_PRE: W/main_logs/zc_new12/game_v9k_test44, main's f63df76e)
m2h3's same-size replacements, each in FAR6's solids and types tick (maps 2-7 only; msx/ramx.asm's stubs, FAR6's types):
  m3h_sbx  th_scan's call th_sboxes -> call m3_sbx (his shots tested where this tick moves them, map 2)
  m3h_tk   sdt_go's ld hl,cr_tk; inc (hl) -> call m3_tk; nop (cr_tk's phase; b14's pending break; the flash's pictures)
  m3h_brk  sd_punch's call sd_st; ld (hl),0 -> call m3_brk; nop; nop (b14: a crate a tick longer, in its flash)
  m3h_pk   sd_punch's call sd_st; ld (hl),1 -> call m3_pk1; nop; nop (b14: its pickup from the next tick)
  m3h_bfl  sd_bar's ld a,0Bh; call sfx -> call m3_bfl; nop; nop (a bar's 2-picture flash)
m2h3's code is in FAR6's tail after m2h2's (class tail, from hq_put). Prints m2h_zcost's verdict line (N must be 0)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "m2h"))
import m2h_zcost as Z  # noqa: E402

Z.SITES = Z.SITES + (("", "sm_m27+3", 3), (".far6", "j_sm_two6+3", 3), (".far6", "j_sd_tick6+3", 3),
                     (".far6", "m3h_sbx+3", 3), (".far6", "m3h_tk+4", 4), (".far6", "m3h_brk+5", 5),
                     (".far6", "m3h_pk+5", 5), (".far6", "m3h_bfl+5", 5))

if __name__ == "__main__":
    sys.exit(Z.main(sys.argv))
