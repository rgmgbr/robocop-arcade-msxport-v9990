; msx/far19.asm: the nineteenth far bank (FAR19_BANK: tools/mkrom.py's nineteenth --far; ROOM1, 2026-11-22), mapped at
; A000h while its code runs: cold code that left FAR4 and FAR10 for their room, moved whole and unchanged:
; - the fixed code's cold parts (msx/cold_far.asm, FAR4's from room r2 until ROOM1): reached through msx/isr.asm
;   cold_jp (this bank mapped, A kept, the entry jumped to: its own ret returns to the stub's caller, this bank left
;   mapped) and, at the restart, msx/game.asm's own call of vdp_det19;
; - the map's start's VRAM pictures (msx/pvload_far.asm, FAR10's until ROOM1): x_game_init's far_go of FAR10's
;   j_w2pv10, whose stub calls w2pv19 here through msx/isr.asm fx_far;
; - (F5x3) maps 2-7's solids' set-up (msx/sdinit_far.asm, FAR6's msx/solids.asm until F5x3): x_game_init's far_go.
; Its jump table first, in msx/equ.inc's order (mkrom checks it). Nothing here maps A000h but a cheat build's
; x_gk19, through fx_far, which maps this bank back. Its only sound path is
; en_sfx (snd_far maps 8000h back before it returns) and sfx's queue: the MSX Pico+ rule (B800h-BFFFh) holds for
; code anywhere in this bank. It lies after the blobs (tools/mkrom.py: the banks past the sound's).
        include "main_labels.inc"
        org FAR_AT
j_st_dying19: jp x_st_dying     ; (msx/robocop.asm st_dying, through cold_jp) RoboCop's death, his state 6
j_en_spawn19: jp x_en_spawn     ; (msx/enemies.asm en_spawn) an enemy's spawn
j_ed_first19: jp x_ed_first     ; (msx/enemies.asm robo_loss's ed_dec) a death's first step
j_vdp_det19:  jp x_vdp_tb       ; (msx/game.asm's restart, this bank mapped first) the VDP's ID; (TRB1) the Z80's turbo
j_st_two19:   jp x_st_two       ; (msx/robocop.asm st_two) RoboCop's state 2 after a hostage's death
j_shk_sat19:  jp x_shk_sat      ; (robo_sprites) the sprites' rows against the scenery's shake
j_w2pv19:     jp x_w2pv19       ; (msx/far10.asm x_w2pv10 through fx_far) the lifts' and the weapons' pictures
j_mb19:       jp x_mb19         ; (F5x: msx/far10.asm sd_meet's end through fx_far) a solid's cell under the mover's box
j_mc19:       jp x_mc19         ; (msx/solids.asm sdf_free through fx_far) its commands: the cache, the strips around
j_sd_init19:  jp x_sd_init      ; (F5x3: x_game_init's far_go, maps 2-7) the map's solids' set-up (msx/sdinit_far.asm)
j_sdb19:      jp x_sdb19        ; (F12c36: msx/solids.asm sdf_free through fx_far) map 5: a solid's cell into boss 5's band
j_tb_isr19:   jp x_tb_isr       ; (TRB1: msx/isrfar.asm x_isr_copy through fx_far) a Z80 turbo: the routines' stubs
        if TAG
j_gk_far19:   jp x_gk19         ; (FIX28b: msx/input.asm lab_keys, the bank at A000h kept) a test build's keys (MAG4: x_gk19)
j_bk_far19:   jp x_boss_key     ; (M6d: msx/hud.asm hud_update through fx_far) a test build's key 4, the ENEMY bar
        else
        if CHEAT                ; (M1G: msx/input.asm lab_keys, gk_far19's slot) an untagged cheat build's F5 and F4
j_gk_far19:   jp x_cheat_keys   ; (msx/cheatkeys.inc below: FAR3 had no room for them)
        endif
        endif
        include "cold_far.asm"  ; (room r2; FAR4's until ROOM1)
        include "pvload_far.asm" ; (F7b, b4f, F7d; FAR10's until ROOM1)
        include "bike_ram.inc"  ; (F5x: the mover's box drawn, bk_dx .. bk_df)
        include "mcell_far.asm" ; (F5x)
        include "sdinit_far.asm" ; (F5x3: msx/solids.asm's set-up, FAR6's until F5x3)

        if TAG
; (FIX28b) a test build's keys, msx/input.asm's grade_keys until FIX28b, moved whole and unchanged for the fixed
; code's room: reached from msx/input.asm read_input's lab_keys every tick, this bank mapped, A000h's bank kept
x_gk19:                         ; (MAG4) x_grade_keys itself; a cheat build first calls it, then its F5 and F4
        if CHEAT                ; (msx/far3.asm x_cheat_keys, msx/input.asm lab_keys's until MAG4: moved for the fixed
        call x_grade_keys       ; code's room, MAG 2's cheat build was 5 bytes over); (K4i) here since FAR3 has had no
        jp x_cheat_keys         ; room for them (TM2D): msx/cheatkeys.inc below
        endif
x_grade_keys:                   ; a test build: keys 9 and 0, the HUD's diagnosis on the MSX2 on and off
        ld a,1                  ; (hud_diag: msx/isr.asm); keys 1-3 (keyboard row 0 bits 1-3, 0 =
        call kb_row             ; pressed) choose the colour grade, to compare them on a real display;
        bit 1,a                 ; keys 6, 7 and 8
        jr nz,gk_d1
        ld a,1
        ld (hud_diag),a
gk_d1:
        xor a
        call kb_row
        bit 0,a
        jr nz,gk_d2
        xor a
        ld (hud_diag),a
gk_d2:
        xor a
        call kb_row             ; the gunmen up high at once (fo_lim: 1, 3, FO_N), to weigh the
        ld c,1                  ; arcade's number against the Z80's speed on a real machine
        bit 6,a
        jr z,gk_fo
        ld c,3
        bit 7,a
        jr z,gk_fo
        push af
        ld a,1
        call kb_row
        rrca
        pop bc
        ld a,b
        ld c,FO_N
        jr c,gk_g
gk_fo:
        push af
        ld a,c
        ld (fo_lim),a
        pop af
gk_g:
        ld c,0
        bit 1,a
        jr z,gk_set
        inc c
        bit 2,a
        jr z,gk_set
        inc c
        bit 3,a
        ret nz
gk_set:
        ld a,(grade)
        cp c
        ret z
        ld a,c
        ld (grade),a
        ld a,1
        ld (pal_pending),a
        ret
; (M6d) a test build's key 4, msx/hud.asm's boss_key until M6d, moved unchanged for the fixed code's room: reached
; from hud_update through fx_far every tick (bk_far19)
x_boss_key:                       ; a test build: key 4 shows ENEMY (a boss of 64 points, 8 a cell, losing
        xor a                   ; one a second) or takes it away
        call kb_row
        and 010h                ; (0: pressed)
        ld hl,k4_old
        ld c,(hl)
        ld (hl),a
        ret nz
        ld a,c
        or a
        ret z                   ; (held)
        if V9K & D4_ON          ; (jy2) the 4 key is D4's start at round 4 (msx/gameinit_far.asm), held into the play
        ret
        endif
        di
        ld a,(b_demo)
        xor 1
        ld (b_demo),a
        ld (b_on),a
        ld a,64
        ld (b_hp),a
        ld a,8
        ld (b_step),a
        ei
        ret
        endif

        if CHEAT
        include "cheatkeys.inc" ; (K4i) the cheat builds' F5 and F4 (msx/far3.asm's until TM2D filled FAR3; M1G: untagged too)
        endif

        if V9K
; (JYSTAND, 2026-12-18; the user: "Corrija no jogo todo") a new life's end (msx/cold_far.asm sd_life, every map). The arcade's window
; opens on him standing (MAME, jy1's j4d1); ours opened on the last picture of his death, r_body 23h, on his knee. The pose his first
; tick gives him, then: the walk's step 0 (player_vars $3A74), his gun where it was, with no draw again (the user's answer 5 of
; 2026-11-13, docs/FULL_PORT_PLAN.md 5). And he is in that picture: a new life blinks, every other picture without him
; (msx/v9k/v9r.asm obj_robo), which left the window empty for its whole second at every other death. So the next picture is an even one:
; the count goes one on if it is odd. The display is off and held, and nothing waits for the count. Map 4 shows its rules' page in
; page 0 in a tick (msx/v9k/v9rul4.inc): its renderer asks V9_HOLD instead (msx/v9k/v9r4.asm m4_robo).
SDL_NPIC:  equ 3902h            ; msx/v9k/v9ram.inc v9_npic (tests/test_jystand.py holds the two together)
sdl_st: ld a,8
        ld (r_dir),a
        xor a
        ld (r_walk),a
        ld (r_walk2),a
        ld a,(st_map)
        cp 4
        jr z,sdl_s1
        ld hl,(SDL_NPIC)
        inc hl
        res 0,l
        ld (SDL_NPIC),hl
sdl_s1: jp fr_ground
        endif

        if V9K
; --- (HR1) the neutral interrupt routine (msx/equ.inc NIM_TAB), from here to the game's next own one: every restart passes
; here with the interrupts off, before anything turns them on
nim_fx: call fx_far             ; (msx/cold_far.asm x_vdp_tb's: the V9990's part of a restart, A and HL set there)
nim_on: ld hl,NIM_TAB
        ld de,NIM_TAB+1
        ld bc,256
        ld (hl),NIM_VEC
        ldir
        ld hl,nim_rom
        ld de,NIM_RUN
        ld bc,16
        ldir
        ld a,NIM_TAB/256
        ld i,a
        im 2
        ret
nim_rom:                        ; (at NIM_RUN: R#15 is 0 here, as the BIOS's routine needed it; IE1 and the V9990's are off)
        push af
        in a,(VDP_CTRL)
        pop af
        ei
        ret
nim_r1: ds NIM_VEC*257-NIM_RUN-(nim_r1-nim_rom), 0
        jp NIM_RUN              ; (at NIM_VEC x 257)
nim_r2:
        if (nim_r2-nim_rom != 16) | (NIM_VEC*257+3 != NIM_TAB) | (NIM_RUN+16 != NIM_TAB)
        error "msx/far19.asm: the neutral interrupt routine is not the 16 bytes under its table"
        endif
        endif
