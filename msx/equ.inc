; msx/equ.inc (included by msx/game.asm): the constants: BIOS and VDP ports, the view, the split,
; the build's tuning.

VDP_DATA:  equ 098h
VDP_CTRL:  equ 099h
VDP_PAL:   equ 09Ah
VDP_IND:   equ 09Bh
ENASLT:    equ 0024h
RG0SAV:    equ 0F3DFh          ; (K3g) the BIOS's copy of R#0 (the V9990 edition's message: TEXT1)
INITXT:    equ 006Ch           ; (msx/guard.asm's message) SCREEN 0
CHPUT:     equ 00A2h           ; a character to the screen
GTSTCK:    equ 00D5h
GTTRIG:    equ 00D8h
RSLREG:    equ 0138h
EXPTBL:    equ 0FCC1h
RG9SAV:    equ 0FFE8h
MSXVER:    equ 002Dh           ; 3: a turbo R
CHGCPU:    equ 0180h           ; the turbo R's CPU switch (A = 81h: the R800, ROM mode, the LED on)
SLTTBL:    equ 0FCC5h          ; the BIOS's copies of the secondary slot registers
H_KEYI:    equ 0FD9Ah          ; (M1F500) the hooks the BIOS's interrupt routine (IM 1) calls: at every
H_TIMI:    equ 0FD9Fh          ;   interrupt, at each VBL, and (M1F500b) in its key scan on a key's change
H_KEYC:    equ 0FDCCh          ;   (KEYCOD); msx/game.asm init makes them RET, with (D1) every hook between
                               ;   (FD9Ah-FDD5h: INITXT's and CHPUT's, msx/v9k/v9boot.asm's message) and H.KYEA
H_KYEA:    equ 0FDD1h          ; (D1) the key scan's other hook (KEYINT, on a key's change)
NIM_TAB:   equ 0FE00h          ; (HR1, the V9990 edition) the interrupts between the game's own routines (a restart's set-up,
NIM_VEC:   equ 0FDh            ;   the front's end): IM 2 through 257 bytes of NIM_VEC to NIM_VEC x 257, a jump to NIM_RUN,
NIM_RUN:   equ 0FDF0h          ;   which reads S#0 and returns. They lie in BASIC's and the disk's hooks, which nothing calls
                               ;   any more, clear of restart's clear (C000h-F37Fh). It was the BIOS's routine (IM 1): on a
                               ;   turbo R that one stands still, its PAUSE light on, while the PAUSE key's flip-flop is set
                               ;   (port A7h bit 0), so a press during the play, where the game's own routine never looks at
                               ;   it, held the next round's set-up till the key was pressed again
BANK_4000: equ 05000h          ; (M1F500b) the Konami SCC mapper's registers of 4000h and 6000h: banks 0
BANK_6000: equ 07000h          ;   and 1 there are set by init, not taken from power-on
BANK_8000: equ 09000h
BANK_A000: equ 0B000h
MAPRAM:    equ 0C000h          ; MAP_COLS x 16 words
VARS:      equ 0E000h
VIEW_Y:    equ 34              ; R#23: the play field shows page lines 34-233 on display lines 0-199;
PLAY_H:    equ 200             ; the HUD's strip under it (layout C, the user's choice 2026-11-08)
HUD_Y3:    equ 1012            ; the vertical maps' strip: page 3's lines 1012-1023 (the split's R#23
HUD_R23:   equ (HUD_Y3-PLAY_H)&255 ;   44 shows its line 244 on display line 200)
; (F7t3a) Map 4's page 3 (lines of 128 bytes; from msx/pvdp.asm, msx/far10.asm, msx/liftvdp.asm, tools/msxboss4.py):
;   768-839  item D's pictures and caches (pv_ktab, pv_ctab x 236-253 of 768-799), the street actors' slabs around them
;   840-855  the grenades' pictures and two caches (x 0-163)
;   856-919  item D's caches: x 236-253 of 856-887, x 216-251 of 888-919, slot 8 x 216-233 of 856-871
;   864-927  the lift (LV_*: x 0-31 of 864-879, its cache x 0-33 of 880-895, its scratch x 40-79 of 864-927);
;            weapon 3's ten pictures x 80-159 of 864-895 (msx/far10.asm pvw3_tab)
;   928-959  the explosion's and the grenades' scratch; 960-1007 the sprite tables; 1008-1011 sprite set 1's
;            colours; 1012-1023 the HUD strip (HUD_Y3)
;   From the boss set-up on (no press, no magnet in view then): x 0-145 of 896-927 and x 160-215 of 864-895 hold
;   boss4's pieces.
; Free before the boss point: x 160-215 of 864-895 (56 x 32), x 80-215 of 896-927 (136 x 32), x 216-255 of
; 920-927 (40 x 8), x 252-255 of 856-919: 3.3 KB. F7t1e's "x 80-255 of 864-927" holds weapon 3's pictures and
; item D's caches. The presses' and the magnets' moving pictures share it (docs: build/archive/m2/f7/f7t3a.md):
; with their backgrounds taken from the map's tiles in ROM (HMMC into a scratch, no cache of the page), the press
; needs about 1.6 KB (its scratch 80 x 20, the platform 80 x 14, the caps, the rod, the base's overlay) and the
; magnet about 0.8 KB (its picture 32 x 16, the chain cell 16 x 16, its scratch); with page caches (F7t2a2's and
; F7t1e's designs) they need about 4.4 KB and 2.6 KB plus 144 tiles (map 4 has 380 of TC_TILES 512): no fit.
LV_PY:     equ 864             ; (F7b) the lifts' pictures (msx/liftvdp.asm), page 3 in the field caches' lines (no
LV_CY:     equ 880             ;   field object in map 4): the picture x 0-31 of 864-879 (its row r at LV_PY + r;
LV_SX:     equ 40              ;   msx/far10.asm loads it), its cache x 0-33 of 880-895, the scratch x 40-79 of 864-927
LV_SY:     equ 864
LV_SW:     equ 40
LV_SH:     equ 64
LV_R0:     equ 1               ;   the picture's first row with pixels and its rows (tools/msxlift.py's LVP_R0, LVP_ROWS:
LV_ROWS:   equ 15              ;   msx/far10.asm checks them)
LV_JOB:    equ 72              ;   its job's first step (ed_job 72-78; the flying drum's 64-70)
; (M6a2) Maps 6-7's cage (msx/cagevdp.asm, FAR21): page 2's rows 9-15 x 0-143 (lines 656-767), 63 tile slots held
;   from the tile cache from the map's start (tc_ref 2; map 6 draws from 126 tiles, the cache keeps 192 slots): the
;   picture x 0-31 of 656-735 (tools/msxcage.py), the two blocks' caches x 32-65 and x 66-99 of 656-735, the scratch
;   x 100-139 of 656-767; free x 0-99 of 736-767. Its job is the lift's (ed_job 72-78)
CG_PY:     equ 656             ; the picture's first line (its row r at CG_PY + r, its column c at x c)
CG_CY:     equ 656             ; the caches' first line
CG_RN:     equ 96              ; (M6b5: from msx/cagevdp.asm, for msx/fighters.inc too) the caches' ring lines (656-751)
CG_CX0:    equ 32              ; block 0's cache x (LVD+12 / CG2+12 bit 7 clear), block 1's
CG_CX1:    equ 66
CG_CX3:    equ 174             ; (F12c29) map 7's fourth block's (x 174-207 of 656-751: tile columns 10-12 of rows 9-14)
CG_CX2:    equ 140             ; (F12c21) map 7's third block's (x 140-173 of 656-751: tile columns 8-10 of rows 9-14)
CG_SX:     equ 100             ; the scratch
CG_SY:     equ 656
CG_SW:     equ 40
CG_SH:     equ 112
CG_ROWS:   equ 80              ; the picture's rows (row 0 at the lift's y - CG_DY) and columns (column 0 at x - 15)
CG_DY:     equ 79
PM_JOB:    equ 80              ; (F7t3b) map 4's presses' moving parts (msx/pressvdp.asm), their job (ed_job 80 on), in
PM_SX:     equ 80              ;   page 3 before the boss point: the scratch x 80-159 of 896-927 (80 x 32), the
PM_SY:     equ 896             ;   platform's halves x 160-199 of 896-911 and 912-927, a rod's column x 200-215 of
PM_PX:     equ 160             ;   896-918 (rows 9-31: the cap, then the rod), a post's three cells x 160-207 of
PM_PY:     equ 896             ;   864-879 (msx/far16.asm loads them at the map's start: tools/msxpress.py's
PM_CX:     equ 200             ;   presspic.inc). Left for the magnets: x 208-215 of 864-895, x 160-215 of 880-895,
PM_CY:     equ 896             ;   x 200-215 of 919-927, x 216-255 of 920-927, x 252-255 of 856-919
PM_OX:     equ 160
PM_OY:     equ 864
HUD_Y:     equ VIEW_Y+PLAY_H   ; the strip's page lines (234-245, in pages 0 and 1): 3 black lines (the
                               ; split's writes), the glyphs on 3-10 (tools/msxhud.py), a black line
SPLIT_R19: equ VIEW_Y+PLAY_H-2 ; R#19: FH at the end of display line 198, the split (isr_rom)
SPLIT_R19Z: equ SPLIT_R19-1   ; the Z80's: FH at the end of display line 197 (isr_rom: room for the gap)
SPLIT_GAP: equ 13              ; the Z80 split's turns (13 T-states) from its read of S#1 to its first
                               ; VDP write: none right after the read that acknowledged FH (the user's
                               ; Hotbit lost such writes, robocop2's SP_GAP), and the display off
                               ; written mid-line 199 (robocop2: R#1 taken near a line's start). The
                               ; V9958's only (the V9938's gap is cmd_stopg's): 13 since test48, its
                               ; display off 2166-2994 VDP cycles after FH with 15 on the C-BIOS MSX2+
                               ; (line 200's latch at 2966), its first write 47 us after the read
SPLIT_DLY: equ 4               ; the Z80 split's turns (59 T-states) after the display off and R#16 (40):
                               ; its later writes past line 199's last pixel on both VDPs (msx/isrfar.asm
                               ; isr_rom)
SPLIT_GAP2: equ 4              ; the Z80 split's turns (59 T-states) after its last read of S#1: its next
                               ; write 106 T-states (30 us) after the read, the register byte 126 (35 us)
S1_GAP:    equ 6               ; the other reads of S#1 that may take an FH (the VBL's iv_fh, the front's
                               ; fisr_rom, fx_restart, x_vdp_detect): djnz turns (87 T-states) before the
                               ; next VDP write, 29 us after the read, its register byte 34 (the Hotbit's
                               ; 21/29 us: robocop2's SP_GAP; F4b-1)
CJ_ROW0:   equ VIEW_Y/16       ; maps 1 and 5: the tile rows a column job draws, 2-14 (the shown lines;
CJ_ROWS:   equ (VIEW_Y+PLAY_H+15)/16-CJ_ROW0  ; row 14's first CJ_LASTNY lines only: the strip is under
CJ_LASTNY: equ (VIEW_Y+PLAY_H)&15             ; it)
CJ_END:    equ 32              ; cj_row's end (a job idle there): it counts from cj_first, 32 - its rows
IM2_TAB:   equ 0CD00h          ; 257 bytes of IM2_VEC (I = CDh): any data-bus value leads to ISR_RAM
IM2_VEC:   equ 0CFh
V9R_AT:    equ 0100h           ; (K3c, V9K) the V9990 renderer's code in page 0's RAM (msx/v9k/v9r.asm) and its jump table
G_V9:      equ 3FD4h           ; (K4f, V9K) the crowd gate's bytes in page 0's RAM (msx/v9k/v9gate.asm; after HLINE, below V9_MARK)
g_tick:    equ G_V9            ; (K4f) the logic's ticks (mod 256: en_update's g_spw), the gate's one decision a tick
sp_ap:     equ 3FF4h           ; (K4k, V9K) SP_APN bytes: the street's records waiting apart while its queue is full (each
                               ; an index + 1, 0 none: msx/v9k/v9gate.asm v9g_full), past V9_MARK's 4 bytes, used by
                               ; nothing else; 0 at the round's opening (msx/game.asm), with g_edin and g_nof
