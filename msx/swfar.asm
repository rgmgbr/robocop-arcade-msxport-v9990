; msx/swfar.asm (included by msx/far.asm, run from FAR at A000h): the second sprite attribute table, switched
; at a line (cf4b; docs/CHARACTERS_FIRST.md, the user's decision of 2026-11-16; LAB 6 in docs/PORT_PLAN.md).
;
; A picture whose rows pass the table's 32 (RoboCop's, the enemies', the ITEM marker's, and the shots and
; bullets that have room on their lines) is split at a line S. Table A (the set's own: R#5 DFh / D7h) is shown
; from the frame's top; table B (R#5 = A's ^ 28h: colours at 1F800h / 1FC00h, attributes 200h on: page 3's
; lines 1008-1023, free in maps 1 and 5) from the switch on: a line interrupt at display line S-2 writes R#5
; (msx/isr.asm sw_arm, the RAM routine sw_isr), and B lands on lines S..S+2 (LAB 6: openMSX S-S+1, the
; Hotbit S+1-S+2, the SX-2 S+2), the VBL writes A's back. A row whose lines lie above the band S-2..S+3 is
; in A only, one below it in B only; a row that touches the band is in both, at the same index, with the same
; colour rows, so that wherever B lands in the band the picture is the same. Each table keeps the table's
; order (front to back): a row in both takes the higher of the two tables' next indices, the other table
; padded with hidden entries. The 8 a line is the budget's as before; the line is chosen per picture.
;
; Lines here are the VDP's (the display's + R#23, as a row's y and R#19 count them): S_v = S + 34 in maps
; 1 and 5. A row with y is in A only when y <= S_v - SW_LO, in B only when y >= S_v + SW_HI.
SW_LO:     equ 19               ; (its last line y + 16 above S - 2)
        if LAB == 41
SW_HI:     equ 2                ; (lab 41, never shipped: the band a line short, S-2..S+2: the model must fail)
        else
SW_HI:     equ 3                ; (its first line y + 1 below S + 3)
        endif
SV_MIN:    equ 56               ; the switch's FH on display lines 20-195 (past line 0's refill; 2 above the
                                ; split's at 197: LAB 6)
SV_MAX:    equ 231
PL_CAND:   equ bcnt+192         ; the planner's scratch (after x_en_room: the budget's line counts read for
PL_BS:     equ bcnt+200         ;   the last time): 8 candidate lines, the characters' line (pl_greedy's),
PL_MX:     equ bcnt+203         ;   the rows pl_greedy holds; the rows' y in the table's order at SW_YL (216 after them)
PL_BM:     equ bcnt+201         ; (pl_best) the best line's larger table
PL_LS:     equ bcnt+218         ; (pl_best) the last picture's line, a candidate (0: none)
PL_T1:     equ bcnt+241         ; (the list's low bytes: tier 1's first row and past its last, tier 2's, the
PL_T1E:    equ bcnt+242         ;   end; a row left out holds 216, its y kept 128 bytes lower)
PL_T2:     equ bcnt+243
PL_T2E:    equ bcnt+244
PL_END:    equ bcnt+245
PL:        equ SW_YL
PL_GRP:    equ bcnt+204         ; (cf4c) pl_build's groups (a character's rows): first row and past its last in PL
PL_NG:     equ bcnt+216         ;   their count (6 at most)

