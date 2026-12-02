; msx/probe3/p3_ram.asm: ROBOCOP V9990 PROBE PR3 (2026-12-02): the code that runs from RAM at C000h. The 16 KiB ROM
; (msx/probe3/probe3.asm: PR2's header and loader) copies it there and jumps to it. Built by `make probe3`.
;
; Why (build/archive/pr3/BRIEF_pr3.md): a tester's FPGA V9990 shows the edition's title with the right shapes but wrong,
; flickering colours, and PR2 (msx/probe/) found the palette wrong when written fast and read back slowly (67 of 192
; bytes) and when written slowly and read back fast (64), and no OPL4 at C4h. PR3 tells the hypotheses apart:
; - T1, the palette against the picture's timing, in P1 (R#6 05h, R#13 01h: the play) and in B1 at 4 bits (R#6 81h,
;   R#13 00h: the title and the front), the display on. 192 bytes by the R800's OTIR (a) in the vertical blank (from
;   the line interrupt at line 227, below the picture), (b) in the middle of the picture (from line 60), (c) with the
;   display off (R#8's DISP 0). Each read back one byte every ~8 us in the blank (two halves, each from line 227);
;   (a)'s data also in the middle of the picture (from line 60), (c)'s also with the display off. (d) the front's own
;   way (msx/v9k/v9front.asm fv_ent: R#14 for each entry, then its 3 bytes about 5 us apart) in the middle of the
;   picture, read back in the blank. The wrong bytes are counted by component (R, G, B; 5 bits). The pointer's step: 11h-18h written from entry 0's R by auto-increment,
;   entries 0-2 read back each through its own R#14 (the datasheet's step skips component 3: 11 12 13, 14 15 16,
;   17 18 00), then 8 reads by auto-increment from entry 0 (11-18).
; - T2, the play's own swap: 45 bytes (entries 17-31) by OTIR at line 192's interrupt, as msx/v9k/v9r.asm's bottom
;   band, read back in the blank.
; - T3, after the summary, forever: the V9990 shows picture 1 (B1 at 4 bits with the front's registers, R#13 00h: 16
;   vertical bars of the pixel values 0-15) and picture 2 (P1, the same bars on layer A, R#13 01h), 5 s each. The bank
;   that the mode should use holds 16 clearly different colours, the others one colour each (red, green, blue), so a
;   photo of the V9990's screen tells which bank the board looks up. The turbo R's screen says which picture is on.
; - T4, the OPL4 (msx/probe3/p3_opl.asm): raw reads of C4h-C7h and 7Eh-7Fh at the start, before any write, and again on
;   the R800; the reference game's way (build/archive/tm1/tm1.md); the edition's own detection (msx/opl4/player.asm).
; Every wait has a deadline (a timeout is a result). Memory: this code at C000h-DFFFh; the variables at E000h; the
; buffers at E400h; the text at E600h; the stack below F000h.

CHGCPU:     equ 0180h
GETCPU:     equ 0183h
INITXT:     equ 006Ch
MSXVER:     equ 002Dh
LINL40:     equ 0F3AEh
CNSDFG:     equ 0F3DEh
FORCLR:     equ 0F3E9h
BAKCLR:     equ 0F3EAh
BDRCLR:     equ 0F3EBh
NAMBAS:     equ 0F922h

VP0:        equ 60h             ; the V9990's VRAM data
VP1:        equ 61h             ; palette data
VP3:        equ 63h             ; register data
VP4:        equ 64h             ; register select
VP6:        equ 66h             ; interrupt flags: bit 0 VI, bit 1 HI (1 written clears)
VP7:        equ 67h             ; system control: bit 1 SRS

VARS:       equ 0E000h
PATB:       equ 0E400h          ; 192: what is written to the palette
RDB:        equ 0E4C0h          ; 192: what is read back
LNB:        equ 0E580h          ; 128: a line of VRAM
TXB:        equ 0E600h          ; 80 x 24
STACK:      equ 0F000h

IOD:        equ 8               ; between the probe's own register accesses
RDLY:       equ 7               ; the slow read's delay (about 8 us a byte on the R800; 11 gave 10 us in openMSX)
IL_LOW:     equ 227             ; the line interrupt below the picture (as the reference game's palette uploads)
IL_MID:     equ 60              ; in the middle of the picture
IL_SWAP:    equ 192             ; the play's bottom band (msx/v9k/v9r.asm)

slotid:     equ VARS+0          ; (the loader's) the probe's slot, F000SSPP
msxver:     equ VARS+1
cpu0:       equ VARS+2          ; GETCPU at start (FFh: not a turbo R)
istr:       equ VARS+3          ; 1: a turbo R (CHGCPU used)
isr8:       equ VARS+4          ; 1: the R800 confirmed
r8cnt:      equ VARS+5          ; system timer counts of 256 DJNZ
tmok:       equ VARS+6          ; 1: the system timer counts
v9ok:       equ VARS+7
vszn:       equ VARS+8          ; VRAM signatures read back right (4: 512 KiB)
stepn:      equ VARS+9
hs_to:      equ VARS+10         ; line waits that timed out
cur_md:     equ VARS+11         ; T1's mode: 0 P1, 1 B1
r8on:       equ VARS+12         ; R#8 with the display on in that mode
pic:        equ VARS+13         ; T3: the picture on the V9990 (1, 2)
md_n:       equ VARS+14
md_r8:      equ VARS+15
tlast:      equ VARS+16
tacc:       equ VARS+17         ; 3: a window's timer counts
itc:        equ VARS+20         ; 3: a window's turns
curp:       equ VARS+24
t0:         equ VARS+26
hs_t:       equ VARS+28
pw_t:       equ VARS+30         ; the last OTIR's counts
rs_t:       equ VARS+32         ; the last slow read's counts
otir_t:     equ VARS+34         ; P1 (a)'s OTIR, counts
rd_t:       equ VARS+36         ; P1's 192 reads in the middle of the picture, counts
vdta:       equ VARS+50         ; the detection's two VRAM bytes read back
vdtb:       equ VARS+51
vsz:        equ VARS+52         ; 4: the signatures read back
rcode:      equ VARS+60         ; 4: the result code, bit 0 first (where tools/probe/pr1render.py reads it)
decbuf:     equ VARS+44         ; 6
res1:       equ VARS+64         ; 36: T1, mode x 18 + case x 3: R, G, B
ptrw:       equ VARS+100         ; 18: the pointer test, entries 0-2 each through its R#14, mode x 9
ptrr:       equ VARS+118        ; 16: the pointer test, 8 reads by auto-increment, mode x 8
res2:       equ VARS+134        ; 3: T2
raw0:       equ VARS+138        ; 18: T4, C4h-C7h, 7Eh, 7Fh read 3 times each at the start
raw1:       equ VARS+156        ; 18: the same on the R800
ref_st:     equ VARS+174        ; T4, the reference game's way: C4h's first read
ref_id:     equ VARS+175        ; the wave part's register 2
ref_to:     equ VARS+176        ; its polls that timed out
ref_pol:    equ VARS+178        ; 2: its longest poll
ref_mem:    equ VARS+180        ; 5: the wave memory read back
g_st:       equ VARS+185        ; T4, the game's way: C4h
g_why:      equ VARS+186        ; 0 found; 1 C4h FFh, 2 BUSY or LD held, 3 flags set, 4 no C0h after timer 1, 5 ID
g_flg:      equ VARS+187        ; the status's bits 7-5 after the flags' reset
g_t1:       equ VARS+188        ; the status's bits 7-5 after timer 1
g_id:       equ VARS+189        ; the wave part's register 2
ref_ok:     equ VARS+190        ; 1: the reference's way finds an OPL4
mem_ok:     equ VARS+191        ; 1: the wave memory read back right
mdbuf:      equ VARS+192        ; 24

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
        ld hl,raw0              ; T4's raw reads first: no write to any port before them
        call opl_raw
        call mach
        call opl_t
        call v9_det
        ld a,(v9ok)
        or a
        call nz,v9_tests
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
twait:                          ; HL = system timer counts (3.911 us each) to wait; at most 65,536 turns
        push hl
        call tread
        ld (t0),hl
        pop de
        ld bc,0
tw_1:   push de
        push bc
        call tread
        ld bc,(t0)
        or a
        sbc hl,bc
        pop bc
        pop de
        or a
        sbc hl,de
        ret nc
        dec bc
        ld a,b
        or c
        jr nz,tw_1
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

v9_det:                         ; (PR2) found by VRAM read-back (55h, AAh at 0), as the game since test ROM 20
        call vwa0
        ld a,55h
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

vsize:                          ; (PR2) signatures at 70000h, 50000h, 30000h, 10000h, read back from 10000h up
        ld hl,vs_w
        ld b,4
vz_1:   push bc
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        push hl
        push de
        ld hl,0
        call vwa
        pop de
        ld a,e
        out (VP0),a
        call iod
        pop hl
        pop bc
        djnz vz_1
        ld hl,vs_r
        ld de,vsz
        ld b,4
vz_2:   push bc
        push de
        ld a,(hl)
        inc hl
        push hl
        ld hl,0
        call vra
        in a,(VP0)
        call iod
        pop hl
        pop de
        ld (de),a
        inc de
        pop bc
        djnz vz_2
        ld hl,vsz
        ld de,vs_x
        ld bc,4*256
vz_3:   ld a,(de)
        cp (hl)
        jr nz,vz_4
        inc c
vz_4:   inc hl
        inc de
        djnz vz_3
        ld a,c
        ld (vszn),a
        ret
vs_w:   db 7,77h, 5,55h, 3,33h, 1,11h
vs_r:   db 1,3,5,7
vs_x:   db 11h,33h,55h,77h

; the modes: the count, then R#6 on (R#8 replaced by the caller's)
md_p1:  db 23, 05h,0,02h,0,0,0,0,1,0,0,0,24h,01h,0,0,24h,01h,0,0,0Ch,0,0,0  ; play: msx/v9k/v9r.asm rg_p1
md_b4:  db 19, 81h,00h,42h,0,0,0,0,00h,0,00h,0,00h,40h,0,0,0,0,0,0          ; title, front: v9front.asm fv_rg
md_t3p: db 23, 05h,0,02h,0,0,0,0,1,0,10h,0,0,0,0,0,0,0,0,0,0Ch,0,0,0       ; T3's P1: the play's, scrolls 0, R#15 10h

set_mode:                       ; (PR2) HL = a mode's table, A = R#8: one auto-increment run from R#6 by OTIR
        ld (md_r8),a
        ld a,(hl)
        ld (md_n),a
        inc hl
        ld de,mdbuf
        ld c,a
        ld b,0
        ldir
        ld a,(md_r8)
        ld (mdbuf+2),a
        ld a,6
        out (VP4),a
        call iod
        ld hl,mdbuf
        ld a,(md_n)
        ld b,a
        ld c,VP3
        otir
        jp iod

; --- the line interrupt's flag as the clock (the interrupts off, R#9 0: the flag is polled)
hsync:                          ; A = a line (0-255): back at the start of that line, or after 47 ms (hs_to counted)
        ld e,a
        ld a,10
        call wr_reg
        ld a,11
        ld e,0
        call wr_reg
        ld a,2
        out (VP6),a             ; HI's flag cleared
        call tread
        ld (hs_t),hl
        ld bc,0                 ; and the loop's own cap: 65,536 turns
hy_1:   in a,(VP6)
        and 2
        ret nz
        push bc
        call tread
        ld de,(hs_t)
        or a
        sbc hl,de
        ld de,12000             ; 47 ms: about three frames
        or a
        sbc hl,de
        pop bc
        jr nc,hy_2
        dec bc
        ld a,b
        or c
        jr nz,hy_1
hy_2:   ld hl,hs_to
        inc (hl)
        ret

; --- T1, T2: the palette
v9_tests:
        call prog_step
        ld hl,md_p1
        ld a,82h
        call set_mode
        call vsize
        xor a
        call t1_mode
        ld a,1
        call t1_mode
        jp t2

md_on:  ld a,(cur_md)           ; T1's mode with the display on: P1 as the play, or B1 at 4 bits as the front
        or a
        ld hl,md_p1
        ld a,82h
        jr z,mo_1
        ld hl,md_b4
        ld a,0C2h
mo_1:   ld (r8on),a
        jp set_mode
disp_off:
        ld a,(r8on)
        and 7Fh
        jr dp_1
disp_on:
        ld a,(r8on)
dp_1:   ld e,a
        ld a,8
        call wr_reg
        ld hl,10000             ; 39 ms: two frames and more, so that the change has taken effect
        jp twait

t1_mode:                        ; A = the mode (0 P1, 1 B1)
        ld (cur_md),a
        call md_on
        call prog_step
        call ptr_t
        ld a,11h                ; (a) written in the blank (from line 227), read back in the blank
        call pgen
        ld a,IL_LOW
        call hsync
        call pal_w
        ld a,(cur_md)
        or a
        jr nz,t1_1
        ld hl,(pw_t)
        ld (otir_t),hl
t1_1:   call rd_blank
        xor a
        call t1_res
        ld a,IL_MID             ; (a)'s data read back in the middle of the picture (from line 60)
        call hsync
        call rd_all
        ld a,(cur_md)
        or a
        jr nz,t1_2
        ld hl,(rs_t)
        ld (rd_t),hl
t1_2:   ld a,1
        call t1_res
        ld a,5Ah                ; (b) written in the middle of the picture (from line 60), read back in the blank
        call pgen
        ld a,IL_MID
        call hsync
        call pal_w
        call rd_blank
        ld a,2
        call t1_res
        ld a,0A3h               ; (c) written with the display off, read back in the blank (the display on)
        call pgen
        call disp_off
        call pal_w
        call disp_on
        call rd_blank
        ld a,3
        call t1_res
        ld a,3Ch                ; (c) written and read back with the display off
        call pgen
        call disp_off
        call pal_w
        call rd_all
        call disp_on
        ld a,4
        call t1_res
        ld a,0C5h               ; (d) the front's way, in the middle of the picture (from line 60), read back in the blank
        call pgen
        ld a,IL_MID
        call hsync
        call pal_e
        call rd_blank
        ld a,5
        jp t1_res
pal_e:  ld hl,PATB              ; the front's way (fv_ent): R#14 for each entry (64), then its 3 bytes, iod apart (~5 us)
        ld c,0
pe_1:   ld a,14
        out (VP4),a
        ld a,c
        out (VP3),a
        ld b,3
pe_2:   ld a,(hl)
        out (VP1),a
        inc hl
        call iod
        djnz pe_2
        ld a,c
        add a,4
        ld c,a
        jr nz,pe_1
        ret

pgen:                           ; A = a seed: PATB's 192 bytes, bits 7-3 of x = 5x + 1 (mod 256; no period of 32)
        ld hl,PATB
        ld b,192
pg_1:   ld c,a
        add a,a
        add a,a
        add a,c
        inc a
        ld c,a
        rrca
        rrca
        rrca
        and 1Fh
        ld (hl),a
        inc hl
        ld a,c
        djnz pg_1
        ret

pal_w:                          ; PATB's 192 bytes from entry 0's R by the R800's OTIR (the game's way): pw_t its counts
        ld a,14
        ld e,0
        call wr_reg
        call tread
        ld (t0),hl
        ld hl,PATB
        ld bc,192*256+VP1
        otir
        call tread
        ld de,(t0)
        or a
        sbc hl,de
        ld (pw_t),hl
        ret

rd_blank:                       ; 192 bytes read back in the blank: entries 0-31 from line 227, 32-63 from the next
        ld a,IL_LOW
        call hsync
        xor a
        ld hl,RDB
        ld b,96
        call rd_slow
        ld a,IL_LOW
        call hsync
        ld a,80h                ; entry 32's R
        ld hl,RDB+96
        ld b,96
        jr rd_slow
rd_all: xor a                   ; 192 bytes read back from entry 0, now
        ld hl,RDB
        ld b,192
rd_slow:                        ; A = R#14, HL = the buffer, B = the bytes: one read every ~8 us; rs_t its counts
        push hl
        push bc
        ld e,a
        ld a,14
        call wr_reg
        call tread
        ld (t0),hl
        pop bc
        pop hl
rs_1:   in a,(VP1)
        ld (hl),a
        inc hl
        ld a,RDLY
rs_2:   dec a
        jr nz,rs_2
        djnz rs_1
        call tread
        ld de,(t0)
        or a
        sbc hl,de
        ld (rs_t),hl
        ret

t1_res:                         ; A = the case: PATB against RDB into res1 + mode x 18 + case x 3
        ld c,a
        add a,a
        add a,c
        ld c,a
        ld a,(cur_md)
        ld b,a
        add a,a
        add a,a
        add a,a
        add a,b
        add a,a
        add a,c
        ld e,a
        ld d,0
        ld ix,res1
        add ix,de
        ld hl,PATB
        ld de,RDB
        ld b,64
cmp3:                           ; B entries at HL (written) against DE (read): IX's 3 counters, R, G, B (5 bits)
        ld (ix+0),0
        ld (ix+1),0
        ld (ix+2),0
cq_1:   ld a,(de)
        xor (hl)
        and 1Fh
        jr z,cq_2
        inc (ix+0)
cq_2:   inc hl
        inc de
        ld a,(de)
        xor (hl)
        and 1Fh
        jr z,cq_3
        inc (ix+1)
cq_3:   inc hl
        inc de
        ld a,(de)
        xor (hl)
        and 1Fh
        jr z,cq_4
        inc (ix+2)
cq_4:   inc hl
        inc de
        djnz cq_1
        ret

ptr_t:                          ; the pointer's step, in the blank: entries 0-2 to 0 (each through its own R#14), 11h-18h
        ld ix,ptrw              ; from entry 0's R by auto-increment; read back through each R#14, then 8 in a row
        ld iy,ptrr
        ld a,(cur_md)
        or a
        jr z,pq_0
        ld ix,ptrw+9
        ld iy,ptrr+8
pq_0:   ld a,IL_LOW
        call hsync
        ld hl,pt_pos
        ld b,9
pq_1:   push bc
        push hl
        ld e,(hl)
        ld a,14
        call wr_reg
        xor a
        out (VP1),a
        call iod
        pop hl
        inc hl
        pop bc
        djnz pq_1
        ld a,14
        ld e,0
        call wr_reg
        ld a,11h
        ld b,8
pq_2:   out (VP1),a
        call iod
        inc a
        djnz pq_2
        ld hl,pt_pos
        ld b,9
pq_3:   push bc
        push hl
        ld e,(hl)
        ld a,14
        call wr_reg
        in a,(VP1)
        ld (ix+0),a
        inc ix
        call iod
        pop hl
        inc hl
        pop bc
        djnz pq_3
        ld a,14
        ld e,0
        call wr_reg
        ld b,8
pq_4:   in a,(VP1)
        ld (iy+0),a
        inc iy
        call iod
        djnz pq_4
        ret
pt_pos: db 0,1,2,4,5,6,8,9,10   ; R#14 = entry x 4 + component
pt_xw:  db 11h,12h,13h,14h,15h,16h,17h,18h,00h
pt_xr:  db 11h,12h,13h,14h,15h,16h,17h,18h
ptr_chk:                        ; NZ when a pointer test differs from the datasheet's step
        ld hl,ptrw
        ld de,pt_xw
        ld b,9
        call pk_cmp
        ret nz
        ld hl,ptrw+9
        ld de,pt_xw
        ld b,9
        call pk_cmp
        ret nz
        ld hl,ptrr
        ld de,pt_xr
        ld b,8
        call pk_cmp
        ret nz
        ld hl,ptrr+8
        ld de,pt_xr
        ld b,8
pk_cmp: ld a,(de)               ; B bytes at HL against DE's (5 bits): NZ when one differs
        xor (hl)
        and 1Fh
        ret nz
        inc hl
        inc de
        djnz pk_cmp
        ret

t2:                             ; T2: the play's bottom band: 45 bytes (entries 17-31) by OTIR at line 192, P1
        call prog_step
        xor a
        ld (cur_md),a
        call md_on
        ld a,77h
        call pgen
        ld a,IL_SWAP
        call hsync
        ld a,14
        ld e,44h                ; entry 17's R (layer A's bank with R#13 01h)
        call wr_reg
        ld hl,PATB
        ld bc,45*256+VP1
        otir
        ld a,IL_LOW
        call hsync
        ld a,44h
        ld hl,RDB
        ld b,45
        call rd_slow
        ld ix,res2
        ld hl,PATB
        ld de,RDB
        ld b,15
        jp cmp3

; --- T3: the V9990's two test pictures, forever (5 s each)
t3:     ld a,1
        call t3_pic
        ld a,2
        call t3_pic
        jr t3
t3_pic: ld (pic),a
        ld hl,TXB+20*80         ; the turbo R's line 20: which picture is on
        ld de,TXB+20*80+1
        ld bc,79
        ld (hl),' '
        ldir
        ld de,1400h
        call tx_at
        ld a,(pic)
        dec a
        ld hl,s_pic1
        jr z,tp_0
        ld hl,s_pic2
tp_0:   call tx_str
        ld hl,TXB+20*80
        ld de,20*80
        ld bc,80
        call tx_blit
        ld a,(pic)
        dec a
        jr nz,tp_2
        ld hl,md_b4             ; picture 1: B1 at 4 bits with the front's registers (R#13 00h), the display on
        ld a,0C2h
        call set_mode
        ld a,8                  ; 212 lines of 128 bytes: 16 bars of 16 pixels, values 0-15
        call mk_ln
        call vwa0
        ld b,212
tp_1:   push bc
        ld hl,LNB
        ld bc,128*256+VP0
        otir
        pop bc
        djnz tp_1
        xor a                   ; bank 0: the 16 colours
        jr tp_5
tp_2:   ld hl,md_t3p            ; picture 2: P1 as the play (R#13 01h: layer A on bank 1), the sprites off
        ld a,0C2h
        call set_mode
        ld a,4                  ; layer A's patterns 0-15 (pattern row 0 at 00000h): 8 lines of 128 bytes
        call mk_ln
        call vwa0
        ld b,8
tp_3:   push bc
        ld hl,LNB
        ld bc,128*256+VP0
        otir
        pop bc
        djnz tp_3
        ld a,4                  ; layer B's pattern row 0 at 40000h: 0, transparent
        ld hl,0
        call vwa
        ld bc,1024
        call vz_out
        ld a,3                  ; the sprite table at 3FE00h: every sprite below the picture (Y E8h)
        ld hl,0FE00h
        call vwa
        ld b,128
tp_4:   ld a,0E8h
        out (VP0),a
        xor a
        out (VP0),a
        out (VP0),a
        out (VP0),a
        djnz tp_4
        call mk_nm              ; layer A's names at 7C000h (x / 2 in columns 0-31), then layer B's at 7E000h (0)
        ld a,7
        ld hl,0C000h
        call vwa
        ld b,64
tp_6:   push bc
        ld hl,LNB
        ld bc,128*256+VP0
        otir
        pop bc
        djnz tp_6
        ld bc,8192
        call vz_out
        ld a,1                  ; bank 1: the 16 colours
tp_5:   call mk_pal
        ld a,IL_LOW             ; the palette in the blank
        call hsync
        call pal_w
wait5:  ld b,5                  ; 5 s (win_tick's own cap if the timer stops)
w5_1:   push bc
        call win_start
w5_2:   call win_tick
        jr nz,w5_2
        pop bc
        djnz w5_1
        ret
vz_out: xor a                   ; BC zeros to the VRAM
        out (VP0),a
        dec bc
        ld a,b
        or c
        jr nz,vz_out
        ret
mk_ln:  ld e,a                  ; A = the bytes a bar (8 or 4): LNB = 16 bars (k x 11h), then 0 to its 128th byte
        ld hl,LNB
        ld b,128
ml_0:   ld (hl),0
        inc hl
        djnz ml_0
        ld hl,LNB
        ld d,0
        ld c,16
ml_1:   ld b,e
ml_2:   ld (hl),d
        inc hl
        djnz ml_2
        ld a,d
        add a,11h
        ld d,a
        dec c
        jr nz,ml_1
        ret
mk_nm:  ld hl,LNB               ; LNB = a row of 64 names (2 bytes each): x / 2 for x 0-31, 0 after
        ld c,0
mn_1:   ld a,c
        cp 32
        jr c,mn_2
        xor a
        jr mn_3
mn_2:   srl a
mn_3:   ld (hl),a
        inc hl
        ld (hl),0
        inc hl
        inc c
        ld a,c
        cp 64
        jr c,mn_1
        ret
mk_pal: ld (md_r8),a            ; A = the bank (0, 1) with the 16 colours: PATB = 64 entries; banks 0-1 otherwise red,
        ld de,PATB              ; bank 2 green, bank 3 blue
        ld c,0
mp_1:   ld a,(md_r8)
        cp c
        jr nz,mp_3
        ld hl,col16
        ld b,48
mp_2:   ld a,(hl)
        ld (de),a
        inc hl
        inc de
        djnz mp_2
        jr mp_5
mp_3:   ld a,c
        add a,a
        add a,c
        ld l,a
        ld h,0
        push de
        ld de,sol
        add hl,de
        pop de
        ld b,16
mp_4:   ld a,(hl)
        ld (de),a
        inc de
        inc hl
        ld a,(hl)
        ld (de),a
        inc de
        inc hl
        ld a,(hl)
        ld (de),a
        inc de
        dec hl
        dec hl
        djnz mp_4
mp_5:   inc c
        ld a,c
        cp 4
        jr c,mp_1
        ret
col16:  db 0,0,0, 31,31,31, 31,0,0, 0,31,0, 0,0,31, 31,31,0, 0,31,31, 31,0,31       ; black, white, red, green,
        db 16,16,16, 31,16,0, 31,18,24, 0,12,0, 0,0,12, 16,8,0, 12,20,31, 12,0,0      ; blue, ... grey, orange, pink
sol:    db 31,0,0, 31,0,0, 0,31,0, 0,0,31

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

        include "p3_opl.asm"
        include "p3_text.asm"
pl_last:
