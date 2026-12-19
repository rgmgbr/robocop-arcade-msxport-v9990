; msx/v9k/v9gate4.asm (FAR36, jy5, 2026-12-18): round 4's (map 4, the junk yard) crowd gate: the user's rule (2026-12-02,
; option 1): when the crowd would pass 16 sprites on a line, the next enemy waits out of the window until there is room;
; every character is shown, in its own colours, without flicker. Map 1's and map 2's gates are FAR24's (msx/v9k/v9gate.asm,
; full). The bank lies among the high blobs (Makefile: --blobhi FAR36=!...), at ROOMB's end, so that no other bank moves; a
; later far bank must follow it in the command (tools/mkrom.py numbers them).
;
; Chosen on the arcade's own runs (tools/v9k/jy5/g4_replay.py on jy1's 16, with jy3's records; docs/V9990_PLAN.md, JY5):
; - A queue's head comes when every line of its room (its type's pictures at its record's y, g4_types) stays at 15 or less with
;   - the last picture's counts (msx/v9k/v9r.asm LINECNT: the HUD, the machines and their covers, RoboCop, the shots, the
;     crowd, the solids, all that the V9990 was given);
;   - those let in and not on the window yet, by their rooms (so several may come in one tick, as the arcade's groups);
;   - a slab that falls or is about to: 3 a line down to the ground;
;   - what grows: RoboCop's jump over him, a body where a walker stands (two more on its 16 lowest lines), a trooper's bullets;
;   - who is in the air between the girders and the street: 3 a line where he comes down; RoboCop over the street (on the lift, up
;     high, jumping): 4 a line on his height there (g4_down).
; - Refused G4_PAT times (two seconds), the last one is left out ("until there is room": the crowd that stays never leaves its whole room).
; - Never held: the throwers that stand on their ledges ($1D v2: they can come from nowhere else), the slabs (their fall is
;   the arcade's), the motorcycle. They pass those that wait (g4_first).
; - Who waited comes in from out of the view: at his record's place while that lies there, else at the edge he was to come from,
;   on his record's level; where that level has ended (g4_way), at the other edge; else down to the street, from his own edge, or from
;   the other where no street lies under his (the sniper never: he waits for his girder). Nobody is put where the map has
;   ended; with no street at either edge (or no more girders) he stays behind at his record's place, out of the view: the boss
;   waits for everybody. g4_place; the fixed code's spt_n takes it (J4_LT).
; - The round's first tick: each at his record's place, as in the arcade (the window is still shut).
; - Nobody is dropped: G4_MAX refusals (8 s) and he comes whatever the count.
; - Its time: a head that waits is asked every second tick, the two queues in turn (J4_GH); what runs for every enemy lies in
;   RAM (J4_LV, J4_RW): the R800 reads the cartridge at about a microsecond a byte.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM (LINECNT, the gate's bytes)
        include "far24x.inc"    ; FAR24's own labels (X24_...)
        include "v9ram4.inc"    ; map 4's segments, M4W1
        include "v9rul4.inc"    ; (jy10) the rules' page
        include "far2x.inc"     ; FAR2's, FAR10's, FAR12's, FAR14's own labels: the pieces' entries
        include "far10x.inc"
        include "far12x.inc"
        include "far14x.inc"

        org FAR_AT
j_g4_gatef:   jp g4_gate
j_r4_onf:     jp r45_on               ; (nf2: map 3's places too)
j_r4_ramf:    jp r4_ram
j_x7_m4f:     jp x7_m4
j_r4_rulf:    jp r4_rul
        if (j_g4_gatef-g4_gatef) | (j_r4_ramf-r4_ramf) | (j_x7_m4f-x7_m4f) | (j_r4_rulf-r4_rulf)
        error "msx/v9k/v9gate4.asm: the jump table is not msx/equ.inc's"
        endif

G4_PAT:    equ 30               ; the decisions (one every second tick) a head is refused on the whole count
G4_MAX:    equ 125              ; and at most
G4_ROOM:   equ 16               ; a line that reaches it has no room
g4_y:      equ g_mx             ; word: the y the head's room is counted at
g4_w0:     equ g_gy             ; word: the world line of GWORK's first
g4_rw:     equ g_wt+4           ; word: the head's rows (the third queue's wait: none on map 4)
g4_late:   equ g_cert           ; 1: what grows left out

g4_gate:                        ; (g2_gate, or J4_GH at once) C = a slot's queue, its head waiting for a free slot: CY it comes
        ld a,1                  ; now, NC it waits (BC spent; IX, IY, 8000h's bank kept)
        ld (g_on),a             ; (no record dropped: v9g_full, v9g_bike, msx/ram2.asm x_q_exp)
        push ix
        push iy
        ld a,(sh_8)
        push af
        call g4_go
g4_end: pop de                  ; (D = the caller's bank at 8000h)
        push af
        ld a,d
        call map8
        pop af
        pop iy
        pop ix
        ret

g4_go:  ld hl,0FFFFh            ; (as recorded)
        ld (G4_X),hl
        ld a,c
        ld (g_q),a
        ld a,(g_tick)           ; a new tick: no refusal yet
        ld hl,g_rtk
        cp (hl)
        jr z,g4g1
        ld (hl),a
        inc hl
        ld (hl),0               ; (g_ref)
g4g1:   ld hl,sp_ap             ; the street's records apart join its queue as it has room, before every head that goes: with eight
        ld b,7                  ; gone in one tick (he rides the lift up) the queue was empty, nobody asked here again and four
        xor a                   ; men stood apart for 36 s
g4g0:   or (hl)
        inc hl
        djnz g4g0
        ld a,FAR24_BANK
        ld hl,X24_g_join
        call nz,fx_far
        call g4_first           ; those that never wait before those that do
        call g4_head            ; A = the head's record
        call g4_never
        jp z,g4y0
        call sp_rec             ; IX -> it (its map's list at 8000h)
        ld a,(ix+0)
        call g4_type
        jp z,g4y0               ; (a type with no room here: the pair)
        ld (g4_rw),hl
        ld a,(V9_HOLD)          ; the round's opening (1-7Fh; a new life's is 80h on): the men of its first tick stand at their
        dec a                   ; records' places, as in the arcade, on the window (0, 4, 5, 6) and beside it: record 3, 23 px out
        cp 7Fh                  ; of it, heads their queue, and told to wait for a picture he held the others back until they came
        jp c,g4_yes             ; from an edge (the lines' counts: tools/v9k/jy4/j4chk.py)
        call g4_place           ; where it comes in: (G4_X), (g4_y); CY nowhere now: it waits
        jr c,g4_no
        call g4_wait            ; DE = its refusals
        ld a,d
        or a
        jp nz,g4_yes
        ld a,e
        cp G4_MAX
        jp nc,g4_yes
        cp G4_PAT
        sbc a,a
        inc a
        ld (g4_late),a
        call g4_span            ; its lines on the window, with the last picture's counts in GWORK
        jp c,g4_yes             ; (none)
        ld hl,(g4_rw)           ; + its room
        ld de,(g4_y)
        call g4_rows
        ld a,(ix+0)             ; (a trooper's bullets)
        cp 008h
        jr nz,g4g2
        ld hl,(g4_rw)
        ld de,(g4_y)
        call g4_grow
g4g2:   call g4_live            ; + the crowd
        ld a,(g4_late)
        or a
        call z,g4_robo          ; + RoboCop's jump
        call g4_down            ; + his room on the street while he is over it
        ld hl,GWORK
        ld a,(g_n)
        ld b,a
        ld c,G4_ROOM
        call J4_CK
        jr nc,g4_yes
g4_no:                          ; it waits: its queue refused for this tick (J4_GH), one more refusal
        ld a,(g_q)
        inc a
        ld hl,G4_WAS
        or (hl)
        ld (hl),a
        call g4_no0
        call g4_wait
        inc de
        ld (hl),d
        dec hl
        ld (hl),e
        or a
        ret
g4_no0: ld a,(g_q)
        inc a
        ld hl,g_ref
        or (hl)
        ld (hl),a
        or a
        ret
g4_yes:                         ; it comes: its wait counted
        ld a,(g_q)
        cpl
        dec a                   ; (FEh, FDh: its bit's complement)
        ld hl,G4_WAS
        and (hl)
        ld (hl),a
        call g4_wait
        ld a,d
        or e
        jr z,g4y9
        ld (hl),0
        dec hl
        ld (hl),0
        ld hl,(g_nh)
        inc hl
        ld (g_nh),hl
        ld hl,(g_sw)
        add hl,de
        ld (g_sw),hl
        ld hl,(g_mw)
        or a
        sbc hl,de
        jr nc,g4y9
        ld (g_mw),de
        jr g4y9
g4y0:   ld de,0                 ; (no wait of its own: the head behind it keeps its count)
g4y9:   scf                     ; (the checks' label: (g_q) the queue, DE the refusals, (G4_X) the place)
        ret

g4_wait:                        ; DE = the queue's head's refusals, HL -> their high byte
        ld a,(g_q)
        add a,a
        ld e,a
        ld d,0
        ld hl,g_wt
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ret

g4_head:                        ; A = the head's record (C = the queue; DE, HL spent)
        ld a,(g_q)
        ld c,a
        call spq_of
        inc hl
        ld e,(hl)
        inc hl
        ld d,0
        add hl,de
        ld a,(hl)
        and 07Fh
        ret

g4_never:                       ; A = a record: Z one that never waits (BC, HL spent)
        ld hl,g4_nv
        ld bc,g4_nve-g4_nv
        cpir
        ret
g4_nv:  db 0, 9, 18, 19         ; $1D v2 (tests/test_jy5.py compares the list with the map's)
        db 13, 21, 22, 23       ; the slabs $12
        db 58                   ; the motorcycle $05
g4_nve:

g4_first:                       ; one of them behind the queue's head: up by its places to the head (records and cameras), in
        ld a,(g_q)              ; one pass from the tail, once after each record that joined the queue
        ld c,a
        call spq_of             ; HL -> the queue
        ld a,(hl)
        cp 2
        ret c
        ld b,a
        dec b                   ; B = a place from the head
        inc hl
        ld (g4_rw),hl           ; -> the head's index, the records after it
        add a,(hl)
        and SP_WAIT-1
        inc a                   ; its tail's place + 1 (0: never looked at)
        ld hl,G4_TL
        bit 0,c
        jr z,g4f0
        inc hl
g4f0:   cp (hl)
        ret z
        ld (hl),a
g4f1:   push bc
        ld hl,(g4_rw)
        ld a,(hl)
        add a,b
        and SP_WAIT-1
        ld b,a                  ; B = its entry, C = the one before
        dec a
        and SP_WAIT-1
        ld c,a
        inc hl
        ld e,c
        ld d,0
        push hl
        add hl,de
        ex de,hl                ; DE -> the one before's record
        pop hl
        ld a,l
        add a,b
        ld l,a
        jr nc,g4f2
        inc h
g4f2:   ld a,(hl)               ; HL -> its record
        push bc
        push hl
        and 07Fh
        call g4_never
        pop hl
        pop bc
        jr nz,g4f9
        ld a,(de)
        push bc
        push hl
        and 07Fh
        call g4_never
        pop hl
        pop bc
        jr z,g4f9               ; (both: in their order)
        call g4f_sw             ; the records
        ld a,(g_q)              ; the cameras
        or a
        ld hl,sp_qc
        jr z,g4f3
        ld hl,sp_qc+2*SP_WAIT
g4f3:   push hl
        ld a,c
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ex de,hl                ; DE -> the one before's word
        pop hl
        ld a,b
        add a,a
        ld c,a
        ld b,0
        add hl,bc
        call g4f_sw
        inc hl
        inc de
        call g4f_sw
g4f9:   pop bc
        djnz g4f1
        ret
g4f_sw: ld a,(de)               ; (HL) and (DE) change places (BC, DE, HL kept)
        push bc
        ld c,(hl)
        ld (hl),a
        ld a,c
        ld (de),a
        pop bc
        ret

; --- where the head comes in (IX -> its record): (G4_X) FFFFh its record's place, else its x; (g4_y) the y its room is
; counted at. CY: nowhere now
G4_RX:     equ 272              ; out of the right edge, as the arcade's records (270-304 px from the view's left)
G4_LX:     equ -16              ; out of the left one (-16 to -48)
G4_ST:     equ 735              ; the street
g4_place:
        ld l,(ix+8)
        ld h,(ix+9)
        ld (g4_y),hl
        ld l,(ix+6)
        ld h,(ix+7)
        ld de,(cam_x)           ; (the view's left edge less 256)
        or a
        sbc hl,de
        ld de,-256-264
        add hl,de
        ld a,h                  ; its record's place still out of the right edge, 264 to 311 px,
        or a
        jr nz,g4p1
        ld a,l
        cp 48
        ccf
        ret nc
g4p1:   ld de,264+56
        add hl,de
        ld a,h                  ; or out of the left one, -56 to -9: as recorded
        or a
        jr nz,g4p2
        ld a,l
        cp 48
        ccf
        ret nc
g4p2:   ld a,(g_q)              ; the edge it was to come from: by the camera as its record came into view
        ld c,a
        call spq_of
        inc hl
        ld a,(hl)
        call spc_of
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld l,(ix+6)
        ld h,(ix+7)
        or a
        sbc hl,de
        ld de,-256-128
        add hl,de               ; CY: the right one
        ld b,0
        jr nc,g4p3
        inc b
g4p3:   call g4_edge
        ld a,(ix+0)             ; (a trooper flies)
        cp 008h
        jr z,g4p8
        call g4_way             ; ground on its level there?
        jr nz,g4p8
        call g4_oth             ; at the other edge?
        jr nz,g4p8
        ld a,(ix+0)
        cp 00Fh                 ; the sniper waits for his girder, till the arena: no more of them there
        jr nz,g4p5
        ld a,(cam_x+1)
        cp (1792-256)/256
        ret c
        jr g4p7
g4p5:   ld de,G4_ST             ; down to the street, from its own edge if there is one under it, else from the other: none
        ld (g4_y),de            ; where the map has ended (the left edge at the round's start: two men fell out of the world there)
        call g4_oth
        jr nz,g4p8
        call g4_oth
        jr nz,g4p8
        ld l,(ix+8)             ; on neither: RoboCop has left his street for good (the arena: he would wait for ever, and the boss
        ld h,(ix+9)             ; for him). His record's place, if that is out of the view: he stays behind
        ld (g4_y),hl
        ld de,(cam_y)
        or a
        sbc hl,de
        ld de,-36               ; his feet under the window's top, his head over its bottom line?
        add hl,de
        ld de,212+63
        or a
        sbc hl,de
        jr nc,g4p7
        ld l,(ix+6)             ; and -32 to 287 px from its left edge?
        ld h,(ix+7)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-256+32
        add hl,de
        ld de,256+64
        or a
        sbc hl,de
        ret c                   ; in the view: nowhere now
g4p7:   ld hl,0FFFFh            ; (as recorded)
g4p8:   ld (G4_X),hl
        or a
        ret
g4_oth: ld a,b                  ; the other edge from now on: HL = its x, NZ ground there
        xor 1
        ld b,a
        call g4_edge
g4_way:                         ; HL = an edge's x, B = the edge: NZ ground there and 32 px on towards the view (HL, BC kept): put on
        ld de,(g4_y)            ; his girder's last pixels, or on a crate's top, a walker turned round and left, never seen (record
        push hl                 ; 7). The sniper stands: his place is enough. (jy8) And nothing solid on his feet's own line there:
        call gnd_probe          ; in the wall behind the lift (x 1520-1535: the right edge with the camera at 1248-1263) record 42
        pop hl                  ; fell out of the map and 43 stood sunk in the street; x 448-735 is the heap under the belt
        sub 1
        sbc a,a
        ret z
        call g4_gnd
        ret z
        ld a,(ix+0)
        cp 00Fh
        jr z,g4wy1
        push hl
        ld de,32
        bit 0,b
        jr z,g4wy0
        ld de,-32
g4wy0:  add hl,de
        call g4_gnd
        pop hl
        ret
g4wy1:  or a
        ret
g4_edge:                        ; B = 1 the right edge, 0 the left: HL = the x there
        ld hl,(cam_x)
        ld de,256+G4_LX
        bit 0,b
        jr z,g4e1
        ld de,256+G4_RX
g4e1:   add hl,de
        ret
g4_gnd:                         ; HL = an x: NZ ground at most 48 px under the record's y (a record may begin in the air: 575 over
        push bc                 ; the girder at 591); HL, BC kept
        ld de,(g4_y)
        inc de
        ld b,3
g4n1:   push hl
        call gnd_probe          ; (BC, DE kept)
        pop hl
        or a
        jr nz,g4n2
        push hl
        ld hl,16
        add hl,de
        ex de,hl
        pop hl
        djnz g4n1
g4n2:   pop bc
        or a
        ret

; --- the counts. GWORK: the head's lines on the window, g_n from the window's line g_top, the world line (g4_w0) on
g4_span:                        ; (g4_rw), (g4_y): CY none of its lines on the window; else the last picture's counts there
        ld hl,(cam_y)
        ld de,36
        add hl,de
        push hl                 ; the window's first world line
        ex de,hl
        ld hl,(g4_rw)
        inc hl
        ld a,(hl)
        inc hl
        ld b,(hl)               ; B = its lines
        ld l,a                  ; its first from its y
        rla
        sbc a,a
        ld h,a
        or a
        sbc hl,de
        ld de,(g4_y)
        add hl,de               ; HL = its first line on the window
        bit 7,h
        jr z,g4s1
        ld e,b                  ; over the window's top: what is left under it
        ld d,0
        add hl,de
        bit 7,h
        jr nz,g4s9
        ld b,l
        ld hl,0
        inc b
        dec b
        jr z,g4s9
g4s1:   ld a,h
        or a
        jr nz,g4s9
        ld a,212
        sub l
        jr c,g4s9
        jr z,g4s9
        cp b
        jr nc,g4s2
        ld b,a
g4s2:   ld a,b
        ld (g_n),a
        ld a,l
        ld (g_top),a
        pop de
        push hl
        add hl,de
        ld (g4_w0),hl
        pop hl
        ld h,LINECNT/256+40h    ; (jy10) they lie in the picture's page 0: through page 1, 16 lines a turn
        ld de,GWORK
        ld a,b
g4s3:   ld bc,16
        cp c
        jr nc,g4s4
        ld c,a
g4s4:   sub c
        push af
        ld a,R4_SEG
        di
        out (0FDh),a
        ldir
        ld a,R4_P1
        out (0FDh),a
        ei
        pop af
        jr nz,g4s3
        ret                     ; (NC)
g4s9:   pop hl
        scf
        ret

g4_rows:                        ; HL -> a type's rows, DE = its y: its room added to GWORK
        ld b,(hl)
        inc hl
        ld a,(hl)
        inc hl
        push hl
        ld l,a
        rla
        sbc a,a
        ld h,a
        add hl,de
        ex de,hl                ; DE = its first line
        pop hl
        inc hl                  ; (past its lines and its growth)
        inc hl
        inc hl
        inc hl
g4w1:   push bc
        ld b,(hl)
        inc hl
        ld c,(hl)
        inc hl
        push hl
        push de
        push bc
        ex de,hl
        call J4_RW
        pop bc
        pop de
        ld l,b
        ld h,0
        add hl,de
        ex de,hl
        pop hl
        pop bc
        djnz g4w1
        ret

g4_grow:                        ; HL -> a type's rows, DE = its y: what it may add to its picture
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld c,(hl)
        ld l,a
        rla
        sbc a,a
        ld h,a
        add hl,de
        jp J4_RW

g4_robo:                        ; RoboCop's jump: 3 a line over his head, 2 on his upper half
        ld hl,(ry)
        push hl
        ld de,-111
        add hl,de
        ld bc,63*256+3
        call J4_RW
        pop hl
        ld de,-48
        add hl,de
        ld bc,27*256+2
        jp J4_RW

g4_down:                        ; RoboCop up high, on the lift or in the air (over world y 688): he comes down among those on the
        ld hl,(ry)              ; street: 4 a line on his height there
        ld de,-688
        add hl,de
        ret c
        ld hl,G4_ST-63
        ld bc,64*256+4
        jp J4_RW

g4_live:                        ; every enemy alive, in any slot (J4_LV)
        ld hl,-(256-12)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld (J4_LX+1),hl
        ld iy,sl_blk
        ld b,2
        call J4_LV
        ld iy,XS_B2
        ld b,XS_N2
        call J4_LV
        ld iy,XS_BB
        ld b,XS_N2B
        jp J4_LV
g4_near:                        ; (J4_LV, IY -> an enemy off the window) within 64 px of it: let in, not on it yet: its room
        ld a,(iy+en_type-en_on)
        cp 012h
        jr z,g4_slab
        call g4_type
        ret z
        push hl
        ld l,(iy+en_x-en_on)
        ld h,(iy+en_x-en_on+1)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,64-256
        add hl,de               ; its x from the view's left edge + 64
        ld de,-(64+312)
        add hl,de
        pop hl
        ret c
        ld e,(iy+en_y-en_on)
        ld d,(iy+en_y-en_on+1)
        jp g4_rows
g4_slab:                        ; a slab: 3 a line from where it is down to the ground, once it falls (en_ph bit 1) or while
        ld e,(iy+en_y-en_on)    ; RoboCop is within 40 px more than the 96 it falls at (msx/far10.asm x_o12)
        ld d,(iy+en_y-en_on+1)
        bit 1,(iy+en_ph-en_on)
        jr nz,g4b1
        push de
        ld l,(iy+en_x-en_on)
        ld h,(iy+en_x-en_on+1)
        ld de,(rx)
        or a
        sbc hl,de
        call abs_hl
        ld de,137
        or a
        sbc hl,de
        pop de
        ret nc
g4b1:   ld hl,754
        or a
        sbc hl,de
        ret c
        ld a,h
        or a
        jr z,g4b2
        ld l,255
g4b2:   ld b,l
        inc b
        dec b
        ret z
        ld c,3
        ex de,hl
        jp J4_RW

g4_type:                        ; A = a type: HL -> its rows; Z none (A, BC, DE spent)
        ld hl,g4_tab
        ld de,2
        ld b,g4_tabn
g4t1:   cp (hl)
        inc hl
        jr z,g4t2
        add hl,de
        djnz g4t1
        xor a
        ret
g4t2:   ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or 1
        ret
; a type's room: the most sprites any of its pictures has on a line (tools/v9k/jy5/g4_replay.py cache: jy3's records); its
; rows, its first line from its y, its lines, what it may add (its first line from its y, its lines, the sprites), then each
; row's lines and sprites
g4_tab: db 001h
        dw g4_01
        db 02Bh
        dw g4_2b
        db 008h
        dw g4_08
        db 009h
        dw g4_09
        db 00Fh
        dw g4_0f
        db 01Dh
        dw g4_1d
        db 002h
        dw g4_02
g4_tabn:   equ 7
g4_01:  db 6, -63, 77, -15, 16, 2
        db 11, 1, 15, 2, 4, 3, 18, 2, 16, 4, 13, 2
g4_02:  db 2, -63, 96, 0, 1, 0
        db 74, 2, 22, 1
g4_08:  db 3, -47, 48, -36, 37, 2
        db 12, 2, 16, 3, 20, 2
g4_09:  db 6, -95, 109, -15, 16, 2
        db 12, 1, 32, 2, 4, 1, 16, 3, 32, 4, 13, 1
g4_0f:  db 6, -63, 76, -15, 16, 1
        db 8, 1, 10, 3, 12, 4, 34, 3, 9, 2, 3, 1
g4_1d:  db 6, -63, 74, -15, 16, 2
        db 16, 1, 16, 2, 16, 3, 16, 4, 5, 2, 5, 1
g4_2b:  db 5, -68, 78, -15, 16, 2
        db 21, 1, 32, 2, 16, 4, 2, 2, 7, 1

; --- map 4's explosions: the table EX4 (msx/ram.inc), filled by msx/ram2.asm x4_exs. ex4_step: a tick on, at the tick's start
; (J4_LF): before whoever makes one in it, so that picture 1 stands in its first tick alone, then 2 to 6 two ticks each, gone at
; + 11 (obj_0e $546C, its ticks at $54B2; MAME)
ex4_step:
        ld hl,EX4
        ld de,EX4_L-1
        ld b,EX4_N
exq1:   ld a,(hl)
        inc hl
        or a
        jr z,exq3
        dec (hl)
        jr nz,exq3
        ld (hl),2
        dec hl
        inc (hl)
        ld a,(hl)
        cp 7
        jr c,exq2
        ld (hl),0
exq2:   inc hl
exq3:   add hl,de
        djnz exq1
        ret
        if EX4_T-1
        error "msx/v9k/v9gate4.asm ex4_step: EX4_T is not 1"
        endif
x7_m4:                          ; the motorcycle's slot once it is dead (type $0E; msx/ram2.asm x4_ex7): it only counts the
        ld a,1                  ; death script ($5088: F2,1 F2,8 F2,0): D (msx/bike.asm ex_first), D + 2, D + 11 (MAME j4n:
        ld (en_hid),a           ; 1310, 1312, 1321), not drawn; with the third it becomes the wheels itself (the arcade's
        ld hl,en_anim           ; two $06: their first place x - 16, y - 16, MAME (1759, 549) at 1321), so that no enemy up
        inc (hl)                ; high keeps them away from slot 1
        ld a,(hl)
        cp 3
        ld hl,-16
        ld de,-12
        jr z,x7_ask
        cp 12
        ret nz
        ld hl,8
        ld de,-4
        call x7_ask
        ld a,006h
        ld (en_type),a
        ld hl,(en_svx)
        ld de,WHEEL_DX-16
        add hl,de
        ld (en_x),hl
        ld hl,(en_fire)
        ld de,-16
        add hl,de
        ld (en_y),hl
        xor a
        ld (en_hid),a
        ld (en_ticks),a
        ld (en_act),a
        inc a
        ld (en_frame),a
        ld (en_anim),a
        ret
x7_ask:                         ; HL, DE = an explosion's offsets from the base (en_svx, en_fire): asked, sound $25
        push hl
        ld hl,(en_fire)
        add hl,de
        ex de,hl
        pop hl
        ld bc,(en_svx)
        add hl,bc
        call ex_spawn
        ld a,025h
        jp sfx

; --- map 4's own code in page 1's RAM copy (the turbo R's: msx/turbor.asm code_to_ram), in robo_sprites' room past what msx/
; far6.asm (W1_AT, TG_AT) and msx/v9k/v9map4.asm (r4_tgi) put there: rs_s8 .. en_emit, never run in this edition (msx/frame.asm
; picture returns before robo_sprites). screen_init (msx/scrinit_far.asm) calls r4_on at every round's set-up: on map 4 j4_img
; goes to J4_AT and the fixed code's places in j4_hook get its jumps and calls; on any other map they get their own bytes back.
J4_AT:     equ rs_s8            ; (msx/far6.asm tm_dk jumps there: j4i_yw first)
j4_img:                         ; (position-independent but for its calls of fixed code)
j4i_yw:                         ; the conveyor (REA obj_after $76AE: the cell $8C under a standing object: x + 2, its landing tick
        ld a,(en_air)           ; too; MAME j4p, j4x: the deck's cells x 512-735, y 704, probed at x + 9 and x + 2: op_p2 in
        or a                    ; j4_hook): whatever stands on it, alive or dying. HL = en_y (en_ywin's ld hl,(en_y))
        jr nz,j4w9
        ld hl,(en_y)
        ld de,-703
        add hl,de
        ld a,h
        or l
        jr nz,j4w9
        ld hl,(en_x)
        ld de,-503
        add hl,de
        ld a,h
        or a
        jr nz,j4w9
        ld a,l
        cp 734-503
        jr nc,j4w9
        ld hl,(en_x)
        inc hl
        inc hl
        ld (en_x),hl
j4w9:   ld hl,(en_y)
        ret
j4i_pk:                         ; his shots move before the objects' ticks, as task_0d before task_19, and not after them: every
        call pk_tick            ; hit on the arcade's tick (msx/frame.asm tk_pk, tk_sm)
        call shots_move
        ld a,FAR40_BANK         ; weapon 3's (msx/solids.asm x_sd_tick leaves it there)
        ld hl,w3_4
        jp fx_far
j4i_lf:                         ; (tk_lf) the explosions a tick on, before the tick's makers; then the lifts
        ld a,FAR36_BANK
        ld hl,ex4_step-RS36     ; (jy10)
        call fx_far
        jp lift_w
j4i_pa:                         ; (pga_j) the conveyor under him: player_move's end ($18308: x += $18374[cell & 15], the cell $8C
        call X10_pg_aim_x-RS10  ; + 1, $8D - 1), whether he walks or stands (jy10: in the rules' page)
        ld a,(r_gnd)
        ld hl,(rx)
        inc hl
        cp 08Ch
        jr z,j4p1
        dec hl
        dec hl
        cp 08Dh
        ret nz
j4p1:   ld (rx),hl
        ret
j4i_mx:                         ; the bald thrower $1D goes 144 px out of the view, not 128 ($78EA: his entry's $90; MAME j4h, ticks
        ld (en_x),hl            ; 142-148, 593-597). HL = x (en_move's ld (en_x),hl), for its tests
        ld a,(en_type)
        cp 01Dh
        ret nz
        push hl
        ld de,(cam_x)
        or a
        sbc hl,de
        ld a,h
        cp 2
        pop hl
        ld de,16
        jr c,j4m1
        ld de,-16
j4m1:   add hl,de
        ret
j4i_gv:                         ; a gunman's body slides no more once it lies on the ground (gm_ai's hop, en_var bit 7: MAME j4n,
        ld a,(en_air)           ; ticks 130-146: x 580 while the port's ran on 3 px a tick): A = 0 there, else en_var
        or a
        ret z
        ld a,(en_var)
        ret
j4i_wr:                         ; A = his shots on the screen: carry, room for a press ($185E2 by weapon: 3, 1, 1, 1): a last
        push bc                 ; shot of weapon 2 or 3 still flying counts as one (msx/weapons.asm x_w_room's two are the
        ld c,a                  ; V9958's sprite rows)
        ld a,(wp_cur)
        or a
        ld b,1
        jr nz,j4r1
        ld b,NSHOTS
j4r1:   ld a,c
        cp b
        pop bc
        ret
j4i_gr:                         ; (eb_update's move) a grenade $1E: its gravity comes before its move, not after it (obj_1e $A626:
        ld a,(ix+0)             ; its first tick's here; MAME j4p, ticks 199-240: its top 65 px up, not 70, down a tick sooner),
        cp GR_FLY               ; and it lives to 64 px out of the view on every side ($78EA: $40, $40; the same run: up to y
        jp c,eb_move            ; 478, 27 px over the view, and down on him), not to the other bullets' 8 over it: gone at the
        ld a,(ix+13)            ; camera - 64 or less, past the camera + 320, its y the bullet's + 7; then its own tick
        dec a
        jr nz,j4g1
        ld (ix+10),48
j4g1:   ld a,(ix+2)             ; (its x before the move, for the tick it lands: msx/m1far.asm gr_deck)
        ld l,(ix+3)
        ld h,(ix+4)
        ld (J4_GX),a
        ld (J4_GX+1),hl
        call eb_move
        pop hl                  ; (not back to eb_update's test)
        ld l,(ix+3)
        ld h,(ix+4)
        ld de,(cam_x)           ; (the view's left edge less 256)
        ld bc,63-256
        call j4g_in
        jp nc,ebu_gone
        ld l,(ix+6)
        ld h,(ix+7)
        ld de,(cam_y)
        ld bc,63+7
        call j4g_in
        jp nc,ebu_gone
        jp gr_tick
j4g_ing:                        ; HL - DE + BC under 384: CY
        or a
        sbc hl,de
        add hl,bc
        ld de,384
        or a
        sbc hl,de
        ret
j4g_in:    equ J4_AT+j4g_ing-j4_img
j4i_gh:                         ; (spt_q's call of g_hook) the crowd gate: C = the queue (0, 1), HL -> it: CY its head comes now
        push hl                 ; (BC, HL kept). With no far call (a free slot each asks, 15 on map 4): a head refused in this
        push bc                 ; tick waits; one refused before is asked every second tick, the two queues in turn
        ld a,(g_tick)
        ld b,a
        xor c
        rrca                    ; CY: the other queue's tick
        ld a,c
        inc a
        ld c,a                  ; C = its bit
        jr nc,j4h0
        ld a,(G4_WAS)
        and c
        jr nz,j4h2              ; (NC)
j4h0:   ld hl,(g_rtk)           ; L = the tick of the refusals, H their bits
        ld a,b
        cp l
        jr nz,j4h1
        ld a,h
        and c
        jr nz,j4h2              ; (NC)
j4h1:   pop bc
        push bc
        ld a,FAR36_BANK
        ld hl,g4_gate-RS36      ; (jy10: in the rules' page)
        call fx_far
j4h2:   pop bc
        pop hl
        ret
j4i_lt:                         ; (spt_n) the enemy let in: at his record's place, or where the gate puts who waited
        ld hl,(G4_X)
        ld a,h
        inc a
        jp z,sp_came
        ld (en_x),hl
        ld hl,0FFFFh
        ld (G4_X),hl
        jp sp_came
j4i_rw: ld de,(g4_w0)           ; HL = a world line: B lines from it on, C sprites on each: added where they lie in GWORK (AF, B,
        or a                    ; DE, HL spent)
        sbc hl,de
        jr nc,j4r3
        inc h                   ; (it begins over them)
        ret nz
        ld a,l
        add a,b
        ret nc
        ret z
        ld b,a
        ld l,0
        jr j4r4
j4r3:   ld a,h
        or a
        ret nz
j4r4:   ld a,(g_n)
        sub l
        ret c
        ret z
        cp b
        jr nc,j4r5
        ld b,a
j4r5:   ld a,l
        add a,GWORK&255
        ld l,a
        ld h,GWORK/256
j4r6:   ld a,(hl)
        add a,c
        ld (hl),a
        inc l
        djnz j4r6
        ret
j4_end:
J4_GH:     equ J4_AT+j4i_gh-j4_img
J4_LT:     equ J4_AT+j4i_lt-j4_img
J4_RW:     equ J4_AT+j4i_rw-j4_img
J4_GR:     equ J4_AT+j4i_gr-j4_img
J4_WR:     equ J4_AT+j4i_wr-j4_img
J4_GV:     equ J4_AT+j4i_gv-j4_img
J4_PK:     equ J4_AT+j4i_pk-j4_img
J4_MX:     equ J4_AT+j4i_mx-j4_img
J4_LF:     equ J4_AT+j4i_lf-j4_img
J4_PA:     equ J4_AT+j4i_pa-j4_img
        if J4_AT+j4_end-j4_img > en_emit
        error "msx/v9k/v9gate4.asm: j4_img past robo_sprites' room"
        endif

; --- and the crowd gate's loops, in the room of the MSX2 edition's sprite budget (msx/robosprites.asm sw_plan_go to msx/budget.asm
; en_prep: robo_sprites' own calls, never run here)
G4_AT:     equ sw_plan_go
g4_img:
g4i_lv: push bc                 ; B slots from IY on: what each enemy alive adds to GWORK
        ld a,(iy+0)
        or a
        jr z,g4l9
        ld a,(iy+en_dead-en_on) ; (the dying as the picture has them)
        or a
        jr nz,g4l5
        ld l,(iy+en_x-en_on)
        ld h,(iy+en_x-en_on+1)
g4i_lx: ld de,0                 ; (g4_live: less the view's left edge, + 12)
        add hl,de
        ld de,-262
        add hl,de
        jr c,g4l8               ; not on the window yet, or off it
        ld a,(iy+en_type-en_on)
        cp 012h
        jr z,g4l7
        ld b,a
        ld a,(g4_late)
        or a
        jr nz,g4l9
        ld a,b                  ; what it may add to its picture: a body, 2 more on its 16 lowest lines (the sniper 1), a
        ld bc,16*256+2          ; trooper his bullets (g4_tab's growths)
        ld de,-15
        cp 00Fh
        jr nz,g4l2
        dec c
g4l2:   cp 008h
        jr nz,g4l3
        ld b,37
        ld de,-36
g4l3:   ld l,(iy+en_y-en_on)
        ld h,(iy+en_y-en_on+1)
        add hl,de
        call J4_RW
        ld a,(iy+en_type-en_on)
        cp 008h                 ; (a trooper flies)
        jr z,g4l9
g4l5:   ld a,(iy+en_y-en_on+1)  ; between the girders and the street (world y 640 to 718, the belt's 687 apart): in the air;
        cp 2                    ; 3 sprites where it comes down, on a body's lines on the street
        jr nz,g4l9
        ld a,(iy+en_y-en_on)
        cp 640-512
        jr c,g4l9
        cp 719-512
        jr nc,g4l9
        cp 687-512
        jr z,g4l9
        ld hl,G4_ST-15
        ld bc,16*256+3
        call J4_RW
g4l9:   ld de,SL_LEN
        add iy,de
        pop bc
        djnz g4i_lv
        ret
g4l8:   call g4_near-RS36       ; (jy10: the rules' page)
        jr g4l9
g4l7:   call g4_slab-RS36
        jr g4l9
g4i_ck: ld a,(hl)               ; (g4_go) CY: one of the B lines from HL on reaches C
        cp c
        ccf
        ret c
        inc l
        djnz g4i_ck
        ret
g4_ime:
J4_LV:     equ G4_AT
J4_LX:     equ G4_AT+g4i_lx-g4_img
J4_CK:     equ G4_AT+g4i_ck-g4_img
        if G4_AT+g4_ime-g4_img > en_prep
        error "msx/v9k/v9gate4.asm: g4_img past the budget's room"
        endif

; --- (jy10) the rules' page (msx/v9k/v9rul4.inc): page 0 on segment R4_RUL in round 4's ticks. The V9990's interrupt (its dispatcher in
; page 3, whose call of v9_irq T4_OP is the operand of) needs the picture's: it goes by t4_iq meanwhile, and one that comes inside it
; straight, page 0 being the picture's then. The segment and the operand change together, the interrupts off.
t4_img:
t4_o:   org T4_AT
t4_s:
t4_15:  di
        ld a,R4_RUL
        out (0FCh),a
        ld hl,t4_iq
        ld (T4_OP),hl
        ei
        ret
t4_09:  di
        ld a,R4_SEG
        out (0FCh),a
        ld hl,V9R_AT+6
        ld (T4_OP),hl
        ei
        ret
t4_so:                          ; (FAR35 at A000h) the solids whose pictures can reach the window across, x - camxw in [-64, 320): each by
        ld (t4s2+1),hl          ; HL's routine (IX -> it, C its index); the others cost no call. A crate's marker goes over its pickup
        ld b,a                  ; once it is broken: the two have one x (tests/test_jy10.py)
        ld hl,(camxw)
        ld de,-64
        add hl,de
        ld (t4s1+1),hl
        ld c,0
        ld ix,PAL_RAM+SDR_OBJ
t4s0:   ld l,(ix+SO_X)
        ld h,(ix+SO_X+1)
t4s1:   ld de,0
        or a
        sbc hl,de
        ld a,h
        dec a
        jr z,t4s3               ; (256-511)
        inc a
        jr nz,t4s4
t4s5:   push bc
t4s2:   call 0
        pop bc
t4s4:   ld de,SO_LEN
        add ix,de
        inc c
        djnz t4s0
        ret
t4s3:   bit 7,l
        jr z,t4s5               ; (up to 383)
        jr t4s4
t4_iq:  ld a,R4_SEG             ; (AF, BC, DE, HL kept by the dispatcher; the interrupts off)
        out (0FCh),a
        ld hl,V9R_AT+6
        ld (T4_OP),hl
        call V9R_AT+6           ; (v9_irq: it lets others in once its flags are cleared)
        di
        ld hl,t4_iq
        ld (T4_OP),hl
        ld a,R4_RUL
        out (0FCh),a
        ret
t4_t0:                          ; (tk_go's first call, by j4_hook) the round's first tick: the crowd's second run and the gate's
        ld hl,0                 ; bytes as the set-up has left them in the picture's page 0
        ld b,16
        call t4_cp
        ld hl,3FC0h
        ld b,4
        call t4_cp
        ld hl,t4_ti
        ld (tk_go+1),hl
t4_ti:  pop hl                  ; a tick: its return by t4_to
        ld de,t4_to
        push de
        push hl
        call t4_15
        jp hud_clock
t4_to:  call t4_09
        xor a                   ; (tk_go's answer)
        ret
t4_cp:  push bc                 ; HL -> bytes of the picture's page 0: B times 16 of them into the rules' (through page 1)
        ld d,h
        ld e,l
        set 6,d
        ld bc,16
        call t4_w
        pop bc
        djnz t4_cp
        ret
t4_w:   ld a,R4_RUL             ; (page 0 on the picture's) an LDIR with the rules' segment in page 1
        di
        call M4W1
        ei
        ret
t4_pi:                          ; (picture's first call) the crowd's second run for the picture: those there whole, of a free slot its
        ld hl,XS_BB             ; first byte
        ld b,XS_N2B
t4p1:   ld a,R4_RUL
        di
        out (0FCh),a
        ld c,(hl)
        ld a,R4_SEG
        out (0FCh),a
        ei
        ld (hl),c
        ld de,SL_LEN
        inc c
        dec c
        jr z,t4p3
        push bc
        ld d,h
        ld e,l
        set 6,h
        ld b,3                  ; (in four: the interrupts off some 17 us at a time)
t4p2:   push bc
        ld bc,SL_LEN/4
        call t4_w
        pop bc
        djnz t4p2
        ld bc,SL_LEN-SL_LEN/4-SL_LEN/4-SL_LEN/4
        call t4_w
        pop bc
        ld de,-4000h
t4p3:   add hl,de
        djnz t4p1
        jp robo_frames_comp
t4_fr:                          ; (msx/ramx.asm x_xs_loop2's call of sl_in, by r4_ram) a crowd slot: a free one that nobody takes in
        ld hl,(xs_ptr)          ; this tick is not copied in and out; it ends as the loop would leave it
        ld a,(hl)
        or a
        jp nz,sl_in             ; (somebody's)
        ld a,(cur_slot)
        cp XS_S+XS_N2T-1
        jp z,sl_in              ; (the last one goes the whole way: the working block stays as it leaves it)
        ld a,(r_state)
        cp 5
        jr z,t4f1               ; (x_xs_turn2: nobody comes at the stage's end)
        ld c,0
        ld hl,sp_q
        call t4_q
        jp nz,sl_in
        inc c
        ld hl,sp_q+SPQ_LEN
        call t4_q
        jp nz,sl_in
t4f1:   pop hl                  ; (not back to the loop's middle) en_hid, en_close 0, en_flash a tick on, its passenger's mark 0
        ld hl,(xs_ptr)
        ld bc,en_hid-en_on
        add hl,bc
        ld (hl),b
        ld c,en_close-en_hid
        add hl,bc
        ld (hl),b
        ld c,en_flash-en_close
        add hl,bc
        ld a,(hl)
        or a
        jr z,t4f2
        dec (hl)
t4f2:   call xs_psp
        ld (hl),b
        jp X4_X3
t4_q:                           ; C = a queue (0, 1), HL -> its count: Z when nobody comes from it now: it is empty, or its head is refused
        ld a,(hl)               ; in this tick with no question (j4i_gh's first two tests)
        or a
        ret z
        ld a,(g_tick)
        ld b,a
        xor c
        rrca                    ; CY: the other queue's tick
        ld a,c
        inc a
        ld e,a                  ; E = its bit
        jr nc,t4q1
        ld a,(G4_WAS)
        and e
        jr nz,t4q2
t4q1:   ld a,(g_rtk)
        cp b
        ret nz                  ; (to be asked)
        ld a,(g_ref)
        and e
        jr nz,t4q2
        inc a                   ; (NZ)
        ret
t4q2:   xor a
        ret
t4_sd:                          ; (msx/ramx.asm x_sd_in at sdi0b, by r4_ram) the row of the point has solids, HL -> its word's high byte, DE = y:
        ld (X4_SDB),bc          ; only those whose box reaches the 32 dots of the map that x lies in are walked, by T4_COL; none: back at once
        ld c,(hl)
        dec hl
        ld b,c
        ld c,(hl)
        ld (X4_SDD),de
        ld hl,(X4_SDH)          ; x
        ld a,h
        cp 112*16/256
        jp nc,X4_SDC            ; (off the map: the walk as it was)
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h                  ; x / 32
        add a,a
        ld l,a
        ld h,T4_COL/256
        ld a,(hl)
        and c
        ld c,a
        inc l
        ld a,(hl)
        and b
        ld b,a
        or c
        jp nz,X4_SDC
        ld bc,(X4_SDB)
        ld hl,(X4_SDH)
        inc a                   ; (NZ)
        ret
t4_16:                          ; (msx/v9k/v9pic4.asm q4_sol; page 0 the picture's) A = a solid's first entry, C = its index: what s16_sol
        push af                 ; (msx/v9k/v9gate.asm, FAR24) would do where it leaves the solid as it is: in, none of its lines over 16, no
        ld e,a                  ; entry cut by the window's top or bottom. One that is in, with such a line or entry: g4_sol; out: s16_sol itself
        ld a,(nsat)
        sub e
        ld b,a                  ; its entries
        ld a,c
        add a,S16_T&255
        ld l,a
        ld h,S16_T/256
        ld a,(hl)
        or a
        jr nz,t4sx              ; (out)
        ld l,e
        ld h,a
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        ex de,hl
t4s6:   ld a,(de)               ; an entry's first line less 1
        inc a
        cp 212-15
        jr nc,t4sz
        ld l,a
        ld h,LINECNT/256
        push bc
        ld b,16
        ld a,b
t4s7:   cp (hl)
        jr c,t4sy               ; (a line over 16)
        inc l
        djnz t4s7
        pop bc
        inc de
        inc de
        inc de
        inc de
        djnz t4s6
        pop af
        ld a,c                  ; drawn in this picture
        add a,S16_P&255
        ld l,a
        ld h,S16_P/256
        ld a,(v9_npic)
        ld (hl),a
        ret
t4sy:   pop bc
t4sz:   ld hl,g4_sol
        ld a,FAR36_BANK
        jr t4s9
t4sx:   ld hl,S16_SOL
        ld a,FAR24_BANK
t4s9:   pop de                  ; (D = its first entry)
        ld e,d
        jp fx_far
t4_e:
        org t4_o+(t4_e-t4_s)
t4_ime:
        if (t4_15 != T4_15) | (t4_09 != T4_09) | (t4_so != T4_SO) | (t4_16 != T4_16)
        error "msx/v9k/v9rul4.inc: T4_15, T4_09, T4_SO or T4_16 is not t4_img's"
        endif
        if (en_hid < en_on) | (en_close < en_hid) | (en_flash < en_close) | (en_flash-en_on > 255)
        error "msx/v9k/v9gate4.asm: t4_fr's fields are not in this order"
        endif
        if (G4_AT+g4_ime-g4_img > T4_AT) | (t4_e > T4_COL) | (T4_COL & 255) | (T4_COL+256 > en_prep)
        error "msx/v9k/v9gate4.asm: t4_img meets g4_img, T4_COL or en_prep"
        endif
        if ((S16_T & 0FF00h) != ((S16_P+S16_N-1) & 0FF00h)) | (LINECNT & 255)
        error "msx/v9k/v9gate4.asm: t4_16's tables"
        endif
        if (G_V9 < 3FC0h) | (XS_BB+XS_N2B*SL_LEN > 100h)
        error "msx/v9k/v9gate4.asm: t4_t0 misses the gate's bytes or the crowd's second run"
        endif

; (jy8) t4_16's solid that is in, with a line of its over 16 or a piece cut by the window's top or bottom (E = its first entry, C = its
; index, IX kept; page 0 the picture's). Map 2's rule leaves it out whole for 12 pictures or more, for one line of 17 too: the crate
; beside him at the round's start went for half a second whenever the magnet came down on the car there. Here it stays while all that its
; lines have past 16 comes to less than one column of it, the enemies' bullets not counted (they give way by themselves:
; msx/v9k/v9pic4.asm r4_solb): a line or two of one piece, for a picture, nearly always. From there on map 2's rule.
g4_sol: ld b,e
        push bc                 ; B = its first entry, C its index
        ld d,0FFh
        call g4_sob             ; the bullets' lines off the count
        pop bc
        push bc
        ld a,(nsat)
        sub b
        ld l,b
        ld b,a                  ; B = its entries
        call g4_soe
        ld de,0FF00h            ; D = its first line, E = its lowest piece's, both 16 more (a piece may begin above the window)
g4so1:  ld a,(hl)
        add a,17
        cp d
        jr nc,g4so2
        ld d,a
g4so2:  cp e
        jr c,g4so3
        ld e,a
g4so3:  inc hl
        inc hl
        inc hl
        inc hl
        djnz g4so1
        ld a,e
        sub d
        add a,16
        ld b,a                  ; B = its lines
        ld c,a
        dec c                   ; C = what they may still have past 16
        ld a,d
        sub 16
        ld l,a
        ld h,LINECNT/256
g4so4:  ld a,l
        cp 212
        jr nc,g4so5             ; (not the window's)
        ld a,16
        sub (hl)
        jr nc,g4so5
        add a,c
        jr nc,g4so6             ; more than that (NC)
        ld c,a
g4so5:  inc l
        djnz g4so4
        scf                     ; CY: it stays
g4so6:  push af
        ld d,1
        call g4_sob             ; the bullets' lines on it again
        pop af
        pop bc
        ld e,b
        jr nc,g4so7
        ld hl,S16_P             ; in, drawn in this picture
        ld b,0
        add hl,bc
        ld a,(v9_npic)
        ld (hl),a
        ret
g4so7:  ld hl,S16_SOL
        ld a,FAR24_BANK
        jp fx_far
g4_sob: ld hl,(g_ebs)           ; D added to the count of every line that the enemies' bullets and their flashes stand on (L = their first
        ld a,h                  ; entry, H = the one after their last; lines past the window's too, each time alike)
        sub l
        ret z
        ld b,a
        call g4_soe
g4so8:  push bc
        push hl
        ld l,(hl)
        inc l
        ld h,LINECNT/256
        ld b,16
g4so9:  ld a,(hl)
        add a,d
        ld (hl),a
        inc l
        djnz g4so9
        pop hl
        pop bc
        inc hl
        inc hl
        inc hl
        inc hl
        djnz g4so8
        ret
g4_soe: ld h,0                  ; L = an entry: HL -> it (DE kept)
        add hl,hl
        add hl,hl
        ld a,h
        add a,SATBUF/256
        ld h,a
        ret
        if (SATBUF & 255) | (LINECNT & 255)
        error "msx/v9k/v9gate4.asm: g4_sol's tables"
        endif

; (msx/v9k/v9map4.asm r4_set: with map 4's set, page 0 on the renderer's own segment or on map 4's) the rules' page made: each
; piece copied from its bank by the table that tools/v9k/rul4.py leaves at this bank's end (the piece's bank, 0 no more; its
; place at 8000h, its length in sixteens, its place in page 0; what its addresses' high bytes lose, their count, each one's
; distance from the one before, 0: 255 on), then its addresses moved. Through page 1, 16 bytes a turn; the interrupts as they were
r4_rul: push iy
        ld a,i
        ld a,0
        jp po,rul0
        inc a
rul0:   push af                 ; (IY+3) 1: the interrupts on
        push af                 ; (IY+1) the piece's high bytes' loss
        ld iy,0
        add iy,sp
        ld a,(sh_8)
        push af
        ld hl,(FAR_AT+1FFEh)
rul1:   ld a,(hl)
        inc hl
        or a
        jr z,rul9
        call map8
        call rul_w
        push de                 ; its place at 8000h
        call rul_w
        ld b,d
        ld c,e                  ; BC = its sixteens
        call rul_w
        set 6,d                 ; DE = its place through page 1
        ld a,(hl)
        inc hl
        ld (iy+1),a
        ex (sp),hl
        push de
rul2:   push bc
        ld bc,16
        ld a,R4_RUL
        di
        call M4W1
        call rul_ei
        pop bc
        dec bc
        ld a,b
        or c
        jr nz,rul2
        pop bc                  ; (its place through page 1, less 1: the distances' start)
        dec bc
        pop hl
        call rul_w              ; DE = the addresses left
rul3:   ld a,d
        or e
        jr z,rul1
        ld a,(hl)
        inc hl
        or a
        jr nz,rul4
        dec bc
        inc b                   ; (+ 255)
        jr rul3
rul4:   add a,c
        ld c,a
        jr nc,rul5
        inc b
rul5:   di
        ld a,R4_RUL
        out (0FDh),a
        ld a,(bc)
        sub (iy+1)
        ld (bc),a
        ld a,R4_P1
        out (0FDh),a
        call rul_ei
        dec de
        jr rul3
rul9:   pop af
        call map8
        pop af
        pop af
        pop iy
        ret
rul_ei: ld a,(iy+3)
        or a
        ret z
        ei
        ret
rul_w:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ret

r45_on:                         ; (nf2; msx/far7.asm scr_on4, every round's set-up) map 3's places in page 1's RAM copy out (they are in
        ld hl,r5_offf           ; after a round 5), map 4's in or out, map 3's in: each list puts the fixed code's own bytes back before the
        call r45_f              ; other's go in
        call r4_on
        ld a,(st_map)
        cp 3
        ret nz
        ld hl,r5_onf
r45_f:  ld a,FAR43_BANK
        jp fx_far

J4_HOOKS:  equ 27               ; (j4_hook's records)
r4_on:                          ; A, BC, DE, HL spent
        ld a,(cpu_r8)           ; (no RAM copy: nothing)
        or a
        ret z
        ld a,(st_map)
        cp 4
        ld hl,j4_hook
        jr z,r4on0
        ld de,(tk_pk+1)         ; (off already: nothing)
        ld bc,pk_tick
        ex de,hl
        or a
        sbc hl,bc
        ret z
        ex de,hl
        jr r4on1
r4on0:  ld hl,j4_img
        ld de,J4_AT
        ld bc,j4_end-j4_img
        ldir
        ld hl,g4_img
        ld de,G4_AT
        ld bc,g4_ime-g4_img
        ldir
        ld hl,t4_img            ; (jy10)
        ld de,T4_AT
        ld bc,t4_ime-t4_img
        ldir
        ld hl,j4_hook+3
r4on1:                          ; HL -> the first place's three bytes to put, its own or, 3 on, map 4's
        ld de,j4_hook-2
        ld b,J4_HOOKS
r4on2:
        push bc
        push hl
        ex de,hl                ; DE -> the place's record: its address
        ld c,(hl)
        inc hl
        ld b,(hl)
        ld de,7
        add hl,de               ; (the next record)
        ex (sp),hl              ; HL -> the three bytes
        ld d,b
        ld e,c
        ld bc,3
        ldir
        ld de,5
        add hl,de               ; (the next record's)
        pop de
        pop bc
        djnz r4on2
        ret
r4_ram:                         ; (msx/far7.asm sih4, on map 4, at every round's set-up: RAM2, RAM3 and the overlay just copied
        ld hl,0FFFFh            ; from the ROM) map 4's places in them
        ld (G4_X),hl            ; (as recorded)
        ld hl,r4_tab
        ld b,(r4_tabe-r4_tab)/5
r4rm1:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push bc
        ld bc,3
        ldir
        pop bc
        djnz r4rm1
t4_ct:  push ix                 ; (jy10) T4_COL (page 1's RAM copy; the map's solids are set up, msx/sdinit_far.asm): in the word of each 32
        ld hl,T4_COL            ; dots of the map across bit k, where object k's ground box reaches (x_sd_in's x - w <= x' < x + w). No solid
t4c0:   ld (hl),0               ; of map 4 moves across, and none changes its width
        inc l
        jr nz,t4c0
        ld ix,PAL_RAM+SDR_OBJ
        ld bc,1                 ; object 0's bit
t4c1:   ld l,(ix+SO_X)
        ld h,(ix+SO_X+1)
        ld e,(ix+SO_GW)
        ld d,0
        or a
        sbc hl,de               ; HL = the box's first x, E = its width
        sla e
        jr z,t4c3
t4c2:   push hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h                  ; x' / 32
        add a,a
        ld l,a
        ld h,T4_COL/256
        ld a,(hl)
        or c
        ld (hl),a
        inc l
        ld a,(hl)
        or b
        ld (hl),a
        pop hl
        inc hl
        dec e
        jr nz,t4c2
t4c3:   ld e,SO_LEN
        add ix,de
        sla c
        rl b
        jr nc,t4c1              ; (16 objects: the rows' words)
        pop ix
        ret
r4_tab: dw ex_spawn             ; the explosions' maker (RAM2's jump table)
        db 0C3h
        dw X4_EXS
        dw X4_END               ; bm_reqc, the grenade's
        db 0C3h
        dw X4_BMC
        dw X4_S3                ; the motorcycle's first
        db 0C3h
        dw X4_EXF
        dw X4_S4                ; its slot's tick
        db 0C3h
        dw X4_EX7
        dw X4_S5                ; the grenade's hits
        db 0CDh
        dw gr_hit4
        dw X4_X1                ; weapons 2's and 3's marks by slot
        db 0CDh
        dw X4_HS
        dw X4_X1+3              ; (jy10) a free slot's turn
        db 0CDh
        dw t4_fr
        dw X4_SDI               ;   the solids in a point's row: by its x too
        db 0C3h
        dw t4_sd
        dw X4_X2
        db 0C3h
        dw X4_HE
        dw X4_B1                ; the type bank (ld a,n and the next byte): sm_two6's
        db 03Eh, FAR40_BANK, 021h
        dw X4_B2                ;   the solids' entries
        db 03Eh, FAR40_BANK, 0CDh
        dw X4_B3
        db 03Eh, FAR40_BANK, 0CDh
r4_tabe:
        dw ai_2bj               ; en_ai's jp nz,ai3: map 4's $2B by its record (msx/far6.asm tr_2b4)
j4_hook:
        db 0C2h
        dw ai3
        db 0C3h
        dw ai3
        dw eux4j                ; the crowd slots 8-22, map 2's loop
        db 0C2h
        dw rp_tick
        db 0C2h
        dw xs_loop2
        dw tk_lf                ; the explosions' step
        db 0CDh
        dw lift_w
        db 0CDh
        dw J4_LF
        dw pga_j                ; the conveyor under him
        db 0C3h
        dw pg_aim
        db 0C3h
        dw J4_PA
        dw tk_pk                ; his shots' move
        db 0CDh
        dw pk_tick
        db 0CDh
        dw J4_PK
        dw tk_sm
        db 0CDh
        dw shots_move
        db 0, 0, 0
        dw en_ywin              ; the conveyor
        db 02Ah
        dw en_y
        db 0CDh
        dw J4_AT
        dw em_x                 ; $1D's margins
        db 022h
        dw en_x
        db 0CDh
        dw J4_MX
        dw gm_v                 ; a gunman's body on the ground
        db 03Ah
        dw en_var
        db 0CDh
        dw J4_GV
        dw rb_wr                ; a press's room by weapon
        db 0CDh
        dw w_room
        db 0CDh
        dw J4_WR
        dw ebu_mv               ; the grenades' bounds
        db 0CDh
        dw eb_move
        db 0CDh
        dw J4_GR
        dw op_p2                ; the landing probes ($7A5C: x + 9, x, x - 9): ground_probe $1C32 spoils A1, their list's
        db 0AFh, 0CDh, oph_at&255       ; pointer, when the first cell is 0 (its ground_objects $2070 leaves it past the last
        db 0, 0, 0              ; live object), so that the other two read dx from that slot's old type and variant: 0 to 5.
        dw op_p2+3              ; MAME j4n, j4x: a body and a grenade on the deck's end, x 735, stand no more, at 733 they
        db oph_at/256, 03Eh, 256-9      ; do: x + 2 here
        db 0, 03Eh, 2
        dw mw_sd                ; (jy10) map_word's end: no search for a solid's tile. Who asks for a cell on map 4 in play
        db 03Ah                 ; wants its ground (gnd_probe, pg_cell: bits 9-15); the search changes bits 0-8 only, and bit 8
        dw cr_jk+1              ; of no cell that a probe's answer shows (tests/test_jy10.py)
        db 0C9h, 0, 0
        dw tk_go                ; (jy10) a tick in the rules' page: its first call, and the picture's first
        db 0CDh
        dw hud_clock
        db 0CDh
        dw t4_t0
        dw picture
        db 0CDh
        dw robo_frames_comp
        db 0CDh
        dw t4_pi
        dw pgg_j                ; (jy10) the pieces' entries there: RoboCop on the ground, in the air, hit
        db 0C3h
        dw pg_ground
        db 0C3h
        dw X10_pg_ground_x-RS10
        dw pgx_j
        db 0C3h
        dw pg_air
        db 0C3h
        dw X10_pg_air_x-RS10
        dw robo_hit
        db 021h
        dw kb_hit
        db 021h
        dw X10_x_kb_hit-RS10
        dw cva_j                ;   the camera
        db 0C3h
        dw camv_app
        db 0C3h
        dw X2_x_camv_apply-RS2
        dw cvd_j
        db 0C3h
        dw camv_dec
        db 0C3h
        dw X2_x_camv_decide-RS2
        dw tk_mg+2              ;   the magnets
        db 021h
        dw mg_tick
        db 021h
        dw X14_x_mg_tick-RS14
        dw pump                 ; (jy10) the V9958's jobs: none ever starts on map 4 in this edition (ex_job, ED_PH+6, cmd_left, cmd_redo
        db 0F5h, 0C5h, 0EDh     ; stay 0: tools/v9k/jy10), and no screen shows what its feed draws
        db 0C9h, 0C5h, 0EDh
        dw wait_tick
        db 0CDh
        dw feed_step
        db 0, 0, 0
        dw an_update            ; (the police car's light: the V9958's alone)
        db 03Ah
        dw an_row
        db 0C9h
        dw an_row
        dw spt_q+6              ; the crowd gate
        db 0CDh
        dw g_hook
        db 0CDh
        dw J4_GH
        dw spt_n                ; where the one let in stands
        db 079h, 0B7h, 020h
        db 0C3h
        dw J4_LT
j4_hke:
        if j4_hke-j4_hook+2-8*J4_HOOKS
        error "msx/v9k/v9gate4.asm: J4_HOOKS is not j4_hook's records"
        endif
