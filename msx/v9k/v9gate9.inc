; msx/v9k/v9gate9.inc (ot4, 2026-12-24): the crowd's gate of round 9 (map 7, the OMNI tower), in FAR51 behind the rules' page's piece: this bank
; is at A000h while the spawner runs, and the page's own routines are called there (- RS5_43). msx/v9k/v9gate8.inc g8_ask comes here on map 7.
;
; The rule is every round's: when the crowd would pass 16 sprites on a line, the next one waits out of the window until there is room. As in
; round 8 one floor is counted, his who asks, as it stands when RoboCop is on it. What is on this map's lines is known to the sprite
; (docs/V9990_PLAN.md, OT4), so the sum is exact:
; - G9_BAS: POWER's five and RoboCop's two on the lines of everybody's feet (196 to 211), the HUD's top on 0 to 15, where a floor comes into
;   the window or goes out. The cages are cells of layer A.
; - the floor's pickups, and its crate as the pickup that comes out of it, while they are there or still to come (g9_so);
; - two for everybody on the floor, wherever he is: nobody goes to another one but who is thrown off ($02), and he counts until he is through
;   it. A robot that is killed is an explosion, which gives way (msx/v9k/v9mach7.asm m7_end);
; - no more than G9_MEN men: with their arms up they are three wide, 33 to 48 lines above their feet, and those lines go through under the
;   HUD's seven too.
; Only five floors can be that full (g9_fl); on the others everybody comes at the arcade's moment, and so he does here while there is room:
; 4F's five thugs behind the door, 5F's robot and 1F's fourth man are the ones who wait.
; - A floor that is just out of the window (G9_NR px) is filled at the records' own places: nobody sees it. On the window he comes in at its
;   edge (g5_place), a doorway's thug at his door. Farther away he waits.
; - A doorway stays shut until its floor has left the HUD's lines: so 4F's five thugs let the two who stand there without a door come first,
;   as the arcade shows them, and leave room for who is thrown off 3F and goes up through 4F's line. Then they come one by one, and the time
;   they have waited counts for their delay (g9_dl).
; - r9_ps: a man lies four wide, and no room is kept for that (most are thrown off here, two wide: msx/cold_far.asm o1_dies; four to seven
;   lie down in a round). Whoever falls has the room of the body that has lain there longest, which goes; if there is none he stays bent, or
;   as he was hit, until there is room. Who is thrown off goes where a line has no room for
;   him.
G9_BAS: equ 7
G9_NR:  equ 60
G9_CB:  equ g_mc                ; word: whom g9_each calls
G9_ME:  equ g_q                 ; word: the man r9_ps is at
G9_OL:  equ g_wt+4              ; word: the body that has lain longest,
G9_OT:  equ g_top               ; what is left of its ticks
G9_SUM: equ g_d                 ; the sprites on the line
G9_WHO: equ g_mx+1              ; the men on the floor
G9_TOP: equ g_bot               ; from how far above a floor he counts who is thrown off
G9_FAL: equ 38                  ; (31 px: his picture touches its line; 7 px a tick)
G9_MEN: equ 3                   ; at most

