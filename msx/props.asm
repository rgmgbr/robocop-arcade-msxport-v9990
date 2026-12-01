; msx/props.asm (included by msx/game.asm): the stage's props drawn into its play field.

; --- a prop's animated cell (tools/levelprops.py, tools/msxlevel.py's .anim; tools/mkrom.py's AN_*
; and data): stage 1's police car is drawn into the tiles (on the V9958 8 pixels right of the
; arcade's place, its light clear of the 8 masked pixels: map_load's patch), its light (frames 1-4,
; cells $4DA, $4DB, $4DC, $4DB, 4 ticks each) changed in VRAM by the CPU as the HUD's cells are:
; only the rows and bytes the phases change, in the tick (done when the VBL shows it), into the
; V9958's ring while it holds the cell's column, or the V9938's shown page while it holds it.
; (an_init: msx/gameinit_far.asm, in the far bank FAR2 since F1, docs/FULL_PORT_PLAN.md)

        if V9K
pk_set:                         ; (K3k) his punch lands (obj_step4 $5570, solid_punch $1A618: punch_spark_at $5BBA):
        push af                 ; the spark at his fist's box's centre 12 px further on his side, $FFB26D = $80
        push bc
        push de
        push hl
        ld a,(r_aim)
        call fist_box
        ld hl,(bx_a)
        ld de,12
        ld a,(r_aim)
        bit 2,a
        jr z,pks1
        ld de,-12
pks1:   add hl,de
        ld (pk_x),hl
        ld hl,(bx_a+2)
        ld (pk_y),hl
        ld a,80h
        ld (pk_f),a
        pop hl
        pop de
        pop bc
        pop af
        ret

pk_tick:                        ; (K3k) player_spark $19260, in his task after his frame (before the objects' tick,
        xor a                   ; which may land a punch for the next): while bit 7, shown and counted; gone at 4
        ld (pk_vis),a
        ld a,(pk_f)
        bit 7,a
        ret z
        ld (pk_vis),a
        inc a
        bit 2,a
        jr z,pkt1
        xor a
pkt1:   ld (pk_f),a
        ret
        endif

an_update:
        if AN_ON
        ld a,(an_row)           ; (the map's police car: its light's map row, 0 none: an_init)
        or a
        ret z
        ld hl,an_tick
        dec (hl)
        ret nz
        ld (hl),AN_TICKS
        ld c,a
        ld a,(an_phase)
        inc a
        cp AN_PH
        jr c,anu1
        xor a
anu1:
        ld (an_phase),a
        ld b,a
        ld a,c                  ; its row drawn (dr0-dr1: the vertical maps' ring; maps 1 and 5 2-14) and
        ld hl,dr0               ; no row job on its ring row (msx/vscroll_far.asm), else not written
        cp (hl)
        ret c
        inc hl
        cp (hl)
        jr z,anu0
        ret nc
anu0:
        inc hl
        ld c,(hl)               ; (rj_on, rj_row)
        inc hl
        xor (hl)
        and 15
        jr nz,anu0a
        or c
        ret nz
anu0a:
        ld c,b                  ; C = the phase
        ld a,(is9958)
        or a
        jr z,anu38
        ld a,(col_lo)           ; V9958: while the ring holds the cell's column, at its ring place
        cp AN_COL+1
        ret nc
        ld a,(col_hi)
        cp AN_COL
        ret c
        ld a,1&(AN_COL/16)
        ld (an_hi),a            ; (its page, for now)
        ld a,255&(AN_COL*16)
        jr anu2
anu38:
        ld hl,AN_COL*16         ; V9938: while the shown page holds it: its map x less the page's
        ld de,(d_base)          ; base, 0-240
        or a
        sbc hl,de
        ret c
        ld a,h
        or a
        ret nz
        ld a,l
        cp 241
        ret nc
        ld a,(d_page)
        ld (an_hi),a
        ld a,l
anu2:                           ; A = the cell's x in its page, an_hi the page
        srl a                   ; x / 2: the byte
        ld hl,an_b0
        add a,(hl)
        ld e,a
        ld d,0
        ld hl,(AN_ROW*16+AN_R0)*128
        add hl,de               ; the first byte within the page (under 8000h)
        ld a,h
        rlca
        rlca
        and 3
        ld b,a
        ld a,(an_hi)
        add a,a
        add a,b
        ld (an_hi),a            ; A16-A14
        ld a,h
        and 03Fh
        ld d,a
        ld e,l                  ; DE = A13-A0
        ld a,FAR2_BANK          ; (the phases' bytes are FAR2's, msx/gameinit_far.asm's anim.inc: here
        call mapa               ; A000h held FAR or a sprite bank, the light's garbage since F4, F4b-2)
        ld a,c
        ld hl,(an_dat)
        ld bc,AN_NR*AN_NB
        or a
        jr z,anu4
anu3:
        add hl,bc
        dec a
        jr nz,anu3
anu4:
        ld b,AN_NR
anu5:                           ; a row's AN_NB bytes
        push bc
        if V9K == 0             ; (K3g) the V9990 edition's V9958 keeps the boot's message: HL past the row, as OTIR
        ld a,(an_hi)
        di
        out (VDP_CTRL),a
        ld a,08Eh
        out (VDP_CTRL),a        ; R#14 = A16-A14 (each pair alone with the interrupts off, msx/vdp.asm
        ei                      ; vram_ati: the split's interrupt waits no longer than one)
        ld a,e
        di
        out (VDP_CTRL),a
        ld a,d
        or 040h
        out (VDP_CTRL),a        ; write from A13-A0
        ei
        ld bc,AN_NB*256+VDP_DATA
        otir
        else
        ld bc,AN_NB
        add hl,bc
        endif
        ex de,hl
        ld bc,128
        add hl,bc
        bit 6,h
        jr z,anu6
        res 6,h
        ld a,(an_hi)
        inc a
        ld (an_hi),a
anu6:
        ex de,hl
        pop bc
        djnz anu5
        endif
        ret
