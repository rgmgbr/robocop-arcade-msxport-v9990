; msx/v9k/v9map4.asm (FAR35, jy2, 2026-12-18): round 4, the junk yard (map 4), on the V9990. The bank lies among the
; blobs, in the room that map 4's data will share (Makefile, --blob FAR35=!...: tools/mkrom.py), so that no bank of
; maps 1 and 2 moves; it is assembled last and calls the other V9990 banks' routines by their labels (farNNx.inc,
; tools/mkrom.py: X30_, X31_, X33_, X34_) through fx_far.
;
; What is here (steps jy2 and jy4): the way into the round, its set and its page 0, its end, the parts of its picture that
; run from a ROM bank.
; - r4_in: the bonus round's end (its rating over, the arcade's $01 sent: msx/far9.asm bn_next through FAR34's fb_end).
;   The bonus round used the whole V9990, so it is set up as at the front's end (FAR30's vb_init: R#6-R#28, map 4's set),
;   the loader's work (msx/v9k/v9load4.asm) left to the text's frames, then the round's text, "Gangsters in junk yard. Mop
;   them up, ROBOCOP.", and the restart into round 4 (st_carry: the score, the lives, the round; the energy and its
;   maximum). MAME (j4r): $01 at 3383, the text's first character at 3399, cleared at 3474 with READY? in that frame.
; - r4_d4i: the same text in a D4 build's start by the 4 key, after the round's set-up (msx/rtext.asm x_rt_intro).
; - r4_end: a round's end, its clear's text typed (FAR34's fl_go): map 2's points, back there (the bonus round next); map
;   4's points (30,000), then the game's end of this build: the front's lasting views back, the record's name entry or the
;   front, as test ROM 54 had it after the bonus round.
; - r4_set: map 4's set at its load (FAR30's mp_stm): the renderer's page 0 copied into segment R4_SEG with map 4's pieces
;   over it (msx/v9k/v9r4.asm), the loader run or left to the texts' frames.
; - r4_rs: a round's or a new life's set-up goes over to that page 0 (ovf_round's scene check); r4_rnd: its end, the tile
;   cache's bookkeeping off (r4_tg), as map 2's M2Y: the boss set lives in its RAM.
; - r4_lcl: a new life's closing (msx/cold_far.asm sd_life).
; - r4_scon, r4_scof: STAGE CLEAR in the arrest (msx/far12.asm).
; - r4_sol, r4_grn, r4_hud, r4_cell: the picture's parts called from page 0: the solids, the hit flash's green copies, the
;   HUD's bottom group by stretch.

V9R5:      equ 0                ; (nf2) 1 in msx/v9k/v9map5.asm (FAR41: round 5), which shares v9load4.asm, v9pic4.asm, v9hud4.asm
V9R7:      equ 0                ; (om2) 1 in msx/v9k/v9map7.asm (FAR45: round 7), which shares v9r4.asm, v9load4.asm, v9pic4.asm, v9hud4.asm

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9mt.inc"
        include "far30x.inc"    ; FAR30's, FAR31's (page 0's), FAR33's and FAR34's own labels
        include "far31x.inc"
        include "far33x.inc"
        include "far34x.inc"
        include "far6x.inc"     ; (FAR6's: TG_AT, TG_GO)
        include "v9ovf.inc"     ; the hit flash's RAM (G_ON)
        include "v9rul4.inc"    ; (jy10) the rules' page
        include "v9ram4.inc"    ; map 4's memory: its page 0, the mapper's segments, the hooks
        include "v9p4.inc"      ; map 4's data in the ROM, its values (tools/v9k/jy4/mkv9p4.py)
        include "v9k4e.inc"     ; its objects drawn by code (tools/v9k/jy3/mkv9map4.py)

R4_TW:     equ 15               ; the VBLs from the black's start to the text's, less one (MAME: 16 frames)
R4_NOKEY:  equ 0FFFFh           ; RTX_KEY = RTX_END = this: no store key left (it ends no chain of fl_key's)

        org FAR_AT
j_r4_in35:   jp r4_in
j_r4_end35:  jp r4_end
j_r4_rnd35:  jp r4_rnd
j_r4_scon35: jp r4t_con         ; (jy10: these two and r4_lcl are a tick's: with the picture's page 0 for them)
j_r4_scof35: jp r4t_cof
j_r4_set35:  jp r4_set
j_r4_d4i35:  jp r4_d4i
j_r4_lcl35:  jp r4t_lcl
r4_jt2: jp r4_rs                ; (msx/v9k/v9ram4.inc: r4_rs35 on)
        jp r4_solb
        jp r4_hud
        jp r4_cell
        jp r4_grn
        jp r4_pats
        jp r4_wpx
        jp r4_wpv
        jp h4_tab
        if (r4_jt2 != r4_rs35) | ($ != r4_tab35+3)
        error "msx/v9k/v9map4.asm: its jump table off msx/v9k/v9ram4.inc"
        endif
        if X30_V9_SEG != R4_RSEG
        error "msx/v9k/v9ram4.inc: R4_RSEG is not msx/v9k/v9boot.asm's V9_SEG"
        endif

r4_f30: ld a,FAR30_BANK         ; HL = a routine of FAR30's, FAR34's (C, DE as given)
        jp fx_far
r4_f34: ld a,FAR34_BANK
        jp fx_far

r4_in:                          ; (page 0 on the BIOS, IM 2 and the bonus round's interrupt routine on; never back)
        di
        in a,(0A8h)             ; page 0 on the renderer's RAM from here to the restart
        or 3
        out (0A8h),a
        call r4_off             ; the V9990's interrupts off (the display is: msx/v9k/v9bonus.asm b9_off)
        ld a,2
        ld (V9_HOLD),a
        xor a
        ld (v9_ready),a
        ld (X34_RTX_MODE),a
        ld a,(vbl_count)
        ld (X34_RTX_T0),a       ; the black's start, for the text's first frame
        ld (X34_RTX_VT),a
        ei                      ; (the sound meanwhile: its routine is in page 3)
        ld hl,X34_fl_v9fr       ; a frame of the V9990's begun with the display off before the palette goes in
        call r4_f34
        ld a,(sh_8)
        push af
        ld a,4                  ; map 4's set, as at the front's end (msx/v9k/v9boot.asm v9b_fend), its store's keys left
        ld (v9_mreq),a          ; out (fl_go's way: r0_stload's jump on a RET)
        ld hl,(r0_stload+1)
        ld (X34_RTX_JSV),hl
        ld a,0C9h
        ld (X34_RTX_RET),a
        ld hl,X34_RTX_RET
        ld (r0_stload+1),hl
        ld hl,X30_vbi1          ; (vb_init without the soft reset: power-on's only, TM3B)
        call r4_f30
        ld hl,(X34_RTX_JSV)
        ld (r0_stload+1),hl
        pop af
        call map8
        ld a,4
        ld (st_map),a           ; (the text's, rt_text)
        ld hl,ld_key            ; the loader's turns in the text's frames: r0_stkey, which FAR34's fl_key calls for a key
        ld (r0_stkey+1),hl      ; (RTX_KEY below RTX_END: one always left)
        ld hl,0
        ld (X34_RTX_KEY),hl
        inc hl
        ld (X34_RTX_END),hl
        call r4_text
        ld hl,X31_st_key
        ld (r0_stkey+1),hl
r4i1:   call ld_go              ; what is left of it (an attack's press ends the text early)
        jr z,r4i1
        call r4_pats            ; the layers' patterns, where T was
        ld hl,X34_fl_hook       ; map 2's shutters on
        call r4_f34
        ld hl,score             ; st_carry: the score, the lives, the next round (msx/far2.asm fg_next)
        ld de,st_carry
        ld bc,4
        ldir
        ld a,(lives)
        ld (de),a
        inc de
        ld a,(st_round)
        inc a
        ld (de),a
        ld a,4                  ; the front's mode 2: the next round (FAR34's fl_rs: st_carry, the energy and its maximum
        ld (X34_RTX_MODE),a     ; kept)
        ld hl,X34_fl_rs
        ld a,FAR34_BANK
        jp far_go

r4_ob:  ld a,(st_map)           ; (nf2; om2: one routine) HL = the entry that calls it, its first work: on map 4 back; on map 3, 5 the same entry
r4_oc:  cp 4                    ; of that round's own bank (msx/v9k/v9map5.asm, v9map7.asm: the same table at the same places), and this one is
        ret z                   ; left. (r4_oc: A = the map; DE spent)
        pop de
        jp r4_od                ; (oc2: at the bank's end, so that what round 4 runs of this bank stays at its place)
        ds 8, 0

r4_off:                         ; the V9990's interrupts off, its flags cleared
        ld a,9
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        ret

r4_text:                        ; round 4's text typed on T (layer A's bitmap, lines 16-231: msx/v9k/v9text.asm), from the
        ld hl,X34_fl_tsn        ; VBL RTX_T0 + R4_TW + 1 on; the display off and map 4's pens back after it. T covers the
        call r4_f34             ; front's patterns, none of the store's rows
        ld hl,X34_fl_ton
        call r4_f34
        ld c,R4_TW
        ld hl,X34_fl_wait
        call r4_f34
        ld c,1
        ld hl,X34_fl_text
        call r4_f34
        ld hl,X34_fl_step       ; (its last VBL shown)
        call r4_f34
        ld hl,X34_fl_dofw       ; (EQ1) a whole frame of the V9990's with the display off before T's pens and scroll change
        call r4_f34
        ld hl,R4_NOKEY
        ld (X34_RTX_KEY),hl
        ld (X34_RTX_END),hl
        ld hl,X34_fl_treg
        jp r4_f34

r4_pats:                        ; both layers' patterns from their segments: A 00000h, B 40000h
        xor a
        call r4_wad
        ld a,R4_FSEG0
        ld b,V4_FRO0_N/1024
        call r4po
        ld a,R4_FSEG1
        ld b,V4_FRO1_N/1024
        call r4po
        ld a,4
        call r4_wad
        ld a,R4_BSEG
        ld b,V4_BAC0_N/1024
r4po:   ld hl,R4_WIN            ; A = a segment, B = the KB: through page 1, a KB a turn, the interrupts' state kept
r4po1:  push bc
        ld d,a
        ld a,i
        push af
        ld a,d
        di
        ld bc,V9_VRAM
        ld e,4
        call M4O1
        pop af
        jp po,r4po2
        ei
r4po2:  ld a,d
        pop bc
        djnz r4po1
        ret
        if (V4_FRO0_N & 1023) | (V4_FRO1_N & 1023) | (V4_BAC0_N & 1023)
        error "msx/v9k/v9map4.asm: r4_pats sends whole KB"
        endif
r4_wad: ld d,a                  ; the VRAM's write address A:0000h, the run whole, the interrupts' state kept
        ld a,i
        ld a,d
        ld de,0
        jp pe,r0_wadr           ; (on: with its DI and EI)
        jp r0_wadri

r4_d4i: ld hl,r4_d4i35          ; (map 3's, map 5's: r4_ob)
        call r4_ob
                                ; (D4: the round's set-up done, page 0 on the BIOS) the text when D4's start owes it
        in a,(0A8h)             ; (RTX_MODE 8: FAR34's fl_d4s); by play it was typed before the restart
        push af
        or 3
        out (0A8h),a
        ld a,(X34_RTX_MODE)
        cp 8
        jr nz,r4d9
        xor a
        ld (X34_RTX_MODE),a
        ld a,(vbl_count)
        ld (X34_RTX_T0),a
        ld (X34_RTX_VT),a
        ld hl,R4_NOKEY
        ld (X34_RTX_KEY),hl
        ld (X34_RTX_END),hl
        call r4_text
        call r4_pats            ; what T took: the front's patterns, the names, the rings' columns at the camera again
        di
        call r4_names
        call r4_ce
        ld hl,RING_F            ; (RING_B after it)
        ld b,128
r4d1:   ld (hl),0FFh
        inc hl
        djnz r4d1
        ld a,1
        ld (cq_more),a
        call r0_colsq
        call r0_colsw
        ei
r4d9:   pop af
        out (0A8h),a
        ret

r4_end:                         ; (FAR34's fl_go: the clear's text over, the display black; page 0 on its RAM, IM 2)
        ld a,(st_map)
        cp 4
        jr z,r4e4
        ld hl,X34_fl_award      ; map 2's points; back: the bonus round
        jp r4_f34
r4e4:   ld a,MQ_STOP            ; (jy9) map 4's: the arcade's $01 as the texts' black begins (as msx/far9.asm bn_next)
        ld (mus_q),a
        ld a,3                  ; 30,000 (msx/far2.asm award_tab; fl_award gives st_map x 10,000)
        ld (st_map),a
        ld hl,X34_fl_award
        call r4_f34
        ld a,4
        ld (st_map),a
        ld hl,r4_in35           ; (nf2) the next round: map 3's text, its set, its restart (msx/v9k/v9map5.asm; never back). Test ROM
        ld a,FAR41_BANK         ; 56 went to the record's name entry or the front from here: round 5's end does now (its r4_end)
        jp far_go

r4_set: ld hl,r4_set35          ; (map 3's, map 5's: r4_ob)
        ld a,(v9_map)
        call r4_oc
                                ; (FAR30's mp_stm, page 0 on the renderer's RAM, map 4's sites written) map 4's page 0: the
        ld hl,0                 ; renderer's copied into segment R4_SEG, 2 KB a turn
        ld de,4000h
        ld b,8
r4s1:   push bc
        ld bc,0800h
        call m4_cp9
        pop bc
        djnz r4s1
        ld hl,r4_ovl            ; its pieces over it (msx/v9k/v9r4.asm)
        call m4_lay
        ld hl,FAR_AT            ; the machines' (step jy6) and the arena's (step jy7)
        ld a,FAR38_BANK
        call fx_far
        ld hl,FAR_AT
        ld a,FAR39_BANK
        call fx_far
        ld hl,r4_rulf           ; (jy10) the rules' page (msx/v9k/v9rul4.inc)
        ld a,FAR36_BANK
        call fx_far
        ld de,M4_GMAP1          ; the hit flash's tables (GT0: r4_grn's, when it is first asked for)
        ld b,GT1/256+40h
        call r4_gt
        ld de,M4_GMAP2
        ld b,GT2/256+40h
        call r4_gt
        ld de,M4_GMAP3
        ld b,GT3/256+40h
        call r4_gt
        ld hl,r4_ldi            ; the loader (msx/v9k/v9load4.asm)
        ld de,R4_LD
        ld bc,r4_lde-r4_ldi
        ldir
        ld hl,ld_main
        ld (R4_LDS-2),hl
        ld hl,(r0_stload+1)     ; its work left to a text's frames (r4_in, as it leaves the store's keys)?
        ld de,X34_RTX_RET
        or a
        sbc hl,de
        ld a,0FBh               ; (EI)
        jr z,r4s4
        ld a,i                  ; no: all of it now
        ld a,0
        jp po,r4s5
        ld a,0FBh
r4s5:   ld (ld_ei),a
r4s6:   call ld_go
        jr z,r4s6
        jp r4_pats
r4s4:   ld (ld_ei),a
        ret
r4_gt:  push bc                 ; DE = 16 pens: the table of a byte's two pens at page B of segment R4_SEG (through page 1)
        ld hl,R4_LDR
r4g1:   ld a,l
        rrca
        rrca
        rrca
        rrca
        call r4_gp
        add a,a
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,l
        call r4_gp
        or c
        ld (hl),a
        inc l
        jr nz,r4g1
        pop de
        ld e,l                  ; (0)
        ld bc,256
        jp m4_cp9
        include "v9lay4.inc"
r4_gp:  push hl                 ; A = DE's entry A mod 16
        and 0Fh
        ld l,a
        ld h,0
        add hl,de
        ld a,(hl)
        pop hl
        ret
        if R4_LDR & 255
        error "msx/v9k/v9map4.asm: r4_gt builds its table on a page"
        endif

r4_rs:  ld hl,r4_rs35           ; (map 3's, map 5's: r4_ob)
        call r4_ob
                                ; (M4_RS: FAR30's ovf_round, the interrupts off, page 0 on V9_SEG) the round's set-up goes on in
        ld hl,2F00h             ; map 4's page 0: the renderer's state as v9b_rclr and v9s_round have made it,
        ld de,6F00h
        ld bc,1100h
        call m4_cp9
        ld hl,v9_mreq           ; the map's (MV),
        ld de,v9_mreq+4000h
        ld bc,MV_AT+MT_LEN9-v9_mreq
        call m4_cp9
        ld hl,OVL0              ; the set-up's routines (rs_copy)
        ld de,OVL0+4000h
        ld bc,M4_LE+60h-OVL0
        call m4_cp9
        ld hl,X34_fl_unhk       ; map 2's shutters' hooks off in the renderer's own page 0, where the next game starts (this
        call r4_f34             ; set-up comes back through its copy: RTX_R's, whose v9_round ends with FAR34's m2_rnd, m4_rnd)
        ld hl,r0_mul16
        ld de,r0_mul16+4000h
        ld bc,3
        call m4_cp9
        ld a,R4_SEG
        out (0FCh),a
        ld hl,KEYMAP            ; no cell in a slot
        ld de,KEYMAP+1
        ld bc,M4_HR-KEYMAP-1
        ld (hl),0
        ldir
        ld hl,G_RAM             ; no hit flash, no green copy
        ld de,G_RAM+1
        ld bc,GT1-G_RAM-1
        ld (hl),0
        ldir
        ld hl,XS_BB
        ld de,XS_BB+1
        ld bc,V9R_AT-XS_BB-1
        ld (hl),0
        ldir
        ld hl,M4_VAR
        ld de,M4_VAR+1
        ld bc,M4_VAR_N-1
        ld (hl),0
        ldir
        ld hl,M2_LOW0           ; map 2's HUD's variables (the stretches', m2_hud's)
        ld de,M2_LOW0+1
        ld bc,X31_scn_check-M2_LOW0-1
        ld (hl),0
        ldir
        ld hl,R4_WM             ; the slots' copies: DY's high byte, the write mask
        ld (CMDB+14),hl
        ld hl,1536
        ld (CMDB+6),hl
        ld hl,0
        ld (CMDB+4),hl
        ld a,0FFh
        ld (M2_STCUR),a
        ld (m4_gt0),a
        call H4_RND
        ld hl,v9zero            ; entry 17 black until r4_rnd: v9_round's end shows it, the display off, for a line (R#15
        call r4_p17             ; 17: map 1's black, a dark red here)
        call m4_cam
        jp m4_scn

r4_p17: ld a,14                 ; (the interrupts off) the palette's entry 17 from HL
        out (V9_SEL),a
        ld a,17*4
        out (V9_REG),a
        ld bc,3*256+V9_PALP
        otir
        ret
r4_rnd:                         ; (FAR34's m4_rnd: v9_round's end, the interrupts off; the backdrop is entry 0 again)
        ld hl,1*256+38          ; (fx58) the police car's light: its second picture (an_phase 1) for the first 38 ticks (an_tick;
        ld (an_tick),hl         ; msx/v9k/v9gate4.asm ex4_step), after an_init's own (msx/gameinit_far.asm)
        ld a,(sh_8)
        push af
        ld a,(v9_hbank)
        call map8
        ld hl,08000h+V9_PAL+3*17
        call r4_p17
        pop af
        call map8
r4_tg:                          ; The V9958's tile cache keeps no books on this map (msx/far6.asm's M2Y for map 2, whose place
        ld a,(ED_PH)            ; in page 1's RAM copy this takes): tc_get and the held slots of a motorcycle or a drum
        or a                    ; (msx/bikevdp.asm bk_slot) write FFh into tc_slot by the tiles that tc_tile names, and the
        ret nz                  ; boss set lives in both tables' RAM (msx/boss4.asm B4, R_BLK). In the MSX2 edition a
        ld a,(cpu_r8)           ; motorcycle that came into the fight hung the machine so (msx/far10.asm qt_boss); here the
        or a                    ; enemies still waiting do come. From the round's start tc_tile names no tile and tc_get
        ret z                   ; returns at once; off this map its first call puts its own 3 bytes back. (A new life in the
        ld hl,r4_tgi            ; fight: on already, and the riders' blocks are in tc_tile)
        ld de,X6_TG_AT
        ld bc,r4_tge-r4_tgi
        ldir
        ld hl,tc_tile
        ld de,tc_tile+1
        ld bc,2*TC_SLOTS-1
        ld (hl),0FFh
        ldir
        ld hl,X6_TG_GO
        ld (tc_get+1),hl
        ld a,0C3h               ; (jp nn; the interrupts are off)
        ld (tc_get),a
        ret
r4_tgi: ld a,(st_map)           ; (msx/far6.asm tgi_img with this map's number)
        cp 4
        ret z
        ld a,i                  ; (P/V: the interrupts' state)
        di
        ld hl,tc_slot           ; (tc_get's own first instruction)
        ld (tc_get+1),hl
        ld a,021h
        ld (tc_get),a
        jp po,tc_get
        ei
        jp tc_get
r4_tge:
        if X6_TG_AT+r4_tge-r4_tgi > rs_s8
        error "msx/v9k/v9map4.asm: r4_tgi past robo_sprites' room (msx/far6.asm TG_AT)"
        endif
r4_names:                       ; (the interrupts off) both layers' names 0 (7C000h-7FFFFh: pattern 0, blank): LMMV over
        call r4_ce              ; layer B's space of P1's commands (msx/v9k/v9boot.asm vfc's: x 512 on, line 1920)
        ld a,32
        out (V9_SEL),a
        ld hl,r4_ncmd
        ld bc,21*256+V9_REG
        otir
        ret
r4_ce:  ld hl,X34_fl_ce
        jp r4_f34
r4_ncmd:
        dw 0,0, 512,1920, 256,128       ; SX, SY, DX, DY, NX, NY
        db 0, 0Ch                       ; ARG, LOP (the source)
        dw 0FF00h, 0, 0                 ; WM (layer B's half), FC (0), BC
        db 20h                          ; LMMV

r4t_con:                        ; (jy10) a tick's calls: page 0 on the picture's segment, then on the rules' again (msx/v9k/v9rul4.inc)
        ld de,r4_scon
        jr r4t_g
r4t_cof:
        ld de,r4_scof
        jr r4t_g
r4t_lcl:
        ld hl,r4_lcl35          ; (map 3's, map 5's: r4_ob)
        call r4_ob
        ld de,r4_lcl
r4t_g:  push de
        call T4_09
        pop hl
        call jp_hl
        jp T4_15
r4_lcl: ld a,FAR37_BANK         ; (msx/cold_far.asm sd_life, on map 4) a new life's closing (msx/v9k/v9shut4.asm sh_lcl)
        ld hl,FAR_AT+3
        jp fx_far

r4_scon:                        ; (msx/far12.asm's state 2, with the jingle $3B) STAGE CLEAR on: FAR34's sc_hud asks clr_ev 4
        ld a,4                  ; (map 1's and 2's events sent before it: the arrest keeps its own time)
        ld (clr_ev),a
        ld hl,X34_sc_arm
        jp r4_f34
r4_scof:                        ; (its state 3's end) off: the HUD's call back, its three entries the map's with the next picture
        ld a,4                  ; (m4_wpx)
        ld (m4_scr),a
        ld hl,X34_sc_off
        jp r4_f34

        include "v9r4.asm"      ; map 4's page 0
        include "v9load4.asm"   ; its loader
        include "v9pic4.asm"    ; the picture's parts in this bank
        include "v9hud4.asm"    ; the HUD by stretch
        include "T4_M4_GMAP1.inc"       ; the hit flash's pens by the piece's bank (r4_set: GT1-GT3)
        include "T4_M4_GMAP2.inc"
        include "T4_M4_GMAP3.inc"
q4_rfl:                        ; (hw61r) v9pic4.asm's q4o3 goes on here (the HUD's pens stand on 64 bytes, and nothing fits before them): IX -> a
        ld a,(ix+SO_TYPE)       ; crate, a drum or a pickup at its anchor, C its index: its record. The sniper's rifle (msx/far10.asm x_rfly)
        and 15                  ; flies up from the walkway as high as the top HUD band, whose lines have the HUD's colours in bank 2, the
        cp 5                    ; rifle's own bank: up there it goes through M4_TMAP into bank 1 as RoboCop does (msx/v9k/v9r4.asm m4_robo;
        jp nz,q4_rec            ; r4_grn sees to each piece's line)
        ld hl,(ay16)
        ld de,-M4_TMAP_Y-8      ; (its pieces begin 7 lines above its place)
        add hl,de
        ld a,h
        and 80h
        ld (G_ON),a
        ld a,5
        call q4_rec
        xor a
        ld (G_ON),a
        ret
r4_od:  push hl                 ; (r4_oc: A = the map) FAR41 on map 3, FAR45 on map 5, (oc2) FAR50 on map 6 (msx/v9k/v9map8.asm), (ot2) FAR54 on map 7
        ld hl,r4_odt-3          ; (msx/v9k/v9map9.asm)
        add a,l
        ld l,a
        ld a,(hl)
        pop hl
        jp fx_far
r4_odt: db FAR41_BANK, 0, FAR45_BANK, FAR50_BANK, FAR54_BANK
        if (r4_odt-3)/256 != (r4_odt+4)/256
        error "msx/v9k/v9map4.asm: r4_odt over a page's end"
        endif
r4_x:                           ; FAR35's end
