; msx/v9k/v9pic8.asm (FAR53, in msx/v9k/v9mach8.asm; oc2b, 2026-12-23): round 8's layers (OMNI's own building, the code's map 6): the scenery's rows as the
; camera climbs and falls, the beams and the spikes in layer A, and layer A's change of hands between the walk and the two big robots
; (build/archive/oc3/format.md 4, 5). Everything a picture needs of them is made with the picture and sent in the blank that shows it, before its new
; scroll: m8_pic puts names into the queue M8_NQ (msx/v9k/v9ram8.inc), H4_VBL's M8_VBL sends them. The blank maps no bank.

        if V9R9 = 0             ; (ot2b: round 9's layers are msx/v9k/v9pic9.asm's, FAR57)
; --- a round's set-up (m8_names53: msx/v9k/v9map7.asm r7_names; the interrupts off, page 0 on R4_SEG, both layers' names wiped before and that fill
; ended): layer B's 64 rows of names by the camera, 128 bytes each
m8_names:
        ld a,(sh_8)
        push af
        ld hl,M8_W              ; layer A holds nothing, nothing waits
        ld de,M8_W+1
        ld bc,M8_WN-1
        ld (hl),0
        ldir
        ld a,2                  ; (the first picture says whose layer A is, whatever its bank is now: m8_pwc)
        ld (m8_pw),a
        call m8_kw
        ld (m8_k),a
        ld c,0                  ; C = the place
m8n1:   ld a,c
        ld hl,m8_k
        cp (hl)
        jr nc,m8n2
        add a,32                ; (it holds the lower row)
m8n2:   ld de,M8_NQ             ; (a buffer here)
        call m8_row
        call m8_ra
        ld d,a
        ld e,0
        ld a,7
        call r0_wadri
        push bc
        ld hl,M8_NQ
        ld bc,V9_VRAM           ; (256 bytes)
        otir
        pop bc
        inc c
        bit 5,c
        jr z,m8n1
        xor a
        ld (M8_NQ),a
        pop af
        jp map8

