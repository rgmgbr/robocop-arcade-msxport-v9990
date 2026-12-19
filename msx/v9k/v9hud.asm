; msx/v9k/v9hud.asm (K3v, 2026-12-01; included by msx/v9k/v9boot.asm: the far bank FAR30, run at A000h): the HUD's
; part of each picture, moved out of the renderer's RAM (msx/v9k/v9r.asm, K3e-K3i) to make room there. msx/v9k/v9r.asm
; v9_pic calls v9h_hud through fx_far (FAR_AT+15) with page 0 on the renderer's RAM (msx/v9k/v9ram.inc); the two
; renderer routines it uses are reached through the renderer's jump table.

put_raw:   equ V9R_AT+15        ; msx/v9k/v9r.asm put_raw (the jump table)
mul16:     equ V9R_AT+18        ; msx/v9k/v9r.asm mul16
                                ; (m2a) cell_vram: below (moved from msx/v9k/v9r.asm; wadr through page 0's table)

v9h_hud:                        ; (K3v) hud_build, then hud_sprites (v9_pic's order before)
        call hud_build
        jp hud_sprites

; --- the HUD (layout A): the text rows from the logic's values, the changed blocks into their slots
hud_build:
        ld hl,hsig_t            ; (K3i) the HUD's inputs (all that hud_build reads): as at the last build, with its table part
        ld de,HSIG              ; kept (hud_ok), nothing to build (hud_same: hud_sprites copies that part, as when no block
        ld b,HSIG_N             ; changed: K3h built the rows and compared every block's glyphs every picture)
        ld c,0
hsg1:   push bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(bc)
        ex de,hl
        cp (hl)
        ld (hl),a
        inc hl
        ex de,hl
        pop bc
        jr z,hsg2
        ld c,1
hsg2:   djnz hsg1
        ld a,(hud_ok)
        or a
        jr z,hsg3
        ld a,c
        or a
        jr nz,hsg3
        inc a
        ld (hud_same),a
        ret
hsg3:   xor a
        ld (hud_same),a
        ld hl,HUDG
        ld de,HUDG+1
        ld bc,6*32-1
        ld (hl),0
        ldir
        ld a,GL_TOP_0081        ; row 2: HI
        ld (HUDG+12),a
        if V9_TESTID            ; (K3d) a test ROM's number over 1UP (row 2, columns 1-2: the first block's blank half)
        ld a,GL_TOP_0030+V9_TESTID/10
        ld (HUDG+1),a
        ld a,GL_TOP_0030+V9_TESTID-V9_TESTID/10*10
        ld (HUDG+2),a
        call hud_pw             ; (PW1) the OPL4 start-up's code beside it (columns 3-5), when something happened
        endif
        ld a,GL_TOP_LIFE        ; row 3: (K3w) his lives where the arcade's 1UP is, as the MSX2 edition shows them (msx/hud.asm
        ld (HUDG+32+1),a        ; hr_score, the user's choice 2026-11-11): his helmet, then the lives beyond this one (2 at
        ld a,(lives)            ; the start, 0 on the last; 9 at most)
        or a
        jr z,hb_lv
        dec a
        cp 10
        jr c,hb_lv
        ld a,9
hb_lv:  add a,GL_TOP_0030
        ld (HUDG+32+2),a
        ld hl,score             ; the score: its digits from the first not zero (two at least), the last at column 10
        ld de,HUDG+32+3
        call digits8
        ld a,(score)            ; HI: 50000, or the score past it
        or a
        jr nz,hb_hs
        ld a,(score+1)
        cp 5
        jr nc,hb_hs
        ld hl,hi_def
        jr hb_hi
hb_hs:  ld hl,score
hb_hi:  ld de,HUDG+13
        call digits8
        ld hl,HUDG+64+15        ; row 4: TIME, the weapon's group
        ld (hl),GL_TOP_6100
        inc hl
        ld (hl),GL_TOP_6101
        inc hl
        ld (hl),GL_TOP_6102
        ld a,(wp_cur)           ; (K3h) the weapon's group from the logic, as the arcade's hud_weapon ($1A398): its icon
        ld hl,wpi0              ; ($1B2A6's lists: columns 26-27 of rows 4-5), ':' (column 28), then its rounds' two BCD
        or a                    ; digits ($1B30E: 20AC + 2 x the digit, its lower half + 1) or "Full" ($FFB248 bit 7)
        jr z,hb_wi
        ld hl,wpi1
        dec a
        jr z,hb_wi
        ld hl,wpi_n             ; (weapons 2 and 3, $306C-$306F and $2074-$207B: their glyphs come with the maps that give
hb_wi:  ld de,HUDG+64+26        ; them; blank meanwhile)
        ldi
        ldi
        ld de,HUDG+96+26
        ldi
        ldi
        ld a,GL_TOP_20AA
        ld (HUDG+64+28),a
        ld a,GL_TOP_20AB
        ld (HUDG+96+28),a
hb_r0:                          ; (jytime) from here to hb_r1 as many bytes as the code before it, and its time to a cycle of the
                                ; R800 (tools/v9k/jytime/hbtime.tcl): a cycle or two more a picture and map 2's crowd, whose gate
                                ; decides once a picture, plays another course (tools/v9k/jy5/r12run.tcl)
        ld a,(wp_ammo)
        ld hl,GL_TOP_20C2+256*GL_TOP_20C0       ; ("Full": 20C2/20C3, 20C0/20C1; L its left column, H its right one)
        bit 7,a
        jr nz,hb_wf
        ld c,a
        rrca
        rrca
        rrca
        and 1Eh
        add a,GL_TOP_20AC
        ld l,a
        ld a,c
        and 0Fh
        add a,a
        add a,GL_TOP_20AC
        ld h,a
        jr hb_w1                ; (time)
hb_w1:  ld (HUDG+64+29),hl
        inc l
        inc h
        ld (HUDG+96+29),hl
        ld de,(t_min)           ; (jytime) E the minutes, D the seconds (BCD). Under 0:30 TIME's label and digits are red, as
        ld a,d                  ; the arcade's (hud_time $2292: palette 6, and 2 while the BCD word is under $30): their pen,
        sub 30h                 ; which no other glyph of the top group has, gets the other colour in the runs that every blank
        ld a,e                  ; writes (both have the same R; G and B in one write, so no blank reads a half of it). Every
        sbc a,0                 ; map's blank runs hold the pen at one place: V9_TCOL (tools/v9k/mkv9game.py, checked by map 2's
        jr c,hb_tr              ; and map 4's tools)
        ld hl,V9_TYEL
        jr hb_t1
hb_wf:  nop                     ; ("Full", out of the way; time)
        nop
        jr hb_w1
        ds 4, 0                 ; (the bytes to hb_r1)
hb_tr:  ld hl,V9_TRED
        nop                     ; (time)
        nop
hb_t1:  ld (SWRAM+V9_TCOL),hl
        ld a,e
        add a,GL_TOP_6030
        ld l,a
        ld h,GL_TOP_603A
        ld (HUDG+96+14),hl
        ld a,d
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,GL_TOP_6030
        ld l,a
        ld a,d
        and 0Fh
        add a,GL_TOP_6030
        ld h,a
        ld (HUDG+96+16),hl
        ld hl,GL_BOT_5084+256*GL_BOT_5085       ; row 29: POWER and its bar (r_emax / 8 cells, 8 a cell)
        ld (HUDG+128+9),hl
        ld hl,GL_BOT_5086+256*GL_BOT_5087
        ld (HUDG+128+11),hl
hb_r1:
        ld a,(r_emax)
        rrca
        rrca
        rrca
        and 01Fh
        jr nz,hb1
        inc a
hb1:    cp 11
        jr c,hb2
        ld a,10
hb2:    ld b,a
        ld a,(r_energy)         ; (K3f) the arcade's codes: $64 full (red under 8 points, palette 2: I)
        ld c,GL_BOT_4064
        cp 8
        jr nc,hb3
        ld c,GL_BOT_2064
hb3:
        ld hl,HUDG+128+13
        call bar
        ld a,(b_on)             ; row 30: ENEMY and its bar in a boss fight
        or a
        ret z
        ld hl,enemy_t
        ld de,HUDG+160+8
        ld bc,5
        ldir
        ld a,(b_step)           ; (K3m) hud_enemy $343A: 8 cells of $2064, the first while the boss has energy, each next
        ld e,a                  ; one while what is left is a cell's worth (b_step: $FFB578, its energy at the start / 8,
        ld a,(b_hp)             ; 1 at least); the others blank (K3f drew 5 cells of 8 points each, as POWER's)
        or a
        ret z
        ld hl,HUDG+160+13
        ld (hl),GL_BOT_2064
        sub e
        jr nc,hbe1
        xor a
hbe1:   ld d,a
        ld b,7
hbe2:   inc hl
        ld a,d
        cp e
        ret c
        sub e
        ld d,a
        ld (hl),GL_BOT_2064
        djnz hbe2
        ret
bar:                            ; A = the value, B = the cells, C = the full cell's glyph, HL = the row (K3f: the arcade's
        ld e,a                  ; hud_power $1FF2: a point a pixel, the full cells, a partial one C + 8 - the points,
bar1:   ld a,e                  ; the empty ones C + 8: the glyph of $8F, K3m)
        sub 8
        jr c,bar2
        ld e,a
        ld a,c
        ld (hl),a
        jr bar3
bar2:   ld a,c
        add a,8
        sub e
        ld (hl),a
        ld e,0
bar3:   inc hl
        djnz bar1
        ret

digits8:                        ; HL = 4 BCD bytes (the highest first), DE = the row's place of the first digit:
        ld b,8                  ; the digits from the first not zero, the last two always (glyphs GL_TOP_0030 + d)
        ld c,0                  ; (C: a digit shown)
dg1:    ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        call dg_one
        ld a,(hl)
        call dg_one
        inc hl
        ld a,b
        or a
        jr nz,dg1
        ret
dg_one: and 0Fh
        jr nz,dg2
        bit 0,c
        jr nz,dg2
        ld a,b
        cp 3
        jr nc,dg3
        xor a
dg2:    ld c,1
        add a,GL_TOP_0030
        ld (de),a
dg3:    inc de
        dec b
        ret

        if V9_TESTID
hud_pw:                         ; (PW1) the OPL4 start-up's black box (msx/ram.inc pw_bk, pw_boot, pw_sec) as three digits at
        ld a,(pw_bk)            ; row 2, columns 3-5, after the test ROM's number (blank in the arcade's HUD), shown only
        bit 6,a                 ; when something happened. 9SS: the chip seen working SS seconds after the boot (99: 99
        jr nz,pwh_al             ; or more). Else KAD: K the boot's first failure (0 none, 1 C4h FFh, 2 BUSY and LD stuck,
        ld c,a                  ; 3 a wrong ID, 4 the proof; 4 more when the boot ended without its proof passed), A its
        and 7                   ; attempts (9: 9 or more), D 1 if the OPL4 was found only at a later snd_init, plus 2 if a
        bit 3,c                 ; load's signature read back wrong. A clean boot (K 0, A 1, D 0): nothing
        jr z,pwh1
        add a,4
