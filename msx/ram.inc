; msx/ram.inc (included by msx/game.asm): the RAM map (VARS at E000h; the checks dump E000h-E9FFh).

; --- RAM
is9958:    equ VARS            ; 0 = V9938, else V9958
cam_x:     equ VARS+1          ; word: the map's x at the screen's left edge (world x - 256)
col_lo:    equ VARS+3          ; V9958: the drawn columns [col_lo, col_hi]
col_hi:    equ VARS+4
cj_col:    equ VARS+5          ; the column job: map column,
cj_x:      equ VARS+6          ;   destination x and page,
cj_page:   equ VARS+7
cj_row:    equ VARS+8          ;   next row (CJ_END = no job)
d_page:    equ VARS+9          ; V9938: the shown page,
d_base:    equ VARS+10         ;   its base (word),
b_state:   equ VARS+12         ;   the build: 0 none, 1 copy to issue, 2 column, 3 ready
b_dir:     equ VARS+13         ;   its direction (+1 / -1)
b_base:    equ VARS+14         ;   its base (word)
tu_bank:   equ VARS+16
tu_left:   equ VARS+17         ; word
vbl_count: equ VARS+19         ; +1 every VBL (the hook)
last_tick: equ VARS+20
show_pending: equ VARS+21      ; 1: nx_* wait for the next VBL
nx_a:      equ VARS+22         ; V9958 R#26 / V9938 R#2
nx_b:      equ VARS+23         ; V9958 R#27 / V9938 R#18
nx_r5:     equ VARS+24
nx_r6:     equ VARS+25
spr_set:   equ VARS+26         ; the sprite set shown (or about to be)
set_comp:  equ VARS+27         ; 2 bytes: the composition each set holds (FFh: none)
cam_rem:   equ VARS+29         ; the camera's distance still to go (player_camera's $FFB266)
cam_step:  equ VARS+30         ; the camera's step for the next tick
cur_a:     equ VARS+32         ; the play field's scroll shown (nx_a, nx_b once applied): the VBL puts them
cur_b:     equ VARS+33         ;   back every frame, after the split has set the strip's
cpu_r8:    equ VARS+34         ; 1: a turbo R's R800 runs the game (cpu_detect)
r_knock:   equ VARS+35         ; $FFB3C7: a knock-back a touch asked (its distance, 0 none), away from
r_kfrom:   equ VARS+164        ;   word: the toucher's x (msx/knock.asm)
r_kdir:    equ VARS+36         ; state 4 ($FFB254): 2 pushed right, 6 left
r_kdist:   equ VARS+37         ;   ($FFB257) the distance,
r_kx0:     equ VARS+38         ;   word ($FFB25A): his x when it began,
r_kv:      equ VARS+166        ;   word ($FFB258): its slowing (1/256 px a tick, +10 a tick)
joy:       equ VARS+40         ; the arcade's $FF8DD0: bit 0 up, 1 down, 2 left, 3 right, 4 attack, 5 jump
joy_new:   equ VARS+41         ; $FF8DD1
joy_old:   equ VARS+42         ; $FF8DD2
fire_held: equ VARS+43         ; $FF8DD4
rx_f:      equ VARS+44         ; RoboCop's x: fraction,
rx:        equ VARS+45         ;   world pixels (word)
ry_f:      equ VARS+47         ; his y
ry:        equ VARS+48
r_state:   equ VARS+50         ; $FFB240
r_next:    equ VARS+51         ; $FFB241
r_f236:    equ VARS+52         ; $FFB236: 0 shot, 1 punch, 4 ledge, 5 jump from the ground, 6 change pending
r_f237:    equ VARS+53         ; $FFB237: 7 state set up, 1 falling, 0 facing left in the air
r_dir:     equ VARS+54         ; $FFB244
r_aim:     equ VARS+55         ; $FFB245
r_walk:    equ VARS+56         ; $FFB24C
r_walk2:   equ VARS+57         ; $FFB24D
r_pphase:  equ VARS+58         ; $FFB253: the punch's phase
r_ptime:   equ VARS+59         ; $FFB25D
r_v254:    equ VARS+60         ; word: the jump's fall speed
r_v258:    equ VARS+62         ; word: the jump's lift
r_push:    equ VARS+64         ; word, 8.8: the jump's push ($FFB256)
r_steer:   equ VARS+66         ; word, 8.8: steering in the air ($FFB25A)
r_gun:     equ VARS+68         ; 0: no gun ($FFB3C6 bit 7 set)
r_seq:     equ VARS+69         ; $FFB3CA bits 0-1: 1 = the gun draw
r_lift:    equ VARS+70         ; $FFB252
r_legs:    equ VARS+71         ; the frames to show: legs, torso, mirrored,
r_torso:   equ VARS+72
r_left:    equ VARS+73
r_body:    equ VARS+74         ;   or a whole-body frame (FFh: none)
r_comp:    equ VARS+75         ; the composition
anchor_x:  equ VARS+76         ; his anchor on the sprite plane: x,
anchor_y:  equ VARS+77         ;   and page line
seq_last:  equ VARS+78         ; the sequence's last step ($FFB257)
cmd_t:     equ VARS+80         ; 15 bytes: the tile HMMM block
cmd_p:     equ VARS+96         ; 15 bytes: the page-build HMMM block
r_energy:  equ VARS+112        ; $FFB242: his energy (0: he dies, state 6)
r_hurt:    equ VARS+113        ; $FFB25C: ticks of a hit's flash (the flash itself: to come)
r_invul:   equ VARS+114        ; $FFB54F: a new life's ticks without losses (he blinks)
r_dphase:  equ VARS+115        ; $FFB24A: the death's frame ($22 + it)
r_dtick:   equ VARS+116        ; $FFB24B: its ticks
r_hid:     equ VARS+117        ; 1: not drawn in this picture (a new life's blink: every other picture,
                               ; by spr_set's parity; msx/robosprites.asm)
tag_e:     equ VARS+118        ; the energy the tag shows (a test build)
tag_buf:   equ VARS+119        ; 32 bytes: its pattern being made
                               ; (VARS+151 to +199 were freed when sat_buf moved; it was 88 bytes, and 19
                               ; sprites of his and 3 shots wrote its 216 over the first shot's aim:
                               ; the shot went any way, the user on test9)
isr_own:   equ VARS+151        ; 1: our interrupt routines take the interrupts (IM 2: isr_install's, the
                               ; front's fr_isr), each setting R#15 before its status reads; 0 (restart's
                               ; clear, fr_out): the BIOS's, which reads S#0 without (msx/vdp.asm vdp_busy)
sh_tab:    equ VARS+152        ; NSHOTS x 4: the shots' rows (y, x, pattern, kind; y HIDE_Y: none)
                               ; (VARS+164 to +167: r_kfrom, r_kv above)
last_cmd:  equ VARS+168        ; 15 bytes: the VDP command issued last, its band (msx/vdp.asm)
cmd_own:   equ VARS+183        ; (b6w) 1: last_cmd is map 2's van's (vf_own as vdp_cmd_go took it; parked with it)
cmd_left:  equ VARS+184        ; word: the lines of a cut command after the band under way
cmd_bh:    equ VARS+186        ; its bands' lines
cmd_gate:  equ VARS+187        ; 1: no command may start (from the split's R#18 to the VBL's writes)
cmd_redo:  equ VARS+188        ; 1: last_cmd to be issued again (the interrupt stopped it, or the gate)
r18_now:   equ VARS+189        ; V9938: R#18 as the interrupt wrote it last (0 on the V9958)
cmd_lock:  equ VARS+190        ; 1: the main program is at the command queue (the VBL's cmd_kick waits)
lives:     equ VARS+191        ; RoboCop's lives left, this one too (3 at the start: msx/far2.asm)
flow:      equ VARS+192        ; the game's end asked: FL_CLEAR (the stage cleared), FL_OVER (no life left)
fx_line:   equ VARS+193        ; msx/far2.asm's effects: the shutter's step, its phase, its source page,
fx_phase:  equ VARS+194        ;   and a frame count
fx_src:    equ VARS+195
fx_wait:   equ VARS+196
fx_tmode:  equ VARS+197        ;   txt_draw's mode (0 opaque, 1 its 0 nibbles the picture's)
hud_diag:  equ VARS+198        ; a test build's keys 9 and 0: the V9938 strip keeps the play field's R#18
                               ; (msx/isr.asm: the Hotbit's line above the HUD, the R#18 change's?)
demo:      equ VARS+199        ; (0: the attract's demo flag, never set since test63's demo went; its code
                               ;  went in room r1; kept: tools/gate reads the label)
fx_cmd:    equ tag_buf         ; msx/far2.asm's shutter and texts (and msx/far3.asm's copy for the front):
fx_addr:   equ tag_buf+15      ;   the VDP command being made (15 bytes) and a text row's VRAM address (3),
                               ;   each live within one call (fx_hmmv, fx_hmmm; td_row). In tag_buf's 32
                               ;   bytes: only a TAGSPR build's tag_energy uses them (none since test28),
                               ;   and that within its own call, which never meets these. (Until round 2's
                               ;   first step they were E9D0h and E9E0h, on fo_mx .. fo_dy: the shutter left
                               ;   its command's bytes in the field slots' rectangles and pictures; the
                               ;   check after cr_jk below fails the build on such an overlap.)
rt_line:   equ tag_buf+18      ; (b6g) msx/rtext.asm's texts between the rounds, in tag_buf's free bytes
rt_col:    equ tag_buf+19      ;   (after fx_addr): the line being typed (its display line, column, mode, the
rt_mode:   equ tag_buf+20      ;   characters left: the record's order), the record's next byte (a word),
rt_n:      equ tag_buf+21      ;   the lines left, the characters typed, attack's last state, the page line
rt_ptr:    equ tag_buf+22      ;   of display line 0, vbl_count at the shutter's end, 8000h's bank before
rt_lines:  equ tag_buf+24
rt_cnt:    equ tag_buf+25
rt_fire:   equ tag_buf+26
rt_base:   equ tag_buf+27
rt_t0:     equ tag_buf+28
rt_8000:   equ tag_buf+29
rt_hold:   equ tag_buf+30      ;   (b6j) the calls attack has been held over (the arcade's $FF8DD4)
        if (rt_line < fx_addr+3) | (rt_hold > tag_buf+31) | (rt_col-rt_line-1) | (rt_mode-rt_line-2) | (rt_n-rt_line-3)
        error "msx/ram.inc: the texts' bytes not after fx_addr in tag_buf, or rt_line .. rt_n not the record's order"
        endif
TXT_BUF:   equ MAPRAM          ; txt_draw's row read back (the map's RAM: the stage over by then, or the title)
FR_R2:     equ MAPRAM+256      ; msx/far2.asm's front (the map's RAM, map_load fills it after): R#2 for its
STY_PAGE:   equ MAPRAM+257      ;   VBL, the story's page shown, its step's page, the cursor's column and
STY_STEP:   equ MAPRAM+258      ;   line, a step's first VBL, the scene
STY_X:      equ MAPRAM+259
STY_Y:      equ MAPRAM+260
STY_T0:     equ MAPRAM+261      ;   (a word)
STY_N:      equ MAPRAM+265
STY_GT:     equ MAPRAM+263      ;   word: the glyphs' table
BP_ON:      equ MAPRAM+266      ;   BEST PLAYERS: its shades cycling, the cycle's VBL, the cursor's rows'
BP_T:       equ MAPRAM+267      ;   direction (0 read, 40h write), those 8 bytes, a one-cell text record
BP_DIR:     equ MAPRAM+268
BP_VS:      equ MAPRAM+269      ;   (TM3H, the V9990 edition) the cursor's rows saved in VRAM since the front's start,
BP_VP:      equ MAPRAM+270      ;   the B1 draft's write pointer after a write (row 6's page-1 line, x + 8)
BP_SAVE:    equ MAPRAM+272
BP_REC:     equ MAPRAM+280      ;   (35 bytes)
STY_DLY:    equ MAPRAM+315      ;   pd_type's VBLs a glyph (0: the directives' 3 and 4)
front_mode: equ MAPRAM+316      ; (restart sets it) 1: the start at once (a press in the demo)
FILM_B:     equ MAPRAM+317      ; msx/far3.asm fr_film: the film's bank at 8000h,
FILM_T:     equ MAPRAM+318      ;   the VBL count its time has reached
NZ_ADR:     equ MAPRAM+320      ; msx/far3.asm: the static's noise written so far (page 2, a word),
NZ_RND:     equ MAPRAM+322      ;   its generator (a word, never 0)
FR_PEND:    equ MAPRAM+324      ; a sound to start when the effect playing ends (fr_wait; 0: none)
FR_PQN:     equ MAPRAM+325      ; (F13c) a palette write queued for the next VBL (msx/far3.asm fr_pq, fisr_rom): its
FR_PQI:     equ MAPRAM+326      ;   bytes (0: none, set last), its first entry, the bytes (32 at most)
FR_PQB:     equ MAPRAM+327
FR_DQB:     equ MAPRAM+359      ; (TM2D, V9K) the front's direct palette writes (msx/v9k/v9front.asm fvp2): 16 x (the V9938's
                                ;   first byte with bit 7 set: to write, the second), written in the V9990's vertical
                                ;   blank by msx/far3.asm fisr_rom; cleared by x_front (fx_pblk). C167h-C186h: one page
        if (FR_DQB/256) - ((FR_DQB+31)/256)
        error "msx/ram.inc: FR_DQB across a 256-byte page"
        endif
ZT_ON:     equ MAPRAM+391      ; C187h (om0, the V9990 edition) the front's packed pictures (msx/v9k/v9zt.asm): 0 nothing, 1 the thread
                               ;   is under way, 2 it is at its end; its block in RAM, up to the unpacker's bytes of the story
ZT_AT:     equ ZT_ON+1         ;   (ZJ_K); two entries there: the thread to its end; a turn till vbl_count leaves C
ZT_ALL:    equ ZT_AT
ZT_GO:     equ ZT_AT+14
ZT_END:    equ RAMX_AT-20
ZT_SEG:    equ 10              ;   the mapper's segments it unpacks into: 10-15 (the turbo R has 16 at least)
ZT_P0:     equ 8               ;   page 0's own (msx/v9k/v9boot.asm V9_SEG)
shots:     equ VARS+200        ; 3 shots ($FFB286): aim (FFh: free), x (fraction, word), y (the same), age
SHOT_LEN:  equ 8
NSHOTS:    equ 3               ; weapon 0: three on screen at most ($185E2)
RSPR0:     equ SPR0            ; the table's first attribute (msx/robosprites.asm: the places by the
                               ; arcade's order since the map 1 fidelity step: r_place, sh_place, b_place)
r_24a:     equ VARS+224        ; $FFB24A: ticks to the next shot
r_24b:     equ VARS+225        ; $FFB24B: shots still to fire
r_nshots:  equ VARS+226        ; $FFB249: shots on screen
r_flash:   equ VARS+227        ; 1: the muzzle flash shows this tick (r_flh holds it for the picture)
n_robo:    equ VARS+228        ; RoboCop's sprites this tick
SHOT_SLOT: equ 59              ; the shots' patterns (5, tools/msxsprites.py SHOTS) in both sets
spr_base:  equ VARS+229        ; word: the sprite plane's left edge (cam_x; V9938: d_base)
n_sh:      equ VARS+231        ; the shots drawn this tick
ck_arm:    equ VARS+232        ; a cheat build (tools/mkrom.py --cheat): 1 once F5 is seen up (msx/far3.asm)
r_tip:     equ VARS+233        ; (F7j5) 1: his rifle's tip after the other enemies' rows this picture (msx/far10.asm
                               ;   x_tip10: a line of it over 8 sprites), its row the characters' last in sat_buf
t_place:   equ VARS+234        ;   and its place (the attribute; its pool entry parked at row_src + 4 n_robo)
grade:     equ VARS+236        ; the colour grade shown (pal.inc, tools/msxgrade.py)
pal_pending: equ VARS+237      ; 1: the VBL writes that grade's palette with the next display
anchor16:  equ VARS+238        ; word: his anchor's x on the sprite plane, 16 bits (it may leave 0-255)
MAXSPR:    equ 20              ; his sprites a composition, at most (tools/msxsprites.py asserts it)
row_src:   equ VARS+256        ; MAXSPR x 4: each of his rows this tick: the pool entry (bank, offset
                               ; word) its colours come from, its EC bit (80h: x -32..-1)
set_rows:  equ row_src+4*MAXSPR ; 2 x (2 + 4 MAXSPR): the rows each set's colour table holds (their
                               ; place after the enemy's rows, their count, then as row_src)
SET_ROWS:  equ 2+4*MAXSPR
MAXEN:     equ 14              ; an enemy's rows, at most (tools/msxenemies.py: 14)
EB_SLOT:   equ 46              ; the bullets' patterns (tools/msxsprites.py EBULLETS, kinds 5-13, and the
                               ; thrower's grenade, GRENADE, kinds 14-17: patterns 46-58); the
                               ; enemies' are 20-45 (ENE_SLOT0, ENE_SLOT1), RoboCop's main entries 0-19
                               ; (he is never cut: his one-layer versions are not uploaded)
        if V9K                  ; (K3r) the V9990 edition: the arcade's 20 (proj_spawn $6FB2 makes one while fewer than 20
EB_N:      equ 20              ;   are out): eb_tab E480h-E5BFh, over the V9958's sprite tables (SW_IA, SW_IB, PL: never
                               ;   run in this edition, docs/V9990_PLAN.md K3r), DBM_S0-S1 after it (E5C0h-E5DFh)
        else
