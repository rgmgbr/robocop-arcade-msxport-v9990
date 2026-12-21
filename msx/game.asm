; ROBOCOP (Data East, 1988) on the MSX2, MSX2+ and turbo R: the game (docs/PORT_PLAN.md).
; M2: RoboCop walks, crouches, jumps, punches and draws his gun in stage 1, the camera following him
; as the arcade's does.
;
; Frame: the game logic runs every second VBL (30 Hz at 60 Hz, 25 Hz at 50 Hz; the arcade's runs at
; 28.72 Hz). A tick (tk_go) moves the camera by the step the last tick decided, runs RoboCop and the
; enemies and decides the next step. A picture shows the last of 1-4 ticks (P7, robocop2's D2): it
; writes the sprites into the sprite tables' back buffer, updates the HUD and leaves the display
; registers in nx_*: the VBL sets them all at once, scroll and sprite tables together. The ticks a
; picture come from the VBLs the last one took (msx/far2.asm x_cad_set: a tick per 2 VBLs, the odd one
; carried, at most CAD_MAX (4), map 1 at most 3; tools/mkrom.py --cad): a slow
; machine keeps the game's pace with fewer pictures; due ticks beyond them are lost, as the arcade's
; late frames. A burst ends early at a stage's or the game's end, or when the next tick's camera step
; could not be shown (tk_more). Between pictures the main loop feeds the VDP (one tile command at a
; time, never waiting on it). The interrupts are
; ours, IM 2 (isr_rom, run from RAM): the line interrupt splits the screen for the HUD's strip under
; the play field (display lines 200-211), the VBL puts the play field's registers back.
;
; Play field (M1's engines):
; - V9958 (MSX2+, turbo R): a 512-pixel ring on pages 0+1 (R#25 SP2 + MSK); R#26/R#27 show the
;   camera. The columns from cx-1 to cx+17 (cx = camera / 16) are kept drawn from the tile cache.
; - V9938 (MSX2): two display pages. The shown one holds the world from its base B (a multiple of
;   16) and R#18 shifts it by B - X (-7..+8 px); the other is built with base B +- 16 (one HMMM of
;   the shown page shifted by 16 px, then the new column). Past [B - 8, B + 7] the display flips to
;   it; if the build is not done the camera waits at the edge.
; - The tile cache is VRAM lines 512-767 (slot s at x = 16 (s mod 16), y = 512 + 16 (s/16)), its tiles
;   loaded from the ROM as the scroll wants them (tiles.asm; engine 2).
;
; Sprites (sprite mode 2): two sets of tables, swapped by the VBL (R#5, R#6):
;   set 0: patterns 1F000h, colours 1EC00h, attributes 1EE00h; set 1: 1E000h, 1E800h, 1EA00h
;   (set 0's colours and attributes below its patterns since F4: page 3's lines 1008-1023 free for
;   the vertical maps' HUD strip).
; A test build's tag takes attributes 0-3 and pattern slots 60-63 in both. From SPR0 the arcade's order,
; the last entry on top (MAP2_TRUTH 2.9; the map 1 fidelity step): an enemy slot holding an explosion
; (list 4), his shots, the enemies' bullets, RoboCop, the other enemies (the thugs pass behind him; a
; shot or bullet takes a row only while it is on the plane). RoboCop's composition (tools/msxsprites.py) in
; OR pairs, his patterns and colours uploaded when it changes, his attributes every tick. Pattern
; slots: RoboCop 0-19, the enemy 20-38, the bullets 39-47, the shots 55-59, the tag 60-63.
;
; RoboCop's logic is ported from the 68000 (docs/ARCADE_ANALYSIS.md, "RoboCop"; names from
; analysis/main_68k.sym). Positions are the arcade's world pixels in 16.8 fixed point; the map's
; column 0 is world x 256, the page's line 0 world y 256.
;
; Konami SCC MegaROM: banks 0-1 hold this code at 4000h; data banks are mapped at 8000h/A000h.
;
; Modules (one assembly, included in this order; robocop2's layout): equ.inc and ram.inc (the
; constants and the RAM map), then this file's start-up and main loop, frame.asm (the tick),
; isr.asm (the interrupts and the HUD's split), turbor.asm (the turbo R's R800), vdp.asm, tiles.asm (the tile cache), scroll.asm (the play field and the camera),
; input.asm, robocop.asm, shots.asm, robosprites.asm (his frames and sprites), budget.asm (the
; enemies' sprites and the sprite budget), enemies.asm (the spawn list, the slots, the thugs and
; gunmen), obj01.asm (type $01, the thugs who stop and shoot; the ground), bullets.asm, sprinit.asm (the sprite tables, a test build's tag), hud.asm, props.asm
; (the stage's props drawn into the play field: stage 1's police car's light); the data
; tools/mkrom.py writes (pal.inc, tag.inc, anim.inc, ground.inc) at the end; the spawn list is the blob SPN.
        include "rom.inc"
        include "equ.inc"
        include "ram.inc"

        org 04000h
        db "AB"
        dw init
        ds 12, 0
        db "ROM_KON5"               ; (4010h: the mapper's tag, Konami SCC: the MSX Pico+ firmware
                                    ;  starts the ROM with it as a sure detection, as in robocop2)

init:
        di
        ld sp,0F380h
        xor a                   ; (M1F500b) the mapper's banks set, never taken from power-on: a disk ROM the
        ld (BANK_4000),a        ; BIOS starts before this one (the Sony HB-F500P's drive at 0-1, a disk
        inc a                   ; interface in a lower slot) looks for RAM by writing into every slot's page 1:
        ld (BANK_6000),a        ; the DDX 3.0 writes 711Ch, our 6000h register, and left bank 0 there (the
                                ; fixed code's second half, hud_update and time_init, read as bank 0's bytes:
                                ; game_init came back before isr_install, a black screen). This code runs in
                                ; 4000h-5FFFh, the BIOS having found bank 0 there; 8000h and A000h below
        ld hl,H_KEYI            ; (M1F500, D1) the BIOS's hooks from H.KEYI to H.KYEA (FD9Ah-FDD5h) made RET
        ld de,H_KEYI+1          ; before the game takes page 3's RAM (C000h-F37Fh, zeroed at restart): a ROM the
        ld bc,H_KYEA+4-H_KEYI   ; BIOS started before this one (a lower slot: the Sony HB-F500P's disk drive at
        ld (hl),0C9h            ; 0-1, a disk interface in slot 1) keeps its work area there and hooks H.TIMI,
        ldir                    ; and the BIOS would run it on our bytes: the front's IM 1 phases (H.KEYI,
                                ; H.TIMI; H.KEYC: its key scan, on a key's change) and, in this edition, the
                                ; V9958's message that msx/v9k/v9boot.asm v9b_boot prints after restart's wipe
                                ; (INITXT and CHPUT: H.CHPU, H.DSPC, H.ERAC, H.DSPF, H.ERAF, H.TOTX, H.INIP; upstream
                                ; makes only H.KEYI, H.TIMI and H.KEYC RET, its messages coming before the wipe).
                                ; tools/v9k/startup.tcl counts the hooks entered after init: H.KEYI, H.TIMI, H.CHPU,
                                ; H.INIP, H.KEYC and H.KYEA on the FS-A1GT (D1)
                                ; The game returns to no ROM, and from game_init on its own IM 2 routine takes the
                                ; interrupts (the V9990's and the V9958's, msx/gameinit_far.asm isr_install). The
                                ; other BIOS calls it makes, ENASLT, RSLREG and CHGCPU, call no hook
        call page2_rom
        ld a,2                  ; (M1F500b) 8000h and A000h on banks 2 and 3, as at power-on, now that page 2
        ld (BANK_8000),a        ; is the cartridge's (the same disk ROM may have written there too)
        inc a
        ld (BANK_A000),a
        call rom_guard          ; (a device that holds less than the 2 MiB: a message, msx/guard.asm)
        if LAB == 55            ; (PR5) the OPL4 probe build: msx/probe5/p5.asm's loader in place of the game (it calls
        ld a,FAR33_BANK         ; cpu_detect first: the R800 as test ROM 36's; none of the game's set-up runs: no V9990
        call mapa               ; boot, no front, no play; the main code's room: 2 bytes more than test ROM 36's)
        jp p5go
        else
        call cpu_detect         ; (a turbo R: this code into its RAM, the game on the R800)
        ld a,(cpu_r8)
        endif
restart:                        ; (A = cpu_r8 + 2 x the front's mode: 0 the attract, 1 the start at
        di                      ; once; interrupts off, IM 1, no line interrupt: the game's end,
        ld sp,STK_TOP           ; msx/far2.asm, comes back here for the title) the game's RAM zeroed,
        ld b,a                  ; cpu_r8 and front_mode set: msx/far2.asm x_rs_clr (F7s3: in FAR2 for
        if V9K                  ; (K3r) page 0 back on the BIOS: the front, the bonus round and the set-up as before
        in a,(0A8h)
        and 0FCh
        out (0A8h),a
        endif
        ld a,RS_BANK            ; the fixed code's room; FAR29 in M6_ON 1 builds since TB134b: msx/equ.inc)
        call mapa
        ld a,b
        call rs_clr
rs_det:                         ; (m2r) msx/v9k/v9flow.asm's restart into the next round (its clear's mode 2 there)
        ld a,FAR19_BANK          ; (the VDP's ID: msx/cold_far.asm x_vdp_detect, FAR4 since room r2)
        call mapa
        call vdp_det19
        ld a,(front_mode)       ; (the next round: no attract, no title)
        cp 2
        jr z,rs_round
        cp 3                    ; (F6) the shooting bonus round: msx/far9.asm, its own screen; it ends with the
        jr nz,rs_front          ; next round's restart (msx/far2.asm fg_next)
        ld a,FAR9_BANK
        call mapa
        jp bn_entry
rs_front:
        ld a,FAR3_BANK          ; the attract, the title and the start (msx/far3.asm: it returns with
        call mapa               ; the display off, IM 1; the set-up below makes the screen the game's)
        call front
rs_round:
        ld a,FAR2_BANK          ; the game's set-up (msx/gameinit_far.asm: the screen, the tile cache, the
        call mapa               ; map, the code run from RAM, the sprites, RoboCop, the first screen, the
        call game_init          ; HUD, the props, the field's atlas, the sound, READY?, the interrupts and
                                ; the shutter's opening; in the far bank since F1, FULL_PORT_PLAN.md)
        if V9K                  ; (K3r) page 0 on its RAM (msx/v9k/v9boot.asm V9_SEG) until the next restart: the crowd
        in a,(0A8h)             ; slots and the bullets are there (msx/ram.inc XS_B1, eb_tab). The play calls no BIOS
        or 3                    ; routine and runs IM 2 from page 3; the V9990's stubs keep page 0 on this RAM
        out (0A8h),a
        endif
        if V9K                  ; (K10a) the clock runs from the first tick (msx/far2.asm x_st_open's order); its
        push hl                 ; (K4k) no street record apart, ED-209's entrance's waits 0 (msx/equ.inc sp_ap to g_nof)
        push bc
        ld hl,sp_ap
        ld b,g_nof+1-sp_ap
rsr_0:  ld (hl),0
        inc hl
        djnz rsr_0
        pop bc
        pop hl
        ld a,1                  ; picture's upload leaves the display off (the round's opening, below)
        ld (t_run),a
        ld (V9_HOLD),a
        endif
        if V9K                  ; (K3e) the V9990 edition's pace: its frames (msx/frame.asm wait_tick)
        ld a,(V9_VBL)
        else
        ld a,(vbl_count)
        endif
        ld (last_tick),a
        call tk_go              ; (K3l) the arcade's first tick: stage_tune's step 0 runs the tasks before its shutter
        if V9K                  ; (K10a) the round's opening on the V9990: the first tick's picture, READY?, the shutter
        call picture            ; over it, its sound, the tune (msx/v9k/v9boot.asm v9b_open); the pace from its end
go_v9op:                        ; (m2r2) picture's return: map 2's opening (msx/v9k/v9text.asm fl_pic) goes on at go_v9oq
        ld a,FAR30_BANK
        ld hl,FAR_AT+9
        call fx_far
go_v9oq:
        ld a,(V9_VBL)
        ld (last_tick),a
        endif
        ld b,34                 ; opens (in the second): the first group's spawns and first steps. The clock: its
k3l_clk:                        ; $14FA counts every frame from time_init through the shutter's, 74 by the end of the
        push bc                 ; second tick (MAME: 2:59, 42 frames left, the second off at the decrement past 0, in
        call hud_clock          ; the 24th tick): 36 of the port's ticks, this one's, these 34 and the next's
        pop bc
        djnz k3l_clk
main:
        call wait_tick          ; A = the VBLs the last picture took (2 on)
        call cad_set            ; tk_left: this picture's ticks (P7, msx/far2.asm x_cad_set)
        call tick               ; its first: NZ held (the V9938's page being built): no tick, no
        jr nz,main              ; picture
mn_tk:
        ld a,(flow)             ; (the stage's end or the game's: this tick's picture, then the flow)
        or a
        jr nz,mn_pic
        ld hl,tk_left
        dec (hl)
        jr z,mn_pic
        call tk_more            ; (NZ: the next tick's step could not be shown: the picture now)
        jr nz,mn_pic
        call tk_go              ; a tick whose picture the display skips
        jr mn_tk
mn_pic:
        call picture
        if V9K                  ; (M1C) a new life's closing (msx/cold_far.asm sd_life) left the display off and held: the
        ld a,(V9_HOLD)          ; opening over this picture (msx/v9k/v9boot.asm v9b_lopen), the pace from its end
        or a
        jr z,mn_lo
        ld a,FAR30_BANK
        ld hl,FAR_AT+48
        call fx_far
mn_lq:                          ; (m2r2) map 2's new life's opening (msx/v9k/v9text.asm fl_pic) goes on here
        ld a,(V9_VBL)
        ld (last_tick),a
mn_lo:
        endif
        ld a,(flow)             ; the stage's end or the game's (msx/far2.asm: back to restart)
        or a
        jr z,main
        ld a,FAR2_BANK
        call mapa
        jp flow_go

        include "guard.asm"
        include "frame.asm"
        include "isr.asm"
        include "turbor.asm"
        include "vdp.asm"
        include "tiles.asm"
        include "scroll.asm"
        include "input.asm"
        include "robocop.asm"
        include "shots.asm"
        include "robosprites.asm"
        include "budget.asm"
        include "enemies.asm"
        include "obj01.asm"
        include "field.asm"
        include "bullets.asm"
        include "sprinit.asm"
        include "hud.asm"
        include "props.asm"

        include "pal.inc"
        if TAGSPR
        include "tag.inc"
        endif
        include "ground.inc"
                                ; (field_tab.inc, the play-field objects' fld_tab: msx/far18.asm since INT9,
                                ;  beside its only reader, msx/fojob.asm fo_ent)

        if V9K                  ; (K3u) the renderer's read-only tables (msx/v9k/v9r.asm zero32, hsig_t): its code, copied
v9zero: ds 32,0                 ; to 0100h of its RAM segment, ran past 2000h (its tables' alignment) after K3r, K3s and K3t
v9hsig: dw score,score+1,score+2,score+3,wp_cur,wp_ammo,t_min,t_sec,r_emax,r_energy,b_on,b_hp,b_step,lives
V9HSIG_N: equ ($-v9hsig)/2
v9lmmm: dw 0, 0, 0, 0, 16, 16     ; (K3f, F16: msx/v9k/v9r.asm lmmm_t's room) LMMM in P1 (layer A's space: a line is 128
        db 0, 0Ch               ; bytes): SX, SY, DX, DY, NX, NY, ARG, LOP (0Ch: WC = SC), the write mask, FC, BC, OP
        dw 000FFh, 0, 0         ; (40h LMMM; HV1: the mask layer A's half alone, docs/HW_V9990.md rule 1)
        db 40h
        endif

        if V9K                  ; (m2h) map 2's crowd slots: the fixed code's room at its end (map 1 runs none of it)
xs_psp:                         ; HL -> the working crowd slot's byte in PS_X (msx/ram.inc; A spent)
        ld a,(cur_slot)
        add a,0+(PS_X-XS_S)&255
        ld l,a
        ld h,0+(PS_X-XS_S)/256
        ret
xs_step:                        ; (msx/ramx.asm x_xs_loop2) en_step, or the way out of the van for a passenger in a crowd
        call xs_psp             ; slot: its ticks in its PS_X byte, bit 7 its mark (msx/van.asm x_vb_run, which en_step
        ld a,(hl)               ; runs for the street slot's passenger alone, through VN_WO)
        and 07Fh
        jp z,en_step
        ld (VN_WO),a
        push hl
        ld hl,van_wo
        call bb_call
        pop hl
        ld a,(VN_WO)
        or 080h
        ld (hl),a
        xor a
        ld (VN_WO),a
        ret
        if ((PS_X-XS_S)&255)+XS_S+XS_N2T > 256
        error "msx/game.asm: PS_X crosses a page (xs_psp)"
        endif
        endif
