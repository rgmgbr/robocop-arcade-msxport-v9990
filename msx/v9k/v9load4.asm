; msx/v9k/v9load4.asm (jy4, 2026-12-18; included by msx/v9k/v9map4.asm, FAR35, and by msx/v9k/v9map5.asm, FAR41, with V9R5 1: round
; 5's streams): map 4's loader. Its set's own data into
; RAM (the sprites' own cells and both layers' patterns, ZX0 streams, into the mapper's free segments: msx/v9k/v9ram4.inc)
; and the sprites' cells into their places in the V9990's two halves behind the texts (the store: 2,922 cells, 16 a row).
; About a second and a half of work, done in the frames of the text between the rounds (msx/rtext.asm, FAR34's fl_step): it is
; a thread of its own (its stack in page 0) that gives the CPU back when the frame changes (ldy), and goes on at the
; next one's ld_go. Where there is no text (the 4 key's start, a continue), one ld_go with the interrupts off runs it to
; its end. It runs from page 0's RAM, the renderer's segment (V9_SEG: the keys' table's room, 2000h-2BDFh, which a round's
; start clears), page 1 the window to the other segments; the interrupts go on but for each copy through the window.

r4_ldi:
r4_ldo: org R4_LD
ld_go:  push ix                 ; a turn: until the frame changes or the end; NZ: it has ended (ld_done)
        push iy
        ld a,(sh_8)
        push af
        ld a,(vbl_count)
        ld (ldy_v+1),a
        ld (ld_sp0),sp
        ld sp,(ld_sp1)
        ld a,(ld_bk)
        call map8
        pop hl
        pop de
        pop bc
        pop af
        ret
ldy:    push af                 ; the turn's end when the frame has changed (every register kept)
        ld a,(vbl_count)
ldy_v:  cp 0
        jr nz,ldy1
        pop af
        ret
ldy1:   push bc
        push de
        push hl
        ld a,(sh_8)
        ld (ld_bk),a
        ld (ld_sp1),sp
        ld sp,(ld_sp0)
        pop af
        call map8
        pop iy
        pop ix
        ld a,(ld_done)
        or a
        ret
ld_key:                         ; r0_stkey's, in a text's frames: FAR34's fl_key asks for a key's cell: a turn, then past
        pop hl                  ; fl_key with NC (no more this frame): its return and its key dropped
        pop hl
        call ld_go
        or a
        ret

ld_main:                        ; --- the thread: the streams into their segments
        ld a,(ld_ei)            ; (the interrupts' state at the start: EI or NOP)
        ld (ldc_ei),a
        ld hl,ld_zt
        ld b,LD_ZN
        if V9R5 | V9R7          ; (nf2) round 5's lie over the ends of the effects' banks too (msx/v9k/v9tail.asm)
        ld (ldt_ei),a
        call ldt_tab
        else
        ld (ldz_ei),a
        call ldm1
        endif
        ld hl,0                 ; --- the store's rows
lds1:   push hl
        if V9R5
        ld a,V5_HEAD+P4_STK_B
        else
        if V9R7
        ld a,V7_HEAD+P4_STK_B
        else
        ld a,V9H4_BANK+P4_STK_B ; the row's keys' cells
        endif
        endif
        call map8
        add hl,hl
        set 7,h
        ld de,ld_kw
        ld bc,32
        ldir
        ld hl,ld_kw
        ld c,b
lds2:   ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        push bc
        call ldc
        call ldy
        pop bc
        pop hl
        inc c
        bit 4,c
        jr z,lds2
        pop hl                  ; its place: the key / 16: A lines 448 on (its first 68 rows), A 1792 on (15), B 288 on
        push hl
        ld b,4
lds3:   srl h
        rr l
        djnz lds3
        ld a,l
        ld h,0                  ; H = A18 (4: layer B's half)
        cp 68
        jr nc,lds4
        add a,28
        jr lds6
lds4:   cp 83
        jr nc,lds5
        add a,44
        jr lds6
lds5:   sub 65
        ld h,4
lds6:   ld l,a                  ; line x 128 = the row x 2048
        rlca
        rlca
        rlca
        ld d,a
        and 7
        or h
        ld h,a
        ld a,d
        and 0F8h
        ld d,a
        ld e,0
        ld a,h
        di
        call X31_wadr_i
        ld a,(ld_ei)
        or a
        jr z,lds7
        ei
lds7:   ld hl,R4_LDR
        ld bc,V9_VRAM
        ld e,8
lds8:   otir
        dec e
        jr nz,lds8
        call ldy
        pop hl
        ld de,16
        add hl,de
        if V9R5                 ; (nf2) past the eight rows of layer B's rows 18-25 (the windows'; round 5's scenes lie in their keys' place)
        ld a,l
        cp P4_KB2&255
        jr nz,lds9
        ld a,h
        cp P4_KB2/256
        jr nz,lds9
        ld hl,P4_KB1
lds9:
        if P4_KB2_N | (P4_KB2 & 15) | (P4_KB1 & 15)
        error "msx/v9k/v9load4.asm: the store's empty rows"
        endif
        endif
        if V9R7                 ; (om2b) past the 23 rows between layer A's first 68 and layer B's (the boss's patterns and his place's; round
        ld a,l                  ; 7's scenes lie in their keys' place)
        cp P4_KA2&255
        jr nz,lds9
        ld a,h
        cp P4_KA2/256
        jr nz,lds9
        ld hl,P4_KB1
lds9:
        if P4_KA2_N | P4_KB2_N | (P4_KA2 & 15) | (P4_KB1 & 15)
        error "msx/v9k/v9load4.asm: the store's empty rows"
        endif
        endif
        ld de,P4_NKEY
        or a
        sbc hl,de
        add hl,de
        jp c,lds1
        if V9R5 | V9R7
        else
        ld hl,ld_zt+4*LD_ZN     ; --- the arena's streams (its patterns wait in their segments: step jy7)
        ld b,LD_ZA
        call ldm1
        endif
        ld a,1                  ; the end: every later turn comes back at once
        ld (ld_done),a
ldm9:   call ldm9a
        jr ldm9
ldm9a:  push af
        jp ldy1
        if V9R5 | V9R7
LDT_P1: equ R4_P1
LDT_WIN: equ R4_WIN
LDT_CUT: equ 0
        include "v9tail.asm"
        else
ldm1:   push bc                 ; B streams from ld_zt's entry HL on
        ld a,(hl)
        inc hl
        ld (ldz_s+1),a
        ld a,(hl)
        inc hl
        call map8
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        ld de,R4_WIN
        call ldz
        pop hl
        pop bc
        djnz ldm1
        ret

ldz:                            ; a ZX0 stream (tools/zx0.py: version 2, forward) from HL to DE (the window)
        ld bc,0FFFFh
        push bc
        inc bc
        ld a,80h
ldz1:   call ldz_e              ; literals
        call ldz_c
        add a,a
        jr c,ldz3
        call ldz_e              ; from the last offset
ldz2:   ex (sp),hl
        push hl
        add hl,de
        call ldz_c
        pop hl
        ex (sp),hl
        add a,a
        jr nc,ldz1
ldz3:   pop bc                  ; from a new one
        ld c,0FEh
        call ldz_l
        inc c
        ret z
        ld b,c
        ld c,(hl)
        inc hl
        rr b
        rr c
        push bc
        ld bc,1
        call nc,ldz_b
        inc bc
        jr ldz2
ldz_e:  inc c                   ; Elias gamma, interlaced
ldz_l:  add a,a
        jr nz,ldz_k
        ld a,(hl)
        inc hl
        rla
ldz_k:  ret c
ldz_b:  add a,a
        rl c
        rl b
        jr ldz_l
ldz_c:  push af                 ; LDIR with the stream's segment in page 1
        di
ldz_s:  ld a,0
        out (0FDh),a
        ldir
        ld a,R4_P1
        out (0FDh),a
ldz_ei: nop
        pop af
        jp ldy
        endif

ldc:                            ; DE = a key's cell (id x 4 + flips: bit 1 x, bit 0 y), C = its place in the row: its 16
        ld a,d                  ; lines into the row's
        cp 0FFh                 ; (an empty place)
        ret z
        ld a,c
        add a,a
        add a,a
        add a,a
        ld (ldc_d+1),a
        ld a,e
        ld (ldc_f),a
        ld a,d
        cp 40h
        jr nc,ldc3
        rrca                    ; a cell of maps 1's and 2's blobs: cblob's id / 512, its bank (id / 64) mod 8
        rrca
        rrca
        and 0Fh
        ld c,a
        ld b,0
        ld hl,cblob
        add hl,bc
        ld a,d
        and 7
        add a,(hl)
        call map8
        ld a,e                  ; (id mod 64) x 128
        rrca
        rrca
        and 3Fh
        ld h,a
        ld l,0
        srl h
        rr l
        set 7,h
        jr ldc5
ldc3:   sub 40h                 ; an own one: its segment by 127s, copied here first
        ld h,a
        ld l,e
        srl h
        rr l
        srl h
        rr l
        ld de,127
        ld bc,ld_segs
ldc4:   or a
        sbc hl,de
        jr c,ldc4a
        inc bc
        jr ldc4
ldc4a:  add hl,de
        ld h,l
        ld l,0
        srl h
        rr l
        ld de,R4_WIN
        add hl,de
        ld a,(bc)
        ld de,ld_cell
        ld bc,128
        di
        call M4W1
ldc_ei: nop
        ld hl,ld_cell
ldc5:
ldc_d:  ld de,R4_LDR            ; (its low byte above)
        ld a,(ldc_f)
        ld bc,120
        rrca
        jr nc,ldc6
        ld d,R4_LDR/256+7       ; flip y: from the last line up
        set 7,e
        ld bc,-136
ldc6:   ld (ldc_st+1),bc
        ld (ldc_sx+1),bc
        rrca
        jr c,ldc8
        ld a,16
ldc7:   ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ex de,hl
ldc_st: ld bc,0
        add hl,bc
        ex de,hl
        dec a
        jr nz,ldc7
        ret
ldc8:   ld bc,7                 ; flip x: each line from its last byte, the nibbles swapped
        add hl,bc
        ld a,16
ldc9:   ld (ldc_n),a
        ld b,NSWAP/256
        ld c,(hl)
        dec hl
        ld a,(bc)
        ld (de),a
        inc de
        ld c,(hl)
        dec hl
        ld a,(bc)
        ld (de),a
        inc de
        ld c,(hl)
        dec hl
        ld a,(bc)
        ld (de),a
        inc de
        ld c,(hl)
        dec hl
        ld a,(bc)
        ld (de),a
        inc de
        ld c,(hl)
        dec hl
        ld a,(bc)
        ld (de),a
        inc de
        ld c,(hl)
        dec hl
        ld a,(bc)
        ld (de),a
        inc de
        ld c,(hl)
        dec hl
        ld a,(bc)
        ld (de),a
        inc de
        ld c,(hl)
        dec hl
        ld a,(bc)
        ld (de),a
        inc de
        ld bc,16
        add hl,bc
        ex de,hl
ldc_sx: ld bc,0
        add hl,bc
        ex de,hl
        ld a,(ldc_n)
        dec a
        jr nz,ldc9
        ret

        if V9R5
        include "T5_ld_zt.inc"  ; (nf2) round 5's: ld_zt, LD_ZN, ld_segs (tools/v9k/nf2/mkv9p5.py)
        else
        if V9R7
        include "T7_ld_zt.inc"  ; (om2b) round 7's (tools/v9k/om2/mkv9p7.py)
        else
ld_zt:  db R4_CSEG0, V4_CEL0_B  ; the streams: segment, bank, address
        dw V4_CEL0_A
        db R4_CSEG1, V4_CEL1_B
        dw V4_CEL1_A
        db R4_CSEG2, V4_CEL2_B
        dw V4_CEL2_A
        db R4_CSEG3, V4_CEL3_B
        dw V4_CEL3_A
        db R4_CSEG4, V4_CEL4_B
        dw V4_CEL4_A
        db R4_FSEG0, V4_FRO0_B
        dw V4_FRO0_A
        db R4_FSEG1, V4_FRO1_B
        dw V4_FRO1_A
        db R4_BSEG, V4_BAC0_B
        dw V4_BAC0_A
LD_ZN:  equ 8
        db R4_ASEG0, V4_ARA0_B
        dw V4_ARA0_A
        db R4_ASEG1, V4_ARA1_B
        dw V4_ARA1_A
        db R4_ASEG2, V4_ARB0_B
        dw V4_ARB0_A
LD_ZA:  equ 3
ld_segs: db R4_CSEG0, R4_CSEG1, R4_CSEG2, R4_CSEG3, R4_CSEG4
        endif
        endif
ld_done: db 0
ld_ei:  db 0                    ; EI's code when the thread runs with the interrupts on, else NOP's
ld_sp0: dw 0
ld_sp1: dw R4_LDS-10
ld_bk:  db 0
ldc_f:  db 0
ldc_n:  db 0
ld_cend:
ld_kw:  equ ld_cend             ; 32: the row's keys' cells
ld_cell: equ ld_cend+32         ; 128: an own cell
ld_free: equ ld_cend+160
        if ld_free+60h > R4_LDS
        error "msx/v9k/v9load4.asm: the loader's stack has no room"
        endif
ld_e:   org r4_ldo+(ld_e-R4_LD)
r4_lde:
