; msx/probe5/p5_tb.asm: the probe's timebase, interrupt routine, waits, hooks and arithmetic (PR5; PR5b). On a turbo R (the
; BIOS's version 3) whose E7h is seen counting (U4: p5_tmck) the timebase is its system timer (E6h, E7h: 3.911 us a count,
; 1.0 ms a step of E7h; "in a,(0E6h) / ret" written over P5J_T6 and P5J_T7). Elsewhere no E6h or E7h is ever read: the
; soft timer counts instead, each read advancing it by a step (P5_SIN, 8.8 counts of 3.911 us) that p5_cal measures
; against the VDP's VBL, sized for a turn of 220 T (the polls' real turns take 185-374 T: N9, the figures are a Z80's
; estimates). (D1) No deadline is an equality. With the step capped at 229 counts a read, a limit of 128 counts or less
; (fm_bz's and p5_wbz's 26, oi_t's and p5_ftc's 100, okl_bz's 103: "cp n / jr c") is met by an 8-bit count under
; max(230, twice the limit), before it can wrap; the 255-count ones (oi_rdy, p5_okb's LD) end on p5_dl's 255 or a wrap of
; the 8-bit count. The model, tools/v9k/pr5b/p5bdl.py: every one ends whatever P5_SIN; on a Z80 at 2.0-8.0 MHz within
; twice its limit in the soft timer's counts, but in real time only within about 3.6 times (fm_bz's 26 counts, 102 us,
; take 357-369 us at 2.2 MHz, two reads of a 305-307 T turn; with no VBL to calibrate by, 3.8 times at 2.0 MHz), on the
; turbo R's system timer within a count over it. Long waits count VBLs (p5_w1, its own deadline 25 ms of the timebase;
; then a miss, counted for its step). (U1) A held /INT: INT STUCK after 64 other devices' entries with the main program
; not run between, then each of them back at once with the interrupts off (p5_isr); the model's part 6.

p5_t6s:                         ; (P5J_T6, the soft timer) A = its low byte, advanced a step (BC, DE, HL kept)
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
p5_t7s:                         ; (P5J_T7, the soft timer) A = its high byte (1.0 ms), advanced a step
        call p5_t6s
        ld a,(P5_SAC+2)
        ret
p5_tmrs:                        ; (P5J_TMR, the soft timer) HL = its 16 bits, advanced a step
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

; --- (U4) a turbo R's system timer, if its E7h counts --------------------------------------------------------------------
p5_tmck:                        ; the BIOS's version 3: E7h read, then again at the second VBL's edge (each wait at most
        ld a,(P5_VER)           ; 65,536 turns): 1-2 frames, 17-33 steps at 60 Hz, 20-40 at 50 Hz. 10 steps or more and
        cp 3                    ; the system timer becomes the timebase; else the soft timer stays. Below version 3 no
                                ; E6h or E7h is read
        ret c
        in a,(0E7h)
        ld (p5v_e70),a
        call p5_vbe
        call p5_vbe
        in a,(0E7h)
        ld hl,p5v_e70
        sub (hl)
        ld (p5v_e7d),a
        cp 10
        ret c
        ld a,1
        ld (P5_TRT),a
        ld a,0DBh
        ld hl,0C9E6h            ; P5J_T6: in a,(0E6h) / ret
        ld (P5J_T6),a
        ld (P5J_T6+1),hl
        ld hl,0C9E7h            ; P5J_T7: in a,(0E7h) / ret
        ld (P5J_T7),a
        ld (P5J_T7+1),hl
        ld hl,p5_tmrr
        ld (P5J_TMR+1),hl
        ret
p5_vbe:                         ; a VBL's edge by p5_isr's count, or (U1) with the interrupts off after a held /INT by
        ld de,(p5v_vbl)         ; S#0's F (p5_fpw); at most 65,536 turns
        ld bc,0
q5e1:   call p5_fpw
        ld hl,(p5v_vbl)
        or a
        sbc hl,de
        ret nz
        dec bc
        ld a,b
        or c
        jr nz,q5e1
        ret

