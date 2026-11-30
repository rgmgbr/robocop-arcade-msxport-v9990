; msx/v9k/v9boot.asm (the far bank FAR30, mapped at A000h): the V9990 edition's start (K3c, the test ROM).
;
; - v9b_boot (msx/cold_far.asm x_vdp_tb, every restart, interrupts off): the V9990's interrupts off; at power-on (no
;   mark in page 0's RAM) the V9990 looked for at 60h-6Fh (R#27 written and read back, msx/v9k/v9test.asm v9_probe):
;   without one the V9958 says so and the machine stops; with one the V9958 says that the picture is on the V9990's
;   output (with the test ID) for two seconds. Then the renderer (FAR31, msx/v9k/v9r.asm, assembled at 0100h) is
;   copied into page 0's RAM (the RAM slot, mapper segment V9_SEG), where it runs with page 0 switched to it, and
;   v9_init sets the V9990 up (P1, the palettes, map 1's patterns, the display off).
; - v9b_isr (msx/gameinit_far.asm isr_install, every round, interrupts off): the IM 2 entry stub at V9_VEC x 257
;   (the table holds V9_VEC: the V9990's interrupts first, the game's routine at ISR_RAM otherwise) and the picture
;   stub at V9_PICSTUB (msx/frame.asm picture ends there: the V9990's picture, then show_set), both in page 3, then
;   v9_round (the renderer's state, the first picture, the V9990's interrupts on).
; Page 0 shows the RAM only inside the stubs and these calls; the BIOS is back in page 0 everywhere else.

        include "main_labels.inc"

        org FAR_AT
        jp v9b_boot             ; FAR_AT+0
        jp v9b_isr              ; FAR_AT+3

V9_SEG:    equ 8                ; page 0's RAM segment (the turbo R's mapper has 16 at least)
V9R_AT:    equ 0100h            ; the renderer's code (msx/v9k/v9r.asm) and its jump table
V9R_LEN:   equ 1F00h            ; copied: 0100h-1FFFh
V9_MARK:   equ 3FF0h            ; "V9" once the renderer is in page 0 (survives restart's clear of C000h-F37Fh)

v9b_ram0:                       ; page 0 to the RAM's slot (3-x, the subslot page 3's) on segment V9_SEG: A = A8h's
        ld a,V9_SEG             ; value before
        out (0FCh),a
        ld a,(0FFFFh)           ; (slot 3's subslot register, read inverted: page 3 is in slot 3)
        cpl
        ld b,a
        and 0C0h
        rlca
        rlca
        ld c,a
        ld a,b
        and 0FCh
        or c
        ld (0FFFFh),a
        in a,(0A8h)
        ld b,a
        or 3
        out (0A8h),a
        ld a,b
        ret

v9b_boot:                       ; (page 0's RAM only with the interrupts off: IM 1 would take 0038h from it)
        di
        ld a,9                  ; the V9990's interrupts off, its flags cleared (a restart while they ran)
        out (064h),a
        xor a
        out (063h),a
        ld a,7
        out (066h),a
        call v9b_ram0
        push af
        ld hl,(V9_MARK)
        ld de,'V'+256*'9'
        or a
        sbc hl,de
        jr nz,vb_first
        call V9R_AT+12          ; v9_stop: its state for a new round
        pop af
        out (0A8h),a
        ret
vb_first:
        pop af
        out (0A8h),a            ; (the BIOS back in page 0)
        ld a,27                 ; v9_probe
        out (064h),a
        ld a,05h
        out (063h),a
        ld a,27
        out (064h),a
        in a,(063h)
        and 0Fh
        cp 05h
        jr z,vb_found
        call INITXT
        ld hl,s_none
        call vb_str
vb_halt:
        di
        halt
        jr vb_halt
vb_found:
        call INITXT
        ld hl,s_v9k
        call vb_str
        ld b,120                ; about two seconds (the V9990's frames: P#5 VR rises once a frame)
vb_w1:  ld de,0
vb_w2:  in a,(065h)
        and 040h
        jr nz,vb_w3
        dec de
        ld a,d
        or e
        jr nz,vb_w2
vb_w3:  ld de,0
vb_w4:  in a,(065h)
        and 040h
        jr z,vb_w5
        dec de
        ld a,d
        or e
        jr nz,vb_w4
vb_w5:  djnz vb_w1
        di                      ; (the BIOS's calls may have turned them on)
        ld a,(sh_8)             ; the renderer: FAR31's bank at 8000h, copied into page 0's RAM
        push af
        ld a,FAR31_BANK
        call map8
        call v9b_ram0
        push af
        ld hl,08000h
        ld de,V9R_AT
        ld bc,V9R_LEN
        ldir
        ld hl,'V'+256*'9'
        ld (V9_MARK),hl
        call V9R_AT             ; v9_init
        pop af
        out (0A8h),a
        pop af
        jp map8

vb_str: ld a,(hl)
        or a
        ret z
        call CHPUT
        inc hl
        jr vb_str

v9b_isr:                        ; (isr_install, before its DI) the stubs into page 3, then v9_round, interrupts off
        ld a,i                  ; (P/V = IFF2: their state given back)
        push af
        di
        ld hl,v9_vecst
        ld de,V9_VEC*257
        ld bc,v9_vecend-v9_vecst
        ldir
        ld hl,v9_picst
        ld de,V9_PICSTUB
        ld bc,v9_picend-v9_picst
        ldir
        call v9b_ram0
        push af
        call V9R_AT+9           ; v9_round
        pop af
        out (0A8h),a
        pop af
        ret po
        ei
        ret

; the stubs (copied: relative jumps only)
v9_vecst:                       ; at V9_VEC x 257, every IM 2 interrupt: the V9990's (P#6 VI or HI) in the renderer
        push af                 ; with page 0 on its RAM; the game's routine (ISR_RAM) otherwise. The V9990's
        in a,(066h)             ; handler re-enables the interrupts once its flags are cleared, so the game's
        and 3                   ; routine nests in it (its PCM and the V9958's split keep their lines)
        jr nz,vv1
        pop af
        jp ISR_RAM
vv1:    push bc
        push de
        push hl
        in a,(0A8h)
        push af
        or 3
        out (0A8h),a
        call V9R_AT+6           ; v9_irq
        pop af
        out (0A8h),a
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
v9_vecend:
v9_picst:                       ; at V9_PICSTUB: msx/frame.asm picture's end
        in a,(0A8h)
        push af
        or 3
        out (0A8h),a
        call V9R_AT+3           ; v9_pic
        pop af
        out (0A8h),a
        jp show_set
v9_picend:
        if (V9_VEC*257+v9_vecend-v9_vecst > V9_PICSTUB) | (V9_PICSTUB+v9_picend-v9_picst > 0CF00h)
        error "msx/v9k/v9boot.asm: the stubs overlap or reach past CF00h (the stack's room)"
        endif

s_none: db "ROBOCOP V9990 EDITION",13,10,13,10
        db "NO V9990 (GFX9000) FOUND AT I/O 60H.",13,10
        db "THIS EDITION NEEDS AN MSX TURBO R",13,10
        db "WITH A V9990.",13,10,0
s_v9k:  db "ROBOCOP V9990 EDITION - V9K TEST1",13,10,13,10
        db "THE PICTURE IS ON THE V9990",13,10
        db "(GFX9000) OUTPUT.",13,10,0