g_edin:    equ 3FFBh           ; (K4k) the ticks ED-209's entrance has waited for room (msx/v9k/v9gate.asm v9g_edin)
g_nof:     equ 3FFCh           ; (K4k) 1 while v9g_edin counts: no death's room (g_live)
G_SCT:     equ 3FFFh           ; (CR2, CR2W 3 lab builds) the scroll's hold's ticks so far (msx/v9k/v9gate.asm v9g_scw)
G_CR2:     equ 3FFEh           ; (CR2) CR2W 1: the street's hold at its end (0 undecided, 1 on, 2 off; CR5F 1: the field
                               ; queue's gunmen too); CR2W 2: 1 while ED-209 has gone and map 1's street backlog comes
                               ; (msx/ed209.asm)
g_pv:      equ 3FFDh           ; (K4l) msx/v9k/v9gate.asm g_edadd: the line before's value (the counts as differences)
g_on:      equ G_V9+1          ; (K4f) 1 while the round's map is gated (msx/ram2.asm x_q_exp: no waiting enemy dropped)
V9_TESTID: equ TAG              ; (K3d) the test ROM's number shown in the HUD and the turbo R's message (0: none,
                                ;   the release; K3r: here so that msx/v9k/v9boot.asm sees it too); (m2mk) the Makefile's
                                ;   TAG (tools/mkrom.py --tag: rom.inc's TAG, included before this file), 0 without one
OPL_BAL:   equ 0                ; (LV1) the OPL4's music against its voices: 1 the arcade's balance (S1d: the FM's mix
                                ;   at -18 dB, the music's carriers OP_LVL lower), 0 the chip's own level (test ROM 39:
                                ;   the FM's mix at -9 dB, the reset's; the carriers' TL as the arcade wrote them), the
                                ;   music 16.5 dB louder; the voices as before (the PCM at full scale, F9h 0 dB)
OPL_MIX:   equ 01Bh+(036h-01Bh)*OPL_BAL ; (LV1) F8h with the OKI's phrases in the wave RAM (msx/opl4/okiload.asm)
OPL_UP:    equ 22*(1-OPL_BAL)   ; (FX1) with an OPL4 and OPL_BAL 0, the effects and the OKI's phrases up by the music's
                                ;   rise, 16.5 dB (22 steps of 0.75 dB), each to its full at most: the SCC's volume by
                                ;   msx/sound.asm fx_up, a phrase's TL less OPL_UP (msx/opl4/oki.asm). The user
                                ;   (2026-12-12): the window's sound hardly heard over test ROM 39's music
V9_DISP:   equ 0CFD2h          ; (K3d, V9K) the V9990's dispatcher (msx/v9k/v9boot.asm v9_vecst), entered from the R800's
                               ;   routines (msx/isrfar.asm): CFD2h-CFFFh, which the R800 leaves free (ISR_RAM's head
                               ;   jumps to ISR8_AT; tools/ramlint.py --free 1:40), above the stack (K3c's CECEh lay in it)
V9_ILH:    equ 0CFF4h          ; (HW59, V9K) the V9990's frame routine's way to set_il, past the dispatcher and V9_GATE (msx/v9k/v9boot.asm
                               ;   v9b_ilh copies it with them): with V9_HOLD 2, out of the play, no register is selected
SPLIT_R19E: equ SPLIT_R19-3-25*V9K ; the R800's first FH, the end of display line 195 (isr8_rom). The V9990 edition's: line 170
                               ;   (HW61): its V9958 shows no split, the line is the effects' last refill's alone (msx/sound.asm pcm_sch)
ISR8_AT:   equ 0D000h          ; the R800's interrupt routine (isr8_rom; ISR_RAM jumps to it): its timed
                               ; loops inside one 256-byte page
DLY8A:     equ 40              ; the R800's split: turns before R#8 (sprites off),
DLY8B:     equ 75              ;   then before the strip's scroll and colours
GN_BH:     equ 16              ; a grenade's box: its lines (msx/gren.asm, gy_line)
DLY8V:     equ 20              ; the vertical maps' (isr8v_rom): turns before R#2 lands (past 228)
ISR_RAM:   equ 0CFCFh          ; the interrupt routine, copied there from isr_rom: no cartridge read
                               ; between the split's line match and its timed writes
TB_RAM:    equ 0D06Ah          ; (TRB1) a Z80 turbo (msx/cold_far.asm x_tb_detect, TB_KIND): the stubs that run the game's
                               ;   interrupt routines at the standard clock (x_tb_isr's tb_stubs), past the split's
                               ;   routine (ISR_RAM+ISR_LEN) and before SW_RAM: the V9938's cmd_stopg copy lies there, so
                               ;   the turbo is used with a V9958 only
TB_MODE:   equ TB_RAM+55       ;   their last byte: the port 41h value each routine's exit writes (0: the turbo, in play;
                               ;   1: the standard clock, msx/far13.asm nisr_on)
TB_SPEI:   equ 152             ;   the offsets the stubs patch (asserted beside each routine): isr_rom's ei, sw_isr_rom's,
TB_SWEI:   equ 48              ;   pcm_isr_rom's (msx/sound.asm); each routine's 10 bytes ld a,1 .. in a,(99h) begin at
TB_PCEI:   equ 54              ;   1, 1 and 4
CAM_MAX:   equ MAP_COLS*16-256
WORLD_X0:  equ 256             ; the arcade's world x of the map's column 0
RAM2_AT:   equ 0D680h          ; the code run from RAM (msx/ram2.asm; init copies it from bank RAM2_BANK)
RAM2_END:  equ 0E000h
RAM3_AT:   equ 0EA00h          ; more code run from RAM (msx/ram2.asm's second part, after RAM2's room in
RAM3_END:  equ 0F200h          ; its bank; cr_init copies it at boot): above the variables (E000h-E9CDh),
                               ; below the stack (F380h down)
bk_ai:     equ RAM3_AT         ; its entry points (ram2.asm's second jump table, in this order)
ex_ai:     equ RAM3_AT+3
bk_death:  equ RAM3_AT+6
bk_loss:   equ RAM3_AT+9
sq_head:   equ RAM3_AT+12
wh_ai:     equ RAM3_AT+15
w_room:    equ RAM3_AT+18
w1_new:    equ RAM3_AT+21
w_chk:     equ RAM3_AT+24
w_hud:     equ RAM3_AT+27
ai3:       equ RAM3_AT+30
hop:       equ RAM3_AT+33
dh:        equ RAM3_AT+36
dscr3:     equ RAM3_AT+39
gr_tick:   equ RAM3_AT+42
edt:       equ RAM3_AT+45
edf:       equ RAM3_AT+48
sw_hrow:   equ RAM3_AT+51       ; (cf4c) the colour writers' row hook (ram2.asm; msx/swfar.asm sw_hooks)
SW_HRC:    equ RAM3_AT+72       ;   its colour table's A13-A8 operand
RAMX_AT:   equ 0C300h          ; the maps 2-7 code overlay in MAPRAM (msx/ramx.asm, tools/mkrom.py --ramx;
RAMX_END:  equ 0C500h          ; docs/F5_DESIGN.md 1.3): x_game_init copies it from RAM2's bank, after
RAMX_SRC:  equ 08000h+RAM2_END-RAM2_AT+RAM3_END-RAM3_AT ; RAM3's room there, in every map but 1, whose
                               ; words lie there: only code behind a test of a byte outside MAPRAM calls it
outm32:    equ RAMX_AT         ; its entry points (ramx.asm's jump table, in this order)
en2_rec:   equ RAMX_AT+3
f10c:      equ RAMX_END-28     ;   (F7c) FAR10's entries from FAR6: A = the entry's low byte (msx/ramx.asm)
h_step:    equ RAMX_END-3      ;   (F5's b2) the hostage's slot H, after the street slot's step: the
                               ;   overlay's last entry, at its end (msx/ramx.asm)
RAMX2_END: equ 0C700h          ; (F5's b4b) the overlay's second part, RAMX_END on: maps 2-7's solids
sd_hook:   equ RAMX_END        ;   map_word's end: a solid's cell, its tile
sd_in:     equ RAMX_END+3      ;   gnd_probe, pg_cell on a 0 cell: a solid's ground box
sd_fw:     equ RAMX_END+6      ;   (FAR6's sd_feed) fo_where in FAR5
sdc_tick:  equ RAMX_END+9      ;   RAM2's cr_tick, cr_feed, cr_wallj in maps 2-7 (x_game_init writes them)
sdc_feed:  equ RAMX_END+13
sdc_w2:    equ RAMX_END+17     ;   (shot_new's weapon 2)
sdc_w2d:   equ RAMX_END+21     ;   (rs_shots' end, w2_on: F5's b4c) weapon 2's shot's two sprites
sdc_wallj: equ RAMX_END+25
mw_row:    equ RAMX2_END-7     ;   its variables, the overlay's last bytes (maps 2-7 only): map_word's row,
sd_bank:   equ RAMX2_END-6     ;   the solids' blob's bank (tools/mkrom.py sd_tab) and its cells' address at
sd_cell:   equ RAMX2_END-5     ;   8000h (a word), their count, pg_cell's y (a word)
sd_nc:     equ RAMX2_END-3
gp_y:      equ RAMX2_END-2
sd_s8:     equ RAMX2_END-8     ;   msx/solids.asm's job's temporaries (FAR6: not on the stack): the bank at
sd_k1s:    equ RAMX2_END-9    ;   8000h, k1's state, BC and HL (words)
sd_tbc:    equ RAMX2_END-11
PRS:       equ 0C100h+2*14     ; (F7t2a) map 4's two presses (msx/solids.asm x_prs_tick): LF_RAM + 2 x LF_LEN, the
                               ;   lift slots its one lift leaves free (cleared by x_lift_init at the map's start):
PR_X:      equ 1               ;   state (0 not spawned, 1 down, 2 up, 3 waiting, 4 dying, 5 gone), x, y (words),
PR_Y:      equ 3               ;   the variant, set up (1), y's fraction (0, 80h), the waits' index (+$3C), the
PR_V:      equ 5               ;   wait's or the death's ticks
PR_ON:     equ 6
PR_F:      equ 7
PR_I:      equ 8
PR_C:      equ 9
PR_O:      equ 10              ;   (F7t2a2) its solid's index (msx/solids.asm: kind 4; FFh none)
PR_LEN:    equ 11
r_gh:      equ PRS+2*PR_LEN    ;   (msx/pground_far.asm, map 4 only) the ground he stands on's high byte ($FFB254's:
                               ;   3 a press's box, ground_objects' $381; else 0)
sd_thl:    equ RAMX2_END-13
sd_tix:    equ RAMX2_END-15    ;   (x_sd_tick's object, a word)
sd_rb:     equ RAMX2_END-17    ;   (F7t1c) the animated scenery's burst: 0 none, 1 its dry pass, 2 its real pass (msx/solids.asm sdf_go)
sd_wv:     equ RAMX2_END-16    ;   (b4g) vbl_count's low byte when the redraw last held a cell (feed_step's fs0)
sd_mo:     equ RAMX2_END-18    ;   (F5x) 1: sd_meet found the mover's box drawn the only thing over the cell (msx/mcell_far.asm),
sd_mst:    equ RAMX2_END-19    ;   the cell's work under it (bit 7 its part in the mover's cache, bits 0-2 the next strip),
sd_jt:     equ RAMX2_END-20    ;   cr_tk at the redraw job's start (tools/checkframe.py: the job's age; the dumps' .ramx)
sd_mrq:    equ RAMX2_END-21    ;   1: a cell's part went into the mover's cache, its picture not yet asked again (msx/bikevdp.asm
                               ;   bk_tick starts its job and clears it, on maps 2-7 only: map 1's words lie here)
BITREV:    equ 0CC00h          ; maps 2-7: each byte's bits reversed (x_game_init), for outm32
LDT_HI:    equ RAMX_AT/256-1   ; maps 2-7: ldtab's page (C200h, MAPRAM+512: each byte's nibbles swapped,
                               ; x_game_init), the VDP line loader's table (msx/bikevdp.asm ld_mir; a page
                               ; number, no address label: map 1's words lie there)
FAR_AT:    equ 0A000h          ; code in a ROM bank (FAR_BANK: tools/mkrom.py) mapped at A000h while it
                               ; runs (msx/far.asm; its callers map it: ld a,FAR_BANK / ld (BANK_A000),a)
ed_tick:   equ FAR_AT          ; its entry points (far.asm's jump table, in this order)
ed_feed:   equ FAR_AT+3
ed_idle:   equ FAR_AT+6        ; (wait_tick's idle time) ED-209's cells while it comes
sw_plan:   equ FAR_AT+9        ; (cf4b, msx/swfar.asm: bud32) the second sprite table's line
en_passf:  equ FAR_AT+12       ; (cf4c, robo_sprites) the places of the slots' rows (msx/swfar.asm en_pass)
sw_prepf:  equ FAR_AT+15       ; (robo_sprites) a split's indices, table A's pass
sw_nextf:  equ FAR_AT+18       ; (robo_sprites) a split's next pass
satf:      equ FAR_AT+21       ; (cf4c, robo_sprites) a pass's attribute table (msx/swfar.asm x_sat)
bm_tickf:  equ FAR_AT+24       ; (F7t3g, msx/far16.asm x_edt16) msx/boom.asm bm_tick: a request taken before the grenades
front:     equ FAR_AT          ; (msx/far3.asm, FAR3_BANK) the attract, the title and the start; then
map_end_far: equ FAR_AT+3      ;   (the tick, a map without its boss yet: msx/frame.asm map_end) its end;
cheat_keys: equ FAR_AT+6       ;   (M1G: unused, FAR3 has no cheat slot; msx/far19.asm gk_far19's has them) F5 and F4;
st_open:   equ FAR_AT+3        ;   msx/far2.asm's (FAR2_BANK): PLAYER 1 READY? and the shutter's opening;
flow_go:   equ FAR_AT+6        ;   the stage's end or the game over, then restart (never returns);
ed_clr:    equ FAR_AT+9        ;   (the tick, ED-209's phase 3) the stage's clear on the arcade's time
game_init: equ FAR_AT+12       ;   (init, after the front) the game's set-up (msx/gameinit_far.asm)
camv_dec:  equ FAR_AT+15       ;   (the vertical maps, F4: msx/vscroll_far.asm) the camera's decide
camv_app:  equ FAR_AT+18       ;   and apply (both axes),
v_rows:    equ FAR_AT+21       ;   the row jobs,
camv_rdy:  equ FAR_AT+24       ;   the V9938's tick hold,
lift_tick: equ FAR_AT+27       ;   the lifts (msx/lift_far.asm): their tick, RoboCop on one
lift_go:   equ FAR_AT+30
cad_far:   equ FAR_AT+33       ;   (main, P7) a picture's ticks (msx/frame.asm cad_set)
st_after:  equ FAR_AT+36       ;   (maps 2-7, the tick after the round's gun draw) the tune, control next
bn_fgnext: equ FAR_AT+39       ;   (F6, msx/far9.asm's end) fg_next: the round after the bonus round
        if M6_ON
rs_clr:    equ FAR_AT+9        ;   (restart, msx/game.asm) its clear of the game's RAM (F7s3: room): msx/far29.asm's
RS_BANK:   equ FAR29_BANK      ;   j29_rs since TB134b (msx/rsclr_far.asm), for FAR2's room
        else
rs_clr:    equ FAR_AT+42       ;   (restart, msx/game.asm) its clear of the game's RAM (F7s3: room)
RS_BANK:   equ FAR2_BANK
        endif
bn_entry:  equ FAR_AT          ; msx/far9.asm's (FAR9_BANK, F6): the shooting bonus round (restart's mode 3)
fb_endx:   equ FAR_AT+1FF0h    ; (bn2, V9K) FAR34's (msx/v9k/v9bflow.asm): the bonus round's end (msx/far9.asm bn_next), and
fb_d4x:    equ FAR_AT+1FF3h    ;   D4's start there (msx/gameinit_far.asm, the 3 key)
r4_in35:   equ FAR_AT          ; (jy2, V9K) FAR35's (msx/v9k/v9map4.asm: map 4, round 4): the way in from the bonus round,
r4_end35:  equ FAR_AT+3        ;   a round's clear points, then map 4's end (from FAR34's fl_go), its round's start
r4_rnd35:  equ FAR_AT+6        ;   (FAR34's m4_rnd), STAGE CLEAR on and off in its arrest (msx/far12.asm)
r4_scon35: equ FAR_AT+9
r4_scof35: equ FAR_AT+12
r4_set35:  equ FAR_AT+15       ;   its set loaded (FAR30's v9_mapset: page 0's sites for map 4), D4's intro as by play
r4_d4i35:  equ FAR_AT+18       ;   (msx/rtext.asm x_rt_intro)
r4_lcl35:  equ FAR_AT+21       ;   a new life's closing (msx/cold_far.asm sd_life)
                               ; (nf2, V9K) FAR41 (msx/v9k/v9map5.asm: map 3, round 5) has the same table at the same places: r4_in35 its
                               ;   way in from round 4's end, r4_end35 its own end; r4_scon35, r4_scof35 unused there; (om2) FAR45
                               ;   (msx/v9k/v9map7.asm: map 5, round 7) too, r4_in35 its way in from round 6's end
bt_over:   equ FAR_AT          ; msx/far15.asm's (FAR15_BANK, F13b): BEST PLAYERS live, each through kb_map: GAME
bt_end:    equ FAR_AT+3        ;   OVER's end (msx/far2.asm fg_over) and the ending's (msx/far13.asm nd_after): the
bt_start:  equ FAR_AT+6        ;   record, then restart; a game's start (msx/far3.asm fr_go): the play time from 0;
bt_rows:   equ FAR_AT+9        ;   the attract's rows (msx/far3.asm bp_screen); the name entry (msx/far3.asm x_front,
bt_entry:  equ FAR_AT+12       ;   the front's mode 4)
zj_new:    equ FAR_AT+15       ; (R6b) the packed pictures' jobs (msx/far15.asm x_zj_*, through fx_far): C = a job, queued;
zj_run:    equ FAR_AT+18       ;   C = a VBL count: unpacked till vbl_count reaches it; C = streams: unpacked till no
zj_need:   equ FAR_AT+21       ;   more are unfinished. A = the streams unfinished (tools/zxpics.py)
zr_vram:   equ FAR_AT+24       ; (R7) a field atlas's zero-run stream into VRAM (msx/gameinit_far.asm fo_atlas)
fr_isr:    equ FAR_AT+27       ; (FZ1) msx/far15.asm x_fr_isr: the front's IM 2 and fisr_rom, moved from msx/far3.asm (its room)
bk_rows:   equ FAR_AT+30       ; (TM3H, the V9990 edition) msx/far3.asm bp_rows's cursor rows with no VRAM read
zt_title:  equ FAR_AT+33       ; (om0, the V9990 edition) msx/v9k/v9zt.asm: the title unpacked; the film, its unpacking made ready
zt_film:   equ FAR_AT+36       ;   (msx/far3.asm's far calls)
zt_pat:    equ FAR_AT+39       ; (oc0) the same: map 1's patterns, their unpacking made ready (msx/far3.asm fr_spic); the power-on's two
zt_pwr:    equ FAR_AT+42       ;   seconds with it (msx/v9k/v9boot.asm vb_found)
zj_id:     equ RAMX_AT-19      ; (R6b) the last job queued (zj_new; restart's clear: 0), its streams unfinished:
ZJ_N:      equ RAMX_AT-3       ;   msx/far3.asm bp_screen's picture unpacked already
nd_entry:  equ FAR_AT          ; msx/far13.asm's (FAR13_BANK, F13a): the ending (round 10, mode 3 via msx/far9.asm)
sb_load17: equ FAR_AT          ; msx/far17.asm's (FAR17_BANK, F8b: map 3): the slabs' pictures at the map's start, a
sb_new17:  equ FAR_AT+3        ;   slab's record (msx/far6.asm x_ty_queue), their tick (msx/drumvdp.asm bk_tick_d), their
sb_rul17:  equ FAR_AT+21       ; (nf5) the slabs' and the clamps' ticks in the arcade's turn (msx/v9k/v9gate5.asm j5i_sp)
sb_tick17: equ FAR_AT+6        ;   job's step (msx/liftvdp.asm lv_step)
sb_step17: equ FAR_AT+9
o13_17:    equ FAR_AT+12       ;   (F8b5) the clamp pair's tick (msx/far6.asm tr_13's o13_tick)
sb_job17:  equ FAR_AT+15       ; (FIX32) the job's choice (msx/pvdp.asm pcl_sb)
sb_st17:   equ FAR_AT+18       ; (FIX42) sb_stale (msx/vscroll_far.asm cy_slab)
SB_JOB:    equ 96              ; (F8b) map 3's slabs' job (ed_job 96)
edv16:     equ FAR_AT+24       ; (FIX49) msx/far16.asm's j_edv16: ED-209's voice (msx/ed209.asm ed_fight)
pm_load16: equ FAR_AT          ; msx/far16.asm's (FAR16_BANK, F7t3b): the presses' pictures into page 3 (map 4's start)
pm_need16: equ FAR_AT+3        ;   (F7t3c, msx/press16.asm from msx/pressvdp.asm) what a press wants, its job's bands
pm_band16: equ FAR_AT+6
pm_bmc16:  equ FAR_AT+9        ;   (F7t3e) a band into the crates' explosion's cache, its job step back
pm_bmr16:  equ FAR_AT+12
edt16:     equ FAR_AT+15       ;   (F7t3g) msx/ed209.asm x_ed_tick's first steps, the explosion before the grenades
pm_bmo16:  equ FAR_AT+18       ;   (F7t3h) the explosion's picture over a press's band
bmq16:     equ FAR_AT+21       ;   (F7t3h) msx/boom.asm bm_tick's request: not while a grenade's end is pending
gbm16:     equ FAR_AT+27       ;   (MAG6) msx/gren.asm gj44-gj46: a grenade's union and the crates' explosion's box
okl16:     equ FAR_AT+30       ; (S1c) msx/opl4/okiload.asm (FAR16): the OKI's slots silent, its phrases into an OPL4's wave RAM
pwd16:     equ FAR_AT+33       ; (PW1) msx/opl4/pwdet.asm (FAR16): the OPL4's detection in attempts (opl_init),
pww16:     equ FAR_AT+36       ;   its watch (opl_tick)
mg_tick:   equ FAR_AT          ; msx/far14.asm's (FAR14_BANK, F7t1e): map 4's magnets (msx/magnet.asm; lab 85 only)
mv_step14: equ FAR_AT+3        ;   (F7t1f, msx/magvdp.asm) their picture's job's step, its want after the presses',
mv_tick14: equ FAR_AT+6        ;   their pictures' load at the map's start, a solid's cell under them (sd_meet)
mv_load14: equ FAR_AT+9
mv_meet14: equ FAR_AT+12
mv_hold14: equ FAR_AT+15       ;   (TM1) the R800's picture waits for theirs (msx/magvdp.asm x_mv_hold)
MG_JOB:    equ 88              ; (F7t1f) map 4's magnets' job (ed_job; FAR5's lv_step sends it to FAR14)
pc_mask:   equ FAR_AT          ; msx/far7.asm's (FAR7_BANK, F5's b5): map 2's scenery pieces (msx/pieces.asm):
pc_init:   equ FAR_AT+3        ;   (main's picture) the masks of the set being written; (x_game_init) none held;
bk2_ai:    equ FAR_AT+6        ;   (b5b, msx/isr.asm bk_ai_x) the motorcycle's tick in maps 2-7 (msx/bike2.asm)
scr_init7: equ FAR_AT+9        ;   (b6v: x_game_init through msx/isr.asm far_go; FAR4's until then) the screen's
spr_init7: equ FAR_AT+12       ;   set-up, the sprite tables (msx/scrinit_far.asm, msx/sprinit_far.asm)
rt_stage7: equ FAR_AT+15       ;   (b6g: msx/far2.asm x_flow_go, x_game_init) the texts between the rounds:
rt_intro7: equ FAR_AT+18       ;   the clear's, the next round's intro (msx/rtext.asm)
bk_land7:  equ FAR_AT+21       ; (K3o, msx/bike.asm bk_land through f7_call) map 1's motorcycle's landing tick (msx/bike2.asm)
ex_ai7:    equ FAR_AT+24       ; (K3o, msx/bike.asm x_ex_ai through f7_call) the V9990's explosions' tick (msx/bike2.asm x_ex7)
vb_tick:   equ FAR_AT          ; msx/far8.asm's (FAR8_BANK, map 2's boss bank: st_bbank; F5's b6, moved from
vb_feed:   equ FAR_AT+3        ;   FAR7 by b6b): the van's tick, its job's step (msx/van.asm, through bb_call),
van_wo:    equ FAR_AT+6        ;   a passenger's way out of it (msx/enemies.asm en_step)
ar_tick:   equ FAR_AT          ; msx/far12.asm's (FAR12_BANK, F7h4): map 4's end, the arrest (msx/far2.asm x_ed_clr)
prs12:     equ FAR_AT+6        ; (F7t2a) map 4's presses' tick (msx/press.asm, from msx/far10.asm x_prs10)
st3_12:    equ FAR_AT+9        ; (F7t2a2: FAR10's room) RoboCop's state 3 (msx/st3.asm; msx/far10.asm j_st3_10 through kb_map)
vqm12:     equ FAR_AT+12       ; (F7t2a2) the boss set's movers dropped (msx/vqm10.asm; msx/far10.asm j_vqm10, f12go)
bmf12:     equ FAR_AT+15       ; (F7t3g) msx/press.asm bm_first, from msx/far16.asm x_edt16 (every map)
mfh12:     equ FAR_AT+18       ; (MAG9-S, MG_SLIDE builds) map 4's magnets' strips held and CS, JP (msx/magfast12.asm mf_hold)
mfu12:     equ FAR_AT+21       ;   the strips' 30 map words' sum (mf_sum)
mfc12:     equ FAR_AT+24       ;   BG and PS composed (mf_comp)
mfd12:     equ FAR_AT+27       ;   a move drawn (mf_draw; msx/magfast.asm in FAR14 calls them through fx_far)
TI_2B4:    equ 9+RBV            ; (jy5) map 4's $2B's record in msx/far6.asm ty_rp
W1_PTO:    equ 28              ; (jy5) the place of weapon 1's box pointers in its block at robo_sprites + 25 (msx/far6.asm W1_PT)
msh12:     equ FAR_AT+30       ; (jy5) his shots on a press's or a magnet's box (msx/press.asm x_msh)
ar_29:     equ FAR_AT+3        ;   $29's own tick (F7h6: msx/enemies.asm en_step through msx/far11.asm j_van_wo)
e25_init:  equ FAR_AT+9        ; msx/far22.asm's (FAR22_BANK, F12b0): $25 spawned (F12b: from $27's action 2); tools/mkrom.py
                               ;   checks every j_ entry of a far bank against this file (F8c6: main's build stopped there)
b6_rv:     equ FAR_AT+18       ; (M6c3) msx/far20.asm x_b6_rv: the V9938's flip held for a reveal of round 8's robots
b6_sk:     equ FAR_AT+21       ; (M6c3c) the split's hook on the V9958 (msx/isr.asm b6_spg, msx/boss6.asm x_b6_sk)
b6_init:   equ FAR_AT+9        ; msx/far20.asm's (FAR20_BANK, M6a4: map 6's boss bank, dormant till M6c): boss6_spawn,
b6_tick:   equ FAR_AT+12       ;   the robots' tick (A = those still there), the ENEMY bar's energy (boss_pair_bar)
b6_bar:    equ FAR_AT+15
b5_init:   equ FAR_AT+9        ; msx/far26.asm's (FAR26_BANK, F10d): $2D spawned (A its energy, C its variant) and its
b5_tick:   equ FAR_AT+12       ;   tick (logic, voice, death script), from map 5's boss bank's own tick (F10d2)
bk_tick5:  equ FAR_AT          ; msx/far5.asm's (FAR5_BANK, the engine bank, room r1): the motorcycle's
bk_clear5: equ FAR_AT+3        ;   VDP picture (msx/bikevdp.asm): its tick, its clear, its job's step
bk_feed5:  equ FAR_AT+6        ;   (through msx/isr.asm bk_tick_w, bk_clear_w, bk_feed_w);
pm_tick5:  equ FAR_AT+9        ;   (F7t3c) map 4's presses' tick (msx/pressvdp.asm) from msx/press.asm pm_early (FAR12)
lv_page5:  equ FAR_AT+12       ;   (F7t1f) for map 4's magnets (msx/magvdp.asm, FAR14, through fx_far): the page's map
lv_obst5:  equ FAR_AT+15       ;   x (msx/liftvdp.asm lv_page), what stands over a job's box (lv_obst), the scroll's
bksc_h5:   equ FAR_AT+18       ;   work first (msx/bikevdp.asm bksc_h), a job's end (bp_out); (F8b) map 3's slabs'
bp_out5:   equ FAR_AT+21       ;   job (msx/far17.asm) takes lv_obst5, bksc_h5, bp_out5 and vm_copy5
vm_copy5:  equ FAR_AT+24
x5_bpskip: equ FAR_AT+27       ;   (M6a2) bp_skip with the rectangle's first line in E, for maps 6-7's cage (msx/cagevdp.asm,
                               ;   FAR21, which also takes bksc_h5, bp_out5 and vm_copy5)
                               ;   (ROOM1: the play-field objects' job and the ITEM marker went to FAR18)
ty_init:   equ FAR_AT          ; msx/far6.asm's (FAR6_BANK, the type bank, F5a's a7; a map's st_xbank names
ty_queue:  equ FAR_AT+3        ;   its type bank, and a later one keeps these offsets): ty_init, the map's
ty_spawn:  equ FAR_AT+6        ;   types into ty_idx (x_game_init, through far_go), then the hooks' entries
ty_ai:     equ FAR_AT+9        ;   (msx/enemies.asm tyx: A = the entry's offset, ty_queue - FAR_AT ...):
ty_move:   equ FAR_AT+12       ;   sp_slot, en_spawn, x_ai3, en_move, en_hits, en_death, x_hop and
ty_hits:   equ FAR_AT+15       ;   score_add for the types the bank plays (docs/F5_DESIGN.md 4.1, 4.3)
ty_death:  equ FAR_AT+18
ty_hop:    equ FAR_AT+21
ty_pts:    equ FAR_AT+24
ty_o1:     equ FAR_AT+27       ;   F5's b1, type $01 on map 2's rules (o1_new): its doorway and the van's
ty_o1s:    equ FAR_AT+30       ;   riders (msx/obj01.asm o1_x), its first action at its spawn (en_spawn), the
ty_o1k:    equ FAR_AT+33       ;   kneel (action 7)
                               ; FAR_AT+36: spare (F5x3: the solids' set-up went to FAR19, sd_init19)
sd_tick6:  equ FAR_AT+39       ; msx/solids.asm's (in FAR6, F5's b4b): maps 2-7's solids each tick,
                               ;   the redraw job, the knock-back's wall (msx/ramx.asm's stubs)
sd_feed6:  equ FAR_AT+42
sd_wallj6: equ FAR_AT+45
sd_w2new6: equ FAR_AT+48
sd_w2d6:   equ FAR_AT+51       ;   (F5's b4c) weapon 2's shot's two sprites (rs_shots' end)
ty_o1g:    equ FAR_AT+54       ;   (b4e, T1-07) type $01's obj_ground_walk: a wall's jump or turn, a crate's
                               ;   top (o_gwalk), maps 2-7
df_tick6:  equ FAR_AT+57       ;   (b4h) the flying drum's job's box (msx/drumvdp.asm df_tick: msx/isr.asm f6_call;
                               ;   F7b: weapon 2's pictures for D went to FAR10)
w2pv10:    equ FAR_AT          ; msx/far10.asm's (FAR10_BANK, F7b's room): (x_game_init, after pv_pics4) weapon 2's
pg_aim:    equ FAR_AT+3        ;   pictures for item D and the lifts' pictures into VRAM; RoboCop on the arcade's
pg_ground: equ FAR_AT+6        ;   ground, the maps but 1 (msx/pground_far.asm, FAR5's until F7b, FAR2's until
pg_air:    equ FAR_AT+9        ;   room r1: msx/robocop.asm pg_*_w), RoboCop knocked back (msx/knock.asm, FAR5's
kb_hit:    equ FAR_AT+12       ;   until F7b, FAR2's until room r1, FAR's until F4b-2): player_hit_check's part,
kb_tick:   equ FAR_AT+15       ;   his state 4 (msx/robocop.asm kb_far)
o0f10:     equ FAR_AT+18       ;   (F7c) the rifle sniper's states (msx/far6.asm o0f_tick, through f10c) and
dmk10:     equ FAR_AT+21       ;   its drop's rifle (msx/solids.asm x_sd_tick; F7d: the rifle in sprites, its rows,
rfxy10:    equ FAR_AT+24       ;   colour rows and the ITEM marker's pattern put back: msx/m1far.asm mk_xy, mk_col)
rfcol10:   equ FAR_AT+27
rfbk10:    equ FAR_AT+30
st3_10:    equ FAR_AT+33       ; (F7f) msx/far10.asm's: RoboCop's state 3, held by map 4's claws (msx/st3.asm, msx/robocop.asm)
vqm10:     equ FAR_AT+36       ; (F7f2) msx/far10.asm's: the movers dropped at map 4's boss set-up (msx/vqm10.asm)
b4ld10:    equ FAR_AT+39       ; (F7f2) msx/far10.asm's: the boss set's pieces' lines (msx/b4load10.asm)
q_push10:  equ FAR_AT+42       ; (F7j) msx/far10.asm's: map 4's queues, the spawner's push and the street slot's turn
q_turn10:  equ FAR_AT+45       ;   (msx/enemies.asm through msx/ramx.asm qx_push, qx_turn and f10c: map 4 only)
qx_turn:   equ f10c-14         ; (F7j) msx/ramx.asm's, before j_f10c: map 4's street queue's hooks from the fixed code
qx_push:   equ qx_turn-9       ;   (msx/enemies.asm spawner, sp_turn), and their state (msx/ram.inc q_dat) before them
q_exp:     equ RAM2_END-11-3*V9K ; (K4f: 3 more bytes on the V9990)
                               ; (F7j) msx/ram2.asm's last bytes: sp_turn's expiry of a waiting street enemy (none on map 4)
g_gatef:   equ FAR_AT+15       ; (K4f) FAR24's (M1C: from FAR30) (msx/v9k/v9boot.asm): the gate (C = a queue: CY it comes, NC it waits)
g_moref:   equ FAR_AT+18       ; (K4f) FAR24's (M1C: from FAR30): tk_more on the V9990 (NZ: the picture before the next tick)
g_edinf:   equ FAR_AT+21       ; (K4k) FAR24's (M1C: from FAR30): ED-209's entrance, room on its lines (CY: it comes now)
g_fullf:   equ FAR_AT+27       ; (K4k) FAR24's (M1C: from FAR30): a street record with its queue full (CY sq_push, NC Z apart, NC NZ again)
g_bikef:   equ FAR_AT+24       ; (K4i) FAR24's (M1C: from FAR30): the bike's record at the street queue's head, the others kept (CY: done)
g_bkff:    equ FAR_AT+1F00h    ; (m2s16, V9K) FAR24's: sq_head (msx/ram2.asm x_sqh2): the bike's record with the street's queue full
g4_gatef:  equ FAR_AT          ; (jy5, V9K) FAR36's: map 4's crowd gate (msx/v9k/v9gate4.asm, from msx/v9k/v9gate.asm g2_gate)
r4_ramf:   equ FAR_AT+6        ; (jy5, V9K) FAR36's: map 4's places in the RAM code (msx/v9k/v9gate4.asm r4_ram, from msx/far7.asm sih4)
r4_rulf:   equ FAR_AT+12       ; (jy10, V9K) FAR36's: the rules' page made (msx/v9k/v9gate4.asm r4_rul, from msx/v9k/v9map4.asm r4_set)
x7_m4f:    equ FAR_AT+9        ;   and its explosions' slot's tick (x7_m4, from msx/ram2.asm x4_ex7)
gr_hit4:   equ FAR_AT+01FFDh   ; (jy5, V9K) FAR18's: map 4's grenades (msx/gren4.asm, from msx/thrower.asm grt_h)
w3_4:      equ FAR_AT+01FFDh   ; (jy5, V9K) FAR40's: weapon 3's shot's tick (msx/solids.asm w3_tick, from msx/v9k/v9gate4.asm j4i_pk)
r5_offf:   equ FAR_AT          ; (nf2, V9K) FAR43's (msx/v9k/v9gate5.asm, map 3, round 5): map 3's places in page 1's RAM copy out (none in: nothing),
r5_onf:    equ FAR_AT+3        ;   in (both from msx/v9k/v9gate4.asm r45_on, at every round's set-up),
r5_ramf:   equ FAR_AT+6        ;   its places in RAM2, RAM3 and the overlay (msx/far7.asm sih5),
g5_gatef:  equ FAR_AT+9        ;   its crowd gate (C = a queue: CY it comes now, NC it waits),
r5_rulf:   equ FAR_AT+12       ;   its rules' page made, at its set's load (msx/v9k/v9map5.asm r4_set)
                               ;   (om2) FAR47 (msx/v9k/v9gate7.asm, map 5, round 7) has the same five at the same places
r4_onf:    equ FAR_AT+3        ; (jy5, V9K) FAR36's: map 4's own code in the RAM copy of page 1, on or off (msx/scrinit_far.asm)
; (jy5, V9K) What map 4 changes in the code copied into RAM at every round's set-up (RAM2, RAM3, the overlay: msx/v9k/v9gate4.asm r4_ram,
; after the copies and on map 4 alone): maps 1 and 2 run test ROM 54's bytes at test ROM 54's places. Each file checks its own
X4_BMC:    equ RAM2_AT+8B8h     ; msx/ram2.asm, in x_en_room's dead room: bm_reqc's on map 4,
X4_EXS:    equ RAM2_AT+8BFh     ;   ex_spawn's (the explosions' table EX4),
X4_EXF:    equ RAM2_AT+8E1h     ;   ex_first's end,
X4_EX7:    equ RAM2_AT+8F1h     ;   x_ex_ai's;
X4_END:    equ RAM2_AT+913h     ;   the room's end: bm_reqc, its first three bytes a place too
X4_S3:     equ RAM3_AT+225h     ; msx/bike.asm exf_e
X4_S4:     equ RAM3_AT+239h     ; msx/bike.asm x_ex_ai
X4_S5:     equ RAM3_AT+6F7h     ; msx/thrower.asm grt_h
X5_TW:     equ RAM3_AT+530h     ; (nf5: map 3's) msx/thrower.asm thw2
X5_TE:     equ RAM3_AT+56Ch     ; msx/thrower.asm th_end
X5_GS:     equ RAM3_AT+634h     ; (nf6: map 3's) msx/thrower.asm gr_spawn
X4_X1:     equ RAMX_AT+1Eh      ; msx/ramx.asm xl2_p
X4_X2:     equ RAMX_AT+73h      ;   xl2_e
X4_X3:     equ RAMX_AT+56h      ;   xl2e (jy10: past a free slot's turn)
X4_HS:     equ RAMX_AT+191h     ;   x_hit_s, x_hit_e (in q_dat's room: no rule of F7j's runs here)
X4_HE:     equ RAMX_AT+19Ch
X4_B1:     equ RAMX_AT+76h      ;   the type bank's operands: x_sm2x, sdc_a, sdfw_a
X4_B2:     equ RAMX_AT+224h
X4_B3:     equ RAMX_AT+23Fh
X4_SDI:    equ RAMX_AT+32Ch     ;   (jy10) x_sd_in: sdi0b, a row with solids; sdi0c, its walk; what it keeps of BC, DE and HL (= x)
X4_SDC:    equ RAMX_AT+33Bh
X4_SDB:    equ RAMX_AT+3DBh
X4_SDD:    equ RAMX_AT+3DEh
X4_SDH:    equ RAMX_AT+3E1h
X8_SDX:    equ RAMX_AT+38Dh     ;   (oc4) and its two compares, across and down, for map 6's bars (msx/v9k/v9gate5.asm j8i_sx)
X8_SDY:    equ RAMX_AT+3C4h
g_blogf:   equ FAR_AT+30       ; (CR2, CR2W lab builds) FAR24's: CY while map 1's street backlog lasts (msx/v9k/v9gate.asm v9g_blog)
g_scwf:    equ FAR_AT+33       ; (CR2, CR2W 3) FAR24's: CY the camera holds this tick (v9g_scw)
flg10:     equ FAR_AT+48       ; (F7j4) msx/far10.asm's: over the table's 32, the effects give way first (robo_sprites rs_rm)
tip10:     equ FAR_AT+51       ; (F7j5) msx/far10.asm's: the rifle's tip last where a line holds over 8 (robo_sprites)
tipc10:    equ FAR_AT+54       ; (F7j5) its colour rows at its place (msx/swfar.asm x_sat's end)
an10:      equ FAR_AT+57       ; (F7t1) msx/far10.asm's: the animated scenery's frames (msx/solids.asm x_sd_tick, f10c)
mt10:      equ FAR_AT+60       ; (F7t1c) msx/far10.asm's: sd_meet, the solids' cells' wait under a VDP object (msx/solids.asm sdf_rok, f10c)
prs10:     equ FAR_AT+63       ; (F7t2a) msx/far10.asm's: map 4's presses (msx/solids.asm x_sd_tick through f10c)
B4DIE_AT:  equ FAR_AT+66       ; (F7h2) msx/far10.asm's data after its jump table: map 4's boss set's death script (5 bytes a
                               ;   pair), read at 8000h by msx/boss4.asm bl_step; then the pieces' table
B4TAB_AT:  equ FAR_AT+66+160   ; (F7f) msx/far10.asm's data after the death script: map 4's boss pieces' table (b4_tab), read
                               ;   at 8000h (FAR10_BANK mapped there) by msx/boss4.asm in FAR11
map_set:   equ FAR_AT          ; msx/far4.asm's (FAR4_BANK, the set-up bank, room r1; x_game_init calls it
tx_on:     equ FAR_AT+3        ;   through msx/isr.asm far4_go): the map's set (its palette, its pictures'
tx_off:    equ FAR_AT+6        ;   banks), the texts' entry 11 (msx/far2.asm x_st_open, fg_over: READY? and
                               ;   GAME OVER as on map 1; the screen's set-up and the sprite tables FAR7's
                               ;   since b6v)
                               ;   (ROOM1: the cold parts went to FAR19, the budget's line work to FAR18)
pv_pic4:   equ FAR_AT+9        ;   cf2d (item D, msx/pvdp.asm): a picture's projectiles the VDP's (robo_sprites)
pv_run4:   equ FAR_AT+12       ;   and their job after its VBL (feed_step: msx/scroll.asm pv_run_w)
pv_fix4:   equ FAR_AT+15       ;   cf2e: another object's command over their boxes repaired (msx/vdp.asm)
pv_pics4:  equ FAR_AT+18       ;   cf2g: their pictures after the field's atlas (msx/gameinit_far.asm)
vfh4:      equ FAR_AT+21       ;   b6v: gn_copy's hidden page while map 2's van has two pages (vf_on)
pv_col4:   equ FAR_AT+24       ;   FIX23: the V9938's new column built, the pictures that meet it (scroll.asm fs38)
omst18:    equ FAR_AT+45       ; (FIX49) msx/far18.asm's msx/omirror.asm: ED-209's job's steps 20-23, an enemy's
omsp18:    equ FAR_AT+48       ;   spawn's virtual slot (msx/cold_far.asm x_en_spawn), the tick's (msx/far16.asm x_edt16)
omtk18:    equ FAR_AT+51
enem18:    equ FAR_AT+54       ; (PERF1) msx/far18.asm's msx/enrows_far.asm: robo_sprites' en_emit (the enemies' rows)
bud18:     equ FAR_AT          ; msx/far18.asm's (FAR18_BANK, ROOM1): cf2's sprite budget's lines and the projectiles'
pjr18:     equ FAR_AT+3        ;   tiers (budget), their rows and colour rows (robo_sprites: msx/bud_far.asm, FAR4's
pjc18:     equ FAR_AT+6        ;   until ROOM1), cf4b's cuts after all
cut18:     equ FAR_AT+9
fo_feed18: equ FAR_AT+12       ;   the play-field objects' job (msx/fojob.asm, FAR5's from room r1 until ROOM1):
fo_where18: equ FAR_AT+15      ;   fo_feed (feed_step), fo_where (msx/crates.asm x_cr_feed, msx/ramx.asm x_sd_fw),
ff_strip18: equ FAR_AT+18      ;   and the helpers msx/fieldnb.asm's fo_patch and fo_nbr call (run from RAM, from the
fo_go18:   equ FAR_AT+21       ;   job's steps: FAR18 is mapped then)
fo_frame18: equ FAR_AT+24
fo_ent18:  equ FAR_AT+27
mk_xy18:   equ FAR_AT+30       ;   the ITEM marker (msx/m1far.asm, FAR5's until ROOM1: msx/crates.asm, robosprites.asm
mk_one18:  equ FAR_AT+33       ;   call them, FAR18 mapped first) and the grenade as a target (msx/thrower.asm). (ot0: these two in
                               ;   this order, as FAR12's msh12 has the first's place where the two banks are one: tools/mkrom.py --join)
mk_col18:  equ FAR_AT+36
gr_hit18:  equ FAR_AT+39
hprep18:   equ FAR_AT+42       ;   (FIX27, msx/field.asm en_prep_h) slot 1's killed gunman: msx/fojob.asm x_hprep
st_dying19: equ FAR_AT         ; msx/far19.asm's (FAR19_BANK, ROOM1): the fixed code's cold parts (msx/cold_far.asm,
en_spawn19: equ FAR_AT+3       ;   FAR4's from room r2 until ROOM1, through msx/isr.asm cold_jp): RoboCop's death (his
ed_first19: equ FAR_AT+6       ;   state 6), an enemy's spawn fields, a death's first step (the cry, o1_dies), the
vdp_det19: equ FAR_AT+9        ;   VDP's ID (restart), F5's b2: RoboCop's state 2 (49 ticks after a hostage's death),
st_two19:  equ FAR_AT+12       ;   the sprites' rows against the scenery's shake (robo_sprites)
shk_sat19: equ FAR_AT+15
w2pv19:    equ FAR_AT+18       ;   the map's start's pictures (msx/pvload_far.asm, FAR10's until ROOM1: its x_w2pv10's
                               ;   stub through msx/isr.asm fx_far)
cg_load:   equ FAR_AT          ; msx/far21.asm's (FAR21_BANK, M6a2: map 6's), through msx/isr.asm fx_far: the cage's
cg_tick:   equ FAR_AT+3        ;   picture and blocks at the map's start (msx/pvload_far.asm lv_load), its tick and its
cg_step:   equ FAR_AT+6        ;   job's steps (msx/liftvdp.asm lv_tick, lv_step: the first lift's look 1), the lifts'
cg_trim:   equ FAR_AT+9        ;   boxes drawn against a row job (msx/vscroll_far.asm lv_trim: every map, C = the row)
cg_vneed21: equ FAR_AT+12      ;   (M6b2c) NZ while a row job runs or the view's rows are not all drawn (msx/rbjob.inc dl_build)
mb19:      equ FAR_AT+21       ;   (F5x, msx/mcell_far.asm) a solid's cell under the mover's box drawn: sd_meet's last test
mc19:      equ FAR_AT+24       ;   (msx/far10.asm) and its commands (msx/solids.asm sdf_free)
sd_init19: equ FAR_AT+27       ;   (F5x3, msx/sdinit_far.asm) maps 2-7's solids at the map's start (FAR6's until F5x3)
B5Q_TOP:   equ 130             ; (F12c36) msx/boss5.asm's B5_TOP, B5_BAND_X and B5_BAND_L for msx/mcell_far.asm x_sdb19
B5Q_X:     equ 44              ;   (FAR19's unit; msx/ram.inc B5Q_SET): msx/boss5.asm checks that they are its own
B5Q_L:     equ 576
sdb19:     equ FAR_AT+30       ;   (F12c36, msx/solids.asm sdf_free, map 5 from its boss point) a solid's cell into boss 5's
                               ;   band too (msx/mcell_far.asm x_sdb19)
tb_isr19:  equ FAR_AT+33       ;   (TRB1, msx/isrfar.asm x_isr_copy through fx_far) a Z80 turbo's stubs (msx/cold_far.asm x_tb_isr)
gk_far19:  equ FAR_AT+36       ;   (FIX28b, a test build: msx/input.asm lab_keys) its keys 9, 0, 1-3, 6-8 (x_grade_keys)
bk_far19:  equ FAR_AT+39       ;   (M6d, a test build: msx/hud.asm hud_update through fx_far) key 4's ENEMY (x_boss_key)
ff_init23: equ FAR_AT          ; msx/far23.asm's (FAR23_BANK, F10b): map 5's fixed fighters (the turrets $1F, the spikes
ff_tick23: equ FAR_AT+3        ;   $17) set up, their tick, and a projectile at a speed of its type (pj_fire23: A the
pj_fire23: equ FAR_AT+6        ;   direction, C the type, HL x, DE y, B the speed before the Difficulty's)
ff_hook23: equ FAR_AT+9        ;   (F10b2) msx/ramx.asm sd_hook's fighter cell: its tile (msx/scroll.asm sdh_ff's stub)
ff_job23:  equ FAR_AT+12       ;   (F10b4) the fighters' solid's job (msx/solids.asm sdf_go, through fx_far)
sh01_23:   equ FAR_AT+15       ;   (F10c) type $01's and the gunman's shots (msx/obj01.asm o1_shoot, msx/enemies.asm
sh02_23:   equ FAR_AT+18       ;   gm_shoot): their muzzles by +$1E and frame, +$1E 6 the flame at its speed
m5q23:     equ FAR_AT+21       ;   (F10c2, M5_CAP 2) map 5's street slot free and its queue empty: the up-high queue's next
                               ;   trooper there (msx/far10.asm x_q_turn10), two at once
rb_new23:  equ FAR_AT+24       ;   (F10f2, RBV 1) map 5's dome robots $1C: a record into a free block (msx/far6.asm
rb_tick23: equ FAR_AT+27       ;   x_ty_queue, queue 4), their ticks (msx/drumvdp.asm bk_tick_d), a robot's tick in
o1c23:     equ FAR_AT+30       ;   the working block (msx/far6.asm tr_1c's o1c_tick)
rb_step23: equ FAR_AT+33       ;   (F10f4, RBV 1) their drawing job's next command (msx/liftvdp.asm lv_step, RB_JOB),
rb_load23: equ FAR_AT+36       ;   their pictures into VRAM (msx/pvload_far.asm x_w2pv19, every map's start)
rf_hand23: equ FAR_AT+39       ;   (F10f4c, RBV 1) map 5's fight: the slab job stopped at the set-up's last step
rf_load23: equ FAR_AT+42       ;   (F10f4c, RBV 1) the dome robots' pictures into their homes (msx/rbf23.inc)
rf_dfix23: equ FAR_AT+45       ;   (RD5c, RBV 1) item D's boxes repaired in every union of $2D's job (msx/rbf23.inc)
rb_init23: equ FAR_AT+48       ;   (M6b3b, RBV 1 and M6_ON 1) map 5's dome robots' blocks free (msx/far28.asm x_ff_init)
rb_lend23: equ FAR_AT+51       ;   (M6b2c, RBV 1 and M6_ON 1) map 6: Z when the robots' list lent the channel to a cage's job
dl_cgm23:  equ FAR_AT+57       ; (F12c24, RBV 1 and M6_ON 1: msx/cagevdp.asm cg_job) maps 6-7: NZ when a cage job's union meets
                               ;   an item of the robots' list not yet copied (msx/rbjob.inc dl_cgm)
rb_rl23:   equ FAR_AT+54       ; (M6c4: msx/boss6.asm b6_susp) map 6: RB5's slabs at page 3's line 864 on loaded again
ff_init28: equ FAR_AT          ; msx/far28.asm's (FAR28_BANK, M6b3b, M6_ON 1 only: the Makefile adds the bank then): the fixed
ff_tick28: equ FAR_AT+3        ;   fighters and every map's tables, FAR23's entries at the same offsets (msx/fighters.inc)
pj_fire28: equ FAR_AT+6
ff_hook28: equ FAR_AT+9
ff_job28:  equ FAR_AT+12
dbm_new27: equ FAR_AT+12       ; (ot0: this one and bu_want27, bf_draw27 and bu_fill27 have each other's places: FAR16 and this bank are one, --join)
                               ; msx/far27.asm's (FAR27_BANK, BM1, RBV 1 only: the Makefile adds the bank then), all
dbm_upd27: equ FAR_AT+3        ;   through fx_far: robot_bomb (msx/far23.asm o1c_open), the bombs' ticks (msx/bullets.asm
dbm_pat27: equ FAR_AT+9        ; (BM3) the bombs' ball's patterns into VRAM (the set-up: msx/sprinit_far.asm)
bu_want27: equ FAR_AT          ; (BM3b, RBV 1) map 5's bombs' bursts drawn by the robots' drawer in the walk (msx/far27.asm,
bu_item27: equ FAR_AT+15       ;   from msx/rbjob.inc): an item wanted, an item added, a tile cell into the scratch, a
bu_fill27: equ FAR_AT+36       ;   burst's picture cut to an item, the records at the list's end, the strip's slots held
bu_pc27:   equ FAR_AT+21
bu_rec27:  equ FAR_AT+24
bu_hold27: equ FAR_AT+27
bf_want27: equ FAR_AT+30       ; (BM3d, RBV 1) map 5's bombs' bursts in the fight's job (msx/far27.asm, from msx/boss5.asm
bf_uni27:  equ FAR_AT+33       ;   and msx/b5rob.inc): the job's poses, the unions, a pose drawn, a page's records the
bf_draw27: equ FAR_AT+18       ;   job's, the hand-over
bf_flip27: equ FAR_AT+39
bf_hand27: equ FAR_AT+42
bu_reg27:  equ FAR_AT+45       ; (M6S2h, M6_ON 1) the bursts into map 6's region (msx/rbjob.inc sbr6)
RBM_AT:    equ 0C83Fh          ; (M6b2b, M6_ON 1) the dome robots' RAM on maps 5-6, out of map 6's lifts (LF_RAM) and row
                               ;   table: msx/far23.asm RB_BLK, RB_ON, RB_TK, then msx/rbjob.inc RJR (C83Fh-C8BEh), before
                               ;   RB_SAV (C8C0h-C8E8h); C760h-C8FFh, maps 2-7's free bytes after the fighters' stream
RJ_VY6:    equ 864             ; (M6b2b) map 6: the robots' windows and scratch, page 3's lines 864-911 (DW_VY's 720 on map 5)
BU_VY6:    equ 768             ; (M6b2b) map 6: the bursts' strip, page 3's lines 768-799, x 0-127 (BU_VY's 688 on map 5)
RG6:       equ 0CB44h          ; (M6b2b, map 6) the dome robots' region (x word, page line, width, lines, then 1: any), LVD + 0-4
                               ;   and LV_ANY's on map 5 (LVD is map 6's first cage block); +6: an item's box (x word, line,
                               ;   width, lines)
RB_PQ:     equ RG6+11          ; (M6b2b, map 6) the dome robots' records waiting for the live cap (one): the count, then
RB_PQN:    equ 6               ;   RB_PQN records, the oldest first
RBM_B:     equ 0C8E9h          ; (M6b2b, M6_ON 1) msx/rbjob.inc RJB, then BU_P and BU_H (C8E9h-C8FFh), after RB_SAV
        if M6_ON
BU_P:      equ RBM_B+15        ; (M6b2b) after RJB
        else
BU_P:      equ MAPRAM+118      ; (BM3b, RBV 1, map 5's walk) 4: burst k's poses: the low nibble drawn (0 none, 2-7), the
                               ; high one wanted by the list (after msx/rbjob.inc's RJR, before FF_RAM: its guard)
        endif
BU_H:      equ BU_P+4          ; 4: the page's first map column held when burst k was put in the list
        if M6_ON
BU_U:      equ RBM_AT+103      ; (msx/rbjob.inc SBU) the union; the steps' temporaries (M6b2b: RJR + 20)
BU_T:      equ RBM_AT+111      ; (msx/rbjob.inc SBT) more temporaries (M6b2b: RJR + 28)
        else
BU_U:      equ MAPRAM+93       ; (msx/rbjob.inc SBU) the union; the steps' temporaries
BU_T:      equ MAPRAM+101      ; (msx/rbjob.inc SBT) more temporaries; +2 and +4 dl_load's window (its top, its x)
        endif
        if M6_ON
BU_DL:     equ RB_PQ+1+RB_PQN  ; (msx/rbjob.inc DL: M6S2b's place after RB_PQ, CB56h) the list: +0 its items, +3 DL_A, +4 DL_B, +5 DL_M, +7 its items
        else
BU_DL:     equ MAPRAM+32       ; (msx/rbjob.inc DL) the list: +0 its items, +3 DL_A, +4 DL_B, +5 DL_M, +7 its items
        endif
        if M6_ON
BU_LD:     equ RBM_B+13        ; (msx/rbjob.inc RJ_T0) 1: the strip in VRAM (M6b2b: RJB + 13)
BU_OFF:    equ RBM_B+12        ; (msx/rbjob.inc RJ_OFF) (M6b2b: RJB + 12)
        else
BU_LD:     equ MAPRAM+0100h+96 ; (msx/rbjob.inc RJ_T0) 1: the strip in VRAM
BU_OFF:    equ MAPRAM+0100h+95 ; (msx/rbjob.inc RJ_OFF)
        endif
BU_RN:     equ 2               ; (msx/far23.asm RB_N)
BU_VY:     equ 688             ; the bursts' strip: the tile cache's rows 11-12, x 0-127 (held from the first robot)
BU_S0:     equ 11*16           ; its first slot
BU_DSX:    equ 128             ; (msx/rbjob.inc DS_X, DS_Y) the drawer's scratch
BU_DSY:    equ 720
BB_PAT:    equ 41              ; (BM3) the ball's sprite patterns 41-44 (pose 0 A, B, pose 1 A, B), free on map 5 (bm2.md 3)
dbm_clr27: equ FAR_AT+6        ;   eb_update) and every bomb gone (proj_clear: msx/boss5.asm; the set-up: sprinit_far)
m26_hit27: equ FAR_AT+48       ;   (FIX35b) map 7's homing missile: his shots, his punch, its touch (msx/ed25.asm m26_one)
m26_end27: equ FAR_AT+51       ;   (FIX35b) its end and its explosion (msx/ed25.asm m26_end)
DBM_T:     equ 20              ; (BM1, RBV 1) a bomb slot's +0 while it lives (the arcade's projectile type 4; BM1b: the
                               ; bombs' own slots, msx/ram.inc DBM_S0-DBM_S3; any other value is a free slot)
DBM_Z:     equ 21              ; (BM2, RBV 1) a bomb slot's +0 in the tick it was freed (msx/far27.asm dbm_free): taken
                               ; by no new bomb until the next tick's dbm_upd makes it 0, as in the arcade's order
RB_JOB:    equ 104             ; (F10f4) map 5's dome robots' job (ed_job 104: msx/rbjob.inc)
RJ_WT:     equ MAPRAM+252      ; (F10f4c3, RBV) 1: the robots' job's last step declined in the pump (msx/rbjob.inc sbs_tile),
                               ;   so msx/bikevdp.asm x_bk_feed does not call it again at once (map 5 only: ed_job RB_JOB)
RJ_SU:     equ MAPRAM+253      ; (F10f4c4, RBV) 1: the robots' job started in the fight's set-up (cut to the page shown:
                               ;   msx/rbjob.inc sb_hc), so msx/bikevdp.asm x_bk_feed gives feed_step's calls to its band's cells
RJ_CH:     equ VARS+254        ; (RD3b, RBV) the robots' list's channel: RB_JOB from its build (msx/rbjob.inc dl_build) to its
                               ;   end, else 0. Built while another job holds ed_job, the list waits for that job's end:
                               ;   msx/ed209.asm x_ed_feed then gives it the channel, before ex_job; msx/isr.asm rb_drain ends
                               ;   both. Read on every map (rb_drain before every picture): a byte of its own, VARS+254 after
                               ;   msx/ram.inc st_step (FIX25: at E2FDh, RD3b's "free" byte, it was map 4's ar_joy, whose 84h
                               ;   and 88h rb_drain took for a list and x_ed_feed for the job 80h: the arrest hung)
fc_ys24:   equ FAR_AT          ; msx/far24.asm's (FAR24_BANK, F7t2c): the clear's shutter over the sprites shown
fc_hide24: equ FAR_AT+3        ;   (msx/far2.asm fx_close's stubs through msx/isr.asm fx_far)
fc_nospr24: equ FAR_AT+6       ;   (HF1) msx/far2.asm fx_nospr's: both sets' and table B's sprites hidden
pc_mask24: equ FAR_AT+9        ; (TRX1, PC_R8MAPS) FAR24's copy of msx/pieces.asm (msx/pieces_r8.asm): map 3's
pc_init24: equ FAR_AT+12       ;   stair flights on the turbo R's R800, from FAR7's x_pc_mask and x_pc_init (p1_r8)
SW_RAM:    equ 0D0B0h          ; (cf4b) the switch's interrupt routine (msx/isrfar.asm sw_isr_rom), the Z80's,
SW_GAP:    equ 4               ;   after the split's and cmd_stopg's copies; its turns from S#1's read to R#5
SB_ROWS:   equ 43              ; (cf4b) sat_buf's rows (msx/ram.inc: 173 bytes): his, the enemies', tiers 1, 2
PACE_D:    equ 12              ; (P7's pace, V9938: msx/far2.asm x_cad_set) px from the page's edge
FL_CLEAR:  equ 1               ; flow: the stage cleared (ED-209 gone, its jingle played),
FL_OVER:   equ 2               ;   no life left
LIVES:     equ 3               ; RoboCop's lives a game (the user's choice, 2026-11-10: the arcade has
                               ; one and continues with coins, the port none)
SND_BANK:  equ 03Fh            ; msx/sound.asm (tools/mkrom.py --snd): bank 3Fh at 8000h, the SCC's
SND_AT:    equ 08000h          ; registers at 9800h with it; its entry points:
snd_tick:  equ SND_AT          ;   the VBL's
snd_init:  equ SND_AT+3        ;   init's (the chips silent)
pcm_vbl:   equ SND_AT+6        ;   the effects at the VBL (requests, the VBL's refill),
pcm_line:  equ SND_AT+9        ;   at a line interrupt of theirs,
pcm_split: equ SND_AT+12       ;   after the split's writes,
en_snd:    equ SND_AT+15       ;   an enemy's sound (A = the event: msx/sound.asm x_en_snd),
PCM_NEV:   equ 6               ; the effects' refills a frame (msx/sound.asm pcm_sch): the VBL's, the line interrupts', the split's
PCM_SPL:   equ PCM_NEV-1       ;   (the last)
pcm_front: equ SND_AT+18       ;   (the front, after snd_init) the effects there (x_pcm_front)
opl_res:   equ SND_AT+21       ;   (S1ab) x_ending: an OPL's tune kept in SND_KEEP written again (msx/opl4/player.asm)
pw_fw:     equ SND_AT+24       ;   (PW1) msx/opl4/pwdet.asm's (FAR16) calls into msx/opl4/player.asm: fw1 (A 0 bank 0, 2 bank 1),
pw_wr:     equ SND_AT+27       ;   wv_r,
pw_rdy:    equ SND_AT+30       ;   oi_rdy,
pw_ms:     equ SND_AT+33       ;   oi_ms,
pw_set:    equ SND_AT+36       ;   oi_set (the start-up's registers),
pw_fm:     equ SND_AT+39       ;   oi_fm (the voices' level, the keys off)
FR_R19S:   equ 198-28*V9K      ; the front's last refill: FH at the end of display line 198 (R#23 0; HW61: 170 in the V9990 edition)
PCM_ISR:   equ 0CE10h          ; the effects' line interrupt routine (pcm_isr_rom; ISR_RAM jumps to it
                               ; when the next line interrupt is theirs)
PCM_ISR_MAX: equ 66            ; its room (msx/sound.asm checks PCM_ISR_LEN): the stack lies above it
STK_TOP:   equ ISR_RAM         ; the stack from restart on (F5's b4c): CE52h-CFCEh under the interrupt
                               ; routine, 381 bytes free in every map and phase (no label, no reference:
                               ; the IM 2 table ends at CE00h, PCM_ISR's 66 bytes at CE51h). Up to b4c
                               ; it began at F380h and its deepest calls wrote F324h-F327h over the
                               ; V9938's build's hold (msx/ram.inc vm_rq), on the HB-F1XDJ
MQ_FADE:   equ 0FEh            ; mus_q: the fade,
MQ_STOP:   equ 0FFh            ;   silence
GR_FLY:    equ 64              ; the grenade's bullet types (msx/thrower.asm): in flight 64-71,
GR_ROLL:   equ 80              ; rolling 81-98
shot_kind3: equ RAM3_END-160   ; RAM3's tables, at its end: a shot's sprite and speed by its code
shot_vel3: equ RAM3_END-128    ; (msx/weapons.asm)
cr_init:   equ RAM2_AT         ; its entry points (ram2.asm's jump table, in this order: mkrom checks)
cr_tick:   equ RAM2_AT+3
cr_feed:   equ RAM2_AT+6
cr_move:   equ RAM2_AT+9
cr_airx:   equ RAM2_AT+12
cr_land:   equ RAM2_AT+15
en_room:   equ RAM2_AT+18
fo_patch:  equ RAM2_AT+21
fo_nbr:    equ RAM2_AT+24
cr_wallj:  equ RAM2_AT+27       ; (the crates' wall for msx/knock.asm: Z when it put him back)
sw_hgrp:   equ RAM2_AT+30       ; (cf4c) the colour writers' group hook (ram2.asm; msx/swfar.asm sw_hooks)
SW_HGA:    equ RAM2_AT+32       ;   its add's operand (0 table A, 64 table B)
ex_spawn:  equ RAM2_AT+38       ; (F7h2) msx/weapons.asm x_ex_spawn (HL = x, DE = y: a sprite explosion, C made)
WORLD_Y0:  equ 256             ; the arcade's world y of the page's line 0
FLOOR_Y:   equ 480             ; stage 1's street (world y of RoboCop's feet)
GUN_CAM:   equ 034Fh-256       ; map 1's gun draw: its state 0 (t02_map1 $952A, the tick's end) asks it
                               ; once the camera's x is $34F (cam_x + 256) and he has no gun
; ENERGY (RoboCop's energy at a life's start; the arcade's default is Medium, 40: its DIP "Player
; Energy" gives Low 32, Medium 40, High 48, Very High 56, $2A08) and DAMAGE_X (his losses times it;
; 1 the arcade's own, the user's choice 2026-11-07) come from the build: rom.inc, make ENERGY=, DAMAGE=
INVUL:     equ 128             ; a new life's ticks without losses, blinking ($FFB54F = $80, "Brink Time")
CUT_HOLD:  equ 8               ; ticks the street slot keeps its pairs cut after it last needed them
FLASH_COL: equ 15              ; a hit's flash: the arcade draws him (8 ticks) and a hit enemy (2) in sprite
                               ; palette 15, greens (0, 142-230, 0); entry 15 shows 151 (the user's choice,
                               ; 2026-11-08: tools/msxlevel.py's SHOW_SET; 440, an olive, before); OR-ed into
                               ; each colour row, so 15 keeps every pair's A|B at it
TAGSPR:    equ 0               ; a test build's tag in sprites 0-3 (its text, his energy): 0 since test28,
                               ; the build's number in the HUD's place of 1UP instead (msx/weapons.asm):
                               ; a test build has the product's 32 sprites (the tag's 4 made the enemies'
                               ; rows give way more often than in the product)
        if TAGSPR
SPR0:      equ 4               ; the shots' first attribute (the tag has 0-3: its text, his energy)
        else
SPR0:      equ 0
        endif

; (K10a) the front on the V9990: msx/v9k/v9front.asm (FAR15, FV_ROM), copied by msx/v9k/v9boot.asm at every restart into
; MAPRAM's part that only the play uses (C700h-CAFFh: FF_*, the crowds, maps 2-7's tables, all set by x_game_init
; after the front), called through msx/v9k/fvmac.inc's macros
FV_AT:     equ 0C700h
FV_LEN:    equ 0400h
FV_ROM:    equ 0B000h           ; (oc0) its bytes in FAR15 (msx/far15.asm's end), read at 8000h
FV_CTRL:   equ FV_AT
FV_DATA:   equ FV_AT+3
FV_PAL:    equ FV_AT+6
FV_STAT:   equ FV_AT+9
FV_OTIRD:  equ FV_AT+12
FV_INIRD:  equ FV_AT+15
FV_OTIRP:  equ FV_AT+18
FV_BUSY:   equ FV_AT+21
FV_WAIT:   equ FV_AT+24
FV_CMD:    equ FV_AT+27
FV_WRREG:  equ FV_AT+30
FV_VRAMAT: equ FV_AT+33
FV_INIT:   equ FV_AT+36
FV_VION:   equ FV_AT+39
FV_VBL:    equ FV_AT+42
FV_ENT:    equ FV_AT+45          ; (TM2D) msx/v9k/v9front.asm fv_ent, for msx/far3.asm fisr_rom

; (PR5, LAB 55 only: the OPL4 probe build, `make probe5`; msx/probe5/) msx/game.asm init jumps to msx/probe5/p5.asm's
; loader (FAR33) after cpu_detect; the loader puts page 0 on RAM and copies the probe's program there (P5J on). Page 0's RAM
; holds the program, the hooks' figures (P5H) and the probe's RAM (P5_RAM on): the game never runs in that build. The hooks
; in msx/opl4/player.asm, oki.asm and okiload.asm read the timebase through P5J_T6, P5J_T7 and P5J_TMR (the turbo R's system
; timer, else the probe's soft timer: no E6h or E7h read on a Z80) and write P5H's figures; with P5BB 1 (PR6) they also
; call the black box's entries after each OPL4 access (P5J_BBF, P5J_BBW, P5J_BBR); P5_VAR is PR6's start-up variant.
; (PR5b, 2026-12-08: probe 5B) The hooks call the program's entries (P5J_FWC on), so that the sound's bank, full, keeps
; room; oi_rdy's deadline is P5J_RDY's (D1: past 255 counts or a wrap of the 8-bit count, whatever the timebase's step).
        if LAB == 55
p5go:      equ FAR_AT          ; the loader (msx/probe5/p5.asm, FAR33: tools/mkrom.py --farx; P5X_BANK its second bank)
P5BB:      equ 0               ; (PR6) 1: the black box's calls at the OPL4's accesses
P5_JFY:    equ 0FC9Eh          ; (PR5b, D3) the BIOS's JIFFY: its VBLs since its start (the loader reads it first)
P5J:       equ 0100h           ; the program's jump table in page 0's RAM (msx/probe5/p5_main.asm):
P5J_GO:    equ P5J+0           ;   its start (the loader's jump)
P5J_T6:    equ P5J+3           ;   A = the timebase's low byte (counts of 3.911 us; BC, DE, HL kept, the flags lost)
P5J_T7:    equ P5J+6           ;   A = its high byte (1.0 ms)
P5J_TMR:   equ P5J+9           ;   HL = its 16 bits (A lost)
P5J_BBF:   equ P5J+12          ;   (PR6) after an FM write: D the register, E the data, C the data's port (C5h, C7h)
P5J_BBW:   equ P5J+15          ;   (PR6) after a wave part's write: D the register, E the data
P5J_BBR:   equ P5J+18          ;   (PR6) after a wave part's read: A the data (wv_r: D the register; okl_rd: register 6)
P5J_FWC:   equ P5J+21          ;   (PR5b) player.asm fw1: an FM write counted (P5_FW; every register and flag kept)
P5J_TKC:   equ P5J+24          ;   (PR5b) op_tick1: a tick counted (P5_TK; every register and flag kept)
P5J_BZM:   equ P5J+27          ;   (PR5b) fm_bz: A = its wait (counts) at a poll, the longest into P5_BZM (A, BC, DE, HL
                               ;   kept)
P5J_RDY:   equ P5J+30          ;   (PR5b, D1) oi_rdy: A = its wait (counts, 8 bits) at a poll that saw BUSY or LD: carry,
                               ;   poll on; no carry past the deadline (255 counts, or the count wrapped), P5_RDY then 255
                               ;   (BC, DE, HL kept)
P5J_IDH:   equ P5J+33          ;   (PR5b, D2) opl_init: A = register 2 as it read it (every register kept)
P5J_LDH:   equ P5J+36          ;   (PR5b, N1) oki.asm ok_cmd: A = the status right after the tone's write (BC, DE, HL kept)
P5J_LP0:   equ P5J+39          ;   (PR5b, U5) okiload.asm okl_one: a phrase's load starts (AF, BC, DE kept; HL lost)
P5J_LDT:   equ P5J+42          ;   (PR5b, U5) okl5: a bank's bytes sent (BC, DE, HL kept; A and the flags lost)
P5J_LP1:   equ P5J+45          ;   (PR5b, U5) okl7: the phrase sent, DE its bytes (every register lost)
P5J_LEN:   equ 48
P5H:       equ 0080h           ; the hooks' figures:
P5_FW:     equ P5H+0           ; word: the FM's writes (player.asm fw1)
P5_TK:     equ P5H+2           ; word: the music's ticks (player.asm op_tick1)
P5_BZM:    equ P5H+4           ; fm_bz's longest wait (counts; its slow path only)
P5_FXF:    equ P5H+5           ; 1: fm_bz's deadline passed
P5_RDY:    equ P5H+6           ; oi_rdy's wait (counts at its last poll that saw BUSY or LD; 255: its deadline)
P5_FXR:    equ P5H+7           ; 1: oi_rdy's deadline passed
P5_LDA:    equ P5H+8           ; the status (C4h) right after oki.asm ok_cmd's tone write
P5_WVM:    equ P5H+9           ; okiload.asm okl_bz's longest wait (counts)
P5_FXW:    equ P5H+10          ; 1: okl_bz's deadline passed
P5_LDN:    equ P5H+11          ; the phrases loaded (okl_one)
P5_TP:     equ P5H+12          ; word: the timebase at a phrase's load start, then at each bank's end (P5J_LDT)
P5_LSUM:   equ P5H+14          ; 3 bytes: the load's counts
P5_LMAX:   equ P5H+17          ; 3 bytes: the longest phrase's load (counts)
P5_TG:     equ P5H+20          ; word: the load's start
P5_TE:     equ P5H+22          ; word: the load's end, the signature written
P5_TRT:    equ P5H+24          ; 1: the turbo R's system timer is the timebase (the BIOS's version 3, its E7h seen counting)
P5_SAC:    equ P5H+25          ; 3: the soft timer: a fraction, then its count (16 bits)
P5_SIN:    equ P5H+28          ; word: its step a read (8.8 counts), from the VBL's calibration
P5_VER:    equ P5H+30          ; the main BIOS's version byte (1 MSX2, 2 MSX2+, 3 turbo R; the loader's)
P5_VAR:    equ P5H+31          ; (PR6) the start-up's variant: 0 test ROM 36's
P5_JIF:    equ P5H+32          ; (PR5b) word: JIFFY at the loader's start (the loader's)
P5_SEG:    equ P5H+34          ; (PR5b, U7) FFh: page 0's RAM as the BIOS left it; else the segment written to FCh
P5_RDN:    equ P5H+35          ; (PR5b) oi_rdy's polls that saw BUSY or LD (255 at most)
P5_IDR:    equ P5H+36          ; (PR5b) register 2 as opl_init read it (P5J_IDH)
P5_IDF:    equ P5H+37          ; (PR5b) 1: opl_init read it
P5_LDS:    equ P5H+38          ; (PR5b) 1: P5_LDA written (an OKI phrase started on the wave part)
P5_LPH:    equ P5H+39          ; (PR5b, U5) 3: the phrase's load so far (counts)
P5_LOV:    equ P5H+42          ; (PR5b, U5) the phrases whose load took over 200 ms
P5_LBY:    equ P5H+43          ; (PR5b) 3: the bytes loaded
P5_LMB:    equ P5H+46          ; (PR5b) word: the largest phrase's bytes
P5H_LEN:   equ 48
P5_RAM:    equ 3000h           ; the probe's RAM (its program under it):
P5V:       equ P5_RAM          ; 512: its variables (msx/probe5/p5_main.asm)
P5_TXB:    equ P5_RAM+200h     ; 32 x 26: the text
P5_SHB:    equ P5_TXB+32*26    ; 32 x 26: what the screens show
P5_LNB:    equ P5_SHB+32*26    ; 128: a line of the V9990's patterns
P5_FNT:    equ P5_LNB+128      ; 1,024: the BIOS's font, characters 0-127 (the loader's copy)
P5_END:    equ P5_FNT+1024
        if P5_END > 4000h
        error "msx/equ.inc: the probe's RAM passes page 0"
        endif
        endif
