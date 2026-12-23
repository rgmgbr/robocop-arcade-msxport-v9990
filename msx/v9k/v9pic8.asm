; msx/v9k/v9pic8.asm (FAR53, in msx/v9k/v9mach8.asm; oc2b, 2026-12-23): round 8's layers (OMNI's own building, the code's map 6): the scenery's rows as the
; camera climbs and falls, the beams and the spikes in layer A, and layer A's change of hands between the walk and the two big robots
; (build/archive/oc3/format.md 4, 5). Everything a picture needs of them is made with the picture and sent in the blank that shows it, before its new
; scroll: m8_pic puts names into the queue M8_NQ (msx/v9k/v9ram8.inc), H4_VBL's M8_VBL sends them. The blank maps no bank.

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
m8_pic: ld de,M8_NQ
        ld a,(M4_AR)
        ld hl,m8_vf
        cp (hl)
        call nz,m8_vw
        call m8_gr
        call m8_rg
        call m8_wr
        ld a,(M4_AR)
        or a
        call nz,m8_rob
        xor a
        ld (de),a
        ld (m8_qp),de
        ret
; Step oc5's: the two big robots' names, in the pictures whose layer A is theirs (M4_AR 1). DE = the queue's next free place, which it gives back (M8_NQE:
; the queue's end; a byte must be left for the list's end). When m8_vf has just turned 1 (m8_vp is 3 in that picture) the layer is empty: the robots
; whole. What the queue has no room for goes out by H8_ROB, in the same blank
m8_rob: ret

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
; m8_k = how many places, from 0 on, hold the lower one. A row a picture, more only when more are owed and the queue has the room
m8_rg:  ld hl,M8_NQE-261
        or a
        sbc hl,de
        ret c                   ; (no room beside the beams: with the next picture)
        call m8_kw
        ld hl,m8_k
        cp (hl)
        ret z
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

