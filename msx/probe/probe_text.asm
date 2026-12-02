; msx/probe/probe_text.asm (included by probe_ram.asm): the text in RAM (80 x 24 at TXB), the V9958's copy of it,
; the progress line and the summary.

tx_clear:
        ld hl,TXB
        ld de,TXB+1
        ld bc,1919
        ld (hl),' '
        ldir
        ret
tx_at:  ld l,d                  ; D = the row, E = the column
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l
        add hl,hl
        add hl,hl
        add hl,bc
        ld c,e
        ld b,0
        add hl,bc
        ld bc,TXB
        add hl,bc
        ld (curp),hl
        ret
tx_str: ld de,(curp)            ; HL = a string ending in 0
ts_1:   ld a,(hl)
        or a
        jr z,ts_2
        ld (de),a
        inc hl
        inc de
        jr ts_1
ts_2:   ld (curp),de
        ret
tx_ch:  push hl
        ld hl,(curp)
        ld (hl),a
        inc hl
        ld (curp),hl
        pop hl
        ret
tx_pick:                        ; A = an index into HL's table of strings
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp tx_str
tx_hex2:
        push af
        rrca
        rrca
        rrca
        rrca
        call th_1
        pop af
th_1:   and 0Fh
        add a,'0'
        cp '9'+1
        jr c,th_2
        add a,7
th_2:   jp tx_ch
tx_d1:  cp 10                   ; A as one digit (9 at most)
        jr c,td_0
        ld a,9
td_0:   add a,'0'
        jp tx_ch
tx_c3:  push hl                 ; HL, 999 at most, in 3 places
        ld de,1000
        or a
        sbc hl,de
        pop hl
        jr c,tc_1
        ld hl,999
tc_1:   ld b,3
tx_dec: push bc                 ; HL in decimal, right-aligned in B places (1-5)
        call fmt5
        pop bc
        ld a,5
        sub b
        ld e,a
        ld d,0
        ld hl,decbuf
        add hl,de
td_1:   ld a,(hl)
        call tx_ch
        inc hl
        djnz td_1
        ret
fmt5:   ld ix,decbuf            ; HL: 5 characters, leading zeros as spaces
        ld de,10000
        call fd_1
        ld de,1000
        call fd_1
        ld de,100
        call fd_1
        ld de,10
        call fd_1
        ld a,l
        add a,'0'
        ld (ix+0),a
        ld hl,decbuf
        ld b,4
fz_1:   ld a,(hl)
        cp '0'
        ret nz
        ld (hl),' '
        inc hl
        djnz fz_1
        ret
fd_1:   ld a,'0'-1
fd_2:   inc a
        or a
        sbc hl,de
        jr nc,fd_2
        add hl,de
        ld (ix+0),a
        inc ix
        ret
mul16:  ld hl,0                 ; DE:HL = BC x DE
        ld a,16
mu_1:   add hl,hl
        rl e
        rl d
        jr nc,mu_2
        add hl,bc
        jr nc,mu_2
        inc de
mu_2:   dec a
        jr nz,mu_1
        ret
ns16:   ld b,h                  ; HL = counts for 16 KiB: HL = ns a byte (x 3911 / 16384)
        ld c,l
        ld de,15644
        call mul16
        ex de,hl
        ret
us_t:   ld b,h                  ; HL = counts: HL = us (x 1001 / 256)
        ld c,l
        ld de,1001
        call mul16
        ld l,h
        ld h,e
        ret

tx_show:
        ld hl,TXB
        ld de,0
        ld bc,1920
tx_blit:                        ; HL = the text, DE = its offset in the name table, BC = its length
        push hl
        ld hl,(NAMBAS)
        add hl,de
        xor a
        out (99h),a
        ld a,8Eh
        out (99h),a
        ld a,l
        out (99h),a
        ld a,h
        and 3Fh
        or 40h
        out (99h),a
        pop hl
tb_1:   ld a,(hl)
        out (98h),a
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,tb_1
        ret
