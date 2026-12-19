; msx/scrinit_far.asm (included by msx/far7.asm since b6v; msx/far4.asm's since room r1, msx/far2.asm's until
; then, msx/far.asm's until test70, whose room ED-209 took):
; the screen's set-up at boot (SCREEN 5, 212 lines, the sprite tables, the palette, pages 0-1
; cleared), moved from msx/vdp.asm for the fixed code's room.
screen_init:
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: its screen set up at the boot
        jp scr_on4              ; (jy5) here at every round's set-up, map 1's too: map 4's own code in the RAM copy of page 1,
        db 0                    ; on there and off on every other map (the ret and the dead ld hl,regtab of before: 4 bytes)
        else
        ld hl,regtab
        endif
si_loop:
        ld a,(hl)
        cp 0FFh
        jr z,si_r9
        ld c,a
        inc hl
        ld b,(hl)
        inc hl
        push hl
        call wrreg
        pop hl
        jr si_loop
si_r9:
        ld a,(RG9SAV)
        or 080h                 ; 212 lines, the machine's own 50/60 Hz
        ld b,a
        ld c,9
        call wrreg
        ld bc,00010h            ; R#16 = 0: the palette from colour 0
        call wrreg
        ld hl,(pal_base)        ; (the map's: msx/far4.asm x_map_set), its grade GRADE0
        ld de,32*GRADE0
        add hl,de
        di
        ld bc,02000h+VDP_PAL
        otir
        ei
        ld hl,cmd_clear
        call vdp_cmd
        jp vdp_wait
regtab:
        db 1,022h               ; display off, VBL interrupt, 16x16 sprites
        db 0,006h               ; G4 = SCREEN 5
        db 2,01Fh               ; page 0
        db 5,0DFh,11,003h       ; sprite set 0: colours 1EC00h, attributes 1EE00h (mode 2),
        db 6,03Eh               ;  patterns 1F000h
        db 7,001h               ; the border black: entry 1 (entry 0 is the stage's dark olive, 10 % of
        db 8,028h               ;  its tiles: TP on keeps it, colour 0 no longer the border's; the user,
                                ;  2026-11-11); 64K-chip VRAM, sprites on
        db 18,000h
        db 23,VIEW_Y
        db 0FFh
cmd_clear:                      ; HMMV of pages 0-1 with colour 0
        db 0,0,0,0, 0,0,0,0, 0,1, 0,2, 0, 0, 0C0h
