; msx/v9k/v9boot.asm (the far bank FAR30, mapped at A000h): the V9990 edition's start (K3c, the test ROM).
;
; - v9b_boot (msx/cold_far.asm x_vdp_tb, every restart, interrupts off): the V9990's interrupts off; at power-on (no
;   mark in page 0's RAM) the V9990 looked for at 60h-6Fh (TM1: 55h and AAh written into its VRAM and read back):
;   without one the V9958 says so and the machine stops; with one the V9958 says that the picture is on the V9990's
;   output (with the test ID) for two seconds. Then the renderer (FAR31, msx/v9k/v9r.asm, assembled at 0100h) is
;   copied into page 0's RAM (the RAM slot, mapper segment V9_SEG), where it runs with page 0 switched to it, and
;   v9_init sets the V9990 up (P1, the palettes, map 1's patterns, the display off). (TR1) Before that probe, the
;   main BIOS's MSX version (002Dh): on anything but a turbo R (3) the machine's own VDP shows s_ntr (the edition's
;   machine, the test ID) and the machine stops, the V9990 never probed.
; - v9b_isr (msx/gameinit_far.asm isr_install, every round, interrupts off): the IM 2 entry stub at V9_VEC x 257
;   (the table holds V9_VEC: the V9990's interrupts first, the game's routine at ISR_RAM otherwise) and the picture
;   stub at V9_PICSTUB (msx/frame.asm picture ends there: the V9990's picture, then show_set), both in page 3, then
;   v9_round (the renderer's state, the first picture, the V9990's interrupts on).
; Page 0 shows the RAM only inside the stubs and these calls; the BIOS is back in page 0 everywhere else.

        include "main_labels.inc"
        include "v9k.inc"       ; (F16) the store's equates (vo_store)
        include "v9mt.inc"      ; (m2d) the map table's offsets (tools/v9k/m2d/v9mt.py)

        org FAR_AT
        jp v9b_boot             ; FAR_AT+0
        jp v9b_isr              ; FAR_AT+3
        jp v9b_fend             ; FAR_AT+6 (K10a: msx/far3.asm fr_out, through fx_far)
        jp v9b_open             ; FAR_AT+9 (K10a: msx/game.asm, the round's opening, through fx_far)
        jp v9b_over             ; FAR_AT+12 (K10b: msx/far2.asm x_flow_go, a game over, through fx_far)
        jp v9h_hud              ; FAR_AT+15 (K3v, M17: +15, K10b took +12; msx/v9k/v9hud.asm, the HUD's part of v9_pic, through fx_far)
        jp v9s_init            ; FAR_AT+18 (m2a: page 0's v9_init, msx/v9k/v9rset.asm; M1C's place)
        jp v9s_round           ; FAR_AT+21 (m2a: page 0's v9_round, msx/v9k/v9rset.asm; M1C's place)
        jp v9b_fblk             ; FAR_AT+24 (TM2D: msx/far3.asm x_front, the front's black palette, through fx_far)
        jp v9s_stop            ; FAR_AT+27 (m2a: page 0's v9_stop, msx/v9k/v9rset.asm; M1C's place)
        ld a,2                  ; FAR_AT+30 (m2r: msx/v9k/v9flow.asm fl_go, the round's change: map 2's set, v9_mapset(2);
        jp v9_mapset            ; FAR_AT+30-35, M1C's free entries: v9g_bike and v9g_full moved to FAR24 with
        ret                     ; msx/v9k/v9gate.asm; msx/equ.inc)
        jp v9b_fview            ; FAR_AT+36 (TM3I: msx/far3.asm x_front at its ei: the front's clock, its views; fx_far)
        jp v9b_ftw              ; FAR_AT+39 (TM3I: x_front before fr_isr: the B1 draft's time; fx_far)
        jp v9b_eclose           ; FAR_AT+42 (M1C: msx/far2.asm x_flow_go, map 1's end: the closing shutter; fx_far)
        jp v9b_lclose           ; FAR_AT+45 (M1C: msx/cold_far.asm sd_life, a new life: the closing shutter; fx_far)
        jp v9b_lopen            ; FAR_AT+48 (M1C: msx/game.asm, a new life's first picture: its opening; fx_far)

V9_SEG:    equ 8                ; page 0's RAM segment (the turbo R's mapper has 16 at least)
        if V9_SEG != ZT_P0
        error "msx/ram.inc: ZT_P0"
        endif
                                ; V9R_AT (msx/equ.inc): the renderer's code (msx/v9k/v9r.asm) and its jump table
V9R_LEN:   equ 1F00h            ; copied: 0100h-1FFFh
V9_MARK:   equ 3FF0h
VB_WRTVDP: equ 0047h            ; (the BIOS: B to register C, kept in its copies)
VB_FILVRM: equ 0056h            ; (the BIOS: BC bytes A from VRAM HL)
VB_TXTNAM: equ 0F3B3h           ; (the BIOS: SCREEN 0's name table)
VB_MSXVER: equ 002Dh            ; (TR1: the main BIOS's MSX version: 0 MSX1, 1 MSX2, 2 MSX2+, 3 turbo R)
VB_CHGCLR: equ 0062h            ; (TR1: the BIOS: R#7 from FORCLR and BAKCLR in SCREEN 0)
VB_LDIRVM: equ 005Ch            ; (MN1: the BIOS: BC bytes from HL to VRAM DE)
VB_WRTVRM: equ 004Dh            ; (MN1: the BIOS: A to VRAM HL)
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
        ld a,2                  ; (TM2F) out of the play (restart's clear has passed; msx/ram.inc V9_HOLD): msx/v9k/v9r.asm
        ld (V9_HOLD),a          ; v9_irq does no line's work till the round's opening (msx/game.asm 1, v9b_open's end 0)
        call v9b_fv             ; (K10a) the front's layer into RAM (restart's clear has passed)
        ld a,(v9_cold)          ; (RH2, F1; TM1) a restart keeps the renderer in RAM and the V9990's set-up only after
        or a                    ; the game's own restart (v9_cold 0: msx/turbor.asm; 1 again after a power-on or a reset,
        jr nz,vb_first          ; which reset the chip too; no V9990 register is read back: RH2's R#25 read was one) and
                                ; when the mark is this ROM's: "V9" and the sum of this ROM's renderer (another ROM's,
                                ; after a loader's restart that kept the RAM and the chip, is copied again); else the
                                ; power-on path: the probe, the message, the copy, v9_init
        ld a,(sh_8)
        push af
        ld a,FAR31_BANK
        call map8
        ld hl,08000h
        call vb_sum             ; DE = this ROM's renderer's sum
        pop af
        call map8
        call v9b_ram0
        push af
        ld hl,(V9_MARK)
        ld bc,'V'+256*'9'
        or a
        sbc hl,bc
        jr nz,vb_new
        ld hl,(V9_MARK+2)
        sbc hl,de
        jr nz,vb_new
        call V9R_AT+12          ; v9_stop: its state for a new round
        pop af
        out (0A8h),a
        ret
vb_new:
        pop af
        out (0A8h),a            ; (the BIOS back in page 0)
vb_first:
        ld a,(VB_MSXVER)        ; (TR1) the machine first: the main BIOS's version byte read in page 0, which holds the
        cp 3                    ; BIOS here (restart put slot 0 back; INITXT and CHPUT below are called there), as at
        jr z,vb_tr              ; init (msx/turbor.asm cpu_detect). Anything but a turbo R (an MSX2 or MSX2+ with a
        call INITXT             ; GFX9000 ran the game on its Z80 before, test ROM 18): s_ntr and the stop below, the
        call VB_CHGCLR          ; V9990 never probed. CHGCLR: INITXT leaves R#7, and an MSX1's VDP (3-bit register
        ld hl,s_ntr             ; numbers) takes x_vdp_detect's R#15 writes as R#7's, the last 0 (text and backdrop 0)
        call vb_str
        jr vb_halt
vb_tr:
        xor a                   ; (TM1) the V9990 looked for as a reference turbo R + V9990 game that runs on real
        out (064h),a            ; hardware does it: two bytes written into its VRAM at 00000h and read back. No register
        call vb_gap             ; is read back (RH2's R#27 probe was one: a re-creation of the chip may not return its
        out (063h),a            ; registers). R#0-R#2: the write address 00000h. Each access a few us after the last,
        call vb_gap             ; as at the Z80's pace (the R800 runs this; v9_init's patterns overwrite the two bytes)
        out (063h),a
        call vb_gap
        out (063h),a
        call vb_gap
        ld a,055h
        out (060h),a
        call vb_gap
        cpl
        out (060h),a
        call vb_gap
        ld a,3                  ; R#3-R#5: the read address 00000h
        out (064h),a
        call vb_gap
        xor a
        out (063h),a
        call vb_gap
        out (063h),a
        call vb_gap
        out (063h),a
        call vb_gap
        in a,(060h)
        cp 055h
        jr nz,vb_none
        call vb_gap
        in a,(060h)
        cp 0AAh
        jr z,vb_found
vb_none:
        call INITXT
        ld hl,s_none
        call vb_str
vb_halt:
        di
        halt
        jr vb_halt
vb_found:
        call vb_bdark           ; (F16) the V9990's output black from here (its power-on palette showed a tan screen)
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
        if V9_TESTID            ; (MN1) a test build: the OPL4 monitor's labels (msx/opl4/pwmon.asm writes the values
        ld hl,s_mon             ;   during the game), the log's line and the start-ups' count 0
mnb1:   ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        inc a
        jr z,mnb2
        ld c,(hl)
        inc hl
        ld b,0
        push hl
        push bc
        call VB_LDIRVM
        pop bc
        pop hl
        add hl,bc
        jr mnb1
mnb2:   xor a
        ld hl,0700h             ; (pwmon.asm's MN_PTR, MN_CNT)
        call VB_WRTVRM
        xor a
        ld hl,0701h
        call VB_WRTVRM
        else
        ld hl,s_v9k
        call vb_str
        endif
        if LAB != 55
        ld a,FAR15_BANK         ; (oc0) TM2B's two seconds, map 1's patterns unpacked meanwhile for v9_init (the V9990 takes the
        ld hl,zt_pwr            ; same bytes at the same time): msx/v9k/v9zt.asm x_zt_pwr
        call fx_far
        jr vb_w3
vb_free: ds 19,0                ; (the old wait's room, 19 bytes free: what follows keeps its place)
        else
        in a,(0E7h)             ; (TM2B) about two seconds by the turbo R's system timer: 2,000 steps of its count's
        ld c,a                  ; high byte (E7h, 1.0 ms each), and 32 x 65,536 polls at most (over 3.5 s on the R800)
        ld de,2000              ; should it stand still. The wait by P#5's VR (120 V9990 frames, 65,536 polls each at
        ld hl,0                 ; most) took about 30 s on a V9990 whose VR never shows; no V9990 port is read here
        ld b,32
vb_w1:  in a,(0E7h)
        cp c
        jr z,vb_w2
        ld c,a
        dec de
        ld a,d
        or e
        jr z,vb_w3
vb_w2:  dec hl
        ld a,h
        or l
        jr nz,vb_w1
        djnz vb_w1
        endif
vb_w3:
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
        ld hl,V9R_AT            ; (RH2, F1) the mark: "V9" and the renderer's sum
        call vb_sum
        ld (V9_MARK+2),de
        ld hl,'V'+256*'9'
        ld (V9_MARK),hl
        ld hl,G_V9              ; (K4f) the crowd gate's bytes and counts from power-on (msx/v9k/v9gate.asm)
        ld b,G_LEN
vbgz1:   ld (hl),0
        inc hl
        djnz vbgz1
        call vb_stall           ; (F16) the backdrop black while v9_init loads the play's palette (entry 0 its grey)
        ld a,1                  ; (TM3B) power-on: the V9990's soft reset first (vb_init)
        call vb_init            ; v9_init (TM2C: vb_init, at the code's end)
        call vf_pon             ; (TM3G) the front's lasting views
        xor a                   ; (TM1) set up: the game's restarts keep it (msx/turbor.asm v9_cold, page 1's RAM copy)
        ld (v9_cold),a
        pop af
        out (0A8h),a
        pop af
        jp map8

vb_gap:                         ; (TM1) about 5 us on the R800 (A and the flags kept): the detection's pace
        push bc
        ld b,8
vbg1:   djnz vbg1
        pop bc
        ret

vb_sum:                        ; (RH2, F1) DE = the sum of the renderer's V9R_LEN bytes from HL (two running byte sums,
        ld bc,V9R_LEN           ; Fletcher's: the order of the bytes counts)
        ld de,0
vbs1:   ld a,(hl)
        add a,e
        ld e,a
        add a,d
        ld d,a
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,vbs1
        ret

v9b_fv:                         ; (K10a) msx/v9k/v9front.asm into RAM at FV_AT: the front's VDP layer
        ld a,(sh_8)
        push af
        if LAB == 55
        ld a,FAR32_BANK
        call map8
        ld hl,08000h
        else
        ld a,FAR15_BANK         ; (oc0) FAR32's until then: FAR15's end
        call map8
        ld hl,FV_ROM-2000h
        endif
        ld de,FV_AT
        ld bc,FV_LEN
        ldir
        pop af
        jp map8

VS_STEND: equ 3C6Ah             ; (F16) msx/v9k/v9r.asm V9_STEND: st_load's end (a word in CELLBUF, free at a set-up)
VS_KF:    equ (512-V9_ST_Y1)/16*16      ; (F16) the store's keys under the front's pages (TM3G: pages 0-1 layer A's lines 0-511);
        if (VS_KF < 16) | (VS_KF > V9_NSTORE) | (VS_KF > 16*V9_ST_R1)  ; the others keep their cells through the front
        error "msx/v9k/v9boot.asm: the store's keys under the front's pages out of range"
        endif
vb_stall:                       ; (F16) v9_init's st_load: every key (a restart)
        ld hl,V9_NSTORE
        ld (VS_STEND),hl
vb_bdark:                       ; (F16) the backdrop black: entry 17 (bank 1's entry 1, black in every band of the play's
        ld hl,vb_k0             ; palette) black, R#15 = 17 (v9_round's too); the display off shows it (T16's and F16's
        ld b,3                  ; runs: the boot's tan, the grey of the play's entry 0 for 1.3 s after the story).
        ld a,17*4               ; (TM2D) in the vertical blank (vb_palw): no palette write while the V9990 draws
        call vb_palw
        ld a,15
        out (064h),a
        ld a,17
        out (063h),a
        ret
vb_k0:  ds 48,0                 ; (TM2D) zeros: vb_bdark's entry, v9b_fblk's 16

v9b_fblk:                       ; (TM2D, msx/far3.asm x_front through fx_far, interrupts off, after fv_init) FR_DQB
        ld hl,FR_DQB            ; cleared (msx/v9k/v9front.asm fvp2's direct writes, msx/far3.asm fisr_rom); the
        ld b,32                 ; palette's entries 0-15 black in the V9990's vertical blank (F16: no grey backdrop, no
        xor a                   ; title in the play's colours before its own; till TM2D fv_init wrote entry 0 at once
vfb1:   ld (hl),a               ; and x_front's 32 bytes followed, mid-frame)
        inc hl
        djnz vfb1
        ld hl,vb_k0
        ld b,48
        xor a
        call vb_palw
        call vf_p1              ; (TM3G) P1's registers. (HW61) in that blank, bank 0 black: till then before the wait, at any line, and
                                ; layer A's black turned bank 0's entry 1 for the frame (light grey over round 1's GAME OVER)
                                ; (TM3I) then layer B's lines 0-511 (the V9938's pages 2-3) cleared from the vertical
        call vf_ce              ; blank on: the draft's B1 clear came at x_front's ei, and P1's took longer. No picture
        ld a,32                 ; waits for it: the views' commands after x_front's ei (v9b_fview) wait for its end.
        out (064h),a            ; Nothing comes before the vertical blank's wait but the draft's work: TM3H's views'
        ld hl,vfc_b             ; commands there made it miss the draft's blank after GAME OVER (the front one frame
        ld bc,21*256+063h       ; late)
        otir
        ret

; --- (TM3G) the front in P1 (TM3A #6): the display's mode stays P1 from power-on (R#6 05h, as the play's). msx/v9k/
; v9front.asm draws the V9938's pages 0-1 into layer A's pattern lines 0-511 and pages 2-3 into layer B's (B1's VRAM:
; v9b_fend sends the same keys again). The page shown is a view of the name tables, each a bitmap of its patterns (row
; r, column c: the page's first pattern + 32 r + c), every scroll Y under 256 (msx/v9k/v9front.asm fv_scrq):
; - layer A's rows 0-26: page 0 (columns 0-31; the opening's D view takes them, so each front copies them back from page
;   2's, the same names) and page 1 (32-63, nothing else writes them); rows 27-53 (columns 0-31, the play's rows 36-53
;   among them): blank, VF_ZA's name, copied from layer B's row 58 at each front;
; - layer B's rows 31-57 (none of the play's): blank (columns 0-31, VF_ZB's name) and page 2 (32-63).
; Built by VDP commands from a few names the CPU writes (no VRAM read): at power-on (vf_pon) the lasting ones, at each
; front (vf_p1) layer A's two. A view's names are row r's name in column 0 (32 r: the CPU's) copied across, OR'ed with
; row 0's (column c: c) copied down; page 1's those OR'ed with 400h. Blank patterns: VF_ZA, layer A's 7967 (lines
; 1984-1991, past the store), VF_ZB, layer B's 4369 (lines 1088-1095, past its patterns), 32 zeros each at each front;
; VF_ZB's name has 4 equal nibbles (an LMMV fills it). Pixel 0 of both layers shows the backdrop, entry 0 (R#15 0), as
; B1's pixel 0 showed entry 0; sprites off (SPD). The interrupts stay off (x_front's, v9b_boot's).
VF_ZA:    equ 7967
VF_ZB:    equ 4369
        if (VF_ZA != 01F1Fh) | (VF_ZB != 01111h)
        error "msx/v9k/v9boot.asm: VF_ZA or VF_ZB moved"
        endif
vf_p1:
        ld a,7                  ; the V9990's interrupt flags cleared (R#9 0 in the run)
        out (066h),a
        ld a,6
        out (064h),a
        ld hl,vf_rg
        ld bc,19*256+063h
        otir
        ret
; --- (TM3I) the front's clock: the turbo R's system timer (I/O E6h-E7h, 3.579545 MHz / 14: 3.911 us a tick). x_front
; reads it at its ei (v9b_fview) and calls fr_isr at FV_W2D ticks from then (v9b_ftw): the B1 draft's time in openMSX (its
; whole-VRAM clear, the title, the credit: 124.65-124.76 ms from its ei, at power-on, after GAME OVER and after the
; reset), so that the front's first counted VBL and its music's start are the draft's whatever P1's commands take, as
; long as they end by then (openMSX: about 83 ms after GAME OVER); later, at once (a wrap past 256 ms waits once more).
; The ticks wait in STY_T0, free from x_front's ei to its fr_isr (bp_screen and the story set it later).
FV_W2D:  equ 31836
v9b_fview:                      ; (msx/far3.asm x_front at its ei, through fx_far) the clock from now, then the front's
        call vb_tmr            ; views (layer A's two names) after layer B's clear (v9b_fblk)
        ld (STY_T0),hl
        ld hl,vfc_f
        ld b,5
        jr vf_run
v9b_ftw:                        ; (x_front before fr_isr, through fx_far) till FV_W2D ticks from v9b_fview's
        call vb_tmr
        ld de,(STY_T0)
        or a
        sbc hl,de
        ld de,FV_W2D
        or a
        sbc hl,de
        jr c,v9b_ftw
        ret
vb_tmr:                        ; HL = the timer, read again when its high byte moved meanwhile (A spent)
        in a,(0E7h)
        ld h,a
        in a,(0E6h)
        ld l,a
        in a,(0E7h)
        cp h
        jr nz,vb_tmr
        ret
vf_pon:                         ; (power-on, after v9_init) the lasting views: layer B's two, layer A's page 1, row 58
        ld a,7
        ld de,0EFC0h            ; page 2's column 0 (layer B's names 7E000h, row 31, column 32): 32 r
        ld hl,0
        ld b,27
vfo1:   push bc
        call vf_adr
        ld a,l
        out (060h),a
        ld a,h
        out (060h),a
        ld bc,32
        add hl,bc
        ld a,7
        pop bc
        djnz vfo1
        ld de,0FD00h            ; layer B's row 58, columns 0-31: VF_ZA's name (copied into layer A's blank view)
        call vf_adr
        ld hl,VF_ZA
        call vf_row32
        call vf_srow            ; the scratch (layer A's row 27): column c, c
        ld hl,0
        ld bc,32*256+060h
vfo2:   out (c),l
        out (c),h
        inc l
        djnz vfo2
        ld hl,vfc_p
        ld b,8
        call vf_run             ; across, down, OR, page 1's copy
        call vf_srow            ; the scratch: 400h
        ld hl,0400h
        call vf_row32
        ld hl,vfc_q
        ld b,3
vf_run:                         ; B commands from HL (21 bytes each: R#32-R#52, every register), each after the last's
vfr1:   call vf_ce              ; end; returns after the last's end
        ld a,32
        out (064h),a
        push bc
        ld bc,21*256+063h
        otir
        pop bc
        djnz vfr1
vf_ce:  push de                 ; P#5's CE polled for at most 65,536 reads
        ld de,0
vfc1:   in a,(065h)
        rrca
        jr nc,vfc2
        dec de
        ld a,d
        or e
        jr nz,vfc1
vfc2:   pop de
        ret
vf_srow:                        ; the write address: layer A's names, row 27 (7CD80h), after the last command's end
        call vf_ce
        ld a,7
        ld de,0CD80h
vf_adr: push af                 ; the write address A:DE (A = bits 18-16), the interrupts as they are (off); DE + 128
        xor a
        out (064h),a
        ld a,e
        out (063h),a
        ld a,d
        out (063h),a
        pop af
        out (063h),a
        ld a,e
        add a,128
        ld e,a
        ret nc
        inc d
        ret
vf_row32:                       ; 32 names HL
        ld bc,32*256+060h
vfr32:  out (c),l
        out (c),h
        djnz vfr32
        ret
vf_rg:  db 005h,000h,042h, 0,0,0,0, 000h, 0, 000h, 0, 000h,000h, 0,0, 248,0, 0,0
                                ; R#6-R#24: P1 (05h), NTSC, the display off, sprites off (SPD), 512 KiB; no interrupt;
                                ; R#13 0 (both layers entries 0-15); backdrop 0; layer A on page 0's view, layer B on
                                ; its blank view (scroll Y 248: msx/v9k/v9front.asm FVB_Y)
; The commands (P1's space: x 0-255 layer A's patterns, 512-767 layer B's (X bit 9 picks the layer, bit 8 is not used),
; 128 bytes a line; layer A's names from line 1920 at x 512, layer B's from 1984; a name 4 pixels): SX, SY, DX, DY, NX,
; NY, ARG, LOP, WM, FC, BC, CMD
; (HV1) WM is the destination's half alone, 00FFh at DX 0-511 and FF00h at 512 on: Yamaha's chip writes the other
; layer's bytes too where the mask leaves them open (docs/HW_V9990.md rule 1); openMSX never does.
vfc_b:  dw 0,0, 512,0, 256,512              ; (TM3I) layer B's lines 0-511 black (LMMV; x_front's whole-VRAM clear's
        db 0,0Ch                                ; second half till TM3H)
        dw 0FF00h,0,0
        db 020h
vfc_f:  dw 0,0, 248,1984, 8,8               ; VF_ZA's pixels 0 (LMMV)
        db 0,0Ch
        dw 000FFh,0,0
        db 020h
        dw 0,0, 648,1088, 8,8               ; VF_ZB's
        db 0,0Ch
        dw 0FF00h,0,0
        db 020h
        dw 512,2042, 512,1947, 128,1        ; layer B's row 58 into layer A's row 27 (LMMM)
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
        dw 512,1947, 512,1948, 128,26       ; down: layer A's blank view
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
        dw 640,2015, 512,1920, 128,27       ; page 2's view into page 0's
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
vfc_p:  dw 640,2015, 644,2015, 4,27         ; page 2's column 0 across: 1, 2, 4, 8, 16 names
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
        dw 640,2015, 648,2015, 8,27
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
        dw 640,2015, 656,2015, 16,27
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
        dw 640,2015, 672,2015, 32,27
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
        dw 640,2015, 704,2015, 64,27
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
        dw 512,1947, 512,1948, 128,26       ; the scratch's row down
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
        dw 512,1947, 640,2015, 128,27       ; OR'ed into page 2's view: 32 r + c
        db 0,0Eh
        dw 0FF00h,0,0
        db 040h
        dw 640,2015, 640,1920, 128,27       ; page 1's view: a copy
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
vfc_q:  dw 512,1947, 512,1948, 128,26       ; the scratch's 400h down
        db 0,0Ch
        dw 0FF00h,0,0
        db 040h
        dw 512,1947, 640,1920, 128,27       ; OR'ed into page 1's view: 1,024 + 32 r + c
        db 0,0Eh
        dw 0FF00h,0,0
        db 040h
        dw 0,0, 512,2015, 128,27            ; layer B's blank view: VF_ZB's name (LMMV)
        db 0,0Ch
        dw 0FF00h,VF_ZB,0
        db 020h

v9b_fend:                       ; (K10a, msx/far3.asm fr_out, interrupts off) the front's end: the V9990's frame
        ld a,9                  ; interrupt off, then P1, the palettes and map 1's data again (v9_init: the front's
        out (064h),a            ; pages, B1 at lines 0-1023, took the layers' patterns); back to FAR3
        xor a
        out (063h),a
        ld a,7
        out (066h),a
        ld a,(sh_8)
        push af
        call v9b_ram0
        push af
        ld a,(st_carry+5)       ; (m2d) the starting round's map (msx/gameinit_far.asm x_game_init): its set
        call mp_rmap
        ld (v9_mreq),a
        ld hl,VS_KF             ; (F16) st_load: only the keys under the front's pages (T16: v9_init took 1.18 s of black after
        ld (VS_STEND),hl        ; the story, most of it the store's 1,312 keys)
        call vb_bdark           ; (F16) the backdrop black while v9_init loads the play's palette (entry 0 its grey)
        xor a                   ; (TM3B) no reset after power-on (TM3A #5, as the reference game)
        call vb_init            ; v9_init (TM2C: vb_init, at the code's end)
        pop af
        out (0A8h),a
        pop af
        jp map8                 ; (fx_far maps FAR3 back)

; --- (K10a) the round's opening on the V9990 (msx/game.asm after the first tick and its picture, asked with V9_HOLD
; set: the display off at its upload; page 0 on its RAM as in play, IM 2, the interrupts on). The arcade (K3l; MAME's
; frames 776-925 of a start with the coin at 200 and the start at 260, build/archive/k10a): PLAYER 1 READY? 777-849
; (its green (34, 195, 90) and the edge (0, 123, 34), at its lines 104-127), black, the shutter's sound $30 at 859,
; the shutter 861-919 over everything shown (the layers, the sprites, the HUD: every other line from the centre out, 4
; a side the first frame and 2 more each frame after, then the lines in between), the round's tune at 922; the picture
; it opens is the first tick's (stage_tune's step 0 runs before shutter_open). Here with release 1.0.0's times
; (msx/far2.asm x_st_open: READY? 73 frames, 9, $30, 2, the shutter's 53, 3, the tune).
; (TM3C) All in P1, the display's mode from power-on (TM3A #6 and #7): no other mode, no VRAM read. Layer A shows D, a
; bitmap of its own patterns (its name rows 0-26, free: the play's are rows 36-62), over the play's own layer B: D's
; pixel 1 (bank 1's entry 1, black in every band) hides everything under it. READY? and GAME OVER are sprites of bank 3
; (their pens in entries 62-63) over D all black. C, layer A's view of the picture, is composed from its tiles by LMMM
; (map 1's columns from the stream: its scenes put no object into layer A); the shutter copies C's lines into D and
; each shown sprite's lines into a masked cell (the table points at those, blank at first), and at its end layer A's
; scroll and the table go back to the play's: the same picture, as test ROM 27's composed one in B mode.
VO_C:     equ 256               ; C's first line (P1 commands in layer A's space: 256 pixels, 128 bytes a line) and D's:
VO_D:     equ 512               ; on the store's lines (vo_store sends those keys again), clear of layer A's patterns
VO_DPAT:  equ VO_D/8*32         ; D's first pattern (rows of 32 patterns of 8 lines)
VO_ONE:   equ 01111h            ; LMMV's colour: pixel 1 (D's black)
VO_BLACK: equ 17                ; bank 1's entry 1: black in every band (K3p's backdrop)
VO_G:     equ 62                ; READY?'s green and its edge: entries 62 and 63 meanwhile (put back after)
VO_RDY:   equ 3900h             ; v9_ready (VARS9): a picture waits for the blank
VO_SPL:   equ 3600h             ; (COLQ: no picture built meanwhile; emptied after) the shutter's sprites: their count, then
                                ; each shown entry's Y, cell and masked cell (3 x 125 at most), in the table's order
VO_USE:   equ 3D00h             ; (LINECNT, rebuilt every picture) 256: the cells in use
VC_V:     equ 3C00h             ; (CELLBUF, a HUD cell's upload) the variables:
vo_line:  equ VC_V+42           ;   the shutter's line and its lines a frame
vo_n:     equ VC_V+43
vo_t:     equ VC_V+44           ;   V9_VBL's last value
vo_rg:    equ VC_V+45           ;   R#17-R#25 (9)
vo_pal:   equ VC_V+54           ;   entries 62-63 kept (6)
vo_left:  equ VC_V+60           ;   the shutter's lines left a side
vo_y:     equ VC_V+62           ;   a display line (the shutter's; a text's sprite Y)
vo_t0:    equ VC_V+63           ;   READY?'s first frame
vo_fx:    equ VC_V+64           ;   C's compose: the fine x, the first world column (word; a text's rows), the tile column
vo_w:     equ VC_V+65           ;   (a text's sprite), its x, its source's x offset (a text's cell), its width (a text's
vo_tc:    equ VC_V+67           ;   bytes a row), the tile row (a text's bytes in this sprite)
vo_x:     equ VC_V+68
vo_sx:    equ VC_V+69
vo_nx:    equ VC_V+70
vo_r:     equ VC_V+71
vo_ns:    equ VC_V+72           ;   the texts' next sprite
vo_lp:    equ VC_V+73           ;   word: the shutter's list's next item
vo_fc:    equ VC_V+75           ;   the next masked cell to try
vo_cb:    equ VC_V+80           ;   21: a command (R#32-R#52)
vo_cd:    equ VC_V+108          ;   (M1C) word: vo_comp's first line (C's or D's)
vcl_m:    equ VC_V+110          ;   (M1C) the closing's kind (0 the round's end, 3 a new life) and its frame (0-60)
vcl_k:    equ VC_V+111
vo_life:  equ VC_V+112          ;   (M1C) 1: a new life's opening (v9b_lopen), 0: the round's (v9b_open)
vo_c0:    equ VC_V+113          ;   (M1D) vo_cmpr's columns vo_c0 to vo_c1 - 1 (vo_comp: 0-32)
vo_c1:    equ VC_V+114
vo_r0:    equ VC_V+115          ;   (M1D) vo_cmpr's rows vo_r0 to vo_r1 - 1 (vo_comp: all), vo_r1 right after vo_r0
vo_r1:    equ VC_V+116
vcl_h:    equ VC_V+117          ;   (M1D) a new life's closing: C's next quarter column (vo_cstep, 0-132)
V9_CAM:   equ 3922h             ; (M1D) word: camxw when the closing made C (msx/v9k/v9ram.inc VARS9+34, free since K3p moved
V9_CRDY:  equ 3924h             ;   cblob), and 1 when C is whole: kept through the new life's first picture for v9b_lopen
VS_CUNST: equ 0721h             ; (M1D; m2a: 0721h) msx/v9k/v9ram.inc CU_NST (checked at the end, after its include)
        if (vcl_h >= VC_V+128) | (vo_r1 != vo_r0+1)
        error "msx/v9k/v9boot.asm: M1D's variables overlap"
        endif
        if (vo_fc+1 > vo_cb) | (vo_cb+21 > VC_V+102) | (VO_D+212 > 1536)
        error "msx/v9k/v9boot.asm: the opening's variables, cells or bitmaps overlap"
        endif

v9b_open:
        xor a                   ; (K4f) the round's queues start empty (msx/sprinit_far.asm): no head's wait carried
        ld hl,g_wt
        ld b,6
vbgz0:  ld (hl),a
        inc hl
        djnz vbgz0
        ld (g_ref),a
        ld a,(vbl_count)        ; 1. the first picture's upload (V9_HOLD: the display stays off), 60 frames at most
        ld c,a
        ld b,60
vo1:    ld a,(VO_RDY)
        or a
        jr z,vo2
        ld a,(vbl_count)
        cp c
        jr z,vo1
        ld c,a
        djnz vo1
vo2:    di                      ; 2. READY? at once (C composed after it, while it shows): the V9990's interrupts off
        ld a,9                  ; (no swap: READY?'s own two colours). (TM1) The picture's R#17-R#25 (layer A's again
        out (064h),a            ; after the shutter) from the renderer's RAM, no register read back: P1's (v9_init's
        xor a                   ; rg_p1: nothing writes R#17, R#18, R#21, R#22 or R#25 in play) with the x scrolls the
        out (063h),a            ; blank wrote (nxreg: R#19, R#20, R#23, R#24)
        ld a,7
        out (066h),a
        ld hl,vo_rgk
        ld de,vo_rg
        ld bc,9
        ldir
        ld hl,(nxreg)
        ld (vo_rg+2),hl
        ld hl,(nxreg+2)
        ld (vo_rg+6),hl
        ld a,(sh_8)             ; entries 62-63 kept, READY?'s colours there: (TM1) as v9_init loaded them, the head's
        push af                 ; palette (no swap run and no scene's colours reach past entry 31), no palette read back
        ld a,(v9_hbank)         ; (m2d) the loaded map's head
        call map8
        ld hl,08000h+V9_PAL+3*VO_G
        ld de,vo_pal
        ld bc,6
        ldir
        pop af
        call map8
        ld hl,vo_rdy            ; (TM2A) in the vertical blank (vb_palw)
        ld b,6
        ld a,VO_G*4
        call vb_palw
        call vo_ra0             ; (TM3C) layer A on D, the display still off
        ei
        ld a,1                  ; the cells free for the texts and the shutter: the cache's with no key (v9b_rclr emptied
        call vo_umap            ; it at the round's start) and none of the picture's
        call vo_bmap            ; D black, every sprite hidden
        ld hl,tx_player1        ; (msx/far2.asm's texts, tools/msxfront.py: the arcade's glyphs, 4 bits a pixel; their
        ld a,75                 ; lines here the arcade's 103 and 119 less 28: layout A's window) as sprites
        call vo_txt
        ld hl,tx_ready
        ld a,91
        call vo_txt
        ld b,082h               ; the display on (P1, its sprites on)
        call vo_r8
        ld a,(vbl_count)
        ld (vo_t0),a
        ld hl,VO_C              ; (M1C) C, the shutter's source; the round's opening
        ld (vo_cd),hl
        xor a
        ld (vo_life),a
        call vo_comp            ; 3. the first tick's picture's layer A composed into C meanwhile, the shutter's masked
        call vo_mprep           ; cells made ready; READY? for 73 frames
        ld a,(vo_t0)
        ld c,a
vo4:    ld a,(vbl_count)
        sub c
        cp 73
        jr c,vo4
        call vo_msat            ; the texts away: the picture's table on the masked cells (blank: black yet), the entries
        di                      ; back, the V9990's interrupts (the swaps) on again
        ld hl,vo_pal            ; (TM2A) in the vertical blank (vb_palw; the interrupts off: the next 3 bytes in it too)
        ld b,3
        ld a,VO_G*4
        call vb_palw
        ld a,14
        out (064h),a
        ld a,VO_G*4+4
        out (063h),a
        ld bc,3*256+061h
        otir
        xor a                   ; (C2) the hold off from READY?'s end: the shutter's frames have the play's line work (the
        ld (V9_HOLD),a          ; blank's runs, the bands: msx/v9k/v9r.asm v9_irq), each line in its colours as in the play
        ld a,7                  ; from the window's first frame (TM2D's IEV only, from test ROM 27's B mode, left every line
        out (066h),a            ; of the P1 shutter in the layers' colours till the play: the police car light grey and
        ld a,9                  ; white, the HUD's top band grey and its bottom band's POWER bar brown in test ROM 29)
        out (064h),a
        ld a,3                  ; IEV and IEH (step 5 as before: the flag cleared, IEH, the hold off)
        out (063h),a
        ei
        ld b,9
        call vo_wait
vo_sh0: ld a,030h               ; the shutter's sound, the clock running (msx/far2.asm x_st_open)
        call sfx
        ld a,(vo_life)          ; (M1C) a new life's opening: its clock as the play left it
        or a
        jr nz,vo_sh1
        ld a,1
        ld (t_run),a
vo_sh1: ld b,2
        call vo_wait
        ld a,(V9_VBL)
        ld (vo_t),a
        ld c,91                 ; 4. the shutter: every other line from the arcade's centre out (its lines 119 and 120,
        call vo_phase           ; the window's 91 and 92), then the lines between
        call vo_frame
        ld c,90
        call vo_phase
        ld a,(vo_life)          ; (M1C) a new life's: its masked cells out of the cache
        or a
        call nz,vo_inval
        call vo_frame           ; 5. layer A's own view and the picture's table again in the V9990's blank: the same
        di                      ; picture
        ld a,17
        out (064h),a
        ld hl,vo_rg
        ld bc,4*256+063h
        otir
        xor a                   ; the table (SATBUF: the picture's, 500 bytes) at 3FE00h
        out (064h),a
        out (063h),a
        ld a,0FEh
        out (063h),a
        ld a,3
        out (063h),a
        ld hl,SATBUF
        ld bc,250*256+060h
        otir
        ld b,250
        otir
        ld a,9                  ; (C2) IEV and IEH as since READY?'s end (msx/v9k/v9r.asm v9_round's), no flag cleared: when
        out (064h),a            ; line V9_IL_BLK passed in this step (openMSX: 9 lines before its end), its line interrupt
        ld a,3                  ; comes at the EI below, still in the vertical blank, and this frame has its runs and bands
        out (063h),a            ; (test ROM 30's first build cleared the flag, as TM2D: a frame in the last band's colours)
        xor a                   ; (TM2D) the hold off before the interrupts (v9_irq: no line's work while it holds)
        ld (V9_HOLD),a
        ld (VO_SPL),a           ; (TM3C) COLQ empty again (the shutter's list was there)
        ld a,082h               ; (TM3B) R#8 as written at READY? (msx/v9k/v9r.asm v9_irq writes it only when it changes)
        ld (v9_r8),a
        ei
        ld b,3
        call vo_wait
        ld a,(vo_life)          ; (M1C) a new life: no tune (the play's goes on)
        or a
        jr nz,vo9
        ld a,(st_one)           ; map 1's tune now (msx/far2.asm x_st_open: stage_tune's step 2)
        or a
        jr z,vo9
        ld a,(st_tune)
        ld (mus_q),a
vo9:    ld hl,(MV_AT+MTO_NSTORE)  ; (M1D) cell_up's store again (a new life's closing set it to 0; m2d: the map's)
        ld (VS_CUNST),hl
        ld a,(vo_life)          ; (M1I) a new life's: its first picture's counts back after vo_store (VS_RAM), so the gate's
        or a                    ; first decisions read them, as test ROM 31's; the round's opening as before
        jp z,vo_store           ; (F16) the store's rows under C and D back; (fx_far maps the caller's bank back)
        call vo_store
        jp lc_back
; --- (K10b) a game over (msx/far2.asm x_flow_go, the continue's tune asked): release 1.0.0's fg_over on the V9990. His
; last picture held 2 s, the shutter's sound, black (release 1.0.0's closing shutter left out), GAME OVER (msx/far2.asm's
; tx_gameover: the arcade's record text, READY?'s green and edge) on black for 4 s; the V9990's interrupts left off for
; bt_over's restart. (TM3C) In P1 as the opening's READY?: layer A on D all black, the text as sprites.
v9b_over:
        ld b,120
        call vo_wait
        xor a                   ; no picture waiting (none is made after the play)
        ld (VO_RDY),a
        ld b,002h               ; (TM3C) P1 still: the display off. (HW61) B's two frames of the V9958 with it, the bands' interrupts
        call vo_r8              ; still on: a frame's start of the V9990 lies in them however far apart the chips run, so the last frame
        call vo_wait            ; of the picture is whole (docs/HW_V9990.md rule 15; till then all of this went out at once, amid it)
        di
        ld a,9
        out (064h),a
        xor a
        out (063h),a
        ld a,7
        out (066h),a
        ld a,2                  ; (TM2F) out of the play: the V9990 sets P#6's VI and HI with R#9 0 too, and the V9958's
        ld (V9_HOLD),a          ; interrupts (isr8_rom; PCM_ISR, the shutter sound's lines) found them and ran the bands
                                ; over GAME OVER (TM2E: 50 frames). msx/v9k/v9r.asm v9_irq: no line's work while V9_HOLD
                                ; holds, so its VI only counts the frames (set_il aside) till the next round's opening
                                ; (v9b_boot too)
        call vo_ra0             ; layer A on D
        ld a,15                 ; the backdrop black
        out (064h),a
        ld a,VO_BLACK
        out (063h),a
        ld hl,vo_rdy            ; GAME OVER's colours in entries 62-63 (TM2A: in the vertical blank, vb_palw)
        ld b,6
        ld a,VO_G*4
        call vb_palw
        ei
        ld a,030h               ; the shutter's sound with the black, behind vb_palw, whose wait keeps the interrupts off for up to a
        call sfx                ; frame (HW61: asked for before the display-off's two frames it had begun, and lost its refills there)
        xor a                   ; (the next round's v9b_rclr empties the cache and builds the HUD again: any cache cell)
        call vo_umap
        call vo_bmap
        ld hl,tx_gameover
        ld a,83                 ; (flow.inc's line 98 less 15, as READY?'s texts)
        call vo_txt
        ld b,082h
        call vo_r8
        ld b,240
        jp vo_wait
; --- (M1C) the closing shutter, the arcade's shutter_close ($2A1A, REA): from main_loop $3762 after a map's clear and from
; player_restart $3D78 at a continue; never at the game's end. MAME (build/archive/m1c/m1c.md) shows the same rows at both,
; over the picture shown, frozen (no open row changes): the arcade's rows (its 240; layout A's window shows 28-239 as lines
; 0-211) a frame each: the top's even rows from 0 and the bottom's odd from 239, 2 a side a frame (30 frames), then 119 and
; 120, then the top's odd from 1 and the bottom's even from 238, 2 a side (29 frames), then 117 and 122: 61 frames, then all
; black. The round's end: the first rows at its $30's frame (MAME 3330, the $30 3331); a continue: the first rows 3 frames
; after its $30 (1404, 1407), black 14 frames, the opening's $30 (1481) and the opening (v9b_lopen). Here layer A shows D:
; its picture composed into D first (vo_comp: map 1's layer A has no object, its scenes all (c)), switched in a blank with
; each shown sprite on a masked cell, a whole copy: the same picture. Each row closed: D's line black (pixel 1) and that line
; of each masked cell clear. The bands run through it (each line in its colours, as the opening's since C2).
v9b_eclose:                     ; (msx/far2.asm x_flow_go, map 1's end) the rows, the $30 with the first
        xor a
        jr vcl0
v9b_lclose:                     ; (msx/cold_far.asm sd_life: its $30 here) the rows 3 frames after it, then the display
        call lc_keep            ; (M1I) the death's last picture's counts kept (VO_USE is LINECNT's RAM): vcl9
        ld a,3                  ; off and held (V9_HOLD: bit 7 and vbl_count's 7 bits at the end) till the new life's picture
vcl0:   ld (vcl_m),a
        or a                    ; (M1D) a new life: C made behind the rows (vo_cstep) for this camera, the opening's; the
        jr z,vcl0a              ; store's rows under C and D out till the opening's end (vo9): the new life's first
        ld hl,(camxw)           ; picture's cells by the CPU (msx/v9k/v9r.asm cell_up, CU_NST 0)
        ld (V9_CAM),hl
        ld hl,0
        ld (VS_CUNST),hl
        xor a
        ld (V9_CRDY),a
        ld (vcl_h),a
vcl0a:  ld a,(V9_VBL)
        ld (vo_t0),a
        ld a,(vbl_count)        ; the last picture shown (its upload done), 60 frames at most
        ld c,a
        ld b,60
vcl1:   ld a,(VO_RDY)
        or a
        jr z,vcl2
        ld a,(vbl_count)
        cp c
        jr z,vcl1
        ld c,a
        djnz vcl1
vcl2:   ld hl,VO_D              ; D: layer A's picture (not shown yet), its names on rows 0-26 (free in play)
        ld (vo_cd),hl
        call vo_comp
        call vo_bnam
        ld a,2                  ; every shown sprite on a masked cell (any cell not in the table), a whole copy
        call vo_umap
        call vo_mprep
        call vo_mfull
        call vcl_fw             ; in the V9990's blank: layer A on D, the table on the masked cells
        di
        call vo_ra0
        ei
        call vo_msat
        ld a,(vcl_m)            ; a new life: its $30 now (sd_life's, once the shutter is ready), the rows 3 frames after
        or a                    ; it (MAME: 1404, 1407; the sound goes out at the next VBL)
        jr z,vcl4
        ld a,030h
        call sfx
        ld b,2
vcl3:   push bc
        call vo_frame
        call vo_cstep
        pop bc
        djnz vcl3
vcl4:   xor a
        ld (vcl_k),a
vcl5:   call vo_frame
        ld a,(vcl_k)
        cp 30
        jr c,vcl_a
        jr z,vcl_c
        cp 60
        jr z,vcl_l
        sub 31                  ; the top's odd rows from 1, the bottom's even from 238
        add a,a
        add a,a
        ld c,a
        inc a
        call vo_shr
        ld a,c
        add a,3
        call vo_shr
        ld a,238
        sub c
        call vo_shr
        ld a,236
        sub c
        jr vcl_e
vcl_a:  add a,a                 ; the top's even rows from 0, the bottom's odd from 239
        add a,a
        ld c,a
        call vo_shr
        ld a,c
        add a,2
        call vo_shr
        ld a,239
        sub c
        call vo_shr
        ld a,237
        sub c
        jr vcl_e
vcl_c:  ld a,119
        call vo_shr
        ld a,120
        jr vcl_e
vcl_l:  ld a,117
        call vo_shr
        ld a,122
vcl_e:  call vo_shr
        ld a,(vcl_k)            ; the round's end: its $30 with the first rows
        ld c,a
        ld a,(vcl_m)
        or c
        jr nz,vcl6
        ld a,030h
        call sfx
vcl6:   call vo_cstep           ; (M1D) a new life: C's next half column behind the rows
        ld hl,vcl_k
        inc (hl)
        ld a,(hl)
        cp 61
        jr c,vcl5
        ld a,(vcl_m)
        or a
        jr nz,vcl7
        ld (VO_SPL),a           ; (COLQ empty again) the round's end: black till x_flow_go's restart. (M1E) The last rows'
        ld b,3                  ; frame and two more shown whole (all 240 rows black, every band at its line; M1D's last
vcl_r:  push bc                 ; dump had rows 117 and 122 open and no band: x_flow_go's shutdown stopped the V9990's
        call vo_frame           ; interrupts in mid-frame), then the display off in a blank, the backdrop black (as a new
        pop bc                  ; life's, vcl7), before that shutdown
        djnz vcl_r
        di
        ld a,8
        out (064h),a
        ld a,002h
        out (063h),a
        ld a,15
        out (064h),a
        ld a,VO_BLACK
        out (063h),a
        ei
        ret
vcl7:   ld a,(vbl_count)        ; a new life: its end's frame; the masked cells out of the cache, COLQ empty again
        ld (vo_t0),a
        call vo_inval
        xor a
        ld (VO_SPL),a
        call vo_frame           ; the display off (black, the backdrop black), held: no line's work, and the next picture's
        di                      ; upload leaves it off (msx/v9k/v9r.asm v9_irq); msx/game.asm then runs v9b_lopen
        ld a,8
        out (064h),a
        ld a,002h
        out (063h),a
        ld a,15
        out (064h),a
        ld a,VO_BLACK
        out (063h),a
        ld (v9_r8-1),a          ; (v9_r15: the play's backdrop again at its first upload after the opening)
        ld a,(vo_t0)
        or 80h
        ld (V9_HOLD),a
        ei
vcl8:   ld a,(vcl_h)            ; (M1D) C's last half columns (display off), then C whole; the store's rows under C and D
        cp 132                  ; come back at the opening's end (vo9; M1C's vo_store here took 20 frames of the black)
        jr nc,vcl9
        call vo_cstep
        jr vcl8
vcl9:   ld a,1
        ld (V9_CRDY),a
        jp lc_back              ; (M1I) the death's last picture's counts back: the gate's decisions left in sd_life's
                                ; tick read them, as test ROM 31's (msx/v9k/v9gate.asm g_lines, gg_on)
vo_cstep:                       ; (M1D) a new life's closing: C's next quarter column (vcl_h 0-131: column vcl_h / 4, rows
        ld a,(vcl_m)            ; 7 q to 7 q + 6), at most 7 LMMM a frame behind the rows (run A: half columns, 14, made
        or a                    ; a step a frame late now and then); none at the round's end
        ret z
        ld a,(vcl_h)
        cp 132
        ret nc
        inc a
        ld (vcl_h),a
        dec a
        ld c,a
        srl a
        srl a
        ld (vo_c0),a
        inc a
        ld (vo_c1),a
        ld a,c
        and 3
        ld c,a
        add a,a
        add a,a
        add a,a
        sub c
        ld (vo_r0),a
        add a,7
        ld (vo_r1),a
        ld hl,VO_C
        ld (vo_cd),hl
        jp vo_cmpr
vo_shr:                         ; (M1C) A = an arcade row (0-239) closed: the window's line A - 28 (none above it); C kept
        sub 28
        ret c
        push bc
        call vo_shut
        pop bc
        ret
vo_shut:                        ; (M1C) A = a display line closed: D's line black (LMMV pixel 1), then that line of each
        ld (vo_y),a             ; listed sprite's masked cell clear (LMMV 0); vo_copy's reverse
        call vo_cb0
        ld a,(vo_y)
        ld l,a
        ld h,VO_D/256
        ld (vo_cb+6),hl         ; DY
        ld a,1
        ld (vo_cb+9),a          ; NX 256
        ld (vo_cb+10),a         ; NY 1
        ld hl,VO_ONE
        ld (vo_cb+16),hl        ; FC
        ld a,20h
        call vo_go
        ld hl,VO_SPL
        ld a,(hl)
        or a
        ret z
        ld b,a
        inc hl
vsh1:   push bc
        push hl
        ld a,(vo_y)             ; its line on this one: y - (Y + 1), 0-15
        sub (hl)
        dec a
        cp 16
        jr nc,vsh2
        ld c,a
        inc hl
        ld a,(hl)               ; its cell, its masked cell (its own: none found, shown whole)
        inc hl
        cp (hl)
        jr z,vsh2
        ld a,(hl)
        push af
        call vo_cb0
        pop af
        call vo_cxy
        ld (vo_cb+4),hl         ; DX, DY
        ld (vo_cb+6),de
        ld a,16
        ld (vo_cb+8),a          ; NX 16
        ld a,1
        ld (vo_cb+10),a         ; NY 1
        ld a,20h                ; LMMV, FC 0
        call vo_go
vsh2:   pop hl
        inc hl
        inc hl
        inc hl
        pop bc
        djnz vsh1
        ret
vo_mfull:                       ; (M1C) each listed sprite's masked cell its whole cell (LMMM 16 x 16): the same picture
        ld hl,VO_SPL
        ld a,(hl)
        or a
        ret z
        ld b,a
        inc hl
vmf1:   push bc
        push hl
        inc hl
        ld a,(hl)               ; its cell
        inc hl
        ld b,(hl)               ; its masked cell
        cp b
        jr z,vmf2
        push bc
        push af
        call vo_cb0
        pop af
        ld c,0
        call vo_cxy
        ld (vo_cb),hl           ; SX, SY
        ld (vo_cb+2),de
        pop bc
        ld a,b
        ld c,0
        call vo_cxy
        ld (vo_cb+4),hl         ; DX, DY
        ld (vo_cb+6),de
        ld a,16
        ld (vo_cb+8),a          ; NX, NY 16
        ld (vo_cb+10),a
        ld a,40h
        call vo_go
vmf2:   pop hl
        inc hl
        inc hl
        inc hl
        pop bc
        djnz vmf1
        ret
vo_inval:                       ; (M1C) the listed masked cells out of the cache (msx/v9k/v9r.asm slot_of: SLOTKEY, KEYMAP):
        ld hl,VO_SPL            ; their keys sent again when next wanted
        ld a,(hl)
        or a
        ret z
        ld b,a
        inc hl
vin1:   push bc
        inc hl
        ld a,(hl)               ; its cell
        inc hl
        cp (hl)
        ld a,(hl)               ; its masked cell
        inc hl
        push hl
        jr z,vin2
        ld l,a
        ld h,0
        add hl,hl
        ld de,SLOTKEY
        add hl,de
        ld e,(hl)
        ld (hl),0FFh
        inc hl
        ld d,(hl)
        ld (hl),0FFh
        ld a,d
        inc a
        jr z,vin2
        ld hl,KEYMAP
        add hl,de
        ld (hl),0
vin2:   pop hl
        pop bc
        djnz vin1
        ret
vo_bnam:                        ; (M1C) vo_bmap's names only: layer A's name rows 0-26 on D (row r, column c: VO_DPAT + 32 r
        ld a,7                  ; + c)
        ld de,0C000h
        ld hl,VO_DPAT
        ld b,V9_NROWS
vbn1:   push bc
        push af
        call vo_wadr
        ld bc,32*256+060h
vbn2:   out (c),l
        out (c),h
        inc l
        djnz vbn2
        ld a,l
        or a
        jr nz,vbn3
        inc h
vbn3:   ld a,e
        add a,128
        ld e,a
        jr nc,vbn4
        inc d
vbn4:   pop af
        pop bc
        djnz vbn1
        ret
; --- (M1C) a new life's opening, the arcade's after a continue (player_restart $3D78: shutter_open; MAME: black 1467-1482,
; its $30 at 1481, the rows from 1483 as the round's): msx/game.asm after the new life's first picture (V9_HOLD from
; v9b_lclose: the display off). v9b_open's steps without READY?: the $30 14 frames after the closing's end, then its shutter.
v9b_lopen:
        call lc_keep            ; (M1I) the new life's first picture's counts kept (vo_umap, vo_store use LINECNT's RAM)
        ld a,(vbl_count)        ; 1. the picture's upload (the display off), 60 frames at most
        ld c,a
        ld b,60
vlo1:   ld a,(VO_RDY)
        or a
        jr z,vlo2
        ld a,(vbl_count)
        cp c
        jr z,vlo1
        ld c,a
        djnz vlo1
vlo2:   ld a,(V9_HOLD)          ; the closing's end
        and 7Fh
        ld (vo_t0),a
        ld a,1
        ld (vo_life),a
        di                      ; 2. as v9b_open's: the V9990's interrupts off, R#17-R#25 kept, layer A on D
        ld a,9
        out (064h),a
        xor a
        out (063h),a
        ld a,7
        out (066h),a
        ld hl,vo_rgk
        ld de,vo_rg
        ld bc,9
        ldir
        ld hl,(nxreg)
        ld (vo_rg+2),hl
        ld hl,(nxreg+2)
        ld (vo_rg+6),hl
        call vo_ra0
        ei
        ld a,2                  ; any cell not in the table (vo_inval at the end)
        call vo_umap
        call vo_bmap            ; D black, every sprite hidden
        ld b,082h               ; the display on: black
        call vo_r8
        ld a,(V9_CRDY)          ; (M1D) C made by the closing for this camera: kept (else made now)
        or a
        jr z,vlo2a
        ld hl,(camxw)
        ld de,(V9_CAM)
        or a
        sbc hl,de
        jr z,vlo2b
vlo2a:  ld hl,VO_C
        ld (vo_cd),hl
        call vo_comp
vlo2b:  xor a
        ld (V9_CRDY),a
        call vo_mprep
        call vo_msat            ; the table on the masked cells (blank)
        di                      ; the hold off, IEV and IEH (C2): the bands
        xor a
        ld (V9_HOLD),a
        ld a,7
        out (066h),a
        ld a,9
        out (064h),a
        ld a,3
        out (063h),a
        ei
        ld e,20                 ; the $30 14 frames after the closing's end (20 frames at most)
vlo3:   ld a,(vbl_count)
        ld hl,vo_t0
        sub (hl)
        and 7Fh
        cp 14
        jp nc,vo_sh0
        ld b,1
        call vo_wait
        dec e
        jr nz,vlo3
        jp vo_sh0
vo_rdy: db 4,24,11, 0,15,4      ; READY?'s green and edge (5 bits: MAME's 34, 195, 90 and 0, 123, 34)
vo_rgk: db V9_SCROLL_Y&255,V9_SCROLL_Y/256,0,0, V9_SCROLL_YB&255,V9_SCROLL_YB/256,0,0, 0Ch
                                ; (TM1) R#17-R#25 as msx/v9k/v9r.asm rg_p1 (the x scrolls from nxreg at v9b_open)
vo_ra0:                         ; (TM3C) R#17-R#20 0: layer A's view on D (its name rows 0-26 from x 0); interrupts off
        ld a,17
        out (064h),a
        xor a
        out (063h),a
        out (063h),a
        out (063h),a
        out (063h),a
        ret
vb_palw:                        ; (TM2A) B bytes from HL into the palette from R#14 = A, in the vertical blank: VR's rise
        ld c,a                  ; (the display's end), then 16 lines (HR's rises: display line 228); the interrupts off
        ld a,i                  ; meanwhile and put back as they were; every wait capped (VR ~0.2 s, a line 256 polls).
        push af                 ; (msx/v9k/v9r.asm vbpw's twin: this bank's code calls no page-0 routine)
        di
        push bc
        ld de,0
vbp0:   in a,(065h)             ; VR 0, then VR 1
        and 40h
        jr z,vbp1
        dec de
        ld a,d
        or e
        jr nz,vbp0
        jr vbp4
vbp1:   in a,(065h)
        and 40h
        jr nz,vbp2
        dec de
        ld a,d
        or e
        jr nz,vbp1
        jr vbp4
vbp2:   ld d,16
vbp3:   ld e,0
vbp3a:  in a,(065h)             ; a line: HR 0, then HR 1
        and 20h
        jr z,vbp3b
        dec e
        jr nz,vbp3a
        jr vbp4
vbp3b:  in a,(065h)
        and 20h
        jr nz,vbp3c
        dec e
        jr nz,vbp3b
        jr vbp4
vbp3c:  dec d
        jr nz,vbp3
vbp4:   pop bc
        ld a,14
        out (064h),a
        ld a,c
        out (063h),a
        ld c,061h
        otir
        pop af
        ret po
        ei
        ret

vo_phase:                       ; C = the set's line above the centre: MAME's shutter, 4 lines a side the first frame, 2
        ld a,c                  ; each after, 60 a side (the arcade's 240 lines: 29 frames), those outside layout A's
        add a,32                ; window (the arcade's lines 28-239) left out; below the centre the line 183 - A
        ld (vo_line),a          ; (vo_line: the line + 32)
        ld a,60
        ld (vo_left),a
        ld a,4
        ld (vo_n),a
vop1:   call vo_frame
        ld a,(vo_n)
        ld b,a
vop2:   ld a,(vo_left)
        or a
        ret z
        dec a
        ld (vo_left),a
        push bc
        ld a,(vo_line)
        sub 32
        call nc,vo_copy         ; (above the window: none)
        ld a,(vo_line)
        ld c,a
        ld a,215
        sub c                   ; (183 - the line)
        cp 212
        call c,vo_copy
        pop bc
        ld a,(vo_line)
        sub 2
        ld (vo_line),a
        djnz vop2
        ld a,2
        ld (vo_n),a
        jr vop1
vo_frame:                       ; the V9990's next frame (V9_VBL, its VI: msx/v9k/v9r.asm v9_irq); 0.1 s at most
        ld a,(vbl_count)
        ld c,a
        ld b,6
vof1:   ld a,(V9_VBL)
        ld hl,vo_t
        cp (hl)
        jr nz,vof2
        ld a,(vbl_count)
        cp c
        jr z,vof1
        ld c,a
        djnz vof1
        ld a,(V9_VBL)
vof2:   ld (vo_t),a
        ret
; --- (F16) C and D lie on the store (msx/v9k/v9r.asm st_line: rows of 16 keys from layer A's line V9_ST_Y1; C's lines 256-467
; and D's 512-723 hit keys 0-223 and 256-479, the shots', the bullets' and the enemies' first cells: T16's play showed them as
; garbage and flat blocks). After the shutter, each of those keys is sent again from its blob as st_load sends it at the
; set-up (cell_send: flipped as it goes), a line at a time with the interrupts off (the V9990's blank writes VRAM too).
VS_NSWAP: equ 3E00h             ; msx/v9k/v9r.asm NSWAP (256: each byte with its nibbles swapped) and cblob (4: the cell
VS_CBLOB: equ 38E0h             ; blobs' first banks: m2a's 16), in the renderer's RAM (page 0 here, as in play)
vs_x:     equ VC_V+102          ;   a key's x in bytes (0-120)
vs_f:     equ VC_V+103          ;   its flips (bit 0 Y, bit 1 X)
vs_a:     equ VC_V+104          ;   word: its first line's A15-A8, A18-A16
        if (VO_C < V9_ST_Y1) | (VO_D < VO_C+212) | (VO_D+212 > 1536) | (V9_ST_Y1 & 15)
        error "msx/v9k/v9boot.asm: vo_store expects C and D on the store's first area, C first (lines V9_ST_Y1-1535)"
        endif
VS_KC0:   equ (VO_C-V9_ST_Y1)/16*16
VS_KC1:   equ (VO_C+212-V9_ST_Y1+15)/16*16
VS_KD0:   equ (VO_D-V9_ST_Y1)/16*16
VS_KD1:   equ (VO_D+212-V9_ST_Y1+15)/16*16
        if (VS_KD1 > V9_NSTORE) | (VS_KD1 > 16*V9_ST_R1)
        error "msx/v9k/v9boot.asm: D's rows pass the store's keys"
        endif
VS_RAM:   equ 3D00h             ; msx/v9k/v9r.asm LINECNT (256, rebuilt every picture): vs_key runs there (from this bank,
                                ; on the R800's slow cartridge reads, the 448 keys took 0.85 s)
LC_SAVE:  equ 2F80h             ; (M1I) 256: LINECNT kept through a new life's closing and through its opening: GWORK (the
                                ; gate's work) and msx/v9k/v9ovf.asm OBJB (the overflow rule's boxes), each written before
                                ; it is read, in a decision and in a picture
                                ; (a number: v9ram.inc comes further down; msx/v9k/v9gate.asm checks GWORK)
lc_keep:                        ; (M1I) LINECNT into LC_SAVE
        ld hl,LINECNT
        ld de,LC_SAVE
        jr lck1
lc_back:                        ; (M1I) LC_SAVE into LINECNT
        ld hl,LC_SAVE
        ld de,LINECNT
lck1:   ld bc,256
        ldir
        ret
vo_store:
        ld a,(sh_8)
        push af
        ld hl,vs_key
        ld de,VS_RAM
        ld bc,vs_kend-vs_key
        ldir
        ld a,(v9_hstk)          ; (m2d) the loaded map's: the keys' bank, the store's first row (VS_KC0 to VS_KD1 as
        ld (VS_RAM+vsk_stk+1-vs_key),a  ; their equates, from its V9_ST_Y1: rows of 16 from a multiple of 16)
        ld hl,(MV_AT+MTV_mp_sy1)
        push hl
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        srl h
        rra
        ld (VS_RAM+vsk_sy+1-vs_key),a
        pop hl                  ; V9_ST_Y1 again
        push hl
        ld de,VO_C
        ex de,hl
        or a
        sbc hl,de               ; VO_C - V9_ST_Y1
        ld de,224               ; (212 lines + 15) / 16 x 16
        ex de,hl
        add hl,de
        ex de,hl
        call vs_keys
        pop de
        ld hl,VO_D
        or a
        sbc hl,de
        ld de,224
        ex de,hl
        add hl,de
        ex de,hl
        call vs_keys
        pop af
        jp map8
vs_keys:                        ; HL = the first key, DE = past the last
        push hl
        push de
        call VS_RAM             ; vs_key
        pop de
        pop hl
        inc hl
        ld a,l
        cp e
        jr nz,vs_keys
        ld a,h
        cp d
        jr nz,vs_keys
        ret
vs_key:                         ; HL = a key (msx/v9k/v9r.asm st_key, st_line, cell_send)
        push hl
        add hl,hl               ; its word (cell id x 4 + flips): the head's bank V9_STK_B + 2k / 8192
        ld a,h
        rlca
        rlca
        rlca
        and 7
vsk_stk: add a,V9H_BANK+V9_STK_B  ; (m2d) vo_store writes the loaded map's
        call map8
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop hl
        ld a,l                  ; x = (k mod 16) x 8
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld (vs_x),a
        srl h                   ; the row's line / 16: V9_ST_Y1 / 16 + k / 16 (Q); the line's address Q x 2048
        rr l
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
vsk_sy: add a,V9_ST_Y1/16      ; (m2d) vo_store writes the loaded map's
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld (vs_a),hl            ; L = A15-A8, H = A18-A16
        ld a,e
        and 3
        ld (vs_f),a
        srl d                   ; DE = the cell id: blob id / 512, bank + (id / 64) mod 8, at 8000h + (id mod 64) x 128
        rr e
        srl d
        rr e
        ld a,d
        rrca
        and 0Fh                 ; (m2a) 16 blobs at most
        ld l,a
        ld h,0
        ld bc,VS_CBLOB
        add hl,bc
        ld b,(hl)
        ld a,e
        rlca
        rlca
        and 3
        ld c,a
        ld a,d
        and 1
        add a,a
        add a,a
        or c
        add a,b
        call map8
        ld a,e
        and 03Fh
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,08000h
        add hl,de
        ld a,(vs_f)
        rrca
        jr nc,vsk0
        ld de,15*8              ; flip Y: from its last line up
        add hl,de
vsk0:   ld c,0                  ; C = the place's line 0-15
vsk1:   push bc
        di
        xor a                   ; R#0-R#2: (line & 1) x 128 + x, A15-A8 + line / 2, A18-A16
        out (064h),a
        ld a,c
        rrca
        and 080h
        ld b,a
        ld a,(vs_x)
        or b
        out (063h),a
        ld a,c
        srl a
        ld b,a
        ld a,(vs_a)
        add a,b
        out (063h),a
        ld a,(vs_a+1)
        out (063h),a
        ld a,(vs_f)
        bit 1,a
        jr nz,vsk2
        ld bc,8*256+060h
        otir
        jr vsk4
vsk2:   push de                 ; flip X: the line's bytes from its last, their nibbles swapped
        ld de,7
        add hl,de
        ld d,VS_NSWAP/256
        ld b,8
vsk3:   ld e,(hl)
        ld a,(de)
        out (060h),a
        dec hl
        djnz vsk3
        ld de,9
        add hl,de
        pop de
vsk4:   ei
        ld a,(vs_f)
        rrca
        jr nc,vsk5
        ld de,-16               ; flip Y: the line above
        add hl,de
vsk5:   pop bc
        inc c
        ld a,c
        cp 16
        jr nz,vsk1
        ret
vs_kend:                        ; (relative jumps only: it runs at VS_RAM)
        if vs_kend-vs_key > 256
        error "msx/v9k/v9boot.asm: vs_key passes LINECNT's 256 bytes"
        endif

vo_copy:                        ; (TM3C) A = a display line: D's from C's (LMMM), then each shown sprite's line there from
        ld (vo_y),a             ; its cell into its masked cell (LMMM)
        call vo_cb0
        ld a,(vo_y)
        ld l,a
        ld h,VO_C/256
        ld (vo_cb+2),hl         ; SY
        ld h,VO_D/256
        ld (vo_cb+6),hl         ; DY
        ld a,1
        ld (vo_cb+9),a          ; NX 256
        ld (vo_cb+10),a         ; NY 1
        ld a,40h
        call vo_go
        ld hl,VO_SPL
        ld a,(hl)
        or a
        ret z
        ld b,a
        inc hl
voc1:   push bc
        push hl
        ld a,(vo_y)             ; its line on this one: y - (Y + 1), 0-15
        sub (hl)
        dec a
        cp 16
        jr nc,voc2
        ld c,a
        inc hl
        ld a,(hl)               ; its cell
        inc hl
        ld b,(hl)               ; its masked cell (its own: none found, shown whole)
        cp b
        jr z,voc2
        push bc
        call vo_cxy
        ld (vo_cb),hl           ; SX, SY
        ld (vo_cb+2),de
        pop bc
        ld a,b
        call vo_cxy
        ld (vo_cb+4),hl         ; DX, DY
        ld (vo_cb+6),de
        ld hl,16
        ld (vo_cb+8),hl         ; NX 16
        ld l,1
        ld (vo_cb+10),hl        ; NY 1
        xor a
        ld (vo_cb+12),a         ; ARG
        ld h,a
        ld l,a
        ld (vo_cb+16),hl        ; FC, BC
        ld (vo_cb+18),hl
        ld a,40h
        call vo_go
voc2:   pop hl
        inc hl
        inc hl
        inc hl
        pop bc
        djnz voc1
        ret
vo_cb0: ld hl,vo_cb             ; the command's 21 bytes zeroed
        ld b,21
vcb1:   ld (hl),0
        inc hl
        djnz vcb1
        ret
vo_go:  ld (vo_cb+20),a         ; OP (every register of the command written before it: TM3C, the FPGA V9990s)
        ld a,0Ch
        ld (vo_cb+13),a         ; LOP: the source
        ld hl,000FFh
        ld (vo_cb+14),hl        ; WM: layer A's half alone (HV1: every one of these goes to DX 0-255)
        call vo_ce              ; (the engine idle)
        di
        ld a,32
        out (064h),a
        ld hl,vo_cb
        ld bc,21*256+063h
        otir
        ei
vo_ce:                          ; (RH2) CE polled for at most 65,536 reads (about 160 ms), as the renderer's waits
        ld de,0
voce1:  in a,(065h)
        rrca
        ret nc
        dec de
        ld a,d
        or e
        jr nz,voce1
        ret
vo_r8:  di                      ; R#8 = B
        ld a,8
        out (064h),a
        ld a,b
        out (063h),a
        ei
        ret
vo_wait:                        ; B frames of vbl_count
        ld a,(vbl_count)
        ld c,a
vow1:   ld a,(vbl_count)
        cp c
        jr z,vow1
        djnz vo_wait
        ret
vo_txt:                         ; (TM3C) HL -> a text (x / 2, its line, the bytes a row; 8 rows), A = the display line of
        dec a                   ; its first row: sprites of 16 x 16 from the entry vo_ns on (free cache cells (vo_cell), bank 3:
        ld (vo_y),a             ; pens 15 and 11 into its pixels 14 and 15, the rest 0; a cell's line k on the line Y + 1
        ld a,(hl)               ; + k), as test ROM 27's B-mode text over D's black
        add a,a
        ld (vo_x),a
        inc hl
        inc hl
        ld a,(hl)
        ld (vo_nx),a
        inc hl
        ld (vo_w),hl
        xor a
        ld (vo_tc),a
vtx1:   ld a,(vo_tc)            ; this sprite's bytes in a row: those past 8 x it, 8 at most
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,(vo_nx)
        sub c
        ret z
        ret c
        cp 8
        jr c,vtx2
        ld a,8
vtx2:   ld (vo_r),a
        call vo_cell            ; its cell (none: no more sprites)
        ret c
        ld (vo_sx),a
        ld c,0
vtx3:   push bc                 ; its line C
        ld a,(vo_sx)
        call vo_cadr
        pop bc
        push bc
        ld b,8
        ld a,c
        cp 8
        jr nc,vtx6              ; (lines 8-15: 0)
        ld hl,(vo_w)            ; the text's row C, from 8 x the sprite
        ld a,(vo_nx)
        ld e,a
        ld d,0
        inc c
vtx4:   dec c
        jr z,vtx4a
        add hl,de
        jr vtx4
vtx4a:  ld a,(vo_tc)
        add a,a
        add a,a
        add a,a
        ld e,a
        add hl,de
        ld a,(vo_r)
        ld c,a
vtx5:   ld a,(hl)               ; (vo_lut: two pens into two pixels)
        push hl
        ld hl,vo_lut
        add a,l
        ld l,a
        adc a,h
        sub l
        ld h,a
        ld a,(hl)
        pop hl
        out (060h),a
        inc hl
        dec b
        dec c
        jr nz,vtx5
        inc b
        dec b
        jr z,vtx7
vtx6:   xor a
        out (060h),a
        djnz vtx6
vtx7:   pop bc
        inc c
        ld a,c
        cp 16
        jr c,vtx3
        ld a,(vo_ns)            ; its table entry: Y, the cell, x + 16 x it, bank 3 in front
        add a,a
        add a,a
        ld e,a
        ld d,0FEh
        ld a,3
        call vo_wadr
        ld a,(vo_y)
        out (060h),a
        ld a,(vo_sx)
        out (060h),a
        ld a,(vo_tc)
        add a,a
        add a,a
        add a,a
        add a,a
        ld hl,vo_x
        add a,(hl)
        out (060h),a
        ld a,0C0h
        out (060h),a
        ld hl,vo_ns
        inc (hl)
        ld hl,vo_tc
        inc (hl)
        jp vtx1
vo_lut:                         ; (TM3C) a text's byte (two pens) into a cell's (two pixels): 15 -> 14, 11 -> 15, the rest 0
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 0F0h,0F0h,0F0h,0F0h,0F0h,0F0h,0F0h,0F0h,0F0h,0F0h,0F0h,0FFh,0F0h,0F0h,0F0h,0FEh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,00h,0Fh,00h,00h,00h,0Eh
        db 0E0h,0E0h,0E0h,0E0h,0E0h,0E0h,0E0h,0E0h,0E0h,0E0h,0E0h,0EFh,0E0h,0E0h,0E0h,0EEh

vo_bmap:                        ; (TM3C) layer A's name rows 0-26 on D (row r, column c: pattern VO_DPAT + 32 r + c), D
        ld a,7                  ; black (pixel 1), every sprite hidden, the texts' sprites from entry 0
        ld de,0C000h
        ld hl,VO_DPAT
        ld b,V9_NROWS
vbm1:   push bc
        push af
        call vo_wadr
        ld bc,32*256+060h
vbm2:   out (c),l
        out (c),h
        inc l
        djnz vbm2
        ld a,l
        or a
        jr nz,vbm2a
        inc h
vbm2a:  ld a,e
        add a,128
        ld e,a
        jr nc,vbm3
        inc d
vbm3:   pop af
        pop bc
        djnz vbm1
        call vo_cb0
        ld a,VO_D/256
        ld (vo_cb+7),a          ; DY
        ld a,1
        ld (vo_cb+9),a          ; NX 256
        ld a,212
        ld (vo_cb+10),a         ; NY
        ld hl,VO_ONE
        ld (vo_cb+16),hl        ; FC
        ld a,20h                ; LMMV
        call vo_go
        xor a
        ld (vo_ns),a
        ld a,3
        ld de,0FE00h
        call vo_wadr
        ld b,125
vbm4:   ld a,0E0h               ; (msx/v9k/v9r.asm sat_hide's)
        out (060h),a
        xor a
        out (060h),a
        out (060h),a
        ld a,10h
        out (060h),a
        djnz vbm4
        ret

vo_comp:                        ; (TM3C) C: layer A as the picture shows it, from its tiles (map 1's columns from the
        xor a                   ; stream, as msx/v9k/v9r.asm cq_layer reads them; its scenes put no object into layer A),
        ld (vo_c0),a            ; (M1D: every column and row; vo_cmpr: columns vo_c0 to vo_c1 - 1, rows vo_r0 to vo_r1 - 1)
        ld (vo_r0),a
        ld a,33
        ld (vo_c1),a
        ld a,V9_NROWS
        ld (vo_r1),a
vo_cmpr:
        ld a,(sh_8)
        push af                 ; each tile's part in the window by LMMM: world column camxw / 8 + t at x 8 t - camxw mod
        ld hl,(camxw)           ; 8, name row r (36 + r) at y 8 r - 4 (SCAY 292)
        ld a,l
        and 7
        ld (vo_fx),a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld (vo_w),hl
        ld a,(vo_c0)
        ld (vo_tc),a
vcm1:   ld a,(vo_tc)            ; the tile column's x, its source's x offset and its width
        or a
        jr nz,vcm2
        ld a,(vo_fx)
        ld (vo_sx),a
        neg
        add a,8
        ld (vo_nx),a
        xor a
        ld (vo_x),a
        jr vcm4
vcm2:   cp 32
        jr nz,vcm3
        ld a,(vo_fx)
        or a
        jp z,vcm9               ; (x 0: column 32 not shown)
        ld (vo_nx),a
        neg
        ld (vo_x),a
        xor a
        ld (vo_sx),a
        jr vcm4
vcm3:   add a,a
        add a,a
        add a,a
        ld hl,vo_fx
        sub (hl)
        ld (vo_x),a
        xor a
        ld (vo_sx),a
        ld a,8
        ld (vo_nx),a
vcm4:   ld hl,(vo_w)            ; its names: the stream's column (world column - V9_FC_C0), bank V9P_BANK + V9_FC_B + it /
        ld a,(vo_tc)            ; V9_COLS_PB at (it mod V9_COLS_PB) x 2 x V9_NROWS
        ld e,a
        ld d,0
        add hl,de
        ld de,V9_FC_C0
        or a
        sbc hl,de
        jp c,vcm8               ; (not in the stream: not in the rings either)
        ld de,V9_FC_N
        or a
        sbc hl,de
        jp nc,vcm8
        add hl,de
        ld a,V9P_BANK+V9_FC_B
        ld de,V9_COLS_PB
vcm5:   or a
        sbc hl,de
        jr c,vcm6
        inc a
        jr vcm5
vcm6:   add hl,de
        push af
        ld de,2*V9_NROWS
        call V9R_AT+18          ; (msx/v9k/v9r.asm mul16: HL = L x DE)
vcm_mr:                         ; (m2r2) its return: msx/v9k/v9text.asm's m2m tells this call from the HUD's (a label)
        ld de,08000h
        add hl,de
        pop af
        call map8
        xor a
        ld (vo_r),a
vcm7:   ld e,(hl)               ; row r's name: SX = (n mod 32) x 8 + the offset, SY = (n / 32) x 8 (+ 4 on row 0)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld a,(vo_r)             ; (M1D) rows vo_r0 to vo_r1 - 1 only
        ld hl,vo_r0
        cp (hl)
        jr c,vcm7s
        inc hl
        cp (hl)
        jr nc,vcm7s
        ld a,e
        and 31
        add a,a
        add a,a
        add a,a
        ld hl,vo_sx
        add a,(hl)
        ld l,a
        ld h,0
        ld (vo_cb),hl
        ld a,e
        and 0E0h
        ld e,a
        srl d
        rr e
        srl d
        rr e
        ld a,(vo_r)
        or a
        jr nz,vcm7a
        inc de
        inc de
        inc de
        inc de
vcm7a:  ld (vo_cb+2),de
        ld a,(vo_x)
        ld l,a
        ld h,0
        ld (vo_cb+4),hl         ; DX
        ld a,(vo_r)             ; DY = C's + 8 r - 4 (row 0: its lines 4-7 at 0), NY 8 (4)
        or a
        ld b,4
        ld hl,(vo_cd)           ; (M1C) C's or D's first line
        jr z,vcm7b
        add a,a
        add a,a
        add a,a
        sub 4
        ld l,a
        ld b,8
vcm7b:  ld (vo_cb+6),hl
        ld a,(vo_nx)
        ld l,a
        ld h,0
        ld (vo_cb+8),hl         ; NX
        ld l,b
        ld (vo_cb+10),hl        ; NY
        xor a
        ld (vo_cb+12),a         ; ARG
        ld l,a
        ld (vo_cb+16),hl        ; FC, BC
        ld (vo_cb+18),hl
        ld a,40h
        call vo_go
vcm7s:  pop hl
        ld a,(vo_r)
        inc a
        ld (vo_r),a
        cp V9_NROWS
        jp c,vcm7
vcm8:   ld a,(vo_tc)
        inc a
        ld (vo_tc),a
        ld hl,vo_c1
        cp (hl)
        jp c,vcm1
vcm9:   pop af
        jp map8

vo_umap:                        ; (TM3C) VO_USE, the cells in use: the HUD's (V9_HUD_SLOT0 on, its blocks' pairs) always;
        ld c,a                  ; A 1: also the cache's with a key (SLOTKEY) and every cell of the picture's table
        ld hl,VO_USE            ; (SATBUF); vo_cell takes the free ones from V9_HUD_SLOT0 - 1 down
        xor a
vum0:   ld (hl),a
        inc l
        jr nz,vum0
        ld l,V9_HUD_SLOT0
        ld b,256-V9_HUD_SLOT0
vum1:   ld (hl),1
        inc l
        djnz vum1
        ld a,V9_HUD_SLOT0-1
        ld (vo_fc),a
        ld a,c
        or a
        ret z
        ld hl,SATBUF+1
        ld b,125
vum2:   ld e,(hl)
        ld d,VO_USE/256
        ld a,1
        ld (de),a
        inc hl
        inc hl
        inc hl
        inc hl
        djnz vum2
        ld a,c                  ; (M1C) 2: the cache's cells with a key free too (the closing shutter's:
        cp 2                    ; vo_inval after it, or a restart)
        ret z
        ld hl,VO_USE
        ld de,SLOTKEY+1
        ld b,V9_HUD_SLOT0
vum3:   ld a,(de)
        inc a
        jr z,vum4
        ld (hl),1
vum4:   inc hl
        inc de
        inc de
        djnz vum3
        ret
vo_cell:                        ; (TM3C) A = a free cell from vo_fc down, marked in use; C when none is left
        ld a,(vo_fc)
        ld l,a
        ld h,VO_USE/256
        inc l
vce1:   dec l
        ld a,l
        cp 0FFh
        scf
        ret z
        ld a,(hl)
        or a
        jr nz,vce1
        ld (hl),1
        ld a,l
        dec a
        ld (vo_fc),a
        ld a,l
        or a                    ; NC
        ret

vo_mprep:                       ; (TM3C) the shutter's sprites (in READY?'s time): each entry the picture shows (SATBUF)
        ld hl,VO_SPL+1          ; gets a masked cell (vo_cell), blank, its lines copied in as the shutter opens them
        ld (vo_lp),hl           ; (vo_copy); VO_SPL lists them in the table's order (with no cell left, its own: shown
        xor a                   ; whole)
        ld (VO_SPL),a
        ld hl,SATBUF
        ld b,125
vmp5:   push bc
        push hl
        call vo_shown
        jr c,vmp9
        ld a,(hl)               ; Y, its cell
        inc hl
        ld c,(hl)
        ld de,(vo_lp)
        ld (de),a
        inc de
        ld a,c
        ld (de),a
        inc de
        ld (vo_lp),de
        push bc
        call vo_cell
        pop bc
        jr nc,vmp7
        ld a,c
        jr vmp8
vmp7:   push af
        call vo_cclr
        pop af
vmp8:   ld de,(vo_lp)
        ld (de),a
        inc de
        ld (vo_lp),de
        ld hl,VO_SPL
        inc (hl)
vmp9:   pop hl
        ld de,4
        add hl,de
        pop bc
        djnz vmp5
        ret

vo_msat:                        ; (TM3C) the texts away: the picture's table (SATBUF) with each shown entry on its masked
        ld a,3                  ; cell (blank yet: the screen stays black)
        ld de,0FE00h
        call vo_wadr
        ld hl,SATBUF
        ld de,VO_SPL+3
        ld b,125
vms1:   push bc
        call vo_shown
        ld a,(hl)
        out (060h),a
        inc hl
        ld a,(hl)
        jr c,vms2
        ld a,(de)
        inc de
        inc de
        inc de
vms2:   out (060h),a
        inc hl
        ld a,(hl)
        out (060h),a
        inc hl
        ld a,(hl)
        out (060h),a
        inc hl
        pop bc
        djnz vms1
        ret

vo_shown:                       ; (TM3C) HL = a table entry (kept): NC when the picture shows it (Y not 211-239, as
        ld a,(hl)               ; msx/v9k/v9comp.asm's rule of test ROM 27; not disabled)
        sub 211
        cp 240-211
        ret c
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        dec hl
        dec hl
        dec hl
        and 10h
        ret z
        scf
        ret

vo_cclr:                        ; (TM3C) A = a cell: blank (LMMV 16 x 16, 0)
        push af
        call vo_cb0
        pop af
        ld c,0
        call vo_cxy
        ld (vo_cb+4),hl
        ld (vo_cb+6),de
        ld a,16
        ld (vo_cb+8),a
        ld (vo_cb+10),a
        ld a,20h
        jp vo_go
vo_cxy:                         ; (TM3C) A = a cell, C = its line: HL = its x, DE = its line in layer A's space (msx/v9k/
        ld b,a                  ; v9r.asm cell_up's: (A mod 16) x 16, 1536 + (A / 16) x 16 + C)
        and 0Fh
        add a,a
        add a,a
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld a,b
        and 0F0h
        add a,c
        ld e,a
        ld d,1536/256
        ret
vo_cadr:                        ; (TM3C) A = a cell, C = its line: the write address of its 8 bytes (30000h + (A mod 16)
        ld b,a                  ; x 8 + (A / 16) x 2048 + C x 128)
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld e,a
        ld a,c
        rrca
        and 80h
        or e
        ld e,a
        ld a,b
        and 0F0h
        rrca
        ld d,a
        ld a,c
        srl a
        add a,d
        ld d,a
        ld a,3
vo_wadr:                        ; (TM3C) the VRAM write address A:DE (A = bits 18-16), the run whole; the interrupts on
        push af                 ; after
        di
        xor a
        out (064h),a
        ld a,e
        out (063h),a
        ld a,d
        out (063h),a
        pop af
        out (063h),a
        ei
        ret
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
        call v9b_ilh            ; (HW59) V9_ILH after it, then v9b_ram0
        push af
        call v9b_rclr           ; (K3v) the renderer's state for the round (msx/v9k/v9hud.asm)
        call V9R_AT+9           ; v9_round
vbi_r:                          ; (m2r2) its return: map 2's m2r (msx/v9k/v9text.asm fl_pic) knows it by this address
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
        push hl                 ; (RH2, F2: v9_irq uses neither IX, IY nor the shadow registers: it now comes in during
        in a,(0A8h)             ; the V9958's refills, msx/sound.asm rfi_on, whose code uses IX)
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
v9_gate:                        ; (RH2, F2) V9_GATE: ISR_RAM's routine while a V9958 refill runs with the interrupts on
        push af                 ; (msx/sound.asm rfi_on): the V9990's line interrupt to the dispatcher; any other back with
        in a,(066h)             ; the interrupts off (still pending, it comes again after the refill). (HW61) Its frame's too, 5 lines
        and 2                   ; later: the whole blank's work, 4 ms, ran inside the refill, and the ring ran dry
        jp nz,V9_DISP
        pop af
        reti
v9_vecend:
        if V9_DISP+v9_vecend-v9_vecst > 0D000h
        error "msx/v9k/v9boot.asm: the dispatcher passes CFFFh"
        endif
        if (V9_DISP+v9_gate-v9_vecst) - V9_GATE
        error "msx/v9k/v9boot.asm: V9_GATE (msx/ram.inc) is not v9_gate's copy"
        endif

s_none: db "ROBOCOP V9990 EDITION",13,10,13,10
        db "NO V9990 (GFX9000) FOUND AT I/O 60H.",13,10
        db "THIS EDITION NEEDS AN MSX TURBO R",13,10
        db "WITH A V9990.",13,10,0
s_ntr:  db "ROBOCOP V9990 EDITION",13,10,13,10       ; (TR1) anything but a turbo R
        db "THIS EDITION NEEDS AN MSX TURBO R",13,10
        db "WITH A V9990 (GFX9000) AT I/O 60H.",13,10
        if V9_TESTID            ; the test ROM's number as s_v9k shows it (none in a release)
        db 13,10
        db "ROBOCOP V9K TEST"
        if V9_TESTID > 9
        db 030h+V9_TESTID/10
        endif
        db 030h+V9_TESTID-V9_TESTID/10*10,13,10
        endif
        db 0
        if V9_TESTID            ; (MN1) the OPL4 monitor's labels: each its VRAM address (TEXT1's name table at 0, 40 a
s_mon:  dw 2*40                 ;   row), its length, its text; FFFFh ends (msx/opl4/pwmon.asm's fields: values at columns
        db mnl0e-mnl0             ;   5, 18 and 31, 3 columns each; rows 0-1 blank, as at 212 lines rows 25-26 show them)
mnl0:    db "ROBOCOP V9K TEST"
        db 030h+V9_TESTID/10, 030h+V9_TESTID-V9_TESTID/10*10
        db " OPL4 MONITOR"
mnl0e:   dw 3*40
        db mnl1e-mnl1
mnl1:    db "GAME ON THE V9990 OUTPUT CLOCK"
mnl1e:   dw 4*40
        db mnl2e-mnl2
mnl2:    db "CHIP 02 F8 F9 C4  WR RD FX"
mnl2e:   dw 6*40
        db mnl3e-mnl3
mnl3:    db "PLAY ON TU PL FD  FT LV BX BT"
mnl3e:   dw 8*40
        db mnl4e-mnl4
mnl4:    db "KEY"
mnl4e:   dw 9*40
        db mnl5e-mnl5
mnl5:    db "TL"
mnl5e:   dw 10*40
        db mnl6e-mnl6
mnl6:    db "POS"
mnl6e:   dw 11*40
        db mnl7e-mnl7
mnl7:    db "SLOT TN FN OC TL  KY LF AR DL  RR AM CT"
mnl7e:   dw 12*40
        db 2
        db "S0"
        dw 13*40
        db 2
        db "S1"
        dw 14*40
        db 2
        db "S2"
        dw 15*40
        db 2
        db "S3"
        dw 0FFFFh
        endif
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

        include "flow.inc"      ; (K10a) PLAYER 1, READY? (tools/msxfront.py, as msx/far2.asm)
                                ; (M17) v9k.inc (map 1's renderer data: the HUD's glyphs and blocks) is included at the top (F16)
        include "v9ram.inc"     ; (K3v) the renderer's RAM
        if (V9_CAM != VARS9+34) | (V9_CRDY != VARS9+36) | (V9_CRDY >= v9_wait) | (VS_CUNST != CU_NST)
        error "msx/v9k/v9boot.asm: M1D's renderer RAM equates (V9_CAM, V9_CRDY, VS_CUNST) off msx/v9k/v9ram.inc"
        endif
        include "v9rjt.inc"     ; (m2a) page 0's jump table (msx/v9k/v9hud.asm's cell_vram, msx/v9k/v9rset.asm)
        include "v9ovf.inc"     ; (m2a) msx/v9k/v9ovf.asm's variables (msx/v9k/v9rset.asm ovf_round, hy_zero)
        if VS_CBLOB != cblob
        error "msx/v9k/v9boot.asm: VS_CBLOB off msx/v9k/v9ram.inc cblob"
        endif
        include "v9hud.asm"     ; (K3v) the HUD's part of each picture (moved from the renderer's RAM)
                                ; (M1C) msx/v9k/v9gate.asm, the crowd gate, is in FAR24 (msx/far24.asm): room here for the closing shutter

; --- (TM2C, 2026-12-02) v9_init and tiny9990's palette rule, at the code's end so that nothing before it moves.
; tiny9990 (buppu3's FPGA V9990, on the first tester's board) also writes each palette write's data into the entry of
; the last palette read (t9990_palette.sv: the memory's address goes from the write's to the read's as the write
; closes); that entry is 0 after a reset, and v9_init's reset (P#7) comes before its upload, so colour 0 and the border
; took the upload's last colour (his blue screen). After v9_init: one read of entry 48, which never shows (colour 0 of
; P1's bank 3; R#15 is 0 or 17; the front's B1 uses entries 0-15; the B-mode pictures have no pixel 48), then entry 0
; written again from the play's palette. No other code reads the palette (no other reset), so 48 takes every later
; write's leftovers. On the chip: a read, and entry 0 rewritten with its own value. Interrupts off (v9_init's callers).
; (TM3B, 2026-12-03) The soft reset at power-on only (A 1, v9b_boot), as the reference game; at the front's end (A 0,
; v9b_fend: after the story, after each GAME OVER and restart) no reset: a command still running ends first, then
; v9_init's R#6-R#28 rewrite the chip's state with the display off. TM2C's rule becomes: the power-on reset the only
; one, vb_init's read of entry 48 after v9_init at both calls; with no later reset the read entry stays 48 (the read
; again at the front's end reads the same entry).
vb_init:
        or a
        jr z,vbi1
        ld a,2                  ; (TM3B) the V9990's soft reset (P#7) at power-on only (till TM3B v9_init's, at every
        out (067h),a            ; set-up)
        xor a
        out (067h),a
        jr vbi3
vbi1:   ld hl,0                 ; (TM3B) no reset: a command still running ends first (P#5 CE, bit 0; at most 65,536
vbi2:   in a,(065h)             ; reads)
        rrca
        jr nc,vbi3
        dec hl
        ld a,h
        or l
        jr nz,vbi2
vbi3:   xor a                   ; (RH2, F3; TM3B: from v9_init) P#F 0: a Video9000-type board (the V9990 with a
        out (06Fh),a            ; superimposer) shows the V9990 alone (its reset value 10h shows the V99x8's); a
        ld hl,NSWAP             ; GFX9000-type board ignores it. (TM3B: from v9_init) the nibble swap table
vbi4:   ld c,a
        rrca
        rrca
        rrca
        rrca
        ld (hl),a
        inc l
        ld a,c
        inc a
        jr nz,vbi4
        call V9R_AT             ; v9_init
        ld a,14
        out (064h),a
        ld a,48*4
        out (063h),a
        in a,(061h)             ; tiny9990's read entry: 48 from here
        ld a,(v9_hbank)         ; entry 0 again (the callers map their bank back after; m2d: the loaded map's head)
        call map8
        ld hl,08000h+V9_PAL
        ld b,3
        xor a
        jp vb_palw              ; (TM2D) in the vertical blank: no palette write while the V9990 draws


        include "v9rset.asm"    ; (m2a) the renderer's set-up, out of page 0 (at the end: nothing before it moves)

; --- (m2r2, 2026-12-13) map 2's shutters (msx/v9k/v9text.asm, FAR34): FAR30's entries they call through fx_far, at a
; fixed place (msx/v9k/v9ram.inc M2X_AT), each one's argument in C (fx_far takes A and spends B). Map 1's shutters above
; are as before, byte for byte (vcm_mr is a label); nothing here runs on map 1.
        if (vo_t != M2V_T) | (vo_pal != M2V_PAL) | (vo_y != M2V_Y) | (vo_t0 != M2V_T0) | (vo_fx != M2V_CMP) | (vo_r != M2V_CMP+7) | (vo_ns != M2V_NS) | (vo_cd != M2V_CD) | (vcl_m != M2V_CLM) | (vcl_k != M2V_CLK) | (vo_life != M2V_LIFE) | (V9_CRDY != M2V_CRDY) | (VS_CUNST != CU_NST) | (vo_line != M2V_LINE) | (vo_n != M2V_N) | (vo_left != M2V_LEFT)
        error "msx/v9k/v9boot.asm: msx/v9k/v9ram.inc's M2V (m2r2) is not FAR30's shutter variables"
        endif
        if (VO_C != 256) | (VO_D != 512) | (VO_DPAT != 2048) | (VO_SPL != COLQ) | (VO_RDY != v9_ready) | (VO_G != 62)
        error "msx/v9k/v9boot.asm: m2r2's map-2 shutters (msx/v9k/v9text.asm) expect C at 256, D at 512, VO_SPL at COLQ"
        endif
        if (VO_USE != LINECNT) | (vo_fc != 3C4Bh)
        error "msx/v9k/v9boot.asm: msx/v9k/v9shut4.asm (map 4's shutters) expects VO_USE at LINECNT, vo_fc at 3C4Bh (S4_USE, S4_FC)"
        endif
        org rs_rom+rs_end-rs_ram  ; FAR30's own addresses again (msx/v9k/v9rset.asm's RAM part ends at its org OVL0's)
vcl_fw:                         ; (m2dth) vcl2's frame: the switch in a vertical blank. The compose and the masked cells
        ld a,(V9_VBL)           ; can take past a frame, and vo_frame returned at once on the stale vo_t: layer A on D
        ld hl,vo_t              ; mid-display (R#18 latched, R#17-R#20 at once: a torn frame; m2dth's probe, display line
        cp (hl)                 ; 85 at a death). (m1end, 2026-12-17, the user's order) map 1's end (vcl_m 0) too, which
                                ; switched at display line 159 (m2dth's DGO). As before when vo_t is this frame's (the next
                                ; VI) or the V9990 is in its vertical blank now (VR: at once), else at the next VI
        jp z,vo_frame
        in a,(V9_STAT)
        and 40h
        jp nz,vo_frame
        ld a,(V9_VBL)
        ld (hl),a
        jp vo_frame
; (HW59, 2026-12-21) V9_ILH, copied past the dispatcher at each round's set-up (v9b_isr): the frame's set_il (msx/v9k/v9r.asm vq_v), but
; not while V9_HOLD is 2. The V9990 raises P#6's VI with R#9 0 too, and the set-ups of rounds 2 and 5 run in the texts' black with the
; interrupts on, where map 1's has them off: R#10 selected there between a register's selection and its data sent the data to R#12 on, and
; the whole round kept it (the sprites' patterns, the palette or a run of patterns at a wrong place). v9s_round writes R#10 before R#9 3, so
; the play's first line interrupt comes at its line
v9b_ilh: ld hl,ilh_rom
        ld de,V9_ILH
        ld bc,ilh_end-ilh_rom
        ldir
        jp v9b_ram0
ilh_rom: ld a,(V9_HOLD)
        cp 2
        ret z
        ld a,V9_IL_BLK
        jp r0_setil             ; (ot5) at V9_ILH + 8: a window lets it lead over M4_SW for a frame (msx/v9k/v9winv.asm)
ilh_end:
        if ilh_end-ilh_rom != 11
        error "msx/v9k/v9boot.asm: V9_ILH's jump is not at + 8 (msx/v9k/v9winv.asm)"
        endif
v9s_bd: ld a,(st_map)           ; (EQ1; msx/v9k/v9rset.asm v9s_round, R#15 selected) the backdrop of the black before a round's
        dec a                   ; first picture: map 1's is entry 17, black there and right on real machines; it is a red on the
        ld a,17                 ; other maps, and test ROM 59 showed it for a line or two at each start of round 2 (the display
        jr z,vsb1               ; off, till m2_rnd wrote entry 0): theirs is entry 0, black on every map
        xor a
vsb1:   out (V9_REG),a
        ld (v9_r15),a           ; (TM1) kept in RAM: v9b_open reads no register back
        ret
        if (V9_DISP+v9_vecend-v9_vecst > V9_ILH) | (V9_ILH+ilh_end-ilh_rom > ISR8_AT)
        error "msx/v9k/v9boot.asm: V9_ILH (msx/equ.inc) meets the dispatcher's copy or ISR8_AT"
        endif
        if V9K_MAP2             ; (om2) map 5's banks, as msx/v9k/v9rset.asm mp_bank4 (mp_row): its head (om2b: its own), no
mp_bank7: db V9H7_BANK, 0       ; plain patterns, maps 1's and 2's cell blobs
        db V9C1_BANK, V9C2_BANK, V9C3_BANK, V9C4_BANK, V9C5_BANK
        if V9K_M2NC > 1
        db V9C6_BANK
        else
        db 0
        endif
        if V9K_M2NC > 2
        db V9C7_BANK
        else
        db 0
        endif
        else
mp_bank7: ds 9, 0
        endif
        if $ > M2X_AT
        error "msx/v9k/v9boot.asm: FAR30 reaches m2r2's exports (msx/v9k/v9ram.inc M2X_AT)"
        endif
        ds M2X_AT-$,0
m2x_tab: jp vo_frame
m2x_wt: ld b,c
        jp vo_wait
m2x_r8: ld b,c
        jp vo_r8
m2x_um: ld a,c
        jp vo_umap
        jp vo_mprep
        jp vo_mfull
        jp vo_msat
        jp vo_inval
        jp vo_phase
        jp vo_store
        jp lc_keep
        jp lc_back
m2x_rd: ld hl,tx_player1        ; v9b_open's texts
        ld a,75
        call vo_txt
        ld hl,tx_ready
        ld a,91
        jp vo_txt
m2x_ov: ld hl,tx_gameover       ; v9b_over's
        ld a,83
        jp vo_txt
m2x_vc: ld hl,vcm_mr
        ld de,vbi_r
        ret
m2x_vp: jp vf_pon               ; (m2r3) the front's lasting views, as at power-on (map 2's game over and end)
m2x_e:
        if (m2x_wt != M2X_WAIT) | (m2x_r8 != M2X_R8) | (m2x_um != M2X_UMAP) | (m2x_rd != M2X_RDY) | (m2x_ov != M2X_OVR) | (m2x_vc != M2X_VCM) | (m2x_vp != M2X_VPON) | (m2x_e != M2X_END) | (m2x_e > 0C000h)
        error "msx/v9k/v9boot.asm: m2x_tab is not msx/v9k/v9ram.inc's M2X"
        endif
        if LAB == 55
        else
mpr9:   ld a,V9H8_BANK          ; (ot2b; msx/v9k/v9rset.asm mpr0, the flags of the map against 6) the head's bank of maps 6 and 7, whose row is map 5's
        ret z
        ld a,V9H9_BANK
        ret
        endif
