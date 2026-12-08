; msx/probe5/p5_tb.asm: the probe's timebase, interrupt routine and waits (PR5). On a turbo R (the BIOS's version 3) the
; timebase is its system timer (E6h, E7h: 3.911 us a count, 1.0 ms a step of E7h; p5_main writes "in a,(0E6h) / ret" over
; P5J_T6 and P5J_T7). Elsewhere a Z80 must never read E6h or E7h: the soft timer counts instead, each read advancing it by
; a step (P5_SIN, 8.8 counts of 3.911 us) that p5_cal measures against the VDP's VBL: one read is one turn of a status
; poll, about 220 T (msx/opl4/player.asm fm_bz, oi_t, oi_rdy; okiload.asm okl_bz; p5_wbz, p5_okb), so each poll's
; deadline keeps its time within a fifth, and every poll ends whatever the calibration (a step is at least one count).
; Long waits count VBLs (p5_w1, its own deadline 25 ms of the timebase).

p5_t6s:                         ; (P5J_T6, a Z80) A = the soft timer's low byte, advanced a step (BC, DE, HL kept)
        push hl
        ld hl,(P5_SIN)
        ld a,(P5_SAC)
        add a,l
        ld (P5_SAC),a
        ld a,(P5_SAC+1)
        adc a,h
        ld (P5_SAC+1),a
        jr nc,q5t1
        ld hl,P5_SAC+2
        inc (hl)
q5t1:   pop hl
        ret
p5_t7s:                         ; (P5J_T7, a Z80) A = its high byte (1.0 ms), advanced a step
        call p5_t6s
        ld a,(P5_SAC+2)
        ret
p5_tmrs:                        ; (P5J_TMR, a Z80) HL = its 16 bits, advanced a step
        call p5_t6s
        ld hl,(P5_SAC+1)
        ret
p5_tmrr:                        ; (P5J_TMR, a turbo R) HL = the system timer (E7h on both sides of E6h; A lost)
        in a,(0E7h)
        ld h,a
        in a,(0E6h)
        ld l,a
        in a,(0E7h)
        cp h
        ret z
        ld h,a
        in a,(0E6h)
        ld l,a
        ret

