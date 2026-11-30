; msx/opl4/probe.asm: the OPL4 study's probe (docs/OPL4_STUDY.md, step S0). A 32 KiB ROM for the turbo R
; (openMSX's FS-A1GT) that looks for an OPL3-compatible FM at C4h-C7h (the MoonSound's) and the OPL4's
; wave part at 7Eh-7Fh, then:
; - plays the first seconds of the arcade's tune $33 on the FM from MAME's capture (tools/opl4/opl4cap.py
;   probe): once timed as in the arcade (each write at its own time), once on a 60 Hz grid (each IRQ's
;   writes at the next MSX frame), with the F-numbers made for the chip found (an OPL4's FM runs at
;   33.8688 MHz / 684, an OPL3 at 14.31818 MHz / 288);
; - on an OPL4, loads one OKI phrase (16-bit PCM, decoded from the arcade's ADPCM) into the wave part's
;   RAM after tone 384's header and plays it; without the wave part, the same bytes are sent to 7Fh
;   anyway, to time the R800's OTIR.
; The times come from the turbo R's system timer (E6h/E7h, 3579545 / 14 Hz), polled with interrupts off.
; The results are left at RES (C000h) for the study. Built by `make opl4probe` (z80asm).

ENASLT: equ 0024h
RSLREG: equ 0138h
CHGCPU: equ 0180h
GETCPU: equ 0183h
EXPTBL: equ 0FCC1h

FM_A:   equ 0C4h                ; bank 0's register select; read: the status (bit 0 BUSY, bit 1 LD)
FM_D:   equ 0C5h
FM_A2:  equ 0C6h                ; bank 1's register select
FM_D2:  equ 0C7h
WV_A:   equ 07Eh                ; the wave part's register select
WV_D:   equ 07Fh
E6_LO:  equ 0E6h                ; the system timer; a write resets it to 0
E6_HI:  equ 0E7h

RES:    equ 0C000h              ; the results:
R_MAGIC: equ RES+0              ;   "O4" once the probe has run
R_PHASE: equ RES+2              ;   1 the FM as timed in the arcade, 2 a gap, 3 the FM on the 60 Hz grid,
                                ;   4 the sample's load, 5 the sample, 0FFh done
R_ID:   equ RES+3               ;   0 nothing at C4h, 1 an FM without the wave part, 2 an OPL4
R_REG2: equ RES+4               ;   the wave part's register 2 as read (bits 7-5 the ID: 001 on an OPL4)
R_CPU:  equ RES+5               ;   GETCPU (0 Z80, 1 R800 ROM mode, 2 R800 DRAM mode)
R_LATE: equ RES+6               ;   word: the replay's worst lateness (E6h counts)
R_LOAD: equ RES+8               ;   word: E6h counts for the sample's OTIR to 7Fh
R_LOADN: equ RES+10             ;   word: its bytes
R_STAT: equ RES+12              ;   the status after the header's load
DUE:    equ RES+16              ;   word: the next entry's due time

        include "probe.inc"     ; tools/opl4/opl4cap.py probe: OKI_BLK, OKI_R38, OKI_R20

        org 4000h
        db "AB"
        dw init
        dw 0, 0, 0, 0, 0, 0

init:   ld hl,RES               ; the results cleared
        ld de,RES+1
        ld bc,31
        ld (hl),0
        ldir
        call RSLREG             ; page 2 = this ROM's slot (page 1's)
        rrca
        rrca
        and 3
        ld c,a
        ld b,0
        ld hl,EXPTBL
        add hl,bc
        ld a,(hl)
        and 80h
        or c
        ld c,a
        inc hl
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        and 0Ch
        or c
        ld h,80h
        call ENASLT
        ld a,81h                ; the R800 (ROM mode), as the edition runs
        call CHGCPU
        call GETCPU
        ld (R_CPU),a
        di
        ld hl,'O' + 256 * '4'
        ld (R_MAGIC),hl
        in a,(FM_A)
        cp 0FFh
        jp z,done               ; nothing answers at C4h
        ld a,1
        ld (R_ID),a
        ld a,05h                ; bank 1's register 5: NEW (the OPL3's mode) and NEW2 (the wave part)
        out (FM_A2),a
        call busy
        ld a,03h
        out (FM_D2),a
        call busy
        ld a,02h                ; the wave part's register 2: its ID in bits 7-5
        out (WV_A),a
        call busy
        in a,(WV_D)
        ld (R_REG2),a
        and 0E0h
        cp 20h
        jr nz,fm
        ld a,2
        ld (R_ID),a
fm:     ld hl,fm_opl4_x
        ld de,fm_opl4_v
        ld a,(R_ID)
        cp 2
        jr z,fm1
        ld hl,fm_opl3_x
        ld de,fm_opl3_v
fm1:    push de
        ld a,1
        ld (R_PHASE),a
        call play
        call keyoff
        ld a,2
        ld (R_PHASE),a
        ld b,4                  ; 1 s of silence
