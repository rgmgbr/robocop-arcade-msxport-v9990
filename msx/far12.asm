; msx/far12.asm: the twelfth far bank (FAR12_BANK: tools/mkrom.py's twelfth --far, bank 58; F7h4), mapped at A000h
; while its code runs: map 4's own end, the arrest (t02_maps $94AA's end states after the boss set's death; REA, F7h3:
; docs/ARCADE_ANALYSIS.md "Map 4's end states", "Map 4's end: $29", "The dialogue"). Its jump table first, in
; msx/equ.inc's order (mkrom checks it). Its caller: msx/far2.asm x_ed_clr on map 4 (the boss set's clear, msx/boss4.asm
; bt_on, every tick from the death), through the fixed code's kb_map; its return goes to clear_far2's caller. Nothing
; here maps A000h, nor 8000h (sfx and the fixed routines put back what they map): the MSX Pico+ rule (B800h-BFFFh)
; holds for code anywhere in this bank.
;
; On the arcade's time, as msx/far2.asm x_ed_clr (clr_vt: the VBLs since the silence, a VBL an arcade tick): state 1
; (the death: msx/boss4.asm b4_life, AR_ST 1, the clock stopped, the music silenced) goes on at once, the inputs
; cleared (task_09 while the end runs: ar_joy, msx/lift_far.asm x_lift_tick); 2 the voice $4C, 45 ticks; 3 STAGE CLEAR
; (the port's place: the HUD's row, msx/weapons.asm on ED_PH 3) and the jingle $3B, 160 ticks; 4 at its timer's 1
; STAGE CLEAR off and end4_spawn29: $29 in the street slot, whose tick msx/enemies.asm en_step passes to the boss
; bank's van_wo (a ret: VN_WO set), so it is never hit and never touching, and the attract's tune $31 (its first
; tick, $9C90: the MSX's tune 5). On the logic ticks: obj_29 walks 2 px a tick toward him (frames 1-4, a frame
; every 5 ticks) to within 48 px, frame 9; end4_arrest drives his joystick toward it till he is within 8 px; the
; lift (4 px up, frame 10); then end_talk on the arcade's time again (a step a VBL: talk_type's ticks), the box and
; the two lines (tools/msxtalk.py, talk.inc), and the round's end (FL_CLEAR: msx/far2.asm x_flow_go).
        include "main_labels.inc"
        org FAR_AT
j_ar_tick:   jp x_ar_tick       ; (msx/far2.asm x_ed_clr on map 4, through kb_map) the arrest's tick
        if j_ar_tick-ar_tick
        error "msx/far12.asm: j_ar_tick is not msx/equ.inc's ar_tick"
        endif
j_ar_29:     jp x_ar_29         ; (F7h6; msx/enemies.asm en_step through msx/far11.asm j_van_wo) $29's own tick
        if j_ar_29-ar_29
        error "msx/far12.asm: j_ar_29 is not msx/equ.inc's ar_29"
        endif

j_prs12:     jp x_prs12         ; (F7t2a; msx/far10.asm x_prs10 through msx/ramx.asm f10c) map 4's presses' tick
        if j_prs12-prs12
        error "msx/far12.asm: j_prs12 is not msx/equ.inc's prs12"
        endif
j_st3_12:    jp x_st3_10        ; (F7t2a2: moved from FAR10 for its room; msx/far10.asm j_st3_10 through kb_map) RoboCop's
j_vqm12:     jp x_vqm10         ;   state 3; the boss set's movers dropped (msx/far10.asm j_vqm10 through f12go)
        if (j_st3_12-st3_12) | (j_vqm12-vqm12)
        error "msx/far12.asm: j_st3_12, j_vqm12 are not msx/equ.inc's st3_12, vqm12"
        endif
j_bmf12:     jp bm_first        ; (F7t3g; msx/far16.asm x_edt16, every map) the crates' explosion's step before the grenades
        if j_bmf12-bmf12
        error "msx/far12.asm: j_bmf12 is not msx/equ.inc's bmf12"
        endif
        if MG_SLIDE
