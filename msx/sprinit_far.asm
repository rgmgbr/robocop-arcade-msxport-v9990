; msx/sprinit_far.asm (included by msx/far7.asm since b6v; msx/far4.asm's since room r1, msx/far2.asm's until
; then, msx/far.asm's until test70): the sprite tables at the
; start, a test build's tag; run once by init from the far bank (spr_init): the fixed code's room went
; to the sound's (2026-11-09).

; --- sprite tables: both sets cleared (216 at RoboCop's first attribute), a test build's tag in both
si_zero:                        ; BC bytes from HL: 0
        ld (hl),0
        dec bc
        ld a,b
        or c
        ret z
        ld e,l
        ld d,h
        inc de
        ldir
        ret
si_db:                          ; IY -> a draw block: no picture, no rows held in either set
        ld a,0FFh               ; (DR_SETPIC: a word a set, FFFFh)
        ld (iy+DR_SETPIC),a
        ld (iy+DR_SETPIC+1),a
        ld (iy+DR_SETPIC+2),a
        ld (iy+DR_SETPIC+3),a
        push iy
        pop hl
        ld de,DR_ROWS
        add hl,de
        ld (hl),a
        ld de,E_SET_ROWS
        add hl,de
        ld (hl),a
        ret

; --- the map's start (sprites_init, the display off): no projectile the VDP's; D on (cf2g: in every map;
; msx/pvdp.asm's until b6v, start-up only)
x_pv_init:
        ld hl,pv_due
        xor a
        ld (hl),a               ; (pv_due: off)
        inc hl
        ld (hl),a               ; (pv_sh)
        inc hl
        ld (hl),a               ; (pv_eb)
        inc hl
        ld b,4*PV_N
pvi1:
        ld (hl),0FFh            ; (no place)
        inc hl
        djnz pvi1
        ld (pv_ly1),a           ; (cf2e: no box drawn)
        ld a,080h
        ld (pv_due),a
        ret

sprites_init:
        call x_pv_init          ; (cf2d: no projectile the VDP's: msx/pvdp.asm; its pictures after fo_init)
        ld a,0FFh
        ld (set_comp),a
        ld (set_comp+1),a
        ld (set_rows),a         ; (no rows held yet: a count no picture has)
        ld (set_rows+SET_ROWS),a
        ld hl,sl_blk            ; the slots free, their queues empty
        ld bc,2*SL_LEN+1+2*SPQ_LEN
        call si_zero
        ld a,(st_map)           ; (K2a) the crowd slots free (maps 1-2, msx/enemies.asm eu_xs)
        ld hl,XS_B1
        ld bc,XS_NA*SL_LEN
        dec a
        jr z,si_xs
        ld hl,XS_B2
        if V9K                  ; (m2h) map 2: its first run with PS_X, h_rec2 and tk_new (XS_Z2), then its second run at
        ld bc,XS_Z2             ; XS_BB through si_xs's xs_clrb (msx/ram.inc XS_N2B); the same bytes, maps 2-7's only
        dec a
        jr z,si_xs
        jp x_si_h2              ; (jy2) maps 3-7: h_rec2 to m3_pp zeroed (msx/far7.asm's end)
        else
        ld bc,XS_N2*SL_LEN
        dec a
        call z,si_zero
        jr si_xs9
        endif
si_xs:
        call si_zero
        if XS_NA < XS_N1        ; (K3r) map 1's second run, in page 0's RAM (msx/enemies.asm xs_clrb)
        call xs_clrb
        endif
si_xs9:
        ld hl,rp_tab            ; no gunman's replacement to come, no grenade within his fist
        ld bc,2*RP_N+1
        call si_zero
        ld hl,mk_st             ; no ITEM marker
        ld bc,5
        call si_zero
        ld hl,db_blk            ; their draw blocks: nothing held in either set
        ld bc,2*DB_LEN
        call si_zero
        ld iy,db_blk
        call si_db
        ld (iy+DR_SLOT),ENE_SLOT0
        ld iy,db_blk+DB_LEN
        call si_db
        ld (iy+DR_SLOT),ENE_SLOT1
        xor a
        ld (en_on),a
        ld (n_en),a
        ld (close_any),a
        ld (e_nb),a
        ld (e_m),a
        ld (en_cut),a
        ld (en_cut+1),a
        ld (n_eb),a
        ld (eb_cnt),a
        ld hl,eb_tab            ; no bullets
        if EB_N*EB_LEN > 255    ; (K3r: the V9990 edition's 320 bytes)
        ld b,EB_N*EB_LEN/2
si_eb:
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        djnz si_eb
        else
        ld b,EB_N*EB_LEN
si_eb:
        ld (hl),a
        inc hl
        djnz si_eb
        endif
        if RBV
        push bc                 ; (BM1b) nor bombs (msx/far27.asm dbm_clr: map 5's own slots)
        push de
        ld a,FAR27_BANK
        ld hl,dbm_clr27
        call fx_far
        ld a,FAR27_BANK         ; (BM3) and the bombs' ball's sprite patterns (msx/far27.asm dbm_pat)
        ld hl,dbm_pat27
        call fx_far
        pop de
        pop bc
        endif
        ld hl,0
        ld (cut_mask),hl
        xor a
        ld (spr_set),a
        ld hl,03000h+SHOT_SLOT*32   ; the shots' patterns, set 0
        ld de,SPR_SHOTS
        ld b,5
        call si_shots
        ld hl,02000h+SHOT_SLOT*32   ; set 1
        ld de,SPR_SHOTS
        ld b,5
        call si_shots
        ld hl,03000h+EB_SLOT*32 ; the bullets' (kinds 5-13) and the grenade's (14-17), set 0
        ld de,SPR_SHOTS+5*48
        ld b,13
        call si_shots
        ld hl,02000h+EB_SLOT*32 ; set 1
        ld de,SPR_SHOTS+5*48
        ld b,13
        call si_shots
        ld hl,03000h+MK_SLOT*32 ; the ITEM marker's patterns (tools/msxmark.py), set 0 and set 1
        call si_mark
        ld hl,02000h+MK_SLOT*32
        call si_mark
        xor a                   ; (F7d: no set holds the dropped rifle's patterns, msx/far10.asm rf_ld)
        ld (rf_ld),a
        ld hl,02E00h            ; set 0 attributes
        call si_sat
        ld hl,02A00h            ; set 1
        call si_sat
        if TAGSPR
        ld hl,03000h+60*32      ; set 0 patterns, slots 60-63
        ld de,02C00h            ;   colours from attribute 0
        ld bc,02E00h            ;   attributes
        call si_tag
        ld hl,02000h+60*32
        ld de,02800h
        ld bc,02A00h
si_tag:                         ; the tag ("TEST n", tools/mkrom.py --tag n): text over bars
        push bc
        push de
        di
        ld a,7
        call vram_at
        ld hl,tag_pat
        ld bc,08000h+VDP_DATA
        otir
        pop hl
        ld a,7
        call vram_at
        ld bc,04000h+TAG_BG     ; (the darkest entry: the text without bars, 4 sprites)
        call tg_fill
        pop hl
        ld a,7
        call vram_at
        ld hl,tag_sat
        ld bc,01000h+VDP_DATA
        otir
        ld a,216
        out (VDP_DATA),a
        ei
        ret
        else
        ret
        endif
si_mark:                        ; HL = a set's pattern address: the marker's two patterns there
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: no sprite tables
        ret
        endif
        ld a,7
        call vram_ati
        ld hl,MK_PAT
        ld b,64
        ld c,VDP_DATA
sim1:
        outi
        jr nz,sim1
        ret
        include "mark_pat.inc"         ; (tools/msxmark.py: MK_PAT)

si_shots:                       ; B patterns from SPR_SHOTS' 48-byte records at DE (offset in its bank)
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: no sprite tables
        ret
        endif
        push bc                 ; to HL on
        push de
        di
        ld a,7
        call vram_at
        ei
        ld a,SPR_BANK
        call map8
        pop hl
        ld de,08000h
        add hl,de
        pop bc
sis1:
        push bc
        ld bc,02000h+VDP_DATA
        otir
        ld bc,16
        add hl,bc
        pop bc
        djnz sis1
        ret
si_sat:
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: no sprite tables
        ret
        endif
        ld de,4*SPR0
        add hl,de
        di
        ld a,7
        call vram_at
        ld a,216
        out (VDP_DATA),a
        ei
        ret
