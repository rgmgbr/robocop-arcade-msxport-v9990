; msx/probe5/p5.asm: ROBOCOP V9990 PROBE 5 (PR5, 2026-12-07; build/archive/pr5/BRIEF_pr5.md and its addenda 1-4), the OPL4
; probe: the OPL4's sound tests only, on any MSX2, MSX2+ or turbo R, with or without a V9990. `make probe5` builds the
; game's ROM with LAB 55: every bank where test ROM 36 has it, this far bank (FAR33) and its second (P5X_BANK) in free
; banks past the blobs (tools/mkrom.py --farx), so that the OPL4's streams keep their pages. msx/game.asm init jumps here
; after rom_guard; this loader calls cpu_detect first (on a turbo R the R800, as test ROM 36's); none of the game's own
; set-up runs (no V9990 boot, no front, no play). It then zeroes the game's RAM (the sound's state, as restart's rs_clr), keeps the BIOS's font and version
; byte, puts page 0 on the RAM of page 3's slot (EXPTBL, FFFFh) and copies the program there (msx/probe5/p5_main.asm,
; p5_tb.asm, p5_opl.asm, p5_txt.asm, assembled for P5J = 0100h). The program needs the BIOS no more: it calls the game's
; own sound code and data (msx/sound.asm, msx/isr.asm snd_isr and pcm_vbl_go, msx/opl4/*.asm, the phrases, the streams)
; from page 0, whatever bank is at 8000h or A000h, and its RAM is page 0's too (msx/equ.inc P5H, P5_RAM).
        include "main_labels.inc"
        org FAR_AT
j_p5go:  jp p5_load
        if j_p5go-p5go
        error "msx/probe5/p5.asm: j_p5go is not msx/equ.inc's p5go"
        endif

P5_LA8:  equ 0C3F0h            ; (the loader's, in MAPRAM: no play runs here) A8h as the BIOS left it
P5_LSS:  equ 0C3F1h            ; FFFFh's secondary slots then (P5_LEX: page 3's slot expanded)
P5_LEX:  equ 0C3F2h
P5_LVR:  equ 0C3F3h            ; the BIOS's version byte (MSXVER)
P5_LFT:  equ 0C400h            ; the BIOS's font (1,024 bytes) till page 0 holds the program

p5_load:
        di                      ; (init's: interrupts off, IM 1, page 0 the BIOS, banks 0-3 at 4000h-BFFFh, this at A000h)
        call cpu_detect         ; (init's next call in the game: a turbo R's R800, its code in page 1's RAM)
        ld a,(cpu_r8)           ; (kept through the clear)
        ex af,af'
        ld hl,0C000h            ; the game's RAM zeroed, as restart's rs_clr: the sound's state (nothing on the stack yet)
        ld de,0C001h
        ld bc,0F37Fh-0C000h
        ld (hl),0
        ldir
        ld sp,STK_TOP
        ex af,af'
        ld (cpu_r8),a
        ld a,2                  ; the banks' shadows as init left them: 2 at 8000h, this bank at A000h
        ld (sh_8),a
        ld a,FAR33_BANK
        ld (sh_a),a
        ld hl,(0004h)           ; the BIOS's font (CGTABL): characters 0-127
        ld de,P5_LFT
        ld bc,1024
        ldir
        ld a,(MSXVER)
        ld (P5_LVR),a
        in a,(0A8h)             ; page 0 on the RAM of page 3's slot: its primary slot from A8h, its secondary from FFFFh
        ld (P5_LA8),a           ; when that slot is expanded (EXPTBL)
        rlca
        rlca
        and 3
        ld e,a
        ld hl,EXPTBL
        add a,l
        ld l,a
        ld a,(hl)
        and 080h
        ld (P5_LEX),a
        jr z,q5ld1
        ld a,(0FFFFh)           ; (read: the complement)
        cpl
        ld (P5_LSS),a
        ld d,a
        rlca
        rlca
        and 3
        ld l,a
        ld a,d
        and 0FCh
        or l
        ld (0FFFFh),a
q5ld1:  ld a,(P5_LA8)
        and 0FCh
        or e
        out (0A8h),a
        ld hl,0                 ; RAM there: 55h and AAh at 0000h and 3FFFh read back
        call q5lrt
        jr nz,q5ldx
        ld hl,03FFFh
        call q5lrt
        jr nz,q5ldx
        ld hl,p5_iend-P5J       ; the program: this bank's bytes after the loader, then P5X_BANK's from 8000h
        ld de,0C000h-p5_img
        or a
        sbc hl,de
        jr c,q5ld2
        jr z,q5ld2
        push hl
        ld hl,p5_img
        ld de,P5J
        ld bc,0C000h-p5_img
        ldir
        ld a,P5X_BANK           ; (never a 3Fh bank: the SCC stays off)
        ld (BANK_8000),a
        pop bc
        ld hl,08000h
        ldir
        ld a,2
        ld (BANK_8000),a
        jr q5ld3
q5ld2:  ld hl,p5_img
        ld de,P5J
        ld bc,p5_iend-P5J
        ldir
q5ld3:  ld hl,P5_LFT            ; the font
        ld de,P5_FNT
        ld bc,1024
        ldir
        ld a,(P5_LVR)
        ld (P5_VER),a
        jp P5J_GO
q5lrt:  ld (hl),055h            ; Z: RAM at HL
        ld a,(hl)
        cp 055h
        ret nz
        ld (hl),0AAh
        ld a,(hl)
        cp 0AAh
        ret
q5ldx:  ld a,(P5_LEX)           ; no RAM there: the BIOS back in page 0, a message (INITXT and CHPUT: init made their
        or a                    ; hooks RET) and a stop
        jr z,q5ldy
        ld a,(P5_LSS)
        ld (0FFFFh),a
q5ldy:  ld a,(P5_LA8)
        out (0A8h),a
        call INITXT
        ld hl,s_lram
q5ldm:  ld a,(hl)
        or a
        jr z,q5ldh
        call CHPUT
        inc hl
        jr q5ldm
q5ldh:  di
        halt
        jr q5ldh
s_lram: db "ROBOCOP V9990 PROBE 5: no RAM in page 0 of page 3's slot. Please report this machine.",0

p5_img:                         ; the program's bytes, assembled for page 0's RAM
        org P5J
        include "p5_main.asm"
        include "p5_tb.asm"
        include "p5_opl.asm"
        include "p5_txt.asm"
p5_iend:
        if p5_iend > P5_RAM
        error "msx/probe5/p5.asm: the program reaches P5_RAM"
        endif
