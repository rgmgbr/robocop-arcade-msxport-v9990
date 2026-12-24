; msx/v9k/v9end.asm (FAR56, ote, 2026-12-23): the arcade's ending ($1C4C0; docs/dossiers/F9F13_bonus2_ending.md sections 4 and 5) on the V9990: RoboCop in
; his car, the city going past behind its windows, the credits with the port's own lines, THE END; and the way into it from the last round and out of it
; into the name entry. The MSX2 edition's is msx/far13.asm.
;
; THE ARCADE'S STATES, a step a frame of its 57.44 a second (tools/v9k/ote/otecom.py has them as MAME shows them, every frame):
;   1    78 frames: the last round's picture fades out, 19 steps, the texts', the sprites' and the layers' colours a frame after each other (end_go)
;   2    82: this picture fades in; tune $33 has begun with state 1's last frame
;   3     6: it stands
;   4  2705: the skyline a dot to the left and the credits a line up every second frame; with more lines of the port's than the arcade's empty rows hold, 32 more
;            for each (EZ_EXT)
;   5   127: THE END & ALL OVER stands, the skyline goes on
;   6    58: sound $01, all fades out. Then score code $37 (270,000) and the best players' name entry (msx/v9k/v9text.asm m2_rec)
;
; THE PICTURE (tools/v9k/ote/mkv9end.py; docs/V9990_PLAN.md OTE): all of it is loaded with the display off (ez_zt: seven ZX0 streams by map 2's unpacker);
; then no command runs and nothing more is sent but, a picture a frame of the arcade's: layer B's scroll X, the sprite table's first 66 entries, 48 colours, and
; now and then 64 bytes of the port's lines.
; - Layer A: the car, see-through at its windows, and black cells right of it. Layer B: the skyline, as wide as the plane.
; - The sprites, in front of both: the credits, nine rows of six; before them in the table six black ones over the edge above the credits' window and six
;   over the one under it. 12 a line at the most.
; - The patterns of the arcade's lines are there from the start. The port's (their number is the Makefile's: ENDING_PORTLINE, ENDING_THANKS, ENDING_TESTERS) take
;   turns in the places of ten: a line's six are made of its signs (ez_txt, ez_gly) and written while it is still under the window, one with a picture (ez_cel).
; - The colours: the skyline's in bank 0, the car's in 1, the letters' in 2, kept with the arcade's 8 bits, for the fades count in them; four of the
;   skyline's are others from line EZ_BL + 1 on, an entry in each line's blank.
;
; THE INTERRUPTS are the shooting range's (msx/v9k/v9bonus.asm b9_isr and what follows it, proven on real machines): the VI shows the picture that waits, line
; 227 writes the colours, line EZ_BL the four; the V9958's refills of the effects keep their lines, its frames' music waits for the blank's work.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"
        include "v9mt.inc"
        include "far31x.inc"    ; page 0's own labels (v9_irq's operands), FAR34's
        include "far34x.inc"
        include "v9ram4.inc"
        include "v9endq.inc"    ; (tools/v9k/ote/mkv9end.py) the picture's places, the streams' number

; --- end_go's RAM (the play's map, which nothing reads any more)
EE_BASE:   equ MAPRAM           ; 192: the last picture's 64 colours at its top, 5 bits a channel
EE_GRP:    equ MAPRAM+0C0h      ; 64 (to a page's end): each entry's group: 0 the texts', 32 the sprites', 64 the layers'
EE_T:      equ MAPRAM+0100h     ; 3 x 32 (a page's start): each group's fade: a channel's 5 bits before it -> after it
ee_acc:    equ MAPRAM+0160h     ; word: the arcade's clock
ee_k:      equ MAPRAM+0162h     ; the arcade's frames since the state began
ee_ps:     equ MAPRAM+0163h     ; 3 words: the round's own lists MID and LOW; v9_irq's own call
ee_nx:     equ MAPRAM+0169h     ; 3 words: the next picture's lists: the blank's, MID, LOW
ee_rdy:    equ MAPRAM+016Fh     ; 1: they wait
ee_hi:     equ MAPRAM+0170h     ; the high byte of the place that is written next
ee_fr:     equ MAPRAM+0171h     ; V9_VBL at the last look
EE_SW:     equ MAPRAM+0180h     ; the blank's routine (ee_swr)
EE_S0:     equ MAPRAM+0200h     ; 2 x 512: the three lists, the ones shown and the next ones
EZ_5:      equ MAPRAM+0600h     ; 256: a channel's 8 bits -> the nearest 5 (ez_mk5; end_in's too)
EE_VQSW:   equ X31_vq_h0-5      ; (msx/v9k/v9r.asm v9_irq) line 227's `call nz,swap`: its operand (tests/test_ote.py holds the bytes there)

; --- end_in's RAM (as the shooting range's: C000h-CCFFh and D100h-DFFFh have no map and no front in this mode)
EZR_AT:    equ MAPRAM           ; the routines that run from RAM (ezr_rom)
EZV:       equ MAPRAM+0380h
ez_f:      equ EZV              ; word: the arcade's frame, 0 the first of state 2
ez_acc:    equ EZV+2            ; word: the arcade's clock
ez_fr:     equ EZV+4            ; vbl_count at the last look
ez_nv:     equ EZV+5            ; the V9958's frames since the V9990's last VI
ez_hn:     equ EZV+6            ; the line interrupts taken since the VI
ez_on:     equ EZV+7            ; 1: the pictures are shown (0: the memory is being loaded, or all is over)
ez_busy:   equ EZV+8            ; bit 0: the blank's work runs; bit 7: a V9958 frame's music waits for its end
ez_rdy:    equ EZV+9            ; 1: a picture waits for the blank
ez_cur:    equ EZV+10           ; word: the picture shown,
ez_nxt:    equ EZV+12           ; word: the next one
ez_md:     equ EZV+14           ; the fade: 0 in (a channel is its level at the most), 1 out (less its level)
ez_lv:     equ EZV+15           ; 3: the levels: the letters', the car's, the skyline's
ez_ph:     equ EZV+18           ; the frame of the step's three
ez_k:      equ EZV+19           ; the step
ez_shn:    equ EZV+20           ; word: the pictures shown
ez_hs:     equ EZV+22           ; hs_on before state 4 (EZ_EXT)
EZV_LEN:   equ 23
EZ_P0:     equ ERAM             ; 2 x 1024: the pictures:
EP_SX:     equ 0                ;   R#23, R#24,
EP_SAT:    equ 2                ;   the sprite table's 66 entries,
EP_CEL:    equ EP_SAT+264       ;   a pattern's half for a line of the port's: 1 there is one, its address (A15-A0), its 64 bytes,
EP_PAL:    equ EP_CEL+67        ;   48 colours,
EP_BND:    equ EP_PAL+144       ;   the four from line EZ_BL + 1 on: a list as msx/v9k/v9r.asm swap's (4 runs of one entry),
EP_TOP:    equ EP_BND+21        ;   and the same entries' over it
EP_LEN:    equ EP_TOP+21