gap:    push bc
        ld hl,63920
        call pause
        pop bc
        djnz gap
        pop hl
        ld a,3
        ld (R_PHASE),a
        call play
        call keyoff
        ld a,4
        ld (R_PHASE),a
        call wave
done:   ld a,0FFh
        ld (R_PHASE),a
        di
stay:   jr stay

; the BUSY flag (status bit 0) polled; A lost
busy:   in a,(FM_A)
        rra
        jr c,busy
        ret

; A = an FM register (bank 0), E = its value; A lost
fmw:    out (FM_A),a
        call busy
        ld a,e
        out (FM_D),a
        jr busy

; A = a wave register, E = its value; A lost
wvw:    out (WV_A),a
        call busy
        ld a,e
        out (WV_D),a
        jr busy

; HL = the system timer, read consistently
now:    in a,(E6_HI)
        ld h,a
        in a,(E6_LO)
        ld l,a
        in a,(E6_HI)
        cp h
        jr nz,now
        ret

; wait HL timer counts (under 65000) from now
pause:  ex de,hl
        out (E6_LO),a
pa1:    call now
        or a
        sbc hl,de
        jr c,pa1
        ret

; HL = a stream: entries of a word (the wait since the last entry, E6h counts, under 32768), a byte n
; (FFh ends) and n register-value pairs, played on the timer from 0
play:   out (E6_LO),a
        ld de,0
        ld (DUE),de
pl1:    ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,b
        cp 0FFh
        ret z
        push hl
        ld hl,(DUE)
        add hl,de
        ld (DUE),hl
        ex de,hl                ; DE = the entry's due time
pl2:    call now
        or a
        sbc hl,de               ; now - due, a signed word
        bit 7,h
        jr nz,pl2
        ld de,(R_LATE)
        push hl
        or a
        sbc hl,de
        pop hl
        jr c,pl3
        ld (R_LATE),hl
pl3:    pop hl
        ld a,b
        or a
        jr z,pl1
pl4:    ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        call fmw
        djnz pl4
        jr pl1

; the 9 voices keyed off (B0h-B8h = 0, the arcade's own key off)
keyoff: ld b,9
        ld c,0B0h
ko1:    ld a,c
        ld e,0
        call fmw
        inc c
        djnz ko1
        ret

; the OKI phrase: on an OPL4 into its RAM (200000h: tone 384's header, then the samples) and played;
; without one, the same OTIR to 7Fh, timed
wave:   ld a,(R_ID)
        cp 2
        jp nz,wv_otir
        ld a,02h                ; the headers of tones 384-511 at 4 x 512 KiB (200000h), memory access on
        ld e,11h
        call wvw
        ld a,03h                ; the memory address, 200000h
        ld e,20h
        call wvw
        ld a,04h
        ld e,00h
        call wvw
        ld a,05h
        ld e,00h
        call wvw
        ld a,06h                ; the memory data register, autoincremented
        out (WV_A),a
        call busy
        ld hl,header
        ld b,12
hd1:    ld a,(hl)
        out (WV_D),a
        inc hl
        call busy
        djnz hd1
        call otir
        ld a,02h                ; memory access off: the chip reads its RAM
        ld e,10h
        call wvw
        ld a,50h                ; slot 0: TL 0, level direct
        ld e,01h
        call wvw
        ld a,38h                ; OCT and FN's top 3 bits
        ld e,OKI_R38
        call wvw
        ld a,20h                ; FN's low 7 bits and the tone's bit 8
        ld e,OKI_R20
        call wvw
        ld a,08h                ; the tone's low 8 bits (384 = 180h): the header's load
        ld e,80h
        call wvw
wl1:    in a,(FM_A)             ; LD (bit 1) until the header is in
        ld (R_STAT),a
        and 2
        jr nz,wl1
        ld a,68h                ; key on, pan centre
        ld e,80h
        call wvw
        ld a,5
        ld (R_PHASE),a
        ld hl,63920
        call pause
        ld hl,63920
        call pause
        ld a,68h                ; key off
        ld e,00h
        call wvw
        ret
wv_otir: call otir
        ret

; the phrase's bytes to 7Fh in 256-byte OTIRs, timed
otir:   ld hl,oki
        ld c,WV_D
        ld d,OKI_BLK
        out (E6_LO),a
ot1:    ld b,0
        otir
        dec d
        jr nz,ot1
        call now
        ld (R_LOAD),hl
        ld hl,OKI_BLK * 256
        ld (R_LOADN),hl
        ret

header: incbin "hdr.bin"
fm_opl4_x: incbin "fm_opl4_x.bin"
fm_opl4_v: incbin "fm_opl4_v.bin"
fm_opl3_x: incbin "fm_opl3_x.bin"
fm_opl3_v: incbin "fm_opl3_v.bin"
oki:    incbin "oki.bin"
rom_end:
