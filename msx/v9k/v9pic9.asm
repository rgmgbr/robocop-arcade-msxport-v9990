; msx/v9k/v9pic9.asm (FAR57, ot2b, 2026-12-23): round 9's layers (the OMNI tower, the code's map 7): the shaft that the camera climbs, the wall and the city of
; the top row, the picture of the fight, and every change of hands between them (build/archive/ot3/format.md 4 to 6 says what stands where; the tables and
; streams are tools/v9k/ot2b/mkv9p9.py's). It stands where round 8 has msx/v9k/v9pic8.asm's first half, in a bank of its own: called from page 0
; (msx/v9k/v9r4.asm m4_pcq), from the set-up (FAR54's r7_names) and from the windows (FAR37's s8_win) at FAR53's places.
;
; As on round 8, everything that a picture needs of the layers is made with the picture and sent in the blank that shows it, before its new scrolls: names in
; the queue M8_NQ (msx/v9k/v9ram8.inc), sent by H4_VBL's M8_VBL. A CHANGE OF HANDS IS REGISTERS ALONE: what the new hand shows was written out of sight in the
; blanks before it, and the old and the new picture are the same dots in the same bank (format.md 4.3), so none can come half.
;
;            layer A (bank; scroll)                                      layer B (bank 0; scroll)
; 0 shaft    beams, spike (1; the camera), or POWER (2; 0, 140)          the ring of the shaft's rows, columns 0-31 (the camera)
; 1 row      the front, bank 0 (0; the camera)                           the same; from the camera's x 320 on the city, columns 32-63 (a quarter of the way)
; 2 fight    ED-209 (3; 258, 36)                                         one picture, front and city in one, columns 32-63 (256, 4)
; 3 after it the front again (0; the camera)                             the city

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "far31x.inc"
        include "far34x.inc"
        include "far55x.inc"    ; what FAR54 and FAR55 have under V9R9 1 (this bank's main_labels.inc says 0): the names below
        include "v9p9.inc"      ; map 7's data in the ROM, its values, its objects' numbers

M8_NQ:     equ X55_M8_NQ        ; (msx/v9k/v9ram8.inc)
M8_NQE:    equ X55_M8_NQE
M8_LINES:  equ X55_M8_LINES
M8_LBEAM:  equ X55_M8_LBEAM
M8_LSPIK:  equ X55_M8_LSPIK
M8_B3:     equ X55_M8_B3
M8_W:      equ X55_M8_W
M8_WN:     equ X55_M8_WN
M8_RUN1:   equ X55_M8_RUN1
m8_qp:     equ X55_m8_qp
m8_k:      equ X55_m8_k
m8_vp:     equ X55_m8_vp
m8_gf:     equ X55_m8_gf
m8_gi:     equ X55_m8_gi
m8_left:   equ X55_m8_left
m8_bh:     equ X55_m8_bh
m8_e15:    equ X55_m8_e15
m8_pw:     equ X55_m8_pw
m8_pen:    equ X55_m8_pen
m9_pt:     equ X55_m9_pt
m9_fr:     equ X55_m9_fr
m9_fe:     equ X55_m9_fe
m9_bk:     equ X55_m9_bk
m9_ow:     equ X55_m9_ow
m9_t0:     equ X55_m9_t0
m9_hit:    equ X55_m9_hit
m9_rob55:  equ X55_m9_rob55
m9_ask:    equ X55_m9_ask       ; (msx/v9k/v9ram7.inc)
M4_AR:     equ X55_M4_AR        ; (msx/v9k/v9ram4.inc)
M8_PWX:    equ X55_M8_PWX       ; (msx/v9k/v9hud8.asm)
M8_PWN:    equ X55_M8_PWN
M8_PWR:    equ X55_M8_PWR
M8_PWS:    equ X55_M8_PWS
M8_LPOW:   equ X55_M8_LPOW
e5_die:    equ X55_e5_die       ; (msx/ed25.asm)
e5_on:     equ X55_e5_on

        include "T9_pens.inc"   ; the windows' black pens
M9_LTILE:  equ 5                ; a row of tiles in the queue: two rows of 64 bytes (msx/v9k/v9ram8.inc's measure: 0.2 + 0.0305 lines a byte, each),
M9_LCITY:  equ 6                ;   the city's column: 20 rows of 2
M9_MEN:    equ 40               ; bank 3 is the two men's for these ticks of the fight (33 at the least: the kidnapper's last pixel; 48 at the most: its first one)
M9_MAPA:   equ 8000h            ; V9H9's first bank at 8000h

        org FAR_AT
        ds 18,0                 ; (free)
        jp n9_names             ; FAR_AT+18 (msx/v9k/v9map7.asm r7_names: a set-up's names)
        jp n9_pic               ; FAR_AT+21 (msx/v9k/v9r4.asm m4_pcq: a picture's)
        jp n9_win               ; FAR_AT+24 (FAR37's s8_win: the windows)
        if ($ != X55_m8_win53+3) | (X55_m8_names53 != FAR_AT+18) | (X55_m8_pic53 != FAR_AT+21)
        error "msx/v9k/v9pic9.asm: its entries off msx/v9k/v9ram8.inc"
        endif

; ======================================================================================================================
; a round's set-up (the interrupts off, page 0 on R4_SEG, both layers' names wiped before and that fill ended): all that stands somewhere for good. The camera
; is at the shaft's foot (x 256, y 1520)
n9_names:
        ld a,(sh_8)
        push af
        ld a,V9H9_BANK
        call map8
        ld hl,M8_W              ; no part, no name in the queue
        ld de,M8_W+1
        ld bc,M8_WN-1
        ld (hl),0
        ldir
        ld a,0FFh               ; (the first picture says whose layer A is, whatever its bank is now)
        ld (m9_bk),a
        call n9_kw              ; the ring by the camera
        ld (m8_k),a
        ld b,32
n9n1:   push bc
        push af
        call n9_rsm
        ld c,0
        call n9_two
        pop af
        inc a
        pop bc
        djnz n9n1
        ld ix,n9_set            ; the fight's picture, the city, the front's middle third
        ld b,3
n9n2:   push bc
        ld l,(ix+0)
        ld h,(ix+1)
        ld e,(ix+2)
        ld d,(ix+3)
        ld c,(ix+4)
        ld b,(ix+5)
n9n3:   push bc
        push hl
        push de
        call n9_two
        pop de
        inc d                   ; (a row of tiles: two rows of names, 256 bytes)
        pop hl
        ld bc,16
        add hl,bc
        pop bc
        djnz n9n3
        ld bc,6
        add ix,bc
        pop bc
        djnz n9n2
        xor a
        ld (M8_NQ),a
        pop af
        jp map8
n9_set: dw M9_MAPA+N9M_PMAP, 0E000h+128*N9_PICROW+2*32          ; where from, the first name's address, what a name's high byte gets, rows of tiles
        db 0, 14
        dw M9_MAPA+N9M_CMAP, 0E000h+128*N9_CITYROW+2*N9_CITYCOL
        db 0, 10
        dw M9_MAPA+N9M_RMAP, 0C000h+128*36+2*32
        db N9_AROW/256, 14
        if (N9_AROW & 255) | ((N9M_SMAP | N9M_RMAP | N9M_CMAP | N9M_PMAP) & 15)
        error "msx/v9k/v9pic9.asm: a row of tiles crosses a page, or N9_AROW is not whole pages"
        endif
n9_two: push de                 ; HL -> a row of tiles, 7:DE = its first name's place, C = what a name's high byte gets: written at once (M8_NQ a buffer)
        ld de,M8_NQ
        call n9_row
        pop de
        ld hl,M8_NQ
        call n9_64
        ld a,e
        add a,128
        ld e,a
        jr nc,n9_64
        inc d
n9_64:  ld a,7
        call r0_wadri
        ld bc,64*256+V9_VRAM
        otir
        ret

n9_rsm: push af                 ; A = a row of the shaft's tiles (0-95): HL -> it, DE = its place's address in layer B (the ring of 32)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,M9_MAPA+N9M_SMAP
        add hl,de
        pop af
        add a,N9_SROW0/2
        and 31
        or 0E0h
        ld d,a
        ld e,0
        ret
n9_row: push hl                 ; HL -> a row of 16 tiles, DE -> 128 bytes, C = what a name's high byte gets: the 32 names of their upper halves, then of the
        push bc                 ; lower ones. DE past them
        ld bc,M9_MAPA+N9M_TILE
        call n9r1
        ld bc,M9_MAPA+N9M_TILE+4
        call n9r1
        pop bc
        pop hl
        ld a,c
        or a
        ret z
        push de                 ; (layer A's half has the same patterns further on: the names are written once a round)
        ex de,hl
        ld b,64
n9r3:   dec hl
        ld a,(hl)
        add a,c
        ld (hl),a
        dec hl
        djnz n9r3
        pop de
        ret
n9r1:   push hl
        ld a,16
n9r2:   push af
        ld a,(hl)
        inc l
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,bc
        ldi
        ldi
        ldi
        ldi
        inc bc
        inc bc
        inc bc
        inc bc
        pop hl
        pop af
        dec a
        jr nz,n9r2
        pop hl
        ret

; ======================================================================================================================
; every picture (msx/v9k/v9r4.asm m4_pcq: behind the camera and the scene, before the sprites; the queue is empty: the last picture has been shown).
; DE = the queue's next free place all along
n9_pic: ld a,(m9_bk)            ; the lines that the blank has for names: what the last picture's sprites leave (msx/v9k/v9ram8.inc M8_LINES); the round's
        inc a                   ; first picture has no last one
        jr z,n9p1
        ld a,(sat_n)
        rrca
        rrca
        rrca
        and 31
n9p1:   ld b,a
        ld a,M8_LINES
        sub b
        ld (m8_left),a

; --- the part. 0 or 1 by the camera's height (264: everybody in lift 7 is on the top row then, F7's beams have left the window); the fight in the very tick
; that puts the camera at 515 (msx/v9k/v9part9.asm); the run from the first picture without ED-209 on (e5_die FFh, once it has been made: e5_on 2), two ticks
; before the rules ask for it. (Its names have long been there)
        ld a,(m9_ask)
        cp 2
        jr nc,n9p2
        ld hl,(cam_y)
        ld de,65536-265
        add hl,de
        ccf
        sbc a,a
        and 1
        jr n9p4
n9p2:   jr nz,n9p3
        ld a,(e5_on)
        cp 2
        ld a,2
        jr c,n9p4
        ld a,(e5_die)
        inc a
        ld a,2
        jr nz,n9p4
n9p3:   ld a,(m9_fe)
        cp 15
        ld a,2
        jr nz,n9p4
        inc a
n9p4:   ld hl,m9_pt
        cp (hl)
        ld (hl),a
        jr z,n9p5
        cp 2                    ; (the fight's first picture)
        jr nz,n9p5
        ld a,(cr_tk)
        ld (m9_t0),a
        ld a,2
n9p5:   ld de,M8_NQ
        or a
        jr nz,n9p6
        call n9_pwr             ; the shaft: POWER in layer A?
        ld bc,100h+M8_PENW*11h
        jr z,n9p9
        ld bc,200h+M9_PENP*11h
        jr n9p9
n9p6:   xor a                   ; (it left the layer 332 lines of the camera before the top row)
        ld (m8_pw),a
        ld a,(m9_pt)
        cp 2
        jr z,n9p8
        jr nc,n9p7
        ld a,(m9_fr)            ; the row: the city from the camera's x 320 on. (Until then both layers show the shaft's ring, or the front over it: the same
        cp 14                   ; picture; the front's fourteen rows are whole ten pictures before)
        jr nz,n9p10
        ld hl,(cam_x)
        ld bc,65536-(N9_CITYCX-256)
        add hl,bc
        jr nc,n9p10
n9p7:   ld hl,(cam_x)           ; layer B on the city: a quarter of the camera's way
        srl h
        rr l
        srl h
        rr l
        ld bc,256-N9_BXSUB
        add hl,bc
        call n9_xs
        ld (nxreg+2),bc
n9p10:  ld bc,M9_PENR*11h
        jr n9p9
n9p8:   ld bc,(N9_AXFIGHT/8)*256+(N9_AXFIGHT & 7)       ; the fight: both layers stand still
        ld (nxreg),bc
        ld bc,((N9_BXFIGHT/8) & 63)*256+(N9_BXFIGHT & 7)
        ld (nxreg+2),bc
        ld hl,N9_AYFIGHT
        ld (M2_NYREG),hl
        ld l,N9_BYFIGHT
        ld (M2_NYREG+2),hl
        ld bc,300h+M8_PENF*11h
n9p9:   ld a,c                  ; C = the black pen of a window that moves now, twice (msx/v9k/v9shut4.asm s8_pen), B = layer A's bank
        ld (m8_pen),a
        ld hl,m9_bk
        ld a,b
        cp (hl)
        ld (hl),a
        jr z,n9p11
        or 80h                  ; it changes with this picture's blank (M8_VI; bank 3's colours, the same ones or others, with it)
        ld (m8_vp),a
n9p11:

; --- the names
        ld (m8_qp),de
        ld a,(m9_pt)
        cp 2
        jr nc,n9p12
        call n9_gr              ; the beams and the spike
        ld de,(m8_qp)
        call n9_rg              ; the shaft's rows
        call n9_fr              ; the front's
        jr n9p13
n9p12:  call n9_fe              ; what stands in the end's part, unseen
        ld hl,m9_rob55          ; ED-209 (step ot5): DE, m8_left, m9_pt, m8_vp (not 0: the layer changes hands with this picture)
        ld a,FAR55_BANK
        call fx_far
n9p13:  xor a
        ld (de),a
        ld (m8_qp),de

; --- whose bank 3 is
        ld a,(m9_pt)
        cp 2
        jr z,n9q2
        ld b,1                  ; (after the fight: the men's)
        jr nc,n9q4
        dec b
        or a
        jr z,n9q4               ; (the shaft: the crowd's)
        ld hl,(cam_x)           ; the row: the men's with scene 2 (msx/v9k/v9r4.asm m4_scn)
        ld de,65536-(N9_SCNCX-256)
        add hl,de
        jr nc,n9q4
        inc b
        jr n9q4
n9q2:   ld a,(m9_ow)            ; the fight: the men's until both have gone, then ED-209's
        ld b,2
        cp b
        jr nc,n9q3
        ld a,(cr_tk)
        ld hl,m9_t0
        sub (hl)
        cp M9_MEN
        jr nc,n9q3
        dec b
        jr n9q4
n9q3:   ld a,(m9_hit)
        or a
        jr z,n9q4
        inc b
n9q4:   ld hl,m9_ow
        ld a,(hl)
        ld (hl),b
        cp b
        ld hl,m8_vp
        jr nz,n9q5
        bit 7,(hl)              ; (the same: with a new bank all the same, as on round 8)
        ret z
n9q5:   ld a,(m9_bk)
        or 80h
        ld (hl),a
        ld a,b
        call n9_b3
        ld de,M8_B3
        ld bc,45
        ldir
        ret
n9_b3:  ld l,a                  ; A = an owner of bank 3: HL -> its colours (BC spent)
        add a,a
        add a,a
        add a,a
        ld c,a
        add a,a
        add a,a
        add a,c                 ; x 40
        ld h,0
        ld c,l
        ld b,h
        add hl,hl
        add hl,hl
        add hl,bc               ; x 5
        ld c,a
        add hl,bc
        ld bc,n9_b3tab
        add hl,bc
        ret
n9_xs:  ld a,l                  ; HL = a scroll: C = its low 3 bits, B = its next 6 (msx/v9k/v9r4.asm m4c3)
        and 7
        ld c,a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
        and 63
        ld b,a
        ret

; --- POWER and its bar in layer A while the camera's y is N9_PW0 to N9_PW1 (the long lift's stops; msx/v9k/v9hud8.asm says how and why): twenty names in the
; rows 42 and 43, the queue's first entry, empty until the list of sprites is whole (m8_pwt); in the picture that takes them away it goes out empty. The rows
; are on the walk's window just past both ends, so they are written and wiped in the very blank that changes the scroll and the bank. NZ: it has it
n9_pwr: ld hl,(cam_y)
        ld bc,65536-N9_PW0
        add hl,bc
        ld b,0
        jr nc,n9w1
        ld de,65536-(N9_PW1-N9_PW0+1)
        add hl,de
        jr c,n9w1
        inc b
n9w1:   ld hl,m8_pw
        ld a,(hl)               ; (the last picture's)
        ld (hl),b
        ld de,M8_NQ
        or b
        ret z
        push bc
        ld hl,n9_pwq
        ld bc,5
        ldir
        ld hl,M8_NQ+4
        ld bc,8*M8_PWN-1
        ldir
        ld hl,m8_left
        ld a,(hl)
        sub M8_LPOW
        ld (hl),a
        pop bc
        dec b
        jr nz,n9w2
        ld hl,M8_PWS            ; the layer's own scroll
        ld (M2_NYREG),hl
        ld hl,0
        ld (nxreg),hl
        inc b                   ; (NZ)
        ret
n9w2:   xor a
        ret
n9_pwq: db 128+2, 4*M8_PWN      ; two rows, words
        dw 0C000h+128*M8_PWR+2*(M8_PWX/8)
        db 0

; --- the ring: 32 places of a row of tiles (two rows of 32 names, 64 bytes each, 128 apart), the row t at 7:E000h + 256 x ((t + 16) mod 32). It holds the rows
; k to k + 31 of the shaft's 96, m8_k = k. The row t is off the window from the camera's y 16 t + 236 on, the row t + 32 up to 16 t + 520: the place changes in
; the middle, at 16 t + 378, 142 lines before either shows, and the camera moves 8 lines at the most from a picture to the next. A row a picture, more only when
; more are owed and the blank has the time and the queue the room
n9_rg:  call n9_kw
        ld hl,m8_k
        cp (hl)
        ret z
        ld b,a
        call n9_ask             ; (no time in this blank beside the beams: with the next picture)
        ret c
        ld a,b
        ld hl,m8_k
        cp (hl)
        ld a,(hl)
        jr c,n9g1
        inc (hl)                ; the camera goes down: the place of the row k takes the one 32 under it
        add a,32
        jr n9g2
n9g1:   dec a                   ; up: the row k - 1 again
        ld (hl),a
n9g2:   push de
        call n9_rsm
        ld b,d
        ld c,e
        pop de
        xor a
        call n9_ent
        jr n9_rg
n9_kw:  ld hl,(cam_y)           ; A = what m8_k is to be at this camera
        push de
        ld de,65536-362
        add hl,de
        pop de
        ld a,0
        ret nc
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        cp 64
        ret c
        ld a,64
        ret
n9_ask: push bc                 ; (DE = the queue's next free place, kept) CY: no room in the queue or no time in the blank for a row of tiles more, NC: its
        ld hl,M8_NQE-133        ; time taken
        or a
        sbc hl,de
        ld a,M9_LTILE
        call nc,n9_tim
        pop bc
        ret
n9_tim: ld hl,m8_left           ; A = lines: CY: the blank has not got them, NC: taken
        ld b,a
        ld a,(hl)
        sub b
        ret c
        ld (hl),a
        ret
n9_ent: ex de,hl                ; an entry: HL -> a row of tiles, BC = its first name's address, A = what a name's high byte gets, DE = the queue's place
        ld (hl),128+2
        inc hl
        ld (hl),64
        inc hl
        ld (hl),c
        inc hl
        ld (hl),b
        inc hl
        ex de,hl
        ld c,a
        ld a,V9H9_BANK
        call map8
        jp n9_row

; --- the front's x 256 to 511 in layer A's columns 0 to 31, rows 36 on (14 rows of tiles; their last row of names is blank): written once he is on his way along
; the row (msx/v9k/v9part9.asm's 1: the camera 4 dots from the shaft's place), wiped when it is back there. Layer B shows the same dots until the city's turn,
; so nobody sees either. He needs 15 pictures at the least from the one to the city, 20 from the other to the shaft's first picture
n9_fr:  ld a,(m9_pt)
        or a
        ret z
        ld a,(m9_ask)
        or a
        jr z,n9f3
n9f1:   ld a,(m9_fr)
        cp 14
        ret nc
        call n9_ask
        ret c
        ld hl,m9_fr
        ld a,(hl)
        inc (hl)
        ld hl,M9_MAPA+N9M_SMAP+16*2             ; (its y 288 is the shaft's row of tiles 2)
        call n9f2
        jr n9f1
n9f2:   ld b,0                  ; A = one of the 14 rows, HL -> the first one's tiles
        ld c,a
        add a,0C0h+(128*36/256)
        push af
        ld a,c
        add a,a
        add a,a
        add a,a
        add a,a
        ld c,a
        add hl,bc
        pop bc
        ld c,0
        ld a,N9_AROW/256
        jr n9_ent
n9f3:   ld a,(m9_fr)
        or a
        ret z
        call n9_ask
        ret c
        ld hl,m9_fr
        dec (hl)
        ld a,(hl)
        add a,0C0h+(128*36/256)
        ex de,hl
        ld (hl),128+2
        inc hl
        ld (hl),64
        inc hl
        ld (hl),0
        inc hl
        ld (hl),a
        inc hl
        ld (hl),0
        ld d,h
        ld e,l
        inc de
        ld bc,127
        ldir
        jr n9f3
        if (128*36) & 255
        error "msx/v9k/v9pic9.asm: the front's first row of names is not at a page"
        endif

; --- the run's part, written while he fights: the front's x 768 to 1023 into the same rows (the window of the fight shows layer A's rows 4 to 31), then the city's
; 33rd column (its x 592 to 599) into layer B's column 0, on the window from the camera's x 593 on
n9_fe:  ld a,(m9_fe)
        cp 14
        jr nc,n9e2
        call n9_ask
        ret c
        ld hl,m9_fe
        ld a,(hl)
        inc (hl)
        ld hl,M9_MAPA+N9M_RMAP+16*14
        call n9f2
        jr n9_fe
n9e2:   ret nz
        ld hl,M8_NQE-45
        or a
        sbc hl,de
        ret c
        ld a,M9_LCITY
        call n9_tim
        ret c
        ld hl,n9_c33q
        ld bc,44
        ldir
        ld hl,m9_fe
        inc (hl)
        ret
n9_c33q: db 128+20, 2           ; an entry of the queue: 20 rows of one name
        dw 0E000h+128*N9_CITYROW
        include "T9_city.inc"
        if $ != n9_c33q+44
        error "msx/v9k/v9pic9.asm: the city's column is not 20 names"
        endif

; --- the beams $18 and the spike $17 (msx/fighters.inc's records 3 to 5, 10 to 12, 35 to 37 and 16), names of layer A in the shaft: each by itself, when its
; picture changes. A group counts while the camera's y is where the window shows its rows as its own; off it, above and under, it is wiped at once, long before
; its rows are on the window again. A picture sends no more of them than its blank has lines for: the rest comes with the next one, the group that had to wait
; first
n9_gr:  ld a,(m8_pw)            ; (POWER there: everybody behind the layer, as behind a beam)
        ld (m8_bh),a
        ld a,(m8_gi)
        ld c,a                  ; C = the group
        xor a
        ld (m8_gi),a
        ld b,4
n9h1:   push bc
        ld a,c                  ; IX -> it, IY -> its pictures
        add a,a
        add a,c
        ld e,a                  ; (x 3)
        ld d,0
        ld iy,m8_gf
        add iy,de
        ld a,c
        add a,a
        add a,a
        add a,a
        sub c
        add a,a
        ld e,a                  ; (x 14)
        ld ix,n9_grp
        add ix,de
        ld hl,(cam_y)
        ld e,(ix+0)
        ld d,(ix+1)
        or a
        sbc hl,de
        ld e,(ix+2)
        ld d,(ix+3)
        or a
        sbc hl,de
        sbc a,a
        ld b,a                  ; B = 0: it is off the window
        ld c,0                  ; C = which of its members
n9h2:   push bc
        ld a,b
        or a
        jr z,n9h3
        ld a,(ix+4)
        add a,c
        call n9_ff
n9h3:   cp (iy+0)
        jr z,n9h9
        ld b,a                  ; B = its new picture
        ld a,(ix+7)
        push bc
        call n9_tim
        pop bc
        jr nc,n9h4
        pop hl                  ; (no time in this blank: it waits, and its group is the next picture's first)
        pop de
        push de
        push hl
        ld a,e
        ld (m8_gi),a
        jr n9h9
n9h4:   ld (iy+0),b
        pop de                  ; E = which member
        push de
        ld a,(ix+8)
        inc e
        jr n9h6
n9h5:   add a,(ix+6)
n9h6:   dec e
        jr nz,n9h5
        ld c,a
        ld de,(m8_qp)           ; the entry: the rows + 128, the bytes a row, the first name's address, the names' words
        ld a,(ix+5)
        ld (de),a
        inc de
        ld a,4
        ld (de),a
        inc de
        ld a,c
        ld (de),a
        inc de
        ld a,(ix+9)
        ld (de),a
        inc de
        ld l,(ix+10)            ; HL -> its picture's names
        ld h,(ix+11)
        ld a,b
        ld c,(ix+12)
        ld b,0
        inc a
        jr n9h8
n9h7:   add hl,bc
n9h8:   dec a
        jr nz,n9h7
        ld b,c
n9h10:  ld a,(hl)
        ld (de),a
        inc hl
        inc de
        xor a
        ld (de),a
        inc de
        djnz n9h10
        ld (m8_qp),de
n9h9:   pop bc
        ld a,(m8_bh)            ; (what stands there from this picture on)
        or (iy+0)
        ld (m8_bh),a
        inc iy
        inc c
        ld a,c
        cp (ix+13)
        jp nz,n9h2
        pop bc
        inc c
        ld a,c
        and 3
        ld c,a
        dec b
        jp nz,n9h1
        ld a,(m9_pt)            ; (on the top row the layer is the wall: nobody stands behind it)
        or a
        ret z
        xor a
        ld (m8_bh),a
        ret
n9_ff:  ld l,a                  ; A = a fixed fighter's record: A = its picture, 0 when it is not there (BC, HL spent)
        ld h,0
        ld bc,FF_ST
        add hl,bc
        ld a,(hl)               ; waiting (0), gone (FFh), or 1 + its slot
        dec a
        cp FF_SLOTS
        jr nc,n9i1
        ld l,a
        add a,a
        add a,a
        add a,l
        ld l,a
        ld h,0
        ld bc,FF_S+3
        add hl,bc
        ld a,(hl)
        cp 6
        ret c
n9i1:   xor a
        ret
; the groups: the lowest camera's y at which it is on the window, and how many from there on; its first record; its rows (+ 128: words), the bytes from one member
; to the next, the lines of the blank that one takes, the first one's first name's address, the pictures, one's length; its members. The names' places: the
; column ((x - 7) - 256) / 8, the row ((y - 111, the spike's 79) - 256) / 8 + 32, modulo 64
n9_grp: dw 1289, 2000-1289      ; F2's beams at 455, 423, 391, y 1647
        db 3, 128+N9_BEAMH, 256-8, M8_LBEAM
        dw 0C000h+128*0+2*24
        dw n8_beam
        db 2*N9_BEAMH, 3
        dw 1033, 1356-1033      ; F4's, y 1391
        db 10, 128+N9_BEAMH, 256-8, M8_LBEAM
        dw 0C000h+128*32+2*24
        dw n8_beam
        db 2*N9_BEAMH, 3
        dw 937, 1228-937        ; F5's spike at 343, y 1263
        db 16, 128+N9_SPIKEH, 0, M8_LSPIK
        dw 0C000h+128*20+2*10
        dw n8_spike
        db 2*N9_SPIKEH, 1
        dw 265, 588-265         ; F7's beams, y 623
        db 35, 128+N9_BEAMH, 256-8, M8_LBEAM
        dw 0C000h+128*0+2*24
        dw n8_beam
        db 2*N9_BEAMH, 3
        if ($ != n9_grp+4*14) | (N9_BEAMH != 14) | (N9_BEAMDX != -7) | (N9_BEAMDY != -111) | (N9_SPIKEH != 10) | (N9_SPIKEDX != -7) | (N9_SPIKEDY != -79)
        error "msx/v9k/v9pic9.asm: n9_grp's places are not ot3's"
        endif

; ======================================================================================================================
; the windows (msx/v9k/v9shut4.asm s8_win, C = what; msx/v9k/v9pic8.asm m8_win says what each is for): the black pen of their bitmap D, which stands in the bank
; that layer A has now. Bank 1's 2 is in none of the blank's runs: while a window moves its run of 3 to 15 takes the entries 2 to 14 (round 8's way). Bank 2's 4
; is black in every picture. Bank 0's 6, (0, 1, 1), and bank 3's 1 stand in the blank's runs themselves
n9_win: dec c
        jr z,n9k1
        dec c
        jr z,n9k4
        dec c
        jp z,n9k7
        ld a,13                 ; 4, GAME OVER (a whole frame after the display's end, the lines off): layer A in bank 0, all black meanwhile. (5 never comes: the
        di                      ; round's end is the ending's, msx/v9k/v9shut4.asm s4_e9)
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ei
        ld (M4_AR),a
        ld (m8_pw),a
        ld a,M8_PENW*11h
        ld (m8_pen),a
        ret
n9k1:   ld a,(m9_bk)            ; 1: black; A = its R#14
        or a
        ld hl,SWRAM+M9_PENRA
        ld a,4*M9_PENR
        jr z,n9k3
        ld a,(m9_bk)
        cp 2
        ld a,4*(16*2+M9_PENP)
        ret z
        jr c,n9k2
        ld a,(m9_ow)            ; bank 3: ED-209's green of a hit gives way to its own colours first
        cp 3
        jr nz,n9k1a
        dec a
        ld (m9_ow),a
        call n9_b3
        ld de,SWRAM+N9_B3AT0
        ld bc,3*N9_B3N0
        ldir
        ld de,SWRAM+N9_B3AT1
        ld c,45-3*N9_B3N0
        ldir
n9k1a:  ld hl,SWRAM+M8_PENFA
        ld a,4*(48+M8_PENF)
        jr n9k3
n9k2:   ld hl,M8_RUN1
        ld a,4*(16+M8_PENW)
        cp (hl)
        jr z,n9k2a              ; (it begins at 2 already)
        ld (hl),a
        ld hl,M8_RUN1+2+36
        ld de,m8_e15
        ld bc,3
        ldir
        ld hl,M8_RUN1+2+35
        ld de,M8_RUN1+2+38
        ld bc,36
        lddr
n9k2a:  ld hl,M8_RUN1+2
n9k3:   ld bc,0
n9k5:   ld (hl),b               ; (B, C, C)
        inc hl
        ld (hl),c
        inc hl
        ld (hl),c
        ret
n9k4:   ld a,(m9_bk)            ; 2: its own colour again
        cp 2
        ret z
        jr c,n9k6
        ld a,(m9_ow)
        call n9_b3
        ld de,SWRAM+M8_PENFA
        ld bc,3
        ldir
        ret
n9k6:   or a
        ld hl,SWRAM+M9_PENRA
        ld bc,1                 ; (0, 1, 1)
        jr z,n9k5
        ld hl,M8_RUN1
        ld a,4*(16+M8_PENW)
        cp (hl)
        ret nz                  ; (nothing was changed)
        inc hl
        inc hl
        ld bc,101h
        jr n9k5
n9k7:   ld hl,M8_RUN1           ; 3: bank 1's run from the entry 3 on again
        ld a,4*(16+3)
        cp (hl)
        ret z
        push af
        ld a,(V9_VBL)           ; (this frame's run out)
        ld (X55_M2V_T),a
        ld hl,X34_m2_blkw
        ld a,FAR34_BANK
        call fx_far
        pop af
        ld hl,M8_RUN1
        ld (hl),a
        ld hl,M8_RUN1+5
        ld de,M8_RUN1+2
        ld bc,36
        ldir
        ld hl,m8_e15
        ld bc,3
        ldir
        ret

        include "T9_grid.inc"   ; n8_beam, n8_spike: by picture (0: empty), row by row, two names a row, one byte each (round 8's)
        include "T9_rob.inc"    ; n9_b3tab: bank 3's fifteen colours by its owner
n9_x:                           ; FAR57's end
        if n9_x > 0C000h
        error "msx/v9k/v9pic9.asm: past the bank's end"
        endif
