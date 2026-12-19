; msx/v9k/v9rult.inc (jy10; nf4, 2026-12-19: for round 5 too): a tick's way into the rules' page and back, in page 1's RAM copy, behind
; t4_15 and t4_09 of the same assembly (msx/v9k/v9gate4.asm t4_img for round 4, msx/v9k/v9gate5.asm t5_img for round 5)
t4_iq:  ld a,R4_SEG             ; (AF, BC, DE, HL kept by the dispatcher; the interrupts off)
        out (0FCh),a
        ld hl,V9R_AT+6
        ld (T4_OP),hl
        call V9R_AT+6           ; (v9_irq: it lets others in once its flags are cleared)
        di
        ld hl,t4_iq
        ld (T4_OP),hl
        ld a,R4_RUL
        out (0FCh),a
        ret
t4_t0:                          ; (tk_go's first call, by j4_hook) the round's first tick: the crowd's second run and the gate's
        ld hl,0                 ; bytes as the set-up has left them in the picture's page 0
        ld b,16
        call t4_cp
        ld hl,3FC0h
        ld b,4
        call t4_cp
        ld hl,t4_ti
        ld (tk_go+1),hl
t4_ti:  pop hl                  ; a tick: its return by t4_to
        ld de,t4_to
        push de
        push hl
        call t4_15
        jp hud_clock
t4_to:  call t4_09
        xor a                   ; (tk_go's answer)
        ret
t4_cp:  push bc                 ; HL -> bytes of the picture's page 0: B times 16 of them into the rules' (through page 1)
        ld d,h
        ld e,l
        set 6,d
        ld bc,16
        call t4_w
        pop bc
        djnz t4_cp
        ret
t4_w:   ld a,R4_RUL             ; (page 0 on the picture's) an LDIR with the rules' segment in page 1
        di
        call M4W1
        ei
        ret
t4_pi:                          ; (picture's first call) the crowd's second run for the picture: those there whole, of a free slot its
        ld hl,XS_BB             ; first byte
        ld b,XS_N2B
t4p1:   ld a,R4_RUL
        di
        out (0FCh),a
        ld c,(hl)
        ld a,R4_SEG
        out (0FCh),a
        ei
        ld (hl),c
        ld de,SL_LEN
        inc c
        dec c
        jr z,t4p3
        push bc
        ld d,h
        ld e,l
        set 6,h
        ld b,3                  ; (in four: the interrupts off some 17 us at a time)
t4p2:   push bc
        ld bc,SL_LEN/4
        call t4_w
        pop bc
        djnz t4p2
        ld bc,SL_LEN-SL_LEN/4-SL_LEN/4-SL_LEN/4
        call t4_w
        pop bc
        ld de,-4000h
t4p3:   add hl,de
        djnz t4p1
        jp robo_frames_comp
