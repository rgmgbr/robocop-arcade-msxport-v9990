; msx/turbor.asm (included by msx/game.asm): the MSX turbo R, the game on its R800.

; --- the MSX turbo R (docs/PORT_PLAN.md, "The turbo R's R800"; robocop2's docs/TURBO_R.md: H1-H20
; there are the hardware facts used here)
cpu_detect:                     ; at the start (the BIOS in page 0, its work area intact): on a turbo R
        xor a                   ; (002Dh = 3, CHGCPU at 0180h) this code goes into the internal RAM
        ld (cpu_r8),a           ; (code_to_ram), then the game runs on the R800 if a measure confirms
        ld (TB_KIND),a          ; (TRB1: the Z80's turbo not looked for yet, msx/cold_far.asm x_vdp_tb)
        ld a,(MSXVER)           ; it (some Z80 turbo kits answer CHGCPU too); the Z80 otherwise
        cp 3
        ret c
        ld a,(CHGCPU)
        cp 0C3h
        ret nz
        call code_to_ram
        ld a,081h               ; the R800, ROM mode (the BIOS from its ROM), the turbo LED on: the Z80
        call CHGCPU             ; parks inside CHGCPU, the R800 comes back here (I kept, not IM 2:
        di                      ; isr_install sets it on the CPU that runs the game)
        out (0E6h),a            ; the turbo R's timer from 0 (a count 3.911 us)
        ld b,0
cd1:
        djnz cd1                ; 256 turns: ~30 counts on an R800 from RAM, ~240 on a 3.58 MHz Z80,
        in a,(0E6h)             ; ~120 at 7.16 MHz
        cp 64
        jr nc,cd_z80
        ld a,1
        ld (cpu_r8),a
        ret
cd_z80:
        ld a,080h               ; no R800: the Z80 again, the LED off
        call CHGCPU
        di
        ret

        if V9K
v9_cold:                        ; (TM1) 1 from the ROM: code_to_ram copies it into the RAM at every power-on and reset,
        db 1                    ; and msx/v9k/v9boot.asm v9b_boot clears it in that copy once the V9990 is set up, so a
        if v9_cold >= 05000h    ; restart of the game keeps the set-up without reading a V9990 register back
        error "msx/turbor.asm: v9_cold past 4FFFh (a write there on ROM would reach the mapper's registers)"
        endif
        endif

code_to_ram:                   ; banks 0-1 (this code, 4000h-7FFFh) copied into the RAM's segment 4 and
        di                      ; shown in page 1 from now on: the R800 fetches the cartridge at ~4-5
        in a,(0A8h)             ; cycles a byte, its RAM at ~1 (H2, H4). The RAM is page 3's slot (3-0
        push af                 ; on a turbo R, expanded); the copy goes through page 2, whose
        ld b,a                  ; cartridge comes back. Nothing writes 4000h-7FFFh afterwards (the
        ld a,(0FFFFh)           ; Konami mapper's 5000h and 7000h never are: banks 0-1 stay)
        cpl
        push af                 ; (the RAM slot's secondary register as it was)
        ld c,a
        ld a,4
        out (0FEh),a            ; the RAM's page 2 on segment 4
        ld a,b
        and 0C0h
        rrca
        rrca
        ld e,a
        ld a,b
        and 0CFh
        or e
        out (0A8h),a            ; page 2: the RAM's slot
        ld a,c
        and 0C0h
        rrca
        rrca
        ld e,a
        ld a,c
        and 0CFh
        or e
        ld (0FFFFh),a           ;   its subslot
        ld hl,04000h
        ld de,08000h
        ld bc,04000h
        ldir
        pop af
        ld c,a                  ; C = the secondary register as it was
        pop af
        ld b,a                  ; B = A8h as it was
        ld a,1
        out (0FEh),a            ; (the RAM's page 2 on its own segment again)
        ld a,c
        ld (0FFFFh),a
        ld a,b
        out (0A8h),a            ; page 2: the cartridge again
        ld a,4
        out (0FDh),a            ; the RAM's page 1 on segment 4
        ld a,c
        and 0C0h
        rrca
        rrca
        rrca
        rrca
        ld e,a
        ld a,c
        and 0F3h
        or e
        ld (0FFFFh),a           ; (the RAM slot's page 1: its subslot)
        ld (SLTTBL+3),a
        ld a,b
        and 0C0h
        rrca
        rrca
        rrca
        rrca
        ld e,a
        ld a,b
        and 0F3h
        or e
        out (0A8h),a            ; page 1: the RAM copy from here on (the same bytes at the same place)
        ret