EB_N:      equ 6               ; the enemies' bullets at once (the arcade's projectile table has 20)
        endif
EB_NV:     equ 6               ; (K3r) the V9958 path's bullets: its budget, sprite tables and pvdp's places (msx/bud_far.asm,
                               ;   msx/swfar.asm, msx/pvdp.asm, PV_N, sat_buf), the flames' FF_AGE and pj_fire's slots
                               ;   (maps 5-7: msx/pjfire.inc, msx/flames.inc): EB_N in the MSX2 edition, the V9990
                               ;   edition's first six (its V9958 shows only the boot's message)
MK_SLOT:   equ EB_SLOT+11      ; the ITEM marker's two patterns (tools/msxmark.py), in the slots of the
                               ; grenade's kinds 16-17 (never shown: the grenade is drawn by the VDP)
EB_LEN:    equ 16
eb_tab:    equ VARS+1152       ; E480h: EB_N x EB_LEN: the bullets ($FF983C's entries): type (0 free;
                               ; +0), direction (+1), x (fraction, word: +2), y (the same: +5), vx and vy
                               ; (8.8: +8, +10), the spark's ticks (+$1F: +12), drawn (+13: bit 0 on the
                               ; sprite plane, bit 1 left out by the budget, bit 7 EC), sprite y, x (+14)
bcnt:      equ VARS+1280       ; E500h (page-aligned): the sprites on each line of the budget's window
; (cf4b) the second sprite table (msx/swfar.asm, msx/robosprites.asm sw_prep): bcnt's counts are read for the
; last time by x_en_room; then its page holds each row's index in table A (SW_IA) and B (SW_IB), the rows' y
; (SW_YL), the planner's scratch (192-203), the passes' state (232-239: SW_PASS 0 table A, 64 table B; the row
; SW_V; the next index SW_CUR; PAD4, a hidden entry); bytes 248-255, past any
; count (x_bud clears 248 at most), keep the display's: the line planned (SW_SV: 0 none, 1 to plan), the
; writers' mode (SW_MODE: 0 one table, 1 the rows' y collected, 2 each row at its index), and the switch the
; interrupts make (CUR_R5: table A's R#5 shown, B's its ^ 28h; CUR_SW/NX_SW: the switch's R#19 shown / at the
; next VBL, 0 none; SW_DUE: still to come this frame; LAST_R19: the line interrupt armed, msx/sound.asm arm_r19)
SW_IA:     equ bcnt
SW_IB:     equ bcnt+64
SW_YL:     equ bcnt+128
SW_V:      equ bcnt+233
SW_CUR:    equ bcnt+234
PAD4:      equ bcnt+237        ; 4 bytes
CUR_R5:    equ bcnt+248
CUR_SW:    equ bcnt+249
NX_SW:     equ bcnt+250
SW_DUE:    equ bcnt+251
LAST_R19:  equ bcnt+252
SW_SV:     equ bcnt+253
SW_MODE:   equ bcnt+254
SW_PASS:   equ bcnt+255
ty_idx:    equ VARS+06ADh      ; E6ADh: 64, by type $00-$3F: its record's index + 1 in the map's type bank
                               ;   (msx/far6.asm ty_init, at the map's set-up; 0: the fixed code's own paths,
                               ;   every type in map 1). F5a's a7, docs/F5_DESIGN.md 1.3 and 4.2
ty_any:    equ ty_idx          ;   its entry for type 0, which no object has: nonzero when the bank plays any
                               ;   type in the map (en_move's and en_hits' hooks test it first: 27 T a call
                               ;   in a map with none)
ene_b:     equ VARS+06F1h      ; E6F1h: the enemies' blob's first bank (stage_set: ENE_BANK, or st_ebank
                               ;   when the map has EN2): en2_rec, pool_src_e (F5a a5; E6EDh-E6F0h and
                               ;   E6F5h-E6FFh kept for docs/F5_DESIGN.md 1.3's h_on, ...)
o1_new:    equ VARS+06F5h      ; E6F5h: 1 where type $01 plays map 2's rules (msx/far6.asm ty_init's o1_maps:
                               ;   the doorways, the kneel, the fall through the $82 floors, the riders;
                               ;   F5's b1): map 2 for now, maps 3 and 5 at their turn
; the hostage pairs (F5's b2, docs/F5_DESIGN.md 7.1; MAP2_TRUTH.md 5): her slot H's block in MAPRAM (maps
; 2-7; written at her spawn, read only behind h_on), h_on (H_BLK's en_on: the H step runs), h_rec (her
; record + 1, seen by the spawner right after her taker's: spawned with him), db_own0 (the logic block of
; the street slot's draw block this tick: sl_blk, or H_BLK when she drew there while he is drawn by the
; VDP: the budget's anchors, x_en_room, tools/checkframe.py), st2_t (RoboCop's state 2: its ticks left),
; shk_t (the scenery's shake after her death: its ticks left) and shk_y (this picture's offset)
H_BLK:     equ MAPRAM+376      ; C178h (F7t2a3; F7t2a2 C17Dh, C180h before: lift slot 8's last bytes, after LVD, which no map uses): SL_LEN
h_on:      equ VARS+06EDh      ; E6EDh
h_rec:     equ VARS+06EEh      ; E6EEh
db_own0:   equ VARS+06EFh      ; E6EFh: word
st2_t:     equ VARS+06F6h      ; E6F6h
shk_t:     equ VARS+06F7h      ; E6F7h
shk_y:     equ VARS+06F8h      ; E6F8h
tk_fl:     equ VARS+06F9h      ; E6F9h: the taker's hit flash latched for his next VDP picture (F5's b3, msx/
                               ;   bikevdp.asm tk_frame): a picture's state, not logic
sh_hit:    equ VARS+06F2h      ; E6F2h: NSHOTS: shot k's logic slots hit (bit n: slot n) by a shot that goes
                               ;   on through them (weapons 2 and 3: msx/far6.asm ty_hits; cleared where such a
                               ;   shot is made, F5's weapon 2)
sat_buf:   equ VARS+1536       ; E600h: 4 (MAXEN + MAXSPR + EB_N + NSHOTS) + 1 bytes: the enemy's,
                               ; RoboCop's, the bullets' and the shots' attributes, 4 bytes each, then 216
        if (sat_buf+4*(MAXEN+MAXSPR+EB_NV+NSHOTS)+1-ty_idx) | (ty_idx-sat_buf-173) | (ty_idx+64 > ene_b-4) | ((ty_idx&255)+63 > 255)
        error "msx/ram.inc: ty_idx not right after sat_buf (tools/gate/mask_logic.txt masks sat_buf+173..+236), over ene_b, or across a page (ty_has)"
        endif
        if (sh_hit+NSHOTS > VARS+06F5h) | (sh_hit < ene_b+1)
        error "msx/ram.inc: sh_hit out of E6F2h-E6F4h"
        endif
rec_n:     equ set_rows+2*SET_ROWS ; his record's main entries
rec_m:     equ rec_n+1         ; its tail: the pairs' one-layer versions
rec_tail:  equ rec_m+1         ; word: the tail's address (8000h window)
cut_mask:  equ rec_tail+2      ; word: bit t, the pair whose one-layer version is the tail's t, cut
last_cut:  equ cut_mask+2      ; FFh: the pair of the A just read is cut (its B is left out)
rs_pat:    equ last_cut+1      ; the pattern number of the row being built
; --- the enemy slots (the cap: 2, one on the street, slot 0, and one up high, slot 1). Each slot's
; logic is a block of SL_LEN bytes in sl_blk; en_update copies one in at en_on, runs it there and
; copies it back. The sprites read the blocks through IX (SL_ offsets) and each slot's draw block
; through IY (DR_ offsets; a symbol of a register's letter and "_" as an 8-bit operand is that
; register for z80asm: `ld b,L_LEN` assembled as `ld b,l`).
en_on:     equ rs_pat+1        ; 0 free
en_type:   equ en_on+1         ; its type ($2B, $02)
en_x:      equ en_type+1       ; word: world x (as rx)
en_y:      equ en_x+2          ; word: world y (as ry)
en_frame:  equ en_y+2          ; its frame (+$12, from 1)
en_face:   equ en_frame+1      ; its facing (+$14 bit 0)
en_var:    equ en_face+1       ; its variant
en_xf:     equ en_var+1        ; x's fraction (moves in 8.8)
en_yf:     equ en_xf+1         ; y's
en_vx:     equ en_yf+1         ; word: x speed, 8.8 signed (+$A)
en_vy:     equ en_vx+2         ; word: y speed (+$E)
en_act:    equ en_vy+2         ; its action (+$18)
en_ticks:  equ en_act+1        ; the action's ticks left (+$1B)
en_ph:     equ en_ticks+1      ; the action's phase (+$19)
en_anim:   equ en_ph+1         ; the frames' counter (+$1D)
en_hp:     equ en_anim+1       ; its energy (+$17)
en_dead:   equ en_hp+1         ; 1: dying (+$16)
en_dstep:  equ en_dead+1       ; its death script's step
en_dtick:  equ en_dstep+1      ; that step's ticks left (+$1A)
en_hid:    equ en_dtick+1      ; 1: not drawn this tick
en_bounce: equ en_hid+1        ; word: its bounce off RoboCop, 8.8 signed (+$32)
en_cool:   equ en_bounce+2     ; ticks before it can touch him again (+$36)
en_hitp:   equ en_cool+1       ; 1: this punch has hit it (+$31 bit 0)
en_close:  equ en_hitp+1       ; 1: it is within his fist ($FFB3C6 bit 2): his attack punches
en_pal:    equ en_close+1      ; its palette (+$13)
en_flash:  equ en_pal+1        ; a hit's flash ticks (+$2B)
en_f1e:    equ en_flash+1      ; the record's +$1E: the gunman's fire (1 single shots, 2 bursts) and his
                               ; bullets' type
en_fire:   equ en_f1e+1        ; +$38: ticks since his last shot or burst
en_burst:  equ en_fire+1       ; +$39: a burst's ticks between shots
en_nshot:  equ en_burst+1      ; +$21: the burst's shots so far
en_air:    equ en_nshot+1      ; 1: in the air (+$2C: a killed gunman's fall, type $01's jump)
en_scr:    equ en_air+1        ; type $01: its script's next pair (+$2E)
en_svx:    equ en_scr+1        ; word: its saved speed (+$42)
en_svf:    equ en_svx+2        ; its saved facing (+$46)
en_land:   equ en_svf+1        ; in the air at the last tick's end (+$47)
SL_LEN:     equ en_land+1-en_on
; (F7j) map 4's queues' state, in RAMX's padding before f10c (msx/ramx.asm, zeroed at each map's start; msx/far10.asm
; x_q_push10): the rifle sniper's record + 1 to come at once into the street slot (q_pri) and once taken (q_taken); the
; street's records waiting beyond its queue's SP_WAIT (q_ndef, the bitmap q_def by index, records 0-127: F8b2, map 3
; has 117); the street slot's actor the sniper displaced (q_park, its block whole, its en_x then relative to the camera,
; F8b2: q_pcam's 2 bytes went to q_def; its en_on 0: none)
q_dat:     equ qx_push-19-SL_LEN
q_pri:     equ q_dat
q_taken:   equ q_dat+1
q_ndef:    equ q_dat+2
q_def:     equ q_dat+3
q_park:    equ q_dat+19
SL_X:       equ en_x-en_on
SL_Y:       equ en_y-en_on
sl_blk:    equ en_land+1       ; 2 x SL_LEN: the slots' logic
        if (db_own0+2 > ene_b) | (h_on < ty_idx+64) | (H_BLK+SL_LEN > MAPRAM+512) | (tk_fl > VARS+06FFh)
        error "msx/ram.inc: the hostage's bytes out of E6EDh-E6F0h, E6F6h-E6FFh or C180h-C1FFh"
        endif
sp_idx:    equ sl_blk+2*SL_LEN  ; the spawn list's next record (task_07's pointer $FF8DCC)
SP_WAIT:   equ 8
SPQ_LEN:   equ 2+SP_WAIT
sp_q:      equ sp_idx+1        ; 3 x (count, head, SP_WAIT records): the enemies waiting their turn: on
                               ; the street, up high (sprite slot 1), for the field slots
sp_qc:     equ sp_q+3*SPQ_LEN  ; 3 x SP_WAIT words: each waiting enemy's camera (cam_x) when its record
                               ; came into view (a street enemy comes from its edge: sp_turn)
n_eb:      equ sp_qc+6*SP_WAIT ; the bullets drawn this tick
eb_cnt:    equ n_eb+1          ; the bullets on the sprite plane the budget keeps
n_en:      equ eb_cnt+1        ; the enemies' rows this tick (both slots: before his in the table)
close_any: equ n_en+1          ; an enemy within his fist (either slot): his attack punches
cur_slot:  equ close_any+1     ; the slot en_update runs
rs_ptr:    equ cur_slot+1      ; word: en_rows' next row source
up_set:    equ rs_ptr+2        ; en_upload's set
enu_chg:   equ up_set+1        ; en_upload's pairs whose A slot changes
enu_cutv:  equ enu_chg+1       ; its pairs cut this tick
ey_base:   equ enu_cutv+1      ; en_rows' y base
an_tick:   equ ey_base+1       ; a prop's animated cell (props.asm): ticks left in its phase,
an_phase:  equ an_tick+1       ;   its phase,
an_hi:     equ an_phase+1      ;   its VRAM write's A16-A14
an_b0:     equ an_hi+1         ;   the first byte its phases change in a row (by VDP),
an_dat:    equ an_b0+1         ;   word: its phases' bytes (by VDP)
e_m0:      equ an_dat+2        ; the street slot's pairs (the first e_m0 of e_tl): cut_hold's
cut_hn:    equ e_m0+1          ; the street slot's pairs held cut (budget.asm cut_hold),
cut_ht:    equ cut_hn+1        ;   ticks left to hold them
st_map:    equ cut_ht+1        ; the map played (1-7: the arcade's $FFB218) and the round (1-10: its
st_round:  equ st_map+1        ;   $FFB21D, round_table's index); msx/gameinit_far.asm stage_set: from here
st_cols:   equ st_round+1      ;   to st_one a copy of the map's st_tab entry: its columns, a row's bytes
st_cols2:  equ st_cols+1       ;   in MAPRAM (a word), the camera's last x (a word: columns x 16 - 256),
st_cam_max: equ st_cols2+2     ;   the spawner's end (a word: 256 + 16 x columns), its tiles' first bank,
st_xend:   equ st_cam_max+2    ;   st_edh (0 from the table; FIX23: 1 when a solid's cell waited on a VDP job's
st_edh:    equ st_xend+2       ;   union, msx/far10.asm sd_meet, until msx/bikevdp.asm bkt_job's next job), its map's
                               ;   bank, its spawn list's bank and records, its tune (the MSX's number),
st_mbank:  equ st_edh+1      ;   its time (minutes), nonzero for map 1 (its crates, its police car's
                               ;   light, ED-209); since F5a's a5 (ST_LEN 17) its type bank (F5a's FAR6,
                               ;   0: none), its boss bank (0: none) and EN2's first bank (0: the
                               ;   enemies' pictures from ENE, stage 1's blob; docs/F5_DESIGN.md 1.3)
st_sbank:  equ st_mbank+1
st_sn:     equ st_sbank+1
st_tune:   equ st_sn+1
st_time:   equ st_tune+1
st_one:    equ st_time+1
st_xbank:  equ st_one+1
st_bbank:  equ st_xbank+1
st_ebank:  equ st_bbank+1
st_carry:  equ st_ebank+1      ; 6 bytes: the next round's score (4, BCD), lives and round, kept by
ST_CARRY:  equ 6               ;   restart's clear in the next round's mode (msx/game.asm; 0: a new game)
r_gnd:     equ st_carry+ST_CARRY   ; RoboCop on the arcade's ground (the maps but 1, msx/pground_far.asm):
r_lastx:   equ r_gnd+1         ;   the ground's cell byte ($FFB255), his x and y before the tick's moves
r_lasty:   equ r_lastx+2       ;   (words, $FFB24E, $FFB250), the four probes' cells ($FFB272-$FFB279's
pg_p:      equ r_lasty+2       ;   low bytes), nonzero: no jump this tick (a slope, a stair flight off
pg_nojump: equ pg_p+4          ;   its top row); E2F3h-E2FCh (E2FDh free: lab 94's lab_cy)
st_ecut:   equ pg_nojump+2     ; E2FEh (F7g3) en_rows' left edge by map (msx/gameinit_far.asm stage_set, msx/budget.asm)
LV_ANY:    equ pg_nojump+3     ; E2FFh (F7b) the lift's picture drawn or its job under way (msx/liftvdp.asm; the fixed
                               ;   code's df_meet reads it on every map: outside MAPRAM, where map 1's map lies under LVD;
                               ;   0 at every map's start, gi_go)
ENE_SLOT0: equ 20              ; slot 0's pattern slots, 20-31 (12: the street thugs' main entries)
ENE_SLOT1: equ 32              ; slot 1's, 32-45 (14: the gunman's); a cut pair's one-layer version
                               ; goes into its A's slot
E_SET_ROWS: equ 2+4*MAXEN      ; a set's copy of a slot's colour rows: place, count | flash, rows
DR_ON:      equ 0               ; a slot's draw block: drawn this tick (its rows' sources ready)
DR_PIC:     equ 1               ; word: its picture (tools/msxenemies.py's id; bit 15 DR_MIR: drawn
DR_MIR:     equ 8000h           ;   as the mirror of the stored picture, docs/F5_DESIGN.md section 3)
DR_BANK:    equ DR_PIC+2        ; its record's bank
DR_N:       equ DR_BANK+1       ; its main entries
DR_M:       equ DR_N+1          ; its pairs' one-layer versions
DR_MAIN:    equ DR_M+1          ; word: its main entries (8000h window)
DR_TAIL:    equ DR_MAIN+2       ; word: its tail
DR_AY:      equ DR_TAIL+2       ; its anchor's page line (low byte)
DR_AX:      equ DR_AY+1         ; word: its anchor's x on the sprite plane
DR_UP:      equ DR_AX+2         ; 1: its rows move up a line (one would have y 216)
DR_PB:      equ DR_UP+1         ; its first pair in the merged tables (en_cut's bit)
DR_NROWS:   equ DR_PB+1         ; its rows this tick
DR_SLOT:    equ DR_NROWS+1      ; its first pattern slot
DR_SETPIC:  equ DR_SLOT+1       ; 2 words: the picture each set's slots hold, DR_MIR included (FFFFh:
                               ;   none)
DR_SETCUT:  equ DR_SETPIC+4     ; 2: the cuts each set's slots hold (its pairs' bits)
DR_FLASH:   equ DR_SETCUT+2     ; a hit's flash this tick
DR_PLACE:   equ DR_FLASH+1      ; its first row's attribute
DR_SY:      equ DR_PLACE+1      ; word (the vertical maps): its anchor's screen line + 15 - DR_UP
                               ;   (en_y - v_eby + 8 - DR_UP): a row is shown while + dy is 0-214. Read
                               ;   and written as (iy+DR_SY): within an index's reach (F5a's a7: at 197,
                               ;   after DR_RSRC, the CPU took it as IY - 59, slot 0's E6C5h and slot 1's
                               ;   E78Ch, in slot 0's DR_ROWS and DR_RSRC)
DR_ROWS:    equ DR_SY+2         ; 2 x E_SET_ROWS: the rows each set's colour table holds (read through
DR_RSRC:    equ DR_ROWS+2*E_SET_ROWS ; HL, as DR_RSRC); MAXEN x 4: its rows' pool entries (bank, offset
DB_LEN:    equ DR_RSRC+4*MAXEN ;   word) and EC bits
        if DR_SY+1 > 127
        error "msx/ram.inc: a draw block's field read as (iy+d) past d = 127"
        endif
