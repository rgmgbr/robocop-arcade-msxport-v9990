# M1G: the untagged cheat build's F5 and F4 in FAR19 (msx/far3.asm was 4 bytes over a bank with them): every change
# under `if CHEAT`, so the product ROM keeps its bytes. Run from a clone's root.
import sys
def sub(path, old, new):
    s = open(path).read()
    if s.count(old) != 1:
        sys.exit(f"{path}: {s.count(old)} matches")
    open(path, "w").write(s.replace(old, new))
sub("msx/far3.asm", """        if CHEAT
        if TAG == 0
        include "cheatkeys.inc"  ; (K4i) a cheat build's F5 and F4; a tagged cheat build has them in FAR19
        else
x_cheat_keys:
        ret
        endif
        endif
""", """        if CHEAT                ; (M1G) every cheat build has its F5 and F4 in FAR19 (msx/cheatkeys.inc there, msx/input.asm
x_cheat_keys:                   ; lab_keys): with them here the untagged lab build was 4 bytes over a bank (8196); this
        ret                     ; slot (j_cheat_keys) kept
        endif
""")
sub("msx/input.asm", """        if TAG == 0             ; fixed code's room for map 4's magnets: MAG 2's cheat build was 5 bytes over)
        ld a,FAR3_BANK
        call mapa
        call cheat_keys
        endif
""", """        if TAG == 0             ; fixed code's room for map 4's magnets: MAG 2's cheat build was 5 bytes over); (M1G) an
        ld a,FAR19_BANK         ; untagged cheat build's in FAR19 too (msx/far19.asm j_gk_far19's slot: x_cheat_keys),
        call mapa               ; FAR3 had no room for them
        call gk_far19
        endif
""")
sub("msx/far19.asm", """j_bk_far19:   jp x_boss_key     ; (M6d: msx/hud.asm hud_update through fx_far) a test build's key 4, the ENEMY bar
        endif
""", """j_bk_far19:   jp x_boss_key     ; (M6d: msx/hud.asm hud_update through fx_far) a test build's key 4, the ENEMY bar
        else
        if CHEAT                ; (M1G: msx/input.asm lab_keys, gk_far19's slot) an untagged cheat build's F5 and F4
j_gk_far19:   jp x_cheat_keys   ; (msx/cheatkeys.inc below: FAR3 had no room for them)
        endif
        endif
""")
sub("msx/far19.asm", """        include "cheatkeys.inc" ; (K4i) the tagged cheat build's F5 and F4 (msx/far3.asm's until TM2D filled FAR3)""",
    """        include "cheatkeys.inc" ; (K4i) the cheat builds' F5 and F4 (msx/far3.asm's until TM2D filled FAR3; M1G: untagged too)""")
print("ok")
