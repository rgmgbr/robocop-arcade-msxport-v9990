; msx/boss4.asm (included by msx/far11.asm, run from FAR11_BANK at A000h; F7f): map 4's boss point and its boss set,
; two $22 tracked crane vehicles with their arms $23, claws $24 and riders $1D v2 (t02_map4 $96F6, boss4_spawn $B3CA,
; obj_22 $A9F6, obj_23 $AD50, obj_24 $AEEE, obj_1d $A772; docs/ARCADE_ANALYSIS.md "Map 4: two $22"). msx/ed209.asm
; (FAR) sends map 4 here through the fixed code's bb_call, as map 2 to its van (st_bbank: the stage's boss bank).
;
; The boss point: the camera's x at st_cam_max (the arcade's $700) with its y at B4_CAMY is T. From then every lock is
; on (cam_blk bits 0-3, the arcade's $FFB540 = 15), the tune fades (MQ_FADE) and the set-up runs, as the van's
; (msx/van.asm): the arena's scenery band (world y 512-607, its map rows 16-21, columns 96-111) built from the tile
; cache into the page the view does not show, then copied to page 2's lines 512-607; the pieces (tools/msxboss4.py,
; the blob BS4) loaded into page 2's lines 624-767 and page 3's lines the street actors' slabs and the field caches
; leave free in map 4 (tools/msxboss4.py HOMES); then the page shown copied onto the other one and the two pages
; on (vf_on). T + 63: the boss tune and boss4_spawn's two groups (their first tick T + 64).
;
; The pictures (the van's way, docs/F5_DESIGN.md 6.6): each picture of a group is drawn on the hidden page, the
; union of its group's box there, on the page shown and the new one restored (above world y 512 the sky, one colour:
; HMMV 0; from 512 page 2's band: HMMM), every piece meeting the union over it (LMMM TIMP, cut to the union; a piece
; across world y 512, the ring's line 255, in two copies), then in one step the rectangles other objects left out of
; that page copied from the page shown, the grenades and item D's projectiles over the union, and the flip. A job
; draws one group (the other's pieces in its union from that page's own record). At 100 %.

B4Q_T:     equ ED_PH+3          ; word: the ticks since T
B4Q_SET:   equ ED_PH+5          ; the set-up: 0 the band's tiles, 1 its copy into page 2, 2 the pieces' lines,
                                ; 3 the pages, 4 done
B4Q_R:     equ ED_PH+7          ; the band's next map row and column
B4Q_C:     equ ED_PH+8
        if V9K
B4Q_WF:    equ B4Q_R            ; (eq1s; the V9938 set-up's, which never runs here) not 0 from T while the round's tune plays on, somebody
        endif                   ; still waiting; 0 once its fade is asked (B4Q_T counts from there)
B4Q_PC:    equ ED_PH+9          ; the loader's piece and line
B4Q_PL:    equ ED_PH+10
B4Q_ST:    equ ED_PH+17         ; a job step's part (0 the first, 1 a split piece's or the restore's second)
B4Q_TURN:  equ ED_PH+18         ; $FFB780: the group whose turn it is (1 v1, 2 v2; 0 none yet)
B4Q_PH:    equ ED_PH+20         ; 1: this punch of his has hit a window
; (kept: ED_PH+2 bm_on, +6 ed_job, +11-16, +19 ex_job, +21-28 vf_*, +24 on the motorcycle's)

B4:        equ tc_slot+64       ; the boss set (the tile cache's RAM, free from the set-up's band copy; the bytes
                                ; the shared code reads as the van's stay 0: VN_MK..VN_MON, VN_PS..VN_WO)
G_LEN:     equ 48               ; a group: its vehicle, arm and claws (msx/boss4.asm's own layout)
GON:       equ 0                ; 0 none, 1 alive, 2 dying (its death script), 3 gone
GXF:       equ 1                ; x: fraction, pixels (word)
GX:        equ 2
GVX:       equ 4                ; word: +$A, 8.8 signed
GACT:      equ 6                ; +$18 0-5
GTK:       equ 7                ; +$1A (word)
GHOME:     equ 9                ; word: +$38
GCYC:      equ 11               ; +$3A 1-3
GTRK:      equ 12               ; +$12 1-2 (the tracks)
GTT:       equ 13               ; +$1C
GHOLD:     equ 14               ; +$3B: a grab under way
GSVX:      equ 15               ; word: +$3C, the speed the grab stopped
GRH:       equ 17               ; +$45: its riders hold
GOFF:      equ 18               ; +$47: its grabs off for good (after his escape): bit 0; bit 1 (jy5, V9K) its arm's touch on
GCL:       equ 19               ; +$19: the claws' action it asks
GHP:       equ 20
GFL:       equ 21               ; its hit's flash (ticks)
GCOOL:     equ 22               ; ticks before its touch costs him again
GDS:       equ 23               ; dying: its death script's pair and ticks
GDT:       equ 24
GAGE:      equ 25               ; word: its ticks (vehicle_voice, v1)
AON:       equ 27               ; the arm: on, y (fraction, word), vy (word 8.8), action 0-4
AYF:       equ 28
AY:        equ 29
AVY:       equ 31
AACT:      equ 33
C0:        equ 34               ; the claws (CL_LEN each): on, x from the vehicle's (fraction, word), action 0-4,
CL_LEN:    equ 7                ; the snap's phase (+$19) and steps of 1.5 (+$38), the struggle's last index (+$46)
CON:       equ 0
CXF:       equ 1
CDX:       equ 2
CACT:      equ 4
CSUB:      equ 5
CST:       equ 6
CLAST:     equ C0+2*CL_LEN      ; 48: (G_LEN) the claws' last struggle index: a byte a group below
G0:        equ B4
G1:        equ B4+G_LEN
B4_CL:     equ B4+2*G_LEN       ; 2 bytes: each group's claws' struggle index shown last (+$46; sound $0E)
; the pictures: a record a page (RD0 page 0's, RD1 page 1's) and the job's (RJ): 8 bytes a group: the vehicle's x
; (word, 0: none), its tracks' frame (bit 7: flashing), the arm's y less the vehicle's (80h: none), each claw's x less
; the vehicle's (80h: none), each rider's pose (0: none; 1-5 frames 4-8 facing right, 6-10 facing left)
RD0:       equ B4+98
RD1:       equ RD0+16
RJ:        equ RD1+16
RG_LEN:    equ 8
RX:        equ 0
RTRK:      equ 2
RAY:       equ 3
RC0:       equ 4
RC1:       equ 5
RR0:       equ 6
RR1:       equ 7
JG:        equ RJ+16            ; the job: its group, the union (page x, even width; world y: first line word,
JUX:       equ JG+1             ;   lines), its pieces drawn and their count
JUW:       equ JG+2
JUY:       equ JG+3
JUH:       equ JG+5
JK:        equ JG+6
JN:        equ JG+7
JYA:       equ JG+8             ; word: a piece's first world line kept for its second part
JSY:       equ JG+10            ; word: its source line there
JM:        equ JG+12            ; the groups still to draw in this cycle (bit 0 group 0, bit 1 group 1)
; (B4+160-168: VN_MK..VN_MON, the van's, stay 0)
VG:        equ B4+170           ; each grenade's part of the job's rectangle (msx/van.asm's VG layout)
VG_LEN:    equ 7
; (B4+184-188: free since F8b5 moved ST3, RoboCop's state 3, to MAPRAM + 0E0h: msx/ram.inc)
; (B4+200-203: VN_PS..VN_WO, the van's, stay 0; the sync's list vf_dn, VF_DL: msx/ram.inc, off this RAM since RD5b)
B4_END:    equ B4+209           ; (b4_init clears B4 to here: the van's bytes the shared code reads stay 0)
R_BLK:     equ tc_slot+512      ; the riders' blocks (4 x SL_LEN: group 0's two, then group 1's)
JL:        equ R_BLK+4*SL_LEN   ; the job's pieces: (row, x word, y word, op) a piece
JL_LEN:    equ 6
JL_N:      equ 48
        if (JM+1 > B4+160) | (VG+VG_LEN*2 > B4+184) | (JL+JL_N*JL_LEN+10 > tc_slot+512+2*TC_SLOTS)
        error "msx/boss4.asm: the boss set's state does not fit the tile cache's RAM"
        endif

B4_PX:     equ 1792             ; page x = world x - B4_PX (the camera at st_cam_max 1536: its view x 1792-2047)
B4_Y:      equ 607              ; the vehicles' y (boss4_spawn)
B4_CAMY:   equ 384              ; the camera's y at the boss point (the wall's top: the view's lines 418-617)
B4_R23:    equ 162              ; R#23 then: page line 162 = world y 418
B4_SKY:    equ 512              ; world y up to 511 the sky (one colour, entry 0), 512-607 the band (page 2's lines)
B4_TOP:    equ 418
        if DIFF = 0             ; (energy_by_difficulty $5E18: $22 class 2, $1D class 0; DIFF 0-3 Easy-Hardest)
B4_HP:     equ 10
B4_RHP:    equ 2
        endif
        if DIFF = 1
B4_HP:     equ 20
B4_RHP:    equ 2
        endif
        if DIFF = 2
B4_HP:     equ 20               ; (the port's Hard: obj_new's 20, the riders' 2 x 1.5)
B4_RHP:    equ 3
        endif
        if DIFF = 3
B4_HP:     equ 30
B4_RHP:    equ 4
        endif
B4_BR0:    equ 16               ; the band's map rows and columns
B4_BR1:    equ 21
B4_BC0:    equ 96
B4_TEMPL:  equ 0                ; a $1D v2 record of map 4's list: the riders' en_spawn (then placed as boss4_spawn's)
B4_RSLOT:  equ 6                ; (their cur_slot: the field slots, none in map 4)
SP_AP4:    equ 7                ; (jy5) sp_ap's places (msx/v9k/v9gate.asm SP_APN)

; --- the tick (bb_call from msx/ed209.asm x_ed_tick)
x_b4_tick:
        ld a,(ED_PH)
        or a
        jr nz,bt_on
        ld hl,(cam_x)           ; (phase 0) the boss point: the camera at its last x, its y the wall's
        ld de,(st_cam_max)
        or a
        sbc hl,de
        ret c
        ld hl,(cam_y)
        ld de,B4_CAMY
        or a
        sbc hl,de
        ret nz
        ld a,1
        ld (ED_PH),a
        if V9K                  ; (eq1s) the fade is b4_wait's: when nobody waits any more, map 1's order (msx/ed209.asm et_wait)
        ds 5
        else
        ld a,MQ_FADE
        ld (mus_q),a
        endif
        if V9K                  ; (jy2) no V9938 set-up for the V9990 edition, as map 2's van (msx/van.asm): B4Q_SET 4 at T
        ld hl,0FFFFh            ; (b4_load never runs) and B4Q_T from -1, so that the tune and the vehicles come at T + 63
        ld (B4Q_T),hl           ; (MAME: the boss point's tick 1465, the vehicles' 1528: tools/mamewalk_map4.lua's clear)
        ld a,4
        ld (B4Q_SET),a
        xor a
        else
        ld hl,0
        ld (B4Q_T),hl
        xor a
        ld (B4Q_SET),a
        endif
        ld (B4Q_PH),a
        ld (B4Q_ST),a
        ld (B4Q_TURN),a
        ld a,B4_BR0
        ld (B4Q_R),a            ; (eq1s: B4Q_WF, the round's tune plays on)
        ld a,B4_BC0
        ld (B4Q_C),a
        ld hl,(st_cam_max)      ; (the V9958's ring left of the view given up, as ED-209's)
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        dec l
        ld a,l
        ld (col_lo),a
        jr bt_lock
bt_on:
        cp 2                    ; (F7h4) the clear (the arrest, msx/far12.asm through msx/far2.asm x_ed_clr): ED_PH
        jr c,bt_lock            ; 2 or 3 there, STAGE CLEAR shown on 3 only (msx/weapons.asm); AR_ST read from
        ld a,(AR_ST)            ; phase 2 on (b4_init cleared it: in the set-up the tile cache's RAM still holds
        or a                    ; its tiles' slots there)
        jr z,bt_lock
        ld a,0Fh                ; (the clear: the locks still; the pictures go on)
        ld hl,cam_blk
        or (hl)
        ld (hl),a
        call b4_want
        jp clear_far2
bt_lock:
        ld a,0Fh                ; every lock (t02_map4's 15)
        ld hl,cam_blk
        or (hl)
        ld (hl),a
        ld hl,(B4Q_T)
        inc hl
        ld (B4Q_T),hl
        if V9K == 0
        ld a,(B4Q_SET)
        cp 4
        jr z,bt_set
        call b4_load            ; (the pieces' lines, once the band is built)
        ld hl,(B4Q_T)           ; (the set waits for its set-up: none before it is in VRAM)
        ld de,63
        or a
        sbc hl,de
        ret c
        ld hl,62
        ld (B4Q_T),hl
        ret
        endif
bt_set:
        if V9K                  ; (jy5) whoever the crowd's gate still holds comes in first, as map 2's backlog before the van; those
        call b4_wait            ; alive fight on beside the vehicles, through the arrest too. (eq1s) In map 1's order (b4_wait, at
        ret c                   ; this file's end): the round's tune plays on till then, then its fade and the 63 ticks
        jp nz,b4_life
        jr btw2
        ds 34                   ; (b4_init and all after it stay at their places)
btw2:
        else
        ld hl,(B4Q_T)
        ld de,63
        or a
        sbc hl,de
        ret c
        jp nz,b4_life
        endif
        ld a,2                  ; T + 63: the boss tune and boss4_spawn
        ld (ED_PH),a
        ld (mus_q),a
        jp b4_init

; --- boss4_spawn ($B3CA): group 0 ($22 v1 at 2127, its arm at x - 48, y - 64, its claws at x - 32 and x - 64, y - 48,
; its riders at (x, y - 40) and (x + 40, y - 48)); group 1 ($22 v2 at 1711, mirrored); the riders hold (+$45 1)
b4_init:
        ld hl,B4
        ld b,B4_END-B4          ; (VN_MK..VN_MON and VN_PS..VN_WO among them: 0)
bi1:
        ld (hl),0
        inc hl
        djnz bi1
        ld hl,R_BLK
        ld bc,4*SL_LEN
bi2:
        ld (hl),0
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,bi2
        ld ix,G0
        ld hl,2127
        ld de,-32*256+(-64&255)
        call bi_grp
        ld ix,G1
        ld hl,1711
        ld de,32*256+64
        call bi_grp
        ld a,80h                ; (no picture on either page yet)
        ld hl,RD0
        ld b,48
bi3:
        ld (hl),0
        inc hl
        djnz bi3
        if V9K == 0             ; (jy2: on the V9990 edition they come, as the arcade's: no mover's lines hold pieces)
        xor a                   ; (the van's crew rule: the arena's enemies still waiting for a sprite slot never
        ld (sp_q),a             ; come; none may start a mover, whose slabs' lines in page 3 hold pieces now)
        ld (sp_q+SPQ_LEN),a
        endif
        if V9K
        ld a,(snd_spn)          ; (jy5) the riders count for no voice (obj_spawn's $45 at every tenth thug: the vehicles make
        push af                 ; theirs themselves; MAME j4n, j4x: none at 1528, 1070)
        xor a
        ld (snd_spn),a
        call bi_rid4
        pop af
        ld (snd_spn),a
        ret
bi_rid4:
        endif
        ld iy,R_BLK             ; the four riders, made at once (no sprite slot: the job draws them)
        ld hl,2127
        ld de,567
        call bi_rider
        ld hl,2167
        ld de,559
        call bi_rider
        ld hl,1711
        ld de,567
        call bi_rider
        ld hl,1671
        ld de,559
bi_rider:                       ; IY -> a rider's block (then the next), HL, DE = its place: en_spawn from the
        push hl                 ; template record in the working slot, then into its block, placed, its energy
        push de
        ld a,(cur_slot)
        push af
        ld a,B4_RSLOT
        ld (cur_slot),a
        ld a,B4_TEMPL
        ld hl,en_spawn
        call fx_keep
        pop af
        ld (cur_slot),a
        pop de
        pop hl
        ld (en_x),hl
        ld (en_y),de
        ld a,B4_RHP
        ld (en_hp),a
        push iy
        pop de
        ld hl,en_on
        call sl_copyb           ; (F7s1: SL_LEN LDIs, 16 T a byte against LDIR's 21)
        ld de,SL_LEN
        add iy,de
        ret
bi_grp:                         ; IX -> a group, HL = its x, D, E = its claws' x less its
        ld (ix+GON),1
        ld (ix+GX),l
        ld (ix+GX+1),h
        ld (ix+GRH),1
        ld (ix+GHP),B4_HP
        ld (ix+GTRK),2          ; (jy9: 1 before) the arcade's +$12 starts at 0: its first turn, the next tick, makes it 1
        ld (ix+AON),1
        ld (ix+AY),(B4_Y-64)&255
        ld (ix+AY+1),(B4_Y-64)/256
        ld (ix+C0+CON),1
        ld (ix+C0+CDX),d
        ld a,d
        rla
        sbc a,a
        ld (ix+C0+CDX+1),a
        ld (ix+C0+CL_LEN+CON),1
        ld (ix+C0+CL_LEN+CDX),e
        ld a,e
        rla
        sbc a,a
        ld (ix+C0+CL_LEN+CDX+1),a
        ret

; --- a tick of the set: each group as the arcade's object list runs it (the vehicle, its arm, its claws, its riders),
; the hits and touches, the ENEMY bar; the map's end once both are gone; then the picture
b4_life:
        ld ix,G0
        ld c,0
        call bl_grp
        ld ix,G1
        ld c,1
        call bl_grp
        call b4_riders
        ld a,(G0+GON)           ; both gone: the clear (stage_clear_go $99E6, as msx/van.asm vu_end)
        cp 3
        jp nz,b4_want
        ld a,(G1+GON)
        cp 3
        jp nz,b4_want
        if V9K                  ; (jy5) six ticks later, once the last explosions are over (MAME j4n, j4x, j4b, j4s: the last
        ld hl,G0+GDT            ; vehicle gone at 4023, $01 at 4029), the silence: a dead group's GDT, 0 by then, counts
        inc (hl)                ; them; his energy as it stands then (msx/arrest9k.asm)
        ld a,(hl)
        cp 7
        jp c,b4_want
        ld a,(r_energy)
        ld (AR_EN),a
        endif
        ld hl,eb_tab            ; every enemy projectile and grenade goes (proj_clear $2940)
        ld de,EB_LEN
        ld b,EB_N
ble1:
        ld (hl),0
        add hl,de
        djnz ble1
        ld a,1                  ; (F7h4: ED_PH stays 2, STAGE CLEAR waits for $4C + 45 ticks: msx/far12.asm)
        ld (AR_ST),a
        ld a,MQ_STOP
        ld (mus_q),a
        ld a,1
        call sfx
        xor a
        ld (t_run),a
        ld (clr_ev),a
        ld h,a
        ld l,a
        ld (clr_vt),hl
        ld a,(vbl_count)
        ld (clr_vl),a
        ld a,0FFh
        ld (h_e),a
        jp b4_want

bl_grp:                         ; IX -> a group, C = its index (0 v1, 1 v2)
        ld a,(ix+GON)
        or a
        ret z
        cp 3
        ret z
        ld hl,b4_g
        ld (hl),c
        ld hl,GFL               ; (its flash: the damage's tick and the next)
        call ix_dec
        cp 2
        jp z,bl_dying
        ld l,(ix+GAGE)          ; its age; v1's voice $4D at 48, 112, 240 (vehicle_voice $3494)
        ld h,(ix+GAGE+1)
        inc hl
        ld (ix+GAGE),l
        ld (ix+GAGE+1),h
        if V9K                  ; (jy5) type $22's own ages, 80, 144 and 272 ($3594; MAME 81, 145, 273), not the van's
        ld a,c
        or a
        jr nz,blg1
        ld de,80
        sbc hl,de
        jr z,blg0
        ld de,144-80
        sbc hl,de
        jr z,blg0
        ld de,272-144
        or a
        sbc hl,de
        jr nz,blg1
        else
        ld a,c
        or h
        jr nz,blg1
        ld a,l
        cp 48
        jr z,blg0
        cp 112
        jr z,blg0
        cp 240
        jr nz,blg1
        endif
blg0:
        ld a,04Dh
        call sfx
blg1:
        ld a,(ix+GHOLD)         ; its action (not while a grab is under way)
        or a
        call z,v22_act
        call v22_group          ; (the claws' action asked, the riders' hold)
        call g_move             ; obj_after: x += vx (its parts by as much)
        call v23_arm
        ld iy,C0
        call v24_claw
        ld iy,C0+CL_LEN
        call v24_claw
        call b4_hits
        ret

; ix_dec: HL = a field's offset in the group: decremented when not 0; A = the group's GON
ix_dec:
        push ix
        pop de
        add hl,de
        ld a,(hl)
        or a
        jr z,ixd1
        dec (hl)
ixd1:
        ld a,(ix+GON)
        ret

; --- obj_22's actions ($AD38)
v22_act:
        ld a,(ix+GACT)
        or a
        jr z,va0
        dec a
        jr z,va1
        dec a
        jr z,va2
        dec a
        jp z,va3
        dec a
        jp z,va4
        jp va5
va0:                            ; 0 ($AA5A): home x, the cycle at 3, the drive in at 0.5 its way; v1: the bar
        ld (ix+GACT),1
        ld a,(ix+GX)
        ld (ix+GHOME),a
        ld a,(ix+GX+1)
        ld (ix+GHOME+1),a
        ld (ix+GCYC),3
        ld hl,-80h              ; (v1 -0.5, v2 +0.5)
        ld a,(b4_g)
        or a
        jr z,va0a
        ld hl,80h
va0a:
        call set_vx
        call v22_tracks
        ld a,(b4_g)
        or a
        ret nz
        ld a,1                  ; (hud_enemy_init: 20 >> 3)
        ld (b_on),a
        ld a,B4_HP/8
        ld (b_step),a
        ld a,B4_HP
        ld (b_hp),a
        ret
va1:                            ; 1 ($AAB0): 80 px in, then parked: home there
        call home_d
        ld de,80
        or a
        sbc hl,de
        jp c,v22_tracks
        ld (ix+GACT),2
        ld hl,0
        call set_vx
        ld a,(ix+GX)
        ld (ix+GHOME),a
        ld a,(ix+GX+1)
        ld (ix+GHOME+1),a
        ret
va2:                            ; 2 ($AADE): its turn: the cycle, the claws snap, out at the cycle's speed, the
        ld hl,B4Q_TURN          ; riders throw
        ld a,(hl)
        or a
        jr nz,va2a
        inc (hl)
va2a:
        call my_turn
        ret nz
        ld (ix+GACT),3
        ld a,(ix+GCYC)
        inc a
        cp 4
        jr c,va2b
        ld a,1
va2b:
        ld (ix+GCYC),a
        ld (ix+GCL),1
        ld (ix+GRH),0
        ld hl,va_out-2
        jp cyc_vx
va3:                            ; 3 ($AB74): out 96 px from home (160 with its partner gone), then 4
        call my_turn
        ret nz
        call home_d
        ld de,96
        call partner
        jr nz,va3a
        ld de,160
va3a:
        or a
        sbc hl,de
        jr nc,va3b
        call v22_tracks
        jp v22_grab
va3b:
        ld (ix+GACT),4
        ld hl,0
        call set_vx
        ld (ix+GTK),64
        ld (ix+GTK+1),0
        ret
va4:                            ; 4 ($ABD2): 64 ticks still, then back at the cycle's speed
        call my_turn
        ret nz
        ld l,(ix+GTK)
        ld h,(ix+GTK+1)
        dec hl
        ld (ix+GTK),l
        ld (ix+GTK+1),h
        ld a,h
        or l
        jr nz,va4a
        ld (ix+GACT),5
        ld hl,va_back-2
        call cyc_vx
va4a:
        jp v22_grab
va5:                            ; 5 ($AC44): back home; there the riders hold, the turn passes (its partner alive)
        call my_turn
        ret nz
        ld a,(ix+GVX+1)         ; next = x + vx (pixels, the fraction's carry in)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        ld a,(ix+GXF)
        add a,(ix+GVX)
        adc hl,de
        ld e,(ix+GHOME)
        ld d,(ix+GHOME+1)
        or a
        sbc hl,de               ; CY: next < home
        bit 7,(ix+GVX+1)
        jr z,va5p
        ccf                     ; (left, $AC60: on while home <= next, so it stands at home itself, not a pixel short)
va5p:
        jr nc,va5_home          ; (right, $AC68: on while next < home)
        call v22_tracks
        jp v22_grab
va5_home:
        ld (ix+GRH),1
        ld hl,0
        call set_vx
        ld (ix+GACT),2
        call partner
        ret z
        ld hl,B4Q_TURN
        ld a,(hl)
        inc a
        cp 3
        jr c,va5t
        ld a,1
va5t:
        ld (hl),a
        ret
va_out:    dw -80h, -80h, -100h, 80h, 100h, 80h        ; $AB44: v1's by the cycle 1-3, then v2's
va_back:   dw 80h, 80h, 100h, -80h, -100h, -80h        ; $AC14
cyc_vx:                         ; HL -> a table less 2: vx = its word for the cycle (v2's 6 bytes on)
        ld e,(ix+GCYC)
        ld d,0
        add hl,de
        add hl,de
        ld a,(b4_g)
        or a
        jr z,cv1
        ld de,6
        add hl,de
cv1:
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
set_vx:
        ld (ix+GVX),l
        ld (ix+GVX+1),h
        ret
home_d:                         ; HL = |x - home|
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        ld e,(ix+GHOME)
        ld d,(ix+GHOME+1)
        or a
        sbc hl,de
        jp abs_hl
my_turn:                        ; Z when the turn is this group's
        ld a,(b4_g)
        inc a
        ld hl,B4Q_TURN
        cp (hl)
        ret
partner:                        ; NZ while the other vehicle lives (not dying: its pointer, cleared by v22_dead)
        push hl
        ld hl,G1+GON
        ld a,(b4_g)
        or a
        jr z,pt1
        ld hl,G0+GON
pt1:
        ld a,(hl)
        pop hl
        cp 1
        jr z,pt2
        xor a
        ret
pt2:
        or a
        ret
v22_tracks:                     ; ($ACC0) while it moves: the tracks' next frame every other tick
        ld a,(ix+GVX)
        or (ix+GVX+1)
        ret z
        ld a,(ix+GTT)
        or a
        jr z,vt1
        dec (ix+GTT)
        ret
vt1:
        ld (ix+GTT),1
        ld a,(ix+GTRK)
        xor 3
        ld (ix+GTRK),a
        ret
v22_grab:                       ; ($ACEE) its grabs on and RoboCop within 2 px of x -+ 48: it stops, the claws grab
        ld a,(ix+GOFF)
        or a
        ret nz
        ld de,-48
        ld a,(b4_g)
        or a
        jr z,vg1
        ld de,48
vg1:
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        add hl,de
        ld de,(rx)
        or a
        sbc hl,de
        call abs_hl
        ld a,h
        or a
        ret nz
        ld a,l
        cp 2
        ret nc
        ld a,(ix+GVX)
        ld (ix+GSVX),a
        ld a,(ix+GVX+1)
        ld (ix+GSVX+1),a
        ld hl,0
        call set_vx
        ld (ix+GCL),2
        call v22_group
        ld (ix+GHOLD),1
        ret

v22_group:                      ; ($B1EC) the claws' action asked (not during a grab), the riders' hold
        ld a,(ix+GHOLD)
        or a
        jr nz,g22b
        ld a,(ix+GCL)
        bit 0,(ix+C0+CON)
        jr z,g22a
        ld (ix+C0+CACT),a
g22a:
        bit 0,(ix+C0+CL_LEN+CON)
        jr z,g22b
        ld (ix+C0+CL_LEN+CACT),a
g22b:
        ld a,(ix+GHOLD)         ; the arm's vy: the vehicle's (0) unless a grab is under way or its grabs are off
        or (ix+GOFF)
        ret nz
        ld (ix+AVY),a
        ld (ix+AVY+1),a
        ret

g_move:                         ; x += vx (16.8); its live riders by as many pixels (obj_0c_riders' speeds)
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        push hl
        ld a,(ix+GVX+1)         ; (DE = the pixels, sign-extended; then the fraction's carry)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld a,(ix+GXF)
        add a,(ix+GVX)
        ld (ix+GXF),a
        adc hl,de
        ld (ix+GX),l
        ld (ix+GX+1),h
        pop de
        or a
        sbc hl,de
        ret z
        ex de,hl                ; DE = the pixels moved
        call rid_blk
        ld b,2
gmv1:
        push bc
        ld a,(iy+0)
        or a
        jr z,gmv2
        ld a,(iy+en_dead-en_on)
        or a
        jr nz,gmv2
        ld l,(iy+en_x-en_on)
        ld h,(iy+en_x+1-en_on)
        add hl,de
        ld (iy+en_x-en_on),l
        ld (iy+en_x+1-en_on),h
gmv2:
        ld bc,SL_LEN
        add iy,bc
        pop bc
        djnz gmv1
        ret
rid_blk:                        ; IY -> this group's first rider's block (b4_g)
        ld iy,R_BLK
        ld a,(b4_g)
        or a
        ret z
        ld iy,R_BLK+2*SL_LEN
        ret

; --- obj_23, the arm ($AD50): down 4.0 to his y - 48 (a catch within 4 px of his x) or, its grabs off, to the
; vehicle's y - 40; up 2.0 to the vehicle's y - 88, then the vehicle's drive again and the claws' snap
v23_arm:
        ld a,(ix+AON)
        or a
        ret z
        ld a,(ix+AACT)
        dec a
        jr z,aa1
        dec a
        jr z,aa2
        dec a
        jr z,aa3
        dec a
        jr z,aa4
        jp a_move
aa1:
        ld (ix+AVY),0
        ld (ix+AVY+1),4
        ld (ix+AACT),2
aa2:
        ld a,(ix+GOFF)
        or a
        jr nz,aa2off
        ld hl,(ry)              ; down while its y <= his y - 48
        ld de,-48
        add hl,de
        call arm_y
        ex de,hl
        or a
        sbc hl,de               ; HL = its y - (his y - 48)
        jp z,a_move
        jp m,a_move
        call arm_x              ; at his height: within 4 px of his x, the catch
        ld de,(rx)
        or a
        sbc hl,de
        call abs_hl
        ld a,h
        or a
        jr nz,aa2up
        ld a,l
        cp 4
        jr nc,aa2up
        xor a
        ld (ix+AVY),a
        ld (ix+AVY+1),a
        ld (ix+AACT),a
        ld a,(r_state)          ; (his states 0 and 1 only: not knocked back, dying or at the end)
        cp 2
        jr nc,a_move
        ld (ix+C0+CACT),3
        ld (ix+C0+CL_LEN+CACT),3
        jr a_move
aa2off:
        if V9K                  ; (jy5) from here on its arm touches him (obj_23 $AD50: +$27 3 as it first comes down with the
        set 1,(ix+GOFF)         ; grabs off, not while it goes up from his escape: MAME j4n, ticks 2398-2426, none)
        endif
        ld de,-40               ; (grabs off) down while its y <= the vehicle's y - 40
        call arm_lim
        jr c,a_move
        jr z,a_move
aa2up:
        ld (ix+AACT),3
aa3:
        ld (ix+AVY),0
        ld (ix+AVY+1),-2&255
        ld (ix+AACT),4
aa4:
        ld de,-88               ; up till its y <= the vehicle's y - 88
        call arm_lim
        jr z,aa4s
        jr nc,a_move
aa4s:
        xor a
        ld (ix+AVY),a
        ld (ix+AVY+1),a
        ld a,(ix+GOFF)
        or a
        jr nz,aa4off
        ld (ix+AACT),a
        ld a,(ix+GSVX)
        ld (ix+GVX),a
        ld a,(ix+GSVX+1)
        ld (ix+GVX+1),a
        ld (ix+GHOLD),0
        ld (ix+GCL),1
        jr a_move
aa4off:
        ld (ix+AACT),1
a_move:                         ; y += vy (16.8); its claws by as much (v23_carry: their y is its + 16)
        ld a,(ix+AVY+1)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld l,(ix+AY)
        ld h,(ix+AY+1)
        ld a,(ix+AYF)
        add a,(ix+AVY)
        ld (ix+AYF),a
        adc hl,de
        ld (ix+AY),l
        ld (ix+AY+1),h
        ret
arm_y:                          ; DE = HL; HL = the arm's y
        ex de,hl
        ld l,(ix+AY)
        ld h,(ix+AY+1)
        ex de,hl
        ret
arm_lim:                        ; DE = a line from B4_Y: C when the arm's y < it, Z when equal
        ld hl,B4_Y
        add hl,de
        ex de,hl
        ld l,(ix+AY)
        ld h,(ix+AY+1)
        or a
        sbc hl,de
        ret
arm_x:                          ; HL = the arm's x (the vehicle's -+ 48)
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        ld de,-48
        ld a,(b4_g)
        or a
        jr z,ax1
        ld de,48
ax1:
        add hl,de
        ret

; --- obj_24, a claw ($AEEE; IY -> its offset in the group), on its vehicle's turn: 1-2 its snap ($AF4A), 3 the catch
; ($B046), 4 the hold ($B080)
v24_claw:
        push iy
        pop de
        push ix
        pop hl
        add hl,de
        push hl
        pop iy                  ; IY -> the claw
        ld a,(iy+CON)
        or a
        ret z
        call my_turn
        ret nz
        ld a,(iy+CACT)
        or a
        ret z
        cp 3
        jr c,cl_snap
        jp z,cl_catch
        jp cl_hold
cl_snap:                         ; ($AF4A) open 17 px at 1.5 a tick (11 steps), then close as far
        ld a,(iy+CSUB)
        or a
        jr nz,csn1
        inc a
        ld (iy+CSUB),a
csn1:
        inc (iy+CST)
        ld a,(iy+CST)
        cp 12
        jr nc,csn_next
        call cl_dir              ; A = 0 or 1: this claw's way
        bit 1,(iy+CSUB)
        jr z,csn2
        xor 1
csn2:
        ld hl,-180h             ; (way 0: -1.5, way 1: +1.5)
        or a
        jr z,csn3
        ld hl,180h
csn3:
        jp cl_add
csn_next:                        ; (the open's last step: the close's first in this tick, as $AF4A falls through)
        ld (iy+CST),0
        ld a,(iy+CSUB)
        cp 2
        jr nc,csn_done
        ld (iy+CSUB),2
        jr csn1
csn_done:
        ld (iy+CSUB),0          ; (closed: a grab's snap ends, claw v1 starts its arm)
        ld a,(iy+CACT)
        cp 2
        ret nz
        ld (iy+CACT),0
        push iy
        pop hl
        push ix
        pop de
        or a
        sbc hl,de
        ld a,l
        cp C0
        ret nz
        ld (ix+AACT),1
        ret
cl_dir:                          ; A = (its group ^ its variant - 1) & 1 ($B036's index)
        push iy
        pop hl
        push ix
        pop de
        or a
        sbc hl,de
        ld a,l
        cp C0
        ld a,0
        jr z,cld1
        inc a
cld1:
        ld hl,b4_g
        xor (hl)
        ret
cl_add:                          ; its x less the vehicle's += HL (8.8)
        ld a,h
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld a,(iy+CXF)
        add a,l
        ld (iy+CXF),a
        ld l,(iy+CDX)
        ld h,(iy+CDX+1)
        adc hl,de
        ld (iy+CDX),l
        ld (iy+CDX+1),h
        ret
cl_catch:                        ; ($B046) RoboCop held: his state 3 next tick, his x the arm's
        ld (iy+CACT),4
        ld a,(r_next)           ; (the other claw's catch this tick: already asked)
        cp 3
        jr z,cl_hold
        xor a
        ld (ST3_E),a
        ld (ST3_W),a
        call arm_x
        ld (rx),hl
        ld a,3
        ld (r_next),a
        ld hl,r_f236
        set 6,(hl)
cl_hold:                         ; ($B080) the claws follow his struggle ($B1AC by the windows won; sound $0E at
        ld a,(ST3_E)            ; a change); his escape: the grabs off for good, the drive again, the arm up,
        or a                    ; both claws destroyed (400 points each)
        jr nz,chd_esc
        ld a,(ST3_W)
        and 3
        ld e,a
        ld hl,B4_CL
        ld a,(b4_g)
        add a,l
        ld l,a
        jr nc,chd1
        inc h
chd1:
        ld a,(hl)
        cp e
        ld (hl),e
        jr z,chd2
        ld a,0Eh
        push de
        call sfx
        pop de
chd2:
        push de
        call cl_dir              ; ($B1AC: [w + 4 (group) + 8 (variant - 1)] bytes)
        pop de
        ld hl,b4_g              ; (cl_dir gave group ^ variant: the variant back)
        xor (hl)
        add a,a
        add a,a
        add a,a
        ld d,a
        ld a,(hl)
        add a,a
        add a,a
        add a,d
        add a,e
        ld e,a
        ld d,0
        ld hl,hold_tab
        add hl,de
        ld e,(hl)
        ld d,-48&255            ; (the arm's x less the vehicle's)
        ld a,(b4_g)
        or a
        jr z,chd3
        ld d,48
chd3:
        ld a,d
        add a,e
        ld (iy+CDX),a
        rla                     ; (-48 + 22 .. 48 + 21: within a byte)
        sbc a,a
        ld (iy+CDX+1),a
        ld (iy+CXF),0
        ret
chd_esc:
        ld (ix+GOFF),1
        ld a,(ix+GSVX)
        ld (ix+GVX),a
        ld a,(ix+GSVX+1)
        ld (ix+GVX+1),a
        ld (ix+GHOLD),0
        ld (ix+AACT),3
        xor a
        ld (ST3_E),a
        if V9K                  ; (jy5) the claws' own deaths: 400 points and an explosion each (below)
cl_burst:                       ; both claws of the group destroyed, those still there ($5100 for $24: F2, its explosion at
        ld iy,C0                ; (0, -12), $5136; sound $25; not drawn from this tick on: MAME j4n 2397 (his escape),
        call clb1               ; j4x 1501 (the tick after the vehicle's death)); A, BC, DE, HL, IY spent
        ld iy,C0+CL_LEN
clb1:
        push iy
        pop de
        push ix
        pop hl
        add hl,de
        push hl
        pop iy                  ; IY -> the claw
        bit 0,(iy+CON)
        ret z
        ld (iy+CON),0
        ld l,(ix+AY)            ; (its y: the arm's + 16)
        ld h,(ix+AY+1)
        ld de,16-12
        add hl,de
        ex de,hl
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        ld c,(iy+CDX)
        ld b,(iy+CDX+1)
        ld a,(ix+GXF)           ; (jy9) with the half pixels' carry (msx/v9k/v9boss4.asm m7_cdx)
        add a,(iy+CXF)
        adc hl,bc
        call ex_spawn
        ld a,025h
        call sfx
        ld de,0400h
        jp score_de
        else
        ld (ix+C0+CON),0
        ld (ix+C0+CL_LEN+CON),0
        ld de,0800h             ; (400 points, two claws)
        jp score_de
        endif
hold_tab:  db 10, 15, 22, 13, -12, -17, -25, -17, -12, -16, -24, -15, 9, 14, 21, 17

; --- the riders ($1D v2, obj_1d $A772 and thrower_act2 $A912): each block run as en_update runs a slot (as msx/van.asm
; vr_one); riding, their x follows the vehicle (g_move), no gravity (+$27 3); while their vehicle holds them (+$47 =
; +$45) a throw stops at frame 5 (thrower_act2's first test): its frame, phase and counter put back after the tick.
; Killed, a rider leaves the job's picture for the slot up high (its fall, as the van's: fo_handover's way)
b4_riders:
        ld iy,R_BLK
        ld c,0
        call br_two
        ld iy,R_BLK+2*SL_LEN
        ld c,1
br_two:
        ld b,2
br1:
        push bc
        push iy
        call br_one
        pop iy
        ld de,SL_LEN
        add iy,de
        pop bc
        djnz br1
        ret
br_one:                         ; IY -> a block, C = its group
        ld a,(iy+0)
        or a
        ret z
        ld hl,G0+GRH            ; (its vehicle's hold)
        ld a,c
        or a
        jr z,bro0
        ld hl,G1+GRH
bro0:
        ld a,(hl)
        ld (b4_rh),a
        ld a,(cur_slot)
        push af
        ld a,B4_RSLOT
        ld (cur_slot),a
        push iy
        pop hl
        push hl
        ld de,en_on
        call sl_copyb           ; (F7s1: SL_LEN LDIs, 16 T a byte against LDIR's 21)
        ld hl,en_flash
        ld a,(hl)
        or a
        jr z,bro1
        dec (hl)
bro1:
        xor a
        ld (en_close),a
        ld (en_hid),a
        ld a,(en_dead)
        ld (b4_dd),a
        call en_wait
        jp nz,bro_out
        ld a,(en_frame)         ; (thrower_act2: holding at frame 5, the throw's own state kept)
        ld (b4_sv),a
        ld a,(en_ph)
        ld (b4_sv+1),a
        ld a,(en_anim)
        ld (b4_sv+2),a
        ld a,(en_face)
        ld (b4_sv+3),a
        ld hl,en_step
        call fx_keep
        ld a,(en_close)
        ld hl,close_any
        or (hl)
        ld (hl),a
        ld a,(en_on)
        or a
        jr z,bro_out
        ld a,(en_dead)
        or a
        jr nz,bro_dead
        ld a,(b4_rh)
        or a
        jr z,bro_v
        ld a,(b4_sv)
        cp 5
        jr nz,bro_v
        ld a,(en_act)
        cp 2
        jr nz,bro_v
        ld a,5
        ld (en_frame),a
        ld a,(b4_sv+1)
        ld (en_ph),a
        ld a,(b4_sv+2)
        ld (en_anim),a
        ld a,(b4_sv+3)
        ld (en_face),a
bro_v:
        ld hl,0                 ; (no move of its own: riding)
        ld (en_vx),hl
        jr bro_out
bro_dead:                        ; killed: the slot up high takes it at once, its sprites this tick (as fo_handover)
        ld a,(b4_dd)
        or a
        jr z,bro_h
        ld hl,en_move
        call fx_keep
bro_h:
        if V9K == 0             ; (jy5: the V9990 edition draws every block: he falls and lies in his own, as the arcade's
        ld de,sl_blk+SL_LEN     ; rider keeps his object)
        ld a,(de)
        or a
        jr nz,bro_out
        ld hl,en_on
        call sl_copyb           ; (F7s1: SL_LEN LDIs, 16 T a byte against LDIR's 21)
        ld hl,en_prep
        call fx_keep
        xor a
        ld (en_on),a
        endif
bro_out:
        pop de
        ld hl,en_on
        call sl_copyb           ; (F7s1: SL_LEN LDIs, 16 T a byte against LDIR's 21)
        pop af
        ld (cur_slot),a
        ret

; --- its hits (obj_step3-5), alive only: his shots at the cab's window (-8, -76, 8, 20; mirrored for v2), his punch
; there, its touch (16, -16, 48, 16) and (24, -48, 40, 16) (his loss 4, knocked back 32: touch_loss, knock_dist $22)
b4_hits:
        ld hl,-8
        ld a,(b4_g)
        or a
        jr z,bhz0
        ld hl,8
bhz0:
        ld de,-76
        ld bc,8*256+20
        call g_box
bhz_shot:
        ld a,(cur_slot)         ; (weapon 2's once-through mark: slot 7's)
        push af
        ld a,7
        ld (cur_slot),a
        push ix                 ; (shot_hit leaves IX on his shots)
        call shot_hit
        pop ix
        pop bc
        push af
        ld a,b
        ld (cur_slot),a
        pop af
        jr z,bhz_punch
        cp 4
        jr z,bhz_w
        cp 12
        jr z,bhz_w
        ld a,01Dh
        call sfx
        ld a,1
bhz_w:
        call g_damage
        ld a,(ix+GON)
        cp 1
        ret nz
        if V9K
        jr bhz_shot             ; (jy9) every shot of the tick that meets it counts, as in obj_step3: two arrows, 19 to 17 (MAME's j4b, tick 2513);
        endif                   ; the second one went on and killed the rider behind it
bhz_punch:
        if V9K                  ; (jy2) the arm and the claws let his shots through: 83 of them crossed their boxes in
        else                    ; MAME's runs j4n and j4s, none ended there (39 on the cab, 21 out of the view, 23 lower)
        call b4_shield          ; (F7f2) the arm and the claws stop his shots ($4CC8 0)
        endif
        ld a,(r_f236)           ; his punch (obj_step4): $0B, a loss of 4, once a punch
        bit 1,a
        jr z,bhz_pno
        ld a,(r_state)
        cp 2
        jr nc,bhz_pno
        ld a,(r_aim)
        or a
        jr z,bhz_pno
        call fist_box
        ld hl,-8
        ld a,(b4_g)
        or a
        jr z,bhz1
        ld hl,8
bhz1:
        ld de,-76
        ld bc,8*256+20
        call g_box
        call box_hit
        jr z,bhz_touch
        ld a,(B4Q_PH)
        or a
        jr nz,bhz_touch
        inc a
        ld (B4Q_PH),a
        if V9K
        call pk_set             ; (jy5) its spark (obj_step4 $5570: punch_spark_at)
        endif
        ld a,00Bh
        call sfx
        ld a,4
        call g_damage
        ld a,(ix+GON)
        cp 1
        ret nz
        jr bhz_touch
bhz_pno:
        xor a
        ld (B4Q_PH),a
bhz_touch:                       ; its touch: not in his gun's draw, his states 3, 4 or 6; 24 ticks between touches
        ld a,(r_seq)
        and 3
        ret nz
        ld a,(r_state)
        cp 3
        ret z
        cp 4
        ret z
        cp 6
        ret z
        ld a,(ix+GCOOL)
        or a
        jr z,bhz_t1
        dec (ix+GCOOL)
        ret
bhz_t1:
        call robo_body
        ld hl,16
        ld de,-16
        ld bc,48*256+16
        call g_boxm
        call box_hit
        jr nz,bhz_t2
        call robo_body
        ld hl,24
        ld de,-48
        ld bc,40*256+16
        call g_boxm
        call box_hit
        jr nz,bhz_t2
        if V9K
        bit 1,(ix+GOFF)         ; (jy5: aa2off)
        else
        bit 0,(ix+GOFF)         ; (F7f2) its arm, its grabs off (+$27 3): its boxes touch him too ($CCD0's are its
        endif
        ret z                   ; hit boxes; touch_loss and knock_dist $23: 4, 32)
        bit 0,(ix+AON)
        ret z
        call arm_anc
        call robo_body
        ld hl,0
        ld de,-8
        ld bc,16*256+8
        call pt_box
        call box_hit
        jr nz,bhz_ta
        call robo_body
        ld hl,8
        call mir_hl
        ld de,-48
        ld bc,8*256+48
        call pt_box
        call box_hit
        ret z
bhz_ta:
        ld (ix+GCOOL),24
        ld a,4*DAMAGE_X
        call robo_loss
        ld hl,(b4_ax)
        ld (r_kfrom),hl
        ld a,32
        ld (r_knock),a
        ret
bhz_t2:
        if V9K                  ; (jy5) its own loss by a touch of its body, 1 ($4D24[$22]; the arm's and the claws' 0): MAME
        ld a,1                  ; j4n 2427, j4b 1981, j4s 3220, 20 to 19
        call g_damage
        endif
        ld (ix+GCOOL),24
        ld a,4*DAMAGE_X
        call robo_loss
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        ld (r_kfrom),hl
        ld a,32
        ld (r_knock),a
        ret
g_boxm:                         ; g_box with dx mirrored for v2
        ld a,(b4_g)
        or a
        jr z,g_box
        push de
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
        pop de
g_box:                          ; HL = dx, DE = dy, B = half w, C = half h: bx_b at the vehicle's x, y
        push bc
        ld c,(ix+GX)
        ld b,(ix+GX+1)
        add hl,bc
        ld (bx_b),hl
        ld hl,B4_Y
        add hl,de
        ld (bx_b+2),hl
        pop bc
        ld a,b
        ld (bx_b+4),a
        ld a,c
        ld (bx_b+5),a
        ret
b4_shield:                      ; (F7f2) his shots meeting the arm's boxes ($D144: (0, -8, 16, 8), (8, -48, 8, 48)) or a
        bit 0,(ix+AON)          ; claw's ($D162: (8, -16, 8, 16), $D16C: (-8, -16, 8, 16)), mirrored for v2, are
        ret z                   ; spent (weapons 0 and 1, sound $1D); weapons 2 and 3 go through (shot_hit's once)
        call arm_anc
        ld hl,0
        ld de,-8
        ld bc,16*256+8
        call sh_box
        ld hl,8
        call mir_hl
        ld de,-48
        ld bc,8*256+48
        call sh_box
        ld iy,C0
        ld hl,8
        call sh_claw
        ld iy,C0+CL_LEN
        ld hl,-8
sh_claw:                        ; IY -> a claw's offset in the group, HL = its box's dx: its box at (x + its dx, arm y + 16)
        push iy
        pop de
        push ix
        pop bc
        ex de,hl
        add hl,bc
        ex de,hl
        push de
        pop iy
        bit 0,(iy+CON)
        ret z
        call mir_hl
        push hl
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        ld e,(iy+CDX)
        ld d,(iy+CDX+1)
        if V9K                  ; (jy9) with the half pixels' carry, as the arcade's claws' own x (msx/v9k/v9boss4.asm m7_cdx)
        ld a,(ix+GXF)
        add a,(iy+CXF)
        adc hl,de
        else
        add hl,de
        endif
        ld (b4_ax),hl
        ld l,(ix+AY)
        ld h,(ix+AY+1)
        ld de,16
        add hl,de
        ld (b4_ay),hl
        pop hl
        ld de,-16
        ld bc,8*256+16
sh_box:                         ; HL, DE, B, C: a box at (b4_ax, b4_ay): a shot of his on it spent ($1D for 0 and 1)
        call pt_box
        ld a,(cur_slot)
        push af
        ld a,7
        ld (cur_slot),a
        push ix
        call shot_hit
        pop ix
        pop bc
        push af
        ld a,b
        ld (cur_slot),a
        pop af
        ret z
        cp 1
        ret nz
        ld a,01Dh
        jp sfx
arm_anc:                        ; (b4_ax, b4_ay) = the arm's x and y
        call arm_x
        ld (b4_ax),hl
        ld l,(ix+AY)
        ld h,(ix+AY+1)
        ld (b4_ay),hl
        ret
mir_hl:                         ; HL = -HL for v2
        ld a,(b4_g)
        or a
        ret z
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
        ret
pt_box:                          ; HL = dx, DE = dy, B, C = half w, h: bx_b at (b4_ax + dx, b4_ay + dy)
        push bc
        ld bc,(b4_ax)
        add hl,bc
        ld (bx_b),hl
        ld hl,(b4_ay)
        add hl,de
        ld (bx_b+2),hl
        pop bc
        ld a,b
        ld (bx_b+4),a
        ld a,c
        ld (bx_b+5),a
        ret
g_damage:                       ; A = the loss: its energy less it, its flash 2 ticks, the bar the stronger one's;
        ld c,a                  ; at 0: 2,000 points and its death
        ld a,(ix+GHP)
        or a
        ret z
        sub c
        jr nc,gd1
        xor a
gd1:
        ld (ix+GHP),a
        ld (ix+GFL),2
        ld a,(G0+GHP)           ; (boss_pair_bar $9BF6)
        ld c,a
        ld a,(G1+GHP)
        cp c
        jr nc,gd2
        ld a,c
gd2:
        ld (b_hp),a
        ld a,(ix+GHP)
        or a
        ret nz
        ld (ix+GON),2           ; (its death script $50BC: 32 pairs, the arm gone after the fourth; its first
        ld (ix+GDS),-5          ; pair's explosion in the kill's tick, as obj_step6's)
        call bl_step
        call v22_dead
        ld de,02000h
        jp score_de

v22_dead:                       ; ($B2F6) its riders killed, its claws destroyed, the turn the other's
        xor a
        if V9K == 0
        ld (ix+C0+CON),a
        ld (ix+C0+CL_LEN+CON),a
        endif
        ld (ix+GHOLD),a
        ld (ix+GVX),a
        ld (ix+GVX+1),a
        ld a,(b4_g)             ; ($FFB780 = ((variant - 1) ^ 1) + 1)
        xor 1
        inc a
        ld (B4Q_TURN),a
        if V9K                  ; (jy5) the claws' and the riders' own deaths come the tick after ($B2F6 only zeroes their
        ret                     ; energies: each dies in its next step; MAME j4x: the vehicle 1500, they 1501), from
vd_d1:                          ; bl_dying: 800 points and 300 a rider
        call cl_burst
        endif
        call rid_blk            ; the riders: killed (obj_damage), their deaths as a shot's
        ld b,2
vdd1:
        push bc
        ld a,(iy+0)
        or a
        jr z,vdd2
        ld a,(iy+en_dead-en_on)
        or a
        jr nz,vdd2
        push iy
        pop hl
        push hl
        ld de,en_on
        call sl_copyb           ; (F7s1: SL_LEN LDIs, 16 T a byte against LDIR's 21)
        ld a,(cur_slot)
        push af
        ld a,B4_RSLOT
        ld (cur_slot),a
        ld a,99
        ld hl,en_damage
        push ix
        call fx_keep
        pop ix
        pop af
        ld (cur_slot),a
        pop de
        ld hl,en_on
        call sl_copyb           ; (F7s1: SL_LEN LDIs, 16 T a byte against LDIR's 21)
vdd2:
        ld de,SL_LEN
        add iy,de
        pop bc
        djnz vdd1
        ret

bl_dying:                       ; its death script: the pairs' ticks ($50BC); after the fourth its arm goes
        if V9K
        ld a,(ix+GDT)           ; (jy5: the first pair, its 3 ticks whole: the tick after its death)
        sub 3
        or (ix+GDS)
        call z,vd_d1
        endif
        dec (ix+GDT)            ; (v22_drop_arm $B5D8); after the last it is gone
        ret nz
bl_step:                        ; (F7h2) the next pair (GDS: 5 x the pair, FAR10's B4DIE_AT row): its ticks and
        ld a,(ix+GDS)           ; its explosion ($F2: explosion_spawn at the vehicle's place + death_boom_offsets,
        add a,5                 ; sound $25), a sprite one as the boss phase's (msx/weapons.asm x_ex_spawn: two at
        ld (ix+GDS),a           ; most at once, the arcade's four or five)
        cp 20
        jr nz,bld1
        ld (ix+AON),0
bld1:
        cp 160
        jr c,bld2
        ld (ix+GON),3
        ret
bld2:
        ld e,a
        ld d,0
        ld hl,B4DIE_AT-2000h
        add hl,de
        ld a,(sh_8)
        push af
        ld a,FAR10_BANK
        call map8
        ld a,(hl)
        ld (ix+GDT),a
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)               ; BC = its x offset
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its y
        if V9K                  ; (jy5) the V9990 edition's explosions (EX4) stand at the arcade's own place, 8 lower than the
        ld hl,8                 ; script's (the 2/3 picture's)
        add hl,de
        ex de,hl
        endif
        pop af
        call map8
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        add hl,bc
        push ix
        call ex_spawn           ; (msx/weapons.asm x_ex_spawn, the boss phase's sprite one: msx/ram2.asm bm_reqc;
                                ; none free: none; its sound as the arcade's, which had room)
        pop ix
        ld a,025h
        jp sfx

        if V9K                  ; (jy5) the V9990 edition draws none of it on the V9938's pages: their job, its steps
b4_want:                        ; and the set-up (b4_load: jy2's B4Q_SET 4 skips it) left out, 4 KB of FAR11 for map 4's
x_b4_feed:                      ; rules
        ret
        else
; --- the picture wanted now, a group at a time: the one that differs from the page shown (the job draws it there)
b4_want:                        ; (also from the flip's step, feed_step's, which may run inside a group's tick: the
        ld a,(b4_g)             ; group being run kept)
        push af
        call bw0
        pop af
        ld (b4_g),a
        ret
bw0:
        ld a,(ex_job)
        or a
        ret nz
        ld a,(vf_on)
        or a
        ret z
        ld ix,G0
        ld hl,RJ
        ld a,0
        call wr_grp
        ld ix,G1
        ld hl,RJ+RG_LEN
        ld a,1
        call wr_grp
        ld a,(d_page)           ; nothing to do while the page shown has the picture
        call rd_rec
        ld de,RJ
        ld b,2*RG_LEN
        call cmp_n
        ret z
        call vf_hp              ; the groups the hidden page lacks (JG: bit 0 group 0, bit 1 group 1), and (F7f2)
        call rd_rec             ; those the two pages differ in: one job draws them all, so that the pages differ
        ld de,RJ                ; only inside its union, as the van's job has them (the other objects' copies onto
        ld b,RG_LEN             ; the hidden page outside it come from the page shown: msx/pvdp.asm x_vf_hcopy,
        call cmp_n              ; vf_sync. A group a job left the other group's older picture on the page shown
        ld c,0                  ; to be copied into the hidden one: the Expert's flashing arm strip, the
        jr z,bw1                ; HB-F1XDJ's tracks at the drive-in, build/archive/m2/f7/f7f2.md)
        inc c
bw1:
        ld b,RG_LEN
        call cmp_n
        jr z,bw2
        set 1,c
bw2:
        ld hl,RD0
        ld de,RD1
        ld b,RG_LEN
        call cmp_n
        jr z,bw3
        set 0,c
bw3:
        ld b,RG_LEN
        call cmp_n
        jr z,bw4
        set 1,c
bw4:
        ld a,c                  ; (never 0: the page shown differs from the picture wanted)
        ld (JM),a
jb_more:                        ; JM's groups: their job set (NZ; ex_job 1), or none left (Z). Wholly out of view
        ld a,(JM)               ; they take the job's record on both pages, undrawn. One job a cycle, then the
        or a                    ; flip (msx/boss4.asm bf3)
        ret z
        ld (JG),a
        xor a
        ld (JM),a
        call jo_union
        ld a,(JUH)
        or a
        jr nz,jm2
        xor a
        call bw_set
        ld a,1
        call bw_set
        xor a
        ret
jm2:
        call jo_list
        ld a,(JUX)              ; (the rectangle the other objects' copies onto the hidden page keep out of: its
        ld (vf_ux),a            ; columns, every line: the union may cross the ring's line 255)
        ld a,(JUW)
        ld (vf_uw),a
        xor a
        ld (vf_uy),a
        ld (B4Q_ST),a
        dec a
        ld (vf_uh),a
        ld a,1
        ld (vf_job),a
        ld (ex_job),a
        ret
bw_set:                         ; A = a page: the job's groups' records there the job's
        call rd_rec
        ex de,hl
        ld hl,RJ
        ld a,(JG)
        ld bc,RG_LEN
        rrca
        push af
        jr nc,bws1
        ldir
        ld bc,RG_LEN
        jr bws2
bws1:
        add hl,bc
        ex de,hl
        add hl,bc
        ex de,hl
bws2:
        pop af
        rrca
        ret nc
        ldir
        ret
cmp_n:                          ; Z when B bytes at DE and HL agree (DE, HL past them either way)
        ld a,(de)
        cp (hl)
        jr nz,cmn1
        inc de
        inc hl
        djnz cmp_n
        ret
cmn1:
        inc de
        inc hl
        djnz cmn1
        or 1
        ret
rd_rec:                         ; A = a page: HL -> its record
        ld hl,RD0
        or a
        ret z
        ld hl,RD1
        ret

wr_grp:                         ; IX -> a group, HL -> its record, A = its index: what it shows now
        ld (b4_g),a
        ld a,(ix+GON)
        or a
        jr z,wg_none
        cp 3
        jr z,wg_none
        ld a,(ix+GX)
        ld (hl),a
        inc hl
        ld a,(ix+GX+1)
        ld (hl),a
        inc hl
        ld a,(ix+GFL)           ; the tracks' frame, bit 7 its flash
        or a
        ld a,(ix+GTRK)
        jr z,wg1
        or 80h
wg1:
        ld (hl),a
        inc hl
        ld a,80h                ; the arm: its y less the vehicle's
        bit 0,(ix+AON)
        jr z,wg2
        ld a,(ix+AY)
        sub B4_Y&255
wg2:
        ld (hl),a
        inc hl
        ld a,80h
        bit 0,(ix+C0+CON)
        jr z,wg3
        ld a,(ix+C0+CDX)
wg3:
        ld (hl),a
        inc hl
        ld a,80h
        bit 0,(ix+C0+CL_LEN+CON)
        jr z,wg4
        ld a,(ix+C0+CL_LEN+CDX)
wg4:
        ld (hl),a
        inc hl
        push hl
        call rid_blk
        pop hl
        call wg_rider
        ld de,SL_LEN
        add iy,de
wg_rider:                       ; IY -> a rider's block: its pose (0: none, or dying: its fall is a sprite slot's)
        ld a,(iy+0)
        or a
        jr z,wgr0
        ld a,(iy+en_dead-en_on)
        or a
        ld a,0
        jr nz,wgr0
        ld a,(iy+en_frame-en_on)
        sub 4
        cp 5
        ld a,0
        jr nc,wgr0
        ld a,(iy+en_frame-en_on)
        sub 3
        bit 0,(iy+en_face-en_on)
        jr z,wgr0
        add a,5
wgr0:
        ld (hl),a
        inc hl
        ret
wg_none:
        ld b,RG_LEN
wgn1:
        ld (hl),0
        inc hl
        djnz wgn1
        ret

; --- the job's union: its group's box on page 0, on page 1 and in the job's picture; [JUX, JUX + JUW) even, in the
; view, and its lines [JUY, B4_Y + 1)
jo_union:
        ld hl,0                 ; (none so far: the top line 0. F7f2: left = right is also the whole width,
        ld (jb_u),hl            ;  x 0 to 256, when one job draws both groups; JUW 0 is 256 then)
        ld (jb_u+2),hl
        ld a,(JG)
        rrca
        jr nc,jou1
        xor a
        call ju_grp
jou1:
        ld a,(JG)
        and 2
        jr z,jou2
        ld a,1
        call ju_grp
jou2:
        ld hl,(jb_u+2)          ; (none: JUH 0)
        ld a,h
        or l
        jr nz,ju1
        ld (JUW),a
        ld (JUH),a
        ret
ju1:
        ld bc,(jb_u)            ; B = left, C = right (0: 256)
        ld a,b
        and 0FEh
        ld (JUX),a
        ld l,a
        ld a,c
        or a
        jr z,ju2
        inc a
        and 0FEh
ju2:
        sub l
        ld (JUW),a
        ld hl,(jb_u+2)          ; (the top line, a world y)
        ld (JUY),hl
        ex de,hl
        ld hl,B4_Y+1
        or a
        sbc hl,de
        ld a,l
        ld (JUH),a
        ret
ju_grp:                         ; A = a group: its boxes on both pages and in the job's picture into the union
        ld (jb_g),a
        ld hl,RD0
        call jb_of
        call ju_add
        ld hl,RD1
        call jb_of
        call ju_add
        ld hl,RJ
        call jb_of
ju_add:                         ; jb_u := its union with B, C (columns) and DE (the top line)
        ld a,b
        cp c
        ret z
        ld hl,(jb_u+2)
        ld a,h
        or l
        ld hl,(jb_u)
        jr nz,jua1
        ld (jb_u),bc
        ld (jb_u+2),de
        ret
jua1:
        ld a,b                  ; left = min
        cp h
        jr nc,jua2
        ld h,b
jua2:
        ld a,c                  ; right = max (0: 256)
        dec a
        ld b,a
        ld a,l
        dec a
        cp b
        jr nc,jua3
        ld l,c
jua3:
        ld (jb_u),hl
        ld hl,(jb_u+2)          ; top = min
        or a
        sbc hl,de
        ret c
        ld (jb_u+2),de
        ret

ju_nxh:                         ; A = NX's high byte for the union's width (F7f2: JUW 0 is the whole width, 256)
        ld a,(JUW)
        or a
        ld a,0
        ret nz
        inc a
        ret
jb_of:                          ; HL -> a page's record: its group jb_g's box: B = left page x, C = right (0: 256),
        ld a,(jb_g)             ; clipped to the view (B = C: none); DE = its top line (world y)
        or a
        jr z,jbo1
        ld de,RG_LEN
        add hl,de
jbo1:
        push hl
        pop iy
        ld a,(iy+RX)
        or (iy+RX+1)
        jp z,jb_none
        ld a,(jb_g)             ; the parts' columns from the vehicle's x (B its left, C past its right: signed
        or a                    ; bytes): its body and arm, each claw's (v1: the arm's -60 .. the body's +64; v2:
        ld bc,(-60&255)*256+65  ; -63 .. +61)
        jr z,jbo2
        ld bc,(-63&255)*256+62
jbo2:
        ld a,(iy+RAY)
        cp 80h
        jr nz,jbo2a
        ld a,(jb_g)             ; (no arm: the body's own)
        or a
        ld bc,(-47&255)*256+65
        jr z,jbo2a
        ld bc,(-63&255)*256+49
jbo2a:
        ld a,(iy+RC0)
        call jb_claw
        ld a,(iy+RC1)
        call jb_claw
        ld l,(iy+RX)            ; the page x of x + B and x + C
        ld h,(iy+RX+1)
        push hl
        ld a,b
        call jb_sx
        ex (sp),hl
        ld a,c
        call jb_sx
        ex de,hl                ; DE = the right (past)
        pop hl                  ; HL = the left
        call clip_x
        ret z
        ld a,(iy+RAY)           ; the top: the body's (y - 141) or the arm's (y + ay - 95)
        ld de,B4_Y-141
        cp 80h
        ret z
        ld l,a
        rla
        sbc a,a
        ld h,a
        push de
        ld de,B4_Y-95
        add hl,de
        pop de
        push hl
        or a
        sbc hl,de
        pop hl
        ret nc
        ex de,hl
        ret
jb_sx:                          ; HL = x + A (signed) - B4_PX
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        ld de,-B4_PX
        add hl,de
        ret
jb_claw:                        ; A = a claw's x less the vehicle's (80h none): B, C widened to x - 15 .. x + 17
        cp 80h                  ; (signed byte compares: each biased by 80h)
        ret z
        ld e,a
        sub 15
        xor 80h
        ld d,a
        ld a,b
        xor 80h
        cp d
        jr c,jc1
        ld a,d
        xor 80h
        ld b,a
jc1:
        ld a,e
        add a,17
        xor 80h
        ld d,a
        ld a,c
        xor 80h
        cp d
        ret nc
        ld a,d
        xor 80h
        ld c,a
        ret
clip_x:                         ; HL = left, DE = right (past), page x: B = left, C = right (0: 256) clipped to
        ld a,h                  ; [0, 256); Z (B = C) when none
        or a
        jr z,cx2
        jp p,jb_none
        ld hl,0
cx2:
        ld a,d
        or a
        jr z,cx3
        jp m,jb_none
        ld de,256
cx3:
        ld a,e
        sub l
        jr z,jb_none
        ld b,l
        ld c,e
        ld a,d
        or a
        jr z,cx4
        ld c,0
cx4:
        or 1
        ret
jb_none:
        ld bc,0
        xor a
        ret

; --- the job's pieces, bottom to top: the other group's (as the hidden page has it) where its box meets the union,
; then the job's group's (the job's picture): its body, tracks, arm, claws, riders
jo_list:
        xor a
        ld (JN),a
        ld (JK),a
        ld ix,JL
        xor a
        call jl_one
        ld a,1
jl_one:                         ; A = a group: its pieces from the job's picture (drawn) or the hidden page's record
        ld (jl_g),a
        ld c,1
        or a
        jr z,jlo1
        ld c,2
jlo1:
        ld a,(JG)
        and c
        ld hl,RJ
        jr nz,jlo2
        call vf_hp
        call rd_rec
jlo2:
        ld a,(jl_g)
        or a
        jr z,jl_grp
        ld de,RG_LEN
        add hl,de
jl_grp:                         ; HL -> a group's record, jl_g its index: its pieces
        push hl
        pop iy
        ld l,(iy+RX)
        ld h,(iy+RX+1)
        ld a,h
        or l
        ret z
        ld (jl_x),hl
        ld a,(iy+RTRK)          ; (TIMP, or TNOT then TOR while it flashes)
        and 80h
        ld (jl_fl),a
        ld hl,B4_Y
        ld (jl_y),hl
        ld a,(jl_g)
        or a
        ld a,B4P_BODY_0
        jr z,jg1
        ld a,B4P_BODY_1
jg1:
        ld b,B4N_BODY_0
        call jl_rows
        ld a,(iy+RTRK)
        and 3
        dec a
        ld c,a
        ld a,(jl_g)
        or a
        ld a,B4P_TRK1_0
        jr z,jg2
        ld a,B4P_TRK1_1
jg2:
        add a,c
        ld b,1
        call jl_rows
        ld a,(iy+RAY)           ; the arm, at x -+ 48, y + ay
        cp 80h
        jr z,jg5
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,B4_Y
        add hl,de
        ld (jl_y),hl
        ld hl,(jl_x)
        push hl
        ld de,-48
        ld a,(jl_g)
        or a
        ld a,B4P_ARM_0
        jr z,jg3
        ld de,48
        ld a,B4P_ARM_1
jg3:
        add hl,de
        ld (jl_x),hl
        ld b,B4N_ARM_0
        call jl_rows
        pop hl
        ld (jl_x),hl
        ld hl,(jl_y)            ; the claws at the arm's y + 16
        ld de,16
        add hl,de
        ld (jl_y),hl
        ld a,(iy+RC0)
        ld c,0
        call jl_claw
        ld a,(iy+RC1)
        ld c,1
        call jl_claw
jg5:
        xor a                   ; the riders (never flashing): (x, y - 40), (x +- 40, y - 48)
        ld (jl_fl),a
        ld a,(iy+RR0)
        ld de,-40
        ld bc,0
        call jl_rider
        ld a,(iy+RR1)
        ld de,-48
        ld bc,40
        ld a,(jl_g)
        or a
        ld a,(iy+RR1)
        jr z,jl_rider
        ld bc,-40
jl_rider:                       ; A = a pose (0 none), BC = its x less the vehicle's, DE = its y less B4_Y
        or a
        ret z
        dec a
        ld l,a                  ; (pose - 1: frame - 4, + 5 facing left)
        ld hl,B4_Y
        add hl,de
        ld (jl_y),hl
        ld hl,(jl_x)
        push hl
        add hl,bc
        ld (jl_x),hl
        ld b,a
        cp 5
        ld a,B4P_R4_0
        jr c,jr1
        ld a,B4P_R4_1-5
jr1:
        add a,b
        ld b,1
        call jl_rows
        pop hl
        ld (jl_x),hl
        ret
jl_claw:                        ; A = a claw's x less the vehicle's (80h none), C = its variant - 1
        cp 80h
        ret z
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(jl_x)
        push hl
        add hl,de
        ld (jl_x),hl
        ld a,(jl_g)
        or a
        ld a,B4P_CLAW1_0
        jr z,jcl1
        ld a,B4P_CLAW1_1
jcl1:
        add a,c                 ; (B4P_CLAW2_n = B4P_CLAW1_n + 1)
        ld b,1
        call jl_rows
        pop hl
        ld (jl_x),hl
        ret
jl_rows:                        ; A = a first row, B = rows: each an entry at (jl_x, jl_y) (two while it flashes)
        push bc
        push af
        ld c,a
        ld a,(jl_fl)
        or a
        jr z,jrw1
        ld a,09Ch
        call jl_put
jrw1:
        ld a,(jl_fl)
        or a
        ld a,098h
        jr z,jrw2
        ld a,09Ah
jrw2:
        call jl_put
        pop af
        pop bc
        inc a
        djnz jl_rows
        ret
jl_put:                         ; C = a row, A = the op: an entry (none past JL_N)
        ld b,a
        ld a,(JN)
        cp JL_N
        ret nc
        inc a
        ld (JN),a
        ld (ix+0),c
        ld hl,(jl_x)
        ld (ix+1),l
        ld (ix+2),h
        ld hl,(jl_y)
        ld (ix+3),l
        ld (ix+4),h
        ld (ix+5),b
        ld de,JL_LEN
        add ix,de
        ret

; --- its job's steps (bb_call from msx/ed209.asm x_ed_feed, A = ex_job; the VDP idle): 1 the union's background
; (the sky's part, then the band's), 2 the pieces, a part a call, 3 the other objects, the flip. 20 on: the set-up.
; The pump's rule (msx/van.asm x_vb_feed): IX kept; step 3 and the set-up's steps from feed_step only.
x_b4_feed:
        cp 3
        jr c,xbf1
        ld hl,2
        add hl,sp
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,pmp_fed
        or a
        sbc hl,de
        ret z                   ; (from the pump: not now)
xbf1:
        push ix
        push iy
        call xbf0
        pop iy
        pop ix
        ret
xbf0:
        cp 20
        jp nc,b4_sjob
        dec a
        jr z,bf1
        dec a
        jp z,bf2
        jp bf3
bf1:                            ; the union's background on the hidden page, once the last flip is shown: the sky
        ld a,(vf_win)           ; (HMMV 0) above world y 512, page 2's band (HMMM) from it
        or a
        ret nz
        ld a,(B4Q_ST)
        or a
        jr nz,bf1b
        ld hl,(JUY)
        ld de,B4_SKY
        or a
        sbc hl,de
        jr nc,bf1b              ; (none of the sky)
        ld a,1
        ld (B4Q_ST),a
        ld a,(JUX)              ; HMMV: x, line y - 256, its width, 512 - y lines, colour 0
        ld (cmd_p+4),a
        ld a,(JUY)
        ld (cmd_p+6),a
        call vf_hp
        ld (cmd_p+7),a
        xor a
        sub l                   ; (L = y - 512's low byte: 512 - y)
        ld (cmd_p+10),a
        ld a,(JUW)
        ld (cmd_p+8),a
        xor a
        ld (cmd_p+5),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        call ju_nxh
        ld (cmd_p+9),a
        ld a,0C0h
        ld (cmd_p+14),a
        jp b4_go
bf1b:
        xor a
        ld (B4Q_ST),a
        ld a,2
        ld (ex_job),a
        ld hl,(JUY)             ; the band's part: from max(y, 512) to 607
        ld de,B4_SKY
        or a
        sbc hl,de
        add hl,de
        jr nc,bf1c
        ex de,hl
bf1c:
        ld (cmd_p+2),hl         ; SY: page 2's line = the world y
        ld a,l
        ld (cmd_p+6),a          ; DY: y - 512
        ld a,(B4_Y+1)&255
        sub l
        ld (cmd_p+10),a
        ld a,(JUX)
        ld (cmd_p),a
        ld (cmd_p+4),a
        call vf_hp
        ld (cmd_p+7),a
        ld a,(JUW)
        ld (cmd_p+8),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        call ju_nxh
        ld (cmd_p+9),a
        ld a,0D0h
        ld (cmd_p+14),a
        jp b4_go

bf2:                            ; a piece: LMMM from its place onto the hidden page, cut to the union; across world
        ld a,(B4Q_ST)           ; y 512 its second part on the next call
        or a
        jp nz,bf2_second
bf2a:
        ld a,(JK)
        ld hl,JN
        cp (hl)
        jr nz,bf2b
        ld a,3                  ; (none left: the last step next, from feed_step)
        ld (ex_job),a
        ret
bf2b:
        inc a
        ld (JK),a
        dec a
        ld e,a                  ; IX -> its entry (6 bytes)
        ld d,0
        ld l,e
        ld h,d
        add hl,hl
        add hl,de
        add hl,hl
        ld de,JL
        add hl,de
        push hl
        pop ix
        ld a,(ix+0)             ; b4_tab's row: 9 bytes (ofs, x, line, w, h, dx, dy up), FAR10's at 8000h
        call tab_row
        ld hl,b4_row+2
        ld a,(hl)
        ld (pc_sx),a
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (pc_sy),de
        ld a,(hl)
        ld (pc_w),a
        inc hl
        ld a,(hl)
        ld (pc_h),a
        inc hl
        ld e,(hl)               ; its page x: x - B4_PX + dx
        ld a,e
        rla
        sbc a,a
        ld d,a
        inc hl
        ld c,(hl)               ; (dy up)
        push bc
        ld l,(ix+1)
        ld h,(ix+2)
        add hl,de
        ld de,-B4_PX
        add hl,de
        ld (pc_x),hl
        pop bc
        ld l,(ix+3)             ; its top: y - dy up
        ld h,(ix+4)
        ld b,0
        or a
        sbc hl,bc
        ld (pc_y),hl
        ld a,(JUX)              ; cut to the union's columns: x0 = max(x, ux), x1 = min(x + w, ux + uw)
        ld e,a
        ld d,0
        ld hl,(pc_x)
        or a
        sbc hl,de               ; (signed: a piece may start left of the page)
        ld b,0                  ; (B = its columns cut at the left)
        bit 7,h
        jr z,bcl1
        inc h                   ; (more than 255 left of it: none)
        jp nz,bf2a
        ld a,l
        neg                     ; (F7f2) 256 left of it: none too (L 0: B was 0, the piece drawn whole at the
        jp z,bf2a               ;  union's left, the Expert's stray band at the drive-in: build/archive/m2/f7/f7f2.md)
        ld b,a
        ld hl,0
bcl1:
        ld a,(JUW)              ; (HL = its first column in the union; JUW 0: 256)
        ld c,a
        ld a,h
        or a
        jp nz,bf2a
        or c
        jr z,bcl1w
        ld a,l
        cp c
        jp nc,bf2a
bcl1w:
        ld a,(pc_w)
        sub b
        jp c,bf2a
        jp z,bf2a
        ld d,a                  ; D = its width left
        ld a,c
        sub l                   ; (the union's columns from it; 0: 256)
        jr z,bcl2
        cp d
        jr nc,bcl2
        ld d,a
bcl2:
        ld a,d
        ld (cmd_p+8),a          ; NX
        ld a,(JUX)
        add a,l
        ld (cmd_p+4),a          ; DX
        ld a,(pc_sx)
        add a,b
        ld (cmd_p),a            ; SX
        ld hl,(pc_y)            ; its lines cut to the union's: y0 = max(y, uy), y1 = min(y + h, 608)
        ld de,(JUY)
        or a
        sbc hl,de
        add hl,de
        ld b,0
        jr nc,bcl3
        ex de,hl
        push hl
        ld de,(pc_y)
        or a
        sbc hl,de
        ld b,l                  ; (B = its lines cut at the top)
        pop hl
bcl3:
        ld a,(pc_h)
        sub b
        jp c,bf2a
        jp z,bf2a
        ld c,a                  ; C = its lines from y0 on
        push hl                 ; (y0)
        ld de,B4_Y+1
        ex de,hl
        or a
        sbc hl,de               ; HL = 608 - y0
        ld a,h
        or a
        jr nz,bcl4
        ld a,l
        cp c
        jr nc,bcl4
        ld c,a
bcl4:
        pop hl
        ld a,c
        or a
        jp z,bf2a
        ld (JYA),hl             ; its first line (world y) and lines; SY = its line + B
        ld (pc_n),a
        ld e,b
        ld d,0
        push hl
        ld hl,(pc_sy)
        add hl,de
        ld (JSY),hl
        pop hl
        ld a,(ix+5)
        ld (cmd_p+14),a
pc_part:                        ; JYA, JSY, pc_n: the part above world y 512 now (y - 256), or the whole below it
        ld hl,(JYA)             ; (y - 512); a second part next call
        ld de,B4_SKY
        or a
        sbc hl,de
        jr nc,ppa_low
        ld a,l                  ; (HL = y - 512 < 0: 512 - y lines above it)
        neg
        ld c,a
        ld a,(pc_n)
        cp c
        jr c,ppa1
        jr z,ppa1
        sub c                   ; (across it: this part c lines, the rest next)
        ld (pc_n),a
        ld a,c
        push af
        ld a,1
        ld (B4Q_ST),a
        ld hl,(JYA)
        ld de,0
        ld e,c
        add hl,de
        ld (JYA),hl
        ld hl,(JSY)
        push hl
        add hl,de
        ld (JSY),hl
        pop hl
        ld (cmd_p+2),hl
        ld hl,(JYA)
        or a
        sbc hl,de
        ld a,l                  ; (its page line: y - 256)
        ld (cmd_p+6),a
        pop af
        call ppa_set
        ld hl,cmd_p             ; (the command kept for its second part: other objects' jobs use cmd_p meanwhile)
        ld de,b4_cp
        ld bc,15
        ldir
        jp b4_go
ppa1:
        ld a,(JYA)
        ld (cmd_p+6),a
        ld hl,(JSY)
        ld (cmd_p+2),hl
        ld a,(pc_n)
        jr ppa_go
ppa_low:
        ld a,l
        ld (cmd_p+6),a
        ld hl,(JSY)
        ld (cmd_p+2),hl
        ld a,(pc_n)
ppa_go:
        call ppa_set
        jp b4_go
ppa_set:
        ld (cmd_p+10),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        call vf_hp
        ld (cmd_p+7),a
        ret
bf2_second:                     ; (a piece's part below world y 512: its command back from b4_cp)
        xor a
        ld (B4Q_ST),a
        ld hl,b4_cp
        ld de,cmd_p
        ld bc,15
        ldir
        jp pc_part

; (b6v's step 3, msx/van.asm vf3) from feed_step: the rectangles left out of the hidden page copied from the page shown,
; outside the union; the grenades over it there; item D's projectiles (msx/pvdp.asm x_pv_fix: the union as a write,
; page to itself, in its two parts about the ring's line 255); the flip
bf3:
        ld a,(pv_due)
        and 010h
        ret nz
        ld a,(fo_busy)
        or a
        ret nz
        ld a,1
        ld (vf_own),a
        call vf_sync
        call vf_gren
        xor a
        ld (vf_own),a
        call vdp_wait
        ld hl,(JUY)             ; the part above world y 512
        ld de,B4_SKY
        or a
        sbc hl,de
        jr nc,bf3b
        ld a,l
        neg
        ld c,a                  ; (its lines)
        ld a,(JUY)
        call bf3_fix
bf3b:
        ld hl,(JUY)             ; the part from 512
        ld de,B4_SKY
        or a
        sbc hl,de
        add hl,de
        jr nc,bf3c
        ex de,hl
bf3c:
        ld a,(B4_Y+1)&255
        sub l
        ld c,a
        ld a,l
        call bf3_fix
        call vf_hp              ; the hidden page's record of the group drawn; the next group's job, else the flip
        push af
        call bw_set
        xor a
        ld (vf_dn),a
        call jb_more
        pop bc
        ret nz
        ld a,b
        ld b,a
        rrca
        rrca
        rrca
        ld c,a
        di
        ld a,(cur_a)
        and 0DFh
        or c
        ld (cur_a),a
        ld a,(nx_a)
        and 0DFh
        or c
        ld (nx_a),a
        ld a,b
        ld (d_page),a
        ld a,1
        ld (vf_win),a
        ei
        xor a
        ld (vf_dn),a
        ld (ex_job),a
        ld (vf_job),a
        jp b4_want
bf3_fix:                        ; A = a page line, C = lines: item D's boxes there repaired (x_pv_fix: last_cmd an HMMM of
        ld b,a                  ; the union's columns there, the hidden page onto itself, never issued)
        ld a,(pv_due)
        rla
        ret nc
        ld a,(JUX)
        ld (last_cmd),a
        ld (last_cmd+4),a
        ld a,b
        ld (last_cmd+2),a
        ld (last_cmd+6),a
        call vf_hp
        ld (last_cmd+3),a
        ld (last_cmd+7),a
        ld a,(JUW)
        ld (last_cmd+8),a
        ld a,c
        ld (last_cmd+10),a
        call ju_nxh
        ld (last_cmd+9),a
        xor a
        ld (last_cmd+1),a
        ld (last_cmd+5),a
        ld (last_cmd+11),a
        ld (last_cmd+12),a
        ld (last_cmd+13),a
        ld a,0D0h
        ld (last_cmd+14),a
        ld hl,(last_cmd+6)
        ld (pv_dy0),hl
        ld hl,pv_due
        set 5,(hl)
        ld a,(sh_8)
        push af
        ld hl,pv_fix4
        call f4_keep
        pop af
        call map8
        ld hl,pv_due
        res 5,(hl)
        jp vdp_wait

; the union's lines as view lines (world y - 418): vs_v0 its first, vs_v1 past its last
vs_rng:
        ld hl,(JUY)
        ld de,-B4_TOP
        add hl,de
        ld a,l
        ld (vs_v0),a
        ld a,(JUH)
        add a,l
        ld (vs_v1),a
        ret
vf_sync:                        ; each rectangle of VF_DL, less the union: HMMM the page shown -> the hidden page
        ld a,(vf_dn)
        or a
        ret z
        cp VF_DN+1
        jr c,vs0
        ld a,VF_DN
vs0:
        ld b,a
        call vs_rng
        ld hl,VF_DL
vs1:
        push bc
        ld b,(hl)               ; B, C = x0, x1; D, E = y0, y1 (page lines, inclusive) -> view lines
        inc hl
        ld c,(hl)
        inc hl
        ld a,(hl)
        sub B4_R23
        ld d,a
        inc hl
        ld a,(hl)
        sub B4_R23
        ld e,a
        inc hl
        push hl
        ld a,d                  ; (F7f2) view lines 200-255 are the ring's lines out of the view: a rectangle
        cp 200                  ; across the view's top keeps its lines in it (it was dropped whole: a grenade's
        jr c,vs1a               ; old picture left at the top of the hidden page, the FS-A1GT's x 112-123, rows
        ld a,e                  ; 0-6), one wholly out of it none
        cp 200
        jr nc,vs2
        ld d,0
        jr vs1b
vs1a:
        ld a,e
        cp 200
        jr c,vs1b
        ld e,199
vs1b:
        ld a,e
        cp d
        jr nc,vs1c
        push bc                 ; (D past E: VF_DL's last entry grown over page lines that wrap at the view's
        push de                 ;  first: its view lines D to 199, then 0 to E; it was dropped whole, a grenade's
        ld e,199                ;  rows below the floor lost at a flip, the FS-A1GT's x 75-86, rows 190-193)
        call vs_rect
        pop de
        pop bc
        ld d,0
vs1c:
        call vs_rect
vs2:
        pop hl
        pop bc
        djnz vs1
        ret
vs_rect:                        ; B, C, D, E (view lines): its parts above, below, left and right of the union
        ld a,(vs_v0)
        ld h,a
        ld a,d
        cp h
        jr nc,vsr1
        push de
        ld a,h
        dec a
        cp e
        jr nc,vsr0
        ld e,a
vsr0:
        call vs_part
        pop de
vsr1:
        ld a,(vs_v1)
        ld l,a
        ld a,e
        cp l
        jr c,vsr2
        push de
        ld a,d
        cp l
        jr nc,vsr1a
        ld d,l
vsr1a:
        call vs_part
        pop de
vsr2:
        ld a,d
        cp h
        jr nc,vsr3
        ld d,h
vsr3:
        ld a,l
        dec a
        cp e
        jr nc,vsr4
        ld e,a
vsr4:
        ld a,e
        cp d
        ret c
        ld a,(JUX)
        ld h,a
        ld a,b
        cp h
        jr nc,vsr5
        push bc
        ld a,h
        dec a
        cp c
        jr nc,vsr4a
        ld c,a
vsr4a:
        call vs_part
        pop bc
vsr5:
        ld a,(JUW)
        or a
        ret z                   ; (the whole width: nothing right of it)
        add a,h
        ret c
        ld h,a
        ld a,c
        cp h
        ret c
        ld a,b
        cp h
        jr nc,vs_part
        ld b,h
vs_part:                        ; B, C, D, E (view lines): HMMM the page shown -> the hidden page; BC, DE, HL kept
        ld a,c
        cp b
        ret c
        ld a,e
        cp d
        ret c
        push bc
        push de
        push hl
        ld a,b
        ld (cmd_p),a
        ld (cmd_p+4),a
        ld a,d
        add a,B4_R23
        ld (cmd_p+2),a
        ld (cmd_p+6),a
        ld a,(d_page)
        ld (cmd_p+3),a
        xor 1
        ld (cmd_p+7),a
        ld a,c
        sub b
        inc a
        ld (cmd_p+8),a
        ld a,e
        sub d
        inc a
        ld (cmd_p+10),a
        ld a,0D0h
        call vg_go
        pop hl
        pop de
        pop bc
        ret

vf_gren:                        ; the grenades over the union on the hidden page: both caches' parts first, then
        call vs_rng             ; slot 0's picture, slot 1's over it (msx/van.asm vf_gren)
        xor a
        call vg_rect
        ld a,1
        call vg_rect
        xor a
        call vg_cache
        ld a,1
        call vg_cache
        xor a
        call vg_pics
        ld a,1
vg_pics:
        push af
        ld bc,00091h
        call vg_pic
        pop af
        ld bc,01098h
        jp vg_pic
vg_six:
        ld iy,gn_s
        ld ix,VG
        or a
        ret z
        ld iy,gn_s+GS_LEN
        ld ix,VG+VG_LEN
        ret
vg_rect:                        ; A = a slot: VG its drawn box's part of the union (+0 0: none); lines as page lines
        call vg_six
        ld (ix+0),0
        ld a,(iy+2)
        and (iy+1)
        inc a
        ret z
        ld l,(iy+1)
        ld h,(iy+2)
        ld de,(d_base)
        or a
        sbc hl,de               ; HL = its page x, signed: (F7f2) a box across the page's left or right edge has
        ld a,(JUX)              ; its part on the page (gn_copy draws it so; left out, its cache kept the page's
        ld c,a                  ; old background: the V9958's sky at x 8-13 over v2)
        ld a,h
        or a
        jr z,vgrx
        inc a
        ret nz                  ; (right of the page, or far left: none)
        ld a,c                  ; (left of the page: x0 = ux)
        jr vgr1
vgrx:
        ld a,l
        cp c
        jr nc,vgr1
        ld a,c
vgr1:
        ld d,a                  ; D = x0
        ld a,(JUW)
        add a,c
        dec a
        ld e,a                  ; E = the union's last column
        ld bc,GN_BW-1
        add hl,bc               ; HL = its last column
        ld a,h
        inc a
        ret z                   ; (wholly left of the page)
        dec a
        ld a,e
        jr nz,vgr2              ; (past the page's right edge: x1 = E)
        ld a,l
        cp e
        jr c,vgr2
        ld a,e
vgr2:
        sub d
        ret c
        inc a
        ld (ix+4),a
        ld a,d
        ld (ix+1),a
        sub l                   ; (x0 - x: L is x + GN_BW - 1)
        add a,GN_BW-1
        ld (ix+3),a
        ld a,(iy+3)             ; its lines (view lines here: the grenades never cross the ring's line 255);
        sub B4_R23              ; (F7f2) its top above the view's (200-255): its part in the view
        ld b,a
        add a,GN_BH-1
        ld l,a                  ; L = its last line
        ld a,(vs_v0)
        ld c,a
        ld a,b
        cp 200
        jr c,vgr3n
        ld a,l
        cp b
        ret nc                  ; (wholly above the view)
        ld a,c
        jr vgr3
vgr3n:
        cp c
        jr nc,vgr3
        ld a,c
vgr3:
        ld d,a
        ld a,(vs_v1)
        dec a
        ld e,a
        ld a,l
        cp e
        jr c,vgr4
        ld a,e
vgr4:
        sub d
        ret c
        inc a
        ld (ix+6),a
        ld a,d
        sub b
        ld (ix+5),a
        ld a,d
        add a,B4_R23
        ld (ix+2),a
        ld (ix+0),1
        ret
vg_cache:
        call vg_six
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+1)
        ld (cmd_p),a
        ld a,(ix+2)
        ld (cmd_p+2),a
        call vf_hp
        ld (cmd_p+3),a
        push iy
        pop hl
        ld de,gn_s
        or a
        sbc hl,de
        ld a,GN_CX
        jr z,vgc1
        ld a,GN_CX+GN_BW
vgc1:
        add a,(ix+3)
        ld (cmd_p+4),a
        ld e,(ix+5)
        ld d,0
        ld hl,GN_Y
        add hl,de
        ld (cmd_p+6),hl
        ld a,(ix+4)
        ld (cmd_p+8),a
        ld a,(ix+6)
        ld (cmd_p+10),a
        ld a,0D0h
vg_go:                          ; A = the command, cmd_p's SX, SY, DX, DY and NX, NY's low bytes set
        ld (cmd_p+14),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        call vdp_wait
        ld hl,cmd_p
        jp vdp_cmd_go
vg_pic:
        push bc
        call vg_six
        pop bc
        ld a,(ix+0)
        or a
        ret z
        ld a,(iy+5)
        ld e,a
        ld a,(ix+3)
        sub e
        ld d,0
        jr nc,vgp1
        neg
        ld d,a
        xor a
vgp1:
        ld l,a
        ld a,(ix+4)
        sub d
        ret z
        ret c
        ld h,a
        ld a,16
        sub l
        ret z
        ret c
        cp h
        jr c,vgp2
        ld a,h
vgp2:
        ld (cmd_p+8),a
        ld a,(iy+4)
        and 3
        rrca
        rrca
        rrca
        add a,b
        add a,l
        ld (cmd_p),a
        ld a,(ix+1)
        add a,d
        ld (cmd_p+4),a
        ld a,(ix+2)
        ld (cmd_p+6),a
        call vf_hp
        ld (cmd_p+7),a
        ld e,(ix+5)
        ld d,0
        ld hl,GN_Y
        add hl,de
        ld (cmd_p+2),hl
        ld a,(ix+6)
        ld (cmd_p+10),a
        ld a,c
        jp vg_go

tab_row:                        ; A = a piece: its row of b4_tab (FAR10's, msx/equ.inc B4TAB_AT) into b4_row; 8000h kept
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ld de,B4TAB_AT-2000h
        add hl,de
        ld a,(sh_8)
        push af
        ld a,FAR10_BANK
        call map8
        ld de,b4_row
        ld bc,9
        ldir
        pop af
        jp map8
b4_go:                          ; cmd_p issued as the boss's own (msx/vdp.asm pv_chk records none)
        ld a,1
        ld (vf_own),a
        ld hl,cmd_p
        call vdp_cmd_go
        xor a
        ld (vf_own),a
        ret
b4_fp:                          ; A = the set-up's free page: the V9958's 1 (the ring's half not shown), the V9938's
        ld a,(is9958)           ; not shown
        or a
        ld a,1
        ret nz
vf_hp:                          ; A = the hidden page (on either VDP once vf_on)
        ld a,(d_page)
        xor 1
        ret

; --- the set-up (msx/van.asm's): the band's cells into FP's lines 0-95 (b4_tile, a job step a call), started when
; the play field's work is over; then, no street actor holding its home nor a drum in flight (the movers waiting
; dropped, vq_mover), the band into page 2 (b4_home); the pieces' lines (b4_line, 32 a tick); then the page shown
; copied onto the other one in its two parts (lines 162-255, then 0-105) and the two pages on
b4_load:
        ld a,(B4Q_SET)
        or a
        jr z,bq_bg
        cp 2
        jr z,bq_lines
        ld a,(ex_job)
        or a
        ret nz
        ld a,(B4Q_SET)
        cp 3
        ld a,22
        jr z,bql1
        ld a,(BKR)              ; (1: the street actor's home free, msx/bike_ram.inc bk_res, and no drum in flight)
        ld hl,DF_ANY
        or (hl)
        jr z,bqew1
        ld a,(DF_ANY)           ; (F7f2) a street actor out of the view gives up its home: the arcade's boss comes
        or a                    ; whatever lives (a hostage taker past the view's edge held it for good: a softlock).
        ret nz                  ; Its slot emptied as an enemy leaving the camera's range (msx/enemies.asm em_gone);
        ld a,(sl_blk)           ; the mover frees its home at its next tick (msx/bikevdp.asm bkt_free)
        or a
        ret z
        ld hl,(sl_blk+2)        ; (its x; the view's world x: cam_x + 256 to cam_x + 511)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,256
        sbc hl,de
        jr c,bqeev
        ld a,h
        or a
        ret z
bqeev:
        xor a
        ld (sl_blk),a
        ret
bqew1:
        ld a,vqm10-FAR_AT       ; (msx/van.asm's vq_mover, FAR10's: msx/ramx.asm f10c)
        call f10c
        ret c
        ld a,21
        jr bql1
bq_bg:
        ld a,(ex_job)
        or a
        ret nz
        ld a,(cj_row)
        cp CJ_END
        ret c
        ld a,(rj_on)
        or a
        ret nz
        ld a,(cr_jk)
        or a
        ret nz
        ld a,(cam_rem)
        or a
        ret nz
        ld a,(is9958)
        or a
        jr nz,bql0
        ld a,(b_state)
        dec a
        cp 2
        ret c
bql0:
        ld a,20
bql1:
        ld (ex_job),a
        ret
bq_lines:                       ; (the pieces' lines, 32 a tick: FAR10's msx/b4load10.asm through f10c)
        ld a,b4ld10-FAR_AT
        jp f10c

b4_sjob:                        ; A = ex_job, 20 on: the set-up's steps
        cp 21
        jp c,b4_tile
        jp z,b4_home
        cp 23
        jr z,b4_pg2
b4_pages:                       ; (22) the page shown onto the other one: its lines 162-255, then (23) 0-105
        ld a,(is9958)
        or a
        jr z,bp1
        xor a
        ld (d_page),a
        ld hl,(cam_x)
        ld (d_base),hl
bp1:
        xor a
        ld (b_state),a
        ld a,B4_R23
        ld b,256-B4_R23
        ld c,23
        jr bp_go
b4_pg2:
        xor a
        ld b,200-(256-B4_R23)
        ld c,0
bp_go:                          ; A = the first line, B = lines, C = the next step (0: the last; the pages on)
        ld (cmd_p+2),a
        ld (cmd_p+6),a
        ld a,b
        ld (cmd_p+10),a
        ld a,c
        ld (ex_job),a
        xor a
        ld (cmd_p),a
        ld (cmd_p+1),a
        ld (cmd_p+4),a
        ld (cmd_p+5),a
        ld (cmd_p+8),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        inc a
        ld (cmd_p+9),a          ; (NX 256)
        ld a,(d_page)
        ld (cmd_p+3),a
        xor 1
        ld (cmd_p+7),a
        ld a,0D0h
        ld (cmd_p+14),a
        ld a,c
        or a
        jp nz,b4_go
        ld (vf_job),a
        ld (vf_dn),a
        ld hl,RD0               ; (no picture on either page)
        ld b,32
bp2:
        ld (hl),a
        inc hl
        djnz bp2
        inc a
        ld (vf_on),a            ; (from this command on, every copy onto both pages)
        ld a,4
        ld (B4Q_SET),a
        jp b4_go
b4_home:                        ; (21) HMMM FP's band (lines 0-95) -> page 2's lines 512-607; the pieces' lines next
        call b4_fp
        ld (cmd_p+3),a
        xor a
        ld (cmd_p),a
        ld (cmd_p+1),a
        ld (cmd_p+2),a
        ld (cmd_p+4),a
        ld (cmd_p+5),a
        ld (cmd_p+8),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld (cmd_p+6),a
        ld (ex_job),a
        ld (B4Q_PC),a
        ld (B4Q_PL),a
        inc a
        ld (cmd_p+9),a          ; (NX 256)
        inc a
        ld (cmd_p+7),a          ; (page 2: line 512)
        ld (B4Q_SET),a
        ld a,B4_Y+1-B4_SKY
        ld (cmd_p+10),a
        ld a,0D0h
        ld (cmd_p+14),a
        jp b4_go
b4_tile:                        ; (20) the band's next cell into FP from the tile cache (tc_get loads it when no
        ld a,(B4Q_R)            ; slot holds it: the VDP is idle here)
        cp B4_BR1+1
        jr c,bt1
        xor a                   ; (all copied: its home next)
        ld (ex_job),a
        inc a
        ld (B4Q_SET),a
        ret
bt1:
        ld a,(B4Q_C)
        add a,a
        ld c,a
        ld b,0
        ld a,(B4Q_R)
        call map_word
        ld a,d
        and 1
        ld d,a
        call tc_get
        ld e,a
        and 15
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p),a            ; SX = 16 (slot mod 16)
        ld a,e
        and 0F0h
        ld (cmd_p+2),a          ; SY = 512 + 16 (slot / 16)
        ld a,2
        ld (cmd_p+3),a
        ld a,(B4Q_C)            ; DX = 16 (c - B4_BC0)
        sub B4_BC0
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p+4),a
        ld a,(B4Q_R)            ; DY = 16 (r - B4_BR0)
        sub B4_BR0
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p+6),a
        call b4_fp
        ld (cmd_p+7),a
        ld a,16
        ld (cmd_p+8),a
        ld (cmd_p+10),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld a,0D0h
        ld (cmd_p+14),a
        ld hl,B4Q_C
        inc (hl)
        ld a,(hl)
        cp B4_BC0+16
        jr c,bt2
        ld (hl),B4_BC0
        ld hl,B4Q_R
        inc (hl)
bt2:
        ld hl,cmd_p
        jp vdp_cmd_go

        endif

; the job's scratch (the tile cache's RAM: B4+242 on, tc_slot+306)
b4_g:      equ B4+242           ; the group being run (0 v1, 1 v2)
b4_rh:     equ B4+243           ; a rider's vehicle's hold
b4_dd:     equ B4+244           ; its en_dead before the tick
b4_sv:     equ B4+245           ; 4: its frame, phase, counter, facing before the tick
jl_g:      equ B4+249
jl_fl:     equ B4+250
jl_x:      equ B4+251
jl_y:      equ B4+253
jb_u:      equ B4+255           ; 4: the union so far
jb_g:      equ B4+261           ; jb_of's group
vs_v0:     equ B4+259
vs_v1:     equ B4+260
b4_row:    equ B4+262           ; 9: a row of b4_tab
b4_cp:     equ B4+271           ; 15: a split piece's command (its second part)
b4_ax:     equ B4+286           ; words: an arm's or a claw's anchor (the shield, the arm's touch)
b4_ay:     equ B4+288
pc_sx:     equ JL+JL_N*JL_LEN   ; a piece's source x, line (word), width, lines, page x (word), top (word), lines
pc_sy:     equ pc_sx+1
pc_w:      equ pc_sx+3
pc_h:      equ pc_sx+4
pc_x:      equ pc_sx+5
pc_y:      equ pc_sx+7
pc_n:      equ pc_sx+9
        if b4_ay+2 > tc_slot+512
        error "msx/boss4.asm: the job's scratch past tc_slot's 512 bytes"
        endif
