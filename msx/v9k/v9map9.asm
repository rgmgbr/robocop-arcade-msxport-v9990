; msx/v9k/v9map9.asm (FAR54, ot2, 2026-12-23): round 9, the OMNI tower (the code's map 7), on the V9990: its text, its set, its rounds' starts and
; ends, page 0's pieces. It is msx/v9k/v9map7.asm (FAR45, round 7's; FAR50, round 8's) a third time, with V9R8 1 and V9R9 1, which tools/mkrom.py
; writes into this bank's main_labels.inc and FAR55's: the same jump table at the same places, so that the parts that the rounds share (FAR34, FAR35,
; FAR37, page 0's calls) reach the one or the other by the map alone (msx/v9k/v9map4.asm r4_od, msx/v9k/v9bflow.asm f35d).
        include "v9map7.asm"
        if (V9R8-1) | (V9R9-1)
        error "msx/v9k/v9map9.asm: V9R8 and V9R9 are not 1 (tools/mkrom.py)"
        endif