g9_ask: ld l,(ix+8)             ; his floor
        ld h,(ix+9)
        call g9_flr
        jp z,g5yes-RS5_43       ; (never full)
        ld de,(cam_y)           ; his feet's line + 60
        or a
        sbc hl,de
        ld de,G9_NR-36
        add hl,de
        ld a,h
        or a
        jr nz,g9a1
        ld a,l
        cp G9_NR+47
        jr nc,g9on
        ld a,(ix+13)            ; over the window or under the HUD's lines a doorway stays shut (his floor is not held)
        inc a
        jr z,g9dw
        ld a,l
        cp G9_NR-13             ; (a man's sprites end 13 lines below his feet)
        jr nc,g9on
g9un:   call g9_ck              ; unseen: at his own place
        jp g5yes-RS5_43
g9dw:   call g5_wt-RS5_43
        ld a,(hl)
        or a
        ret nz
        inc (hl)
        ret                     ; (NC)
g9a1:   dec a
        jp nz,g5ref-RS5_43
        ld a,l
        cp 212+64+G9_NR-256     ; (and begin 63 above)
        jr c,g9on
        cp 212+64+45+G9_NR-256
        jr c,g9un
        jp g5ref-RS5_43
g9on:   ld hl,J8_NW             ; on the window: (one more who waits, unless he comes)
        inc (hl)
        call g9_ck
        call g5_wt-RS5_43
        ld a,(hl)
        or a
        call nz,g5_place-RS5_43
        jp c,g5ref-RS5_43
        ld hl,J8_NW
        dec (hl)
        jp g5yes-RS5_43

g9_ck:                          ; back only if there is room for him; else he waits: the caller's return dropped
        ld a,(G5_HN)            ; behind another of his floor?
        ld hl,G8_FB
        and (hl)
        ld de,g5beh-RS5_43
        jr nz,g9k2
        call g5_wt-RS5_43       ; refused before: asked every second tick
        ld a,(hl)
        or a
        jr z,g9k1
        ld a,(g_tick)
        rrca
        ld de,g5hld-RS5_43
        jr c,g9k2
g9k1:   call g9_cnt
        ret nc
        ld de,g5ref-RS5_43
g9k2:   pop hl
        push de
        ret

g9_cnt: ld a,G9_BAS+2           ; CY: no room for one more on the floor (G8_FY, G8_FB); IX = his record (kept)
        ld (G9_SUM),a
        xor a
        ld (G9_WHO),a
        ld c,a
        ld a,216                ; (who is thrown off the floor above is 32 to 86 px over it at first)
        ld (G9_TOP),a
        call g9_sol
        ld hl,g9_in
        call g9_each
        ld a,(ix+0)             ; he a man?
        cp 01Ch
        ld a,(G9_WHO)
        jr z,g9n1
        inc a
g9n1:   cp G9_MEN+1             ; more men than a floor holds?
        ccf
        ret c
        ld a,16
        ld hl,G9_SUM
        cp (hl)
        ret
g9_in:  call g9_on              ; (g9_each) one more who is on that floor
        ret nc
        ld hl,G9_SUM
        ld a,(iy+en_type-en_on)
        cp 01Ch
        jr nz,g9i1
        ld a,(iy+en_dead-en_on)
        or a
        ret nz
        jr g9i2
g9i1:   ld de,G9_WHO
        ex de,hl
        inc (hl)
        ex de,hl
g9i2:   inc (hl)
        inc (hl)
        ret

g9_flr: ld (G8_FY),hl           ; HL = a floor's y (kept): it and its bit in G8_FY, G8_FB; Z none of the five
        ld de,g9_fl
        ld bc,5*256+1
g9f1:   ld a,(de)
        inc de
        cp l
        ld a,(de)
        inc de
        jr nz,g9f2
        cp h
        jr z,g9f3
g9f2:   sla c
        djnz g9f1
        ld c,b
g9f3:   ld a,c
        ld (G8_FB),a
        or a
        ret

g9_on:  ld l,(iy+en_y-en_on)    ; IY -> a slot: CY on the floor G8_FY (BC, DE, HL spent)
        ld h,(iy+en_y-en_on+1)
        ld de,(G8_FY)
        or a
        sbc hl,de
        ld a,(iy+en_type-en_on)
        cp 002h
        jr z,g9o1
        ld de,56
        add hl,de
        ld de,112
        or a
        sbc hl,de
        ret
g9o1:   ld a,(G9_TOP)           ; who is thrown off, from G9_TOP px over the floor until his picture, 64 lines high, is through
        ld e,a
        ld d,0
        add hl,de
        ex de,hl
        ld bc,64
        add hl,bc
        ex de,hl
        sbc hl,de
        ret

g9_sol: ld hl,g9_so             ; G9_SUM + the floor's solids: C = 0 all that are there or still to come, 1 those in view as they stand
        ld b,(g9_soe-g9_so)/7
g9s1:   push hl
        ld a,(G8_FB)
        and (hl)
        jr z,g9s4
        inc hl
        ld e,(hl)               ; its state
        inc hl
        ld d,0+(H_BLK+SDO_ST)/256
        ld a,(de)
        or a
        jr nz,g9s2
        bit 0,c
        jr nz,g9s4
        ld a,(XG_SD)            ; come and gone?
        ld e,a
        ld a,(hl)
        cp e
        jr c,g9s4
g9s2:   inc hl
        bit 0,c
        jr z,g9s3
        inc hl
        push hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(cam_x)           ; (the port's camera is the arcade's less 256)
        ex de,hl
        or a
        sbc hl,de
        ld de,-240
        add hl,de
        ld de,-288
        add hl,de
        pop hl
        jr c,g9s4               ; (more than 16 px out of the view)
g9s3:   ld a,(G9_SUM)
        add a,(hl)
        ld (G9_SUM),a
g9s4:   pop hl
        ld de,7
        add hl,de
        djnz g9s1
        ret

g9_each:                        ; HL = a routine: called with IY -> each slot of the crowd's that is taken (all but IX spent; calls nest)
        ex de,hl
        ld hl,(G9_CB)
        push hl
        ld (G9_CB),de
        ld hl,g9_run
        ld b,4
g9e1:   push bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld b,(hl)
        inc hl
        push hl
        push de
        pop iy
g9e2:   push bc
        ld a,(iy+0)
        or a
        call nz,g9_cbj
        pop bc
        ld de,SL_LEN
        add iy,de
        djnz g9e2
        pop hl
        pop bc
        djnz g9e1
        pop hl
        ld (G9_CB),hl
        ret
g9_cbj: ld hl,(G9_CB)
        jp (hl)

; --- the crowd's loop is over (msx/v9k/v9gate5.asm r9_pj): the poses of those who die
r9_ps:  ld a,(XG_OFF)           ; (the checks against MAME: no gate)
        or a
        ret nz
        ld hl,g9_die
        jr g9_each
g9_die: ld a,(iy+en_dead-en_on)
        or a
        ret z
        ld a,(iy+en_type-en_on)
        ld e,9                  ; his pose now by his script (msx/enemies.asm death_01, msx/thrower.asm death_1d)
        cp 001h
        jr z,g9d1
        cp 002h
        jr z,g9fal
        cp 01Dh
        ret nz
        dec e
g9d1:   ld a,(iy+en_dstep-en_on)
        add a,e
        cp 11
        ret c                   ; (11 three wide, 12 four)
        ld d,a
        ld a,(iy+en_frame-en_on)
        cp d
        jr nz,g9d3              ; (he stays bent: now?)
        ld e,5
        bit 2,d
        jr z,g9d2
        ld e,16
g9d2:   ld a,(iy+en_dtick-en_on)
        cp e
        jr z,g9d3               ; (its first tick)
        bit 2,d
        ret z
g9d5:   call g9_lin             ; he lies: is there more beside him than there was? The one who has lain longest goes, he or another
        ret nc
        ld hl,0
        call g9_ol2
        jr c,g9d5
        ret
g9d3:   ld (iy+en_frame-en_on),d
g9d4:   call g9_lin
        ret nc
        call g9_old
        jr c,g9d4
        dec (iy+en_frame-en_on)
        ld a,(iy+en_frame-en_on)
        cp 11
        jr nc,g9d4
        ret

g9fal:  ld hl,g9_fl             ; who is thrown off goes up through the line of the floor above and down through that of the one below: no room there
        ld b,5                  ; now, and he is gone
g9f4:   push bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld l,(iy+en_y-en_on)
        ld h,(iy+en_y-en_on+1)
        or a
        sbc hl,de
        ld bc,G9_FAL
        add hl,bc
        ld a,h
        or a
        jr nz,g9f5
        ld a,l
        cp G9_FAL+64
        jr nc,g9f5
        ex de,hl
        call g9_li2
        jr nc,g9f5
        ld (iy+0),0
g9f5:   pop hl
        pop bc
        djnz g9f4
        ret

g9_lin: ld l,(iy+en_y-en_on)    ; IY -> him (kept): CY his floor's line has more than 16 as everybody stands now
        ld h,(iy+en_y-en_on+1)
g9_li2: push iy
        call g9_flr
        ld a,G9_FAL
        ld (G9_TOP),a
        ld de,(cam_y)           ; what is on the line beside them: between the HUD's lines and POWER's no more than RoboCop's five
        or a
        sbc hl,de
        ld de,-(36+47)
        add hl,de
        ld de,-(196-47)
        add hl,de
        ld a,G9_BAS
        jr c,g9i3
        ld a,5
g9i3:   ld (G9_SUM),a
        ld c,1
        call g9_sol
        ld hl,g9_now
        call g9_each
        pop iy
        ld a,16
        ld hl,G9_SUM
        cp (hl)
        ret
g9_now: call g9_on              ; (g9_each)
        ret nc
        ld a,(iy+en_dead-en_on)
        or a
        ld c,2
        jr z,g9w1
        ld a,(iy+en_type-en_on)
        cp 01Ch
        ret z
        cp 002h
        jr z,g9w1
        ld a,(iy+en_frame-en_on)
        sub 11
        jr c,g9w1
        add a,3
        ld c,a
g9w1:   ld hl,G9_SUM
        ld a,(hl)
        add a,c
        ld (hl),a
        ret

g9_old: push iy                 ; IY -> him (kept): CY the body beside him that has lain longest is gone
        pop hl
g9_ol2: ld (G9_ME),hl           ; (HL 0: he may be the one)
        push iy
        ld a,0FFh
        ld (G9_OT),a
        ld hl,g9_lie
        call g9_each
        pop iy
        ld a,(G9_OT)
        cp 0FFh
        ret nc
        ld hl,(G9_OL)
        ld (hl),0
        ret
g9_lie: call g9_on              ; (g9_each)
        ret nc
        ld a,(iy+en_dead-en_on)
        or a
        ret z
        ld a,(iy+en_type-en_on)
        cp 01Ch
        ret z
        ld a,(iy+en_frame-en_on)
        cp 12
        ret nz
        push iy
        pop hl
        ld de,(G9_ME)
        or a
        sbc hl,de
        ret z
        ld a,(iy+en_dtick-en_on)
        ld hl,G9_OT
        cp (hl)
        ret nc
        ld (hl),a
        push iy
        pop hl
        ld (G9_OL),hl
        ret

g9_dl:  ld a,(st_map)           ; (s5_mk: just made in the working block) behind a door: what he has waited is off his delay ($60DC: +$1A)
        cp 7
        ret nz
        ld a,(en_act)
        inc a
        ret nz
        call g5_wt-RS5_43       ; (counted every second tick)
        ld a,(hl)
        add a,a
        jr nc,g9l1
        ld a,0FFh
g9l1:   ld e,a
        ld hl,en_ticks
        ld a,(hl)
        sub e
        jr nc,g9l2
        xor a
g9l2:   ld (hl),a
        ret

g9_run: dw sl_blk+SL_LEN        ; the crowd's slots
        db 1
        dw XG_A
        db XS_N2
        dw XS_BB
        db XS_N2B
        dw XG_C
        db XG_NC
g9_fl:  dw 1759,1519,1391,1263,751      ; 1F, 3F, 4F, 5F, 6F
g9_so:                          ; the solids on people's feet: the floor's bit, its state's place, its number in the list (s7_sdt; 0 a crate's own
        db 2,(H_BLK+SDO_ST+0)&255,0,3,3 ; pickup), its sprites a line as the gate counts it and as it stands; its x
        dw 503
        db 4,(H_BLK+SDO_ST+1)&255,1,2,2
        dw 263
        db 8,(H_BLK+SDO_ST+2)&255,2,3,3
        dw 263
        db 8,(H_BLK+SDO_ST+3)&255,3,3,2
        dw 495
        db 8,(H_BLK+SDO_ST+4)&255,0,3,3
        dw 495
        db 16,(H_BLK+SDO_ST+7)&255,5,3,2
        dw 271
        db 16,(H_BLK+SDO_ST+8)&255,0,3,3
        dw 271
g9_soe:
        if ((H_BLK+SDO_ST)&255) > 247
        error "msx/v9k/v9gate9.inc: the solids' states cross a page"
        endif
