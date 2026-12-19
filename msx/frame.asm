; msx/frame.asm (included by msx/game.asm): the frame: the logic's ticks, a tick every second VBL, and
; the picture that shows the last of a burst of them (P7: 1-4 ticks a picture, msx/game.asm main).

; --- the frame
wait_tick:                      ; feed the VDP until two VBLs have passed since the last picture's first
        call feed_step          ; tick and its display update is on screen: A = those VBLs, the last
        ld a,(ED_PH)            ; picture's time (msx/far2.asm x_cad_set: the next one's ticks)
        dec a                   ; (ED-209 coming: its cells in the idle time, a line a call: msx/ed209.asm
        jr nz,wt1               ; x_ed_idle)
        ld a,FAR_BANK
        call mapa
        call ed_idle
wt1:
        if V9K == 0
        ld a,(show_pending)
        or a
        jr nz,wait_tick
        endif
        ld a,(tk_x)             ; (2 VBLs a picture at least, 3 at x_cad_set's pace: msx/far2.asm)
        add a,2
        ld c,a
        ld a,(last_tick)
        ld b,a
        if V9K                  ; (K3e) the V9990 edition: paced by the V9990's frames (V9_VBL, its VI's count,
        ld a,(V9_VBL)           ; msx/v9k/v9r.asm v9_irq); the V9958 shows no picture, so none to wait for
        else
        ld a,(vbl_count)
        endif
        sub b
        cp c
        jr c,wait_tick
        add a,b                 ; (the same read of vbl_count)
        ld (last_tick),a
        sub b
        ret

cad_set:                        ; A = the VBLs the last picture took: this picture's ticks into tk_left
        ld b,a                  ; (msx/far2.asm x_cad_set, P7)
        ld a,FAR2_BANK
        call mapa
        ld a,b
        jp cad_far

tick:                           ; a picture's first tick: NZ held, no tick (V9938: while the page the
        ld a,(is9958)           ; camera needs is still being built the game holds its tick, robocop2's
        or a                    ; cam_lock: RoboCop never runs ahead of the picture to be thrown back
        jr nz,tk_go             ; when the camera catches up)
        call cam_ready38
        ret nz
tk_go:                          ; a logic tick, Z (P7: one a picture, or 2-3 when the pictures are slow;
        call hud_clock          ; the picture shows the last: msx/game.asm main) (TM1: the TIME, a second each 29 ticks)
        call camera_apply
        call read_input
tk_lf:  call lift_w             ; the lifts (task_1B, before his tick: msx/lift_far.asm; jy5: on map 4 J4_LF's, the explosions'
                                ; step first)
        call robocop
        if V9K