pwh1:    ld b,a
        ld a,(pw_boot)
        cp 10
        jr c,pwh2
        ld a,9
pwh2:    ld d,a
        ld a,c
        rlca
        rlca
        rlca
        rlca
        and 3
        ld e,a
        or b
        jr nz,pwh_pt
        ld a,d
        cp 2
        ret c
        jr pwh_pt
pwh_al:  ld b,9
        ld a,(pw_sec)
        cp 99
        jr c,pwh3
        ld a,99
pwh3:    ld d,-1
pwh4:    inc d
        sub 10
        jr nc,pwh4
        add a,10
        ld e,a
pwh_pt:  ld hl,HUDG+3
        ld a,b
        add a,GL_TOP_0030
        ld (hl),a
        inc hl
        ld a,d
        add a,GL_TOP_0030
        ld (hl),a
        inc hl
        ld a,e
        add a,GL_TOP_0030
        ld (hl),a
        ret
        endif

hi_def: db 0,5,0,0
hsig_t: equ v9hsig             ; (K3u) the HUD's inputs: in the fixed code (msx/game.asm), this code's room
HSIG_N: equ V9HSIG_N
        if (GL_BOT_408F-GL_BOT_4064-8) | (GL_BOT_208F-GL_BOT_2064-8) | (GL_BOT_406B-GL_BOT_4064-7) | (GL_BOT_206B-GL_BOT_2064-7)
        error "msx/v9k/v9r.asm: the bars' glyphs are not $64-$6B then $8F in order (bar: C + 8 - the points)"
        endif
        if HSIG+HSIG_N > g_eds         ; (K4g: VARS9+252 on, the crowd gate's marks)
        error "msx/v9k/v9r.asm: HSIG passes VARS9"
        endif
wpi0:   db GL_TOP_10C6,GL_TOP_10C4,GL_TOP_10C7,GL_TOP_10C5 ; (K3h) the icons: rows 4 then 5 ($1B2A6's lists)
wpi1:   db GL_TOP_7072,GL_TOP_7070,GL_TOP_7073,GL_TOP_7071
wpi_n:  db 0,0,0,0
        ds 4, 0                 ; (jytime: "Full"'s glyphs were here; nothing after them moves)
        if (hb_r1-hb_r0-109) | (GL_TOP_20C3-GL_TOP_20C2-1) | (GL_TOP_20C1-GL_TOP_20C0-1)
        error "msx/v9k/v9hud.asm: hb_r0 to hb_r1 is not 109 bytes, or the glyphs of Full are not in pairs"
        endif
        if GL_TOP_20BF-GL_TOP_20AC-19
        error "msx/v9k/v9r.asm: the weapon group's digits (GL_TOP_20AC-20BF) are not in order"
        endif
enemy_t: db GL_BOT_2045,GL_BOT_204E,GL_BOT_2045,GL_BOT_204D,GL_BOT_2059

hud_sprites:                    ; (K3e) two passes. Each block's 4 glyphs: changed, its cells (one a bank) written into
        ld a,(hud_same)         ; (K3i) the inputs unchanged: the last build's part
        or a
        jr nz,hs_same
        xor a                   ; its other pair of slots (hud_cells) and hud_chg set. Then the sprites: while no block
        ld (hud_chg),a          ; changed, the last build's table part and line counts copied (HSAT, HLINE: the HUD's
hs1:    ld (blk_k),a            ; sprites are the table's first); else built again and kept
        cp V9_NBLK
        jr nc,hs_two
        call hs_blk
        ld a,(hl)               ; the text row (0-5), the column, x, y
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a
        inc hl
        add a,(hl)
        ld e,a
        ld d,0
        ld hl,HUDG
        add hl,de
        ld a,(hl)
        ld (GLY4),a
        inc hl
        ld a,(hl)
        ld (GLY4+1),a
        ld de,31
        add hl,de
        ld a,(hl)
        ld (GLY4+2),a
        inc hl
        ld a,(hl)
        ld (GLY4+3),a
        ld a,(blk_k)            ; the same as its cells hold: no upload
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,HUDL
        add hl,de
        ld de,GLY4
        ld b,4
        ld c,0
hs4:    ld a,(de)
        cp (hl)
        jr z,hs5
        ld c,1
        ld (hl),a
hs5:    inc hl
        inc de
        djnz hs4
        ld a,c
        or a
        jr z,hs6
        ld (hud_chg),a
        call hud_cells
hs6:    ld a,(blk_k)
        inc a
        jr hs1
hs_two: ld a,(hud_chg)
        or a
        jr nz,hs_build
        ld a,(hud_ok)
        or a
        jr z,hs_build
hs_same:
        ld a,(hud_n)            ; the last build's part of the table
        ld (nsat),a
        ld hl,HSAT
        ld de,SATBUF
        call hs_copy
        ld hl,HLINE
        ld de,LINECNT
        ld bc,212
        ldir
        ret
hs_build:
        ld hl,LINECNT           ; (K3i) the lines' counts from 0 (moved here from v9_pic: the other path's copy of HLINE
        ld de,LINECNT+1         ; covers lines 0-211, and nothing writes lines 212-255)
        ld bc,255
        ld (hl),0
        ldir
        xor a
hs2:    ld (blk_k),a
        cp V9_NBLK
        jr nc,hs_keep
        call hs_blk
        inc hl
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)               ; (x, y)
        ld a,(blk_k)
        ld e,a
        ld d,0
        ld hl,HUDM
        add hl,de
        ld a,(hl)
        bit 0,a
        push af
        ld a,0
        call nz,hud_put
        pop af
        bit 1,a
        ld a,1
        call nz,hud_put
        ld a,(blk_k)
        inc a
        jr hs2
hs_keep:
        ld a,(nsat)
        ld (hud_n),a
        ld hl,SATBUF
        ld de,HSAT
        call hs_copy
        ld hl,LINECNT
        ld de,HLINE
        ld bc,212
        ldir
        ld a,1
        ld (hud_ok),a
        ret
hs_copy:                        ; A entries (4 bytes each) from HL to DE
        or a
        ret z
        add a,a
        add a,a
        ld c,a
        ld b,0
        ldir
        ret
hs_blk: ld a,HEAD               ; HL = block blk_k's entry + 1 (the head's bank mapped)
        call map8
        ld a,(blk_k)
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld de,08000h+V9_BLOCKS+1
        add hl,de
        ret

hud_put:                        ; A = the bank (0, 1): block blk_k's cell of that bank, its shown pair, at C, B
        push bc
        ld (pbank),a
        ld e,a
        ld a,(blk_k)
        ld l,a
        ld h,0
        ld a,(nsat)
        cp 125
        jr nc,hp_x
        push de
        ld de,HUDP
        add hl,de
        pop de
        ld a,(hl)
        add a,a
        add a,e
        ld e,a
        ld a,(blk_k)
        add a,a
        add a,a
        add a,e
        add a,V9_HUD_SLOT0
        ld e,b
        ld d,0
        ld b,0
        call put_raw
hp_x:   pop bc
        ret

hud_cells:                      ; blk_k's glyphs (GLY4): its phase flipped, its two cells (bank 0, bank 1) built and
        ld a,(blk_k)            ; written into the new pair
        ld e,a
        ld d,0
        ld hl,HUDP
        add hl,de
        ld a,(hl)
        xor 1
        ld (hl),a
        ld a,HEAD
        call map8
        xor a
        ld (hmask),a
        ld c,0                  ; C = the bank part
hc0:    ld b,0                  ; B = the place
hc1:    push bc
        ld hl,GLY4
        ld e,b
        ld d,0
        add hl,de
        ld a,(hl)
        ld de,zero32
        or a
        jr z,hc3
        dec a
        ld l,a
        ld h,0
        push bc
        ld de,65
        call mul16
        pop bc
        ld de,08000h+V9_GLYPH
        add hl,de
        ld a,c
        inc a
        and (hl)
        ld de,zero32
        jr z,hc3
        ld a,c
        inc a
        push hl
        ld hl,hmask
        or (hl)
        ld (hl),a
        pop hl
        inc hl
        ld a,c
        or a
        jr z,hc2
        ld de,32
        add hl,de
