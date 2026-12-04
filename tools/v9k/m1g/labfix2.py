# M1G (2): FAR3's cheat slot and stub out (the bank is full: the slot's 3 bytes and the stub's ret were the 4 over);
# every cheat build's F5 and F4 are FAR19's (msx/far19.asm, msx/input.asm lab_keys). Run from a clone's root.
import sys
def sub(path, old, new):
    s = open(path).read()
    if s.count(old) != 1:
        sys.exit(f"{path}: {s.count(old)} matches")
    open(path, "w").write(s.replace(old, new))
sub("msx/far3.asm", """j_map_end_far: jp x_map_end    ; (the tick: a map without its boss yet, msx/frame.asm map_end)
        if CHEAT
j_cheat_keys: jp x_cheat_keys   ; (a cheat build: tools/mkrom.py --cheat)
        endif
""", """j_map_end_far: jp x_map_end    ; (the tick: a map without its boss yet, msx/frame.asm map_end)
                                ; (M1G) no cheat slot here: every cheat build's F5 and F4 are FAR19's (msx/far19.asm,
                                ; msx/cheatkeys.inc): the slot's 3 bytes and a ret put the full bank 4 bytes over
""")
sub("msx/far3.asm", """        if CHEAT                ; (M1G) every cheat build has its F5 and F4 in FAR19 (msx/cheatkeys.inc there, msx/input.asm
x_cheat_keys:                   ; lab_keys): with them here the untagged lab build was 4 bytes over a bank (8196); this
        ret                     ; slot (j_cheat_keys) kept
        endif
""", "")
sub("msx/equ.inc", "cheat_keys: equ FAR_AT+6       ;   (a cheat build, the tick: msx/far3.asm's third slot)",
    "cheat_keys: equ FAR_AT+6       ;   (M1G: unused, FAR3 has no cheat slot; msx/far19.asm gk_far19's has them)")
print("ok")
