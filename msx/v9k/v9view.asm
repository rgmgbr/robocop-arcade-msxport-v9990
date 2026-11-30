; msx/v9k/v9view.asm: map 1 on the V9990 (K3a, 2026-11-30; docs/V9990_PLAN.md). `make v9view` builds it:
; tools/v9k/mkv9view.py appends K0's routines (msx/v9k/v9test.asm, p2_slot to frames) and the tables, and lays the
; stores and the stream in the ROM's banks.
;
; On an MSX turbo R with a V9990 at I/O 60h-6Fh (openMSX: Panasonic_FS-A1GT with the gfx9000 extension), on the R800:
; P1 with map 1's front as layer A (bank 1) and its back as layer B (bank 0), the sprites in banks 2 and 3. Then the
; stream: one record a frame, replaying MAME's run of map 1 (the arcade's own scroll registers: the parallax at a
; quarter; each tick's whole sprite list), each record:
;   1, R#19, R#20 (layer A's x), R#23, R#24 (layer B's x),
;   n (0FFh: the sprite table as it was) and 4n bytes to the table at 3FE00h,
;   n columns: the ring column (bit 7: layer B), bank and address (8000h-9FFFh) of its NROWS name entries,
;   n uploads: the window's slot, bank and address of a 16x16 cell (128 bytes),
; or 2 (the stream goes on at the next bank's start) or 0 (its end). The scroll and the table are written first,
; in the vertical blank; the columns are off the screen and the uploads go to slots the screen does not show.
; Every picture passes v9_pic with v9_frame (the records shown + 1) and v9_scene (1): tools/gate/v9k.tcl dumps the
; V9990 there (game_v9view.frames). The rules of K0's ledger hold: the full VRAM address every time, R#14 before the
; palette, the palette and the sprite table in the vertical blank.

CHGCPU:  equ 0180h
GETCPU:  equ 0183h
RSLREG:  equ 0138h
ENASLT:  equ 0024h
MSXVER:  equ 002Dh
EXPTBL:  equ 0FCC1h

V9_VRAM: equ 60h                ; P#0 VRAM data
V9_PAL:  equ 61h                ; P#1 palette data
V9_REG:  equ 63h                ; P#3 register data
V9_SEL:  equ 64h                ; P#4 register select
V9_STAT: equ 65h                ; P#5 status
V9_INT:  equ 66h                ; P#6 interrupt flags (bit 1 HI: the line interrupt; 1 written clears it)
V9_SYS:  equ 67h                ; P#7 system control
H_KEYI:  equ 0FD9Ah             ; the BIOS's hook on every interrupt (0038h calls it, registers saved)
RG1SAV:  equ 0F3E0h             ; the V9958's R#1 as the BIOS keeps it
int_entry: equ 0038h            ; the CPU's interrupt entry (IM 1): the gate's probe of the line interrupts (K3b)

BANK_8:  equ 9000h              ; Konami SCC: the bank at 8000h-9FFFh (the stores; never 3Fh: the SCC)
BANK_A:  equ 0B000h             ; the bank at A000h-BFFFh (the stream)
WIN_A:   equ 3                  ; the sprite window 30000h (R#25 = 0Ch): A18-16
WIN_HI:  equ 0                  ; and its address's bits 15-8

v9_frame: equ 0CB00h            ; the frames counted by frame (2 bytes)
v9_scene: equ 0CB02h            ; 1 while the stream plays
v9_done:  equ 0CB03h            ; FFh at the stream's end
v9_cpu:   equ 0CB04h            ; GETCPU
v9_res:   equ 0CB10h            ; (10 bytes the gate reads: zeros here)
s_ptr:    equ 0CB20h            ; the stream's next record (A000h-BFFFh)
s_bank:   equ 0CB22h            ; the stream's bank
hud_st:   equ 0CB05h            ; K3b: the line interrupts taken this frame (0, 1, 2)
hud_sn:   equ 0CB06h            ; the swap being written (0 the blank's, 1 mid, 2 low): the gate reads it

        org 4000h
        db "AB"
        dw init
        dw 0,0,0,0,0,0

init:
        di
        ld sp,0F000h
        ld a,(RG1SAV)           ; K3b: the V9958's interrupt off (only the V9990's line interrupt is taken)
        and 0DFh
        ld (RG1SAV),a
        out (99h),a
        ld a,81h
        out (99h),a
        ld a,0C3h               ; H.KEYI: JP hud_int
        ld (H_KEYI),a
        ld hl,hud_int
        ld (H_KEYI+1),hl
        call p2_slot
        call cpu_r800
        xor a
        ld (v9_done),a
        ld (v9_scene),a
        ld hl,v9_res
        ld b,16
iz:     ld (hl),a
        inc hl
        djnz iz
        ld h,a
        ld l,a
        ld (v9_frame),hl
        call v9_probe
        jr z,v9_ok
stop:   jr stop                 ; no V9990 at 60h-6Fh

v9_ok:  call v9_reset           ; P1 from the power-on state, the display off while uploading
        ld hl,rg_off
        call v9_regs
        ld hl,pal_tab
        call v9_palette
        ld hl,blobs             ; the layers' patterns
        call blob_list
        ld a,S_BANK0
        ld (s_bank),a
        ld (BANK_A),a
        ld hl,0A000h
        ld (s_ptr),hl
        call record             ; record 0: the first columns, cells and table
        ld hl,rg_on             ; the display on
        call v9_regs
        call hud_on
        xor a
        ld (v9_frame),a
        ld (v9_frame+1),a
        inc a
        ld (v9_scene),a
loop:   call frame              ; v9_frame = r + 1 shows record r
        call hud_blank
        call record
        jr nz,loop
        ld a,0FFh
        ld (v9_done),a
fin:    call frame
        call hud_blank
        jr fin

blob_list:                      ; HL = records: bank (0 = the end), A18-16, DE, the count (1-8192), from 8000h
        ld a,(hl)
        or a
        ret z
        ld (BANK_8),a
        inc hl
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        push hl
        ld hl,8000h
        call v9_put
        pop hl
        jr blob_list

record:                         ; one record of the stream; NZ: a frame's record done, Z: the end
        ld hl,(s_ptr)
rc0:    ld a,(hl)
        inc hl
        cp 1
        jr z,rc1
        or a
        ret z                   ; 0: the end
        ld a,(s_bank)           ; 2: the next bank
        inc a
        ld (s_bank),a
        ld (BANK_A),a
        ld hl,0A000h
        jr rc0
rc1:    di                      ; (a register run: whole, K0's rule 8)
        ld a,19                 ; the scroll: R#19, R#20 (A), then R#23, R#24 (B); the number goes up
        out (V9_SEL),a
        ld a,(hl)
        out (V9_REG),a
        inc hl
        ld a,(hl)
        out (V9_REG),a
        inc hl
        ld a,23
        out (V9_SEL),a
        ld a,(hl)
        out (V9_REG),a
        inc hl
        ld a,(hl)
        out (V9_REG),a
        inc hl
        ei
        ld a,(hl)               ; the sprite table: n entries, or 0FFh
        inc hl
        cp 0FFh
        jr z,rc2
        or a
        jr z,rc2
        ld c,a
        ld b,0
        sla c
        rl b
        sla c
        rl b                    ; BC = 4n
        ld a,3
        ld de,0FE00h
        call v9_put             ; HL past the entries
rc2:    ld a,(hl)               ; the columns
        inc hl
        or a
        jr z,rc4
        ld b,a
rc3:    push bc
        call col_put
        pop bc
        djnz rc3
rc4:    ld a,(hl)               ; the uploads
        inc hl
        or a
        jr z,rc6
        ld b,a
rc5:    push bc
        call cell_put
        pop bc
        djnz rc5
rc6:    ld (s_ptr),hl
        or 1                    ; NZ
        ret

col_put:                        ; HL = the ring column (bit 7: layer B), the bank and address of its NROWS entries
        ld c,(hl)               ; (2 bytes each); writes them into the name table's rows from the window's first,
        inc hl                  ; the full address before each entry (128 bytes apart)
        ld a,(hl)
        inc hl
        ld (BANK_8),a
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl                ; HL = the entries
        ld a,c
        and 3Fh
        add a,a
        ld e,a                  ; 2 x the ring column
        ld d,NT_A_HI            ; 7C000h + the window's first row x 128 (layer A)
        bit 7,c
        jr z,cp1
        ld d,NT_B_HI            ; 7E000h + ... (layer B)
cp1:    ld b,NROWS
cp2:    ld a,7                  ; A18-16 of 7C000h-7FFFFh
        call v9_wadr
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        ld a,e
        add a,128
        ld e,a
        ld a,d
        adc a,0
        ld d,a
        djnz cp2
        pop hl
        ret

cell_put:                       ; HL = the window's slot, the bank and address of a cell (16 lines of 8 bytes):
        ld c,(hl)               ; into the slot, 16 runs of 8 bytes 128 apart (K0's v9_runs)
        inc hl
        ld a,(hl)
        inc hl
        ld (BANK_8),a
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl                ; HL = the cell
        ld a,c
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld e,a                  ; (slot mod 16) x 8
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,a
        add a,a
        add a,a
        add a,WIN_HI
        ld d,a                  ; (slot / 16) x 2048, bits 15-8
        ld a,WIN_A
        ld bc,16*256+8
        call v9_runs
        pop hl
        ret

; --- K3b: the HUD's colours by raster palette swaps (tools/v9k/v9hud.py; docs/V9990_PLAN.md, K3b). In the vertical
; blank the main code writes sw_blank (the bottom band's entries back, the top band's HUD colours) and sets the line
; interrupt at IL_MID; there the handler writes sw_mid (the top band's entries back) and sets IL_LOW; there it writes
; sw_low (the bottom band's HUD colours). The entries are ones no other pixel shows on those lines.
hud_on:                         ; the line interrupt on (R#12 IX = 0, R#9 IEH), interrupts on
        ld a,12
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,9
        out (V9_SEL),a
        ld a,2
        out (V9_REG),a
        ei
        ret

hud_blank:                      ; in the vertical blank, right after frame
        di
        xor a
        ld (hud_st),a
        ld (hud_sn),a
        ld a,2
        out (V9_INT),a          ; a stale HI cleared
        ld a,IL_MID
        call set_il
        ld hl,sw_blank
        call swap
        ei
        ret

hud_int:                        ; H.KEYI: every interrupt (the BIOS saved the registers)
        in a,(V9_INT)
        and 2
        ret z                   ; not the line interrupt
        out (V9_INT),a          ; HI cleared first, then the next line (openMSX schedules it on the IL write)
        ld a,(hud_st)
        inc a
        ld (hud_st),a
        ld (hud_sn),a
        cp 1
        jr nz,hi2
        ld a,IL_LOW
        call set_il
        ld hl,sw_mid
        jr swap
hi2:    cp 2
        ret nz
        ld hl,sw_low
                                ; (falls into swap)
swap:                           ; HL = runs: their count, then R#14 (the first entry x 4), 3n, the bytes
        ld b,(hl)
        inc hl
sw1:    push bc
        ld a,14
        out (V9_SEL),a
        ld a,(hl)
        inc hl
        out (V9_REG),a
        ld b,(hl)
        inc hl
        ld c,V9_PAL
        otir
        pop bc
        djnz sw1
v9_swe: ret

set_il:                         ; A = the line interrupt's line (0-255): R#10, then R#11 = 0 (the number goes up)
        ld b,a
        ld a,10
        out (V9_SEL),a
        ld a,b
        out (V9_REG),a
        xor a
        out (V9_REG),a
        ret