hc2:    ex de,hl
hc3:    ld hl,CELLBUF
        call hc_place
        pop bc
        inc b
        ld a,b
        cp 4
        jr c,hc1
        push bc
        ld a,(blk_k)
        ld e,a
        ld d,0
        ld hl,HUDP
        add hl,de
        ld a,(hl)
        add a,a
        add a,c
        ld e,a
        ld a,(blk_k)
        add a,a
        add a,a
        add a,e
        add a,V9_HUD_SLOT0
        call cell_vram
        pop bc
        inc c
        ld a,c
        cp 2
        jr c,hc0
        ld a,(blk_k)
        ld e,a
        ld d,0
        ld hl,HUDM
        add hl,de
        ld a,(hmask)
        ld (hl),a
        ret

hc_place:                       ; DE = 32 bytes (8 lines of 4) into CELLBUF at place B (0 TL, 1 TR, 2 BL, 3 BR)
        ld a,b
        and 1
        add a,a
        add a,a
        ld c,a                  ; 4 bytes right for TR, BR
        ld a,b
        and 2
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a                 ; 64 bytes down for BL, BR
        add a,c
        ld c,a
        ld b,0
        add hl,bc
        ld b,8
hp1:    push bc
        ld bc,4
        ex de,hl
        ldir
        ex de,hl
        ld bc,4
        add hl,bc
        pop bc
        djnz hp1
        ret
