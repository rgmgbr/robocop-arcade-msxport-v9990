; msx/v9k/v9boss8.asm (FAR53, in msx/v9k/v9mach8.asm; oc2, 2026-12-23): map 6's two robots, $2A v2 and $2C v2, on the V9990: the boss point, the fight's
; frame and the clear (t02_map6 $980E), msx/boss6.asm's part of the rules without that file's work on the V9938 and the V9958 (its homes, its
; loader, its jobs, its waits for them). Their logic, their hits, the touch, the voices and the ENEMY bar's choice are msx/boss6l.asm's in FAR29,
; which both editions share; their records are msx/boss6_eq.inc's B6O and C6O, in the tile cache's room (this edition has no tile cache).
;
; Nothing here waits for a picture: they are drawn from their records once a picture (step oc5).
b6_fa:  equ B6_END+1            ; 1: the round's tune fades, nobody is waited for any more (b6_wait). (The V9958's job had these bytes, B6J)
b6_wt:  equ B6_END+2            ; word: the ticks that he has stood at the boss point while somebody waited to come in
        if b6_wt+2 > E6O
        error "msx/v9k/v9boss8.asm: the wait's bytes reach the robots' flashes"
        endif
B6_WTM: equ 600                 ; 20 s of them at the most (msx/boss5.asm B5_WTM)
B6_LAST: equ 13                 ; one more than weapon 3 takes in one hit (msx/boss5.asm B5_LAST)
b6_l29: ld a,FAR29_BANK         ; HL = an entry of the logic's (msx/far29.asm: FAR_AT the spawn, +3 a tick, +6 the bar; BC spent)
        jp fx_far

