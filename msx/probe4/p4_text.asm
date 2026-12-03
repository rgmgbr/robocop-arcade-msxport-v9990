; msx/probe4/p4_text.asm (included by p4_ram.asm): the text in RAM (80 x 24 at TXB), the V9958's copy of it, the
; progress line (PR2's and PR3's routines), the summary, the result code.

tx_clear:
        ld hl,TXB
        ld de,TXB+1
        ld bc,1919
        ld (hl),' '
        ldir
        ret
tx_ats: push hl                 ; D = the row, E = the column, HL = a string
        call tx_at
        pop hl
        jr tx_str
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
tx_sp:  ld a,' '
        jr tx_ch
tx_pick:                        ; A = an index into HL's table of strings
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jr tx_str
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
th_2:   jr tx_ch
tx_d1:  cp 10                   ; A as one digit (9 at most)
        jr c,td_0
        ld a,9
td_0:   add a,'0'
        jr tx_ch
tx_w5:  ld b,5                  ; HL in 5 places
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
div10:  ld b,16                 ; HL = HL / 10, A = the remainder
        xor a
dv_1:   add hl,hl
        rla
        cp 10
        jr c,dv_2
        sub 10
        inc l
dv_2:   djnz dv_1
        ret
tx_us:  push hl                 ; HL = system timer counts: in us (x 1001 / 256; 16,000 counts at most), 5 places
        ld de,16000
        or a
        sbc hl,de
        pop hl
        jr c,tu_1
        ld hl,16000
tu_1:   ld b,h
        ld c,l
        ld de,1001
        call mul16
        ld l,h
        ld h,e
        jp tx_w5
tx_lin: ld b,h                  ; HL = system timer counts: in lines of 63.695 us (x 40,242 / 65,536 = tenths: 3.9111 us a
        ld c,l                  ; count), "nnn.n"
        ld de,40242
        call mul16
        ex de,hl
        push hl
        ld de,9999
        or a
        sbc hl,de
        pop hl
        jr c,tl_1
        ld hl,9999
tl_1:   call div10
        push af
        ld b,3
        call tx_dec
        ld a,'.'
        call tx_ch
        pop af
        add a,'0'
        jp tx_ch
tx_hexs:                        ; HL = B bytes, each as two hex digits and a space
        ld a,(hl)
        inc hl
        push hl
        push bc
        call tx_hex2
        call tx_sp
        pop bc
        pop hl
        djnz tx_hexs
        ret
tx_raw: ld de,or_ports          ; HL = 18 raw reads: "C4 xxxxxx " for each port
        ld b,6
tw_r1:  push bc
        ld a,(de)
        inc de
        push de
        push hl
        call tx_hex2
        call tx_sp
        pop hl
        ld b,3
tw_r2:  ld a,(hl)
        inc hl
        push hl
        push bc
        call tx_hex2
        pop bc
        pop hl
        djnz tw_r2
        call tx_sp
        pop de
        pop bc
        djnz tw_r1
        ret

tx_show:
        ld hl,TXB
        ld de,0
        ld bc,1920
tx_blit:                        ; HL = the text, DE = its offset in the name table, BC = its length (interrupts off)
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

setbit: push hl                 ; A = the bit (0-31) set in rcode
        push bc
        push de
        ld c,a
        rrca
        rrca
        rrca
        and 3
        ld e,a
        ld d,0
        ld hl,rcode
        add hl,de
        ld a,c
        and 7
        ld b,a
        ld a,1
        jr z,sb_2
sb_1:   add a,a
        djnz sb_1
sb_2:   or (hl)
        ld (hl),a
        pop de
        pop bc
        pop hl
        ret
nz16:   ld a,(hl)               ; NZ when the word at HL is not 0 (A lost)
        inc hl
        or (hl)
        ret

; --- the result code: a bit for each finding that is not as on Yamaha's chip in a working set-up (pr4.md lists them)
mkcode: ld a,(v9ok)
        or a
        jr nz,mk_1
        xor a                   ; 0: no V9990 (its tests skipped)
        call setbit
        jp mk_o
mk_1:   ld a,(w_cap)            ; 1: a set-up wait past its cap
        or a
        ld a,1
        call nz,setbit
        ld a,(sigbad)           ; 2: a VRAM signature not read back
        or a
        ld a,2
        call nz,setbit
        ld hl,rd8bad            ; 3: P#0 reads wrong on the R800
        call nz16
        ld a,3
        call nz,setbit
        ld a,(rdzok)            ; 4: P#0 reads wrong on the Z80 (or not made)
        or a
        jr z,mk_z1
        ld hl,rdzbad
        call nz16
        jr z,mk_z2
mk_z1:  ld a,4
        call setbit
mk_z2:  ld a,(idres)            ; 5: an FPGA of the tiny9990 family; 6: neither it nor the chip
        cp 1
        ld a,5
        call z,setbit
        ld a,(idres)
        cp 2
        ld a,6
        call z,setbit
        ld hl,late1             ; 7: line interrupts late by a line or more
        call nz16
        jr nz,mk_7
        ld hl,late2
        call nz16
        jr nz,mk_7
        ld hl,late3
        call nz16
        jr z,mk_8
mk_7:   ld a,7
        call setbit
mk_8:   ld hl,bwmiss            ; 8: horizontal blanks missed
        call nz16
        ld a,8
        call nz,setbit
        ld hl,bwout             ; 9: HR 0 after a write (outside the blank)
        call nz16
        ld a,9
        call nz,setbit
        ld hl,nomiss            ; 10: line interrupts missing or extra, VR 0 at line 227, or no frame counted
        call nz16
        jr nz,mk_10
        ld hl,bxhi
        call nz16
        jr nz,mk_10
        ld hl,nvr
        call nz16
        jr nz,mk_10
        ld hl,nframes
        call nz16
        jr nz,mk_11
mk_10:  ld a,10
        call setbit
mk_11:  ld hl,spur              ; 11: other interrupts
        call nz16
        ld a,11
        call nz,setbit
mk_o:   ld a,(o_on)             ; 12: no OPL4 found
        or a
        jr nz,mk_o1
        ld a,12
        call setbit
        jr mk_r
mk_o1:  ld a,(o_fix0)           ; 13: its status not used (C4h FFh, or BUSY|LD held past 250 ms at the detection)
        or a
        ld a,13
        call nz,setbit
        ld a,(o_wvto)           ; 14: a wave access's wait past its deadline (782 us)
        or a
        ld a,14
        call nz,setbit
        ld a,(o_memok)          ; 15: the wave memory not read back
        or a
        ld a,15
        call z,setbit
mk_r:   ld hl,raw0              ; 16: C4h answered (not FFh) at one time and not at the other
        call c4ans
        ld c,a
        ld hl,raw1
        call c4ans
        xor c
        ld a,16
        call nz,setbit
        ld a,(isr8)             ; 17: no R800 confirmed; 18: the system timer stopped
        or a
        ld a,17
        call z,setbit
        ld a,(tmok)
        or a
        ld a,18
        call z,setbit
        ret
c4ans:  ld b,3                  ; HL = C4h's three reads: A = 1 when one is not FFh
ca_1:   ld a,(hl)
        inc hl
        inc a
        jr nz,ca_2
        djnz ca_1
        xor a
        ret
ca_2:   ld a,1
        ret

; --- the summary
summary:
        call tx_clear
        ld de,0000h
        ld hl,s_t0
        call tx_ats
        ld de,0100h             ; the machine
        ld hl,s_msx
        call tx_ats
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
        ld de,0200h             ; the V9990's detection and set-up
        call tx_at
        ld a,(v9ok)
        or a
        jr nz,su_5
        ld hl,s_nov9
        call tx_str
        ld a,(vdta)
        call tx_hex2
        ld a,(vdta)             ; (the second byte is read only after a right first)
        cp 55h
        jr nz,su_4a
        call tx_sp
        ld a,(vdtb)
        call tx_hex2
su_4a:  ld a,')'
        call tx_ch
        jp su_opl
su_5:   ld hl,s_v9ok
        call tx_str
        call tx_sp
        ld hl,(w_pw1)
        call tx_us
        call tx_sp
        ld hl,(w_pw2)
        call tx_us
        call tx_sp
        ld hl,(w_pw3)
        call tx_us
        ld hl,s_2s
        call tx_str
        ld a,(w_cap)
        ld hl,t_cap
        and 5
        jr z,su_6
        ld a,1
su_6:   call tx_pick
        ld de,0300h             ; chip or FPGA
        call tx_at
        ld a,(idres)
        ld hl,t_id
        call tx_pick
        ld hl,s_idb
        call tx_str
        ld hl,idr
        ld b,8
        call tx_hexs
        ld hl,s_p4
        call tx_str
        ld a,(idp4a)
        call tx_hex2
        call tx_sp
        ld a,(idp4b)
        call tx_hex2
        ld de,0400h             ; the signatures
        ld hl,s_sig
        call tx_ats
        ld hl,sigr
        ld c,0
su_7:   push bc
        push hl
        ld a,c
        ld hl,t_area
        call tx_pick
        pop hl
        ld b,4
su_8:   ld a,(hl)
        inc hl
        push hl
        push bc
        call tx_hex2
        pop bc
        pop hl
        djnz su_8
        call tx_sp
        pop bc
        inc c
        ld a,c
        cp 4
        jr c,su_7
        ld hl,s_wrong
        call tx_str
        ld a,(sigbad)
        ld l,a
        ld h,0
        ld b,2
        call tx_dec
        ld de,0500h             ; the reads at two speeds
        ld hl,s_rd
        call tx_ats
        ld hl,(rd8bad)
        call tx_w5
        ld hl,s_rdz
        call tx_str
        ld a,(rdzok)
        or a
        jr nz,su_9
        ld hl,s_notrun
        call tx_str
        jr su_10
su_9:   ld hl,(rdzbad)
        call tx_w5
su_10:  ld de,0A00h             ; the bands
        ld hl,s_b0
        call tx_ats
        ld hl,(nframes)
        call tx_w5
        ld hl,s_b1
        call tx_str
        ld hl,(fmin)
        call tx_lin
        ld de,0B00h
        ld hl,s_b2
        call tx_ats
        ld hl,(nhi)
        call tx_w5
        ld hl,s_b3
        call tx_str
        ld hl,(late1)
        call tx_w5
        ld hl,s_b4
        call tx_str
        ld hl,(late2)
        call tx_w5
        ld hl,s_b5
        call tx_str
        ld hl,(late3)
        call tx_w5
        ld hl,s_b6
        call tx_str
        ld hl,(latemax)
        call tx_lin
        ld hl,s_b7
        call tx_str
        ld hl,(nomiss)
        call tx_w5
        ld de,0C00h             ; each line interrupt's earliest time after VI, in lines
        ld hl,s_b8
        call tx_ats
        ld hl,bmin
        ld c,0
su_11:  push bc
        push hl
        ld a,c
        ld hl,t_il
        call tx_pick
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        call tx_lin
        pop hl
        pop bc
        inc c
        ld a,c
        cp 5
        jr c,su_11
        ld de,0D00h
        ld hl,s_b9
        call tx_ats
        ld hl,(bwn)
        call tx_w5
        ld hl,s_b10
        call tx_str
        ld hl,(bwmiss)
        call tx_w5
        ld hl,s_b11
        call tx_str
        ld hl,(bwout)
        call tx_w5
        ld hl,s_b12
        call tx_str
        ld hl,(nvr)
        call tx_w5
        ld de,0E00h
        ld hl,s_b13
        call tx_ats
        ld hl,(spur)
        call tx_w5
        ld hl,s_b14
        call tx_str
        ld hl,(bxhi)
        call tx_w5
        ld de,0F00h             ; the pictures' notes
        ld hl,s_n1
        call tx_ats
        ld de,1000h
        ld hl,s_n2
        call tx_ats
        ld de,1100h
        ld hl,s_n3
        call tx_ats
        ld de,1200h
        ld hl,s_n4
        call tx_ats
        ld de,1300h
        ld hl,s_n5
        call tx_ats