zero32: equ v9zero             ; (K3u) 32 zero bytes (a blank HUD quarter): in the fixed code (msx/game.asm)

v9b_rclr:                       ; (K3v, from msx/v9k/v9r.asm v9_round, room there; msx/v9k/v9boot.asm v9b_isr, interrupts
                                ; off, page 0 on the renderer's RAM) the round's renderer state: the cache empty, the rings
                                ; unknown, the HUD built again, the counters from 0
        xor a                   ; (K3k) no punch's spark at a round's start (player_vars zeroes $FFB26D; and the
        ld (pk_f),a             ; power-on RAM)
        ld (pk_vis),a
        ld hl,KEYMAP            ; rings filled at the camera, the display and the interrupts on
        ld de,KEYMAP+1
        ld bc,V9_NKEY+4
        ld (hl),0
        ldir
        ld hl,SLOTKEY
        ld de,SLOTKEY+1
        ld bc,512-1
        ld (hl),0FFh
        ldir
        ld hl,SLOTPIC
        ld de,SLOTPIC+1
        ld bc,255
        ld (hl),0FEh
        ldir
        ld hl,RING_F
        ld de,RING_F+1
        ld bc,127
        ld (hl),0FFh
        ldir
        ld hl,HUDL
        ld de,HUDL+1
        ld bc,4*V9_NBLK-1
        ld (hl),0FFh
        ldir
        xor a                   ; (K3e) the HUD's table part built again
        ld (hud_ok),a
        ld (hurt9),a            ; (T14) no hit flash in the round's first picture (hurt9 held the power-on RAM's byte)
        ld (lt_nx),a            ; (K3v) no traffic light's block (the power-on RAM's bytes)
        ld (lt_on),a
        ld (lt_ph),a
        ld hl,HUDP
        ld de,HUDP+1
        ld bc,V9_NBLK
        ld (hl),0
        ldir
        ld hl,VARS9
        ld de,VARS9+1
        ld bc,12
        ld (hl),0
        ldir
        xor a
        ld (hand),a
        ld (v9_ticks),a
        ld (v9_ticks+1),a
        ret


; --- (m2a) moved from msx/v9k/v9r.asm (page 0): its only caller is here (hud_cells)
cell_vram:
        ld e,a
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld d,a
        ld e,c
        ld hl,CELLBUF
        ld b,16
cv1:    push bc
        ld a,3
        call r0_wadr
        ld bc,8*256+V9_VRAM
        otir
        ld a,e
        add a,128
        ld e,a
        jr nc,cv2
        inc d
cv2:    pop bc
        djnz cv1
        ret
