; msx/v9k/v9comp.asm (the far bank FAR33, assembled at 0100h and run from the RAM segment VO_SEG at page 0 with the
; interrupts off: msx/v9k/v9boot.asm vo_comp copies it there): the round's first picture composed for the shutter (K10a).
; Its buffers in the same segment: the line, its marks, the sprite table, the sprites any line may show, the variables.

        include "main_labels.inc"

VO_C:     equ 256               ; C's first line (msx/v9k/v9boot.asm): physical 8000h and 48000h
VC_OUT:   equ 1000h             ; the line composed (256)
VC_INFO:  equ 1100h             ; its marks: 1 layer A's pixel, 2 a sprite's (256)
VC_SAT:   equ 1200h             ; the sprite table read back (500)
VC_LIST:  equ 1400h             ; the sprites any line may show (125)
VC_V:     equ 1480h             ; the variables:
vc_y:     equ VC_V              ;   the line
vc_ax:    equ VC_V+1            ;   words: layer A's x and y scroll, layer B's
vc_ay:    equ VC_V+3
vc_bx:    equ VC_V+5
vc_by:    equ VC_V+7
vc_bd:    equ VC_V+9            ;   the backdrop's entry (R#15)
vc_sg:    equ VC_V+10           ;   the sprites' patterns' A18-A16 (R#25)
vc_nv:    equ VC_V+11           ;   the line's sprites shown, the most it may show (16 less the disabled ones)
vc_mx:    equ VC_V+12
vc_vis:   equ VC_V+13           ;   16: their numbers
vc_skip:  equ VC_V+29           ;   pixels of the first tile left out
vc_lay:   equ VC_V+30           ;   0 layer B, 1 layer A
vc_pl:    equ VC_V+31           ;   word: the pattern line's offset
vc_nm:    equ VC_V+33           ;   word: the name row (A18-A16 7)
vc_t:     equ VC_V+35           ;   the tile column; a sprite's line in it
vc_dst:   equ VC_V+36           ;   word: OUT's next pixel
vc_pn:    equ VC_V+38           ;   a sprite's pattern, attribute, level, palette bank
vc_at:    equ VC_V+39
vc_lv:    equ VC_V+40
vc_bk:    equ VC_V+41
vc_ln:    equ VC_V+42           ;   VC_LIST's length
vo_rg:    equ VC_V+45           ;   R#17-R#25, then R#15 (10: msx/v9k/v9boot.asm vo_cinit's)
vc_px:    equ VC_V+64           ;   16: a tile's or a sprite's pixels
vc_row:   equ VC_V+80           ;   the name row; the rows cached (B, A); the cache in use
vc_rb:    equ VC_V+81
vc_ra:    equ VC_V+82
vc_nc:    equ VC_V+83
VC_NB:    equ 1500h             ; layer B's name row (64 x 2), read again when the row changes (every 8 lines)
VC_NA:    equ 1580h             ; layer A's

        org 0100h
; --- vc_comp: the P1 picture as the display shows it (the V9990's registers and VRAM; SATBUF, the table just sent)
; into C, a line at a time, by V9990PxConverter.cc's P1 rules (openMSX 22): layer B (bank 0; its pixel 0 the
; backdrop), layer A's pixels not 0 over it (bank 1: rg_p1's R#13), then the first 16 sprites of the line in table
; order (a disabled one counted, a sprite drawn where no sprite is yet: under a lower number; behind layer A's pixel
; when its attribute's bit 5 is set). (K10b) Run while READY? shows, in B mode: the CPU's address A is the VRAM's byte
; (A & 1) x 40000h + A / 2 (openMSX V9990VRAM transformBx), so each P1 byte read is every other byte of a run (vc_radr),
; and C's line is the CPU's 10000h + 256 x line. vo_cinit puts the P1 picture's R#17-R#25 and R#15 in vo_rg first,
; then calls vc_init; vo_cline calls vc_lines a line at a time (the interrupts on between).
        jp vc_init              ; 0100h (msx/v9k/v9boot.asm vo_cinit)
        jp vc_lines             ; 0103h (vo_cline)
vc_init:
        ld a,(vo_rg+9)          ; R#15
        and 03Fh
        ld (vc_bd),a
        ld hl,(vo_rg)           ; SCAY: R#17, R#18's bits 4-0
        ld a,h
        and 01Fh
        ld h,a
        ld (vc_ay),hl
        ld a,(vo_rg+2)          ; SCAX: R#19's bits 2-0 + 8 x R#20
        ld hl,(vo_rg+3)
        call vc_x
        ld (vc_ax),hl
        ld hl,(vo_rg+4)         ; SCBY: R#21, R#22's bit 0
        ld a,h
        and 1
        ld h,a
        ld (vc_by),hl
        ld a,(vo_rg+6)          ; SCBX: R#23 + 8 x R#24
        ld hl,(vo_rg+7)
        call vc_x
        ld (vc_bx),hl
        ld a,(vo_rg+8)          ; R#25: the sprites' patterns at (R#25 & 0Eh) << 14
        and 0Eh
        rrca
        rrca
        ld (vc_sg),a
        ld c,3                  ; the sprite table as sent (3FE00h, 125 x 4)
        ld hl,0FE00h
        call vc_radr
        ld hl,VC_SAT
        ld de,500
vci1:   in a,(060h)
        ld (hl),a
        inc hl
        in a,(060h)             ; (B mode: the other bank's byte between)
        dec de
        ld a,d
        or e
        jr nz,vci1
        ld hl,VC_SAT            ; the sprites any display line may show (Y 211-239 never: their 16 lines miss 0-211)
        ld de,VC_LIST
        ld bc,125*256+0
vpf1:   ld a,(hl)
        cp 211
        jr c,vpf2
        cp 240
        jr c,vpf3
vpf2:   ld a,c
        ld (de),a
        inc de
vpf3:   inc hl
        inc hl
        inc hl
        inc hl
        inc c
        djnz vpf1
        ld a,e
        sub VC_LIST-(VC_LIST/256*256)
        ld (vc_ln),a
        ld a,0FFh
        ld (vc_rb),a
        ld (vc_ra),a
        xor a
        ld (vc_y),a
        ret
vc_lines:                       ; (K10b) B lines more at most: A = the lines done (212: all)
vcc1:   push bc
        call vc_line
        pop bc
        ld a,(vc_y)
        inc a
        ld (vc_y),a
        cp 212
        ret z
        djnz vcc1
        ret
vc_x:   and 7                   ; A = R#19 (or R#23), L = R#20 (or R#24): HL = (A & 7) + 8 x L, 9 bits
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        or l
        ld l,a
        ld a,h
        and 1
        ld h,a
        ret
vc_line:
        ld hl,VC_INFO
        ld de,VC_INFO+1
        ld bc,255
        ld (hl),0
        ldir
        xor a
        ld (vc_lay),a
        ld hl,(vc_by)
        ld de,(vc_bx)
        call vc_layer
        ld a,1
        ld (vc_lay),a
        ld hl,(vc_ay)
        ld de,(vc_ax)
        call vc_layer
        call vc_sprites
        ld a,(vc_y)             ; C's line: the CPU's 10000h + 256 x line in B mode (VO_C's line 256 on)
        ld h,a
        ld l,0
        ld c,VO_C/256
        call vc_wadr
        ld hl,VC_OUT
        ld bc,0*256+060h
        otir
        ret
vc_layer:                       ; HL = the layer's y scroll, DE its x scroll; vc_lay 0 (B) or 1 (A)
        ld a,(vc_y)
        add a,l
        ld l,a
        jr nc,vcl1
        inc h
vcl1:   ld a,l                  ; the pattern's line: (y & 7) x 128
        and 7
        ld b,a
        srl a
        ld (vc_pl+1),a
        ld a,b
        rrca
        and 080h
        ld (vc_pl),a
        ld a,h                  ; the name row (y >> 3 & 63) x 128 from 7C000h (A) or 7E000h (B)
        rra
        ld a,l
        rra
        srl a
        srl a
        and 03Fh
        ld (vc_row),a
        ld b,a
        srl a
        ld h,a
        ld a,b
        rrca
        and 080h
        ld l,a
        ld a,(vc_lay)
        or a
        ld bc,0E000h
        jr z,vcl2
        ld bc,0C000h
vcl2:   add hl,bc
        ld (vc_nm),hl
        ld a,(vc_lay)           ; the row's names cached
        or a
        ld bc,VC_NB
        ld hl,vc_rb
        jr z,vcl2b
        ld bc,VC_NA
        ld hl,vc_ra
vcl2b:  ld (vc_nc),bc
        ld a,(vc_row)
        cp (hl)
        jr z,vcl2c
        ld (hl),a
        ld hl,(vc_nm)
        ld c,7
        push de
        call vc_radr
        ld hl,(vc_nc)
        ld b,128
vcn1:   in a,(060h)
        ld (hl),a
        inc hl
        in a,(060h)             ; (B mode: the other bank's byte between)
        djnz vcn1
        pop de
vcl2c:
        ld a,e                  ; x: the first tile's column, its pixels left out
        and 7
        ld (vc_skip),a
        ld a,d
        rra
        ld a,e
        rra
        srl a
        srl a
        and 03Fh
        ld (vc_t),a
        ld hl,VC_OUT
        ld (vc_dst),hl
vcl3:   ld a,(vc_t)             ; the name (the row's cache)
        add a,a
        ld hl,(vc_nc)
        add a,l
        ld l,a
        ld e,(hl)
        inc hl
        ld a,(hl)
        and 01Fh
        ld d,a                  ; DE = the pattern
        ld a,e                  ; its line: (n & 31) x 4 + (n >> 5) x 1024 + the line's offset
        and 01Fh
        add a,a
        add a,a
        ld l,a
        ld a,e
        rlca
        rlca
        rlca
        and 7
        ld b,a
        ld a,d
        add a,a
        add a,a
        add a,a
        or b
        ld b,a                  ; n >> 5
        add a,a
        add a,a
        ld h,a
        ld a,b
        rlca
        rlca
        and 3
        ld c,a
        ld a,(vc_pl)
        or l
        ld l,a
        ld a,(vc_pl+1)
        or h
        ld h,a
        ld a,(vc_lay)
        or a
        jr nz,vcl4
        set 2,c                 ; (layer B's patterns from 40000h)
vcl4:   call vc_radr
        ld hl,vc_px
        ld b,4
vcl5:   in a,(060h)
        ld c,a
        in a,(060h)             ; (B mode: the other bank's byte between)
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        ld (hl),a
        inc hl
        ld a,c
        and 0Fh
        ld (hl),a
        inc hl
        djnz vcl5
        ld a,(vc_skip)
        ld c,a
        xor a
        ld (vc_skip),a
        ld a,8
        sub c
        ld b,a
        ld a,c
        add a,vc_px-(vc_px/256*256)
        ld l,a
        ld h,vc_px/256
        ld de,(vc_dst)
        ld a,(vc_lay)
        or a
        jr nz,vcl7
vcl6:   ld a,(hl)               ; layer B: 0 the backdrop
        or a
        jr nz,vcl6a
        ld a,(vc_bd)
vcl6a:  ld (de),a
        inc hl
        inc e
        jr z,vcl9
        djnz vcl6
        jr vcl8
vcl7:   ld a,(hl)               ; layer A: its pixels not 0, marked
        or a
        jr z,vcl7a
        add a,16
        ld (de),a
        ld d,VC_INFO/256
        ld a,1
        ld (de),a
        ld d,VC_OUT/256
vcl7a:  inc hl
        inc e
        jr z,vcl9
        djnz vcl7
vcl8:   ld (vc_dst),de
        ld a,(vc_t)
        inc a
        and 03Fh
        ld (vc_t),a
        jp vcl3
vcl9:   ret
vc_sprites:
        ld a,16
        ld (vc_mx),a
        xor a
        ld (vc_nv),a
        ld a,(vc_ln)
        or a
        ret z
        ld b,a
        ld de,VC_LIST
vcs1:   ld a,(de)               ; on this line: (y - (Y + 1)) & 255 < 16
        ld c,a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        push de
        ld de,VC_SAT
        add hl,de
        pop de
        ld a,(vc_y)
        sub (hl)
        dec a
        cp 16
        jr nc,vcs3
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        and 010h
        jr z,vcs2
        ld a,(vc_mx)            ; (disabled: counted)
        dec a
        ld (vc_mx),a
        jr vcs2b
vcs2:   push de
        ld a,(vc_nv)
        ld e,a
        ld d,0
        ld hl,vc_vis
        add hl,de
        ld (hl),c
        inc a
        ld (vc_nv),a
        pop de
vcs2b:  ld a,(vc_mx)
        ld l,a
        ld a,(vc_nv)
        cp l
        jr nc,vcs4
vcs3:   inc de
        djnz vcs1
vcs4:   ld a,(vc_nv)
        or a
        ret z
        ld b,a
        ld hl,vc_vis
vcs5:   push bc
        push hl
        ld a,(hl)
        call vc_spr
        pop hl
        pop bc
        inc hl
        djnz vcs5
        ret
vc_spr:                         ; A = a sprite's number: its 16 pixels on this line
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,VC_SAT
        add hl,de
        ld a,(vc_y)
        sub (hl)
        dec a
        ld (vc_t),a             ; its line (0-15)
        inc hl
        ld a,(hl)
        ld (vc_pn),a
        inc hl
        ld e,(hl)               ; X
        inc hl
        ld a,(hl)
        ld (vc_at),a
        and 3
        ld d,a
        cp 3                    ; (X past 1008: X - 1024)
        jr nz,vsp1
        ld a,e
        cp 0F1h
        jr c,vsp1
        ld d,0FFh
vsp1:   push de
        ld a,(vc_pn)            ; its pattern's line: (R#25) + 128 x ((n & F0h) + line) + 8 x (n & 0Fh)
        and 0F0h
        ld b,a
        ld a,(vc_t)
        add a,b
        ld b,a
        srl a
        ld h,a
        ld a,b
        rrca
        and 080h
        ld l,a
        ld a,(vc_pn)
        and 0Fh
        add a,a
        add a,a
        add a,a
        or l
        ld l,a
        ld a,(vc_sg)
        ld c,a
        call vc_radr
        ld hl,vc_px
        ld b,8
vsp2:   in a,(060h)
        ld c,a
        in a,(060h)             ; (B mode: the other bank's byte between)
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        ld (hl),a
        inc hl
        ld a,c
        and 0Fh
        ld (hl),a
        inc hl
        djnz vsp2
        ld a,(vc_at)            ; its palette bank, its level (2 in front of layer A, 1 behind)
        rrca
        rrca
        and 030h
        ld (vc_bk),a
        ld a,(vc_at)
        and 020h
        ld a,2
        jr z,vsp3
        dec a
vsp3:   ld (vc_lv),a
        pop de
        ld hl,vc_px
        ld b,16
vsp4:   ld a,d
        or a
        jr nz,vsp6
        ld a,(hl)
        or a
        jr z,vsp6
        push hl
        ld c,a
        ld h,VC_INFO/256
        ld l,e
        ld a,(vc_lv)
        cp (hl)
        ld (hl),2
        jr c,vsp5
        jr z,vsp5
        ld h,VC_OUT/256
        ld a,(vc_bk)
        add a,c
        ld (hl),a
vsp5:   pop hl
vsp6:   inc hl
        inc de
        djnz vsp4
        ret
vc_radr:                        ; C:H:L = a VRAM byte (A18-A16, A15-A8, A7-A0): its read address in B mode (K10b), the bank
        ld a,c                  ; (A18) into A0 and the rest one bit up (the interrupts are off)
        and 4
        rrca
        rrca
        ld b,a
        sla l
        rl h
        ld a,c
        rla
        and 7
        ld c,a
        ld a,l
        or b
        ld l,a
        ld a,3
        jr vca1
vc_wadr:                        ; the write address (B mode: the CPU's own)
        xor a
vca1:   out (064h),a
        ld a,l
        out (063h),a
        ld a,h
        out (063h),a
        ld a,c
        out (063h),a
        push bc                 ; (TM2B) about 5 us before the first data access, as the detection's pace (v9boot.asm
        ld b,8                  ; vb_gap): the datasheet holds a P#0 read with WAIT until its data is ready, and this
vca2:   djnz vca2               ; gap covers a re-creation of the chip that does not
        pop bc
        ret

        if (vc_px/256) != ((vc_px+15)/256)
        error "msx/v9k/v9comp.asm: vc_px across a 256-byte page"
        endif
        if vo_rg != 014ADh      ; (K10b: msx/v9k/v9boot.asm VC_PRM)
        error "msx/v9k/v9comp.asm: vo_rg moved (msx/v9k/v9boot.asm VC_PRM)"
        endif
        if $ > 0100h+0700h
        error "msx/v9k/v9comp.asm: past VC_LEN (msx/v9k/v9boot.asm)"
        endif
