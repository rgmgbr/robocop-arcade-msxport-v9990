; msx/v9k/v9test.asm: the V9990 bench's test ROM (K0, 2026-11-30; docs/V9990_PLAN.md). `make v9k` builds it
; (tools/v9k/mkv9test.py appends its data, build/v9k/v9data.inc, from tools/v9k/v9scene.py).
;
; On an MSX turbo R with a V9990 at I/O 60h-6Fh (openMSX: Panasonic_FS-A1GT or FS-A1ST with the gfx9000
; extension: tools/gate/README.md, "The V9990 edition's machines"), on the R800:
; - scene 1: P1 set up from power-on (a software reset, every register written); both layers filled and scrolled,
;   B by another amount than A (the parallax); 17 sprites on one line (the 17th must not show); all four palette
;   banks; a cell and its mirrored copy, built here by the R800; a sprite behind layer A; sprites that wrap;
; - scene 2: other scrolls, banks and backdrop, the layers' priority switch (R#27), the 17 sprites across it;
;   then the timings, with the turbo R's timer (E6h/E7h, 3.911 us a count), code and data in the internal RAM:
;   OTIR and unrolled OUTI to P#0 (16 KB each), 16 palette uploads (192 bytes each), sixteen 16x16 LMMM copies and
;   one 256x64 LMMM copy by the command engine; scene 2 again after them;
; - scene 3: B1 at 4 bits a pixel (the title's depth) from bank 2 of R#13;
; - the results on the turbo R's own screen (its V9958 in SCREEN 0), for anyone with real hardware, and in RAM.
; Every picture: frame waits for the V9990's vertical blank and passes v9_pic with v9_frame (the frames counted)
; and v9_scene; tools/gate/v9k.tcl dumps the V9990 there; tests/test_v9990screen.py checks the dumps.
;
; The routines v9_reset, v9_regs, v9_wadr, v9_put, v9_runs, v9_palette, v9_sat and mirror16 are the seed of K3's
; driver. They keep the manual's rules (docs/V9990_PLAN.md, the ledger): the full VRAM address every time (R#0,
; R#1, R#2 in that order), R#14 before the palette's bytes (R, G, B an entry), a command's registers only while CE
; is 0, the palette and the sprite table written in the vertical blank.

CHGCPU:  equ 0180h
GETCPU:  equ 0183h
RSLREG:  equ 0138h
ENASLT:  equ 0024h
INITXT:  equ 006Ch
CHPUT:   equ 00A2h
MSXVER:  equ 002Dh
EXPTBL:  equ 0FCC1h

V9_VRAM: equ 60h                ; P#0 VRAM data
V9_PAL:  equ 61h                ; P#1 palette data
V9_REG:  equ 63h                ; P#3 register data
V9_SEL:  equ 64h                ; P#4 register select (bit 7 WII, bit 6 RII: 0 = the number goes up)
V9_STAT: equ 65h                ; P#5 status: TR VR HR BD 0 MCS EO CE
V9_SYS:  equ 67h                ; P#7 system control: SRS (bit 1), MCS (bit 0)
TIMER:   equ 0E6h               ; the turbo R's timer (E6h low, E7h high; a write sets it to 0)

RAM_T:    equ 0C000h            ; the timed loops (tblk), copied: the R800 fetches its RAM with no cartridge waits
TBUF:     equ 0C800h            ; 256 bytes: OTIR's and OUTI's source (whatever the RAM holds)
PALBUF:   equ 0C900h            ; the palette (192 bytes): the timed uploads' source
MIRBUF:   equ 0CA00h            ; the mirrored cell (128 bytes)
v9_frame: equ 0CB00h            ; the frames counted by frame (2 bytes)
v9_scene: equ 0CB02h            ; the scene shown (1-3)
v9_done:  equ 0CB03h            ; FFh once the results are in
v9_cpu:   equ 0CB04h            ; GETCPU: 0 Z80, 1 R800 (ROM), 2 R800 (DRAM); FFh no turbo R
rp:       equ 0CB06h            ; results' pointer
v9_res:   equ 0CB10h            ; the timer's counts, 2 bytes each: OTIR, OUTI, palette, LMMM cells, LMMM block

        org 4000h
        db "AB"
        dw init
        dw 0, 0, 0
        ds 6, 0

init:
        di
        ld sp,0F000h
        call p2_slot
        call cpu_r800
        xor a
        ld (v9_done),a
        ld (v9_scene),a
        ld h,a
        ld l,a
        ld (v9_frame),hl
        ld hl,tblk              ; the timed loops into the RAM
        ld de,RAM_T
        ld bc,tblk_end-tblk
        ldir
        ld hl,pal_tab
        ld de,PALBUF
        ld bc,192
        ldir
        call INITXT
        di
        ld hl,s_title
        call pstr
        call v9_probe
        jr z,v9_ok
        ld hl,s_nov9
        call pstr
        di
stop:   jr stop

v9_ok:  ld a,1                  ; scene 1: P1 from the power-on state, display off while uploading
        ld (v9_scene),a
        call v9_reset
        ld hl,rg_p1_off
        call v9_regs
        ld hl,pal_tab
        call v9_palette
        ld hl,ul_p1
        call v9_list
        ld hl,spr_s0            ; cell 1 = cell 0 mirrored, by the R800
        ld de,MIRBUF
        call mirror16
        ld hl,MIRBUF
        ld a,S1_A
        ld de,S1_DE
        ld bc,16*256+8
        call v9_runs
        ld hl,sat_1
        call v9_sat
        call frame              ; frame 1
        ld hl,rg_s1             ; the display on, in the blank
        call v9_regs
        ld b,SC1_N
        call frames
        ld a,2                  ; scene 2: registers and the sprite table, in the blank
        ld (v9_scene),a
        ld hl,rg_s2
        call v9_regs
        ld hl,sat_2
        call v9_sat
        ld b,SC2_N
        call frames
        call timings
        ld b,SC2B_N
        call frames
        ld a,3                  ; scene 3: B1, display off while drawing
        ld (v9_scene),a
        ld hl,rg_b1_off
        call v9_regs
        call b1_draw
        call frame
        ld hl,rg_s3
        call v9_regs
        ld b,SC3_N
        call frames
        call results
        di
        ld a,0FFh
        ld (v9_done),a
fin:    call frame
        jr fin

; --- the machine
p2_slot:                        ; page 2 to this ROM's slot (the BIOS shows only page 1 while it calls INIT)
        call RSLREG
        rrca
        rrca
        and 3                   ; page 1's primary slot
        ld c,a
        ld b,0
        ld hl,EXPTBL
        add hl,bc
        ld a,(hl)
        and 80h                 ; expanded?
        or c
        ld c,a
        ld de,4
        add hl,de               ; SLTTBL: that slot's secondary register
        ld a,(hl)
        and 0Ch                 ; page 1's secondary slot
        or c
        ld h,80h
        jp ENASLT

cpu_r800:                       ; the R800 (ROM mode, LED on) on a turbo R, as msx/turbor.asm; v9_cpu = GETCPU
        ld a,0FFh
        ld (v9_cpu),a
        ld a,(MSXVER)
        cp 3
        ret c
        ld a,(CHGCPU)
        cp 0C3h
        ret nz
        ld a,81h
        call CHGCPU
        di
        call GETCPU
        ld (v9_cpu),a
        di
        ret

; --- the V9990 (the driver's seed)
v9_probe:                       ; Z when a V9990 answers: R#27 (read/write) written, read back
        ld a,27
        out (V9_SEL),a
        ld a,05h
        out (V9_REG),a
        ld a,27
        out (V9_SEL),a
        in a,(V9_REG)
        and 0Fh
        cp 05h
        ret

v9_reset:                       ; P#7 SRS: every other port to its power-on state, then released; XTAL1 (MCS 0)
        ld a,2
        out (V9_SYS),a
        xor a
        out (V9_SYS),a
        ret

v9_regs:                        ; HL = a run: the first register, the count, the bytes (P#3's number goes up)
        ld a,(hl)
        inc hl
        out (V9_SEL),a
        ld b,(hl)
        inc hl
        ld c,V9_REG
        otir
        ret

v9_wadr:                        ; the VRAM write address A:DE (A = bits 18-16): R#0, R#1, R#2, all three
        push af
        xor a
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        pop af
        out (V9_REG),a
        ret

v9_put:                         ; HL = the source, BC = the count (1-65535), A:DE = the VRAM address
        call v9_wadr
        ld a,b                  ; A = the 256-byte blocks
        ld b,c                  ; B = the bytes over them
        ld c,V9_VRAM
        inc b
        dec b
        jr z,vp1
        otir
vp1:    or a
        ret z
        otir                    ; B = 0: 256 bytes
        dec a
        jr vp1

v9_runs:                        ; HL = the source, A:DE = the address, B runs of C bytes, 128 bytes apart (P1's
vr1:    push bc                 ; 256-dot rows: a pattern is 8 runs of 4, a sprite cell 16 runs of 8)
        push af
        call v9_wadr
        ld b,c
        ld c,V9_VRAM
        otir
        pop af
        ex de,hl
        ld bc,128
        add hl,bc
        ex de,hl
        adc a,0
        pop bc
        djnz vr1
        ret

v9_list:                        ; HL = an upload list (mkv9test.py), 8 bytes a record: kind (1 a block, 2 runs,
        push hl                 ; 0 the end), the source, A18-16, A15-0, then the count (1) or the length and
        pop ix                  ; the runs (2)
vl1:    ld a,(ix+0)
        or a
        ret z
        ld l,(ix+1)
        ld h,(ix+2)
        ld e,(ix+4)
        ld d,(ix+5)
        ld c,(ix+6)
        ld b,(ix+7)
        cp 1
        ld a,(ix+3)
        push ix
        jr nz,vl2
        call v9_put
        jr vl3
vl2:    call v9_runs
vl3:    pop ix
        ld bc,8
        add ix,bc
        jr vl1

v9_palette:                     ; HL = 192 bytes: R, G, B for entries 0-63 (R#14 = 0 first: entry 0, red)
        ld a,14
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld bc,192*256+V9_PAL
        otir
        ret

v9_sat:                         ; HL = a sprite table, 125 entries of 4 bytes, to 3FE00h
        ld a,3
        ld de,0FE00h
        ld bc,500
        jp v9_put

mirror16:                       ; HL = a 16x16 cell (16 lines of 8 bytes) -> DE: left and right swapped
        ld c,16
mi1:    ld a,l
        add a,7
        ld l,a
        ld a,h
        adc a,0
        ld h,a                  ; the line's last byte
        ld b,8
mi2:    ld a,(hl)
        rrca
        rrca
        rrca
        rrca                    ; its two pixels swapped
        ld (de),a
        inc de
        dec hl
        djnz mi2
        ld a,l                  ; the first byte - 1, + 9: the next line
        add a,9
        ld l,a
        ld a,h
        adc a,0
        ld h,a
        dec c
        jr nz,mi1
        ret

frame:                          ; waits for the V9990's next vertical blank (P#5 VR rising) and counts it
fw1:    in a,(V9_STAT)
        and 40h
        jr nz,fw1
fw2:    in a,(V9_STAT)
        and 40h
        jr z,fw2
        ld hl,(v9_frame)
        inc hl
        ld (v9_frame),hl
v9_pic:                         ; a picture shown: VRAM, registers and palette as the frame showed them
        ret

frames:                         ; B frames
        push bc
        call frame
        pop bc
        djnz frames
        ret

b1_draw:                        ; B1: 212 lines of 128 bytes from linear 0 (the CPU's view): line y = row b1_map[y]
        xor a
        ld d,a
        ld e,a
        call v9_wadr
        ld hl,b1_map
        ld e,212
bd1:    push hl
        ld l,(hl)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; x 128
        ld bc,b1_rows
        add hl,bc
        ld bc,128*256+V9_VRAM
        otir
        pop hl
        inc hl
        dec e
        jr nz,bd1
        ret

; --- the timings (scene 2 on show: P1, display and sprites on); each starts at the blank's start
timings:
        di
        call frame
        ld a,1                  ; OTIR: 16 KB to 10000h (layer A's patterns 2048-2559: not shown)
        ld de,0
        call v9_wadr
        call RAM_T+t_otir-tblk
        ld (v9_res+0),hl
        call frame
        ld a,1                  ; OUTI: 16 KB to 14000h
        ld de,4000h
        call v9_wadr
        call RAM_T+t_outi-tblk
        ld (v9_res+2),hl
        call frame
        call RAM_T+t_pal-tblk   ; the palette 16 times (the same colours)
        ld (v9_res+4),hl
        call frame
        ld hl,RAM_T+cmd_cell-tblk
        call RAM_T+t_lmmm16-tblk
        ld (v9_res+6),hl
        call frame
        ld hl,RAM_T+cmd_blk-tblk
        call RAM_T+t_lmmm1-tblk
        ld (v9_res+8),hl
        ret

tblk:                           ; copied to RAM_T: position-independent (relative jumps only)
t_otir:                         ; 64 x OTIR of 256 bytes to P#0: HL = the counts
        out (TIMER),a
        ld e,64
to1:    ld hl,TBUF
        ld bc,V9_VRAM           ; B = 0: 256 bytes
        otir
        dec e
        jr nz,to1
        jr t_read
t_outi:                         ; 64 x 16 x 16 unrolled OUTIs to P#0
        out (TIMER),a
        ld e,64
        ld c,V9_VRAM
tu1:    ld hl,TBUF
        ld d,16
tu2:    outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        dec d
        jr nz,tu2
        dec e
        jr nz,tu1
        jr t_read
t_pal:                          ; 16 x (R#14 = 0, then 192 bytes to P#1)
        out (TIMER),a
        ld e,16
tp1:    ld a,14
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld hl,PALBUF
        ld bc,192*256+V9_PAL
        otir
        dec e
        jr nz,tp1
        jr t_read
t_lmmm16:                       ; HL = R#32-R#52 (21 bytes; R#52 starts it): 16 runs, each after CE = 0
        out (TIMER),a
        ld e,16
tc1:    push hl
        ld a,32
        out (V9_SEL),a
        ld bc,21*256+V9_REG
        otir
        pop hl
tc2:    in a,(V9_STAT)
        rrca                    ; CE: the command still running
        jr c,tc2
        dec e
        jr nz,tc1
        jr t_read
t_lmmm1:                        ; HL = R#32-R#52: one run
        out (TIMER),a
        ld a,32
        out (V9_SEL),a
        ld bc,21*256+V9_REG
        otir
tc3:    in a,(V9_STAT)
        rrca
        jr c,tc3
t_read:                         ; HL = the timer: high, low, and high again
        in a,(TIMER+1)
        ld h,a
        in a,(TIMER)
        ld l,a
        in a,(TIMER+1)
        cp h
        ret z
        ld h,a
        in a,(TIMER)
        ld l,a
        ret
; LMMM in P1 (layer A, SX9 = DX9 = 0; a line is 128 bytes): SX, SY, DX, DY, NX, NY, ARG, LOP (0Ch: WC = SC), the
; write mask FFFFh, FC, BC, OP (40h LMMM). Lines 768-831 (18000h) to 896-959 (1C000h): not shown.
cmd_cell:
        dw 0, 768, 0, 896, 16, 16
        db 0, 0Ch
        dw 0FFFFh, 0, 0
        db 40h
cmd_blk:
        dw 0, 768, 0, 896, 256, 64
        db 0, 0Ch
        dw 0FFFFh, 0, 0
        db 40h
tblk_end:

; --- the results on the V9958's screen (BIOS text)
results:
        ld hl,s_cpu
        call pstr
        ld a,(v9_cpu)
        add a,'0'
        call CHPUT
        ld hl,s_hdr
        call pstr
        ld hl,v9_res
        ld (rp),hl
        ld hl,s_otir
        call presult
        ld hl,s_outi
        call presult
        ld hl,s_pal
        call presult
        ld hl,s_cell
        call presult
        ld hl,s_blk
        call presult
        ld hl,s_end
        jp pstr

presult:                        ; HL = a label; (rp) = the count's address, moved on
        call pstr
        ld hl,(rp)
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (rp),hl
        ex de,hl
        call pdec
        ld hl,s_crlf
        jp pstr

pstr:   ld a,(hl)
        inc hl
        or a
        ret z
        push hl
        call CHPUT
        pop hl
        jr pstr

pdec:                           ; HL in 5 digits
        ld de,10000
        call pd1
        ld de,1000
        call pd1
        ld de,100
        call pd1
        ld de,10
        call pd1
        ld a,l
        add a,'0'
        jp CHPUT
pd1:    ld a,'0'-1
pd2:    inc a
        and a
        sbc hl,de
        jr nc,pd2
        add hl,de
        push hl
        call CHPUT
        pop hl
        ret

s_title: db "ROBOCOP V9990 BENCH (K0)",13,10,"TURBO R + V9990 AT 60H",13,10,0
s_nov9:  db "NO V9990 AT 60H-6FH: STOPPED",13,10,0
s_cpu:   db "CPU (GETCPU; 1, 2 = R800): ",0
s_hdr:   db 13,10,"TIMER COUNTS (3.911 US EACH):",13,10,0
s_otir:  db "OTIR P#0 16384 B   ",0
s_outi:  db "OUTI P#0 16384 B   ",0
s_pal:   db "PALETTE 16 X 192 B ",0
s_cell:  db "LMMM 16X16 X 16    ",0
s_blk:   db "LMMM 256X64        ",0
s_end:   db "DONE",13,10,0
s_crlf:  db 13,10,0