db_blk:    equ VARS+1792       ; E700h: 2 x DB_LEN (199 since F5a's step a3: DR_PIC and DR_SETPIC words)
st_strips: equ db_blk+2*DB_LEN  ; E88Eh: 64 bytes, the map's tile strips (32 at most): each its bank
                               ;   and its offset's high byte, at 8000h (stage_set; E1, docs/ROM_BUDGET.md)
st_rows:   equ st_strips+64    ; E8CEh: stage_set's copy of the map's st_tab2 row (ST2_LEN): its rows,
st_flags:  equ st_rows+1       ;   flags (bit 0: the vertical scroll, the HUD in page 3), the view's
st_viewy:  equ st_flags+1      ;   first line under the arcade's camera (34 or 48), the camera's L
st_L:      equ st_viewy+1      ;   ($188B2), RoboCop's start x, y, the camera's start x, y, its last y
st_rx0:    equ st_L+1          ;   (words)
st_ry0:    equ st_rx0+2
st_cx0:    equ st_ry0+2
st_cy0:    equ st_cx0+2
st_cymax:  equ st_cy0+2
cam_y:     equ st_cymax+2      ; E8DCh: word, the arcade's camera y (256 in the maps of one page)
nx_r23:    equ cam_y+2         ; the vertical maps (st_flags bit 0): R#23 for the tick's display (the
cur_r23:   equ nx_r23+1        ;   view's first map line & 255), the one shown (the VBL's), the R#19s'
r19_adj:   equ cur_r23+1       ;   offset (cur_r23 - VIEW_Y: msx/sound.asm arm_r19; 0 in maps 1 and 5)
hud_va:    equ r19_adj+1       ; word: the HUD's glyphs' first line in VRAM, A13-A0, and A16-A14
hud_hi:    equ hud_va+2        ;   (hud_cell); 1: a second copy in page 1 (the V9938's maps of one page)
hud_two:   equ hud_hi+1
cj_first:  equ hud_two+1       ; the column job: cj_row's first value (CJ_END - its rows), the map's
cj_base:   equ cj_first+1      ;   row offset (cj_row + cj_base), the tile's map row being issued
cj_mrow:   equ cj_base+1
cam_yrem:  equ cj_mrow+1       ; the camera's y: its pending distance and this tick's step (signed),
cam_ystep: equ cam_yrem+1      ;   $FFB268, $FF8F7A (msx/vscroll_far.asm)
dr0:       equ cam_ystep+1     ; the map rows every drawn column holds, first and last
dr1:       equ dr0+1
rj_on:     equ dr1+1           ; the row job: on, its row, next column, end, the V9938's pass (0 the
rj_row:    equ rj_on+1         ;   shown page, 1 the other), page and its first column
rj_col:    equ rj_row+1
rj_end:    equ rj_col+1
rj_pass:   equ rj_end+1
rj_page:   equ rj_pass+1
rj_base:   equ rj_page+1
v_eby:     equ rj_base+1       ; word: the world y of the play field's line -15 (+ 264: a bullet's top
v_shy:     equ v_eby+2         ;   line's), the shots' lowest y (264 in maps 1 and 5), and the line that
hide_y:    equ v_shy+2         ;   hides a sprite (R#23 + 216, never 216: HIDE_Y in maps 1 and 5);
                               ;   the camera's (msx/vscroll_far.asm v_lims)
cam_lk:    equ hide_y+1        ; the vertical maps' camera locks this tick ($FF8FA9: bit 0 right, 1
cam_blk:   equ cam_lk+1        ;   down, 2 left, 3 up) and the block locks the last move found
lf_n:      equ cam_blk+1       ; the map's lifts (msx/lift_far.asm), the one he rides ($FFB26A), the
lf_slot:   equ lf_n+1          ;   tick's loop index ($FFB59E)
lf_k:      equ lf_slot+1
LF_RAM:    equ MAPRAM+0100h    ; their 9 slots (maps 2-7: MAPRAM holds their map's row table only)
LF_LEN:    equ 14              ;   (a slot's bytes: msx/lift_far.asm)
LVD:       equ LF_RAM+98       ; C162h (F7b, msx/liftvdp.asm): the lift's picture, in slots 7-8's place (map 7 has 7 lifts,
                               ;   map 6 6; x_lift_init zeroes it with them; in the dumps' .ramc): +0 the box drawn's map x
                               ;   (word, even), +2 its first page line, +3 its width (0: none drawn), +4 its lines; +5 the
                               ;   job's union: map x (word), first line, width, lines; +10 the picture's row 0's page line
                               ;   when drawn, +11 the lines trimmed off the box drawn's top (its cache's origin: msx/
                               ;   vscroll_far.asm lv_trim), +12 unused (LV_ANY's place until F7b's fix: map 1; M6a2,
                               ;   maps 6-7: the block's lift, bits 0-3 (0Fh none), and its cache, bit 7: msx/cagevdp.asm);
                               ;   +13 the job's box: map x (word), line, width (0: none), lines, +18 the picture's row 0's
                               ;   line; +19 the picture's map x (word)
        if M7_ON                ; (F12a2) map 7's seventh lift takes slot 6 (lfi1 wrote its x and y over CG2's box and
CG3:       equ 0CB8Eh          ; (F12c21) map 7's third cage block, CB8Eh-CB9Bh: CG2's layout (msx/cagevdp.asm)
CG_HLD:    equ CG3+5           ;   (+5) 1: the ridden lift's up move waits for its cage this tick, 2 its down move (lfg)
CG_HCN:    equ CG3+6           ;   (+6) the ticks in a row it has waited
CG4:       equ 0CB9Ch          ; (F12c29) map 7's fourth cage block, CB9Ch-CBA9h: CG2's layout (msx/cagevdp.asm), its cache CG_CX3
CG_RT:     equ CG3+7           ;   (+7) (F12c26) 1: the last cage job started was the ridden lift's (cagevdp.asm cg_turn)
CG_RJ:     equ CG3+8           ;   (+8) (FIX44) 1 while cagevdp.asm cg_rowp tries a block during a row job (cg_vnr)
CG_RJR:    equ CG3+9           ;   (+9) (FIX44) 0: cg_rowp's pass for this row job found no job; FFh from x_cg_trim
CG2:       equ 0CB80h          ;   CG2's job over its flags: the cage of e_ch_m7, F12a): (F12c14) CB80h-CB8Dh, after the
        else                    ;   robots' DL_END (msx/rbjob.inc checks), before the flip list's vf_dn (the check after
                               ;   VF_DL); msx/cagevdp.asm cgl4 zeroes its 14 bytes. F12a2's CBE4h lay under VF_DL's
                               ;   entries 5-7, live on map 7 since $25's job (F12c13)
CG2:       equ LF_RAM+84       ; C154h (M6a2, msx/cagevdp.asm): map 6's second cage block in lift slot 6 (map 6 has 6
        endif
                               ;   lifts; map 7's seventh needs another place: F12a2's CG2 above): LVD's +0-+4, +10-+12 at the same offsets
                               ;   (the block not in LVD: msx/cagevdp.asm swaps them), +13 cg_off (M6c: the drawer stops)
; (F10b) the fixed fighters of maps 5-7 (msx/far23.asm: the turrets $1F, the spikes $17). (F10b2) In the row table's
; tail, MAPRAM + 128 on: map_load's table takes a word a row, and a map with fighters has 64 rows at most
; (tools/mkrom.py checks; map 5 16, map 6 64), so maps 6 and 7 keep their lifts' slots (F10b had them in map 5's
; unused lift slots). Written only on a map with fighters (msx/solids.asm sd_init's ff_init); in the dumps' .ram8
; (tools/openmsx_game.tcl rg_dump; tools/checkframe.py reads FF_SH there).
        if M6_ON
; (M6b3) the stream (the arcade's rules, build/archive/m2/f11/m6b3.md): a fighter's logic (FS_*) lives in one of
; FF_SLOTS slots from its spawn (its trigger in the view) to its death or removal (obj_margins) and its picture's
; settling; its picture (FF_MP, FF_SH) and its status (FF_ST) stay per record for the whole map. Map 6 has 40
; records, up to 17 live on the climb (m6b1.md section 1); FF_SLOTS is the build's (tools/mkrom.py, env FF_SLOTS).
FF_MAX:    equ 46              ; records a map at most (map 6: 34 turrets, 6 spikes, M6b4b's 6 lasers; tools/mkrom.py checks)
        else
FF_MAX:    equ 13              ; fighters a map at most here (map 5: 10 turrets, 3 spikes; tools/mkrom.py checks)
        endif
FF_RAM:    equ MAPRAM+128      ; maps 5-6 (and the product): the row table's tail (64 rows at most: tools/mkrom.py)
        if M7_ON                ; (F12a5) map 7's 96 rows fill the row table to MAPRAM+191, over FF_MP's pairs: its pairs
FF_MP7:    equ 0F580h          ;   lie at FF_MP7, on FF_MP's low byte; FF_BASE holds the map's (x_ff_init writes every
                               ;   pair). (F12c14) F580h-F5DBh, in the BIOS's BUF (F55Eh-F65Fh, 258 bytes, BASIC's line
                               ;   buffer: MSX2 Technical Handbook, Appendix 4): no BASIC runs once the cartridge has
                               ;   started, and no BIOS routine the game calls uses it (CHPUT, INITXT, RSLREG), as KBUF's
                               ;   BT_RAM and PC_FRM below; above restart's clear (C000h-F37Fh). F12a5's CB80h-CBDBh lay
                               ;   under the page-flip sync's list (vf_dn CBD0h, VF_DL), live on map 7 since $25's job
                               ;   (F12b2): FAR4's x_vf_hcopy wrote rectangles as fighters 41-44's states (F12c13). Map 7's
                               ;   CB page has no 92 bytes beside the robots' DL, the list and DBM_S3 (build/archive/m2/f12/
                               ;   f12c14.md); maps 6-7 have no pieces, so KBUF's PC_FRM was the other room (FF_MP's low
                               ;   byte rules it out: msx/fighters.inc adds FF_MP&255)
        endif
FF_MP:     equ FF_RAM          ; FF_MAX x 2 bytes, interleaved: each fighter's state in the map's words (msx/scroll.asm
FF_SH:     equ FF_MP+1         ;   sdh_ff, msx/far23.asm x_ff_hook: its frame, 0 none), then the state its cells show
FF_STEP:   equ 2               ;   on the pages (FF_SH: msx/solids.asm sdf_m2 compares the two: one page's bytes)
FF_JOB:    equ FF_MP+2*FF_MAX  ; 1: the solids' job draws FF_MP's states (msx/solids.asm x_sd_feed),
FF_K:      equ FF_JOB+1        ;   the fighters' solid (kind 5: its index),
FF_COOL:   equ FF_K+1          ;   ticks to the spikes' next touch,
FF_REC:    equ FF_COOL+1       ;   word: the fighter's record in ff_tab (msx/far23.asm, while its tick runs),
FF_LEN:    equ 5
        if M6_ON
FF_DIRTY:  equ FF_REC+2        ; (PACE2) not 0: an FS_FR written since ff_pic's last compare, or one waiting
        else
FF_S:      equ FF_REC+2        ;   FF_MAX x FF_LEN: each fighter's logic (msx/far23.asm FS_*)
FF_DIRTY:  equ FF_S+FF_MAX*FF_LEN ; (PACE2) not 0: an FS_FR written since ff_pic's last compare, or one waiting
        endif
FF_LON:    equ FF_DIRTY+1      ;   (PACE2) x_ff_tick's leading dead fighters, skipped (msx/far23.asm),
FF_LOR:    equ FF_LON+1        ;   word: the next one's record,
FF_LOX:    equ FF_LOR+2        ;   word: its logic (FF_S + its index x FF_LEN; M6b3: unused, the walk takes every record)
        if M7_ON
FF_BASE:   equ FF_LOX+2        ; (F12a5) word: the map's FF_MP (FF_MP, or FF_MP7 on map 7: x_ff_init), before RJ_AH
        endif
        if 1-M6_ON             ; (M6b4b: with M6_ON 1, FF_MAX 46 leaves the row tail no room for FF_AGE and the stream's
FF_AGE:    equ FF_LOX+2        ; (F10c) EB_NV bytes: each bullet's age while it is a flame (type 6: task_17's +$20,
                               ;   msx/far23.asm fa_tick; set 0 by x_pj_fire)
        endif
        if M6_ON
; Maps 2-7 keep C760h-C8FFh free (msx/ram.inc SDR_RIX's note: no label, no reference): the stream's statuses and
; slots there, and (M6b3) msx/far23.asm's RB_SAV from C8C0h (out of map 6's row table, C000h-C07Fh)
FF_ST:     equ 0C760h          ; PAL_RAM + SDR_RIX + 96: FF_MAX bytes, each record's status: 0 waiting, FFh gone (dead or removed, its
                               ;   picture settled, its slot freed), else 1 + its slot
FF_S:      equ FF_ST+FF_MAX    ; C788h: FF_SLOTS x FF_LEN: the live fighters' logic (msx/far23.asm FS_*)
FF_OWN:    equ FF_S+FF_SLOTS*FF_LEN ; FF_SLOTS bytes: each slot's record (FFh: free)
FF_SEND:   equ FF_OWN+FF_SLOTS
FG_M:      equ FF_SEND         ; (M6b5) msx/fighters.inc ff_cgm, a cell's copies under a cage's box drawn: 1 split,
FG_C0:     equ FG_M+1          ;   the cell's first row under the box and past its last (0-16),
FG_C1:     equ FG_C0+1
FG_U:      equ FG_C1+1         ;   the box's row over the cell's row FG_C0,
FG_CX:     equ FG_U+1          ;   the cell's first byte's x and ring line in the block's cache,
FG_CL:     equ FG_CX+1
FG_SY:     equ FG_CL+1         ;   the tile's SY and the page's DY (low bytes) for the copies' parts
FG_DY:     equ FG_SY+1
FG_END:    equ FG_DY+1
FF_AGE:    equ FG_END          ; (M6b4b) EB_NV bytes (the flames' ages), out of the row tail
FF_LIVE:   equ FF_AGE+EB_NV     ; (M6b3) the slots taken (live fighters, and dead ones whose pictures have not settled),
FF_PEAK:   equ FF_LIVE+1       ;   their most since the map's start (the lab logs both),
FF_OVF:    equ FF_PEAK+1       ;   the spawns refused for want of a slot (never, while FF_PEAK < FF_SLOTS),
FF_NS:     equ FF_OVF+1        ;   a slot's FS_F for the spawn test when none is free (ff_spawn sets its bit 2),
FF_SP:     equ FF_NS+1         ;   word: ff_pic's next status (its compare's walk)
FF_END:    equ FF_SP+2
FF_Q:      equ FF_END          ; (M6b4b) msx/fighters.inc ff_q: the walk's cell's place j for ffj_tile
FF_QEND:   equ FF_Q+1          ;   then (M6_ON 1) DBM_S2's 12 bytes
        if (FF_LOX+2+2*M7_ON > MAPRAM+236) | (FF_QEND+12 > 0C8C0h) | (FF_SLOTS < 13) | (FF_SLOTS > 50) | ((FF_AGE+EB_NV-1)/256-FF_AGE/256)
        error "msx/ram.inc: the fighters' stream meets RJ_AH or RB_SAV (C8C0h), or FF_SLOTS is not 13-50"
        endif
        endif
        if (FF_LOX+2+EB_NV*(1-M6_ON) > MAPRAM+256) | ((FF_MP+2*FF_MAX-1)/256-FF_MP/256) | (CG2+14 > 0CBF2h)
        error "msx/ram.inc: the fixed fighters past the row table's tail or CG2 (M7_ON), FF_MP across a page, or CG2 on DBM_S3"
        endif
        if M7_ON
        if ((FF_MP7-FF_MP)&255) | ((FF_MP7+2*FF_MAX-1)/256-FF_MP7/256) | (FF_MP7 < 0F55Eh) | (FF_MP7+2*FF_MAX > 0F660h)
        error "msx/ram.inc: FF_MP7 off FF_MP's low byte, across a page, or out of the BIOS's BUF (F55Eh-F65Fh)"
        endif
        endif
MG_WANT:   equ LVD+12          ; (F7t1h, map 4) the magnets' want this tick (msx/magvdp.asm mv_want1 sets it, x_mv_tick
                               ;   clears it; FAR5's mg_late5 tests it): LVD's unused +12, zeroed at the map's start
SB_HLD:    equ LVD+12          ; (FIX42, map 3) 2: a row job ended under a slab whose picture it lacks; 1: the slabs'
                               ;   job begun after it runs (msx/vscroll_far.asm sb_rdone; msx/far17.asm sets and ends it)
PAL_RAM:   equ MAPRAM+0900h    ; maps 2-7: the map's palette under the three grades (x_map_set; 96 bytes of
                               ;   docs/F5_DESIGN.md 1.3's C900h-CBFFh)
HUD:       equ VARS+1024       ; E400h-E47Fh: the HUD (tools/msxhud.py's cells, HUD_* places)
h_row:     equ HUD             ; 32: the strip's cells this tick
h_shown:   equ HUD+32          ; 32: the cells VRAM holds (FFh: to be drawn)
t_min:     equ HUD+64          ; the time, BCD ($FF8FB6): minutes,
t_sec:     equ HUD+65          ;   seconds
t_sub:     equ HUD+66          ; VBLs to its next second ($FF8FB8)
t_run:     equ HUD+67          ; 1: it runs ($FF8FB9 bit 0)
score:     equ HUD+68          ; 4: the score, BCD, its highest digits first ($FFB214)
b_on:      equ HUD+72          ; 1: a boss fight: ENEMY and its bar in the score's place
b_hp:      equ HUD+73          ; the boss's energy (its +$17)
b_step:    equ HUD+74          ; a cell's worth: its energy at the start / 8, 1 at least ($FFB578)
b_demo:    equ HUD+75          ; a test build: key 4 shows ENEMY, a boss losing a point a second
k4_old:    equ HUD+76          ; key 4 at the last tick (0: pressed)
h_e:       equ HUD+77          ; the values this tick's row shows (latched; the checks read them): his
h_tmin:    equ HUD+78          ;   energy, the time,
h_tsec:    equ HUD+79
h_score:   equ HUD+80          ;   4: the score,
h_bon:     equ HUD+84          ;   the boss
h_bhp:     equ HUD+85
h_bstep:   equ HUD+86
r_emax:    equ HUD+87          ; (UX1b) $FFB243: his energy's maximum, the POWER bar's length (hud_power $1FF2:
                               ;   max / 8 cells; ENERGY, +20 a perfect bonus round, +8 pickup 4); kept with r_energy
                               ;   into the next round by restart's clear (msx/far2.asm x_rs_clr, round_carry $3BF8);
                               ;   0 (a new game): msx/gameinit_far.asm robo_init and msx/far9.asm bn_init fill both
split_list: equ HUD+88         ; 24: the split's writes (8 register bytes, then the colours 8-15)
        if (r_emax-h_bstep-1) | (split_list-r_emax-1)
        error "msx/ram.inc: r_emax is not the free byte between h_bstep and split_list"
        endif
hc_hi:     equ HUD+112         ; hud_cell's A16-A14
hn_blk:    equ HUD+113         ; 10: the values read this tick, in h_e's order (unchanged: no new row)
wp_cur:    equ HUD+123         ; his weapon ($FFB247: 0, or 1 the crates' three-way shot)
wp_ammo:   equ HUD+124         ; its shots left ($FFB248, BCD; 80h: unlimited)
h_wp:      equ HUD+125         ; the weapon and its shots this tick's row shows (latched: the checks)
h_wa:      equ HUD+126
h_lv:      equ HUD+127         ; RoboCop's lives this tick's row shows (latched: the checks read it)
HUD_VA:    equ (HUD_Y+HUD_GLYPHY)*128  ; the glyphs' first line in VRAM, page 0 (page 1: + 8000h)
HUD_VA3:   equ (HUD_Y3+HUD_GLYPHY)*128 ; the vertical maps': page 3 (1FB80h)
BUD:       equ VARS+768        ; the sprite budget's work area (E300h-E3FFh; the dumps take E000h-E9FFh)
e_nb:      equ BUD             ; the enemies' bands (both slots): count, then 16 x (first line, rows)
e_bands:   equ e_nb+1
e_tl:      equ BUD+33          ; their pairs: 16 x (their band's first line, rank by gain)
e_m:       equ BUD+65          ; the pairs in e_tl
en_cut:    equ BUD+66          ; word: bit t, the pair t cut to its one-layer version this tick
tb_nb:     equ BUD+68          ; a slot's bands (dy, rows) while en_prep reads them
; the map's set (msx/far4.asm x_map_set, at the round's set-up; docs/FULL_PORT_PLAN.md 8.6: stage 1's
; pictures and palette in map 1, maps 2-7's set in the maps tools/convsets.py's BUILT names), in the
; budget's free bytes after tb_nb's 17 (E355h-E37Fh: no label, no reference before map 2's look)
pal_base:  equ BUD+85          ; word: the palette's three grades (msx/isr.asm pal_of): pal_grades
                               ;   (stage 1's, the fixed code) or PAL_RAM (the map's)
spr_hb:    equ BUD+87          ; RoboCop's blob's head (the index, the shots' colour rows): SPR_BANK or
                               ;   maps 2-7's delta's first bank (msx/robosprites.asm rec_of, bullets.asm)
bm_b:      equ BUD+88          ; the crates' explosion's bank (msx/boom.asm: BM_BANK or BM27_BANK),
gn_b:      equ BUD+89          ;   the grenade's (msx/gren.asm: GN_BANK or GN27_BANK),
fld_b:     equ BUD+90          ;   the gunman up high's atlas's (FLD_BANK or FL27_BANK: object palette 10),
fld8_b:    equ BUD+91          ;   his second atlas's, object palette 8 (FL28_BANK; 0: none, the map's $02
                               ;   all in one palette)
bk_b:      equ BUD+92          ;   the motorcycle's first bank (msx/bikevdp.asm: BIKE_BANK, or BK27_BANK:
                               ;   its maps 2-7 conversion, the rider in olive as the arcade's)
ms_set:    equ BUD+93          ; bit 0: maps 2-7's set; bit 1: the second atlas (the field caches in page
                               ;   2: fc_y)
fc_y:      equ BUD+94          ; word: the field caches' and scratch's line (msx/field.asm FC_Y, or FC2_Y)
an_row:    equ BUD+96          ; the police car's light's map row (0: no car; msx/props.asm an_update)
; the generalised mover (msx/bikevdp.asm, F5a's a8: docs/F5_DESIGN.md 6.2-6.5), in the budget's free bytes
; after an_row (E361h-E378h; tools/gate/mask_logic.txt masks vm_*): actor 0's class (0: none; vm_ctab's
; index + 1), its cache's origin (the cache's lines above the box drawn: a trim at its top, msx/
; vscroll_far.asm vm_trim), the picture's lines above the box drawn and above the new box (the rows
; test's cut), its class's sets' first bank, its home (the cache's x, line, widest and highest box and
; the slabs' first line, as the home record's first 7 bytes), and the job's temporaries: vm_copy's part
; at the ring's seam, the over pass's object and phase, an end through the scratch, the over-object's
; box (map x, page line) and the part it shares with the union (map x, page line, width, height); then
; (after a9's three) its class's pictures' table and picture reader (vm_home copies them)
vm_cls:    equ BUD+97
vm_org:    equ BUD+98
vm_dvt:    equ BUD+99
vm_nvt:    equ BUD+100
vm_bk:     equ BUD+101
vm_cx:     equ BUD+103
vm_cy:     equ BUD+104
vm_cw:     equ BUD+106
vm_ch:     equ BUD+107
vm_by:     equ BUD+108
vm_vp:     equ BUD+110
vm_ov:     equ BUD+111
vm_ej:     equ BUD+112
vm_obx:    equ BUD+113
vm_oby:    equ BUD+115
vm_ox:     equ BUD+116
vm_oy:     equ BUD+118
vm_ow:     equ BUD+119
vm_oh:     equ BUD+120
; the field objects by rows (F5a's a9, docs/F5_DESIGN.md 6.4 items 3-5): the objects to erase before a row
; job takes a ring row under them (bit k: msx/vscroll_far.asm fo_depart), the job just done an erase
; (msx/fojob.asm), and that row + 1 while the row job waits for them (0: none)
fo_ers:    equ BUD+121
fo_ej:     equ BUD+122
fo_dep:    equ BUD+123
vm_pics:   equ BUD+124
vm_rdr:    equ BUD+126
        if LAB == 94
lab_cy:    equ VARS+02FDh      ; (lab 94, never shipped: the camera's y target, 0 none; E2FEh: st_ecut)
        endif
ar_joy:    equ VARS+02FDh      ; (F7h4) RoboCop's joystick driven in map 4's arrest (msx/lift_far.asm x_lift_tick, before
                               ;   his tick): bit 7 driven, bits 0-3 its directions; 0 on every other map (restart zeroes it)
        if (vm_cy-vm_cx-1) | (vm_cw-vm_cx-3) | (vm_ch-vm_cx-4) | (vm_by-vm_cx-5) | (fo_ers < vm_oh+1) | (vm_pics < fo_dep+1) | (vm_rdr+1 > BUD+127)
        error "msx/ram.inc: vm_cx .. vm_by not a home record's first 7 bytes, or the mover's past BUD+127"
        endif
b_w0:      equ BUD+128         ; the window's first page line
b_wn:      equ BUD+129         ; its lines
b_line:    equ BUD+130         ; the band being checked: its first line
b_at:      equ BUD+131         ; word: its fullest line's count
r_up:      equ BUD+133         ; 1: his rows move up a line (one would have y 216)
r_nb:      equ BUD+135         ; his bands: their count, then 8 x (dy, rows)
r_bands:   equ r_nb+1
r_tl:      equ BUD+169         ; his pairs: 16 x (band dy, rank by gain)
mk_st:     equ BUD+201         ; 4: each stack's ITEM marker (msx/weapons.asm x_mk_tick): bit 7 on, bit 6
                               ;   over its pickup (else its crate), bit 3 b done, bits 0-2 b
mk_n:      equ BUD+205         ; the marker's sprites this tick (0 or 2)
mk_wx:     equ BUD+206         ; word: their left x (world), then each one's top y (words: $165's, $166's)
mk_wy:     equ BUD+208
mk_rows:   equ BUD+212         ; 2 x 4: their rows (y, x, pattern, EC 80h): msx/robosprites.asm mk_xy; (F7d) 3 x 4
                               ;   for the sniper's dropped rifle (mk_n 3, msx/far10.asm x_rfxy10)
mk_place:  equ BUD+224         ; their first attribute (the table's last rows: behind every sprite; BUD+220 until F7d)
MK_PTYPE:  equ 5               ; (msx/m1far.asm mk_one's offsets in a stack's record: msx/crates.asm's
MK_BX:     equ 10              ;   CR_PTYPE, CR_BX, CR_BY, CR_PX, CR_PY, which it checks)
MK_BY:     equ 12
MK_PX:     equ 14
MK_PY:     equ 16
en_last:   equ BUD+225         ; nonzero: the enemy's A just read is cut (its B is left out)
pp_t:      equ BUD+226         ; pick_pair's work
pp_rank:   equ BUD+227
pp_i:      equ BUD+228
b_rrows:   equ BUD+229         ; his rows once the budget has cut
b_room:    equ BUD+230         ; the enemies' rows that fit in the table
shot_hid:  equ BUD+233         ; bit k: shot k left out this tick (its line would pass 8)
bx_a:      equ BUD+234         ; box_hit's boxes: centre x, y (words), half w, h
bx_b:      equ BUD+240
; characters first (cf2, msx/bud_far.asm): the projectiles' tiers and rows this tick
sh_t2:     equ BUD+246         ; bit k: shot k a sprite behind the characters (tier 2: room for its pixels'
                               ;   lines only); shot_hid's bit k: no sprite (tier 3); neither: tier 1
n_s1:      equ BUD+247         ; tier 1's rows: his shots', then the bullets' (n_sh and n_eb: both tiers')
n_b1:      equ BUD+248
p2_place:  equ BUD+249         ; tier 2's first attribute (sh_place, b_place: tier 1's shots' and bullets')
n_pj:      equ BUD+250         ; the shots and bullets kept as sprites (tiers 1-2: the table's 32)
wl_lo:     equ BUD+251         ; the window's lines found (msx/bud_far.asm bw_find), relative to hide_y + 24:
wl_hi:     equ BUD+252         ;   its first, its end
wl_g:      equ BUD+253         ; word: the slot up high's lines, then 1 when both slots share lines, then
                               ;   the pairs the table's 32 may not cut (a slot with no row shown)
n_t2:      equ BUD+255         ; the projectiles of tier 2 this tick (0: x_pjr and x_pjc pass it by)
flip_wait: equ VARS+240        ; V9938: 1 from a page flip until the VBL shows it
tk_left:   equ VARS+241        ; P7 (msx/game.asm main): the ticks this picture may still run,
tk_n:      equ VARS+242        ;   the odd VBL carried to the next picture (msx/far2.asm x_cad_set, F7u),
r_flh:     equ VARS+243        ;   1: a muzzle flash in one of its ticks (the picture shows it)
tk_x:      equ VARS+244        ;   1: the next picture a VBL later (msx/far2.asm x_cad_set's pace)
rp_tab:    equ VARS+245        ; 2 x (record + 1, ticks): a killed gunman's replacement to come (obj_02_again
RP_N:      equ 2               ;   $6A02, 24 ticks into his death; msx/enemies.asm rp_add, rp_tick; 0: none)
gr_close:  equ rp_tab+2*RP_N   ; 1: a grenade within his fist this tick (msx/bullets.asm gr_hit): his attack
                               ;   punches (close_any, from en_update on)
r_place:   equ gr_close+1      ; the attribute table's places this tick (msx/robosprites.asm, the arcade's
sh_place:  equ r_place+1       ;   order): his rows', his shots', the bullets' (after an explosion's slot,
b_place:   equ sh_place+1      ;   list 4, on top)
st_step:   equ b_place+1       ; the round's start (stage_tune's steps, $FF9D08), maps 2-7: 3 its first tick
                               ;   (the objects run once), 2 his gun's draw (they wait), 0 done (the tune
                               ;   and control: msx/far2.asm x_st_after); map 1: 0
; VARS+254: msx/equ.inc RJ_CH (FIX25, read on every map); VARS+255 pmp_fd (FIX28)
pmp_fd:    equ VARS+255        ; (FIX28) 1: the pump ran a job's step (msx/isr.asm pmp_fed), which may have moved the
                               ;   VRAM address (map 3's slabs load a tile through tc_get); the pattern streams that
                               ;   call the pump set theirs again and clear it (msx/budget.asm enu_va, bullets.asm ru_va)
        if (RJ_CH-st_step-1) | (RJ_CH+1 > row_src)
        error "msx/ram.inc: RJ_CH (msx/equ.inc) is not the byte after st_step, under row_src"
        endif
; engine 2's work tables (docs/ENGINE2_PLAN.md), D100h-DFFFh: above ISR8_AT's routine, under VARS
ERAM:      equ 0D100h
TC_TILES:  equ 512             ; a stage's tiles at most (tools/mkrom.py checks)
TC_SLOTS:  equ 255             ; the tile cache's slots (tiles.asm; here: an equ's forward reference is 0)
tc_slot:   equ ERAM            ; TC_TILES: the slot holding each tile (FFh: none)
tc_tile:   equ tc_slot+TC_TILES ; 2 x TC_SLOTS: each slot's tile (FFFFh: none)
B5Q_SET:   equ tc_slot+384+20  ; b5_set (msx/boss5.asm B5J + 20, checked there) for msx/mcell_far.asm x_sdb19 (F12c36, map 5)
B6_SUS:    equ tc_tile+24      ; (M6c2c, map 6's fight on the V9958: the held slot 12's word, msx/boss6.asm b6_susp) 1:
                               ; the dome robots out of the rows held are not drawn (msx/rbjob.inc sb_sus6)
B6_RG:     equ tc_tile+49      ; (M6c2c) the two robots' boxes for the fighters' cells (msx/rjcmeet.inc rjc_b6): RG6's
                               ; layout each (x word, page line, width, lines, any)