; --- every picture (m8_pic53, msx/v9k/v9r4.asm m4_pcq: behind the camera and the scene, before the sprites; the queue is empty: the last picture has
; been shown): DE = the queue's next place all along
m8_pic: ld hl,M8_NQ
        ld (m8_qp),hl
        ld a,(m8_pw)            ; the lines that the blank has for names: what the last picture's sprites leave (msx/v9k/v9ram8.inc M8_LINES)
        cp 2
        ld a,(sat_n)
        jr nz,m8pc1
        xor a                   ; (oc7: the round's first picture: there is no last one, and sat_n is still what the memory had at the power-on)
m8pc1:  rrca
        rrca
        rrca
        and 31
        ld b,a
        ld a,M8_LINES
        sub b
        ld (m8_left),a
        ld a,(M4_AR)
        ld hl,m8_vf
        cp (hl)
        call nz,m8_vw
        call m8_pwc             ; (oc7) POWER in layer A? (msx/v9k/v9hud8.asm) Its names go first
        call m8_gr
        ld de,(m8_qp)
        ld a,(M4_AR)
        or a
        call nz,m8_rob
        call m8_rg
        call m8_wr
        xor a
        ld (de),a
        ld (m8_qp),de
        ret
; (m8_rob, the two big robots' names in the pictures whose layer A is theirs: msx/v9k/v9boss8.asm. DE = the queue's next free place, in and out. When
; m8_vf has just turned 1 (m8_vp is 3 in that picture) the layer is empty. Their names go out by H8_ROB, in the same blank, behind the queue; they take
; off (m8_left), the lines that this blank has for names, what they use, and the ring's row waits for the next picture when nine are not left)

m8_vw:  ld (hl),a               ; layer A changes hands with this picture: its bank and bank 3's colours, for its blank (M8_VI)
        push de
        ld hl,n8_b3robots
        ld b,3
        or a
        jr nz,m8v1
        ld hl,n8_b3walk
        ld b,P4_R13
        ld a,N8_R0ROWS          ; (the robots' rows of names are wiped from now on: m8_wr)
        ld (m8_wp),a
m8v1:   ld a,b
        ld (m8_vp),a
        ld de,M8_B3
        ld bc,45
        ldir
        pop de
        ret
        if P4_R13 != 1
        error "msx/v9k/v9pic8.asm: layer A's bank in the walk is not 1"
        endif

; --- the ring of 64 rows of names: 32 places of a tile's two rows, the place t at 7:E000h + 256 x ((t + 16) mod 32). It holds the world's tile row t (its
; y 256 + 16 t) or the one 512 lines under it. The upper one is off the window from the camera's y 16 t + 236 on, the lower one up to 16 t + 520: the
; place changes in the middle, at 16 t + 378, 142 lines before either shows, and the camera moves 12 lines at the most from a picture to the next.
; m8_k = how many places, from 0 on, hold the lower one. A row a picture, more only when more are owed and the blank has the time and the queue the room
m8_rg:  call m8_kw
        ld hl,m8_k
        cp (hl)
        ret z
        ld b,a
        ld hl,M8_NQE-261
        or a
        sbc hl,de
        ret c
        ld hl,m8_left           ; (no time in this blank beside the beams: with the next picture)
        ld a,(hl)
        sub M8_LRING
        ret c
        ld (hl),a
        ld a,b
        ld hl,m8_k
        cp (hl)
        ld a,(hl)
        jr c,m8rg1
        inc (hl)                ; the camera goes down: the place k takes the row 32 under its own
        ld c,a
        add a,32
        jr m8rg2
m8rg1:  dec a                   ; up: the last that holds a lower one takes its own again
        ld (hl),a
        ld c,a
m8rg2:  ld b,a
        ex de,hl
        ld (hl),081h            ; one row of 256 bytes, words
        inc hl
        xor a
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        call m8_ra
        ld (hl),a
        inc hl
        ex de,hl
        ld a,b
        call m8_row
        jr m8_rg
m8_ra:  ld a,c                  ; C = a place: A = its address's high byte
        add a,16
        and 31
        or 0E0h
        ret
m8_kw:  ld hl,(cam_y)           ; A = what m8_k is to be at this camera (BC kept)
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
        cp 32
        ret c
        ld a,32
        ret
m8_row: push bc                 ; A = a row of tiles (0-63), DE -> 256 bytes: the 64 names of their upper halves, then of the lower ones; DE past them
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,V8_SMAP
        add hl,bc
        ld a,V8M_BANK
        call map8
        ld b,32
m8r1:   push bc
        ld a,(hl)
        inc hl
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,V8_STIL
        add hl,bc
        ldi
        ldi
        ldi
        ldi
        ex de,hl
        ld bc,124
        add hl,bc
        ex de,hl
        ldi
        ldi
        ldi
        ldi
        ex de,hl
        ld bc,-128
        add hl,bc
        ex de,hl
        pop hl
        pop bc
        djnz m8r1
        ld hl,128
        add hl,de
        ex de,hl
        pop bc
        ret

; --- the beams $18 and the spikes $17 (msx/fighters.inc's records 5 to 13 and 20 to 22), names of layer A in the walk: each by itself, when its picture
; changes. Above a group's first camera it is off the window and is wiped, long before its rows come round again; from the second on, under it, it waits
; as it stands. A picture sends no more of them than its blank has lines for: the rest comes with the next one, the group that had to wait first
m8_gr:  ld a,(m8_pw)            ; (POWER there: everybody behind the layer, as behind a beam)
        ld (m8_bh),a
        ld a,(m8_gi)
        ld c,a
        xor a
        ld (m8_gi),a
        ld ix,m8_grp            ; group C's
        ld iy,m8_gf
        ld a,c
        inc a
        jr m8g2
m8g1:   ld de,M8_GRL
        add ix,de
        ld de,3
        add iy,de
m8g2:   dec a
        jr nz,m8g1
        ld b,4
m8g3:   push bc
        ld hl,(cam_y)
        ld e,(ix+0)
        ld d,(ix+1)
        or a
        sbc hl,de
        ld b,0                  ; (B = 0: above it)
        jr c,m8g4
        add hl,de
        ld e,(ix+2)
        ld d,(ix+3)
        or a
        sbc hl,de
        jp nc,m8g15             ; under it
        dec b
m8g4:   ld c,0                  ; C = which of its three
m8g5:   push bc
        ld a,b
        or a
        jr z,m8g6
        ld a,(ix+4)
        add a,c
        call m8_ff
m8g6:   cp (iy+0)
        jr z,m8g14
        ld b,a                  ; B = its new picture
        ld hl,m8_left
        ld a,(hl)
        sub (ix+7)
        jr nc,m8g7
        pop hl                  ; (no time in this blank: it waits, and its group is the next picture's first)
        pop de
        push de
        push hl
        ld a,e
        ld (m8_gi),a
        jr m8g14
m8g7:   ld (hl),a
        ld (iy+0),b
        pop de                  ; E = which of the three
        push de
        ld a,(ix+8)
        inc e
        jr m8g9
m8g8:   add a,(ix+6)
m8g9:   dec e
        jr nz,m8g8
        ld c,a
        ld hl,(m8_qp)           ; the entry: the rows + 128, the bytes a row, the first name's address, the names' words
        ld a,(ix+5)
        ld (hl),a
        inc hl
        ld (hl),4
        inc hl
        ld (hl),c
        inc hl
        ld a,(ix+9)
        ld (hl),a
        inc hl
        ex de,hl
        ld l,(ix+10)            ; HL -> its picture's names
        ld h,(ix+11)
        ld a,b
        ld c,(ix+12)
        ld b,0
        inc a
        jr m8g11
m8g10:  add hl,bc
m8g11:  dec a
        jr nz,m8g10
        ld b,c
m8g12:  ld a,(hl)
        ld (de),a
        inc hl
        inc de
        xor a
        ld (de),a
        inc de
        djnz m8g12
        ld (m8_qp),de
m8g14:  pop bc
        ld a,(m8_bh)            ; (what stands there from this picture on)
        or (iy+0)
        ld (m8_bh),a
        inc iy
        inc c
        ld a,c
        cp 3
        jp nz,m8g5
        jr m8g16
m8g15:  ld de,3
        add iy,de
m8g16:  ld de,M8_GRL
        add ix,de
        pop bc
        inc c
        ld a,c
        cp 4
        jr c,m8g17
        ld c,0
        ld ix,m8_grp
        ld iy,m8_gf
m8g17:  dec b
        jp nz,m8g3
        ret
m8_ff:  ld l,a                  ; A = a fixed fighter's record: A = its picture, 0 when it is not there (BC, HL spent)
        ld h,0
        ld bc,FF_ST
        add hl,bc
        ld a,(hl)               ; waiting (0), gone (FFh), or 1 + its slot
        dec a
        cp FF_SLOTS
        jr nc,m8f1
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
m8f1:   xor a
        ret
; the groups, from the top of the window down: the camera's y from which on it is near the window (its first line shows 248 lines under the camera, the
; last 36 under it; where he stands on a floor, camera y 640, 768, 896, nothing of the floors beyond the window counts), and up to which; its first
; record; its rows (+ 128: words), the bytes from one of the three to the next, the lines of the blank that one takes, the first name's address, the
; pictures, one's length
m8_grp: dw 641, 984             ; the beams at 311, 343, 375, y 1007
        db 20, 128+N8_BEAMH, 8, M8_LBEAM
        dw 0C000h+128*48+2*6
        dw n8_beam
        db 2*N8_BEAMH
M8_GRL: equ $-m8_grp
        dw 769, 2000            ; the beams at x 535, 567, 599, y 1135
        db 8, 128+N8_BEAMH, 8, M8_LBEAM
        dw 0C000h+128*0+2*34
        dw n8_beam
        db 2*N8_BEAMH
        dw 900, 2000            ; the spikes at 535, 551, 567, y 1247
        db 5, 128+N8_SPIKEH, 4, M8_LSPIK
        dw 0C000h+128*18+2*34
        dw n8_spike
        db 2*N8_SPIKEH
        dw 900, 2000            ; the spikes at 663, 679, 695, y 1247
        db 11, 128+N8_SPIKEH, 4, M8_LSPIK
        dw 0C000h+128*18+2*50
        dw n8_spike
        db 2*N8_SPIKEH
        if (N8_BEAMH != 14) | (N8_BEAMDX != -7) | (N8_BEAMDY != -111) | (N8_SPIKEH != 10) | (N8_SPIKEDX != -7) | (N8_SPIKEDY != -79)
        error "msx/v9k/v9pic8.asm: m8_grp's places are not oc3's"
        endif

; --- layer A back in the walk's hands: the robots' fifteen rows of names (45 to 59) are wiped, as many a picture as the blank has time for. They come into
; the window 100 lines of the camera after the change at the soonest, eleven pictures; the robots' layer does not come back before the last of them is gone
; (msx/v9k/v9r4.asm m4_cam)
m8_wr:  ld a,(m8_wp)
        or a
        ret z
        ld hl,M8_NQE-133
        or a
        sbc hl,de
        ret c
        ld hl,m8_left
        ld a,(hl)
        sub M8_LWIPE
        ret c
        ld (hl),a
        ld hl,m8_wp
        dec (hl)
        ld a,(hl)
        add a,45
        ld c,a
        ex de,hl
        ld (hl),129             ; a row of 64 names, words
        inc hl
        ld (hl),128
        inc hl
        srl c
        ld a,0
        rra
        ld (hl),a
        inc hl
        ld a,c
        or 0C0h
        ld (hl),a
        inc hl
        ld b,128
        xor a
m8w2:   ld (hl),a
        inc hl
        djnz m8w2
        ex de,hl
        jr m8_wr

; --- the windows (m8_win53: msx/v9k/v9shut4.asm s8_win, C = what): the black pen of their bitmap D, which stands in layer A's bank. The big robots' bank 3
; has it in one of the blank's runs (M8_PENF). In the walk's bank 1 only the entry 2, (1, 1, 1), is as good as black, and no run writes it (3 to 15 do):
; while a window moves that run takes the entries 2 to 14, and 15, which nobody else writes, stays in the palette as it is. So the pen turns black, and
; back, as in every round: by line 227's own run (docs/HW_V9990.md rule 7). The run is changed only past its line (X34_m2_blkw) or with the lines off
m8_win: dec c
        jr z,m8k1
        dec c
        jr z,m8k3
        dec c
        jp z,m8k5
        dec c
        ld b,P4_R13-1           ; (ck8a) 4, GAME OVER: layer A in bank 0, all black meanwhile (msx/v9k/v9shut4.asm sh_over), as in every other
        jr z,m8k0               ; round: the front's names, written as its 4 s end, stand where D's do on five floors, and one frame or two
        ld hl,X34_fl_v9fr       ; showed the beams' cells in the walk's colours
        call m8k_34             ; 5: a whole frame with the display off before it, then
        ld b,P4_R13             ; layer A in the walk's bank, its pen black
m8k0:   ld a,13                 ; (4: a whole frame after the display's end, the lines off)
        di
        out (V9_SEL),a
        ld a,b
        out (V9_REG),a
        xor a
        ld (M4_AR),a
        ld (m8_pw),a            ; (oc7: nor POWER's)
        ld a,M8_PENW*11h
        ld (m8_pen),a
        ld a,14
        out (V9_SEL),a
        ld a,4*(16*P4_R13+M8_PENW)
        out (V9_REG),a
        xor a
        out (V9_PALP),a
        out (V9_PALP),a
        out (V9_PALP),a
        ei
        ret
m8k1:   ld a,(m8_pw)            ; 1: black; A = its R#14. (oc7) With POWER in the layer the pen is black in every picture, no run is changed
        or a
        ld a,4*(16*M8_PWB+M8_PENP)
        ret nz
        ld a,(M4_AR)
        or a
        ld hl,SWRAM+M8_PENFA
        ld a,4*(48+M8_PENF)
        jr nz,m8k2
        ld hl,M8_RUN1
        ld a,4*(16*P4_R13+M8_PENW)
        cp (hl)
        jr z,m8k6               ; (it begins at 2 already)
        ld (hl),a
        ld hl,M8_RUN1+2+36
        ld de,m8_e15
        ld bc,3
        ldir
        ld hl,M8_RUN1+2+35
        ld de,M8_RUN1+2+38
        ld bc,36
        lddr
m8k6:   ld hl,M8_RUN1+2
m8k2:   ld bc,0
m8k7:   ld (hl),c
        inc hl
        ld (hl),c
        inc hl
        ld (hl),c
        ret
m8k3:   ld a,(M4_AR)            ; 2: its own colour
        or a
        ld bc,1
        ld hl,SWRAM+M8_PENFA
        jr nz,m8k7
        ld hl,M8_RUN1
        ld a,4*(16*P4_R13+M8_PENW)
        cp (hl)
        ret nz                  ; (oc7: nothing was changed)
        inc hl
        inc hl
        jr m8k7
m8k5:   ld hl,M8_RUN1           ; 3: bank 1's run from the entry 3 on again
        ld a,4*(16*P4_R13+3)
        cp (hl)
        ret z
        push af
        ld a,(V9_VBL)           ; (this frame's run out)
        ld (M2V_T),a
        ld hl,X34_m2_blkw
        call m8k_34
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
m8k_34: ld a,FAR34_BANK
        jp fx_far
        endif

; ======================================================================================================================
; the round's own sprites (build/archive/oc3/format.md 6, 7)

; --- the lifts' cages (H4_LIFT: behind RoboCop, in front of whoever stands in one): the lift's x and its floor's y (msx/lift_far.asm; +12 is the
; V9958's: nobody keeps it here)
m8_cag: xor a                   ; (before the crowd: no fire yet)
        ld (m8_fn),a
        ld a,(r_flh)
        rrca
        call c,m8_flh
        if V9R9                 ; (ot2b) in the shaft they are layer A's (msx/v9k/v9pic9.asm n9_cg), on the top row, where it is the wall, lift 7's
        ld a,(m9_pt)            ; stands here alone
        or a
        ret z
        endif
        ld ix,LF_RAM+V9R9*6*LF_LEN
        ld b,6-V9R9*5
m8c1:   bit 7,(ix+0)            ; (there)
        jr z,m8c2
        push bc
        ld bc,N8_CAGE
        ld l,(ix+2)
        ld h,(ix+3)
        ld e,(ix+4)
        ld d,(ix+5)
        call M4_OBJ
        pop bc
m8c2:   ld de,LF_LEN
        add ix,de
        djnz m8c1
        ret

; --- (ot2b, 2026-12-24) his gun's flash (weapon 3's blast) stands in front of him, one or two sprites a line more than he has: on a full line it is what goes
; behind everybody for that picture, before the robots' fires (it is their list's first), not a man's legs at the table's end. Its entries are his first
; ones (msx/v9k/v9r4.asm m4_robo; what stands past the window's edge has none): as many as hold one of its cells, which no picture of him has
m8_flh: ld a,(g_ebe)
        bit 7,a                 ; (as a fire's behind the 128th entry: m8_fl has no room for the number and the mark)
        ret nz
        ld b,a                  ; B = the first, C = the one looked at
        ld c,a
m8h1:   ld a,(nsat)
        cp c
        jr z,m8h4
        ld l,c
        call m7_ent
        inc l
        ld l,(hl)               ; its slot, and that one's cell in DE
        ld h,0
        add hl,hl
        ld de,SLOTKEY
        add hl,de
        ld e,(hl)
        inc hl
        ld a,(hl)
        inc a
        jr nz,m8h5
        ld l,e                  ; a copy's slot (he flashes green, or stands high up: msx/v9k/v9pic4.asm r4_grn): its cell + 1 is in the directory
        ld h,GDIR/256
        inc l
        ld e,(hl)
        inc l
        ld d,(hl)
        dec de
        ld a,d
        inc a
m8h5:   dec a
        and 15
        ld d,a
        ld hl,m8_fla
m8h2:   ld a,(hl)               ; a run of the flash's cells: their high byte (0: no more), the first one's low byte, how many
        inc hl
        or a
        jr z,m8h4
        cp d
        ld a,e
        jr nz,m8h3
        sub (hl)
        inc hl
        cp (hl)
        inc hl
        jr nc,m8h2
        inc c
        jr m8h1
m8h3:   inc hl
        inc hl
        jr m8h2
m8h4:   ld a,c
        cp b
        ret z
        ld hl,m8_fn
        ld (hl),1
        inc l
        ld (hl),b
        inc l
        ld (hl),c
        ret
        include "T8_flash.inc"  ; m8_fla (tools/v9k/oc2b/mkv9p8.py)

; --- a dome robot's own picture (msx/v9k/v9mach7.asm m7_ro1: IX = its record, HL = N7_ROBOT): HL = its records (A kept). One whose place stands above
; the window's line N8_ROB_Y0 shows some of itself where the weapon's icon has one of bank 1's entries: the second ones do without it
m8_rtop: push af
        ld l,(ix+en_y-en_on)
        ld h,(ix+en_y-en_on+1)
        ld de,(camyw)
        or a
        sbc hl,de
        ld de,-N8_ROB_Y0
        add hl,de
        add hl,hl               ; CY: above it
        ld hl,N8_ROBTOP
        jr c,m8rt1
        ld hl,N8_ROBOT
m8rt1:  pop af
        ret

; --- a dome robot's fire (msx/v9k/v9mach7.asm m7_ro1: A = its picture, HL = N7_RFIRE, IX = the robot), in front of the robot. Five robots on RoboCop's
; floor are ten sprites a line: with him and a cage that is all there is, and what a line has past its 16th is the last robot's. So a fire with a piece on
; such a line goes behind everybody for that picture (m7_end), each one for itself: its entries are noted here
m8_fir: ld b,a
        ld a,(nsat)
        push af
        ld a,b
        call m7r2
        pop bc                  ; B = its first entry
        ld a,(nsat)
        cp b
        ret z                   ; (none of it on the window)
        bit 7,b                 ; (oc8: behind the 128th entry of a list longer than the table: m8_fl has no room for that number and the mark. It stays too)
        ret nz
        ld c,a
        ld hl,m8_fn
        ld a,(hl)
        cp M8_FN                ; (no place for a ninth one's: it stays where it is)
        ret nc
        inc (hl)
        add a,a
        add a,m8_fl&255
        ld l,a
        ld (hl),b
        inc l
        ld (hl),c
        ret
m8_ftc: ld a,(m8_fn)            ; (m7_end, a band of lines past 16 in D, E: m7_tc) the fires with a piece on it are marked (DE kept)
        or a
        ret z
        ld b,a
        ld hl,m8_fl
m8o1:   ld c,(hl)
        inc l
        bit 7,c                 ; (marked on another band)
        jr nz,m8o2
        push bc
        push hl
        ld a,(hl)
        ld b,8
        call m7_tc
        pop hl
        ld bc,m7_n0
        ld a,(bc)
        bit 3,a
        jr z,m8o3
        res 3,a
        ld (bc),a
        dec l
        set 7,(hl)
        inc l
m8o3:   pop bc
m8o2:   inc l
        djnz m8o1
        ret
m8_frt: ld a,(m8_fn)            ; the marked ones to the table's end, in their order. (They stand behind the other groups that give way: only their own
        or a                    ; places go down by those that went before)
        ret z
        ld b,a
        ld e,0                  ; E = how many entries have gone
        ld hl,m8_fl
m8o4:   ld a,(hl)
        inc l
        sub 128
        jr c,m8o5
        sub e
        ld c,a
        ld a,(hl)
        sub e
        push hl
        push de
        push bc
        call m7_rt              ; (A = how many)
        pop bc
        pop de
        add a,e
        ld e,a
        ld hl,m7_gs
        ld a,c
        cp (hl)
        call c,m7_dn            ; (his gun's flash, the list's first: it stood in front of the grenades, whose places go down by it too)
        pop hl
m8o5:   inc l
        djnz m8o4
        ret

; --- the turrets $1F, 34 of the 46 fixed fighters (msx/fighters.inc: FF_ST a byte a record, FF_S a slot's five), behind the enemies (H4_L1)
M8_FITN:   equ 46-V9R9            ; (ot2b: map 7 has 45; before its use: z80asm)
m8_tur: ld hl,FF_ST
        ld ix,m8_fit
        ld b,M8_FITN            ; (m8_fit's records)
m8t1:   ld a,(hl)               ; waiting (0), gone (FFh), or 1 + its slot
        dec a
        cp FF_SLOTS
        jr nc,m8t2
        ld e,a
        ld a,(ix+1)             ; (a beam or a spike: no place here)
        or a
        jr z,m8t2
        ld a,e
        push hl
        push bc
        call m8_tu1
        pop bc
        pop hl
m8t2:   inc l
        ld de,4
        add ix,de
        djnz m8t1
        ret
m8_tu1: ld c,a                  ; A = its slot, IX -> its place
        add a,a
        add a,a
        add a,c
        ld l,a
        ld h,0
        ld de,FF_S+3
        add hl,de
        ld a,(hl)               ; its picture, 1 on
        dec a
        cp 7
        ret nc
        push af
; Green in the tick of a hit that leaves it alive and in the next one, as round 7's (msx/v9k/v9mach7.asm m7_fx): a picture that finds less energy than the
; one before does. m8_ts, by slot: its energy in bits 4 to 7, bit 2 while the two ticks run; m8_tt, by slot: the hit's tick, by the round's own count
; (cr_tk), whole: of a count of two bits pictures four ticks apart see nothing go by, and the turret stayed green
        inc hl
        ld a,(hl)
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a                  ; E = its energy
        ld a,(cr_tk)
        ld d,a
        ld b,0
        ld hl,m8_ts
        add hl,bc
        ld a,(hl)
        and 0F0h
        cp e
        jr z,m8t4
        ld a,e
        jr c,m8t3               ; (more than before: it has just come)
        or 4
        ld (hl),a
        ld a,l
        add a,M8_TT
        ld l,a
        ld (hl),d
        inc b                   ; B = 1: green
        jr m8t6
m8t3:   ld (hl),a
        jr m8t6
m8t4:   bit 2,(hl)
        jr z,m8t6
        ld a,l
        add a,M8_TT
        ld l,a
        ld a,d
        sub (hl)
        cp 2
        jr nc,m8t5
        inc b
        jr m8t6
m8t5:   ld a,l
        sub M8_TT
        ld l,a
        res 2,(hl)
m8t6:   ld e,(ix+2)             ; a piece on the HUD's lines (its first under N8_TUR_Y0, its last past N8_TUR_Y1) has its colours in bank 1. It is the
        ld d,(ix+3)             ; same 16 x 16 at y - 15 in every picture
        ld hl,(camyw)
        ex de,hl
        or a
        sbc hl,de
        ex de,hl                ; DE = y - camyw
        ld hl,N8_TURTOP
        ld a,d
        or a
        jr nz,m8t7
        ld a,e
        sub N8_TUR_Y0+15
        cp N8_TUR_Y1-15-N8_TUR_Y0+1
        jr nc,m8t7
        ld hl,N8_TURRET
m8t7:   pop af
        push bc
        call m7_no
        pop af                  ; (A = 1: green)
        ld l,(ix+0)
        ld h,(ix+1)
        ld e,(ix+2)
        ld d,(ix+3)
        jp m7r3

; --- the list is whole (msx/v9k/v9mach7.asm m7_end), and layer A shows a beam or a spike: everybody from the enemies on stands behind it (bit 5), who is
; before them in the table stands before it. (The V9990 takes a dot's first sprite, then asks that one's bit: nobody without it may stand behind one that
; has it. The groups that give way on a full line are the only ones that do.)
m8_beh:
        if V9R9 = 0
        ld a,(m8_pw)            ; (oc7) or POWER, and nothing else: msx/v9k/v9hud8.asm
        or a
        jp nz,m8_pwt
        endif
        if V9R9
        ld a,(m7_gs)            ; (ot2b: the grenades too: the cages' depth)
        else
        ld a,(m7_ge)
        endif
        ld l,a
        ld a,(nsat)
        sub l
        ret z
        ld b,a
        call m7_ent
        inc hl
        inc hl
        inc hl
        ld de,4
m8b1:   set 5,(hl)
        add hl,de
        djnz m8b1
        ret
        if V9R9                 ; the dome robots' bombs (m7_bmb); (ot2b) the later place in front, as everywhere in the arcade's lists
m8_bms: dw DBM_S8, DBM_S7, DBM_S6, DBM_S5, DBM_S4, DBM_S3, DBM_S2, DBM_S1, DBM_S0
        else
m8_bms: dw DBM_S0, DBM_S1, DBM_S2, DBM_S3, DBM_S4, DBM_S5, DBM_S6, DBM_S7, DBM_S8
        endif
        if ($-m8_bms != 2*DBM_N6) | ((FF_ST & 255)+46 > 256) | (FF_SLOTS > 24)
        error "msx/v9k/v9pic8.asm: the bombs' or the fixed fighters' places moved"
        endif
        if V9R9
m8_fit:                         ; (ot2b) map 7's 45 (ff_m7: tests/test_ot2b.py)
        dw 503,1567, 503,1679, 263,1567, 0,0, 0,0, 0,0
        dw 311,1567, 263,1439, 455,1439, 503,1311, 0,0, 0,0
        dw 0,0, 311,1311, 263,1311, 263,1183, 0,0, 503,1183
        dw 263,1055, 295,1055, 471,1055, 503,1055, 263,927, 327,927
        dw 439,927, 503,927, 263,799, 327,799, 439,799, 503,799
        dw 263,671, 295,671, 439,655, 503,671, 503,543, 0,0
        dw 0,0, 0,0, 311,543, 263,543, 263,383, 311,383
        dw 327,383, 359,383, 375,383
        if $-m8_fit != 4*45
        error "msx/v9k/v9pic8.asm: m8_fit is not 45 records"
        endif
        else
m8_fit:                         ; the 46 fixed fighters' places by record, 0 for a beam or a spike (tools/mkrom.py's ff_tab.inc ff_m6: tests/test_oc2b.py)
        dw 263,1055, 327,1055, 375,1055, 423,1055, 487,1055, 0,0
        dw 0,0, 0,0, 0,0, 0,0, 0,0, 0,0
        dw 0,0, 0,0, 695,1055, 759,1055, 759,1167, 679,927
        dw 759,927, 487,927, 0,0, 0,0, 0,0, 263,799
        dw 311,799, 455,799, 519,799, 615,799, 711,799, 759,671
        dw 711,671, 679,671, 583,671, 487,671, 375,671, 263,671
        dw 343,543, 375,543, 407,543, 439,543, 471,543, 519,543
        dw 551,543, 583,543, 615,543, 759,543
        if $-m8_fit != 4*46
        error "msx/v9k/v9pic8.asm: m8_fit is not 46 records"
        endif

        include "T8_grid.inc"   ; n8_beam, n8_spike: by picture (0: empty), row by row, two names a row, one byte each (tools/v9k/oc2b/mkv9p8.py)
        include "T8_rob.inc"    ; n8_b3robots, n8_b3walk; n8_rbob (step oc5's)
        endif

; ======================================================================================================================
; the pieces over page 0, behind msx/v9k/v9mach7.asm's (msx/v9k/v9lay4.inc)
m8_ovl:
        dw X31_pr_2+6, 1        ; (oc8) the engine's own two compares with the table's 125 (msx/v9k/v9r.asm pr_2, ps_x: who flashes green, and a list nearly
        db 125+M8_OVER          ; full, are drawn there): as h7_pr's (tests/test_oc8.py asks what stands there before)
        dw X31_ps_x+17, 1
        db 125+M8_OVER
        dw M8_R1, m8a_e-m8a_s
m8a_o:  org M8_R1
m8a_s:
; --- in the blank that shows the picture (H4_VBL: the interrupts on, V9_BUSY 1): the names that came with it
h8_vbl: ld hl,M8_NQ
        call h8_snd
        xor a
        ld (M8_NQ),a
h8_rob: ret                     ; (H8_ROB: step oc5's, when what it sends is more than the queue holds)
        nop
        nop
h8_snd: ld a,(hl)               ; (M8_SEND) HL -> a list
        or a
        ret z
        inc hl
        ld c,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld b,a                  ; B = the rows (bit 7: words), C = a row's bytes
        ld a,c
        cp 4
        jr z,h8f0
h8n1:   push bc
        xor a
        di                      ; the write address, the run whole: a line's interrupt selects other registers
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        ld a,7
        out (V9_REG),a
        ei
        ld a,b
        ld b,c
        ld c,V9_VRAM
        rla
        jr c,h8n3
        xor a
h8n2:   outi                    ; a name's low byte, its high one 0 (Z with the last: OUT keeps it)
        out (V9_VRAM),a
        jr nz,h8n2
        jr h8n4
h8n3:   otir
h8n4:   pop bc
        ld a,e                  ; the row under it
        add a,128
        ld e,a
        jr nc,h8n5
        inc d
h8n5:   dec b
        ld a,b
        and 07Fh
        jr nz,h8n1
        jr h8_snd
h8f0:   ld a,b                  ; two names a row, words: a beam or a spike. B = all their bytes
        add a,a
        add a,a
        ld b,a
        ld c,V9_VRAM
h8f1:   xor a
        di
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        ld a,7
        out (V9_REG),a
        ei
        ld a,e
        add a,128
        ld e,a
        jr nc,h8f2
        inc d
h8f2:   outi
        outi
        outi
        outi
        jr nz,h8f1
        jr h8_snd
; --- at the VI that shows it, the interrupts off, before the scrolls (msx/v9k/v9r4.asm m4_vi): layer A's bank now, bank 3's colours into the blank's
; runs, which line 227 of this blank writes
h8_vi:  ld b,a
        xor a
        ld (m8_vp),a
        if V9R9
        ld a,(m9_pt)            ; (ot2b) the part of the picture that shows from here on (msx/v9k/v9part9.asm)
        ld (m9_shown),a
        res 7,b                 ; (bank 0 is a bank too: m8_vp has bit 7)
        endif
        ld a,13
        out (V9_SEL),a
        ld a,b
        out (V9_REG),a
        ld hl,M8_B3
        ld de,SWRAM+N8_B3AT0
        ld bc,3*N8_B3N0
        ldir
        ld de,SWRAM+N8_B3AT1
        ld c,45-3*N8_B3N0
        ldir
        ret
        if $ > M8_R1E
        error "msx/v9k/v9pic8.asm: its code in page 0 reaches the names' queue"
        endif
        if (h8_vbl != M8_VBL) | (h8_snd != M8_SEND) | (h8_rob != H8_ROB) | (h8_vi != M8_VI)
        error "msx/v9k/v9ram8.inc: M8_VBL, M8_SEND, H8_ROB or M8_VI are not msx/v9k/v9pic8.asm's"
        endif
m8a_e:  org m8a_o+(m8a_e-m8a_s)
        dw H4_VBL, 3
        jp h8_vbl
        dw 0
