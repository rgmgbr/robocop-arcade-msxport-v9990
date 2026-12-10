; msx/opl4/pwdet.asm (PW1, 2026-12-10): the OPL4's start-up made robust against a chip that a power-on leaves uncleared or
; not yet working (docs/V9990_PLAN.md, PW1). In FAR16 (msx/far16.asm includes it; its jump table's j_pwd16, j_pww16), run
; at A000h with the sound's bank 3Fh at 8000h: every OPL4 access goes through that bank's own routines (msx/equ.inc pw_fw
; to pw_fm: msx/opl4/player.asm fw1, wv_r, wv_w, oi_rdy, oi_tst, oi_ms, oi_set, oi_fm), so OR2's polls and waits stay.
; - x_pw_det (msx/opl4/player.asm opl_init, every snd_init, the interrupts off): attempts. Each is test ROM 36's detection
;   (op_s1: C4h reading FFh, nothing there; 105h = 03h; oi_rdy; the ID, wave register 2 bits 7-5 = 001), then the proof
;   (oi_tst: the timers' flags reset and read 0, timer 1 started, its overflow read, C0h, the flags and the IRQ reset again,
;   all before the interrupts come back). A failed attempt (C4h FFh, oi_rdy's deadline passed, a wrong ID, the proof
;   failed) does the reset's work by hand (pwd_clr) and waits 10 ms. The bound: PW_NB attempts at the first opl_init
;   after a power-on or a reset (pw_boot 0: about 1 s with a chip that answers), PW_N3 at any later one, PW_N3 at most
;   whenever every op_s1 read gave FFh (about 20 ms more than test ROM 36 without an OPL4). Then test ROM 36's outcomes
;   from the last attempt: the ID right, an OPL4 (opl_on 2) even without the proof, the watch armed then; a wrong ID,
;   oi_o3 (an OPL3 by its timer at C4h); C4h FFh, oi_c0.
; - x_pw_tick (msx/opl4/player.asm opl_tick, every VBL while pw_wt is nonzero): the watch of an OPL4 kept without its
;   proof. Every PW_WT VBLs (about 1 s) the reset's work by hand and the proof, the interrupts off. When it passes (the
;   chip working at last): op_fix 0 (a deadline passed meanwhile forgotten), the start-up's registers again (oi_set
;   without its 12 ms wait, F8h as the phrases want it, oi_fm), no load (the next snd_init finds no signature and loads),
;   and the tune playing from its start (its request into mus_q, as a tune's start writes its instruments), unless a
;   request is pending (a tune, the fade, the stop) or a fade is under way. Until the phrases load, the voices take
;   v1.0.0's path on the SCC (opl_on below 6: msx/opl4/oki.asm ok_cmd's pq_c1).
; - The black box (test builds, V9_TESTID nonzero): msx/ram.inc pw_bk, pw_sec; msx/v9k/v9hud.asm hud_pw shows it.

