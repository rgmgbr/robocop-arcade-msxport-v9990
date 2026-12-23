; msx/gameinit_far.asm (included by msx/far2.asm right after its jump table: run from FAR2_BANK at
; A000h): the game's set-up after the front, and the once-a-game routines it calls. They moved here
; from the fixed code (game.asm's init, tiles.asm, robocop.asm, scroll.asm, hud.asm, props.asm,
; isr.asm, field.asm, vdp.asm) for its room: step F1 of docs/FULL_PORT_PLAN.md. Everything this calls
; maps only 8000h (map_load and fo_init too, since they moved), or this bank again: nothing pulls
; A000h from under it. Kept first in the bank: while snd_init has bank 3Fh at 8000h, the MSX Pico+
; answers B800h-BFFFh with the SCC's registers, so the code that runs then must sit below B800h.

x_game_init:                    ; (msx/game.asm, after the front; the display off, IM 1) the game's
        if D4_ON                ; (m2r) D4, test ROMs only (tools/mkrom.py --d4, docs/V9990_MAP2_PLAN.md D4): the 2 key
        ld a,(st_carry+5)       ; held at a new game's set-up (the front's START) starts at round 2 with a new game's
        or a                    ; lives, where m2a's lab start puts it (tools/v9k/m2a/m2a_watch.tcl, lab2): map 2's
        jr nz,gi_d4             ; set then comes through v9s_round and ovf_round as from play (v9b_fend's v9_mreq
        call kb_row             ; stays map 1's: map 2 asked there stalled the start, m2r's b5)
        bit 3,a                 ; (bn2) the 3 key: the shooting bonus round (round 3), its text first, with a new game's
        ld b,3                  ; lives, energy and score (msx/v9k/v9bflow.asm fb_d4: restart's mode 3; never back); (r6) the
        jr z,gi_d41             ; 6 key: round 6, the same range
        bit 6,a
        ld b,6
        jr nz,gi_d42
gi_d41: ld a,LIVES
        ld (st_carry+4),a
        ld a,b
        ld (st_carry+5),a
        ld a,SND_BANK
        call map8
        call snd_init
        ld a,SPR_BANK
        call map8
        ld a,FAR34_BANK
        ld hl,fb_d4x
        call fx_far             ; (never back)
gi_d42:
        bit 2,a
        ld b,2
        jr z,gi_d43
        bit 4,a                 ; (jy2) the 4 key: round 4 (the junk yard), its text first, as the 2 key's round 2
        ld b,4
        jr z,gi_d43
        bit 5,a                 ; (nf2) the 5 key: round 5 (the narcotics factory, map 3), its text first
        ld b,5
        jr z,gi_d43
        bit 7,a                 ; (om2) the 7 key: round 7 (the OMNI headquarters, map 5), its text first
        ld b,7
        jr z,gi_d43
        ld a,1                  ; (oc2) the 8 key (the matrix's row 1, bit 0): round 8 (OMNI's own building, map 6), its text first
        call kb_row
        rrca
        jr c,gi_d4
        ld b,8
gi_d43:
        ld a,LIVES
        ld (st_carry+4),a
        ld a,b
        ld (st_carry+5),a
        ld a,FAR34_BANK         ; (m2r2) map 2's shutters on, the round's intro owed (msx/v9k/v9text.asm fl_d4s)
        ld hl,FAR_AT+15
        call fx_far
gi_d4:
        endif
        ld a,(st_carry+5)       ; set-up, then READY? and the shutter's opening (st_open): the round
        or a                    ; (the next one, carried by restart; else the first), its map's values
        jr nz,gi_r              ; (st_*)
        inc a
gi_r:
        ld (st_round),a
        call round_map
        call stage_set
        ld a,(st_xbank)         ; the map's type bank: the types it plays into ty_idx (msx/far6.asm ty_init;
        or a                    ; none in map 1: ty_idx stays restart's 0)
        ld hl,ty_init
        call nz,far_go
        xor a                   ; (no solids until msx/solids.asm's sd_init: map_word's and gnd_probe's
        ld (cr_jk+1),a             ; tests, F5's b4b)
        call tc_init            ; (the tile cache: tiles come in as the scroll wants them)
        ld hl,map_set           ; the map's set: its palette, its pictures' banks, the field caches' slots
        call far4_go            ; (msx/far4.asm x_map_set: after tc_init, before screen_init)
        ld a,FAR7_BANK          ; (msx/scrinit_far.asm, in FAR7 since b6v: FAR4's room went to item D)
        ld hl,scr_init7
        call far_go
        call map_load
        call v_init             ; (the camera's start, the view's rows, R#23)
        xor a                   ; the lifts (maps 2-7: msx/lift_far.asm)
        ld (lf_n),a
        ld (LV_ANY),a           ; (F7b) the lift's picture: none (outside MAPRAM: map 1 too)
        if RBV
        ld (RJ_CH),a            ; (RD3b) no robots' list waiting (msx/equ.inc: a fixed byte)
        endif
        ld a,(st_one)
        or a
        call z,x_lift_init
        ld a,RAM2_BANK          ; the code run from RAM (msx/ram2.asm)
        call map8
        ld hl,08000h
        ld de,RAM2_AT
        ld bc,RAM2_END-RAM2_AT
        ldir
        call cr_init
        ld a,(st_one)           ; (the crates: map 1's stacks; none in the other maps)
        or a
        jr nz,gi_cr
        ld hl,cr_st
        ld b,4                  ; (the arrays' 4 stacks)
gi_c1:
        ld (hl),a
        inc hl
        djnz gi_c1
        ld hl,cr_sh
        ld b,4                  ; (the arrays' 4 stacks)
gi_c2:
        ld (hl),a
        inc hl
        djnz gi_c2
        ld a,RAM2_BANK          ; the maps 2-7 code overlay (msx/ramx.asm) into MAPRAM, clear of map_load's
        call map8               ; row table and the lifts' slots (docs/F5_DESIGN.md 1.3), and the
        ld hl,RAMX_SRC          ; bit-reverse table its mirrored uploads read (outm32): map 1's words
        ld de,RAMX_AT           ; lie there, so map 1 has neither
        ld bc,RAMX2_END-RAMX_AT
        ldir
        if (RAMX_AT-MAPRAM-768) | (RAMX_END-MAPRAM-1280) | (RAMX2_END-MAPRAM-1792) | (BITREV-MAPRAM-3072)
        error "msx/gameinit_far.asm: the overlay or BITREV moved: tools/gate/mask_logic.txt masks them"
        endif
        ld hl,sdc_tick          ; maps 2-7's solids (F5's b4b, msx/solids.asm in FAR6): RAM2's cr_tick,
        ld (cr_tick+1),hl       ; cr_feed and cr_wallj run theirs (msx/ramx.asm's stubs; map 1's stacks
        ld hl,sdc_feed          ; are cleared above), then their set-up
        ld (cr_feed+1),hl
        ld hl,sdc_wallj
        ld (cr_wallj+1),hl
        ld a,FAR19_BANK         ; (F5x3: the set-up in FAR19, msx/sdinit_far.asm)
        ld hl,sd_init19
        call far_go
        ld a,FAR7_BANK          ; (F5's b5) no sprite set holds the scenery pieces' masks (msx/pieces.asm)
        ld hl,pc_init
        call far_go
        ld hl,BITREV
gi_br:
        ld a,l
        ld b,8
gi_b1:
        rra
        rl c                    ; (eight shifts: C is A's bits reversed)
        djnz gi_b1
        ld (hl),c
        inc l
        jr nz,gi_br
        ld h,LDT_HI             ; ldtab (MAPRAM+512): each byte's nibbles swapped, the line loader's mirror
gi_lt:                          ; (msx/bikevdp.asm ld_mir; docs/F5_DESIGN.md 2.4)
        ld a,l
        rrca
        rrca
        rrca
        rrca
        ld (hl),a
        inc l
        jr nz,gi_lt
        if (LDT_HI*256-MAPRAM-512) | (LDT_HI*256+256 > RAMX_AT)
        error "msx/gameinit_far.asm: ldtab moved: tools/gate/mask_logic.txt masks MAPRAM+512 .. +767"
        endif
gi_cr:
        ld a,FAR7_BANK          ; (the sprite tables: msx/sprinit_far.asm, in FAR7 since b6v)
        ld hl,spr_init7
        call far_go
        ld hl,cmd_tile0
        ld de,cmd_t
        ld bc,15
        ldir
        ld hl,0
        ld (cam_x),hl
        xor a
        ld (show_pending),a
        ld (flip_wait),a
        ld (cam_rem),a
        ld (cam_step),a
        ld (pal_pending),a
        ld a,GRADE0             ; the palette screen_init wrote
        ld (grade),a
        ld a,CJ_END
        ld (cj_row),a
        call robo_init
        ld a,(is9958)
        or a
        jr z,gi38
        call v58_start
        jr gi_go
gi38:
        call v38_start
gi_go:
        call hud_init
        call an_init
        call fo_init            ; (the play-field objects: their atlas into VRAM)
        ld hl,pv_pics4          ; (cf2g: item D's pictures in the atlas's free parts: msx/pvdp.asm)
        call far4_go
        ld a,FAR10_BANK         ; (b4f: weapon 2's pictures for D, map 2, pv_w2k; F7b: the lifts' pictures; both in
        ld hl,w2pv10            ; msx/far10.asm, FAR6's until F7b)
        call far_go
        ld hl,ED_PH             ; (ED-209 not yet, nor the crates' explosion: msx/ed209.asm, msx/boom.asm;
        ld de,ED_PH+1           ; their bytes, ERAM_END to RAM2_AT, held power-on RAM's FFh)
        ld bc,RAM2_AT-ERAM_END-1
        ld (hl),0
        ldir
        ld a,SND_BANK           ; the sound: the chips silent (msx/sound.asm), stage 1's tune ($33)
        call map8
        call snd_init
        ld a,SPR_BANK           ; (the SCC off again: with 3Fh at 9000h the MSX Pico+ answers B800h-BFFFh
        call map8               ; with the SCC's registers; test41 did not start on the SX-2)
        if $ > 0B800h
        error "msx/gameinit_far.asm: snd_init's call past B7FFh (the MSX Pico+'s SCC window)"
        endif
        call x_st_prep          ; the picture into page 1, page 0 black with PLAYER 1 READY? (the
        call isr_install        ; display still off: the split turns it on, msx/isrfar.asm)
        ld a,(cpu_r8)           ; (the R800's split routine, isr8_rom, has no display-off band to end:
        or a                    ; the display on here; up to test64 the turbo R's game ran unseen, the
        ld bc,06201h            ; screen black after the intro)
        call nz,wrreg
        ld a,(st_carry+5)       ; (b6g) the next round: its intro (intro_text, msx/rtext.asm), then in the
        or a                    ; frame after its last PLAYER 1 READY? (MAME: none between); the first round's
        jr z,gi_rdy             ; is the front's riot text
        ld a,FAR7_BANK
        ld hl,rt_intro7
        call far_go
        call st_ready
gi_rdy:
        jp x_st_open            ; READY?'s time, the shutter's opening, the tune

cmd_tile0:                      ; HMMM 16x16 (SX, SY, DX, DY filled in): cmd_t's start (msx/vdp.asm)
        db 0,0,0,0, 0,0,0,0, 16,0, 16,0, 0, 0, 0D0h

; --- the view (F4, docs/FULL_PORT_PLAN.md): the camera's start (st_cy0); the view's first map line,
; top = cam_y - 256 + st_viewy (maps 1 and 5: 34): R#23 = top & 255 on the vertical maps (their R#19s
; offset by R#23 - VIEW_Y), the column job's rows those the view shows, top / 16 to (top + 199) / 16
v_init:
        ld hl,(st_cy0)
        ld (cam_y),hl
        call v_lims             ; (the sprites' limits: msx/vscroll_far.asm)
        ld hl,(cam_y)
        ld de,-256
        add hl,de
        ld a,(st_viewy)
        ld e,a
        ld d,0
        add hl,de               ; HL = top
        ld a,l
        ld (nx_r23),a
        ld (cur_r23),a
        push hl
        ld a,(st_flags)
        rrca
        jr nc,vin1
        ld a,l
        sub VIEW_Y
        ld (r19_adj),a
        ld b,l
        ld c,23
        call wrreg              ; R#23
vin1:
        pop hl
        push hl
        ld de,PLAY_H-1
        add hl,de
        call vin_row
        ld b,a                  ; B = the last row shown
        pop hl
        call vin_row            ; A = the first
        ld c,a
        ld (dr0),a              ; (maps 1 and 5: the view's rows; the vertical maps one more each
        ld a,b                  ; side where the map has it: msx/vscroll_far.asm)
        ld (dr1),a
        ld a,(st_flags)
        rrca
        jp nc,dr_jobs
        ld a,c
        or a
        jr z,vin2
        dec a
        ld (dr0),a
vin2:
        ld a,(st_rows)
        dec a
        cp b
        jp z,dr_jobs
        ld a,b
        inc a
        ld (dr1),a
        jp dr_jobs
vin_row:                        ; A = HL / 16
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        srl h
        rra
        ret

; --- the rounds (round_table $3EE2): A = a round (1-10): A = its map (FFh a bonus round, 8 the ending)
round_map:
        ld e,a
        ld d,0
        ld hl,round_tab-1
        add hl,de
        ld a,(hl)
        ret
round_tab:
        db 1, 2, 0FFh, 4, 3, 0FFh, 5, 6, 7, 8

; --- the map's values (msx/ram.inc st_cols to st_ebank) from its st_tab entry: A = the map (1-7);
; the enemies' blob (ene_b: EN2's first bank when the map has one, else ENE's)
stage_set:
        ld (st_map),a
        dec a
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl               ; x 17 (ST_LEN)
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ld de,st_tab
        add hl,de
        ld de,st_cols
        ld bc,ST_LEN
        ldir
        ld a,(st_map)           ; (F7g3) en_rows' left edge (msx/budget.asm): 100h - the first L of x -256..-1 whose
        cp 3                    ; box takes an entry, with EC. Maps 1 and 2 as merged: 20h, a box at x -32..-1; maps
        ld a,20h                ; 3-7: 0Fh, x -15..-1 only. A box at x -16 or less is wholly left of the plane but
        jr c,ss_cut             ; took one of its lines' 8 sprites: map 4's junk slab, 3 a line at the view's left
        ld a,0Fh                ; edge, left its one box in view as the 9th (build/f7g/p7, ticks 437-452). (The bonus
ss_cut:                         ; round, st_map FFh, draws no enemy rows; 0, before a map: no entry at x < 0.)
        ld (st_ecut),a
        ld a,(st_ebank)
        or a
        jr nz,ss_eb
        ld a,ENE_BANK
ss_eb:
        ld (ene_b),a
        ld a,(st_map)           ; its st_tab2 row
        dec a
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl               ; x 14 (ST2_LEN)
        add hl,de
        add hl,hl
        add hl,de
        add hl,hl
        ld de,st_tab2
        add hl,de
        ld de,st_rows
        ld bc,ST2_LEN
        ldir
        ld a,(st_map)           ; its tile strips' table (E1, docs/ROM_BUDGET.md: strips.inc)
        dec a
        add a,a
        ld l,a
        ld h,0
        ld de,st_stab
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or h
        ret z                   ; (none: a map not converted, its round passed over)
        ld de,st_strips
        ld bc,64
        ldir
        ret
st_tab:                         ; by map: columns (0: not converted yet, its round passed over); a row's
        db MAP_COLS             ; bytes in MAPRAM; the camera's last x; the spawner's end; the tiles', the
        dw MAP_COLS*2, MAP_COLS*16-256, 256+16*MAP_COLS       ; map's, the spawn list's banks; the
        db 0, MAP_BANK, SPN_BANK, SPAWN_N, 1, 3, 1    ; records; the tune; the minutes; map 1 (the
        if LAB == 93            ; first: spare); the type bank, the boss bank, EN2's first bank (0: none;
        db FAR6_BANK, 0, 0      ; lab 93, never shipped: map 1 with the type bank, which plays $2B)
        else
        db 0, 0, 0
        endif
ST_LEN:     equ 17
        include "stages.inc"    ; (maps 2-7: tools/mkrom.py --map)
        include "strips.inc"    ; (each map's tile strips: tools/mkrom.py, E1)
        include "anim.inc"      ; (map58, the props' phases: read here only, out of the fixed code: F4)
st_tab2:                        ; by map: rows, flags, the view's first line, L, RoboCop's and the
        include "stages2.inc"   ; camera's starts, the camera's last y (tools/mkrom.py)
ST2_LEN:    equ 14

; --- the tile cache (msx/tiles.asm)
tc_init:                        ; no tile in any slot
        ld hl,tc_slot
        ld de,tc_slot+1
        ld bc,TC_TILES-1
        ld (hl),0FFh
        ldir
        ld hl,tc_tile
        ld de,tc_tile+1
        ld bc,2*TC_SLOTS-1
        ld (hl),0FFh
        ldir
        ld hl,tc_ref
        ld de,tc_ref+1
        ld bc,TC_SLOTS-1
        ld (hl),0
        ldir
        xor a
        ld (tc_hand),a
        ret

; --- the map (msx/vdp.asm): map 1's into MAPRAM, from its bank at 8000h (the blob fits one bank:
; its 96 columns of 16 words, 3 KiB), then the V9958's own cells; the other maps' are read from the
; ROM (msx/scroll.asm map_word), their row table into MAPRAM
map_load:
        if MAP_COLS*32 > 8192
        error "msx/gameinit_far.asm: the map over one bank (map_load reads it at 8000h)"
        endif
        ld a,(st_mbank)
        call map8
        ld a,(st_one)
        or a
        jr nz,ml_one
        ld a,(st_rows)          ; (the row table: a word a row, tools/mkrom.py)
        ld c,a
        ld b,0
        sla c
        rl b
        ld hl,08000h
        ld de,MAPRAM
        ldir
        ld a,(is9958)           ; the V9958: its police car's rows (8 px right) from their copies in the
        or a                    ; map's blob (an_tab's rw58: tools/mkrom.py), their words patched as map 1's
        ret z                   ; cells are
        call an_ent
        ld de,5
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or h
        ret z
        jr ml58
ml_one:
        ld hl,(st_cols2)        ; (16 rows of 2 x columns bytes)
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l
        ld hl,08000h
        ld de,MAPRAM
        ldir
        ld a,(st_one)           ; the V9958's own cells (tools/msxlevel.py's .v58: stage 1's police car 8
        or a                    ; pixels on, its light clear of the 8 masked pixels): map 1's
        ret z
        ld a,(is9958)
        or a
        ret z
        ld hl,map58
ml58:
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret z
ml1:
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld hl,MAPRAM
        add hl,de
        ex de,hl                ; DE -> the cell in MAPRAM
        pop hl
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        inc hl
        djnz ml1
        ret

; --- RoboCop (msx/robocop.asm)
robo_init:                      ; (init, once) his starting values: init has zeroed the RAM first
                               ; (C000h-F37Fh), so only those that are not 0
        ld hl,(st_rx0)          ; the map's start ($24FA: 384, 480 in maps 1, 2 and 5; st_tab2)
        ld (rx),hl
        ld hl,(st_ry0)
        ld (ry),hl
                               ; (UX1b2) the energy and its maximum: set by restart's clear (msx/far2.asm
                               ; x_rs_clr: a new game's ENERGY, else carried from the last round; msx/far15.asm
                               ; for F13b's mode 4)
        ld a,0FFh
        if TAGSPR
        ld (tag_e),a            ; (a test build's tag shows it at the first tick)
        endif
        ld (shots),a            ; (the shots free)
        ld (shots+SHOT_LEN),a
        ld (shots+2*SHOT_LEN),a
        ld a,2
        ld (r_aim),a
        ld a,8
        ld (r_dir),a
        ld a,(st_one)           ; maps 2-7: no gun in his hand; the round starts with its draw (stage_tune's
        or a                    ; step 0, $3B94: $FFB3CA bit 0 in every map but 1), whose first tick the
        ret nz                  ; arcade runs before the shutter opens: here its first step set up as that
        inc a                   ; tick leaves it (player_st0 $17BBC: robo_script_table's $2F, 8; frame $2F,
        ld (r_seq),a            ; a tick of its 4 counted; msx/shots.asm sg_seq goes on), so that the
        ld (r_walk2),a          ; frames, $4A and the draw's end come on the arcade's ticks after the
        ld a,0C0h               ; shutter. The objects run once in the round's first tick, then wait for
        ld (r_f237),a           ; the draw's end (st_step 3, msx/enemies.asm en_wait); the tick after it
        ld a,8                  ; the joystick is cleared once more and the tune comes, control the next
        ld (seq_last),a         ; (st_step 2, msx/far2.asm x_st_after). A lost life keeps his gun and the
        ld a,02Fh               ; tune (the user's answer 5, 2026-11-14; the arcade's continue draws the
        ld (r_body),a           ; gun again)
        ld a,3
        ld (st_step),a
        ret

; --- the play field's first screen (msx/scroll.asm): V9958, the ring
v58_start:
        ld bc,03F02h            ; R#2: page 1 (an odd page, for SP2)
        call wrreg
        ld bc,00319h            ; R#25: SP2 + MSK
        call wrreg
        xor a
        ld (d_page),a           ; (b6v: map 2's van's two pages leave it 1 at times; R#26's page bit while vf_on)
        ld (col_lo),a
        ld c,0
v58s1:
        push bc
        ld a,c
        call v58_target
        ld a,c
        call col_now
        pop bc
        inc c
        ld a,c
        cp 18
        jr c,v58s1
        ld a,17
        ld (col_hi),a
        ret

; V9938: two pages, R#18 and the page builds
v38_start:
        xor a
        ld (d_page),a
        ld hl,0
        ld (d_base),hl
        ld (cj_page),a
        ld c,0
v38s1:
        push bc
        ld a,c
        rlca
        rlca
        rlca
        rlca
        ld (cj_x),a
        ld a,c
        call col_now
        pop bc
        inc c
        ld a,c
        cp 16
        jr c,v38s1
        ld a,1
        ld (b_dir),a
        ld hl,16
        ld (b_base),hl
        ld a,1
        ld (b_state),a
        ret

; --- the HUD (msx/hud.asm)
hud_init:                       ; the strip black (colour 1) in pages 0 and 1, or in page 3 on the
        ld a,(st_flags)         ; vertical maps (lines HUD_Y3-HUD_Y3+11: the split shows it with R#2
        rrca                    ; and R#23), the time, the score, then every cell drawn
        jr nc,hin1
        ld hl,HUD_VA3&03FFFh
        ld (hud_va),hl
        ld a,HUD_VA3/04000h
        ld (hud_hi),a
        xor a
        ld (hud_two),a
        ld hl,cmd_hudv+30
        call vdp_cmd
        jr hin2
hin1:
        ld hl,HUD_VA&03FFFh
        ld (hud_va),hl
        ld a,HUD_VA/04000h
        ld (hud_hi),a
        ld a,(is9958)
        xor 1
        ld (hud_two),a
        ld hl,cmd_hudv
        call vdp_cmd
        ld hl,cmd_hudv+15
        call vdp_cmd
hin2:
        call vdp_wait
        call time_init
        ld hl,st_carry          ; the score: the next round's, carried (st_carry 0 in a new game)
        ld de,score
        ld bc,4
        ldir
        xor a
        ld (b_on),a
        ld (b_demo),a
        ld a,64
        ld (b_hp),a
        ld a,8
        ld (b_step),a
        ld a,010h
        ld (k4_old),a
        ld hl,h_shown
        ld b,32
hi1:
        ld (hl),0FFh
        inc hl
        djnz hi1
        ld a,0FFh
        ld (h_e),a              ; (a value no tick reads: the first row is made)
        jp hud_update
cmd_hudv:                       ; HMMV 256 x HUD_STRIP of colour 1 at the strip, page 0 then page 1
        db 0,0,0,0, 0,0,HUD_Y,0, 0,1, HUD_STRIP,0, 011h, 0, 0C0h
        db 0,0,0,0, 0,0,HUD_Y,1, 0,1, HUD_STRIP,0, 011h, 0, 0C0h
        db 0,0,0,0, 0,0,HUD_Y3&255,3, 0,1, HUD_STRIP,0, 011h, 0, 0C0h  ; (page 3: the vertical maps')

; --- the props' animated cell (msx/props.asm)
an_init:                        ; the map's police car (an_tab, anim.inc: tools/mkrom.py): its light's map
        ld a,AN_TICKS           ; row (0: none), each VDP's phases (the V9958's car 8 pixels on)
        ld (an_tick),a
        xor a
        ld (an_phase),a
        if AN_ON
        call an_ent
        ld a,(hl)
        ld (an_row),a
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld c,AN_B0_38
        ld a,(is9958)
        or a
        jr z,ani1
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld c,AN_B0_58
ani1:
        ld (an_dat),de
        ld a,c
        ld (an_b0),a
        endif
        ret
an_ent:                         ; HL -> the map's an_tab row (7 bytes: row, the phases' words, rw58)
        ld a,(st_map)
        dec a
        ld l,a
        add a,a
        add a,a
        add a,a
        sub l                   ; x 7
        ld l,a
        ld h,0
        ld de,an_tab
        add hl,de
        ret

; --- the play-field objects' atlas (msx/field.asm): into VRAM from the blob FLD (R7: one zero-run stream of its
; 128-byte lines, tools/zxpics.py field, unpacked by msx/far15.asm zr_vram; this code runs at A000h)
fo_init:
        if FIELD_LINES > 128
        error "msx/gameinit_far.asm: the field's atlas over two banks"
        endif
        if (FIELD_LINES-96) | (FLD8_LINES-71)
        error "msx/gameinit_far.asm: the field's lines are tools/zxpics.py field's (the Makefile's 96 and 71)"
        endif
        if V9K == 0             ; (m2a) the V9990 edition: FLD, FL27, FL28 stubs, x_zr_vram's
        ld a,(fld_b)            ; K3g return) (stage 1's, or maps 2-7's in object palette 10: msx/far4.asm x_map_set)
        ld c,FV_HI
        ld hl,FV_LO
        ld de,FIELD_LINES
        call fo_atlas
        ld a,(fld8_b)           ; a map whose gunmen come in two palettes (map 2): palette 8's at FLD8_Y,
        or a                    ; its pictures' lines only (msx/field.asm; the field caches in page 2)
        jr z,foi_n
        ld c,FLD8_Y*128/16384
        ld hl,FLD8_Y*128-(FLD8_Y*128/16384)*16384
        ld de,FLD8_LINES
        call fo_atlas
        endif
foi_n:
        ld hl,fo_blk            ; the slots free, nothing drawn
        ld de,fo_blk+1
        ld bc,FO_N*SL_LEN-1
        ld (hl),0
        ldir
        ld hl,fo_pic
        ld b,5*FO_N
foi2:
        ld (hl),0
        inc hl
        djnz foi2
        xor a
        ld (fo_dirty),a
        ld (fo_busy),a
        ld (fo_ers),a           ; (none to erase, no erase under way, no row departing: F5a's a9)
        ld (fo_ej),a
        ld (fo_dep),a
        ld (fo_st),a
        ld a,FO_N               ; (all the arcade shows; a test build's keys 6-8 change it)
        ld (fo_lim),a
        ret
fo_atlas:                       ; A = an atlas's first bank, C = its VRAM address's A16-A14, HL its A13-A0 (R7: DE, its
        push ix                 ; lines, is the stream's own: tools/zxpics.py field packs fo_init's): the blob's zero-run
        ex de,hl                ; stream into VRAM by msx/far15.asm zr_vram (DE = A13-A0, IX = the bank), through fx_far
        ld l,a
        ld h,0
        push hl
        pop ix
        ld a,FAR15_BANK
        ld hl,zr_vram
        call fx_far
        pop ix
        ret

; --- the interrupts (msx/isr.asm)
isr_install:                    ; IM 2: the split's line interrupt and the VBL, both ours (the BIOS's
        if V9K                  ; (fix 2026-11-30) interrupts off from here: v9b_isr below turns the V9990's
        di                      ; interrupts on before IM 2 is set; with interrupts on, IM 1's BIOS routine took them,
        endif                   ; never acknowledged them, and the stack ran down (test ROM 5's crash, no keys pressed)
        ld hl,IM2_TAB           ; interrupt routine no longer runs: no H.TIMI, NEWKEY, JIFFY)
        ld de,IM2_TAB+1
        ld bc,256
        ld (hl),IM2_VEC
        ldir
        call x_isr_copy         ; the CPU's routine into RAM (msx/isrfar.asm, this bank)
        if V9K
        ld a,FAR30_BANK         ; (K3c, K3d) the V9990's dispatcher at V9_DISP (msx/v9k/v9boot.asm v9b_isr), after the
        ld hl,FAR_AT+3          ; routine's copy
        call fx_far
        endif
        ld hl,ISR_RAM           ; (the split's routine's first bytes: msx/sound.asm puts them back when
        ld de,isr_head          ; the line interrupt is the split's again)
        ld bc,3
        ldir
        ld a,(is9958)           ; the split's writes: the strip's scroll and mask, R#16 = 8, then the
        or a                    ; HUD's colours 8-15 (tools/msxhud.py); the vertical maps': the page,
        ld hl,split_38          ; R#23, the scroll (their VBL leaves R#16 at 8)
        jr z,isi0
        ld hl,split_58
isi0:
        ld a,(st_flags)
        rrca
        jr nc,isi1
        ld de,split_3v-split_38
        add hl,de
isi1:
        ld de,split_list
        ld bc,8
        ldir
        ld hl,hud_pal
        ld bc,16
        ldir
        di
        ld a,IM2_TAB/256
        ld i,a
        im 2
        ld a,1                  ; (ours from now: vdp_busy leaves R#15 at 2)
        ld (isr_own),a
        if V9K == 0             ; (K3g) the V9990 edition's V9958 keeps the boot's message: no R#16
        ld a,8
        out (VDP_CTRL),a
        ld a,080h+16
        out (VDP_CTRL),a        ; R#16 = 8: the first split (before any VBL) puts the strip's colours into
        endif
        if V9K                  ; (K3g) R#23 stays 0 (the message): the effects' and the split's lines
        ld a,256-VIEW_Y         ; at their display lines through r19_adj (msx/sound.asm arm_r19), as the
        ld (r19_adj),a          ; vertical maps'
        endif
        ld a,(cpu_r8)           ; 8-15 (the R800's writes no R#16; test88's put them into 0-7, a frame)
        or a
        ld a,SPLIT_R19Z
        jr z,isi2
        ld a,SPLIT_R19E
isi2:
        ld hl,r19_adj           ; (the vertical maps: + the play field's R#23 - VIEW_Y)
        add a,(hl)
        ld (LAST_R19),a         ; (cf4b: the line interrupt armed, msx/isr.asm sw_arm)
        out (VDP_CTRL),a
        ld a,080h+19
        out (VDP_CTRL),a        ; R#19: FH at the end of display line 197 (the R800's: 195)
        if V9K & (LAB == 90)    ; (TM2E's lab 90, never shipped) the V9958 at 50 Hz, so that its interrupts sweep across
        ld a,(RG9SAV)           ; the V9990's frame as a real turbo R's own clock makes them drift (openMSX keeps the
        or 2                    ; two frames locked): the bands' lateness measured (tools/v9k/paltime.py --isr)
        ld (RG9SAV),a
        out (VDP_CTRL),a
        ld a,080h+9
        out (VDP_CTRL),a
        endif
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: its R#0 (TEXT1) with IE1
        ld a,(RG0SAV)
        or 010h
        else
        ld a,016h
        endif
        out (VDP_CTRL),a
        ld a,080h+0
        out (VDP_CTRL),a        ; R#0: G4, IE1 (the line interrupt)
        ei
        ret
split_38:                       ; V9938: R#18 0 (three times, the V9958's list being longer), R#16 = 8
        db 0,080h+18, 0,080h+18, 0,080h+18, 8,080h+16
split_58:                       ; V9958: R#26 0, R#27 0 (page 0 from x 0), R#25 SP2 and MSK (its left
        db 0,080h+26, 0,080h+27, 3,080h+25, 8,080h+16   ; 8 px masked as the play field's: hud_cell)
split_3v:                       ; the vertical maps' (F4): page 3, R#23 HUD_R23 (its line 244 on
        db 07Fh,080h+2, HUD_R23,080h+23, 0,080h+18, 8,080h+16  ; display line 200), V9938 R#18 0;
split_5v:                       ; V9958 R#26 32 (page 3 of the pair under SP2), R#27 0
        db 07Fh,080h+2, HUD_R23,080h+23, 32,080h+26, 0,080h+27
hud_pal:                        ; the HUD's colours 8-15 (tools/msxhud.py), V9938 pairs (msx/hud.asm's until room r2)
        db HUD_P0,HUD_P1,HUD_P2,HUD_P3,HUD_P4,HUD_P5,HUD_P6,HUD_P7
        db HUD_P8,HUD_P9,HUD_P10,HUD_P11,HUD_P12,HUD_P13,HUD_P14,HUD_P15

