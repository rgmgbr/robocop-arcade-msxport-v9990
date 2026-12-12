; msx/far24.asm: the twenty-fourth far bank (FAR24_BANK: tools/mkrom.py's twenty-fourth --far; F7t2c, 2026-11-22), mapped
; at A000h while its code runs: map 4's second leftovers (the brief's FAR24: the shutter, the fireball, the booms).
; - The clear's shutter over the sprites shown (msx/far2.asm fx_close, F7t2b's draft): fc_ys and fc_hide, reached from
;   FAR2's stubs through msx/isr.asm fx_far (FAR2 mapped back after each).
; Its jump table first, in msx/equ.inc's order. Nothing here maps A000h and nothing plays a sound: the MSX Pico+ rule
; (B800h-BFFFh) holds for code anywhere in this bank. It lies after the blobs (tools/mkrom.py: the banks past the sound's).
        include "main_labels.inc"
        org FAR_AT
j_fc_ys24:   jp x_fc_ys         ; (msx/far2.asm fx_close) the shown planes' y, once, before the shutter
j_fc_hide24: jp x_fc_hide       ; (msx/far2.asm fc_line) the sprites' rows on a line the shutter blackens
j_fc_nospr24: jp x_fc_nospr     ; (HF1: msx/far2.asm fx_nospr) no sprite shown, table B's too
        if PC_R8MAPS
j_pc_mask24: jp x_pc_mask      ; (TRX1, FAR7's x_pc_mask through p1_r8) map 3's stair flights on the R800
j_pc_init24: jp x_pc_init      ;   (FAR7's x_pc_init) no set holds masks; P1_RAM's code (msx/pieces_r8.asm)
        endif
        if V9K                  ; (M1C) the crowd gate (msx/v9k/v9gate.asm, K4f), moved here from FAR30 (its code unchanged):
        if PC_R8MAPS == 0       ; its entries at FAR_AT+15 on (msx/equ.inc g_gatef ...)
        ds 6,0C9h
        endif
j_g_gatef:  jp v9g_gate        ; FAR_AT+15 (msx/enemies.asm g_hook)
j_g_moref:  jp v9g_more        ; FAR_AT+18 (msx/frame.asm tk_more)
j_g_edinf:  jp v9g_edin        ; FAR_AT+21 (msx/ed209.asm et_come)
j_g_bikef:  jp v9g_bike        ; FAR_AT+24 (msx/enemies.asm sq_bike)
j_g_fullf:  jp v9g_full        ; FAR_AT+27 (msx/enemies.asm spq)
        if CR2W                 ; (CR2, lab builds: msx/v9k/v9gate.asm's end)
j_g_blogf:  jp v9g_blog        ; FAR_AT+30 (msx/ed209.asm et_wait, ed_retreat)
        if CR2W == 3
j_g_scwf:   jp v9g_scw         ; FAR_AT+33 (msx/scroll.asm camera_decide)
        endif
        endif
        endif

; (F7t2b) The shutter over the sprites shown, as the arcade's. shutter_close ($2A1A, REA) sets frame_ready ($FF8006)
; without sprites_build, so the VBL's DMA shows the last tick's sprite RAM through the closing: MAME (build/f7t2b, map
; 1's clear) shows RoboCop and the window thugs at control frames 3329-3336 ($30 at 3331), and the in-between rows
; black over them as over the scene by 3360. Here each line the shutter blackens takes the sprites' rows on it: their
; colour rows' bytes 0 (sprite mode 2: a colour byte a line, 0 transparent), in both sets. fc_ys reads the planes' y
; once (into sat_buf: the tick has stopped); fx_close ends with fx_nospr.
FC_YS:     equ sat_buf          ; 64: the planes' y shown (216 from a table's first 216 on): the shown set's table A
                                ; (CUR_R5) as planes 0-31, its table B (CUR_R5 ^ 28h) as 32-63 while the switch runs
FC_NX:     equ sat_buf+64       ; 64: each plane's next on its first line's list (FFh: none; FC_YS's page)
FC_HX:     equ sat_buf+128      ; 8: the lists' heads of page lines 248-255 (HF1: bcnt+248..255 are the ISR's)
FC_CB:     equ sat_buf+136      ; 2: the colour rows' page-7 high byte of planes 0-31 and of planes 32-63
FC_HD:     equ bcnt             ; 248: each page line's first plane whose top row is on it (FFh: none; the
                                ; budget's page, free while the tick has stopped, up to bcnt+247 only)
        if ((FC_HX&255)+8 > 256) | (FC_CB+2 > sat_buf+4*(MAXEN+MAXSPR+EB_NV+NSHOTS)+1) | (FC_HD&255) | (CUR_R5-bcnt-248)
        error "msx/far24.asm: FC_HX across a page, FC_CB past sat_buf, FC_HD not page-aligned or bcnt's ISR bytes moved"
        endif
; (F7t2c) fc_hide scanned all 64 planes for each line: on the Z80 machines 15-19 of the shutter's 53 steps took two
; VBLs (HB-F1XDJ, C-BIOS MSX2+, the Expert on map 4; main's shutter one each). The planes are listed here by the
; page line of their top row, so a line reads the 16 lists that can reach it.
; (HF1) Up to test121 fc_ys filled all of bcnt's page with FFh: bytes 248-255 are the interrupts' display state
; (msx/ram.inc CUR_R5 .. SW_PASS), so the VBL wrote R#5 = FFh from then on and the VDP showed the sprites of
; 1FE00h/1FC00h, not the tables fc_hide and fx_nospr worked on; on the vertical maps fc_hide could take LAST_R19's
; raster line for a list's head and walk forever. The lists of page lines 248-255 now live in FC_HX. And the tables
; read are those the VDP shows: the shown set's table A, and its table B below the switch's line on maps 1 and 5.

x_fc_ys:
        ld a,(show_pending)     ; a picture still to show: its VBL first (it clears show_pending at every VBL)
        or a
        jr z,fyw2
        ld a,(vbl_count)
        ld c,a
fyw1:
        call vdp_busy           ; (C kept; a long command's bands go on, as msx/far2.asm fx_vbl)
        ld a,(vbl_count)
        cp c
        jr z,fyw1
fyw2:
        ld hl,FC_HD             ; the lists empty
        ld b,248
        ld a,0FFh
fyh:
        ld (hl),a
        inc l
        djnz fyh
        ld hl,FC_HX
        ld b,8
fyh2:
        ld (hl),a
        inc l
        djnz fyh2
        ld de,FC_YS
        ld a,(CUR_R5)           ; table A (planes 0-31)
        call fc_tab
        ld (FC_CB),a
        ld a,(CUR_SW)           ; table B (32-63) while the switch runs, else none
        or a
        jr z,fys1
        ld a,(CUR_R5)
        xor 028h
        call fc_tab
        ld (FC_CB+1),a
        jr fys3
fys1:
        ld (FC_CB+1),a          ; (0: never used)
        ld b,32
        ld a,216
fys2:
        ld (de),a
        inc de
        djnz fys2
fys3:
        ld hl,FC_YS             ; each plane shown onto its top row's list (C: the plane, 0-63)
        ld c,0
fyl1:
        ld a,(hl)
        cp 216
        jr z,fyl2
        inc a
        call fc_de
        ld a,(de)
        ld b,a                  ; (the list's old first)
        ld a,c
        ld (de),a
        ld a,l
        add a,64
        ld l,a
        ld (hl),b               ; (FC_NX)
        sub 64
        ld l,a
fyl2:
        inc hl
        inc c
        ld a,c
        cp 64
        jr nz,fyl1
        ret
fc_de:                          ; A = a list's page line (mod 256) -> DE its head (A kept)
        ld e,a
        ld d,FC_HD/256
        cp 248
        ret c
        add a,(FC_HX-248)&255
        ld e,a
        ld d,FC_HX/256
        ret
fc_tab:                         ; A = a table's R#5 (R#11 3): its 32 planes' y to DE on; A = its colour rows' page-7
        rrca                    ; high byte (the attributes' less 2: sprite mode 2)
        and 07Ch
        sub 040h
        push af
        add a,2
        ld h,a
        ld l,0
        call fcy1
        pop af
        ret
fcy1:
        ld a,7
        call vram_atr
        ld b,32
fcy2:
        in a,(VDP_DATA)
        ld (de),a
        inc de
        cp 216
        jr z,fcy4
        push af                 ; (x, pattern, colour: passed, the reads spaced)
        pop af
        in a,(VDP_DATA)
        push af
        pop af
        in a,(VDP_DATA)
        push af
        pop af
        in a,(VDP_DATA)
        djnz fcy2
        ret
fcy4:
        dec b
        ret z
        ld (de),a
        inc de
        jr fcy4
vram_atr:                       ; vram_ati for reads
        di
        out (VDP_CTRL),a
        ld a,08Eh
        out (VDP_CTRL),a
        ld a,l
        out (VDP_CTRL),a
        ld a,h
        and 03Fh
        out (VDP_CTRL),a
        ei
        ret

x_fc_hide:                      ; E = the page line (mod 256) the shutter blackens: the sprites' rows on it go
        push de                 ; (row r of a plane with y Y on page line Y + 1 + r: the lists of lines E - r)
        ld c,0
fh1:
        ld a,e
        sub c
        ld l,a
        ld h,FC_HD/256
        cp 248
        jr c,fh1a
        add a,(FC_HX-248)&255
        ld l,a
        ld h,FC_HX/256
fh1a:
        ld a,(hl)
fh2:
        cp 0FFh
        jr z,fh4
        ld b,a                  ; (the plane: 0-31 set A's, 32-63 set B's)
        and 31
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,l
        or c
        ld l,a
        ld a,b
        and 32
        ld a,(FC_CB)            ; (table A's colour rows)
        jr z,fh3
        ld a,(FC_CB+1)          ; (table B's)
fh3:
        add a,h
        ld h,a
        ld a,7
        call vram_ati
        xor a
        out (VDP_DATA),a
        ld a,b
        add a,FC_NX&255
        ld l,a
        ld h,FC_NX/256
        ld a,(hl)
        jr fh2
fh4:
        inc c
        ld a,c
        cp 16
        jr nz,fh1
        pop de
        ret

x_fc_nospr:                     ; (HF1: msx/far2.asm fx_nospr) no sprite shown: both sets' first attribute y 216, and
        ld hl,02E00h            ; the shown set's table B's while the switch runs (maps 1 and 5 on the Z80: the VDP
        call fns1               ; shows it below the switch's line; on the vertical maps 1F800h-1FFFFh is page 3's
        ld hl,02A00h            ; strip, never written here)
        call fns1
        ld a,(CUR_SW)
        or a
        ret z
        ld a,(CUR_R5)
        xor 028h
        rrca
        and 07Ch
        sub 040h-2
        ld h,a
        ld l,0
fns1:
        ld a,7
        call vram_ati
        ld a,216
        out (VDP_DATA),a
        ret

        if PC_R8MAPS
        include "pieces_r8.asm" ; (TRX1) map 3's stair flights on the turbo R's R800
        endif
        if $ > 0B800h
        error "msx/far24.asm: code at B800h on (the MSX Pico+ rule)"
        endif

        if V9K                  ; (M1C) the crowd gate, from FAR30 (msx/v9k/v9boot.asm had it)
        include "v9k.inc"       ; (map 1's renderer data and equates, as FAR30 has them)
V9_MARK:   equ 3FF0h            ; (msx/v9k/v9boot.asm's)
        include "v9k/v9ram.inc"
        include "v9k/v9gate.asm"
        endif