PD_N:    equ OPLR               ; x_pw_det's scratch in the player's state (snd_init zeroed it; oi_ram's later): the
PD_MAX:  equ OPLR+1             ;   attempts, their bound,
PD_ANS:  equ OPLR+2             ;   nonzero once op_s1 read anything but FFh,
PD_K:    equ OPLR+3             ;   the first failure's kind (PW_K...),
PD_R:    equ OPLR+4             ;   the last attempt's: bit 0 its ID right, bit 1 C4h read FFh
PW_NB:   equ 90                 ; the boot's attempts at most: about 11 ms each with a chip that answers (1 s)
PW_N3:   equ 3
PW_WT:   equ 60                 ; the watch's VBLs a run (1 s at 60 Hz, 1.2 s at 50 Hz)
PW_KFF:  equ 1                  ; the failures (msx/ram.inc pw_bk bits 2-0): C4h read FFh,
PW_KRDY: equ 2                  ;   BUSY and LD past oi_rdy's deadline (op_fix set),
PW_KID:  equ 3                  ;   a wrong ID,
PW_KPRF: equ 4                  ;   the proof failed (no overflow read)
pw_on:   equ OPLR+117           ; msx/opl4/player.asm's op_on (a tune playing),
pw_tune: equ OPLR+118           ;   op_tune (its number: its request is 1 more),
pw_fdt:  equ OPLR+124           ;   op_fdt (VBLs to the fade's next step, 0: none); op_fix: msx/opl4/okiload.asm's

x_pw_det:
        xor a
        ld (pw_wt),a            ; the watch off (armed at the end for an OPL4 kept without its proof)
        ld (pw_rd),a
        ld a,(pw_boot)
        or a
        ld a,PW_N3
        jr nz,pwd0
        ld a,PW_NB
pwd0:   ld (PD_MAX),a
pwd_at:
        ld hl,PD_N
        inc (hl)
        xor a
        ld (PD_R),a
op_s1:  in a,(0C4h)             ; (OR2) C4h reading FFh: nothing drives C4h-C7h (the reference game's test), neither an
        inc a                   ; OPL4 nor an OPL3 there (tools/opl4/oplforce.py: the first status read)
        jr nz,pwd1
        ld a,2
        ld (PD_R),a
        ld a,PW_KFF
        jr pwd_f
pwd1:   ld (PD_ANS),a
        ld de,0503h             ; 105h = 03h (NEW, NEW2) first, as the reference game (BUSY reads 0 before NEW2: p. 12)
        ld a,2
        call pw_fw
        call pw_rdy             ; BUSY and LD clear, then the ID (p. 13); a deadline passed sets op_fix
        ld a,2                  ; the wave part's ID: register 2, bits 7-5 = 001
        call pw_wr
        if LAB == 55            ; (PR5b, D2) the byte read (msx/equ.inc P5_IDR, P5_IDF)
        call P5J_IDH
        endif
pwd_id: and 0E0h                ; (the checks' faults: a wrong ID here)
        cp 20h
        ld a,PW_KID
        jr nz,pwd_f
        ld hl,PD_R
        inc (hl)
        ld a,(op_fix)
        or a
        ld a,PW_KRDY
        jr nz,pwd_f
        call pw_tst             ; the proof: C = C0h when timer 1's overflow was read after its flags read 0
pwd_pf: ld a,c                  ; (the checks' faults: a failed proof here)
        cp 0C0h
        ld a,PW_KPRF
        jr nz,pwd_f
        ld c,2                  ; an OPL4, working
        jr pwd_e
pwd_f:                          ; A = the failure's kind: the first kept
        ld hl,PD_K
        ld c,a
        ld a,(hl)
        or a
        jr nz,pwd2
        ld (hl),c
pwd2:   ld a,(PD_MAX)
        ld c,a
        ld a,(PD_ANS)           ; every op_s1 read FFh so far: PW_N3 at most
        or a
        jr nz,pwd3
        ld c,PW_N3
pwd3:   ld a,(PD_N)
        cp c
        jr nc,pwd_o             ; the bound reached
        call pwd_clr
        ld b,10                 ; 9-10 ms
        call pw_ms
        jr pwd_at
pwd_o:                          ; test ROM 36's outcomes, from the last attempt
        ld a,(PD_R)
        ld c,2
        rrca
        jr c,pwd_u              ; the ID right: an OPL4 kept without its proof (opl_on 2), watched
        ld c,0
        rrca
        jr c,pwd_e              ; C4h FFh: oi_c0
        inc c                   ; a wrong ID: oi_o3
        jr pwd_e
pwd_u:  ld a,PW_WT
        ld (pw_wt),a
pwd_e:                          ; C = the outcome: pw_boot and the black box, then A = C
        ld hl,pw_boot
        ld a,(hl)
        or a
        jr nz,pwd_l
        ld a,(PD_N)
        ld (hl),a               ; (the boot's attempts: nonzero from now on)
        if V9_TESTID
        ld a,(PD_K)
        ld b,a
        ld a,c
        cp 2
        jr nz,pwd4              ; no OPL4: bit 3
        set 7,b                 ; an OPL4,
        ld a,(pw_wt)
        or a
        jr z,pwd5               ;   its proof passed
pwd4:   set 3,b
pwd5:   ld a,b
        ld (pw_bk),a
        endif
        ld a,c
        ret
pwd_l:                          ; a later opl_init
        if V9_TESTID
        ld a,c
        cp 2
        jr nz,pwd_x
        ld hl,pw_bk
        bit 7,(hl)
        jr nz,pwd6
        set 4,(hl)              ; the boot found no OPL4: found at a later snd_init
        jr pwd_x
pwd6:   ld a,(pw_wt)
        or a
        jr nz,pwd_x             ; unproven again
        bit 3,(hl)
        jr z,pwd_x              ; the boot's proof passed: nothing new
        set 6,(hl)              ; the boot's OPL4 unproven, its proof passed now: working (pw_sec)
pwd_x:
        endif
        ld a,c
        ret

pwd_clr:                        ; the reset's work by hand (/IC's, p. 35): 105h = 00h then 03h (NEW and NEW2 set again from
        ld de,0500h             ; 0), the timers stopped and masked, their flags and the IRQ reset (04h = 60h, then 80h),
        ld a,2                  ; the FM's test register 01h = 0 in both arrays, the wave part's test registers 00h-01h = 0
        call pw_fw              ; (p. 17), then op_fix 0 so that the next accesses poll again. A, B, C, HL lost
        ld e,03h
        ld a,2
        call pw_fw
        ld de,0460h
        xor a
        call pw_fw
        ld e,80h
        xor a
        call pw_fw
        ld de,0100h
        xor a
        call pw_fw
        ld a,2
        call pw_fw
        ld de,0000h
        call pw_ww
        inc d
        call pw_ww
        xor a
        ld (op_fix),a
        ret

x_pw_tick:                      ; (opl_tick, pw_wt nonzero) the watch
        ld hl,pw_wt
        dec (hl)
        ret nz
        ld (hl),PW_WT
        if V9_TESTID
        ld hl,pw_bk             ; (the seconds till the chip works: the watch's runs)
        bit 6,(hl)
        jr nz,pwt0
        ld hl,pw_sec
        inc (hl)
        jr nz,pwt0
        dec (hl)
pwt0:
        endif
        ld a,i
        push af
        di
        call pwd_clr
        call pw_tst
        pop af
        jp po,pwt1
        ei
pwt1:
pwt_pf: ld a,c                  ; (the checks' faults: a failed proof here)
        cp 0C0h
        ret nz                  ; not working yet
        xor a                   ; working: the watch off, op_fix 0, the registers again without the 12 ms wait (pw_rd)
        ld (pw_wt),a
        ld (op_fix),a
        inc a
        ld (pw_rd),a
        call pw_set
        xor a
        ld (pw_rd),a
        ld a,(opl_on)           ; with the phrases in the wave RAM: the mix as x_ok_load sets it (the FM at -18 dB)
        cp 6
        ld de,0F836h
        call nc,pw_ww
        call pw_fm              ; the voices' level, psg_mix, the keys off
        ld a,(mus_q)            ; the tune playing from its start, as its request would, unless a request is pending or a
        or a                    ; fade is under way
        jr nz,pwt2
        ld a,(pw_on)
        or a
        jr z,pwt2
        ld a,(pw_fdt)
        or a
        jr nz,pwt2
        ld a,(pw_tune)
        inc a
        ld (mus_q),a
pwt2:
        if V9_TESTID
        ld hl,pw_bk
        set 6,(hl)
        endif
        ret