prog_step:                      ; the step's number on the running screen's third line
        push af
        push bc
        push de
        push hl
        push ix
        ld hl,stepn
        inc (hl)
        ld l,(hl)
        ld h,0
        push hl
        ld de,0205h
        call tx_at
        pop hl
        ld b,3
        call tx_dec
        ld hl,TXB+160
        ld de,160
        ld bc,80
        call tx_blit
        pop ix
        pop hl
        pop de
        pop bc
        pop af
        ret

; --- the summary
summary:
        call tx_clear
        ld de,0000h
        call tx_at
        ld hl,s_t0
        call tx_str
        ld de,0100h             ; the machine
        call tx_at
        ld hl,s_msx
        call tx_str
        ld a,(msxver)
        cp 4
        jr c,su_1
        ld a,4
su_1:   ld hl,t_ver
        call tx_pick
        ld hl,s_cpu0
        call tx_str
        ld a,(cpu0)
        cp 3
        jr c,su_2
        ld a,3
su_2:   ld hl,t_cpu
        call tx_pick
        ld a,(istr)
        or a
        jr z,su_3
        ld hl,s_r8
        call tx_str
        ld a,(isr8)
        ld hl,t_ok
        call tx_pick
        ld a,'('
        call tx_ch
        ld a,(r8cnt)
        ld l,a
        ld h,0
        ld b,3
        call tx_dec
        ld a,')'
        call tx_ch
su_3:   ld hl,s_slot
        call tx_str
        ld a,(slotid)
        push af
        and 3
        call tx_d1
        pop af
        bit 7,a
        jr z,su_4
        rrca
        rrca
        and 3
        push af
        ld a,'-'
        call tx_ch
        pop af
        call tx_d1
su_4:   ld hl,s_tim
        call tx_str
        ld a,(tmok)
        ld hl,t_tim
        call tx_pick
        ld de,0200h             ; the V9990
        call tx_at
        ld a,(v9ok)
        or a
        jp nz,su_v9
        ld hl,s_nov9
        call tx_str
        ld a,(vdta)
        call tx_hex2
        ld a,' '
        call tx_ch
        ld a,(vdtb)
        call tx_hex2
        ld hl,s_nov9r
        call tx_str
        ld a,(r27a)
        call tx_hex2
        ld a,' '
        call tx_ch
        ld a,(r27b)
        call tx_hex2
        ld hl,s_nov9b
        call tx_str
        jp su_opl
su_v9:  ld hl,s_v9a
        call tx_str
        ld a,(st5)
        call tx_hex2
        ld hl,s_v9b
        call tx_str
        ld a,(st6)
        call tx_hex2
        ld hl,s_v9c
        call tx_str
        ld a,(vszn)
        ld hl,t_vsz
        call tx_pick
        ld hl,vsz
        ld b,4
su_5:   ld a,(hl)
        push hl
        push bc
        call tx_hex2
        pop bc
        pop hl
        inc hl
        djnz su_5
        ld hl,s_v9d
        call tx_str
        ld a,(rgbad)
        call tx_d1
        ld hl,s_b4
        call tx_str
        ld a,(rgbad+1)
        call tx_d1
        ld hl,s_b8
        call tx_str
        ld a,(rgbad+2)
        call tx_d1
        ld bc,0
su_6:   ld hl,rgbad
        add hl,bc
        ld a,(hl)
        or a
        jr nz,su_7
        inc c
        ld a,c
        cp 3
        jr c,su_6
        jr su_8
su_7:   ld hl,s_rg
        push bc
        call tx_str
        pop bc
        ld hl,rgreg
        add hl,bc
        ld l,(hl)
        ld h,0
        push bc
        ld b,2
        call tx_dec
        ld a,'='
        call tx_ch
        pop bc
        ld hl,rgval
        add hl,bc
        ld a,(hl)
        call tx_hex2
