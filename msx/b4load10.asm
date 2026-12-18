; msx/b4load10.asm (included by msx/far10.asm; F7f2): map 4's boss set's pieces loaded into VRAM, 32 lines a tick
; (msx/boss4.asm b4_load through msx/ramx.asm f10c: FAR11 has no room left); b4_tab is this bank's (B4TAB_AT)
B4Q_SET:   equ ED_PH+5          ; (msx/boss4.asm's)
B4Q_PC:    equ ED_PH+9
B4Q_PL:    equ ED_PH+10
x_b4ld10:
        ld b,32
bq_ln:
        push bc
        call b4_line
        pop bc
        ret c
        djnz bq_ln
        ret

b4_line:                        ; the next piece's next line by the CPU; C: none left
        ld a,(B4Q_PC)
        cp B4_N
        jr c,bln1
        ld a,3
        ld (B4Q_SET),a
        scf
        ret
bln1:
        ld l,a                  ; (b4_tab here: its row read in place)
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ld de,B4TAB_AT
        add hl,de
        push hl
        pop ix
        ld a,(B4Q_PL)
        ld c,a
        ld l,(ix+0)
        ld h,(ix+1)
        ld a,(ix+5)
        srl a
        ld b,a
        ld e,a
        ld d,0
        ld a,c
        or a
        jr z,bln3
bln2:
        add hl,de
        dec a
        jr nz,bln2
bln3:
        push hl
        ld a,h
        rlca
        rlca
        rlca
        and 7
        if V9K == 0
        add a,BS4_BANK
        call map8
        else                    ; (jy2) BS4 is out of the V9990 edition, whose boss set loads nothing (msx/boss4.asm b4_load):
        ds 5                    ;   never run there; the bytes' place kept, for the code after it that maps 1-2 run
        endif
        pop hl
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        push hl
        push bc
        ld e,(ix+3)
        ld d,(ix+4)
        ld l,c
        ld h,0
        add hl,de
        ld a,l
        rla
        ld a,h
        rla
        ld b,a
        ld a,l
        and 127
        srl a
        ld h,a
        ld a,0
        rra
        ld l,a
        ld a,(ix+2)
        srl a
        or l
        ld l,a
        ld a,b
        call vram_ati
        pop bc
        pop hl
        ld c,VDP_DATA
        call outi_b
        ld hl,B4Q_PL
        inc (hl)
        ld a,(ix+6)
        cp (hl)
        jr nz,bln5
        ld (hl),0
        ld hl,B4Q_PC
        inc (hl)
bln5:
        or a
        ret

