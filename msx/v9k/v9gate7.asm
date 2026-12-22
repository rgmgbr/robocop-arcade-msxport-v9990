; msx/v9k/v9gate7.asm (FAR47; om2's frame, 2026-12-22): round 7's (map 5, the OMNI headquarters) places in the code that runs from RAM,
; and the crowd's gate. msx/v9k/v9gate5.asm (FAR43, round 5's) is the model, and the jump table the same (msx/equ.inc r5_offf-r5_rulf). The
; bank lies among the free banks (Makefile, --fill FAR47=!...: tools/mkrom.py), so that no other bank moves.
;
; - r7_off, r7_on: map 5's places in page 1's RAM copy (the fixed code's, never copied again at a restart): out at every round's
;   set-up, before map 4's, in after them on map 5 (msx/v9k/v9gate4.asm r47_on): j7_hook.
; - r7_ram: its places in RAM2, RAM3 and the overlay (msx/far7.asm sih7: just copied from the ROM at every round's set-up).
; - g7_gate: the crowd's gate (om4: everybody comes in today, by the MSX2 edition's caps).
; - r7_rul: the rules' page (om4: none today, the ticks run as rounds 1 and 2's).

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM (the gate's bytes)
        include "v9ram4.inc"    ; maps 4's and 5's memory
        include "v9ram7.inc"

        org FAR_AT
j_r5_offf:    jp r7_off
j_r5_onf:     jp r7_on
j_r5_ramf:    jp r7_ram
j_g5_gatef:   jp g7_gate
j_r5_rulf:    jp r7_rul

r7_off:                         ; map 5's places out (A, BC, DE, HL spent)
        ld a,(cpu_r8)           ; (no RAM copy: nothing)
        or a
        ret z
        ld a,(f6_call+1)        ; (in? its type bank tells)
        cp FAR48_BANK
        ret nz
        ld hl,j7_hook+2
        jr r7o1
r7_on:  ld a,(cpu_r8)           ; map 5's places in
        or a
        ret z
        ld hl,j7_hook+5
r7o1:                           ; HL -> the first place's three bytes to put: its own or, 3 on, map 5's
        ld de,j7_hook
        ld b,(j7_hke-j7_hook)/8
r7o2:   push bc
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
        djnz r7o2
        ret

r7_ram:                         ; map 5's places in RAM2, RAM3 and the overlay
        ld hl,r7_tab
        ld b,(r7_tabe-r7_tab)/5
r7rm1:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push bc
        ld bc,3
        ldir
        pop bc
        djnz r7rm1
        ret
r7_tab: dw X4_B1                ; the type bank (ld a,n and the next byte): sm_two6's
        db 03Eh, FAR48_BANK, 021h
        dw X4_B2                ;   the solids' entries
        db 03Eh, FAR48_BANK, 0CDh
        dw X4_B3
        db 03Eh, FAR48_BANK, 0CDh
r7_tabe:

g7_gate: xor a                  ; (msx/v9k/v9gate.asm g2_ot7) C = a queue: CY it comes now (g_on 0: the gate is not on)
        ld (g_on),a
        scf
        ret

r7_rul: ret

                                ; a place: its address, its own three bytes, map 5's
j7_hook: dw f6_call             ; FAR5's way into the type bank (msx/drumvdp.asm df_tick: the flying drum's job, which never starts in
        db 03Eh, FAR6_BANK, 0CDh        ; this edition: msx/drum6.asm); the first record: r7_off knows by it that they are in
        db 03Eh, FAR48_BANK, 0CDh
        dw pump                 ; the V9958's jobs: none ever starts on map 5 in this edition, and no screen shows what its feed draws
        db 0F5h, 0C5h, 0EDh
        db 0C9h, 0C5h, 0EDh
        dw wait_tick
        db 0CDh
        dw feed_step
        db 0, 0, 0
        dw an_update            ; (the police car's light on the V9958)
        db 03Ah
        dw an_row
        db 0C9h
        dw an_row
j7_hke:
        if (j7_hke-j7_hook) & 7
        error "msx/v9k/v9gate7.asm: j7_hook's records are 8 bytes"
        endif
g7_x:                           ; FAR47's end