; --- the beams $18 and the spikes $17 (msx/fighters.inc's records 5 to 13 and 20 to 22), names of layer A in the walk. Three of them stand side by side on
; the same rows: a group's names go out together when one of the three changes. A group shows its three pictures from the camera's y +0 on; above that it
; is off the window (the last of its lines leaves it 36 lines before) and is wiped, long before its rows come round again; from +2 on, under it, it waits
; as it stands
m8_gr:  ld ix,m8_grp
        ld iy,m8_gf
        ld b,4
        xor a
        ld (m8_bh),a
m8g1:   push bc
        push de
        ld hl,(cam_y)
        ld e,(ix+2)
        ld d,(ix+3)
        or a
        sbc hl,de
        jp nc,m8g8
        add hl,de
        ld e,(ix+0)
        ld d,(ix+1)
        or a
        sbc hl,de
        ccf
        sbc a,a
        ld e,a                  ; E = FFh on the window or near it, else 0
        ld d,(ix+4)
        ld hl,m8_gt
        ld b,3
m8g2:   push bc
        push hl
        ld a,d
        inc d
        call m8_ff
        and e
        pop hl
        ld (hl),a
        inc hl
        ld b,a
        ld a,(m8_bh)
        or b
        ld (m8_bh),a
        pop bc
        djnz m8g2
        ld hl,(m8_gt)
        ld a,(m8_gt+2)
        cp (iy+2)
        jr nz,m8g3
        ld a,h
        cp (iy+1)
        jr nz,m8g3
        ld a,l
        cp (iy+0)
        jp z,m8g8
m8g3:   ld (iy+0),l
        ld (iy+1),h
        ld a,(m8_gt+2)
        ld (iy+2),a
        pop hl                  ; HL = the queue's place
        ld a,(ix+5)             ; the entry: the rows, the names a row, the first one's address
        ld (hl),a
        inc hl
        ld a,(ix+6)
        ld (hl),a
        inc hl
        ld a,(ix+7)
        ld (hl),a
        inc hl
        ld a,(ix+8)
        ld (hl),a
        inc hl
        push hl
        ld b,(ix+9)             ; the names, 0 first
        xor a
m8g4:   ld (hl),a
        inc hl
        djnz m8g4
        ex (sp),hl              ; (the next free place under it) HL = its first name
        push iy
        ld b,3
m8g5:   push bc
        push hl
        ld a,(iy+0)
        inc iy
        or a
        jr z,m8g7
        ld e,(ix+11)            ; DE = its picture's names: 2 x the rows each
        ld d,(ix+12)
        push hl
        ex de,hl
        ld c,(ix+5)
        sla c
        ld b,0
m8g6:   add hl,bc
        dec a
        jr nz,m8g6
        pop de
        ld b,(ix+5)
m8g9:   ld a,(hl)               ; a row's two
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        inc hl
        ld a,(ix+6)
        dec a
        add a,e
        ld e,a
        jr nc,m8g10
        inc d
m8g10:  djnz m8g9
m8g7:   pop hl
        ld c,(ix+10)
        ld b,0
        add hl,bc
        pop bc
        djnz m8g5
        pop iy
m8g8:   pop de
        ld bc,3
        add iy,bc
        ld c,13
        add ix,bc
        pop bc
        dec b
        jp nz,m8g1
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
; the camera's y from which on it shows, and up to which it changes; its first record; its rows, its names a row, the first one's address, all of them;
; from one of the three to the next; the pictures. The second floor's beams at 311, 343, 375; the third's spikes at 663, 679, 695
m8_grp: dw 740, 2000            ; the beams at x 535, 567, 599, y 1135
        db 8, N8_BEAMH, 10
        dw 0C000h+128*0+2*34
        db 10*N8_BEAMH, 4
        dw n8_beam
        dw 612, 996             ; the beams at 311, 343, 375, y 1007
        db 20, N8_BEAMH, 10
        dw 0C000h+128*48+2*6
        db 10*N8_BEAMH, 4
        dw n8_beam
        dw 884, 2000            ; the spikes at 535, 551, 567, y 1247
        db 5, N8_SPIKEH, 6
        dw 0C000h+128*18+2*34
        db 6*N8_SPIKEH, 2
        dw n8_spike
        dw 884, 2000            ; the spikes at 663, 679, 695, y 1247
        db 11, N8_SPIKEH, 6
        dw 0C000h+128*18+2*50
        db 6*N8_SPIKEH, 2
        dw n8_spike
        if (N8_BEAMH != 14) | (N8_BEAMDX != -7) | (N8_BEAMDY != -111) | (N8_SPIKEH != 10) | (N8_SPIKEDX != -7) | (N8_SPIKEDY != -79)
        error "msx/v9k/v9pic8.asm: m8_grp's places are not oc3's"
        endif

; --- layer A back in the walk's hands: the robots' fifteen rows of names (45 to 59) are wiped, four a picture. They come into the window 100 lines of the
; camera after the change at the soonest; the robots' layer does not come back before the last of them is gone (msx/v9k/v9r4.asm m4_cam)
m8_wr:  ld b,4
m8w1:   ld a,(m8_wp)
        or a
        ret z
        ld hl,M8_NQE-69
        or a
        sbc hl,de
        ret c
        ld a,(m8_wp)
        dec a
        ld (m8_wp),a
        add a,45
        ld c,a
        ex de,hl
        ld (hl),1               ; a row of 64 names
        inc hl
        ld (hl),64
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
        push bc
        ld b,64
        xor a
m8w2:   ld (hl),a
        inc hl
        djnz m8w2
        pop bc
        ex de,hl
        djnz m8w1
        ret

        include "T8_grid.inc"   ; n8_beam, n8_spike: by picture (0: empty), row by row, two names a row, one byte each (tools/v9k/oc2b/mkv9p8.py)
        include "T8_rob.inc"    ; n8_b3robots, n8_b3walk; n8_rbob (step oc5's)

; ======================================================================================================================
; the pieces over page 0, behind msx/v9k/v9mach7.asm's (msx/v9k/v9lay4.inc)
m8_ovl:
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
; --- at the VI that shows it, the interrupts off, before the scrolls (msx/v9k/v9r4.asm m4_vi): layer A's bank now, bank 3's colours into the blank's
; runs, which line 227 of this blank writes
h8_vi:  ld b,a
        xor a
        ld (m8_vp),a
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