su_8:   ld de,0300h
        call tx_at
        ld hl,s_modes
        call tx_str
        ld de,0400h
        call tx_at
        ld hl,s_h4
        call tx_str
        ld de,0500h
        call tx_at
        ld hl,s_h5
        call tx_str
        ld c,0                  ; the table: a line a test, three columns
st_1:   ld a,c
        add a,6
        ld d,a
        ld e,0
        push bc
        call tx_at
        pop bc
        push bc
        ld a,c
        ld hl,t_lab
        call tx_pick
        pop bc
        xor a
st_2:   push af
        push bc
        call resp
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        ld a,' '
        call tx_ch
        ld b,5
        call tx_dec
        ld a,' '
        call tx_ch
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        pop bc
        pop af
        push af
        push bc
        ld b,a
        ld a,c
        cp 12
        jr nz,st_3
        push hl
        ld hl,lmto
        ld e,b
        ld d,0
        add hl,de
        ld a,(hl)
        pop hl
        or a
        jr z,st_3
        ld hl,s_tout
        call tx_str
        jr st_4
st_3:   call ns16
        ld b,5
        call tx_dec
st_4:   pop bc
        pop af
        inc a
        cp 3
        jr c,st_2
        ld hl,s_bar
        push bc
        call tx_str
        pop bc
        inc c
        ld a,c
        cp 15
        jp c,st_1
        ld de,0437h             ; the right-hand panel
        call tx_at
        ld hl,s_r4
        call tx_str
        ld c,0
rp_2:   ld a,c
        add a,5
        ld d,a
        ld e,55
        push bc
        call tx_at
        pop bc
        push bc
        ld a,c
        ld hl,t_cmd
        call tx_pick
        pop bc
        push bc
        ld l,c
        ld h,0
        add hl,hl
        ld de,cmde
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld b,5
        call tx_dec
        pop bc
        inc c
        ld a,c
        cp 5
        jr c,rp_2
        ld de,0A37h
        call tx_at
        ld hl,s_ce
        call tx_str
        ld hl,(cmdt)
        call us_t
        ld b,5
        call tx_dec
        ld hl,s_us
        call tx_str
        ld a,(cetmo)
        or a
        jr z,rp_3
        ld hl,s_to
        call tx_str
rp_3:   ld de,0B37h
        call tx_at
        ld hl,s_pal
        call tx_str
        ld a,(paler)
        ld l,a
        ld h,0
        ld b,3
        call tx_dec
        ld a,'/'
        call tx_ch
        ld a,(palrr)
        ld l,a
        ld h,0
        ld b,3
        call tx_dec
        ld de,0C37h
        call tx_at
        ld hl,s_i0
        ld ix,ints
        call int_ln
        ld de,0D37h
        call tx_at
        ld hl,s_i1
        ld ix,ints+6
        call int_ln
        ld de,0E37h
        call tx_at
        ld hl,s_i2
        ld ix,ints+10
        call int_ln
        ld de,0F37h
        call tx_at
        ld hl,s_i3
        call tx_str
        ld hl,(ints+4)
        call tx_c3
        ld hl,s_im1
        call tx_str
        ld hl,(ints+14)
        call tx_c3
        ld de,1500h             ; the pace with no wait
        call tx_at
        ld hl,s_p0
        call tx_str
        ld hl,(pace4)
        call ns16
        ld b,5
        call tx_dec
        ld hl,s_p1
        call tx_str
        ld hl,(pace5)
        call ns16
        ld b,5
        call tx_dec
        ld hl,s_p2
        call tx_str
        xor a                   ; P#0's OTIR (P1, display on) 1/16 slower than P#4's: the CPU held
        ld c,1
        call resp
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        push de
        ld hl,(pace4)
        ld b,h
        ld c,l
        srl b
        rr c
        srl b
        rr c
        srl b
        rr c
        srl b
        rr c
        add hl,bc
        ex de,hl
        pop hl
        or a
        sbc hl,de
        ld hl,s_yes
        jr nc,sp_1
        ld hl,s_no
