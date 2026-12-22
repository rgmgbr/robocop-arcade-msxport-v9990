; msx/arrest9k.asm (jy5; included by msx/far12.asm in the V9990 edition, in place of the MSX2 edition's arrest there):
; map 4's end (t02_maps $94AA's end states; docs/ARCADE_ANALYSIS.md "Map 4's end states", "The dialogue") at the arcade's
; own times, measured in MAME (run j4e, the frames after the silence $01; j4n, j4x, j4b tick by tick). The game's tick is
; two VBLs, the arcade's two frames: a VBL stands for a frame, as in msx/far2.asm ecl_tab. clr_vt: the VBLs since the
; silence (msx/boss4.asm b4_life, six ticks after the last vehicle is gone).
;
; AR_ST 1 the silence: his keys dead (task_09); 2: $4C at 4; 3: STAGE CLEAR with the jingle $3B at 96, off at 414; 4: the
; arresting man $29 at 416 with the tune $31 (AR_TUNE; without an OPL AR_TUNS), in a block of his own (msx/ram.inc AR_BLK:
; whoever is alive stays where he is), 2 px a tick to within 48 px of RoboCop; 5: RoboCop walks to him, 2 px a tick, to
; within 8 px; 6: the man is lifted (4 px up, frame 10) and they talk, to the round's end. The talk is bytes for the
; renderer (AR_BOX, AR_LN, AR_NC, AR_CU): the box 4 VBLs after the lift was asked, a character every 2 from 6 on
; (talk_type, $1AB20).
AR_E4C:    equ 4                ; the voice $4C
AR_ECL:    equ 96               ; STAGE CLEAR and $3B
AR_EOF:    equ 414              ; STAGE CLEAR goes
AR_E29:    equ 416              ; the man and $31
AR_BXT:    equ 4                ; the box, from the tick that asked the lift (j4e: 9113, the box 9115)
AR_TKT:    equ 6                ; the first character (9117)
AR0:       equ AR_BLK-en_on     ; (the man's record: AR0 + en_x is its x)
AR_TUNS:   equ 11               ; (HW62) $31 on the SCC and the PSG as loud as round 1's tune (tools/msxmusic.py ARREST): the
                                ; attract's own, AR_TUNE, is 6.6 dB softer there. With an OPL 11 is the jingle (msx/opl4/oki.asm ok_jg)

x_ar_29:                        ; (msx/enemies.asm en_step's hook for $29 in the street slot: never in this edition)
        ret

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
        ld hl,r_energy          ; player_loss $735E: no loss once the clock is stopped ($FF8FB9 bit 0), nor its flash: those
        ld a,(AR_EN)            ; still alive jump at him through the end (MAME j4x); they run before this, in the same tick,
        cp (hl)                 ; his next one after. AR_EN: his energy at the silence (msx/boss4.asm b4_life), or more since
        jr z,ark1               ; (dying at the silence, he comes back with a new life's)
        jr nc,ark0
        ld a,(hl)
        ld (AR_EN),a
        jr ark1
ark0:   ld (hl),a
        xor a
        ld (r_hurt),a
ark1:
        call ar_man             ; $29's own tick
        ld a,(AR_ST)
        dec a
        jr z,ar_s1
        dec a
        jr z,ar_s2
        dec a
        jr z,ar_s3
        dec a
        ret z                   ; (4: the man's walk, ar_man)
        dec a
        jp z,ar_s5
        jp ar_talk

ar_s1:                          ; (state 1) his keys dead; $4C
        ld a,080h
        ld (ar_joy),a
        xor a                   ; (jy2) nobody new comes (by now nobody waits: msx/boss4.asm bt_set)
        ld (sp_q),a
        ld (sp_q+SPQ_LEN),a
        ld (sp_q+2*SPQ_LEN),a
        ld de,AR_E4C
        call ar_due
        ret c
        ld a,04Ch
        call sfx
        jr ar_next
ar_s2:                          ; (state 2) STAGE CLEAR and the jingle
        ld de,AR_ECL
        call ar_due
        ret c
        ld a,3
        call ar_clr
        ld hl,r4_scon35         ; (msx/v9k/v9map4.asm r4_scon, FAR35)
        call ar_f35
        ld a,03Bh
        call sfx
        jr ar_next
ar_s3:                          ; (state 3) off at 414, the man at 416
        ld de,AR_EOF
        call ar_due
        ret c
        ld a,(ED_PH)
        cp 3
        jr nz,as31
        ld a,2
        call ar_clr
        ld hl,r4_scof35
        call ar_f35
as31:   ld de,AR_E29
        call ar_due
        ret c
        call ar_spawn
        ld a,(opl_on)           ; (HW62) as msx/sound.asm x_snd_tick: 0, the tunes are the SCC's and the PSG's
        or a
        ld a,AR_TUNE
        jr nz,as32
        ld a,AR_TUNS
as32:   ld (mus_q),a
ar_next:
        ld hl,AR_ST
        inc (hl)
        ret
ar_due:                         ; DE = a VBL after the silence: carry while clr_vt is below it
        ld hl,(clr_vt)
        or a
        sbc hl,de
        ret
ar_clr:                         ; A = ED_PH: 3 with STAGE CLEAR, 2 as in the fight; the HUD's row made again (ENEMY stays,
        ld (ED_PH),a            ; its bar empty)
        ld a,0FFh
        ld (h_e),a
        ret
ar_f35: ld a,FAR35_BANK         ; HL = an entry of msx/v9k/v9map4.asm's
        jp fx_far

ar_spawn:                       ; end4_spawn29 ($9D3C): $29 v1 at the camera's x + 128 + 176 (the arcade's camera: cam_x
        ld hl,AR_BLK            ; + 256), or - 176 when he is right of the middle (the side away from him), y 607,
        ld b,SL_LEN             ; facing him; not drawn until its first own tick (MAME j4n 4236: frame 0)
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
        ld (AR0+en_face),a
        ld (AR0+en_x),hl
        ld hl,AR_Y
        ld (AR0+en_y),hl
        ld a,029h
        ld (AR0+en_type),a
        ld a,1
        ld (AR0+en_frame),a
        ld (AR0+en_hid),a
        ld (AR_BLK),a           ; (en_on)
        ld a,3                  ; (its count of 5 ticks a frame: frame 1 in its first tick alone, then 5 each: j4n 4237 on)
        ld (AR_AN),a
        xor a
        ld (AR_TD),a
        ret

ar_man:                         ; $29's tick (obj_29 $9C5C): state 4 its walk, 2 px a tick toward him, frames 1-4 a frame
        ld a,(AR_BLK)           ; every 5 ticks; the tick that finds it within 48 px of him: frame 9, still (state 5)
        or a
        ret z
        ld a,(AR_ST)
        cp 4
        ret nz
        xor a
        ld (AR0+en_hid),a
        ld hl,(AR0+en_x)
        call ar_dhl
        cp 48
        jr nc,arm1
        ld a,9
        ld (AR0+en_frame),a
        jp ar_next
arm1:
        ld hl,(AR0+en_x)
        ld de,2
        ld a,(AR0+en_face)
        rrca
        jr nc,arm2
        ld de,-2
arm2:
        add hl,de
        ld (AR0+en_x),hl
        ld hl,AR_AN
        inc (hl)
        ld a,(hl)
        cp 5
        ret c
        ld (hl),0
        ld hl,AR0+en_frame
        ld a,(hl)
        and 3
        inc a                   ; 1, 2, 3, 4, 1, ...
        ld (hl),a
        ret
ar_dist:                        ; A = |$29's x - his x|, 255 at most (ar_dhl: HL = $29's x)
        ld hl,(AR0+en_x)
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

ar_s5:                          ; (state 5) end4_arrest ($C828, task_09): his joystick toward the man ($0400 left, $0800
        ld a,(AR_TD)            ; right) till he is within 8 px; the next tick lifts the man ($FFB3C6 bit 6: obj_29's
        or a                    ; action 2, vy -4.0 one tick, frame 10), RoboCop takes his end pose (AR_ST 6) and the talk
        jr nz,ar_lift           ; begins (end_talk)
        call ar_dist
        cp 8
        jr c,ar_near
        ld hl,(AR0+en_x)
        ld de,(rx)
        or a
        sbc hl,de               ; carry: it is left of him
        ld a,084h
        jr c,a5j
        ld a,088h
a5j:
        ld (ar_joy),a
        ret
ar_near:
        ld a,080h
        ld (ar_joy),a
        ld (AR_TD),a
        ld hl,(clr_vt)
        ld (AR_T0),hl
        ret
ar_lift:
        xor a
        ld (AR_TD),a
        ld a,10
        ld (AR0+en_frame),a
        ld hl,AR_Y-4
        ld (AR0+en_y),hl
        jp ar_next

ar_talk:                        ; (state 6) end_talk ($1AB20) by the VBLs since the lift was asked: the box, then
        ld hl,(clr_vt)          ; talk_type's ticks due, one every 2 (tk_step)
        ld de,(AR_T0)
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,at0
        ld a,l
        cp AR_BXT
        ret c
        ld a,1
        ld (AR_BOX),a
        ld a,l
        sub AR_TKT
        ret c
        srl a
        inc a
        cp S_END
        jr c,at1
at0:
        ld a,S_END
at1:
        ld c,a                  ; C = the steps due
at2:
        ld a,(AR_TD)
        cp c
        ret nc
        inc a
        ld (AR_TD),a
        call tk_step
        jr at2

tk_step:                        ; A = a step (msx/far12.asm's S_*): what stands on the screen after it; BC kept
        cp S_HOLD+2
        jr nc,tk_s1
        cp S_HOLD
        ret nc                  ; (13, 14: line 1 whole, its cursor)
        ld (AR_NC),a            ; 1-12: line 1's characters, the cursor after the last one
        ld a,1
        ld (AR_LN),a
tk_cur: ld (AR_CU),a
        ret
tk_s1:  cp S_CLEAR
        jr nc,tk_s2
        cpl                     ; 15-44: the cursor off at 15, on at 16, ... (j4e 9145-9203)
        and 1
        jr tk_cur
tk_s2:  jr nz,tk_s3
        ld a,2                  ; 45: the row wiped (talk_clear), line 2 to come
        ld (AR_LN),a
        xor a
        ld (AR_NC),a
        jr tk_cur
tk_s3:  cp S_END
        jr nc,tk_end
        sub S_CLEAR             ; 46-69: line 2's
        ld (AR_NC),a
        ld a,1
        jr tk_cur
tk_end: xor a                   ; 70: the cursor gone; end state 7: the round's end
        ld (AR_CU),a
        ld (ar_joy),a
        ld a,FL_CLEAR
        ld (flow),a
        ld a,4
        ld (ED_PH),a
        ret
