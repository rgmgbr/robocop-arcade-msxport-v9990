; msx/probe5/p5_main.asm: ROBOCOP V9990 PROBE 5's program (PR5), run from page 0's RAM (msx/probe5/p5.asm copies it to
; P5J). The jump table first (msx/equ.inc P5J: the hooks in msx/opl4/*.asm call its entries), the variables (P5V), the
; start (the machine: its BIOS version, CPU and speed, VDP, a V9990, 50 or 60 Hz; the screens; the interrupt routine at
; 0038h, IM 1; the timebase), then the run (p5_run: PR6's start-up variants in p5_mtab, PR5's one, p5_seq):
; 1. the start-up as test ROM 36's (snd_init: opl_init, oi_ram, x_ok_load; then pcm_front, as msx/far3.asm x_front) timed,
;    with its hooks' figures;
; 2. the music in three parts, each tune asked for as the game asks for it: the attract's (5, the arcade's $31, as
;    msx/far3.asm fr_cycle), the ED-209 fight's (the playing tune faded, MQ_FADE, then 2, $38, 128 VBLs later: the 64 ticks
;    of msx/ed209.asm), the attract's again; 15 s each, then the title's voice $46 ("ROBOCOP") as the game starts it (sfx)
;    and 3 s more; after each part the wave part's registers 2, F8h and F9h read back;
; 3. the phrases in the wave RAM read back against the ROM's bytes, the signature; the voice $46 and the punch $3F five
;    times each, (A) as test ROM 36 starts them (sfx, msx/opl4/oki.asm ok_cmd at the VBL), (B) the manual's way (pp. 29-31:
;    LD polled clear after the tone's write, a deadline of 1 ms, before TL and the key on);
; 4. the street tune (1, $33) with the punch each second (B) at F8h 36h (FM -18 dB, test ROM 36's), 24h (-12 dB) and 1Bh
;    (-9 dB, the reset's; the manual, p. 21: 0, -3, ..., -18 dB, off);
; 5. 5 s with every slot keyed off and the game's mix, 5 s with F8h = F9h = 3Fh (the mix muted);
; then a summary for a photo. Without an OPL4 (opl_on: msx/opl4/player.asm) steps 2-5 say so and are skipped; without wave
; RAM steps 3 and 4. The sound runs at the MSX VDP's VBL (p5_isr: pcm_vbl_go and snd_isr, as the front's fisr_rom).
; Every wait has a deadline: a VBL's 25 ms of the timebase (counted as missed), each status poll its own.

        jp p5_main              ; P5J_GO
        jp p5_t6s               ; P5J_T6: the soft timer (a turbo R: "in a,(0E6h) / ret" written over it)
        jp p5_t7s               ; P5J_T7 (a turbo R: "in a,(0E7h) / ret")
        jp p5_tmrs              ; P5J_TMR (a turbo R: p5_tmrr)
        ret                     ; P5J_BBF: (PR6) the black box's entries, none in PR5 (msx/equ.inc P5BB 0)
        dw 0
        ret                     ; P5J_BBW
        dw 0
        ret                     ; P5J_BBR
        dw 0
        if $-P5J-21
        error "msx/probe5/p5_main.asm: the jump table is not msx/equ.inc's P5J"
        endif

P5_VP0:  equ 060h              ; the V9990's VRAM data
P5_VP1:  equ 061h              ; its palette data
P5_VP3:  equ 063h              ; its register data
P5_VP4:  equ 064h              ; its register select
P5_VP6:  equ 066h              ; its interrupt flags
P5_VP7:  equ 067h              ; its system control (bit 1: the soft reset)
P5_VPF:  equ 06Fh
P5_IOD:  equ 8                 ; (probe 4's IOD) about 5 us on the R800 between the detection's accesses
P5_WVA:  equ 07Eh              ; the OPL4's wave part: register select
P5_WVD:  equ 07Fh              ;   data
P5_FMS:  equ 0C4h              ; its status: bit 0 BUSY, bit 1 LD
OKL_MAGP: equ 00F8h            ; msx/opl4/okiload.asm OKL_MAG: the signature at 2000F8h
P5_PSZ:  equ 2048              ; a Z80's readback: the first 2 KiB of each phrase (the whole on a turbo R)

p5v_vbl: equ P5V+0             ; word: the VBLs (p5_isr)
p5v_mis: equ P5V+2             ; word: VBL waits past their 25 ms
p5v_cur: equ P5V+4             ; word: the text's cursor
p5v_hz:  equ P5V+6             ; 50 or 60 (the BIOS's R#9)
p5v_st:  equ P5V+7             ; 3: C4h read before snd_init
p5v_sta: equ P5V+10            ; C4h after it
p5v_t0:  equ P5V+11            ; word: the timebase at snd_init's call
p5v_t3:  equ P5V+13            ; word: at its return
p5v_on:  equ P5V+15            ; opl_on after snd_init
p5v_lat: equ P5V+16            ; OKL_LAT (OPLR+125), op_fix (+126), op_lvl (+127) after it
p5v_fix: equ P5V+17
p5v_lvl: equ P5V+18
p5v_id:  equ P5V+19            ; the wave part's register 2 (its ID in bits 7-5)
p5v_hk:  equ P5V+20            ; 7: P5H+4 to P5H+10 after snd_init (the start-up's waits and deadlines)
p5v_sig: equ P5V+27            ; 4: the signature read back
p5v_rbn: equ P5V+31            ; the phrases read back
p5v_rbb: equ P5V+32            ; word: their bytes unlike the ROM's
p5v_rbp: equ P5V+34            ; the phrases with such bytes
p5v_mv0: equ P5V+35            ; word: p5v_vbl at the tune's request
p5v_mf0: equ P5V+37            ; word: P5_FW then
p5v_mt0: equ P5V+39            ; word: P5_TK then
p5v_frs: equ P5V+41            ; word: VBLs from the request to the first FM write (FFFFh: none)
p5v_mst: equ P5V+43            ; the tunes started (op_on's rises)
p5v_mon: equ P5V+44            ; op_on last seen
p5v_as:  equ P5V+45            ; (A) starts seen (P5_LDA written)
p5v_ald: equ P5V+46            ; (A) starts with LD set right after the tone
p5v_bn:  equ P5V+47            ; (B) starts
p5v_bl:  equ P5V+48            ; (B) LD's time, counts: the last, the longest
p5v_bm:  equ P5V+49
p5v_bto: equ P5V+50            ; (B) LD's deadline reached
p5v_wto: equ P5V+51            ; the probe's own BUSY deadlines reached
p5v_e:   equ P5V+52            ; p5_okb's phrase
p5v_cnt: equ P5V+53            ; a loop's count
p5v_grp: equ P5V+54            ; step 3's group (0-3), step 4's level (0-2)
p5v_bk:  equ P5V+55            ; the readback's bank
p5v_sp:  equ P5V+56            ; word: spurious interrupts (no VDP flag)
p5v_lin: equ P5V+58            ; word: line interrupts (FH)
p5v_snd: equ P5V+60            ; 1: the sound runs at the VBL
p5v_v99: equ P5V+61            ; 1: a V9990 found
p5v_v9on: equ P5V+62           ; 1: the V9990 set up, the text shown there too
p5v_vdp: equ P5V+63            ; the MSX VDP's ID (S#1 bits 5-1: 0 the V9938, 2 the V9958)
p5v_cal: equ P5V+64            ; word: the calibration's turns (250 T on a Z80) in hz / 5 VBLs (0: no VBL)
p5v_mok: equ P5V+66            ; 1: the machine's rows known
p5v_prt: equ P5V+67            ; step 2's part (0-2)
p5v_pt:  equ P5V+68            ; 3 x 8: each part's ticks, FM writes, first write (words), op_on, the voice's status
p5v_mix: equ P5V+92            ; 3 x 3: the wave part's registers 2, F8h and F9h after each part
p5v_v9a: equ P5V+101           ; the V9990's detection: its two bytes read back
p5v_v9b: equ P5V+102
p5v_ra:  equ P5V+103           ; 3: the readback's next phrase in the wave RAM
p5v_rbl: equ P5V+106           ; word: the readback's bytes a phrase at most (0: all)
p5v_dvn: equ P5V+108           ; p5_dv24's turns
p5v_row: equ P5V+109           ; p5_show's row
p5v_wend: equ P5V+110          ; word: p5_wv's VBL count to reach
p5v_wn:  equ P5V+112           ; word: its turns left
p5v_end: equ P5V+114
        if p5v_end > P5_TXB
        error "msx/probe5/p5_main.asm: the variables reach P5_TXB"
        endif

p5_mtab: dw p5_seq              ; (PR6) the start-up's variants: 0 test ROM 36's start-up, then steps 2-5, the summary
P5_MTN:  equ ($-p5_mtab)/2

; --- the start -------------------------------------------------------------------------------------------------------
p5_main:
        di                      ; (the loader's: interrupts off, page 0 this RAM, the stack at STK_TOP)
        ld a,(P5_VER)           ; page 0's RAM up to the program zeroed (the hooks' figures, P5H), the version kept
        push af
        ld hl,0
        ld de,1
        ld bc,P5J-1
        ld (hl),0
        ldir
        ld hl,P5_RAM            ; the variables
        ld de,P5_RAM+1
        ld bc,255
        ld (hl),0
        ldir
        pop af
        ld (P5_VER),a
        ld hl,0EEDh             ; the soft timer's step till the calibration: 3.58 MHz's (p5_cal)
        ld (P5_SIN),hl
        cp 3
        jr c,q5m1
        ld a,1                  ; a turbo R: its system timer (E6h, E7h) is the timebase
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
q5m1:   ld a,0C3h               ; IM 1: 0038h jumps to p5_isr; the NMI's 0066h returns
        ld (0038h),a
        ld hl,p5_isr
        ld (0039h),hl
        ld hl,045EDh
        ld (0066h),hl
        im 1
        ld a,(RG9SAV)           ; (page 3: the BIOS's R#9) bit 1: a PAL VDP, its VBL at 50 Hz
        and 2
        ld a,60
        jr z,q5m2
        ld a,50
q5m2:   ld (p5v_hz),a
        ld hl,P5_SHB            ; nothing shown yet (FFh is never text)
        ld de,P5_SHB+1
        ld bc,32*26-1
        ld (hl),0FFh
        ldir
        call p5_vdpid           ; the MSX VDP's ID
        call p5_v9det           ; a V9990: its interrupts off at once (it is set up after the 2 s, p5_v99)
        call p5_v58             ; the MSX VDP: SCREEN 5 (212 lines), white on dark blue, its VBL's interrupt
        call p5_cls
        ld de,0100h
        ld hl,t5_st0
        call p5_ats
        call p5_show
        ei
        call p5_cal             ; the soft timer's step and the Z80's speed, from the VBL
        ld a,1
        ld (p5v_mok),a
        call p5_mach
        call p5_show
        ld a,2                  ; 2 s, as test ROM 36's boot before its start-up (the V9990's wait, test ROM 28's)
        call p5_ws
        ld a,(p5v_v99)
        or a
        call nz,p5_v99          ; the V9990 set up, the text there too
p5_run:                         ; the run: PR6's start-up variants (P5_VAR, msx/equ.inc; p5_mtab), PR5's one
        ld a,(P5_VAR)
        cp P5_MTN
        jr c,q5r1
        xor a
q5r1:   ld hl,p5_mtab
        call p5_pick
        jp (hl)

p5_seq:
; step 1: the start-up
        call p5_cls
        ld de,0100h
        ld hl,t5_st1
        call p5_ats
        ld de,0500h
        ld hl,t5_st1b
        call p5_ats
        call p5_show
        di
        in a,(P5_FMS)           ; the status before anything (FFh: nothing drives C4h)
        ld (p5v_st),a
        in a,(P5_FMS)
        ld (p5v_st+1),a
        in a,(P5_FMS)
        ld (p5v_st+2),a
        call P5J_TMR
        ld (p5v_t0),hl
        ld a,SND_BANK           ; test ROM 36's start-up, as msx/far3.asm x_front calls it (bank 3Fh at 8000h:
        call map8               ; msx/sound.asm x_snd_init: opl_init, oi_ram, x_ok_load)
        call snd_init
        di
        call P5J_TMR
        ld (p5v_t3),hl
        in a,(P5_FMS)
        ld (p5v_sta),a
        ld a,(opl_on)
        ld (p5v_on),a
        ld hl,OPLR+125          ; OKL_LAT, op_fix, op_lvl before any tick
        ld de,p5v_lat
        ld bc,3
        ldir
        ld hl,P5H+4             ; the start-up's waits and deadlines
        ld de,p5v_hk
        ld bc,7
        ldir
        call pcm_front          ; (x_front's next call: the effects there)
        di
        ld a,2                  ; (bank 2 at 8000h again: the sound maps its own at the VBL)
        call map8
        call p5_isopl
        jr nz,q5s1
        ld a,2                  ; the wave part's register 2: its ID
        call p5_wrr
        ld (p5v_id),a
q5s1:   ld a,1                  ; the sound at the VBL from now on, as the front's
        ld (isr_own),a
        ld (p5v_snd),a
        ei
        ld d,4
        call p5_res1            ; rows 4-10
        call p5_show
        ld a,2
        call p5_ws
        call p5_isopl
        jp nz,p5_noopl

; step 2: the music, three parts
        call p5_cls
        ld de,0100h
        ld hl,t5_st2h
        call p5_ats
        ld de,0500h
        ld hl,t5_st2a
        call p5_ats
        ld de,0600h
        ld hl,t5_st2b
        call p5_ats
        xor a
q5s2:   ld (p5v_prt),a
        call p5_part
        ld a,(p5v_prt)
        inc a
        cp 3
        jr c,q5s2
        ld a,MQ_STOP
        ld (mus_q),a
        ld a,2
        call p5_ws

; step 3: the phrases
        call p5_cls
        ld de,0100h
        ld hl,t5_st3h
        call p5_ats
        ld de,0500h
        ld hl,t5_chk
        call p5_ats
        call p5_show
        call p5_rb              ; the wave RAM read back (the interrupts off meanwhile)
        ld d,5
        call p5_rbl             ; rows 5-6
        call p5_show
        ld a,(p5v_on)
        cp 6
        jp c,p5_nowv
        ld de,0800h
        ld hl,t5_st3b
        call p5_ats
        ld de,0900h
        ld hl,t5_st3c
        call p5_ats
        ld de,0A00h
        ld hl,t5_st3d
        call p5_ats
        ld de,0B00h
        ld hl,t5_st3e
        call p5_ats
        call p5_show
        ld a,2
        call p5_ws
        xor a
q5s3:   ld (p5v_grp),a
        call p5_grp
        ld a,(p5v_grp)
        inc a
        cp 4
        jr c,q5s3
        ld a,2
        call p5_ws

; step 4: the balance
        call p5_cls
        ld de,0100h
        ld hl,t5_st4h
        call p5_ats
        ld de,0500h
        ld hl,t5_st4b
        call p5_ats
        ld de,0600h
        ld hl,t5_st4c
        call p5_ats
        ld de,0700h
        ld hl,t5_st4d
        call p5_ats
        ld de,0900h
        ld hl,t5_lva
        call p5_ats
        ld de,0A00h
        ld hl,t5_lvb
        call p5_ats
        ld de,0B00h
        ld hl,t5_lvc
        call p5_ats
        call p5_show
        ld a,1                  ; the street tune ($33, stage 1's)
        ld (mus_q),a
        xor a
q5s4:   ld (p5v_grp),a
        ld hl,p5_lvt
        add a,l
        ld l,a
        jr nc,q5s4a
        inc h
q5s4a:  ld e,(hl)               ; F8h: this level's
        ld d,0F8h
        di
        call p5_ww
        ei
        ld de,0D00h
        ld hl,t5_now
        call p5_ats
        ld a,(p5v_grp)
        add a,'A'
        call p5_ch
        call p5_show
        ld a,12
        ld (p5v_cnt),a
q5s4p:  ld a,1                  ; the punch ($3F), the manual's way, each second
        call p5_okb
        ld a,1
        call p5_ws
        ld hl,p5v_cnt
        dec (hl)
        jr nz,q5s4p
        ld a,(p5v_grp)
        inc a
        cp 3
        jr c,q5s4
        ld a,MQ_STOP
        ld (mus_q),a
        ld de,0F836h            ; the game's mix again
        di
        call p5_ww
        ei
        ld a,1
        call p5_ws

; step 5: the silence
p5_s5:
        call p5_cls
        ld de,0100h
        ld hl,t5_st5h
        call p5_ats
        ld de,0500h
        ld hl,t5_st5b
        call p5_ats
        ld de,0700h
        ld hl,t5_st5c
        call p5_ats
        ld de,0800h
        ld hl,t5_st5d
        call p5_ats
        ld a,MQ_STOP
        ld (mus_q),a
        ld a,1
        call p5_ws
        di
        ld de,05000h+0FFh       ; every wave slot: TL 7Fh with level direct, then the key off
q5s5a:  call p5_ww
        inc d
        ld a,d
        cp 068h
        jr c,q5s5a
        ld e,0
q5s5b:  call p5_ww
        inc d
        ld a,d
        cp 080h
        jr c,q5s5b
        ld de,0F836h            ; the game's mix (msx/opl4/okiload.asm)
        call p5_ww
        ld de,0F900h
        call p5_ww
        ei
        ld de,0A00h
        ld hl,t5_now1
        call p5_ats
        call p5_show
        ld a,5
        call p5_ws
        di
        ld de,0F83Fh            ; the mix muted: FM and wave part off
        call p5_ww
        ld de,0F93Fh
        call p5_ww
        ei
        ld de,0A00h
        ld hl,t5_now2
        call p5_ats
        call p5_show
        ld a,5
        call p5_ws
        di
        ld de,0F836h
        call p5_ww
        ld de,0F900h
        call p5_ww
        ei
        jr p5_sum

p5_noopl:                       ; no OPL4: steps 2-5 skipped
        ld de,0C00h
        ld hl,t5_noopl
        call p5_ats
        ld de,0D00h
        ld hl,t5_skip
        call p5_ats
        call p5_show
        ld a,5
        call p5_ws
        jr p5_sum
p5_nowv:                        ; an OPL4 without wave RAM: steps 3-4 skipped
        ld de,0800h
        ld hl,t5_nowv
        call p5_ats
        call p5_show
        ld a,5
        call p5_ws
        jp p5_s5

; --- the summary (26 rows) -------------------------------------------------------------------------------------------
p5_sum:
        call p5_cls
        ld de,0100h
        ld hl,t5_sum
        call p5_ats
        ld d,4
        call p5_res1            ; rows 4-10
        ld d,11
        call p5_rbl             ; rows 11-12
        call p5_isopl
        jr nz,q5u2
        xor a                   ; rows 13-15: step 2's parts, row 16 their registers
        ld d,13
q5u1:   push af
        push de
        call p5_prow
        pop de
        pop af
        inc d
        inc a
        cp 3
        jr c,q5u1
        ld d,16
        call p5_mixr
q5u2:   ld d,17
        call p5_alin
        ld d,18
        call p5_blin
        ld de,1300h
        ld hl,t5_vbl
        call p5_ats
        ld hl,(p5v_vbl)
        call p5_dec
        ld hl,t5_mis
        call p5_str
        ld hl,(p5v_mis)
        call p5_dec
        ld hl,t5_spu
        call p5_str
        ld hl,(p5v_sp)
        call p5_dec
        ld hl,t5_lin
        call p5_str
        ld hl,(p5v_lin)
        call p5_dec
        ld de,1400h
        ld hl,t5_end
        call p5_ats
        ld a,(P5_BZM)
        call p5_us
        ld hl,t5_fix
        call p5_str
        ld a,(OPLR+126)         ; (op_fix)
        call p5_d8
        ld hl,t5_pwt
        call p5_str
        ld a,(p5v_wto)
        call p5_d8
        ld de,1500h
        ld hl,t5_ans2
        call p5_ats
        ld de,1600h
        ld hl,t5_ans3
        call p5_ats
        ld de,1700h
        ld hl,t5_ans4
        call p5_ats
        ld de,1800h
        ld hl,t5_ans5
        call p5_ats
        ld de,1900h
        ld hl,t5_done
        call p5_ats
        ld hl,(p5v_cal)
        call p5_dec
        call p5_show
        ei
p5_halt:
        jr p5_halt              ; (the summary stays; the interrupts run the silent sound)

; --- step 2's part p5v_prt (0-2) ---------------------------------------------------------------------------------------
p5_part:
        ld de,0800h
        ld hl,t5_part
        call p5_ats
        ld a,(p5v_prt)
        inc a
        call p5_d8
        ld hl,t5_of3
        call p5_str
        ld a,(p5v_prt)
        ld hl,p5_ptt
        call p5_pick
        ld de,0900h
        call p5_ats
        ld de,1000h             ; (the voice's row)
        call p5_row
        call p5_show
        ld a,(p5v_prt)
        cp 1
        ld a,5                  ; parts 1 and 3: the attract's tune ($31), as msx/far3.asm fr_cycle asks for it
        jr nz,q5pa
        ld a,MQ_FADE            ; part 2: the ED-209 fight's (msx/ed209.asm): the playing tune faded, then 2 ($38)
        ld (mus_q),a            ; after its 64 ticks (128 VBLs)
        ld hl,128
        call p5_wath
        ld a,2
q5pa:   push af
        ld hl,(p5v_vbl)         ; the counters at the request
        ld (p5v_mv0),hl
        ld hl,(P5_FW)
        ld (p5v_mf0),hl
        ld hl,(P5_TK)
        ld (p5v_mt0),hl
        ld hl,0FFFFh
        ld (p5v_frs),hl
        pop af
        ld (mus_q),a
        ld a,15
        call p5_wat
        ld de,1000h
        ld hl,t5_voice
        call p5_ats
        call p5_show
        ld a,0FFh               ; the voice as the game starts it (A: sfx, ok_cmd at the VBL)
        ld (P5_LDA),a
        ld a,046h
        call sfx
        ld a,3
        call p5_wat
        ld a,(p5v_prt)          ; the part's figures
        call p5_pix
        ld hl,(P5_TK)
        ld de,(p5v_mt0)
        or a
        sbc hl,de
        ld (ix+0),l
        ld (ix+1),h
        ld hl,(P5_FW)
        ld de,(p5v_mf0)
        or a
        sbc hl,de
        ld (ix+2),l
        ld (ix+3),h
        ld hl,(p5v_frs)
        ld (ix+4),l
        ld (ix+5),h
        ld a,(OPLR+117)         ; op_on: a tune playing
        ld (ix+6),a
        ld a,(P5_LDA)           ; the status ok_cmd read right after the voice's tone write (FFh: not started)
        ld (ix+7),a
        ld a,(p5v_prt)          ; the wave part's registers 2, F8h and F9h read back (the start-up's mix kept?)
        ld l,a
        add a,a
        add a,l
        ld hl,p5v_mix
        add a,l
        ld l,a
        jr nc,q5pb
        inc h
q5pb:   di
        ld a,2
        call p5_wrr
        ld (hl),a
        inc hl
        ld a,0F8h
        call p5_wrr
        ld (hl),a
        inc hl
        ld a,0F9h
        call p5_wrr
        ld (hl),a
        ei
        ld a,(p5v_prt)          ; the part's line (rows 17-19), the registers (row 20)
        ld e,a
        add a,17
        ld d,a
        ld a,e
        call p5_prow
        ld d,20
        call p5_mixr
        jp p5_show
p5_pix:                         ; IX = part A's 8 bytes (DE kept)
        add a,a
        add a,a
        add a,a
        ld ix,p5v_pt
        push de
        ld e,a
        ld d,0
        add ix,de
        pop de
        ret
p5_wat:                         ; A seconds of VBLs, the music watched, its rows every 10
        call p5_hzx
p5_wath:                        ; HL VBLs (by p5_isr's count, as p5_wv)
        call p5_wset
        xor a
        ld (p5v_cnt),a
q5wa:   call p5_w1
        call p5_s2w
        ld hl,p5v_cnt
        inc (hl)
        ld a,(hl)
        cp 10
        jr c,q5wb
        ld (hl),0
        call p5_s2v
q5wb:   call p5_wtst
        jr nz,q5wa
        ret
p5_s2w:                         ; (each VBL) the first FM write since the request, op_on's rises
        ld hl,(p5v_frs)
        ld a,h
        and l
        inc a
        jr nz,q5w2
        ld hl,(P5_FW)
        ld de,(p5v_mf0)
        or a
        sbc hl,de
        jr z,q5w2
        ld hl,(p5v_vbl)
        ld de,(p5v_mv0)
        or a
        sbc hl,de
        ld (p5v_frs),hl
q5w2:   ld a,(OPLR+117)         ; op_on's rises: the tunes started
        ld hl,p5v_mon
        cp (hl)
        ret z
        ld (hl),a
        or a
        ret z
        ld hl,p5v_mst
        inc (hl)
        ret
p5_s2v:                         ; the live rows 11-14
        ld de,0B00h
        ld hl,t5_time
        call p5_ats
        ld hl,(p5v_vbl)
        ld de,(p5v_mv0)
        or a
        sbc hl,de
        ld a,(p5v_hz)           ; HL / hz: the seconds
        ld e,a
        ld d,0
        ld bc,0
q5v1:   or a
        sbc hl,de
        jr c,q5v2
        inc bc
        jr q5v1
q5v2:   ld h,b
        ld l,c
        call p5_dec
        ld hl,t5_s
        call p5_str
        ld de,0C00h
        ld hl,t5_tick
        call p5_ats
        ld hl,(P5_TK)
        ld de,(p5v_mt0)
        or a
        sbc hl,de
        call p5_dec
        ld hl,t5_fw
        call p5_str
        ld hl,(P5_FW)
        ld de,(p5v_mf0)
        or a
        sbc hl,de
        call p5_dec
        ld de,0D00h
        ld hl,t5_tune
        call p5_ats
        ld a,(OPLR+118)
        call p5_d8
        ld hl,t5_play
        call p5_str
        ld a,(OPLR+117)
        call p5_d8
        ld hl,t5_tst
        call p5_str
        ld a,(p5v_mst)
        call p5_d8
        ld d,0Eh
        call p5_frst
        jp p5_show

; --- step 3: a group of five (p5v_grp 0-3) -----------------------------------------------------------------------------
p5_grp:
        ld a,(p5v_grp)
        ld hl,p5_gtt
        call p5_pick
        ld de,0D00h
        call p5_ats
        ld a,1
        ld (p5v_cnt),a
q5g1:   ld de,0F00h
        ld hl,t5_now
        call p5_ats
        ld a,(p5v_cnt)
        call p5_d8
        ld hl,t5_of5
        call p5_str
        call p5_show
        ld a,(p5v_grp)
        ld c,046h               ; groups 0-1 the voice $46, 2-3 the punch $3F
        cp 2
        jr c,q5g2
        ld c,03Fh
q5g2:   rrca                    ; odd: (B)
        jr c,q5g3
        ld a,0FFh               ; (A): through sfx, ok_cmd at the next VBL
        ld (P5_LDA),a
        ld a,c
        call sfx
        jr q5g4
q5g3:   ld a,c
        sub 03Eh
        call p5_okb
q5g4:   ld a,(p5v_grp)          ; 2 s for the voice, 1 s for the punch
        cp 2
        ld a,2
        jr c,q5g5
        dec a
q5g5:   call p5_ws
        ld a,(p5v_grp)
        rrca
        jr c,q5g6
        ld a,(P5_LDA)           ; (A): the status ok_cmd read after the tone
        cp 0FFh
        jr z,q5g6
        ld hl,p5v_as
        inc (hl)
        and 2
        jr z,q5g6
        ld hl,p5v_ald
        inc (hl)
q5g6:   ld hl,p5v_cnt
        inc (hl)
        ld a,(hl)
        cp 6
        jr c,q5g1
        ld d,11h
        call p5_alin
        ld d,12h
        call p5_blin
        call p5_show
        ld a,2
        jp p5_ws

; --- the rows ----------------------------------------------------------------------------------------------------------
p5_res1:                        ; step 1's lines from row D (7 rows)
        push de
        ld e,0
        call p5_row
        call p5_isopl
        ld hl,t5_opl4
        jr z,q5a1
        ld hl,t5_nopl4
q5a1:   call p5_str
        ld hl,t5_on
        call p5_str
        ld a,(p5v_on)
        call p5_h2
        call p5_isopl
        jr nz,q5a2
        ld hl,t5_id
        call p5_str
        ld a,(p5v_id)
        call p5_h2
q5a2:   pop de
        inc d
        push de
        call p5_row
        ld hl,t5_ram
        call p5_str
        ld a,(p5v_on)           ; opl_on's bits 6-2: the wave RAM in 128 KiB blocks
        rrca
        rrca
        and 1Fh
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        call p5_dec
        ld hl,t5_lat
        call p5_str
        ld a,(p5v_lat)
        call p5_d8
        pop de
        inc d
        push de
        call p5_row
        ld hl,t5_c4h
        call p5_str
        ld hl,p5v_st
        ld b,3
q5a3:   ld a,(hl)
        call p5_h2
        call p5_sp
        inc hl
        djnz q5a3
        ld hl,t5_aft
        call p5_str
        ld a,(p5v_sta)
        call p5_h2
        ld hl,t5_fix
        call p5_str
        ld a,(p5v_fix)
        call p5_d8
        pop de
        inc d
        push de
        call p5_row
        ld hl,t5_init
        call p5_str
        ld a,(P5_TRT)           ; (a Z80: the load runs with the interrupts off, no timebase for it: not shown)
        or a
        jr z,q5a6
        ld a,(P5_LDN)           ; snd_init's time: before the load + the phrases' + after it (each under 256 ms),
        or a                    ; else at once
        jr nz,q5a4
        ld hl,(p5v_t3)
        ld de,(p5v_t0)
        or a
        sbc hl,de
        ld l,h
        ld h,0
        jr q5a5
q5a4:   ld hl,(P5_TG)
        ld de,(p5v_t0)
        or a
        sbc hl,de
        ld e,h
        ld d,0
        ld hl,(p5v_t3)
        ld bc,(P5_TE)
        or a
        sbc hl,bc
        ld l,h
        ld h,0
        add hl,de
        ld de,(P5_LSUM+1)       ; (bits 23-8: ms)
        add hl,de
q5a5:   call p5_dec
        ld hl,t5_load
        call p5_str
        ld hl,(P5_LSUM+1)
        call p5_dec
        ld hl,t5_ms
        call p5_str
        jr q5a7
q5a6:   ld hl,t5_nomt
        call p5_str
q5a7:   pop de
        inc d
        push de
        call p5_row
        ld hl,t5_ldd
        call p5_str
        ld a,(P5_LDN)
        call p5_d8
        ld a,(P5_TRT)
        or a
        jr z,q5a8
        ld hl,t5_lng
        call p5_str
        ld a,(P5_LMAX+1)
        call p5_d8
        ld hl,t5_ms
        call p5_str
q5a8:   pop de
        inc d
        push de
        call p5_row
        ld hl,t5_wait
        call p5_str
        ld a,(p5v_hk)           ; (P5_BZM)
        call p5_us
        ld hl,t5_rdy
        call p5_str
        ld a,(p5v_hk+2)         ; (P5_RDY)
        call p5_us
        ld hl,t5_wv
        call p5_str
        ld a,(p5v_hk+5)         ; (P5_WVM)
        call p5_us
        pop de
        inc d
        call p5_row
        ld hl,t5_ddl
        call p5_str
        ld a,(p5v_hk+1)         ; (P5_FXF)
        call p5_d8
        ld hl,t5_rdy
        call p5_str
        ld a,(p5v_hk+3)         ; (P5_FXR)
        call p5_d8
        ld hl,t5_wv
        call p5_str
        ld a,(p5v_hk+6)         ; (P5_FXW)
        jp p5_d8

p5_rbl:                         ; the readback's lines at rows D, D+1
        push de
        ld e,0
        call p5_row
        ld hl,t5_sig
        call p5_str
        ld hl,p5v_sig
        ld b,4
q5b1:   ld a,(hl)
        call p5_h2
        call p5_sp
        inc hl
        djnz q5b1
        pop de
        inc d
        call p5_row
        ld hl,t5_rbn
        call p5_str
        ld a,(p5v_rbn)
        call p5_d8
        ld hl,t5_rbb
        call p5_str
        ld hl,(p5v_rbb)
        call p5_dec
        ld hl,t5_rbp
        call p5_str
        ld a,(p5v_rbp)
        call p5_d8
        ld a,(p5v_rbl+1)        ; (a Z80's: each phrase's first 2 KiB)
        or a
        ret z
        ld hl,t5_rbk
        jp p5_str

p5_frst:                        ; row D: the first FM write after the tune's request
        ld e,0
        call p5_row
        ld hl,(p5v_frs)
        ld a,h
        and l
        inc a
        ld hl,t5_nofw
        jp z,p5_str
        ld hl,t5_frs
        call p5_str
        ld hl,(p5v_frs)
        call p5_dec
        ld hl,t5_vb
        jp p5_str
p5_alin:                        ; row D: (A)'s starts with LD set right after the tone
        ld e,0
        call p5_row
        ld hl,t5_ald
        call p5_str
        ld a,(p5v_ald)
        call p5_d8
        ld hl,t5_of
        call p5_str
        ld a,(p5v_as)
        jp p5_d8
p5_blin:                        ; row D: (B)'s LD times
        ld e,0
        call p5_row
        ld hl,t5_bld
        call p5_str
        ld a,(p5v_bl)
        call p5_us
        ld hl,t5_max
        call p5_str
        ld a,(p5v_bm)
        call p5_us
        ld hl,t5_late
        call p5_str
        ld a,(p5v_bto)
        jp p5_d8
p5_prow:                        ; row D: step 2's part A: P1 T<ticks> W<FM writes> F<first write, VBLs> P<op_on> V<voice>
        push af
        ld e,0
        call p5_row
        ld a,'P'
        call p5_ch
        pop af
        push af
        inc a
        call p5_d8
        pop af
        call p5_pix
        ld hl,t5_tk
        call p5_str
        ld l,(ix+0)
        ld h,(ix+1)
        call p5_dec
        ld hl,t5_fw2
        call p5_str
        ld l,(ix+2)
        ld h,(ix+3)
        call p5_dec
        ld hl,t5_at
        call p5_str
        ld l,(ix+4)
        ld h,(ix+5)
        ld a,h
        and l
        inc a
        jr nz,q5p1
        ld a,'-'
        call p5_ch
        jr q5p2
q5p1:   call p5_dec
q5p2:   ld hl,t5_on2
        call p5_str
        ld a,(ix+6)
        call p5_d8
        ld hl,t5_v
        call p5_str
        ld a,(ix+7)
        jp p5_h2
p5_mixr:                        ; row D: the registers 2, F8h, F9h after each part
        ld e,0
        call p5_row
        ld hl,t5_mix
        call p5_str
        ld hl,p5v_mix
        ld b,3
q5x1:   call p5_sp
        ld a,(hl)
        call p5_h2
        inc hl
        ld a,'.'
        call p5_ch
        ld a,(hl)
        call p5_h2
        inc hl
        ld a,'.'
        call p5_ch
        ld a,(hl)
        call p5_h2
        inc hl
        djnz q5x1
        ret
p5_mach:                        ; rows 2-3: the machine (its BIOS's version, the CPU and its speed, the VBL's rate; the
        ld a,(p5v_mok)          ; VDP, a V9990)
        or a
        ret z
        ld de,0200h
        call p5_row
        ld a,(P5_VER)
        cp 4
        jr c,q5k1
        ld a,4
q5k1:   ld hl,p5_vtt
        call p5_pick
        call p5_str
        call p5_sp
        ld a,(cpu_r8)
        or a
        jr z,q5k2
        ld hl,t5_r800
        call p5_str
        jr q5k4
q5k2:   ld hl,t5_z80
        call p5_str
        ld hl,(p5v_cal)
        ld a,h
        or l
        jr nz,q5k3
        ld hl,t5_novb
        call p5_str
        jr q5k4
q5k3:   ld de,4                 ; (n + 4) / 8: hundredths of a MHz (n turns of 250 T in 0.2 s)
        add hl,de
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        call p5_d10             ; the hundredths' digit
        ld c,a
        call p5_d10             ; the tenths'
        ld b,a
        call p5_dec
        ld a,'.'
        call p5_ch
        ld a,b
        add a,'0'
        call p5_ch
        ld a,c
        add a,'0'
        call p5_ch
        ld hl,t5_mhz
        call p5_str
q5k4:   call p5_sp
        ld a,(p5v_hz)
        call p5_d8
        ld hl,t5_hz
        call p5_str
        ld de,0300h
        call p5_row
        ld hl,t5_vdp
        call p5_str
        ld a,(p5v_vdp)
        ld hl,t5_9938
        or a
        jr z,q5k5
        ld hl,t5_9958
        cp 2
        jr z,q5k5
        ld hl,t5_vdpq
        call p5_str
        ld a,(p5v_vdp)
        call p5_h2
        jr q5k6
q5k5:   call p5_str
q5k6:   ld hl,t5_v99y
        ld a,(p5v_v99)
        or a
        jr nz,q5k7
        ld hl,t5_v99n
q5k7:   jp p5_str

p5_lvt:  db 036h,024h,01Bh      ; step 4's F8h: A test ROM 36's (-18 dB), B -12 dB, C the reset's (-9 dB)
p5_gtt:  dw t5_g1,t5_g2,t5_g3,t5_g4
p5_ptt:  dw t5_pt1,t5_pt2,t5_pt3
p5_vtt:  dw t5_ver0,t5_ver1,t5_ver2,t5_ver3,t5_ver4

t5_title: db "ROBOCOP V9990 PROBE 5  (OPL4)",0
t5_st0:  db "STARTING, 2 SECONDS...",0
t5_ver0: db "MSX",0
t5_ver1: db "MSX2",0
t5_ver2: db "MSX2+",0
t5_ver3: db "TURBO R",0
t5_ver4: db "MSX ?",0
t5_r800: db "R800",0
t5_z80:  db "Z80 ",0
t5_novb: db "? (NO VBL)",0
t5_mhz:  db " MHZ",0
t5_hz:   db " HZ",0
t5_vdp:  db "VDP ",0
t5_9938: db "V9938",0
t5_9958: db "V9958",0
t5_vdpq: db "ID ",0
t5_v99y: db "  V9990 YES",0
t5_v99n: db "  V9990 NO",0
t5_st1:  db "STEP 1 OF 5: THE START-UP",0
t5_st1b: db "SILENT. READING THE OPL4...",0
t5_opl4: db "OPL4 YES ",0
t5_nopl4: db "NO OPL4  ",0
t5_on:   db " OPL_ON ",0
t5_id:   db "  ID ",0
t5_ram:  db "WAVE RAM ",0
t5_lat:  db " KB  LATCH ",0
t5_c4h:  db "C4H ",0
t5_aft:  db "NOW ",0
t5_fix:  db " FIX ",0
t5_init: db "SND_INIT ",0
t5_load: db " MS  LOAD ",0
t5_ms:   db " MS",0
t5_nomt: db "- (Z80: NOT TIMED)",0
t5_ldd:  db "LOADED ",0
t5_lng:  db ", LONGEST ",0
t5_wait: db "WAIT US FM ",0
t5_rdy:  db " RDY ",0
t5_wv:   db " WV ",0
t5_ddl:  db "DEADLINE FM ",0
t5_st2h: db "STEP 2 OF 5: THE MUSIC",0
t5_st2a: db "THREE PARTS, A VOICE AFTER EACH",0
t5_st2b: db "WHICH PARTS HAD MUSIC? A VOICE?",0
t5_part: db "NOW: PART ",0
t5_of3:  db " OF 3",0
t5_pt1:  db "THE ATTRACT'S TUNE, 15 S",0
t5_pt2:  db "THE ED-209 FIGHT'S TUNE, 15 S",0
t5_pt3:  db "THE ATTRACT'S TUNE AGAIN, 15 S",0
t5_voice: db "THE VOICE: ROBOCOP",0
t5_time: db "TIME ",0
t5_s:    db " S",0
t5_tick: db "TICKS ",0
t5_fw:   db "  FM WRITES ",0
t5_tune: db "TUNE ",0
t5_play: db "  PLAYING ",0
t5_tst:  db "  STARTED ",0
t5_frs:  db "FIRST FM WRITE AFTER ",0
t5_vb:   db " VBL",0
t5_nofw: db "NO FM WRITE YET",0
t5_tk:   db " T",0
t5_fw2:  db " W",0
t5_at:   db " F",0
t5_on2:  db " P",0
t5_v:    db " V",0
t5_mix:  db "MIX",0
t5_st3h: db "STEP 3 OF 5: THE PHRASES",0
t5_chk:  db "CHECKING THE OPL4 MEMORY...",0
t5_sig:  db "SIGNATURE ",0
t5_rbn:  db "CHECKED ",0
t5_rbb:  db ", BAD ",0
t5_rbp:  db " IN ",0
t5_rbk:  db " (2K)",0
t5_st3b: db "COUNT WHAT YOU HEAR IN EACH",0
t5_st3c: db "GROUP OF FIVE.",0
t5_st3d: db "A: AS TEST ROM 36",0
t5_st3e: db "B: THE MANUAL WAY (LD WAIT)",0
t5_g1:   db "GROUP 1: VOICE ROBOCOP, A",0
t5_g2:   db "GROUP 2: VOICE ROBOCOP, B",0
t5_g3:   db "GROUP 3: PUNCH, A",0
t5_g4:   db "GROUP 4: PUNCH, B",0
t5_now:  db "NOW: ",0
t5_of5:  db " OF 5",0
t5_ald:  db "A: LD SET AT KEY ON ",0
t5_of:   db " OF ",0
t5_bld:  db "B: LD ",0
t5_max:  db " US, MAX ",0
t5_late: db ", LATE ",0
t5_st4h: db "STEP 4 OF 5: THE BALANCE",0
t5_st4b: db "THE STREET TUNE, A PUNCH EACH",0
t5_st4c: db "SECOND (THE MANUAL WAY).",0
t5_st4d: db "WHICH LEVEL SOUNDS RIGHT?",0
t5_lva:  db "A: MUSIC -18 DB (TEST ROM 36)",0
t5_lvb:  db "B: MUSIC -12 DB",0
t5_lvc:  db "C: MUSIC -9 DB (OPL4 DEFAULT)",0
t5_st5h: db "STEP 5 OF 5: THE SILENCE",0
t5_st5b: db "LISTEN FOR A HISS OR NOISE:",0
t5_st5c: db "1: ALL OFF, THE GAME MIX",0
t5_st5d: db "2: ALL OFF, THE OPL4 MUTED",0
t5_now1: db "NOW: 1 (5 S)",0
t5_now2: db "NOW: 2 (5 S)",0
t5_noopl: db "NO OPL4 FOUND.",0
t5_skip: db "STEPS 2-5 SKIPPED.",0
t5_nowv: db "NO WAVE RAM: STEPS 3-4 SKIPPED",0
t5_sum:  db "SUMMARY: PLEASE PHOTOGRAPH IT.",0
t5_vbl:  db "VBL ",0
t5_mis:  db " MISS ",0
t5_spu:  db " SP ",0
t5_lin:  db " LN ",0
t5_end:  db "END: FM WAIT ",0
t5_pwt:  db " P5 ",0
t5_ans2: db "2: MUSIC IN PARTS 1,2,3? VOICE?",0
t5_ans3: db "3: HOW MANY IN GROUPS 1-4?",0
t5_ans4: db "4: WHICH LEVEL, A, B OR C?",0
t5_ans5: db "5: A HISS IN 1, IN 2, IN BOTH?",0
t5_done: db "DONE.  CAL ",0
