; msx/v9k/v9gate5.asm (FAR43, nf2's frame, 2026-12-19; its rules are step nf5's): round 5's (map 3, the narcotics factory) places in
; the code that runs from RAM, and its crowd gate. msx/v9k/v9gate4.asm (FAR36) is the model. The bank lies among the free banks
; (Makefile, --fill FAR43=!...: tools/mkrom.py), so that no other bank moves.
;
; - r5_off, r5_on: map 3's places in page 1's RAM copy (the fixed code's, never copied again at a restart): out at every round's
;   set-up, before map 4's, in after them on map 3 (msx/v9k/v9gate4.asm r45_on). What stands there now is only what the V9990
;   edition does not need on this map (j5_hook).
; - r5_ram: its places in RAM2, RAM3 and the overlay (msx/far7.asm sih5: just copied from the ROM at every round's set-up).
; - g5_gate: the crowd's gate. None yet: everybody comes at once.
; - r5_rul: the rules' page, as msx/v9k/v9gate4.asm r4_rul makes round 4's. None yet: the ticks run from the ROM, page 0 on the BIOS.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM (LINECNT, the gate's bytes)
        include "v9ram4.inc"    ; maps 4's and 3's memory
        include "v9ram5.inc"

        org FAR_AT
j_r5_offf:    jp r5_off
j_r5_onf:     jp r5_on
j_r5_ramf:    jp r5_ram
j_g5_gatef:   jp g5_gate
j_r5_rulf:    jp r5_rul

r5_off:                         ; map 3's places out (A, BC, DE, HL spent)
        ld a,(cpu_r8)           ; (no RAM copy: nothing)
        or a
        ret z
        ld a,(f6_call+1)        ; (in? its type bank tells; map 4's places are others', but for the jobs' three: pump, wait_tick and
        cp FAR44_BANK           ; an_update are in both lists)
        ret nz
        ld hl,j5_hook+2
        jr r5o1
r5_on:  ld a,(cpu_r8)           ; map 3's places in
        or a
        ret z
        ld hl,j5_hook+5
r5o1:                           ; HL -> the first place's three bytes to put: its own or, 3 on, map 3's
        ld de,j5_hook
        ld b,(j5_hke-j5_hook)/8
r5o2:   push bc
        push de
        push hl
        ex de,hl                ; DE = the place
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop hl
        push hl
        ld bc,3
        ldir
        pop hl
        ld de,8
        add hl,de
        ex (sp),hl
        add hl,de
        ex de,hl
        pop hl
        pop bc
        djnz r5o2
        ret

r5_ram:                         ; map 3's places in RAM2, RAM3 and the overlay
        ld hl,r5_tab
        ld b,(r5_tabe-r5_tab)/5
r5rm1:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push bc
        ld bc,3
        ldir
        pop bc
        djnz r5rm1
        ret

g5_gate:                        ; (FAR24's g2_oth, by g2_gate) C = a slot's queue, its head waiting for a free slot: CY it comes now, NC it
        xor a                   ; waits (BC spent; IX, IY, 8000h's bank kept). g_on 1: no record is dropped (msx/v9k/v9gate4.asm g4_gate)
        ld (g_on),a
        scf
        ret

r5_rul: ret                     ; (FAR41's r4_set)

r5_tab: dw X4_B1                ; the type bank (ld a,n and the next byte): sm_two6's
        db 03Eh, FAR44_BANK, 021h
        dw X4_B2                ;   the solids' entries
        db 03Eh, FAR44_BANK, 0CDh
        dw X4_B3
        db 03Eh, FAR44_BANK, 0CDh
r5_tabe:
                                ; a place: its address, its own three bytes, map 3's
j5_hook: dw f6_call             ; FAR5's way into the type bank (msx/drumvdp.asm df_tick: the flying drum's job, which never starts in
        db 03Eh, FAR6_BANK, 0CDh        ; this edition: msx/drum6.asm); the first record: r5_off knows by it that they are in
        db 03Eh, FAR44_BANK, 0CDh
        dw pump                 ; the V9958's jobs: none ever starts on map 3 in this edition, and no screen shows what its feed draws
        db 0F5h, 0C5h, 0EDh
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
j5_hke:
        if (j5_hke-j5_hook) & 7
        error "msx/v9k/v9gate5.asm: j5_hook's records are 8 bytes"
        endif
g5_x:                           ; FAR43's end
