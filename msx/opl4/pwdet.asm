; msx/opl4/pwdet.asm (PW1, 2026-12-10): the OPL4's start-up made robust against a chip that a power-on leaves uncleared or
; not yet working (docs/V9990_PLAN.md, PW1). In FAR16 (msx/far16.asm includes it; its jump table's j_pwd16, j_pww16), run
; at A000h with the sound's bank 3Fh at 8000h. The detection's first steps go through that bank's own routines (msx/equ.inc
; pw_fw to pw_fm: msx/opl4/player.asm fw1, wv_r, oi_rdy, oi_ms, oi_set, oi_fm); the reset's work and the proof write through
; this bank's (pwf_w, msx/opl4/okiload.asm okl_wr: BUSY polled first, the datasheet's waits after, as OR2's), shorter.
; - x_pw_det (msx/opl4/player.asm opl_init, every snd_init, the interrupts off): attempts. Each is test ROM 36's detection
;   (op_s1: C4h reading FFh, nothing there; 105h = 03h; oi_rdy; the ID, wave register 2 bits 7-5 = 001), then the proof
;   (pwd_prf, oi_tst's method: the timers' flags reset and read 0, timer 1 started, its overflow read, C0h, the flags and
;   the IRQ reset again; the interrupts off from the timer's start). Each attempt starts with op_fix 0 (it polls). A
;   failed attempt (C4h FFh, oi_rdy's deadline passed, a wrong ID, the proof
;   failed) does the reset's work by hand (pwd_clr) and waits 10 ms. The bound: PW_NB attempts at the first opl_init
;   after a power-on or a reset (pw_boot 0: about 1 s with a chip that answers), PW_N3 at any later one, PW_N3 at most
;   whenever every op_s1 read gave FFh (about 20 ms more than test ROM 36 without an OPL4). Then test ROM 36's outcomes
;   from the last attempt: the ID right, an OPL4 (opl_on 2) even without the proof, the watch armed then; a wrong ID,
;   oi_o3 (an OPL3 by its timer at C4h); C4h FFh, oi_c0.
; - x_pw_tick (msx/opl4/player.asm opl_tick, every VBL while pw_wt is nonzero): the watch of an OPL4 kept without its
;   proof. Every PW_WT VBLs (about 1 s) the reset's work by hand without 105h (pwd_cw: a chip that plays meanwhile
;   keeps its NEW and NEW2; the interrupts as the tick has them: on; nothing else writes the OPL4 meanwhile) and the
;   proof (the interrupts off from the timer's start to its stop). When it passes (the
;   chip working at last): op_fix 0 (a deadline passed meanwhile forgotten), the start-up's registers again (oi_set
;   without its 12 ms wait, F8h as the phrases want it, oi_fm), no load (the next snd_init finds no signature and loads),
;   and the tune playing from its start (its request into mus_q, as a tune's start writes its instruments), unless a
;   request is pending (a tune, the fade, the stop) or a fade is under way. Until the phrases load, the voices take
;   v1.0.0's path on the SCC (opl_on below 6: msx/opl4/oki.asm ok_cmd's pq_c1).
; - The black box (test builds, V9_TESTID nonzero): msx/ram.inc pw_bk, pw_sec; msx/v9k/v9hud.asm hud_pw shows it.
; - (MN1) The V9990 edition's test builds: the OPL4 monitor on the turbo R's own screen (msx/opl4/pwmon.asm): x_pw_tick
;   runs every opl_tick there (mn_tick first, the watch only when armed), x_pw_det's end writes its INIT line.
;   (m2rel) The edition's release too calls x_pw_tick every opl_tick (the sound bank's room): it returns while pw_wt is 0.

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
PW_TT:   equ 60                 ; the proof's deadline: 60 counts of the system timer (235 us; timer 1 overflows within 160 us)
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
        ld (op_fix),a           ; (each attempt polls: op_fix after it is its own deadlines')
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
        call pwd_prf            ; the proof: C = C0h when timer 1's overflow was read after its flags read 0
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
        if V9K * V9_TESTID
        jp mn_init              ; (MN1) the monitor's INIT line (msx/opl4/pwmon.asm); A = C
        else
        ld a,c
        ret
        endif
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
        if V9K * V9_TESTID
        jp mn_init              ; (MN1) the monitor's INIT line (msx/opl4/pwmon.asm); A = C
        else
        ld a,c
        ret
        endif

pwd_cw:                         ; (the main thread's review) the watch's: pwd_clr without 105h, so that a chip that plays
        xor a                   ; while its proof fails (no timer seen) keeps its NEW and NEW2 (no click, no note lost each
        ld (op_fix),a           ; second); the other writes put values a working chip already holds. A, DE lost
        jr pwd_c1
pwd_clr:                        ; the reset's work by hand (/IC's, p. 35), op_fix 0 first so that its accesses poll: 105h =
        xor a                   ; 00h then 03h (NEW and NEW2 set again from 0), the timers stopped and masked, their flags and
        ld (op_fix),a           ; the IRQ reset (04h = 60h, then 80h), the FM's test register 01h = 0 in both arrays, the wave
        ld de,0500h             ; part's test registers 00h-01h = 0 (p. 17). A, DE lost
        call pwf_w2
        ld e,03h
        call pwf_w2
pwd_c1: ld de,0460h
        call pwf_w0
        ld e,80h
        call pwf_w0
        ld de,0100h
        call pwf_w0
        call pwf_w2
        ld de,0000h
        call okl_wr
        inc d
        jp okl_wr

pwf_w2: ld a,2                  ; bank 1's register D = E (C4h + 2)
        jr pwf_w
pwf_w0: xor a                   ; bank 0's register D = E: BUSY polled before the select and the data (okl_bz, op_fix), the
pwf_w:  push bc                 ; datasheet's waits after them (okl_dl). A lost
        add a,0C4h
        ld c,a
        call okl_bz
        out (c),d
        call okl_dl
        call okl_bz
        inc c
        out (c),e
        pop bc
        jp okl_dl

pwd_prf:                        ; the proof (oi_tst's method): C = C0h when the timers' flags read 0 after their reset and timer
        ld c,0                  ; 1 (02h = FFh, started by 04h = 21h with timer 2 masked) is then read overflowed (bits 7-5
        in a,(0C4h)             ; C0h: IRQ, FT1) within PW_TT counts of the system timer; else 0 (FFh at C4h, flags that do
        inc a                   ; not clear, no overflow). The interrupts off from the timer's start to the end, where the
        ret z                   ; timers are stopped and masked and their flags and the IRQ reset (no timer runs before:
        ld de,0460h             ; the IRQ cannot rise). A, B, DE lost
        call pwf_w0
        ld e,80h
        call pwf_w0
pwp_s1: in a,(0C4h)             ; (the flags after the reset: 0)
        and 0E0h
        ret nz
        ld de,02FFh
        call pwf_w0
        ld a,i
        push af
        di
        ld de,0421h
        call pwf_w0
        in a,(0E6h)
        ld b,a
pwp_t:
pwp_s2: in a,(0C4h)             ; (the checks' faults: the overflow never read, here)
        and 0E0h
        cp 0C0h
        jr z,pwp_ok
        in a,(0E6h)
        sub b
        cp PW_TT
        jr c,pwp_t
        jr pwp_r
pwp_ok: ld c,a
pwp_r:  ld de,0460h
        call pwf_w0
        ld e,80h
        call pwf_w0
        pop af
        ret po
        ei
        ret

x_pw_tick:                      ; (opl_tick, pw_wt nonzero; MN1, m2rel: every opl_tick in the V9990 edition) the watch
        if V9K * V9_TESTID
        call mn_tick            ; (MN1) the monitor (msx/opl4/pwmon.asm), then the watch only when armed
        endif
        if V9K                  ; (m2rel) every opl_tick in the V9990 edition's release too (msx/opl4/player.asm: the
        ld a,(pw_wt)            ;   sound bank's room): the watch only when armed
        or a
        ret z
        endif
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
        call pwd_cw
        call pwd_prf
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
        ld de,0F800h+OPL_MIX    ; (LV1) OPL_MIX
        call nc,okl_wr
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
