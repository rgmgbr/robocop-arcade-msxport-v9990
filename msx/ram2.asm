; msx/ram2.asm: the code run from RAM, at RAM2_AT up to RAM2_END (msx/equ.inc): the room the fixed code
; banks (16 KiB, full) no longer have. tools/mkrom.py assembles it after msx/game.asm, with that build's
; labels (main_labels.inc), into the ROM bank RAM2_BANK; game.asm's init copies it to RAM2_AT. Its entry
; points are the jump table below, in the order msx/equ.inc names them (mkrom checks: j_NAME at NAME).

        include "main_labels.inc"

        org RAM2_AT
j_cr_init:   jp x_cr_init
j_cr_tick:   jp x_cr_tick
j_cr_feed:   jp x_cr_feed
j_cr_move:   jp x_cr_move
j_cr_airx:   jp x_cr_airx
j_cr_land:   jp x_cr_land
j_en_room:   jp x_en_room
j_fo_patch:  jp x_fo_patch
j_fo_nbr:    jp x_fo_nbr
j_cr_wallj:  jp cr_wall
j_sw_hgrp:                      ; (cf4c) the colour writers' group hook (A = the group's place, A and F kept):
        ret                     ; one table: ret; a split's pass: push af (msx/swfar.asm sw_hooks), SW_V = the
shg_a:  add a,0                 ; place + the pass's 64 (table B's indices, SW_IB)
        ld (SW_V),a
        pop af
        ret
j_ex_spawn:  jp x_ex_spawn      ; (F7h2: map 4's boss set's death, msx/boss4.asm in FAR11) the sprite explosion

        include "crates.asm"
        include "fieldnb.asm"

