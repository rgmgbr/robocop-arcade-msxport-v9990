; msx/crates.asm (in msx/ram2.asm, run from RAM): the stage's crates, task_18's solids
; (docs/ARCADE_ANALYSIS.md, "The solids"). A stack of one or two 32 x 32 crates at one x is drawn into
; the map's tiles (tools/levelprops.py, tools/msxlevel.py: its cells in each state, crates.inc); a state
; is a bit set: 1 the crate on top, 2 the one below, 4 the pickup the lower one leaves.
; - Solid for RoboCop (player_ground $188BA): the probe in front of his feet (12 px ahead, 3 up) in a
;   crate puts him back at his x before the move; standing on one with none of his feet's probes (x - 12,
;   x, x + 12) in a crate, he falls; falling, he lands on a crate's top.
; - Broken by his punch only (solid_punch $1A59C): his fist's box over a crate's while he punches (one
;   punch for stage 1's types; a crouched punch reaches both crates of a stack), else his attack button
;   punches (close_any, $FFB3C6 bit 2). Points by type (score code $1B3FA); the debris is not drawn.
; - The pickup (solid_pickup $1A450): taken when his body touches its box (half 8 x 8): its points
;   and wp_kind (weapon 1 for stage 1's; the weapons are not ported yet); from when he comes within
;   64 x 112 px, 320 ticks, then 192 blinking (4 ticks drawn, 4 not: $FF800A bit 2), then gone.
; A state change patches the map in RAM (the scroll's new columns draw it) and the cells that change are
; copied onto the pages from the tile cache by a job (x_cr_feed, one VDP command a feed: the page being
; built first, then the shown one or the V9958's ring), one stack at a time; cr_sh is what the pages
; show (the checks draw it).

CR_C0:     equ 0               ; crates.inc's stack records: its cells' box (map column, row, columns, rows),
CR_R0:     equ 1
CR_NC:     equ 2
CR_NR:     equ 3
CR_MASK:   equ 4               ; its crates (bits 1, 2),
CR_PTYPE:  equ 5               ; the pickup's type (6 on: none),
CR_TX:     equ 6               ; the crates' and the pickup's centres (x, y words),
CR_TY:     equ 8
CR_BX:     equ 10
CR_BY:     equ 12
CR_PX:     equ 14
CR_PY:     equ 16
CR_TP:     equ 18              ; their points (BCD words),
CR_BP:     equ 20
CR_PP:     equ 22
CR_STT:    equ 24              ; 8 words: the cells' tiles in each state
CRS_LEN:   equ 40
PICK_WAIT: equ 320             ; (solid_timer: $140 ticks, then $C0 blinking)
PICK_BLINK: equ 192

        include "crates.inc"

x_cr_init:                      ; the stage's start: each stack as the map has it, all its crates
        ld hl,08000h+RAM2_END-RAM2_AT   ; (at boot, RAM2_BANK still at 8000h: RAM3's code, after RAM2's
        ld de,RAM3_AT           ; room in the bank)
        ld bc,RAM3_END-RAM3_AT
        ldir
        xor a                   ; his weapon: 0, unlimited (msx/weapons.asm)
        ld (wp_cur),a
        ld (h_wp),a
        ld a,080h
        ld (wp_ammo),a
        ld (h_wa),a
        ld c,0
xci1:
        ld a,c
        cp CR_N
        jr nc,xci2
        call cr_ix
        ld a,(ix+CR_MASK)
        ld hl,cr_st
        call cr_hl_c
        ld (hl),a
        ld hl,cr_sh
        call cr_hl_c
        ld (hl),a
        ld hl,cr_ptm
        call cr_hl_c
        call cr_hl_c
        xor a
        ld (hl),a
        inc hl
        ld (hl),a
        inc c
        jr xci1
xci2:
        xor a
        ld (cr_jk),a
        ld (cr_tk),a
        ld (wp_kind),a
        ret

x_cr_tick:                      ; each tick, after the enemies (close_any): each stack's crates against his
        ld hl,cr_tk             ; punch, its pickup against his body and its time, then its drawing and
        inc (hl)                ; its ITEM marker (msx/m1far.asm mk_one)
        xor a
        ld (mk_n),a
        ld c,a
xct1:
        ld a,c
        cp CR_N
        ret nc
        push bc
        call cr_ix
        call ct_punch
        pop bc
        push bc
        call cr_ix
        call ct_pick
        pop bc
        push bc
        call cr_ix
        call ct_show
        pop bc
        push bc
        call cr_ix
        ld a,FAR18_BANK
        call mapa
        call mk_one18
        pop bc
        inc c
        jr xct1
        if (CR_PTYPE-MK_PTYPE) | (CR_BX-MK_BX) | (CR_BY-MK_BY) | (CR_PX-MK_PX) | (CR_PY-MK_PY)
        error "msx/crates.asm: mk_one's MK_* offsets (msx/m1far.asm) are not the records' CR_*"
        endif

ct_punch:                       ; C = the stack, IX -> its record
        ld a,(r_state)          ; (not in his states 2 on)
        cp 2
        ret nc
        ld a,(r_aim)            ; his fist (msx/enemies.asm fist_box): 19 px ahead (r_aim bit 2: behind),
        or a                    ; y - 45 (crouched y - 34), half 11 x 12; aiming up: none
        ret z
        call fist_box
        ld b,1                  ; the crate on top, then the one below
        call ctp_one
        ld b,2
ctp_one:                        ; B = its bit
        ld hl,cr_st
        call cr_hl_c
        ld a,(hl)
        and b
        ret z
        push bc
        ld a,b                  ; bx_b: its box (centre, half 16 x 16)
        cp 1
        ld l,(ix+CR_TX)
        ld h,(ix+CR_TX+1)
        ld e,(ix+CR_TY)
        ld d,(ix+CR_TY+1)
        jr z,ctp3
        ld l,(ix+CR_BX)
        ld h,(ix+CR_BX+1)
        ld e,(ix+CR_BY)
        ld d,(ix+CR_BY+1)
ctp3:
        ld (bx_b),hl
        ld (bx_b+2),de
        ld a,16
        ld (bx_b+4),a
        ld (bx_b+5),a
        call box_hit
        pop bc
        ret z
        ld a,(r_f236)           ; punching: broken
        bit 1,a
        jr nz,ctp4
        ld a,1                  ; else his attack button punches
        ld (close_any),a
        ret
ctp4:
        if V9K
        call pk_set             ; (K3k) its spark (solid_punch $1A618: punch_spark_at, then the sound)
        endif
        ld a,00Bh               ; (solid_punch: sound $0B; its explosion's $25 replaces it on FM 2)
        call sfx
        ld a,025h
        call sfx
        push bc                 ; its explosion (msx/boom.asm), at its x and y + 24
        ld a,b
        cp 1
        ld l,(ix+CR_TX)
        ld h,(ix+CR_TX+1)
        ld e,(ix+CR_TY)
        ld d,(ix+CR_TY+1)
        jr z,ctp4b
        ld l,(ix+CR_BX)
        ld h,(ix+CR_BX+1)
        ld e,(ix+CR_BY)
        ld d,(ix+CR_BY+1)
ctp4b:
        ex de,hl
        ld bc,24
        add hl,bc
        ex de,hl
        call bm_req
        pop bc
        ld hl,cr_st
        call cr_hl_c
        ld a,b
        cpl
        and (hl)
        ld (hl),a
        ld a,b
        cp 1
        ld e,(ix+CR_TP)
        ld d,(ix+CR_TP+1)
        jr z,ctp5
        ld e,(ix+CR_BP)
        ld d,(ix+CR_BP+1)
        ld a,(ix+CR_PTYPE)      ; the one below leaves its pickup (its time not started)
        cp 6
        jr nc,ctp5
        set 2,(hl)
        push de
        ld hl,cr_ptm
        call cr_hl_c
        call cr_hl_c
        xor a
        ld (hl),a
        inc hl
        ld (hl),a
        pop de
ctp5:
        ld a,d
        or e
        ret z
        jp score_de

ct_pick:                        ; C = the stack, IX -> its record: its pickup
        ld hl,cr_st
        call cr_hl_c
        bit 2,(hl)
        ret z
        push hl
        push bc
        call robo_body          ; his body touches it: taken
        pop bc
        ld l,(ix+CR_PX)
        ld h,(ix+CR_PX+1)
        ld (bx_b),hl
        ld l,(ix+CR_PY)
        ld h,(ix+CR_PY+1)
        ld (bx_b+2),hl
        ld a,8
        ld (bx_b+4),a
        ld (bx_b+5),a
        call box_hit
        pop hl
        jr z,ctk1
        res 2,(hl)
        ld a,00Dh               ; (solid_pickup: sound $0D)
        call sfx
        ld a,(ix+CR_PTYPE)      ; (type + 1)
        inc a
        ld (wp_kind),a
        dec a                   ; type 0: weapon 1, 30 rounds (solid_pickup $1A450: $30 BCD at $1A4E4)
        jr nz,ctk0
        inc a
        ld (wp_cur),a
        ld a,030h
        ld (wp_ammo),a
ctk0:
        ld e,(ix+CR_PP)
        ld d,(ix+CR_PP+1)
        jp score_de
ctk1:
        ld hl,cr_ptm            ; its time
        call cr_hl_c
        call cr_hl_c
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = the time, HL -> its high byte
        ld a,d
        or e
        jr nz,ctk3
        push hl                 ; not started: is he near (solid_near: 64 x 112 px)?
        ld l,(ix+CR_PX)
        ld h,(ix+CR_PX+1)
        ld de,(rx)
        or a
        sbc hl,de
        call abs_hl
        ld de,64
        or a
        sbc hl,de
        pop hl
        ret nc
        push hl
        ld l,(ix+CR_PY)
        ld h,(ix+CR_PY+1)
        ld de,(ry)
        or a
        sbc hl,de
        call abs_hl
        ld de,112
        or a
        sbc hl,de
        pop hl
        ret nc
        ld de,PICK_WAIT+1
ctk3:
        dec de
        ld a,d                  ; at 0: blinking (8000h + 192); at 8000h: gone
        or e
        jr nz,ctk4
        ld de,08000h+PICK_BLINK
ctk4:
        ld a,d
        cp 080h
        jr nz,ctk5
        ld a,e
        or a
        jr nz,ctk5
        ld (hl),a
        dec hl
        ld (hl),a
        ld hl,cr_st
        call cr_hl_c
        res 2,(hl)
        ret
ctk5:
        ld (hl),d
        dec hl
        ld (hl),e
        ret

ct_show:                        ; C = the stack, IX -> its record: the state to draw (the pickup left out 4
        ld a,(cr_jk)            ; ticks of 8 while it blinks) against the one on the pages: a redraw when
        or a                    ; they differ and no other is under way
        ret nz
        ld hl,cr_st
        call cr_hl_c
        ld b,(hl)
        ld hl,cr_ptm+1
        call cr_hl_c
        call cr_hl_c
        bit 7,(hl)
        jr z,cts1
        ld a,(cr_tk)
        and 4
        jr z,cts1
        res 2,b
cts1:
        ld hl,cr_sh
        call cr_hl_c
        ld a,(hl)
        cp b
        ret z
        ld a,b
        ld (cr_jst),a
        ld l,(ix+CR_R0)         ; the map in RAM takes it at once
        ld de,MAP_COLS*2
        call cr_mul
        ld e,(ix+CR_C0)
        ld d,0
        add hl,de
        add hl,de
        ld de,MAPRAM
        add hl,de
        ex de,hl                ; DE -> the box's first cell in the map
        ld a,(cr_jst)
        call cr_tiles           ; HL -> its tiles
        ld b,(ix+CR_NR)
cts2:
        push bc
        push de
        ld b,(ix+CR_NC)
cts3:
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        djnz cts3
        pop de
        ex de,hl
        ld bc,MAP_COLS*2
        add hl,bc
        ex de,hl
        pop bc
        djnz cts2
        ld a,c                  ; the pages by the job: this stack, its first cell, the page being built
        inc a                   ; first
        ld (cr_jk),a
        xor a
        ld (cr_jc),a
        inc a
        ld (cr_js),a
        ret

x_cr_feed:                      ; the redraw job's next command (the VDP idle): the stack's cells whose tile
        ld a,(cr_jk)            ; changes, each onto the page being built, then onto the shown one or the
        dec a                   ; ring (fo_where), an HMMM from the tile cache a call. NZ: one issued; Z:
        ld c,a                  ; the job done (the state is on the pages)
        call cr_ix
        ld a,(ix+CR_NR)
        ld b,a
        xor a
xcf0:
        add a,(ix+CR_NC)
        djnz xcf0               ; A = its cells
        ld hl,cr_jc
        cp (hl)
        jp z,xcf_done
        jp c,xcf_done
        ld a,(cr_jst)           ; the cell's tile in the state drawn and in the one on the pages
        call cr_cell
        ld (cr_tile),de
        ld hl,cr_sh
        call cr_hl_c
        ld a,(hl)
        call cr_cell
        ld hl,(cr_tile)
        or a
        sbc hl,de
        jp z,xcf_cell           ; the same: not copied
        ld a,(cr_jc)            ; its column and row
        ld b,0
xcf2:
        cp (ix+CR_NC)
        jr c,xcf3
        sub (ix+CR_NC)
        inc b
        jr xcf2
xcf3:
        add a,(ix+CR_C0)
        ld (cr_strip+3),a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld (cr_strip),hl        ; (as a play-field object's strip for fo_where: its map x, width, column)
        ld a,16
        ld (cr_strip+2),a
        ld a,b
        add a,(ix+CR_R0)
        ld (cr_row),a
        ld ix,cr_strip
        ld a,(cr_js)
        call fo_where18          ; Z: that page shows it, DE = its x there, fo_pg the page
        jr nz,xcf_side
        ld (cr_cb+4),de         ; DX
        ld a,(cr_row)
        add a,a
        add a,a
        add a,a
        add a,a
        ld (cr_cb+6),a          ; DY = 16 row, on its page
        ld a,(fo_pg)
        ld (cr_cb+7),a
        ld de,(cr_tile)
        call tc_get             ; A = its slot in the tile cache (as issue_tile)
        ld e,a
        and 15
        rlca
        rlca
        rlca
        rlca
        ld (cr_cb),a            ; SX = 16 (slot mod 16)
        ld a,e
        and 0F0h
        ld (cr_cb+2),a          ; SY = 512 + 16 (slot / 16)
        ld a,2
        ld (cr_cb+3),a
        ld hl,16
        ld (cr_cb+8),hl
        ld (cr_cb+10),hl
        xor a
        ld (cr_cb+1),a
        ld (cr_cb+12),a
        ld (cr_cb+13),a
        ld a,0D0h
        ld (cr_cb+14),a
        call xcf_adv
        ld hl,cr_cb
        call vdp_cmd_go
        or 1
        ret
xcf_side:
        call xcf_adv
        jp x_cr_feed
xcf_cell:
        ld hl,cr_jc
        inc (hl)
        ld a,1
        ld (cr_js),a
        jp x_cr_feed
xcf_done:
        ld hl,cr_sh             ; the state is on the pages
        call cr_hl_c
        ld a,(cr_jst)
        ld (hl),a
        xor a
        ld (cr_jk),a
        ret
xcf_adv:                        ; the next side (the shown page or the ring), else the next cell
        ld hl,cr_js
        ld a,(hl)
        or a
        jr z,xca1
        dec (hl)
        ret
xca1:
        inc (hl)
        ld hl,cr_jc
        inc (hl)
        ret

x_cr_move:                      ; st_ground's move (player_move) and player_ground for the crates: a crate in
        ld hl,(rx)              ; front of his feet puts him back; on a crate with none under his feet, he
        ld (cr_prx),hl          ; falls (state 1, no lift: bit 5 clear)
        call r_move
        call cr_wall
        ld hl,(ry)
        ld de,FLOOR_Y
        or a
        sbc hl,de
        ret nc                  ; (on the street)
        call cr_feet
        ret z
        ld hl,r_f236
        set 6,(hl)
        res 5,(hl)
        ld a,1
        ld (r_next),a
        ret

x_cr_airx:                      ; st_air's x: the steering (HL) and the push, then the crates' wall
        ld de,(rx)
        ld (cr_prx),de
        ex de,hl
        call add_rx
        ld de,(r_push)
        call add_rx
        jp cr_wall

x_cr_land:                      ; st_air's landing above the street: NC on a crate's top (one of his feet's
        call cr_feet            ; probes in a crate), else C
        scf
        ret nz
        or a
        ret

cr_wall:                        ; his move this tick: the probe 12 px ahead of his feet and 3 up in a crate
        ld hl,(rx)              ; puts him back at cr_prx
        ld de,(cr_prx)
        or a
        sbc hl,de
        ret z
        ld hl,(rx)
        ld de,12
        jr nc,cw1               ; (moved right)
        ld de,-12
cw1:
        add hl,de
        push hl
        ld hl,(ry)
        ld de,-3
        add hl,de
        ex de,hl
        pop hl
        call cr_in
        ret nz
        ld hl,(cr_prx)
        ld (rx),hl
        xor a
        ld (rx_f),a
        ret

cr_feet:                        ; Z: a crate under his feet (x - 12, x, x + 12 at his y)
        ld bc,-12
        call cf_one
        ret z
        ld bc,0
        call cf_one
        ret z
        ld bc,12
cf_one:
        ld hl,(rx)
        add hl,bc
        ld de,(ry)

cr_in:                          ; HL = x, DE = y: Z in a crate there (ground_probe's box: x - 16 <= x < x +
        ld (cr_qx),hl           ; 16, y - 16 < y <= y + 16)
        ld (cr_qy),de
        ld c,0
cin1:
        ld a,c
        cp CR_N
        jr nc,cin_no
        call cr_ix
        ld hl,cr_st
        call cr_hl_c
        ld b,(hl)
        bit 0,b
        jr z,cin2
        ld l,(ix+CR_TX)
        ld h,(ix+CR_TX+1)
        ld e,(ix+CR_TY)
        ld d,(ix+CR_TY+1)
        call cin_box
        ret z
cin2:
        bit 1,b
        jr z,cin3
        ld l,(ix+CR_BX)
        ld h,(ix+CR_BX+1)
        ld e,(ix+CR_BY)
        ld d,(ix+CR_BY+1)
        call cin_box
        ret z
cin3:
        inc c
        jr cin1
cin_no:
        or 1
        ret
cin_box:                        ; HL, DE = a crate's centre: Z when (cr_qx, cr_qy) is in its box
        push bc
        ld bc,-16
        add hl,bc
        ex de,hl                ; DE = its left
        ld bc,-15
        add hl,bc               ; HL = its top line
        push hl
        ld hl,(cr_qx)
        or a
        sbc hl,de
        pop de
        jr c,cb_no
        ld a,h
        or a
        jr nz,cb_no
        ld a,l
        cp 32
        jr nc,cb_no
        ld hl,(cr_qy)
        or a
        sbc hl,de
        jr c,cb_no
        ld a,h
        or a
        jr nz,cb_no
        ld a,l
        cp 32
        jr nc,cb_no
        pop bc
        xor a
        ret
cb_no:
        pop bc
        or 1
        ret

cr_ix:                          ; C = a stack: IX -> its record (BC, DE kept)
        push de
        push bc
        ld ix,cr_data
        ld de,CRS_LEN
        inc c
cix1:
        dec c
        jr z,cix2
        add ix,de
        jr cix1
cix2:
        pop bc
        pop de
        ret

cr_hl_c:                        ; HL += C (A kept)
        push af
        ld a,l
        add a,c
        ld l,a
        jr nc,qchc1
        inc h
qchc1:
        pop af
        ret

cr_mul:                         ; HL = L x DE
        ld a,l
        ld hl,0
        or a
        ret z
cml1:
        add hl,de
        dec a
        jr nz,cml1
        ret

cr_tiles:                       ; A = a state: HL -> the stack's tiles in it (IX: its record; DE kept)
        push de
        push ix
        pop hl
        ld de,CR_STT
        add hl,de
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        pop de
        ret

cr_cell:                        ; A = a state: DE = the tile of cell cr_jc (IX: the stack's record)
        call cr_tiles
        ld a,(cr_jc)
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ret
