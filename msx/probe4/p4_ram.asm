; msx/probe4/p4_ram.asm: ROBOCOP V9990 PROBE PR4 (2026-12-03): the code that runs from RAM at C000h. The 16 KiB ROM
; (msx/probe4/probe4.asm: PR2's header and loader) copies it there and jumps to it. Built by `make probe4`.
;
; Why (build/archive/pr4/BRIEF_pr4.md): it goes out with test ROM 28, to settle on each tester's board what test ROM 20's
; reports left open, with test ROM 28's own ways:
; 1. the start-up as test ROM 28's (msx/turbor.asm cpu_detect, msx/v9k/v9boot.asm vb_tr, vb_found, vb_bdark, vb_palw,
;    vb_init, msx/v9k/v9r.asm v9_init): the R800; the V9990 found by VRAM read-back; entry 17 black in the vertical
;    blank; the boot's 2 s; the soft reset (P#7) at power-on only; P#F 0; R#6-R#28 in one run with the display off
;    (P1 from the start); the palette's 192 bytes by OTIR with the display off; the patterns by P#0 (blob_up's way);
;    the sprites hidden; entry 48 read (tiny9990's rule), entry 0 again in the vertical blank. Each wait's time and cap.
;    The OPL4 (msx/probe4/p4_opl.asm) as msx/opl4/player.asm opl_init finds it (TM2B) and its wave accesses after BUSY
;    and LD read clear, with the deadline (TM3B).
; 2. Chip or FPGA: R#0-R#5, R#13, R#14 written with known values and read back, P#4 read after the reset and after the
;    set-up. Yamaha's chip gives FFh (write-only); the tiny9990 family gives the values written.
; 3. The bands as the game makes them: the line interrupts at 227 (the blank's runs by swap), 27, 55, 119 and 183 (each
;    band by bandw, an entry in each line's horizontal blank), from an IM 2 routine with the same steps as v9r.asm
;    v9_irq, over a P1 picture of colour stripes with black gaps at the band lines (picture 1). Counted over 10 s after
;    a second's calibration: each line interrupt's time after VI (the system timer, 3.911 us), late ones by lines; the
;    horizontal blanks missed (a wait past its cap); the writes after which HR reads 0 (outside the blank).
; 4. Layer B as the game uses it: patterns at 40000h (0-703, the back's, the traffic light's from 273) and names at
;    7E000h written by P#0 in P1 at the set-up; a grid where each tile shows its 256-block by colour and its low byte in
;    bits; layer A's grid in its 4 bottom rows; both scroll set-ups: (a) test ROM 28's (B's names at rows 4-30, SCBY 36)
;    and (b) test ROMs 20-27's (rows 36-62, SCBY 292); rows that should not show hold an orange marker. VRAM signatures
;    at 00000h, 40000h, 7C000h and 7E000h written and read back with the display off.
; 5. P#0 reads (1,024 bytes at 60000h, the display off) at the R800's speed and at the Z80's.
; 6. The summary on the turbo R's own screen, the RESULT CODE; then pictures 1-3 on the V9990 in turn, forever.
; Every wait has a deadline (a timeout is a result). Memory: this code at C000h-DFFFh; the variables at E000h; the
; buffers at E200h-E4FFh; the text at E600h; the IM 2 table at EE00h (its jump at EDEDh); the stack below F000h.

CHGCPU:     equ 0180h
GETCPU:     equ 0183h
INITXT:     equ 006Ch
MSXVER:     equ 002Dh
RG1SAV:     equ 0F3E0h
LINL40:     equ 0F3AEh
CNSDFG:     equ 0F3DEh
FORCLR:     equ 0F3E9h
BAKCLR:     equ 0F3EAh
BDRCLR:     equ 0F3EBh
NAMBAS:     equ 0F922h

VP0:        equ 60h             ; the V9990's VRAM data
VP1:        equ 61h             ; palette data
VP3:        equ 63h             ; register data
VP4:        equ 64h             ; register select (bit 7 WII, bit 6 RII)
VP5:        equ 65h             ; status: bit 6 VR, bit 5 HR
VP6:        equ 66h             ; interrupt flags: bit 0 VI, bit 1 HI (1 written clears)
VP7:        equ 67h             ; system control: bit 1 SRS
VPF:        equ 6Fh

VARS:       equ 0E000h
LNB:        equ 0E200h          ; 128: a VRAM line, a name-table row
PALB:       equ 0E280h          ; 192: a palette
RDB:        equ 0E400h          ; 256: VRAM read back
TXB:        equ 0E600h          ; 80 x 24
IM2T:       equ 0EE00h          ; 257 bytes of EDh
IM2J:       equ 0EDEDh
STACK:      equ 0F000h

slotid:     equ VARS+0          ; (the loader's) the probe's slot, F000SSPP
msxver:     equ VARS+1
cpu0:       equ VARS+2          ; GETCPU at start (FFh: not a turbo R)
istr:       equ VARS+3          ; 1: a turbo R (CHGCPU used)
isr8:       equ VARS+4          ; 1: the R800 confirmed
r8cnt:      equ VARS+5
tmok:       equ VARS+6          ; 1: the system timer counts
v9ok:       equ VARS+7
vdta:       equ VARS+8          ; the detection's two VRAM bytes read back
vdtb:       equ VARS+9
stepn:      equ VARS+10
pic:        equ VARS+11         ; the picture on the V9990 (1-3; tools/probe/pr4run.tcl reads it)
tlast:      equ VARS+12
tacc:       equ VARS+13         ; 3: a window's timer counts
itc:        equ VARS+16         ; 3: a window's turns
curp:       equ VARS+20
t0:         equ VARS+22
pw_t:       equ VARS+24         ; palw's wait, counts
w_cap:      equ VARS+26         ; the set-up's caps reached: bit 0 palw's VR or HR wait, bit 2 the 2 s wait
gmode:      equ VARS+27
w_pw1:      equ VARS+28         ; the waits in the vertical blank: entry 17 (twice), entry 0
w_pw2:      equ VARS+30
w_pw3:      equ VARS+32
w_2s:       equ VARS+34         ; the 2 s wait's steps of 1 ms left (0: done in time)
decbuf:     equ VARS+40         ; 6
idres:      equ VARS+46         ; 0 the chip, 1 an FPGA (tiny9990 family), 2 unknown
idp4a:      equ VARS+47         ; P#4 read right after the soft reset
idp4b:      equ VARS+48         ; P#4 read after the set-up (CEh last written)
idr:        equ VARS+49         ; 8: R#0-R#5, R#13, R#14 read back
rcode:      equ VARS+60         ; 4: the result code, bit 0 first (where tools/probe/pr1render.py reads it)
sigr:       equ VARS+64         ; 16: the signatures read back
sigbad:     equ VARS+80
rdzok:      equ VARS+81         ; 1: the Z80's reads made
rd8bad:     equ VARS+82
rdzbad:     equ VARS+84
rseed:      equ VARS+86
glay:       equ VARS+87         ; the grid's layer: 0 A, 1 B
gl_l:       equ VARS+88
gl_k:       equ VARS+89
nmode:      equ VARS+90
gbase:      equ VARS+91
raw0:       equ VARS+96         ; 18: C4h-C7h, 7Eh, 7Fh read 3 times each at the start
raw1:       equ VARS+114        ; 18: the same on the R800
o_st:       equ VARS+132        ; C4h's first read
o_fix:      equ VARS+133        ; (player.asm op_fix) 1: the status not used (fixed waits)
o_fix0:     equ VARS+134        ; o_fix after the detection
o_id:       equ VARS+135        ; the wave part's register 2
o_on:       equ VARS+136        ; 1: an OPL4
o_memok:    equ VARS+137
o_wvmax:    equ VARS+138        ; the longest wave access wait, counts
o_wvto:     equ VARS+139        ; its deadlines reached
o_bzt:      equ VARS+140        ; the detection's BUSY/LD wait, counts
o_mem:      equ VARS+142        ; 5: the wave memory read back
hud_st:     equ VARS+160        ; (v9r.asm's) the line interrupts since VI
calib:      equ VARS+161        ; 1: the calibration second
vi_seen:    equ VARS+162
t_ent:      equ VARS+164        ; the interrupt's entry time
t_vi:       equ VARS+166        ; the last VI's
bmin:       equ VARS+168        ; 5 words: each line interrupt's earliest time after VI, counts
fmin:       equ VARS+178        ; the shortest frame, counts
nframes:    equ VARS+180        ; frames counted (10 s)
nhi:        equ VARS+182        ; line interrupts on time
late1:      equ VARS+184        ; late by 1, 2, 3 or more lines
late2:      equ VARS+186
late3:      equ VARS+188
latemax:    equ VARS+190
bwmiss:     equ VARS+192        ; a band's wait past its cap (the band left for that picture)
bwn:        equ VARS+194        ; entries written by the bands
bwout:      equ VARS+196        ; HR read 0 right after an entry's third byte
nomiss:     equ VARS+198        ; line interrupts missing in a frame
nvr:        equ VARS+200        ; VR 0 at line 227 (the blank's runs skipped)
spur:       equ VARS+202        ; interrupts with no V9990 flag
bxhi:       equ VARS+204        ; line interrupts past the fifth

IOD:        equ 8               ; (vb_gap's) between the probe's own accesses: about 5 us on the R800

        org 0C000h
start:
        di
        ld sp,STACK
        ld hl,VARS+1
        ld de,VARS+2
        ld bc,510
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
        ld hl,s_run0
        call tx_ats
        ld de,0100h
        ld hl,s_run1
        call tx_ats
        ld de,0200h
        ld hl,s_run2
        call tx_ats
        call tx_show
        ld hl,raw0              ; the OPL4's ports read first: no write to any port before
        call opl_raw
        call mach               ; the R800, as msx/turbor.asm cpu_detect
        ld hl,raw1
        call opl_raw
        call v9_det             ; test ROM 28's detection (v9boot.asm vb_tr)
        ld a,(v9ok)
        or a
        jr z,st_1
        call v9_setup           ; test ROM 28's set-up (vb_found ... vb_init, v9_init)
        call v9_id              ; chip or FPGA
        call v9_sig             ; the VRAM signatures
        call v9_rd2             ; P#0 reads at the R800's and the Z80's speed
st_1:   call opl_t              ; the OPL4 (p4_opl.asm)
        ld a,(v9ok)
        or a
        call nz,b_test          ; the bands, 11 s
        call mkcode
        call summary
        call tx_show
        ld a,(v9ok)
        or a
        jp nz,t3
fin:    di
        halt
        jr fin

mach:                           ; (PR2) the machine, the CPU, the system timer; the R800 as the game runs it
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
        ld a,81h                ; the R800 in ROM mode, as the game (msx/turbor.asm cpu_detect)
        call CHGCPU
        di
        im 1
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
tsince:                         ; HL = the counts since (t0)
        call tread
        ld de,(t0)
        or a
        sbc hl,de
        ret

iod:    push bc                 ; (vb_gap) about 5 us on the R800 (A and the flags kept)
        ld b,IOD
io_1:   djnz io_1
        pop bc
        ret

; --- the V9990: the probe's address set-ups (one run each, interrupts off)
wadr:   push af                 ; the write address A (A18-16):HL
        xor a
        out (VP4),a
        ld a,l
        out (VP3),a
        ld a,h
        out (VP3),a
        pop af
        out (VP3),a
        ret
rdadr:  push af                 ; the read address A:HL
        ld a,3
        out (VP4),a
        ld a,l
        out (VP3),a
        ld a,h
        out (VP3),a
        pop af
        out (VP3),a
        ret

v9_det:                         ; test ROM 28's detection (v9boot.asm vb_tr): 55h, AAh at 00000h, read back, each access
        xor a                   ; about 5 us after the last; the second read only when the first is right
        out (VP4),a
        call iod
        out (VP3),a
        call iod
        out (VP3),a
        call iod
        out (VP3),a
        call iod
        ld a,55h
        out (VP0),a
        call iod
        cpl
        out (VP0),a
        call iod
        ld a,3
        out (VP4),a
        call iod
        xor a
        out (VP3),a
        call iod
        out (VP3),a
        call iod
        out (VP3),a
        call iod
        in a,(VP0)
        ld (vdta),a
        cp 55h
        ret nz
        call iod
        in a,(VP0)
        ld (vdtb),a
        cp 0AAh
        ret nz
        ld a,1
        ld (v9ok),a
        ret

v9_setup:                       ; test ROM 28's set-up after the detection (v9boot.asm vb_found, vb_stall, vb_init)
        call prog_step
        call bdark              ; vb_bdark: entry 17 black in the vertical blank, R#15 17
        ld hl,(pw_t)
        ld (w_pw1),hl
        call wait2s             ; the boot's 2 s by the system timer (vb_w1-vb_w3)
        call bdark              ; vb_stall's vb_bdark
        ld hl,(pw_t)
        ld (w_pw2),hl
        ld a,2                  ; vb_init (A 1): the soft reset, at power-on only (TM3B)
        out (VP7),a
        xor a
        out (VP7),a
        in a,(VP4)              ; (the probe) P#4 right after the reset: FFh on the chip, 0 on the tiny9990 family
        ld (idp4a),a
        xor a                   ; P#F 0 (a Video9000-type board shows the V9990 alone)
        out (VPF),a
        call v9_stop            ; v9_init: the interrupts off; R#6-R#28 in one run, the display off (P1 from the start)
        ld hl,rg_p1
        ld a,6
        out (VP4),a
        ld bc,23*256+VP3
        otir
        call pal_band           ; (TM3B) the palette's 192 bytes from R#14 0 at once with the display off
        call pal_up
        call up_aband           ; the patterns by P#0 in P1 (blob_up's way): layer A's (picture 1) at 00000h,
        call up_bgrid           ; layer B's (the grid) at 40000h
        call sat_hide
        ld a,14                 ; vb_init's end: entry 48 read (tiny9990's read entry), entry 0 again in the blank
        out (VP4),a
        ld a,48*4
        out (VP3),a
        in a,(VP1)
        ld hl,PALB
        ld b,3
        xor a
        call palw
        ld hl,(pw_t)
        ld (w_pw3),hl
        ret
rg_p1:  db 05h,0,02h,0,0,0,0,1,0,0,0, 24h,01h,0,0, 24h,00h,0,0, 0Ch,0,0,0
                                ; R#6-R#28 as v9r.asm rg_p1 in test ROM 28: P1, the display off, R#13 01h (layer A
                                ; bank 1, B bank 0), SCAY 292, SCBY 36, R#25 0Ch
v9_stop:                        ; (v9r.asm) R#9 0, the flags cleared
        ld a,9
        out (VP4),a
        xor a
        out (VP3),a
        ld a,7
        out (VP6),a
        ret
bdark:  ld hl,k0                ; (vb_bdark) entry 17 black in the vertical blank, R#15 = 17
        ld b,3
        ld a,17*4
        call palw
        ld a,15
        out (VP4),a
        ld a,17
        out (VP3),a
        ret
k0:     db 0,0,0
wait2s:                         ; (vb_w1-vb_w3) 2,000 steps of E7h (1.0 ms each), 32 x 65,536 polls at most
        in a,(0E7h)
        ld c,a
        ld de,2000
        ld hl,0
        ld b,32
w2_1:   in a,(0E7h)
        cp c
        jr z,w2_2
        ld c,a
        dec de
        ld a,d
        or e
        jr z,w2_3
w2_2:   dec hl
        ld a,h
        or l
        jr nz,w2_1
        djnz w2_1
        ld a,(w_cap)
        or 4
        ld (w_cap),a
w2_3:   ld (w_2s),de
        ret
palw:                           ; (vb_palw) B bytes from HL into the palette from R#14 = A, in the vertical blank: VR 0,
        ld c,a                  ; then VR 1 (65,536 polls at most for both), then 16 HR rises (256 polls each at most);
        push bc                 ; pw_t = the wait's counts, w_cap bit 0 = a cap reached
        push hl
        call tread
        ld (t0),hl
        pop hl
        ld de,0
pw_0:   in a,(VP5)
        and 40h
        jr z,pw_1
        dec de
        ld a,d
        or e
        jr nz,pw_0
        jr pw_cap
pw_1:   in a,(VP5)
        and 40h
        jr nz,pw_2
        dec de
        ld a,d
        or e
        jr nz,pw_1
        jr pw_cap
pw_2:   ld d,16
pw_3:   ld e,0
pw_3a:  in a,(VP5)
        and 20h
        jr z,pw_3b
        dec e
        jr nz,pw_3a
        jr pw_cap
pw_3b:  in a,(VP5)
        and 20h
        jr nz,pw_3c
        dec e
        jr nz,pw_3b
        jr pw_cap
pw_3c:  dec d
        jr nz,pw_3
        jr pw_4
pw_cap: ld a,(w_cap)
        or 1
        ld (w_cap),a
pw_4:   push hl
        call tsince
        ld (pw_t),hl
        pop hl
        pop bc
        ld a,14
        out (VP4),a
        ld a,c
        out (VP3),a
        ld c,VP1
        otir
        ret
sat_hide:                       ; (v9r.asm) every sprite hidden: Y E0h, D set, at 3FE00h (125 entries)
        ld a,3
        ld hl,0FE00h
        call wadr
        ld b,125
sh_1:   ld a,0E0h
        out (VP0),a
        xor a
        out (VP0),a
        out (VP0),a
        ld a,10h
        out (VP0),a
        djnz sh_1
        ret

; --- 2: chip or FPGA
v9_id:  call prog_step
        ld a,3                  ; known values: write address 3A55Ah, read address 23CC3h, R#13 01h, R#14 C0h
        ld hl,0A55Ah
        call wadr
        ld a,2
        ld hl,3CC3h
        call rdadr
        ld a,13
        out (VP4),a
        ld a,1
        out (VP3),a
        ld a,14
        out (VP4),a
        ld a,0C0h
        out (VP3),a
        ld hl,id_reg            ; each read through P#4 with WII and RII (no increment)
        ld de,idr
        ld b,8
id_1:   ld a,(hl)
        or 0C0h
        out (VP4),a
        call iod
        in a,(VP3)
        ld (de),a
        call iod
        inc hl
        inc de
        djnz id_1
        in a,(VP4)
        ld (idp4b),a
        ld hl,idr               ; all FFh and P#4 FFh: the chip
        ld b,8
id_2:   ld a,(hl)
        inc a
        jr nz,id_3
        inc hl
        djnz id_2
        ld a,(idp4a)
        inc a
        jr nz,id_3
        xor a
        jr id_5
id_3:   ld hl,idr               ; R#0, R#1, R#3, R#4 and R#13 as written: an FPGA of the tiny9990 family
        ld de,id_val
        ld b,8
id_4:   ld a,(de)
        or a
        jr z,id_4a              ; (0: not compared: R#2, R#5, R#14 may change as they are used)
        cp (hl)
        ld a,2
        jr nz,id_5
id_4a:  inc hl
        inc de
        djnz id_4
        ld a,1
id_5:   ld (idres),a
        ret
id_reg: db 0,1,2,3,4,5,13,14
id_val: db 5Ah,0A5h,0,0C3h,3Ch,0,01h,0

; --- 4: the VRAM signatures (the display off: the set-up's)
v9_sig: call prog_step
        ld ix,sigtab
        ld hl,sigdat
        ld b,4
sg_1:   push bc
        push hl
        ld a,(ix+0)
        ld l,(ix+1)
        ld h,(ix+2)
        call wadr
        pop hl
        ld bc,4*256+VP0
        otir
        inc ix
        inc ix
        inc ix
        pop bc
        djnz sg_1
        ld ix,sigtab            ; read back after all four are written (an alias shows)
        ld de,sigr
        ld b,4
sg_2:   push bc
        ld a,(ix+0)
        ld l,(ix+1)
        ld h,(ix+2)
        call rdadr
        ld b,4
sg_3:   call iod
        in a,(VP0)
        ld (de),a
        inc de
        djnz sg_3
        inc ix
        inc ix
        inc ix
        pop bc
        djnz sg_2
        ld hl,sigr
        ld de,sigdat
        ld bc,16*256
sg_4:   ld a,(de)
        cp (hl)
        jr z,sg_5
        inc c
sg_5:   inc hl
        inc de
        djnz sg_4
        ld a,c
        ld (sigbad),a
        ret
sigtab: db 0
        dw 0000h
        db 4
        dw 0000h
        db 7
        dw 0C000h
        db 7
        dw 0E000h
sigdat: db 5Ah,0A5h,0C3h,3Ch, 11h,22h,33h,44h, 66h,99h,0AAh,55h, 0F0h,0Fh,1Eh,0E1h

; --- 5: P#0 reads at the R800's speed and the Z80's (the display off)
v9_rd2: call prog_step
        ld a,6                  ; 1,024 bytes at 60000h (no picture uses it): x = 5x + 1 from 37h
        ld hl,0
        call wadr
        ld a,37h
        ld de,1024
rv_1:   ld c,a
        add a,a
        add a,a
        add a,c
        inc a
        out (VP0),a
        dec de
        ld b,a
        ld a,d
        or e
        ld a,b
        jr nz,rv_1
        call rdchk              ; by INIR on the R800
        ld (rd8bad),hl
        ld a,(isr8)
        or a
        ret z
        ld a,80h                ; the Z80 (the BIOS's CHGCPU), the same reads, the R800 again
        call CHGCPU
        di
        call rdchk
        ld (rdzbad),hl
        ld a,1
        ld (rdzok),a
        ld a,81h
        call CHGCPU
        di
        ret
rdchk:  ld a,6                  ; HL = the bytes of 1,024 read back by INIR (4 x 256) that differ
        ld hl,0
        call rdadr
        ld a,37h
        ld (rseed),a
        ld hl,0
        ld e,4
rc_1:   push hl
        push de
        ld hl,RDB
        ld bc,VP0
        inir
        pop de
        pop hl
        push de
        ld de,RDB
        ld a,(rseed)
        ld b,0
rc_2:   ld c,a
        add a,a
        add a,a
        add a,c
        inc a
        ld c,a
        ld a,(de)
        cp c
        jr z,rc_3
        inc hl
rc_3:   inc de
        ld a,c
        djnz rc_2
        ld (rseed),a
        pop de
        dec e
        jr nz,rc_1
        ret

; --- the pictures: the palettes, the patterns, the name tables (the display off while they go in)
disp_off:
        ld a,8
        out (VP4),a
        ld a,02h
        out (VP3),a
        ret
disp_on:
        ld a,8
        out (VP4),a
        ld a,82h
        out (VP3),a
        ret
pal_up: ld a,14                 ; PALB's 192 bytes from entry 0 by OTIR
        out (VP4),a
        xor a
        out (VP3),a
        ld hl,PALB
        ld bc,192*256+VP1
        otir
        ret
pal_clr:
        ld hl,PALB
        ld de,PALB+1
        ld bc,191
        ld (hl),0
        ldir
        ret
pal_band:                       ; picture 1: black but bank 1's 17-31 (the blank's colours, the top's)
        call pal_clr
        ld hl,sw_blank+3
        ld de,PALB+17*3
        ld bc,45
        ldir
        ret
pal_grid:                       ; pictures 2-3: banks 0 and 1 the same 16 colours
        call pal_clr
        ld hl,gcol
        ld de,PALB
        ld bc,48
        ldir
        ld hl,gcol
        ld bc,48
        ldir
        ret
gcol:   db 0,0,0, 31,31,31, 8,8,8, 31,31,0, 0,31,31, 31,0,0, 0,31,0, 0,10,31, 31,0,31, 31,16,0
        db 16,16,16, 16,16,16, 16,16,16, 16,16,16, 16,16,16, 16,16,16
                                ; 0 black, 1 white (a bit set), 2 dark grey (a bit clear), 3 yellow (B's frame), 4 cyan
                                ; (A's frame), 5 red (block 0), 6 green (block 1), 7 blue (block 2), 8 magenta, 9 orange

up_aband:                       ; picture 1's layer A: 216 lines of 128 bytes at 00000h (patterns 0-863)
        xor a
        ld h,a
        ld l,a
        call wadr
        ld c,0
ua_1:   push bc
        ld a,c
        call bandln
        ld hl,LNB
        ld bc,128*256+VP0
        otir
        pop bc
        inc c
        ld a,c
        cp 216
        jr c,ua_1
        ret
bandln:                         ; A = the pattern line b (0-215; the screen's line b - 4 under SCAY 292): LNB = its
        sub 4                   ; 128 bytes: stripes of 8 pixels, values 1-k in turn, or black (a gap, 0)
        ld c,0
        jr c,bl_2
        ld hl,b_reg
bl_1:   cp (hl)
        inc hl
        jr c,bl_1a
        jr z,bl_1a
        inc hl
        jr bl_1
bl_1a:  ld c,(hl)
bl_2:   ld hl,LNB
        ld e,0
        ld b,32
bl_3:   xor a
        inc c
        dec c
        jr z,bl_4
        ld a,e
        inc a
        ld d,a
        add a,a
        add a,a
        add a,a
        add a,a
        or d
        inc e
        ld d,a
        ld a,e
        cp c
        ld a,d
        jr c,bl_4
        ld e,0
bl_4:   ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        djnz bl_3
        ret
b_reg:  db 25,8, 36,0, 53,11, 59,0, 117,14, 123,0, 181,14, 192,0, 211,15, 255,0
                                ; the screen's lines: the last of each region, its stripes' values (0: black). The
                                ; bands write at 27-34 (17-24), 55-57 (25-27), 119-121 (28-30), 183-190 (17-24): each
                                ; region shows the entries the next band rewrites in their old colours, the entries
                                ; the last band wrote in their new ones; the bands' lines are black

up_bgrid:                       ; the grid's patterns, layer B at 40000h, layer A at 00000h: 23 pattern rows (0-735)
        ld a,1
        ld (glay),a
        ld a,4
        jr ug_0
up_agrid:
        xor a
        ld (glay),a
ug_0:   ld hl,0
        call wadr
        ld c,0
ug_1:   push bc
        ld a,c
        call gridln
        ld hl,LNB
        ld bc,128*256+VP0
        otir
        pop bc
        inc c
        ld a,c
        cp 184
        jr c,ug_1
        ret
gridln:                         ; A = the pattern line (0-183): LNB = its 32 tiles' lines (pattern n = k x 32 + j)
        ld c,a
        and 7
        ld (gl_l),a
        ld a,c
        rrca
        rrca
        rrca
        and 1Fh
        ld (gl_k),a
        ld hl,LNB
        ld b,0
gl_1:   push bc
        ld a,(gl_k)
        rrca
        rrca
        rrca
        ld c,a
        and 3
        ld d,a                  ; D = n / 256
        ld a,c
        and 0E0h
        pop bc
        push bc
        or b
        ld e,a                  ; E = n and FFh
        call tline
        pop bc
        inc b
        ld a,b
        cp 32
        jr c,gl_1
        ret
tline:                          ; DE = n, (gl_l) = the line, (glay) = the layer: 4 bytes at HL. Line 0 the layer's frame
        ld a,d                  ; (B yellow, A cyan), 1 and 6 the 256-block's colour, 2-3 the low byte's bits 7-4 and
        cp 2                    ; 4-5 its bits 3-0 (2 pixels each, white set, grey clear), 7 B's black (A's frame).
        jr c,tl_g               ; 704: B's marker (A's blank); 705: A's marker (B's blank); 706 on: blank
        ld a,e
        cp 0C0h
        jr c,tl_g
        jr z,tl_704
        cp 0C1h
        jr nz,tl_0
        ld a,(glay)
        or a
        jr z,tl_mk
        jr tl_0
tl_704: ld a,(glay)
        or a
        jr nz,tl_mk
tl_0:   xor a
        jr tl_4x
tl_mk:  ld a,(gl_l)             ; the marker: a chequer of orange and grey, 2 x 2 pixels
        and 2
        ld a,99h
        ld c,22h
        jr z,tl_m1
        ld a,22h
        ld c,99h
tl_m1:  ld (hl),a
        inc hl
        ld (hl),c
        inc hl
        ld (hl),a
        inc hl
        ld (hl),c
        inc hl
        ret
tl_g:   ld a,(gl_l)
        or a
        jr z,tl_fr
        cp 7
        jr z,tl_7
        cp 1
        jr z,tl_bk
        cp 6
        jr z,tl_bk
        cp 4
        ld a,e
        jr nc,tl_lo
        rrca
        rrca
        rrca
        rrca
tl_lo:  ld c,a
        ld b,4
tl_b:   ld a,22h
        bit 3,c
        jr z,tl_b1
        ld a,11h
tl_b1:  ld (hl),a
        inc hl
        sla c
        djnz tl_b
        ret
tl_fr:  ld a,(glay)
        or a
        ld a,44h
        jr z,tl_4x
        ld a,33h
        jr tl_4x
tl_7:   ld a,(glay)
        or a
        ld a,44h
        jr z,tl_4x
        xor a
        jr tl_4x
tl_bk:  ld a,d
        add a,5
        ld c,a
        add a,a
        add a,a
        add a,a
        add a,a
        or c
tl_4x:  ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ret

names:                          ; A = the mode: 0 A's picture 1, 1 A's grid, 2 B's blank, 3 B's grid from row (gbase);
        ld (nmode),a            ; layer A's table at 7C000h, B's at 7E000h, 64 rows of 64 names
        cp 2
        ld hl,0C000h
        jr c,nm_0
        ld hl,0E000h
nm_0:   ld a,7
        call wadr
        ld c,0
nm_1:   push bc
        ld a,c
        call nmrow
        ld hl,LNB
        ld bc,128*256+VP0
        otir
        pop bc
        inc c
        ld a,c
        cp 64
        jr c,nm_1
        ret
nmrow:  ld c,a                  ; A = the row: LNB = its names
        ld a,(nmode)
        or a
        jr nz,nr_1
        ld a,c                  ; A's picture 1: rows 36-62 = pattern rows 0-26 (SCAY 292)
        sub 36
        jr c,nr_z
        cp 27
        jr c,nr_seq
nr_z:   ld de,0
        jr nr_fill
nr_1:   dec a
        jr nz,nr_2
        ld a,c                  ; A's grid: rows 59-62 = pattern rows 0, 8, 16, 21 (screen lines 180-211); rows 36-58
        cp 63                   ; A's blank (B shows); the rest A's marker
        jr nc,nr_1m
        cp 59
        jr c,nr_1a
        sub 59
        ld e,a
        ld d,0
        ld hl,agrows
        add hl,de
        ld a,(hl)
        jr nr_seq
nr_1a:  cp 36
        jr c,nr_1m
        ld de,704
        jr nr_fill
nr_1m:  ld de,705
        jr nr_fill
nr_2:   dec a
        jr nz,nr_3
nr_b0:  ld de,705               ; B's blank
        jr nr_fill
nr_3:   ld a,(gbase)            ; B's grid: row gbase - 1 blank, gbase to gbase + 21 = pattern rows 0-21; the rest
        dec a                   ; B's marker
        cp c
        jr z,nr_b0
        inc a
        ld b,a
        ld a,c
        sub b
        jr c,nr_3m
        cp 22
        jr c,nr_seq
nr_3m:  ld de,704
nr_fill:
        ld hl,LNB
        ld b,64
nf_1:   ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        djnz nf_1
        ret
nr_seq: ld l,a                  ; A = a pattern row k: the names k x 32 + (column and 31)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ex de,hl
        ld hl,LNB
        ld b,64
        ld c,0
ns_1:   ld a,c
        and 31
        or e
        ld (hl),a
        inc hl
        ld (hl),d
        inc hl
        inc c
        djnz ns_1
        ret
agrows: db 0,8,16,21

scby:   ld a,21                 ; HL = layer B's scroll Y (R#21, R#22: bit 0 = its bit 8)
        out (VP4),a
        ld a,l
        out (VP3),a
        ld a,h
        out (VP3),a
        ret

pic_band:                       ; picture 1: the bands' picture (layer A), B blank, SCBY 36
        call irq_off
        call disp_off
        call pal_band
        call pal_up
        call up_aband
        xor a
        call names
        ld a,2
        call names
        ld hl,36
        call scby
        jp disp_on
pic_grid:                       ; A = 0: set-up (a), B's names at rows 4-30 (the grid from row 5), SCBY 36; 1: (b),
        ld (gmode),a            ; rows 36-62 (from row 37), SCBY 292. Layer A as the game keeps it (rows 36-62, SCAY 292)
        call irq_off
        call disp_off
        call pal_grid
        call pal_up
        call up_agrid
        ld a,1
        call names
        ld a,(gmode)
        or a
        ld a,5
        ld hl,36
        jr z,pg_1
        ld a,37
        ld hl,292
pg_1:   ld (gbase),a
        push hl
        ld a,3
        call names
        pop hl
        call scby
        jp disp_on

; --- 3: the bands (the game's line work: v9r.asm v9_irq, swap, bandw, set_il) from an IM 2 routine
set_il: push af                 ; R#10 = A, R#11 = 0
        ld a,10
        out (VP4),a
        pop af
        out (VP3),a
        xor a
        out (VP3),a
        ret
swap:   ld b,(hl)               ; (v9r.asm) HL = runs: their count, then each R#14, 3n, the bytes; by OTIR
        inc hl
        ld a,b
        or a
        ret z
sw_1:   push bc
        ld a,14
        out (VP4),a
        ld a,(hl)
        inc hl
        out (VP3),a
        ld b,(hl)
        inc hl
        ld c,VP1
        otir
        pop bc
        djnz sw_1
        ret
bandw:  ld b,(hl)               ; (v9r.asm, TM2A/TM2D) an entry in each line's horizontal blank: HR 0 (the picture),
        inc hl                  ; HR 1 (its end), 3 loops past the right border, 3 bytes by OUTI; the waits capped (64
bw_run: push bc                 ; reads): past a cap the band is left for this picture. (the probe) after the third
        ld a,14                 ; byte P#5 read: HR 0 counted (bwout), each entry counted (bwn), a cap (bwmiss)
        out (VP4),a
        ld a,(hl)
        inc hl
        out (VP3),a
        ld d,(hl)
        inc hl
        ld c,VP1
bw_ln:  ld a,d
        sub 3
        ld d,a
        ld e,64
        ld b,e
bw_w0:  in a,(VP5)
        and 20h
        jr z,bw_w1
        dec e
        jr nz,bw_w0
bw_w1:  in a,(VP5)
        and 20h
        jr nz,bw_w2
        djnz bw_w1
        pop bc
        ld b,0
        push hl
        ld hl,(bwmiss)
        inc hl
        ld (bwmiss),hl
        pop hl
        ret
bw_w2:  ld a,3
bw_d:   dec a
        jr nz,bw_d
        outi
        outi
        outi
        in a,(VP5)
        and 20h
        jr nz,bw_ok
        push hl
        ld hl,(bwout)
        inc hl
        ld (bwout),hl
        pop hl
bw_ok:  push hl
        ld hl,(bwn)
        inc hl
        ld (bwn),hl
        pop hl
        ld a,d
        or a
        jr nz,bw_ln
        pop bc
        djnz bw_run
        ret

sw_blank:                       ; line 227 (VR 1): bank 1's 17-31 back to the top's colours (dark), 31 white
        db 1, 17*4, 45
        db 10,0,0, 0,10,0, 0,0,12, 10,10,0, 0,10,10, 10,0,10, 8,8,8, 10,5,0
        db 8,0,0, 0,8,0, 0,0,10, 8,8,0, 0,8,8, 8,0,8, 31,31,31
sw_mid: db 2, 17*4, 12          ; line 27: 17-24 bright (two runs, as the game's bands)
        db 31,0,0, 0,31,0, 0,8,31, 31,31,0
        db 21*4, 12
        db 0,31,31, 31,0,31, 24,24,24, 31,16,0
sw_lt:  db 1, 25*4, 9           ; line 55 (the traffic light's line): 25-27 pale
        db 31,20,20, 20,31,20, 20,20,31
sw_car: db 1, 28*4, 9           ; line 119 (the police car's): 28-30 pale
        db 31,31,16, 16,31,31, 31,16,31
sw_low: db 2, 17*4, 12          ; line 183 (the bottom band): 17-24 other bright colours
        db 16,31,0, 0,16,31, 31,0,16, 16,0,31
        db 21*4, 12
        db 31,24,0, 0,31,16, 31,31,31, 16,16,31

irq_on: di                      ; the V9958's frame interrupt off (only the V9990's come); IM 2 through IM2T to irq;
        ld a,(RG1SAV)           ; v9_round's: the blank's line (227) first, R#12 0, the flags cleared, R#9 IEV and IEH
        and 0DFh
        out (99h),a
        ld a,81h
        out (99h),a
        in a,(99h)
        ld hl,IM2T
        ld de,IM2T+1
        ld bc,256
        ld (hl),0EDh
        ldir
        ld a,0C3h
        ld (IM2J),a
        ld hl,irq
        ld (IM2J+1),hl
        ld a,IM2T/256
        ld i,a
        im 2
        xor a
        ld (hud_st),a
        ld (vi_seen),a
        ld a,227
        call set_il
        ld a,12
        out (VP4),a
        xor a
        out (VP3),a
        ld a,7
        out (VP6),a
        ld a,9
        out (VP4),a
        ld a,3
        out (VP3),a
        ei
        ret
irq_off:
        di
        jp v9_stop

irq:    push af                 ; (v9r.asm v9_irq's line work) the entry's time first
        push bc
        push de
        push hl
        call tread
        ld (t_ent),hl
        in a,(VP6)
        ld b,a
        and 3
        jr nz,iq_0
        in a,(99h)              ; no V9990 flag: the V9958's status read (its flag cleared), counted
        ld hl,(spur)
        inc hl
        ld (spur),hl
        jp iq_x
iq_0:   bit 1,b
        jp z,iq_v
        push bc
        ld a,2                  ; HI, acknowledged first
        out (VP6),a
        ld a,(hud_st)
        inc a
        ld (hud_st),a
        dec a
        cp 5
        jr c,iq_1
        ld hl,(bxhi)
        inc hl
        ld (bxhi),hl
        jr iq_h
iq_1:   push af
        call lat
        pop af
        or a
        jr nz,iq_2
        ld a,27                 ; line 227 (the vertical blank): the next band's line; the blank's runs when VR shows it
        call set_il
        in a,(VP5)
        and 40h
        ld hl,sw_blank
        jr nz,iq_sw
        ld hl,(nvr)
        inc hl
        ld (nvr),hl
        jr iq_h
iq_sw:  call swap
        jr iq_h
iq_2:   dec a
        jr nz,iq_3
        ld a,55                 ; line 27: the top band's colours give way, the light's line next
        call set_il
        ld hl,sw_mid
        jr iq_bw
iq_3:   dec a
        jr nz,iq_4
        ld a,119                ; line 55: the light's entries, the car's line next
        call set_il
        ld hl,sw_lt
        jr iq_bw
iq_4:   dec a
        jr nz,iq_5
        ld a,183                ; line 119: the car's entries, the bottom band next
        call set_il
        ld hl,sw_car
        jr iq_bw
iq_5:   ld hl,sw_low            ; line 183: the bottom band
iq_bw:  call bandw
iq_h:   pop bc
iq_v:   bit 0,b
        jr z,iq_x
        ld a,1                  ; VI: the display's end
        out (VP6),a
        ld a,(hud_st)
        ld c,a
        xor a
        ld (hud_st),a
        ld a,227
        call set_il
        ld hl,(t_ent)
        ld de,(t_vi)
        ld (t_vi),hl
        ld a,(vi_seen)
        or a
        ld a,1
        ld (vi_seen),a
        jr z,iq_x               ; the first VI: the clock's start only
        or a
        sbc hl,de               ; the frame's counts: the shortest kept
        ex de,hl
        ld hl,(fmin)
        or a
        sbc hl,de
        jr c,iq_v1
        ld (fmin),de
iq_v1:  ld a,(calib)
        or a
        jr nz,iq_x
        ld hl,(nframes)
        inc hl
        ld (nframes),hl
        ld a,5                  ; the frame's line interrupts that never came
        sub c
        jr z,iq_x
        jr c,iq_x
        ld e,a
        ld d,0
        ld hl,(nomiss)
        add hl,de
        ld (nomiss),hl
iq_x:   pop hl
        pop de
        pop bc
        pop af
        ei
        reti
lat:    ld c,a                  ; A = the line interrupt (0-4: 227, 27, 55, 119, 183): its time after VI against the
        ld a,(vi_seen)          ; earliest (the calibration second keeps the earliest; then each counted, late by 1, 2,
        or a                    ; 3 or more lines of 16.3 counts; an earlier one becomes the earliest)
        ret z
        ld hl,(t_ent)
        ld de,(t_vi)
        or a
        sbc hl,de
        ex de,hl
        ld a,c
        add a,a
        ld l,a
        ld h,0
        ld bc,bmin
        add hl,bc
        ld a,(calib)
        or a
        jr z,lt_1
        ld c,(hl)
        inc hl
        ld b,(hl)
        ex de,hl
        or a
        sbc hl,bc
        ret nc
        add hl,bc
        ex de,hl
        ld (hl),d
        dec hl
        ld (hl),e
        ret
lt_1:   push hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        ex de,hl
        or a
        sbc hl,bc
        pop de
        jr nc,lt_2
        add hl,bc
        ex de,hl
        ld (hl),e
        inc hl
        ld (hl),d
        jr lt_on
lt_2:   push hl
        ld de,(latemax)
        or a
        sbc hl,de
        pop hl
        jr c,lt_3
        ld (latemax),hl
lt_3:   ld a,h
        or a
        jr nz,lt_l3
        ld a,l
        cp 17
        jr c,lt_on
        cp 33
        jr c,lt_l1
        cp 49
        jr c,lt_l2
lt_l3:  ld hl,late3
        jr lt_inc
lt_l2:  ld hl,late2
        jr lt_inc
lt_l1:  ld hl,late1
lt_inc: inc (hl)
        ret nz
        inc hl
        inc (hl)
        ret
lt_on:  ld hl,(nhi)
        inc hl
        ld (nhi),hl
        ret

b_test: call prog_step          ; picture 1 with the bands: a second's calibration, then 10 s counted
        call pic_band
        ld hl,bmin
        ld b,10
bt_0:   ld (hl),0FFh
        inc hl
        djnz bt_0
        ld hl,0FFFFh
        ld (fmin),hl
        ld a,1
        ld (calib),a
        call irq_on
        call win_start
bt_1:   call win_tick
        jr nz,bt_1
        xor a
        ld (calib),a
        di                      ; the bands' counts from here (the calibration second's left out)
        ld hl,bwmiss
        ld b,14
bt_z:   ld (hl),0
        inc hl
        djnz bt_z
        ei
        ld b,10
bt_2:   push bc
        call win_start
bt_3:   call win_tick
        jr nz,bt_3
        pop bc
        djnz bt_2
        jp irq_off

; --- after the summary: the V9990's pictures in turn, forever (8 s, 6 s, 6 s), the turbo R's line 21 naming each
t3:     ld a,1
        call t3_pic
        ld a,2
        call t3_pic
        ld a,3
        call t3_pic
        jr t3
t3_pic: ld (pic),a
        call irq_off
        ld hl,TXB+20*80
        ld de,TXB+20*80+1
        ld bc,79
        ld (hl),' '
        ldir
        ld de,1400h
        call tx_at
        ld a,(pic)
        dec a
        ld hl,t_pic
        call tx_pick
        ld hl,TXB+20*80
        ld de,20*80
        ld bc,80
        call tx_blit
        ld a,(pic)
        dec a
        jr nz,tp_1
        call pic_band
        call irq_on
        ld b,8
        jr tp_w
tp_1:   dec a
        call pic_grid
        ld b,6
tp_w:   push bc
        call win_start
tp_w1:  call win_tick
        jr nz,tp_w1
        pop bc
        djnz tp_w
        ret

win_start:                      ; (PR2) a second: 255,682 counts of the system timer
        xor a
        ld hl,tacc
        ld b,6
ws_1:   ld (hl),a
        inc hl
        djnz ws_1
        in a,(0E6h)
        ld (tlast),a
        ret
win_tick:                       ; NZ while the second runs (or until 2^21 turns)
        push hl
        push bc
        in a,(0E6h)
        ld hl,tlast
        ld b,a
        sub (hl)
        ld (hl),b
        ld hl,tacc
        add a,(hl)
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,0
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,0
        ld (hl),a
        cp 3
        jr c,wt_1
        jr nz,wt_e
        dec hl
        ld a,(hl)
        cp 0E6h
        jr c,wt_1
        jr nz,wt_e
        dec hl
        ld a,(hl)
        cp 0C2h
        jr nc,wt_e
wt_1:   ld hl,itc
        inc (hl)
        jr nz,wt_2
        inc hl
        inc (hl)
        jr nz,wt_2
        inc hl
        inc (hl)
        ld a,(hl)
        cp 20h
        jr nc,wt_e
wt_2:   pop bc
        pop hl
        or 1
        ret
wt_e:   pop bc
        pop hl
        xor a
        ret

        include "p4_opl.asm"
        include "p4_text.asm"
pl_last:
