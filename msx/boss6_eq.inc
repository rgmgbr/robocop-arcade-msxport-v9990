; msx/boss6_eq.inc (M6c3c): map 6's two robots, $2A v2 and $2C v2: the records' and the fight's equates, shared by
; msx/boss6.asm (map 6's boss bank FAR20: the boss point, the pictures, the homes) and msx/boss6l.asm (FAR29: their
; logic), each assembled with its bank. Moved out of msx/boss6.asm unchanged.

; The records: tile numbers 424-459 of the tile cache's slot table (map 6 has 126 tiles; the cage's statistics take
; 492-511, msx/cagevdp.asm CG_ST)
B6O:       equ tc_slot+424      ; (M6b4b: 424, past map 6's 421 tiles with the lasers' cells)
a6_x:      equ B6O             ; $2A: word world x (its feet)
a6_y:      equ B6O+2           ; word world y
a6_f:      equ B6O+4           ; its body's frame 1-8 (+$12)
a6_face:   equ B6O+5           ; 1: it faces left (+$14)
a6_act:    equ B6O+6           ; its action 0-2 (+$18)
a6_tk:     equ B6O+7           ; word: +$1A
a6_str:    equ B6O+9           ; the ticks to its next stride (+$1C)
a6_x0:     equ B6O+10          ; word: where its walk began (+$3A)
a6_hp:     equ B6O+12          ; its energy (+$17; 0: its death script)
a6_vx:     equ B6O+13          ; this tick's stride (-16, 0, +16)
a6_die:    equ B6O+14          ; 0 alive; else its death script's next pair + 1 (FFh: gone)
a6_dw:     equ B6O+15          ; the pair's ticks left
C6O:       equ B6O+16
c6_x:      equ C6O             ; $2C: the same, then its gun
c6_y:      equ C6O+2
c6_f:      equ C6O+4
c6_face:   equ C6O+5
c6_act:    equ C6O+6
c6_tk:     equ C6O+7
c6_str:    equ C6O+9
c6_x0:     equ C6O+10
c6_hp:     equ C6O+12
c6_vx:     equ C6O+13
c6_die:    equ C6O+14
c6_dw:     equ C6O+15
c6_gc:     equ C6O+16          ; its gun's counter (+$46)
c6_gf:     equ C6O+17          ; its gun's frame 1-3 (+$38)
c6_dir:    equ C6O+18          ; its shells' direction (+$45)
B6_END:    equ C6O+19
        if B6_END > tc_slot+492
        error "msx/boss6.asm: the records reach the cage's statistics (tc_slot + 492)"
        endif
A6_X:      equ 735             ; boss6_spawn: $2A v2 at (735, 480), $2C v2 at (287, 480)
C6_X:      equ 287
B6_Y:      equ 480
        if DIFF == 0
A6_HP:     equ 25              ; energy_by_difficulty, class 2: $2A 25/50/50/75, $2C 15/30/30/45
C6_HP:     equ 15
        endif
        if DIFF == 1
A6_HP:     equ 50
C6_HP:     equ 30
        endif
        if DIFF == 2
A6_HP:     equ 50
C6_HP:     equ 30
        endif
        if DIFF == 3
A6_HP:     equ 75
C6_HP:     equ 45
        endif

B6Q_T:     equ ED_PH+3          ; word: the ticks since T (no bm_tick once ED_PH is set: msx/ed209.asm zxt1)
B6_SBD:    equ 0C892h           ; the dome robots' boxes drawn (msx/rbjob.inc SB_D = RB_TK + 1 with M6_ON, FAR23's
B6_SBN:    equ 2                ;   labels; RB_N 2): 5 bytes each, an x of FFFFh none
B6_LIFT2:  equ LF_RAM+2*14      ; lift 2's slot (+4 its y; lift_records: x 288, top 488, bottom 632)
B6_L2TOP:  equ 488

; (M6c4) the fight's own bytes, past the pictures' state (msx/boss6.asm B6J_END, 19 bytes past B6_END)
E6O:       equ B6_END+19
e6_fq:     equ E6O             ; by robot, 3 bytes each at E6O + 3 r: its flash asked for (msx/boss6.asm b6_wrec draws
e6_ph:     equ E6O+1           ;   it, never skipped), its punch's hit (once a punch), the ticks before its touch costs
e6_cool:   equ E6O+2           ;   him again
E6_VC:     equ E6O+6           ; the voices' count (boss_voices' $FFB554, from the spawn's tick: msx/boss5.asm b5_vc)
E6_SD:     equ E6O+7           ; not 0: $2C's gun was loaded at page 3's x 168 (RB5's slabs at x 176 overwritten)
E6_R:      equ E6O+8           ; the robot being hit-tested (0 $2A, 1 $2C)
E6_END:    equ E6O+9
        if E6_END > tc_slot+492
        error "msx/boss6_eq.inc: the fight's bytes reach the cage's statistics (tc_slot + 492)"
        endif
        if V9K
; (oc5) the V9990 edition's own bytes, in the V9958's pictures' state (none here), behind msx/v9k/v9boss8.asm's b6_fa and b6_wt: by robot, from
; IY = E6O + 3 r (msx/boss6l.asm b6_rix)
E5_MK:     equ -15             ; +$2A: the slot + 1 of his shot of weapon 2 or 3 that is in it (0: none)
E5_GS:     equ -14             ; the rest of its shot's sound ($34, $36; 0: none; $2A's, $2C's stays 0)
E5_LF:     equ -13             ; its frame as it died (its gun is drawn there: only its body goes to frame 1)
E5_K:      equ E6O-9           ; his shot that is asked about (0 to NSHOTS - 1)
E5_FT:     equ E6O-8           ; two flashes at $2C's gun (msx/v9k/v9boss8.asm b8_fl), 2 bytes each: its shell's ticks left of three (0: none), + 128
                                ;   once that one has struck: the flash stays as it was till the spark is gone; the shell's record / 16
E5_B0:     equ E6O-15          ; the first of them: msx/boss6l.asm x_b6_init clears from here to E6_END
        if E5_B0 < B6_END+4
        error "msx/boss6_eq.inc: the V9990 edition's bytes reach b6_wt (msx/v9k/v9boss8.asm)"
        endif
        endif