j_mfh12:     jp mf_hold         ; (MAG9-S) map 4's magnets' strips and moves (msx/magfast12.asm; msx/magfast.asm in FAR14)
j_mfu12:     jp mf_sum
j_mfc12:     jp mf_comp
j_mfd12:     jp mf_draw
        endif

        include "talk.inc"
        include "press_ram.inc" ; (F7t3c: PMS, the presses' pictures' state)
        include "press.asm"     ; (F7t2a)
        include "st3.asm"       ; (F7t2a2: FAR10's until then)
        include "bike_ram.inc"  ; (VM_TY0, VM_TY1)
        include "vqm10.asm"

AR_Y:      equ 607              ; $29's y (end4_spawn29: the ground, msx/boss4.asm B4_Y)
AR_R23:    equ 162              ; R#23 in the boss phase (msx/boss4.asm B4_R23): a page line = the display line + 162
AR_E4C:    equ 1                ; the VBLs after the silence: $4C (end state 2),
AR_ECL:    equ AR_E4C+45        ;   STAGE CLEAR and $3B (state 3, 45 ticks on),
AR_E29:    equ AR_ECL+159       ;   $29 (state 4, at the timer's 1 of 160)
AR_TUNE:   equ 5                ; the MSX's tune 5: the attract's $31 (tools/msxmusic.py MUSIC)
TK_PY:     equ (TK_DY+AR_R23)&255   ; the lines' page line
AR_HOLD:   equ 32               ; (F7h6) the hold between the dialogue's lines (ticks, the cursor blinking): the arcade's
                                ;   32 (talk_type's FFFE, tools/msxtalk.py TK_HOLD); the texts between the rounds hold 96
S_HOLD:    equ TK_N1+1          ; the dialogue's steps: 1-12 line 1's characters, 13 FFFE (the hold), 14-44 the hold,
S_CLEAR:   equ S_HOLD+AR_HOLD   ;   45 the text cleared and line 2's head, 46-69 its characters, 70 FFFF: the
S_END:     equ S_CLEAR+TK_N2+1  ;   cursor's cell cleared, the end
SL0:       equ sl_blk-en_on     ; (the street slot's record: SL0 + en_x is its x)
        if TK_PY+8 > 256
        error "msx/far12.asm: the dialogue's lines across the page's end"
        endif
        if (TK_W < 8) | (S_END > 255)
        error "msx/far12.asm: the letters' entry not one the VBL writes (8-15), or the dialogue past 255 VBLs"
        endif

x_ar_tick:
        ld a,(vbl_count)        ; clr_vt: the VBLs since the silence (msx/boss4.asm b4_life set clr_vl)
        ld hl,clr_vl
        ld b,(hl)
        ld (hl),a
        sub b
        ld e,a
        ld d,0
        ld hl,(clr_vt)
        add hl,de
        ld (clr_vt),hl
        ld a,(AR_ST)
        dec a
        jr z,ar_s1
        dec a
        jr z,ar_s2
        dec a
        jr z,ar_s3
        dec a
        ret z                   ; (state 4: $29's walk, in its own tick: x_ar_29)
        dec a
        jp z,ar_s5
        jp ar_talk

ar_s1:                          ; (state 1) the inputs cleared; $4C
        ld a,080h
        ld (ar_joy),a
        if V9K                  ; (jy2) nobody new comes, as in the arcade, whose records are spent by then: on this
        xor a                   ; edition the enemies still waiting for a slot come into the fight (msx/boss4.asm bi3)
        ld (sp_q),a
        ld (sp_q+SPQ_LEN),a
        ld (sp_q+2*SPQ_LEN),a
        endif
        ld de,AR_E4C
        call ar_due
        ret c
        ld a,04Ch
        call sfx
        jr ar_next
ar_s2:                          ; (state 2) 45 ticks, then STAGE CLEAR and the jingle
        ld de,AR_ECL
        call ar_due
        ret c
        ld a,3
        call ar_clr
        if V9K                  ; (jy2) STAGE CLEAR by the V9990 (msx/v9k/v9map4.asm r4_scon, FAR35)
        ld hl,r4_scon35
        call ar_f35
        endif
        ld a,03Bh
        call sfx
        jr ar_next
ar_s3:                          ; (state 3) 160 ticks, then STAGE CLEAR off and $29 (the street slot free: the
        ld de,AR_E29            ; explosions are long over by then)
        call ar_due
        ret c
        ld a,(sl_blk)
        or a
        if V9K                  ; (jy2) whoever is alive goes on and $29 comes all the same, as in the arcade (MAME j4x):
        call nz,ar_s0to1        ; with RoboCop's keys off nothing else would free his slot
        else
        ret nz
        endif
        ld a,2
        call ar_clr
        if V9K                  ; (jy2) and off
        ld hl,r4_scof35
        call ar_f35
        endif
        call ar_spawn
        ld a,AR_TUNE
        ld (mus_q),a
ar_next:
        ld hl,AR_ST
        inc (hl)
        ret
ar_due:                         ; DE = a VBL after the silence: carry while clr_vt is below it
        ld hl,(clr_vt)
        or a
        sbc hl,de
        ret
ar_clr:                         ; A = ED_PH: 3 STAGE CLEAR in the HUD's row (msx/weapons.asm), 2 the row as in the
        ld (ED_PH),a            ; fight; the row made again. b_on 0 with STAGE CLEAR, as ED-209's clear on map 1
        if V9K == 0             ; (jy2: ENEMY stays, its bar empty, as at map 2's end: STAGE CLEAR is sprites over the play)
        sub 3                   ; (msx/ed209.asm): x_w_hud writes STAGE CLEAR only while ENEMY is off (F7h7: the row
        neg                     ; kept ENEMY, no STAGE CLEAR); 1 again with the fight's row (ENEMY, its bar empty)
        ld (b_on),a
        endif
        ld a,0FFh
        ld (h_e),a
        ret

        if V9K
ar_f35: ld a,FAR35_BANK         ; (jy2) HL = an entry of msx/v9k/v9map4.asm's
        jp fx_far
ar_s0to1:                       ; (jy2) the street slot's enemy into sprite slot 1, the one of those up high and of the
        ld a,(sl_blk+SL_LEN)    ; falls; that one taken too: he leaves, until this map's enemies have more slots
        or a
        ret nz
        ld hl,sl_blk
        ld de,sl_blk+SL_LEN
        ld bc,SL_LEN
        ldir
        ret
        endif
ar_spawn:                       ; end4_spawn29 ($9D3C): $29 v1 at the camera's x + 128 + 176 (the arcade's camera: cam_x
        ld hl,sl_blk            ; + 256), or - 176 when he is right of the middle (the side away from him), y 607,
        ld b,SL_LEN             ; frame 1, facing him (obj_29's action 0: left when he is left of it)
as1:
        ld (hl),0
        inc hl
        djnz as1
        ld hl,(cam_x)
        ld de,256+128
        add hl,de               ; the view's middle
        push hl
        ld de,(rx)
        ex de,hl
        or a
        sbc hl,de               ; his x - the middle
        pop hl
        ld de,176
        jr c,as_r
        jr z,as_r
        or a
        sbc hl,de               ; he is right of it: from the left, facing right
        xor a
        jr as_set
as_r:
        add hl,de               ; from the right, facing left
        ld a,1
as_set:
        ld (SL0+en_face),a
        ld (SL0+en_x),hl
        ld hl,AR_Y
        ld (SL0+en_y),hl
        ld a,029h
        ld (SL0+en_type),a
        ld a,1
        ld (SL0+en_frame),a
        ld (sl_blk),a           ; (en_on)
        xor a
        ld (AR_AN),a
        dec a                   ; (msx/enemies.asm en_step: the boss bank's van_wo, a ret, in place of its tick, its
        ld (VN_WO),a            ; move and its hits)
        ret

x_ar_29:                        ; (F7h6) $29's tick (msx/enemies.asm en_step: the street slot's, VN_WO set), on the
        ld a,(AR_ST)            ; working copy before en_prep reads it, so its picture shows the frame in RAM: state 4
        cp 4                    ; its walk; state 6's first tick the lift (obj_29's action 2: vy -4.0 one tick, frame 10)
        jr z,ar_s4
        cp 6
        ret nz
        ld hl,en_frame
        ld a,(hl)
        cp 10
        ret z
        ld (hl),10
        ld hl,(en_y)
        ld de,-4
        add hl,de
        ld (en_y),hl
        ret
ar_s4:                          ; (state 4) obj_29's action 1: 2 px a tick toward him, frames 1-4 a frame every 5
        ld hl,(en_x)            ; ticks; within 48 px of him frame 9 and its action 2
        ld a,(en_face)
        rrca
        ld de,2
        jr nc,aw1
        ld de,-2
aw1:
        add hl,de
        ld (en_x),hl
        ld hl,AR_AN
        inc (hl)
        ld a,(hl)
        cp 5
        jr c,aw2
        ld (hl),0
        ld hl,en_frame
        ld a,(hl)
        and 3
        inc a                   ; 1, 2, 3, 4, 1, ...
        ld (hl),a
aw2:
        ld hl,(en_x)
        call ar_dhl
        cp 48
        ret nc
        ld a,9
        ld (en_frame),a
        jp ar_next
ar_dist:                        ; A = |$29's x - his x|, 255 at most (ar_dhl: HL = $29's x)
        ld hl,(SL0+en_x)
ar_dhl:
        ld de,(rx)
        or a
        sbc hl,de
        jr nc,ad1
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
ad1:
        ld a,h
        or a
        ld a,l
        ret z
        ld a,255
        ret

ar_s5:                          ; (state 5) end4_arrest ($C828, task_09): within 8 px the lift ($FFB3C6 bit 6: obj_29's
        call ar_dist            ; action 2, vy -4.0 one tick, frame 10) and the dialogue; else his joystick toward
        cp 8                    ; it ($0400 left, $0800 right)
        jr c,ar_lift
        ld hl,(SL0+en_x)
        ld de,(rx)
        or a
        sbc hl,de               ; carry: it is left of him
        ld a,084h
        jr c,a5j
        ld a,088h
a5j:
        ld (ar_joy),a
        ret
ar_lift:
        ld a,080h
        ld (ar_joy),a
        ld hl,PAL_RAM+2*TK_W    ; (F7h6) the letters' white (the arcade's palette 5): entry TK_W, which nothing else
        ld de,32                ; on the play field shows from here (build/archive/m2/f7/f7h6.md), white in each grade
        ld b,GRADES             ; to the map's end (the next map's x_map_set writes PAL_RAM again; the VBL writes
alw1:                           ; 8-15 every frame from it: msx/isr.asm). $29's lift: x_ar_29 at its next tick
        ld (hl),077h
        inc hl
        ld (hl),07h
        add hl,de
        dec hl
        djnz alw1
        ld hl,(clr_vt)          ; (states 5 and 6: end_talk from here, its box at once)
        ld (AR_T0),hl
        xor a
        ld (AR_TD),a
        call ar_next
        ld hl,tk_box1           ; talk_box ($1AE02): the 224 x 112 box from the view's (16, 32), black, on both
        call tk_hmmv2           ; pages: display lines 0-109 (the arcade's view lines 34-143; its first two lie
        ld hl,tk_box2           ; above the MSX's view), page lines 162-255 and 0-15
tk_hmmv2:                       ; HL -> two HMMVs (page 0's, page 1's), then the VDP idle (before the CPU's glyphs)
        if V9K                  ; (jy2) the V9958 draws nothing in this edition: the dialogue's box and letters are the
        ret                     ; V9990's, to come (the steps run on the arcade's time: AR_TD, the last one drawn)
        else
        push hl
        call vdp_cmd
        pop hl
        ld de,15
        add hl,de
        call vdp_cmd
        jp vdp_wait
        endif

ar_talk:                        ; (state 6) end_talk ($1AB20): talk_type's ticks due on the arcade's time (a VBL a tick)
        ld hl,(clr_vt)
        ld de,(AR_T0)
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,at0
        ld a,l
        cp S_END
        jr c,at1
at0:
        ld a,S_END
at1:
        ld c,a                  ; C = the steps due
at2:
        ld a,(AR_TD)
        cp c
        jr nc,at_blink
        inc a
        ld (AR_TD),a
        push bc
        call tk_step
        pop bc
        jr at2
at_blink:                       ; the hold: the cursor blinks (the arcade's frame count's bit 0: here a tick on, a
        cp S_HOLD+1             ; tick off)
        ret c
        cp S_CLEAR
        ret nc
        ld hl,AR_BL
        inc (hl)
        ld a,(hl)
        and 1                   ; (glyph 1 the cursor, 0 blank)
        ld b,a
        ld a,TK_X1+8*TK_N1
        jr tk_cell

tk_step:                        ; A = a step
        cp S_HOLD
        jr c,ts_l1
        ret z
        cp S_CLEAR
        ret c
        jr z,ts_clr
        cp S_END
        jr c,ts_l2
        ld b,0                  ; (the end) the cursor's cell cleared; end state 7: the round's end
        ld a,TK_X2+8*TK_N2
        call tk_cell
        xor a
        ld (ar_joy),a
        ld a,FL_CLEAR
        ld (flow),a
        ld a,4
        ld (ED_PH),a
        ret
ts_clr:                         ; talk_clear: the line's row in the box
        ld hl,tk_row
        jr tk_hmmv2
ts_l1:
        dec a
        ld hl,tk_line1
        ld c,TK_X1
        jr ts_ch
ts_l2:
        sub S_CLEAR+1
        ld hl,tk_line2
        ld c,TK_X2
ts_ch:                          ; A = its index, HL -> the line's glyphs, C = its first x: the character, then the
        ld e,a                  ; cursor in the next cell
        ld d,0
        add hl,de
        add a,a
        add a,a
        add a,a
        add a,c
        push af
        ld b,(hl)
        call tk_cell
        pop af
        add a,8
        ld b,1
tk_cell:                        ; A = x, B = a glyph: its 8 rows of 4 bytes at (x, TK_PY) on pages 0 and 1 (msx/hud.asm
        if V9K                  ; (jy2: tk_hmmv2's)
        ret
        else
        srl a                   ; hc_page: each line's address set with the interrupts off)
        ld l,a
        ld h,0
        ld de,(TK_PY*128)&03FFFh
        add hl,de
        ex de,hl                ; DE = A13-A0
        ld l,b
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,tk_glyph
        add hl,bc
        push hl
        push de
        ld a,(TK_PY*128)>>14
        call hc_page
        pop de
        pop hl
        ld a,((TK_PY*128)>>14)+2
        jp hc_page
        endif

; the HMMVs (R#32-R#46: SX, SY, DX, DY, NX, NY, CLR, ARG, CMD), page 0's then page 1's (DY + 256)
tk_box1:
        db 0,0,0,0, 16,0, AR_R23,0, 224,0, 256-AR_R23,0, TK_K*011h,0,0C0h
        db 0,0,0,0, 16,0, AR_R23,1, 224,0, 256-AR_R23,0, TK_K*011h,0,0C0h
tk_box2:
        db 0,0,0,0, 16,0, 0,0, 224,0, 110-256+AR_R23,0, TK_K*011h,0,0C0h
        db 0,0,0,0, 16,0, 0,1, 224,0, 110-256+AR_R23,0, TK_K*011h,0,0C0h
tk_row:
        db 0,0,0,0, 16,0, TK_PY,0, 224,0, 8,0, TK_K*011h,0,0C0h
        db 0,0,0,0, 16,0, TK_PY,1, 224,0, 8,0, TK_K*011h,0,0C0h
        if MG_SLIDE
        include "magfast12.asm"
        if (j_mfh12-mfh12) | (j_mfu12-mfu12) | (j_mfc12-mfc12) | (j_mfd12-mfd12)
        error "msx/far12.asm: j_mf*12 are not msx/magfast.inc's"
        endif
        endif
        if MG_SLIDE
        if $ > 0B800h
        error "msx/far12.asm: code at B800h on (the MSX Pico+ rule)"
        endif
        endif
