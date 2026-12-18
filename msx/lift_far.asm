; msx/lift_far.asm (included by msx/far2.asm): the lifts RoboCop rides (task_1B $19344), maps 4, 6
; and 7 (docs/FULL_PORT_PLAN.md). Their records come from the 68000 program (tools/mapinfo.py ->
; build/rom/lifts.inc). A slot, LF_LEN bytes from LF_RAM (MAPRAM + 100h: maps 2-7 read their map
; from the ROM, MAPRAM holds their row table only):
;   +0 flags ($80 on, $40 shown, $20 called down, $10 ridden, $08 at its top, $04 at its bottom),
;   +1 its look (0: map 4's platform, 1: the cage), +2 x, +4 y (its floor), +6 bottom, +8 top (words),
;   +10 its checkpoint table (FFh: none), +11 the checkpoint reached, +12 the y drawn (word).
; RoboCop rides when r_f236 bit 4 is set ($FFB236), on slot lf_slot ($FFB26A).

LF_LEN:    equ 14

x_lift_init:                    ; (the map's start) FUN_192CA: the map's records into the slots
        ld hl,LF_RAM
        ld de,LF_RAM+1
        ld bc,H_BLK-LF_RAM-1    ; (F7t2a3: up to H_BLK, C178h; the slots' last bytes after LVD, C177h-C17Dh, no map uses)
        ld (hl),0
        ldir
        xor a
        ld (lf_n),a
        ld a,(st_map)
        dec a
        add a,a
        ld l,a
        ld h,0
        ld de,lf_tab
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,d
        or e
        ret z
        ex de,hl
        ld a,(hl)               ; the count
        inc hl
        ld (lf_n),a
        ld b,a
        ld ix,LF_RAM
lfi1:
        ld (ix+0),080h
        ld e,(hl)               ; x
        inc hl
        ld d,(hl)
        inc hl
        ld (ix+2),e
        ld (ix+3),d
        ld e,(hl)               ; the bottom: y there
        inc hl
        ld d,(hl)
        inc hl
        ld (ix+4),e
        ld (ix+5),d
        ld (ix+6),e
        ld (ix+7),d
        ld (ix+12),e
        ld (ix+13),d
        ld e,(hl)               ; the top
        inc hl
        ld d,(hl)
        inc hl
        ld (ix+8),e
        ld (ix+9),d
        ld a,(hl)               ; the look
        inc hl
        ld (ix+1),a
        ld a,(hl)               ; the checkpoint table
        inc hl
        ld (ix+10),a
        ld de,LF_LEN
        add ix,de
        djnz lfi1
        ret

; --- the tick (task_1B, before RoboCop's: task_1A): each lift's call-down, checkpoints, ride and
; clamps, its call-down move
x_lift_tick:
        if V9K
        ld a,(st_map)
        cp 4
        call z,ex4_step
        endif
        ld a,(ar_joy)           ; (F7h4) map 4's arrest drives his joystick (msx/far12.asm; task_09 clears the
        or a                    ; inputs while the end runs, end4_arrest $C828 writes $FF8DD0): read_input's
        jr z,lt_go              ; values replaced before his tick, no new press
        and 00Fh
        ld (joy),a
        xor a
        ld (joy_new),a
lt_go:
        ld a,(lf_n)
        or a
        ret z
        push ix
        ld b,a
        ld ix,LF_RAM
        xor a
        ld (lf_k),a
lft1:
        push bc
        call lf_call
        call lf_check
        call lf_ride
        call lf_down
        ld de,LF_LEN
        add ix,de
        ld hl,lf_k
        inc (hl)
        pop bc
        djnz lft1
        pop ix
        ret

        if V9K
ex4_step:                       ; (jy5) map 4's explosions (msx/ram.inc EX4, made by msx/ram2.asm x_exs4) a tick on, at the
        ld hl,EX4               ; tick's start: before whoever makes one in it, so that picture 1 stands in its first tick
        ld de,EX4_L-1           ; alone, then 2 to 6 two ticks each, gone at + 11 (obj_0e $546C, its ticks at $54B2; MAME)
        ld b,EX4_N
exq1:   ld a,(hl)
        inc hl
        or a
        jr z,exq3
        dec (hl)
        jr nz,exq3
        ld (hl),2
        dec hl
        inc (hl)
        ld a,(hl)
        cp 7
        jr c,exq2
        ld (hl),0
exq2:   inc hl
exq3:   add hl,de
        djnz exq1
        ret
        if EX4_T-1
        error "msx/lift_far.asm ex4_step: EX4_T is not 1"
        endif
        endif

lf_dx:                          ; HL = |RoboCop's x - the lift's x|
        ld hl,(rx)
        ld e,(ix+2)
        ld d,(ix+3)
        or a
        sbc hl,de
        ret nc
        ex de,hl
        ld hl,0
        sbc hl,de
        ret

lf_call:                        ; FUN_19388: RoboCop under a raised lift, near its x: it is called down
        ld a,(ix+0)             ; ($20); a checkpointed lift above him steps its bottom back
        and 030h
        ret nz
        ld l,(ix+4)             ; its y <= his y
        ld h,(ix+5)
        ld de,(ry)
        or a
        sbc hl,de
        jr z,lfc1
        jr c,lfc1
        ld l,(ix+6)             ; or 0 < bottom - y < 10
        ld h,(ix+7)
        ld e,(ix+4)
        ld d,(ix+5)
        or a
        sbc hl,de
        ret c
        ret z
        ld a,h
        or a
        ret nz
        ld a,l
        cp 10
        ret nc
lfc1:
        ld c,31
        ld a,(ix+10)
        cp 0FFh
        jr z,lfc2
        ld l,(ix+6)             ; (a checkpointed lift: its bottom over him steps back)
        ld h,(ix+7)
        ld de,(ry)
        or a
        sbc hl,de
        jr nc,lfc3
        ld a,(ix+11)
        or a
        jr z,lfc4
        dec a
lfc4:
        ld (ix+11),a
        add a,a
        ld e,a
        ld d,0
        ld hl,lf_back
        add hl,de
        ld a,(hl)
        ld (ix+6),a
        inc hl
        ld a,(hl)
        ld (ix+7),a
lfc3:
        ld c,40
lfc2:
        push bc
        call lf_dx
        pop bc
        ld a,h
        or a
        ret nz
        ld a,l
        cp c
        ret nc
        set 5,(ix+0)
        ret

lf_check:                       ; FUN_193FA: a checkpointed lift ridden past its next level takes it as
        bit 4,(ix+0)            ; its bottom
        ret z
        ld a,(ix+10)
        cp 0FFh
        ret z
        ld a,(ix+11)
        add a,a
        ld e,a
        ld d,0
        ld hl,lf_levels
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)               ; the level
        ld l,(ix+4)
        ld h,(ix+5)
        or a
        sbc hl,de
        jr z,lfk1
        ret nc                  ; (y > the level)
lfk1:
        ld (ix+6),e
        ld (ix+7),d
        inc (ix+11)
        ret

lf_ride:                        ; FUN_19472: the grab (not riding: within 15 px of its x and 2 of its
        ld a,(r_f236)           ; floor - 6), the clamps at its stops (RoboCop's y on the 8-px grid
        bit 4,a                 ; there), the release (more than 15 px off its x)
        jr nz,lfr_cl
        call lf_dx
        ld a,h
        or a
        jr nz,lfr_cl
        ld a,l
        cp 16
        jr nc,lfr_cl
        ld l,(ix+4)
        ld h,(ix+5)
        ld de,-6
        add hl,de
        ld de,(ry)
        or a
        sbc hl,de               ; (y - 6) - his y
        jr nc,lfr1
        ex de,hl
        ld hl,0
        sbc hl,de
lfr1:
        ld a,h
        or a
        jr nz,lfr_cl
        ld a,l
        cp 3
        jr nc,lfr_cl
        ld a,(ix+0)             ; he rides it
        or 010h
        and 0DFh
        ld (ix+0),a
        ld hl,r_f236
        set 4,(hl)
        ld a,(lf_k)
        ld (lf_slot),a
        ld l,(ix+4)
        ld h,(ix+5)
        ld de,-8
        add hl,de
        ld (ry),hl
        xor a
        ld (ry_f),a
        ld a,(r_state)          ; (in the air: to the ground's state)
        dec a
        ret nz
        ld hl,r_f236
        set 6,(hl)
        ld (r_next),a
        ret
lfr_cl:
        ld a,(ix+0)
        and 0B3h
        ld (ix+0),a
        ld l,(ix+4)             ; at or under its bottom: there (bit 2)
        ld h,(ix+5)
        ld e,(ix+6)
        ld d,(ix+7)
        or a
        sbc hl,de
        ld c,4
        jr nc,lfr_stop
        ld l,(ix+4)             ; at or over its top: there (bit 3)
        ld h,(ix+5)
        ld e,(ix+8)
        ld d,(ix+9)
        or a
        sbc hl,de
        ld c,8
        jr z,lfr_stop
        jr c,lfr_stop
        bit 4,(ix+0)            ; (between: only the release)
        ret z
        jr lfr_rel
lfr_stop:
        ld a,(ix+0)
        or c
        ld (ix+0),a
        ld (ix+4),e
        ld (ix+5),d
        bit 4,a
        ret z
        ld hl,(ry)              ; (his y on the 8-px grid at a stop)
        ld de,7
        add hl,de
        ld a,l
        and 0F8h
        ld l,a
        ld (ry),hl
        xor a
        ld (ry_f),a
lfr_rel:
        call lf_dx
        ld a,h
        or a
        jr nz,lfr_off
        ld a,l
        cp 16
        ret c
lfr_off:
        res 4,(ix+0)
        ld hl,r_f236
        res 4,(hl)
        ret

lf_down:                        ; FUN_19446: called down, 4 px a tick to its bottom
        bit 5,(ix+0)
        ret z
        ld l,(ix+4)
        ld h,(ix+5)
        ld de,4
        add hl,de
        ld e,(ix+6)
        ld d,(ix+7)
        push hl
        or a
        sbc hl,de
        pop hl
        jr c,lfd1
        ex de,hl
        ld a,(ix+0)
        and 0D7h
        ld (ix+0),a
lfd1:
        ld (ix+4),l
        ld (ix+5),h
        ret

; --- RoboCop on a lift (player_st0's FUN_17D14 and FUN_18384): Z when he rides this tick (his aim by
; the stick, $18174; his y 2 px up or down, $183D6; the lift's floor 8 px under his feet); NZ when he
; walks (not riding; at its top without down; at its bottom without up)
x_lift_go:
        push ix
        call lfg
        pop ix
        ret
lfg:
        ld a,(r_f236)
        bit 4,a
        jr z,lfg_walk
        ld a,(lf_slot)
        ld c,LF_LEN
        call mul_ac
        ld de,LF_RAM
        add hl,de
        push hl
        pop ix
        ld a,(joy)
        and 0Fh
        ld c,a
        bit 3,(ix+0)            ; at its top: down rides
        jr z,lfg1
        bit 1,c
        jr z,lfg_walk
        jr lfg_ride
lfg1:
        bit 2,(ix+0)            ; at its bottom: up rides
        jr z,lfg_ride
        bit 0,c
        jr z,lfg_walk
lfg_ride:
        ld b,0
        ld hl,lf_aim
        add hl,bc
        ld a,(hl)
        cp 0FFh
        jr z,lfg2
        ld (r_aim),a
lfg2:
        if M7_ON                ; (F12c21) map 7: no move while its cage lags (msx/cagevdp.asm cg_hold), the aim kept
        ld a,(CG_HLD)           ; (bit 0: an up move waits, bit 1 a down move: the stick's bits)
        and c
        jr z,lfg2h
        ld c,0
lfg2h:
        endif
        ld a,c
        and 3
        ld e,0
        cp 1
        jr nz,lfg3
        ld e,-2
lfg3:
        cp 2
        jr nz,lfg4
        ld e,2
lfg4:
        ld d,0
        bit 7,e
        jr z,lfg5
        dec d
lfg5:
        ld hl,(ry)
        add hl,de
        ld (ry),hl
        xor a
        ld (ry_f),a
        ld de,8
        add hl,de
        ld (ix+4),l
        ld (ix+5),h
        xor a                   ; (Z)
        ret
lfg_walk:
        or 1
        ret
lf_aim:                         ; $18174: the aim while riding, by the stick (FFh: kept)
        db 0FFh,000h,0FFh,0FFh,006h,007h,006h,0FFh,002h,001h,002h,0FFh,0FFh,0FFh,0FFh,0FFh
