; msx/v9k/v9map8.asm (FAR50, oc2, 2026-12-23): round 8, OMNI's own building (the code's map 6), on the V9990: its text, its set, its rounds'
; starts and ends, page 0's pieces. It is msx/v9k/v9map7.asm (FAR45, round 7's) once more with V9R8 1, which tools/mkrom.py writes into this
; bank's main_labels.inc, FAR51's and FAR53's: the same jump table at the same places, the same names, so that the parts that the rounds share
; (FAR34, FAR35, FAR37, page 0's calls) reach the one or the other by the map alone (msx/v9k/v9map4.asm r4_ob, msx/v9k/v9bflow.asm f35). The
; bank lies among the free ones (Makefile, --fill FAR50=!...: tools/mkrom.py), so that no other bank moves.
        include "v9map7.asm"
        if V9R8-1
        error "msx/v9k/v9map8.asm: V9R8 is not 1 (tools/mkrom.py)"
        endif
