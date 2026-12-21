; msx/v9k/v9vanr.asm (HV1, 2026-12-20; FAR33, included by msx/v9k/v9draw.asm in its free room): map 2's arena made before the van's
; fight (msx/v9k/v9van.asm vs1, vs2), its copies within the V9990's memory by the CPU. They read a byte and wrote one in turn
; on P#0; map 1 and the front never do that, nor any part of the game that a real machine has shown, and the manual does not
; say what a write does to the byte that the chip has read ahead. So each run is read whole into RAM, then written, each with
; its own address set whole (docs/HW_V9990.md rule 10). RAM: SATBUF and COLQ's room, both free there (v9_ready 0, no column
; owed: vs0). msx/far8.asm vd_row does the same for the van's door.
VTN_AT:    equ COLQ+1           ; the re-index run's place in RAM (COLQ itself stays 0: no column)
VTN_BUF:   equ COLQ+128         ; 128 bytes, to a page's end
vs1r:                           ; A:DE = a row of layer B's names: its 64 with + 1024, 32 rows on
        call vv_radr
        push de
        ld hl,SATBUF
        ld bc,128*256+V9_VRAM
        inir
        pop de
        ld a,d
        xor 10h                 ; + 32 rows
        ld d,a
        ld a,7
        call r0_wadr
        ld hl,SATBUF
        ld b,64
vs1s:   ld a,(hl)               ; a name: its low byte as it is, its high byte + 4 (+ 1024)
        out (V9_VRAM),a
        inc l
        ld a,(hl)
        add a,4
        out (V9_VRAM),a
        inc l
        djnz vs1s
        ret
vs2c:   ld hl,vtn_rom           ; vs2's RAM parts: vtn, then msx/v9k/v9van.asm's own
        ld de,VTN_AT
        ld bc,vtn_end-VTN_AT
        ldir
        jp vv_ram
vtn_rom:
        org VTN_AT              ; (run there: the R800 reads the cartridge slowly)
vtn:    di                      ; DE = a row of patterns (row x 1 KiB) in layer B's half: re-indexed by SATBUF's table, + 8000h
        ld a,3                  ; the read address 4:DE
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        ld a,4
        out (V9_REG),a
        ei
        ld hl,VTN_BUF
        ld bc,128*256+V9_VRAM
        inir
        push de
        ld a,d
        add a,80h
        ld d,a
        ld a,4
        call r0_wadr
        ld de,VTN_BUF
        ld hl,SATBUF
vtn1:   ld a,(de)
        ld l,a
        ld a,(hl)
        out (V9_VRAM),a
        inc e
        jr nz,vtn1
        pop de
        ld a,e
        xor 128
        ld e,a
        jr nz,vtn
        inc d
        ld a,d
        and 3
        jr nz,vtn
        ret
vtn_end:
        org vtn_rom+vtn_end-VTN_AT
        if (vtn_end > VTN_BUF) | (VTN_BUF+128 > HUDG) | ((VTN_BUF & 255) != 128) | (SATBUF & 255)
        error "msx/v9k/v9vanr.asm: vtn or its 128 bytes off COLQ's room"
        endif
