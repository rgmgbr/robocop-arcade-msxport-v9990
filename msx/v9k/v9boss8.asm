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
b6v_bar:
        ld a,C6_HP/8            ; (hud_enemy_init: the bar's cell is $2C's energy >> 3, the last made: 3, so that $2A's 50 fill its eight from 24 up)
        ld (b_step),a
        ld a,1
        ld (b_on),a
        call b6v_br
        xor a                   ; (state 4 runs in the robots' own tick already: the camera is his again from here on, MAME n8n 3513)
b6v_cam:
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
b6_clr: ld a,(clr_vt+1)         ; (ck8b) the shutter's sound $30 comes 327 VBLs after the jingle began, which without an OPL4 holds the effects' one
        cp 2                    ; slot for 340 with priority 3, and round 8 closed in silence: from the clear's VBL 512 on (the shutter's event: 554,
        jr c,b6c_l              ; msx/far2.asm ecl_tab) nothing keeps the $30 out. It takes the jingle's last fifth of a second, all but silent
        xor a                   ; (rounds 2's and 5's: msx/v9k/v9shut4.asm s4ro7)
        ld (pcm_s+14),a         ; (msx/sound.asm PS_PRI)
b6c_l:  ld a,0Fh                ; phase 3, the clear: the locks, then ED-209's (msx/far2.asm x_ed_clr: RoboCop holsters his gun, the sounds, the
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

; ======================================================================================================================
; Both of them on the screen (oc5): layer A alone, bank 3, in the pictures whose layer A is theirs (M4_AR 1: msx/v9k/v9r4.asm m4_cam). A picture of
; $2A is 15 x 15 names of 8 x 8 dots, one of $2C 15 x 14, his gun in it (build/v9k/r8/rob8n: segment 14; build/archive/oc3/format.md 5); they stand
; on the ring of 64 x 64 names, whose column 0 is the world's x 256, in the rows 45 to 59. What a robot has beyond the world's edges is left out.
; A robot whose picture, side, flash or place is another than the layer shows is written whole, in one go: in each of its rows from the first name that
; its old picture or its new one has there to the last one, made with the picture into a list in segment 7 (B8_BUF, behind what the set-up unpacks
; there), which H8_ROB sends in the blank that shows the picture: never a part of him, never an old name.
; The blank's time: a row of N bytes takes (N + 6) / 32 lines, a robot 9 to 13, both 25 at the most. One robot always goes. The other goes with it when
; the blank has the lines (m8_left, and 8 more while the beam comes to their first row only that much later); if not, it stands for one picture more as
; it stood, whole and in its old place, and is the first with the next one.

; --- the fight's bytes in page 0 (msx/v9k/v9ram7.inc: M7_W5 is round 7's boss's there), 0 at a round's start
b8_k:   equ M7_W5+8             ; by robot, 4 bytes: the picture + 1 that the layer shows of it (0: nothing), its box's first column (signed), its
                                ;   block; 1: it has to wait
b8_n:   equ M7_W5+16            ; how many rows wait for the blank, and the picture that they belong to (v9_npic's low byte while it is made)
b8_t:   equ M7_W5+17
b8_m:   equ M7_W5+18            ; the rows of the list that is being made,
b8_p:   equ M7_W5+19            ;   word: its next free place
b8_r:   equ M7_W5+21            ; the robot in hand, 0 or 1,
b8_c:   equ M7_W5+22            ;   its rows that are left,
b8_q:   equ M7_W5+23            ;   word: its spans
b8_ns:  equ M7_W5+25            ;   30 bytes: the spans of its new picture. A span: the ring's column of a row's first name and the one behind its last
                                ;   (FFh, 0: the row has none)
        if b8_ns+30 > M7_W5+64
        error "msx/v9k/v9boss8.asm: the robots' bytes leave their room"
        endif
B8_EDG: equ 4                   ; a robot that has moved more columns than this since the last picture (none does: a stride is 2) goes and comes back
B8_BUF: equ 7000h               ; the list through page 1: segment 7's 3000h on (the loader's end at 3080h at the most is long past). A row: its bytes
                                ;   + 2, its first name's address in 7:0000h (word), its names
B8_BUFN: equ 2*15*(3+2*(15+B8_EDG))
B8_SRC: equ (M8_NQE-30)&0FF00h  ; a row's small numbers, and the row while it is made: amid the queue of names, which has nothing there while m8_rob runs
B8_REC: equ B8_SRC-3-2*(15+B8_EDG) ; (msx/v9k/v9pic8.asm: before it the beams and the spikes, 28 lines' worth of them, 420 bytes; behind it the ring's row)
        if B8_REC < M8_NQ+60*(M8_LINES/M8_LBEAM)
        error "msx/v9k/v9boss8.asm: no room behind the beams' names"
        endif
        if (N8_RCOLS != 15) | (N8_R0ROWS != 15) | (N8_R1ROWS != 14) | (N8_R0B != 450) | (N8_R1B != 420) | (N8_RDX != -55) | (N8_RDXL != -63)
        error "msx/v9k/v9boss8.asm: the robots' boxes are not oc3's"
        endif
        if (B8_BUF+B8_BUFN > 8000h) | (N8_RSPLIT != 0380h) | (N8_RB0 > 255) | (N8_R0DY != -119) | (N8_R1DY != -111) | (V8_WLK_N+V8_RB2_N+R4_WIN > B8_BUF)
        error "msx/v9k/v9boss8.asm: the names' list or their place"
        endif

m8_rob: push de                 ; (msx/v9k/v9pic8.asm m8_pic; DE = the queue's next free place, not used here)
        xor a
        ld (b8_n),a
        ld (b8_m),a
        ld hl,B8_BUF
        ld (b8_p),hl
        ld a,(v9_npic)
        ld (b8_t),a
        ld a,(m8_vp)            ; layer A changes hands with this picture: nothing stands there
        or a
        jr z,b8r1
        xor a
        ld (b8_k),a
        ld (b8_k+3),a
        ld (b8_k+4),a
        ld (b8_k+7),a
        ld hl,b8_sp
        ld bc,30*256+255
b8r0:   ld (hl),c
        inc hl
        ld (hl),a
        inc hl
        djnz b8r0
b8r1:   ld a,(b8_k+7)           ; $2A first, but when the other one has waited
        push af
        call b8_one
        pop af
        xor 1
        call b8_one
        ld a,(b8_m)
        ld (b8_n),a
        call b8_ln              ; what the blank has left for the ring's row (msx/v9k/v9pic8.asm m8_rg)
        ld b,a
        ld a,(m8_left)
        sub b
        jr nc,b8r2
        xor a
b8r2:   ld (m8_left),a
        pop de
m8_robe:
        ret

b8_ln:  ld hl,(b8_p)            ; A = the lines that the list takes: its rows' bytes and 6 a row, in 32nds (AF, DE, HL spent)
        ld de,31-B8_BUF
        add hl,de
        ld a,(b8_m)
        ld e,a
        ld d,0
        add hl,de
        add hl,de
        add hl,de
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        ret

b8_one: ld (b8_r),a             ; A = the robot, IX = its record, IY = what the layer shows of it
        ld b,a
        ld ix,B6O
        ld iy,b8_k
        ld hl,b8_sp
        or a
        jr z,b8o0
        ld ix,C6O
        ld iy,b8_k+4
        ld hl,b8_sp+30
b8o0:   ld (b8_q),hl
        ld c,0                  ; --- C = its picture + 1
        ld a,(ix+14)            ; (a6_die) gone
        inc a
        jr z,b8o5
        ld a,(ix+4)             ; (a6_f) its body's frame; 0 in the tick that makes it
        dec a
        cp 8
        jr nc,b8o5
        ld c,a
        ld a,b
        or a
        jr z,b8o4
        ld a,(ix+17)            ; (c6_gf) $2C: 3 x the frame + his gun, 1 to 3
        dec a
        cp 3
        jr c,b8o1
        xor a
b8o1:   ld b,a
        ld a,(ix+14)            ; dying his body is frame 1, but his gun stays where it was
        or a
        jr z,b8o2
        ld a,(E6O+3+E5_LF)
        ld e,a
        ld d,0
        ld hl,n8_rbob
        add hl,de
        ld a,(hl)
        or a
        jr z,b8o3
        add a,24-3              ; (24 + 3 x (bob / 3 - 1): bob 3 or 6)
        jr b8o3
b8o2:   ld a,c
        add a,a
        add a,c
b8o3:   add a,b
        ld c,a
b8o4:   inc c
b8o5:   ld a,(ix+5)             ; --- B = its block: its side + 2 in its flash
        and 1
        ld b,a
        ld de,256-N8_RDX
        jr z,b8o6
        ld de,256-N8_RDXL
b8o6:   ld l,(ix+0)             ; --- L = its box's first column
        ld h,(ix+1)
        or a
        sbc hl,de
        sra h
        rr l
        sra h
        rr l
        sra h
        rr l
        ld de,e6_fq
        ld a,(b8_r)
        or a
        jr z,b8o7
        ld de,e6_fq+3
b8o7:   ld a,(de)
        or a
        jr z,b8o8
        set 1,b
b8o8:   ld (iy+3),0
        ld e,(iy+0)             ; E, D = what the layer shows: its picture + 1, its column
        ld d,(iy+1)
        ld a,c
        cp e
        jr nz,b8o9
        or a
        ret z                   ; (nothing, and nothing before)
        ld a,l
        cp d
        jr nz,b8o9
        ld a,b
        cp (iy+2)
        ret z                   ; (as it stands)
b8o9:   ld a,e
        or a
        jr z,b8oa
        ld a,l
        sub d
        add a,B8_EDG
        cp 2*B8_EDG+1
        jr c,b8oa
        ld c,0                  ; farther than any stride: it goes, and comes with the next picture
b8oa:   ld a,(b8_m)             ; --- its rows, behind those that the list has
        push af
        ld de,(b8_p)
        push de
        push iy
        push hl
        push bc
        call b8_set
        ld ix,(b8_q)
        ld iy,b8_ns
        call b8_rw
        pop bc
        pop hl
        pop iy
        pop de
        pop af
        or a
        jr z,b8oc               ; (the first one always goes)
        push hl
        push de
        push af
        call b8_ln
        ld e,a
        ld hl,(cam_y)           ; (from 353 on their first row is one of the window's first eight lines, or over it)
        ld a,h
        cp 1
        ld a,(m8_left)
        jr nz,b8ob
        ld d,a
        ld a,l
        cp 353-256
        ld a,d
        jr nc,b8ob
        add a,8
b8ob:   cp e
        pop hl                  ; (H = the rows before it)
        pop de
        jr nc,b8od
        ld a,h                  ; no room for it in this blank: not a row of it, and it is the next picture's first
        ld (b8_m),a
        ld (b8_p),de
        ld (iy+3),1
        pop hl
        ret
b8od:   pop hl
b8oc:   ld (iy+0),c             ; it goes
        ld (iy+1),l
        ld (iy+2),b
        ld hl,b8_ns
        ld de,(b8_q)
        ld bc,30
        ldir
        ret

; What b8_rw needs of the robot b8_r: C = its picture + 1 (0: it goes), L = its box's first column (signed), B = its block (AF, BC, DE, HL spent)
b8_set: ld a,l
        ld (b8pc+1),a
        ld a,(b8_r)
        or a
        ld de,0C000h+45*128     ; its first row on the ring, its rows,
        ld a,N8_R0ROWS
        jr z,b8t0
        ld de,0C000h+46*128
        dec a
b8t0:   ld (b8pa+1),de
        ld (b8_c),a
        ld a,c
        or a
        jr nz,b8t1
        ld (b8ps+2),a
        ret
b8t1:   push hl
        ld a,(b8_r)             ;   its picture's names in segment 14,
        or a
        ld de,b8_tb-2
        jr z,b8t2
        ld de,b8_tb+16-2
b8t2:   ld l,c
        ld h,0
        add hl,hl
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (b8ps+1),de
        ld a,b                  ;   what a name is more than its small number (block 0: 63, and by b8c5 the skip from 896 on; the others are past it),
        add a,a
        ld l,a
        ld h,0
        ld de,b8_tc
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (b8pk+1),de
        ld hl,b8_t5
        ld a,b
        or a
        jr z,b8t3
        ld hl,b8_t0
b8t3:   ld e,(hl)
        inc hl
        ld d,(hl)
        ld (b8i8),de
        pop hl
        ld a,l                  ; --- D, E = which of its 15 columns stand on the ring
        ld e,0
        or a
        jp p,b8t4
        neg
        ld e,a
b8t4:   ld a,64
        sub l
        ld d,15
        cp d
        jr nc,b8t5
        ld d,a
b8t5:   ld (b8pl+1),de
        bit 0,b                 ; --- how a row is read: to the right,
        ld a,e
        jr nz,b8t6
        add a,a
        add a,B8_SRC&255
        ld l,a
        ld h,B8_SRC/256
        ld (b8pf+1),hl
        ld a,d
        add a,a
        add a,(B8_SRC&255)-1
        ld l,a
        ld (b8pb+1),hl
        ld bc,02B23h            ; (B, C = back, on)
        xor a
        ld d,02Bh
        jr b8t7
b8t6:   add a,a                 ;   or from its end back
        neg
        add a,(B8_SRC&255)+29
        ld l,a
        ld h,B8_SRC/256
        ld (b8pf+1),hl
        ld a,d
        add a,a
        neg
        add a,(B8_SRC&255)+30
        ld l,a
        ld (b8pb+1),hl
        ld bc,0232Bh
        ld a,c
        ld d,0
b8t7:   ld (b8i9+1),a
        ld a,d
        ld (b8i7),a
        ld a,c
        ld (b8i1),a
        ld (b8i2),a
        ld (b8i6),a
        ld (b8i9),a
        ld (b8i10),a
        ld a,b
        ld (b8i3),a
        ld (b8i4),a
        ld (b8i5),a
        ret
b8_t5:  db 018h, b8c5-b8i8-2    ; (JR b8c5)
b8_t0:  dw 0
b8_tb:  dw R4_WIN, R4_WIN+N8_R0B, R4_WIN+2*N8_R0B, R4_WIN+3*N8_R0B, R4_WIN+4*N8_R0B, R4_WIN+5*N8_R0B, R4_WIN+6*N8_R0B, R4_WIN+7*N8_R0B
B8_T2:  equ R4_WIN+N8_R1AT
        dw B8_T2, B8_T2+N8_R1B, B8_T2+2*N8_R1B, B8_T2+3*N8_R1B, B8_T2+4*N8_R1B, B8_T2+5*N8_R1B, B8_T2+6*N8_R1B, B8_T2+7*N8_R1B
        dw B8_T2+8*N8_R1B, B8_T2+9*N8_R1B, B8_T2+10*N8_R1B, B8_T2+11*N8_R1B, B8_T2+12*N8_R1B, B8_T2+13*N8_R1B, B8_T2+14*N8_R1B, B8_T2+15*N8_R1B
        dw B8_T2+16*N8_R1B, B8_T2+17*N8_R1B, B8_T2+18*N8_R1B, B8_T2+19*N8_R1B, B8_T2+20*N8_R1B, B8_T2+21*N8_R1B, B8_T2+22*N8_R1B, B8_T2+23*N8_R1B
        dw B8_T2+24*N8_R1B, B8_T2+25*N8_R1B, B8_T2+26*N8_R1B, B8_T2+27*N8_R1B, B8_T2+28*N8_R1B, B8_T2+29*N8_R1B
b8_tc:  dw N8_RB0, N8_RB0+N8_RBLK+N8_RSKIP, N8_RB0+2*N8_RBLK+N8_RSKIP, N8_RB0+3*N8_RBLK+N8_RSKIP

; --- their shots (msx/v9k/v9mach7.asm m7_eb, IX = a shot, kept: 5 or more). The cannon's ball (8) is the sniper's, picture and flash
b8_eb:  cp 8
        jp z,m7_bal
        cp 7
        ret nz
; the lob: one of two pictures by the clock, two ticks each; at its first place, 2 lower, the flash of the mouth for its first 8 ticks, four pictures of
; two. Its age n, 1 in its first picture, is its vy's: -59 x 24 + 64 n (msx/v9k/v9gate5.asm j7_sp, msx/bullets.asm). Round 7's: msx/v9k/v9boss7.asm b7_lob
b8_lob: ld a,(ix+12)
        or a
        jr z,b8l0
        ld a,(ix+1)             ; its spark, mirrored when it flew to the left
        cpl
        rrca
        rrca
        and 1
        ld hl,N8_SPARK
        jp m7e6
b8l0:
        ld l,(ix+10)
        ld h,(ix+11)
        ld de,59*24
        add hl,de
        add hl,hl
        add hl,hl
        ld a,h
        ld b,a                  ; B = n
        dec a
        cp 8
        jr nc,b8l2
        srl a
        bit 2,(ix+1)            ; (direction 13, to the right: 8 + 5; 11, to the left: 8 + 3)
        jr nz,b8l1
        add a,4
b8l1:   push af
        call b8_org
        inc de
        inc de
        pop af
        push hl
        ld hl,N8_LOBF
        call m7_no
        pop hl
        call M4_OBJ
b8l2:   ld a,(cr_tk)
        inc a
        rrca
        and 1
        bit 2,(ix+1)
        jr nz,b8l3
        add a,2
b8l3:   ld hl,N8_LOB
        jp m7e6
b8_org: push bc                 ; HL, DE = a lob's place (x, y) before its first move of B = n: y less each move's vy (64 less a move back), x less n vx
        ld c,(ix+5)
        ld l,(ix+6)
        ld h,(ix+7)
        ld e,(ix+10)
        ld d,(ix+11)
b8g1:   call b8_sub
        ld a,e
        sub 64
        ld e,a
        jr nc,b8g2
        dec d
b8g2:   djnz b8g1
b8_ox:  pop bc
        push hl
        ld c,(ix+2)
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+8)
        ld d,(ix+9)
b8g3:   call b8_sub
        djnz b8g3
        pop de
        ret
b8_sub: ld a,c                  ; HL:C less DE (signed; A spent)
        sub e
        ld c,a
        ld a,l
        sbc a,d
        ld l,a
        ld a,h
        sbc a,0
        bit 7,d
        jr z,b8u1
        inc a
b8u1:   ld h,a
        ret
; the flash at ED-209's gun, before the shell that he has just shot (msx/boss6l.asm c6_fire, b6_fl): in its first tick and in its third, at its first
; place, which is as many moves back
b8_fl:  push ix
        pop hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h                  ; A = its record / 16
        ld hl,E5_FT
        ld b,(hl)               ; 3, 2, 1 (+ 128: the shell has struck, the flash stays while its spark does)
        inc b
        dec b
        inc hl
        jr z,b8f0
        cp (hl)
        jr z,b8f1
b8f0:   inc hl
        ld b,(hl)
        inc hl
        cp (hl)
        ret nz
b8f1:   ld a,b
        and 7Fh
        ret z
        cp 2
        ret z
        ld b,1                  ; B = its moves, 1 or 3, C = the picture, 0 or 1
        ld c,0
        jr nc,b8f2
        ld b,3
        inc c
b8f2:   ld a,(ix+1)             ; the gun by the direction: 1, 2, 3 facing right; 7, 6, 5 facing left
        dec a
        cp 3
        jr c,b8f3
        neg
        add a,9
        cp 6
        ret nc
b8f3:   add a,a
        add a,c
        push af
        call b8_bk
        pop af
        push hl
        ld hl,N8_EDFL
        call m7_no
        pop hl
        jp M4_OBJ
b8_bk:  push bc                 ; HL, DE = the place (x, y) of the shell IX before its last B moves
        ld c,(ix+5)
        ld l,(ix+6)
        ld h,(ix+7)
        ld e,(ix+10)
        ld d,(ix+11)
b8g4:   call b8_sub
        djnz b8g4
        jp b8_ox
        if (N8_LOB != N7_LOB) | (N8_LOBF != N7_LOBF) | (N8_FB != N7_FB) | (N8_FBF != N7_FBF) | (N8_FBF2 != N7_FBF2)
        error "msx/v9k/v9boss8.asm: the shots' numbers are not round 7's"
        endif

; --- the pieces over page 0 (msx/v9k/v9mach7.asm m7_set, behind msx/v9k/v9pic8.asm's m8_ovl)
b8_ovl: dw M7_R5, b8a_e-b8a_s
b8a_o:  org M7_R5
b8a_s:
; in the blank that shows the picture (H8_ROB: the interrupts on, V9_BUSY 1): the rows that came with it, one at a time through page 1, whose own segment
; nobody has away while this interrupt runs. The interrupts are off for a row, a line and a quarter at the most
h8_nam: ld a,(b8_n)
        or a
        jr z,h8_end
        ld e,a                  ; E = the rows
        xor a
        ld (b8_n),a
        ld a,(v9_npic)          ; (another picture's, made before a set-up: nothing of it)
        dec a
        ld hl,b8_t
        cp (hl)
        jr nz,h8_end
        ld hl,B8_BUF
h8r1:   di
        ld a,R4_FSEG0
        out (0FDh),a
        xor a
        out (V9_SEL),a
        ld b,(hl)               ; (its bytes, and the address's two)
        inc hl
        ld c,V9_REG
        outi
        outi
        ld a,7
        out (V9_REG),a
        ld c,V9_VRAM
        otir
        ld a,R4_P1
        out (0FDh),a
        ei
        dec e
        jr nz,h8r1
h8_end: ret

; a robot's rows for the list: what b8_set has put into the instructions here, IX = its spans as the layer has them, IY = b8_ns
b8_rw:  ld bc,0FF00h            ; --- B, C = the new row's span (none)
b8ps:   ld hl,0                 ; (the row's small numbers in segment 14; high byte 0: the robot goes)
        ld a,h
        or a
        jr z,b8w5
        ld de,B8_SRC
        ld bc,R4_ASEG2*256+30
        call b8_cp
        ld (b8ps+1),hl
b8pf:   ld hl,0                 ; (the first name on the ring: its byte that comes first on the way to the right)
b8pl:   ld de,0                 ; (E = which of the box's it is, D = the one behind the last on the ring)
b8w1:   ld a,(hl)
b8i1:   inc hl                  ; (facing left: DEC HL)
        or (hl)
        jr nz,b8w2
b8i2:   inc hl                  ; (DEC HL)
        inc e
        ld a,e
        cp d
        jr nz,b8w1
        ld bc,0FF00h
        jr b8w5
b8w2:
b8i3:   dec hl                  ; (INC HL)
        push hl
b8pb:   ld hl,0                 ; (the last name on the ring: its byte that comes last)
b8w3:   ld a,(hl)
b8i4:   dec hl                  ; (INC HL)
        or (hl)
        jr nz,b8w4
b8i5:   dec hl                  ; (INC HL)
        dec d
        jr b8w3
b8w4:   pop hl
b8pc:   ld a,0                  ; (the box's first column)
        ld c,a
        add a,e
        ld b,a
        ld a,c
        add a,d
        ld c,a
b8w5:   ld (iy+0),b
        ld (iy+1),c
        ld a,(ix+0)             ; --- D, E = the old span and the new one in one
        cp b
        jr c,b8w6
        ld a,b
b8w6:   ld d,a
        ld a,(ix+1)
        cp c
        jr nc,b8w7
        ld a,c
b8w7:   ld e,a
        sub d
        jr c,b8wb               ; (this row has no name and had none)
        push hl                 ; --- the row: its bytes + 2, its address,
        add a,a
        add a,2
        ld (B8_REC),a
b8pa:   ld hl,0                 ; (the first name of the row on the ring)
        ld a,d
        add a,a
        add a,l
        ld l,a
        ld (B8_REC+1),hl
        ld hl,B8_REC+3
        ld a,b
        inc a
        jr nz,b8w8
        ld a,e                  ;   all of it empty,
        sub d
        call b8_z
        pop hl
        jr b8wa
b8w8:   ld a,b                  ;   or what stands left of the new picture empty,
        sub d
        call b8_z
        ld a,e
        sub c
        ld (b8zr+1),a
        ld a,c
        sub b
        add a,a
        add a,l
        ld (b8ce+1),a
        ex de,hl
        pop hl
b8pk:   ld bc,0                 ;   the new picture's names (BC = what a name is more than its small number; 0 stays 0, the empty pattern),
b8c1:   ld a,(hl)
b8i6:   inc hl                  ; (DEC HL)
        or (hl)
        jr z,b8c3
b8i7:   dec hl                  ; (NOP)
        ld a,(hl)
        add a,c
        ld (de),a
        inc de
        inc hl
        ld a,(hl)
        adc a,b
b8i8:   jr b8c5                 ; (block 0; the others: two NOPs)
b8c2:   ld (de),a
        inc de
b8i9:   inc hl                  ; (DEC HL
        nop                     ;  and once more)
b8c4:   ld a,e
b8ce:   cp 0                    ; (where they end)
        jr nz,b8c1
        ex de,hl
b8zr:   ld a,0                  ;   and what stands right of it empty
        call b8_z
b8wa:   ld a,(B8_REC)
        inc a
        ld c,a
        ld b,R4_FSEG0
        ld hl,B8_REC
        ld de,(b8_p)
        call b8_cp
        ld (b8_p),de
        ld hl,b8_m
        inc (hl)
b8wb:   inc ix
        inc ix
        inc iy
        inc iy
        ld hl,(b8pa+1)
        ld de,128
        add hl,de
        ld (b8pa+1),hl
        ld hl,b8_c
        dec (hl)
        jp nz,b8_rw
        ret
b8c3:   ld (de),a               ; (0)
        inc de
        ld (de),a
        inc de
b8i10:  inc hl                  ; (DEC HL)
        jr b8c4
b8c5:   cp N8_RSPLIT/256        ; block 0: from N8_RSPLIT on N8_RSKIP more, the store's and the slots' rows lie between (B is 0 but for here)
        jr c,b8c2
        ld b,a
        dec de
        ld a,(de)
        jr nz,b8c6
        cp N8_RSPLIT&255
        jr c,b8c7
b8c6:   add a,N8_RSKIP&255
        ld (de),a
        ld a,N8_RSKIP/256
        adc a,b
        ld b,a
b8c7:   inc de
        ld a,b
        ld b,0
        jr b8c2
b8_z:   add a,a                 ; A empty names from HL on (A may be 0; BC, DE kept)
        ret z
b8z1:   ld (hl),0
        inc hl
        dec a
        jr nz,b8z1
        ret
b8_cp:  push bc                 ; C bytes from HL to DE, page 1 on segment B: 16 at a time, the interrupts off no longer than that
        ld a,c
        cp 17
        jr c,b8p1
        ld c,16
b8p1:   ld a,b
        ld b,0
        di
        call M4W1
        ei
        pop bc
        ld a,c
        sub 16
        ret c
        ret z
        ld c,a
        jr b8_cp
b8_sp:  ds 60,0                 ; by robot, 15 x 2 bytes: the spans of what the layer shows of it
        if $ > M7_R5E
        error "msx/v9k/v9boss8.asm: its piece leaves page 0's room"
        endif
        if ((B8_SRC & 255) > 256-30) | ((B8_REC & 255) > 256-3-2*(15+B8_EDG)) | (N8_RB0/256 != 0)
        error "msx/v9k/v9boss8.asm: a row's room across a page"
        endif
b8a_e:  org b8a_o+(b8a_e-b8a_s)
        dw H8_ROB, 3
        jp h8_nam
        dw 0
