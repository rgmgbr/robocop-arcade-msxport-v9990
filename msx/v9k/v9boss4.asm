; msx/v9k/v9boss4.asm (FAR39; jy4's stub, jy7's code, 2026-12-18): round 4's (map 4, the junk yard) its boss's arena and the
; arrest's talk. The bank lies among the high blobs (Makefile: --blobhi FAR39=!...), after FAR38; a later far bank must follow it.
;
; The arena (docs/V9990_MAP4_PLAN.md 3.5; its data's form: tools/v9k/jy3/v9pic4.py arena(), box()): layer B holds the scenery, with
; the vehicle at its rest drawn into it; layer A the vehicle that moves, with its arm and claws, moved by the layer's scroll.
; - The load (m7_load): from the boss point on (ED_PH 1), a kilobyte of patterns a picture from the segments R4_ASEG0-2 into the
;   rows no picture of the street shows any more (A's 113-126, B's 18-25; not while a sniper lives: his cells lie there), then
;   the scenery's names into one of B's four quarters.
; - The switch (M4_AR 1): the first picture with the vehicles (ED_PH 2): both scrolls and the last scene with it.
; - A vehicle's way (m7_md0, m7_md1): 0 not there, 1 layer A, 2 layer B at its rest, 3 layer B where it dies (m7_cmp), 4 sprites.
; - Layer A's picture: 18 x 23 names, two copies 32 rows apart (bands: rows 17-43, 49-63 and 0-11; the view's 27 rows), one shown
;   while the other is written. M7_KR: what each copy holds (the body's key, the strip's, the claws' places).
; The hooks' code in page 0 (M4_R7) calls here; what runs once a name row or a sprite is there too.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9ovf.inc"
        include "v9ram4.inc"    ; map 4's memory: its page 0, the mapper's segments, the hooks
        include "v9p4.inc"      ; map 4's data in the ROM, its values
        include "v9k4e.inc"     ; its objects drawn by code
        include "far31x.inc"    ; page 0's labels (X31_)

; --- the rules' bytes (msx/boss4.asm)
B4Q_TURN:  equ ED_PH+18         ; the turn: 1 the right one, 2 the left one
GON:       equ 0                ; a group: 1 alive, 2 dying, 3 gone
GXF:       equ 1
GX:        equ 2
GTRK:      equ 12
GFL:       equ 21
AON:       equ 27
AY:        equ 29
C0:        equ 34
CL_LEN:    equ 7
CXF:       equ 1
CDX:       equ 2
G0:        equ tc_slot+64
G1:        equ G0+48
R_BLK:     equ tc_slot+512      ; the riders: the right one's two, the left one's two
M7_RX0:    equ 2046             ; the rests
M7_RX1:    equ 1791
M7_VY:     equ 607+M4_VEH_DY
M7_CX:     equ 1792             ; the arena's camera: camxw, camyw
M7_CY:     equ 420

M7_SHA:    equ 1808             ; the arena's sheet: layer A's lines
M7_NSLA:   equ 2*V4_ARA_N/1024  ; the load's slices: layer A's, layer B's
M7_NSL:    equ M7_NSLA+V4_ARB_N/1024
M7_LDN:    equ M7_NSL+1         ; m7_ld: the patterns and the scenery's names stand

        org FAR_AT
        jp m7_set               ; FAR_AT+0 (FAR35's r4_set, at the set's load): its code and its hooks into map 4's page 0
        jp m7_rows

m7_set: ld hl,4000h+H4_END      ; step jy6's hooks at the list's end and in the blank, laid before: kept, mine call them first
        ld de,M7_CB
        ld bc,3
        call m7_s9
        ld hl,4000h+H4_VBL
        ld c,3
        call m7_s9
        ld hl,m7_ovl
        call m4_lay
        ld hl,M7_CB
        ld de,4000h+m7_oe
        ld bc,6
        call m7_s9
        ld hl,m7_lnk            ; the hooks shared with step jy6: its own lead to M4_R7's links; without it, they are laid here
        ld b,3
m7st1:  push bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld h,d
        ld l,e
        set 6,h
        ld de,M7_TMP
        ld bc,1
        call m7_s9
        pop hl
        ld a,(M7_TMP)
        cp 0C9h
        push hl
        jr nz,m7st3
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        call m4_lay
m7st3:  pop hl
        inc hl
        inc hl
        pop bc
        djnz m7st1
        ret
m7_s9:  ld a,i                  ; LDIR with map 4's page 0 (segment 9) at 4000h
        push af
        di
        ld a,R4_SEG
        call M4W1
        pop af
        ret po
        ei
        ret
M7_TMP:    equ 0C8E7h           ; (free RAM: C8E7h-C8FFh)
M7_Q:      equ 0CB44h           ; (CB44h-CBCFh) the box's commands: 6 x (SX, SY, DX, DY, NX, NY, 0 cleared or 1 a copy), y in the sheet
M7_CVT:    equ M7_Q+42          ; the covering cells' places on the window: 21 x (x, y)
M7_XS:     equ M7_CVT+42        ; the explosions' places: 8 x (0 none, not judged yet, 1 shown, 81h two columns wide, 2 no room so far, 3
                                ;   taken off; the picture; its first entry, their count)
m7_xr:     equ M7_XS+4*EX4_N    ; (jy9) the entries that new ones may take in the table
M7_CB:     equ 0C8E8h           ; a command's 21 bytes: m7_clb's, the box's (m7_box lays what its six share), m7_row's
        if (m7_xr+1 > 0CBD0h) | (M7_CB+21 > 0C900h)
        error "msx/v9k/v9boss4.asm: past the free RAM"
        endif
M7_UM:     equ M4_LE+55h        ; a flash's marks (m7_unf), this picture's: past the dying vehicle's pieces (M7_LS)
m7_uk:     equ M7_UM            ; the copy of layer A on the screen
m7_ur:     equ M7_UM+1          ; layer A's vehicle: its crew's first entry
m7_ua:     equ M7_UM+2          ; its arm's first one, their end
m7_uc:     equ M7_UM+4          ; its claws'
m7_xf:     equ M7_UM+6          ; (jy9, m7_xpl) the explosions in their first frame
m7_xq:     equ M7_UM+7          ; which of them it goes through: 0 not shown before, 1 shown
M7_CSN:    equ 255              ; m7_cs: the dying vehicle stands in layer B's fourth quarter
M7_CPN:    equ 1408             ; its patterns: layer B's free ones from this one on (line 352), 32 a row
m7_lnk: dw H4_L3, m7_lk3, H4_L1, m7_lk1, H4_RND, m7_lkr
        include "v9lay4.inc"

