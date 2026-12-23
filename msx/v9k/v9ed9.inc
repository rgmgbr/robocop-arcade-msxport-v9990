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