tk_pk:  call pk_tick            ; (K3k) his punch's spark (player_spark, the end of his task)
        endif                   ; (jy5: on map 4 a call of J4_PK here, his shots' move with it, as task_0d's place before
                                ; the objects' task_19; tk_sm's call off then: msx/v9k/v9gate4.asm r4_on; no byte changed)
        if V9K == 0             ; (K3e: the V9990 build feeds the V9958 only in wait_tick's idle time)
        call feed_step          ; (the VDP fed between the tick's stages too: the V9938's page builds,
        endif                   ; the play-field objects' jobs, a command at a time)
        call eb_update
        if V9K == 0
        call feed_step
        endif
        call en_update          ; the spawn list and the enemy's tick (task_07, task_19)
        if MAGNETS | (LAB == 85) | (LAB == 84)  ; (UX1a: MAGNETS, tools/mkrom.py --mag; F7t1h: lab 84 the magnets without the presses)
        ld a,(cpu_r8)           ; (TM1) the R800 only: on the Z80 machines map 4 has no magnets and plays as before (the
        or a                    ; user, 2026-11-28: "somente no Turbo-R eles irao existir")
        jr z,tk_nm
        ld a,FAR14_BANK         ; (F7t1e, lab 85) map 4's magnets, after the spawner (msx/far14.asm x_mg_tick; fx_far keeps
        ld hl,mg_tick           ; the bank at A000h, as msx/isr.asm's mg_w did)
        call fx_far
tk_nm:
        endif
        if V9K == 0
        call vpoll              ; (b6i: the van's VDP work between the long stages)
        endif
        call fo_tick            ; the play-field objects whose picture changed (field.asm)
        call cr_tick            ; the crates (crates.asm, run from RAM)
        if V9K == 0
        call vpoll
        endif
        call edt                ; ED-209 (msx/ed209.asm, the far bank)
        call map_end            ; (a map without its boss yet: its end)
        if V9K == 0
        call feed_step
        endif
        if TAGSPR
        call tag_energy
        endif
tk_sm:  call shots_move
        if V9K == 0
        call feed_step
        endif
        call an_update          ; the props' animated cell (stage 1's police car's light)
        call gun_ask
        call camera_decide
        xor a
        ret

gun_ask:                        ; map 1's gun draw: its state 0 (t02_map1 $952A) asks it at the tick's end, once the
        ld a,(r_gun)            ; camera's x is $34F and he has no gun, whatever his state (K3q: MAME's he and the
        ld hl,r_seq             ; objects still move in that tick); he draws it from the next tick's state 0
        or (hl)                 ; (player_st0 $17BBC: msx/robocop.asm sg1 by r_seq), the objects wait from the next
        ret nz                  ; tick (task_19). The other maps draw it at the round's start (robo_init)
        ld hl,(cam_x)
        ld de,GUN_CAM
        sbc hl,de
        ret c
        inc a
        ld (r_seq),a
        ret

picture:                        ; the last tick's picture: RoboCop's composition, the sprites (the budget,
        call robo_frames_comp   ; the uploads, the SAT), the HUD's row, the display registers in nx_*
        if V9K                  ; (K3e) the V9990 edition: the V9990's picture only (msx/v9k/v9r.asm v9_pic, with
        in a,(0A8h)             ; page 0 on its RAM; this code runs from the cartridge). r_comp stays: the bullets'
        push af                 ; logic reads it. The V9958's picture (robo_sprites' budget, uploads and table,
        or 3                    ; pc_mask, hud_update, show_set) is gone: its screen keeps the set-up's message
        out (0A8h),a
        call V9R_AT+3
        pop af
        out (0A8h),a
        ret
        endif
        call robo_sprites       ; (it feeds the VDP after the budget and after his upload too)
        ld a,FAR7_BANK          ; (F5's b5) map 2's scenery pieces in front of the sprites: the set's
        call mapa               ; patterns masked where a piece is opaque (msx/pieces.asm)
        call pc_mask            ; (TM1: on the R800 it waits for map 4's magnets first, msx/pieces.asm x_pc_hold)
        call hud_update
        call feed_step
        if RBV
        call rb_drain           ; (RD2) map 5's dome robots' list ended before the picture is shown (msx/isr.asm)
        endif
        jp show_set

tk_more:                        ; Z when one more tick may run before the picture, its step shown: V9938
        if V9K                  ; (K3e) the V9990 edition: the layers take any step (no ring to wait for); (K4f) but the
        ld a,FAR24_BANK         ; crowd gate decides only right after a picture (its lines' counts are the last tick's):
        ld hl,g_moref           ; NZ while an enemy waits in a queue or a record may come in the next tick
        jp fx_far
        else
        ld a,(is9958)           ; no page being built (b_state 1-2: a burst's camera would reach the
        or a                    ; page's edge before the build and hold the game there, test90's walk
        jr nz,tm58              ; and stop on the MSX2) and the camera's page shown or built (cam_ready38:
        ld a,(b_state)          ; after a flip the next build waits for the VBL); V9958 no column being
        dec a                   ; drawn and the ring whole for the camera now (a tick moves it 6 px at
        cp 2                    ; most, the ring keeps a column more each side)
        jp nc,cam_ready38
        or 1
        ret
tm58:
        ld a,(cj_row)
        cp CJ_END
        jp nc,v58_need
        or 1
        ret
        endif                   ; (D1) the MSX2 path above is dead in the V9990 edition: assembled out (room)

cam_ready38:                    ; V9938: Z when this tick's camera step can be shown: within the page
        ld a,(st_flags)         ; (the vertical maps: both ways, msx/vscroll_far.asm)
        rrca
        jp c,camv_rdy_w
        ld a,(cam_step)         ; shown, or the next page built, or none to come (the stage's end:
        or a                    ; camera_apply waits at the edge); NZ while it is being built
        ret z
        ld e,a
        ld d,0
        ld hl,(cam_x)
        add hl,de
        ld de,(st_cam_max)
        push hl
        scf
        sbc hl,de
        pop hl
        jr c,cr1
        ex de,hl
cr1:
        ld de,(d_base)
        or a
        sbc hl,de
        ld a,l
        add a,8
        cp 16
        jr nc,cr2
        xor a
        ret
cr2:
        ld a,(b_state)
        cp 3
        ret z
        or a
        ret

; --- a map without its boss yet (st_one 0): its end, the camera at its last x and RoboCop within 40 px
; of the view's right edge, starts the stage's clear as ED-209's retreat does in map 1 (msx/far3.asm
; x_map_end since test92)
map_end:
        ld a,(st_one)
        or a
        ret nz
        ld a,(sh_a)             ; (msx/far3.asm x_map_end, the bank at A000h kept)
        push af
        ld a,FAR3_BANK
        call mapa
        call map_end_far
        pop af
        jp mapa