; --- the calibration: the turns of a 250 T loop (an MSX's Z80, its M1 waits counted) in hz / 5 VBLs (0.2 s) ---------------
p5_cal:
        ld a,(p5v_hz)
        ld b,12
        cp 60
        jr z,q5c0
        ld b,10
q5c0:   ld hl,p5v_vbl           ; a VBL's edge first (65,536 turns at most)
        ld a,(hl)
        ld de,0
q5c1:   cp (hl)
        jr nz,q5c2
        dec de
        ld c,a
        ld a,d
        or e
        ld a,c
        jr nz,q5c1
        jr q5c9
q5c2:   ld a,(hl)
        add a,b
        ld e,a                  ; the VBL count to reach
        ld bc,0
q5c3:   inc bc                  ; 7     (T with the M1 wait)
        ld a,(p5v_vbl)          ; 14
        cp e                    ; 5
        jr z,q5c4               ; 8
        ld a,b                  ; 5
        or c                    ; 5
        jr z,q5c9               ; 8     (65,536 turns: no VBL)
        ex (sp),hl              ; 8 x 20
        ex (sp),hl
        ex (sp),hl
        ex (sp),hl
        ex (sp),hl
        ex (sp),hl
        ex (sp),hl
        ex (sp),hl
        ld a,(hl)               ; 8
        inc hl                  ; 7
        add hl,bc               ; 12
        jp q5c3                 ; 11    (250)
q5c4:   ld (p5v_cal),bc
        ld a,(P5_TRT)           ; (a turbo R: its timer, no step)
        or a
        ret nz
        ld d,b                  ; the step: 220 T a poll / (n x 1,250 Hz x 3.911 us) counts, x 256:
        ld e,c                  ; 11,520,327 / n
        ld a,0AFh
        ld hl,0C947h
        call p5_dv24
        or a                    ; (at most 255 counts, at least one)
        jr z,q5c5
        ld hl,0FF00h
q5c5:   ld a,h
        or a
        jr nz,q5c7
        ld h,1
q5c7:   ld (P5_SIN),hl
        ret
q5c9:   ld bc,0                 ; no VBL: the step stays 3.58 MHz's
        ld (p5v_cal),bc
        ret
p5_dv24:                        ; A:HL = A:HL / DE (DE 1-7FFFh), BC the remainder
        ld bc,0
        push af
        ld a,24
        ld (p5v_dvn),a
        pop af
q5d1:   add hl,hl               ; the dividend's top bit into the remainder
        rla
        rl c
        rl b
        push hl
        ld h,b
        ld l,c
        or a
        sbc hl,de
        jr c,q5d2
        ld b,h                  ; it goes: the remainder less the divisor, the quotient's bit 1
        ld c,l
        pop hl
        inc l
        jr q5d3
q5d2:   pop hl
q5d3:   push af
        ld a,(p5v_dvn)
        dec a
        ld (p5v_dvn),a
        jr z,q5d4
        pop af
        jr q5d1
q5d4:   pop af
        ret

; --- the interrupts (IM 1: 0038h jumps here) -----------------------------------------------------------------------------
p5_isr:                         ; the MSX VDP's VBL (its count; once the sound runs, the effects' requests and the music,
        push af                 ; as the front's fisr_rom: pcm_vbl_go, snd_isr); else a line's (FH: the effects' refill,
        push bc                 ; pcm_fline, should their code turn the line interrupt on); else counted as spurious
        push de
        push hl
        push ix
        push iy
        in a,(VDP_CTRL)         ; S#0 (R#15 is 0 outside this routine): the read takes the VBL's flag
        rlca
        jr nc,q5i2
        ld hl,(p5v_vbl)
        inc hl
        ld (p5v_vbl),hl
        ld a,(p5v_snd)
        or a
        jr z,q5i9
        call pcm_vbl_go
        call snd_isr
        jr q5i9
q5i2:   ld a,1                  ; R#15 = 1: S#1 (the read takes FH)
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        ld c,a
        ld b,S1_GAP
q5i3:   djnz q5i3
        xor a                   ; R#15 = 0
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        rrc c
        jr nc,q5i4
        ld hl,(p5v_lin)
        inc hl
        ld (p5v_lin),hl
        ld a,(p5v_snd)
        or a
        call nz,pcm_fline
        jr q5i9
q5i4:   ld hl,(p5v_sp)          ; another device's interrupt
        inc hl
        ld (p5v_sp),hl
q5i9:   pop iy
        pop ix
        pop hl
        pop de
        pop bc
        pop af
        ei
        ret

; --- waits (each with its deadline) ----------------------------------------------------------------------------------
p5_w1:                          ; a VBL (p5_isr's count), at most 25 ms of the timebase (then a miss)
        ld de,(p5v_vbl)
        call P5J_T7
        ld c,a
q5w1:   ld hl,(p5v_vbl)
        or a
        sbc hl,de
        ret nz
        call P5J_T7
        sub c
        cp 25
        jr c,q5w1
        ld hl,(p5v_mis)
        inc hl
        ld (p5v_mis),hl
        ret
p5_hzx:                         ; HL = A x hz (A seconds of VBLs)
        ld b,a
        ld hl,0
        ld a,(p5v_hz)
        ld e,a
        ld d,0
q5z1:   add hl,de
        djnz q5z1
        ret
p5_ws:                          ; A seconds
        call p5_hzx
p5_wv:                          ; HL VBLs from now by p5_isr's count (the screens' drawing, slow on a Z80, inside them),
        call p5_wset            ; at most HL turns of p5_w1 (no VBL at all: HL misses of 25 ms)
q5z2:   call p5_w1
        call p5_wtst
        jr nz,q5z2
        ret
p5_wset:                        ; (HL VBLs: the count to reach and the turns left)
        ld (p5v_wn),hl
        ld de,(p5v_vbl)
        add hl,de
        ld (p5v_wend),hl
        ret
p5_wtst:                        ; Z: the count reached or no turn left
        ld hl,(p5v_wend)
        ld de,(p5v_vbl)
        or a
        sbc hl,de
        ret z
        bit 7,h
        jr z,q5z3
        xor a
        ret
q5z3:   ld hl,(p5v_wn)
        dec hl
        ld (p5v_wn),hl
        ld a,h
        or l
        ret
p5_isopl:                       ; Z: an OPL4 (opl_on bits 1-0 = 2)
        ld a,(p5v_on)
        and 3
        cp 2
        ret
