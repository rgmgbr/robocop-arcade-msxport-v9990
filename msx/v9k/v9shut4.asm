; msx/v9k/v9shut4.asm (FAR37, jy4, 2026-12-18): round 4's (map 4, the junk yard) changes of the screen: the round's opening
; (PLAYER 1 READY?, the window), a new life's closing and opening, the round's end's closing, the game over. The bank lies
; among the high blobs (Makefile: --blobhi FAR37=!...), after FAR36.
;
; The shutter is the arcade's as maps 1 and 2 have it (msx/v9k/v9boot.asm, msx/v9k/v9text.asm: the same lines in the same
; frames): layer A shows D, a bitmap of its own patterns, over the play's own layer B; the openings copy C's lines (layer A's
; view, composed from its names) into a black D, the closings blacken D's lines (D the view); each shown sprite stands on a
; masked cell whose lines come and go with D's. What is this map's own:
; - D is layer A's lines 224-435 (patterns 896 on), C layer B's half's lines 64-275: free places, so no key of the store has to
;   be sent again. The V9990 works with a half of its memory by a write mask: s4_go writes it by the destination's half.
; - D's names lie on the 27 name rows right after the view's last one (m4_sv the first, mod 64), which the view does not show:
;   they are written before D is shown and the rows' own names put back after it, so nothing races the beam at either
;   switch. The front fills its 64 rows, so the rows' first 32 names are kept meanwhile in layer B's half (lines 40-63).
; - D's black is pen 7 (pen 3 in the last scene, whose entry 7 is a tan): bank 0 has no entry that is black in every scene.
;   Both are within a step of black; the entry is black while the window moves (s4_kblk, s4_krst).
; - (nf2) Round 5 (map 3, the narcotics factory) uses this bank too: D's places are the same there, C's and the kept names' are further down
;   (its walls take the patterns up to line 159: m4_wc, m4_ws, msx/v9k/v9ram5.inc), its black pen is by the scene (n5_pens).
; - The compose reads each row's names at once and sends a command for each run of names that stand side by side in the patterns
;   too, from page 0's RAM (the R800 reads the cartridge slowly): the front is full here.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9mt.inc"
        include "far30x.inc"
        include "far31x.inc"
        include "far34x.inc"
        include "v9ovf.inc"
        include "v9ram4.inc"    ; map 4's memory: its page 0, the mapper's segments, the hooks
        include "v9rul4.inc"    ; (jy10) the rules' page
        include "v9ram5.inc"    ; (nf2) map 3's places
        include "v9p4.inc"      ; map 4's data in the ROM, its values

