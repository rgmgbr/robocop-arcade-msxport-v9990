; msx/v9k/v9front.asm (assembled at FV_AT and run from RAM: msx/v9k/v9boot.asm copies it there at every restart; (oc0) its bytes lie in
; FAR15, at FV_ROM: an include of msx/far15.asm; in the lab build 55 in the far bank FAR32, msx/v9k/v9front55.asm): the front on the
; V9990 (K10a, 2026-12-01).
;
; Release 1.0.0's front (msx/far3.asm and msx/far15.asm: the title, the attract's BEST PLAYERS, PRIME DIRECTIVES, the
; film and COMMAND.COM, the story after the start, the name entry) draws the V9938's SCREEN 5 pages through its ports.
; In this edition each of those port accesses calls this layer (msx/v9k/fvmac.inc), which keeps the V9938's protocol and
; gives the same picture on the V9990 in P1 (TM3G: the display's mode from power-on to power-off, R#6 05h, no B mode):
; - the VRAM (TM3G): pages 0-1 (the V9938's addresses 00000h-0FFFFh) are layer A's pattern lines 0-511 and pages 2-3
;   (10000h-1FFFFh) layer B's (40000h-4FFFFh), 128 bytes a line, two pixels a byte, the left one in the high nibble: the
;   VRAM B1's interleave took before. The commands' lines 512-1023 are layer B's 0-511 (x + 512: in P1 a command's X bit
;   9 picks the layer and bit 8 is not used, in openMSX's command engine and the FPGA clones' alike); a line from 1024
;   (none of the V9938's: msx/far3.asm's work lines in the sprite cache) is layer A's own;
; - the commands (R#32-R#46): HMMV and LMMV as LMMV, HMMM, LMMM and YMMM as LMMM, their logical operations as the V9990's
;   truth tables (TIMP's transparency its TP), an NX of 0 256 dots, an NY of 0 1,024 lines (pages 0-1, then 2-3); every
;   command with its 21 registers; HMMC left out (no P#2 access: TM3G; the front sends none);
; - the page shown (R#2) as views of the name tables (msx/v9k/v9boot.asm vf_p1), each a bitmap of its patterns: layer A's
;   rows 0-26 pages 0 (columns 0-31) and 1 (32-63), its rows 27-53 blank; layer B's rows 31-57 blank (columns 0-31) and
;   page 2 (32-63); every scroll Y under 256. Page 3 is never shown (it would show page 2). R#23 (always 0 in the front,
;   msx/far3.asm fr_regs) is added to layer A's scroll Y;
; - the palette (R#16, port 9Ah): entries 0-15 (both layers' bank 0), the V9938's 3 bits a colour as the V9990's 5 (fv_lv:
;   the levels nearest openMSX's V9938 output, 255 x n / 7 against 8 x v + v / 4); pixel 0 shows the backdrop, entry 0
;   (R#15 0: the front's R#7 is always 0), as B1's pixel 0 did; sprites off (R#8's SPD);
; - the display (R#1's BL): R#8's DISP; the status S#2: P#5 (the same bits: TR 7, VR 6, HR 5, CE 0). No VRAM read
;   (TM3G: msx/far3.asm's merges and saved rows are LMMM copies).
; The V9958 keeps the boot's message (TEXT1): only its interrupts' registers are written (R#0's IE1, R#19).
; The front's clock is the V9990's frame: fisr_rom (msx/far3.asm) calls fv_vbl at its frame interrupt (vbl_count, the
; page FR_R2, the queued palette FR_PQ*), so the front's pictures change in the V9990's blank as they did in the
; V9938's; the V9958's frame keeps the sound (the music, the effects' PCM and its line interrupts).
; The datasheet's rules (docs/V9990_PLAN.md, K0): every register run whole with the interrupts off, the full VRAM
; address at each change, R#14 before each palette run; fv_dis keeps the caller's interrupt state.

V9P_VRAM:  equ 060h
V9P_PAL:   equ 061h
V9P_CMD:   equ 062h
V9P_REG:   equ 063h
V9P_SEL:   equ 064h
V9P_STAT:  equ 065h
V9P_INT:   equ 066h

        org FV_AT
        jp fv_ctrl              ; +0: OUT (99h),A
        jp fv_data              ; +3: OUT (98h),A
        jp fv_pal               ; +6: OUT (9Ah),A
        jp fv_stat              ; +9: IN A,(99h) (S#2)
        jp fv_otird             ; +12: OTIR to 98h (HL, B)
        jp fv_rt                ; +15: (TM3G) INIR from 98h: none (the front reads no VRAM)
        jp fv_otirp             ; +18: OTIR to 9Ah (HL, B)
        jp fv_busy              ; +21: vdp_busy (A bit 0: a command running)
        jp fv_wait              ; +24: vdp_wait
        jp fv_cmd               ; +27: vdp_cmd (HL -> R#32-R#46)
        jp fv_wrreg             ; +30: wrreg (B the value, C the register)
        jp fv_vram_at           ; +33: vram_at, vram_ati (A = A16-A14, HL = A13-A0: the write address)
        jp fv_init              ; +36: the layer's state (the front's start; msx/v9k/v9boot.asm v9b_fblk: P1's set-up)
        jp fv_vion              ; +39: its frame interrupt on (msx/far3.asm fr_isr, IM 2 installed)
        jp fv_vbl               ; +42: (fisr_rom, interrupts off) the V9990's frame: vbl_count, the page, the palette
        jp fv_ent               ; +45: (TM2D: msx/far3.asm fisr_rom) entry A = E, D (the V9938's bytes; E's bit 7 ignored)

; --- port 99h: the V9938's two bytes (a register write, or a VRAM address)
fv_ctrl:
        push af
        push hl
        ld hl,fv_half
        dec (hl)
        jr z,fvc2
        ld (hl),1               ; the first byte, kept
        ld (fv_b1),a
        pop hl
        pop af
        ret
fvc2:   push bc
        push de
        bit 7,a
        jr z,fvc_ad
        and 03Fh                ; R#n = the first byte
        ld c,a
        ld a,(fv_b1)
        call fv_reg
        jr fvc_x
fvc_ad: ld b,a                  ; an address: A16-A14 R#14's, A13-A8 this byte's, A7-A0 the first; bit 6 a write
        ld a,(fv_r14)
        rrca
        rrca
        ld c,a                  ; (bits 7-6 A15-A14, bit 0 A16)
        and 0C0h
        ld h,a
        ld a,b
        and 03Fh
        or h
        ld h,a
        ld a,c
        and 1
        ld c,a
        ld a,(fv_b1)
        ld l,a
        ld a,b
        and 040h
        ld a,3                  ; R#3-R#5: the read address
        jr z,fva1
        xor a                   ; R#0-R#2: the write address
fva1:   call fv_adr
fvc_x:  pop de
        pop bc
        pop hl
        pop af
        ret
fv_adr:                         ; A = R#0 or R#3; C:H:L the V9938's address (A16, A15-A8, A7-A0): (TM3G) A16 1
        sla c                   ; (pages 2-3) layer B's 40000h
        sla c
        call fv_dis
        out (V9P_SEL),a
        ld a,l
        out (V9P_REG),a
        ld a,h
        out (V9P_REG),a
        ld a,c
        out (V9P_REG),a
        jp fv_ena

fv_vram_at:                     ; A = A16-A14, HL = A13-A0: the write address (vram_at's; AF, BC, HL kept)
        push af
        push bc
        push hl
        rrca
        rrca
        ld c,a
        and 0C0h
        ld b,a
        ld a,h
        and 03Fh
        or b
        ld h,a
        ld a,c
        and 1
        ld c,a
        xor a
        call fv_adr
        pop hl
        pop bc
        pop af
        ret

; --- a register (C) and its value (A); BC, DE, HL free (the callers keep them)
fv_reg:
        ld b,a
        ld a,c
        sub 32
        jp nc,fvr_c
        ld a,c
        or a
        jr z,fvr0
        dec a
        jr z,fvr1
        dec a
        jr z,fvr2
        cp 7-2
        jr z,fvr7
        cp 14-2
        jr z,fvr14
        cp 15-2
        jr z,fvr15
        cp 16-2
        jr z,fvr16
        cp 19-2
        jr z,fvr19
        cp 23-2
        ret nz                  ; (R#8, R#9, R#17, R#18, R#25-R#27: nothing on the V9990; the V9958 keeps its own)
        ld a,b                  ; R#23: the vertical scroll
        ld (fv_r23),a
        jr fv_scr
fvr2:   ld a,b                  ; R#2: the page
        ld (fv_r2),a
fv_scr: call fv_dis
        call fv_scrq
        jp fv_ena
fvr0:   ld a,(RG0SAV)           ; R#0: the V9958's own (TEXT1), IE1 the front's
        and 0EFh
        ld c,a
        ld a,b
        and 010h
        or c
        ld b,a
        ld c,0
fvr19:  call fv_dis             ; B to the V9958's R#C (R#0, R#19: its interrupts)
        ld a,b
        out (VDP_CTRL),a
        ld a,c
        or 080h
        out (VDP_CTRL),a
        jp fv_ena
fvr1:   ld a,b                  ; R#1's BL: R#8's DISP (with SPD: no cursor; 512 KiB)
        and 040h
        add a,a
        or 042h
        ld b,a
        ld c,8
        jr fv_9r
fvr7:   ld a,b                  ; R#7: the backdrop
        and 00Fh
        ld b,a
        ld c,15
fv_9r:  call fv_dis             ; B to the V9990's R#C
        ld a,c
        out (V9P_SEL),a
        ld a,b
        out (V9P_REG),a
        jp fv_ena
fvr14:  ld a,b
        ld (fv_r14),a
        ret
fvr15:  ld a,b
        ld (fv_r15),a
        ret
fvr16:  ld a,b                  ; R#16: the palette's entry
        and 00Fh
        ld (fv_pp),a
        xor a
        ld (fv_pph),a
        ret
fvr_c:  cp 15                   ; R#32-R#46
        ret nc
        ld e,a
        ld d,0
        ld hl,fv_cmdb
        add hl,de
        ld (hl),b
        cp 14
        ret nz
        jr fv_exec              ; R#46: the command

FVA_BY:  equ 216                 ; (TM3G) layer A's blank view: name rows 27-53
FVB_Y:   equ 248                 ; layer B's views: name rows 31-57 (msx/v9k/v9boot.asm vf_p1's)
fv_scrq:                        ; (interrupts off; TM3G) the page's view: R#17-R#24 (every scroll Y under 256)
        ld a,17
        out (V9P_SEL),a
        ld a,(fv_r2)
        and 060h                ; the page x 32
        ld b,a
        ld a,(fv_r23)
        bit 6,b
        jr z,fsq1
        add a,FVA_BY            ; pages 2-3: layer A blank
fsq1:   out (V9P_REG),a         ; R#17-R#18: SCAY
        xor a
        out (V9P_REG),a
        out (V9P_REG),a         ; R#19-R#20: SCAX, 256 for page 1 (columns 32-63)
        ld a,b
        cp 020h
        ld a,0
        jr nz,fsq2
        ld a,32
fsq2:   out (V9P_REG),a
        ld a,FVB_Y              ; R#21-R#22: SCBY
        out (V9P_REG),a
        xor a
        out (V9P_REG),a
        out (V9P_REG),a         ; R#23-R#24: SCBX, 256 for pages 2-3 (page 2's view), else 0 (the blank view)
        ld a,b
        and 040h
        rrca
        out (V9P_REG),a
        ret

; --- the command from fv_cmdb (the V9938's R#32-R#46) as the V9990's R#32-R#52 (fv_9c)
fv_exec:
        call fv_wait
        ld hl,fv_cmdb
        ld de,fv_9c
        ld bc,8
        ldir                    ; SX, SY, DX, DY
        ld c,(hl)               ; NX (0: 256)
        inc hl
        ld a,(hl)
        inc hl
        and 1
        ld b,a
        or c
        jr nz,fve1
        inc b
fve1:   ld a,c
        ld (de),a
        inc de
        ld a,b
        ld (de),a
        inc de
        ld c,(hl)               ; NY (0: 1,024)
        inc hl
        ld a,(hl)
        inc hl
        and 3
        ld b,a
        or c
        jr nz,fve2
        ld b,4
fve2:   ld a,c
        ld (de),a
        inc de
        ld a,b
        ld (de),a
        inc de
        ld a,(hl)               ; CLR
        ld (fv_clr),a
        inc hl
        ld a,(hl)               ; ARG: DIX, DIY
        and 00Ch
        ld (de),a
        inc hl
        ld a,(hl)               ; CMD
        ld c,a
        and 00Fh                ; LOP: the V9938's operation as the V9990's truth table, T as TP
        ld b,a
        and 7
        cp 5
        jr c,fve3
        xor a
fve3:   ld hl,fv_lops
        add a,l
        ld l,a
        ld a,(hl)
        bit 3,b
        jr z,fve4
        or 010h
fve4:   ld (fv_9c+13),a         ; (WM: at fve9, from the destination's layer)
        ld a,(fv_clr)           ; FC: CLR's nibble four times (HMMV: its byte twice)
        ld b,a
        ld a,c
        cp 0C0h
        ld a,b
        jr nc,fve5
        and 00Fh
        ld b,a
        rlca
        rlca
        rlca
        rlca
        or b
fve5:   ld l,a
        ld h,a
        ld (fv_9c+16),hl
        ld hl,0
        ld (fv_9c+18),hl        ; BC
        ld a,c                  ; the operation
        rrca
        rrca
        rrca
        rrca
        and 00Fh
        ld hl,fv_ops
        add a,l
        ld l,a
        ld a,(hl)
        ld (fv_9c+20),a
        cp 0FFh
        ret z                   ; (a command this layer leaves out: none in the front)
        bit 6,c                 ; (C, D, E, F: the byte commands, their X and NX even)
        jr z,fve6
        bit 7,c
        jr z,fve6
        ld hl,fv_9c
        res 0,(hl)              ; SX
        ld l,fv_9c+4-(fv_9c/256*256)
        res 0,(hl)              ; DX
        ld l,fv_9c+8-(fv_9c/256*256)
        res 0,(hl)              ; NX
        ld a,c
        and 0F0h
        cp 0E0h
        jr nz,fve6
        ld a,(fv_9c+4)          ; YMMM: SX = DX, NX to the edge DIX points at
        ld (fv_9c),a
        ld l,a
        ld a,(fv_9c+12)
        and 004h
        ld a,l
        jr z,fve7
        add a,2
        ld l,a
        ld h,0
        jr nz,fve8
        inc h
        jr fve8
fve7:   neg
        ld l,a
        ld h,0
        or a
        jr nz,fve8
        inc h
fve8:   ld (fv_9c+8),hl
fve6:   ld a,(fv_9c+11)         ; (TM3G) an NY of 1,024 (an NY of 0: msx/far3.asm's whole VRAM from line 0): layer A's
        cp 4                    ; lines 0-511 (pages 0-1), then layer B's (pages 2-3)
        jr nz,fve9
        ld a,2
        ld (fv_9c+11),a
        call fve9
        call fv_wait
        ld hl,fv_9c+5           ; DX + 512: layer B's
        inc (hl)
        inc (hl)
fve9:   ld hl,fv_9c+3           ; SY, DY: the V9938's lines 512-1023 (pages 2-3) as layer B's 0-511 (x + 512)
        call fv_tr
        ld l,fv_9c+7-(fv_9c/256*256)
        call fv_tr
        ld a,(fv_9c+5)          ; (YM2) WM: the destination layer's byte alone (DX9 0: layer A's R#46, 00FFh; 1: layer
        and 002h                ; B's R#47, FF00h), as the datasheet (p. 74) asks in P1: "writing is prohibited on the
        ld hl,000FFh            ; side not specified as the transfer destination". With FFFFh Yamaha's chip also wrote
        jr z,fvea               ; the other layer at the destination's offsets: test ROM 34's white story pictures
        ld hl,0FF00h            ; (docs/V9990_PLAN.md, YM2); openMSX and tiny9990 write the destination's layer alone
fvea:   ld (fv_9c+14),hl
        call fv_dis
        ld a,32
        out (V9P_SEL),a
        ld hl,fv_9c
        ld bc,21*256+V9P_REG
        otir
        jp fv_ena
fv_tr:  ld a,(hl)               ; HL -> a Y's high byte (2 or 3: lines 512-1023)
        and 0FEh
        cp 2
        ret nz
        res 1,(hl)
        dec l
        dec l
        inc (hl)                ; its X's high byte (0: the V9938's X) + 2
        inc (hl)
        ret
fv_lops: db 0Ch,08h,0Eh,06h,03h  ; IMP, AND, OR, EOR, NOT
fv_ops:  db 000h,0FFh,0FFh,0FFh, 0FFh,0FFh,0FFh,0FFh, 020h,040h,0FFh,0FFh, 020h,040h,040h,0FFh
        if (fv_lops/256) != ((fv_ops+15)/256)
        error "msx/v9k/v9front.asm: fv_lops and fv_ops across a 256-byte page"
        endif

; --- port 98h
fv_data:
        out (V9P_VRAM),a
        ret
fv_otird:                       ; OTIR's (HL, B; C kept)
        push af
        ld a,c
        ld c,V9P_VRAM
        otir
        ld c,a
        pop af
        ret
fv_rt:  ret

; --- the status: S#2's bits from P#5
fv_stat:
        in a,(V9P_STAT)
        ret
fv_busy:                        ; A bit 0: a command running
        in a,(V9P_STAT)
        and 1
        ret
fv_wait:                        ; (RH2) CE polled for at most 65,536 reads (about 160 ms), as the renderer's waits
        push af
        push de
        ld de,0
fvw1:   in a,(V9P_STAT)
        rrca
        jr nc,fvw2
        dec de
        ld a,d
        or e
        jr nz,fvw1
fvw2:   pop de
        pop af
        ret
fv_cmd:                         ; HL -> the V9938's R#32-R#46
        push af
        push bc
        push de
        push hl
        ld de,fv_cmdb
        ld bc,15
        ldir
        call fv_exec
        pop hl
        pop de
        pop bc
        pop af
        ret
fv_wrreg:                       ; B the value, C the register
        push af
        push bc
        push de
        push hl
        ld a,b
        call fv_reg
        pop hl
        pop de
        pop bc
        pop af
        ret

; --- port 9Ah: the palette's two bytes (0RRR0BBB, 00000GGG) an entry
fv_pal:
        push af
        push hl
        ld hl,fv_pph
        dec (hl)
        jr z,fvp2
        ld (hl),1
        ld (fv_pb1),a
        pop hl
        pop af
        ret
fvp2:   push bc
        push de
        ld d,a
        ld a,(fv_pb1)
        or 080h                 ; (TM2D) kept in FR_DQB (bit 7: to write) for the V9990's vertical blank: msx/far3.asm
        ld e,a                  ; fisr_rom writes it there, never while the V9990 draws (docs/V9990_PLAN.md, TM2D)
        ld a,(fv_pp)
        push af
        add a,a
        add a,FR_DQB&255
        ld l,a
        ld h,FR_DQB/256
        call fv_dis
        ld (hl),e
        inc hl
        ld (hl),d
        call fv_ena
        pop af
        inc a
        and 00Fh
        ld (fv_pp),a
        pop de
        pop bc
        pop hl
        pop af
        ret
fv_otirp:                       ; OTIR's to 9Ah (HL, B)
        push af
fvo1:   ld a,(hl)
        call fv_pal
        inc hl
        djnz fvo1
        pop af
        ret
fv_ent:                         ; (interrupts off) entry A (0-15) = E (0RRR0BBB), D (00000GGG); BC, HL spent
        add a,a
        add a,a
        ld c,a
        ld a,14
        out (V9P_SEL),a
        ld a,c
        out (V9P_REG),a
        ld a,e
        rrca
        rrca
        rrca
        rrca
        call fv_lut
        out (V9P_PAL),a
        ld a,d
        call fv_lut
        out (V9P_PAL),a
        ld a,e
        call fv_lut
        out (V9P_PAL),a
        ret
fv_lut: and 7
        ld hl,fv_lv
        add a,l
        ld l,a
        ld a,(hl)
        ret
fv_lv:  db 0,4,9,13,18,22,27,31
        if (fv_lv/256) != ((fv_lv+7)/256)
        error "msx/v9k/v9front.asm: fv_lv across a 256-byte page"
        endif

; --- the interrupts: off around each register run, the caller's state back after (LD A,I read twice: an interrupt
; taken during the first read shows IFF2 0 there)
fv_dis:
        push af
        ld a,i
        jp pe,fvd_on
        ld a,i
fvd_on: di
        ld a,0
        jp po,fvd1
        inc a
fvd1:   ld (fv_ie),a
        pop af
        ret
fv_ena:
        push af
        ld a,(fv_ie)
        or a
        jr z,fve_x
        ei
fve_x:  pop af
        ret

; --- the front's start (msx/far3.asm x_front, the interrupts off): the layer's state; P1's registers and the views
; next (msx/v9k/v9boot.asm v9b_fblk, TM3G)
fv_init:
        ld hl,fv_z
        ld b,fv_zn
        xor a
fvi1:   ld (hl),a
        inc hl
        djnz fvi1
        ld a,01Fh
        ld (fv_r2),a
        ret
fv_vion:                        ; (fr_isr, IM 2) the V9990's frame interrupt on
        call fv_dis
        ld a,7
        out (V9P_INT),a
        ld a,9
        out (V9P_SEL),a
        ld a,1
        out (V9P_REG),a
        jr fv_ena

; --- (fisr_rom, interrupts off) the V9990's frame: the front's clock, the page it shows, the palette queued
fv_vbl:
        ld hl,vbl_count
        inc (hl)
        ld a,(FR_R2)
        ld (fv_r2),a
        call fv_scrq
        ld a,(FR_PQN)
        or a
        ret z
        srl a
        ld b,a
        ld a,(FR_PQI)
        ld hl,FR_PQB
fvv1:   ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push af
        push bc
        push hl
        call fv_ent
        pop hl
        pop bc
        pop af
        inc a
        djnz fvv1
        xor a
        ld (FR_PQN),a
        ret

; --- the layer's state (fv_init zeroes fv_z .. fv_z + fv_zn)
fv_z:
fv_half: db 0                   ; port 99h: 1 after a first byte
fv_b1:   db 0
fv_r14:  db 0
fv_r15:  db 0
fv_r23:  db 0
fv_r2:   db 0
fv_pp:   db 0                   ; the palette's entry (R#16) and its byte phase
fv_pph:  db 0
fv_pb1:  db 0
fv_ie:   db 0
fv_clr:  db 0
fv_cmdb: ds 15                  ; the V9938's R#32-R#46
fv_9c:   ds 21                  ; the V9990's R#32-R#52
fv_zn:   equ $-fv_z
fv_end:
        if fv_end > FV_AT+FV_LEN
        error "msx/v9k/v9front.asm: past FV_LEN"
        endif
        if (fv_9c/256) != ((fv_9c+20)/256)
        error "msx/v9k/v9front.asm: fv_9c across a 256-byte page"
        endif