B6_SVC:    equ tc_tile+154     ; (M6c3c) map 6's fight on the V9958: vbl_count at the split (msx/isr.asm b6_sk)
B6_KQ:     equ tc_tile+148     ; (M6c3b) 1: a band of round 8's robots' copy onto a page shown armed for the VBL's cmd_kick
                               ; (msx/boss6.asm m6c_arm; B6P + 14; tools/m6c3/c3.tcl's probe); a tile word's byte else
clr_ev:    equ tc_slot+43      ; the stage's clear (msx/far2.asm x_ed_clr; in ED-209's object, msx/ed209.asm
clr_vt:    equ tc_slot+49      ;   EDO): its next event, the VBLs since the silence (word), vbl_count at
clr_vl:    equ tc_slot+51      ;   the last tick
VN_XW:     equ tc_slot+64+2     ; (F5's b6, map 2's van: msx/van.asm VN, in the tile cache's RAM from its
VN_PS:     equ tc_slot+64+200   ;   set-up on) its x (word); 2 bytes: sprite slot 0's, 1's crew (FFh a passenger, 1 a rider, 0 none)
VN_WO:     equ VN_PS+3          ;   (b6b) the street slot's passenger: the ticks left of its way out (msx/van.asm x_vb_run)
AR_ST:     equ VN_PS+2          ; (F7h4) map 4's end, the arrest (msx/far12.asm), in the boss set's RAM (B4+202, 0 from
                                ;   msx/boss4.asm b4_init): its state, 0 not begun (msx/boss4.asm hs_on: the clear's tick)
AR_AN:     equ VN_PS+4          ;   B4+204: $29's frame count (a frame every 5 ticks)
AR_TD:     equ VN_PS+5          ;   B4+205: the dialogue's steps done (talk_type's ticks)
AR_T0:     equ VN_PS+6          ;   B4+206, word: clr_vt at the dialogue's start
AR_BL:     equ VN_PS+8          ;   B4+208: the cursor's blink (bit 0)
VN_MK:     equ tc_slot+64+160   ;   (b6j) the van's body over a passenger on its way out (msx/pieces.asm pq_van): each
                                ;   sprite set's slots of the street block written masked (2 bytes a set), the cut on the
VN_ME:     equ VN_MK+4          ;   sprite plane (word: the van's x + 65 - the plane's x 0), the row's keep bytes (left,
VN_MKL:    equ VN_MK+6          ;   right), the mask on (1) or off (0); VN+160-199 free before VN_PS (msx/van.asm's check)
VN_MKR:    equ VN_MK+7
VN_MON:    equ VN_MK+8
ST3:       equ MAPRAM+0E0h      ; (F7f; F8b5 out of the tile cache's RAM, for map 3's open play: MAPRAM's row table
                                ;   ends at MAPRAM + 2 x st_rows, 96 bytes on map 3, 64 on map 4) RoboCop's state 3
                                ;   (msx/st3.asm; map 4's claws, map 3's clamps): windows
ST3_W:     equ ST3              ;   won ($FFB254), the window's ticks ($FFB255), its presses ($FFB256), the presses it needs
ST3_T:     equ ST3+1            ;   ($FFB259), his escape ($FFB3C6 bit 5)
ST3_P:     equ ST3+2
ST3_N:     equ ST3+3
ST3_E:     equ ST3+4
CL_G:      equ ST3+5            ; (F8b5) map 3: the clamps grip him ($FFB3C6 bit 1; msx/far17.asm x_o13)
CL_P:      equ ST3+6            ; (F8b6) map 3: the clamps' push for his next tick ($FFB3C8's byte; msx/far17.asm x_sb_tick)
tc_ref:    equ tc_tile+2*TC_SLOTS ; TC_SLOTS: the clock's reference bits
tc_hand:   equ tc_ref+TC_SLOTS ; the clock's hand
fo_cur:    equ tc_hand+1       ; field.asm: the object whose job runs,
fo_jpic:   equ fo_cur+1        ;   the picture it draws,
fo_jdy:    equ fo_jpic+1       ;   its dy,
fo_sn:     equ fo_jdy+1        ;   its strips: their count,
fo_s0:     equ fo_sn+1         ;   4 x (x word, width, map column),
fo_x0:     equ fo_s0+16        ;   word: its rectangle's map x,
fo_pg:     equ fo_x0+2         ;   a strip's page (fo_where),
fo_pgv:    equ fo_pg+1
fo_side:   equ fo_pgv+1        ;   the page fo_copy draws on,
fo_cb:     equ fo_side+1       ;   15: the VDP command,
fo_jcap:   equ fo_cb+15        ;   its strips captured (fo_cap once the job is done)
cr_st:     equ fo_jcap+1       ; crates.asm: 4: each stack's state (1 the crate on top, 2 below, 4 the pickup),
cr_ptm:    equ cr_st+4         ;   4 words: its pickup's ticks (0 not started; 8000h on: blinking),
cr_jc:     equ cr_ptm+8        ;   the redraw job's cell,
cr_js:     equ cr_jc+1         ;   its side (1 the page being built, 0 the shown one or the ring),
cr_jst:    equ cr_js+1         ;   the state it draws,
cr_cb:     equ cr_jst+1        ;   15: its VDP command,
cr_strip:  equ cr_cb+15        ;   4: its cell as fo_where's strip (x word, width, column),
cr_row:    equ cr_strip+4      ;   its cell's map row,
cr_tile:   equ cr_row+1        ;   word: its cell's tile,
cr_tk:     equ cr_tile+2       ;   the ticks (the pickup's blink),
cr_prx:    equ cr_tk+1         ;   word: his x before this tick's move (a crate puts him back there),
cr_qx:     equ cr_prx+2        ;   words: a probe's point
cr_qy:     equ cr_qx+2
wp_kind:   equ cr_qy+2         ; a pickup's weapon or energy taken (its type + 1: the weapons are to come)
fo_pj:     equ wp_kind+1       ; fieldnb.asm: the patches' next object + 1 (0: none to do),
fo_nj:     equ fo_pj+1         ;   the frames' object,
xf_j:      equ fo_nj+1         ;   the other object,
xf_d:      equ xf_j+1          ;   our rectangle's line less its (signed, within FO_H),
xf_mx:     equ xf_d+1          ;   word: its rectangle's map x,
xf_a:      equ xf_mx+2         ;   word: the part of our strip in its rectangle: map x,
xf_w:      equ xf_a+2          ;   its width,
xf_f0:     equ xf_w+1          ;   word: its frame's map x,
xf_a2:     equ xf_f0+2         ;   word: the frame's part's map x,
xf_r0:     equ xf_a2+2         ;   its frame's top in its rectangle (signed),
xf_v0:     equ xf_r0+1         ;   the frame's first line drawn
ERAM_END:  equ xf_v0+1
K7SL_OFF:  equ 412             ; (F12c4) map 7: $27's slot for msx/bikevdp.asm's mover at tc_slot + 412, past map 7's
K7SL_LEN:  equ en_air+1-en_on  ; 412 tiles' entries (its fields to en_air: the mover's reads; msx/kid27.asm K7SL, KID)
VM_TY2:    equ 027h            ; (F12c4) the third mover's type (msx/bikevdp.asm vm_ctab with M7_ON 1): $27
ED_PH:     equ ERAM_END        ; ED-209's phase (msx/ed209.asm: its state from here to RAM2_AT)
ex_job:    equ ERAM_END+19     ; ED-209's picture's job (its steps 1-11), apart from the one job
                               ; (ED_PH+6, ed_job) since test70: the feeder takes their commands by turns
vf_on:     equ ERAM_END+21     ; (b6v) 1: map 2's van on two alternating pages (msx/van.asm), from the set-up's
                               ;   copy of the arena onto the page not shown to the map's end: both display
                               ;   pages show the arena; d_page the one shown (on the V9958 too, R#26 32 x it,
                               ;   d_base the camera's x), the other the hidden page every VDP object copies
                               ;   onto as well (gn_copy's and fo_where's "page being built")
vf_job:    equ ERAM_END+22     ; 1: the van's job draws the hidden page within vf_ux..vf_uh (page x, width,
vf_ux:     equ ERAM_END+23     ;   first line, lines): another object's copy onto the hidden page that meets
vf_uw:     equ ERAM_END+24     ;   it is left out and its rectangle kept in VF_DL (vf_hcopy), for the job's
vf_uy:     equ ERAM_END+25     ;   last step to copy from the page shown, outside the rectangle
vf_uh:     equ ERAM_END+26
vf_win:    equ ERAM_END+27     ; 1 from the van's flip until the VBL shows it (msx/isr.asm clears it): the page
                               ;   that was shown is still on screen, so the van's next job, item D's job and
                               ;   a grenade's wait; the job's rectangle (vf_job) stays kept out of that page
vf_own:    equ ERAM_END+28     ; 1: the van's own commands (msx/vdp.asm pv_chk records none)
                               ; (ERAM_END+21 to +28: zeroed with ED_PH's bytes at each map's start)
GNR:       equ 0F200h          ; the grenades' state (msx/gren.asm; F200h-F37Fh hold no stack since F5's b4c)
GN_ANY:    equ GNR+24          ; a grenade's picture on the pages: the crates' redraw waits (feed_step)
SNDR:      equ 0F240h          ; the sound's (msx/sound.asm; F240h-F2CFh)
sh_8:      equ SNDR            ; the main program's banks at 8000h and A000h (map8, mapa: the VBL's
sh_a:      equ SNDR+1          ;   sound maps its own, then these back)
mus_q:     equ SNDR+2          ; a request: 1-MUS_TUNES a tune, MQ_FADE, MQ_STOP (0: none)
mus_on:    equ SNDR+3          ; a tune playing
mus_pal:   equ SNDR+4          ; its 50 Hz step (0 at 60 Hz)
mus_acc:   equ SNDR+5
mus_fade:  equ SNDR+6          ; the fade's steps so far (0: none)
mus_fdt:   equ SNDR+7          ; VBLs to its next step (0: no fade)
mus_wb:    equ SNDR+8          ; the tune's header's bank (its waveforms)
mus_wp:    equ SNDR+9          ; word: its waveforms' address
psg_mix:   equ SNDR+11         ; the PSG's mixer (register 7) the tune set
mus_cd:    equ SNDR+12         ; ticks to the earliest record's end (msx/sound.asm mus_adv: the voices
mus_min:   equ SNDR+13         ;   are walked only then, each mus_min shorter), and that span
mus_chg:   equ SNDR+14         ; the voices with changes to write, voice k in bit k (mus_out runs; M1)
opl_on:    equ SNDR+15         ; (S1ab) an OPL at C4h (msx/opl4/player.asm opl_init, every snd_init): bits 1-0
                               ;   0 none, 1 an OPL3's FM, 2 an OPL4, 3 an OPL3 at C0h-C3h (S1e); bits 6-2 its wave RAM in 128 KiB blocks
mus_v:     equ SNDR+16         ; 8 voices x 16 bytes (msx/sound.asm MV_...)
SNDR_END:  equ mus_v+8*16
OPLR:      equ mus_v           ; (S1ab) 128 bytes: the OPL player's state (msx/opl4/player.asm) where v1.0.0's
                               ;   voices are: with an OPL found, v1.0.0's tunes never start (opl_on)
SND_KEEP:  equ 0F5D2h          ; (F12c19, M7_ON) SNDR+2 to SNDR_END kept from map 7's end to the ending (msx/far2.asm
                               ; fx_restart_m, msx/far13.asm x_ending): the BIOS's BUF's last 142 bytes (F5D2h-F65Fh),
                               ; above restart's clear; FF_MP7's last 10 bytes there are dead once map 7 is over
        if (SND_KEEP < 0F55Eh) | (SND_KEEP+SNDR_END-SNDR-2 > 0F660h)
        error "msx/ram.inc: SND_KEEP out of the BIOS's BUF (F55Eh-F65Fh)"
        endif
; the effects (msx/sound.asm's PCM: F2D0h-F30Fh)
SFXR:      equ 0F2D0h
sfx_qh:    equ SFXR            ; the requests' ring (sfx): its head, read by the VBL,
sfx_qt:    equ SFXR+1          ;   its tail, written by sfx,
sfx_qb:    equ SFXR+2          ;   its 8 commands
pcm_own:   equ SFXR+10         ; the SCC channels the effects hold (bit n: channel n; the music skips them)
pcm_on:    equ SFXR+11         ; nonzero: an effect playing (the line interrupts run)
pcm_ev:    equ SFXR+12         ; the next line interrupt's event (msx/sound.asm's schedule, 1 to PCM_SPL-1)
pcm_age:   equ SFXR+13         ; the effects' starts so far (the older one gives way)
pcm_pal:   equ SFXR+14         ; nonzero: a 50 Hz VDP (3 lines a sample, every third sample left out)
isr_head:  equ SFXR+15         ; 3 bytes: ISR_RAM's first bytes (the split's interrupt routine's)
pcm_new:   equ SFXR+18         ; nonzero: a slot to start at the next event
pcm_head:  equ SFXR+19         ; nonzero: ISR_RAM jumps to PCM_ISR (else it holds isr_head)
pcm_tab:   equ SFXR+20         ; word: the refills' schedule (60 or 50 Hz)
pcm_s:     equ SFXR+22         ; 2 slots x 20 bytes (msx/sound.asm PS_...; one used since test38)
pcm_fr:    equ pcm_s+39        ; nonzero: the front's effects (its own interrupt routine, R#23 0: pcm_schf;
                               ; the second slot's last byte: its first 14 are the motorcycle's BKT)
pcm_t0:    equ 0CE6Dh          ; (HW61, V9K) word: the turbo R's timer at the last refill (msx/sound.asm ps_refill),
pcm_fra:   equ 0CE6Fh          ;   word: the sample's part played by then, in 65,536ths: free on every map and in every scene
                               ;   (tools/ramlint.py --free): past om_cb, under the stack's margin (STK_TOP - STK_DEEP - 32)
ok_qh:     equ psg_mix         ; (HW61, V9K) with an OPL: sfx_qh as the music's tick has read the ring (msx/opl4/oki.asm ok_play)
SFXR_END:  equ pcm_s+40
snd_spn:   equ SFXR_END        ; the thugs come so far, to ten (obj_spawn's FUN_5F7A: $FFB552's voice)
ed_vc:     equ SFXR_END+1      ; ED-209's ticks since its fight began ($FFB554: its voice every 16)
; a mover's job inside the V9938's page build (F5's b3b, docs/F5_DESIGN.md 6.5): F310h-F327h, outside the
; same-logic traces (GNR to ed_vc: the VDP's queue, not logic)
bp_req:    equ SFXR_END+2      ; 1: the job asked between two of the build's bands: msx/vdp.asm vdp_busy parks
                               ;   the build at its band's end (cleared by the job's first command)
bp_in:     equ SFXR_END+3      ; 1: the job runs inside the build: feed_step and pump feed it, the build waits
bp_pk:     equ SFXR_END+4      ; 1: the build's bands parked, their state in bp_sv
bp_sv:     equ SFXR_END+5      ; 19 bytes: last_cmd .. cmd_bh as the build's last band left them
vm_tj:     equ SFXR_END+24     ; vbl_count at the mover's last job's end (its picture's age: msx/bikevdp.asm
                               ;   VM_DUE)
vm_rq:     equ SFXR_END+25     ; (F5's b4) vbl_count + 1 when the mover's due job met a row job pending: the
                               ;   next row job waits for it some VBLs (msx/vscroll_far.asm vr_want); 0 none
; weapon 2's shot (F5's b4c, msx/solids.asm sd_w2draw), in the stack's old room (F328h-F37Fh, free since the
; stack moved: msx/equ.inc STK_TOP); not logic: outside the same-logic traces
w2_on:     equ SFXR_END+26     ; F328h: 1 from a shot of weapon 2 (sd_w2new) to the picture that finds none
w2_set:    equ SFXR_END+27     ; 2: each sprite set's patterns 55-56: weapon 2's kind + 1 they hold (0: the
                               ;   grenade's frames 1-2 of the set-up, never shown)
w2_col:    equ SFXR_END+29     ; 32: its two sprites' colour rows this picture (msx/bullets.asm sh_colours:
                               ;   the shot rows of kinds 80h and 90h)
w2_k:      equ w2_col+32       ; the shot's kind (msx/solids.asm x_sd_w2d's temporaries),
w2_rec:    equ w2_k+1          ;   word: its record in w2_tab,
w2_px:     equ w2_rec+2        ;   word: its x on the sprite plane
W2_END:    equ w2_px+2
; item D (cf2d, docs/CHARACTERS_FIRST.md): the shots and bullets the VDP draws (msx/pvdp.asm), F350h-F37Fh after
; weapon 2's; not logic: outside the same-logic traces; in the dumps' .ramf (F200h-F37Fh)
pv_due:    equ W2_END          ; bit 7: D on in this map (x_pv_init); bit 0: the picture's job due (feed_step);
                               ;   PV_FLAGS, this picture's (x_pv_pic): bit 1 the last picture's job never ran
                               ;   (its projectiles stood a picture), bit 2 a switch-in not drawn (checkframe
                               ;   fails a dump with either); cf2e: bit 3 D's own commands under way (none
                               ;   recorded), bit 4 another object's command recorded (it met D's boxes' lines:
                               ;   x_pv_fix repairs them once it is done); b6v: bit 5 the van's last step's
                               ;   own repair (msx/van.asm vf3: its rectangle, page to itself, a write)