su_opl: ld de,0600h             ; the OPL4 (also without a V9990)
        ld hl,s_raw0
        call tx_ats
        ld hl,raw0
        call tx_raw
        ld de,0700h
        ld hl,s_raw1
        call tx_ats
        ld hl,raw1
        call tx_raw
        ld de,0800h
        ld hl,s_o0
        call tx_ats
        ld a,(o_st)
        call tx_hex2
        ld hl,s_o1
        call tx_str
        ld hl,(o_bzt)
        call tx_us
        ld hl,s_o2
        call tx_str
        ld a,(o_fix0)
        ld hl,t_fix
        call tx_pick
        ld hl,s_o3
        call tx_str
        ld a,(o_id)
        call tx_hex2
        ld a,(o_on)
        ld hl,t_fnd
        call tx_pick
        ld a,(o_on)
        or a
        jr z,su_12
        ld de,0900h
        ld hl,s_o4
        call tx_ats
        ld hl,o_mem
        ld b,5
        call tx_hexs
        ld hl,s_o5
        call tx_str
        ld a,(o_wvmax)
        ld l,a
        ld h,0
        call tx_us
        ld hl,s_o6
        call tx_str
        ld a,(o_wvto)
        ld l,a
        ld h,0
        ld b,3
        call tx_dec
        ld a,(o_memok)
        ld hl,t_mem
        call tx_pick
su_12:  ld de,1600h
        ld hl,s_leg
        call tx_ats
        ld de,1700h             ; the result code
        ld hl,s_code
        call tx_ats
        ld hl,rcode+3
        ld b,4
rc_n1:  ld a,(hl)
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
        call z,tx_sp
        pop hl
        dec hl
        djnz rc_n1
        ld hl,s_code2
        jp tx_str
rc_n:   call th_1               ; a digit and a space
        jp tx_sp

