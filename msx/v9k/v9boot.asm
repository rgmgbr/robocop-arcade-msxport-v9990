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
                                ; V9R_AT (msx/equ.inc): the renderer's code (msx/v9k/v9r.asm) and its jump table
V9R_LEN:   equ 1F00h            ; copied: 0100h-1FFFh
V9_MARK:   equ 3FF0h
VB_WRTVDP: equ 0047h            ; (the BIOS: B to register C, kept in its copies)
VB_FILVRM: equ 0056h            ; (the BIOS: BC bytes A from VRAM HL)
VB_TXTNAM: equ 0F3B3h           ; (the BIOS: SCREEN 0's name table)
VB_RG9SAV: equ 0FFE8h           ; (the BIOS's copy of R#9)            ; "V9" once the renderer is in page 0 (survives restart's clear of C000h-F37Fh)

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
        ld a,(VB_RG9SAV)        ; (K3g) 212 lines from here on, as release 1.0.0's game screen: the effects'
        or 080h                 ; line interrupts (msx/sound.asm, R#23 0 with r19_adj = -VIEW_Y) keep their
        ld b,a                  ; places in the frame; nothing after this boot writes the V9958's screen
        ld c,9                  ; (tests/test_v9quiet.py, tools/v9k/v9quiet.tcl)
        call VB_WRTVDP
        ld hl,(VB_TXTNAM)       ; the rows 212 lines add (24-26) blank
        ld de,24*40
        add hl,de
        ld bc,3*40
        ld a,' '
        call VB_FILVRM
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

v9b_isr:                        ; (isr_install, after x_isr_copy, interrupts off) the V9990's dispatcher into V9_DISP, then
        ld a,i                  ; v9_round (P/V = IFF2: their state given back). K3d: K3c's stubs at CECEh-CEFFh (the IM 2
        push af                 ; table's byte CEh) lay inside the stack's room, CE52h-CFCEh: a deep tick overwrote them and
        di                      ; the next interrupt crashed the machine (test 1, the shooting walk, 22.8 s). The table keeps
        ld hl,v9_vecst          ; IM2_VEC; the R800's routines (msx/isrfar.asm isr8_rom, isr8v_rom) jump here first when the
        ld de,V9_DISP           ; V9990's flags are set
        ld bc,v9_vecend-v9_vecst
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

; the dispatcher (copied to V9_DISP: CFD2h-CFE6h, which the R800's routine leaves free above the stack), entered from
; the R800's interrupt routines with AF pushed: the V9990's interrupt in the renderer with page 0 on its RAM. Its handler
; re-enables the interrupts once its flags are cleared, so the game's routine nests in it (its PCM keeps its lines).
v9_vecst:
        push bc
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
        if V9_DISP+v9_vecend-v9_vecst > 0D000h
        error "msx/v9k/v9boot.asm: the dispatcher passes CFFFh"
        endif

s_none: db "ROBOCOP V9990 EDITION",13,10,13,10
        db "NO V9990 (GFX9000) FOUND AT I/O 60H.",13,10
        db "THIS EDITION NEEDS AN MSX TURBO R",13,10
        db "WITH A V9990.",13,10,0
s_v9k:  db 13,10,13,10          ; (K3g) rows 0-1 blank: at 212 lines TEXT1's 10-bit name index wraps, rows 25-26
        if V9_TESTID            ; show indices 0-55 again. (K3r) The test ROM's number from V9_TESTID (msx/equ.inc), none
        db "ROBOCOP V9K TEST"   ; in a release (V9_TESTID 0)
        if V9_TESTID > 9
        db 030h+V9_TESTID/10
        endif
        db 030h+V9_TESTID-V9_TESTID/10*10,13,10,13,10
        else
        db "ROBOCOP V9K",13,10,13,10
        endif
        db "THE PICTURE IS ON THE V9990",13,10
        db "(GFX9000) OUTPUT.",13,10,13,10
        db "openMSX: set videosource + TAB",13,10,0