sp_1:   call tx_str
su_opl: ld de,1037h             ; the OPL4 (also without a V9990)
        call tx_at
        ld hl,s_o0
        call tx_str
        ld a,(o_st0)
        call tx_hex2
        ld a,(o_det)
        cp 0C0h
        ld hl,s_ofm
        jr z,so_1
        ld hl,s_onone
so_1:   call tx_str
        ld a,(o_det)
        cp 0C0h
        jr nz,so_2
        ld de,1137h
        call tx_at
        ld hl,s_o1
        call tx_str
        ld a,(o_id)
        call tx_hex2
        ld hl,s_o2
        call tx_str
        ld a,(o_ram)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,4
        call tx_dec
        ld hl,s_kib
        call tx_str
        ld de,1237h
        call tx_at
        ld hl,s_o3
        call tx_str
        ld a,(o_bfm)
        ld l,a
        ld h,0
        ld b,3
        call tx_dec
        ld hl,s_o4
        call tx_str
        ld a,(o_bwv)
        ld l,a
        ld h,0
        ld b,3
        call tx_dec
so_2:   ld de,1337h
        call tx_at
        ld hl,s_o5
        call tx_str
        ld a,(o_c0st)
        call tx_hex2
        ld a,(o_c0det)
        cp 0C0h
        ld hl,s_c0opl
        jr z,so_3
        or a
        ld hl,s_c0none
        jr z,so_3
        ld hl,s_c0odd
so_3:   call tx_str
        ld de,1600h
        call tx_at
        ld hl,s_leg
        call tx_str
        ld de,1700h             ; the result code
        call tx_at
        ld hl,s_code
        call tx_str
        ld hl,rcode+3
        ld b,4
rc_1:   ld a,(hl)
        push hl
        push bc
        push af
        rrca
        rrca
        rrca
        rrca
        call rc_n
        pop af
        call rc_n
        pop bc
        ld a,b
        cp 3
        jr nz,rc_2
        ld a,' '
        call tx_ch
rc_2:   pop hl
        dec hl
        djnz rc_1
        ld hl,s_code2
        jp tx_str
rc_n:   call th_1               ; a digit and a space
        ld a,' '
        jp tx_ch
int_ln: call tx_str             ; HL = the label, IX = VI's and HI's counts
        push ix
        ld l,(ix+0)
        ld h,(ix+1)
        call tx_c3              ; (fmt5 takes IX)
        ld hl,s_hi
        call tx_str
        pop ix
        ld l,(ix+2)
        ld h,(ix+3)
        jp tx_c3

; --- the texts
s_run0: db "ROBOCOP V9990 PROBE PR2: running, about 30 seconds. Touch nothing.",0
s_run1: db "The summary comes here. If this stays over 2 minutes, take the photo anyway.",0
s_run2: db "step",0
s_t0:   db "ROBOCOP V9990 PROBE PR2 (2026-12-02) - please send ONE photo of this screen",0
s_msx:  db "MSX ",0
t_ver:  dw s_v0,s_v1,s_v2,s_v3,s_v4
s_v0:   db "1",0
s_v1:   db "2",0
s_v2:   db "2+",0
s_v3:   db "turbo R",0
s_v4:   db "?",0
s_cpu0: db " | start ",0
t_cpu:  dw s_c0,s_c1,s_c2,s_c3
s_c0:   db "Z80",0
s_c1:   db "R800 ROM",0
s_c2:   db "R800 DRAM",0
s_c3:   db "-",0
s_r8:   db " | R800 ",0
t_ok:   dw s_nok,s_ok
s_nok:  db "NO",0
s_ok:   db "ok",0
s_slot: db " | slot ",0
s_tim:  db " | timer ",0
t_tim:  dw s_stop,s_ok
s_stop: db "STOP",0
s_nov9: db "NO V9990 at I/O 60h (VRAM read back ",0
s_nov9r: db ", R#27 ",0
s_nov9b: db "): its tests skipped",0
s_v9a:  db "V9990 ok P#5 ",0
s_v9b:  db " P#6 ",0
s_v9c:  db " VRAM ",0
t_vsz:  dw s_z0,s_z1,s_z2,s_z0,s_z4
s_z0:   db "?? ",0
s_z1:   db "128K? ",0
s_z2:   db "256K? ",0
s_z4:   db "512K ",0
s_v9d:  db " bad regs P1 ",0
s_b4:   db " B4 ",0
s_b8:   db " B8 ",0
s_rg:   db " R#",0
s_modes: db "game modes: play P1 (R#6 05h) | title, front B1 4bpp (81h) | boot B 8bpp (82h)",0
s_h4:   db "VRAM, 16 KiB/run  P1 disp on P1 disp off  B1 4bpp on |",0
s_h5:   db "(Z80 reads back)  errs  ns/B  errs  ns/B  errs  ns/B |",0
t_lab:  dw s_l0,s_l1,s_l2,s_l3,s_l4,s_l5,s_l6,s_l7,s_l8,s_l9,s_l10,s_l11,s_l12,s_l13,s_l14
s_l0:   db "ref: Z80 slow   ",0
s_l1:   db "R800 OTIR       ",0
s_l2:   db "R800 OUTI +0 NOP",0
s_l3:   db "R800 OUTI +1 NOP",0
s_l4:   db "R800 OUTI +2 NOP",0
s_l5:   db "R800 OUTI +3 NOP",0
s_l6:   db "R800 OUTI +4 NOP",0
s_l7:   db "R800 OUTI +5 NOP",0
s_l8:   db "R800 OUTI +6 NOP",0
s_l9:   db "R800 OUTI +7 NOP",0
s_l10:  db "R800 OUTI +8 NOP",0
s_l11:  db "Z80 OTIR        ",0
s_l12:  db "LMMC, TR polled ",0
s_l13:  db "R800 INIR read  ",0
s_l14:  db "R800 slow read  ",0
s_tout: db " TOUT",0
s_bar:  db " |",0
s_r4:   db "COMMANDS 64x32    errors",0
t_cmd:  dw s_k0,s_k1,s_k2,s_k3,s_k4
s_k0:   db "P1 LMMM copy     ",0
s_k1:   db "P1 LMMM TP       ",0
s_k2:   db "B1 4bpp LMMM     ",0
s_k3:   db "B 8bpp LMMM      ",0
s_k4:   db "B 8bpp LMMV fill ",0
s_ce:   db "CE busy P1 cp ",0
s_us:   db "us",0
s_to:   db " TO",0
s_pal:  db "PALETTE fast W/R ",0
s_i0:   db "INT/s flags VI",0
s_i1:   db "IM1 on bus  VI",0
s_i2:   db "IM2 on bus  VI",0
s_hi:   db " HI",0
s_i3:   db "V9958 VBL/s ",0
s_im1:  db " IM1 ",0
s_p0:   db "no-WAIT pace: OTIR to P#4 ",0
s_p1:   db " ns/B, INIR from P#5 ",0
s_p2:   db " ns/B; P#0 held: ",0
s_yes:  db "yes",0
s_no:   db "no",0
s_o0:   db "OPL4 C4h st ",0
s_ofm:  db " FM ok",0
s_onone: db " no FM",0
s_o1:   db "wave ID ",0
s_o2:   db " RAM ",0
s_kib:  db "K",0
s_o3:   db "BUSY max FM ",0
s_o4:   db " wave ",0
s_o5:   db "C0h-C3h st ",0
s_c0opl: db " an OPL",0
s_c0none: db " none",0
s_c0odd: db " not OPL",0
s_leg:  db "errs: bytes wrong of 16384 (0 good); ns/B: time a byte; ref: Z80, ~13 us a byte",0
s_code: db "RESULT CODE   ",0
s_code2: db "   (0 0 0 0  0 0 0 0 = all as expected)",0
