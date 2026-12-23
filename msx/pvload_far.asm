; msx/pvload_far.asm (included by msx/far19.asm, run from FAR19 at A000h; FAR10's until ROOM1, moved whole): at the
; map's start (x_game_init through msx/far10.asm j_w2pv10's stub and msx/isr.asm fx_far), the screen off and the VDP
; idle: the lifts' pictures (map 4's platform), then weapon 2's pictures for item D and weapon 3's (map 4) into page 3.
; It calls only the fixed code (vram_ati); its error checks name msx/far10.asm, its home until ROOM1.
x_w2pv19:                       ; the lifts' pictures (map 4's platform: msx/liftvdp.asm), then weapon 2's for D
        call lv_load
        ld a,FAR16_BANK         ; (F7t3b: map 4's presses' pictures, msx/far16.asm, through the far-to-far call)
        ld hl,pm_load16
        call fx_far
        ld a,FAR17_BANK         ; (F8b: map 3's slabs' pictures, msx/far17.asm)
        ld hl,sb_load17
        call fx_far
        ld a,FAR14_BANK         ; (F7t1f: map 4's magnets' pictures, msx/magvdp.asm)
        ld hl,mv_load14
        call fx_far
        if RBV
        ld a,FAR23_BANK         ; (F10f4: map 5's dome robots' pictures, msx/rbjob.inc)
        ld hl,rb_load23
        call fx_far
        endif
        jp w2pv