; --- the texts
s_run0: db "ROBOCOP V9990 PROBE PR4: running, about 15 seconds. Touch nothing.",0
s_run1: db "The summary comes here. If this stays over 2 minutes, take the photo anyway.",0
s_run2: db "step",0
s_t0:   db "ROBOCOP V9990 PROBE PR4 (2026-12-03) - PHOTO 1: this whole screen, sharp",0
s_msx:  db "MSX ",0
t_ver:  dw s_v0,s_v1,s_v2,s_v3,s_v4
s_v0:   db "1",0
s_v1:   db "2",0
s_v2:   db "2+",0
s_v3:   db "turbo R",0
s_v4:   db "?",0
s_cpu0: db ", start ",0
t_cpu:  dw s_c0,s_c1,s_c2,s_c3
s_c0:   db "Z80",0
s_c1:   db "R800 ROM",0
s_c2:   db "R800 DRAM",0
s_c3:   db "-",0
s_r8:   db ", R800 ",0
t_ok:   dw s_nok,s_ok
s_nok:  db "NO",0
s_ok:   db "ok",0
s_slot: db ", probe in slot ",0
s_tim:  db ", timer ",0
t_tim:  dw s_stop,s_ok
s_stop: db "STOP",0
s_nov9: db "NO V9990 at 60h (VRAM 00000h read back: ",0
s_v9ok: db "V9990 found, reset, P1 at once; waits us:",0
s_2s:   db "; 2 s ",0
t_cap:  dw s_ok,s_capr
s_capr: db "CAP REACHED",0
t_id:   dw s_id0,s_id1,s_id2
s_id0:  db "V9990: YAMAHA CHIP",0
s_id1:  db "V9990: FPGA (TINY9990 FAMILY)",0
s_id2:  db "V9990: UNKNOWN",0
s_idb:  db " - R#0-5,13,14: ",0
s_p4:   db "P#4: ",0
s_sig:  db "VRAM sig ",0
t_area: dw s_a0,s_a1,s_a2,s_a3
s_a0:   db "00000:",0
s_a1:   db "40000:",0
s_a2:   db "7C000:",0
s_a3:   db "7E000:",0
s_wrong: db "wrong ",0
s_rd:   db "P#0 reads (1,024 bytes, display off), bytes wrong: R800 ",0
s_rdz:  db ", Z80 ",0
s_notrun: db "not run",0
s_raw0: db "OPL4 raw, start: ",0
s_raw1: db "OPL4 raw, R800:  ",0
s_o0:   db "OPL4: C4h ",0
s_o1:   db ", BUSY|LD in",0
s_o2:   db " us",0
t_fix:  dw s_f0,s_f1
s_f0:   db 0
s_f1:   db " (STATUS NOT USED)",0
s_o3:   db ", ID ",0
t_fnd:  dw s_none,s_fnd
s_none: db " -> NONE",0
s_fnd:  db " -> FOUND",0
s_o4:   db "OPL4 wave: wrote 5A A5 3C C3, read ",0
s_o5:   db "max",0
s_o6:   db " us, timeouts",0
t_mem:  dw s_mbad,s_ok1
s_mbad: db " BAD",0
s_ok1:  db " ok",0
s_b0:   db "BANDS (picture 1, 10 s): frames ",0
s_b1:   db ", a frame (lines of 63.7 us) ",0
s_b2:   db "line ints on time",0
s_b3:   db ", late 1",0
s_b4:   db " 2",0
s_b5:   db " 3+",0
s_b6:   db " (most",0
s_b7:   db "), missing",0
s_b8:   db "after VI:",0
t_il:   dw s_i0,s_i1,s_i2,s_i3,s_i4
s_i0:   db " 227 at ",0
s_i1:   db "  27 at ",0
s_i2:   db "  55 at ",0
s_i3:   db "  119 at ",0
s_i4:   db "  183 at ",0
s_b9:   db "entries written ",0
s_b10:  db ", blanks missed",0
s_b11:  db ", HR 0 after",0
s_b12:  db ", VR 0 at 227",0
s_b13:  db "other interrupts",0
s_b14:  db ", extra line interrupts",0
s_n1:   db "PIC 1: stripes, black gaps at the band lines; a dot or dash on black = a fault",0
s_n2:   db "PIC 2 (a), test ROM 28: B's names at rows 4-30, SCBY 36 (R#22 bit 0 clear)",0
s_n3:   db "PIC 3 (b), test ROMs 20-27: B's names at rows 36-62, SCBY 292 (R#22 bit 0 set)",0
s_n4:   db "PIC 2, 3: B's tiles 0-703 in 22 rows (red/green/blue by 256), A's 4 rows below,",0
s_n5:   db "same in both; ORANGE = the wrong rows shown (B's patterns 40000h, names 7E000h)",0
t_pic:  dw s_pic1,s_pic2,s_pic3
s_pic1: db "V9990 NOW: PICTURE 1 of 3, THE BANDS: palette writes at lines 227 27 55 119 183",0
s_pic2: db "V9990 NOW: PICTURE 2 of 3, LAYER B (a) AS TEST ROM 28: rows 4-30, SCBY 36",0
s_pic3: db "V9990 NOW: PICTURE 3 of 3, LAYER B (b) AS ROMs 20-27: rows 36-62, SCBY 292",0
s_leg:  db "Photos: this screen; then each V9990 picture while line 21 names it (or a video)",0
s_code: db "RESULT CODE   ",0
s_code2: db "   (0 0 0 0  0 0 0 0 = all as expected)",0