x_sw_plan:                      ; (robo_sprites after x_en_room, SW_SV 1: bud32 found the rows with the
        xor a                   ; projectiles kept over the 32, maps 1 and 5 on the Z80) SW_SV: the line S_v
        ld (SW_SV),a            ; (0: none, the 32's cuts after all). Every row held when a line holds them;
                                ; else the characters' line, and each projectile in the table's order while
        call pl_build           ; both tables and sat_buf hold it (the others the VDP's, tier 3). cf4c: the
        jr c,xsp_g              ; first line that holds, the last picture's tried first (pl_first)
        call pl_first
        jr nz,xsp_ok
xsp_g:
        call pl_pjout           ; (the characters' line: the best of the last picture's and the candidates,
        call pl_best            ; else of the fixed lines, so that both tables keep room for projectiles)
        ld a,(PL_BS)
        or a
        ret z
        call pl_greedy
        call pl_mark
        ld a,(PL_BS)
xsp_ok:
        ld (SW_SV),a
        ret

pl_build:                       ; PL: the rows' y in the table's order (msx/robosprites.asm sat_rows: the
        ld hl,PL_CAND           ; explosions' slots, tier 1, his, the other enemies, tier 2, the marker);
        ld b,8                  ; PL_CAND: each character's top and bottom as lines S_v
        xor a
plb0:
        ld (hl),a
        inc l
        djnz plb0
        ld (PL_NG),a
        ld de,PL
        ld c,00Eh
        call plb_en
        ld a,e
        ld (PL_T1),a
        ld c,0
        call plb_pj
        ld a,e
        ld (PL_T1E),a
        ld hl,sat_buf
        ld a,(n_robo)
        call plb_ch
        ld c,0
        call plb_en
        ld a,e
        ld (PL_T2),a
        ld c,1
        call plb_pj
        ld a,e
        ld (PL_T2E),a
        ld hl,mk_rows
        ld a,(mk_n)
        call plb_ch
        ld a,e
        ld (PL_END),a
        ld a,216
        ld (de),a
        ld a,e                  ; C: sat_buf's rows over SB_ROWS (the list less the marker's)
        sub PL&255
        ld hl,mk_n
        sub (hl)
        cp SB_ROWS+1
        ccf
        ret

plb_en:                         ; C = 0Eh: the slots holding an explosion, else the others (en_pass's order:
        ld a,(n_robo)           ; the slot up high first)
        add a,a
        add a,a
        ld l,a
        ld h,sat_buf>>8
        ld a,(db_blk+DB_LEN+DR_NROWS)
        ld b,a
        ld a,(sl_blk+SL_LEN+1)
        call plb_e1
        ld a,(db_blk+DR_NROWS)
        ld b,a
        ld a,(sl_blk+1)
plb_e1:                         ; A = the slot's type, B = its rows, HL -> them: taken when its kind is C's;
        cp 00Eh                 ; HL -> after them
        jr z,plb_e2
        xor a
plb_e2:
        cp c
        ld a,b
        jr z,plb_ch
        add a,a
        add a,a
        add a,l
        ld l,a
        ret

plb_ch:                         ; HL -> rows (4 bytes, y first), A = their count: their y into the list, the
        or a                    ; group kept for the candidates (PL_GRP: pl_cands); HL -> after them (C kept)
        ret z
        push bc
        ld b,a
        push hl
        ld hl,PL_NG
        ld a,(hl)
        inc (hl)
        add a,a
        add a,PL_GRP&255
        ld l,a
        ld (hl),e
        inc l
        ld a,e
        add a,b
        ld (hl),a
        pop hl
plc1:
        ld a,(hl)
        ld (de),a
        inc e
        inc hl
        inc hl
        inc hl
        inc hl
        djnz plc1
        pop bc
        ret

pl_cands:                       ; (pl_first, once a picture) PL_CAND: each group's top - SW_HI and bottom +
        ld a,(PL_NG)            ; SW_LO as lines (pl_snap; a row hidden under the display, y 234 on, has none)
        or a
        ret z
        ld b,a
        ld hl,PL_GRP
pcs1:
        push bc
        ld e,(hl)
        inc l
        ld b,(hl)
        inc l
        push hl
        ld d,PL>>8
        ld c,0FFh               ; (the top)
        ld h,0                  ; (the bottom)
pcs2:
        ld a,e
        cp b
        jr nc,pcs4
        ld a,(de)
        inc e
        cp 234
        jr nc,pcs2
        cp c
        jr nc,pcs3
        ld c,a
pcs3:
        cp h
        jr c,pcs2
        ld h,a
        jr pcs2
pcs4:
        ld a,c
        inc a
        jr z,pcs9
        push hl
        ld a,c
        sub SW_HI               ; (the group in B only)
        call plb_cand
        pop hl
        ld a,h
        add a,SW_LO             ; (in A only)
        call plb_cand
pcs9:
        pop hl
        pop bc
        djnz pcs1
        ret

plb_cand:                       ; A = a line S_v: snapped (pl_snap) into PL_CAND's first free place
        push de
        push hl
        call pl_snap
        ld hl,PL_CAND
        ld b,8
pcd1:
        cp (hl)
        jr z,pcd9
        inc (hl)
        dec (hl)
        jr z,pcd2
        inc l
        djnz pcd1
        jr pcd9
pcd2:
        ld (hl),a
pcd9:
        pop hl
        pop de
        ret

plb_pj:                         ; C = 0: tier 1's shots, then its bullets; 1: tier 2's (x_pjr's order)
        push hl
        ld hl,sh_tab
        ld b,1
plp1:
        ld a,(hl)
        call cp_hide
        jr z,plp3
        ld a,(shot_hid)
        and b
        jr nz,plp3
        ld a,(sh_t2)
        and b
        jr z,plp2
        ld a,1
plp2:
        cp c
        jr nz,plp3
        ld a,(hl)
        ld (de),a
        inc e
plp3:
        inc hl
        inc hl
        inc hl
        inc hl
        sla b
        ld a,b
        cp 1<<NSHOTS
        jr c,plp1
        ld a,c                  ; (the bullets' +13 bits 0-2: 1 tier 1, 5 tier 2)
        add a,a
        add a,a
        inc a
        ld c,a
        ld hl,eb_tab+13
        ld b,EB_NV
plp5:
        ld a,(hl)
        and 7
        cp c
        jr nz,plp6
        inc hl
        ld a,(hl)               ; (+14: its sprite y)
        dec hl
        ld (de),a
        inc e
plp6:
        push de
        ld de,EB_LEN
        add hl,de
        pop de
        djnz plp5
        ld a,c
        rrca
        rrca
        and 1
        ld c,a
        pop hl
        ret

pl_snap:                        ; A = a line S_v: the line the switch takes (SV_MIN-SV_MAX). An effects' line
        cp SV_MIN               ; interrupt (msx/sound.asm pcm_sch: lines 0, 50, 100, 150; 50 Hz 0, 66, 132)
        jr nc,psn1              ; refills for 6-17 lines (measured, cf4b): a switch from a line before it
        ld a,SV_MIN             ; to 19 after it is made in its interrupt, first (msx/isr.asm sw_pcm): S_v
psn1:                           ; its R#19 + 2 (DE kept)
        cp SV_MAX+1
        jr c,psn2
        ld a,SV_MAX
psn2:
        ld c,a
        ld a,(pcm_pal)
        or a
        ld hl,pl_w60
        jr z,psn3
        ld hl,pl_w50
psn3:
        ld a,(hl)
        or a
        jr z,psn9
        ld b,a
        inc hl
        ld a,c
        cp b
        jr c,psn4
        ld a,(hl)
        cp c
        jr c,psn4
        ld c,b                  ; (inside: the effects' line's own, its R#19 + 2)
        inc c
psn4:
        inc hl
        jr psn3
psn9:
        ld a,c
        ret
pl_w60: db 85,105, 135,155, 185,205, 0  ; (S_v of a switch on the R#19s 84-1 to 84+19, ...: lines 50, 100, 150)
pl_w50: db 101,121, 167,187, 0          ; (lines 66, 132)

pl_best:                        ; PL_BS: the line whose larger table is the smallest within the 32 (0: none):
        xor a                   ; the last picture's (PL_LS) and the candidates, if none the fixed lines
        ld (PL_BS),a
        ld (PL_LS),a
        dec a
        ld (PL_BM),a
        ld a,(PL_CAND)
        or a
        call z,pl_cands
        ld a,(NX_SW)
        or a
        jr z,plb1
        add a,2
        ld (PL_LS),a
plb1:
        ld hl,PL_LS
        ld b,1
        call plb_try
        ld hl,PL_CAND
        ld b,8
        call plb_try
        ld a,(PL_BS)
        or a
        ret nz
        ld hl,pl_xtra
        ld b,8
plb_try:                        ; HL -> B lines (0: none): each walked, the best kept
        ld a,(hl)
        or a
        jr z,plt9
        push bc
        push hl
        call pl_snap
        ld c,a
        call pl_walk
        ld a,d
        cp e
        jr nc,plt1
        ld a,e
plt1:
        cp 32+1
        jr nc,plt8
        ld hl,PL_BM
        cp (hl)
        jr nc,plt8
        ld (hl),a
        ld a,c
        ld (PL_BS),a
plt8:
        pop hl
        pop bc
plt9:
        inc hl
        djnz plb_try
        ret

pl_first:                       ; NZ, A = the first line S_v whose two tables hold PL's rows: the last
        ld a,(NX_SW)            ; picture's (its R#19 + 2), the candidates (pl_cands, made once), the fixed
        or a                    ; lines; Z: none
        jr z,plf1
        add a,2
        call plf_try
        ret nz
plf1:
        ld a,(PL_CAND)
        or a
        call z,pl_cands
        ld hl,PL_CAND
        ld b,8
        call plf_l
        ret nz
        ld hl,pl_xtra
        ld b,8
plf_l:                          ; HL -> B lines (0: none): the first that holds (NZ, A), else Z
        ld a,(hl)
        or a
        jr z,plf_n
        push bc
        push hl
        call pl_snap
        call plf_try
        pop hl
        pop bc
        ret nz
plf_n:
        inc hl
        djnz plf_l
        xor a
        ret
plf_try:                        ; A = S_v: NZ, A = S_v when both tables hold PL's rows there (pl_walk)
        ld c,a
        call pl_walk
        ld a,d
        cp 32+1
        jr nc,plf_x
        ld a,e
        cp 32+1
        jr nc,plf_x
        ld a,c
        or a
        ret
plf_x:
        xor a
        ret
pl_xtra: db 60,76,102,122,150,170,200,220

pl_walk:                        ; C = S_v: D, E = table A's and B's entries (from SPR0) for PL's rows (C kept;
        ld a,c                  ; 216 before PL_END: a row left out)
        sub SW_LO-1
        ld b,a                  ; (A only: y < B)
        ld a,c
        add a,SW_HI
        ld c,a                  ; (B only: y >= C)
        ld de,SPR0*257
        ld hl,PL
plw1:
        ld a,(hl)
        inc l
        cp 216
        jr z,plw_t
        cp b
        jr c,plw_a
        cp c
        jr nc,plw_b
        ld a,d
        cp e
        jr nc,plw2
        ld a,e
plw2:
        inc a
        ld d,a
        ld e,a
        jr plw1
plw_a:
        inc d
        jr plw1
plw_b:
        inc e
        jr plw1
plw_t:
        ld a,l
        dec a
        push hl
        ld hl,PL_END
        cp (hl)
        pop hl
        jr c,plw1
        ld a,c
        sub SW_HI
        ld c,a
        ret

pl_pjout:                       ; every projectile row out of the list (216), its y kept 128 bytes lower
        ld a,(PL_T1)
        ld hl,PL_T1E
        call plo_r
        ld a,(PL_T2)
        ld hl,PL_T2E
plo_r:
        ld b,(hl)
        ld l,a
        ld h,bcnt>>8
plo1:
        ld a,l
        cp b
        ret nc
        ld a,(hl)
        res 7,l
        ld (hl),a
        set 7,l
        ld (hl),216
        inc l
        jr plo1

pl_greedy:                      ; each projectile row back in turn (tier 1's, then tier 2's) while both tables
        ld a,(n_robo)           ; hold their rows at PL_BS and sat_buf its rows (SB_ROWS)
        ld hl,n_en
        add a,(hl)
        ld (PL_MX),a
        ld a,(PL_T1)
        ld hl,PL_T1E
        call plg_r
        ld a,(PL_T2)
        ld hl,PL_T2E
plg_r:
        ld b,(hl)
        ld c,a
plg1:
        ld a,c
        cp b
        ret nc
        push bc
        ld a,(PL_MX)
        cp SB_ROWS
        jr nc,plg8
        ld l,c
        ld h,bcnt>>8
        res 7,l
        ld a,(hl)
        set 7,l
        ld (hl),a
        push hl
        ld a,(PL_BS)
        ld c,a
        call pl_walk
        pop hl
        ld a,d
        cp 32+1
        jr nc,plg7
        ld a,e
        cp 32+1
        jr nc,plg7
        ld hl,PL_MX
        inc (hl)
        jr plg8
plg7:
        ld (hl),216
plg8:
        pop bc
        inc c
        jr plg1

pl_mark:                        ; the projectiles whose rows are out (216): tier 3, the VDP's (as x_pjr leaves
        ld a,(PL_T1)            ; one out; n_pj less them), in plb_pj's order
        ld c,0
        call plm_t
        ld a,(PL_T2)
        ld c,1
plm_t:                          ; A = the tier's first row, C = 0 tier 1, 1 tier 2
        ld e,a
        ld d,bcnt>>8
        ld hl,sh_tab
        ld b,1
plm1:
        ld a,(hl)
        call cp_hide
        jr z,plm3
        ld a,(shot_hid)
        and b
        jr nz,plm3
        ld a,(sh_t2)
        and b
        jr z,plm2
        ld a,1
plm2:
        cp c
        jr nz,plm3
        ld a,(de)
        inc e
        cp 216
        jr nz,plm3
        ld a,(shot_hid)
        or b
        ld (shot_hid),a
        ld a,b
        cpl
        push hl
        ld hl,sh_t2
        and (hl)
        ld (hl),a
        ld hl,n_pj
        dec (hl)
        pop hl
plm3:
        inc hl
        inc hl
        inc hl
        inc hl
        sla b
        ld a,b
        cp 1<<NSHOTS
        jr c,plm1
        ld a,c
        add a,a
        add a,a
        inc a
        ld c,a
        ld ix,eb_tab
        ld b,EB_NV
plm5:
        ld a,(ix+13)
        and 7
        cp c
        jr nz,plm6
        ld a,(de)
        inc e
        cp 216
        jr nz,plm6
        set 1,(ix+13)
        res 2,(ix+13)
        ld hl,eb_cnt
        dec (hl)
        ld hl,n_pj
        dec (hl)
plm6:
        push de
        ld de,EB_LEN
        add ix,de
        pop de
        djnz plm5
        ret

x_sw_prep:                      ; (robo_sprites' sw_prep, before the uploads) a split planned: the rows' y in
                                ; the table's order (sat_rows, mode 1), each row's index in A and B (x_sw_map),
                                ; mode 2 with table A's pass first
        ld a,1
        ld (SW_MODE),a
        ld a,SPR0
        ld (SW_V),a
        call sat_rows
        ld a,(SW_V)
        add a,SW_YL&255
        ld l,a
        ld h,SW_YL>>8
        ld (hl),216
        call x_sw_map
        jr z,swp1
        xor a                   ; (a table over 32: the projectiles' rows came after the plan, BM3f's bombs;
                                ; SW_SV 0: robo_sprites' sw_prep takes the 32's cuts and builds the rows again)
        ld (SW_SV),a
        ld (SW_MODE),a
        ret
swp1:
        ld a,2
        ld (SW_MODE),a
        ld hl,PAD4              ; a hidden entry: y under the display (hide_y), x, pattern, colour 0
        ld a,(hide_y)
        ld (hl),a
        inc l
        xor a
        ld (hl),a
        inc l
        ld (hl),a
        inc l
        ld (hl),a
        ld (SW_PASS),a
        ld (sw_hrow),a          ; (cf4c: the row hook live, its "or a / ret" two nops; the group hook's push
        ld (sw_hrow+1),a        ; af: msx/ram2.asm)
        ld a,0F5h
        ld (sw_hgrp),a
sw_inval:                       ; the set's colour copies void (every writer writes, each row placed by the
        ld a,(spr_set)          ; hooks); this pass's colour table into the row hook (A13-A8: 2Ch set 0, 28h
        xor 1                   ; set 1; table B's ^ 14h: 38h, 3Ch), its index offset into the group hook
        and 1
        ld e,a
        ld hl,set_rows
        ld bc,db_blk+DR_ROWS
        jr z,swi1
        ld hl,set_rows+SET_ROWS
        ld bc,db_blk+DR_ROWS+E_SET_ROWS
swi1:
        ld a,0FFh
        ld (hl),a
        ld (bc),a
        ld hl,DB_LEN
        add hl,bc
        ld (hl),a
        ld a,e
        add a,a
        add a,a
        xor 02Ch
        ld e,a
        ld a,(SW_PASS)
        ld (SW_HGA),a
        or a
        ld a,e
        jr z,swi9
        xor 014h
swi9:
        ld (SW_HRC),a
        ret

x_sw_next:                      ; (robo_sprites' sw_next, after a pass) Z: table B's pass next; NZ: the
        ld a,(SW_MODE)          ; picture done, NX_SW its switch's R#19 (S_v - 2: maps 1 and 5's r19_adj 0;
        cp 2                    ; 0: one table)
        jr z,swn0
        xor a
        ld (NX_SW),a
        inc a
        ret
swn0:
        ld a,(SW_PASS)
        or a
        jr nz,swn1
        ld a,64
        ld (SW_PASS),a
        call sw_inval
        xor a
        ret
swn1:
        xor a
        ld (SW_PASS),a
        ld (SW_MODE),a
        call sw_inval           ; (the copies void again: table A's next picture of this set rewritten)
        ld a,0B7h               ; (the hooks off: or a / ret; ret)
        ld (sw_hrow),a
        ld a,0C9h
        ld (sw_hrow+1),a
        ld (sw_hgrp),a
        ld a,(SW_SV)
        sub 2
        ld (NX_SW),a
        ret

x_sw_map:                       ; (x_sw_prep) SW_YL: the table's rows' y from v = SPR0 (216 after them): each
                                ; row's index in A (SW_IA) and in B (SW_IB) at the line SW_SV (FFh: not
                                ; there; cf4c: written row by row, no clear); Z when both hold 32 at most
        ld a,(SW_SV)
        ld c,a
        sub SW_LO-1
        ld b,a
        ld a,c
        add a,SW_HI
        ld c,a
        ld de,SPR0*257
        ld hl,SW_YL+SPR0
xsm1:
        ld a,(hl)
        cp 216
        jr z,xsm9
        cp b
        jr c,xsm_a
        cp c
        jr nc,xsm_b
        ld a,d
        cp e
        jr nc,xsm2
        ld a,e
xsm2:
        res 7,l
        ld (hl),a
        set 6,l
        ld (hl),a
        res 6,l
        set 7,l
        inc a
        ld d,a
        ld e,a
        jr xsm3
xsm_a:
        res 7,l
        ld (hl),d
        set 6,l
        ld (hl),0FFh
        res 6,l
        set 7,l
        inc d
        jr xsm3
xsm_b:
        res 7,l
        ld (hl),0FFh
        set 6,l
        ld (hl),e
        res 6,l
        set 7,l
        inc e
xsm3:
        inc l
        jr xsm1
xsm9:
        ld a,d
        cp 32+1
        jr nc,xsm_no
        ld a,e
        cp 32+1
        jr nc,xsm_no
        xor a
        ret
xsm_no:
        or 1
        ret

; --- cf4c: the attribute table's writers, the fixed code's until cf4c (msx/robosprites.asm robo_sprites:
; the places, en_passf; each pass's table, satf)
x_sat:                          ; E = the set: this pass's attribute table at its row SPR0 (1EE00h, 1EA00h;
        ld a,SPR0               ; a split's B 1FA00h, 1FE00h: A13-A8 2Eh ^ 04h set 1 ^ 14h B), its rows
        ld (SW_V),a             ; (sat_rows), the table's end (E kept)
        ld (SW_CUR),a
        ld a,e
        add a,a
        add a,a
        xor 02Eh
        ld h,a
        ld a,(SW_PASS)
        or a
        ld a,h
        jr z,xst1
        xor 014h
xst1:
        ld h,a
        ld l,4*SPR0
        ld a,7
        call vram_ati
        call sat_rows
        ld a,216
        out (VDP_DATA),a
        ld hl,tipc10            ; (F7j5) the rifle's tip's colour rows at its place (msx/far10.asm x_tipc10)
        jp kb_far

sat_rows:                       ; the table's rows in its order, by sat_seg (to the VDP, or a split's modes)
        ld bc,0E01h             ; the explosions' rows
        call en_pass
        ld c,VDP_DATA
        ld a,(n_robo)           ; tier 1's rows (after the characters' in sat_buf)
        ld hl,n_en
        add a,(hl)
        add a,a
        add a,a
        ld l,a
        ld h,sat_buf/256
        ld a,(n_s1)
        ld b,a
        ld a,(n_b1)
        add a,b
        call sat_seg
        push hl                 ; (tier 2's after them)
        ld hl,sat_buf           ; his
        ld a,(n_robo)
        call sat_seg
        ld bc,1                 ; the other enemies'
        call en_pass
        ld a,(r_tip)            ; (F7j5) his rifle's tip after them: the characters' last row (msx/far10.asm x_tip10)
        ld l,e
        ld h,sat_buf/256
        ld c,VDP_DATA
        call sat_seg
        pop hl
        ld a,(n_s1)             ; tier 2's
        ld b,a
        ld a,(n_sh)
        sub b
        ld b,a
        ld a,(n_eb)
        add a,b
        ld b,a
        ld a,(n_b1)
        neg
        add a,b
        ld c,VDP_DATA
        call sat_seg
        ld hl,mk_rows           ; the ITEM marker's
        ld a,(mk_n)
        jp sat_seg

en_pass:                        ; B = 0Eh: the slots holding an explosion (list 4), 0: the others; C = 0:
        ld a,(n_robo)           ; their places (DR_PLACE = D on), 1: their rows to the VDP (sat_buf: after
        add a,a                 ; his, the slot up high's first; E its rows' offset there)
        add a,a
        ld e,a
        ld iy,db_blk+DB_LEN
        ld a,(sl_blk+SL_LEN+1)
        call enp1
        ld iy,db_blk
        ld a,(sl_blk+1)
enp1:                           ; A = the slot's type, IY -> its draw block
        cp 00Eh
        jr z,enp2
        xor a
enp2:
        cp b
        jr nz,enp9
        ld a,c
        or a
        jr nz,enp3
        ld (iy+DR_PLACE),d
        ld a,(iy+DR_NROWS)
        add a,d
        ld d,a
        jr enp9
enp3:
        push bc
        push de
        ld l,e
        ld h,sat_buf/256
        ld a,(iy+DR_NROWS)
        ld c,VDP_DATA
        call sat_seg
        pop de
        pop bc
enp9:
        ld a,(iy+DR_NROWS)
        add a,a
        add a,a
        add a,e
        ld e,a
        ret

sat_seg:                        ; HL -> rows, A = their count (0: none): to the VDP (C = VDP_DATA; B kept)
        add a,a
        add a,a
        ret z
        push bc
        ld b,a
        ld a,(SW_MODE)          ; (cf4b: a split's modes)
        or a
        jr nz,ss_sw
        call outi_b
        pop bc
        ret
ss_sw:                          ; (cf4b) 1: each row's y into SW_YL at its v (sw_prep); 2: each row at its
        push de                 ; index in this pass's table (sw_map's), hidden entries before it (DE kept)
        srl b
        srl b
        dec a
        jr nz,c4wo
c4wc:
        ld a,(SW_V)
        ld e,a
        inc a
        ld (SW_V),a
        ld a,e
        add a,SW_YL&255
        ld e,a
        ld d,SW_YL>>8
        ld a,(hl)
        ld (de),a
        inc hl
        inc hl
        inc hl
        inc hl
        djnz c4wc
        pop de
        pop bc
        ret
c4wo:
        ld a,(SW_V)
        ld e,a
        inc a
        ld (SW_V),a
        ld a,(SW_PASS)
        add a,e
        ld e,a
        ld d,SW_IA>>8
        ld a,(de)
        cp 0FFh
        jr z,c4wx
        ld e,a
c4wp:
        ld a,(SW_CUR)
        cp e
        jr nc,c4wr
        inc a
        ld (SW_CUR),a
        push bc
        push hl
        ld hl,PAD4
        ld c,VDP_DATA
        outi
        outi
        outi
        outi
        pop hl
        pop bc
        jr c4wp
c4wr:
        inc a
        ld (SW_CUR),a
        push bc
        ld c,VDP_DATA
        outi
        outi
        outi
        outi
        pop bc
        jr c4wn
c4wx:
        inc hl
        inc hl
        inc hl
        inc hl
c4wn:
        djnz c4wo
        pop de
        pop bc
        ret