; --- (F7b) the lifts' pictures into VRAM at the map's start: a map whose lifts are map 4's platform (look 0) has its
; picture (tools/msxlift.py's liftpic.inc: rows LVP_R0 on, 16 bytes each) at x 0-31 of page 3's lines LV_PY + LVP_R0
; on (msx/equ.inc LV_*); the screen is off, the VDP idle (x_game_init, before the first picture)
        include "liftpic.inc"
        if LVP_R0-LV_R0
        error "msx/far10.asm: liftpic.inc's first row is not msx/equ.inc's LV_R0 (tools/msxlift.py)"
        endif
        if LVP_ROWS-LV_ROWS
        error "msx/far10.asm: liftpic.inc's rows are not msx/equ.inc's LV_ROWS (tools/msxlift.py)"
        endif
        if (LV_PY+LV_R0)/128 - (LV_PY+LV_R0+LV_ROWS-1)/128
        error "msx/far10.asm: the lift's picture crosses a 16 KB block"
        endif
lv_load:
        ld a,(lf_n)
        or a
        ret z
        ld a,(LF_RAM+1)         ; (the first lift's look: 0 map 4's platform; 1 the cage of maps 6-7: its picture and
        or a                    ; blocks set up in FAR21, M6a2's msx/cagevdp.asm)
        if M6_ON                ; (M6a5b: only with map 6 in the ROM; without it main's code byte for byte)
        jr z,lvl0
        dec a
        ret nz
        if FAROUT21             ; (oc0) FAR21 left out (the V9990 edition: the Makefile's V9FAROUT): the cage's picture was for the V9958's
        ret                     ; memory alone, and nothing is queued without it (msx/liftvdp.asm lv_tick: no job in this edition)
        ds 7,0
        else
        ld a,FAR21_BANK
        ld hl,cg_load
        jp fx_far
        endif
        else
        ret nz
        endif
lvl0:
        if V9K                  ; (HW59) none into the V9958 (msx/magvdp.asm x_mv_load's reason); lvl1 and all after it at
        ret                     ; their places
        ds 2,0
        else
        ld hl,lv_pic
        endif
        ld de,(LV_PY+LV_R0)*128-(LV_PY+LV_R0)/128*16384
        ld b,LV_ROWS
lvl1:
        push bc
        ex de,hl
        ld a,(LV_PY+LV_R0)/128
        call vram_ati
        ex de,hl
        ld bc,16*256+VDP_DATA
        otir
        push hl
        ld hl,128
        add hl,de
        ex de,hl
        pop hl
        pop bc
        djnz lvl1
        ret

; --- (b4f; msx/solids.asm's in FAR6 until F7b) weapon 2's ten pictures for item D (x_game_init, after msx/pvdp.asm's
; own: the atlases are in VRAM). On
; map 2 each sprite of each aim (w2_tab) goes into page 3 at msx/pvw2.inc's place, its rows with pixels, 4 bpp in
; its colour rows' colours (W2-06's; D draws them LMMM TIMP: no entry 0). The across aims' sprite 2 leaves out its
; columns 0-2, which sprite 1 covers (x_sd_w2d's offsets 13 and 3 px apart: 18 pixels of other colours), so that D
; shows the sprites' look with the shot's own row first, whatever order D draws them in. pv_w2k 0 then; else FFh: D
; leaves weapon 2's sprites out (maps 1 and 3-7 have no weapon 2 today; docs/F5_DESIGN.md 6.8a).
; (b4g) The rows come 4 bpp from tools/msxw2.py (w2_pv.inc, in pvw2.inc's order; it checks the places and that no
; picture crosses a 16 KB block): a picture's first row's address through vram_ati (R#14), then each row 8 OUTIs and
; the next line's address (+128) in two writes; b4f's pixel-pair loop made map 2's start 50 ms (3 VBLs) longer.
; (F7d) Map 4: weapon 3's ten pictures likewise (tools/msxw3.py: pvw3.inc's places, page 3's x 80-159 of 864-895,
; free in map 4; w3_pv.inc's rows), pv_w2k 5 (weapon 3's kinds 5-9, msx/pvdp.asm pv_kp's entries 24-33).
w2pv:
        ld a,0FFh
        ld (pv_w2k),a
        ld a,(st_map)
        ld ix,pvw3_tab
        ld hl,w3_pv
        ld b,5
        cp 4
        jr z,w2v0
        cp 2
        ret nz
        ld ix,pvw2_tab
        ld hl,w2_pv
        ld b,0
w2v0:
        ld a,b
        ld (pv_w2k),a
        if V9K                  ; (m2i3) the V9990 edition: none into the V9958, which keeps the boot's message (its
        ret                     ; vram_ati is a V9K exit, so these rows went to TEXT1's screen at map 2's start:
        nop                     ; tools/v9k/v9quiet.tcl). The nop keeps w2v1 and all after it at their places
        else
        ld c,VDP_DATA
        endif
        ld a,10
w2v1:
        push af                 ; (the pictures left)
        ld a,(ix+0)             ; its first row's line - 768
        add a,(ix+3)
        ld e,a
        srl a
        ld d,a                  ; (D: A14-A8, the carry A7)
        ld a,0
        rra
        ld b,a
        ld a,(ix+2)
        rrca
        or b
        ld b,a                  ; (B: A7-A0)
        ld a,d
        and 03Fh
        or 040h
        ld d,a                  ; D: A13-A8 with the write bit
        ld a,e
        rlca
        and 1
        add a,6                 ; A: A16-A14
        ld e,b                  ; E: A7-A0
        ex de,hl
        call vram_ati
        ex de,hl
        ld a,(ix+1)             ; B: its bytes, 8 a row
        add a,a
        add a,a
        add a,a
        ld b,a
w2v2:
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        jr z,w2v4               ; (B 0: its last row done)
        ld a,e                  ; the next line's address
        add a,128
        ld e,a
        jr nc,w2v3
        inc d
w2v3:
        di
        out (VDP_CTRL),a
        ld a,d
        out (VDP_CTRL),a
        ei
        jr w2v2
w2v4:
        ld de,4
        add ix,de
        pop af
        dec a
        jr nz,w2v1
        ret
        include "w2_pv.inc"     ; (tools/msxw2.py: w2_pv, W2PV_LEN)
        if W2PV_LEN-8*(7+7+7+7+15+16+12+12+12+12)
        error "msx/far10.asm: w2_pv.inc's rows are not msx/pvw2.inc's (tools/msxw2.py)"
        endif
pvw2_tab:
        include "pvw2.inc"      ; (D's places, msx/pvdp.asm pv_ktab's kinds 14-23)
pvw3_tab:
        include "pvw3.inc"      ; (F7d: weapon 3's, pv_ktab's entries 24-33)
        include "w3_pv.inc"     ; (tools/msxw3.py: w3_pv, W3PV_LEN)
