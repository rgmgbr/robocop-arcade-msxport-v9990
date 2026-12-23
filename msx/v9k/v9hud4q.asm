; msx/v9k/v9hud4q.asm (jy4, 2026-12-18; included by msx/v9k/v9shut4.asm, FAR37): a changed HUD on map 4, the quick way. The HUD's
; tables are the ones of msx/v9k/v9hud.asm (HUDG the rows, HUDL the characters in each block's shown cells, HUDM their parts,
; HUDP the pairs, HSAT and HLINE its part of the sprite table and that part's lines' counts) and hold what hud_build, hud_sprites
; and FAR34's m2_hud would leave there, so that whatever else reads them sees no difference; only the way is shorter. That way
; scanned the 20 blocks and built the table again from the cartridge, which the R800 reads slowly: 8.5 ms for any change, 5 to
; 6 ms more for each changed block (up to 84 ms in a picture, when ENEMY's bar comes). Here the loops are in page 0 (M4_HCM on:
; msx/v9k/v9r4.asm), a block with no part 1 has one cell built, not two, and the table keeps its entries: the changed blocks'
; slots change in place.
; (om4c, 2026-12-23) Built twice: with V9R7 0 for rounds 4 and 5 (FAR37), with V9R7 1 for round 7 (FAR49, msx/v9k/v9mach7.asm). There HI's digits
; stand in three blocks, a column to the left of the shared head's (V7_HIB, h4q_ro: tools/v9k/om2/mkv9p7.py), so that the 100,000s need no block of
; their own: eight sprites on the screen's first lines, not nine, and one trooper more under them. FAR34's second digit block has the 1,000,000s alone
; there. The shared code (FAR30's, FAR34's) knows the head's blocks only, so this way does all of round 7's HUD, the first picture's too; FAR34's is
; left for STAGE CLEAR, where each block's characters, compared as always, bring the head's blocks back.
; m4_hok 1: HSAT, HLINE and hud_n hold FAR34's two digit blocks' entries too (the score's 100,000s and 10,000s, HI's 1,000,000s and
; 100,000s: m2_hud puts them after the HUD's in every picture). 0 after any picture of FAR34's way, or with the table built again.
r4_hudq:                        ; (page 0's m4_hfx: hud_ok 1, the HUD's plain picture) an input has changed, or m4_hok is 0. NC: HSAT,
        ld hl,(score)           ; HLINE, hud_n are this picture's. CY: FAR34's way (the score's two highest bytes have changed:
        ld de,(M2H_S)           ; its digit blocks' partners are built again)
        or a
        sbc hl,de
        if V9R7
        jr z,h4q70              ; (the partners built again here)
        add hl,de
        ld (M2H_S),hl
        ld a,0FFh
        ld (HUDL+4*X34_M2H_PA),a
        ld (HUDL+4*X34_M2H_PB),a
        inc a                   ; (0: the table built again: a digit block's first digit may have come)
        ld (m4_hok),a
h4q70:  ld a,(hud_ok)
        or a
        jr nz,h4q71
        ld (m4_hok),a           ; the whole HUD (a round's start, a weapon's icon, a stretch): the table built again; the lines' counts past the
        ld hl,LINECNT+212       ; picture 0, as FAR30's hs_build leaves them
        ld de,LINECNT+213
        ld bc,43
        ld (hl),a
        ldir
h4q71:
        else
        scf
        ret nz
        endif
        ld hl,X30_hud_build     ; the rows from the inputs, when one has changed
        ld a,FAR30_BANK
        call fx_far
        ld a,(sh_8)
        push af
        ld a,HEAD               ; (the HUD's glyphs)
        call map8
        xor a
        ld (h4q_t),a
        ld ix,h4q_ro
        ld de,HUDL
        ld bc,V9_NBLK*256
h4q1:   call M4_HCM             ; the next block whose characters have changed
        jr z,h4q2
        push bc
        push de
        push ix
        ld a,c
        dec a
        call h4q_b
        pop ix
        pop de
        pop bc
        djnz h4q1
h4q2:   ld a,(h4q_t)            ; a sprite has come or gone: the table built again (FAR35's h4_tab; m4_hok 0)
        if V9R7
        ld hl,m4_hok            ; (or FAR34's way's, or none yet)
        dec (hl)
        inc (hl)
        jr nz,h4q72
        inc a
h4q72:
        endif
        or a
        ld hl,r4_tab35
        ld a,FAR35_BANK
        call nz,M4_F35          ; (nf2: page 0's way there, FAR41's on map 3)
        ld a,(m4_hok)
        or a
        call z,h4q_p
        if V9R7
        ld a,1
        ld (hud_ok),a
        endif
        pop af
        call map8
        or a
        ret

h4q_b:  ld (blk_k),a            ; block A: its cells into its hidden pair, the pair flipped, its mask; its entries' slots
        ld e,a
        ld d,0
        ld hl,HUDM
        add hl,de
        ld a,(hl)
        ld (h4q_m),a
        ld a,e
        cp V9_NBTOP
        jp nc,h4q_l
        cp H4Q_WPB
        jr nz,h4q_u
        call h4q_hl             ; the weapon's icon: FAR30's hud_cells (glyphs of both parts; weapons 2 and 3: no glyphs)
        ld de,GLY4
        ld bc,4
        ldir
        ld hl,X30_hud_cells
        ld a,FAR30_BANK
        call fx_far
        jr h4q_e
h4q_u:  call h4q_f              ; a top block: part 0 alone, its pens through M5_T0
        ld (h4q_s),a
        call h4q_hl
        call h4q_0
        ld hl,HUDM
        call h4q_at
        ld (hl),0
        jr z,h4qu1
        ld (hl),1
        ld a,(h4q_s)
        call h4q_v
h4qu1:  ld a,(blk_k)            ; a partner flipped: its digit block's cell into its new pair's part 1 (m2_hud's)
        cp X34_M2H_PA
        jr z,h4qu2
        cp X34_M2H_PB
        jr nz,h4q_e
        if V9R7
        ld hl,(HUDG+14)         ; row 2's column 14 alone
        ld h,0
        else
        ld hl,(HUDG+14)         ; row 2's columns 14-15, at the top
        endif
        ld de,0
        jr h4qu3
h4qu2:  ld hl,0                 ; row 3's columns 5-6, at the bottom
        ld de,(HUDG+32+5)
h4qu3:  ld (GLY4),hl
        ld (GLY4+2),de
        ld hl,GLY4
        call h4q_0
        ld a,(h4q_s)
        inc a
        call h4q_v
h4q_e:  ld hl,HUDM              ; its sprites as before: its entries' slots in place; else the table again
        call h4q_at
        ld a,(h4q_m)
        cp (hl)
        jr z,h4qe1
        ld a,1
        ld (h4q_t),a
        ret
h4qe1:  ld hl,HUDP
        call h4q_at
        call h4q_sl
        ld c,a
        jp M4_HPT

h4q_l:  sub V9_NBTOP            ; a bottom block (msx/v9k/v9hud4.asm r4_cell): its cells built ahead are gone (pb_v); one
        ld b,a                  ; flipped at this picture's switch keeps that pair (sw_fl)
        inc b
        xor a
        scf
h4ql1:  rla
        djnz h4ql1
        ld c,a
        cpl
        ld hl,pb_v
        and (hl)
        ld (hl),a
        ld hl,sw_fl
        ld a,(hl)
        and c
        jr z,h4ql2
        xor (hl)
        ld (hl),a
        ld hl,HUDP
        call h4q_at
        call h4q_sl
        jr h4ql3
h4ql2:  call h4q_f
h4ql3:  ld (h4q_s),a
        xor a
        call h4q_c              ; part 0
        ld (h4q_k),a
        ld a,(M2_STCUR)         ; part 1, in the stretches that have one
        ld b,a
        inc b
        ld a,(m4_np2)           ; (map 3's own bits against M4_LOWP2's: tools/v9k/nf2/mkv9p5.py)
        xor M4_LOWP2
h4ql4:  rrca
        djnz h4ql4
        ld a,0
        jr nc,h4ql5
        ld hl,h4q_s
        inc (hl)
        ld a,32
        call h4q_c
        add a,a
h4ql5:  ld hl,h4q_k
        or (hl)
        ld c,a
        ld hl,HUDM
        call h4q_at
        ld (hl),c
        jr h4q_e
h4q_c:  push af                 ; A = the part (0, 32): its cell into slot (h4q_s); A = 1 when it has pixels
        call h4q_hl
        ld c,33
        call h4q_g
        pop bc                  ; (B)
        ret z
        ld a,(M2_STCUR)         ; the pens: jy3low_nib + 64 x the stretch + the part (msx/v9k/v9hud4.asm h4_rm)
        if V9R7 = 0             ; (round 7's copy has its own tables alone)
        ld hl,m4_nb             ; (nf2: map 3's tables behind map 4's)
        add a,(hl)
        endif
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,l
        add a,b
        ld l,a
        ld de,jy3low_nib
        add hl,de
        ld c,l
        ld a,l
        add a,16
        ld b,a
        call M2RM
        or a
        ret z
        ld a,(h4q_s)
        call h4q_v
        ld a,1
        ret

h4q_hl: ld a,(blk_k)            ; HL = HUDL + 4 x the block
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,HUDL
        add hl,de
        ret
h4q_at: ld de,(blk_k)           ; HL = HL + the block (A, Z kept)
        ld d,0
        add hl,de
        ret
h4q_f:  ld hl,HUDP              ; the block's pair flipped: A = its first slot
        call h4q_at
        ld a,(hl)
        xor 1
        ld (hl),a
h4q_sl: ld a,(blk_k)            ; HL -> its HUDP: A = the first slot of its pair
        add a,a
        add a,(hl)
        add a,a
        add a,V9_HUD_SLOT0
        ret
h4q_v:  ld e,a                  ; CELLBUF into slot A
        and 0F0h
        rrca
        ld d,a
        ld a,e
        add a,a
        add a,a
        add a,a
        and 078h
        ld e,a
        jp M4_HUP
h4q_0:  ld c,1                  ; CELLBUF from the four characters at HL, their bank-0 parts, through M5_T0; Z: all blank
        call h4q_g
        ret z
        ld h,h4q_t0/256
        ld c,h4q_t0&255
        ld b,(h4q_t0&255)+16
        call M2RM
        or 1
        ret
h4q_g:  xor a                   ; CELLBUF from the four characters at HL: their bank-0 parts (C = 1), their bank-1 parts (33); Z:
        ld (h4q_z),a            ; all blank. HEAD at 8000h
        ld de,CELLBUF
        call h4qg1
        ld e,4
        call h4qg1
        ld e,64
        call h4qg1
        ld e,68
        call h4qg1
        ld a,(h4q_z)
        or a
        ret
h4qg1:  ld a,(hl)
        inc hl
        push hl
        push bc
        ld hl,v9zero
        or a
        jr z,h4qg2
        ld (h4q_z),a
        push de
        dec a
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de               ; (65 a glyph)
        ld b,0
        add hl,bc
        ld de,08000h+V9_GLYPH
        add hl,de
        pop de
h4qg2:  call M4_HQI
        pop bc
        pop hl
        ret

h4q_p:  ld hl,HUDG+32+5         ; m2_hud's two digit blocks' entries after the HUD's, while they show a digit
        ld bc,(40*256)+X34_M2H_PA
        call h4qp1
        if V9R7
        ld a,(HUDG+14)
        or a
        jr z,h4qp0
        endif
        ld hl,HUDG+14
        ld bc,(112*256)+X34_M2H_PB
        call h4qp1
h4qp0:  ld a,1
        ld (m4_hok),a
        ret
h4qp1:  ld a,(hl)
        inc hl
        or (hl)
        ret z
        push bc
        ld a,c                  ; its slot: the partner's shown pair's part 1
        ld (blk_k),a
        ld hl,HUDP
        call h4q_at
        call h4q_sl
        inc a
        ld c,a
        ld hl,hud_n
        ld a,(hl)
        inc (hl)
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,HSAT
        add hl,de
        ld (hl),0FFh            ; y - 1
        inc hl
        ld (hl),c
        inc hl
        pop bc
        ld (hl),b
        inc hl
        ld a,(MV_AT+MTO_HUDPB)  ; (put_raw2's bank of the top group's part 0)
        rrca
        rrca
        and 0C0h
        ld (hl),a
        ld hl,HLINE
        ld b,16
h4qp2:  inc (hl)
        inc l
        djnz h4qp2
        ret

        if V9R7
        if V9R8
        if V9R9
        include "T9_hudq.inc"           ; (ot2b) round 9's
        else
        include "T8_hudq.inc"           ; (oc2b) round 8's
        endif
        else
        include "T7_hudq.inc"           ; (om4c) round 7's h4q_ro, H4Q_WPB and M4_LOWP2 (tools/v9k/om2/mkv9p7.py)
        endif
        ds 63-(($-FAR_AT-1) & 63), 0
jy3low_nib:
        if V9R8
        if V9R9
        include "T9_lownib.inc"
        else
        include "T8_lownib.inc"
        endif
        else
        include "T7_lownib.inc"
        endif
        else
        include "T4_m4_hudq.inc"        ; h4q_ro: each block's first character's place in HUDG; H4Q_WPB: jy3hud.inc's M4_WPBLK;
                                ; M4_LOWP2: bit s: stretch s has a part 1
        include "jy3low.inc"    ; (the nibble tables: FAR35's are not at A000h here)
        include "T5_lownib.inc" ; (nf2) map 3's
        if n5low_nib != jy3low_nib+64*JY3LOW_N
        error "msx/v9k/v9hud4q.asm: map 3's nibble tables are not right behind map 4's (m4_nb)"
        endif
        include "T7_lownib.inc" ; (om2b) map 5's
        if n7low_nib != jy3low_nib+64*V7_NLOW4
        error "msx/v9k/v9hud4q.asm: map 5's nibble tables are not right behind map 3's (m4_nb)"
        endif
        endif
h4q_t0: db 0, 0, 0, 30h, 40h, 50h, 60h, 10h, 20h, 90h, 0A0h, 0B0h, 30h, 0D0h, 0E0h, 0F0h        ; M5_T0 (msx/v9k/v9hud4.asm
        db 0, 0, 0, 3, 4, 5, 6, 1, 2, 9, 10, 11, 3, 13, 14, 15  ; h4_t0) as those: a byte's high pen, its low one
        if (jy3low_nib & 63) | (h4q_t0 & 31) | (CELLBUF & 255) | (HLINE & 255) | (HUDG+V9_NBLK*8 > HUDL) | (HUDL+4*V9_NBLK > HUDM)
        error "msx/v9k/v9hud4q.asm: the nibble tables off 64 or 32, CELLBUF or HLINE off a page"
        endif
