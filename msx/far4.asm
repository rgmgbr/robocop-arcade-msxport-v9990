; msx/far4.asm: the fourth far bank (FAR4_BANK: tools/mkrom.py's fourth --far), the set-up bank: code
; that runs once a game or a map, and item D's projectiles drawn by the VDP (msx/pvdp.asm), mapped at A000h
; while it runs as msx/far.asm's (ROOM1: the fixed code's cold parts, msx/cold_far.asm, went to FAR19, the sprite
; budget's line work, msx/bud_far.asm, to FAR18). Its jump
; table first, in msx/equ.inc's order (mkrom checks it). Its only sound path is en_sfx (snd_far, which
; maps 8000h back before it returns) and sfx's queue: the MSX Pico+ rule (B800h-BFFFh) holds for code
; anywhere here.
        include "main_labels.inc"
        org FAR_AT
j_map_set:   jp x_map_set         ; (x_game_init, FAR2, through the fixed code's far4_go: msx/isr.asm; the map's
j_tx_on:     jp x_tx_on           ;  set; msx/far2.asm x_st_open, fg_over: the texts' entry 11)
j_tx_off:    jp x_tx_off
j_pv_pic4:   jp x_pv_pic         ; (cf2d: item D, the projectiles drawn by the VDP: msx/pvdp.asm)
j_pv_run4:   jp x_pv_run
j_pv_fix4:   jp x_pv_fix         ; (cf2e: another object's command over their boxes, msx/vdp.asm vdp_cmd_go)
j_pv_pics4:  jp x_pv_pics        ; (cf2g: their pictures after the field's atlas: x_game_init)
j_vfh4:      jp x_vf_hcopy        ; (b6v: gn_copy's hidden page while map 2's van has two pages, msx/pvdp.asm)
j_pv_col4:   jp x_pv_col          ; (FIX23: the V9938's new column built, msx/scroll.asm fs38)
        include "ebkind.asm"        ; (ROOM1: msx/bud_far.asm went to FAR18; its eb_kind for msx/pvdp.asm)
        include "gren_ram.inc"      ; (cf2d: gn_copy's state, msx/gren.asm's; its copy routine for msx/pvdp.asm)
GC_CMD:    equ last_cmd            ; (cf2h: gncopy.asm's command and its issue)
GC_VF:     equ 1               ; (b6v: its copies onto both of map 2's van's pages)
GC_WR:     equ 1               ; (FIX43: the V9958's two pages' wrap columns, map 7's fight: gn_copy's gcw)
        include "gncopy.asm"
        include "pvdp.asm"
GC_ISSUE:  equ pv_iss         ; (cf2h: after pvdp.asm, no forward reference)

; --- the map's set (docs/FULL_PORT_PLAN.md 8.6, map 2's look): stage 1's pictures and palette in map 1
; (and in the maps whose step has not come: tools/convsets.py BUILT), maps 2-7's set in the others
; (tools/mkrom.py --m27: mapset.inc's ms_tab). x_game_init calls it after stage_set and tc_init, before
; screen_init (which writes the palette from pal_base) and any picture: the display off, the BIOS's
; interrupt. Sets the palette's grades (pal_base: the fixed code's pal_grades, or the map's copied into
; PAL_RAM, its entry 11 map 1's while READY? shows: x_tx_on), the pictures' banks (spr_hb, bm_b, gn_b,
; fld_b, fld8_b, bk_b: the bike's maps 2-7 conversion, its rider in olive) and the field caches' line
; (fc_y: in page 2 with the gunman's second atlas, their tile slots held).
x_map_set:
        call ms_pal             ; HL -> its row: its set, DE -> its palette's grades (0: stage 1's)
        ld a,(hl)
        ld (ms_set),a
        ld a,d
        or e
        ld hl,pal_grades
        jr z,mss1
        call ms_pal             ; (HL -> its row again)
        call ms_cpy
        ld hl,PAL_RAM
mss1:
        ld (pal_base),hl
        call x_tx_on            ; (READY? and PLAYER 1 come first)
        ld hl,ms_b1             ; the pictures' banks: stage 1's, or maps 2-7's
        ld a,(ms_set)
        rrca
        jr nc,mss2
        ld hl,ms_b27
mss2:
        ld de,spr_hb            ; (spr_hb, bm_b, gn_b, fld_b, fld8_b, bk_b: msx/ram.inc's order)
        ld bc,6
        ldir
        if (bm_b-spr_hb-1) | (gn_b-spr_hb-2) | (fld_b-spr_hb-3) | (fld8_b-spr_hb-4) | (bk_b-spr_hb-5)
        error "msx/far4.asm: x_map_set copies spr_hb..bk_b as one row"
        endif
        ld hl,FC_Y              ; the field caches: page 3's line, or page 2's with the second atlas there
        ld a,(ms_set)
        and 2
        jr z,mss4
        ld hl,tc_ref            ; (their slots, rows 0-3 and columns 0-13: tiles.asm's clock passes them)
        ld c,4
mss3:
        ld b,14
mss3a:
        ld (hl),2
        inc hl
        djnz mss3a
        inc hl
        inc hl
        dec c
        jr nz,mss3
        if FS_X+FO_W > 14*16
        error "msx/far4.asm: the field caches and scratch pass the slots held for them"
        endif
        if FO_H > 4*16
        error "msx/far4.asm: the field caches and scratch pass the slots held for them"
        endif
        ld hl,FC2_Y
mss4:
        ld (fc_y),hl
        ret
ms_pal:                         ; HL -> the map's ms_tab row, DE -> its palette's grades at 8000h in the row's bank
        ld a,(st_map)           ; (0: pal_grades; F8a: they lie in the map's blob M<n>, FAR4 had no room for map 3's)
        dec a
        add a,a
        add a,a                 ; x 4
        ld l,a
        ld h,0
        ld de,ms_tab
        add hl,de
        push hl
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop hl
        ret
ms_cpy:                         ; (F8a) HL -> the map's ms_tab row, DE -> its grades: copied into PAL_RAM, their bank
        inc hl                  ; at 8000h meanwhile (the caller's back after)
        ld a,(sh_8)
        push af
        ld a,(hl)
        call map8
        ex de,hl
        ld de,PAL_RAM
        ld bc,32*GRADES
        ldir
        pop af
        jp map8
ms_b1:     db SPR_BANK, BM_BANK, GN_BANK, FLD_BANK, 0  ; stage 1's banks (fld8_b 0: no second atlas)
        if V9K                  ; the motorcycle's (ot0: its heads, msx/far5.asm)
        db BIKEH_BANK
        else
        db BIKE_BANK
        endif

; --- READY?, PLAYER 1 and GAME OVER (msx/far2.asm) draw their edge in entry 11. Their look is frozen: the
; edge is main's dark green 010 under each grade (map 1's entry 11 before its palette R3, cf3a: R3's is
; 344, maps 2-7's red) while they show, on black (x_tx_on: from x_map_set, and after the game over's
; shutter), the map's own entry 11 again before its scene shows (x_tx_off: after READY? is erased, 9 VBLs
; before the shutter opens). Map 1 (pal_grades in the fixed code, no PAL_RAM: MAPRAM holds its words)
; points pal_base at pal_tx meanwhile, its grades with that entry 11 (tools/mkrom.py, pal.inc); maps 2-7
; copy pal_tx's entry 11 into PAL_RAM. The VBL writes 8-15 every frame from pal_base: the next VBL shows it.
x_tx_on:
        ld a,(pal_base+1)
        cp PAL_RAM/256
        ld hl,pal_tx+22         ; maps 2-7: each grade's entry 11 from pal_tx (main's 010 under that grade)
        jr z,txs
        ld hl,pal_tx            ; map 1: its grades with that entry 11 (the fixed code's: pal_of reads them)
        ld (pal_base),hl
        ret
x_tx_off:
        call ms_pal
        ld a,d
        or e
        jr nz,txf1
        ld hl,pal_grades        ; map 1: its own grades again
        ld (pal_base),hl
        ret
txf1:
        jp ms_cpy               ; maps 2-7: their whole palette again (entry 11 READY?'s edge before; b6g's
                                ; RT_W, the next round's intro's white: msx/rtext.asm)
txs:                            ; HL -> a grade's entry 11: into PAL_RAM's, each grade
        ld de,PAL_RAM+22
        ld b,GRADES
txs1:
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        push bc
        ld bc,31
        add hl,bc
        ex de,hl
        add hl,bc
        ex de,hl
        pop bc
        djnz txs1
        ret
        include "mapset.inc"    ; (tools/mkrom.py: ms_b27, ms_tab, the maps' palettes)
