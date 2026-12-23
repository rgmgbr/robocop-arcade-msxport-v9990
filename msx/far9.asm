; msx/far9.asm: the ninth far bank (FAR9_BANK: tools/mkrom.py's ninth --far), mapped at A000h while its code
; runs: the shooting bonus round, rounds 3 and 6 (steps F6 and F9; build/archive/night/spec_bonus_ending.md). restart
; (msx/game.asm) comes here in the front's mode 3, which msx/far2.asm fg_next asks after round 2's and round 5's clear
; texts (round 6 is round 3's code and data: the arcade's $12B2E reads no round byte); the round ends through fg_next
; again (the next round of round_table that the build holds). Its own interrupt routine (the
; front's, msx/far3.asm fisr_rom, with R#5 beside R#2), its own screen, its own copy of msx/rtext.asm's typing.
;
; The rules are the 68000's (REA and MAME's dasm; analysis/main_68k.sym), one step an arcade frame:
; - bonus_run $12B2E: the set-up (0: GET READY! 128 frames, GO! and tune $3A 56, the objects), the shooting (1:
;   TIME 30 to 0, a step every 72 frames, then TIME OVER) and the results (2: subs 0-9 of $13138);
; - bonus_crosshair $1381C: the crosshair by the stick (bt_stick x $300, a quarter while locked, within 16-240
;   and 40-208), the gun's 3-shot burst on a new attack press (6 steps of 4 ticks, live 1, 3, 5: sound $0F), the
;   lock box and its beep $0C every 4 ticks, the lock and the hit (bonus_lock_hit), the target under the
;   crosshair (bonus_target_at), their boxes from bonus_target_boxes (tools/msxbonus.py);
; - bonus_movers $1413C (the floor targets' three paths, the plates, the window figures, the burst with $23);
; - bonus_spawner $13C3A (the floor groups at bt_cnt0, the plates at bt_cnt1, the windows every 256 ticks),
;   while TIME > 1; the random byte from a 16-bit xorshift here, once a step;
; - the results: the percent (hits x 100 / presented, the live targets taken off first), 200 points a percent
;   (20,000 at 100 %), paid 100 a frame with $2B every second frame, at 100 % the maximum POWER +20, the refill
;   of percent x (max - energy) / 100, a point every 4 frames with $2B; the rating text 7, 8 or 9.
; The arcade's frames come at its 57.44 Hz: a step each time the VBLs' accumulator passes 256 (245 a VBL at
; 60 Hz, 294 at 50 Hz); a picture after the steps of a VBL. Deferred (the spec): the lock box's shrink (its final
; size), TARGET's and PERFECT SHOOTER!'s colour cycles (static).
;
; The picture (tools/msxbonus.py): pages 0 and 1 shown in turn, page 2 the clean screen (the copies' source),
; page 3 the atlas from line 768 (the gun, the glyphs, the targets' pictures; tools/msxbonus.py) and the sprite
; tables at 1E000h, unused: the sprites are off (R#8). Every target (the floor targets, the plates, the window
; figures, the burst: F6c the plates, F6d the others) drawn by the VDP from the atlas with all its colours, palette
; 15's while locked (tg_off, tg_draw); the gun (LMMM, TIMP), the crosshair's two lines and the lock box drawn by the
; VDP into the page being built, restored from page 2 two pictures later.
; digits drawn into each page as it is built (each page keeps what it holds: bn_dr).
        include "main_labels.inc"
        org FAR_AT
j_bn_entry:  jp x_bonus

; --- RAM (the map's RAM: no map in this mode; C400h-C8FFh, under PAL_RAM)
BN:        equ MAPRAM+0400h
SL:        equ 20               ; a slot: the arcade's object as the movers use it
S_F:       equ 0                ;   byte 0: 7 live, 6 facing, 5 hidden, 4 hit, 3 the burst's sound, 2 the plate leaves, 0 a step on
S_F1:      equ 1                ;   byte 1: 6 locked
S_XF:      equ 2                ;   x: fraction, word
S_X:       equ 3
S_YF:      equ 5
S_Y:       equ 6
S_FAM:     equ 8                ;   +$A
S_FR:      equ 9                ;   +$C
S_E:       equ 10               ;   +$E
S_10:      equ 11               ;   +$10 (word)
S_12:      equ 13               ;   +$12 (word)
S_14:      equ 15               ;   +$14
S_16:      equ 16               ;   +$16
S_22:      equ 17               ;   +$22 (word)
S_20:      equ 19               ;   +$20
bn_slot:   equ BN               ; 15 targets, then the gun (slot 15)
GUN:       equ BN+15*SL
BV:        equ BN+16*SL
bn_st:     equ BV+0             ; $FFB4C0
bn_sub:    equ BV+1             ; $FFB4C2
bn_k:      equ BV+2             ; $FFB4BE (word)
bn_t:      equ BV+4             ; $FFB4D0, TIME
bn_c4:     equ BV+5             ; $FFB4C4
bn_hold:   equ BV+6             ; $FFB4D6 (word)
bn_bd:     equ BV+8             ; $FFB4BD
bn_hit:    equ BV+9             ; $FFB4C8, $FFB4C9: HITS' digits
bn_nh:     equ BV+11            ; $FFB4CC (word)
bn_np:     equ BV+13            ; $FFB4CE (word)
bn_pb:     equ BV+15            ; $FFB284 (word)
bn_pc:     equ BV+17            ; $FFB4D2 (word: the percent in BCD, then the refill)
bn_pce:    equ BV+19            ; $FFB4EA (word)
bn_pts:    equ BV+21            ; $FFB4D4 (word)
bn_c0:     equ BV+23            ; $FFB4DA
bn_c1:     equ BV+24            ; $FFB4DC
bn_lk:     equ BV+25            ; $FFB4EE bit 0
bn_lt:     equ BV+26            ; $FFB4FE (word: the slot)
bn_lfc:    equ BV+28            ; $FFB4FC
bn_lsz:    equ BV+29            ; $FFB4FA
bn_cx:     equ BV+30            ; $FFB4F0: fraction, word
bn_cy:     equ BV+33            ; $FFB4F4
bn_bst:    equ BV+36            ; $FF9230
bn_btk:    equ BV+37            ; $FF922E
bn_en:     equ BV+38            ; $FFB242
bn_max:    equ BV+39            ; $FFB243
bn_rnd:    equ BV+40            ; word
bn_acc:    equ BV+42            ; word: the steps' accumulator (8.8)
bn_lv:     equ BV+44
bn_pg:     equ BV+45            ; the page shown
bn_txt:    equ BV+46            ; the texts asked (TX_*)
bn_end:    equ BV+47            ; 1: the round over ($FFB235)
bn_hon:    equ BV+48            ; HITS shown
bn_hit2:   equ BV+49            ; page 2's HITS (2)
bn_rate:   equ BV+51            ; the accumulator's step a VBL
bn_hide:   equ BV+53            ; the objects off (the states 0 and 2)
BN_R5:     equ BV+54            ; the ISR's R#5
bn_v0:     equ BV+55            ; the VBL count at the routine's start
BN_SETUP:  equ 50               ; VBLs for the pictures' load (the Z80: 28 plain; 72 since R6 unpacks them, the
                                ; Expert at 60 Hz, tools/zxpics.py's streams: 50 till R6, 80 in R6 and R6b; R6c: the
                                ; atlas a zero-run stream, the clear run beside the unpacking: 50 again)
PG:        equ 24               ; what a page holds
D_TXT:     equ 0
D_HIT:     equ 1                ; 2
D_T:       equ 3
D_SC:      equ 4                ; 4
D_EN:      equ 8
D_MX:      equ 9
D_PT:      equ 10               ; 2
D_PCT:     equ 12               ; 2
D_HY:      equ 14               ; the horizontal line's line (0FFh none)
D_VX:      equ 15
D_VON:     equ 16
D_GX:      equ 17               ; the gun's rectangle (D_GW 0: none)
D_GY:      equ 18
D_GW:      equ 19
D_GH:      equ 20
D_BX:      equ 21               ; the lock box (0FFh none)
D_BY:      equ 22
bn_dr:     equ BV+56            ; 2 x PG
bn_cmd:    equ BV+140           ; 15: a VDP command (BV+140 .. 154)
NT:        equ 15               ; the targets' slots (0-14)
        if V9K == 0             ; (the MSX2 edition's drawing's; the V9990's: msx/v9k/v9bonus.asm)
bn_dl:     equ BN+0200h         ; 161: while a picture is built, the dirty list (a count, then x0, x1, y0, y1 a
                                ; rectangle: 40 at most; 34 at most in use: the gun, the lines, the box, 2 x 15)
bn_pn:     equ BN+02A4h         ; 15 x 5: the targets now (picture, x, x's high, line, changed)
bn_prec:   equ BN+02F0h         ; 2 x 15 x 4: the targets drawn in each page (picture or 0FFh, x, x's high, line)
bn_r:      equ BN+0368h         ; 4: a rectangle (x0, x1, y0, y1)
bn_s:      equ BN+036Ch         ; 2: its picture's place in the atlas (x, line)
bn_rp:     equ BN+036Eh         ; 2
bn_pp:     equ BN+0370h         ; 2
bn_px:     equ BN+0372h
bn_pxh:    equ BN+0373h
bn_py:     equ BN+0374h
bn_pe:     equ BN+0375h
bn_pw:     equ BN+0376h
bn_ph:     equ BN+0377h
bn_pdy:    equ BN+0378h
bn_pz:     equ BN+0379h         ; 1: no target drawn in this page and none live (tg_draw returns at once)
        endif
TX_PLAYER: equ 1
TX_READY:  equ 2
TX_GO:     equ 4
TX_OVER:   equ 8
TX_TGT:    equ 16               ; TARGET nn% HIT, with its digits
TX_PTS:    equ 32               ; BONUS POINTS =, with the points
TX_PERF:   equ 64
TX_TGTH:   equ 128              ; the HUD's TARGET
TABB:      equ BN_TAB/8192      ; the tables' bank in the blob (the boxes, the pictures), read at 8000h (R6: 0, the
                                ; tables plain at the packed blob's start)
BOX_AT:    equ 08000h+BN_BOX-TABB*8192
PT_AT:     equ 08000h+BN_PT-TABB*8192     ; the targets' pictures (tools/msxbonus.py)
PAL_AT:    equ 08000h+BN_PAL-TABB*8192
ATL_Y:     equ 768              ; the atlas's first line
GL_Y:      equ ATL_Y+48         ; its glyphs'
GREEN2:    equ BN_GREEN*17

x_bonus:                        ; (restart, the front's mode 3: interrupts off, IM 1, the RAM cleared but st_carry)
        di                      ; (under B800h: snd_init maps bank 3Fh at 9000h, the MSX Pico+ rule)
        ld a,(st_carry+5)       ; (F13a) round 10: the ending (msx/far13.asm, its own bank)
        cp 10
        jr nz,xb0
        if V9K                  ; (ote) the V9990's: msx/v9k/v9end.asm end_in
        ld a,FAR56_BANK
        ld hl,FAR_AT+3
        else
        ld a,FAR13_BANK
        ld hl,nd_entry
        endif
        jp far_go
xb0:
        if V9K                  ; (bn2) the V9990 edition's set-up, texts and pictures: msx/v9k/v9bonus.asm; it goes on at
        jp b9_go                ; bn_loop
        else
        ld a,2                  ; (no command running before R#18 and R#23 are written: the Hotbit's rule)
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        ld b,a
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        rrc b
        jr c,xb0
        ld a,SND_BANK
        call map8
        call snd_init
        call pcm_front
        ld a,SPR_BANK
        call map8
        ld hl,bn_regs
xb1:
        ld a,(hl)
        cp 0FFh
        jr z,xb2
        out (VDP_CTRL),a
        inc hl
        ld a,(hl)
        out (VDP_CTRL),a
        inc hl
        jr xb1
xb2:
        ld a,(RG9SAV)
        or 080h                 ; 212 lines, the machine's own 50/60 Hz
        out (VDP_CTRL),a
        ld a,080h+9
        out (VDP_CTRL),a
        call pal_black
        ld a,1Fh                ; (the interrupt routine from now: the VBLs counted while the pictures load)
        ld (FR_R2),a
        ld a,0DFh
        ld (BN_R5),a
        call bisr_on
        ld a,(vbl_count)
        ld (bn_v0),a
        xor a                   ; pages 0-1 black (R6c: one clear of 512 lines, which the VDP runs while the
        ld (bn_clr),a           ; pictures unpack into pages 2 and 3 through port 98h; nothing meanwhile changes R#18
        ld (bn_nx),a            ; or R#23)
        ld c,a
        ld hl,512
        ld (bn_ny),hl
        ld de,0
        ld a,0C0h
        call vc_fill
        ld c,3                  ; page 2: the screen; page 3: the atlas (R6: blob BON's two ZX0 streams after its
        ld hl,zj_new            ; tables, tools/zxpics.py; R6b: msx/far15.asm's job 3, unpacked at once; R6c: the
        call bn_zj              ; atlas a zero-run stream, by OTIR)
        ld c,0
        ld hl,zj_need
        call bn_zj
        call bn_idle            ; (R6c: the clear done before the attribute tables, in page 0, are written)
        ld a,7                  ; both attribute tables empty
        ld hl,02E00h
        call vram_ati
        ld a,216
        out (VDP_DATA),a
        ld a,7
        ld hl,02A00h
        call vram_ati
        ld a,216
        out (VDP_DATA),a
xb4:                            ; (the intro from BN_SETUP VBLs after the routine's start on every machine: the
        ld a,(bn_v0)            ; round's length the same on the Z80 and the R800, tools/gate/gate.tcl GT_B)
        ld b,a
        ld a,(vbl_count)
        sub b
        cp BN_SETUP
        jr c,xb4
        ld bc,06201h            ; the display on (black), 16x16 sprites
        call wrreg
        ld a,0FFh               ; (a cheat build's F5: msx/far3.asm x_cheat_keys wants a map)
        ld (st_map),a
        ld hl,RTX_BONUS         ; the intro, typed on page 0's black
        call bn_type
        call bn_vbl             ; the range: pages 0 and 1 from page 2, the round's palette
        call pal_black
        ld hl,512
        ld de,0
        call vc_page
        ld hl,512
        ld de,256
        call vc_page
        call bn_idle
        call bn_init
        call pal_bonus
        endif
bn_loop:
        call bn_vbl
        ld a,(vbl_count)        ; the steps due: the VBLs since the last pass, each worth bn_rate/256
        ld hl,bn_lv
        ld b,(hl)
        ld (hl),a
        sub b
        ld b,a
        ld c,0                  ; C = the steps
bl1:
        ld hl,(bn_acc)
        ld a,(bn_rate)
        add a,l
        ld l,a
        jr nc,bl2
        inc c
bl2:
        ld a,(bn_rate)          ; (50 Hz: 1 + 38/256 a VBL)
        cp 245
        jr z,bl3
        inc c
bl3:
        ld (bn_acc),hl
        djnz bl1
        if V9K                  ; (bn2) a step a picture, so that each of the arcade's frames is shown: one that a late
        ld hl,b9_owe            ; picture leaves over comes with the next of our frames that has none
        ld a,(hl)
        add a,c
        ld (hl),a
        jr z,bn_loop
        dec (hl)
        ld c,1
        else
        ld a,c
        or a
        jr z,bn_loop
        endif
bl4:
        push bc
        call bn_step
        pop bc
        ld a,(flow)             ; (a cheat build's F5: the round at its end at once)
        or a
        jp nz,bn_next
        ld a,(bn_end)
        or a
        jr nz,bn_over
        dec c
        jr nz,bl4
        call bn_pic
        jr bn_loop

bn_over:                        ; ($FFB235: main_loop's rating, stage_text 7, 8 or 9 on black, then the next round)
        if V9K
        call b9_black           ; (bn2) the range gone, T black again (msx/v9k/v9bonus.asm)
        else
        call bn_vbl
        call pal_black
        ld a,0DFh               ; (no sprite: both sets' first entry ends the list)
        ld (BN_R5),a
        ld a,1Fh
        ld (FR_R2),a
        call bn_vbl
        ld de,0
        ld b,212
        xor a
        call vc_clr
        call bn_idle
        endif
        ld hl,(bn_pce)
        if V9K                  ; (bn2) the arcade's ($1A806): 100h or more its text 7 (Excellent!), 50h or more 8 (Not too
        ld de,RTX_BONUS+2       ; bad), else 9 (Too bad); the MSX2 edition takes 9 and 7 the other way round (its build is
        else                    ; left as released)
        ld de,RTX_BONUS+6
        endif
        ld a,h
        or a
        jr nz,bov1
        ld de,RTX_BONUS+4
        ld a,l
        cp 050h
        jr nc,bov1
        if V9K
        ld de,RTX_BONUS+6
        else
        ld de,RTX_BONUS+2
        endif
bov1:
        ex de,hl
        call bn_type
bn_next:                        ; the next round: msx/far2.asm fg_next (round 4 or 7; a map not in the build: the next one)
        if V9K
        call b9_off             ; (bn2) the range's work for the V9990's frames over (a cheat build's F5: amid the round)
        ld a,MQ_STOP            ; (the arcade's $01 at the rating's end: silence)
        ld (mus_q),a
        endif
        ld a,(bn_en)            ; (UX1b) the round's energy and maximum carried on (round_carry $3BF8: the gain
        ld (r_energy),a         ; of +20 at 100 % grows the POWER bar, msx/hud.asm hud_lay)
        ld a,(bn_max)
        ld (r_emax),a
        if V9K                  ; (bn2) this edition's game ends here yet: the record's name entry, then the front
        ld a,FAR34_BANK         ; (msx/v9k/v9bflow.asm fb_end)
        ld hl,fb_endx
        else
        ld a,FAR2_BANK
        ld hl,bn_fgnext         ; (msx/far2.asm's j_bn_fgnext)
        endif
        jp far_go

        if V9K == 0             ; (the V9990's: msx/v9k/v9bonus.asm)
bn_type:                        ; HL -> RTX_BONUS's word: its text typed on page 0 (msx/rtext.asm rt_type), its palette
        push hl
        call pal_text
        ld a,(sh_8)
        ld (rt_8000),a
        ld a,RTX_BANK
        call map8
        xor a
        ld (rt_base),a
        pop hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or h
        call nz,rt_type
        call rt_vbl
        call pal_black
        ld a,(rt_8000)
        call map8
        ld de,0                 ; page 0 black again
        ld b,212
        xor a
        call vc_clr
        call bn_idle
        ld a,BON_BANK+TABB
        jp map8
        endif

bn_init:                        ; the round's start (bonus_run's set-up: msx/far9.asm's state 0.0 does the rest)
        ld hl,BV                ; (the slots and the state: the RAM cleared by restart; again for a clean start)
        ld de,BN
        ld bc,BV-BN+104
        xor a
        call fill
        ld hl,st_carry          ; (the score, lives and round restart carried: fg_next carries them on)
        ld de,score
        ld bc,4
        ldir
        ld a,(st_carry+4)
        ld (lives),a
        ld a,(st_carry+5)
        ld (st_round),a
        ld a,(r_emax)           ; (UX1b) the energy and maximum carried ($3BF8, reloaded here by $9DDC/$9DE6
        or a                    ; from $FFB219/A; msx/far2.asm x_rs_clr keeps r_energy and r_emax); 0: a new
        jr nz,bni_e             ; game (a lab build starting here), both ENERGY
        ld a,ENERGY
        ld (r_emax),a
        ld (r_energy),a
bni_e:
        ld (bn_max),a
        ld a,(r_energy)
        ld (bn_en),a
        if (BV+104 > r_energy) & (r_emax+1 > BN)
        error "msx/far9.asm: bn_init's clear reaches r_energy or r_emax"
        endif
        ld a,(vbl_count)        ; (the random byte's seed)
        or 1
        ld l,a
        ld h,0ACh
        ld (bn_rnd),hl
        if V9K                  ; (the V9990 is always at 60 Hz)
        ld a,245
        else
        ld hl,bn_dr             ; nothing drawn: every value differs
        ld b,2*PG
bi1:
        ld (hl),0FFh
        inc hl
        djnz bi1
        ld ix,bn_dr
        call bi_pg
        ld ix,bn_dr+PG
        call bi_pg
        ld hl,bn_prec           ; no target drawn in either page
        ld b,2*NT
bi3:
        ld (hl),0FFh
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        djnz bi3
        ld a,0DFh               ; (the sprite set 0 shown with page 0 till the first picture)
        ld (BN_R5),a
        ld a,0FFh
        ld (bn_hit2),a
        ld a,(RG9SAV)           ; (the steps' rate: the arcade's 57.44 Hz from 60 or 50 VBLs a second)
        and 2
        ld a,245
        jr z,bi2
        ld a,38                 ; (294 - 256: a step a VBL more, bn_loop)
bi2:
        endif
        ld (bn_rate),a
        ld a,1
        ld (bn_hide),a
        ld (bn_hon),a
        ld a,(vbl_count)
        ld (bn_lv),a
        if V9K
        ret
        else
        ld a,BON_BANK+TABB
        jp map8
bi_pg:
        xor a
        ld (ix+D_TXT),a
        ld (ix+D_VON),a
        ld (ix+D_GW),a
        ret
        endif

fill:                           ; BC bytes of A from DE (HL spent)
        ld (de),a
        inc de
        dec bc
        ld h,a
        ld a,b
        or c
        ld a,h
        jr nz,fill
        ret

; ===================== the step (an arcade frame)
bn_step:
        if V9K                  ; (bn2) the steps' count: 1UP's blink and the cycles (msx/v9k/v9bonus.asm)
        ld hl,b9_stp
        inc (hl)
        call b9_tmp             ; the tune's speed
        endif
        call read_input         ; joy, joy_new: the arcade's $FF8DD0, $FF8DD1
        ld hl,(bn_rnd)          ; the random byte ($FF8008): xorshift (7, 9, 8)
        ld a,h
        rra
        ld a,l
        rra
        xor h
        ld h,a
        ld a,l
        rra
        ld a,h
        rra
        xor l
        ld l,a
        xor h
        ld h,a
        ld (bn_rnd),hl
bs_go:                          ; (tools/v9k/bn2/bnrun.tcl puts a MAME run's stick and random byte here)
        ld a,(bn_st)
        or a
        jp z,bs_0
        dec a
        jp z,bs_1
        jp bs_2

hold_go:                        ; $13738: A = the hold's frames on the first call; NZ while it runs
        ld hl,bn_bd
        bit 7,(hl)
        jr nz,hg1
        set 7,(hl)
        ld (bn_hold),a
        xor a
        ld (bn_hold+1),a
hg1:
        ld hl,(bn_hold)
        dec hl
        ld (bn_hold),hl
        ld a,h
        or l
        ret nz
        ld hl,bn_bd
        res 7,(hl)
        xor a
        ret
hold_w:                         ; the same with a word in HL
        ld a,(bn_bd)
        bit 7,a
        jr nz,hg1
        set 7,a
        ld (bn_bd),a
        ld (bn_hold),hl
        jr hg1

bs_0:                            ; the set-up
        ld a,(bn_sub)
        or a
        jr z,s00
        dec a
        jr z,s01
        xor a                   ; 0.2 ($12E14): the shooting next, TIME's 72; the crosshair at (128, 128), the gun
        ld (bn_sub),a           ; at (128, 208) idle
        inc a
        ld (bn_st),a
        ld a,72
        ld (bn_c4),a
        ld hl,128
        ld (bn_cx+1),hl
        ld (bn_cy+1),hl
        xor a
        ld (bn_cx),a
        ld (bn_cy),a
        ld (bn_hide),a
        ld ix,GUN
        ld (ix+S_F),80h
        ld (ix+S_FR),0
        ld a,(bn_txt)
        or TX_TGTH              ; (bonus_target_colours: TARGET from the first shooting frame)
        ld (bn_txt),a
        ret
s00:                            ; 0.0 ($12B78): TIME 30, PLAYER 1 / GET READY! 128 frames
        ld a,(bn_bd)
        bit 7,a
        jr nz,s00b
        ld a,30
        ld (bn_t),a
        ld a,TX_PLAYER+TX_READY
        ld (bn_txt),a
s00b:
        ld a,128
        call hold_go
        ret nz
        ld a,1
        ld (bn_sub),a
        xor a
        ld (bn_txt),a
        ret
s01:                            ; 0.1 bonus_tune ($12DAE): GO! and tune $3A, 56 frames
        ld a,(bn_bd)
        bit 7,a
        jr nz,s01b
        ld a,TX_GO
        ld (bn_txt),a
        ld a,8                  ; (tune $3A: the MSX's 8, tools/msxmusic.py)
        ld (mus_q),a
s01b:
        ld a,56
        call hold_go
        ret nz
        ld a,2
        ld (bn_sub),a
        xor a
        ld (bn_txt),a
        ret

bs_1:                            ; the shooting ($12EF0)
        ld hl,(bn_k)
        inc hl
        ld (bn_k),hl
        ld hl,bn_c4
        dec (hl)
        jr nz,s1b
        ld (hl),72
        ld hl,bn_t
        ld a,(hl)
        dec (hl)
        or a
        jr nz,s1b
        ld a,2                  ; TIME OVER: the results, the objects gone from the picture
        ld (bn_st),a
        xor a
        ld (bn_sub),a
        ld (bn_c4),a
        ld h,a
        ld l,a
        ld (bn_k),hl
        ld (bn_t),a
        ld a,TX_OVER
        ld (bn_txt),a
        ld a,1
        ld (bn_hide),a
        ret
s1b:
        call xh_move            ; bonus_crosshair ($1381C): its five parts in its order
        call gun_burst
        call lock_box
        call lock_hit
        call target_at
        call movers
        ld a,(bn_t)             ; bonus_spawner: while TIME > 1
        bit 7,a
        ret nz
        cp 2
        ret c
        call spawn0
        call spawn1
        jp spawn2

xh_move:                        ; $1388C: the stick's dx, dy x $300 (a quarter while locked), then the limits
        ld a,(joy)
        and 0Fh
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,bt_stick
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)               ; BC = dx
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = dy
        ld a,(bn_lk)
        rrca
        jr nc,xm1
        sra b
        rr c
        sra b
        rr c
        sra d
        rr e
        sra d
        rr e
xm1:
        push de
        ld hl,bn_cx
        call xm_add
        ld de,16
        ld bc,240
        call xm_lim
        pop bc
        ld hl,bn_cy
        call xm_add
        ld de,40
        ld bc,208
        jp xm_lim
xm_add:                         ; (HL) the 16.8 value += BC x 3 (x $300 / 65536 in 8.8 x 256: BC x 3 / 256 px)
        push hl
        ld h,b
        ld l,c
        add hl,bc
        add hl,bc               ; HL = BC x 3 (in 1/256 px; a carry into the sign)
        ex de,hl
        pop hl
        ld a,(hl)
        add a,e
        ld (hl),a
        inc hl
        ld a,d                  ; (the sign of the 24-bit addend: D's)
        ld c,0
        bit 7,d
        jr z,xa1
        dec c
xa1:
        ld a,(hl)
        adc a,d
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,c
        ld (hl),a
        dec hl
        ret                     ; HL -> the integer's low byte
xm_lim:                         ; (HL) the integer: above BC -> BC, at most DE -> DE (unsigned, as the 68000's)
        push hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a                  ; HL = the value
        push hl
        or a
        sbc hl,bc               ; BC < value: BC
        pop hl
        jr z,xl2
        jr c,xl2
        ld e,c
        ld d,b
        jr xl3
xl2:
        or a
        sbc hl,de               ; value <= DE: DE
        jr z,xl3
        jr c,xl3
        pop hl
        ret
xl3:
        pop hl
        ld (hl),e
        inc hl
        ld (hl),d
        ret

gun_burst:                      ; $139D0: an attack's new press when no burst runs; 6 steps of 4 ticks, live 0, 2, 4
        ld ix,GUN
        ld a,(ix+S_F)
        and 1
        jr nz,gb_mid
        ld a,(bn_bst)
        or a
        jr nz,gb_mid
        ld a,(joy_new)
        and 10h
        ret z
gb_top:
        ld a,(bn_bst)
        ld e,a
        ld d,0
        ld hl,bt_burst
        add hl,de
        ld a,(hl)
        ld (bn_btk),a
        ld hl,bt_burst+6
        add hl,de
        ld a,(hl)
        ld (ix+S_FR),a          ; (the gun's frame: the flash on the live steps)
        or a
        jr nz,gb1
        res 0,(ix+S_F)
        jr gb_mid
gb1:
        set 0,(ix+S_F)
        if V9K
        ld a,02h                ; (bn2) $0F, at his guns' level (tools/v9k/bn2/mkbnsfx.py: $02's row)
        else
        ld a,0Fh
        endif
        call sfx
gb_mid:
        ld hl,bn_btk
        ld a,(hl)
        dec a
        jr z,gb2
        ld (hl),a
        ret
gb2:
        ld hl,bn_bst
        inc (hl)
        ld a,(hl)
        cp 6
        jr c,gb_top
        xor a
        ld (hl),a
        ld (bn_btk),a
        ret

lock_box:                       ; $13A88: while locked its size (6 to 1, a step every 4 ticks) and the beep $0C
        ld a,(bn_lk)
        rrca
        jr c,lb1
        xor a
        ld (bn_lfc),a
        ld (bn_lsz),a
        ret
lb1:
        ld a,(bn_k)
        and 3
        ld c,a
        ld a,(bn_lfc)
        cp 6
        jr nc,lb3
        ld b,a
        inc c
        dec c
        jr nz,lb2
        inc a
        ld (bn_lfc),a
lb2:
        ld a,6
        sub b
        ld (bn_lsz),a
lb3:
        inc c
        dec c
        ret nz
        ld a,0Ch
        jp sfx

box_of:                         ; IX = a slot -> HL -> its box (dx, dy, half w, half h, edge-on); Z: none ($5555)
        ld a,(ix+S_FAM)
        ld e,a
        ld d,0
        ld hl,fam_base
        add hl,de
        ld a,(ix+S_FR)
        add a,a
        add a,(hl)
        bit 6,(ix+S_F)
        jr z,bov2
        inc a
bov2:
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl               ; x 6
        if V9K
        ld de,b9_bxa            ; (msx/v9k/v9bonus.asm: bn1's table, its bank at 8000h all along the round)
        else
        ld de,BOX_AT
        endif
        add hl,de
        inc hl
        inc hl
        ld a,(hl)               ; (half w 0: none)
        dec hl
        dec hl
        or a
        ret
fam_base:
        db 0, 32, 44, 0, 52

in_box:                         ; IX = a slot, HL -> its box: C set when the crosshair is in it (both halves);
        ld e,(hl)               ; NC with A = 1: x inside, y outside; NC with A = 0: x outside
        ld a,e
        rlca
        sbc a,a
        ld d,a                  ; DE = dx
        push hl
        ld l,(ix+S_X)
        ld h,(ix+S_X+1)
        add hl,de               ; HL = dx + x
        ld de,(bn_cx+1)
        call absdiff
        pop hl
        inc hl
        inc hl
        ld a,(hl)               ; half w
        push hl
        call cmp_lt             ; |d| < half w
        pop hl
        jr c,ib1
        xor a
        ret
ib1:
        dec hl
        ld e,(hl)
        ld a,e
        rlca
        sbc a,a
        ld d,a
        push hl
        ld l,(ix+S_Y)
        ld h,(ix+S_Y+1)
        add hl,de
        ld de,(bn_cy+1)
        call absdiff
        pop hl
        inc hl
        inc hl
        ld a,(hl)               ; half h
        call cmp_lt
        ret c
        ld a,1
        ret
absdiff:                        ; BC = |HL - DE| as the 68000 takes it (unsigned: HL < DE negated)
        or a
        sbc hl,de
        jr nc,ad1
        ld a,h
        cpl
        ld h,a
        ld a,l
        cpl
        ld l,a
        inc hl
ad1:
        ld b,h
        ld c,l
        ret
cmp_lt:                         ; C when BC < A (unsigned)
        ld e,a
        ld a,b
        or a
        ret nz                  ; (NC)
        ld a,c
        cp e
        ret

target_at:                      ; $13AFC: the first live target not hidden nor hit whose box holds the crosshair
        ld ix,bn_slot
        ld b,15
ta1:
        push bc
        ld a,(ix+S_F)
        and 0B0h
        cp 080h
        jr nz,ta2
        call box_of
        jr z,ta2
        call in_box
        jr nc,ta2
        pop bc
        ld (bn_lt),ix
        ret
ta2:
        res 6,(ix+S_F1)
        ld de,SL
        add ix,de
        pop bc
        djnz ta1
        ld hl,0
        ld (bn_lt),hl
        ret

lock_hit:                       ; $13B94: the locked target, its hit when the gun fires and it is not edge-on
        ld ix,(bn_lt)
        ld a,(bn_lt)
        ld b,a
        ld a,(bn_lt+1)
        or b
        jr z,lh_off
        call box_of
        jr z,lh_off
        push hl
        call in_box
        pop hl
        jr c,lh1
        or a
        ret nz                  ; (x inside, y outside: the 68000 returns, the lock kept)
        jr lh_off
lh1:
        ld a,(bn_lk)
        or 1
        ld (bn_lk),a
        set 6,(ix+S_F1)
        ld a,(GUN+S_F)
        rrca
        ret nc
        ld de,4
        add hl,de
        ld a,(hl)               ; (edge-on)
        or a
        ret nz
        set 4,(ix+S_F)
        res 6,(ix+S_F1)
lh_off:
        ld a,(bn_lk)
        and 0FEh
        ld (bn_lk),a
        xor a
        ld (bn_lsz),a
        ld h,a
        ld l,a
        ld (bn_lt),hl
        ret

; --- the movers ($1413C), by family
movers:
        ld ix,bn_slot
        ld b,15
mv1:
        push bc
        bit 7,(ix+S_F)
        call nz,mv_one
        ld de,SL
        add ix,de
        pop bc
        djnz mv1
        ret
mv_one:
        ld a,(ix+S_FAM)
        or a
        jp z,mv_floor
        dec a
        jp z,mv_plate
        dec a
        jp z,mv_win
        cp 2
        jp z,mv_burst
        ret

to_burst:                       ; a hit: the burst (family 4, frame 0, unmirrored), HITS + 1 ($12F62), hits + 1
        ld a,(ix+S_FAM)
        ld (ix+S_20),a
        ld (ix+S_FAM),4
        res 6,(ix+S_F)
        ld (ix+S_FR),0
        ld hl,bn_hit+1
        inc (hl)
        ld a,(hl)
        cp 10
        jr c,tb1
        ld (hl),0
        dec hl
        inc (hl)
        ld a,(hl)               ; (a ten past 9 stays 10, as the 68000's)
        cp 10
        jr c,tb1
        and 0Fh
        ld (hl),a
tb1:
        ld hl,(bn_nh)
        inc hl
        ld (bn_nh),hl
        ret

mv_floor:                       ; family 0 ($14180): the delay, the path's steps (dx, dy, ticks), the frames
        ld l,(ix+S_22)
        ld h,(ix+S_22+1)
        ld a,h
        or l
        jr z,mf0
        dec hl
        ld (ix+S_22),l
        ld (ix+S_22+1),h
        ret
mf0:
        ld a,(ix+S_14)
        or a
        jr nz,mf1
        ld (ix+S_E),0
        ld (ix+S_14),1
        ret
mf1:
        bit 4,(ix+S_F)
        jp nz,to_burst
        ld a,(ix+S_16)          ; mf_pp -> the path's six pointers: dx dy, ticks, frame lists 0-3
        ld e,a
        add a,a
        add a,e
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,mf_paths
        add hl,de
        ld (mf_pp),hl
        bit 0,(ix+S_F)
        jr nz,mf3
        inc (ix+S_E)
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a                  ; HL -> the ticks
        ld a,(ix+S_E)
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a                  ; HL = the step's ticks
        inc hl
        ld a,h
        or l
        jr nz,mf2
        res 7,(ix+S_F)          ; (FFFFh: gone)
        ret
mf2:
        dec hl
        ld (ix+S_12),l
        ld (ix+S_12+1),h
        set 0,(ix+S_F)
mf3:
        ld l,(ix+S_12)
        ld h,(ix+S_12+1)
        dec hl
        ld (ix+S_12),l
        ld (ix+S_12+1),h
        ld a,h
        or l
        jr nz,mf4
        res 0,(ix+S_F)
        jr mf5
mf4:
        ld hl,(mf_pp)           ; the step's dx, dy (8.8; dx negated facing left)
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(ix+S_E)
        add a,a
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        bit 6,(ix+S_F)
        call nz,negbc
        push de
        push ix
        pop hl
        inc hl
        inc hl                  ; (S_XF)
        call add88
        pop bc
        push ix
        pop hl
        ld de,S_YF
        add hl,de
        call add88
mf5:
        ld a,(ix+S_E)           ; the frames: the step's routine (bt_fkind) on its list
        ld e,a
        ld d,0
        ld hl,bt_fkind
        add hl,de
        ld c,(hl)
        add a,a
        add a,4
        ld e,a
        ld hl,(mf_pp)
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a                  ; HL -> the step's frame list
        ld a,c
        or a
        jr nz,mf_grow
        ld a,(bn_k)             ; two frames every 4 ticks
        and 3
        jr nz,mft1
        inc (ix+S_10)
mft1:
        ld a,(ix+S_10)
        cp 2
        jr c,mft2
        xor a
        ld (ix+S_10),a
        ld (ix+S_10+1),a
mft2:
        jr mf_set
mf_grow:                        ; the growth: every 8 ticks the next, 15 at most (then 13, 14)
        ld a,(bn_k)
        and 7
        jr nz,mfg1
        inc (ix+S_10)
mfg1:
        ld a,(ix+S_10)
        cp 15
        jr c,mf_set
        ld a,13
        ld (ix+S_10),a
mf_set:
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        ld (ix+S_FR),a
        ret
mf_paths:                       ; by path: dx dy, ticks, the frame lists of steps 0-3 (tools/msxbonus.py)
        dw bt_p0dxy, bt_p0dur, bt_p0f0, bt_p0f1, bt_p0f2, bt_p0f3
        dw bt_p1dxy, bt_p1dur, bt_p1f0, bt_p1f1, bt_p1f2, bt_p1f3
        dw bt_p2dxy, bt_p2dur, bt_p2f0, bt_p2f1, bt_p2f2, bt_p2f3
mf_pp:     equ BV+136
negbc:
        ld a,c
        cpl
        ld c,a
        ld a,b
        cpl
        ld b,a
        inc bc
        ret
add88:                          ; (HL) fraction, word += BC (8.8, signed): the 68000's 16.16 add of BC x 256
        ld a,(hl)
        add a,c
        ld (hl),a
        inc hl
        ld a,b
        ld c,0
        bit 7,a
        jr z,a881
        dec c
a881:
        ld a,(hl)
        adc a,b
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,c
        ld (hl),a
        ret

mv_plate:                       ; family 1 ($145CE): edge-on along the rods, then the face 256 ticks
        ld a,(ix+S_14)
        or a
        jr nz,mp_turn
        call inc10
        bit 0,(ix+S_F)
        jr nz,mp1
        xor a
        ld (ix+S_12),a
        ld (ix+S_12+1),a
        set 0,(ix+S_F)
mp1:
        ld a,(ix+S_16)
        add a,a
        ld e,a
        ld d,0
        ld hl,bt_dx1
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        bit 6,(ix+S_F)
        call nz,negbc
        push ix
        pop hl
        inc hl
        inc hl
        call add88
        ld l,(ix+S_12)
        ld h,(ix+S_12+1)
        inc hl
        ld (ix+S_12),l
        ld (ix+S_12+1),h
        ld a,(ix+S_16)
        add a,a
        ld e,a
        ld d,0
        push hl
        ld hl,bt_lim1
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        pop hl                  ; the limit < the count: gone
        push hl
        or a
        sbc hl,bc
        pop hl
        jr z,mp2
        jr c,mp2
        xor a
        ld (ix+S_F),a
        ld (ix+S_F1),a
        ret
mp2:
        ld hl,bt_mska           ; (+$22 0: mska, else mskb)
        ld a,(ix+S_22)
        or (ix+S_22+1)
        jr z,mp3
        ld hl,bt_mskb
mp3:
        add hl,de
        ld a,(hl)
        and (ix+S_10)
        ret nz
        ld (ix+S_14),1
        xor a
        ld (ix+S_10),a
        ld (ix+S_10+1),a
        ret
mp_turn:
        call inc10
        bit 2,(ix+S_F)
        jr z,mt1
        xor a
        ld (ix+S_F),a
        ld (ix+S_F1),a
        ret
mt1:
        bit 4,(ix+S_F)
        jp nz,to_burst
        ld e,(ix+S_16)
        ld d,0
        ld hl,bt_face1
        add hl,de
        ld a,(hl)
        ld (ix+S_FR),a
        ld a,(ix+S_10)          ; (the mask $FF: every 256 ticks)
        or a
        ret nz
        ld (ix+S_14),0
        xor a
        ld (ix+S_10),a
        ld (ix+S_10+1),a
        ld hl,bt_edge1
        add hl,de
        ld a,(hl)
        ld (ix+S_FR),a
        ld a,(ix+S_22)
        or (ix+S_22+1)
        ret z
        set 2,(ix+S_F)
        ld a,(ix+S_F)
        xor 40h
        ld (ix+S_F),a
        ret
inc10:
        inc (ix+S_10)
        ret nz
        inc (ix+S_10+1)
        ret

mv_win:                         ; family 2 ($14750): the delay, up 4 frames, 192 ticks, down
        bit 4,(ix+S_F)
        jp nz,to_burst
        ld a,(ix+S_14)
        or a
        jr nz,mw1
        ld l,(ix+S_10)
        ld h,(ix+S_10+1)
        dec hl
        ld (ix+S_10),l
        ld (ix+S_10+1),h
        ld a,h
        or l
        ret nz
        ld (ix+S_14),1
        ret
mw1:
        dec a
        jr nz,mw3
        ld a,(bn_k)
        and 3
        ret nz
        ld a,(ix+S_FR)
        inc a
        cp 4
        jr c,mw2
        ld (ix+S_14),2
        ld (ix+S_10),0C0h
        ld (ix+S_10+1),0
        ld a,3
mw2:
        ld (ix+S_FR),a
        ret
mw3:
        dec a
        jr nz,mw4
        dec (ix+S_10)           ; (192 at most: its low byte)
        ret nz
        ld (ix+S_14),3
        ret
mw4:
        ld a,(bn_k)
        and 3
        ret nz
        dec (ix+S_FR)
        ret nz
        xor a
        ld (ix+S_F),a
        ld (ix+S_F1),a
        ret

mv_burst:                       ; family 4 ($1458E): $23 once, 4 frames of 4 ticks, then gone
        bit 3,(ix+S_F)
        jr nz,mb1
        ld a,23h
        call sfx
        set 3,(ix+S_F)
mb1:
        ld a,(bn_k)
        and 3
        ret nz
        ld a,(ix+S_FR)
        inc a
        ld (ix+S_FR),a
        cp 4
        ret c
        xor a
        ld (ix+S_F),a
        ld (ix+S_F1),a
        ld (ix+S_FR),a
        ret

; --- the spawners ($13C3A)
spawn_rec:                      ; HL -> a record (8 words), IX = the slot ($140CC: x and y's fractions kept)
        ld a,(hl)               ; (the flags word: its high byte the flags, its low the second byte)
        inc hl
        ld (ix+S_F1),a
        ld a,(hl)
        inc hl
        ld (ix+S_F),a
        ld a,(hl)
        inc hl
        ld (ix+S_X),a
        ld a,(hl)
        inc hl
        ld (ix+S_X+1),a
        ld a,(hl)
        inc hl
        ld (ix+S_Y),a
        ld a,(hl)
        inc hl
        ld (ix+S_Y+1),a
        ld a,(hl)
        inc hl
        inc hl
        ld (ix+S_FAM),a
        ld a,(hl)
        inc hl
        inc hl
        ld (ix+S_FR),a
        ld a,(hl)
        inc hl
        inc hl
        ld (ix+S_14),a
        ld a,(hl)
        inc hl
        inc hl
        ld (ix+S_16),a
        ld a,(hl)
        inc hl
        ld (ix+S_22),a
        ld a,(hl)
        inc hl
        ld (ix+S_22+1),a
        push hl
        ld hl,(bn_np)
        inc hl
        ld (bn_np),hl
        pop hl
        ret

spawn0:                         ; $13C54: at bt_cnt0's ticks, with 4 slots free among 9-14: a pattern
        ld a,(bn_c0)
        add a,a
        ld e,a
        ld d,0
        ld hl,bt_cnt0
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(bn_k)
        or a
        sbc hl,de
        ret nz
        ld hl,bn_c0
        inc (hl)
        ld ix,bn_slot+9*SL
        ld bc,6*256+4
s0a:
        bit 7,(ix+S_F)
        jr nz,s0b
        dec c
        jr z,s0c
s0b:
        ld de,SL
        add ix,de
        djnz s0a
        ret
s0c:
        ld a,(bn_rnd)
        and 1Fh
        ld e,a
        ld d,0
        ld hl,bt_pat0
        add hl,de
        ld a,(hl)
        ld hl,bt_rec0
        ld b,4
        or a
        jr z,s0d
        ld hl,bt_rec0+4*16
        ld b,2
        dec a
        jr z,s0d
        ld a,(bn_rnd)
        and 7
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,bt_rec0
        add hl,de
        ld b,1
s0d:                            ; B records from HL into the free slots from 9 on
        ld ix,bn_slot+9*SL
        ld c,6
s0e:
        bit 7,(ix+S_F)
        jr nz,s0f
        push bc
        call spawn_rec
        pop bc
        ld (ix+S_E),0
        dec b
        ret z
s0f:
        ld de,SL
        add ix,de
        dec c
        jr nz,s0e
        ret

spawn1:                         ; $13E70: at bt_cnt1's ticks, by the random byte's bit 0
        ld a,(bn_c1)
        add a,a
        ld e,a
        ld d,0
        ld hl,bt_cnt1
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(bn_k)
        or a
        sbc hl,de
        ret nz
        ld hl,bn_c1
        inc (hl)
        ld a,(bn_rnd)
        rrca
        jr c,s1p
        ld ix,bn_slot+3*SL      ; $13ECC: the six plates when slots 3-8 are all free
        ld b,6
        ld de,SL
s1a:
        bit 7,(ix+S_F)
        ret nz
        add ix,de
        djnz s1a
        ld ix,bn_slot+3*SL
        ld hl,bt_rec1
        ld b,6
s1c:
        push bc
        call spawn_rec
        ld (ix+S_22),1
        ld (ix+S_22+1),0
        xor a
        ld (ix+S_10),a
        ld (ix+S_10+1),a
        ld de,SL
        add ix,de
        pop bc
        djnz s1c
        ret
s1p:                            ; $13F78: by pairs (3, 4), (5, 6), (7, 8) when both are free and the tick fits
        ld ix,bn_slot+3*SL
        ld c,0
s1q:
        bit 7,(ix+S_F)
        jr nz,s1r
        bit 7,(ix+SL+S_F)
        jr nz,s1r
        ld a,c
        add a,a
        ld e,a
        ld d,0
        ld hl,bt_msk1
        add hl,de
        ld a,(bn_k)
        and (hl)
        ret nz
        inc hl
        ld a,(bn_k+1)
        and (hl)
        ret nz
        ld a,c
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld a,(bn_rnd)
        and 1
        jr z,s1s
        ld a,16
s1s:
        add a,e
        ld e,a
        ld d,0
        ld hl,bt_rec1
        add hl,de
        push bc
        call spawn_rec
        pop bc
        xor a
        ld (ix+S_10),a
        ld (ix+S_10+1),a
        ld a,c
        cp 2
        ret nc
s1r:
        inc c
        ld de,2*SL
        add ix,de
        ld a,c
        cp 3
        jr c,s1q
        ret

spawn2:                         ; $14000: every 256 ticks, a figure into each free window (0-2), its delay
        ld a,(bn_k)             ; by the random byte
        or a
        ret nz
        ld ix,bn_slot
        ld c,0
s2a:
        bit 7,(ix+S_F)
        jr z,s2b
        ld de,SL
        add ix,de
        inc c
        ld a,c
        cp 3
        jr c,s2a
        ret
s2b:
        ld a,c                  ; ($140A4's masks $7F: always clear here)
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,bt_rec2
        add hl,de
        push bc
        call spawn_rec
        pop bc
        if V9K                  ; (bn2) the arcade's y (bt_rec2 holds it less 8 for the MSX2's lines: tools/msxbonus.py
        ld a,(ix+S_Y)           ; WIN_DY)
        add a,8
        ld (ix+S_Y),a
        endif
        ld a,(bn_rnd)
        and 3
        ld e,a
        add a,a
        add a,e
        ld e,(ix+S_16)
        add a,e
        add a,a
        ld e,a
        ld d,0
        ld hl,bt_tim2
        add hl,de
        ld a,(hl)
        ld (ix+S_10),a
        inc hl
        ld a,(hl)
        ld (ix+S_10+1),a
        ld a,c
        cp 2
        ret nc
        jr spawn2

; --- the results ($13122, subs $13138)
bs_2:
        ld a,(bn_sub)
        add a,a
        ld e,a
        ld d,0
        ld hl,s2_tab
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp (hl)
s2_tab:
        dw s20, s21, s22, s23, s24, s25, s26, s27, s28, s29
s20:                            ; TIME OVER 80 frames; then HITS off, the live targets off "presented", the
        ld a,80                 ; objects cleared, TIME OVER off
        call hold_go
        ret nz
        ld a,1
        ld (bn_sub),a
        xor a
        ld (bn_hon),a
        ld ix,bn_slot
        ld b,15
        ld hl,(bn_np)
s20a:
        bit 7,(ix+S_F)
        jr z,s20b
        dec hl
s20b:
        ld de,SL
        add ix,de
        djnz s20a
        ld (bn_np),hl
        ld hl,BN
        ld de,BN+1
        ld bc,16*SL-1
        ld (hl),0
        ldir
        xor a
        ld (bn_txt),a
        ret
s21:                            ; the percent (hits x 100 / presented), its digits; 2.6 at 100 %, else 2.2
        ld a,TX_TGT+TX_PTS
        ld (bn_txt),a
        ld bc,(bn_nh)
        ld de,100
        call bmul16
        ld de,(bn_np)
        call bdiv16
        ld (bn_pb),hl
        ld a,l                  ; (0-100) in BCD
        ld b,0
s21a:
        sub 10
        jr c,s21b
        inc b
        jr s21a
s21b:
        add a,10
        ld c,a
        ld a,b
        cp 10
        ld hl,0100h
        jr nc,s21c
        add a,a
        add a,a
        add a,a
        add a,a
        or c
        ld l,a
        ld h,0
s21c:
        ld (bn_pc),hl
        ld (bn_pce),hl
        ld a,h
        or a
        ld a,2
        jr z,s21d
        ld a,6
s21d:
        ld (bn_sub),a
        ld hl,0
        ld (bn_pts),hl
        ret
s22:
        ld a,64
        call hold_go
        ret nz
        ld a,3
        ld (bn_sub),a
        ld hl,0
        ld (bn_pts),hl
        ret
s26:                            ; PERFECT SHOOTER!
        ld a,(bn_txt)
        or TX_PERF
        ld (bn_txt),a
        ld a,3
        ld (bn_sub),a
        ld hl,bn_bd
        set 1,(hl)
        ret
s23:                            ; the points: 20,000 at 100 %, else the tens' and units' tables; $2B
        call k_inc
        ld hl,20000
        ld a,(bn_bd)
        bit 1,a
        jr nz,s23b
        ld a,(bn_pc)
        rrca
        rrca
        rrca
        and 1Eh
        ld e,a
        ld d,0
        ld hl,bt_tens
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        ld a,(bn_pc)
        and 0Fh
        add a,a
        ld e,a
        ld hl,bt_units
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        add hl,bc
s23b:
        ld (bn_pts),hl
        ld a,2Bh
        call sfx
        ld a,4
        ld (bn_sub),a
        ret
s24:
        call k_inc
        ld a,192
        call hold_go
        ret nz
        ld a,5
        ld (bn_sub),a
        ret
s25:                            ; the payout: 100 a frame, $2B every second; then the capacity and the refill
        call k_inc
        ld hl,(bn_pts)
        ld a,h
        or l
        jr z,s25c
        ld de,-100
        add hl,de
        ld (bn_pts),hl
        ld de,0100h
        call score_de
        ld a,(bn_k)
        rrca
        ret c
        ld a,2Bh
        jp sfx
s25c:
        ld a,7
        ld (bn_sub),a
        ld a,(bn_pc)            ; ($13656 by the percent's BCD & 1F0h: 20 at 100 %; the DIP's High, MAME's)
        and 0F0h
        rrca
        rrca
        rrca
        rrca
        ld e,a
        ld a,(bn_pc+1)
        and 1
        rlca
        rlca
        rlca
        rlca
        or e
        ld e,a
        ld d,0
        ld hl,bt_cap
        add hl,de
        ld a,(bn_max)
        add a,(hl)
        ld (bn_max),a
        ld hl,bn_en             ; the refill: percent x (max - energy) / 100
        sub (hl)
        ld hl,0
        jr c,s25d
        ld e,a
        ld d,0
        ld bc,(bn_pb)
        call bmul16
        ld de,100
        call bdiv16
s25d:
        ld (bn_pc),hl
        ret
s27:
        call k_inc
        ld a,128
        call hold_go
        ret nz
        ld a,8
        ld (bn_sub),a
        ret
s28:                            ; the refill: a point every 4 frames, $2B
        call k_inc
        ld hl,(bn_pc)
        ld a,h
        or l
        jr z,s28b
        ld a,(bn_max)
        ld b,a
        ld a,(bn_en)
        cp b
        jr nc,s28b
        ld a,(bn_k)
        and 3
        ret nz
        ld hl,bn_en
        inc (hl)
        ld hl,(bn_pc)
        dec hl
        ld (bn_pc),hl
        ld a,2Bh
        jp sfx
s28b:
        ld a,9
        ld (bn_sub),a
        ret
s29:
        call k_inc
        ld a,192
        call hold_go
        ret nz
        ld a,1
        ld (bn_end),a
        ret
k_inc:
        ld hl,(bn_k)
        inc hl
        ld (bn_k),hl
        ret

bmul16:                          ; HL = BC x DE (16 bits)
        ld hl,0
        ld a,16
bmu1:
        add hl,hl
        ex de,hl
        add hl,hl
        ex de,hl
        jr nc,bmu2
        add hl,bc
bmu2:
        dec a
        jr nz,bmu1
        ret
bdiv16:                          ; HL = HL / DE (unsigned; DE 0: 0)
        ld a,d
        or e
        jr nz,bdv0
        ld h,a
        ld l,a
        ret
bdv0:
        ld b,h
        ld c,l
        ld hl,0
        ld a,16
bdv1:
        sla c
        rl b
        adc hl,hl
        or a
        sbc hl,de
        jr nc,bdv2
        add hl,de
        jr bdv3
bdv2:
        inc c
bdv3:
        dec a
        jr nz,bdv1
        ld h,b
        ld l,c
        ret

        if V9K
        include "v9k/v9bonus.asm"       ; (bn2) the round on the V9990: the texts, the pictures, the interrupts
        else
; ===================== the picture: into the page not shown, shown from the next VBL
bn_pgb:    equ BV+114           ; the page being built
bn_nx:     equ BV+115           ; a command's width (0: 256)
bn_ny:     equ BV+116           ; its lines (word)
bn_clr:    equ BV+118
bn_x:      equ BV+119           ; scratch
bn_y:      equ BV+120
bn_pic:
        ld a,(bn_pg)
        xor 1
        ld (bn_pgb),a
        ld ix,bn_dr
        or a
        jr z,bp0
        ld ix,bn_dr+PG
bp0:
        call tg_off             ; the targets whose picture changed, back from page 2; the dirty list
        call pic_off            ; the objects drawn two pictures ago, back from page 2
        call pic_txt
        call pic_hud
        call tg_draw            ; the targets (behind the gun, the lines and the box: the arcade's list 4)
        ld a,(bn_hide)
        or a
        call z,pic_obj
        ld a,(bn_pgb)
        ld (bn_pg),a
        or a
        ld a,1Fh
        ld b,0DFh
        jr z,bp1
        ld a,3Fh
        ld b,0D7h
bp1:
        di
        ld (FR_R2),a
        ld a,b
        ld (BN_R5),a
        ei
        ret

; --- VDP commands (R#32-R#46 from bn_cmd, the VDP idle first; S#2 read with R#15 back to 0, no S#1)
bn_idle:
        di
        ld a,2
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        ld b,a
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        ei
        rrc b
        jr c,bn_idle
        ret
bn_go:
        call bn_idle
        di
        ld a,32
        out (VDP_CTRL),a
        ld a,080h+17
        out (VDP_CTRL),a
        ld hl,bn_cmd
        ld bc,15*256+09Bh
        otir
        ei
        ret
vc_cpy:                          ; A = the command (HMMM D0h, LMMM TIMP 98h), B = SX, HL = SY (VRAM line), C = DX,
        ld (bn_cmd+14),a        ; DE = DY (VRAM line), bn_nx, bn_ny
        ld a,b
        ld (bn_cmd+0),a
        ld (bn_cmd+2),hl
        xor a
        ld (bn_cmd+1),a
        ld (bn_cmd+12),a
vc_dst:
        ld a,c
        ld (bn_cmd+4),a
        ld (bn_cmd+6),de
        xor a
        ld (bn_cmd+5),a
        ld (bn_cmd+13),a
        ld a,(bn_nx)
        ld (bn_cmd+8),a
        or a
        ld a,0
        jr nz,cc1
        inc a
cc1:
        ld (bn_cmd+9),a
        ld hl,(bn_ny)
        ld (bn_cmd+10),hl
        jr bn_go
vc_fill:                         ; A = the command (HMMV C0h, LMMV 80h), C = DX, DE = DY (VRAM line), bn_clr,
        ld (bn_cmd+14),a        ; bn_nx, bn_ny
        ld a,(bn_clr)
        ld (bn_cmd+12),a
        jr vc_dst
set_size:                       ; A = width (0: 256), L = lines
        ld (bn_nx),a
        ld h,0
        ld (bn_ny),hl
        ret
vc_clr:                          ; DE = a VRAM line, B = lines (0: 256), A = the colour byte: 256 wide
        ld (bn_clr),a
        ld l,b
        ld h,0
        ld a,b
        or a
        jr nz,ccl1
        inc h
ccl1:
        ld (bn_ny),hl
        xor a
        ld (bn_nx),a
        ld c,a
        ld a,0C0h
        jp vc_fill
vc_page:                         ; HL = a source VRAM line, DE = a destination: 212 lines, 256 wide
        xor a
        ld (bn_nx),a
        push hl
        ld hl,212
        ld (bn_ny),hl
        pop hl
        ld bc,0
        ld a,0D0h
        jp vc_cpy
pg_de:                          ; A = a line of the page being built -> DE = its VRAM line
        ld e,a
        ld a,(bn_pgb)
        ld d,a
        ret

rect_bk:                        ; page 2's rectangle (x B, line A, D wide: 0 256, C lines) into the page built
        push bc
        push af
        ld a,d
        ld l,c
        call set_size
        pop af
        push af
        ld l,a
        ld h,2
        call pg_de
        pop af
        pop bc
        ld c,b
        ld a,0D0h
        jp vc_cpy

; --- the objects drawn two pictures ago in this page, back from page 2
pic_off:
        ld a,(ix+D_HY)
        cp 0FFh
        jr z,po1
        ld (ix+D_HY),0FFh
        ld b,0
        ld c,1
        ld d,0
        call rect_bk
po1:
        ld a,(ix+D_VON)
        or a
        jr z,po2
        ld (ix+D_VON),0
        ld a,(ix+D_VX)
        and 0FEh
        ld b,a
        ld a,CV_Y0
        ld c,200-CV_Y0
        ld d,2
        call rect_bk
po2:
        ld a,(ix+D_GW)
        or a
        jr z,po3
        ld d,a
        ld (ix+D_GW),0
        ld b,(ix+D_GX)
        ld a,(ix+D_GY)
        ld c,(ix+D_GH)
        call rect_bk
po3:
        ld a,(ix+D_BX)
        cp 0FFh
        ret z
        ld (ix+D_BX),0FFh
        and 0FEh
        ld b,a
        ld a,(ix+D_BY)
        ld c,LB_S
        ld d,LB_S+1
        jp rect_bk

; --- the targets (slots 0-14: the window figures 0-2, the plates 3-8, the floor targets 9-14, the burst in a hit
; target's slot; F6c the plates, F6d the others: F6's sprites kept one colour a line of their 4-7): LMMM with TIMP
; from their pictures in the atlas (all their colours; palette 15's while locked, as bonus_target_sprites ORs
; $F000), clipped to the range (x 0-255, lines 8-199: the floor targets leave it at the left and at the bottom),
; behind to front in the slots' order (slot 14 in front, as F6's sprites; MAME's captures bonus0 and bonus1 never
; show two families crossing), before the gun, the crosshair's lines and the lock box (the arcade's list 4 is in
; front). A page keeps its targets: one is drawn again whole when its picture or place changed (the old one
; restored from page 2 first), and in part where a rectangle restored or drawn before it in this picture crosses
; it (the dirty list: the gun's, the lines' and the lock box's old places, the changed targets' old places and new
; pictures). HITS (x 24-39, lines 112-127) is never crossed by a target in those captures; the other texts in the
; range come only while the objects are off.
tg_off:                         ; IX = the page's record (before pic_off)
        ld hl,bn_prec           ; (nothing to do while no target is drawn in this page and none is live)
        ld a,(bn_pgb)
        or a
        jr z,qf0
        ld hl,bn_prec+4*NT
qf0:
        ld de,4
        ld b,NT
qf0a:
        ld a,(hl)
        inc a
        jr nz,qf0c
        add hl,de
        djnz qf0a
        ld a,(bn_hide)
        or a
        jr nz,qf0b
        ld hl,bn_slot+S_F
        ld de,SL
        ld b,NT
qf0d:
        ld a,(hl)
        and 0A0h
        cp 080h
        jr z,qf0c
        add hl,de
        djnz qf0d
qf0b:
        ld a,1
        ld (bn_pz),a
        ret
qf0c:
        xor a
        ld (bn_pz),a
        ld hl,bn_dl+1
        ld b,0
        ld a,(ix+D_HY)          ; the horizontal line: 0-255, its line
        cp 0FFh
        jr z,qf1
        ld (hl),0
        inc hl
        ld (hl),255
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        inc b
qf1:
        ld a,(ix+D_VON)         ; the vertical line: its even column and the next, CV_Y0-199
        or a
        jr z,qf2
        ld a,(ix+D_VX)
        and 0FEh
        ld (hl),a
        inc hl
        inc a
        ld (hl),a
        inc hl
        ld (hl),CV_Y0
        inc hl
        ld (hl),199
        inc hl
        inc b
qf2:
        ld a,(ix+D_BX)          ; the lock box: LB_S + 1 columns from its even x, LB_S lines
        cp 0FFh
        jr z,qf2a
        and 0FEh
        ld (hl),a
        inc hl
        add a,LB_S
        ld (hl),a
        inc hl
        ld a,(ix+D_BY)
        ld (hl),a
        inc hl
        add a,LB_S-1
        ld (hl),a
        inc hl
        inc b
qf2a:
        ld a,(ix+D_GW)          ; the gun: D_GW columns from D_GX, D_GH lines from D_GY (the floor targets
        or a                    ; reach its lines)
        jr z,qf3
        ld c,a
        ld a,(ix+D_GX)
        ld (hl),a
        inc hl
        dec c
        add a,c
        jr nc,qf2b
        ld a,255
qf2b:
        ld (hl),a
        inc hl
        ld a,(ix+D_GY)
        ld (hl),a
        inc hl
        add a,(ix+D_GH)
        dec a
        ld (hl),a
        inc b
qf3:
        ld a,b
        ld (bn_dl),a
        push ix
        ld hl,bn_prec           ; this page's records
        ld a,(bn_pgb)
        or a
        jr z,qf4
        ld hl,bn_prec+4*NT
qf4:
        ld (bn_rp),hl
        ld hl,bn_pn
        ld (bn_pp),hl
        ld ix,bn_slot
        ld b,NT
qf5:
        push bc
        call tg_new
        ld hl,(bn_pp)           ; the target now: picture, x, x's high, line, unchanged
        ld (hl),a
        inc hl
        ld a,(bn_px)
        ld (hl),a
        inc hl
        ld a,(bn_pxh)
        ld (hl),a
        inc hl
        ld a,(bn_py)
        ld (hl),a
        inc hl
        ld (hl),0
        ld hl,(bn_pp)
        ld de,(bn_rp)
        ld b,4
qf6:
        ld a,(de)
        cp (hl)
        jr nz,qf7
        inc hl
        inc de
        djnz qf6
        jr qf9                  ; (as the page holds it)
qf7:
        ld hl,(bn_pp)           ; changed: the old picture back from page 2, the record the new one
        ld de,4
        add hl,de
        ld (hl),1
        ld hl,(bn_rp)
        ld a,(hl)
        cp 0FFh
        jr z,qf8
        call tg_rect
        call pl_bk
qf8:
        ld hl,(bn_pp)
        ld de,(bn_rp)
        ld bc,4
        ldir
qf9:
        ld hl,(bn_pp)
        ld bc,5
        add hl,bc
        ld (bn_pp),hl
        ld hl,(bn_rp)
        ld bc,4
        add hl,bc
        ld (bn_rp),hl
        ld bc,SL
        add ix,bc
        pop bc
        djnz qf5
        pop ix
        ret
tg_new:                         ; IX = a slot: A = its target's picture (pid + 60 while locked; 0FFh: none, the
        ld a,(bn_hide)          ; rest 0), its top left in bn_px, bn_pxh (1: x - 256, a picture crossing the left
        or a                    ; edge) and bn_py (a line of the range, its top maybe above line 8)
        jp nz,qn9
        ld a,(ix+S_F)
        and 0A0h
        cp 080h
        jp nz,qn9
        ld e,(ix+S_FAM)
        ld d,0
        ld hl,fam_base
        add hl,de
        ld a,(ix+S_FR)
        add a,a
        add a,(hl)
        bit 6,(ix+S_F)
        jr z,qn1
        inc a
qn1:
        bit 6,(ix+S_F1)
        jr z,qn2
        add a,60
qn2:
        ld (bn_pe),a
        call pl_tab
        inc hl
        inc hl
        ld a,(hl)               ; its width, its lines
        ld (bn_pw),a
        inc hl
        ld a,(hl)
        ld (bn_ph),a
        inc hl
        ld e,(hl)               ; dx, dy
        inc hl
        ld a,(hl)
        ld (bn_pdy),a
        ld a,e
        rlca
        sbc a,a
        ld d,a
        ld l,(ix+S_X)
        ld h,(ix+S_X+1)
        add hl,de
        ld a,l
        ld (bn_px),a
        ld a,h
        or a
        jr z,qn3                ; (0-255)
        inc a
        jr nz,qn9               ; (right of 255, or left of -256)
        ld a,(bn_pw)            ; (x - 256: seen while its right edge reaches column 0)
        dec a
        add a,l
        jr nc,qn9
        ld a,1
qn3:
        ld (bn_pxh),a
        ld a,(bn_pdy)
        ld e,a
        rlca
        sbc a,a
        ld d,a
        ld l,(ix+S_Y)
        ld h,(ix+S_Y+1)
        add hl,de
        ld de,-16
        add hl,de
        ld a,h
        or a
        jr nz,qn9
        ld a,l
        cp 200
        jr nc,qn9               ; (under the range)
        ld (bn_py),a
        ld a,(bn_ph)
        dec a
        add a,l
        cp 8
        jr c,qn9                ; (above the range)
        ld a,(bn_pe)
        ret
qn9:
        xor a
        ld (bn_px),a
        ld (bn_pxh),a
        ld (bn_py),a
        dec a
        ret
pl_tab:                         ; A = a picture -> HL -> its entry (atlas x, line, width, lines, dx, dy)
        ld l,a
        ld h,0
        add hl,hl
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        ld de,PT_AT
        add hl,de
        ret
tg_rect:                        ; HL -> a record (picture, x, x's high, line) -> bn_r: its rectangle within the
        ld a,(hl)               ; range (x 0-255, lines 8-199), bn_s: the atlas's place of its top left
        inc hl
        ld b,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld e,(hl)
        push de
        push bc
        call pl_tab
        pop bc
        pop de
        ld a,(hl)
        ld (bn_s),a
        inc hl
        ld a,(hl)
        ld (bn_s+1),a
        inc hl
        ld d,(hl)               ; D = its width, then its lines
        inc hl
        dec c
        jr nz,qr1
        ld a,(bn_s)             ; crossing the left edge (x - 256): from column 0, the source 256 - x further
        sub b
        ld (bn_s),a
        xor a
        ld (bn_r),a
        ld a,b
        add a,d
        dec a
        jr qr2
qr1:
        ld a,b
        ld (bn_r),a
        add a,d
        dec a
        jr nc,qr2
        ld a,255                ; (past column 255)
qr2:
        ld (bn_r+1),a
        ld d,(hl)
        ld a,e
        cp 8
        jr nc,qr3
        ld a,8                  ; (above line 8: the source further down)
        sub e
        ld hl,bn_s+1
        add a,(hl)
        ld (hl),a
        ld a,8
qr3:
        ld (bn_r+2),a
        ld a,e
        add a,d
        dec a
        cp 200
        jr c,qr4
        ld a,199                ; (past line 199)
qr4:
        ld (bn_r+3),a
        ret
pl_bk:                          ; bn_r widened to even columns, back from page 2, into the dirty list
        ld a,(bn_r)
        and 0FEh
        ld (bn_r),a
        ld b,a
        ld a,(bn_r+1)
        sub b
        add a,2
        and 0FEh
        ld d,a                  ; its even width
        add a,b
        dec a
        ld (bn_r+1),a
        ld a,(bn_r+3)
        ld hl,bn_r+2
        sub (hl)
        inc a
        ld c,a
        ld a,(hl)
        call rect_bk
dl_add:                         ; bn_r into the dirty list
        ld a,(bn_dl)
        ld l,a
        inc a
        ld (bn_dl),a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,bn_dl+1
        add hl,de
        ex de,hl
        ld hl,bn_r
        ld bc,4
        ldir
        ret
tg_draw:                        ; the targets, behind to front
        ld a,(bn_pz)
        or a
        ret nz
        ld hl,bn_pn
        ld b,NT
qd1:
        push bc
        ld a,(hl)
        cp 0FFh
        jr z,qd4
        push hl
        call tg_rect
        pop hl
        push hl
        ld bc,4
        add hl,bc
        ld a,(hl)
        or a
        jr z,qd2
        ld hl,pl_all            ; changed: whole, and into the dirty list for the targets in front
        call pl_put
        call dl_add
        jr qd3a
qd2:
        ld a,(bn_dl)            ; as the page holds it: again where a rectangle of the list crosses it
        or a
        jr z,qd3a
        ld b,a
        ld hl,bn_dl+1
qd3:
        push bc
        push hl
        call pl_put
        pop hl
        ld bc,4
        add hl,bc
        pop bc
        djnz qd3
qd3a:
        pop hl
qd4:
        ld bc,5
        add hl,bc
        pop bc
        djnz qd1
        ret
pl_all:    db 0,255,0,255
pl_put:                         ; HL -> a rectangle: the plate (bn_r, bn_s) inside it, LMMM with TIMP
        ld a,(bn_r)
        cp (hl)
        jr nc,qp1
        ld a,(hl)
qp1:
        ld (bn_x),a
        inc hl
        ld a,(bn_r+1)
        cp (hl)
        jr c,qp2
        ld a,(hl)
qp2:
        ld c,a
        ld a,(bn_x)
        ld b,a
        ld a,c
        sub b
        ret c
        inc a
        ld (bn_nx),a
        inc hl
        ld a,(bn_r+2)
        cp (hl)
        jr nc,qp3
        ld a,(hl)
qp3:
        ld (bn_y),a
        inc hl
        ld a,(bn_r+3)
        cp (hl)
        jr c,qp4
        ld a,(hl)
qp4:
        ld c,a
        ld a,(bn_y)
        ld b,a
        ld a,c
        sub b
        ret c
        inc a
        ld l,a
        ld h,0
        ld (bn_ny),hl
        ld a,(bn_r)             ; the source: the picture's x and line, plus the part's offsets
        ld c,a
        ld a,(bn_x)
        sub c
        ld c,a
        ld a,(bn_s)
        add a,c
        ld b,a
        ld a,(bn_r+2)
        ld c,a
        ld a,(bn_y)
        sub c
        ld c,a
        ld a,(bn_s+1)
        add a,c
        ld l,a
        ld h,ATL_Y/256
        ld a,(bn_y)
        call pg_de
        ld a,(bn_x)
        ld c,a
        ld a,98h
        jp vc_cpy
; --- the objects of the shooting: the gun (LMMM, TIMP), the crosshair's two lines, the lock box
pic_obj:
        ld a,(GUN+S_FR)         ; the gun: its frame's picture in the atlas, clipped to the range's last line
        or a
        ld hl,gun_par
        jr z,pob1
        ld hl,gun_par+5
pob1:
        ld a,(hl)               ; its atlas x, width, lines, dx, first line
        ld (bn_gx),a
        inc hl
        ld a,(hl)
        ld (bn_gw),a
        inc hl
        ld a,(hl)
        ld (ix+D_GH),a
        inc hl
        ld e,(hl)
        inc hl
        ld a,(hl)
        ld (ix+D_GY),a
        ld a,e
        rlca
        sbc a,a
        ld d,a
        ld hl,(bn_cx+1)
        add hl,de               ; HL = x (the crosshair's 16-240 + dx)
        ld a,h
        or a
        jr z,pob3
        ld a,l                  ; (under 0: clipped on the left)
        neg
        ld e,a
        ld a,(bn_gx)
        add a,e
        ld (bn_gx),a
        ld a,(bn_gw)
        sub e
        ld (bn_gw),a
        ld l,0
pob3:
        ld a,(bn_gw)            ; (past 255: clipped on the right)
        add a,l
        jr nc,pob4
        jr z,pob4
        ld a,l
        neg
        ld (bn_gw),a
pob4:
        ld a,l
        ld (bn_x),a
        ld a,(bn_gw)
        ld l,(ix+D_GH)
        call set_size
        ld a,(ix+D_GY)
        call pg_de
        ld a,(bn_x)
        ld c,a
        ld a,(bn_gx)
        ld b,a
        ld hl,ATL_Y
        ld a,98h
        call vc_cpy
        ld a,(bn_x)             ; (its rectangle for the restore: even x, even width)
        and 0FEh
        ld (ix+D_GX),a
        ld b,a
        ld a,(bn_x)
        ld c,a
        ld a,(bn_gw)
        add a,c
        jr c,pob5
        inc a
        and 0FEh
        sub b
        jr pob6
pob5:
        xor a
        sub b
pob6:
        ld (ix+D_GW),a
        ld a,(bn_cx+1)          ; the vertical line: x + CV_DX, lines CV_Y0-199
        add a,CV_DX
        ld c,a
        ld (ix+D_VX),a
        ld (ix+D_VON),1
        ld a,1
        ld l,200-CV_Y0
        call set_size
        ld a,BN_GREEN
        ld (bn_clr),a
        ld a,CV_Y0
        call pg_de
        ld a,80h
        call vc_fill
        ld a,(bn_cy+1)          ; the horizontal line: y + CH_DY, our y = the arcade's - 16
        add a,CH_DY-16
        ld (ix+D_HY),a
        call pg_de
        xor a
        ld l,1
        call set_size
        ld a,GREEN2
        ld (bn_clr),a
        ld c,0
        ld a,0C0h
        call vc_fill
        ld a,(bn_lk)            ; the lock box (its final size: the shrink deferred)
        rrca
        ret nc
        ld a,(bn_cx+1)
        add a,LB_D
        ld (ix+D_BX),a
        ld (bn_x),a
        ld a,(bn_cy+1)
        add a,LB_D-16
        ld (ix+D_BY),a
        ld (bn_y),a
        ld a,BN_GREEN
        ld (bn_clr),a
        ld a,LB_S               ; top and bottom
        ld l,1
        call set_size
        ld a,(bn_y)
        call lb_line
        ld a,(bn_y)
        add a,LB_S-1
        call lb_line
        ld a,1                  ; left and right
        ld l,LB_S
        call set_size
        ld a,(bn_y)
        call lb_line
        ld a,(bn_x)
        add a,LB_S-1
        ld (bn_x),a
        ld a,(bn_y)
lb_line:                        ; an LMMV at (bn_x, line A)
        call pg_de
        ld a,(bn_x)
        ld c,a
        ld a,80h
        jp vc_fill
gun_par:                        ; by frame: the atlas x, width, lines (to our line 199), dx, first line
        db GUN0_X, GUN0_W, 200-(192+GUN0_DY), GUN0_DX, 192+GUN0_DY
        db GUN1_X, GUN1_W, 200-(192+GUN1_DY), GUN1_DX, 192+GUN1_DY

; --- the texts and the values with them, into the page built as it differs from what it holds
pic_txt:
        ld a,(bn_txt)
        ld b,a
        ld a,(ix+D_TXT)
        cpl
        and b
        ld (bn_x),a             ; (to show)
        ld a,b
        cpl
        and (ix+D_TXT)          ; to hide: page 2's rectangles
        ld hl,tx_rect
        ld b,8
pt1:
        rrca
        jr nc,pt2
        push af
        push bc
        push hl
        ld b,(hl)               ; x, line, width, lines
        inc hl
        ld a,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        call rect_bk
        pop hl
        pop bc
        pop af
pt2:
        inc hl
        inc hl
        inc hl
        inc hl
        djnz pt1
        ld a,(bn_x)
        ld hl,tx_list
        ld b,8
pt3:
        rrca
        jr nc,pt5
        push af
        push bc
        push hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call tx_draw
        pop hl
        push hl                 ; (TGT: PCT too)
        ld de,tx_list+8
        or a
        sbc hl,de
        jr nz,pt4
        ld hl,bt_tx_PCT
        call tx_draw
pt4:
        pop hl
        pop bc
        pop af
pt5:
        inc hl
        inc hl
        djnz pt3
        ld a,(bn_txt)
        ld (ix+D_TXT),a
        bit 4,a                 ; the percent's big digits with TARGET's line (once a page)
        jr z,pt6
        ld hl,(bn_pce)
        ld e,(ix+D_PCT)
        ld d,(ix+D_PCT+1)
        or a
        sbc hl,de
        jr z,pt7
        ld hl,(bn_pce)
        ld (ix+D_PCT),l
        ld (ix+D_PCT+1),h
        call pct_draw
        jr pt7
pt6:
        ld (ix+D_PCT),0FFh
        ld (ix+D_PCT+1),0FFh
pt7:
        ld a,(bn_txt)
        bit 5,a                 ; the points with BONUS POINTS =
        jr z,pt8
        ld hl,(bn_pts)
        ld e,(ix+D_PT)
        ld d,(ix+D_PT+1)
        or a
        sbc hl,de
        ret z
        ld hl,(bn_pts)
        ld (ix+D_PT),l
        ld (ix+D_PT+1),h
        jp pts_draw
pt8:
        ld (ix+D_PT),0FFh
        ld (ix+D_PT+1),0FFh
        ret
tx_rect:                        ; by text: page 2's rectangle that hides it (x, line, width, lines)
        db 96, 88, 64, 8        ; PLAYER 1 (row 14)
        db 88, 104, 80, 8       ; GET READY! (row 16)
        db 120, 104, 24, 8      ; GO!
        db 96, 104, 72, 8       ; TIME OVER
        db 64, 64, 120, 16      ; TARGET nn% HIT (rows 11-12)
        db 48, 120, 152, 8      ; BONUS POINTS = and the points (row 18)
        db 64, 96, 128, 8       ; PERFECT SHOOTER! (row 15)
        db 16, 200, 56, 8       ; the HUD's TARGET (row 29)
tx_list:
        dw bt_tx_PLAYER, bt_tx_READY, bt_tx_GO, bt_tx_OVER, bt_tx_TGT, bt_tx_PTS, bt_tx_PERF, bt_tx_TGTH

tx_draw:                        ; HL -> a text (its line, x, glyphs, 0FEh): over the picture (LMMM, TIMP)
        ld a,(hl)
        ld (bn_y),a
        inc hl
        ld a,(hl)
        ld (bn_x),a
        inc hl
td1:
        ld a,(hl)
        inc hl
        cp 0FEh
        ret z
        cp 0FFh
        jr z,td2
        push hl
        ld c,98h
        call gl_put
        pop hl
td2:
        ld a,(bn_x)
        add a,8
        ld (bn_x),a
        jr td1
gl_put:                         ; A = a glyph, C = the command (98h LMMM TIMP, D0h HMMM): its 8 x 8 from the
        ld b,a                  ; atlas to (bn_x, line bn_y) of the page built
        ld a,c
        ld (bn_gc),a
        ld a,b
        and 31
        add a,a
        add a,a
        add a,a
        ld (bn_gx),a            ; (SX)
        ld a,b
        rlca
        rlca
        rlca
        and 7                   ; (the glyph's row: / 32)
        add a,a
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld de,GL_Y
        add hl,de
        push hl
        ld a,8
        ld l,a
        call set_size
        ld a,(bn_y)
        call pg_de
        ld a,(bn_x)
        ld c,a
        ld a,(bn_gx)
        ld b,a
        pop hl
        ld a,(bn_gc)
        jp vc_cpy
bn_gx:     equ BV+130
bn_gw:     equ BV+131
bn_gc:     equ BV+132

pct_draw:                       ; the percent in red big digits: units col 17, tens 16, hundreds 15 (rows 11-12)
        ld a,136
        ld (bn_x),a
        ld a,(bn_pce)
        call big_red
        ld a,128
        ld (bn_x),a
        ld a,(bn_pce)
        rrca
        rrca
        rrca
        rrca
        call big_red
        ld a,(bn_pce+1)
        or a
        ret z
        ld a,120
        ld (bn_x),a
        ld a,1
big_red:                        ; A's low digit, its two halves at (bn_x, 64) and (bn_x, 72)
        and 0Fh
        add a,a
        ld e,a
        ld d,0
        ld hl,bt_big2
        add hl,de
        ld a,64
        ld (bn_y),a
        ld a,(hl)
        push hl
        ld c,98h
        call gl_put
        pop hl
        inc hl
        ld a,72
        ld (bn_y),a
        ld a,(hl)
        ld c,98h
        jp gl_put

pts_draw:                       ; the points (5 digits, row 18 col 20; the leading zeros blank, the last shown)
        ld b,160
        ld a,120
        ld c,8
        ld d,40
        call rect_bk
        ld a,120
        ld (bn_y),a
        ld a,160
        ld (bn_x),a
        ld hl,(bn_pts)
        ld c,0                  ; (C: a digit shown)
        ld de,10000
        call pd_dig
        ld de,1000
        call pd_dig
        ld de,100
        call pd_dig
        ld de,10
        call pd_dig
        ld c,1
        ld de,1
pd_dig:                         ; HL / DE's digit at bn_x (glyph bt_dig0), HL its rest; bn_x + 8
        ld a,-1
pdd1:
        inc a
        or a
        sbc hl,de
        jr nc,pdd1
        add hl,de
        ld b,a
        or c
        jr z,pdd2
        ld c,1
        push hl
        push bc
        ld e,b
        ld d,0
        ld hl,bt_dig0
        add hl,de
        ld a,(hl)
        ld c,98h
        call gl_put
        pop bc
        pop hl
pdd2:
        ld a,(bn_x)
        add a,8
        ld (bn_x),a
        ret

; --- the HUD's values (opaque on black): HITS (in page 2 too), TIME, the score, the POWER bar
pic_hud:
        ld a,(bn_hon)           ; HITS: tens col 3, units col 4, rows 17-18 (our 112, 120); off: the box empty
        or a
        ld a,(bn_hit)
        ld c,a
        ld a,(bn_hit+1)
        ld b,a
        jr nz,ph1
        ld bc,0FEFEh
ph1:
        ld a,(ix+D_HIT)
        cp c
        jr nz,ph2
        ld a,(ix+D_HIT+1)
        cp b
        jr z,ph3
ph2:
        ld (ix+D_HIT),c
        ld (ix+D_HIT+1),b
        ld a,(bn_pgb)
        call hits_draw
        ld hl,bn_hit2           ; (page 2 the same, for the objects' restores)
        ld a,(hl)
        cp c
        jr nz,ph2b
        inc hl
        ld a,(hl)
        cp b
        jr z,ph3
ph2b:
        ld (bn_hit2),bc
        ld a,2
        call hits_draw
ph3:
        ld a,(bn_t)             ; TIME: cols 27-28 (our line 200)
        bit 7,a
        jr z,ph4
        xor a
ph4:
        cp (ix+D_T)
        jr z,ph5
        ld (ix+D_T),a
        ld b,0
ph4a:
        cp 10
        jr c,ph4b
        sub 10
        inc b
        jr ph4a
ph4b:
        ld c,a
        ld a,200
        ld (bn_y),a
        ld a,216
        ld (bn_x),a
        ld e,b
        ld hl,bt_dig5
        push bc
        call hud_dig
        pop bc
        ld a,224
        ld (bn_x),a
        ld e,c
        ld hl,bt_dig5
        call hud_dig
ph5:
        ld hl,score             ; the score: cols 3-10 of our line 0, the leading zeros blank, two digits at least
        ld b,4
        push ix
        pop de
        ld a,0+D_SC             ; (F6c: z80asm read "ld a,D_SC" as "ld a,d": the record went to IX + its high byte)
        add a,e
        ld e,a
        jr nc,ph5a
        inc d
ph5a:
        push de
        call cmp4
        pop de
        jr z,ph7
        ld hl,score
        ld bc,4
        ldir
        ld a,24
        ld (bn_x),a
        xor a
        ld (bn_y),a
        ld hl,score
        ld b,8                  ; (8 digits, high first)
        ld c,0
ph6:
        ld a,(hl)
        bit 0,b
        jr nz,ph6a
        rrca
        rrca
        rrca
        rrca
ph6a:
        and 0Fh
        ld e,a
        or c
        jr nz,ph6b
        ld a,b
        cp 3                    ; (the last two always shown)
        jr c,ph6b
        push hl
        push bc
        call hud_blank
        pop bc
        pop hl
        jr ph6c
ph6b:
        ld c,1
        push hl
        push bc
        ld hl,bt_dig0
        call hud_dig
        pop bc
        pop hl
ph6c:
        ld a,(bn_x)
        add a,8
        ld (bn_x),a
        bit 0,b
        jr z,ph6d
        inc hl
ph6d:
        djnz ph6
ph7:
        ld a,(bn_en)            ; POWER: (max + 7) / 8 cells from col 13 (our line 200): full, 1-7 points, empty
        cp (ix+D_EN)
        jr nz,ph8
        ld a,(bn_max)
        cp (ix+D_MX)
        ret z
ph8:
        ld a,(bn_en)
        ld (ix+D_EN),a
        ld a,(bn_max)
        ld (ix+D_MX),a
        add a,7
        rrca
        rrca
        rrca
        and 1Fh
        ld b,a
        ld a,104
        ld (bn_x),a
        ld a,200
        ld (bn_y),a
        ld a,(bn_en)
        ld c,a
ph9:
        ld a,c
        ld e,8
        cp 8
        jr nc,ph9a
        ld e,a                  ; (0-7: empty, 1-7 points)
ph9a:
        push bc
        ld hl,bt_bar
        call hud_dig
        pop bc
        ld a,c
        sub 8
        jr nc,ph9b
        xor a
ph9b:
        ld c,a
        ld a,(bn_x)
        add a,8
        ld (bn_x),a
        djnz ph9
        ret
cmp4:                           ; Z when the 4 bytes at HL and DE are equal
        ld b,4
c41:
        ld a,(de)
        cp (hl)
        ret nz
        inc hl
        inc de
        djnz c41
        ret
hud_dig:                        ; HL -> a glyph table, E = its index: opaque at (bn_x, bn_y) of the page built
        ld d,0
        add hl,de
        ld a,(hl)
        ld c,0D0h
        jp gl_put
hud_blank:                      ; a black cell at (bn_x, bn_y) of the page built
        xor a
        ld (bn_clr),a
        ld a,8
        ld l,8
        call set_size
        ld a,(bn_y)
        call pg_de
        ld a,(bn_x)
        ld c,a
        ld a,0C0h
        jp vc_fill
hits_draw:                      ; A = a page; C, B = HITS' tens and units (0FEh: blank): their halves at x 24, 32
        ld (bn_pgb2),a
        ld a,(bn_pgb)
        push af
        ld a,(bn_pgb2)
        ld (bn_pgb),a
        push bc
        ld a,24
        ld (bn_x),a
        ld a,c
        call hd_one
        pop bc
        push bc
        ld a,32
        ld (bn_x),a
        ld a,b
        call hd_one
        pop bc
        pop af
        ld (bn_pgb),a
        ret
bn_pgb2:   equ BV+121
hd_one:
        cp 0FEh
        jr nz,hdo1
        ld a,112
        ld (bn_y),a
        call hud_blank
        ld a,120
        ld (bn_y),a
        jp hud_blank
hdo1:
        add a,a
        ld e,a
        ld d,0
        ld hl,bt_big0
        add hl,de
        ld a,112
        ld (bn_y),a
        ld a,(hl)
        push hl
        ld c,0D0h
        call gl_put
        pop hl
        inc hl
        ld a,120
        ld (bn_y),a
        ld a,(hl)
        ld c,0D0h
        jp gl_put

; --- the screen's helpers
bn_vbl:                         ; the next VBL (the interrupt routine counts them)
        ld a,(vbl_count)
        ld b,a
bv1:
        ld a,(vbl_count)
        cp b
        jr z,bv1
        ret
pal_black:
        ld b,32
        ld hl,0
        jr pal_hl0
pal_text:                       ; black, but RT_W white and RT_R red (msx/rtext.asm's glyphs)
        ld hl,pal_txb
        jr pal_hl
pal_bonus:
        ld hl,PAL_AT
pal_hl:
        ld b,32
pal_hl0:                        ; (the interrupts off for the whole palette: the VDP audit's rule)
        di
        xor a
        out (VDP_CTRL),a
        ld a,080h+16
        out (VDP_CTRL),a
pl1:
        ld a,h
        or l
        jr z,pl2
        ld a,(hl)
        inc hl
pl2:
        out (VDP_PAL),a
        djnz pl1
        ei
        ret
pal_txb:
        ds 2*RT_R, 0
        db RT_RRB, RT_RG, RT_WRB, RT_WG
        ds 30-2*RT_W, 0

bn_zj:                          ; (R6b) HL = msx/far15.asm zj_new or zj_need, C its argument
        ld a,FAR15_BANK
        jp fx_far

bisr_on:                        ; IM 2 with this bank's routine at ISR_RAM (msx/far3.asm fr_isr's)
        di
        ld hl,IM2_TAB
        ld de,IM2_TAB+1
        ld bc,256
        ld (hl),IM2_VEC
        ldir
        ld hl,bisr_rom
        ld de,ISR_RAM
        ld bc,BISR_LEN
        ldir
        ld a,IM2_TAB/256
        ld i,a
        im 2
        ld a,1
        ld (isr_own),a
        ld a,FR_R19S            ; R#19: the effects' last refill (msx/sound.asm pcm_schf)
        out (VDP_CTRL),a
        ld a,080h+19
        out (VDP_CTRL),a
        ld a,016h               ; R#0: G4, IE1 (the effects' line interrupts)
        out (VDP_CTRL),a
        ld a,080h+0
        out (VDP_CTRL),a
        ei
        ret
bisr_rom:                       ; (run at ISR_RAM) a line interrupt: the effects' refill; the VBL: R#2 and R#5
        push af                 ; (the page and the sprite set built), its count, the effects, the music
        push bc
        push de
        push hl
        push ix                 ; (F6c: the effects' refill and the music may leave IX changed; the
                                ; round's code holds a slot or a page's record in it)
        ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1
        in a,(VDP_CTRL)         ; S#1 (the read acknowledges FH)
        ld c,a
        ld b,S1_GAP             ; (no VDP write closer than 21/29 us to the read that took FH: the Hotbit's)
bisg:
        djnz bisg
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 0
        rrc c
        jr nc,bis0
        call pcm_fline
        jr bis1
bis0:
        in a,(VDP_CTRL)         ; S#0: acknowledges VBLANK
        rlca
        jr nc,bis1
        ld a,(FR_R2)
        out (VDP_CTRL),a
        ld a,080h+2
        out (VDP_CTRL),a
        ld a,(BN_R5)
        out (VDP_CTRL),a
        ld a,080h+5
        out (VDP_CTRL),a
        ld hl,vbl_count
        inc (hl)
        call pcm_vbl_go
        call snd_isr
bis1:
        pop ix
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
BISR_LEN:  equ $-bisr_rom

bn_regs:                        ; R#n value pairs (the port's order: value, 80h + n)
        db 022h,081h            ; display off, the VBL interrupt, 16x16 sprites
        db 006h,080h            ; G4 (SCREEN 5), no line interrupt (bisr_on: IE1)
        db 01Fh,082h            ; page 0
        db 000h,087h            ; border colour 0
        db 00Ah,088h            ; sprites off (every target drawn by the VDP), 64K chips
        db 0DFh,085h            ; the sprite set 0: attributes 1EE00h (colours 1EC00h)
        db 003h,08Bh
        db 03Eh,086h            ; the patterns at 1F000h (both sets)
        db 000h,092h            ; R#18 0
        db 000h,097h            ; R#23 0
        db 000h,099h            ; V9958: R#25-R#27 0 (a V9938 has no such registers)
        db 000h,09Ah
        db 000h,09Bh
        db 0FFh
        endif

        include "bonus_tab.inc"
RT_B9:     equ V9K              ; (bn2) rt_vbl: msx/v9k/v9bonus.asm's b9_tv
        include "rtext.asm"
