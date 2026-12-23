; msx/v9k/v9rulp.inc (jy10; nf4, 2026-12-19: for round 5's bank too): the rules' page made, from the table that tools/v9k/rul4.py leaves
; at the end of the bank which this stands in (msx/v9k/v9gate4.asm, FAR36: msx/v9k/v9rul4.inc; msx/v9k/v9gate5.asm, FAR43:
; msx/v9k/v9rul5.inc). For each piece its bank (0: no more), its place at 8000h, its length in sixteens, its place in page 0; what its
; addresses' high bytes lose, their count, each one's distance from the one before (0: 255 on). Each is copied, then its addresses
; moved. Through page 1, 16 bytes a turn; page 0 on a segment of the renderer's (M4W1); the interrupts as they were
        push iy
        ld a,i
        ld a,0
        jp po,rul0
        inc a
rul0:   push af                 ; (IY+3) 1: the interrupts on
        push af                 ; (IY+1) the piece's high bytes' loss
        ld iy,0
        add iy,sp
        ld a,(sh_8)
        push af
        ld hl,(FAR_AT+1FFEh)
rul1:   ld a,(hl)
        inc hl
        or a
        jr z,rul9
        call map8
        call rul_w
        push de                 ; its place at 8000h
        call rul_w
        ld b,d
        ld c,e                  ; BC = its sixteens
        call rul_w
        set 6,d                 ; DE = its place through page 1
        ld a,(hl)
        inc hl
        ld (iy+1),a
        ex (sp),hl
        push de
        if J8B                  ; (oc8) no sixteens: the piece before stands, only addresses of it that lose another count (tools/v9k/rul4.py LINKED)
        ld a,b
        or c
        jr z,rul6
        endif
rul2:   push bc
        ld bc,16
        ld a,R4_RUL
        di
        call M4W1
        call rul_ei
        pop bc
        dec bc
        ld a,b
        or c
        jr nz,rul2
rul6:   pop bc                  ; (its place through page 1, less 1: the distances' start)
        dec bc
        pop hl
        call rul_w              ; DE = the addresses left
rul3:   ld a,d
        or e
        jr z,rul1
        ld a,(hl)
        inc hl
        or a
        jr nz,rul4
        dec bc
        inc b                   ; (+ 255)
        jr rul3
rul4:   add a,c
        ld c,a
        jr nc,rul5
        inc b
rul5:   di
        ld a,R4_RUL
        out (0FDh),a
        ld a,(bc)
        sub (iy+1)
        ld (bc),a
        ld a,R4_P1
        out (0FDh),a
        call rul_ei
        dec de
        jr rul3
rul9:   pop af
        call map8
        pop af
        pop af
        pop iy
        ret
rul_ei: ld a,(iy+3)
        or a
        ret z
        ei
        ret
rul_w:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ret
