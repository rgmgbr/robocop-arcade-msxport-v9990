; msx/v9k/v9winv.asm (FAR58, ot5, 2026-12-24): layer A's change of view in the windows of msx/v9k/v9shut4.asm (a round's opening, a new life's closing and opening, a round's
; end), made by the V9990's own frame interrupt.
;
; The windows' code used to wait for the frame and then to write R#17 to R#20 by itself. With an OPL4 the music's refill can hold the program there, its interrupts on, for up to
; three quarters of a frame: the view then changed behind the frame's start, where openMSX takes R#18 (a whole frame of layer A 256 lines off), or in the picture, whose lower part
; was torn. Now the registers wait in the RAM, and the frame routine writes them right after the VI, as it does with every picture of the play (docs/HW_V9990.md rule 8), whatever
; it has come amid: msx/v9k/v9r.asm vq_v calls V9_ILH behind the VI's flag, and V9_ILH ends in a jump to set_il (msx/v9k/v9boot.asm ilh_rom), which leads over M4_SW for that one
; frame.
S9_FIRST:  equ 3                ; from this map on: rounds 5, 4, 7, 8, 9 (maps 3 to 7), all that these windows serve. With 7 round 9 alone has it: the others wait and write as they did (av_old)

av_arm:                         ; C = 0: the next VI puts layer A on D, the shutter's bitmap; 1: on its own view again, and the play's backdrop.
        push bc                 ;   The wait for that VI (s4_frm) is the caller's: vo_t is set here, in one piece with the jump
        ld hl,av_r
        ld de,M4_SW
        ld bc,av_e-av_s
        ldir
        pop bc
        ld a,c
        ld (av_b),a
        or a
        ld hl,(M2_NYREG)        ; its own: page 0's nyreg and nxreg, the last picture's
        ld de,(nxreg)
        jr nz,ava1
        ld a,(m4_sv)            ; D: its first row x 8, x 0
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,0
ava1:   ld a,h                  ; (nine bits)
        and 1
        ld h,a
        ld (av_v),hl
        ld (av_v+2),de
        ld hl,M4_SW
        ld a,(st_map)
        cp S9_FIRST
        di
        jr c,ava2
        ld (V9_ILH+9),hl
ava2:   ld a,(V9_VBL)
        ld (M2V_T),a
        ei
        ret

av_old: ld a,(st_map)           ; after the wait: a map before S9_FIRST changes its view here
        cp S9_FIRST
        ret nc
        di
        call av_r+av_w-av_s     ; (the copy in the ROM: nothing in it but av_v is at a fixed place)
        ei
        ret

av_r:   org M4_SW               ; (the interrupts off, page 0 on this RAM; A = V9_IL_BLK)
av_s:   call r0_setil           ; the frame's line interrupt, as ever
        ld hl,r0_setil          ; V9_ILH's own end again
        ld (V9_ILH+9),hl
av_w:   ld hl,av_v
        ld a,17                 ; R#17 to R#20
        out (V9_SEL),a
        ld b,4
av_1:   ld a,(hl)
        out (V9_REG),a
        inc hl
        djnz av_1
        ld a,(hl)
        or a
        ret z
        ld a,15                 ; the play's backdrop
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ret
av_v:   ds 4,0
av_b:   db 0
av_e:   org av_r+(av_e-av_s)
        if av_e > M4_LE+60h
        error "msx/v9k/v9winv.asm: past the windows' room (msx/v9k/v9ram4.inc M4_LE)"
        endif
