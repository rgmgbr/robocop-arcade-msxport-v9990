; msx/v9k/v9gate4.asm (FAR36, jy5, 2026-12-18): round 4's (map 4, the junk yard) crowd gate: the user's rule (2026-12-02,
; option 1): when the crowd would pass 16 sprites on a line, the next enemy waits out of the window until there is room;
; every character is shown, in its own colours, without flicker. Map 1's and map 2's gates are FAR24's (msx/v9k/v9gate.asm,
; full); its g2_gate calls here for map 4 (fx_far). The bank lies among the high blobs (Makefile: --blobhi FAR36=!...), at
; ROOMB's end, so that no other bank moves; a later far bank must follow it in the command (tools/mkrom.py numbers them).

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM (LINECNT, the gate's bytes)
        include "far24x.inc"    ; FAR24's own labels (X24_...)
        include "far6x.inc"     ; FAR6's (X6_...)

        org FAR_AT
j_g4_gatef:   jp g4_gate
j_r4_onf:     jp r4_on
        if j_g4_gatef-g4_gatef
        error "msx/v9k/v9gate4.asm: j_g4_gatef is not msx/equ.inc's g4_gatef"
        endif

g4_gate:                        ; (g2_gate, st_map 4) C = a slot's queue, its head waiting for a free slot: CY it comes now,
        ld a,1                  ; NC it waits (BC spent; IX, IY, 8000h's bank kept)
        ld (g_on),a             ; (no record dropped: v9g_full, v9g_bike, msx/ram2.asm x_q_exp)
        ld a,(g_tick)           ; a new tick: the street's records apart join its queue as it has room
        ld hl,g_rtk
        cp (hl)
        jr z,g4g1
        ld (hl),a
        push bc
        ld a,FAR24_BANK
        ld hl,X24_g_join
        call fx_far
        pop bc
g4g1:
        scf
        ret

; --- map 4's own code in page 1's RAM copy (the turbo R's: msx/turbor.asm code_to_ram), in robo_sprites' room past what msx/
; far6.asm (W1_AT, TG_AT) and msx/v9k/v9map4.asm (r4_tgi) put there: rs_s8 .. en_emit, never run in this edition (msx/frame.asm
; picture returns before robo_sprites). screen_init (msx/scrinit_far.asm) calls r4_on at every round's set-up: on map 4 j4_img
; goes to J4_AT and the fixed code's places in j4_hook get its jumps and calls; on any other map they get their own bytes back.
J4_AT:     equ rs_s8            ; (msx/far6.asm tm_dk jumps there: j4i_yw first)
j4_img:                         ; (position-independent but for its calls of fixed code)
j4i_yw:                         ; the conveyor (REA obj_after $76AE: the cell $8C under a standing object: x + 2, its landing tick
        ld a,(en_air)           ; too; MAME j4p, j4x: the deck's cells x 512-735, y 704, probed at x + 9 and x + 2: op_p2 in
        or a                    ; j4_hook): whatever stands on it, alive or dying. HL = en_y (en_ywin's ld hl,(en_y))
        jr nz,j4w9
        ld hl,(en_y)
        ld de,-703
        add hl,de
        ld a,h
        or l
        jr nz,j4w9
        ld hl,(en_x)
        ld de,-503
        add hl,de
        ld a,h
        or a
        jr nz,j4w9
        ld a,l
        cp 734-503
        jr nc,j4w9
        ld hl,(en_x)
        inc hl
        inc hl
        ld (en_x),hl
j4w9:   ld hl,(en_y)
        ret
j4i_pk:                         ; his shots move before the objects' ticks, as task_0d before task_19, and not after them: every
        call pk_tick            ; hit on the arcade's tick (msx/frame.asm tk_pk, tk_sm)
        call shots_move
        ld a,FAR6_BANK          ; weapon 3's (msx/solids.asm x_sd_tick leaves it on map 4)
        ld hl,X6_w3_tick
        jp fx_far
j4i_mx:                         ; the bald thrower $1D goes 144 px out of the view, not 128 ($78EA: his entry's $90; MAME j4h, ticks
        ld (en_x),hl            ; 142-148, 593-597). HL = x (en_move's ld (en_x),hl), for its tests
        ld a,(en_type)
        cp 01Dh
        ret nz
        push hl
        ld de,(cam_x)
        or a
        sbc hl,de
        ld a,h
        cp 2
        pop hl
        ld de,16
        jr c,j4m1
        ld de,-16
j4m1:   add hl,de
        ret
j4i_gv:                         ; a gunman's body slides no more once it lies on the ground (gm_ai's hop, en_var bit 7: MAME j4n,
        ld a,(en_air)           ; ticks 130-146: x 580 while the port's ran on 3 px a tick): A = 0 there, else en_var
        or a
        ret z
        ld a,(en_var)
        ret
j4i_wr:                         ; A = his shots on the screen: carry, room for a press ($185E2 by weapon: 3, 1, 1, 1): a last
        push bc                 ; shot of weapon 2 or 3 still flying counts as one (msx/weapons.asm x_w_room's two are the
        ld c,a                  ; V9958's sprite rows)
        ld a,(wp_cur)
        or a
        ld b,1
        jr nz,j4r1
        ld b,NSHOTS
j4r1:   ld a,c
        cp b
        pop bc
        ret
j4i_gr:                         ; (eb_update's move) a grenade $1E: its gravity comes before its move, not after it (obj_1e $A626:
        ld a,(ix+0)             ; its first tick's here; MAME j4p, ticks 199-240: its top 65 px up, not 70, down a tick sooner),
        cp GR_FLY               ; and it lives to 64 px out of the view on every side ($78EA: $40, $40; the same run: up to y
        jp c,eb_move            ; 478, 27 px over the view, and down on him), not to the other bullets' 8 over it: gone at the
        ld a,(ix+13)            ; camera - 64 or less, past the camera + 320, its y the bullet's + 7; then its own tick
        dec a
        jr nz,j4g1
        ld (ix+10),48
j4g1:   ld a,(ix+2)             ; (its x before the move, for the tick it lands: msx/m1far.asm gr_deck)
        ld l,(ix+3)
        ld h,(ix+4)
        ld (J4_GX),a
        ld (J4_GX+1),hl
        call eb_move
        pop hl                  ; (not back to eb_update's test)
        ld l,(ix+3)
        ld h,(ix+4)
        ld de,(cam_x)           ; (the view's left edge less 256)
        ld bc,63-256
        call j4g_in
        jp nc,ebu_gone
        ld l,(ix+6)
        ld h,(ix+7)
        ld de,(cam_y)
        ld bc,63+7
        call j4g_in
        jp nc,ebu_gone
        jp gr_tick
j4g_ing:                        ; HL - DE + BC under 384: CY
        or a
        sbc hl,de
        add hl,bc
        ld de,384
        or a
        sbc hl,de
        ret
j4g_in:    equ J4_AT+j4g_ing-j4_img
j4_end:
J4_GR:     equ J4_AT+j4i_gr-j4_img
J4_WR:     equ J4_AT+j4i_wr-j4_img
J4_GV:     equ J4_AT+j4i_gv-j4_img
J4_PK:     equ J4_AT+j4i_pk-j4_img
J4_MX:     equ J4_AT+j4i_mx-j4_img
        if J4_AT+j4_end-j4_img > en_emit
        error "msx/v9k/v9gate4.asm: j4_img past robo_sprites' room"
        endif

J4_HOOKS:  equ 10               ; (j4_hook's records)
r4_on:                          ; A, BC, DE, HL spent
        ld a,(cpu_r8)           ; (no RAM copy: nothing)
        or a
        ret z
        ld a,(st_map)
        cp 4
        ld hl,j4_hook
        jr nz,r4on1
        ld hl,j4_img
        ld de,J4_AT
        ld bc,j4_end-j4_img
        ldir
        ld hl,j4_hook+3
r4on1:                          ; HL -> the first place's three bytes to put, its own or, 3 on, map 4's
        ld de,j4_hook-2
        ld b,J4_HOOKS
r4on2:
        push bc
        push hl
        ex de,hl                ; DE -> the place's record: its address
        ld c,(hl)
        inc hl
        ld b,(hl)
        ld de,7
        add hl,de               ; (the next record)
        ex (sp),hl              ; HL -> the three bytes
        ld d,b
        ld e,c
        ld bc,3
        ldir
        ld de,5
        add hl,de               ; (the next record's)
        pop de
        pop bc
        djnz r4on2
        ret
        dw ai_2bj               ; en_ai's jp nz,ai3: map 4's $2B by its record (msx/far6.asm tr_2b4)
j4_hook:
        db 0C2h
        dw ai3
        db 0C3h
        dw ai3
        dw tk_pk                ; his shots' move
        db 0CDh
        dw pk_tick
        db 0CDh
        dw J4_PK
        dw tk_sm
        db 0CDh
        dw shots_move
        db 0, 0, 0
        dw en_ywin              ; the conveyor
        db 02Ah
        dw en_y
        db 0CDh
        dw J4_AT
        dw em_x                 ; $1D's margins
        db 022h
        dw en_x
        db 0CDh
        dw J4_MX
        dw gm_v                 ; a gunman's body on the ground
        db 03Ah
        dw en_var
        db 0CDh
        dw J4_GV
        dw rb_wr                ; a press's room by weapon
        db 0CDh
        dw w_room
        db 0CDh
        dw J4_WR
        dw ebu_mv               ; the grenades' bounds
        db 0CDh
        dw eb_move
        db 0CDh
        dw J4_GR
        dw op_p2                ; the landing probes ($7A5C: x + 9, x, x - 9): ground_probe $1C32 spoils A1, their list's
        db 0AFh, 0CDh, oph_at&255       ; pointer, when the first cell is 0 (its ground_objects $2070 leaves it past the last
        db 0, 0, 0              ; live object), so that the other two read dx from that slot's old type and variant: 0 to 5.
        dw op_p2+3              ; MAME j4n, j4x: a body and a grenade on the deck's end, x 735, stand no more, at 733 they
        db oph_at/256, 03Eh, 256-9      ; do: x + 2 here
        db 0, 03Eh, 2
j4_hke:
        if j4_hke-j4_hook+2-8*J4_HOOKS
        error "msx/v9k/v9gate4.asm: J4_HOOKS is not j4_hook's records"
        endif
