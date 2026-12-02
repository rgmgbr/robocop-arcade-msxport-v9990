; msx/probe/probe_ram.asm: ROBOCOP V9990 PROBE (PR1, 2026-12-01): the code that runs from RAM at C000h. The 16 KiB
; ROM (msx/probe/probe.asm: its header and loader) copies it there and jumps to it. Built by `make probe`.
;
; For testers with a real MSX turbo R, a V9990 board at I/O 60h-6Fh (a GFX9000 or a re-creation) and maybe an OPL4
; cartridge. It runs every test by itself, with no key, in about 30 seconds, then shows ONE summary screen on the
; turbo R's own output (the V9958's 80 columns) for one photo, a result code on its last line. Every wait has a
; deadline: a timeout is a result. What it measures (build/archive/pr1/BRIEF_pr1.md):
; - the machine: the MSX version (002Dh), the CPU at start (GETCPU), the R800 as the game runs it (CHGCPU 81h,
;   confirmed by the system timer), the probe's slot, the system timer (E6h-E7h, 3.911 us a count);
; - the V9990: found (R#27 written and read back), P#5 and P#6, the registers of each display mode the game uses
;   (msx/v9k: v9r.asm rg_p1, v9front.asm fv_rg, v9boot.asm vo_rgb) written as the game writes them and read back,
;   the VRAM's size (signatures 128 KiB apart);
; - VRAM writes, the key test: the same 16 KiB written each way and read back at the reference pace (the Z80's
;   plain loop, about 13 us a byte), each with its errors and its time a byte: the R800's OTIR (the game's way), its OUTI
;   loop with 0-8 NOPs a byte, the Z80's OTIR, the command engine's LMMC (TR polled); VRAM reads by the R800's INIR
;   and by a slow R800 loop, of data written at the reference pace; in P1 with the display on and off, and in B1 at
;   4 bits (the title's mode) with the display on; the same OTIR and INIR on ports that need no wait (P#4, P#5), to
;   tell whether the board holds the CPU (*WAIT) on P#0;
; - the palette: 64 entries written by OTIR and read back slowly, and the reverse;
; - the command engine in each of the game's modes: LMMM copies (P1 also with TP), an LMMV fill, read back; CE's
;   busy time;
; - the interrupts, a second each: VI and HI (line 100, R#10-R#12 as the game arms them) as flags, then on the bus
;   in IM 1 and IM 2 (the V9958's frame interrupt off meanwhile), and the V9958's frame interrupt;
; - the OPL4: FM at C4h (status, timer 1), NEW2 and the wave part's ID, its RAM's size, BUSY's longest wait; an OPL
;   at C0h-C3h.
; Memory: this code at C000h-DFFFh; variables at E000h; the IM 2 table at E400h (its jump at E5E5h); the text at
; E600h; the stack below F000h; RAM (page 3's slot) in pages 1 and 2: the read-back buffer at 4000h, the pattern at
; 8000h.

CHGCPU:     equ 0180h
GETCPU:     equ 0183h
INITXT:     equ 006Ch
ENASLT:     equ 0024h
MSXVER:     equ 002Dh
LINL40:     equ 0F3AEh
CNSDFG:     equ 0F3DEh
RG1SAV:     equ 0F3E0h
FORCLR:     equ 0F3E9h
BAKCLR:     equ 0F3EAh
BDRCLR:     equ 0F3EBh
NAMBAS:     equ 0F922h
EXPTBL:     equ 0FCC1h
H_KEYI:     equ 0FD9Ah
H_TIMI:     equ 0FD9Fh

VP0:        equ 60h             ; the V9990's VRAM data
VP1:        equ 61h             ; palette data
VP2:        equ 62h             ; command data
VP3:        equ 63h             ; register data
VP4:        equ 64h             ; register select
VP5:        equ 65h             ; status: bit 7 TR, bit 0 CE
VP6:        equ 66h             ; interrupt flags: bit 0 VI, bit 1 HI (1 written clears)
VP7:        equ 67h             ; system control: bit 1 SRS

RDB:        equ 4000h           ; 16 KiB: what was read back
PATB:       equ 8000h           ; 16 KiB: the pattern
VARS:       equ 0E000h
IM2T:       equ 0E400h
IM2J:       equ 0E5E5h
TXB:        equ 0E600h          ; 80 x 24
STACK:      equ 0F000h

R8D:        equ 16              ; the R800's slow read's delay (about 10 us a byte)
IOD:        equ 8               ; between the probe's own register accesses

slotid:     equ VARS+0          ; (the loader's) the probe's slot, F000SSPP
msxver:     equ VARS+1
cpu0:       equ VARS+2          ; GETCPU at start (FFh: not a turbo R)
istr:       equ VARS+3          ; 1: a turbo R (CHGCPU used)
isr8:       equ VARS+4          ; 1: the R800 confirmed
r8cnt:      equ VARS+5          ; system timer counts of 256 DJNZ
tmok:       equ VARS+6          ; 1: the system timer counts
v9ok:       equ VARS+7
st5:        equ VARS+8
st6:        equ VARS+9
r27a:       equ VARS+10
r27b:       equ VARS+11
seed:       equ VARS+12
stepn:      equ VARS+13
col:        equ VARS+14
tst:        equ VARS+15
vsz:        equ VARS+16         ; 4: the signatures read back
vszn:       equ VARS+20
rgbad:      equ VARS+21         ; 3: registers read back wrong (P1, B4, B8)
rgreg:      equ VARS+24         ; 3: the first one's number
rgval:      equ VARS+27         ; 3: its value read
lmto:       equ VARS+30         ; 3: LMMC's TR timed out
cetmo:      equ VARS+33
paler:      equ VARS+34
palrr:      equ VARS+35
md_n:       equ VARS+36
md_r8:      equ VARS+37
md_i:       equ VARS+38
c_lop:      equ VARS+39
c_val:      equ VARS+40
imask:      equ VARS+41
tlast:      equ VARS+42
o_stp:      equ VARS+43
o_bmax:     equ VARS+44
o_st0:      equ VARS+45
o_det:      equ VARS+46
o_id:       equ VARS+47
o_ram:      equ VARS+48
o_bfm:      equ VARS+49
o_bwv:      equ VARS+50
o_c0st:     equ VARS+51
o_c0det:    equ VARS+52
zr_bpl:     equ VARS+53
zr_lines:   equ VARS+54
zr_cnt:     equ VARS+55
zr_adr:     equ VARS+56         ; 3
rcode:      equ VARS+60         ; 4: the result code, bit 0 first
tacc:       equ VARS+64         ; 3: a window's timer counts
itc:        equ VARS+67         ; 3: a window's turns
t0:         equ VARS+70
tmp_t:      equ VARS+72
zr_pitch:   equ VARS+74
zr_buf:     equ VARS+76
curp:       equ VARS+78
errc:       equ VARS+80
cnt_a:      equ VARS+82
cnt_b:      equ VARS+84
cnt_c:      equ VARS+86
pace4:      equ VARS+88
pace5:      equ VARS+90
cmdt:       equ VARS+92
ints:       equ VARS+94         ; 8 words: polled VI, HI, V9958; IM 1 VI, HI; IM 2 VI, HI; IM 1 V9958
intall:     equ VARS+110        ; 4 words: every interrupt in IM 1 VI, HI, IM 2 VI, HI
cmde:       equ VARS+118        ; 5 words: P1 copy, P1 TP, B4 copy, B8 copy, B8 fill
decbuf:     equ VARS+128        ; 6
hk_save:    equ VARS+134        ; 10: H.KEYI and H.TIMI
mdbuf:      equ VARS+144        ; 24
cbuf:       equ VARS+168        ; 20
vdta:       equ VARS+188        ; (PR2) the detection's two VRAM bytes read back
vdtb:       equ VARS+189
resv:       equ VARS+256        ; 3 columns x 15 tests x (errors, ticks)
wloop:      equ VARS+512        ; 32: the OUTI loop made for each NOP count

        org 0C000h
start:
        di
        ld sp,STACK
        ld hl,VARS+1
        ld de,VARS+2
        ld bc,1022
        ld (hl),0
        ldir                    ; the variables 0 (slotid kept)
        ld a,80                 ; SCREEN 0, 80 columns, white on blue
        ld (LINL40),a
        xor a
        ld (CNSDFG),a
        ld a,15
        ld (FORCLR),a
        ld a,4
        ld (BAKCLR),a
        ld (BDRCLR),a
        call INITXT
        di
        call tx_clear
        ld de,0000h
        call tx_at
        ld hl,s_run0
        call tx_str
        ld de,0100h
        call tx_at
        ld hl,s_run1
        call tx_str
        ld de,0200h
        call tx_at
        ld hl,s_run2
        call tx_str
        call tx_show
        call ram_pages
        call mach
        call v9_det
        ld a,(v9ok)
        or a
        call nz,v9_all
        call opl_t
        call mkcode
        ld a,(v9ok)
        or a
        call nz,v9_end
        call summary
        call tx_show
fin:    di
        halt
        jr fin

ram_pages:                      ; page 3's slot (RAM) into pages 2 and 1
        in a,(0A8h)
        and 0C0h
        rlca
        rlca
        ld c,a
        ld e,a
        ld d,0
        ld hl,EXPTBL
        add hl,de
        ld a,(hl)
        and 80h
        or c
        ld c,a
        jp p,rp_1
        ld a,(0FFFFh)
        cpl
        and 0C0h
        rrca
        rrca
        rrca
        rrca
        or c
        ld c,a
rp_1:   ld a,c
        push af
        ld h,80h
        call ENASLT
        pop af
        ld h,40h
        call ENASLT
        di
        ret

mach:                           ; the machine, the CPU, the system timer
        ld a,(MSXVER)
        ld (msxver),a
        ld a,0FFh
        ld (cpu0),a
        call timer_chk
        ld a,(msxver)
        cp 3
        ret c
        ld a,(CHGCPU)
        cp 0C3h
        ret nz
        call GETCPU
        di
        ld (cpu0),a
        ld a,1
        ld (istr),a
        call cpu_r8
        out (0E6h),a            ; the system timer from 0
        ld b,0
mc_1:   djnz mc_1               ; 256 turns: about 30 counts on the R800 from RAM, 240 on the Z80
        in a,(0E6h)
        ld (r8cnt),a
        cp 64
        ret nc
        ld a,1
        ld (isr8),a
        ret

timer_chk:
        call tread
        push hl
        ld b,0
tk_1:   ex (sp),hl
        ex (sp),hl
        djnz tk_1
        call tread
        pop de
        or a
        sbc hl,de
        ld a,h
        or l
        ret z
        ld a,1
        ld (tmok),a
        ret

tread:                          ; HL = the system timer (E7h read on both sides of E6h)
        in a,(0E7h)
        ld h,a
        in a,(0E6h)
        ld l,a
        in a,(0E7h)
        cp h
        jr nz,tread
        ret
tstart: call tread
        ld (t0),hl
        ret
tstop:  call tread              ; HL = the counts since tstart
        ld de,(t0)
        or a
        sbc hl,de
        ret

cpu_r8: ld a,81h                ; the R800 in ROM mode, as the game (msx/turbor.asm cpu_detect)
        jr cpu_x
cpu_z80:
        ld a,80h
cpu_x:  push af
        ld a,(istr)
        or a
        jr nz,cx_1
        pop af
        ret
cx_1:   pop af
        push hl
        push de
        push bc
        push ix
        push iy
        call CHGCPU
        di
        im 1
        pop iy
        pop ix
        pop bc
        pop de
        pop hl
        ret

; --- the V9990's registers and addresses (the probe's own accesses, spaced)
iod:    push bc
        ld b,IOD
io_1:   djnz io_1
        pop bc
        ret
wr_reg: out (VP4),a             ; A = the register, E = the value
        call iod
        ld a,e
        out (VP3),a
        jp iod
rd_reg: out (VP4),a             ; A = the register: A = its value
        call iod
        in a,(VP3)
        push af
        call iod
        pop af
        ret
vwa0:   xor a
        ld h,a
        ld l,a
vwa:    push af                 ; the write address A (A18-16):HL
        xor a
        jr va_1
vra0:   xor a
        ld h,a
        ld l,a
vra:    push af                 ; the read address A:HL
        ld a,3
va_1:   out (VP4),a
        call iod
        ld a,l
        out (VP3),a
        call iod
        ld a,h
        out (VP3),a
        call iod
        pop af
        out (VP3),a
        jp iod

v9_det: in a,(VP5)
        ld (st5),a
        in a,(VP6)
        ld (st6),a
        call vwa0               ; (PR2) found by VRAM read-back, as the game since test ROM 20 (no register read as the
        ld a,55h                ; gate: a board that returns no register still gets every test): 55h, AAh at 0
        out (VP0),a
        call iod
        ld a,0AAh
        out (VP0),a
        call iod
        call vra0
        in a,(VP0)
        ld (vdta),a
        call iod
        in a,(VP0)
        ld (vdtb),a
        call iod
        ld a,27                 ; R#27 written and read back twice (05h, 0Ah: the low nibble): shown, not a gate
        ld e,05h
        call wr_reg
        ld a,27
        call rd_reg
        ld (r27a),a
        ld a,27
        ld e,0Ah
        call wr_reg
        ld a,27
        call rd_reg
        ld (r27b),a
        ld a,(vdta)
        cp 55h
        ret nz
        ld a,(vdtb)
        cp 0AAh
        ret nz
        ld a,1
        ld (v9ok),a
        ld a,2                  ; SRS on and off, MCS 0 (msx/v9k/v9r.asm v9_init's way)
        out (VP7),a
        call iod
        xor a
        out (VP7),a
        jp iod

        include "probe_vram.asm"
        include "probe_more.asm"
        include "probe_text.asm"
pl_last:
