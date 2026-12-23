; msx/kid27e.asm (included by msx/far29.asm with M7_ON 1; F12c15, 2026-11-27): map 7's kidnapper $27's hit and death
; and the end states once he is gone (t02_map7 $98B8's sub-state 6; t02_maps' $FFB235: end_holster $9A12, end_voice
; $9A22, end7_wait $9B84, $9B9C with task_09's end7_rescue $C894 and obj_28's v28_walk $C780, $9B5C; REA). Out of FAR22
; for its room (msx/far22.asm's B800h): msx/kid27.asm's stubs call it through fx_far (FAR_AT+30, +33, +36).

x_k7h:                         ; (F12c16) RoboCop's shots on his box: obj_step3 ($4A40; REA) against hit_boxes ($D334)
        ld a,(cur_slot)         ; [$27 - 1] = $D2C6, by frame - 1: frame 4's list $D2F4 (REA read_bytes): two boxes
        push af                 ; (dx, dy, half w, half h) (8, -24, 8, 24), the body, and (24, -44, 24, 4), the arm and
        ld a,7                  ; gun held out; dx mirrored when he faces left (box_hit $7DC2: the x register's bit 31; I:
        ld (cur_slot),a         ; the arm points at RoboCop). (msx/ed25.asm e5_hshot's slot 7: weapon 2's once-through
        ld bc,8                 ; mark, $25's slot, gone by now.) Energy 1: a hit kills him; points 0 ($1F16)
        ld de,-24
        ld hl,24*256+8
        call xk7_box
        jr nz,xk7h1
        ld bc,24
        ld de,-44
        ld hl,4*256+24
        call xk7_box
xk7h1:
        pop bc
        push af
        ld a,b
        ld (cur_slot),a
        pop af
        ret z
        ld a,9                  ; dying: frame 8 for 6 ticks, 9 for 17, then gone (V MAME run6 4388, 4400, 4434); both draw
        ld (k7_act),a           ; nothing (V run6 snaps 0124, 0125: only the president is seen): his slot off (k7_slot)
        ld a,8
        ld (k7_f),a
        xor a
        ld (k7_tg),a
        ld a,23
        ld (k7_n),a
        ld a,048h               ; (F12c18) the death cry $48: obj_damage's for sound_class $4C90[$27] = 1 (REA read_bytes
        jp sfx                  ; $4CB7); his shots on him send nothing else (obj_step3's $1D is class 2's)

xk7_box:                       ; (F12c16) BC = dx out on his facing side, DE = dy, HL = half h x 256 + half w: shot_hit
        ld (bx_b+4),hl          ; on the box (bx_b: x, y, half w, half h; NZ a hit)
        ld hl,K7_Y
        add hl,de
        ld (bx_b+2),hl
        ld a,(k7_face)
        or a
        jr z,xkb1
        ld a,c
        cpl
        ld c,a
        ld a,b
        cpl
        ld b,a
        inc bc
xkb1:
        ld hl,(k7_x)
        add hl,bc
        ld (bx_b),hl
        jp shot_hit

x_k7d:                          ; (F12c15) dying (his death frames 8 and 9, unseen); at the 24th tick he is gone: t02_map7's
        ld hl,k7_n              ; sub-state 6 ($98FC-$991A): $28 +$27 0, frame 1, facing 1; the clock stops ($FF8FB9 bit
        dec (hl)                ; 0: no more projectiles); $FFB235 = 1; no $C0 nor $01 (the boss tune plays on)
        ld a,(hl)
        cp 17
        jr nz,xk7d0
        ld a,9
        ld (k7_f),a
xk7d0:
        or a
        ret nz
        ld a,10
        ld (k7_act),a
        ld a,1
        ld (k8_f),a
        ld (k8_fc),a
        ld (k7_end),a
        xor a
        ld (k8_sh),a
        ld (t_run),a
        ld (clr_ev),a
        ld a,(k8_an)            ; (his held count: k8_an is +$1C + 1)
        dec a
        ld (k8_c),a
        ld a,080h               ; (task_09: the inputs cleared while the end runs; msx/lift_far.asm x_lift_tick applies ar_joy)
        ld (ar_joy),a
        ld hl,4                 ; msx/far2.asm x_ed_clr's VBLs (map 1's table: his state at 4, $4A at 84, $4C at 132) from 4:
        ld (clr_vt),hl          ; map 7's state 1 is 4 VBLs before map 1's events (V MAME run6: state 1 at 4434, $4A at
        ld a,(vbl_count)        ; 4514, $4C at 4562; map 1: the silence 2777, $4A 2861, $4C 2909)
        ld (clr_vl),a
        ret

x_k7e:                         ; (F12c15) $27 gone: map 7's end states (t02_maps $FFB235; docs/ARCADE_ANALYSIS.md "The end
        ld a,(clr_ev)           ; states"). 1 end_holster and 2 end_voice: x_ed_clr's events 0-2 (his holster, $4A, $4C),
        cp 3                    ; called from msx/ed25.asm e5v_27's end while clr_ev < 3
        ret c
        ld a,(k7_end)
        cp 4
        jr nc,xk7e4
        ld a,3                  ; 3 (end7_wait $9B84): from $4C ($FFB53A 45), 46 ticks, no jingle: x_ed_clr's VBL 224
        ld (k7_end),a           ; (132 + 92: V run6, state 4 at 4654)
        call xk7_vt
        ld de,224
        or a
        sbc hl,de
        ret c
        ld a,4
        ld (k7_end),a
        ret
xk7e4:
        jr nz,xk7e5
        ld hl,(rx)              ; 4 ($9B9C; task_09's end7_rescue $C894): within 48 px of $28, state 5 and he stops (speed 0,
        ld de,(k8_x)            ; +$47 1); else RoboCop's joystick toward him ($0800 right, $0400 left: ar_joy 88h, 84h)
        or a
        sbc hl,de
        push af
        call abs_hl
        ld de,48
        or a
        sbc hl,de
        jr nc,xk7r1
        pop af
        ld a,5
        ld (k7_end),a
        ld a,1
        ld (k8_st),a
        ld a,080h
        ld (ar_joy),a
        ret
xk7r1:
        pop af                  ; (F12c16) v28_walk ($C780): toward him at 1.5 a tick, +$14 = rx < x (facing 1: walking
        ld de,-0180h            ; left); F12c15 had the signs the other way round (he walked away). RoboCop stands: the
        ld b,1                  ; arcade's run6 keeps him at x 835 from state 1 to 6 (V log.txt 4434-4720: end7_rescue's
        jr c,xk7r2              ; $FF8DD0 drive leaves his holster state still), so ar_joy stays 80h (no input)
        ld de,0180h
        ld b,0
xk7r2:
        ld a,b
        ld (k8_fc),a
        ld hl,k8_xf             ; (msx/kid27.asm k7_mv's 8.8 move: his x += DE)
        ld a,(hl)
        add a,e
        ld (hl),a
        ld a,0
        adc a,a
        ld c,a
        ld a,d
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(k8_x)
        add hl,de
        ld e,c
        ld d,0
        add hl,de
        ld (k8_x),hl
        ld hl,k8_c              ; frames 1-4, the next when his count is 0 (then 4): every 5 ticks
        ld a,(hl)
        or a
        jr z,xk7r3
        dec (hl)
        ret
xk7r3:
        ld (hl),4
        ld hl,k8_f
        inc (hl)
        ld a,(hl)
        cp 5
        ret c
        ld (hl),1
        ret
xk7e5:
        cp 6
        jr nc,xk7e6
        ld a,6                  ; 5 ($9B5C end7_talkgo: $FFBD8E 1) -> 6 at the next tick (V MAME run6: 6 at 4720)
        ld (k7_end),a
        call xk7_vt
        ld (k7_v6),hl
        xor a
        ld (t7_td),a
        ret
xk7e6:                          ; (F12c17) 6 (end4_talk $9B6C: end_talk till $FFBD8E 2): talk7 ($1BCDA) typed by t7_step,
        cp 7                    ; talk_type's call a logic tick (2 VBLs) from the state's first tick: call n at +2(n-1)
        ret z                   ; VBLs, T7_STEPS in all (238: FFFD's hold over at +474); $C0 and state 7 at +476 (V run6
        call xk7_vt             ; 4720, 4866 ($4B: call 74, line 3's first character), 5195, 5196)
        ld de,(k7_v6)
        or a
        sbc hl,de
        push hl
        srl h
        rr l
        inc hl                  ; the calls due
        ld a,h
        or a
        jr nz,xk7e6b
        ld a,l
        cp T7_STEPS+1
        jr c,xk7e6c
xk7e6b:
        ld a,T7_STEPS
xk7e6c:
        ld c,a
xk7e6d:
        ld a,(t7_td)
        cp c
        jr nc,xk7e6a
        inc a
        ld (t7_td),a
        push bc
        call t7_step
        pop bc
        jr xk7e6d
xk7e6a:
        pop hl
        ld de,476
        or a
        sbc hl,de
        ret c
        ld a,7                  ; 7 (end_last $9AC6): $C0 (music_full: no fade came, so nothing changes), and the ending
        ld (k7_end),a           ; at once: msx/far2.asm x_flow_go sends map 7 straight to fg_next (round 10: no jingle,
                                ; shutter, text nor points; stage_award_codes $3BF0: 00 for map 7). (F12c18) The tune $39
                                ; plays on (MAME's clean capture: the YM3812's key-ons go on through the dialogue and the
                                ; ending's 78 black steps until its $33), so no MQ_STOP here: FAR13's ns1 sends tune 1
        ld a,FL_CLEAR
        ld (flow),a
        ret

xk7_vt:                          ; HL = clr_vt: the VBLs since its start, counted on (as msx/far2.asm x_ed_clr does)
        ld a,(vbl_count)
        ld hl,clr_vl
        ld b,(hl)
        ld (hl),a
        sub b
        ld e,a
        ld d,0
        ld hl,(clr_vt)
        add hl,de
        ld (clr_vt),hl
        ret

; (F12c17) talk_type ($1AB68) on map 7, a call a step (xk7e6): its first call the box (talk_box $1AE02: 224 x 112 px
; from the view's (16, 32), tile $256C, black: display lines 0-95 (T7_BH), the arcade's 32-143), then talk7's words
; (tools/msxtalk.py talk7.inc): a character a call with the cursor (tile $8B) in the next cell; FFFF the cursor's cell
; cleared and the next line's header; FFFE 32 calls with the cursor blinking (on after even calls: F12c18), then
; talk_clear ($1AEAC) and the next line; FFFD the same, then the end. Drawn into the play field's pages 0 and 1 where
; the view shows them at the first call (the camera stays: nx_r23, and the page x of display x 0), under the sprites;
; the letters in entry T7_W, white from the first call to the map's end (as map 4's TK_W: the VBL writes 8-15).
T7_HOLD:   equ 32               ; talk_type's FFFE $4020 and FFFD $8020: 32 calls
t7_step:
        ld a,(t7_td)
        dec a
        jr nz,t7s1
        if V9K == 0             ; (ot2) the V9990 edition draws the box and its words from t7_td, t7_p, t7_x, t7_y, t7_h and t7_k
        ld a,(nx_r23)
        ld (t7_r23),a
        call t7_ox0
        ld (t7_ox),a
        ld hl,PAL_RAM+2*T7_W
        ld de,32
        ld b,GRADES
t7s0:
        ld (hl),077h
        inc hl
        ld (hl),07h
        add hl,de
        dec hl
        djnz t7s0
        ld de,16                ; the box: display x 16, line 0, 224 x T7_BH
        ld bc,T7_BH*256+224
        call t7_fill
        call vdp_wait
        endif
        ld hl,t7_script
        jr t7_head
t7s1:
        ld a,(t7_h)
        or a
        jr nz,t7_hold
        ld hl,(t7_p)
        ld a,(hl)
        inc hl
        ld (t7_p),hl
        cp 0FDh
        jr c,t7_char
        jr z,t7s2               ; FFFD (A nonzero)
        inc a
        jr z,t7s3               ; FFFF
        xor a                   ; FFFE
t7s2:
        ld (t7_k),a
        ld a,T7_HOLD
        ld (t7_h),a
        ret
t7s3:
        ld b,0
        call t7_cur
        ld hl,(t7_p)
        jr t7_head
t7_hold:
        ld a,(t7_td)
        and 1
        xor 1                   ; (F12c18) on after even calls (MAME's clean capture, build/f12c18: all three holds)
        ld b,a
        call t7_cur
        ld hl,t7_h
        dec (hl)
        ret nz
        ld a,(t7_k)             ; FFFD's end (call 238, +474 VBLs): its talk_clear is left to the ending's black screen
        or a                    ; at +476 (F12c17's first runs: the fill's wait held the V9938's hand-off back 8 VBLs)
        ret nz
        if V9K == 0
        ld de,T7_CY0*256+16     ; talk_clear: the lines' rows in the box
        ld bc,T7_CH*256+224
        call t7_fill
        call vdp_wait
        endif
        ld hl,(t7_p)
t7_head:                        ; HL -> a line's header: x, display line, sound
        ld a,(hl)
        ld (t7_x),a
        inc hl
        ld a,(hl)
        ld (t7_y),a
        inc hl
        ld a,(hl)
        ld (t7_s),a
        inc hl
        ld (t7_p),hl
        ret
t7_char:                        ; A = a glyph at the cursor's cell, the cursor in the next; the line's sound
        ld b,a
        call t7_cur
        ld hl,t7_x
        ld a,(hl)
        add a,8
        ld (hl),a
        ld b,1
        call t7_cur
        ld hl,t7_s
        ld a,(hl)
        or a
        ret z
        ld (hl),0
        jp sfx
t7_cur:                         ; B = a glyph (0 blank, 1 the cursor) at the cursor's cell
        if V9K
        ret
        else
        ld a,(t7_x)
        ld c,a
        ld a,(t7_y)
        ld l,b
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,t7_glyph
        add hl,de
        ld b,a
        ld a,(t7_r23)
        add a,b
        ld d,a                  ; D = its first row's page line (the ring wraps at 256)
        ld a,(t7_ox)
        add a,c
        ld e,a                  ; E = its page x
        ld b,8
t7c1:
        push bc
        ld c,(hl)
        push hl
        xor a
        call t7_row
        ld a,1
        call t7_row
        pop hl
        inc hl
        inc d
        pop bc
        djnz t7c1
        ret
t7_row:                         ; A = page, D = page line, E = page x (even), C = 8 pixels (bit 7 the left): 4 bytes
        add a,a
        bit 7,d
        jr z,t7r0
        inc a
t7r0:
        di
        out (VDP_CTRL),a
        ld a,08Eh
        out (VDP_CTRL),a        ; R#14 = A16-A14 (each pair with the interrupts off, as msx/hud.asm hc_page)
        ei
        ld a,d
        rrca
        and 080h
        ld l,a
        ld a,e
        srl a
        or l
        di
        out (VDP_CTRL),a
        ld a,d
        and 07Eh
        rrca
        or 040h
        out (VDP_CTRL),a        ; write from A13-A0
        ei
        ld h,c
        ld b,4
t7r1:
        ld l,T7_K*011h
        sla h
        jr nc,t7r2
        ld a,l
        xor (T7_K^T7_W)*010h
        ld l,a
t7r2:
        sla h
        jr nc,t7r3
        ld a,l
        xor T7_K^T7_W
        ld l,a
t7r3:
        ld a,l
        out (VDP_DATA),a
        djnz t7r1
        ret
t7_ox0:                         ; A = the page x of display x 0 (tools/checkframe.py: 8 x R#26 - R#27 on the V9958, the
        ld a,(is9958)           ; V9938's R#18 adjust)
        or a
        jr z,t7o1
        ld a,(nx_b)
        and 7
        ld b,a
        ld a,(nx_a)
        add a,a
        add a,a
        add a,a
        sub b
        ret
t7o1:
        ld a,(nx_b)
        and 15
        xor 7
        ld b,a
        ld a,7
        sub b
        ret
t7_fill:                        ; E = display x, D = display line, C = width, B = lines: T7_K on pages 0 and 1, cut at
        ld a,(t7_ox)            ; the page's right edge and the ring's last line
        add a,e
        ld e,a
        ld a,(t7_r23)
        add a,d
        ld d,a
        neg
        jr z,t7f2
        cp b
        jr nc,t7f2
        push bc
        push de
        ld b,a
        call t7f2
        pop de
        pop bc
        ld a,d
        neg
        ld l,a
        ld a,b
        sub l
        ld b,a
        ld d,0
t7f2:
        ld a,e
        neg
        jr z,t7f3
        cp c
        jr nc,t7f3
        push bc
        push de
        ld c,a
        call t7f3
        pop de
        pop bc
        ld a,e
        neg
        ld l,a
        ld a,c
        sub l
        ld c,a
        ld e,0
t7f3:
        xor a
        call t7f4
        ld a,1
t7f4:                           ; A = page: one HMMV, its R#32-R#46 on the stack (msx/vdp.asm vdp_cmd)
        push bc
        push de
        ld hl,-16
        add hl,sp
        ld sp,hl
        push hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),e
        inc hl
        ld (hl),0
        inc hl
        ld (hl),d
        inc hl
        ld (hl),a
        inc hl
        ld (hl),c
        inc hl
        ld (hl),0
        inc hl
        ld (hl),b
        inc hl
        ld (hl),0
        inc hl
        ld (hl),T7_K*011h
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0C0h
        pop hl
        call vdp_cmd
        ld hl,16
        add hl,sp
        ld sp,hl
        pop de
        pop bc
        ret
        endif