; The enemies' rows that cannot all be drawn (the attribute table's 32 less the tag's and his: a big
; composition of his, a street thug and a gunman falling or lying in slot 1 can pass it even with all
; their pairs cut), or a line still over 8 after the budget's cuts (two enemies' boxes beside his on the
; same lines: a gunman fallen to the street by a street thug, test27's checks): a dying enemy gives way,
; gone at once (slot 1's first, then slot 0's), rather than the live one losing its last rows (a thug's
; legs), RoboCop losing his (his sprites follow the enemies' in the table) or a body drawn in part. The
; bike's explosions and wheels give way too: effects only.
        if V9K
x_en_room:                      ; (jy5) the V9990 edition has no robo_sprites: never called, its room map 4's code, run from the
        ret                     ; places msx/v9k/v9gate4.asm r4_ram changes in this RAM copy on map 4 only: every other byte of
                                ; RAM2 and RAM3, and its place, is test ROM 54's (tests/test_jy5.py)
x4_bmc:                         ; (bm_reqc) the grenade's explosion: the table's, at the arcade's place, the grenade's y + 8
        push hl
        ld hl,8
        add hl,de
        ex de,hl
        pop hl
x4_exs:                         ; (j_ex_spawn) HL = x, DE = y, the arcade's own place of an explosion $0E (explosion_spawn: its
        push hl                 ; maker's and the offset of its type, $5136): the first free of EX4's eight places (msx/ram.inc),
        ld hl,EX4               ; picture 1 this tick (msx/v9k/v9gate4.asm ex4_step starts the next one, before any maker); C
        ld b,EX4_N              ; made, NC none free. A, BC, HL spent
xe41:   ld a,(hl)
        or a
        jr z,xe42
        ld a,l
        add a,EX4_L
        ld l,a
        djnz xe41
        pop hl
        ret
xe42:   ld (hl),1               ; (its picture; its tick EX4_T)
        inc hl
        ld (hl),1
        inc hl
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
        inc hl
        ld (hl),e
        inc hl
        ld (hl),d
        scf
        ret
x4_exf:                         ; (ex_first's last store) the motorcycle's first explosion: the table's too, 8 lower; the slot
        ld (en_yf),a            ; itself is drawn no more (en_hid, the motorcycle's own, as its tick left it: 1)
        ld hl,(en_y)
        ld de,8
        add hl,de
        ex de,hl
        ld hl,(en_x)
        jr x4_exs
x4_ex7:                         ; (x_ex_ai) the slot's tick: msx/v9k/v9gate4.asm x7_m4
        ld hl,x7_m4f
        ld a,FAR36_BANK
        jp fx_far
        if (EX4&255)+EX4_N*EX4_L > 256
        error "msx/ram2.asm x4_exs: EX4 crosses a page"
        endif
        if (x4_bmc-X4_BMC) | (x4_exs-X4_EXS) | (x4_exf-X4_EXF) | (x4_ex7-X4_EX7)
        error "msx/ram2.asm: map 4's entries in x_en_room's room not at msx/ram.inc's X4_"
        endif
        ds X4_END-$, 0
        else
x_en_room:                      ; (robo_sprites, b_room set)
        ld ix,e_nb
        call rows_sum           ; A = the enemies' rows after the budget's cuts
        ld hl,b_room
        cp (hl)
        jr z,xer_lines
        jr nc,xer_go
xer_lines:
        ld a,(e_nb)             ; each enemy band: its fullest line after the cuts
        or a
        ret z
        ld b,a
        ld ix,e_bands
xer1:
        push bc
        ld a,(ix+0)
        call band_max
        pop bc
        cp 9
        jr nc,xer_go
        inc ix
        inc ix
        djnz xer1
        ret
xer_go:
        ld hl,sl_blk+SL_LEN     ; slot 1 dying?
        ld de,db_blk+DB_LEN
        call xer_one
        ret z
        ld hl,(db_own0)         ; slot 0 (or the hostage, when she drew through its block: en_update)
        ld de,db_blk
xer_one:                        ; HL -> a slot's block, DE -> its draw block: Z when it gave way
        ld a,(hl)
        or a
        jr z,xer_no
        push hl
        inc hl                  ; (en_type)
        ld a,(hl)
        cp 006h                 ; the wheels, an explosion: effects
        jr z,xer_yes
        cp 00Eh
        jr z,xer_yes
        ld bc,en_dead-en_type
        add hl,bc
        ld a,(hl)
        or a
        jr z,xer_no0
xer_yes:
        pop hl
        xor a
        ld (hl),a               ; gone
        ld (de),a               ; (DR_ON: not drawn this tick)
        ret
xer_no0:
        pop hl
xer_no:
        or 1
        ret
        endif

bm_reqc:                        ; (the grenade's explosion, msx/thrower.asm) as bm_req while ED-209 has not
        ld a,(ED_PH)            ; come (they share its bytes; C: made, no spark); after: the sprite one
        or a
        jp nz,x_ex_spawn
        call bm_req
        scf
        ret

        if V9K
        if bm_reqc-X4_END
        error "msx/ram2.asm: bm_reqc is not msx/ram.inc's X4_END"
        endif
        endif
bm_req:                         ; (a broken crate, msx/crates.asm) HL = x, DE = y: the arcade's place of
        push hl                 ; its explosion, asked of msx/boom.asm (the far bank) in the first of
        ld hl,(BM_Q0)           ; BM_Q0 and BM_Q1 free; none free: none
        ld a,h
        or l
        ld hl,BM_Q0
        jr z,bmr1
        ld hl,(BM_Q1)
        ld a,h
        or l
        ld hl,BM_Q1
        jr z,bmr1
        pop hl
        ret
bmr1:
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
        inc hl
        ld (hl),e
        ret

x_wh_ai:                        ; the bike's wheels' tick (msx/bike.asm; en_ai, type $06, slot 1): here for
                                ; RAM3's room
        ld hl,(en_y)
        ld de,-12
        add hl,de
        ld (en_y),hl
        ld hl,en_ticks
        inc (hl)
        ld a,(hl)
        cp WHEEL_T
        jp nc,ex_end            ; (msx/bike.asm)
        ld hl,en_anim           ; their frame
        dec (hl)
        jr nz,wh1
        ld (hl),5
        ld a,(en_act)
        xor 1
        ld (en_act),a
wh1:
        ld a,(en_act)
        or a
        ld a,(en_ticks)
        jr z,wh2
        add a,WHEEL_T
wh2:
        inc a
        ld (en_frame),a
        ret

        ds q_exp-$              ; (F7j) its last bytes: msx/equ.inc q_exp
x_q_exp:                        ; (sp_turn, a waiting street enemy come, DE = the camera's move since its record came
        ld a,(ty_idx+00Fh)      ; into view) carry: gone (256 px or more), but never on map 4 (the rifle sniper's
        if V9K                  ; type bank: msx/far10.asm x_q_push10), nor (K4f) on a map with the crowd gate (msx/v9k/
        ld hl,g_on              ; v9gate.asm g_on): an enemy that waited for room comes from its edge whatever the
        or (hl)                 ; camera's move (no character left out)
        else
        or a
        endif
        ret nz
        ld hl,256
        sbc hl,de
        ret
x_end:
        if x_end-RAM2_END
        error "msx/ram2.asm: q_exp is not RAM2's last 11 bytes (14 on the V9990)"
        endif

        org RAM3_AT
j_bk_ai:     jp x_bk_ai
j_ex_ai:     jp x_ex_ai
j_bk_death:  jp x_bk_death
j_bk_loss:   jp x_bk_loss
        if V9K
j_sq_head:   jp x_sqh2          ; (m2s16) through FAR24 (msx/v9k/v9gate.asm g_bkf)
        else
j_sq_head:   jp x_sq_head
        endif
j_wh_ai:     jp x_wh_ai
j_w_room:    jp x_w_room
j_w1_new:    jp x_w1_new
j_w_chk:     jp x_w_chk
j_w_hud:     jp x_w_hud
j_ai3:       jp x_ai3
j_hop:       jp x_hop
j_dh:        jp x_dh
j_dscr3:     jp x_dscr3
j_gr_tick:   jp x_gr_tick
j_edt:       jp x_edt
j_edf:       jp x_edf
j_sw_hrow:                      ; (cf4c) the colour writers' row hook, before a row's 16 bytes (BC, DE, HL kept;
        or a                    ; A spent): one table, NC. A split's pass (these two bytes nop, msx/swfar.asm
        ret                     ; sw_hooks): the row's VRAM address in this pass's table (its index at SW_V's,
        push hl                 ; SW_IA or SW_IB: x_sw_map), NC; C when the row is not in it (FFh): the writer
        ld hl,SW_V              ; skips it
        ld a,(hl)
        inc (hl)
        ld l,a
        ld a,(hl)
        inc a
        scf
        jr z,shr_x
        dec a
        add a,a
        add a,a
        add a,a
        add a,a                 ; (the index x 16, its ninth bit in C)
        ld l,a
shr_c:  ld a,0                  ; (this pass's colour table, A13-A8: 2Ch / 28h, B's 38h / 3Ch; patched)
        adc a,0
        ld h,a
        ld a,7
        call vram_ati
        or a
shr_x:
        pop hl
        ret
        if (shr_c+1 != SW_HRC) | (shg_a+1 != SW_HGA)
        error "msx/ram2.asm: the hooks' operands moved (msx/equ.inc SW_HRC, SW_HGA)"
        endif

        include "bike.asm"
        include "weapons.asm"
        include "thrower.asm"

        if V9K
x_sqh2:                         ; (m2s16) sq_head on the V9990 edition: FAR24's g_bkf (msx/v9k/v9gate.asm), the bike's
        ld a,FAR24_BANK         ; record with the street's queue full: on a gated map its walkers kept (one apart), else
        ld hl,g_bkff            ; msx/bike.asm x_sq_head's rule there
        call fx_far
        jp spawner
        endif

        ds RAM3_END-160-$       ; the tables at RAM3's end (msx/equ.inc)
j_shot_kind3:                   ; a shot's sprite by its code: weapon 0 by aim (up 2, up-right 3, right 0,
        db 2, 3, 0, 0, 0, 1, 1, 4       ; left 1, up-left 4), weapon 2 by aim (8 + aim, F5's b4b: weapon 0's
        db 2, 3, 0, 0, 0, 1, 1, 4       ; sprites and boxes' kinds, its own boxes), then weapon 1 by direction
                                        ; (16 + 0-15): the nearest of those
        db 2, 2, 3, 0, 0, 0, 0, 0
        db 2, 1, 1, 1, 1, 1, 4, 2
j_shot_vel3:                    ; a shot's speed (x, y; 8.8) by its code: weapon 0's measured (= $11322 x
        dw 0, -01000h           ; $11362[8]), weapon 1's from $11322 x $11362[7]
        dw 00880h, -00B40h
        dw 00C00h, 0
        dw 0, 0
        dw 0, 0
        dw 0, 0
        dw -00C00h, 0
        dw -00880h, -00B40h
        dw 0, -01000h           ; weapon 2 (8 + aim): weapon 0's speeds (MAP2_TRUTH.md 2.11)
        dw 00880h, -00B40h
        dw 00C00h, 0
        dw 0, 0
        dw 0, 0
        dw 0, 0
        dw -00C00h, 0
        dw -00880h, -00B40h
        dw 00000h, -00E00h      ; direction 0 (up)
        dw 00428h, -00CE8h
        dw 00770h, -009D8h      ; 2 (up-right)
        dw 009D8h, -00540h
        dw 00A80h, 00000h       ; 4 (right)
        dw 009D8h, 00540h
        dw 00770h, 009D8h
        dw 00540h, 00CE8h
        dw 00000h, 00E00h       ; 8 (down)
        dw -00428h, 00CE8h
        dw -00770h, 009D8h
        dw -009D8h, 00540h
        dw -00A80h, 00000h      ; 12 (left)
        dw -009D8h, -00540h
        dw -00770h, -009D8h     ; 14 (up-left)
        dw -00428h, -00CE8h
