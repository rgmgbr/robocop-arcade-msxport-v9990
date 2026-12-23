; msx/v9k/v9gate8.asm (FAR51; oc2's frame, 2026-12-23): round 8's (map 6, OMNI's own building) places in the code that runs from RAM, and the
; crowd's gate. Round 7's own first frame (step om2's) is the model, and the jump table is the same (msx/equ.inc r5_offf-r5_rulf). The bank
; lies among the free ones (Makefile, --fill FAR51=!...: tools/mkrom.py), so that no other bank moves.
;
; - r8_off, r8_on: map 6's places in page 1's RAM copy (the fixed code's, never copied again at a restart): out at every round's set-up,
;   before map 4's, in after them on map 6 (msx/v9k/v9gate4.asm r47_on): j8_hook.
; - r8_ram: its places in RAM2, RAM3 and the overlay (msx/far7.asm sih7: just copied from the ROM at every round's set-up).
; - g8_gate: the crowd's gate (oc4: everybody comes in today, by the MSX2 edition's caps).
; - r8_rul: the rules' page (oc4: none today, the ticks run as rounds 1 and 2's).

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM (the gate's bytes)
        include "v9ram4.inc"    ; maps 4's to 6's memory
        include "v9ram7.inc"

        org FAR_AT
j_r5_offf:    jp r8_off
j_r5_onf:     jp r8_on
j_r5_ramf:    jp r8_ram
j_g5_gatef:   jp g8_gate
j_r5_rulf:    jp r8_rul
        if (j_r5_offf-r5_offf) | (j_r5_onf-r5_onf) | (j_r5_ramf-r5_ramf) | (j_g5_gatef-g5_gatef) | (j_r5_rulf-r5_rulf)
        error "msx/v9k/v9gate8.asm: the jump table (msx/equ.inc)"
        endif

r8_off:                         ; map 6's places out (A, BC, DE, HL spent)
        ld a,(cpu_r8)           ; (no RAM copy: nothing)
        or a
        ret z
        ld a,(f6_call+1)        ; (in? its type bank tells)
        cp FAR52_BANK
        ret nz
        ld hl,j8_hook+2
        jr r8o1
r8_on:  ld a,(cpu_r8)           ; map 6's places in
        or a
        ret z
        ld hl,j8_hook+5
r8o1:                           ; HL -> the first place's three bytes to put: its own or, 3 on, map 6's
        ld de,j8_hook
        ld b,(j8_hke-j8_hook)/8
r8o2:   push bc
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
        djnz r8o2
        ret

r8_ram:                         ; map 6's places in RAM2, RAM3 and the overlay
        ld hl,r8_tab
        ld b,(r8_tabe-r8_tab)/5
r8rm1:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push bc
        ld bc,3
        ldir
        pop bc
        djnz r8rm1
        ret
r8_tab: dw X4_B1                ; the type bank (ld a,n and the next byte): sm_two6's
        db 03Eh, FAR52_BANK, 021h
        dw X4_B2                ;   the solids' entries
        db 03Eh, FAR52_BANK, 0CDh
        dw X4_B3
        db 03Eh, FAR52_BANK, 0CDh
r8_tabe:

g8_gate: xor a                  ; (msx/v9k/v9gate.asm g2_oth) C = a queue: CY it comes now (g_on 0: the gate is not on)
        ld (g_on),a
        scf
        ret

r8_rul: ret

                                ; a place: its address, its own three bytes, map 6's
j8_hook: dw f6_call             ; FAR5's way into the type bank (msx/drumvdp.asm df_tick: the flying drum's job, which never starts in
        db 03Eh, FAR6_BANK, 0CDh        ; this edition: msx/drum6.asm); the first record: r8_off knows by it that they are in
        db 03Eh, FAR52_BANK, 0CDh
        dw pump                 ; the V9958's jobs: none ever starts on map 6 in this edition, and no screen shows what its feed draws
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
j8_hke:
        if (j8_hke-j8_hook) & 7
        error "msx/v9k/v9gate8.asm: j8_hook's records are 8 bytes"
        endif
g8_x:                           ; FAR51's end
