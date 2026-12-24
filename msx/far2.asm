; msx/far2.asm: the second far bank (FAR2_BANK: tools/mkrom.py's second --far), mapped at A000h while
; its code runs, as msx/far.asm: the game's flow around the stage (docs/PORT_PLAN.md, "The game's
; flow"): PLAYER 1 READY? and the shutter's opening, the stage's end and the game over, then back to
; the title (msx/far3.asm's front) through restart (msx/game.asm). Its jump table first, in msx/equ.inc's order
; (mkrom checks it). The code that calls the sound's init (fx_restart) stays under B800h: with bank 3Fh
; at 9000h the MSX Pico+ answers B800h-BFFFh with the SCC's registers.
        include "main_labels.inc"
        org FAR_AT
x_unused:    ret                 ; (FAR_AT: msx/far3.asm's front)
             nop
             nop
j_st_open:   jp x_st_open
j_flow_go:   jp x_flow_go
j_ed_clr:    jp x_ed_clr
j_game_init: jp x_game_init
j_camv_dec:  jp x_camv_decide
j_camv_app:  jp x_camv_apply
j_v_rows:    jp x_vrows
j_camv_rdy:  jp x_camv_ready
j_lift_tick: jp x_lift_tick
j_lift_go:   jp x_lift_go
j_cad_far:   jp x_cad_set        ; (P7: main's picture ticks, at the bank's end)
j_st_after:  jp x_st_after       ; (maps 2-7: the tick after the round's gun draw)
j_bn_fgnext: jp fg_next          ; (F6: the bonus round's end, msx/far9.asm: the next round)
        if 1-M6_ON              ; (M6_ON 1: msx/far29.asm j29_rs, TB134b)
j_rs_clr:    jp x_rs_clr         ; (F7s3: restart's clear, msx/game.asm)
        endif
        include "camlocks.inc"  ; (the camera's locks by map: tools/mkrom.py)

        include "gameinit_far.asm"
        include "bike_ram.inc"  ; (the mover's box drawn: vscroll_far.asm's vm_trim, F5a's a8)
        include "vscroll_far.asm"
        if M7_ON                ; (F12a) the lifts in FAR29 (msx/far29.asm j29_lfi, j29_lft, j29_lfg): FAR2 has no room for
x_lift_init:                    ; map 7's lifts and camera locks (8,288 B with them). Stubs through msx/isr.asm fx_far
        ld a,FAR29_BANK         ; (about 250 T a call: the lifts' tick, every map, in M7_ON 1 builds only)
        ld hl,FAR_AT+12         ; (msx/far29.asm j29_lfi)
        jp fx_far
x_lift_tick:                    ; (F12a2) the far call only with map 4's arrest (ar_joy) or lifts (lf_n): elsewhere
        ld a,(ar_joy)           ;   main's own path (msx/lift_far.asm x_lift_tick to lt_go's ret z), the same six
        or a                    ;   instructions and T-states, so the maps without lifts keep main's pace (F12a's x_n5)
        jr z,xlt_go
        jr xlt_far
xlt_go:
        ld a,(lf_n)
        or a
        ret z
xlt_far:
        ld a,FAR29_BANK
        ld hl,FAR_AT+15         ; (j29_lft)
        jp fx_far
x_lift_go:                      ; (F12a2) not riding (r_f236 bit 4 clear): main's lfg_walk here (NZ, A = r_f236 | 1),
        push ix                 ;   the same instructions and T-states; riding: the far call
        call xlg_lfg
        pop ix
        ret
xlg_lfg:
        ld a,(r_f236)
        bit 4,a
        jr z,xlg_walk
        ld a,FAR29_BANK
        ld hl,FAR_AT+18         ; (j29_lfg)
        jp fx_far
xlg_walk:
        or 1
        ret
        else
        include "lift_far.asm"
        include "lifts.inc"     ; (the lifts by map: tools/mkrom.py)
        endif

; --- the stage's clear (msx/ed209.asm's phase 3, through msx/robocop.asm clear_far2), from the silence
; after ED-209 has gone: RoboCop's state 5 (he holsters his gun), the sounds, the shutter
x_ed_clr:                       ; on the arcade's time, whatever the ticks (an MSX2 runs some 20 a second
        ld a,(st_map)           ; (F7h4) map 4: its own end, the arrest (msx/far12.asm), FAR12 at A000h; its
        cp 4                    ; return goes to clear_far2's caller, which maps FAR back
        jr nz,ecl_m
        ld hl,ar_tick
        ld a,FAR12_BANK
        jp kb_map
ecl_m:
        ld a,(vbl_count)        ; here): clr_vt the VBLs since the silence, the events of ecl_tab in
        ld hl,clr_vl             ; turn (clr_ev the next)
        ld b,(hl)
        ld (hl),a
        sub b
        ld e,a
        ld d,0
        ld hl,(clr_vt)
        add hl,de
        ld (clr_vt),hl
        ld a,(r_state)          ; his holster's step (msx/robocop.asm st_end): a frame every 8 VBLs
        cp 5                    ; from VBL 7 (the arcade's 2784), $47 from VBL 127 on
        jr nz,ecl_ev
        ld de,7
        or a
        sbc hl,de
        jr c,ecl_ev
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,h
        or a
        ld a,15
        jr nz,ecl_w
        ld a,l
        cp 15
        jr c,ecl_w
        ld a,15
ecl_w:
        ld (r_walk),a
ecl_ev:
        ld a,(clr_ev)
        ld l,a
        add a,a
        add a,l
        ld e,a
        ld d,0
        ld hl,ecl_tab
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld hl,(clr_vt)
        or a
        sbc hl,de
        pop hl
        ret c                   ; (not yet)
        ld a,(hl)
        or a
        jr nz,ecl_s
        ld a,(r_state)          ; his state 5 from the ground only: in the air or knocked back he lands
        or a                    ; first
        ret nz
        call st_end_go
        jr ecl_n
ecl_s:
        cp 0FFh
        jr z,ecl_end
        if V9K                  ; (m2r5) the sound, and with the jingle $3B the V9990's STAGE CLEAR (ecl_v9, at this bank's
        call ecl_v9             ; end: the same 3 bytes here, so that nothing run before ED_PH 3 moves)
        else
        call sfx
        endif
ecl_n:
        ld hl,clr_ev
        inc (hl)
        jr ecl_ev
ecl_end:
        ld a,FL_CLEAR
        ld (flow),a
        ld a,4
        ld (ED_PH),a
        ret
ecl_tab:                        ; the clear's events: the VBL after the silence (the arcade's frame 2777,
        dw 4                    ; control frames), then 0 his state 5, FFh the shutter, else a sound
        db 0                    ; (task_02; MAME, build/mame/player: his state 2781, the holster's
        dw 84                   ; frames from 2784, $4A 2861, $4C 2909, $3B 3001, the shutter 3331)
        db 04Ah
        dw 132
        db 04Ch
        dw 224
        db 03Bh
        dw 554
        db 0FFh
st_end_go:                      ; state 5 from now (msx/robocop.asm st_end; the fixed code's until room
        ld a,5                  ; r2); the enemies, their bullets and the spawns wait (r_seq 2: as while he
        ld (r_state),a          ; draws his gun; the arcade has none left by then, the port's
        xor a                   ; one-at-a-time queue may)
        ld (r_f236),a
        ld (r_f237),a
        ld (r_walk),a
        ld (r_walk2),a
        ld a,2
        ld (r_seq),a
        ld a,8
        ld (r_dir),a
        ret

; --- back to the title (the stage's end, the game over): the chips silent, the line interrupt off, the
; display off, IM 1 (the BIOS's interrupt routine, as at power-on, while restart sets things up again)
fx_restart:
        xor a                   ; (the front's mode: the attract)
fx_restart_m:                   ; (A = the front's mode)
        ld (fx_tmode),a
        di
        if M7_ON                ; (F12c19) map 7's end: the tune's state (SNDR but the banks) kept in SND_KEEP before
        ld a,(st_map)           ; snd_init clears it; msx/far13.asm x_ending takes it back, so $39 plays on through the
        cp 7                    ; ending's black until its $33, as in the arcade (f12c18.md section 5)
        jr nz,fxr_k
        ld hl,SNDR+2
        ld de,SND_KEEP
        ld bc,SNDR_END-SNDR-2
        ldir
fxr_k:
        endif
        ld a,SND_BANK
        call map8
        call snd_init
        ld a,SPR_BANK           ; (the SCC's registers away from B800h-BFFFh: the MSX Pico+)
        call map8
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: R#0 its own, no line interrupt;
        ld a,(RG0SAV)           ; R#1 untouched
        else
        ld a,006h               ; R#0: G4, no line interrupt
        endif
        out (VDP_CTRL),a
        ld a,080h+0
        out (VDP_CTRL),a
        if V9K == 0             ; (K3g) the V9990 edition's V9958 keeps the boot's message: its R#1 (the display on, its VBL)
        ld a,022h               ; R#1: the display off, the VBL interrupt
        out (VDP_CTRL),a
        ld a,080h+1
        out (VDP_CTRL),a
        endif
        ld a,(TB_KIND)          ; (TRB1) a Z80 turbo: the standard clock from here, before the S#1 read and its
        and 3                   ; S1_GAP turns (counted at 3.58 MHz); the game's routines' exits keep it (TB_MODE 1)
        jr z,fxr_tb
        ld a,1
        ld (TB_MODE),a
        out (041h),a
fxr_tb:
        ld a,1                  ; S#1 read (a line interrupt pending: acknowledged; then S1_GAP turns, the
        out (VDP_CTRL),a        ; Hotbit's 21/29 us), S#0 too
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        ld b,S1_GAP
fxr1:
        djnz fxr1
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        im 1
        ld a,(fx_tmode)
        add a,a
        ld b,a
        ld a,(cpu_r8)
        or b
        jp restart

; --- the stage's end and the game over (the main loop, flow set): never returns
x_flow_go:
        if V9K
        ld a,(flow)             ; (K10b) a game over: release 1.0.0's fg_over on the V9990 (msx/v9k/v9boot.asm v9b_over:
        cp FL_OVER              ; his last picture held, black, GAME OVER), then the record (msx/far15.asm bt_over: the
        jr nz,xfg_v0            ; name entry when the score is at least the tenth's, then the attract)
        ld a,4                  ; (the continue's tune, as release 1.0.0's)
        ld (mus_q),a
        ld a,FAR30_BANK
        ld hl,FAR_AT+12
        call fx_far
        ld a,FAR15_BANK
        ld hl,bt_over
        jp kb_map
xfg_v0:
        ld a,FAR34_BANK         ; (m2r) a round's end: msx/v9k/v9flow.asm fl_go (FAR34, never back): the closing shutter
        ld hl,FAR_AT+3          ; with its $30 (msx/v9k/v9boot.asm v9b_eclose, as before), then map 1's clear text, map 2's
        call fx_far             ; set and round 2's intro on the V9990, round 2 through restart (st_carry: the score, the
        if D4_ON                ; lives, the round, the energy); map 2's end: the front, as before. The block's old room
        ds 23,0                 ; (38 bytes) kept: what follows keeps its place (map 1's zero cost); (r6) 7 of it are the 6 key's
        else                    ; (msx/gameinit_far.asm)
        ds 30,0
        endif
        endif
        ld a,(flow)
        cp FL_OVER
        jp z,fg_over
        if M7_ON                ; (F12c16) map 7's end (msx/kid27e.asm, end state 7): the ending (round 10) at once, without
        ld a,(st_map)           ; the jingle, the shutter, the clear's text and points (stage_award_codes: 00 for map 7;
        cp 7                    ; V MAME run6: $C0 at 5195, then only the ending's tune $33 at 5273)
        jr z,fg_next
        endif
        ld b,30                 ; the stage cleared (ED-209 gone): the jingle's end first, 30 VBLs at
fgd3:                           ; most (its PCM has the effects' one slot: at 60 Hz it still has 10
        ld a,(pcm_on)           ; VBLs to play at the arcade's shutter, where the arcade's own, the
        or a                    ; YM3812's, plays under the shutter's sound)
        jr z,fgd4
        push bc
        call fx_vbl
        pop bc
        djnz fgd3
fgd4:                           ; (F7t2b: the sprites stay, fx_close takes their rows with the shutter's)
        ld a,030h               ; the shutter's closing with its sound ($30, the arcade's control frame
                                ; 3331), then black; the clear's text (b6g: stage_text, msx/rtext.asm, from
        call sfx                ; the closing's frame + 6), a frame more, black (the display off at the
        call fx_close           ; restart, at once after a VBL); the clear's points, then the next round
        ld a,(vbl_count)
        ld (rt_t0),a
        call fx_unscroll
        ld a,FAR7_BANK
        ld hl,rt_stage7
        call far_go
        ld b,2
        call fx_waitn
        call stage_award
fg_next:                        ; the next round (round_table): rounds 3 and 6, the bonus rounds (F6, F9:
        ld hl,st_round          ; msx/far9.asm, the front's mode 3), the ending, or a map not converted yet passed
        inc (hl)                ; over for now (the title after the last); a map through restart, the score,
        ld a,(hl)               ; lives and round carried (st_carry)
        cp 11
        jp nc,fx_restart
        call round_map
        inc a                   ; (F9) map FFh: rounds 3 and 6 only (round_table $3EE2), both the same bonus
        jr nz,fgn0              ; round, round 3's code and data (the arcade's $12B2E reads no round byte)
fgn_b:
        ld a,3
        jr fgn_go
fgn0:
        dec a
        cp 8                    ; (F13a) map 8, round 10: the ending (msx/far13.asm), in the front's mode 3 too
        jr z,fgn_b
        jr nc,fg_next
        ld e,a                  ; (st_tab's columns 0: not converted yet)
        ld d,0
        ld hl,st_tab-ST_LEN
        ld b,ST_LEN
fgn1:
        add hl,de
        djnz fgn1
        ld a,(hl)
        or a
        jr z,fg_next
        ld a,2                  ; (the front's mode 2: the next round)
fgn_go:                         ; (the arcade also carries the energy and
        push af                 ; the maximum here, $3BF8 $FFB242/3 -> $FFB219/A: UX1b, x_rs_clr keeps
        ld hl,score             ; r_energy and r_emax in the front's modes 2-3)
        ld de,st_carry
        ld bc,4
        ldir
        ld a,(lives)
        ld (de),a
        inc de
        ld a,(st_round)
        ld (de),a
        pop af
        jp fx_restart_m

stage_award:                    ; the clear's points ($3BCC: maps 1-6 10,000, 20,000, 40,000, 30,000,
        ld a,(st_map)           ; 50,000, 60,000; map 7 none) into the score's 100,000s and 10,000s
        ld e,a                  ; (its second BCD byte; the highest digits first)
        ld d,0
        ld hl,award_tab-1
        add hl,de
        ld a,(hl)
        ld hl,score+1
        add a,(hl)
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        adc a,0
        daa
        ld (hl),a
        ret
award_tab:
        db 01h, 02h, 04h, 03h, 05h, 06h, 00h
fg_over:                        ; no life left. The arcade (one life, continues with coins) then shows
        ld a,4                  ; CONTINUE?, INSERT COIN and a count over the scene, and with no coin
        ld (mus_q),a            ; its attract; without coins here: his last frame held 2 s, the stage's
        ld b,120                ; shutter closing, the arcade's GAME OVER record (palette 0: green with
        call fx_waitn           ; its shadow) centred on black for 4 s, then the title
        call fx_nospr
        ld a,030h
        call sfx
        call fx_close           ; (the continue's tune, $3C, from the death's end: tune 4, 3 s)
        call fv_top             ; (the vertical maps: the play field's top line back to VIEW_Y)
        ld hl,tx_on             ; GAME OVER's edge as on map 1 (msx/far4.asm x_tx_on: the screen black)
        call far4_go
        call fx_unscroll
        ld b,2
        call fx_waitn
        ld hl,tx_gameover
        ld de,VIEW_Y
        xor a
        call txt_draw
        ld b,240                ; (F13b) then the record if the score is at least the tenth's, its name entry
        call fx_waitn           ; and the title, or the title (msx/far15.asm bt_over: the arcade's $3CA2)
        ld a,FAR15_BANK
        ld hl,bt_over
        jp kb_map

; --- PLAYER 1 READY? and the shutter's opening. The arcade (build/mame/startfx, its frames from
; power-on with the coin at 200 and the start at 260): READY? shown 777-849, black, the stage's clock
; started with its sound $30 at 859 (time_init, $26E6), the shutter's lines 861-919, stage 1's tune
; at 922. x_st_prep (msx/game.asm, before isr_install: the display off, the BIOS's interrupt; the
; stage drawn in page 0, the V9938's next page not yet built): the picture kept in page 1, page 0
; black with the texts; the split's routine turns the display on once installed.
x_st_prep:
        ld a,(st_carry+5)       ; (the next round: the lives carried)
        or a
        ld a,(st_carry+4)
        jr nz,stp0
        ld a,LIVES
stp0:
        ld (lives),a
        xor a                   ; (the clock still: time_init has set it running)
        ld (t_run),a
        ld a,(is9958)           ; the VBL's registers before the first tick: V9938 R#2 page 0 and R#18 0
        or a                    ; (camera 0); V9958 R#26 and R#27 0 (cur_a, cur_b as zeroed)
        jr nz,sto1
        ld a,01Fh
        ld (cur_a),a
sto1:
        ld a,(st_flags)         ; (the vertical maps: fv_prep)
        rrca
        jr c,sto_v
        ld hl,VIEW_Y            ; the picture (page 0's lines VIEW_Y on: the play field and the strip)
        ld de,256+VIEW_Y        ; into page 1, the shutter's source; page 0's black
        ld b,212
        call fx_hmmm
        ld de,VIEW_Y
        ld bc,212*256+011h
        call fx_hmmv
        jr sto_t
sto_v:
        call fv_prep
sto_t:
        call vdp_wait
        ld a,(st_carry+5)       ; (the next round: its intro first, then READY?: msx/gameinit_far.asm)
        or a
        ret nz
st_ready:                       ; PLAYER 1 READY? on page 0's black
        call fx_tbase
        push de
        ld hl,tx_player1
        xor a
        call txt_draw
        pop de
        ld hl,tx_ready
        xor a
        jp txt_draw
x_st_open:                      ; (after isr_install: READY? on screen)
        if V9K                  ; (K10a) READY?, the shutter, their sound and the tune on the V9990 after the first tick
        xor a                   ; (msx/game.asm, msx/v9k/v9boot.asm v9b_open)
        ld (fx_wait),a
        ld (fx_tmode),a
        ret
        endif
        ld b,73
        call fx_waitn
        call fx_tbase           ; the texts away (lines 90-113)
        ld hl,90
        add hl,de
        ex de,hl
        ld bc,24*256+011h
        call fx_hmmv
        ld hl,tx_off            ; the map's own entry 11 (READY?'s edge was map 1's: msx/far4.asm x_tx_off),
        call far4_go            ; shown from the next VBL, before the shutter opens
        ld b,9
        call fx_waitn
        ld a,030h
        call sfx
        ld a,1                  ; (the clock runs)
        ld (t_run),a
        ld b,2
        call fx_waitn
        call fx_open
        ld b,3
        call fx_waitn
        ld a,(st_one)           ; map 1's tune now (stage_tune's step 2: no draw before the camera's $34F);
        or a                    ; the other maps' after his gun's draw (x_st_after)
        jr z,so0
        ld a,(st_tune)          ; the map's tune (stage 1's $33, the MSX's 1)
        ld (mus_q),a
so0:
        xor a
        ld (fx_wait),a
        ld (fx_tmode),a
        ld a,(is9958)           ; V9958: the ring's columns 16-17 (page 1, x 0-31) drawn again
        or a
        ret z
        ld c,16
so1:
        push bc
        ld a,c
        call v58_target
        pop bc
        push bc
        ld a,c
        call col_now
        pop bc
        inc c
        ld a,c
        cp 18
        jr c,so1
        ret

; --- maps 2-7, the tick after the round's gun draw (msx/robocop.asm st_ground: st_step 2 and the draw
; over): stage_tune's step 2 ($3B60) sends the map's tune ($38 once the boss phase has begun: none before
; the round's draw in the port) in the pass whose joystick it still clears; control from the next tick
; (step 3). MAME, round 2 (build/m2/fid2/mame/r2s; build/m2/arcade/refute/none): the draw's bit cleared
; in tick 35, the tune $35 in tick 36, the first tick that reads the joystick 37.
x_st_after:
        xor a
        ld (st_step),a
        ld (joy),a
        ld (joy_new),a
        ld a,(st_tune)
        ld (mus_q),a
        ret

; --- the shutter (MAME, frame by frame): its opening reveals every other line from the screen's
; centre out, 4 a side the first frame and 2 more each frame after, then after a frame the lines in
; between the same way; its closing takes the lines in between away from the edges in, 2 a side a
; frame, then the others the same way. Here the centre is the 212 lines' (105.5); a line A above it
; and 211 - A below. The opening copies page 1's lines (x_st_open's copy) into page 0; the closing
; fills both pages' (the V9938's two, the V9958's ring) with black. A display line A is page line
; VIEW_Y + A on maps 1 and 5; the vertical maps' play field shows page line cur_r23 + A & 255 (the ring
; under R#23) and their strip (A 200-211) page 3's HUD_Y3 + A - 200: the closing blackens it, the
; opening leaves it (x_st_prep has not touched it). Until F4's fix they took VIEW_Y + A there too: with
; the camera moved down the closing left 44 lines of the scene on black (a game over drew GAME OVER
; over them), and map 3's start (R#23 32) kept 2 lines of it over READY?.
fx_open:
        ld c,105
        call fo_phase
        call fx_vbl
        ld c,104
fo_phase:                       ; C = the set's line above the centre (then 2 less each)
        ld a,c
        ld (fx_line),a
        ld a,4
        ld (fx_wait),a
fop1:
        call fx_vbl
        ld a,(fx_wait)
        ld b,a
fop2:
        ld a,(fx_line)
        cp 212
        ret nc                  ; (past line 0)
        push bc
        push af
        call fo_cp
        pop af
        cpl
        sub 44                  ; (211 - A)
        call fo_cp
        pop bc
        ld a,(fx_line)
        sub 2
        ld (fx_line),a
        djnz fop2
        ld a,2
        ld (fx_wait),a
        jr fop1
fo_cp:                          ; A = a display line: page 1's line VIEW_Y + A (x_st_prep's copy) into
        ld e,a                  ; page 0's line shown there
        ld d,0
        ld hl,256+VIEW_Y
        add hl,de               ; HL = page 1's line
        ld a,(st_flags)
        rrca
        jr nc,foc1
        ld a,e                  ; (the vertical maps: cur_r23 + A & 255; their strip stays)
        cp PLAY_H
        ret nc
        ld a,(cur_r23)
        add a,e
        ld e,a
        jr foc2
foc1:
        push hl
        ld hl,VIEW_Y
        add hl,de
        ex de,hl
        pop hl
foc2:
        ld b,1
        jp fx_hmmm

fx_close:
        call fc_ys              ; (F7t2b) the sprites shown, their rows going with the shutter's lines
        ld c,104
        call fc_phase
        ld c,105
        call fc_phase
        jp fx_nospr
fc_phase:                       ; C = the set's line above the centre (the last to go; from C mod 2 up)
        ld a,c
        ld (fx_src),a
        and 1
        ld (fx_line),a
fcp1:
        call fx_vbl
        ld b,2
fcp2:
        push bc
        ld a,(fx_line)
        push af
        call fc_line
        pop af
        cpl
        sub 44
        call fc_line
        pop bc
        ld a,(fx_src)
        ld c,a
        ld a,(fx_line)
        cp c
        ret z
        add a,2
        ld (fx_line),a
        djnz fcp2
        jr fcp1
fc_line:                        ; A = a display line: black in pages 0 and 1 where it shows (the
        ld e,a                  ; vertical maps: their strip's line in page 3)
        ld d,0
        ld a,(st_flags)
        rrca
        jr nc,fcv1
        ld a,e
        cp PLAY_H
        jr nc,fcv3
        ld a,(cur_r23)
        add a,e
        ld e,a
        jr fcv2
fcv3:
        ld hl,HUD_Y3-PLAY_H
        add hl,de
        ex de,hl
        ld bc,1*256+011h
        jp fx_hmmv
fcv1:
        ld hl,VIEW_Y
        add hl,de
        ex de,hl
fcv2:
        call fc_hide
        push de
        ld bc,1*256+011h
        call fx_hmmv
        pop de
        inc d
        ld bc,1*256+011h
        jp fx_hmmv

; --- the vertical maps' view for the shutter and the texts (F4's fix; maps 1 and 5 as before)
fv_prep:                        ; (x_st_prep, the vertical maps) the view's 200 lines from T = cur_r23 in
        ld a,(cur_r23)          ; page 0's ring into page 1's VIEW_Y on (the shutter's source, as maps 1
        ld e,a                  ; and 5's), then black; in two parts where the ring wraps
        ld d,0
        ld hl,256+VIEW_Y
        ld b,PLAY_H
        neg                     ; (256 - T: the lines before the wrap; 0 for T 0)
        jr z,fvp1
        cp b
        jr nc,fvp1
        ld b,a
fvp1:
        ld a,PLAY_H
        sub b
        push af                 ; (the second part's lines, Z: none)
        push bc
        push hl
        call fv_seg
        pop hl
        pop bc
        pop af
        ret z
        ld c,b
        ld b,0
        add hl,bc               ; page 1's next line
        ld b,a
        ld de,0                 ; page 0's line 0
fv_seg:                         ; B lines from page 0's line DE into page 1's line HL, then black there
        push bc
        push de
        ex de,hl
        call fx_hmmm
        pop de
        pop bc
        ld c,011h
        jp fx_hmmv
fv_top:                         ; (fg_over, the screen black) the vertical maps: their view's lines
        ld a,(st_flags)         ; VIEW_Y on black in pages 0 and 1, then the play field's R#23 VIEW_Y (the
        rrca                    ; VBL writes it, iv_vert): GAME OVER where maps 1 and 5 show it
        ret nc
        ld de,VIEW_Y
        ld bc,PLAY_H*256+011h
        call fx_hmmv
        ld de,256+VIEW_Y
        ld bc,PLAY_H*256+011h
        call fx_hmmv
        call vdp_wait
        ld a,VIEW_Y
        ld (nx_r23),a
        ld (cur_r23),a
        ret
fx_unscroll:                    ; the display unscrolled on page 0 (the VBL writes these: V9938 R#2 and
        xor a                   ; R#18, V9958 R#26 and R#27: R#26 0, not is9958's ID 2, which put GAME OVER
        ld (cur_b),a            ; 16 px left on the MSX2+ and the turbo R since test48)
        ld a,(is9958)
        or a
        ld a,0
        jr nz,fxu1
        ld a,01Fh
fxu1:
        ld (cur_a),a
        ret
fx_tbase:                       ; DE = the page line of display line 0 for READY?'s and GAME OVER's texts
        ld de,VIEW_Y            ; (their lines 90-113): VIEW_Y; the vertical maps: cur_r23, less 256 when
        ld a,(st_flags)         ; the texts lie past the ring's wrap (tools/mkrom.py keeps the maps' start
        rrca                    ; R#23 out of 143-165, where the wrap would cut them; GAME OVER's is VIEW_Y)
        ret nc
        ld a,(cur_r23)
        ld e,a
        cp 256-90
        ret c
        dec d
        ret

; (F7t2c) The shutter over the sprites shown (F7t2b's finding, the arcade's shutter_close $2A1A): fc_ys and fc_hide
; run in FAR24 (msx/far24.asm, FAR2 is full) through msx/isr.asm fx_far (FAR2 back after each; DE kept by both).
fc_ys:
        ld a,FAR24_BANK
        ld hl,fc_ys24
        jp fx_far
fc_hide:
        ld a,FAR24_BANK
        ld hl,fc_hide24
        jp fx_far

fx_nospr:                       ; no sprite shown: both sets' first attribute y 216, and the shown set's table B's
        ld a,FAR24_BANK         ; while the switch runs (the tick has stopped; HF1: msx/far24.asm x_fc_nospr)
        ld hl,fc_nospr24
        jp fx_far

; --- helpers
fx_vbl:                         ; the next VBL (the interrupt routine counts them); the V9938's bands
        ld a,(vbl_count)        ; of a long command go on meanwhile (vdp_busy)
        ld c,a
fv1:
        push bc
        call vdp_busy
        pop bc
        ld a,(vbl_count)
        cp c
        jr z,fv1
        ret
fx_waitn:                       ; B VBLs (0: 256)
        push bc
        call fx_vbl
        pop bc
        djnz fx_waitn
        ret

fx_hmmv:                        ; HMMV 256 x B lines of the byte C at page line DE (both pixels C's)
        push bc
        push de
        call fx_clr
        pop de
        pop bc
        ld (fx_cmd+6),de        ; DY
        ld a,b
        ld (fx_cmd+10),a        ; NY
        ld a,c
        ld (fx_cmd+12),a        ; CLR
        ld a,0C0h
        jr fx_go
fx_hmmm:                        ; HMMM 256 x B lines from page line HL to page line DE
        push bc
        push de
        push hl
        call fx_clr
        pop hl
        ld (fx_cmd+2),hl        ; SY
        pop de
        ld (fx_cmd+6),de        ; DY
        pop bc
        ld a,b
        ld (fx_cmd+10),a        ; NY
        ld a,0D0h
fx_go:
        ld (fx_cmd+14),a
        ld a,1
        ld (fx_cmd+9),a         ; NX = 256
        ld hl,fx_cmd
        jp vdp_cmd
fx_clr:
        ld hl,fx_cmd
        ld b,15
fcl1:
        ld (hl),0
        inc hl
        djnz fcl1
        ret

; HL -> a text record (front.inc, tools/msxfront.py: x / 2, its line, its width in bytes, 8 rows);
; DE = the page line of its line 0 (0-1023); A = 0 written as it is, 1 its 0 nibbles keep the picture
; (each row read into TXT_BUF, merged, written back: the game over's text over the scene; the buffer
; is the map's RAM, the stage over by then, or the title's)
txt_draw:
        ld (fx_tmode),a
        ld c,(hl)               ; C = x / 2
        inc hl
        ld a,(hl)
        inc hl
        ld b,(hl)               ; B = the width
        inc hl
        push hl
        ld l,a
        ld h,0
        add hl,de
        ex de,hl                ; DE = the page line
        pop hl
        ld a,8
td1:
        push af
        push bc
        push de
        push hl
        call td_row
        pop hl
        pop de
        pop bc
        ld a,l
        add a,b
        ld l,a
        jr nc,td2
        inc h
td2:
        inc de
        pop af
        dec a
        jr nz,td1
        ret
td_row:                         ; DE = the page line, C = x / 2, B = the width, HL -> the row's bytes
        push hl
        call line_addr          ; A, HL: the VRAM address
        ld (fx_addr),hl
        ld (fx_addr+2),a
        ld a,(fx_tmode)
        or a
        jr z,tdr_w
        push bc
        ld a,(fx_addr+2)
        di
        out (VDP_CTRL),a        ; the reading address (the interrupts off for each pair only: msx/vdp.asm
        ld a,08Eh               ; vram_ati)
        out (VDP_CTRL),a
        ei
        ld a,l
        di
        out (VDP_CTRL),a
        ld a,h
        and 03Fh
        out (VDP_CTRL),a
        ei
        ld hl,TXT_BUF
        ld c,VDP_DATA
        inir
        pop bc
        pop hl                  ; HL -> the text, DE -> the buffer
        push bc
        ld de,TXT_BUF
tm1:
        ld a,(hl)
        or a
        jr z,tm4                ; (both pixels the picture's)
        ld c,a
        push bc
        ld a,(de)
        ld b,a
        ld a,c
        and 0F0h
        jr nz,tm2
        ld a,b
        and 0F0h
        or c
        ld c,a
tm2:
        ld a,c
        and 00Fh
        jr nz,tm3
        ld a,b
        and 00Fh
        or c
        ld c,a
tm3:
        ld a,c
        ld (de),a
        pop bc
tm4:
        inc hl
        inc de
        djnz tm1
        pop bc
        ld hl,TXT_BUF
        push hl
tdr_w:
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: no text into VRAM
        pop hl
        ret
        endif
        ld hl,(fx_addr)
        ld a,(fx_addr+2)
        call vram_ati
        pop hl
        ld c,VDP_DATA
        otir
        ret
line_addr:                      ; DE = a page line (0-1023), C = x / 2 -> A = A16-A14, HL = A13-A0
        ld a,e                  ; (BC, DE kept)
        and 07Fh
        srl a                   ; (E bit 0 into the carry)
        ld h,a
        ld a,0
        rra
        or c
        ld l,a
        ld a,d
        add a,a
        bit 7,e
        ret z
        inc a
        ret

        include "flow.inc"
        include "isrfar.asm"


; --- P7 (docs/FULL_PORT_PLAN.md 8.4, robocop2's D2; F7u): a picture's ticks, from main's wait_tick: A = the
; VBLs the last pass took (2 on). A tick is 2 VBLs at 50 and 60 Hz: tk_left = the VBLs / 2, so that a machine
; whose pictures take N VBLs runs the game at its full pace with pictures of N/2 ticks. The odd VBL is carried
; (tk_n) while the bursts run their plans out: pictures of 3 VBLs alternate 1 and 2 ticks (the old rule, 1 under
; 4 VBLs and 2 from 4, held them at one: two thirds of the pace, F7s3). A burst cut by tk_more (the camera's
; step or the V9938's page build), held by tick or ended by the flow drops it. The caps: CAD_MAX (4), CAD_ONE (3)
; in map 1 (CAD12, the user's CAD1 and CAD2: 3 and 2 before), CAD_B4 (2) in map 4's boss fight (the V9990 edition: in its whole round); tk_more checks each tick
; after a burst's first, so the V9958 ring's margin and the V9938's page hold a tick at a time whatever the cap; ticks over a cap are lost, as the arcade's
; late frames. tools/mkrom.py --cad MAX,ADAPT,DOWN,ONE[,B4] (ADAPT and DOWN unused since F7u). wait_tick waits 2
; VBLs at least: A >= 2, a tick at least. The burst's latches cleared: the muzzle flash held for its picture
; (r_flh, msx/robosprites.asm), the enemies' hit flashes (DR_FLASH, ORed by msx/budget.asm en_prep). CAD 1,8,5,1
; runs a tick a picture through this code (the control build).
x_cad_set:
        ld c,a
        ld hl,tk_n              ; (the odd VBL carried)
        ld a,(tk_left)          ; (0: the last burst ran its plan out; OR clears the carry)
        or a
        ld a,c
        jr nz,cs_half
        add a,(hl)              ; (9 bits: RRA takes the carry in)
cs_half:
        rra                     ; the ticks due; the odd VBL into the carry
        ld b,a
        ld a,0
        rla
        ld (hl),a
        ld c,CAD_MAX
        if CAD_ONE < CAD_MAX
        ld a,(st_one)           ; (map 1)
        or a
        jr z,cs_n1
        ld c,CAD_ONE
cs_n1:
        endif
        if (CAD_B4 < CAD_MAX) | V9K     ; (jy7: there whatever CAD_B4 is in the V9990 edition: maps 1 and 2 run test ROM 54's bytes)
        ld a,(st_map)           ; (F7s1) map 4's boss fight (ED_PH on): at most CAD_B4 (2), so that no picture waits for
        cp 4                    ; three of its long ticks
        jr nz,cs_nb4
        if V9K                  ; (jy10) the V9990 edition: the whole of map 4's round, the street too (Makefile CAD says why);
        ld c,CAD_B4             ; in the room of the fight's test, so that maps 1 and 2 keep their bytes at their places
        jr cs_nb4
        ds 4,0
        else
        ld a,(ED_PH)
        or a
        jr z,cs_nb4
        ld c,CAD_B4
        endif
cs_nb4:
        endif
        ld a,b
        cp c
        jr c,cs_lo
        ld b,c
cs_lo:
cs_set:
        ld a,b
        ld (tk_left),a
        xor a
        ld (r_flh),a
        ld (db_blk+DR_FLASH),a
        ld (db_blk+DB_LEN+DR_FLASH),a
        ld c,a                  ; the pace (V9938; the V9958's b_state is always 0): the next picture a
        ld a,(b_state)          ; VBL later (tk_x 1) while a page is built (b_state 1-2) and the camera's
        dec a                   ; step brings it within PACE_D px of the shown page's edge, so that the
        cp 2                    ; game slows before the edge instead of holding there for the build
        jr nc,cs_px             ; (test90's walk and stop on the MSX2)
        ld a,(cam_step)
        or a
        jr z,cs_px
        ld b,a
        ld hl,(cam_x)
        ld de,(d_base)
        or a
        sbc hl,de               ; (L: -8..7 in the shown page)
        ld a,l
        bit 7,b
        jr nz,cs_pl
        neg                     ; (the room to the edge: right 7 - L, left L + 8; C = 1 under PACE_D)
        dec a
cs_pl:  add a,8-PACE_D
        rla
        rl c
cs_px:  ld a,c
        ld (tk_x),a
        ret

; --- restart's clear: msx/rsclr_far.asm (TB134b: FAR29's in M6_ON 1 builds, msx/far29.asm j29_rs, for FAR2's room)
        if 1-M6_ON
        include "rsclr_far.asm"
        endif

        if V9K                  ; (m2r5, 2026-12-13) STAGE CLEAR on the V9990 (msx/v9k/v9text.asm sc_arm, FAR34)
ecl_v9:                         ; (x_ed_clr's events, ED_PH 3 on) A = an event's sound: sfx, then with the jingle $3B (the
        push af                 ; arcade's end state 3, $9A50: text $D and $3B at once) STAGE CLEAR armed on the V9990
        call sfx
        pop af
        cp 03Bh
        ret nz
        ld a,(st_map)           ; the closing's set-up (map 1's: FAR30's v9b_eclose: the picture into D, the shown sprites
        ld de,ECL_V9S           ; on masked cells) takes ECL_V9S VBLs before its $30 and first rows; the shutter's event
        dec a                   ; (FFh, VBL 554) comes that much earlier, so that the $30 falls on the arcade's frame
        jr z,ecl_v9s            ; (3331: VBL 554). The picture is still by then (his holster's step ends at VBL 127)
        ld e,ECL_V9S2           ; (EQ1) and round 2's (msx/v9k/v9text.asm m2_eclose), round 5's (msx/v9k/v9shut4.asm sh_end):
        dec a                   ; test ROM 59 closed them 21 and 13 VBLs after the arcade's moment. Round 4's end is the
        jr z,ecl_v9s            ; arrest, with a clock of its own
        ld e,ECL_V9S5
        dec a
        jr nz,ecl_v9a
ecl_v9s:
        ld hl,(clr_vt)
        add hl,de
        ld (clr_vt),hl
ecl_v9a:
        jp x_ecl_v96              ; (oc2: round 8's, at the bank's end, so that what the closed rounds run of this bank stays at its place)
        ds 5, 0
ECL_V9S:   equ 28               ; (m2r5) the set-up took 25 VBLs in TLE and 27 in KRGF (the shown sprites), the $30 a VBL
                                ; later: its $30 330 VBLs after the jingle, as the arcade's 3001 -> 3331, within 2 VBLs
ECL_V9S2:  equ 20               ; (EQ1) map 2's and map 3's: their $30 329 VBLs after the jingle on the course to each round's end (the event
                                ; waits for a game's tick, 2-3 VBLs)
ECL_V9S5:  equ 13
        endif
        if FAROUT21             ; (oc0) FAR21's one routine that every map's row jobs run (msx/vscroll_far.asm lv_trim)
cgt_jp: jp x_cg_trim
        include "cagetrim.asm"
        endif
        if D4_ON
x_gi_d7:  bit 7,a                 ; (msx/gameinit_far.asm) (om2) the 7 key: round 7 (the OMNI headquarters, map 5), its text first
        ld b,7
        jr z,gi_d71
        ld a,1                  ; (oc2) the 8 key (the matrix's row 1, bit 0): round 8 (OMNI's own building, map 6), its text first
        call kb_row
        ld b,8
        rrca
        jr nc,gi_d71
        inc b                   ; (ot2) the 9 key (bit 1): round 9 (the OMNI tower, map 7)
        rrca
        jp c,x_gi_d0
gi_d71: jp gi_d43
        endif
        if V9K
x_ecl_v96:                        ; (x_ed_clr, at the jingle) (oc2) map 6's $30 as the arcade's, 327 frames after the jingle (step oc1's n8e: 469 -> 796);
        ld a,(st_map)           ; without this 342. (Round 7's comes 351 after it: a closed round)
        cp 6
        jr nz,ecl_v97
        ld hl,(clr_vt)
        ld de,ECL_V9S8
        add hl,de
        ld (clr_vt),hl
ecl_v97:
        ld a,FAR34_BANK
        ld hl,FAR_AT+24
        jp fx_far
ECL_V9S8:  equ 14
        endif
        if V9K
ml_src:                         ; (ot0; msx/gameinit_far.asm map_load) HL -> the map's row table: 8000h, or behind the spawn list that stands first in the same bank
        ld hl,(st_mbank)        ; (tools/mkrom.py --joined); A, DE spent, BC kept. L = its grid's bank, H = its list's (st_sbank)
        ld a,h
        cp l
        ld hl,08000h
        ret nz
        ld a,(st_sn)            ; 17 bytes a record, as msx/enemies.asm sp_rec takes them
        ld e,a
        ld d,l
        ld l,a
        ld h,d
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        set 7,h
        ret
        if (st_sbank-st_mbank-1) | (SPAWN_LEN-17)
        error "msx/far2.asm ml_src: the two banks side by side in the stage's row, 17 bytes a record"
        endif
        endif
        if D4_ON
x_gi_d0:                        ; (ote) the 0 key (the matrix's row 0, bit 0): the ending alone, as round 10 (msx/far9.asm x_bonus), like the 3 key's range
        xor a
        call kb_row
        ld b,10
        rrca
        jp c,gi_d4
        jp gi_d41
        endif
