; msx/v9k/v9ed9.inc (ot5, 2026-12-23): the end of round 9 on the V9990: what its rules (msx/v9k/v9ed9.asm, FAR58) hold and its drawing (FAR55) reads,
; beside the bytes that both editions have (msx/e5_eq.inc, msx/kid27.inc)
k7_on:     equ vf_uy            ; 1: the kidnapper and the president are there (KID on holds something); 0 at the round's start (msx/gameinit_far.asm), as ED_PH and
                                ;   e5_on, whose 2 and 3 say the same of ED-209's bytes
; --- where the MSX2 edition keeps its pictures' (E5O + 20 to + 55; clr_ev, clr_vt and clr_vl stand at + 43, + 49 and + 51)
e5_lf:     equ E5O+20           ; its body's frame as it died: its gun stays there, only the body goes to frame 1
e5_ft:     equ E5O+21           ; two flashes at its gun, 2 bytes each: its shell's ticks left of three (0: none), + 128 once that one has struck (the flash stays
                                ;   as it was till the spark is gone); the shell's record / 16
e5_mk:     equ E5O+25           ; +$2A: the slot + 1 of his shot of weapon 2 or 3 that is in it (0: none)
e5_k:      equ E5O+26           ; his shot that is asked about (0 to NSHOTS - 1)
e5_dn:     equ E5O+27           ; ticks from its end to its tune's (0: sent)
o9_x:      equ E5O+28           ; word, word, byte: the object whose boxes are asked about: x, y, 1: facing left
o9_y:      equ E5O+30
o9_f:      equ E5O+32
e9_cx:     equ E5O+33           ; cam_x's low byte in the tick before T
E9_END:    equ E5O+34
        if E9_END > clr_ev
        error "msx/v9k/v9ed9.inc: its bytes reach the round's end's (clr_ev)"
        endif
        if (M26-E5O-64) | (M26_LEN-20) | (M26_N-3)
        error "msx/v9k/v9ed9.inc: the missiles are not where a new life takes them away (msx/v9k/v9gate5.asm j7_new)"
        endif
; --- the talk's words for the picture (msx/v9k/v9ed9.asm t7_cur and t7_clr leave them, msx/v9k/v9boss9.asm b9_aft sends them), behind the missiles: D17Ch on,
; free on this map (build/archive/ot2/iface.md 3)
t9_n:      equ E5_END           ; how many wait: 0 from the talk's first call on, and once a picture has taken them;
t9_q:      equ E5_END+1         ;   3 bytes each: the name's address in layer A (its high byte 0: all words away), its number less N9_TALK
T9_QN:     equ 20               ;   (two a tick at the most)
T9_TROW:   equ 2                ; the words stand this many rows lower than the arcade's (build/v9k/r9/v9k9.inc N9_TROW says why; msx/v9k/v9boss9.asm asks)
T9_WR0:    equ 7                ; the arcade's rows that have words: the first one,
T9_WRN:    equ 7                ;   and how many
        if t9_q+3*T9_QN > 0D20Bh
        error "msx/v9k/v9ed9.inc: the talk's words reach VN_WO"
        endif
