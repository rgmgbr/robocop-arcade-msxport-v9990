; msx/probe3/p3_text.asm (included by p3_ram.asm): the text in RAM (80 x 24 at TXB), the V9958's copy of it, the
; progress line (PR2's routines, msx/probe/probe_text.asm), the summary, the result code.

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

; --- the result code: a bit for each finding that is not as expected (pr3.md lists them)
mkcode: ld a,(v9ok)
        or a
        jr nz,mk_1
        xor a                   ; 0: no V9990 (its tests skipped)
        call setbit
        jr mk_o
mk_1:   ld hl,res1              ; 1-6: T1 in P1, cases (a) blank, (a) mid-picture read, (b), (c), (c) display off, (d);
        ld c,1                  ; 7-12: the same in B1 at 4 bits
mk_2:   ld a,(hl)
        inc hl
        or (hl)
        inc hl
        or (hl)
        inc hl
        ld a,c
        call nz,setbit
        inc c
        ld a,c
        cp 13
        jr c,mk_2
        call ptr_chk            ; 13: the pointer's step not the datasheet's
        ld a,13
        call nz,setbit
        ld hl,res2              ; 14: T2
        ld a,(hl)
        inc hl
        or (hl)
        inc hl
        or (hl)
        ld a,14
        call nz,setbit
        ld a,(hs_to)            ; 15: a line interrupt's flag never came (a wait timed out)
        or a
        ld a,15
        call nz,setbit
        ld a,(vszn)             ; 16: the VRAM not 512 KiB
        cp 4
        ld a,16
        call nz,setbit
mk_o:   ld a,(g_why)            ; the OPL4: B = 1 when the game's way finds it
        or a
        ld b,0
        jr nz,mk_3
        inc b
mk_3:   ld a,(ref_ok)
        or b
        ld a,17                 ; 17: neither way finds an OPL4
        call z,setbit
        ld a,(ref_ok)
        xor b
        ld a,18                 ; 18: the two ways disagree (the reference's finds it, the game's not, or the reverse)
        call nz,setbit
        ld a,(ref_ok)
        or b
        jr z,mk_4
        ld a,(mem_ok)
        or a
        ld a,19                 ; 19: an OPL4 found, its wave memory not read back
        call z,setbit
mk_4:   ld hl,raw0              ; 20: C4h answered (not FFh) at one time and not at the other
        call c4ans
        ld c,a
        ld hl,raw1
        call c4ans
        xor c
        ld a,20
        call nz,setbit
        ld a,(isr8)             ; 21: no R800 confirmed; 22: the system timer stopped (as PR2)
        or a
        ld a,21
        call z,setbit
        ld a,(tmok)
        or a
        ld a,22
        call z,setbit
        ret
c4ans:  ld b,3                  ; HL = C4h's three reads: A = 1 when one is not FFh (B used, C kept)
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
        call tx_at
        ld hl,s_t0
        call tx_str
        ld de,0100h             ; the header: the machine, the V9990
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
        ld a,(v9ok)
        or a
        jr nz,su_5
        ld hl,s_nov9
        call tx_str
        ld a,(vdta)
        call tx_hex2
        ld a,' '
        call tx_ch
        ld a,(vdtb)
        call tx_hex2
        ld a,')'
        call tx_ch
        jp su_opl
su_5:   ld hl,s_v9ok
        call tx_str
        ld a,(vszn)
        ld hl,t_vsz
        call tx_pick
        ld de,0200h             ; T1's table
        call tx_at
        ld hl,s_t1a
        call tx_str
        ld de,0300h
        call tx_at
        ld hl,s_t1b
        call tx_str
        ld de,0314h
        call tx_at
        ld hl,s_t1c
        call tx_str
        ld de,0326h
        call tx_at
        ld hl,s_t1d
        call tx_str
        ld de,0426h
        call tx_at
        ld hl,s_t1e
        call tx_str
        ld c,0
su_6:   push bc
        ld a,c                  ; row 5 + case: what was written, what read back, P1's R G B, B1's
        add a,5
        ld d,a
        ld e,0
        push de
        call tx_at
        pop de
        pop bc
        push bc
        push de
        ld a,c
        ld hl,t_cw
        call tx_pick
        pop de
        ld e,20
        call tx_at
        pop bc
        push bc
        ld a,c
        ld hl,t_cr
        call tx_pick
        pop bc
        push bc
        ld a,c
        add a,5
        ld d,a
        ld e,38
        call tx_at
        ld a,'|'
        call tx_ch
        pop bc
        push bc
        ld a,c
        add a,a
        add a,c
        ld e,a
        ld d,0
        ld ix,res1
        add ix,de
        push ix
        call tx_rgb
        ld hl,s_bar2
        call tx_str
        pop ix
        ld de,18
        add ix,de
        call tx_rgb
        pop bc
        inc c
        ld a,c
        cp 6
        jr c,su_6
        ld de,0B00h             ; the pointer's step, P1 and B1
        call tx_at
        ld hl,s_pp1
        call tx_str
        ld hl,ptrw
        ld b,9
        call tx_hexs
        ld hl,s_auto
        call tx_str
        ld hl,ptrr
        ld b,8
        call tx_hexs
        ld de,0C00h
        call tx_at
        ld hl,s_pb1
        call tx_str
        ld hl,ptrw+9
        ld b,9
        call tx_hexs
        ld hl,s_auto
        call tx_str
        ld hl,ptrr+8
        ld b,8
        call tx_hexs
        ld de,0D00h             ; T2
        call tx_at
        ld hl,s_t2
        call tx_str
        ld ix,res2
        call tx_rgb
        ld de,0E00h             ; the times, the line waits
        call tx_at
        ld hl,s_tm1
        call tx_str
        ld hl,(otir_t)
        call us_t
        ld b,5
        call tx_dec
        ld hl,s_tm2
        call tx_str
        ld hl,(rd_t)
        call us_t
        ld b,5
        call tx_dec
        ld hl,s_tm3
        call tx_str
        ld a,(hs_to)
        ld l,a
        ld h,0
        ld b,3
        call tx_dec
        ld de,1500h             ; T3's notes
        call tx_at
        ld hl,s_t3
        call tx_str
su_opl: ld de,0F00h             ; T4, the OPL4 (also without a V9990)
        call tx_at
        ld hl,s_raw0
        call tx_str
        ld hl,raw0
        call tx_raw
        ld de,1000h
        call tx_at
        ld hl,s_raw1
        call tx_str
        ld hl,raw1
        call tx_raw
        ld de,1100h             ; the reference's way
        call tx_at
        ld hl,s_rf0
        call tx_str
        ld a,(ref_st)
        call tx_hex2
        ld hl,s_rf1
        call tx_str
        ld hl,(ref_pol)
        ld b,5
        call tx_dec
        ld hl,s_rf2
        call tx_str
        ld a,(ref_to)
        ld l,a
        ld h,0
        ld b,3
        call tx_dec
        ld hl,s_rf3
        call tx_str
        ld a,(ref_id)
        call tx_hex2
        ld hl,s_rf4
        call tx_str
        ld hl,ref_mem
        ld b,5
        call tx_hexs
        ld a,(ref_ok)
        ld hl,t_fnd
        call tx_pick
        ld de,1200h             ; the game's way
        call tx_at
        ld hl,s_g0
        call tx_str
        ld a,(g_st)
        call tx_hex2
        ld hl,s_g1
        call tx_str
        ld a,(g_flg)
        call tx_hex2
        ld hl,s_g2
        call tx_str
        ld a,(g_t1)
        call tx_hex2
        ld hl,s_g3
        call tx_str
        ld a,(g_id)
        call tx_hex2
        ld a,(g_why)
        cp 6
        jr c,su_7
        ld a,5
su_7:   ld hl,t_why
        call tx_pick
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
tx_rgb: ld b,3                  ; IX = three counts (R, G, B), each in 4 places (fmt5 takes IX)
tg_1:   push bc
        push ix
        ld l,(ix+0)
        ld h,0
        ld b,4
        call tx_dec
        pop ix
        inc ix
        pop bc
        djnz tg_1
        ret
tx_hexs:                        ; HL = B bytes, each as two hex digits and a space
        ld a,(hl)
        inc hl
        push hl
        push bc
        call tx_hex2
        ld a,' '
        call tx_ch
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
        ld a,' '
        call tx_ch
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
        ld a,' '
        call tx_ch
        pop de
        pop bc
        djnz tw_r1
        ret

; --- the texts
s_run0: db "ROBOCOP V9990 PROBE PR3: running, about 10 seconds. Touch nothing.",0
s_run1: db "The summary comes here. If this stays over 2 minutes, take the photo anyway.",0
s_run2: db "step",0
s_t0:   db "ROBOCOP V9990 PROBE PR3 (2026-12-02) - please send ONE photo of this screen",0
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
s_slot: db ", slot ",0
s_tim:  db ", timer ",0
t_tim:  dw s_stop,s_ok
s_stop: db "STOP",0
s_nov9: db ", NO V9990 at 60h (VRAM read ",0
s_v9ok: db ", V9990 ok VRAM ",0
t_vsz:  dw s_z0,s_z1,s_z2,s_z0,s_z4
s_z0:   db "??",0
s_z1:   db "128K?",0
s_z2:   db "256K?",0
s_z4:   db "512K",0
s_t1a:  db "T1 PALETTE: 192 bytes by R800 OTIR, read back 1 byte/~8 us; wrong bytes of 64:",0
s_t1b:  db "written",0
s_t1c:  db "read back",0
s_t1d:  db "|  P1, R#13 01h   |  B1 4bpp, R#13 00h",0
s_t1e:  db "|   R   G   B     |   R   G   B",0
t_cw:   dw s_cw0,s_cw0,s_cw1,s_cw2,s_cw2,s_cw3
t_cr:   dw s_cr0,s_cr1,s_cr0,s_cr0,s_cr2,s_cr0
s_cw0:  db "(a) in the blank",0
s_cw1:  db "(b) mid-picture",0
s_cw2:  db "(c) display off",0
s_cw3:  db "(d) R#14/entry, mid",0
s_cr0:  db "in the blank",0
s_cr1:  db "mid-picture",0
s_cr2:  db "display off",0
s_bar2: db "     |",0
s_pp1:  db "pointer P1, each: ",0
s_pb1:  db "pointer B1, each: ",0
s_auto: db " auto: ",0
s_t2:   db "T2 swap: 45 bytes at line 192 (P1), read back in the blank; wrong:",0
s_tm1:  db "OTIR 192 B:",0
s_tm2:  db " us; 192 reads:",0
s_tm3:  db " us; line waits timed out:",0
s_raw0: db "OPL4 raw, start: ",0
s_raw1: db "OPL4 raw, R800:  ",0
s_rf0:  db "ref way: C4h ",0
s_rf1:  db ", polls ",0
s_rf2:  db ", timeouts ",0
s_rf3:  db ", ID ",0
s_rf4:  db ", mem ",0
t_fnd:  dw s_none,s_fnd
s_none: db "-> none",0
s_fnd:  db "-> found",0
s_g0:   db "game way: C4h ",0
s_g1:   db ", flags ",0
s_g2:   db ", timer 1 ",0
s_g3:   db ", ID ",0
t_why:  dw s_w0,s_w1,s_w2,s_w3,s_w4,s_w5
s_w0:   db " -> found",0
s_w1:   db " -> none: C4h reads FFh",0
s_w2:   db " -> none: BUSY|LD over 100 us",0
s_w3:   db " -> none: flags stay set",0
s_w4:   db " -> none: no C0h after timer 1",0
s_w5:   db " -> none: wave ID not 001",0
s_t3:   db "Each V9990 picture: 16 colour bars, black at the left. Photograph each one.",0
s_pic1: db "V9990 SCREEN NOW: PICTURE 1 of 2 (B1 4 bits, R#13 00h: the title's mode)",0
s_pic2: db "V9990 SCREEN NOW: PICTURE 2 of 2 (P1 layer A, R#13 01h: the play's mode)",0
s_leg:  db "0 = good. pointer: 11-18 written from entry 0; each = by R#14, auto = in a row",0
s_code: db "RESULT CODE   ",0
s_code2: db "   (0 0 0 0  0 0 0 0 = all as expected)",0