EZ_CLK:    equ 62826            ; the arcade's frames (57.4449 a second) in one of the V9990's (59.9227), x 65,536
EZ_S4:     equ 88               ; ez_f as state 4 begins (state 2's 82 frames and state 3's 6),
EZ_N5:     equ 2704+EZ_EXT      ;   the frames from there to the column's last line,
EZ_N6:     equ 2832+EZ_EXT      ;   and to the skyline's last dot, as state 6 begins
EZ_STOP:   equ 2919+EZ_EXT      ; ez_f of the sound $01, state 5's last frame
EZ_OUT:    equ 2922+EZ_EXT      ; ez_f of the fade out's first step
EZ_END:    equ 2978+EZ_EXT      ; ez_f as the round is over
EZ_TURN:   equ 10               ; the lines whose patterns take turns (mkv9end.py TURN)
        if EP_LEN > 1024
        error "msx/v9k/v9end.asm: a picture passes its 1,024 bytes"
        endif

        org FAR_AT
        jp end_go               ; FAR_AT: from the last round's end (msx/v9k/v9map7.asm r4_end, V9R9), its last picture on the screen
        jp end_in               ; FAR_AT+3: from restart's front mode 3 (msx/far9.asm x_bonus), round 10

; --- state 1: the last round's picture fades out, whatever it is. Its interrupts go on (msx/v9k/v9r.asm v9_irq: the HUD's bands); the lists that they write are
; made again at each step, beside those in use, and v9_irq goes over to them by itself, all three at once, at line 227's interrupt (ee_swr)
end_go:
        ld a,MQ_FADE            ; (the arcade's $C0, two frames before)
        ld (mus_q),a
        call ez_mk5
        ld a,(v9_hbank)         ; the 64 colours: the head's,
        call map8
        ld hl,08000h+V9_PAL
        ld de,EE_BASE
        ld bc,192
        ldir
        ld hl,SWRAM             ;   over them the blank's runs
        ld b,(hl)
        inc hl
        inc b
        jr ee2
ee1:    push bc
        ld a,(hl)               ; (R#14: the entry x 4)
        inc hl
        ld c,(hl)
        inc hl
        ld b,0
        rrca
        rrca
        and 3Fh
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,EE_BASE/256        ; (a page: 192 bytes from its start)
        ldir
        pop bc
ee2:    djnz ee1
        ld hl,(X31_mp_swm+1)
        ld (ee_ps),hl
        ld hl,EE_GRP            ; the groups: bank 0 the layers', the others the sprites',
        ld bc,16*256+64
ee3:    ld (hl),c
        inc l
        djnz ee3
        ld bc,48*256+32
ee4:    ld (hl),c
        inc l
        djnz ee4
        ld hl,(ee_ps)           ;   what MID gives back the HUD's: the texts'
        ld b,(hl)
        inc hl
        inc b
        jr ee7
ee5:    ld a,(hl)
        inc hl
        ld c,(hl)               ; (its bytes)
        inc hl
        rrca
        rrca
        and 3Fh
        add a,EE_GRP&255
        ld e,a
        ld d,EE_GRP/256
ee6:    xor a
        ld (de),a
        inc e
        inc hl
        inc hl
        inc hl
        ld a,c
        sub 3
        ld c,a
        jr nz,ee6
ee7:    djnz ee5
        ld hl,(X31_mp_swo+1)
        ld (ee_ps+2),hl
        ld hl,ee_swr
        ld de,EE_SW
        ld bc,ee_sws-ee_swr
        ldir
        ld hl,EE_T              ; no fade yet
        ld c,3
ee8:    ld b,32
        xor a
ee9:    ld (hl),a
        inc l
        inc a
        djnz ee9
        dec c
        jr nz,ee8
        ld hl,0
        ld (ee_acc),hl
        xor a
        ld (ee_k),a
        ld (ee_rdy),a
        ld a,EE_S0/256
        ld (ee_hi),a
        ld hl,(EE_VQSW)
        ld (ee_ps+4),hl
        di
        ld hl,EE_SW
        ld (EE_VQSW),hl
        ei
        ld a,(V9_VBL)
        ld (ee_fr),a

ee_lp:  ld a,(ee_fr)            ; the V9990's frames, each once
        call ee_vi
        inc a
        ld (ee_fr),a
        ld hl,(ee_acc)          ; the arcade's next frame?
        ld de,EZ_CLK
        add hl,de
        ld (ee_acc),hl
        jr nc,ee_lp
        ld a,(ee_k)
        inc a
        ld (ee_k),a
        cp 78                   ; state 2's first: nothing left
        jr z,eel4
        sub 2                   ; a step of one group? (the texts' in the third frame, the others' in the two after it, then a frame without one)
        jr c,ee_lp
        ld b,a
        and 3
        cp 3
        jr z,ee_lp
        ld c,a                  ; C = the group
        ld a,b
        rrca
        rrca
        and 1Fh                 ;   A = its step
        ld b,c
        inc b
        ld hl,ee_out-20
        ld de,20
eel3:   add hl,de
        djnz eel3
        ld e,a
        add hl,de
        ld a,(hl)               ; its level
        call ee_lev
        jr eel5
eel4:   ld c,0
        ld a,255
        call ee_lev
        ld c,1
        ld a,255
        call ee_lev
        ld c,2
        ld a,255
        call ee_lev
eel5:   call ee_rd              ; the lists before them taken?
        call ee_bld
        ld a,(ee_k)
        cp 78
        jr nz,ee_lp
        call ee_rd              ; all black: seen for a frame
        ld a,(V9_VBL)
        call ee_vi

ee_blk: ld a,MQ_STOP            ; (the fade is over since long: 45 of the V9958's frames)
        ld (mus_q),a
        di                      ; the display off, two whole frames of it before the bands' interrupts (docs/HW_V9990.md rule 15)
        ld a,8
        out (V9_SEL),a
        ld a,2
        out (V9_REG),a
        ld a,15
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld (v9_r15),a
        ei
        ld a,(V9_VBL)
        call ee_vi
        ld a,(V9_VBL)
        call ee_vi
        di
        call ez_ioff
        ld hl,(ee_ps+4)         ; the round's page 0 as it was
        ld (EE_VQSW),hl
        ld hl,(ee_ps)
        ld (X31_mp_swm+1),hl
        ld hl,(ee_ps+2)
        ld (X31_mp_swo+1),hl
        ld a,2
        ld (V9_HOLD),a
        ld a,R4_RSEG            ; page 0 on the renderer's own segment, as at every round's end (msx/v9k/v9shut4.asm s4_seg8)
        out (0FCh),a
        xor a
        ld (v9_ready),a
        ld hl,score             ; st_carry: the score, the lives, round 10
        ld de,st_carry
        ld bc,4
        ldir
        ld a,(lives)
        ld (de),a
        inc de
        ld a,10
        ld (de),a
        ld hl,fb_d4x            ; the restart into the front's mode 3 (msx/v9k/v9bflow.asm fb_d4), end_in through x_bonus; never back
        ld a,FAR34_BANK
        jp far_go

ez_mk5: ld hl,EZ_5              ; the table: (v x 62 + 255) / 510
        ld de,255-510
        ld c,0
ezm1:   ld (hl),c
        ld a,e
        add a,62
        ld e,a
        jr nc,ezm2
        inc d
        jr nz,ezm2
        ld a,e                  ; (510 reached: the next value)
        sub 510&255
        ld e,a
        ld a,d
        sbc a,510/256
        ld d,a
        inc c
ezm2:   inc l
        jr nz,ezm1
        ret

ee_vi:  ld hl,V9_VBL            ; the V9990's frames past the number A (65,536 looks at most); A kept
        ld de,0
eev1:   cp (hl)
        ret nz
        dec de
        inc d
        dec d
        jr nz,eev1
        inc e
        dec e
        jr nz,eev1
        ret

ee_rd:  ld de,8000              ; the waiting lists taken (line 227: a frame at most; 8,000 looks, some frames, should none be)
eer1:   ld a,(ee_rdy)
        or a
        ret z
        dec de
        ld a,d
        or e
        jr nz,eer1
        ret

ee_swr:                         ; at EE_SW (interrupts off, line 227, VR 1): what v9_irq's `call nz,swap` goes to: the lists that wait are the ones from now on
        ld a,(ee_rdy)
        or a
        jr z,eesw
        xor a
        ld (ee_rdy),a
        ld hl,(ee_nx+2)
        ld (X31_mp_swm+1),hl
        ld hl,(ee_nx+4)
        ld (X31_mp_swo+1),hl
        ld hl,(ee_nx)
        ld (EE_SW+eesw-ee_swr+1),hl
eesw:   ld hl,SWRAM             ; (the round's own until the first list)
        jp X31_swap
ee_sws:

ee_lev:                         ; group C's table for the level A: 5 bits -> 8, less the level, -> 5
        ld b,a
        ld a,c
        rrca
        rrca
        rrca
        ld l,a
        ld h,EE_T/256
        ld c,b
        ld b,32
        ld d,EZ_5/256
        xor a                   ; the channel's 5 bits
eet1:   push af
        ld e,a
        rlca
        rlca
        rlca
        srl e
        srl e
        or e
        sub c
        jr nc,eet2
        xor a
eet2:   ld e,a
        ld a,(de)
        ld (hl),a
        inc l
        pop af
        inc a
        djnz eet1
        ret

ee_bld:                         ; the three lists as the levels have them, into the place not in use; then they wait
        ld a,(ee_hi)
        ld d,a
        xor 6                   ; (C2h, C4h)
        ld (ee_hi),a
        ld e,0
        ld (ee_nx),de
        ld hl,EE_BASE           ; the blank's: one run, all 64
        ld a,1
        ld (de),a
        inc de
        xor a
        ld (de),a
        inc de
        ld a,192
        ld (de),a
        inc de
        ld bc,EE_GRP
eeb1:   ld a,(bc)
        inc c
        push bc
        ld c,a
        ld b,3
        call ee_map
        pop bc
        ld a,c
        or a
        jr nz,eeb1
        ld (ee_nx+2),de
        ld hl,(ee_ps)
        ld c,1
        call ee_lst
        ld (ee_nx+4),de
        ld hl,(ee_ps+2)
        ld c,0
        call ee_lst
        ld a,1
        ld (ee_rdy),a
        ret
ee_lst:                         ; HL = a list of the round's -> DE; C = 0: all of it the texts'
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        or a
        ret z
        ld b,a
ees1:   push bc
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld b,a
        ld a,c
        or a
        jr z,ees2
        ld a,b
        cp 64
        ld a,64                 ; (bank 0: the layers')
        jr c,ees2
        ld a,32
ees2:   ld c,a
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld b,a
        call ee_map
        pop bc
        djnz ees1
        ret
ee_map: ld a,(hl)               ; B bytes from HL to DE through group C's table
        and 1Fh
        or c
        inc hl
        push hl
        ld h,EE_T/256
        ld l,a
        ld a,(hl)
        pop hl
        ld (de),a
        inc de
        djnz ee_map
        ret

; --- states 2 to 6 (msx/game.asm's restart, the front's mode 3: interrupts off, IM 1, page 0 on the BIOS, the display off, the RAM clear but st_carry)
end_in:
        di
        ld a,SND_BANK           ; the sound's whole start-up in the black, then the effects as the front's: docs/HW_OPL4.md; under B800h:
        call map8               ; the MSX Pico+ rule
        call snd_init
        call pcm_front
        ld a,2                  ; (ISR_RAM's routine is a jump here: the refills' gate, ez_ion)
        ld (pcm_fr),a
        ld a,SPR_BANK
        call map8
        if $ > 0B800h
        error "msx/v9k/v9end.asm: snd_init's call past B7FFh (the MSX Pico+'s SCC window)"
        endif
        in a,(0A8h)             ; page 0 on its RAM
        or 3
        out (0A8h),a
        ld a,0FFh               ; (a cheat build's F5: msx/far19.asm's keys want a map)
        ld (st_map),a
        ld a,8                  ; the display off since the round's end; the registers
        out (V9_SEL),a
        ld a,2
        out (V9_REG),a
        ld a,6
        out (V9_SEL),a
        ld hl,ez_regs
        ld bc,23*256+V9_REG
        otir
        call ez_mk5
        call ez_ion
        ld a,V9ZF_BANK          ; the memory: map 2's unpacker (msx/v9k/v9unz.asm) at its place in page 0
        call map8
        ld hl,V9ZF_AT
        ld de,ZX_RAM
        ld bc,192
        ldir
        ld hl,ez_zt
        ld b,EZ_NP
ezi_z:  push bc
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        di
        call ez_wad
        ei
        ld a,(hl)
        inc hl
        call map8
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        call ZX_RAM
        pop hl
        pop bc
        djnz ezi_z

        ld de,EZ_P0+EP_SAT      ; both pictures' sprite tables: what does not change
        call ez_sat0
        ld de,EZ_P0+0400h+EP_SAT
        call ez_sat0
        ld hl,EZ_P0             ; the first picture: all black
        ld (ez_cur),hl
        ld (ez_nxt),hl
        call ez_bld
        ld a,1
        ld (ez_rdy),a
        di                      ; from here on the pictures are shown
        ld a,V9_IL_BLK
        call ez_il+EZRD
        ld a,3
        out (V9_INT),a
        ld a,9
        out (V9_SEL),a
        ld a,3
        out (V9_REG),a
        ld a,1
        ld (ez_on),a
        ei
        ld b,3                  ; its colours are there: the display on
ezx1:   call ez_vi1
        djnz ezx1
        di
        ld a,8
        out (V9_SEL),a
        ld a,082h
        out (V9_REG),a
        ei
        ld a,1                  ; the arcade's $33
        ld (mus_q),a
        ld a,(vbl_count)
        ld (ez_fr),a

; the arcade's clock from the V9990's frames, each counted once; at each of its frames a picture
ez_lp:  ld hl,vbl_count
        ld a,(ez_fr)
ezl1:   cp (hl)
        jr z,ezl1
        inc a
        ld (ez_fr),a
        ld hl,(ez_acc)
        ld de,EZ_CLK
        add hl,de
        ld (ez_acc),hl
        jr nc,ez_lp
        ld hl,(ez_f)
        inc hl
        ld (ez_f),hl
        ld de,EZ_END
        or a
        sbc hl,de
        jr z,ez_out
        call ez_step
ezl2:   ld a,(ez_rdy)           ; (the last picture taken: always, unless two of the arcade's frames are owed at once)
        or a
        jr nz,ezl2
        ld hl,(ez_cur)
        ld a,h
        xor 4                   ; (D1h, D5h)
        ld h,a
        ld (ez_nxt),hl
        call ez_bld
        ld a,1
        ld (ez_rdy),a
        jr ez_lp
        if ((EZ_P0/256) ^ 4) - (EZ_P0/256) - 4
        error "msx/v9k/v9end.asm: the two pictures are not 2 apart by one bit"
        endif

ez_out: call ez_vi1             ; the round's end: the last picture for its frame, then black
        di
        ld a,8
        out (V9_SEL),a
        ld a,2
        out (V9_REG),a
        ei
        call ez_vi1
        call ez_vi1
        di
        call ez_ioff
        xor a
        ld (ez_on),a
        ld (v9_map),a           ; no map's set is loaded for the next game: map 1's whole (msx/v9k/v9rset.asm v9_mapset)
        ld (v9_stmap),a
        ld a,2
        ld (V9_HOLD),a
        ei
        ld hl,st_carry+3        ; score code $37: 270,000 on the score carried here (BCD, its highest digits first)
        ld de,score+3
        ld c,4
        ld a,(hl)
        ld (de),a
        dec hl
        dec de
        ld a,(hl)
        ld (de),a
        dec hl
        dec de
        ld a,(hl)
        add a,27h
        daa
        ld (de),a
        dec hl
        dec de
        ld a,(hl)
        adc a,0
        daa
        ld (de),a
        ld a,(st_carry+4)
        ld (lives),a
        ld a,8                  ; (RD: "AL")
        ld (st_map),a
        ld hl,X34_m2_vpon       ; the front's lasting views, which this picture overwrote
        ld a,FAR34_BANK
        call fx_far
        ld hl,X34_m2_rec        ; the record's name entry or the front (never back)
        ld a,FAR34_BANK
        jp far_go

ez_vi1: ld hl,vbl_count         ; the V9990's next frame
        ld a,(hl)
ezv9:   cp (hl)
        jr z,ezv9
        ret
ez_ioff:                        ; (interrupts off) the V9990's interrupts off, its flags cleared
        ld a,9
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        ret
ez_wad: push af                 ; (interrupts off) the VRAM's write address A (A18-A16), DE
        xor a
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        pop af
        out (V9_REG),a
        ret
ez_sat0:                        ; the covers, then 54 entries without a letter -> DE
        ld hl,ez_cov
        ld b,12
ezs1:   ld a,(hl)
        inc hl
        ld (de),a
        inc de
        ld a,1
        ld (de),a
        inc de
        ld a,(hl)
        inc hl
        ld (de),a
        inc de
        ld a,080h
        ld (de),a
        inc de
        djnz ezs1
        ld b,9
ezs2:   ld c,EZ_TX
ezs3:   inc de
        inc de
        ld a,c
        ld (de),a
        inc de
        ld a,080h
        ld (de),a
        inc de
        ld a,c
        add a,16
        ld c,a
        cp EZ_TX+96
        jr nz,ezs3
        djnz ezs2
        ret

ez_step:                        ; what the arcade's frame ez_f changes in the fades, and the sound
        if EZ_EXT               ; the play time ($FFB21B: it runs through the ending too) stands for the frames that the port's lines add to state 4: a
        ld hl,(ez_f)            ; record's TIME is the arcade's, however long the text is
        ld de,EZ_S4
        or a
        sbc hl,de
        jr nz,ezp8
        ld a,(hs_on)
        ld (ez_hs),a
        xor a
        jr ezp9
ezp8:   ld de,EZ_EXT
        or a
        sbc hl,de
        jr nz,ezp0
        ld a,(ez_hs)
ezp9:   ld (hs_on),a
ezp0:
        endif
        ld hl,(ez_f)
        ld de,EZ_STOP
        or a
        sbc hl,de
        jr c,ezp3               ; (before it: state 2's fade, or none)
        jr nz,ezp1
        ld a,MQ_STOP            ; the arcade's $01
        ld (mus_q),a
        ret
ezp1:   ld a,l
        cp EZ_OUT-EZ_STOP
        ret c
        jr nz,ezp2
        ld hl,0                 ; state 6's fade: out, from its first step
        ld (ez_ph),hl
        ld (ez_lv),hl
        xor a
        ld (ez_lv+2),a
        inc a
        ld (ez_md),a
ezp2:   ld a,(ez_ph)            ; its levels: 4, 8, 12 and 12 more at every step
        ld c,a
        ld a,(ez_k)
        ld b,a
        add a,a
        add a,b
        add a,c
        inc a
        cp 64
        jr c,ezp6
        ld a,63
ezp6:   add a,a
        add a,a
        jr ezp5
ezp3:   ld a,(ez_k)
        cp EZ_NIN
        ret nc                  ; (all 29 steps done)
        ld e,a
        ld d,0
        ld a,(ez_ph)
        ld c,a
        ld hl,ez_in
        add hl,de
        ld b,a
        inc b
        ld e,EZ_NIN
        jr ezp7
ezp4:   add hl,de
ezp7:   djnz ezp4
        ld a,(hl)
ezp5:   ld b,0                  ; A = the level of the group C
        ld hl,ez_lv
        add hl,bc
        ld (hl),a
        ld hl,ez_ph
        inc (hl)
        ld a,(hl)
        cp 3
        ret c
        ld (hl),b
        inc hl
        inc (hl)
        ret
        if (ez_k-ez_ph-1) | (EZ_NIN*3-EZ_S4+1)
        error "msx/v9k/v9end.asm: ez_ph and ez_k side by side, state 2's steps up to state 4"
        endif

ez_bld:                         ; the picture of the arcade's frame ez_f into (ez_nxt)
        ld hl,(ez_f)            ; the frames since state 4 began (0 before)
        ld de,EZ_S4
        or a
        sbc hl,de
        jr nc,ezb1
        ld hl,0
ezb1:   push hl
        ld de,EZ_N6             ; the skyline's x: half of them, a dot more once state 5 has begun, until state 6
        call ez_min
        push hl
        ld de,EZ_N5+2           ; (the arcade's frame 3825: two dots at once)
        or a
        sbc hl,de
        pop hl
        jr c,ezb2
        inc hl
        inc hl
ezb2:   srl h
        rr l
        ld de,(ez_nxt)
        ld a,l
        and 7
        ld (de),a               ; R#23
        inc de
        srl h                   ; (512 is a whole turn: x / 8 mod 64)
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
        and 3Fh
        ld (de),a               ; R#24
        pop hl
        ld de,EZ_N5             ; the column's lines gone up: half of them
        call ez_min
        srl h
        rr l
        ld de,8                 ; + 8: its low 4 bits the lines of the first row that have gone, the rest that row
        add hl,de
        ld a,l
        and 0Fh
        ld c,a
        ld a,EZ_WY-1
        sub c
        ld c,a                  ; C = its Y (the table's: a line less)
        ld a,l
        and 0F0h
        ld l,a                  ; HL = 16 x the row: x 6 / 16
        srl h
        rr l
        srl h
        rr l
        ld d,h
        ld e,l                  ; (x 4)
        srl h
        rr l                    ; (x 2)
        add hl,de
        ld de,ez_rows
        add hl,de
        push hl
        ld hl,(ez_nxt)
        ld de,EP_SAT+48
        add hl,de
        pop de                  ; DE -> the first row's patterns
        ld b,9
ezb3:   push bc
        ld b,6
ezb4:   ld (hl),c               ; its line,
        inc hl
        ld a,(de)               ;   its letters
        inc de
        ld (hl),a
        inc hl
        inc hl
        inc hl
        djnz ezb4
        pop bc
        ld a,c
        add a,16
        ld c,a
        djnz ezb3
        call ez_cel             ; HL -> EP_CEL; out: DE -> the colours
        ld hl,ez_base
        ld a,(ez_lv+2)          ; bank 0 the skyline's,
        ld c,a
        ld b,48
        call ez_col
        ld a,(ez_lv+1)          ; bank 1 the car's,
        ld c,a
        ld b,48
        call ez_col
        ld a,(ez_lv)            ; bank 2 the letters'
        ld c,a
        ld b,48
        call ez_col
        ld a,(ez_lv+2)
        ld c,a
        call ez_run             ; (HL on ez_bnd)
ez_run: ld a,4                  ; four entries as runs of one
        ld (de),a
        inc de
        ld b,a
ezr1:   push bc
        ld a,(hl)
        inc hl
        ld (de),a
        inc de
        ld a,3
        ld (de),a
        inc de
        ld b,a
        call ez_col
        pop bc
        djnz ezr1
        ret

ez_cel:                         ; HL -> EP_CEL: what the picture brings of a line of the port's: the one that comes into the table 9 rows after the first. A row is
        ld (hl),0               ; the first for 32 frames (none before state 4): in its frames 2 to 7 a pattern each; its place is another line's no more
        push hl
        ld hl,(ez_f)
        ld de,EZ_S4
        or a
        sbc hl,de
        jr c,ezt9
        ld de,EZ_N5
        call ez_min
        srl h
        rr l
        ld a,0                  ; (the carry kept)
        rla
        ld c,a
        ld de,8
        add hl,de
        ld a,l
        and 0Fh
        add a,a
        add a,c                 ; the row's frame
        sub 2
        cp 6
        jr nc,ezt9
        ld c,a                  ; C = the pattern of the six
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h                  ; the first row (HL / 16)
        add a,9
        sub EZ_RQ
        cp EZ_RN
        jr c,ezt1
ezt9:   pop hl
        ld de,EP_PAL-EP_CEL
        add hl,de
        ex de,hl
        ret
ezt1:   ld l,a                  ; the line's signs: 12 x its number, 2 x the pattern
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,de
        add hl,hl
        add hl,hl
        ld e,c
        add hl,de
        add hl,de
        ld de,ez_txt
        add hl,de
ezt2:   sub EZ_TURN             ; its place: its number mod 10
        jr nc,ezt2
        add a,EZ_TURN
        ld b,a                  ; x 6
        add a,a
        add a,b
        add a,a
        add a,c
        add a,EZ_RP
        ld c,a                  ; C = its number among the patterns
        pop de
        ld a,1
        ld (de),a
        inc de
        ld a,c                  ; its address: 16 of 16 x 16 dots side by side in a bitmap of 128 bytes a line
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld (de),a
        inc de
        ld a,c
        rrca                    ; (its high 4 bits x 8)
        and 078h
        add a,EZ_RH
        ld (de),a
        inc de
        push de
        ld a,(hl)
        inc hl
        push hl
        call ez_sig             ; the left sign's lines, then the right one's between them
        pop hl
        pop de
        ld a,(hl)
        inc de
        inc de
        inc de
        inc de
        call ez_sig
        dec de                  ; (DE 4 past the last line's end)
        dec de
        dec de
        dec de
        ret
ez_sig:                         ; the sign A: its 8 lines of 4 bytes -> DE, 8 bytes a line
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,ez_gly
        add hl,bc
        ld bc,8*256+0FFh        ; (LDI counts in C)
ezg1:   ldi
        ldi
        ldi
        ldi
        inc de
        inc de
        inc de
        inc de
        djnz ezg1
        ret
        if (EP_PAL-EP_CEL-67) | (EZ_RP & 0Fh)
        error "msx/v9k/v9end.asm: ez_cel's record is not 67 bytes, or the port's patterns do not begin a row of 16"
        endif

ez_min: push hl                 ; HL = the lesser of HL and DE
        or a
        sbc hl,de
        pop hl
        ret c
        ex de,hl
        ret

ez_col:                         ; B channels of 8 bits from HL to DE by the level C, 5 bits
        ld a,(ez_md)
        or a
        jr nz,ezc3
ezc1:   ld a,(hl)
        cp c
        jr c,ezc2
        ld a,c
ezc2:   push hl
        ld h,EZ_5/256
        ld l,a
        ld a,(hl)
        pop hl
        inc hl
        ld (de),a
        inc de
        djnz ezc1
        ret
ezc3:   ld a,(hl)
        sub c
        jr nc,ezc4
        xor a
ezc4:   push hl
        ld h,EZ_5/256
        ld l,a
        ld a,(hl)
        pop hl
        inc hl
        ld (de),a
        inc de
        djnz ezc3
        ret

ez_regs:   db 05h, 0, 02h, 1    ; R#6-R#9: P1 (512 wide, 4 bits), NTSC, the display off, the frame's interrupt on
        db 0, 0, 0, 01h         ; R#10-R#13: no line; layer A's colours bank 1, layer B's bank 0, as round 1's
        db 0, 0, 0              ; R#14-R#16: the backdrop entry 0
        db EZ_SY, 0, 0, 0, EZ_SY, 0, 0, 0       ; R#17-R#24: both layers 6 lines up
        db 0Ch, 0, 0, 0         ; R#25: the sprites' patterns at 30000h; R#26-R#28 as msx/v9k/v9rset.asm rg_p1
        if $-ez_regs-23
        error "msx/v9k/v9end.asm: ez_regs is not R#6-R#28"
        endif
ez_cov:    db EZ_WY-17,EZ_TX, EZ_WY-17,EZ_TX+16, EZ_WY-17,EZ_TX+32, EZ_WY-17,EZ_TX+48, EZ_WY-17,EZ_TX+64, EZ_WY-17,EZ_TX+80       ; the covers: Y less one, X
        db EZ_WY+127,EZ_TX, EZ_WY+127,EZ_TX+16, EZ_WY+127,EZ_TX+32, EZ_WY+127,EZ_TX+48, EZ_WY+127,EZ_TX+64, EZ_WY+127,EZ_TX+80
        include "v9end.inc"     ; (tools/v9k/ote/mkv9end.py) the streams, the colours, the rows, the levels

; --- the interrupts (msx/v9k/v9bonus.asm b9_ion, b9_isr and what it calls: the same but for the V9990's work)
ez_ion:                         ; IM 2, the routines in RAM, both chips' interrupts on
        di
        ld hl,ezr_rom
        ld de,EZR_AT
        ld bc,EZR_LEN
        ldir
        ld hl,IM2_TAB
        ld de,IM2_TAB+1
        ld bc,256
        ld (hl),IM2_VEC
        ldir
        ld a,0C3h
        ld (ISR_RAM),a
        ld hl,EZR_AT
        ld (ISR_RAM+1),hl
        ld hl,ez_gt             ; V9_GATE's own bytes there: msx/sound.asm rfi_on, for the refill at the music tick's end
        ld de,V9_GATE
        ld bc,ezi1-ez_gt
        ldir
        ld a,IM2_TAB/256
        ld i,a
        im 2
        ld hl,EZV               ; the state
        ld de,EZV+1
        ld bc,EZV_LEN-1
        ld (hl),0
        ldir
        ld a,1
        ld (isr_own),a
        ld a,FR_R19S            ; the V9958's: R#19 the effects' last refill (msx/sound.asm pcm_schf), R#0 its own with IE1
        out (VDP_CTRL),a
        ld a,080h+19
        out (VDP_CTRL),a
        ld a,(RG0SAV)
        or 010h
        out (VDP_CTRL),a
        ld a,080h+0
        out (VDP_CTRL),a
        ld a,7                  ; the V9990's: its frame
        out (V9_INT),a
        ld a,9
        out (V9_SEL),a
        ld a,1
        out (V9_REG),a
        ei
        ret

; The routines run from RAM at EZR_AT: a label L of them is L+EZRD there.
ezr_rom:
EZRD:      equ EZR_AT-ezr_rom
ez_isr:                         ; the interrupt routine: the V9990's line and frame first; else the V9958's line (the effects'
        push af                 ; refill) or frame (the effects, the music)
        in a,(V9_INT)
        and 3
        jr z,ezi1
ezi0:   push bc
        push de
        push hl
        call ez_v9+EZRD
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
ez_gt:                          ; ISR_RAM's routine while a V9958 refill runs with the interrupts on: the V9990's line interrupt
        push af                 ; served, so the colours by lines keep their lines; any other back with the interrupts off, still
        in a,(V9_INT)           ; pending: it comes again after the refill
        and 2
        jp nz,ezi0+EZRD
        pop af
        reti
ezi1:   push bc
        push de
        push hl
        push ix                 ; (the refill and the music may leave IX changed)
        ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1
        in a,(VDP_CTRL)         ; S#1 (the read acknowledges FH)
        ld c,a
        ld b,S1_GAP
ezi2:   djnz ezi2
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 0
        rrc c
        jr nc,ezi3
        call ez_gon+EZRD
        call pcm_fline
        call ez_gof+EZRD
        jr ezi9
ezi3:   in a,(VDP_CTRL)         ; S#0: acknowledges VBLANK
        rlca
        jr nc,ezi9
        ld hl,ez_nv             ; the V9990's frame not seen for 3 of the V9958's: its work here, so that the ending goes on should
        inc (hl)                ; a VI stop coming
        ld a,(hl)
        cp 3
        jr c,ezi5
        dec (hl)
        call ez_vi+EZRD
ezi5:   call ez_gon+EZRD
        call pcm_vbl_go
        call ez_gof+EZRD
        ld hl,ez_busy           ; amid the blank's work: the music at its end
        bit 0,(hl)
        jr z,ezi4
        set 7,(hl)
        jr ezi9
ezi4:   call snd_isr
ezi9:   pop ix
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
ez_gon: ld hl,ez_gt+EZRD
        ld (ISR_RAM+1),hl
        ei
        ret
ez_gof: di
        ld hl,EZR_AT
        ld (ISR_RAM+1),hl
        ret

ez_v9:                          ; (interrupts off) the V9990's: HI, line 227's or line EZ_BL's
        in a,(V9_INT)
        ld b,a
        bit 1,b
        jr z,ezv1
        ld a,2
        out (V9_INT),a
        ld a,(ez_on)
        or a
        jr z,ezv1
        push bc
        call ez_hi+EZRD
        pop bc
ezv1:   bit 0,b
        ret z
        ld a,1                  ; VI: the picture's end (the bottom border)
        out (V9_INT),a
        xor a
        ld (ez_nv),a
ez_vi:  xor a                   ; (its work; from ezi3 too)
        ld (ez_hn),a
        ld hl,vbl_count
        inc (hl)
        ld a,(ez_on)
        or a
        ret z
        ld a,1                  ; the blank's work, the interrupts on (the V9958's refills keep their lines) but in the register
        ld (ez_busy),a          ; runs
        ld a,V9_IL_BLK          ; the next line interrupt: the palette's
        call ez_il+EZRD
        ld a,(ez_rdy)
        or a
        jr z,ezv2
        ld hl,(ez_nxt)          ; the new picture
        ld (ez_cur),hl
        ld a,23                 ; layer B's scroll X
        out (V9_SEL),a
        ld a,(hl)
        out (V9_REG),a
        inc hl
        ld a,(hl)
        out (V9_REG),a
        inc hl
        xor a                   ; the sprite table (3FE00h), its 66 entries in use
        out (V9_SEL),a
        out (V9_REG),a
        ld a,0FEh
        out (V9_REG),a
        ld a,3
        out (V9_REG),a
        ei
        ld bc,8*256+V9_VRAM
        otir
        otir                    ; (B 0: 256)
        ld a,(hl)               ; a pattern's half for a line of the port's: 8 lines of 8 bytes, each at its address
        or a
        jr z,ezv3
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld b,8*(8+1)
ezv4:   di
        xor a
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        ld a,3
        out (V9_REG),a
        ei
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        ld a,e
        add a,128
        ld e,a
        jr nc,ezv5
        inc d
ezv5:   djnz ezv4
ezv3:
        ld hl,(ez_shn)          ; (the pictures shown, for the checks)
        inc hl
        ld (ez_shn),hl
        xor a
        ld (ez_rdy),a
ezv2:   di
        ld hl,ez_busy
        ld a,(hl)
        ld (hl),0
        rla
        call c,snd_isr          ; the music a V9958 frame left meanwhile
        ret

ez_il:  ld b,a                  ; R#10 = A, R#11 = 0: the line interrupt's line
        ld a,10
        out (V9_SEL),a
        ld a,b
        out (V9_REG),a
        xor a
        out (V9_REG),a
        ret

ez_hi:                          ; (interrupts off) the frame's line interrupts: the first is line 227's
        ld hl,ez_hn
        ld a,(hl)
        inc (hl)
        or a
        jr nz,ezh1
        ld a,EZ_BL
        call ez_il+EZRD
        ld hl,(ez_cur)
        in a,(V9_STAT)          ; VR 0 (so late that a picture is drawn again): the four entries of its top, one in each line's
        and 40h                 ; blank; the rest with the next one
        ld de,EP_TOP
        jr z,ezh2
        ld de,EP_PAL
        add hl,de
        ld a,14
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld bc,144*256+V9_PALP
        otir
        ret
ezh1:   dec a
        ret nz
        ld hl,(ez_cur)
        ld de,EP_BND
ezh2:   add hl,de
        ld b,(hl)               ; HL -> palette runs, an entry in each line's blank (msx/v9k/v9r.asm bandw: a palette write
        inc hl                  ; while the V9990 draws shows as a dot)
ezh3:   push bc
        ld a,14
        out (V9_SEL),a
        ld a,(hl)
        inc hl
        out (V9_REG),a
        inc hl                  ; (3 bytes each)
        ld c,V9_PALP
        ld e,V9_BANDW
        ld b,e
ezh4:   in a,(V9_STAT)          ; HR 0: the line's picture
        and 20h
        jr z,ezh5
        dec e
        jr nz,ezh4
ezh5:   in a,(V9_STAT)          ; HR 1: its end
        and 20h
        jr nz,ezh6
        djnz ezh5
        pop bc                  ; (a wait past its cap: the rest left for this picture)
        ret
ezh6:   ld a,V9_BANDD           ; past the right border
ezh7:   dec a
        jr nz,ezh7
        outi
        outi
        outi
        pop bc
        djnz ezh3
        ret
ezr_end:
EZR_LEN:   equ ezr_end-ezr_rom
        if EZR_LEN > EZV-EZR_AT
        error "msx/v9k/v9end.asm: the routines in RAM pass their room"
        endif
        if ezr_end > 0B800h
        error "msx/v9k/v9end.asm: what end_in needs after the sound's start-up lies past B7FFh"
        endif

ez_x:                           ; the bank's end