V9R7:      equ 0                ; (om4c) msx/v9k/v9hud4q.asm: rounds 4's and 5's here, round 7's in FAR49
S4_D:      equ 224              ; D's first line (layer A's half)
S4_DPAT:   equ S4_D/8*32
S4_C:      equ 64               ; C's (layer B's half)
S4_SV:     equ 40               ; the names kept: layer B's half, from this line on
S4_NR:     equ 27               ; D's name rows
S4_NAM:    equ 1920             ; layer A's names' first line in layer B's half
S4_CB:     equ RTXRAM           ; a command's 21 registers, R#32-R#52
S4_NB:     equ M4_L1            ; the compose's: a row's 33 names
S4_W1:     equ M4_L1            ; the sprites' walk's code (m4_walk's lists are made again in every picture)
S4_W2:     equ HYS              ; (map 1's overlay's, free here)
S4_KSW:    equ SWRAM-6          ; entry n's 3 bytes in the blank's scene run at S4_KSW + 3 n (its entries 3-15)
S4_SAT:    equ 0FE00h           ; the sprite table's address (with 3 above it)
S4_USE:    equ LINECNT          ; FAR30's VO_USE (msx/v9k/v9boot.asm): a byte a cell, 1 in use
S4_FC:     equ 3C4Bh            ; and its vo_fc: the next masked cell to try

        org FAR_AT
        jp sh_pic               ; (page 0's m4_w) after each picture out of the play
        jp sh_lcl               ; (FAR35's r4_lcl: msx/cold_far.asm sd_life) a new life's closing
        jp r4_hudq              ; (page 0's m4_hfx) a changed HUD
        if $ != r4_hudq37+3
        error "msx/v9k/v9shut4.asm: r4_hudq off msx/v9k/v9ram4.inc"
        endif

sh_pic: ld hl,8                 ; the picture's caller in msx/game.asm: [SP+8] (fx_far's return and bank, msx/frame.asm's
        add hl,sp               ; picture's return and slot under it)
        ld e,(hl)
        inc hl
        ld d,(hl)
        push hl
        ld hl,go_v9op
        or a
        sbc hl,de
        pop hl
        jr nz,shp1
        ld (hl),go_v9oq/256     ; the round's first picture: its opening, then past FAR30's
        dec hl
        ld (hl),go_v9oq&255
        jp sh_open
shp1:   push hl
        ld hl,mn_pic+3
        or a
        sbc hl,de
        pop hl
        ret nz
        ld a,(V9_HOLD)
        or a
        jr z,shp2
        ld (hl),mn_lq/256       ; a new life's first picture (the closing held the display): its opening, then past FAR30's
        dec hl
        ld (hl),mn_lq&255
        call sh_lopen           ; (jy8: and on: an end asked in the closing's tick, F5 held, is this map's too, not map 1's)
shp2:   ld a,(flow)             ; the last picture: the game over, the round's end (neither comes back)
        cp FL_OVER
        jp z,sh_over
        or a
        ret z

; --- the round's end: its closing with STAGE CLEAR's jingle over (its $30 with the first rows), then FAR34's fl_go past its own
; closing (the clear's text, the points: FAR35's r4_end)
sh_end: call s4_e9              ; (ot2: s4_rdyw; round 9's end goes its own way there)
        call s4_show
        xor a
        call s4_rows
        xor a
        ld (COLQ),a
        ld b,3                  ; the last rows' frame and two more whole
she1:   push bc
        call s4_frm
        pop bc
        djnz she1
        di
        call s4_doff
        call s4_ioff
        ld a,2                  ; out of the play (no line's work, no picture waiting)
        ld (V9_HOLD),a
        ei
        ld c,5                  ; (oc2b) map 6: a whole frame off, then layer A out of the big robots' bank: the texts' pens are the walk's
        call s8_win
        ld hl,X34_sc_rest       ; STAGE CLEAR's colours back (the display black)
        call s4_f34
        call s4_seg8
        ld hl,X34_flg_e2
        ld a,FAR34_BANK
        jp far_go

; --- the game over (msx/v9k/v9boot.asm v9b_over, msx/v9k/v9text.asm m2_over): the last picture held 2 s, the shutter's sound,
; black, GAME OVER for 4 s, then the record
sh_over:
        ld a,4                  ; (the continue's tune, as msx/far2.asm x_flow_go's)
        ld (mus_q),a
        ld c,120
        call s4_wt
        ld a,030h
        call sfx
        call s4_rdyw
        di
        call s4_doff
        ei
        ld hl,X34_fl_v9fr       ; (EQ1) a whole frame of it before D's names, its view and the pens change, as after the texts
        call s4_f34
        di                      ; (hw61) the bands' interrupts too go off only then: until test ROM 60 before the display, and the last
        call s4_ioff            ; frame of the picture stood in the blank's colours (docs/HW_V9990.md rule 15)
        ld a,2
        ld (V9_HOLD),a
        ei
        ld c,4                  ; (oc2b) map 6: layer A in the walk's bank, its pen black
        call s8_win
        call s4_dnam            ; (the display off) D black, every pen of bank 0 too: nothing else shows
        call s4_dblk
        di
        call s4_rad
        ei
        ld hl,s4_zero
        ld b,48
        xor a
        call v9_pald
        ld hl,s4_rdyc           ; GAME OVER's two colours
        call v9_2pal
        ld c,0                  ; (the cache is empty again at the next round: any cell of it)
        ld hl,M2X_UMAP
        call s4_f
        call s4_hsat
        ld hl,M2X_OVR
        call s4_f
        call s4_don
        ld c,240
        call s4_wt
        call s4_seg8
        xor a                   ; no map's set is loaded for the next game: map 1's whole (msx/v9k/v9rset.asm v9_mapset)
        ld (v9_map),a
        ld (v9_stmap),a
        ld hl,X34_m2_vpon       ; the front's lasting views, which the play overwrote
        call s4_f34
        ld a,FL_OVER
        ld (flow),a
        ld hl,X34_m2_rec        ; the record's name entry or the attract (never back)
        ld a,FAR34_BANK
        jp far_go

; --- the round's opening (msx/v9k/v9boot.asm v9b_open's steps and times)
sh_open:
        ld a,R4_RUL             ; the round's queues empty: the gate's bytes are the ticks' (jy10: in the rules' segment, through page 1)
        di
        out (0FDh),a
        xor a
        ld hl,g_wt+4000h
        ld b,6
sho1:   ld (hl),a
        inc hl
        djnz sho1
        ld (g_ref+4000h),a
        ld a,R4_P1
        out (0FDh),a
        ei
        call s4_rdyw            ; the first picture's upload (V9_HOLD: the display stays off)
        di                      ; READY? at once, the V9990's interrupts off; entries 62-63 kept, its colours there
        call s4_ioff
        ld a,(sh_8)
        push af
        ld a,(v9_hbank)
        call map8
        ld hl,08000h+V9_PAL+3*62
        ld de,M2V_PAL
        ld bc,6
        ldir
        pop af
        call map8
        ei
        ld hl,s4_rdyc
        call v9_2pal
        call s4_kblk            ; (EQ1) the pen black in the blank's run, and at once in the palette (the display is off)
        ld hl,s4_zero
        ld b,3
        ld a,c
        call v9_pald
        call s4_dnam
        call s4_dblk
        di
        call s4_rad             ; layer A on D, black
        ei
        ld c,1                  ; the cells free for the texts and the shutter
        call s4_umap
        call s4_hsat
        ld hl,M2X_RDY           ; PLAYER 1, READY?
        call s4_f
        call s4_don             ; the display on
        ld a,(vbl_count)
        ld (M2V_T0),a
        xor a
        ld (M2V_LIFE),a
        call s4_c               ; meanwhile C, the masked cells; READY? for 73 frames
        ld hl,M2X_MPREP
        call s4_f
        ld a,(M2V_T0)
        ld c,a
sho2:   ld a,(vbl_count)
        sub c
        cp 73
        jr c,sho2
        call s4_msat            ; the texts away: the picture's table on the masked cells, blank yet
        ld hl,M2V_PAL           ; (nothing shows the two entries now)
        call v9_2pal
        di
        xor a
        ld (V9_HOLD),a
        call s4_ion             ; the bands
        ei
        ld c,1
        call s4_wt
        ld a,(st_map)           ; (hw62h) round 4's magnet, whose first tick READY? has covered (msx/magnet.asm mg_sound): its hum for the
                                ; arcade's 8 frames, then the shutter's $30 cuts it
        cp 4
        ld a,012h
        call z,sfx
        ld c,8
        call s4_wt
        jp s4_sh0

; --- a new life's closing: the rows 3 frames after its $30, then the display off and held (V9_HOLD) till the new life's
; first picture
sh_lcl: ld hl,M2X_LCKP          ; (the gate reads the last picture's counts after it)
        call s4_f
        call s4_rdyw
        call s4_show
        ld a,030h
        call sfx
        call s4_frm
        call s4_frm
        ld a,3
        call s4_rows
        ld a,(vbl_count)
        ld (M2V_T0),a
        ld hl,M2X_INVAL         ; the masked cells out of the cache
        call s4_f
        xor a
        ld (COLQ),a
        call s4_frm
        di
        call s4_doff
        ld a,(M2V_T0)           ; (bit 7 and the closing's end's frame)
        or 80h
        ld (V9_HOLD),a
        ei
        call s4_frm             ; (EQ1) the frame that the display-off came in at its end, whichever way the chip takes R#8's display
        di                      ; bit (at once, or with a frame's start): D's view and names whole till then
        call s4_rap             ; layer A's own view and names again
        ei
        call s4_back
        ld hl,M2X_LCBK
        jp s4_f

; --- and its opening, over its first picture: the $30 14 frames after the closing's end
sh_lopen:
        ld hl,M2X_LCKP
        call s4_f
        call s4_rdyw            ; (the display stays off)
        ld a,(V9_HOLD)
        and 7Fh
        ld (M2V_T0),a
        ld a,1
        ld (M2V_LIFE),a
        di
        call s4_ioff
        ei
        call s4_kblk            ; (EQ1) in the blank's run, which writes it before the display comes on (s4_sh0)
        call s4_dnam
        call s4_dblk
        di
        call s4_rad
        ei
        call s4_c
        ld c,2                  ; any cell not in the table
        call s4_umap
        ld hl,M2X_MPREP
        call s4_f
        call s4_msat
        di
        xor a
        ld (V9_HOLD),a
        call s4_ion
        ei
        ld e,20                 ; (20 frames at most)
shl1:   ld a,(vbl_count)
        ld hl,M2V_T0
        sub (hl)
        and 7Fh
        cp 14
        jr nc,s4_sh0
        push de
        ld c,1
        call s4_wt
        pop de
        dec e
        jr nz,shl1

s4_sh0:                         ; both openings' shutter: the $30, the round's clock, every other line from the centre out, then
        ld a,030h               ; the lines between; then the play's own view and table in a blank: the same picture
        call sfx
        ld a,(M2V_LIFE)
        or a
        jr nz,s4s1
        ld a,1
        ld (t_run),a
s4s1:   ld c,2
        call s4_wt
        ld a,(M2V_LIFE)         ; (EQ1) a new life's: the display on, D's black (the round's opening showed READY? there). The
        or a                    ; V9990's interrupts are on since sh_lopen's end, so a blank's run has passed: the pen is black
        call nz,s4_don
        call s4_wram
        ld a,(V9_VBL)
        ld (M2V_T),a
        ld c,91
        call s4_phase
        call s4_frm
        ld c,90
        call s4_phase
        ld a,(M2V_LIFE)
        or a
        jr z,s4s2
        ld hl,M2X_INVAL         ; (a new life's: its masked cells out of the cache)
        call s4_f
s4s2:   ld c,1                  ; (ot5) layer A on its own view, and the play's backdrop, at the next VI
        call s4_vw
        ld hl,X34_m2_blkw       ; (EQ1) the pen's entry the scene's again in the run of the switch's blank, put there before its VI
        call s4_f34
        call s4_krst
        call s4_frm             ; the switch at the next VI
        call s4_vwo
        di
        xor a
        ld (v9_r15),a
        ld (V9_HOLD),a
        ld (COLQ),a
        ld a,082h
        ld (v9_r8),a
        ei
        call s4_tsat            ; (the masked cells are whole copies by now: the same picture from either table)
        call s4_back            ; D's rows: their own names again, none of them in the view
        ld c,3
        call s4_wt
        ld c,3                  ; (oc2b) map 6's pen is its own again: its run too
        call s8_win
        ld a,(M2V_LIFE)
        or a
        ret z
        ld hl,M2X_LCBK
        jp s4_f

; --- the cells free for the masked ones (and the texts): FAR30's vo_umap, C its kind, and the pairs of the HUD's blocks that are
; not shown: 125 entries at most need 250 cells at most of 255 (the play's 176 alone leave none for the last entries of a crowd:
; they showed whole, over the black)
s4_umap:
        ld hl,M2X_UMAP
        call s4_f
        ld hl,S4_USE+V9_HUD_SLOT0
        ld b,256-V9_HUD_SLOT0
        xor a
        ld (pb_v),a             ; (nothing built ahead in a hidden pair any more)
s4um1:  ld (hl),a
        inc l
        djnz s4um1
        ld de,SATBUF+1          ; the table's
        ld h,S4_USE/256
        ld b,125
s4um2:  ld a,(de)
        ld l,a
        ld (hl),1
        inc de
        inc de
        inc de
        inc de
        djnz s4um2
        ld a,254                ; (vo_cell's first one to try: it takes 255 for none left)
        ld (S4_FC),a
        ret

; --- the closings' first frame: D (the view) and its names while the view still shows the play, every shown sprite on a masked
; cell, a whole copy; then the switch in a blank: the same picture
s4_show:
        call s4_dnam
        call s4_d
        ld c,2
        call s4_umap
        ld hl,M2X_MPREP
        call s4_f
        ld hl,M2X_MFULL
        call s4_f
        call s4_wram
        ld hl,2B2Bh             ; (dec hl: the walk from the list's end)
        ld (s4wk3),hl
        ld a,l
        ld (s4wk3+2),a
        ld c,0                  ; (ot5) layer A on D at the next VI
        call s4_vw
        call s4_frm
        call s4_vwo
        jp s4_msat
s4_vw:  ld hl,X58_ARM           ; (ot5) the change of view, C = 0 or 1, handed to the V9990's frame routine (msx/v9k/v9winv.asm)
        jr s4vw1
s4_vwo: ld hl,X58_OLD           ; or done here, after the wait
s4vw1:  ld a,FAR58_BANK
        jp fx_far

s4_rows:                        ; A = 0 (the round's end: its $30 with the first rows) or 3 (a new life): the closing's 61
        ld (M2V_CLM),a          ; frames (msx/v9k/v9text.asm m2_rows): the top's even rows from 0 and the bottom's odd from 239,
        xor a                   ; 2 a side a frame (30 frames), 119 and 120, the top's odd from 1 and the bottom's even from 238
        ld (M2V_CLK),a          ; (29), then 117 and 122
        ld hl,X34_m2_blkw       ; (EQ1) this frame's blank past: the pen black in the run of the next one's, the first rows' (the
        call s4_f34             ; run writes it, however late the main program comes after the VI)
        call s4_kblk
s4ro5:  call s4_frm
        ld a,(M2V_CLK)          ; the frame's lines in two groups (s4_shf): A the top's two, B the bottom's
        cp 30
        jr c,s4roa
        jr z,s4roc
        cp 60
        jr z,s4rol
        sub 31                  ; rows c + 1, c + 3, 238 - c, 236 - c (c = 4 (k - 31)): A the window's lines c - 27 and
        add a,a                 ; c - 25 (none above row 28), B 208 - c and 210 - c; bit 6, the merge: the lines between
        add a,a                 ; each group's two closed in the first phase
        ld c,a
        sub 27
        ld b,a
        ld l,208
        ld h,4Ch
        jr s4rog
s4roa:  add a,a                 ; rows c, c + 2, 239 - c, 237 - c (c = 4 k): A c - 28 and c - 26, B 209 - c and 211 - c
        add a,a
        ld c,a
        sub 28
        ld b,a
        ld l,209
        ld h,0Ch
s4rog:  ld a,c
        cp 28
        jr c,s4roh
        ld a,h
        or 3
        ld h,a
s4roh:  ld e,h
        ld a,l
        sub c
        ld d,a
        ld c,b
        jr s4roe
s4roc:  ld c,91                 ; rows 119 and 120
        ld d,92
        jr s4rom
s4rol:  ld c,89                 ; rows 117 and 122
        ld d,94
s4rom:  ld e,05h
s4roe:  call s4_shf
        ld a,(M2V_CLK)
        ld c,a
        ld a,(M2V_CLM)
        or c
        jr nz,s4ro6
        ld a,(st_map)           ; (EQ1) round 5's: without an OPL4 the jingle holds the effects' one slot for 340 VBLs with priority 3,
        cp 3                    ; and the $30 comes 330 after it: it takes the place of the jingle's last tenth of a second
        jr nz,s4ro7
        xor a
        ld (pcm_s+14),a         ; (msx/sound.asm PS_PRI)
s4ro7:  ld a,030h
        call sfx
s4ro6:  ld hl,M2V_CLK
        inc (hl)
        ld a,(hl)
        cp 61
        jr c,s4ro5
        ret

; a closing's frame: C = group A's first window line, D = group B's (each a line and the line 2 below it), E's bits 0-1 A's
; first and second, 2-3 B's, bit 6 the merge (msx/v9k/v9text.asm m2_shf): D's lines black, then each listed sprite's on them clear
s4_shf: push de
        push bc
        call s4_pen             ; DE: the black pen's two pixels, twice
        push de
        call s4_cb0
        pop de
        ld (S4_CB+16),de        ; FC
        call s4_ln1
        pop bc
        pop de
        ld a,c
        bit 0,e
        call nz,s4_fln
        ld a,c
        add a,2
        bit 1,e
        call nz,s4_fln
        ld a,d
        add a,2
        bit 3,e
        call nz,s4_fln
        ld a,d
        bit 2,e
        call nz,s4_fln
        jr s4_spr
; an opening's pass: the sprites' lines from their cells into the masked ones, then C's lines into D's (in this order a pixel
; is black or the picture's own, wherever the beam is; a closing's frame the other way round)
s4_opf: push de
        push bc
        call s4_spr
        call s4_cb0
        ld a,2                  ; SX 512: layer B's half
        ld (S4_CB+1),a
        call s4_ln1
        pop bc
        pop de
        ld a,c
        add a,2
        bit 1,e
        call nz,s4_oln
        ld a,d
        bit 2,e
        call nz,s4_oln
        ld a,c
        bit 0,e
        call nz,s4_oln
        ld a,d
        add a,2
        bit 3,e
        ret z
        jp s4_oln
s4_spr: push de                 ; the sprites on those lines: S4_CB for 16 x 1 on a masked cell's line (DY 1536 on), E bit 7 the
        push bc                 ; opening's LMMM, else the closing's LMMV of 0
        call s4_cb0
        ld a,16
        ld (S4_CB+8),a          ; NX
        ld a,1
        ld (S4_CB+10),a         ; NY
        ld a,0Ch
        ld (S4_CB+13),a         ; LOP: the source
        ld hl,R4_WM
        ld (S4_CB+14),hl        ; WM: the slots are in layer A's half
        ld a,1536/256
        ld (S4_CB+7),a
        ld b,20h
        bit 7,e
        jr z,s4sp1
        ld (S4_CB+3),a
        ld b,40h
s4sp1:  ld a,b
        ld (S4_CB+20),a         ; OP
        pop bc
        pop de
        ld hl,COLQ
        ld a,(hl)
        or a
        ret z
        ld b,a
        inc hl
        inc c
        inc d
        bit 7,e
        jp nz,s4_wk             ; (page 0's RAM) an opening: the front sprite first,
        push de                 ; a closing: the last one first (s4_show): where two overlap, the one behind never shows
        dec a
        ld e,a
        ld d,0
        add hl,de
        add hl,de
        add hl,de
        pop de
        jp s4_wk
s4_ln1: ld a,1                  ; 256 x 1
        ld (S4_CB+9),a
        ld (S4_CB+10),a
        ret
s4_fln: push bc                 ; A = a window line: D's line; BC, DE kept
        push de
        ld l,a
        ld h,0
        ld de,S4_D
        add hl,de
        ld (S4_CB+6),hl
        ld a,20h                ; LMMV
        call s4_go
        pop de
        pop bc
        ret
s4_oln: push bc                 ; A = a window line: C's line into D's
        push de
        ld l,a
        ld h,0
        ld de,S4_D
        add hl,de
        ld (S4_CB+6),hl
        ld de,(m4_wc)           ; (nf2: C by the map)
        add hl,de
        ld de,S4_C-S4_D
        add hl,de
        ld (S4_CB+2),hl
        ld a,40h                ; LMMM
        call s4_go
        pop de
        pop bc
        ret

s4_phase:                       ; C = the set's line above the centre (msx/v9k/v9text.asm m2_phase: 60 lines a side, 4 the first
        ld a,c                  ; frame and 2 each after, those outside the window left out); it returns after the frame wait
        add a,32                ; past the last
        ld (M2V_LINE),a
        ld a,60
        ld (M2V_LEFT),a
        ld a,2
        ld (M2V_N),a
s4ph1:  call s4_frm
        ld a,(M2V_N)
        ld b,a
s4ph2:  ld a,(M2V_LEFT)
        or a
        jp z,s4_ce
        sub 2
        ld (M2V_LEFT),a
        push bc
        ld a,(M2V_LINE)
        ld c,a                  ; v
        ld e,80h
        bit 0,c
        jr nz,s4ph6
        ld e,0C0h               ; (the second phase: the merge, the lines between opened in the first)
s4ph6:  sub 32
        jr c,s4ph3
        set 1,e                 ; A's second: v - 32
        sub 2
        jr c,s4ph3
        set 0,e                 ; A's first: v - 34
s4ph3:  ld a,215
        sub c
        cp 212
        jr nc,s4ph4
        set 2,e                 ; B's first: 215 - v
s4ph4:  ld a,217
        sub c
        cp 212
        jr nc,s4ph5
        set 3,e                 ; B's second: 217 - v
s4ph5:  ld a,c
        sub 4
        ld (M2V_LINE),a
        ld a,215
        sub c
        ld d,a
        ld a,c
        sub 34
        ld c,a
        call s4_opf
        pop bc
        djnz s4ph2
        ld a,1
        ld (M2V_N),a
        jr s4ph1

; --- the sprites' walk, in page 0's RAM while a window moves (s4_wram). COLQ: n, then each shown sprite's Y, cell, masked
; cell (FAR30's vo_mprep)
s4_wram:
        ld hl,s4w1_r
        ld de,S4_W1
        ld bc,s4w1_x-s4w1_s
        ldir
        ld hl,s4w2_r
        ld de,S4_W2
        ld bc,s4w2_x-s4w2_s
        ldir
        ret
s4w1_r: org S4_W1
s4w1_s:
s4_wk:  ld a,c                  ; B = the entries left, C and D the groups' first lines + 1, HL -> an entry: on a group's lines
        sub (hl)                ; when u = (the first line + 1 - Y) mod 256 is below 18 (the second's line of the sprite u, the
        cp 18                   ; first's u - 2)
        jr c,s4wa
s4wk2:  ld a,d
        sub (hl)
        cp 18
        jr c,s4wb
s4wk3:  inc hl
        inc hl
        inc hl
        djnz s4_wk
        ret
s4wa:   push de                 ; group A: its lines in D's bits 0-1
        push af
        ld a,e
        and 3
        ld d,a
        pop af
        call s4_wm
        pop de
        jr s4wk2
s4wb:   push de                 ; group B's
        push af
        ld a,e
        rrca
        rrca
        and 3
        ld d,a
        pop af
        call s4_wm
        pop de
        jr s4wk3
s4_wm:  push bc                 ; A = u, D the group's lines, HL the entry: its commands on them (none when its masked cell is
        push hl                 ; its own: shown whole); BC, DE, HL kept
        ld c,a
        inc hl
        ld a,(hl)
        inc hl
        cp (hl)
        jr z,s4wm9
        ld a,d                  ; both lines on it: with the merge one command of 3 lines (the line between them, done in the
        cp 3                    ; other phase, written again as it is), else the first's, then the same 2 lines below
        jr nz,s4wm2
        ld a,c
        sub 2
        jr c,s4wm2
        cp 14
        jr nc,s4wm2
        ld b,3
        bit 6,e
        jr nz,s4wm8
        ld b,1
        set 7,d
s4wm8:  call s4_wcn
        jr s4wm9
s4wm2:  ld a,c
        bit 1,d
        jr z,s4wm1
        cp 16
        call c,s4_wc
s4wm1:  ld a,c
        bit 0,d
        jr z,s4wm9
        sub 2
        call nc,s4_wc
s4wm9:  pop hl
        pop bc
        ret
s4w1_x: org s4w1_r+(s4w1_x-s4w1_s)
        if s4w1_x > M4_SW
        error "msx/v9k/v9shut4.asm: the walk passes its room"
        endif
s4w2_r: org S4_W2
s4w2_s:
s4_wc:  ld b,1                  ; A = the sprite's line, B = the lines, HL -> its masked cell (the cell before it)
s4_wcn: push bc
        push hl
        ld c,a
        ld a,b
        ld (S4_CB+10),a         ; NY
        ld a,(hl)
        ld b,a
        add a,a
        add a,a
        add a,a
        add a,a
        ld (S4_CB+4),a          ; DX
        ld a,b
        and 0F0h
        add a,c
        ld (S4_CB+6),a          ; DY
        bit 7,e
        jr z,s4wc1
        dec hl
        ld a,(hl)
        ld b,a
        add a,a
        add a,a
        add a,a
        add a,a
        ld (S4_CB+0),a          ; SX
        ld a,b
        and 0F0h
        add a,c
        ld (S4_CB+2),a          ; SY
s4wc1:  ld hl,0                 ; CE polled 65,536 times at most, then R#32-R#52 in one run
s4wc2:  in a,(V9_STAT)
        rrca
        jr nc,s4wc3
        dec hl
        ld a,h
        or l
        jr nz,s4wc2
s4wc3:  di
        ld a,32
        out (V9_SEL),a
        ld hl,S4_CB
        ld bc,11*256+V9_REG
        otir
        ei
        ld a,43                 ; (the bottom band's interrupt may come in here: its first colour on its line)
        di
        out (V9_SEL),a
        ld b,10
        otir
        ei
        bit 7,d                 ; the same 2 lines below
        jr z,s4wc4
        res 7,d
        ld hl,S4_CB+6
        inc (hl)
        inc (hl)
        ld hl,S4_CB+2
        bit 7,e
        jr z,s4wc1
        inc (hl)
        inc (hl)
        jr s4wc1
s4wc4:  pop hl
        pop bc
        ret
s4w2_x: org s4w2_r+(s4w2_x-s4w2_s)
        if s4w2_x > HYS+8*HY_N
        error "msx/v9k/v9shut4.asm: the sprites' command passes HYS"
        endif

; --- layer A's view, composed
s4_c:   ld hl,(m4_wc)           ; into C, for the openings
        ld de,S4_C
        add hl,de
        ld a,2
        jr s4_comp
s4_d:   ld hl,S4_D              ; into D, for the closings
        xor a
s4_comp:                        ; HL = the first line, A = DX's high byte: as the V9990 shows it (its names at 7C000h: column
        push af                 ; c0 + t at x 8 t - fx, row r0 + k at y 8 k - fy, by its scrolls nxreg and M2_NYREG; name 0 clear)
        push hl
        ld hl,s4cr_r
        ld de,COLQ
        ld bc,s4cr_x-s4cr_s
        ldir
        pop hl
        ld (s4_dy),hl
        pop af
        ld b,212
        ld de,0
        call s4_fill
        ld a,40h                ; its tiles by LMMM: s4_fill's registers but these
        ld (S4_CB+20),a
        ld a,(nxreg)
        ld (s4_fx),a
        ld a,(nxreg+1)
        ld (s4_c0),a
        call s4_vr
        ld (s4_r0),a
        ld a,(M2_NYREG)
        and 7
        ld (s4_fy),a
        xor a
        ld (s4_k),a
        jp s4cr_s
s4_vr:  ld hl,(M2_NYREG)        ; A = the view's first name row
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
        and 63
        ret
s4cr_r: org COLQ                ; (in page 0's RAM meanwhile: no list of sprites yet)
s4cr_s:
s4r1:   ld a,(s4_k)             ; row k: its window lines, its source's first line
        or a
        jr nz,s4r2
        ld a,(s4_fy)            ; (row 0: its lines fy to 7 at 0)
        ld (s4_sy),a
        ld c,a
        ld a,8
        sub c
        ld (S4_CB+10),a         ; NY
        xor a
        jr s4r4
s4r2:   add a,a
        add a,a
        add a,a
        ld hl,s4_fy
        sub (hl)
        cp 212
        ret nc                  ; (past the window: done)
        ld c,a
        ld a,212
        sub c
        cp 8
        jr c,s4r3
        ld a,8
s4r3:   ld (S4_CB+10),a
        xor a
        ld (s4_sy),a
        ld a,c
s4r4:   ld hl,(s4_dy)
        ld e,a
        ld d,0
        add hl,de
        ld (S4_CB+6),hl         ; DY
        ld a,(s4_r0)            ; its 33 names into S4_NB: from column c0 to 63, then from 0
        ld hl,s4_k
        add a,(hl)
        inc (hl)
        and 63
        rrca
        ld e,a
        and 1Fh
        or 0C0h
        ld d,a
        ld a,e
        and 80h
        ld e,a                  ; DE = 0C000h + 128 x the row
        ld a,(s4_c0)
        ld c,a
        ld a,64
        sub c
        cp 33
        jr c,s4r5
        ld a,33
s4r5:   ld b,a
        ld hl,S4_NB
        push bc
        push de
        ld a,c
        add a,a
        or e
        ld e,a
        call s4_rd
        pop de
        pop bc
        ld a,33
        sub b
        ld b,a
        call nz,s4_rd
        ld hl,S4_NB
        ld c,0                  ; C = t
s4t1:   ld e,(hl)
        inc l
        ld d,(hl)
        inc l
        ld a,d
        or e
        jr nz,s4t2
        inc c
s4t0:   ld a,c
        cp 33
        jr c,s4t1
        jp s4r1
s4t2:   push de                 ; a run: the names that follow it in its row of 32 patterns
        ld b,1
s4t3:   ld a,c
        add a,b
        cp 33
        jr nc,s4t4
        inc e
        ld a,e
        and 31
        jr z,s4t4
        ld a,(hl)
        cp e
        jr nz,s4t4
        inc l
        ld a,(hl)
        inc l
        inc b
        cp d
        jr z,s4t3
        dec b
        dec l
        dec l
s4t4:   pop de
        push hl
        ld a,e                  ; SY = (n / 32) x 8 + the row's first source line
        and 0E0h
        ld l,a
        ld h,d
        srl h
        rr l
        srl h
        rr l
        ld a,(s4_sy)
        or l
        ld l,a
        ld (S4_CB+2),hl
        ld a,e                  ; E = SX = (n mod 32) x 8
        and 31
        add a,a
        add a,a
        add a,a
        ld e,a
        ld a,b                  ; D = its width (0: 256)
        add a,a
        add a,a
        add a,a
        ld d,a
        ld hl,s4_fx             ; DX = 8 t - fx (t 32: 256 - fx); at t 0 from fx on at 0
        ld a,c
        or a
        jr z,s4tl
        add a,a
        add a,a
        add a,a
        sub (hl)
        jr s4t5
s4tl:   ld a,(hl)
        add a,e
        ld e,a
        ld a,d
        sub (hl)
        ld d,a
        xor a
s4t5:   ld (S4_CB+4),a
        ld a,e
        ld (S4_CB+0),a
        ld a,c
        add a,b
        ld c,a
        cp 33
        ld a,d
        jr c,s4t6
        sub 8                   ; with column 32: fx of its 8 pixels (fx 0: none)
        add a,(hl)
        jr z,s4t7
s4t6:   ld (S4_CB+8),a          ; NX
        or a
        ld a,0
        jr nz,s4t8
        inc a
s4t8:   ld (S4_CB+9),a
        push bc
        call s4_cw
        di
        ld a,32
        out (V9_SEL),a
        ld hl,S4_CB
        ld bc,11*256+V9_REG
        otir
        ei
        ld a,43                 ; (the bottom band's interrupt may come in here: its first colour on its line)
        di
        out (V9_SEL),a
        ld b,10
        otir
        ei
        pop bc
s4t7:   pop hl
        jp s4t0
s4_cw:  ld hl,0                 ; CE polled 65,536 times at most
s4cw1:  in a,(V9_STAT)
        rrca
        ret nc
        dec hl
        ld a,h
        or l
        jr nz,s4cw1
        ret
s4_rd:  push hl                 ; B names from 7:DE into HL on
        call s4_cw              ; (no command meanwhile)
        pop hl
        di
        ld a,3
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        ld a,7
        out (V9_REG),a
        ei
        sla b
        ld c,V9_VRAM
        inir
        ret
s4_fx:  db 0                    ; the view's fine x, first column, fine y, first row; the row k, its source's first line
s4_c0:  db 0
s4_fy:  db 0
s4_r0:  db 0
s4_k:   db 0
s4_sy:  db 0
s4_dy:  dw 0
s4cr_x: org s4cr_r+(s4cr_x-s4cr_s)
        if s4cr_x > HUDG
        error "msx/v9k/v9shut4.asm: the compose passes COLQ"
        endif

; --- D's names
s4_dnam:                        ; the 27 rows after the view's kept (their first 32 names), then D's names on them
        call s4_vr
        add a,28
        and 63
        ld (m4_sv),a
        xor a
        call s4_cprw
        call s4_ce
        ld hl,S4_DPAT
        ld c,0
s4dn1:  push bc
        call s4_row             ; A = the row
        rrca
        ld e,a
        and 1Fh
        or 0C0h
        ld d,a
        ld a,e
        and 80h
        ld e,a
        ld a,7
        call s4_wadr
        ld bc,32*256+V9_VRAM
s4dn2:  out (c),l
        out (c),h
        inc hl
        djnz s4dn2
        pop bc
        inc c
        ld a,c
        cp S4_NR
        jr c,s4dn1
        ret
s4_row: ld a,(m4_sv)            ; A = D's row C's place
        add a,c
        and 63
        ret
s4_back:                        ; the rows' own names again
        ld a,1
s4_cprw:                        ; A = 0: the rows into their places in layer B's half (S4_SV on), 1: back
        ld c,0
s4cp1:  push bc
        push af
        call s4_cb0
        ld a,2                  ; (both in layer B's half: x 512 on)
        ld (S4_CB+1),a
        ld (S4_CB+5),a
        ld a,128
        ld (S4_CB+8),a          ; NX
        ld a,1
        ld (S4_CB+10),a         ; NY
        call s4_row
        ld l,a
        ld h,0
        ld de,S4_NAM
        add hl,de               ; HL = the names' line
        ld a,c                  ; DE = the kept line, B = its x
        ld b,0
        cp 24
        jr c,s4cp2
        sub 24
        ld b,128
s4cp2:  add a,S4_SV
        ld de,(m4_ws)           ; (nf2: the kept names by the map)
        add a,e
        ld e,a
        ld d,0
        pop af
        push af
        or a
        jr nz,s4cp3
        ld (S4_CB+2),hl
        ld (S4_CB+6),de
        ld a,b
        ld (S4_CB+4),a
        jr s4cp4
s4cp3:  ld (S4_CB+6),hl
        ld (S4_CB+2),de
        ld a,b
        ld (S4_CB+0),a
s4cp4:  ld a,40h
        call s4_go
        pop af
        pop bc
        inc c
        push af
        ld a,c
        cp S4_NR
        jr nc,s4cp5
        pop af
        jr s4cp1
s4cp5:  pop af
        ret

s4_dblk:                        ; D black
        call s4_pen
        ld hl,S4_D
        ld b,212
        xor a
s4_fill:                        ; LMMV 256 wide: HL = the first line, A = DX's high byte (the half), B lines, DE = the pixels
        push de
        push bc
        push hl
        push af
        call s4_cb0
        pop af
        ld (S4_CB+5),a
        pop hl
        ld (S4_CB+6),hl
        ld a,1
        ld (S4_CB+9),a
        pop bc
        ld a,b
        ld (S4_CB+10),a
        pop de
        ld (S4_CB+16),de
        ld a,20h
s4_go:  ld (S4_CB+20),a         ; A = OP: S4_CB's command. The write mask by the destination's half: 00FFh layer A's, FF00h
        ld a,0Ch                ; layer B's
        ld (S4_CB+13),a         ; LOP: the source
        ld hl,R4_WM
        ld a,(S4_CB+5)
        and 2
        jr z,s4g1
        ld h,l
        ld l,0
s4g1:   ld (S4_CB+14),hl
        call s4_ce
        di
        ld a,32
        out (V9_SEL),a
        ld hl,S4_CB
        ld bc,11*256+V9_REG
        otir
        ei
        ld a,43                 ; (the bottom band's interrupt may come in here: its first colour on its line)
        di
        out (V9_SEL),a
        ld b,10
        otir
        ei
        ret
s4_ce:  ld hl,0                 ; CE polled 65,536 times at most
s4ce1:  in a,(V9_STAT)
        rrca
        ret nc
        dec hl
        ld a,h
        or l
        jr nz,s4ce1
        ret
s4_cb0: ld hl,S4_CB             ; the command's 21 bytes zeroed (A, HL; BC, DE kept)
        push bc
        ld b,21
s4cb1:  ld (hl),0
        inc hl
        djnz s4cb1
        pop bc
        ret

; --- the sprite table
s4_hsat:                        ; every sprite hidden, the texts' from entry 0
        xor a
        ld (M2V_NS),a
        ld a,3
        ld de,S4_SAT
        call s4_wadr
        ld b,125
        jr s4_hid
s4_msat:                        ; the picture's table with each shown entry on its masked cell (COLQ's list, in its order), the
        ld a,3                  ; entries past it hidden
        ld de,S4_SAT
        call s4_wadr
        ld hl,SATBUF
        ld de,COLQ+3
        ld a,(sat_top)
        or a
        jr z,s4_hide
        ld b,a
s4ms1:  call s4_shown
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        ld a,(hl)
        jr c,s4ms2
        ld a,(de)
        inc de
        inc de
        inc de
s4ms2:  out (V9_VRAM),a
        inc hl
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        djnz s4ms1
s4_hide:                        ; the entries from sat_top to 124 hidden (the write address at sat_top's)
        ld a,(sat_top)
        sub 125
        ret nc
        neg
        ld b,a
s4_hid: ld c,V9_VRAM
        ld de,0E000h
        ld a,10h
s4hd1:  out (c),d
        out (c),e
        out (c),e
        out (c),a
        djnz s4hd1
        ret
s4_tsat:                        ; the picture's own table
        ld a,3
        ld de,S4_SAT
        call s4_wadr
        ld hl,SATBUF
        ld c,V9_VRAM
        ld a,(sat_top)
        cp 64
        jr c,s4tt1
        ld b,0                  ; (64 entries: 256 bytes)
        otir
        sub 64
s4tt1:  add a,a
        add a,a
        jr z,s4_hide
        ld b,a
        otir
        jr s4_hide
s4_shown:                       ; HL = a table entry (kept): NC when the picture shows it (FAR30's vo_shown); A and F only
        ld a,(hl)
        sub 211
        cp 240-211
        ret c
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        dec hl
        dec hl
        dec hl
        and 10h
        ret z
        scf
        ret
s4_wadr:                        ; the VRAM write address A:DE (A = bits 18-16), the interrupts on after
        push af
        di
        xor a
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        pop af
        out (V9_REG),a
        ei
        ret

; --- the view, the pen, the V9990's state
s4_rad: ld a,(m4_sv)            ; (interrupts off) layer A on D: R#17-R#18 its first row x 8, R#19-R#20 0
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,0
        jr s4rp1
s4_rap: ld hl,(M2_NYREG)        ; (interrupts off) layer A's own view
        ld de,(nxreg)
s4rp1:  ld a,17
        out (V9_SEL),a
        ld a,l
        out (V9_REG),a
        ld a,h
        and 1
        out (V9_REG),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        ret
s4_pen: ld a,(st_map)           ; the black pen: A = its entry, DE = its pixels
        cp 3
        jr nz,s4pn1
        ld a,(X31_scn_cur)      ; (nf2) map 3's by its scene
        add a,n5_pens&255
        ld e,a
        adc a,n5_pens/256
        sub e
        ld d,a
        ld a,(de)
        ld e,a
        rlca
        rlca
        rlca
        rlca
        or e
        ld d,a
        ld a,e
        ld e,d
        ret
s4pn1:  ld a,(X31_scn_cur)
        cp 3
        ld de,03333h
        ret z
        ld a,7
        ld de,07777h
        ret c
        ld a,(st_map)           ; (oc2b) map 6's, its scenes too from 4: by the bank that layer A shows (msx/v9k/v9pic8.asm m8_win)
        cp 6                    ; (ot2: and map 7's)
        jr nc,s8_pen
        ld a,M7_PEN             ; (om2b) map 5's scenes count from 4 (msx/v9k/v9r4.asm m4_scn), so that rounds 4 and 5 take their old time here:
        ld de,M7_PEN*1111h      ; its pen, black in every scene. His band's run at the boss's place, which writes the entry too: m7_ltz (msx/v9k/v9mach7.asm)
        ret
s8_pen: ld a,(m8_pen)           ; (oc7) the big robots', the walk's or POWER's: msx/v9k/v9hud8.asm m8_pwc says it with every picture
        ld d,a
        ld e,a
        ret
        ds 1,0                  ; (what is behind it stays in its place)
s8_win: ld a,(st_map)           ; (oc2b) C = what (m8_win: 1 the pen black, A = its R#14; 2 its own colour again; 3 the run as it was; 4 layer A in the
        cp 6                    ; walk's bank, 5 after a frame), on map 6 alone, (ot2, ot2b) and on map 7, whose bank is FAR57 (msx/v9k/v9pic9.asm n9_win)
        ret c
        ld hl,m8_win53
        ld a,FAR53_BANK
        jp z,fx_far
        ld a,FAR57_BANK
        jp fx_far
s8_kb:  ld c,1
        call s8_win
        ld c,a
        ret
s4_kadr:                        ; HL = the pen's entry's 3 bytes in the blank's scene run, C = its R#14
        call s4_pen
        ld c,a
        add a,a
        add a,c
        ld l,a
        ld h,0
        ld de,S4_KSW
        add hl,de
        ld a,c
        add a,a
        add a,a
        ld c,a
        ret
s4_kblk:
        ld a,(st_map)
        cp 6
        jr nc,s8_kb
                                ; the pen's entry black in the blank's scene run, which writes it at every VBL; (EQ1) in the play that
        call s4_kadr            ; run alone does it, at its line in the next blank, past the border (docs/HW_V9990.md rule 7): test
        xor a                   ; ROM 59 also wrote the palette here, right after the VI, while the border is drawn. C = its R#14
        ld (hl),a               ; for sh_open, before which no run comes
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        ret
s4_krst:                        ; the pen's entry the scene's again (its record: entries 1-15 from +35) in the run; (EQ1) which writes it
        ld c,2                  ; in the next blank
        ld a,(st_map)
        cp 6
        jr nc,s8_win
        call s4_kadr
        push hl
        call s4_pen
        ld l,a
        add a,a
        add a,l
        add a,35-3
        ld l,a
        ld h,0
        ld de,(X31_scn_ptr)
        add hl,de
        pop de
        ld bc,3
        ldir
        ret
s4_don: call s4_ce              ; (EQ1) the display on, D's black fill at its end (msx/v9k/v9boot.asm's order)
        ld c,082h
        ld hl,M2X_R8
        jr s4_f
s4_doff:                        ; (interrupts off) the display off: the backdrop, entry 0, black
        ld a,8
        out (V9_SEL),a
        ld a,002h
        out (V9_REG),a
        ld a,15
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld (v9_r15),a
        ret
s4_ioff:                        ; (interrupts off) the V9990's interrupts off, its flags cleared
        ld a,9
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        ret
s4_ion: ld a,7                  ; (interrupts off) its flags cleared, IEV and IEH (the bands)
        out (V9_INT),a
        ld a,9
        out (V9_SEL),a
        ld a,3
        out (V9_REG),a
        ret
s4_rdyw:                        ; the last picture's upload (v9_ready 0), 60 frames at most
        ld a,(vbl_count)
        ld c,a
        ld b,60
s4rw1:  ld a,(v9_ready)
        or a
        ret z
        ld a,(vbl_count)
        cp c
        jr z,s4rw1
        ld c,a
        djnz s4rw1
        ret
s4_seg8:                        ; page 0 back on the renderer's own segment (the round is over: the texts, the record, the front)
        di
        ld a,R4_RSEG
        out (0FCh),a
        xor a
        ld (v9_ready),a
        ei
        ret
s4_wt:  ld hl,M2X_WAIT          ; C frames
        jr s4_f
s4_frm: ld hl,M2X_FRAME         ; the V9990's next frame
s4_f:   ld a,FAR30_BANK         ; HL = an export of FAR30's (M2X), its argument in C
        jp fx_far
s4_f34: ld a,FAR34_BANK
        jp fx_far
        include "v9pal2.inc"    ; (hw61) v9_2pal, v9_pald
        include "T5_pens.inc"   ; (nf2) n5_pens: map 3's black pen by the scene (tools/v9k/nf2/mkv9p5.py)
        include "T7_pens.inc"   ; (om2b) M7_PEN: map 5's (tools/v9k/om2/mkv9p7.py)
        include "T8_pens.inc"   ; (oc2b) M8_PENW, M8_PENF: map 6's (tools/v9k/oc2b/mkv9p8.py)
s4_rdyc: db 4,24,11, 0,15,4     ; the texts' green and edge (msx/v9k/v9boot.asm vo_rdy)
s4_zero: ds 48,0
        if (S5_C < S5_SV+24) | (S5_C+212 > 416) | (S5_SV < S5_BPAT/4) | (S5_SV+24 > 255)
        error "msx/v9k/v9shut4.asm: map 3's C or kept names off the free lines (docs/V9990_ROUND5_PLAN.md 3.4)"
        endif
        if (S4_D < 224) | (S4_D+212 > 448) | (S4_C < S4_SV+24) | (S4_C+212 > 288) | (S4_SV < 40)
        error "msx/v9k/v9shut4.asm: C, D or the kept names off the free lines (docs: the store's map)"
        endif
        if (S4_NB & 255) > 255-66
        error "msx/v9k/v9shut4.asm: the row's names cross a page"
        endif
        include "v9hud4q.asm"   ; the HUD's quick way
        include "v9mach5.asm"   ; (nf2; step nf4's) round 5's own objects: the bank's room, round 4's code where it was
; --- (ot2) round 9's end (map 7: msx/kid27e.asm's state 7, or F5): the arcade has no STAGE CLEAR there, no window, no text and no points: the ending
; begins on the last picture. So it goes to FAR54's r4_end (msx/v9k/v9map7.asm) with that picture on the screen and every interrupt on, never back
s4_e9:  ld a,(st_map)
        cp 7
        jp nz,s4_rdyw
        pop hl
        call s4_rdyw
        ld hl,r4_end35
        ld a,FAR54_BANK
        jp far_go
s4_x:                           ; FAR37's end
