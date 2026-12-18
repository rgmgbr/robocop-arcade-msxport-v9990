; msx/v9k/v9map4.asm (FAR35, jy2, 2026-12-18): round 4, the junk yard (map 4), on the V9990. The bank lies among the
; blobs, in the room that map 4's data will share (Makefile, --blob FAR35=!...: tools/mkrom.py), so that no bank of
; maps 1 and 2 moves; it is assembled last and calls the other V9990 banks' routines by their labels (farNNx.inc,
; tools/mkrom.py: X30_, X31_, X33_, X34_) through fx_far.
;
; What is here: the way into the round, its end, and what its rules need of the renderer while its pictures are still to
; come (the round runs on map 2's set with both layers empty: RoboCop, his shots, the HUD and what map 2's set holds of
; the objects show; the rest is black).
; - r4_in: the bonus round's end (its rating over, the arcade's $01 sent: msx/far9.asm bn_next through FAR34's fb_end).
;   The bonus round used the whole V9990, so it is set up as at the front's end (FAR30's vb_init: R#6-R#28, map 4's set:
;   the palette, the patterns), the store's keys (the sprites' cells) left to the text's frames, then the round's text,
;   "Gangsters in junk yard. Mop them up, ROBOCOP.", and the restart into round 4 (st_carry: the score, the lives, the
;   round; the energy and its maximum). MAME (j4r): $01 at 3383, the text's first character at 3399, cleared at 3474 with
;   READY? in that frame.
; - r4_d4i: the same text in a D4 build's start by the 4 key, after the round's set-up (msx/rtext.asm x_rt_intro).
; - r4_end: a round's end, its clear's text typed (FAR34's fl_go): map 2's points, back there (the bonus round next); map
;   4's points (30,000), then the game's end of this build: the front's lasting views back, the record's name entry or the
;   front, as test ROM 54 had it after the bonus round.
; - r4_set: map 4's own sites in page 0, after its set's load (FAR30's mp_stm).
; - r4_rnd: a round's or a new life's start: both layers' names empty, and at the round's the tile cache's bookkeeping off
;   (r4_tg), as map 2's M2Y: the boss set lives in its RAM.
; - r4_lcl: a new life's closing (msx/cold_far.asm sd_life).
; - r4_scon, r4_scof: STAGE CLEAR in the arrest (msx/far12.asm).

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

R4_TW:     equ 15               ; the VBLs from the black's start to the text's, less one (MAME: 16 frames)
R4_NOKEY:  equ 0FFFFh           ; RTX_KEY = RTX_END = this: no store key left (it ends no chain of fl_key's)
R4_IT0:    equ 4                ; T's name rows under round 4's text: lines 58, 74 and 90 of the display, T's rows 5-10
R4_IT1:    equ 10
R4_IBLK:   equ 64+32*R4_IT0     ; the black pattern of T's other rows (row R4_IT0's first, as FAR34's FL_IBLK)
R4_IK1:    equ 16*((16+8*R4_IT1+8-16)/16+1)     ; the first key of the store's rows past them (96)

        org FAR_AT
j_r4_in35:   jp r4_in
j_r4_end35:  jp r4_end
j_r4_rnd35:  jp r4_rnd
j_r4_scon35: jp r4_scon
j_r4_scof35: jp r4_scof
j_r4_set35:  jp r4_set
j_r4_d4i35:  jp r4_d4i
j_r4_lcl35:  jp r4_lcl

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
        ld c,R4_TW
        call r4_text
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

r4_off:                         ; the V9990's interrupts off, its flags cleared
        ld a,9
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        ret

r4_text:                        ; C = the VBLs to wait after RTX_T0: round 4's text typed on T (layer A's bitmap,
        push bc                 ; msx/v9k/v9text.asm), the store's keys in its frames (FL_KEYS each) and after it, the
        ld hl,X34_fl_tsn        ; display off and map 4's pens back. T covers the store's rows 0-13: T's rows without
        call r4_f34             ; glyphs on one black pattern free the keys from R4_IK1 on (round 2's way, fl_tfree; its
        call r4_tfree           ; third line is past round 2's rows, and fl_key's chain knows those: one range here, its
        ld hl,X34_fl_ton        ; end one key short of the store's, where a chain would start)
        call r4_f34
        ld hl,R4_IK1
        ld (X34_RTX_KEY),hl
        ld hl,(V9_STEND)
        dec hl
        ld (X34_RTX_END),hl
        pop bc
        ld hl,X34_fl_wait
        call r4_f34
        ld c,1
        ld hl,X34_fl_text
        call r4_f34
        ld hl,X34_fl_step       ; (its last VBL shown)
        call r4_f34
        ld hl,X34_fl_doff
        call r4_f34
        call r4_keys            ; the keys left when an attack's press ended the text early
        ld hl,0                 ; those under the text
        ld (X34_RTX_KEY),hl
        ld hl,R4_IK1
        ld (X34_RTX_END),hl
        call r4_keys
        ld hl,(V9_STEND)        ; the store's last
        ld (X34_RTX_END),hl
        dec hl
        ld (X34_RTX_KEY),hl
        call r4_key
        ld hl,R4_NOKEY
        ld (X34_RTX_KEY),hl
        ld (X34_RTX_END),hl
        ld hl,X34_fl_treg
        jp r4_f34
r4_keys:
        call r4_key
        jr c,r4_keys
        ret
r4_key: ld a,(sh_8)             ; one key (FAR34's fl_key: C, NC none left), the caller's bank at 8000h kept
        push af
        ld hl,X34_fl_key
        call r4_f34
        ex af,af'
        pop af
        call map8
        ex af,af'
        ret

r4_tfree:                       ; T's name rows 0-26 but R4_IT0-R4_IT1 on the black pattern R4_IBLK (FAR34's fl_tfree)
        ld de,0C000h            ; (7C000h: layer A's names, 128 bytes a row)
        ld bc,27*256            ; (C the row)
r4tf1:  ld a,c
        cp R4_IT0
        jr c,r4tf2
        cp R4_IT1+1
        jr c,r4tf4
r4tf2:  push bc
        ld a,7
        di
        call r0_wadri
        ei
        ld b,32
r4tf3:  ld a,R4_IBLK & 0FFh
        out (V9_VRAM),a
        ld a,R4_IBLK/256
        out (V9_VRAM),a
        djnz r4tf3
        pop bc
r4tf4:  ld hl,128
        add hl,de
        ex de,hl
        inc c
        djnz r4tf1
        ret

r4_d4i:                         ; (D4: the round's set-up done, page 0 on the BIOS) the text when D4's start owes it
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
        ld c,R4_TW
        call r4_text
        di
        call r4_names           ; T's names off
        ei
        call r4_ce
r4d9:   pop af
        out (0A8h),a
        ret

r4_end:                         ; (FAR34's fl_go: the clear's text over, the display black; page 0 on its RAM, IM 2)
        ld a,(st_map)
        cp 4
        jr z,r4e4
        ld hl,X34_fl_award      ; map 2's points; back: the bonus round
        jp r4_f34
r4e4:   ld a,3                  ; map 4's: 30,000 (msx/far2.asm award_tab; fl_award gives st_map x 10,000)
        ld (st_map),a
        ld hl,X34_fl_award
        call r4_f34
        ld a,4                  ; (the record's RD)
        ld (st_map),a
        di
        call r4_off
        xor a                   ; no map's set is loaded for the next game: map 1's whole (msx/v9k/v9rset.asm v9_mapset)
        ld (v9_map),a
        ld (v9_stmap),a
        ld a,2
        ld (V9_HOLD),a
        ei
        ld hl,X34_m2_vpon       ; the front's lasting views, which the play overwrote
        call r4_f34
        ld hl,X34_m2_rec        ; the record's name entry or the front (never back)
        ld a,FAR34_BANK
        jp far_go

r4_set:                         ; (FAR30's mp_stm, page 0 on its RAM) map 4's values of the sites that map 2's MT filled:
        ld hl,X31_m4cam         ; the boss's phases hidden from the picture (msx/v9k/v9ovf.asm m4cam, m4scl),
        ld (X31_mp_cam+1),hl
        ld hl,X31_m4scl
        ld (X31_mp_scl+1),hl
        ld hl,X31_m4skc         ; one scene (m4skc), past map 2's van (FAR33's m4_chkv),
        ld (X31_mp_skc+1),hl
        ld (X31_mp_skj+1),hl
        ld hl,X33_m4_chkv
        ld (X31_m4skh+1),hl
        xor a                   ; and no column of map 2's layers (the counts in C: msx/v9k/v9r.asm cq_all)
        ld (X31_mp_fcn+1),a
        ld (X31_mp_bcn+1),a
        ret

r4_rnd:                         ; (FAR34's m4_rnd: v9_round's end, the interrupts off) both layers empty
        xor a
        ld (COLQ),a
        call r4_names
        call r4_ce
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
        dw 0FFFFh, 0, 0                 ; WM, FC (0), BC
        db 20h                          ; LMMV

r4_lcl:                         ; (msx/cold_far.asm sd_life, on map 4) a new life's closing: FAR30's v9b_lclose as far as
        ld hl,X30_lc_keep       ; its compose, then map 2's (FAR34's m2_lcl). On map 2 that one comes from the first
        call r4_f30             ; mul16 of the compose, which reads map 1's column stream: past the stream's last column
        ld hl,(camxw)           ; (this map's boss's arena, world columns 224-255) it calls none, and map 1's rows went
        ld (X30_V9_CAM),hl      ; over the window with the store's cells in them
        ld hl,0
        ld (X30_VS_CUNST),hl
        xor a
        ld (X30_V9_CRDY),a
        ld (X30_vcl_h),a
        ld a,(V9_VBL)
        ld (X30_vo_t0),a
        ld a,(vbl_count)        ; the last picture shown (its upload done), 60 frames at most
        ld c,a
        ld b,60
r4l1:   ld a,(X30_VO_RDY)
        or a
        jr z,r4l2
        ld a,(vbl_count)
        cp c
        jr z,r4l1
        ld c,a
        djnz r4l1
r4l2:   push hl                 ; m2_lcl drops its own call's 2 words and 4 more (the compose's), and returns to sd_life
        push hl
        push hl
        push hl
        ld a,FAR34_BANK
        ld hl,X34_m2_lcl
        jp fx_far

r4_scon:                        ; (msx/far12.asm's state 2, with the jingle $3B) STAGE CLEAR on: FAR34's sc_hud asks clr_ev 4
        ld a,4                  ; (map 1's and 2's events sent before it: the arrest keeps its own time)
        ld (clr_ev),a
        ld hl,X34_sc_arm
        jp r4_f34
r4_scof:                        ; (its state 3's end) off: the HUD's call back
        ld hl,X34_sc_off
        jp r4_f34
r4_x:                           ; FAR35's end: the bank's rest is free for map 4's drawing