x_b6_vt:
        ld a,(ED_PH)
        or a
        jr nz,b6v_on
        ld hl,(cam_y)           ; (phase 0) the boss point: the camera at y 256 and x >= 128 (the arcade's $100 and $180)
        ld de,256
        or a
        sbc hl,de
        ret nz
        ld hl,(cam_x)
        ld de,128
        or a
        sbc hl,de
        ret c
        ld a,(ED_PH+2)          ; (bm_on: a crates' explosion under way keeps its bytes, ED_PH + 2 on)
        or a
        ret nz
        ld a,1
        ld (ED_PH),a
        ld hl,0
        ld (B6Q_T),hl
        ld (b6_wt),hl
        xor a                   ; (msx/boss6l.asm b6_damage reads it: 0, their hits' flash is always asked for)
        ld (B6_END),a
        ld (b6_fa),a
        jr b6_wait              ; (oc4: the locks from the next tick on; the step decided in this one is made yet: MAME n8q 2322, 2323: 385, 387)
b6v_lk: ld a,0Fh                ; every lock (the arcade's $FFB540 |= $0F)
        ld hl,cam_blk
        or (hl)
        ld (hl),a
        ret
; The round's tune plays on while a record still waits that can come in here (J8_NW, the gate's: msx/v9k/v9gate8.inc), B6_WTM ticks from the point
; on at the most, his lives and deaths among them; then the tune's fade (task_01 $2B88) and T, the arcade's 63 ticks before the robots (map 1's
; order: docs/HW_OPL4.md G4; round 7's is msx/boss5.asm b5_wait). Nobody waits: the arcade's ticks. (oc4: every record belongs to a floor under the
; window here, so who waits, and there can be many when he has not shot, waits for his way back down and holds no tune: W7_N counts them too)
b6_wait:
        ld a,(J8_NW)
        or a
        jr z,b6wt1
        ld hl,(b6_wt)
        ld de,B6_WTM
        or a
        sbc hl,de
        add hl,de               ; (CY kept: HL was less)
        inc hl
        ld (b6_wt),hl
        ret c
b6wt1:  ld a,1
        ld (b6_fa),a
        ld a,MQ_FADE
        ld (mus_q),a
        ret
b6v_on: cp 2
        jr nc,b6_fight
        call b6v_lk
        ld a,(b6_fa)
        or a
        jr z,b6_wait            ; (T counts from the fade's tick)
        ld hl,(B6Q_T)
        inc hl
        ld (B6Q_T),hl
        ld de,63
        or a
        sbc hl,de
        ret c
        ld a,2                  ; T + 63: the boss tune ($38: the MSX's 2) and boss6_spawn (their first tick T + 64)
        ld (ED_PH),a
        ld (mus_q),a
        ld hl,FAR_AT
        call b6_l29
        call m8_bck             ; (oc7) who is alive on 4F to 6F waits outside again (msx/v9k/v9hud8.asm)
        ld a,C6_HP/8            ; (hud_enemy_init: the bar's cell is $2C's energy >> 3, the last made: 3, so that $2A's 50 fill its eight from 24 up)
        ld (b_step),a
        ld a,1
        ld (b_on),a
        call b6v_br
        xor a                   ; (state 4 runs in the robots' own tick already: the camera is his again from here on, MAME n8n 3513)
        ld (cam_blk),a
        ret
b6_fight:
        cp 3
        jr nc,b6_clr
        xor a                   ; (state 4) the locks 0 every tick
        ld (cam_blk),a
        call b6v_br             ; (before the objects: the bar shows the energies as the last tick left them)
        ld hl,FAR_AT+3          ; the voices, then the robots' own ticks: A = those there as the tick began
        call b6_l29
        or a
        call z,b6_gone          ; neither there
        ld hl,B6_LAST           ; nobody comes in at or after the last one's death (the user's rule; round 7's: msx/boss5.asm b5_fight): once one
        ld a,(a6_hp)            ; hit through both can end them the gate's queue is closed for good and no record is read any more
        cp l
        ret nc
        ld a,(c6_hp)
        cp l
        ret nc
        ld a,h
        ld (W7_N),a
        ld a,(st_sn)
        ld (sp_idx),a
        ret
b6v_br: ld hl,FAR_AT+6          ; boss_pair_bar
        call b6_l29
        ld (b_hp),a
        ret
x_b6_wo:                        ; msx/enemies.asm en_step sends the street slot's tick here (bb_call) when st_bbank is set, ED_PH is 2 or more and
        ld hl,et0               ; VN_WO is not 0, which is no count of a van's on this map: the tick goes on from et0 (its ret goes back to
        push hl                 ; bb_call, which maps FAR again)
        ld a,FAR_BANK
        jp mapa
x_b6_feed:                      ; (the V9958's job)
        ret
b6_clr: ld a,0Fh                ; phase 3, the clear: the locks, then ED-209's (msx/far2.asm x_ed_clr: RoboCop holsters his gun, the sounds, the
        ld hl,cam_blk           ; shutter, the award, fg_next)
        or (hl)
        ld (hl),a
        jp clear_far2
b6_gone:                        ; (t02_map6's state 4 once boss_pair_bar finds neither robot) the clock stopped once, every enemy projectile gone
        ld a,(t_run)            ; (proj_clear, objs_end_clear); stage_clear_go once no explosion is left (obj_find_type)
        or a
        jr z,b6g1
        xor a
        ld (t_run),a
        ld hl,eb_tab
        ld de,EB_LEN
        ld b,EB_N
b6g0:   ld (hl),0
        add hl,de
        djnz b6g0
        ld a,FAR27_BANK         ; (the bombs' own slots too: msx/far27.asm dbm_clr)
        ld hl,dbm_clr27
        call fx_far
b6g1:   ld hl,EX7               ; an explosion left (oc4: this round's own table of them; the two slots asked here before are the crowd's)
        ld de,EX4_L
        ld b,EX4_N
        xor a
b6g2:   or (hl)
        add hl,de
        djnz b6g2
        or a
        ret nz
        ld a,3                  ; stage_clear_go ($99E6): the clock stopped, the music, the jingle's sequence (msx/far2.asm x_ed_clr), ENEMY off
        ld (ED_PH),a
        ld a,MQ_STOP
        ld (mus_q),a
        ld a,1
        call sfx
        xor a
        ld (b_on),a
        ld (t_run),a
        ld (clr_ev),a
        ld h,a
        ld l,a
        ld (clr_vt),hl
        ld a,(vbl_count)
        ld (clr_vl),a
        ld a,0FFh
        ld (h_e),a
        ret