; --- the calibration: the turns of a 250 T loop (an MSX's Z80, its M1 waits counted) in hz / 5 VBLs (0.2 s) ---------------
p5_cal:
        ld a,(p5v_hz)
        ld b,12
        cp 60
        jr z,q5c0
        ld b,10
q5c0:   ld a,(p5v_stk)          ; (U1) INT STUCK since p5_main's EI (its first): the interrupts are off, S#0's F polled
        or a                    ; instead
        jp nz,q5cp
        ld hl,p5v_vbl           ; a VBL's edge first (65,536 turns at most)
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
        ld a,(P5_TRT)           ; (the system timer: no step)
        or a
        ret nz
        ld d,b                  ; the step: 220 T a poll / (n x 1,250 Hz x 3.911 us) counts, x 256:
        ld e,c                  ; 11,520,327 / n
        ld a,0AFh
        ld hl,0C947h
        call p5_dv24
        or a
        jr nz,q5c6
        ld a,h
        cp 0E5h
        jr c,q5c5
q5c6:   ld hl,0E500h            ; (D1) at most 229 counts a read: a limit of 128 or less is met before a wrap
q5c5:   ld a,h
        or a
        jr nz,q5c7
        ld h,1                  ; (at least one count)
q5c7:   ld (P5_SIN),hl
        ret
q5c9:   ld bc,0                 ; no VBL: the step stays 3.58 MHz's
        ld (p5v_cal),bc
        ret
q5cp:   ld e,b                  ; (U1) the same count, the interrupts off: S#0's F read by the loop (each VBL counted
        ld bc,0                 ; into p5v_vbl); a VBL's edge first (65,536 polls at most)
q5cq:   in a,(VDP_CTRL)
        rlca
        jr c,q5cr
        dec bc
        ld a,b
        or c
        jr nz,q5cq
        jr q5c9
q5cr:   call q5cv
        ld bc,0
