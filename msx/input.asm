; msx/input.asm (included by msx/game.asm): the inputs: joystick 1 or the keyboard.

; --- inputs: joystick 1 or the keyboard (cursor keys, SPACE attacks, M jumps); joystick button A
; attacks, B jumps. As read_inputs ($18A2): joy_new = newly pressed, attack held 48 ticks repeats.
TGB_LK:    equ 16               ; (m2rel) lab_keys's bytes and read_input's call of it: a release keeps their room
TGB_RI:    equ 3                ;   (msx/isr.asm TGB_IV: the fixed code's layout is the test ROMs' in every build)
        if TAG + CHEAT
lab_keys:                       ; (FIX28b, the fixed code's room) a test build's keys 9, 0, 1-3 and 6-8 (TAG:
        ld a,(sh_a)             ; msx/far19.asm x_grade_keys, input.asm's grade_keys until FIX28b, moved
        push af                 ; whole and unchanged), then a cheat build's F5 and F4 (CHEAT, tools/mkrom.py
        if TAG                  ; --cheat: msx/far3.asm x_cheat_keys); the bank at A000h kept
        ld a,FAR19_BANK
        call mapa
        call gk_far19
        endif
        if CHEAT                ; (MAG4) with TAG, FAR19's x_gk_cheat calls them after the test build's keys (the
        if TAG == 0             ; fixed code's room for map 4's magnets: MAG 2's cheat build was 5 bytes over); (M1G) an
        ld a,FAR19_BANK         ; untagged cheat build's in FAR19 too (msx/far19.asm j_gk_far19's slot: x_cheat_keys),
        call mapa               ; FAR3 had no room for them
        call gk_far19
        endif
        endif
        pop af
        jp mapa
        if $-lab_keys-TGB_LK
        error "msx/input.asm: lab_keys is not TGB_LK bytes (a release's room for it)"
        endif
        else
        ds TGB_LK               ; (m2rel) a release: lab_keys's room (never run: nothing calls it)
        endif

read_input:
        if TAG + CHEAT
        call lab_keys
        if $-read_input-TGB_RI
        error "msx/input.asm: read_input's call of lab_keys is not TGB_RI bytes"
        endif
        else
        ds TGB_RI               ; (m2rel) a release: the call's room, NOPs
        endif
        ld a,15                 ; joystick 1 straight from the PSG (the VBL's music writes the PSG: the
        di                      ; BIOS's GTSTCK and GTTRIG select a register with interrupts on); the
        out (0A0h),a            ; interrupts off for each register's select and access only (the music
        in a,(0A2h)             ; selects others, never 14 or 15, in between; F4b-1: the split's display
        and 0BFh                ; off waited 99 T-states for both)
        out (0A1h),a            ; (port 1)
        ei
        ld a,14
        di
        out (0A0h),a
        in a,(0A2h)             ; its pins, 0 pressed: bits 0-3 up, down, left, right; 4 A; 5 B
        ei
        cpl
        ld b,a
        and 00Fh                ; (up 1, down 2, left 4, right 8)
        ld c,a
        ld a,8                  ; (cf2i) the cursor keys and SPACE from row 8 (kb_row), not the BIOS's
        call kb_row             ; GTSTCK and GTTRIG: their matrix read held the interrupts off up to 93
        bit 0,a                 ; T-states (C-BIOS), the split's interrupt 89 T late (cf2h's gate)
        jr nz,ri_sp
        set 4,b                 ; (SPACE: an attack, as the joystick's A)
ri_sp:
        inc c
        dec c
        jr nz,ri1               ; (the joystick's directions first, as before)
        cpl
        rrca
        rrca
        rrca
        rrca
        and 00Fh                ; bits 0-3 left, up, down, right (1 pressed)
        ld e,a
        ld d,0
        ld hl,kb_dir
        add hl,de
        ld c,(hl)
ri1:
        bit 4,b
        jr z,ri2
        set 4,c
ri2:
        bit 5,b
        jr nz,ri_jmp
        ld a,4
        call kb_row
        bit 2,a                 ; M
        jr nz,ri3
ri_jmp:
        set 5,c
ri3:
        ld a,c
        ld (joy),a
        ld hl,joy_old
        ld b,(hl)               ; B = last tick's
        ld (hl),c
        ld a,b
        cpl
        and c
        ld (joy_new),a
        ld hl,fire_held         ; attack held over 48 ticks counts as a new press
        ld a,b
        and c
        and 010h
        jr z,ri_rel
        inc (hl)
        ld a,(hl)
        cp 48
        ret c
        ld (hl),0
        ld hl,joy_new
        set 4,(hl)
        ret
ri_rel:
        ld (hl),0
        ret
kb_dir:                         ; row 8's cursor keys (bits 0-3 left, up, down, right) -> up 1, down 2,
        db 0, 4, 1, 1+4, 2, 2+4, 0, 4       ; left 4, right 8: GTSTCK's keyboard table (C-BIOS 0.31's
        db 8, 0, 1+8, 1, 2+8, 2, 8, 0       ; at 1820h; opposite keys cancel) through its 0-8 to the bits

