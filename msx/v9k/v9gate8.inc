; msx/v9k/v9gate8.inc (oc4, 2026-12-23): the crowd's gate of round 8 (map 6, OMNI's own building), in the place of round 7's in
; msx/v9k/v9gate5.asm: g5_gate is asked for everybody who has come, in the arcade's order (s5put).
;
; The rule is the same (when the crowd would pass 16 sprites on a line, the next one waits out of the window until there is room), but the
; round climbs: seven floors 112 to 128 px apart, two of them on the window at once, and whoever has come in on the floor above stands
; beside RoboCop on the window's lowest lines once the lift has brought him there. So what is counted is one floor, his who asks, as it will
; stand when RoboCop is on it, wherever the camera is now:
; - the HUD's bottom group, on the lines of everybody's feet (g8_hub: the one place that says how many sprites it has);
; - RoboCop's two, the lift's cage's two (one stands at either end of every floor, or comes there with him; on 1F only the right end's);
; - the widest of the floor's pickups and its crate that is not gone yet, wherever he is (they lie at the floor's ends, and he passes both);
; - everybody of that floor: a dome robot wherever it is, since it always turns back into the view (msx/far23.asm o1c_walk), two a line, four
;   with its flame (state 5 alone); a person near the window, two, four while he falls and lies.
; Shots, bombs, sparks and explosions are in no count: they give way (the last in the table).
; - One who has been refused is asked every second tick, holds the others of his floor behind him and nobody of another floor, and comes in
;   by g5_place at the window's edge. While his floor is out of the window he waits, however long: nobody sees the difference, and when
;   RoboCop comes back down the floor is not fuller than its lines are.
; - A person needs room for his body too, until he has waited G8_PAT * 2 ticks.
; - The sniper stands at his place: he never waits. The robot at y 639 falls through 6F into 5F (docs/V9990_PLAN.md, OC4): it is 5F's.
G5_PX:     equ g_wt             ; word: where he comes in: FFFFh his record's place, else its x
G5_E:      equ g_wt+2           ; word: his entry in W5_L
G5_BS:     equ J8_NW            ; how many wait whose floor is on the window (s5put clears it at a tick's first): the boss point's tune asks
G5_HN:     equ g_n              ; the floors where somebody waits in this tick: 1F bit 0, 6F bit 5
G8_FY:     equ g_gy             ; word: his floor's y,
G8_FB:     equ g_gy+2           ; its bit
G8_PAT:    equ 30
G5_NR:     equ 64
G5_RX:     equ 272              ; out of the right edge, out of the left one
G5_LX:     equ -16

g5_gate:                        ; HL -> an entry of W5_L: CY he comes now, at (G5_PX), NC he waits; C = his record (the rest spent)
        ld (G5_E),hl
        ld a,(hl)
        and 07Fh
        ld c,a
        push bc
        call sp_rec             ; IX -> it
        call g8_ask
        pop bc
        ret
g8_ask: ld hl,0FFFFh
        ld (G5_PX),hl
        ld a,(XG_OFF)           ; (the checks against MAME: no gate)
        or a
        jp nz,g5yes
        ld a,(ix+0)
        cp 00Fh
        jp z,g5yes
        ld e,(ix+8)             ; his floor
        ld d,(ix+9)
        ld a,e
        cp 639&255
        jr nz,g8a1
        ld de,751
g8a1:   ld (G8_FY),de
        ld hl,g8_fl
        ld bc,6*256+1
g8a2:   ld a,(hl)
        inc hl
        cp e
        jr nz,g8a3
        ld a,(hl)
        cp d
        jr z,g8a4
g8a3:   inc hl
        sla c
        djnz g8a2
        jp g5yes                ; (none of the records)
g8a4:   ld a,c
        ld (G8_FB),a
        ld l,(ix+8)             ; his feet's line, 0 to 255?
        ld h,(ix+9)
        ld de,(cam_y)
        or a
        sbc hl,de
        ld de,-36
        add hl,de
        ld a,h
        or a
        jp nz,g5ref
        ld hl,J8_NW             ; (one more who waits, unless he comes)
        inc (hl)
        ld a,(G5_HN)            ; behind another of his floor?
        and c
        jp nz,g5beh
        call g5_wt              ; refused before: asked every second tick
        ld a,(hl)
        or a
        jr z,g8a5
        ld a,(g_tick)
        rrca
        jp c,g5hld
g8a5:   call g8_cnt             ; C = the sprites on it
        ld a,(ix+0)
        cp 01Ch
        jr z,g8a6
        call g5_wt
        ld a,(hl)
        cp G8_PAT
        jr nc,g8a6
        inc c                   ; (room for his body)
        inc c
g8a6:   ld a,c
        cp 15
        jp nc,g5ref
        call g5_wt
        ld a,(hl)
        or a
        call nz,g5_place
        jp c,g5ref
        ld hl,J8_NW
        dec (hl)
        jp g5yes

g8_cnt:                         ; the floor (G8_FY): C = the sprites on its feet's lines (A, B, DE, HL, IY spent)
g8_hub: ld a,(ED_PH)            ; the sprites of the HUD's bottom group on each of its lines (196 to 211), with RoboCop's two: in the fight the group is seven,
        cp 2                    ; POWER and ENEMY. (oc7) In the walk POWER's five are sprites on 1F to 3F alone: on 4F to 6F they are names of layer A
        ld c,7+2                ; (msx/v9k/v9hud8.asm), and what counts is RoboCop's widest lines, over the group's, four
        jr nc,g8c1
        ld c,4
        ld a,(G8_FB)
        cp 8
        jr nc,g8c1
        ld c,5+2
g8c1:   ld a,(G8_FB)
        dec a
        jr nz,g8c2
        ld hl,(cam_x)           ; (the port's camera is the arcade's less 256)
        ld de,721-512-G5_NR
        or a
        sbc hl,de
        jr c,g8c3
g8c2:   inc c
        inc c
g8c3:   ld hl,g8_so
        ld de,0*256+(g8_soe-g8_so)/3    ; (D = the widest)
g8c4:   ld a,(G8_FB)
        cp (hl)
        inc hl
        ld b,(hl)               ; B = its number,
        inc hl
        jr nz,g8c6
        ld a,(hl)               ; as wide as another, or less?
        cp d
        jr c,g8c6
        push hl
        ld hl,XG_SD             ; come and gone again? (s5_sdt: its place in the list is its number + 1)
        ld a,b
        inc a
        cp (hl)
        jr nc,g8c5
        ld a,b
        add a,(H_BLK+SDO_ST)&255
        ld l,a
        ld h,(H_BLK+SDO_ST)/256
        ld a,(hl)
        or a
        jr nz,g8c5
        pop hl
        jr g8c6
g8c5:   pop hl
        ld d,(hl)
g8c6:   inc hl
        dec e
        jr nz,g8c4
        ld a,d
        add a,c
        ld c,a
        ld iy,sl_blk+SL_LEN     ; the crowd
        ld b,1
        call g8_lv
        ld iy,XG_A
        ld b,XS_N2
        call g8_lv
        ld iy,XS_BB
        ld b,XS_N2B
        call g8_lv
        ld iy,XG_C
        ld b,XG_NC
g8_lv:  ld a,(iy+0)             ; IY -> B slots
        or a
        call nz,g8_l1
        ld de,SL_LEN
        add iy,de
        djnz g8_lv
        ret
g8_l1:  ld l,(iy+en_y-en_on)    ; on the floor, or within 56 px of it up or down?
        ld h,(iy+en_y-en_on+1)
        ld de,(G8_FY)
        or a
        sbc hl,de
        ld de,56
        add hl,de
        ld a,h
        or a
        ret nz
        ld a,l
        cp 112
        ret nc
        ld a,(iy+en_type-en_on)
        cp 01Ch
        jr nz,g8l2
        ld a,(iy+en_act-en_on)
        cp 5
        jr z,g8l4
        jr g8l3
g8l2:   ld l,(iy+en_x-en_on)
        ld h,(iy+en_x-en_on+1)
        call g5_col
        ret nc
        ld a,(iy+en_dead-en_on)
        or a
        jr z,g8l3
g8l4:   inc c
        inc c
g8l3:   inc c
        inc c
        ret

g8_fl:  dw 1247,1135,1007,879,751,623
g8_so:                          ; the solids on people's lines: the floor's bit, the number (msx/sdinit_far.asm's), its sprites a line: 3F's energy,
        db 4,0,3                ; 4F's clip and big can, 6F's crate and small can
        db 8,1,4
        db 8,2,4
        db 32,3,2
        db 32,4,4
g8_soe:
        if ((H_BLK+SDO_ST)&255) > 250
        error "msx/v9k/v9gate8.inc: the solids' states cross a page"
        endif

g5beh:  call g5_wt              ; (behind another: his wait begins too)
        ld a,(hl)
        or a
        jr nz,g5no
        inc (hl)
        jr g5no
g5ref:  call g5_wt              ; refused: his wait begins (s5put counts it on)
        ld a,(hl)
        or a
        jr nz,g5hld
        inc (hl)
g5hld:  ld a,(G8_FB)            ; his floor held for this tick
        ld hl,G5_HN
        or (hl)
        ld (hl),a
g5no:   or a
        ret

g8_lf0: ld a,(r_f236)           ; (oc4; j5i_lf) a jump off a lift lets go of it on both sides ($18CEC); the port's lift kept its own bit, and at a stop
        bit 4,a                 ; it put his y back on its floor as long as he was over it (MAME n8l 3341)
        jr nz,g8lf2
        ld hl,LF_RAM
        ld de,LF_LEN
        ld a,(lf_n)
        ld b,a
g8lf1:  res 4,(hl)
        add hl,de
        djnz g8lf1
g8lf2:  ld a,(st_map)           ; and his distance from a lift to his right comes out one short (msx/lift_far.asm lf_dx: the borrow of its first
        cp 7                    ; subtraction): he took it at 16 px, the arcade's at 15 (MAME n8p 2309). His x is one less there while they
        ld hl,(rx)              ; tick: on map 6 left of 288, and from 512 left of 736 (its two columns);
        ld a,h
        jr z,g8lf5
        dec a
        ld a,l
        jr nz,g8lf3
        cp 288-256
        jr g8lf4
g8lf3:  dec h
        dec h
        jr nz,g8_lft
        cp 736-512
g8lf4:  jr nc,g8_lft
g8lfd:  ld hl,rx
        dec (hl)
        call g8_lft-RS5_43
        ld hl,rx
        inc (hl)
        ret
g8lf5:  dec a                   ; (ot4) on map 7, whose columns are 288, 384 and 480, while the nearest one is to his right: x to 287, 336 to 383,
        jr nz,g8_lft            ; 432 to 479 (a call from below reaches 40 px)
        ld a,l
        sub 288-256
        jr c,g8lfd
g8lf6:  sub 48
        jr c,g8_lft
        sub 48
        jr nc,g8lf6
        jr g8lfd

g8_lft: ld a,FAR2_BANK          ; (oc8; j5i_lf) msx/robocop.asm lift_w for this map, which always has lifts: their tick in this page (msx/v9k/v9rul8.inc),
        call mapa               ; FAR2 at A000h behind it, as that leaves it
        ld a,FAR29_BANK
        ld hl,X29_lt_go-RS8_29
        jp fx_far