m7_rows:                        ; (msx/v9k/v9shut4.asm, after a new life's opening in the arena, M4_AR 1) layer A's name rows
        ld a,(m7_cp)            ; (m4_sv) to (m4_sv) + 26, mod 64, held the shutters' picture: the copy not shown is made anew
        xor 1
        jp m7_nob

; --- the camera's hook: the load, the switch, the two layers' pictures
m7_cam: ld a,(M4_AR)
        or a
        jr nz,m7_ar
        call m7_load            ; the street: Z when all stands
        ret nz
        ld a,(ED_PH)
        cp 2
        ret c
        ld a,1                  ; the switch: the last scene, the HUD's last stretch with this picture
        ld (M4_AR),a
        call M2JT+6             ; (m4_scn)
        jr m7_ar1
m7_ar:  call m7_load            ; (a new life: the scenery's names again)
        jr nz,m7_ar
m7_ar1: call m7_dec
        call m7_fld
        call m7_lya
        call m7_lyb
        jp m7_cmp

; the next slice of the load; Z: all stands
m7_load:
        ld a,(m7_ld)
        cp M7_LDN
        ret z
        cp M7_NSL
        jr z,m7lq
        ld c,a
        call m7_snp
        ret nz
        ld a,c
        inc a
        ld (m7_ld),a
        ld a,c                  ; the slice's segment and place there, its place in the V9990's memory
        cp M7_NSLA
        jr nc,m7lb
        ld h,0                  ; layer A's: 38800h + 1024 a slice
        ld l,a
        add a,a
        add a,a
        add a,088h
        ld d,a
        ld e,0
        ld a,3
        call r0_wadr
        ld a,l
        ld d,R4_ASEG0
        cp V4_ARA_N/1024
        jr c,m7l1
        sub V4_ARA_N/1024
        ld d,R4_ASEG1
        jr m7l1
m7lb:   sub M7_NSLA             ; layer B's: 49000h on
        ld l,a
        add a,a
        add a,a
        add a,090h
        ld d,a
        ld e,0
        ld a,4
        call r0_wadr
        ld a,l
        ld d,R4_ASEG2
m7l1:   add a,a
        add a,a
        ld h,a
        ld l,0
        ld bc,R4_WIN
        add hl,bc
        call m7_slc
        or 1
        ret
m7lq:   ld a,(M4_AR)            ; the scenery's names: in play, or at once in the arena (a new life's first picture)
        or a
        jr nz,m7lq1
        ld a,(V9_HOLD)
        or a
        ret nz
m7lq1:  ld a,M7_LDN
        ld (m7_ld),a
        xor a
        call m7_scy
        or 1
        ret

; NZ: a sniper $0F lives (his cells lie where the arena's patterns go)
m7_snp: ld ix,sl_blk
        ld b,2
        call m7sn1
        ret nz
        ld ix,fo_blk
        ld b,5
        call m7sn1
        ret nz
        ld ix,XS_B2
        ld b,XS_N2
        call m7sn1
        ret nz
        ld ix,XS_BB
        ld b,XS_N2B
m7sn1:  ld de,SL_LEN
m7sn2:  ld a,(ix+0)
        or a
        jr z,m7sn3
        ld a,(ix+en_type-en_on)
        cp 00Fh
        jr nz,m7sn3
        or a
        ret
m7sn3:  add ix,de
        djnz m7sn2
        xor a
        ret

; --- who is where this picture: m7_md0, m7_md1, m7_mv (the vehicle in layer A: 0, 1; FFh none)
m7_dec: ld ix,G0
        ld de,M7_RX0
        call m7d_v
        ld b,a                  ; B = the right one: 0 not there, 1 at its rest, 2 away from it
        ld ix,G1
        ld de,M7_RX1
        call m7d_v
        ld c,a                  ; C = the left one
        or b
        ld a,0FFh
        jr z,m7d5               ; nobody
        ld a,b
        or a
        ld a,1
        jr z,m7d5               ; the left one alone
        ld a,c
        or a
        jr z,m7d5               ; the right one alone (A = 0)
        ld a,b
        add a,c
        cp 3
        jr z,m7d3
        jr c,m7d4               ; both at rest: the one that moved last stays
        ld a,(G0+GON)           ; both away: the entrance, the right one; or one of them dies there while the other sets out
        cp 2
        ld e,0
        jr z,m7d1
        ld a,(G1+GON)
        cp 2
        ld a,0
        jr nz,m7d5
        inc e
m7d1:   ld a,(m7_cs)            ; E = the dying one: in layer B once its picture there is made (m7_cmp) and its arm is gone, the
        cp M7_CSN               ; other one layer A's then; till then it stays in layer A
        ld a,e
        jr nz,m7d5
        or a
        ld a,(G0+AON)
        jr z,m7d2
        ld a,(G1+AON)
m7d2:   or a
        ld a,e
        jr nz,m7d5
        xor 1
        jr m7d5
m7d3:   ld a,b                  ; one away: layer A's
        dec a
        xor 1
        jr m7d5
m7d4:   ld a,(m7_mv)
        cp 2
        jr c,m7d5
        xor a
m7d5:   ld (m7_mv),a
        ld hl,m7_md0            ; the modes: B, C = 0, 1, 2 as above
        ld e,0
        ld a,b
        call m7d6
        inc hl
        inc e
        ld a,c
m7d6:   or a                    ; A = its state, E = which, HL -> its mode
        jr z,m7d9
        ld d,a
        ld a,(m7_mv)
        cp e
        ld a,1
        jr z,m7d9
        ld a,d
        cp 1
        ld a,2
        jr z,m7d9
        ld a,(m7_cs)            ; away and not layer A's: its picture in layer B, or sprites
        cp M7_CSN
        ld a,4
        jr nz,m7d9
        ld a,(m7_cv)
        cp e
        ld a,3
        jr z,m7d9
        ld a,4
m7d9:   ld (hl),a
        ret
m7d_v:  ld a,(ix+GON)           ; IX = a group, DE = its rest: A = 0 not there, 1 at its rest, 2 away
        dec a
        cp 2
        ld a,0
        ret nc
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        sbc hl,de               ; (CY from the cp: 1)
        inc hl
        ld a,h
        or l
        ld a,1
        ret z
        inc a
        ret

; --- a hit's flash (GFL, two ticks): m7_fd a vehicle: 0 none, 1 shown, 2 no room for it. Layer A's one gives its arm and its claws to the
; sprites while it is green: unless the last picture's lines are M7_FTR columns or more past the room it is drawn, and when the list is
; whole taken back if its own lines have none (m7_unf: 2, or 3 if the screen shows it already: not a second time); the still one all of
; itself: only where the last picture's lines have the room, judged once a flash
M7_FTR:    equ 3
M7_FTL:    equ 5                ; the lines past 16 borne in a flash: the sum of the columns past it
m7_fld: ld ix,G0
        ld hl,m7_fd
        ld a,(m7_md0)
        call m7fl1
        ld ix,G1
        ld hl,m7_fd+1
        ld a,(m7_md1)
m7fl1:  ld c,a
        or a
        jr z,m7fl8
        ld a,(ix+GFL)
        or a
        jr z,m7fl8
        ld a,c
        cp 3
        ld a,1
        jr nc,m7fl9             ; sprites already, or it dies
        ld a,c
        dec a
        jr nz,m7fl2
        ld a,(r_state)          ; (while he dies layer A's keeps its colours: the picture may stand for the whole GAME OVER, and the
        cp 6                    ; shutters' black is its bank's)
        ld a,2
        jr z,m7fl9
m7fl2:  ld a,(hl)               ; (shown, or taken back after it was: so it stays; refused: the still one's stays so, layer A's asks again)
        srl a
        ret c
        jr z,m7fl3
        dec c
        ret nz
        inc c
m7fl3:  push hl
        call m7_flr
        pop hl
        ld a,1
        jr nc,m7fl9
        inc a
        jr m7fl9
m7fl8:  xor a
m7fl9:  ld (hl),a
        ret
m7_flg: push hl                 ; IX = a vehicle: Z: it shows its flash
        push ix
        pop hl
        ld a,l
        cp G1 & 0FFh
        ld hl,m7_fd
        jr nz,m7fg1
        inc hl
m7fg1:  ld a,(hl)
        pop hl
        cp 1
        ret
m7_flr: dec c                   ; CY: no room (C = its mode, 1 or 2)
        jr nz,m7fr5
        ld a,(m7_as)            ; layer A's: its arm and its claws were sprites in the last picture already
        dec a
        ret z                   ; (CY clear)
        ld hl,(15+M7_FTR)*257   ; the room its arm's two columns and the claws leave: H on its last 16 lines' first four, L on the other
        ld c,17+M7_FTR          ; 12, C on the 20 under it
        inc a                   ; (the claws alone were)
        jr nz,m7fr4
        push ix
        pop iy
        ld de,C0
        add iy,de
        ld a,(m7_mv)            ; E = the facing, D = which claw
        ld e,a
        ld d,0
m7fr1:  bit 0,(iy+0)
        jr z,m7fr3
        push bc
        push hl
        push de
        call m7_clf
        ld hl,-M4_CLAWF
        add hl,bc               ; CY: in one column, from the arm's fifth line from below on
        pop de
        pop hl
        pop bc
        dec c
        dec l
        jr c,m7fr3
        dec l
        dec h
        dec h
m7fr3:  push de
        ld de,CL_LEN
        add iy,de
        pop de
        inc d
        bit 0,d
        jr nz,m7fr1
m7fr4:  ld a,(ix+AY)            ; (AY 519-571: a byte of it)
        sub (M7_CY+95) & 0FFh
        ld e,a
        bit 0,(ix+AON)
        ld a,80+16              ; (no arm: none of its lines)
        jr z,m7fr2
        push bc
        ld bc,80*256+16         ; the rod's 80 lines: one column
        call m7_rom
        ld bc,4*256
        ld c,h
        call nc,m7_rom
        ld b,12
        ld c,l
        call nc,m7_rom
        pop bc
        ret c
        xor a
m7fr2:  add a,e
        ld e,a
        ld b,20
        jr m7_rom
m7fr5:  ld hl,m7_vc0            ; the whole of the still one: nine rows of 16 lines from line 44
        ld a,(ix+GX)
        cp M7_RX0 & 0FFh
        jr z,m7fr6
        ld hl,m7_vc1
m7fr6:  ld e,44
m7fr7:  ld a,(hl)
        inc hl
        or a
        ret z
        ld c,a
        ld b,16
        call m7_rom
        jr nc,m7fr7
        ret
m7_rom: ld d,LINECNT/256        ; B lines from E on: CY: one holds C sprites or more (the last picture's)
m7rm1:  ld a,(de)
        cp c
        ccf
        ret c
        inc e
        djnz m7rm1
        or a
        ret
m7_vc0: db 15,14,15,14,13,14,15,14,14,0         ; 17 less the columns there, 16 lines each
m7_vc1: db 15,14,16,14,14,15,16,15,14,0
        if (M7_CY != 420) | (LINECNT & 255)
        error "msx/v9k/v9boss4.asm: m7_flr's line of the arm"
        endif

; --- layer A: the picture of the vehicle m7_mv in the copy not shown, if neither copy holds it; its scroll
m7_lya: ld a,(m7_cp)
        ld (m7_uk),a
        xor a
        ld (m7_as),a
        ld (m7_qn),a
        ld hl,m7_r13
        ld (hl),P4_R13
        ld a,(m7_mv)
        cp 2
        jp nc,m7y_0
        ld ix,G0
        or a
        jr z,m7y1
        ld ix,G1
m7y1:   ld e,a                  ; E = the body's key: bit 0 the facing, 1 the tracks' frame, 2 green
        ld a,(ix+GTRK)
        dec a
        and 1
        add a,a
        or e
        ld e,a
        call m7_flg
        jr nz,m7y2
        set 2,e
        ld (hl),P4_R13+2        ; layer A in bank 2 with this picture
m7y2:   ld a,e
        ld (m7_w),a
        ld hl,08080h            ; (no claw)
        ld (m7_w+2),hl
        bit 2,e                 ; the arm's strip
        ld a,28
        jr nz,m7y3
        ld a,27
        bit 0,(ix+AON)
        jr z,m7y4
        ld l,(ix+AY)            ; its height: 519 + 2 k
        ld h,(ix+AY+1)
        ld bc,-519
        add hl,bc
        ld a,h
        or a
        ld a,27
        jr nz,m7y3
        ld a,l
        cp 53
        ld a,27
        jr nc,m7y3
        srl l
        jr c,m7y3
        ld d,l                  ; D = k
        ld iy,C0
        call m7_cld             ; the claws within 16 of it
        ld (m7_w+2),a
        jr c,m7y25
        ld iy,C0+CL_LEN
        call m7_cld
        ld (m7_w+3),a
        ld a,d
        jr nc,m7y4
m7y25:  ld hl,08080h            ; a claw past it (they hold him): the arm in the layer, the claws as sprites behind it
        ld (m7_w+2),hl
        ld a,2
        ld (m7_as),a
        ld a,d
        jr m7y4
m7y3:   ld hl,m7_as             ; the arm, if any, and the claws as sprites
        ld (hl),1
m7y4:   ld (m7_w+1),a
        ld a,(m7_cp)            ; the copy shown holds it: it stays; the other one does: that one; else it is made
        call m7_krc
        jr z,m7y8
        ld a,(m7_cp)
        xor 1
        ld (m7_cp),a
        call m7_krc
        call nz,m7_mka
m7y8:   ld a,(m7_mv)            ; the scroll: the picture's left edge at x - 79 (the right one), x - 63
        or a
        ld de,79
        jr z,m7y9
        ld e,63
m7y9:   ld l,(ix+GX)
        ld h,(ix+GX+1)
        or a
        sbc hl,de
        ex de,hl
        ld hl,M7_CX
        or a
        sbc hl,de
m7y10:  ld a,h                  ; HL = layer A's x (mod 512)
        and 1
        ld h,a
        ld a,l
        and 7
        ld (nxreg),a
        srl h
        rr l
        srl l
        srl l
        ld a,l
        ld (nxreg+1),a
        ld hl,140               ; y: the picture's first row (18 or 50) on line 4
        ld a,(m7_cp)
        or a
        jr z,m7y11
        inc h
m7y11:  ld (M2_NYREG),hl
        ret
m7y_0:  ld a,(AR_BOX)           ; nobody in layer A: a blank band (FEh), or the arrest's talk (FDh)
        or a
        ld a,0FEh
        jr z,m7y00
        dec a
m7y00:  ld (m7_w),a
        ld a,(m7_cp)
        call m7_krb
        jr z,m7y01
        ld a,(m7_cp)
        xor 1
        ld (m7_cp),a
        call m7_krb
        jr z,m7y01
        ld a,(m7_cp)
        call m7_clb
        ld a,(AR_BOX)
        or a
        call nz,m7_bxd
m7y01:  ld a,(AR_BOX)
        or a
        call nz,m7_txt4
        ld hl,0
        jp m7y10

; the arrest's talk (msx/arrest9k.asm's bytes AR_BOX, AR_LN, AR_NC, AR_CU): the black box, 224 x 112 from 4 lines over the window's
; top, in layer A; the text's row in it, the arcade's tenth. The glyphs (tools/msxtalk.py, pens 15 on 1) go into the sheet where the
; arms' boxes were, in layer A's pens M7_TKW on M7_TKK: entries of the bank that the scenery without vehicles never shows, made
; white and black with the box (m7_vbl)
        include "talk.inc"
M7_TKW:    equ 11
M7_TKK:    equ 2
M7_TKN:    equ M4A_FIRST+32*(M4A_BOX0Y/8)+M4A_BOX0X/8   ; glyph 0's name: 8 a row
        if (M7_TKN/256 != (M7_TKN+32*((TK_CELLS-1)/8)+7)/256) | (TK_W != 15) | (TK_K != 1) | (TK_CELLS > 40)
        error "msx/v9k/v9boss4.asm: the talk's glyphs cross 256 names, or their pens moved"
        endif
m7_bxd: ld a,(m7_cp)            ; copy (m7_cp), blank: the box's 14 rows of 28 black names, one line up from the picture's first row
        call m7_krp
        ld (hl),0FDh
        ld hl,tk_glyph          ; the glyphs
        ld c,0
m7bx1:  push bc
        ld a,c                  ; line M7_SHA + M4A_BOX0Y + 8 (g / 8), byte 4 (M4A_BOX0X / 8 + g mod 8) of layer A's half
        and 7
        add a,a
        add a,a
        add a,M4A_BOX0X/2
        ld e,a
        ld a,c
        rrca
        rrca
        rrca
        and 31
        add a,a
        add a,a                 ; (8 lines: 1,024 bytes)
        add a,((M7_SHA+M4A_BOX0Y)*128/256) & 0FFh
        ld d,a
        ld b,8
m7bx2:  push bc
        ld a,(M7_SHA+M4A_BOX0Y)/512
        call r0_wadr
        ld b,4
m7bx3:  ld a,(hl)
        inc hl
        and 088h
        ld c,a
        rrca
        rrca
        rrca
        or c
        or 11h*M7_TKK
        out (V9_VRAM),a
        djnz m7bx3
        ld a,e
        add a,128
        ld e,a
        jr nc,m7bx4
        inc d
m7bx4:  pop bc
        djnz m7bx2
        pop bc
        inc c
        ld a,c
        cp TK_CELLS
        jr c,m7bx1
        ld b,14                 ; its names
        ld c,0
m7bx5:  push bc
        ld a,c
        call m7_bxr
        call m7_bxw
        pop bc
        inc c
        djnz m7bx5
        ld a,0FFh
        ld (m7_tl),a
        ld a,80h                ; the two pens with this picture
        ld (m7_r13),a
        ret
m7_bxr: ld c,a                  ; the write address of the box's row A (copy (m7_cp)), column 2
        ld a,(m7_cp)
        or a
        ld a,17
        jr z,m7br1
        ld a,49
m7br1:  add a,c
        and 63
        ld d,0
        srl a
        rr d
        or 0C0h
        ld e,d
        ld d,a
        ld a,e
        or 4
        ld e,a
        ld a,7
        jp r0_wadr
m7_bxw: ld b,28                 ; 28 black names
        ld de,M7_TKN
m7bw1:  ld a,e
        out (V9_VRAM),a
        ld a,d
        out (V9_VRAM),a
        djnz m7bw1
        ret
m7_txt4: ld hl,m7_tl            ; the text's row as the rules' bytes say, when they changed: with this picture's blank
        ld de,AR_LN
        ld b,3
        ld c,0
m7tx1:  ld a,(de)
        cp (hl)
        jr z,m7tx2
        ld (hl),a
        inc c
m7tx2:  inc hl
        inc de
        djnz m7tx1
        ld a,c
        or a
        ret z
        ld hl,m7_r13
        set 6,(hl)
        ret
m7_txt5:                        ; (the interrupt, in the blank) the row's 28 names (1.3 ms; the beam is 4 ms off)
        if (AR_NC != AR_LN+1) | (AR_CU != AR_LN+2)
        error "msx/v9k/v9boss4.asm: the talk's bytes moved"
        endif
        ld a,6                  ; row 10 of the arcade's text: the box's seventh
        call m7_bxr
        ld a,(m7_tl)            ; HL = the line's characters, C = its first column in the box
        ld hl,tk_line1
        ld c,TK_X1/8-2
        cp 2
        jr nz,m7tx3
        ld hl,tk_line2
        ld c,TK_X2/8-2
m7tx3:  ld b,28
        or a
        jr nz,m7tx4
        ld c,28                 ; (no line yet)
m7tx4:  ld a,(m7_tl+1)
        ld e,a                  ; E = the characters left
        ld d,1                  ; D: the cursor is still to come
m7tx5:  ld a,c
        or a
        jr z,m7tx6
        dec c                   ; (before the line)
        xor a
        jr m7tx8
m7tx6:  ld a,e
        or a
        jr z,m7tx7
        dec e
        ld a,(hl)
        inc hl
        jr m7tx8
m7tx7:  ld a,d
        ld d,0
        or a
        jr z,m7tx8
        ld a,(m7_tl+2)
        and 1                   ; (glyph 1)
m7tx8:  push bc
        ld c,a                  ; glyph A's name
        and 7
        ld b,a
        ld a,c
        and 0F8h
        add a,a
        add a,a
        or b
        add a,M7_TKN & 0FFh
        out (V9_VRAM),a
        ld a,M7_TKN/256
        out (V9_VRAM),a
        pop bc
        djnz m7tx5
        ret

m7_cld: push ix                 ; IY = a claw's offset in the group IX: A = its place from the arm's x (80h: no claw); CY past 16
        pop bc
        add iy,bc
        bit 0,(iy+0)
        ld a,080h
        ret z                   ; (NC)
        call m7_cdx
        ld bc,48                ; the arm's x: x - 48 (the right one), x + 48
        bit 0,e
        jr z,m7cd1
        ld bc,-48
m7cd1:  add hl,bc
        ld a,l                  ; -16 to 16
        add a,16
        cp 33
        ccf
        ret c
        ld a,h
        add a,0                 ; (H 0 or FFh as L's sign)
        ld a,l
        rla
        sbc a,a
        cp h
        ld a,l
        ret z
        scf
        ret

m7_krp: add a,a                 ; A = a copy: HL -> what it holds
        add a,a
        add a,m7_kr & 0FFh
        ld l,a
        ld h,m7_kr/256
        ret
m7_krb: call m7_krp             ; Z: copy A holds the body's key wanted
        ld a,(m7_w)
        cp (hl)
        ret
m7_krc: call m7_krp             ; Z: copy A holds the picture wanted
        ld de,m7_w
        ld b,4
m7kc1:  ld a,(de)
        cp (hl)
        ret nz
        inc hl
        inc de
        djnz m7kc1
        ret
m7_nob: ld c,a                  ; copy A's band is not ours any more
        call m7_krp
        ld (hl),0FFh
        ld a,c
        inc a                   ; (bit 0, bit 1)
        cpl
        ld hl,m7_bd
        and (hl)
        ld (hl),a
        ret

; copy (m7_cp) made the picture (m7_w)
m7_mka: ld a,(m7_cp)
        inc a
        ld hl,m7_bd
        and (hl)
        jr nz,m7k1
        ld a,(m7_cp)            ; its band holds another picture's names: cleared first
        call m7_clb
        ld a,(m7_cp)
        call m7_krp
        ld (hl),0FFh
m7k1:   ld a,(m7_cp)
        call m7_krp
        ld a,(hl)               ; what it held: C = its body's key, B = its strip
        ld c,a
        inc hl
        ld b,(hl)
        dec hl
        ex de,hl
        ld hl,m7_w
        push bc
        ld bc,4
        ldir
        pop bc
        ld a,V4_ARAN_B
        call map8
        ld a,0C0h
        ld (m7_top+1),a
        ld hl,m7_w
        ld a,c
        cp (hl)
        jr z,m7k5               ; the same body: the strip alone
        push bc
        ld a,c                  ; (another facing, or none: the five rows over the body's part blank)
        xor (hl)
        and 0F9h
        jr z,m7k3
        ld hl,m7_zer
        ld c,0
        call m7_rda
        ld bc,5*256+20
        call m7_rct
m7k3:   ld a,(m7_w)             ; the body beside the arm: 18 rows of 10 names from the picture's sixth row
        ld c,a
        and 1
        add a,a
        bit 1,c
        jr z,m7k4
        inc a
m7k4:   bit 2,c
        jr z,m7k45
        add a,4
m7k45:  ld hl,V4_ARAN_A+M4A_REST
        ld de,360
        call m7_mla
        ld c,5
        call m7_rda
        ld bc,18*256+20
        call m7_rct
        pop bc
        jr m7k6
m7k5:   ld a,(m7_w+1)           ; (the strip's rows change with its height alone)
        cp b
        jr z,m7k7
m7k6:   call m7_stp
m7k7:   ld a,(m7_w+1)
        cp 27
        ret nc
        jp m7_box
m7_mla: or a                    ; HL += A x DE
m7ml1:  ret z
        add hl,de
        dec a
        jr m7ml1
m7_zer: ds 5*20

; DE = the names' place of the body's part in copy (m7_cp), C rows down: columns 8-17 (the right one's), 0-9
m7_rda: ld a,(m7_w)
        rrca
        ld e,16
        jr nc,m7_rd1
        ld e,0
m7_rd1: ld a,(m7_cp)            ; E = a column's byte: DE = C000h + 128 x the row + E
        or a
        ld a,18
        jr z,m7rd2
        ld a,50
m7rd2:  add a,c
        and 63
        srl a
        jr nc,m7rd3
        set 7,e
m7rd3:  or 0C0h
        ld d,a
        ret

; the arm's strip: 23 rows of 8 names
m7_stp: ld a,(m7_w)
        ld c,a
        and 1
        add a,a
        bit 1,c
        jr z,m7t1
        inc a
m7t1:   ld hl,V4_ARAN_A+M4A_STRIP
        ld de,667
        call m7_mla
        ld a,(m7_w+1)
        ld de,23
        call m7_mla
        push hl
        bit 0,c
        ld hl,V4_ARAN_A+M4A_ROWS0
        ld e,0
        jr z,m7t2
        ld hl,V4_ARAN_A+M4A_ROWS1
        ld e,20
m7t2:   ld (m7_rwb+1),hl
        ld hl,M4A_FIRST+32*(M4A_BOX0Y/8)+M4A_BOX0X/8
        ld a,(m7_cp)
        or a
        jr z,m7t3
        ld hl,M4A_FIRST+32*(M4A_BOX1Y/8)+M4A_BOX1X/8
m7t3:   ld (m7_bxn),hl
        ld c,0
        call m7_rd1
        pop hl
        jp m7_str

; the box of copy (m7_cp): the claws, the arm's lower end and the body's part over them, put together in the sheet by up to six
; commands (m7_pmp sends them along the picture)
m7_box: ld hl,m7_cbt
        ld de,M7_CB
        ld bc,21
        ldir
        ld hl,M7_Q
        ld (m7_qp),hl
        ld c,M4A_BOX0Y          ; C = the box's y
        ld a,(m7_cp)
        or a
        jr z,m7b1
        ld c,M4A_BOX1Y
m7b1:   ld (hl),0               ; 1. cleared
        inc hl
        ld (hl),0
        inc hl
        ld (hl),M4A_BOX0X
        inc hl
        ld (hl),c
        inc hl
        ld (hl),64
        inc hl
        ld (hl),40
        inc hl
        ld (hl),0
        inc hl
        ld a,(m7_w+1)
        and 3
        add a,a
        ld b,a                  ; B = 2 p
        ld e,0                  ; 2. the claws, the first one behind
        ld a,(m7_w+2)
        call m7_bcl
        ld e,1
        ld a,(m7_w+3)
        call m7_bcl
        ld a,(m7_w)             ; 3. the arm's lower end
        rrca
        ld a,M4A_BAR0X
        jr nc,m7b2
        ld a,M4A_BAR1X
m7b2:   ld (hl),a
        inc hl
        ld a,M4A_BAR0Y+8
        sub b
        ld (hl),a
        inc hl
        ld (hl),M4A_BOX0X+16
        inc hl
        ld (hl),c
        inc hl
        ld (hl),32
        inc hl
        ld a,16
        add a,b
        ld (hl),a
        inc hl
        ld (hl),1
        inc hl
        ld a,(m7_w+1)           ; 4. the body's part: E = m, its first row; D = the rows from frame 0's picture
        rrca
        rrca
        and 7
        ld e,a
        ld d,5
        ld a,(m7_w)
        bit 1,a
        jr z,m7b3
        ld a,9
        sub e
        cp 5
        jr nc,m7b3
        ld d,a
m7b3:   ld a,e
        add a,a
        add a,a
        add a,a
        call m7_bpt
        inc hl
        ld (hl),c
        inc hl
        ld (hl),32
        inc hl
        ld a,d
        add a,a
        add a,a
        add a,a
        ld (hl),a
        inc hl
        ld (hl),1
        inc hl
        cp 40
        jr z,m7b9
        ld b,a                  ; (frame 1: its own rows from the strip's nineteenth on)
        ld a,e
        add a,d
        sub 9
        add a,a
        add a,a
        add a,a
        add a,M4A_PART01Y
        call m7_bpt
        inc hl
        ld a,c
        add a,b
        ld (hl),a
        inc hl
        ld (hl),32
        inc hl
        ld a,40
        sub b
        ld (hl),a
        inc hl
        ld (hl),1
        inc hl
m7b9:   ld de,M7_Q              ; their count
        or a
        sbc hl,de
        ld a,l
        ld b,0
m7b10:  inc b
        sub 7
        jr nz,m7b10
        ld a,b
        ld (m7_qn),a
        jp m7_pmp
m7_bpt: ld (m7_tmp),a           ; A = the part's y: its x and y, the place in the box (x; HL on it)
        ld a,(m7_w)
        rrca
        ld a,M4A_PART00X
        ld (hl),a
        ld a,M4A_BOX0X+32
        jr nc,m7bp1
        ld (hl),M4A_PART10X
        ld a,M4A_BOX0X
m7bp1:  inc hl
        push af
        ld a,(m7_tmp)
        ld (hl),a
        pop af
        inc hl
        ld (hl),a
        ret
m7_bcl: cp 080h                 ; claw E at A from the arm's x: at the places of m4_clawf 16 of its columns hold all that shows
        ret z
        ld d,a
        ld a,(m7_w)
        and 1
        add a,a
        add a,e
        push hl
        add a,a
        add a,m4_clawf & 0FFh
        ld l,a
        adc a,m4_clawf/256
        sub l
        ld h,a
        ld a,d
        sub (hl)                ; (both within 48 of 0: a signed byte)
        rla
        jr c,m7bc1
        inc hl
        ld a,(hl)
        sub d
        rla
m7bc1:  pop hl
        push bc
        ld bc,32                ; B = the first column, C = the columns
        jr c,m7bc3
        ld bc,11*256+16
        ld a,(m7_w)
        xor e
        rrca
        jr nc,m7bc3
        ld b,5
m7bc3:  ld a,e
        rrca
        rrca
        rrca
        add a,M4A_CLAW0X
        add a,b
        ld (hl),a
        inc hl
        ld a,(m7_w)
        rrca
        ld a,M4A_CLAW0Y+4
        jr nc,m7bc4
        ld a,M4A_CLAW1Y+4
m7bc4:  ld (hl),a
        inc hl
        ld a,d
        add a,M4A_BOX0X+16
        add a,b
        ld (hl),a
        inc hl
        ld a,c
        pop bc
        push af
        ld a,c
        add a,b
        add a,4
        ld (hl),a
        inc hl
        pop af
        ld (hl),a
        inc hl
        ld (hl),28
        inc hl
        ld (hl),1
        inc hl
        ret
        include "T4_m4_clawf.inc"

; band A (0: rows 17-43, 1: rows 49-63 and 0-11) of layer A's names blank; ours
m7_clb: ld c,a
        inc a
        ld hl,m7_bd
        or (hl)
        ld (hl),a
        ld a,c
        call m7_krp
        ld (hl),0FEh            ; (blank)
        ld a,c
        or a
        ld de,17*256+27
        jr z,m7cb1
        ld de,49*256+15
        call m7cb1
        ld de,0*256+12
m7cb1:  call r0_cewait          ; rows D on, E of them
        push de
        ld hl,m7_ccb
        ld de,M7_CB
        ld bc,21
        ldir
        pop de
        ld hl,M7_CB+6           ; (DY = 1920 + D)
        ld a,d
        add a,1920 & 0FFh
        ld (hl),a
        ld a,e
        ld (M7_CB+10),a
        ld hl,M7_CB
        call m7_cmd
        jp r0_cewait
m7_ccb: dw 0,0, 512,1920, 256,0 ; names blank: LMMV over layer B's half (line 1920 on: layer A's rows)
        db 0, 0Ch
        dw 0FF00h, 0, 0
        db 20h
m7_cbt: dw 0,0, 0,0, 0,0        ; the box's: inside layer A's half
        db 0, 0
        dw R4_WM, 0, 0
        db 0

; --- layer B: the quarter that holds the scenery as it is wanted; its scroll
m7_lyb: ld hl,m7_md0            ; E = the quarter: 0 nobody in it, 1 the right one at its rest, 2 the left one, 3 the one that dies
        ld e,0
        ld a,(hl)
        cp 2
        jr nz,m7e1
        inc e
m7e1:   inc hl
        ld a,(hl)
        cp 2
        jr nz,m7e2
        ld e,2
m7e2:   ld a,(m7_md0)
        cp 3
        jr z,m7e3
        ld a,(hl)
        cp 3
        jr nz,m7e4
m7e3:   ld e,3
m7e4:   ld a,e
        ld (m7_qt),a
        or a
        jr z,m7e8
        cp 3
        jr z,m7e8
        ld hl,m7_qf-1           ; a still one: its quarter with its frame of the tracks
        ld d,0
        add hl,de
        ld ix,G0
        dec a
        jr z,m7e5
        ld ix,G1
m7e5:   ld a,(ix+GTRK)
        dec a
        and 1
        cp (hl)
        jr z,m7e8
        call m7_stl
m7e8:   ld a,(m7_qt)            ; the scroll: x 0 or 256, y 4 or 260 (the quarters: 0 rows 32 on, columns 0 on; 1 the same rows,
        ld e,a                  ; columns 32 on; 2, 3 rows 0 on)
        xor a
        ld (nxreg+2),a
        ld a,e
        rrca
        ld a,0
        jr nc,m7e9
        ld a,32
m7e9:   ld (nxreg+3),a
        ld hl,4
        ld a,e
        cp 2
        jr nc,m7e10
        inc h
m7e10:  ld (M2_NYREG+2),hl
        ret

; a still vehicle's quarter: A = its frame, HL -> m7_qf's byte, (m7_qt) 1 or 2: the scenery first, if it is not there
m7_stl: ld c,(hl)
        ld (hl),a
        push af
        ld a,c
        inc a
        ld a,(m7_qt)
        call z,m7_scy
        pop af
        ld c,a
        ld a,(m7_qt)
        dec a
        jr nz,m7sl2
        ld hl,V4_ARBN_A+M4_AST00
        ld a,c
        or a
        jr z,m7sl1
        ld hl,V4_ARBN_A+M4_AST01
m7sl1:  ld de,0F040h+6*128+2*25
        ld bc,18*256+14
        jr m7sl4
m7sl2:  ld hl,V4_ARBN_A+M4_AST10
        ld a,c
        or a
        jr z,m7sl3
        ld hl,V4_ARBN_A+M4_AST11
m7sl3:  ld de,0E000h+6*128
        ld bc,18*256+12
m7sl4:  push bc
        ld a,V4_ARBN_B
        call map8
        ld a,0E0h
        ld (m7_top+1),a
        pop bc
        jp m7_rct
m7_scy: call m7_qpl             ; the scenery into quarter A
        ld a,V4_ARBN_B
        call map8
        ld a,0E0h
        ld (m7_top+1),a
        ld hl,V4_ARBN_A
        ld bc,27*256+64
        jp m7_rct
m7_qpl: ld de,0F000h            ; DE = quarter A's place
        bit 1,a
        jr z,m7qp1
        ld d,0E0h
m7qp1:  rrca
        ret nc
        ld e,040h
        ret

; --- the vehicle that dies away from its rest, made into layer B's fourth quarter (the other one sets out at once, and layer A is
; that one's then: as sprites either body would pass 16 on its lines with the explosions over them). Its picture stands still for
; its 118 ticks. A step a picture: the scenery's names, then its 18 rows, three a step: the scenery's patterns behind a row copied
; into free ones, the body's over them at its place's dot, their names into the quarter
m7_cmp: ld a,(m7_cs)
        inc a
        ret z
        ld a,(m7_mv)
        cp 2
        ret nc
        ld e,a
        ld ix,G0
        ld iy,G1
        or a
        jr z,m7x1
        ld ix,G1
        ld iy,G0
m7x1:   ld a,(ix+GON)           ; layer A's one dies, the other one lives (or dies too)
        cp 2
        ret nz
        ld a,(iy+GON)
        dec a
        cp 2
        ret nc
        ld a,(m7_cs)
        or a
        jr nz,m7x3
        ld a,e
        ld (m7_cv),a
        ld hl,M7_CX+79          ; its picture's left edge on the window: x - 79 or x - 63
        or a
        jr z,m7x2
        ld hl,M7_CX+63
m7x2:   ex de,hl
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        or a
        sbc hl,de
        ld (m7_cpx),hl
        ld hl,0
        ld (m7_cpp),hl
        ld a,3
        call m7_scy
        ld a,1
        ld (m7_cs),a
        ret
m7x3:   call m7_fls             ; (the box's commands over: M7_CB is m7_row's)
        ld b,3
m7x4:   push bc
        push ix
        ld a,(m7_cs)
        dec a
        call m7_row
        pop ix
        pop bc
        ld hl,m7_cs
        inc (hl)
        ld a,(hl)
        cp 19
        jr z,m7x5
        djnz m7x4
        ret
m7x5:   call r0_cewait          ; (all its commands over: the quarter may be shown)
        ld a,M7_CSN
        ld (m7_cs),a
        ret

; row A (0-17) of the dying vehicle IX
m7_row: ld (m7_crr),a
        ld c,a
        ld a,V4_ARAN_B
        call map8
        ld a,(m7_cv)            ; B = 2 x the facing + the tracks' frame
        add a,a
        ld b,a
        ld a,(ix+GTRK)
        dec a
        and 1
        or b
        ld b,a
        push bc                 ; its names: the body's ten
        ld hl,V4_ARAN_A+M4A_REST
        ld de,360
        call m7_mla
        ld a,c
        ld de,20
        call m7_mla
        ld de,m7_rw+16
        ld a,(m7_cv)
        or a
        jr z,m7x6
        ld de,m7_rw
m7x6:   ld bc,20
        ldir
        pop bc
        ld a,b                  ; the arm's eight columns with no arm
        ld hl,V4_ARAN_A+M4A_STRIP+23*27+5
        ld de,667
        call m7_mla
        ld b,0
        add hl,bc
        ld l,(hl)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,V4_ARAN_A+M4A_ROWS0
        ld bc,m7_rw
        ld a,(m7_cv)
        or a
        jr z,m7x7
        ld de,V4_ARAN_A+M4A_ROWS1
        ld bc,m7_rw+20
m7x7:   add hl,de
        ld d,b
        ld e,c
        ld bc,16
        ldir
        ld hl,m7_rw            ; its first and last columns that show something
        ld c,0
m7x8:   call m7_emp
        jr nz,m7x9
        inc hl
        inc hl
        inc c
        ld a,c
        cp 18
        jr c,m7x8
        ret                     ; (an empty row)
m7x9:   ld a,c
        ld (m7_cc0),a
        ld hl,m7_rw+34
        ld c,17
m7x10:  call m7_emp
        jr nz,m7x11
        dec hl
        dec hl
        dec c
        jr m7x10
m7x11:  ld a,c
        ld (m7_cc1),a
        ld hl,(m7_cpx)          ; the quarter's columns they touch, inside the window
        ld a,l
        and 7
        add a,0FFh              ; (CY: a dot past a column)
        ld b,0
        rl b
        sra h
        rr l
        sra h
        rr l
        sra h
        rr l                    ; L = the picture's first column there (-18 to 31)
        ld a,(m7_cc0)
        add a,l
        jp p,m7x12
        xor a
m7x12:  ld (m7_cl0),a
        ld e,a
        ld a,(m7_cc1)
        add a,l
        add a,b
        ret m
        cp 32
        jr c,m7x13
        ld a,31
m7x13:  sub e
        ret c
        inc a
        ld (m7_cln),a           ; their count
        ld b,a
        ld a,(m7_cpp)           ; their patterns: a run of one row of the free ones
        add a,b
        cp 33
        jr c,m7x14
        xor a
        ld (m7_cpp),a
        ld hl,m7_cpp+1
        inc (hl)
m7x14:  ld hl,M7_CB            ; 1. the scenery's patterns: what all its commands share
        ld de,M7_CB+1
        ld bc,20
        ld (hl),0
        ldir
        ld a,2
        ld (M7_CB+1),a
        ld (M7_CB+5),a
        ld a,8
        ld (M7_CB+10),a
        ld a,0Ch
        ld (M7_CB+13),a
        ld a,0FFh               ; (the write mask FF00h: to layer B's half)
        ld (M7_CB+15),a
        ld a,40h
        ld (M7_CB+20),a
        ld a,(m7_cpp+1)         ; DY = 352 + 8 x the row
        add a,a
        add a,a
        add a,a
        add a,352 & 0FFh
        ld (M7_CB+6),a
        ld a,352/256
        ld (M7_CB+7),a
        ld a,V4_ARBN_B
        call map8
        ld a,(m7_crr)           ; the scenery's names: row r + 6, column cl0
        add a,6
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(m7_cl0)
        add a,a
        add a,l
        ld l,a
        ld de,V4_ARBN_A
        add hl,de
        ld c,0                  ; C = the cell
m7x15:  ld a,(m7_cln)
        sub c
        jr z,m7x20
        ld b,a                  ; B = those left
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push de
        call m7_sxy
        ld a,(m7_cpp)
        add a,c
        add a,a
        add a,a
        add a,a
        ld (M7_CB+4),a
        pop de
        ld a,8
        ld (M7_CB+8),a
m7x16:  inc c                   ; (the next cells with the next patterns of the same row go with it)
        dec b
        jr z,m7x17
        inc de
        ld a,e
        and 31
        jr z,m7x17
        ld a,(hl)
        cp e
        jr nz,m7x17
        inc hl
        ld a,(hl)
        dec hl
        cp d
        jr nz,m7x17
        inc hl
        inc hl
        ld a,(M7_CB+8)
        add a,8
        ld (M7_CB+8),a
        jr m7x16
m7x17:  push hl
        push bc
        call m7_snd
        pop bc
        pop hl
        jr m7x15
m7x20:  xor a                   ; 2. the body's over them, its empty dots left out: from layer A's half
        ld (M7_CB+1),a
        ld a,1Ch
        ld (M7_CB+13),a
        ld a,(m7_cc0)
        ld c,a
m7x21:  ld a,(m7_cc1)
        cp c
        jp c,m7x30
        ld a,c
        add a,a
        ld l,a
        ld h,0
        ld de,m7_rw
        add hl,de
        call m7_emp
        jr nz,m7x22
        inc c
        jr m7x21
m7x22:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld b,c                  ; B = the run's first column
        push de
        call m7_sxy
        pop de
m7x23:  inc c
        ld a,(m7_cc1)
        cp c
        jr c,m7x24
        inc de
        ld a,e
        and 31
        jr z,m7x24
        ld a,(hl)
        cp e
        jr nz,m7x24
        inc hl
        ld a,(hl)
        dec hl
        cp d
        jr nz,m7x24
        inc hl
        inc hl
        jr m7x23
m7x24:  ld a,c                  ; its dots: NX = 8 x (C - B), from DX = the picture's edge + 8 B - 8 cl0 in the run's bitmap
        sub b
        add a,a
        add a,a
        add a,a
        ld e,a                  ; E = NX
        ld hl,(m7_cpx)
        ld a,(m7_cl0)
        sub b
        neg
        ld d,a                  ; D = B - cl0
        push de
        ld e,d
        ld a,d
        rla
        sbc a,a
        ld d,a
        ex de,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de               ; HL = it
        pop de
        ld a,h
        or a
        jr z,m7x26
        inc a
        jr nz,m7x29             ; (wholly off)
        ld a,l                  ; cut at the window's left edge
        neg
        ld d,a
        ld a,e
        sub d
        jr z,m7x29
        jr c,m7x29
        ld e,a
        ld a,(M7_CB)
        add a,d
        ld (M7_CB),a
        ld l,0
m7x26:  ld a,(m7_cln)           ; and at the run's end
        add a,a
        add a,a
        add a,a
        jr z,m7x27              ; (32 cells: 256, no cut needed)
        sub l
        jr z,m7x29
        jr c,m7x29
        cp e
        jr nc,m7x27
        ld e,a
m7x27:  ld a,e
        ld (M7_CB+8),a
        ld a,(m7_cpp)
        add a,a
        add a,a
        add a,a
        add a,l
        ld (M7_CB+4),a
        push bc
        call m7_snd
        pop bc
m7x29:  jp m7x21
m7x30:  ld a,(m7_crr)           ; 3. their names: row r + 6 of the quarter at rows 0 on, columns 32 on
        add a,6
        srl a
        ld d,a
        ld e,040h
        jr nc,m7x31
        set 7,e
m7x31:  ld a,(m7_cl0)
        add a,a
        add a,e
        ld e,a
        ld a,d
        add a,0E0h
        ld d,a
        ld a,7
        call r0_wadr
        ld a,(m7_cpp+1)         ; the first one: M7_CPN + 32 x the row + the column
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(m7_cpp)
        add a,l
        ld l,a
        ld de,M7_CPN
        add hl,de
        ld a,(m7_cln)
        ld b,a
m7x32:  ld a,l
        out (V9_VRAM),a
        ld a,h
        out (V9_VRAM),a
        inc hl
        djnz m7x32
        ld hl,m7_cpp            ; the next run after it
        ld a,(m7_cln)
        add a,(hl)
        ld (hl),a
        ret
m7_emp: ld a,(hl)               ; Z: the name at HL is the empty pattern's
        cp M4A_FIRST & 0FFh
        ret nz
        inc hl
        ld a,(hl)
        dec hl
        cp M4A_FIRST/256
        ret
m7_sxy: ld a,e                  ; DE = a name: SX, SY of its pattern
        and 31
        add a,a
        add a,a
        add a,a
        ld (M7_CB),a
        ld a,e
        and 0E0h
        ld e,a
        srl d
        rr e
        srl d
        rr e
        ld (M7_CB+2),de
        ret
m7_snd: call r0_cewait
        ld hl,M7_CB
        jp m7_cmd

; --- the explosions in the fight: drawn here, each one's entries noted (the picture's own m4_l4 then finds their places empty; m7_rob
; puts the bytes back); m7_xpl, when the list is whole: one with no room for its life is not shown
m7_txt: ld a,(ED_PH)
        cp 2
        ret c
        ld a,(nsat)             ; the play's entries from here (the talk's box covers them: m7_end)
        ld (m7_b0),a
        ld hl,EX4               ; no place in use now, none in the last picture: nothing to do here, in m7_xbk and in m7_xpl
        ld de,EX4_L
        xor a
        ld b,EX4_N
m7x40:  or (hl)
        add hl,de
        djnz m7x40
        ld hl,m7_xn
        ld c,(hl)
        ld (hl),a
        or c
        ld (m7_xw),a
        ret z
        ld hl,M7_XS             ; the table holds 125: less what those on the screen will need, as many entries are left for new ones (jy9:
        ld a,(m7_xr)            ; what falls out of a full table is the farthest man's feet, a claw)
        ld c,a
        ld b,EX4_N
m7x4a:  ld a,(hl)
        add a,a
        dec a
        dec a                   ; (1: 0; 81h: 0, CY)
        ld de,0500h
        jr nz,m7x4b
        inc hl
        ld e,(hl)               ; its picture in the last one; D = the most from there on: 9, 9, 7, 5, 4, 4
        dec hl
        bit 7,(hl)
        jr nz,m7x4c
        ld a,e
        cp 4
        jr nc,m7x4c
        ld d,7
        cp 3
        jr z,m7x4c
        ld d,9
m7x4c:  ld a,c
        sub d
        ld c,a
        jr nc,m7x4b
        ld c,0
m7x4b:  ld de,4
        add hl,de
        djnz m7x4a
        ld a,c
        ld (m7_xr),a
        ld ix,EX4+(EX4_N-1)*EX4_L
        ld iy,M7_XS+4*(EX4_N-1)
        ld b,EX4_N
m7x41:  push bc
        ld (iy+3),0
        ld a,(ix+0)
        ld c,a
        dec a
        cp 6
        jr c,m7x42
        xor a                   ; no explosion there
        ld (iy+0),a
        ld (iy+1),a
        jr m7x49
m7x42:  ld a,c
        cp (iy+1)
        ld (iy+1),a
        jr nc,m7x43
        ld (iy+0),0             ; (another one in the place)
m7x43:  ld (ix+0),0
        ld a,(iy+0)
        cp 3
        jr z,m7x49
        rrca
        jr c,m7x44              ; (on the screen)
        ld hl,m7_xr             ; (jy9) a new one will need nine entries
        ld a,(hl)
        bit 1,(iy+0)
        jr nz,m7x4d
        sub 9
        jr nc,m7x4e
        ld (iy+0),2
m7x4d:  ld a,c                  ; no room so far: asked again in its frames 2 to 5, two columns wide, five entries: it comes on late
        sub 2
        cp 4
        jr nc,m7x49
        ld a,(hl)
        sub 5
        jr c,m7x49
m7x4e:  ld (hl),a
m7x44:  ld a,(iy+0)
        and 082h                ; (two columns wide, never three: its fourth frame stands for the second and the third)
        jr z,m7x46
        ld a,c
        cp 4
        jr nc,m7x46
        ld c,4
m7x46:  ld a,(nsat)
        ld (iy+2),a
        ld a,c                  ; M4_EXPL + (f - 1) x 6
        dec a
        add a,a
        ld c,a
        add a,a
        add a,c
        ld l,a
        ld h,0
        ld bc,M4_EXPL
        add hl,bc
        ld b,h
        ld c,l
        ld l,(ix+EX4_X)
        ld h,(ix+EX4_X+1)
        ld e,(ix+EX4_Y)
        ld d,(ix+EX4_Y+1)
        push ix
        push iy
        call M4_OBJ
        pop iy
        pop ix
        ld a,(nsat)
        sub (iy+2)
        ld (iy+3),a
m7x49:  ld de,-EX4_L
        add ix,de
        ld de,-4
        add iy,de
        pop bc
        dec b
        jp nz,m7x41
        ret
m7_xbk: ld a,(m7_xw)            ; the places' pictures put back
        or a
        ret z
        ld hl,M7_XS+1
        ld de,EX4
        ld b,EX4_N
m7xb1:  ld a,(hl)
        or a
        jr z,m7xb2
        ld (de),a
m7xb2:  inc hl
        inc hl
        inc hl
        inc hl
        ld a,e
        add a,EX4_L
        ld e,a
        djnz m7xb1
        ret
m7_xpl: ld hl,M7_XS+3           ; (jy9) what the table will have for explosions in the next picture, by this one's other entries: two to spare
        ld de,4
        ld b,EX4_N
        ld a,(nsat)
m7xp03: sub (hl)
        add hl,de
        djnz m7xp03
        cpl
        add a,124
        jr c,m7xp04
        xor a
m7xp04: ld (m7_xr),a
        ld a,(m7_xw)            ; first those that the last picture did not show, then those that it did: these give way only to
        or a                    ; what is no explosion; the one at the back first
        ret z
        ld hl,M7_XS+1           ; C = how many stand there in their first frame
        ld de,4
        ld bc,EX4_N*256
m7xp01: ld a,(hl)
        dec a
        jr nz,m7xp02
        inc hl
        inc hl
        or (hl)
        dec hl
        dec hl
        jr z,m7xp02
        inc c
m7xp02: add hl,de
        djnz m7xp01
        ld a,c
        ld (m7_xf),a
        xor a
        call m7xp00
        ld a,1
m7xp00: ld (m7_xq),a
        ld ix,EX4
        ld iy,M7_XS
        ld b,EX4_N
m7xp1:  push bc
        ld a,(iy+3)
        or a
        jp z,m7xp9
m7xp10: ld hl,m7_xq
        ld a,(iy+0)
        and 07Fh
        dec a
        ld a,1
        jr z,m7xp11
        dec a
m7xp11: cp (hl)
        jp nz,m7xp9
        ld l,(ix+EX4_Y)         ; the lines of its life: 47 over its place to 8 under it
        ld h,(ix+EX4_Y+1)
        ld de,-M7_CY-47
        add hl,de
        ld de,m7_xl3            ; DE -> the most that may stand on every fourth one now: 16, less what it, and those that begin, will
        or a                    ; grow by
        jr nz,m7xp4             ; (shown before: too many only when past 16)
        ld a,(m7_xf)            ; A = how many others begin
        bit 1,(iy+0)
        jr nz,m7xp13            ; (late: two columns from now on)
        ld a,(iy+1)
        cp 3
        ld a,(m7_xf)
        jr nc,m7xp13
        ld de,m7_xl2
        ld c,a
        ld a,(iy+1)
        dec a
        ld a,c
        jr nz,m7xp13
        ld de,m7_xl1
        dec a
m7xp13: or a
        jr z,m7xp4
        ld de,m7_xl0
m7xp4:  ld a,(de)
        or a
        jr z,m7xp5              ; (it fits)
        inc de
        ld c,a
        ld a,h
        or a
        jr nz,m7xp6             ; (off the window)
        ld a,l
        cp 212
        jr nc,m7xp6
        push hl
        ld h,LINECNT/256
        ld a,c
        cp (hl)
        pop hl
        jr c,m7xp7
m7xp6:  ld bc,4
        add hl,bc
        jr m7xp4
m7xp5:  ld a,(iy+0)             ; shown: 1, or 81h from 2
        or a
        jr z,m7xp51
        cp 2
        jr nz,m7xp9
        ld a,080h
m7xp51: inc a
        ld (iy+0),a
        jr m7xp9
m7xp7:  ld a,(iy+0)             ; no room. Not seen yet: hidden, off the lines' counts: 2, it may come on late
        and 07Dh
        ld a,2
        jr z,m7xp71
        inc a                   ; shown: 3, it stays away, if it was two columns wide
        bit 7,(iy+0)
        jr nz,m7xp71
        ld a,(iy+1)
        cp 4
        ld a,3
        jr nc,m7xp71
        ld a,(iy+3)             ; three wide: two from now on, its fourth frame's five entries in the place of its own
        cp 5
        ld a,3
        jr c,m7xp71
        ld (iy+0),081h
        ld b,(iy+3)
        ld l,(iy+2)
        call m7_hid
        ld a,(nsat)
        push af
        ld a,(iy+2)
        ld (nsat),a
        ld bc,M4_EXPL+18
        ld l,(ix+EX4_X)
        ld h,(ix+EX4_X+1)
        ld e,(ix+EX4_Y)
        ld d,(ix+EX4_Y+1)
        push ix
        push iy
        call M4_OBJ
        pop iy
        pop ix
        pop af
        ld (nsat),a
        jp m7xp10               ; (asked again)
m7xp71: ld (iy+0),a
        ld a,(iy+1)
        dec a
        jr nz,m7xp72
        ld hl,m7_xf
        dec (hl)
m7xp72: ld b,(iy+3)
        ld l,(iy+2)
        call m7_hid
m7xp9:  ld de,EX4_L
        add ix,de
        ld de,4
        add iy,de
        pop bc
        dec b
        jp nz,m7xp1
        ret
m7_hid: ld h,0                  ; B entries from the one numbered L on hidden, off the lines' counts
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
m7xp8:  push bc
        ld a,(hl)
        inc a                   ; its first line
        ld (hl),0E0h
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),010h
        inc hl
        ld e,a
        ld d,LINECNT/256
        ld b,16
m7xp81: ld a,e
        cp 212
        jr nc,m7xp82
        ld a,(de)
        dec a
        ld (de),a
m7xp82: inc e
        djnz m7xp81
        pop bc
        djnz m7xp8
        ret

; an explosion's columns over its frames: 3 from 47 lines over its place to its own in frame 2, 2 and 1 in the others. What may stand at
; most on every fourth line of its life, as it is first shown: 0 others begin with it and grow too; 1 it begins alone; 2 in its second
; frame; 3 later, or shown before
m7_xl0: db 10,10,14,14,14,14,14,14,14,14,12,12,14,16,0
m7_xl1: db 13,13,15,15,15,15,15,15,15,15,14,14,15,16,0
m7_xl2: db 16,16,16,16,16,16,16,16,16,16,16,16,14,15,0
m7_xl3: db 16,16,16,16,16,16,16,16,16,16,16,16,16,16,0

; a line past 16 where the crews, the arms and the claws are: his shots on it give way, then the enemies' bullets (a shot goes on a cell
; or more a picture: one picture without it is not seen; the still vehicle's arm or claw, or a man, the table's last, would blink)
m7_shy: ld hl,LINECNT+96
        ld b,48
m7sy1:  ld a,(hl)
        cp 17
        jr nc,m7sy2
        inc l
        djnz m7sy1
        ret
m7sy2:  push hl                 ; C = his first shot's entry: list 4 before them is the explosions' and HELP's
        ld a,(m7_b0)
        ld c,a
        ld hl,M7_XS+3
        ld de,4
        ld b,EX4_N
m7sy3:  ld a,(hl)
        add a,c
        ld c,a
        add hl,de
        djnz m7sy3
        call m7_hlp
        pop hl                  ; L = the line
m7sy4:  ld a,(g_ebe)            ; (past the enemies' bullets, which come after his shots: jy9, before a man does, as on the street)
        dec a
        sub c
        ret c                   ; (none is left)
        ex de,hl
        ld l,c
        inc c
        ld h,0
        add hl,hl
        add hl,hl
        ld a,SATBUF&255
        add a,l
        ld l,a
        ld a,SATBUF/256
        adc a,h
        ld h,a
        ld a,(hl)
        inc a                   ; its first line
        ex de,hl
        ld d,a
        ld a,l
        sub d
        cp 16
        jr nc,m7sy4
        push hl
        ld l,c
        dec l
        ld b,1
        push bc
        call m7_hid
        pop bc
        pop hl
        ld a,(hl)
        cp 17
        jr nc,m7sy4
        jr m7_shy               ; (the lines after it)
m7_hlp: ld a,(h_rec)            ; C past HELP's six, if it is drawn (msx/v9k/v9r4.asm m4_l4's tests; the arena shows it whole: the
        inc a                   ; hostage stands at 2016)
        ret nz
        ld ix,H_BLK
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+en_type-en_on)
        cp 004h
        ret nz
        ld a,(ix+en_land-en_on)
        or a
        ret z
        ld a,c
        add a,6
        ld c,a
        ret

; --- RoboCop and what stands in front of the grenades: the riders, the crews, the boom's tip; CY: he is drawn
m7_rob: ld a,(ED_PH)
        cp 2
        ccf
        ret nc                  ; (before the vehicles: the picture's own)
        call m7_xbk
        ld a,(M4_AR)            ; (no arena yet, a sniper alive: the vehicles as sprites over the street)
        or a
        call z,m7_dcs
        call m7_pmp
        ld a,(r_state)          ; held by a claw: his legs and the struggle's torso
        cp 3
        jr nz,m7r1
        ld a,(r_body)
        cp 01Ch
        jr nz,m7r1
        ld a,(r_invul)          ; (a new life's ticks: not drawn in every other picture, as m4_robo)
        or a
        jr z,m7r0
        ld a,(v9_npic)
        rrca
        jr c,m7r2
m7r0:   call m7_hld
        jr m7r2
m7r1:   call X31_obj_robo       ; (msx/v9k/v9r4.asm m4_robo)
m7r2:   ld ix,R_BLK+3*SL_LEN    ; the left one's riders
        call m7_rid
        ld ix,R_BLK+2*SL_LEN
        call m7_rid
m7r22:  ld a,(nsat)             ; the right one's, behind layer A when the left one is there
        push af
        ld ix,R_BLK+SL_LEN
        call m7_rid
        ld ix,R_BLK
        call m7_rid
        pop af
        ld c,a
        ld a,(m7_mv)
        dec a
        call z,m7_bhd
        ld a,(m7_mv)            ; layer A's vehicle's crew
        cp 2
        jr nc,m7r3
        ld e,a
        ld ix,G0
        or a
        jr z,m7r25
        ld ix,G1
m7r25:  ld a,(nsat)
        ld (m7_ur),a
        call m7_crw
m7r3:   ld a,(nsat)             ; the grenades' entries from here
        ld (m7_g0),a
        scf
        ret
m7_crw: ld hl,M4_RIDER          ; layer A's vehicle's crew (IX, E the facing), the boom's tip
        call m7_vob
        jp m7_tip
m7_dcs: ld a,0FFh
        ld (m7_mv),a
        ld hl,m7_md0
        ld ix,G0
        call m7dc1
        inc hl
        ld ix,G1
m7dc1:  ld a,(ix+GON)
        dec a
        cp 2
        ld a,0
        jr nc,m7dc2
        ld a,4
m7dc2:  ld (hl),a
        ret

m7_rid: ld a,(ix+0)             ; IX = a rider's block: as any thrower (msx/v9k/v9r4.asm m4_walk's tests)
        or a
        ret z
        ld a,(ix+en_hid-en_on)
        or a
        ret nz
        jp X31_os_vis

m7_vob: ld d,0                  ; the object HL + E at the vehicle IX's place, in its flash's green
        add hl,de
        ld b,h
        ld c,l
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        ld de,M7_VY
        call m7_flg
        jp nz,M4_OBJ
        jp M4_OBJG

; RoboCop held: his hit's count runs as in every picture (m4_robo's orb_hurt)
m7_hld: call X31_orb_hurt
        cp 5                    ; (his legs and his torso: msx/v9k/v9r4.asm m4r_g)
        sbc a,a
        inc a
        ld (G_ON),a
        ld a,(ST3_W)            ; the windows won, 0-2 (FFh: his death asked); the torso a line lower on walk phases with bit 1
        cp 3
        jr c,m7h1
        xor a
m7h1:   ld c,a                  ; (jy9) caught crouching (player_frames_st3: $FFB244 4): his legs $1D, the torso 11 lines lower
        ld a,(r_dir)
        cp 4
        ld a,c
        jr nz,m7h2
        add a,6
        jr m7h3
m7h2:   add a,a
        ld c,a
        ld a,(r_walk)
        and 2
        rrca
        or c
m7h3:   ld c,a
        ld b,0
        ld hl,M4_HELD
        add hl,bc
        ld b,h
        ld c,l
        ld hl,(rx)
        ld de,(ry)
        call M4_OBJ
        xor a
        ld (G_ON),a
        ret

; --- the grenades and layer A's vehicle: the arcade draws them behind its body and before its arm. m7_tip: before they are drawn
; (the picture's m4_gren), the boom's tip for those that pass between it and the rod; m7_grd: after, the bit of the others
m7_tip: ld a,(m7_mv)
        cp 2
        ret nc
        or a
        ld hl,(G0+GX)
        ld de,-M7_CX-47
        jr z,m7p1
        ld hl,(G1+GX)
        ld de,-M7_CX+48
m7p1:   add hl,de
        ld (m7_vx),hl
        ld iy,eb_tab
        ld b,EB_N
m7p2:   push bc
        call m7_grn
        call c,m7_gru
        pop bc
        cp 2
        jr z,m7p4
m7p3:   ld de,EB_LEN
        add iy,de
        djnz m7p2
        ret
m7p4:   ld de,9                 ; (nearer the tip than a sprite's width: s from -9)
        add hl,de
        bit 7,h
        jr nz,m7p3
        ld a,(m7_mv)
        ld e,a
        ld ix,G0
        or a
        jr z,m7p5
        ld ix,G1
m7p5:   ld hl,M4_TIP
        jp m7_vob
m7_grn: ld a,(iy+0)             ; IY = a bullet: CY a grenade that m4_gren draws, HL, DE = its place on the window; else A = 0
        or a
        ret z
        ld c,a
        ld a,(iy+1)
        sub 16
        cp 4
        ld a,0
        ret nc
        ld a,(iy+12)
        or a
        jr z,m7g1
        ld a,c
        cp 6
        ld a,0
        jr z,m7g1
        or a
        ret
m7g1:   ld l,(iy+3)
        ld h,(iy+4)
        ld de,-M7_CX
        add hl,de
        ex de,hl
        ld l,(iy+6)
        ld h,(iy+7)
        ld bc,7-M7_CY
        add hl,bc
        ex de,hl
        scf
        ret
m7_gru: push de                 ; HL, DE = a grenade's place on the window: HL = s, A = 0 behind layer A, 1 before it, 2 with the tip
        ld de,(m7_vx)
        ld a,(m7_mv)
        or a
        jr z,m7u1
        ex de,hl
m7u1:   or a
        sbc hl,de
        pop de
        ld a,d
        or a
        jr nz,m7u9
        ld a,e
        sub 46
        jr c,m7u9
        cp 43
        ld c,19
        jr c,m7u4
        ld d,a
        sub 11                  ; the body's lines y - 13 to y - 2, by eights: its front edge there
        rrca
        rrca
        rrca
        and 31
        cp 18
        jr nc,m7u9
        ld b,a
        ld a,d
        rrca
        rrca
        rrca
        and 31
        sub b
        ld e,a                  ; E = the rows past the first
        ld a,b
        push hl
        ld hl,m4_vfront
        add a,l
        ld l,a
        adc a,h
        sub l
        ld h,a
        ld c,(hl)
        ld a,17
        sub b
        cp e
        jr nc,m7u2
        ld e,a
m7u2:   ld a,e
        or a
        jr z,m7u3
        inc hl
        dec e
        ld a,(hl)
        cp c
        jr nc,m7u2
        ld c,a
        jr m7u2
m7u3:   pop hl
        ld a,c
        sub 6
        ld c,a
        jp p,m7u5
        ld c,0                  ; (s + 6 < 0 to 5: no grenade is so far in front at these lines)
m7u5:   call m7u6
        ld a,1
        ret c
        dec a
        ret
m7u4:   call m7u6
        ld a,2
        ret c
        xor a
        ret
m7u9:   ld a,1
        ret
m7u6:   ld a,h                  ; CY: HL (signed) < C
        rla
        ret c
        ld a,h
        or a
        ret nz
        ld a,l
        cp c
        ret
        include "T4_m4_vfront.inc"
m7_grd: ld a,(m7_g0)            ; the grenades' entries, m7_g0 to nsat - 1
        ld c,a
        ld a,(nsat)
        sub c
        ret z
        ld b,a
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        push hl
        pop iy
m7gd1:  push bc
        ld l,(iy+0)             ; y - 1
        ld h,0
        ld a,l
        cp 240
        jr c,m7gd2
        dec h
m7gd2:  ld de,16                ; (the cell from (x - 7, y - 15))
        add hl,de
        ex de,hl
        ld l,(iy+2)
        ld a,(iy+3)
        and 3
        ld h,a
        jr z,m7gd3
        ld h,0FFh
m7gd3:  ld bc,7
        add hl,bc
        call m7_gru
        or a
        jr nz,m7gd4
        set 5,(iy+3)
m7gd4:  ld de,4
        add iy,de
        pop bc
        djnz m7gd1
        ret

; --- list 3's end: the vehicles that no layer shows; the covering cells' room of the one at its rest. From layer A's on, all that
; follows goes behind it
m7_l3:  ld a,(ED_PH)
        cp 2
        ret c
        xor a
        ld (m7_cvn),a
        call m7_pmp
        ld a,(m7_mv)
        cp 2
        call c,m7_grd
        ld a,(nsat)             ; (the two vehicles never meet: the left one's parts as if behind the right one's too)
        ld (m7_beh),a
        ld a,(m7_md1)
        ld ix,G1
        ld e,2
        call m7_v3
        ld a,(m7_md0)
        ld ix,G0
        ld e,0
        call m7_v3
        jp m7_pmp
m7_v3:  cp 4                    ; A = the mode, IX, E = 2 x the facing
        jr z,m7v1
        cp 2
        ret c
        jr nz,m7v2
        call m7_flg
        jr z,m7v1
        push de                 ; at its rest in layer B: its crew, then its covering cells
        srl e
        ld hl,M4_RIDER
        call m7_vob
        pop de
        jr m7_cvr
m7v2:   srl e                   ; dying in layer B: its crew; what comes after this in the list stands behind it (m7_cvd)
        ld hl,M4_RIDER
        call m7_vob
        ld a,(nsat)
        ld (m7_cvi),a
        ld a,0FFh
        ld (m7_cvn),a
        ret
m7v1:   ld a,(ix+GTRK)          ; whole, as sprites: in the entrance, or its flash over layer B's
        dec a
        and 1
        or e
        ld e,a
        ld hl,M4_VEH
        jp m7_vob
m7_cvr: ld a,(ix+GTRK)          ; the covering cells: hidden entries for all of them, their places on the window by the page 0 loop
        dec a
        and 1
        or e
        ld e,a
        ld a,(m7_cvk)
        cp e
        jr z,m7c3
        ld a,e
        ld (m7_cvk),a
        add a,a
        ld l,a
        ld h,0
        ld de,m7_cvs
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld b,(hl)
        inc hl
        ld (m7_cva),hl
        ld de,M7_CVT
        ld a,b
        ld (m7_cvc),a
m7c1:   ld a,(hl)               ; (x - 1792, y - 420: a byte each)
        ld (de),a
        inc hl
        inc hl
        inc de
        ld a,(hl)
        sub M7_CY & 0FFh
        ld (de),a
        inc de
        inc hl
        inc hl
        inc hl
        inc hl
        djnz m7c1
m7c3:   ld a,(m7_cvc)
        ld b,a
        ld a,(nsat)
        ld c,a
        add a,b
        cp 120
        ret nc                  ; (no room in the table)
        ld (nsat),a
        ld a,b
        ld (m7_cvn),a
        ld a,c
        ld (m7_cvi),a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
m7c4:   ld (hl),0E0h
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),010h
        inc hl
        djnz m7c4
        ret
m7_cvs: dw m4_vcov00, m4_vcov01, m4_vcov10, m4_vcov11
        include "T4_m4_vcov00.inc"
        include "T4_m4_vcov01.inc"
        include "T4_m4_vcov10.inc"
        include "T4_m4_vcov11.inc"
        if M7_CX & 0FFh
        error "msx/v9k/v9boss4.asm: the covering cells' x as a byte wants the camera on a multiple of 256"
        endif

; --- list 2: the arms that no layer shows, then (before the crowd: the arcade's later slots) the claws, the left one's first
m7_l2:  ld a,(ED_PH)
        cp 2
        ret c
        call m7_pmp
        ld hl,m7_arm
        ld bc,m7_ua
        call m7l21
        ld hl,m7_cls
        ld bc,m7_uc
m7l21:  push bc
        push hl
        ld a,(m7_md1)
        ld ix,G1
        ld e,1
        call m7l22
        pop hl
        pop bc
        ld a,(m7_md0)
        ld ix,G0
        ld e,0
m7l22:  cp 1                    ; layer A's: its entries noted, the first one and the end (m7_unf)
        jr nz,m7l23
        ld a,(nsat)
        ld (bc),a
        inc bc
        push bc
        ld a,1
        call m7l23
        pop bc
        ld a,(nsat)
        ld (bc),a
        ret
m7l23:  jp (hl)
m7_cls: call m7_spr             ; its claws: the second one in front
        ret z
        ld iy,C0+CL_LEN
        ld d,1
        push de
        call m7_clw
        pop de
        ld d,0
        ld iy,C0
m7_clw: push de
        push ix
        pop bc
        add iy,bc
        bit 0,(iy+0)
        jr z,m7cw9
        call m7_clf
        call m7_cdx
        ld e,(ix+GX)
        ld d,(ix+GX+1)
        add hl,de
        push hl
        ld l,(ix+AY)
        ld h,(ix+AY+1)
        ld de,16
        add hl,de
        ex de,hl
        pop hl
        call m7_grc
m7cw9:  pop de
        ret
m7_grc: call m7_flg             ; (jy9) its arm's or a claw's object: in green too in a hit's second tick (GFL 1), as the arcade's $23 and
        jp nz,M4_OBJ            ; $24, which take their vehicle's flash a tick after it
        ld a,(ix+GFL)
        dec a
        jp nz,M4_OBJ
        jp M4_OBJG
m7_cdx: ld l,(iy+CDX)           ; (jy9) HL = claw IY's place from its vehicle's x (IX), with what the two fractions carry: the arcade's
        ld h,(iy+CDX+1)         ; claws have an x of their own in 16.16 (2035.5 - 33.5: 2002, not 2035 - 34); A spent
        ld a,(ix+GXF)
        add a,(iy+CXF)
        ret nc
        inc hl
        ret
m7_clf: call m7_cdx             ; claw IY (E the facing, D which): BC = its object: M4_CLAWF where m4_clawf holds its place from the
        ld bc,48                ; arm's x (one column of sprites), else M4_CLAW; plus 2 x the facing + which
        bit 0,e
        jr z,m7cw1
        ld bc,-48
m7cw1:  add hl,bc
        ld a,e
        add a,a
        add a,d
        ld e,a
        ld d,0
        ex de,hl
        push hl
        add hl,hl
        ld bc,m4_clawf
        add hl,bc
        ld a,e
        rla
        sbc a,a
        cp d                    ; (a byte with its sign: D 0 or FFh)
        ld bc,M4_CLAW
        jr nz,m7cw2
        ld a,e
        sub (hl)
        rla
        jr c,m7cw2
        inc hl
        ld a,(hl)
        sub e
        rla
        jr c,m7cw2
        ld bc,M4_CLAWF
m7cw2:  pop hl
        add hl,bc
        ld b,h
        ld c,l
        ret
m7_spr: or a                    ; NZ: the claws of the vehicle of mode A are sprites; A = 1: its arm too
        ret z
        cp 2
        ld a,1
        jr nc,m7sp1
        ld a,(m7_as)
m7sp1:  or a
        ret
m7_arm: call m7_spr
        ret z
        dec a
        ret nz
        bit 0,(ix+AON)
        ret z
        ld hl,M4_ARM
        ld d,0
        add hl,de
        ld b,h
        ld c,l
        ld a,e
        or a
        ld de,-48
        jr z,m7am1
        ld de,48
m7am1:  ld l,(ix+GX)
        ld h,(ix+GX+1)
        add hl,de
        ld e,(ix+AY)
        ld d,(ix+AY+1)
        jp m7_grc

; --- the list is whole: the covering cells that something behind the still vehicle touches; behind layer A what stands there; the
; commands left
m7_end: ld a,(ED_PH)
        cp 2
        ret c
        call m7_unf
        call m7_xpl
        ld a,(m7_cvn)
        or a
        call nz,m7_cv0
        call m7_shy
        ld a,(m7_mv)
        cp 2
        jr nc,m7n1
        ld a,(m7_beh)
        ld c,a
        call m7_bhd
m7n1:   ld a,(AR_BOX)           ; the talk's box stands before the play (the arcade's text layer), behind the HUD
        or a
        jr z,m7n2
        ld a,(m7_b0)
        ld c,a
        call m7_bhd
m7n2:   jp m7_fls
; layer A's flash, now that the list is whole: its lines past 16 (96 to 191) by more than M7_FTL columns in all: taken back: its crew
; and the boom's tip in their colours, the layer's picture with the arm and the claws, their sprites hidden
m7_unf: ld a,(m7_r13)
        cp P4_R13+2
        ret nz
        ld hl,LINECNT+96
        ld bc,96*256+M7_FTL
m7uf1:  ld a,(hl)
        sub 17
        jr c,m7uf2
        ld e,a
        ld a,c
        scf
        sbc a,e
        ld c,a
        jr c,m7uf3
m7uf2:  inc l
        djnz m7uf1
        ret
m7uf3:  ld a,(m7_mv)
        ld e,a
        ld d,0
        ld ix,G0
        or a
        jr z,m7uf4
        ld ix,G1
m7uf4:  ld a,(m7_uk)            ; 3 if the copy on the screen is green
        call m7_krp
        ld a,(hl)
        rra
        rra
        and 1
        or 2
        ld hl,m7_fd
        add hl,de
        ld (hl),a
        ld a,(nsat)
        push af
        ld hl,(m7_ur)           ; the crew's entries up to the grenades'
        ld a,(m7_g0)
        call m7_uh
        ld a,(m7_ur)
        ld (nsat),a
        ld a,(m7_mv)
        ld e,a
        call m7_crw
        pop af
        ld (nsat),a
        ld a,(m7_uk)            ; the copy that is on the screen
        ld (m7_cp),a
        call m7_lya
        ld a,(m7_as)            ; (held: the claws stay sprites; no height of the arm's in the layer: it too)
        dec a
        ret z
        push af
        ld hl,(m7_ua)
        ld a,h
        call m7_uh
        pop af
        ret p
        ld hl,(m7_uc)
        ld a,h
m7_uh:  sub l                   ; the entries from L to A - 1 hidden
        ret z
        ld b,a
        jp m7_hid
m7_cv0: inc a
        jp z,m7_cvd
        dec a
m7_cov: ld b,a                  ; B = the cells
        ld a,(m7_cvi)
        ld c,a                  ; C = their first entry
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF+1
        add hl,de
        ld (m7_cve),hl          ; (the loop's marks: the entries' second bytes)
        push bc
        ld a,c
        add a,b
        ld c,a                  ; the entries behind: C on
        xor a
        ld (m7_cvf),a
        ld a,(nsat)
        sub c
        call nz,m7_cvp
        pop bc
        ld a,(m7_cvf)
        or a
        ret z                   ; (none was near it)
        ld hl,(m7_cva)
        ld a,(nsat)
        push af
m7o1:   push bc                 ; those marked: drawn in their entries
        push hl
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF+1
        add hl,de
        ld a,(hl)
        pop hl
        or a
        jr z,m7o2
        push hl
        ld a,c
        ld (nsat),a
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        pop hl
        call M4_OBJ
        pop hl
m7o2:   ld de,6
        add hl,de
        pop bc
        inc c
        djnz m7o1
        pop af
        ld (nsat),a
        ret

m7_cvp: ld b,a                  ; A entries from C on: each one near the still vehicle against the cells (m7_cvl)
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
m7cp1:  push bc
        ld a,(hl)               ; its y - 1
        inc hl
        inc hl
        ld e,(hl)               ; its x
        inc hl
        ld d,(hl)
        inc hl
        push hl
        cp 0E0h
        jr z,m7cp9
        inc a
        ld c,a
        ld a,(m7_cvk)           ; (0, 1 the right one's, 2, 3 the left one's)
        and 2
        ld a,d
        jr nz,m7cp3
        and 3                   ; the right one's cells: x 189 on
        jr nz,m7cp9
        ld a,e
        cp 189-15
        jr c,m7cp9
        jr m7cp4
m7cp3:  and 3                   ; the left one's: x 0 to 32
        ld a,e
        jr z,m7cp5
        cp 241
        jr c,m7cp9
        jr m7cp4
m7cp5:  cp 32+16
        jr nc,m7cp9
m7cp4:  ld a,(m7_cvn)
        ld b,a
        ld (m7_cvf),a
        ld a,e
        ld (m7_cvx+1),a
        ld hl,(m7_cve)
        ex de,hl
        ld hl,M7_CVT
        call m7_cvl
m7cp9:  pop hl
        pop bc
        djnz m7cp1
        ret

; --- the vehicle that dies in layer B: what the arcade draws behind it (an enemy) would stand before it. The pieces of its whole
; picture (M4_VEH) that an entry after its crew's (m7_cvi on) touches go into the table before those entries. Nothing after this
; looks for an entry by its place but m7_beh's marks, which want them all
m7dt:   ld a,(hl)               ; (in page 0: M7_LP) B entries at HL: CY: one of them touches the cell at x E, line D + 1
        sub d
        add a,15
        cp 31
        inc hl
        inc hl
        jr nc,m7dt1
        ld a,(hl)
        sub e
        add a,15
        cp 31
        ret c
m7dt1:  inc hl
        inc hl
        djnz m7dt
        or a
        ret
m7dt_e:
M7_LP:     equ M4_LE+17h        ; the loop there (m7_rw's 36 bytes and the 37 free ones after it: checked there),
M7_LS:     equ M7_LP+23         ; then the pieces touched, a byte each
        if (m7dt_e-m7dt != 23) | (M7_LS+39 > M7_UM) | (M7_UM+8 > 1C60h)
        error "msx/v9k/v9boss4.asm: the dying vehicle's pieces past 1C5Fh"
        endif
m7_cvd: ld ix,G0
        ld a,(m7_cv)
        or a
        jr z,m7d10
        ld ix,G1
m7d10:  ld a,(M4_L1)            ; (m4_walk's list) an enemy within 136 of its x, or nothing is there
        or a
        ret z
        ld b,a
        ld iy,M4_L1+1
m7d11:  ld l,(iy+0)
        ld h,(iy+1)
        inc iy
        inc iy
        ld de,en_x-en_on
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld e,(ix+GX)
        ld d,(ix+GX+1)
        or a
        sbc hl,de
        ld de,136
        add hl,de
        ld de,273
        or a
        sbc hl,de
        jr c,m7d12
        djnz m7d11
        ret
m7d12:  ld a,(m7_cvi)           ; the entries behind it: m7_cve their place, m7_tmp their number
        ld c,a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        ld (m7_cve),hl
        ld a,(nsat)
        sub c
        ret z
        ld (m7_tmp),a
        ld hl,m7dt
        ld de,M7_LP
        ld bc,m7dt_e-m7dt
        ldir
        ld a,(ix+GTRK)          ; its record: B pieces from HL on
        dec a
        and 1
        ld e,a
        ld a,(m7_cv)
        add a,a
        or e
        ld e,a
        ld d,0
        ld hl,M4_VEH
        add hl,de
        call m7_rcd
        ld b,(hl)
        inc hl
        ld (m7_vx),hl
        ld c,0
        ld iy,M7_LS
m7d13:  push bc                 ; piece C: E = its x on the window, D = its line - 1, as the table has them
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        push hl
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        add hl,de
        ld de,15-M7_CX
        add hl,de
        ld a,h
        or a
        jr z,m7d14
        dec a
        jr nz,m7d15             ; (off the window)
        ld a,l
        cp 15
        jr nc,m7d15
m7d14:  ld a,l
        sub 15
        ld e,a
        pop hl
        push hl
        ld a,(hl)
        add a,(M7_VY-M7_CY-1) & 0FFh
        ld d,a
        ld hl,(m7_cve)
        ld a,(m7_tmp)
        ld b,a
        call M7_LP
        jr nc,m7d15
        pop hl
        pop bc
        ld (iy+0),c
        inc iy
        jr m7d16
m7d15:  pop hl
        pop bc
m7d16:  inc hl
        inc c
        djnz m7d13
        push iy
        pop hl
        ld de,M7_LS
        or a
        sbc hl,de
        ret z                   ; (none)
        ld b,l                  ; B = how many, the table's 125 at most
        ld a,(nsat)
        ld c,a
        ld a,125
        sub c
        ret z
        cp b
        jr nc,m7d17
        ld b,a
m7d17:  ld a,c
        add a,b
        ld (m7_g0),a            ; (the table's new length)
        push bc                 ; the entries behind it B places on
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF-1
        add hl,de
        ld a,b
        add a,a
        add a,a
        ld e,a                  ; (4 x 39: a byte)
        ld d,0
        push hl
        add hl,de
        ex de,hl
        ld hl,(m7_tmp)
        ld h,0
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l
        pop hl
        lddr
        ld l,(ix+GX)
        ld h,(ix+GX+1)
        ld de,M7_VY
        call X31_anchor
        pop bc
        ld iy,M7_LS
        ld a,(m7_cvi)
m7d18:  push bc                 ; the pieces, each in its entry (hidden, if the cells' slots are all taken)
        push af
        ld (nsat),a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        ld (hl),0E0h
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),010h
        ld l,(iy+0)
        inc iy
        ld h,0
        add hl,hl
        add hl,hl
        ld de,(m7_vx)
        add hl,de
        ld b,1
        call X31_pr_1
        pop af
        inc a
        pop bc
        djnz m7d18
        ld a,(m7_g0)
        ld (nsat),a
        ret
m7_rcd: call m7rc1              ; HL = an object's number: HL = its record, as page 0's ent_rec and pic_rec find it (their operands:
        ld a,(X31_mp_ent+1)     ; map 4's banks), its bank at 8000h and in recb
        call m7rc2
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        call m7rc3
        ld a,(X31_mp_idx+1)
        call m7rc2
        ld c,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,(X31_mp_rcb+1)
        add a,c
        ld (X31_recb),a
        ex de,hl
        jp map8
m7rc1:  add hl,hl
m7rc3:  ld a,h
        rlca
        rlca
        rlca
        and 7
        ld c,a
        ret
m7rc2:  add a,c
        call map8
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        ret

m7_vbl: ld hl,m7_r13            ; (the interrupt, in the blank, a nested one's swap may come: each run of registers is whole) R#13;
        ld b,(hl)               ; bit 7: the talk's two pens too, bit 6: its text's row
        inc hl
        ld a,b
        and 0Fh
        ld (hl),a
        ld c,a
        ld a,13
        di
        out (V9_SEL),a
        ld a,c
        out (V9_REG),a
        ei
        push bc
        bit 7,b
        call nz,m7_pen
        pop bc
        bit 6,b
        jp nz,m7_txt5
        ret
m7_pen: ld hl,m7_tkp            ; the two entries in the runs that every blank writes (SWRAM: the scene's entries, msx/v9k/v9ovf.asm
        ld de,M7_SWW            ; scn_apply) and in the palette now (this blank's runs may be written already)
        call m7_pe1
        ld de,M7_SWK
m7_pe1: ld a,14                 ; R#14: the entry x 4
        di
        out (V9_SEL),a
        ld a,(hl)
        inc hl
        out (V9_REG),a
        push hl
        ld bc,3*256+V9_PALP
        otir
        pop hl
        ld bc,3
        ldir
        ei
        ret
M7_SWW:    equ SWRAM+3+3*(M7_TKW-3)    ; entry M7_TKW in the blank's run of the scene's entries 3-15 (tools/v9k's V9_SW_...: tests/test_jy7.py)
M7_SWK:    equ SWRAM+44+3*(M7_TKK-1)   ; entry M7_TKK in its run of entries 1 and 2
m7_tkp: db 4*M7_TKW, 28,28,28
        db 4*M7_TKK, 0,0,0

; --- page 0's pieces (msx/v9k/v9lay4.inc)
m7_lk3: dw H4_L3, 3
        db 0C3h
        dw M4_R7
        dw 0
m7_lk1: dw H4_L1, 3
        db 0C3h
        dw M4_R7+3
        dw 0
m7_lkr: dw H4_RND, 3
        db 0C3h
        dw M4_R7+6
        dw 0
m7_ovl:
        dw H4_CAM, 3
        db 0C3h
        dw m7p_cam
        dw H4_TXT, 3
        db 0C3h
        dw m7p_txt
        dw H4_ROB, 3
        db 0C3h
        dw m7p_rob
        dw H4_L2, 3
        db 0C3h
        dw m7p_l2
        dw H4_END, 3
        db 0C3h
        dw m7p_end
        dw H4_VBL, 3
        db 0C3h
        dw m7p_vbl
        dw M4_R7, m7a_e-m7a_s
m7a_o:  org M4_R7
m7a_s:  jp m7p_l3               ; after jy6's H4_L3, H4_L1, H4_RND
        ret
        nop
        nop
m7p_rnd:                        ; the round's set-up (the interrupts off; a new life has none: the arena stays)
        xor a
        ld (m7_ld),a
        ld (m7_bd),a
        ld (m7_cs),a
        ld (m7_r13),a
        ld (m7_r13s),a
        inc a
        ld (m7_cp),a
        sub 2
        ld (m7_qf),a
        ld (m7_qf+1),a
        ld (m7_kr),a
        ld (m7_kr+4),a
        ld a,13
        out (V9_SEL),a
        ld a,P4_R13
        out (V9_REG),a
        ret
m7p_cam: ld hl,m7_cam
        jr m7p_go
m7p_rob: ld hl,m7_rob
        jr m7p_go
m7p_txt: ld hl,m7_txt
        jr m7p_go
m7p_l3: ld hl,m7_l3
        jr m7p_go
m7p_l2: ld hl,m7_l2
        jr m7p_go
m7p_end: call m7_oe
        ld hl,m7_end
m7p_go: ld a,(ED_PH)
        or a
        ret z                   ; (NC)
        ld a,FAR39_BANK
        jp fx_far
m7p_vbl: call m7_ov
        ld hl,m7_r13            ; the blank of a new picture: R#13 as it wants it
        ld a,(hl)
        inc hl
        cp (hl)
        ret z
        ld hl,m7_vbl
        jr m7p_go

m7_oe:  ret                     ; (m7_set) what H4_END and H4_VBL held
        nop
        nop
m7_ov:  ret
        nop
        nop

m7_slc: ld b,128                ; a kilobyte of segment D from HL to the V9990's port, 8 bytes a turn (as m7_cmd's parts: the interrupts
m7pl1:  push bc                 ; never off for long)
        ld a,d
        ld e,1
        ld bc,8*256+V9_VRAM
        di
        call M4O1
        ei
        pop bc
        djnz m7pl1
        ret
m7_rct: push bc                 ; B rows of C bytes of names from HL to DE
        ld a,7
        call r0_wadr
        ld b,c
        ld c,V9_VRAM
        otir
        call m7_nxt
        pop bc
        djnz m7_rct
        ret
m7_nxt: ld a,e                  ; DE = the same column a row down, in its layer's table
        add a,128
        ld e,a
        ld a,d
        adc a,0
        and 1Fh
m7_top: or 0C0h
        ld d,a
        ret
m7_str: ld b,23                 ; the arm's strip: HL = its rows' numbers, DE = its names' place
m7ps1:  push bc
        push hl
        ld a,7
        call r0_wadr
        ld l,(hl)
        inc l
        jr z,m7ps2
        dec l
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
m7_rwb: ld bc,0
        add hl,bc
        ld bc,16*256+V9_VRAM
        otir
        jr m7ps4
m7ps2:  ld hl,(m7_bxn)          ; (the box's next row)
        ld b,8
m7ps3:  ld a,l
        out (V9_VRAM),a
        ld a,h
        out (V9_VRAM),a
        inc hl
        djnz m7ps3
        ld bc,32-8
        add hl,bc
        ld (m7_bxn),hl
m7ps4:  call m7_nxt
        pop hl
        inc hl
        pop bc
        djnz m7ps1
        ret
m7_cmd: ld a,32                 ; HL = a command's 21 bytes, in three parts (a band's interrupt is never held up a third of a line:
        call m7cm1              ; past 0.36 its colours come a line late; the last command over: the caller's wait)
        ld a,39
        call m7cm1
        ld a,46
m7cm1:  ld bc,7*256+V9_REG
        di
        out (V9_SEL),a
        otir
        ei
        ret
m7_fls: ld a,(m7_qn)            ; the commands left, each when the last one is over
        or a
        ret z
        call r0_cewait
        call m7pm1
        jr m7_fls
m7_pmp: ld a,(m7_qn)            ; the next command, if the last one is over
        or a
        ret z
        in a,(V9_STAT)
        rrca
        ret c
m7pm1:  ld hl,m7_qn
        dec (hl)
        ld hl,(m7_qp)
        ld de,M7_CB
        ldi                     ; SX
        inc de
        call m7pm2              ; SY
        ldi                     ; DX
        inc de
        call m7pm2              ; DY
        ldi                     ; NX
        inc de
        ldi                     ; NY
        ld a,(hl)
        inc hl
        ld (m7_qp),hl
        or a                    ; 0: cleared (LMMV, the source), 1: a copy, its empty pixels left out (LMMM, TP)
        ld hl,0200Ch
        jr z,m7pm3
        ld hl,0401Ch
m7pm3:  ld a,l
        ld (M7_CB+13),a
        ld a,h
        ld (M7_CB+20),a
        ld hl,M7_CB
        jr m7_cmd
m7pm2:  ld a,(hl)
        inc hl
        add a,M7_SHA & 0FFh
        ld (de),a
        inc de
        ld a,M7_SHA/256
        adc a,0
        ld (de),a
        inc de
        ret
m7_bhd: ld a,(nsat)             ; the entries from C on behind layer A
        sub c
        ret z
        ret c
        ld b,a
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF+3
        add hl,de
        ld de,4
m7pb1:  set 5,(hl)
        add hl,de
        djnz m7pb1
        ret
m7_cvl: ld a,(hl)               ; B cells (x, y) at HL against the entry at x = m7_cvx's, y = C: DE -> the marks, 4 on a cell
        inc hl
m7_cvx: sub 0
        add a,15
        cp 31
        jr nc,m7pc1
        ld a,(hl)
        sub c
        add a,15
        cp 31
        jr nc,m7pc1
        ld a,1
        ld (de),a
m7pc1:  inc hl
        inc de
        inc de
        inc de
        inc de
        djnz m7_cvl
        ret
m7_ld:  db 0                    ; the load: slices done (M7_LDN: all)
m7_bd:  db 0                    ; layer A's bands that hold the arena's names alone (bits 0, 1)
m7_cp:  db 1                    ; the copy shown (1 before the arena: its first picture goes into copy 0's rows, off the street's view)
m7_mv:  db 0FFh                 ; the vehicle in layer A
m7_md0: db 0                    ; the vehicles' modes
m7_md1: db 0
m7_as:  db 0                    ; layer A's vehicle: 1 its arm and claws are sprites, 2 the claws alone
m7_cs:  db 0                    ; the dying one's picture in layer B: its steps done
m7_cv:  db 0                    ; which
m7_qt:  db 0                    ; the quarter shown
m7_qf:  db 0FFh, 0FFh           ; the still vehicles' frames in quarters 1, 2
m7_r13: db 0
m7_r13s: db 0
m7_qn:  db 0                    ; the box's commands left, the next one
m7_qp:  dw 0
m7_kr:  db 0FFh,0,0,0, 0FFh,0,0,0       ; what the two copies hold
m7_cvk: db 0FFh                 ; the covering cells laid in M7_CVT: whose, their count, their records
m7_cvc: db 0
m7_cva: dw 0
m7_cpx: dw 0                    ; (m7_cmp) the dying one's picture: its left edge on the window
m7_cpp: dw 0                    ; the next free pattern: its column, its row
m7_fd:  db 0, 0                 ; the vehicles' flashes (m7_fld)
m7_xn:  db 0FFh                 ; the explosions' places in use in the last picture (the first one clears their states)
m7_tl:  db 0, 0, 0              ; the talk's text that stands in layer A (AR_LN, AR_NC, AR_CU)
m7a_x:
        if $ > M4_R7E
        error "msx/v9k/v9boss4.asm: page 0's piece past M4_R7's room"
        endif
m7a_e:  org m7a_o+(m7a_e-m7a_s)

        dw M4_LE, m7b_e-m7b_s   ; 1C00h-1C5Fh: nothing here lasts past its picture (the windows write there)
m7b_o:  org M4_LE
m7b_s:
m7_w:   ds 4                    ; the picture wanted: the body's key, the strip, the claws' places
m7_tmp: db 0
m7_vx:  dw 0
m7_bxn: dw 0
m7_g0:  db 0
m7_b0:  db 0
m7_cvf: db 0
m7_xw:  db 0
m7_beh: db 0
m7_cvn: db 0
m7_cvi: db 0
m7_cve: dw 0
m7_crr: db 0                    ; (m7_row) the row, its columns, the quarter's first one and their count
m7_cc0: db 0
m7_cc1: db 0
m7_cl0: db 0
m7_cln: db 0
m7_rw:  ds 36                   ; a body's row: 18 names
m7b_x:
        if ($ > 1C60h) | (m7_rw != M7_LP)
        error "msx/v9k/v9boss4.asm: page 0's second piece past 1C5Fh, or m7_rw moved (M7_LP)"
        endif
m7b_e:  org m7b_o+(m7b_e-m7b_s)
        dw 0