q5cs:   inc bc                  ; 7     (T with the M1 wait: q5c3's)
        in a,(VDP_CTRL)         ; 12
        rlca                    ; 5
        jr c,q5ct               ; 8
q5cu:   ld a,b                  ; 5
        or c                    ; 5
        jr z,q5c9               ; 8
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
        jr q5cs                 ; 13    (250)
q5ct:   call q5cv               ; a VBL: (the turn's few T more, hz / 5 times)
        dec e
        jr nz,q5cu
        jp q5c4
q5cv:   push hl                 ; p5v_vbl + 1
        ld hl,(p5v_vbl)
        inc hl
        ld (p5v_vbl),hl
        pop hl
        ret

; --- the interrupts (IM 1: 0038h jumps here) -----------------------------------------------------------------------------
p5_isr:                         ; the MSX VDP's VBL (its count; once the sound runs, the effects' requests and the music,
        push af                 ; as the front's fisr_rom: pcm_vbl_go, snd_isr); else a line's (FH: the effects' refill,
        push bc                 ; pcm_fline, should their code turn the line interrupt on); else another device's
        push de
        push hl
        push ix
        push iy
        in a,(VDP_CTRL)         ; S#0 (R#15 is 0 outside this routine): the read takes the VBL's flag
        rlca
        jr nc,q5i2
        ld hl,(p5v_vbl)         ; a VBL ((U1) it does not end a run of other devices' interrupts: p5_w1 does)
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
q5i4:   ld hl,(p5v_sp)          ; another device's interrupt (65,535 at most)
        inc hl
        ld a,h
        or l
        jr z,q5i6
        ld (p5v_sp),hl
q5i6:   ld a,(p5v_stk)          ; (U1) once INT STUCK, every one back at once with the interrupts off
        or a
        jr nz,q5i7
        ld hl,p5v_spr           ; else P5_SPL of them with the main program not run between (p5_w1 clears the count;
        inc (hl)                ; a VBL does not, nor its work's own EIs, snd_isr's: their runs add up): a held /INT
        ld a,(hl)
        cp P5_SPL
        jr c,q5i9
q5i7:   ld hl,p5v_stk           ; back with the interrupts off (INT STUCK, counted, 255 at most), so that the program
        inc (hl)                ; goes on: then each EI of its costs one entry, its waits poll S#0's F and run the
        jr nz,q5i8              ; VBL's work (p5_fpw), the calibration polls (p5_cal), U4's edges too (p5_vbe)
        dec (hl)
q5i8:   pop iy
        pop ix
        pop hl
        pop de
        pop bc
        pop af
        ret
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
        xor a                   ; (U1) the main program runs: the run of other devices' interrupts ends
        ld (p5v_spr),a
        ld de,(p5v_vbl)
        call P5J_T7
        ld c,a
q5wm1:  ld hl,(p5v_vbl)
        or a
        sbc hl,de
        ret nz
        ld a,(p5v_stk)          ; (U1) after a held interrupt the interrupts may be off: S#0's F polled then
        or a
        call nz,p5_fpw
        call P5J_T7
        sub c
        cp 25
        jr c,q5wm1
        ld hl,(p5v_vbl)         ; (U2) a VBL counted meanwhile is no miss
        or a
        sbc hl,de
        ret nz
        ld hl,(p5v_mis)
        inc hl
        ld (p5v_mis),hl
        ld a,(p5v_stp)          ; (N10) the step's misses (255 at most)
        ld hl,p5v_msn
        add a,l
        ld l,a
        jr nc,q5wm2
        inc h
q5wm2:  inc (hl)
        ret nz
        dec (hl)
        ret
p5_fpw:                         ; (U1) the interrupts off: S#0's F read, a VBL counted and, once the sound runs, its
        ld a,i                  ; work as p5_isr's (pcm_vbl_go, snd_isr), so that the music and the phrases go on
        ret pe                  ; after a held /INT (A, HL lost; BC, DE, IX, IY kept)
        in a,(VDP_CTRL)
        rlca
        ret nc
        ld hl,(p5v_vbl)
        inc hl
        ld (p5v_vbl),hl
        ld a,(p5v_snd)
        or a
        ret z
        push bc
        push de
        push ix
        push iy
        call pcm_vbl_go
        call snd_isr            ; (its EI: a held /INT then costs one entry, back with the interrupts off)
        pop iy
        pop ix
        pop de
        pop bc
        ret
p5_fpl:                         ; (D3) inside the probe's loops with the interrupts off: S#0's F read, a VBL counted into
        in a,(VDP_CTRL)         ; p5v_vx (A lost)
        rlca
        ret nc
        push hl
        ld hl,(p5v_vx)
        inc hl
        ld (p5v_vx),hl
        pop hl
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
        call p5_wset            ; at most HL turns of p5_w1 (no VBL at all: HL misses of 25 ms); T+ shown each second
q5z2:   call p5_w1
        call p5_ttu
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

; --- (D3) T+: the time since the BIOS's start ---------------------------------------------------------------------------
p5_tnow:                        ; HL = the seconds: (JIFFY at the loader's start + the VBLs counted + those while the
        ld hl,(P5_JIF)          ; interrupts were off) / hz (BC, DE lost)
        ld de,(p5v_vbl)
        add hl,de
        ld a,0
        adc a,a
        ld de,(p5v_vx)
        add hl,de
        adc a,0
        push af
        ld a,(p5v_hz)
        ld e,a
        ld d,0
        pop af
        jp p5_dv24
p5_ttu:                         ; row 0's T+ again when its second changed (not once frozen)
        ld a,(p5v_tfz)
        or a
        ret nz
        call p5_tnow
        ld de,(p5v_tls)
        or a
        sbc hl,de
        ret z
        add hl,de
        call p5_ttl
        jp p5_show
p5_ttl:                         ; row 0's T+ (HL the seconds), "T+MM:SS" from column 25
        ld (p5v_tls),hl
        push hl
        ld de,0019h
        call p5_at
        ld hl,t5_tp
        call p5_str
        pop hl
p5_tms:                         ; HL seconds as MM:SS (the minutes in two digits at least)
        xor a
        ld de,60
        call p5_dv24            ; HL the minutes, BC the seconds
        push bc
        call p5_d2
        ld a,':'
        call p5_ch
        pop hl
p5_d2:  ld a,h                  ; HL in decimal, two digits at least
        or a
        jr nz,q5t3
        ld a,l
        cp 10
        jr nc,q5t3
        ld a,'0'
        call p5_ch
q5t3:   jp p5_dec
p5_step:                        ; (D3, N10) step A starts (0-4; 5 the summary): its T+ (seconds + 1), its misses' slot
        ld (p5v_stp),a
        push af
        call p5_tnow
        inc hl
        ex de,hl
        pop af
        add a,a
        ld hl,p5v_sts
        add a,l
        ld l,a
        jr nc,q5sp1
        inc h
q5sp1:  ld (hl),e
        inc hl
        ld (hl),d
        ret
p5_sit:                         ; (D3) snd_init's time (p5v_sims), the load's (p5v_ldms), the longest phrase's (p5v_lgms)
        ld a,(P5_TRT)           ; in ms; its VBLs into p5v_vx (the interrupts were off)
        or a
        jr z,q5si5
        ld a,(P5_LDN)           ; the system timer: no load, t3 - t0; else (TG - t0) + the phrases' + (t3 - TE)
        or a
        jr nz,q5si1
        ld hl,(p5v_t3)
        ld de,(p5v_t0)
        or a
        sbc hl,de
        xor a
        jr q5si2
q5si1:  ld hl,(P5_TG)
        ld de,(p5v_t0)
        or a
        sbc hl,de
        push hl
        ld hl,(p5v_t3)
        ld de,(P5_TE)
        or a
        sbc hl,de
        pop de
        add hl,de
        ld a,0
        adc a,a
        ld de,(P5_LSUM)
        add hl,de
        ld e,a
        ld a,(P5_LSUM+2)
        adc a,e
q5si2:  call p5_c2ms
        ld (p5v_sims),hl
        ld hl,(P5_LSUM)
        ld a,(P5_LSUM+2)
        call p5_c2ms
        ld (p5v_ldms),hl
        ld hl,(P5_LMAX)
        ld a,(P5_LMAX+2)
        call p5_c2ms
        ld (p5v_lgms),hl
        jr q5si9
q5si5:  ld hl,(P5_LBY)          ; a Z80 (the load's loop reads no timer): its bytes at 97 T each (okiload.asm okl5) at
        ld (p5v_n),hl           ; the calibrated speed (CAL x 1,250 Hz): LBY x 776 / CAL / 10 ms; snd_init's, that plus
        ld a,(P5_LBY+2)         ; the soft timer's t3 - t0 (its polls)
        ld (p5v_n+2),a
        xor a
        ld (p5v_n+3),a
        ld bc,776
        call p5_mul
        ld bc,(p5v_cal)
        ld a,b
        or c
        jr nz,q5si6
        ld bc,2864              ; (no VBL to calibrate: 3.58 MHz)
q5si6:  call p5_dv32
        ld bc,10
        call p5_dv32
        ld hl,(p5v_n)
        ld (p5v_ldms),hl
        ld hl,(p5v_t3)
        ld de,(p5v_t0)
        or a
        sbc hl,de
        xor a
        call p5_c2ms
        ld de,(p5v_ldms)
        add hl,de
        ld (p5v_sims),hl
q5si9:  ld hl,(p5v_sims)        ; its VBLs: ms x hz / 1,000
        ld (p5v_n),hl
        ld hl,0
        ld (p5v_n+2),hl
        ld a,(p5v_hz)
        ld c,a
        ld b,0
        call p5_mul
        ld bc,1000
        call p5_dv32
        ld hl,(p5v_n)
        ld de,(p5v_vx)
        add hl,de
        ld (p5v_vx),hl
        ret
p5_c2ms:                        ; HL = A:HL counts of 3.911 us in ms (/ 256, rounded: E7h's 1.0 ms)
        ld de,128
        add hl,de
        adc a,0
        ld l,h
        ld h,a
        ret

; --- (D4) FM timer 1 ---------------------------------------------------------------------------------------------------
p5_ftc:                         ; FM timer 1 at the FM's ports (array 0: C4h-C5h, or C0h-C1h with opl_on 3; never array
        di                      ; 1, whose 04h is CONNECTION SEL), as opl_init's oi_tst: the timers stopped and masked,
        ld de,0460h             ; their flags and IRQ reset; timer 1 at FFh (80.8 us: the manual, PDF p. 44 [41]) and
        call p5_fw              ; started, timer 2 masked; the status polled for FT1 (bit 6) for at most 100 counts
        ld de,0480h             ; (391 us; a step under 156 counts cannot jump that threshold); then, as oi_tst ends,
        call p5_fw              ; the timers masked and stopped (60h) and only then the flags and IRQ reset (80h), the
                                ; last write: the manual and the datasheet name only RST as clearing IRQ and taking
                                ; /IRQ high (PDF pp. 12 [9], 45 [42]), and a write with RST set may leave 04h's other
                                ; bits as they were (an OPL2's and an OPL3's do: timer 1 would run on, its next
                                ; overflow 80.8 us later); all before the interrupts come back. A = 1 when FT1 rose
                                ; (OK), 2 when not (NO)
        ld de,02FFh
        call p5_fw
        ld de,0421h
        call p5_fw
        call P5J_T6
        ld b,a
        ld c,2
q5fc1:  call p5_fst
        and 040h
        jr nz,q5fc2
        call P5J_T6
        sub b
        cp 100
        jr c,q5fc1
        jr q5fc3
q5fc2:  ld c,1
q5fc3:  call p5_fst
        ld (p5v_fs),a
        ld de,0460h             ; (the timers masked and stopped first, RST last: oi_tst's and opl_init's order)
        call p5_fw
        ld de,0480h
        call p5_fw
        call p5_fst
        ld (p5v_fs+1),a
        ei
        ld a,c
        ret
p5_fw:                          ; the FM's register D (array 0) = E: BUSY polled before each access (C4h's), the game's
        push bc                 ; fixed wait after each (BC, DE, HL kept)
        ld a,(p5v_fmp)
        ld c,a
        call p5_fbz
        out (c),d
        call p5_wdl
        call p5_fbz
        inc c
        out (c),e
        call p5_wdl
        pop bc
        ret
p5_fbz: ld a,(p5v_fmp)          ; BUSY clear at C4h (an OPL3 at C0h has none)
        cp P5_FMS
        ret nz
        jp p5_wbz
p5_fst: push bc                 ; A = the FM's status
        ld a,(p5v_fmp)
        ld c,a
        in a,(c)
        pop bc
        ret
p5_gate:                        ; (D2) the FM's first port (C0h with opl_on 3, else C4h); the wave part's ports in use
        ld a,(p5v_on)           ; with opl_on bits 1-0 = 1 or 2, as test ROM 36 uses them
        and 3
        ld b,P5_FMS
        cp 3
        jr nz,q5ga1
        ld b,0C0h
q5ga1:  ld c,a
        ld a,b
        ld (p5v_fmp),a
        ld a,c
        dec a
        cp 2
        ld a,0
        jr nc,q5ga2
        inc a
q5ga2:  ld (p5v_wvp),a
        ret

; --- the hooks' bodies (msx/equ.inc P5J_FWC on) -------------------------------------------------------------------------
p5_fwc: push hl                 ; (P5J_FWC) an FM write
        ld hl,(P5_FW)
        inc hl
        ld (P5_FW),hl
        pop hl
        ret
p5_tkc: push hl                 ; (P5J_TKC) a tick
        ld hl,(P5_TK)
        inc hl
        ld (P5_TK),hl
        pop hl
        ret
p5_bzm: push hl                 ; (P5J_BZM) fm_bz's wait A at a poll: the longest (A kept)
        ld hl,P5_BZM
        cp (hl)
        jr c,q5hb1
        ld (hl),a
q5hb1:  pop hl
        ret
p5_rdyh:                        ; (P5J_RDY) oi_rdy's wait A at a poll that saw BUSY or LD: carry to poll on (the polls
        push hl                 ; counted, 255 at most)
        ld hl,P5_RDN
        inc (hl)
        jr nz,q5hb2
        dec (hl)
q5hb2:  ld hl,P5_RDY
        call p5_dl
        pop hl
        ret
p5_dl:                          ; (D1) A = a wait's count now (8 bits, from 0), (HL) its last: carry while under the
        cp (hl)                 ; deadline. Past it (255 counts, or a wrap: the count below its last), (HL) = 255 and no
        jr c,q5hb3              ; carry. A kept
        ld (hl),a
        cp 255
        ret
q5hb3:  ld (hl),255
        or a
        ret
p5_idh: ld (P5_IDR),a           ; (P5J_IDH) register 2 as opl_init read it (A kept)
        push af
        ld a,1
        ld (P5_IDF),a
        pop af
        ret
p5_ldh: ld (P5_LDA),a           ; (P5J_LDH) the status right after ok_cmd's tone write; the start seen
        ld a,1
        ld (P5_LDS),a
        ret
p5_lp0: push af                 ; (P5J_LP0) a phrase's load starts: the timebase, its time so far 0 (AF, BC, DE kept)
        call P5J_TMR
        ld (P5_TP),hl
        xor a
        ld (P5_LPH),a
        ld (P5_LPH+1),a
        ld (P5_LPH+2),a
        pop af
        ret
p5_ldt: push bc                 ; (P5J_LDT) a bank's bytes sent: their time into the phrase's (BC, DE, HL kept)
        push de
        push hl
        call p5_lpa
        pop hl
        pop de
        pop bc
        ret
p5_lpa: call P5J_TMR            ; P5_LPH + the timebase - P5_TP (16 bits: a bank's 6,080 bytes take far under 256 ms),
        ld de,(P5_TP)           ; P5_TP the timebase
        ld (P5_TP),hl
        or a
        sbc hl,de
        ex de,hl
        ld hl,(P5_LPH)
        add hl,de
        ld (P5_LPH),hl
        ret nc
        ld hl,P5_LPH+2
        inc (hl)
        ret
p5_lp1: push de                 ; (P5J_LP1) the phrase sent, DE its bytes: its time, the sum, the longest, those over
        call p5_lpa             ; 200 ms (51,138 counts: U5), the bytes, the largest phrase's
        pop de
        ld hl,(P5_LBY)
        add hl,de
        ld (P5_LBY),hl
        jr nc,q5hp1
        ld hl,P5_LBY+2
        inc (hl)
q5hp1:  ld hl,(P5_LMB)
        or a
        sbc hl,de
        jr nc,q5hp2
        ld (P5_LMB),de
q5hp2:  ld hl,P5_LDN
        inc (hl)
        ld hl,P5_LPH            ; the sum
        ld de,P5_LSUM
        ld b,3
        or a
q5hp3:  ld a,(de)
        adc a,(hl)
        ld (de),a
        inc hl
        inc de
        djnz q5hp3
        ld hl,P5_LMAX           ; the longest: P5_LMAX - P5_LPH borrows
        ld de,P5_LPH
        ld b,3
        or a
q5hp4:  ld a,(de)
        ld c,a
        ld a,(hl)
        sbc a,c
        inc hl
        inc de
        djnz q5hp4
        jr nc,q5hp5
        ld hl,P5_LPH
        ld de,P5_LMAX
        ld bc,3
        ldir
q5hp5:  ld a,(P5_LPH+2)         ; over 200 ms?
        or a
        jr nz,q5hp6
        ld hl,(P5_LPH)
        ld de,0C7C2h
        or a
        sbc hl,de
        ret c
q5hp6:  ld hl,P5_LOV
        inc (hl)
        ret nz
        dec (hl)
        ret

; --- arithmetic --------------------------------------------------------------------------------------------------------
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
p5_dv32:                        ; (p5v_n, 4 bytes) = (p5v_n) / BC (1-7FFFh), HL the remainder (A lost)
        ld hl,0
        ld a,32
q5d5:   push af
        ld a,(p5v_n)            ; the number x 2, its top bit into HL
        add a,a
        ld (p5v_n),a
        ld a,(p5v_n+1)
        adc a,a
        ld (p5v_n+1),a
        ld a,(p5v_n+2)
        adc a,a
        ld (p5v_n+2),a
        ld a,(p5v_n+3)
        adc a,a
        ld (p5v_n+3),a
        adc hl,hl
        or a
        sbc hl,bc
        jr nc,q5d6
        add hl,bc
        jr q5d7
q5d6:   ld a,(p5v_n)            ; it goes: the quotient's bit
        inc a
        ld (p5v_n),a
q5d7:   pop af
        dec a
        jr nz,q5d5
        ret
p5_mul:                         ; (p5v_n) = (p5v_n) x BC (32 bits kept; A, BC, DE, HL lost)
        ld hl,(p5v_n)
        ld (p5v_m),hl
        ld hl,(p5v_n+2)
        ld (p5v_m+2),hl
        ld hl,0
        ld (p5v_n),hl
        ld (p5v_n+2),hl
        ld a,16
q5u9:   push af
        ld hl,p5v_n             ; the product x 2
        sla (hl)
        inc hl
        rl (hl)
        inc hl
        rl (hl)
        inc hl
        rl (hl)
        sla c                   ; BC's top bit: the multiplicand added
        rl b
        jr nc,q5ua
        push bc
        ld hl,p5v_m
        ld de,p5v_n
        ld b,4
        or a
q5ub:   ld a,(de)
        adc a,(hl)
        ld (de),a
        inc hl
        inc de
        djnz q5ub
        pop bc
q5ua:   pop af
        dec a
        jr nz,q5u9
        ret
p5_crc:                         ; (N10) p5v_crc = the CRC-16 (CCITT: x^16 + x^12 + x^5 + 1, from FFFFh) of the program's
        ld hl,P5J               ; bytes, P5J to p5_iend (tools/v9k/pr5b/p5bid.py computes it from the ROM). (D3) The
        ld bc,p5_iend-P5J       ; interrupts are off: S#0's F every 128 bytes (a Z80's 0.7 s, 11 ms a poll)
        ld de,0FFFFh
q5cr1:  ld a,(hl)
        call p5_crc1
        inc hl
        dec bc
        ld a,c
        and 07Fh
        call z,p5_fpl
        ld a,b
        or c
        jr nz,q5cr1
        ld (p5v_crc),de
        ret
p5_crc1:                        ; DE = the CRC with byte A (BC, HL kept)
        xor d                   ; t = the CRC's high byte ^ the byte; x = t ^ (t >> 4)
        ld d,a
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        xor d
        ld d,a
        push bc
        rrca                    ; x rotated right 3: x >> 3 in bits 4-0, (x << 5) & FFh in bits 7-5
        rrca
        rrca
        ld c,a
        and 1Fh
        xor e
        ld b,a                  ; the low byte ^ (x >> 3)
        ld a,c
        and 0E0h
        xor d
        ld e,a                  ; the new low byte: ((x << 5) & FFh) ^ x
        ld a,d
        rlca
        rlca
        rlca
        rlca
        and 0F0h
        xor b
        ld d,a                  ; the new high byte: the old low byte ^ (x >> 3) ^ ((x << 4) & FFh)
        pop bc
        ret