PV_FLAGS:  equ 6
pv_sh:     equ W2_END+1        ; bit k: his shot k drawn by the VDP for the rest of its life
pv_eb:     equ W2_END+2        ; bit k: bullet k likewise
pv_slot:   equ W2_END+3        ; PV_N x 4: each projectile's last place (his shots 0-2, the bullets 3-8): its
                               ;   picture's map x (word, bit 15 set: drawn by the VDP there), its box's first
                               ;   page line, its kind (bits 0-3) and its box's lines - 1 (bits 4-7); or its
                               ;   sprite's place in the picture shown: its plane x, 0 (1: EC, x 32 more), its
                               ;   first row's line, its kind (pv_sb's plane); FFh in the fourth byte: none
PV_N:      equ NSHOTS+EB_NV
pv_sb:     equ pv_slot+4*PV_N  ; word: the sprite plane's left edge (spr_base) of the places kept
pv_ly0:    equ pv_sb+2         ; (cf2e) the page lines of the boxes drawn: the first, then the end (0: none;
pv_ly1:    equ pv_sb+3         ;   msx/pvdp.asm pv_span: vdp_cmd_go's filter)
pv_dy0:    equ pv_sb+4         ; word: the first band's DY of a command recorded for x_pv_fix (pv_due bit 4)
pv_w2k:    equ pv_sb+6         ; (b4f) the aim (0-4) of weapon 2's pictures D draws (kinds 15, 14: msx/pvw2.inc),
                               ;   from the last job's start; FFh: no picture of weapon 2's in this map's VRAM
                               ;   (msx/solids.asm x_sd_w2pv), its sprites left out as before
PV_END:    equ pv_sb+7
DF_ANY:    equ PV_END          ; (b4h) the flying drum's picture on the pages or its job under way (msx/drumvdp.asm)
rf_ld:     equ DF_ANY+1        ; (F7d) bit k: sprite set k's patterns 55-57 hold the dropped rifle's (msx/far10.asm
                               ;   rf_load; 0 at each map's start, msx/sprinit_far.asm, with the marker's patterns)
; maps 2-7's solids (F5's b4b, msx/solids.asm). No new name lies over bytes the same-logic check compares
; (tools/gate/trram.py names bytes by labels: map 1's words lie in MAPRAM): their state is addressed from
; H_BLK and PAL_RAM by offsets (SDO_*, SDR_*); their count is the byte after cr_jk, cr_jk+1 (E9FFh: 0 none,
; written at every map's start; masked with cr_jk), gnd_probe's x the two after lf_k, lf_k+1 (E8FDh: masked
; with lf_k); the rest lives in the overlay (msx/equ.inc mw_row, sd_bank, sd_cell, sd_nc, gp_y).
SD_MAX:    equ 16              ; objects a map at most (tools/mkrom.py SD_MAX; F7t2a2: 14 until map 4's presses)
SD_CAP:    equ SD_MAX+1        ; (F7t2a3) the slots: the map's, then one kept for the rifle sniper's drop (msx/far10.asm
                               ;   x_drop10: one sniper a map; map 4 fills its 16), never in a row's mask (no ground box)
SDO_ST:    equ 41              ; H_BLK + SDO_ST (C1A1h, in the dumps' .ramc; right after SL_LEN): SD_CAP bytes, each object's state
                               ;   (0 none; a crate, a drum, a pickup 1; a bar its frame 1-6),
SDO_SH:    equ SDO_ST+SD_CAP   ;   the state its cells show on the pages (the checks draw it),
SDO_MK:    equ SDO_SH+SD_CAP   ;   its ITEM marker (msx/m1far.asm mk_st's bits),
SDO_PT:    equ SDO_MK+SD_CAP   ;   SD_CAP words: a pickup's ticks (0 not started; 8000h on: blinking)
SDR_RIX:   equ 0C700h-PAL_RAM  ; PAL_RAM + SDR_RIX (C700h, F7t2a2: C960h until SD_MAX 16): each map row's first cell in the
                               ;   blob (FFh none), 96 bytes; C700h-C8FFh holds nothing else in maps 2-7 (no label, no reference),
SDR_OBJ:   equ 96              ;   PAL_RAM + SDR_OBJ (C960h): the objects (SO_LEN bytes each: the blob's SO_ROM, then their own state),
SDR_MSK:   equ SDR_OBJ+SD_CAP*16 ;   each map row's objects whose ground box meets it (a word: bit k)
SO_TYPE:   equ 0               ; an object: its type,
SO_KIND:   equ 1               ;   kind (0 a crate or a drum, 1 a pickup, 2 a bar, 3 the animated scenery: F7t1),
SO_NEXT:   equ 2               ;   what it becomes (a crate's pickup, FFh none; a bar: its last frame),
SO_GW:     equ 3               ;   its ground box's half width and height (a bar's by its frame),
SO_GH:     equ 4
SO_X:      equ 5               ;   x, y (words),
SO_Y:      equ 7
SO_PTS:    equ 9               ;   its points (a BCD word),
SO_ROM:    equ 11              ;   (the blob's part)
SO_MP:     equ 11              ;   the state its cells take in the map's words (msx/ramx.asm sd_hook),
SO_T:      equ 12              ;   a bar's ticks since it dropped (kind 3: its ticks to its next frame),
SO_HP:     equ 13              ;   a bar's energy,
SO_HIT:    equ 14              ;   1: this punch has hit it,
SO_HID:    equ 15              ;   a bar killed: its ticks hidden (its ground stays)
SO_LEN:    equ 16
; (b4h) the flying drum, SO-05 (msx/solids.asm df_start, df_fly, df_want; msx/drumvdp.asm), by offsets as the
; solids' state: its logic at PAL_RAM + SDR_DF (not dumped), its picture drawn and its job's union at H_BLK + SDO_DF
; (the dumps' .ramc: tools/checkframe.py draws it); DF_ANY (after item D's bytes, F37Eh): its picture on the pages
; or its job under way (0 in map 1: df_meet's test, the fixed code's)
SDR_DF:    equ SDR_MSK+192     ; PAL_RAM + SDR_DF (CB30h, F7t2a3):
DFL_ON:    equ 0               ;   1: it flies ($E or $F), else 0,
DFL_X:     equ 1               ;   its world x and y (words),
DFL_Y:     equ 3
DFL_F:     equ 5               ;   0: $E (flying right), 1: $F (left, each 16-px column drawn mirrored),
DFL_PIC:   equ 6               ;   the facing its VRAM picture holds (FFh: none),
DFL_HOLD:  equ 7               ;   1: its tile slots held,
DFL_OBJ:   equ 8               ;   the solid it was (its cells cleared before its first picture),
DFL_NX:    equ 9               ;   the box wanted (df_want): its map x (word), first page line, width (0: not
DFL_NY:    equ 11              ;   shown), its first column in the 32-px picture
DFL_NW:    equ 12
DFL_NS:    equ 13
DFL_JX:    equ 14              ;   the job's box (msx/drumvdp.asm df_tick: the box wanted at its start, none
DFL_JY:    equ 16              ;   where another VDP object's picture lies), as the box wanted, and its facing
DFL_JW:    equ 17
DFL_JS:    equ 18
DFL_JF:    equ 19
DFL_LEN:   equ 20
SDO_DF:    equ SDO_PT+2*SD_CAP ; H_BLK + SDO_DF (C1F6h, its last byte C1FFh): the box drawn: map x (word, FFFFh none), first page line,
                               ;   width, its first column in the picture (bit 7: $F's); the job's union: map x
                               ;   (word, even), first page line, width, lines
DF_H:      equ 47              ; its lines (tools/msxdrum.py DF_ROWS: msx/drumvdp.asm checks it)
; (b5) map 2's scenery pieces in front of the sprites (msx/pieces.asm, SC-01/02), after the drum's logic at PAL_RAM +
; SDR_PC (CB44h, F7t2a3; maps 2-7 only: map 1's words lie there, and x_pc_mask returns at once in a map without pieces)
SDR_PC:    equ SDR_DF+DFL_LEN
PCK_R:     equ 0               ;   RoboCop's keys, a set 4 bytes: the composition its patterns hold (FFh: none),
                               ;   the first row's x + spr_base (word) and page line (FFFFh, FFh: no row)
PCK_E:     equ 8               ;   the draw blocks' keys, a block 12 bytes, a set 6: the picture (word, FFFFh: none),
PCK_LEN:   equ 32              ;   its cuts, x (word), page line
PC_MS:     equ 32              ;   (b5b) each owner's masked slots in each set (RoboCop, the street block, the block
                               ;   up high: 8 bytes each, a set 4): their lines (bits 0-3 the first, 4-7 the last)
                               ;   and the slots (3 bytes: bit s of byte s / 8, s from the owner's first slot),
PC_SET:    equ 56              ;   the set being written,
        if M6_ON
PCQ:       equ MAPRAM+64       ; (F12c31) C040h-C078h: the keys, PC_MS and PC_SET (PCQ + 0-56) on maps 2 and 5, the rest
                                ;   (PC_NV on) at PCR + 57-139 (CB7Dh-CBCFh). On map 5 PCR + 18-56 had lain on the dome robots'
                                ;   list (msx/rbjob.inc DL, CB56h-CB7Ch), which dl_build clears every tick and x_pc_init filled
                                ;   at the map's set-up. MAPRAM+64-127 is free on maps 2 and 5 (their row tables: 64 and 32
                                ;   bytes; map 5's fighters from FF_RAM, MAPRAM+128); x_pc_init writes PCQ only on those maps
        if PCQ+PC_SET+1 > MAPRAM+128
        error "msx/ram.inc PCQ: the pieces' keys and masks reach map 5's fighters (FF_RAM)"
        endif
        else
PCQ:       equ PAL_RAM+SDR_PC  ; (M6_ON 0: map 5's list DL is RB_SAV, MAPRAM+32, and the old layout stays: PCR + 0-56)
        endif
PC_NV:     equ 57              ;   the pieces in the view (PC_VIEW),
PC_BLOB:   equ 58              ;   word: the blob,
PC_FIRST:  equ 60              ;   the view's scan: its first piece (every one before it left of the plane),
PC_VREF:   equ 61              ;   the band's reference line (the view's first page line - 32), word: the
PC_XB0:    equ 62              ;   first x of the band near the pieces (on the plane; the end at PC_XB1),
PC_C0:     equ 64              ;   words: the view's camera (spr_base, its first line - 16: PC_VIEW holds it),
PC_C3:     equ 66
PC_ROW:    equ 68              ;   the owner: word: its first row in sat_buf (a page), word: its first row's source entry
PC_SRC:    equ 70              ;   (bank, offset (word), EC bit 7; 4 bytes a row), its rows, its pool (0
PC_N:      equ 72              ;   RoboCop's, 1 the enemies', bit 7 mirrored), its first slot, word: its masked
PC_POOL:   equ 73              ;   slots in the set (PC_MS),
PC_BASE:   equ 74
PC_MSP:    equ 75
PC_NB:     equ 77              ;   the slots masked now (3 bytes) and their lines (the first, the last + 1),
PC_NL0:    equ 80
PC_NL1:    equ 81
PC_BUFP:   equ 82              ;   word: the row's 32-byte buffer (on the stack, x_pc_mask),
PC_RP:     equ 84              ;   a row: word: it, the near pieces (bit i: PC_VIEW's i), the one it meets (FFh
PC_NEAR:   equ 86              ;   none, 80h more than one), word: its x on the plane, its first line, the lines
PC_MC:     equ 87              ;   met (the first, the last + 1), the lines written (the same),
PC_RX:     equ 88
PC_RT:     equ 90
PC_RA:     equ 91
PC_RB:     equ 92
PC_W0:     equ 93
PC_W1:     equ 94
PC_R0:     equ 95              ;   a piece met: the row's first line met, the piece's (from its first in the
PC_M0:     equ 96              ;   view), the lines, dx (word; then the row's VRAM address, PC_VA),
PC_RN:     equ 97
PC_DX:     equ 98
PC_VA:     equ PC_DX
PC_NB0:    equ 100             ;   the near pieces' band (its first line - 15, its end),
PC_NB1:    equ 101
PC_VIEW:   equ 102             ;   PC_VMAX pieces in the view, 7 bytes each (msx/pieces.asm PV_*),
PC_VMAX:   equ 5               ;   (tools/mkrom.py checks that no view holds more)
PC_XB1:    equ PC_VIEW+7*PC_VMAX ; (word)
PC_DROP:   equ PC_XB1+2        ;   (F8a6) pq_own: a slot dropped (its index + 1; 0 none)
PC_LEN:    equ PC_DROP+1
PC_T0:     equ PC_RP           ; (pq_view's limits, words, over a row's bytes)
PC_T1:     equ PC_RP+2
PC_T2:     equ PC_RP+4
PC_T3:     equ PC_RP+6
PC_T4:     equ PC_RP+8
; (b6v) the page-flip sync's list (msx/pvdp.asm x_vf_hcopy; each scene's vf_sync: msx/van.asm, crane.asm, boss4.asm,
; boss5.asm). RD5b: moved here from the tile cache's RAM (tc_slot + 273-305), where map 5's tile table (331 tiles) reached
; it (RD5a: the fight's strip). Now in maps 2-7's overlay after the pieces' block, CBD0h-CBF0h before BITREV: no tile
; table reaches it (tc_slot is D100h-D2FFh). Map 1 never writes it: only those scenes set vf_job and vf_on.
vf_dn:     equ PAL_RAM+SDR_PC+PC_LEN ; the rectangles in VF_DL (VF_DN at most: the last one grows to hold more)
VF_DL:     equ vf_dn+1          ; VF_DN rectangles of the hidden page (page x, width, first line, lines) to copy
VF_DN:     equ 8                ;   from the page shown before the van's flip (vf_hcopy, msx/van.asm vf3)
        if (H_BLK+SDO_DF+10 > MAPRAM+512) | (VF_DL+4*VF_DN > BITREV) | (H_BLK < LVD+22) | (SDO_ST < SL_LEN) | (PAL_RAM+SDR_RIX+96 > PAL_RAM)
        error "msx/ram.inc: the solids' state past C1FFh, or their tables past BITREV"
        endif
        if M7_ON                ; (F12c14) the list is live on maps 2-5 and 7 (each job's vf_job: tools/ramlint.py OWN_NAME)
        if (CG2+14 > CG3) | (CG3+14 > CG4) | (CG4+14 > vf_dn)
        error "msx/ram.inc: maps 6-7's cage blocks CG2-CG3 over each other or under the page-flip sync's list (vf_dn, VF_DL)"
        endif
        endif
; (F13b) BEST PLAYERS, kept from power-on (msx/far15.asm): in the BIOS's KBUF (F41Fh-F55Ch, BASIC's crunch buffer; no
; BASIC runs once the cartridge has started, and no BIOS routine the game calls uses it), above restart's clear
; (C000h-F37Fh). msx/far15.asm bt_valid checks its signature and sum at each use: random power-on RAM, or a BIOS that
; wrote it, gives the ROM's defaults.
BT_RAM:    equ 0F41Fh
hs_tab:    equ BT_RAM          ; the arcade's $FF8ED8: 10 records of 16 bytes, rank 1 first: name 8, score 4 (BCD, highest
                               ; first), RD a word (the map, $FFB218; 8: "AL"), the play time's minutes and seconds (BCD)
hs_sig:    equ BT_RAM+160      ; BT_SIG (a word) when valid, then the 160 bytes' sum (a word)
hs_sum:    equ BT_RAM+162
hs_on:     equ BT_RAM+164      ; 1: the play time runs (msx/sound.asm bt_vbl, at every VBL)
hs_acc:    equ BT_RAM+165      ; the arcade's frame's fraction x 65536 (a word; F13c: 8.8 till then)
hs_sec:    equ BT_RAM+167      ; the play time ($FFB21C, $FFB21B): seconds, minutes, BCD (hs_sec first: one word)
hs_min:    equ BT_RAM+168
hs_rank:   equ BT_RAM+169      ; the new record's rank (0-9), for the entry after restart
hs_rd:     equ BT_RAM+170      ; its RD
hs_fr:     equ BT_RAM+171      ; (F13c) the arcade's frames into the second (0-57)
BT_END:    equ BT_RAM+172
TB_KIND:   equ BT_END          ; (TRB1) the Z80's turbo, above restart's clear (C000h-F37Fh): 0 not looked for yet (msx/
                               ;   turbor.asm cpu_detect, power-on), 80h none (or N held at power-on, or the R800), 81h a
                               ;   Panasonic's (switched I/O ID 8), 82h an OCM-PLD's (ID 212, then its ID 8): msx/cold_far.asm
; (HF1) the pieces' frame (msx/pieces.asm x_pc_mask, PF_LEN 115 bytes: PC_BUFP), KBUF's last 115 bytes: F8a2's frame of
; 115 bytes on the stack broke the 32 bytes' rule under STK_DEEP (b5c's 303 + 58 = 361). x_pc_mask runs once a picture
; from main's, never from an interrupt, and writes the frame before it reads it; maps 2-7's overlay (CBD0h-CBFFh before
; BITREV) holds 48 bytes only (since RD5b the sync's list's 33). KBUF (BASIC's crunch buffer) is used by no BIOS routine the game calls (F13b above)
PC_FRM:    equ 0F55Dh-115
        if BT_END > PC_FRM
        error "msx/ram.inc: BEST PLAYERS past KBUF (PC_FRM)"
        endif
        if M6_ON
; (SPD2 F1) the fighters' change list (msx/fighters.inc ffj_walk: the cells' job walks only the records it names). In
; the BIOS's BUF before FF_MP7 and in KBUF between BEST PLAYERS and PC_FRM, as FF_MP7 and PC_FRM (no BASIC runs once
; the cartridge has started; no BIOS routine the game calls uses them); above restart's clear: x_ff_init zeroes FF_CN,
; a spawn writes its slot's FF_SCI before any mark can name its record.
FF_CN:     equ 0F55Eh          ; the records listed: those whose FF_MP differs from FF_SH (ff_pic's marks),
FF_CL:     equ FF_CN+1         ;   FF_SLOTS bytes: their indices, in the records' order (a live record once at most),
FF_CP:     equ FF_CL+FF_SLOTS  ;   ffj_walk's place in the list
FF_SCI:    equ BT_END+1        ; FF_SLOTS bytes: each slot's record's first cell in ff_ctab (msx/fighters.inc ff_sci)
        if (FF_CP >= 0F580h) | ((FF_CP-FF_CN)/256) | ((FF_CP)/256-FF_CN/256) | (FF_SCI+FF_SLOTS > PC_FRM) | ((FF_SCI+FF_SLOTS-1)/256-FF_SCI/256) | ((FF_ST+FF_MAX-1)/256-FF_ST/256)
        error "msx/ram.inc: the fighters' change list past BUF's FF_MP7 or KBUF's PC_FRM, or FF_CL, FF_SCI or FF_ST across a page"
        endif
        endif
; (PW1) the OPL4's start-up (msx/opl4/pwdet.asm, FAR16): KBUF's last bytes before PC_FRM, above restart's clear (C000h-
; F37Fh) and outside snd_init's (SNDR, SFXR); zeroed once a power-on or a reset (msx/cold_far.asm x_tb_detect at the first
; restart, TB_KIND 0), so that the first opl_init after it is the boot's
PW_RAM:    equ PC_FRM-5
pw_boot:   equ PW_RAM          ; the boot's attempts (0: no opl_init since the power-on or the reset)
pw_bk:     equ PW_RAM+1        ; (test builds) the black box: bits 2-0 the boot's first failure (0 none, 1 C4h FFh, 2 BUSY and
                               ;   LD past oi_rdy's deadline, 3 a wrong ID, 4 the proof), 3 the boot ended without its proof
                               ;   passed, 4 an OPL4 found only at a later snd_init, 5 a load's signature read back wrong,
                               ;   6 the chip seen working later (the watch, or a later snd_init's proof), 7 the boot's
                               ;   outcome an OPL4 (msx/v9k/v9hud.asm hud_pw: the HUD's code)
pw_sec:    equ PW_RAM+2        ; (test builds) the watch's runs (about 1 s each) till bit 6, to 255
pw_wt:     equ PW_RAM+3        ; the watch: VBLs to its next run (0: off)
pw_rd:     equ PW_RAM+4        ; 1 during the watch's redo (msx/opl4/player.asm oi_set: no 12 ms wait)
PW_LEN:    equ 5
        if (PW_RAM <= BT_END) | (PW_RAM+PW_LEN > PC_FRM)
        error "msx/ram.inc: PW_RAM not between TB_KIND and PC_FRM"
        endif
        if M6_ON
        if FF_SCI+FF_SLOTS > PW_RAM
        error "msx/ram.inc: the fighters' FF_SCI over PW_RAM"
        endif
        endif

; The stack (msx/equ.inc STK_TOP, F5's b4c): from restart on under the interrupt routine, CE52h-CFCEh. Up to
; b4c it began at F380h, over these variables: its deepest calls (the HB-F1XDJ's BIOS interrupt routine in
; a set-up's IM 1, under col_now's tile loads: 92 bytes) wrote F324h-F327h, the hold's last four bytes.
; STK_DEEP: the deepest it has gone, every gate scene of maps 1, 2, 3 and 5 on the Expert, the HB-F1XDJ,
; the FS-A1GT (R800 and Z80), the C-BIOS MSX2 and MSX2+ (a condition on SP over every instruction from
; restart on, the IM 1 phases with each BIOS's own interrupt routine and the play with ours: build/archive/
; m2/f5/b4c.md). 32 bytes at least must lie between it and PCM_ISR's routine under the stack.
; cf2d (item D, msx/pvdp.asm: its job's frame of 117 bytes on the stack): 177-201 bytes in map 1's play (the
; same-logic replays on the Expert, the HB-F1XDJ, the C-BIOS MSX2 and the FS-A1GT, CE52h-CFCEh painted at the
; first picture: the lowest byte written CF06h; build/archive/m2/cf/cf2d.md). cf2e (its frame 130 bytes,
; x_pv_fix's 39 under another object's vdp_cmd_go): 194-212 bytes on the same replays of map 1 on the six
; machines (the FS-A1GT's Z80 too), the lowest byte written CEFBh (build/archive/m2/cf/cf2e.md)
; cf2g (D on every map, its frame 160 bytes; IX and IY kept around x_pv_fix and x_pv_run): 226-254 bytes on
; map 1's walks and the same-logic replays of maps 1, 2, 3 and 5 (build/archive/m2/cf/cf2g.md)
; cf2h (each item's union kept in it: the frame 215 bytes): 279-303 bytes on the same-logic replays of maps 1, 2,
; 3 and 5 on the Expert, the HB-F1XDJ and the C-BIOS MSX2, painted at the first picture (build/archive/m2/cf/cf2h.md)
; cf4c (the split's planner and passes in FAR, the colour writers' RAM hooks): 279-301 bytes on the same-logic
; replays of maps 1, 2, 3 and 5 on the Expert and the HB-F1XDJ, painted at the first tick (build/archive/m2/cf/cf4b.md)
; b5c (map 2's pieces' pass, its frame 57 bytes, msx/pieces.asm): 279-303 bytes on map 2's m2k walk (the Expert, the
; HB-F1XDJ, the FS-A1GT, the C-BIOS MSX2) and the walk to the bikes and the boss point (the Expert, the HB-F1XDJ),
; painted after the round's start; 303 on the Expert by a condition on SP over every instruction too: at the deepest
; the stack holds the pass's returns (pq_blk, tpa_blk2) and two frames of the line interrupt's routine (PCM_ISR) with
; the music driver between them (build/archive/m2/f5/b5c.md)
; b6b (map 2's boss: the van's tick and job through bb_call, FAR8): 309 bytes on the Expert, 301 on the HB-F1XDJ, the
; bw scene from the boss point to the clear's 250th tick, painted at T (build/archive/m2/f5/b6b.md); 72 bytes still lie
; between the deepest (CE9Ah) and PCM_ISR's routine's end (CE52h)
; F7h2 (map 4's boss set's death explosions through RAM2's ex_spawn): 311 bytes on the Expert (281-293 on the FS-A1GT,
; the HB-F1XDJ, the C-BIOS MSX2+), the seed-52 win runs from the boss point to map 3, painted at map 4's first tick and
; read before the restart's clear (build/archive/m2/f7/f7h2.md); 70 bytes still lie between the deepest (CE98h) and
; PCM_ISR's routine's end (CE52h)
; F7h5 (F7j's map 4 queue rules: the records waiting beyond the queue dropped at the boss point, msx/far10.asm qt_boss):
; 303 bytes on the Expert, 281 on the FS-A1GT, 275 on the HB-F1XDJ, 279 on the C-BIOS MSX2+, the seed-52 win runs
; (CHEAT=1) from map 4's first tick to map 3, painted at map 4's first tick and read before the restart's clear, no
; write under CE98h before it (build/archive/m2/f7/f7h5.md). Main's d7a5b59 went to 381 and hung (the FS-A1GT, tick
; 2082): not a deeper call chain, but FFh written into ISR8_AT's routine, whose RST 38h nested every interrupt
; HF1 (F8a2's 115-byte frame of the pieces' pass had stayed on the stack: b5c's path then about 361 bytes, under the
; 32 bytes' rule; the frame now at PC_FRM, KBUF): 279 bytes on the HB-F1XDJ, 283 on the Expert (lowest byte written
; CEB8h, CEB4h), map 2's walk right with attacks from round 2 and map 3's up-right walk from round 5, 60 s each, painted
; at play + 1 s, the pass seen running (PC_BUFP F4EAh); F7h2's 311 (map 4) stays the deepest measured
; (build/archive/m2/hf/hf1.md)
STK_DEEP:  equ 311
        if (rf_ld+1 > 0F380h) | (cmd_bh-last_cmd-18) | (STK_TOP-STK_DEEP-32 < PCM_ISR+PCM_ISR_MAX) | ((w2_col&255)+32 > 256)
        error "msx/ram.inc: the variables past F37Fh (PV_END), last_cmd .. cmd_bh not 19 bytes, under 32 bytes between the stack's deepest (STK_TOP - STK_DEEP) and PCM_ISR's routine, or w2_col across a page"
        endif
BM_ON:     equ ED_PH+2         ; (bm_on: 0 in ED-209's phases, its count's high byte)
BM_Q0:     equ ED_PH+11        ; the crates' explosion's requests (msx/boom.asm; they share ED-209's
BM_Q1:     equ ED_PH+14        ; bytes before it comes): x word (0: none), then y's low byte

; the field slots and the objects' state the checks read (E900h-E9FFh, in the dumps)
fo_blk:    equ VARS+2304       ; E900h: 5 x SL_LEN: the field slots' logic (en_on's layout)
fo_mx:     equ fo_blk+5*SL_LEN ; 5 words: each object's rectangle's map x
fo_py:     equ fo_mx+10        ; 5: its page line
fo_pic:    equ fo_py+5         ; 5: the picture drawn (0 none; frame | facing << 3 | silhouette << 4)
fo_dy:     equ fo_pic+5        ; 5: its dy
fo_cap:    equ fo_dy+5         ; 5: its strips captured (bit k)
fo_wpic:   equ fo_cap+5        ; 5: the picture wanted
fo_wdy:    equ fo_wpic+5       ; 5: its dy
fo_busy:   equ fo_wdy+5        ; the object + 1 while its job runs (0: none)
fo_dirty:  equ fo_busy+1       ; bit k: object k to be drawn
fo_st:     equ fo_dirty+1      ; the job's step (fo_feed: 1-3 off the screen, 4-5 the copies)
fo_si:     equ fo_st+1         ; the step's strip
fo_lim:    equ fo_si+1         ; the gunmen up high at once (FO_N; a test build's keys 6-8)
cr_sh:     equ fo_lim+1        ; 4: each stack of crates' state on the pages (crates.asm; the checks draw it)
cr_jk:     equ cr_sh+4         ; the stack whose cells are being redrawn + 1 (0: none)
        if (cr_jk-VARS-09FEh) | (lf_k+3 > fo_blk)
        error "msx/ram.inc: cr_jk+1 or lf_k+1 to lf_k+2 not free for the solids"
        endif
        if (fx_cmd < tag_buf) | (fx_addr < fx_cmd+15) | (fx_addr+3 > tag_buf+32) | (tag_buf+32 > isr_own) | ((fx_addr+3 > fo_blk) & (fx_cmd < cr_jk+1)) | (cr_jk > VARS+09FFh)
        error "msx/ram.inc: fx_cmd and fx_addr not in tag_buf's 32 bytes, or over the field objects' state (fo_blk .. cr_jk), or that state past E9FFh"
        endif
; (FIX49) map 1's object slot mirror and ED-209's job's gunmen (msx/omirror.asm), in bytes free on every map (tools/
; ramlint.py --free N:27, N 1-7); written on map 1 only
OM_RAM:    equ 0CE52h
om_vs:     equ OM_RAM          ; 7: each logic slot's virtual object slot (the arcade's lowest free of 30 at its spawn)
om_ved:    equ OM_RAM+7        ; ED-209's (FFh: none)
om_redo:   equ OM_RAM+8        ; 1: a gunman's copy cut at ED-209's box: its picture to be drawn again
om_cut2:   equ OM_RAM+9        ; 1: the strip's second part next (its columns outside ED-209's box)
om_st:     equ OM_RAM+10       ; the job's step's gunmen done (bit k)
om_j:      equ OM_RAM+11       ; the step's gunman
om_cb:     equ OM_RAM+12       ; 15: the step's command
HIDE_Y:    equ VIEW_Y+216      ; (maps 1 and 5's hide_y) a sprite wholly off the screen: display line y + 1 - R#23 = 217, under
                               ; the 212 lines (and 216 after the y 216 rule's move, still under them)
; (BM1b) the dome robots' bombs' own slots (msx/far27.asm; RBV 1, map 5 only), DBM_N of DBM_LEN bytes (eb_tab's layout
; +0-+11: msx/far27.asm's header), listed in FAR27's dbm_sl. BM1 had them in eb_tab, whose 6 slots the troopers' shots
; share: 8 of 26 openings fired no bomb. The arcade's map 5 has up to 4 bombs at once (its 30 projectile slots never ran
; out in walk1), so 4 slots never drop one there. Map 5's free places (no label in them; the clears and dbm_upd act on
; map 5 only, and a slot lives only while its +0 is DBM_T, so another map's bytes there are never taken for a bomb):
; - DBM_S0, DBM_S1: E4E0h-E4FFh, after eb_tab's EB_N slots, before bcnt;
; - DBM_S2: D270h-D27Bh, the tile cache's slots of tiles 368-379 (map 5 has 331), from RF_A_END (msx/rbfight.inc:
;   tc_slot + 368) to B5J (msx/boss5.asm: tc_slot + 384);
; - DBM_S3: CBF2h-CBFDh, after the flip list (VF_DL, CBD1h-CBF0h), before BITREV.
; Maps 6-7 (up to 8 robots) take their slots with their robots' RAM (still to be found): DBM_N is per map.
DBM_N:     equ 4
DBM_LEN:   equ 12
DBM_S0:    equ eb_tab+EB_N*EB_LEN
DBM_S1:    equ DBM_S0+16
        if M6_ON
DBM_S2:    equ FF_QEND         ; (M6b4b) out of the tile cache's slots: map 6's 421 tiles take tc_slot + 368-379
        else
DBM_S2:    equ tc_slot+368
        endif
DBM_S3:    equ VF_DL+4*VF_DN+1
; (BM3) each bomb's ball as sprites (msx/bud_far.asm bb_place, RBV 1, map 5): DBM_SP + k its flags (eb_tab +13's bits: 0
; on the sprite plane, 1 left out, 2 tier 2; 3 the flight's pose, 7 EC), DBM_SY + k its sprite's y: the +12-+15 of
; DBM_S0 and DBM_S1, which their DBM_LEN bytes leave free
DBM_SP:    equ DBM_S0+12
DBM_SY:    equ DBM_S1+12
BB_V:      equ DBM_S3+DBM_LEN  ; (FIX39) map 7: 2 bytes, a set each: 1 while its sprite patterns BB_PAT-BB_PAT+3 are the
                               ;   ball's (msx/bud_far.asm bb_v7), CBFEh-CBFFh, before BITREV
        if (DBM_S1+DBM_LEN > bcnt+240*V9K) | (DBM_S2+DBM_LEN > tc_slot+384) | (DBM_S3+DBM_LEN+2 > BITREV)
        error "msx/ram.inc: the bombs' slots meet bcnt, B5J or BITREV"
        endif

; (K2a, docs/V9990_CROWDS.md) the crowd slots: street thugs $2B beyond the street slot, at once as the arcade's
; (obj_spawn: the first free object of 30), on maps 1-2 in RAM those maps leave free (tools/ramlint.py --free).
; Logic only: the old renderer draws none of them (K3's renderer will). Slot numbers XS_S on (7 is the hostage's
; slot H); their blocks have en_on's layout and come in and out of en_on as the other slots' do.
XS_S:      equ 8               ; the first crowd slot's number
XS_B1:     equ 0CC00h          ; map 1's first run: CC00h-CCF5h (BITREV's page: maps 2-7's, free on map 1), XS_NA slots
XS_NA:     equ 6
        if V9K                  ; (K3r) the V9990 edition (the turbo R only): map 1's second run, XS_N1 - XS_NA slots in
XS_N1:     equ 12              ;   page 0's RAM at XS_BB (0004h-00F9h): the renderer's mapper segment V9_SEG
XS_BB:     equ 4               ;   (msx/v9k/v9boot.asm) below its code (V9R_AT 0100h). Page 0 shows that RAM from
        else                   ;   game_init's end to the next restart (msx/game.asm): the logic, the renderer and the
XS_N1:     equ XS_NA           ;   V9990's interrupt all reach it at fixed addresses (docs/V9990_PLAN.md, K3r)
        endif
XS_N2:     equ 9               ; map 2's: C760h-C8D0h (maps 2-7's free C760h-C8E8h)
XS_B2:     equ 0C760h
        if V9K                  ; (m2h) map 2's crowd slots and hostage pairs without the MSX2 edition's caps
                                ; (docs/V9990_MAP2_PLAN.md T3 and its m2h section; docs/V9990_PLAN.md M2H):
                                ; - map 2's second run: XS_N2B slots at XS_BB (page 0's 0004h-00F9h, map 1's second
                                ;   run's room: maps 1 and 2 are never live at once) after its first run's XS_N2 at
                                ;   XS_B2; XS_N2T in all, slots XS_S to XS_S + XS_N2T - 1 (msx/ramx.asm x_xs_loop2);
                                ; - the slots H: H_BLK and H2_BLK, their bytes h_rec and h_rec2 (her record + 1 until
                                ;   her taker's first tick in the street slot, tk_new; then FFh while she runs: an H
                                ;   slot is live while its byte is FFh); h_on stays 0 on map 2 (msx/ramx.asm x_h_step);
                                ; - PS_X: a byte a crowd slot, FFh while one of the van's passengers (records 70-77)
                                ;   holds it (msx/van.asm vue_x waits for them before the clear);
                                ; - sprites_init zeroes XS_B2's run with PS_X, h_rec2 and tk_new (XS_Z2 bytes), and
                                ;   XS_BB's run (msx/sprinit_far.asm, xs_clrb)
XS_N2B:    equ XS_N1-XS_NA     ; 6
XS_N2T:    equ XS_N2+XS_N2B    ; 15
H2_BLK:    equ MAPRAM+079h     ; C079h-C0A1h (map 2's free MAPRAM bytes C079h-C0FBh, after PCQ): SL_LEN
PS_X:      equ XS_B2+XS_N2*SL_LEN ; C8D1h-C8DFh: XS_N2T bytes (maps 2-7's free C8D1h-C8E8h)
h_rec2:    equ PS_X+XS_N2T     ; C8E0h
tk_new:    equ h_rec2+1        ; C8E1h: 1 in a taker's first ticks (msx/far6.asm tk_first), read by x_h_step
XS_Z2:     equ XS_N2*SL_LEN+XS_N2T+2 ; the bytes sprites_init zeroes from XS_B2 on map 2
m3_tkf:    equ tk_new+1        ; C8E2h (m2h3, map 2's; jy2: not the clear's 0: the front's layer lies over C8E0h-C8E6h
                               ;   after it (msx/v9k/v9boot.asm v9b_fv), its byte here and the next are 0; maps 3-7:
                               ;   msx/far7.asm x_si_h2): 1 once map 2's first solids tick has left cr_tk as it was
                               ;   (msx/far6.asm m3_tk)
m3_fli:    equ tk_new+2        ; C8E3h: the solid shown in its hit flash (its index + 1, 0 none), for the renderer
m3_flt:    equ tk_new+3        ; C8E4h:   and the pictures left in it (the arcade's palette 15: a bar 2, a crate 1)
m3_pc:     equ tk_new+4        ; C8E5h: a crate broken this tick (its index + 1): gone at the next tick's start (b14)
m3_pp:     equ tk_new+5        ; C8E6h:   its pickup (index + 1), shown from then
xs_loop2:  equ RAMX_AT+6       ; msx/ramx.asm's entries in this edition (its jump table: j_xs_loop2 on)
xs_turn2:  equ RAMX_AT+9
tk_now:    equ RAMX_AT+12
sm2x:      equ RAMX_AT+15      ; (m2h2, b16) msx/shots.asm's maps 2-7 bounds through RAMX (msx/ramx.asm x_sm2x), map 2's in
sm_two6:   equ FAR_AT+36       ;   FAR6's spare entry (msx/equ.inc FAR_AT+36: msx/far6.asm x_sm_two)
        if (m3_pp+1 > 0C8E9h) | ((H2_BLK < PCQ+PC_SET+1) & (PCQ < H2_BLK+SL_LEN)) | (H2_BLK+SL_LEN > MAPRAM+0FCh) | (XS_N2B*SL_LEN > 246)
        error "msx/ram.inc: map 2's crowd RAM (m2h) out of its room"
        endif
; (jy5, 2026-12-18) map 4's own bytes, C040h-C0DFh: free there alone (tools/ramlint.py --free 4:8; map 2 keeps H2_BLK in
; them, maps 2 and 5 PCQ). Its crowd slots are map 2's, XS_B2 and XS_BB, and h_rec, H_BLK her slot; h_rec2 stays 0 (one
; pair). The map's set-up zeroes all of it (msx/far7.asm x_si_h2). What the renderer reads of it is in the form of
; build/archive/jy5/iface.md
EX4:       equ MAPRAM+64       ; C040h-C07Fh: the explosions $0E in places of their own, the first free one taken, EX4_N x
EX4_N:     equ 8               ;   EX4_L bytes:
EX4_L:     equ 8
                                ;   +0 the picture shown, 1-6; 0 the place is free; 80h to come (EX4_T ticks to its first),
EX4_T:     equ 1               ;   +1 its ticks left,
EX4_X:     equ 2               ;   +2 word, +4 word: the arcade's x and y (its anchor: drawn there, nothing added),
EX4_Y:     equ 4
EX4_V:     equ 6               ;   +6 two bytes left
AR_BLK:    equ EX4+EX4_N*EX4_L ; C080h-C0A8h: SL_LEN, the arresting man $29's own block (en_on's layout, +0 = 0: not there)
AR_BOX:    equ AR_BLK+SL_LEN   ; C0A9h: the end's talk as it stands: 1, its black box is up,
AR_LN:     equ AR_BOX+1        ; C0AAh:   its line (0 none, 1, 2),
AR_NC:     equ AR_BOX+2        ; C0ABh:   the characters of it written so far,
AR_CU:     equ AR_BOX+3        ; C0ACh:   1, the cursor after them
J4_HIT:    equ AR_BOX+4        ; C0ADh: 2 x NSHOTS: the marks of weapons 2 and 3 (sh_hit) for the crowd slots 8-15 and 16-22,
                                ;   in sh_hit while those slots run (msx/ramx.asm x_hit_sw): no two objects share one
AR_EN:     equ J4_HIT+2*NSHOTS ; his energy at the end's silence (msx/arrest9k.asm: no loss from then on)
J4_GX:     equ AR_EN+1         ; 3: a flying grenade's x before its move, fraction first (msx/v9k/v9gate4.asm j4i_gr), for the
                                ;   tick it lands (msx/m1far.asm gr_deck)
G4_X:      equ J4_GX+3          ; word: where the crowd gate puts an enemy that waited (msx/v9k/v9gate4.asm), FFFFh as recorded
G4_WAS:    equ G4_X+2           ; bit q: queue q's head waits (refused at its last decision)
G4_TL:     equ G4_X+3           ; 2: each queue's tail's place + 1 when those that never wait were last looked for in it
J4_END:    equ G4_TL+2
; (nf2, V9K) Map 3's own, round 5 on the V9990: its row table takes C000h-C05Fh (48 rows) and the slabs' working copy C060h-C088h
; (msx/far17.asm SB_SAV), so map 4's places from C040h on are not free there. Its crowd slots are map 2's and map 4's: XS_B2 and PS_X
; (C760h-C8DFh), XS_BB; CB44h-CBCFh (140 bytes) is free on maps 3 and 4. Zeroed at every set-up (msx/far7.asm sih5)
EX5:       equ MAPRAM+089h     ; C089h-C0C8h: the explosions $0E, EX4's form (EX4_N x EX4_L)
J5_HIT:    equ EX5+EX4_N*EX4_L ; C0C9h: 3 x NSHOTS, J4_HIT's and a third group (slots 24 and 25)
J5_GX:     equ J5_HIT+3*NSHOTS ; C0D2h: 3, J4_GX's
W5_N:      equ J5_GX+3         ; C0D5h: (nf5) the records that have come and wait to be made (msx/v9k/v9gate5.asm): how many,
W5_B:      equ W5_N+1          ; C0D6h:   the ticks in which one has waited (0-255, the checks')
W5_SD:     equ W5_B+1          ; C0D7h:   the solids' next in the arcade's list (msx/v9k/v9gate5.asm s5_sol),
W5_SG:     equ W5_SD+1         ; C0D8h:   the solid looked at in this tick: far out of the view it is gone
W5_OFF:    equ W5_SG+1         ; C0D9h:   not 0: the gate lets everybody in at once (0 in play: the checks against MAME set it)
J5_END:    equ W5_OFF+1        ; C0DAh (6 bytes more to ST3)
        if (EX5 < MAPRAM+060h+SL_LEN) | (J5_END > MAPRAM+0E0h)
        error "msx/ram.inc: map 3's own bytes meet the slabs' copy or ST3"
        endif
; (nf5) Map 3 plays the arcade's whole crowd: its records are made by its own spawner in the first free place (the slot 1, then the
; crowd slots 8-25; the slot 0 is the taker's alone), in the arcade's order; those that find none wait in W5_L. No queue of the
; fixed code's is used there (sp_q stays 0). Most alive at once in the arcade 17, 19 with the dying: 19 places
XS_N5:     equ 3               ; its third run of crowd slots (after XS_B2's 9 and XS_BB's 6): slots 23-25,
XS_B5:     equ 0CB44h          ;   CB44h-CBBEh (free on maps 3 and 4: tools/ramlint.py --free)
XS_N5T:    equ XS_N2T+XS_N5    ; 18
W5_L:      equ sp_qc           ; the records that wait, W5_M at most, in the arcade's order (the queues' cameras, unused there): bit 7
W5_M:      equ 24              ;   from the right of the view's middle; behind them, W5_M bytes: how often the gate has refused each
        if (XS_B5+XS_N5*SL_LEN > 0CBD0h) | (W5_L+2*W5_M > n_eb)
        error "msx/ram.inc: map 3's third run of crowd slots or its list out of its room"
        endif
        if J4_END > MAPRAM+0E0h
        error "msx/ram.inc: map 4's own bytes (jy5) reach ST3 (C0E0h)"
        endif
; (om4, 2026-12-22, V9K) Map 5's own, round 7 on the V9990: the arcade's whole crowd too, by the same spawner (msx/v9k/v9gate7.asm). Its
; fixed fighters have C760h-C840h and its robots C83Fh-C8E8h, where maps 2 to 4 have their first run of crowd slots: so its first and its
; third run, its explosions and its bytes stand in the tile cache's second table (tc_tile, tc_ref: D300h-D5FCh), which nobody reads or writes
; on this map (msx/v9k/v9map7.asm r4_tg: tc_get returns at once; the marks of two builds over four courses). Zeroed at every set-up
; (msx/v9k/v9gate7.asm). Most alive at once in the arcade 21, 23 with the dying (MAME, build/archive/om1): 1 + 9 + 6 + 6 places, and
; the robots' two
XS7_A:     equ tc_tile         ; its first run, XS_N2 slots (8-16): D300h-D470h; the second is XS_BB (17-22)
XS7_B:     equ XS7_A+XS_N2*SL_LEN ; its third (23-28): D471h-D566h
XS_N7:     equ 6
XS_N7T:    equ XS_N2T+XS_N7    ; 21
EX7:       equ XS7_B+XS_N7*SL_LEN+1 ; D568h-D5A7h: the explosions $0E, EX4's form (in one page: msx/ram2.asm x4_exs)
J7_HIT:    equ EX7+EX4_N*EX4_L ; D5A8h: 3 x NSHOTS, J5_HIT's
J7_GX:     equ J7_HIT+3*NSHOTS ; D5B1h: 3, J5_GX's
W7_N:      equ J7_GX+3         ; D5B4h-D5B8h: W5_N to W5_OFF's (its list is W5_L)
W7_B:      equ W7_N+1
W7_SD:     equ W7_N+2
W7_SG:     equ W7_N+3
W7_OFF:    equ W7_N+4
J7_MK:     equ W7_OFF+1        ; D5B9h: the number of the robot whose tick runs, for the marks of weapons 2 and 3 (msx/far23.asm, msx/far6.asm th_shbit)
J7_SAV:    equ J7_MK+1         ; D5BAh: SL_LEN: the working block while the robots' blocks run (msx/far23.asm RB_SAV): the MSX2 edition has it at
                                ;   C8C0h, over m3_tkf to m3_pp, which the crates of maps 3 to 5 read here (a broken crate came back)
J7_NB:     equ J7_SAV+SL_LEN   ; D5E3h: (om5) not 0 in a new shot's first tick (msx/v9k/v9gate5.asm J5_FM): the robots' bombs do not move (msx/far27.asm)
J7_SQ:     equ J7_NB+1         ; D5E4h: (om5) bits 0-1 the shots' turn of this tick: 0 they move (msx/v9k/v9gate5.asm J7_QS, eb_update's first)
J7_END:    equ J7_SQ+1         ; D5E5h
; (oc4, 2026-12-23, V9K) Map 6's, round 8 on the V9990: map 5's places, all of them (its fixed fighters stand where map 5's do, the two robots of
; its end before them: msx/boss6_eq.inc B6O, D2A8h-D2E7h), with the same spawner (msx/v9k/v9gate8.asm). Its dome robots are the crowd's, in its slots,
; not in msx/far23.asm's blocks: J7_MK and J7_SAV are free there, and so are the blocks, C83Fh-C890h, for five more places of their bombs (nine in
; all: the most that MAME showed at once). 10 people and robots alive at once at the most in the arcade (build/archive/oc1/arcade.md, d): 22 places
J8_FM:     equ J7_MK           ; D5B9h: 3 x NSHOTS: the marks of weapons 2 and 3 for the fixed fighters by their 24 slots, 8 a byte (J7_HIT's way:
                                ;   msx/fighters.inc ffh1, cleared by a new shot: msx/solids.asm w2n_on)
J8_W:      equ J8_FM+3*NSHOTS  ; D5C2h: J8_WN bytes of the crowd's gate (msx/v9k/v9gate8.inc)
J8_WN:     equ J7_NB-J8_W      ;   (33), the first of them
J8_NS:     equ J8_W            ;   how many of the arcade's 20 places for the enemies' shots are taken (msx/far27.asm dbm_ct6)
J8_NW:     equ J8_W+1          ;   how many of those who wait (W7_N) have their floor on the window (msx/v9k/v9gate8.inc)
J8_FP:     equ J8_W+2          ;   FF_SLOTS (24): each spike's and laser's ticks to its next touch (msx/far28.asm ff_sp6)
DBM_S4:    equ RBM_AT          ; C83Fh-C87Ah: the bombs' places 4 to 8 on map 6 alone (msx/far27.asm dbm_sl)
DBM_S5:    equ DBM_S4+DBM_LEN
DBM_S6:    equ DBM_S5+DBM_LEN
DBM_S7:    equ DBM_S6+DBM_LEN
DBM_S8:    equ DBM_S7+DBM_LEN
DBM_N6:    equ 9
RB_TKG:    equ RBM_AT+2*(SL_LEN-1)+2       ; C891h: msx/far23.asm's RB_TK, the ticks for the robots (msx/v9k/v9gate5.asm r5_spw counts them)
W8_OFF:    equ W7_OFF          ; not 0: the gate lets everybody in at once (the checks against MAME)
        if (J8_W+20 > J7_NB) | (DBM_S8+DBM_LEN > RBM_AT+2*(SL_LEN-1)) | (FF_SLOTS > 24) | (J8_FM/256 != (J8_W-1)/256)
        error "msx/ram.inc: map 6's marks, its gate's bytes or its bombs out of their room"
        endif
        if (J7_END > tc_ref+TC_SLOTS) | ((EX7&255)+EX4_N*EX4_L > 256) | (J7_HIT/256 != (J7_GX-1)/256) | (tc_tile < 0D2FFh)
        error "msx/ram.inc: map 5's crowd out of the tile cache's second table, or its explosions or marks across a page"
        endif
        endif
xs_ptr:    equ 0CE01h          ; word: the working crowd slot's block (sl_ptr's for a slot XS_S on); CE01h-CE0Fh are
xs_end:    equ 0CE03h          ;   free on every map (between IM2_TAB and PCM_ISR); xs_end: XS_S + the map's count
V9_VBL:    equ 0CE04h          ; (K3e, V9K) the V9990's frames (its VI, msx/v9k/v9r.asm v9_irq): the V9990 edition's pace
V9_BUSY:   equ 0CE0Fh          ; (RH2, F2, V9K) bit 0: the V9990's blank work running (msx/v9k/v9r.asm v9_irq), bit 7: the
                                ;   music a V9958 VBL left for its end (msx/isr.asm iv_clock)
SND_RUN:   equ 0CE50h          ; (SR1, V9K) the music's ticks due, the running one's included (msx/isr.asm snd_isr's
                               ;   re-entry guard, msx/sound.asm x_snd_run; 0: none running): in PCM_ISR's room past its routine (64 bytes in
                               ;   this edition: msx/sound.asm checks it), under OM_RAM; restart's clear zeroes it at
                               ;   power-on; nothing else reads or writes it
V9_NEST:   equ 0CE06h          ; (RH2, F2, V9K) word: ISR_RAM's routine while a V9958 refill runs with the interrupts on
V9_GATE:   equ 0CFE9h          ;   (msx/sound.asm rfi_on); V9_GATE: msx/v9k/v9boot.asm v9_gate's copy (V9_DISP + 23)
V9_HOLD:   equ 0CE05h          ; (K10a, V9K) 1: a picture's upload leaves the V9990's display off (the round's opening);
                               ; (TM2F) 2: out of the play (GAME OVER's switch, map 1's end, every restart): no line's work
pk_f:      equ 0CE08h          ; (K3k, V9K) his punch's spark ($FFB26D: bit 7 on, ticks in bits 0-2; msx/props.asm),
pk_vis:    equ 0CE09h          ;   shown in this tick's picture (player_spark's turn),
pk_x:      equ 0CE0Ah          ;   word: its place (punch_spark_at's $FFB26E, $FFB270: the world's x and y)
pk_y:      equ 0CE0Ch
sk_c:      equ 0CE0Eh          ; (K3n, V9K) his spent shot's code (sk_put: the step of obj_spark's hit case)
        if (XS_B1+XS_NA*SL_LEN > IM2_TAB) | (DBM_S1+16 > bcnt+240) | (XS_B2+XS_N2*SL_LEN > 0C8E9h) | (V9_VBL+1 > PCM_ISR) | (sk_c+1 > PCM_ISR)
        error "msx/ram.inc: the crowd slots (K2a) overlap"
        endif
