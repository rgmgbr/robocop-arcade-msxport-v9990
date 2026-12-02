; msx/probe/probe_more.asm (included by probe_ram.asm): the palette, the command engine, the interrupts, the OPL4,
; the result code.

pal_t:  ld hl,PATB              ; 192 values (5 bits): 3 + 7i, by OTIR, read back slowly
        ld bc,192*256+3
pa_1:   ld (hl),c
        inc hl
        ld a,c
        add a,7
        and 1Fh
        ld c,a
        djnz pa_1
        call pal_0
        ld hl,PATB
        ld bc,192*256+VP1
        otir
        call iod
        call pal_0
        ld hl,RDB
        ld b,192
pa_2:   in a,(VP1)
        ld (hl),a
        inc hl
        call iod
        djnz pa_2
        call pcmp
        ld (paler),a
        ld hl,PATB              ; 5 + 11i written slowly, read back by INIR
        ld bc,192*256+5
pa_3:   ld (hl),c
        inc hl
        ld a,c
        add a,11
        and 1Fh
        ld c,a
        djnz pa_3
        call pal_0
        ld hl,PATB
        ld b,192
pa_4:   ld a,(hl)
        out (VP1),a
        inc hl
        call iod
        djnz pa_4
        call pal_0
        ld hl,RDB
        ld bc,192*256+VP1
        inir
        call iod
        call pcmp
        ld (palrr),a
        ret
pal_0:  ld a,14                 ; the palette pointer to entry 0's red
        ld e,0
        jp wr_reg
pcmp:   ld hl,PATB              ; A = the entries' bytes that differ (5 bits)
        ld de,RDB
        ld bc,192*256
pc_1:   ld a,(de)
        xor (hl)
        and 1Fh
        jr z,pc_2
        inc c
pc_2:   inc hl
        inc de
        djnz pc_1
        ld a,c
        ret

; --- the command engine in each of the game's modes
cmd_t:  ld hl,md_p1
        ld a,82h
        call set_mode
        ld ix,cg_p1
        ld a,0Ch
        call cmd_copy
        ld (cmde),hl
        ld hl,(tmp_t)
        ld (cmdt),hl
        ld ix,cg_p1
        ld a,1Ch
        call cmd_copy
        ld (cmde+2),hl
        ld hl,md_b4
        ld a,0C2h
        call set_mode
        ld ix,cg_b4
        ld a,0Ch
        call cmd_copy
        ld (cmde+4),hl
        ld hl,md_b8
        ld a,0C2h
        call set_mode
        ld ix,cg_b8
        ld a,0Ch
        call cmd_copy
        ld (cmde+6),hl
        call cmd_fill
        ld (cmde+8),hl
        ret
; a mode's geometry: bytes a line, the 64 pixels' bytes, (128, 64)'s address (openMSX's mapping; P1 as the game's
; LMMM, layer A's space: x / 2 + 128 y)
cg_p1:  dw 128
        db 32
        dw 2040h
cg_b4:  dw 128
        db 32
        dw 2040h
cg_b8:  dw 256
        db 64
        dw 4080h

cg_set: ld (zr_adr),hl          ; 32 lines at HL (A18-16 0), the buffer DE, the geometry IX
        xor a
        ld (zr_adr+2),a
        ld (zr_buf),de
        ld l,(ix+0)
        ld h,(ix+1)
        ld (zr_pitch),hl
        ld a,(ix+2)
        ld (zr_bpl),a
        ld a,32
        ld (zr_lines),a
        ret

cmd_copy:                       ; IX = the geometry, A = LOP (0Ch, 1Ch with TP): LMMM (0, 0) to (128, 64), 64 x 32
        ld (c_lop),a
        call prog_step
        call gen_pat
        ld hl,0
        ld de,PATB
        call cg_set
        call zrw                ; the source
        ld a,96h
        call rdb_fill
        ld l,(ix+3)
        ld h,(ix+4)
        ld de,RDB
        call cg_set
        call zrw                ; the destination's background
        call ce_wait
        ld hl,lmmm_r
        ld de,cbuf
        ld bc,16
        ldir
        ld a,(c_lop)
        ld (cbuf+13),a
        ld a,32
        out (VP4),a
        call iod
        ld hl,cbuf
        ld b,16
cc_1:   ld a,(hl)
        out (VP3),a
        call iod
        inc hl
        djnz cc_1
        call tstart
        ld a,52
        ld e,40h
        call wr_reg
        call ce_wait
        call tstop
        ld (tmp_t),hl
        ld l,(ix+3)
        ld h,(ix+4)
        ld de,RDB
        call cg_set
        call zrr
        ld l,(ix+2)             ; 32 lines of (ix+2) bytes
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l
        ld a,(c_lop)
        cp 1Ch
        jp z,cmp_tp
        jp cmp_n
lmmm_r: dw 0,0,128,64,64,32     ; SX, SY, DX, DY, NX, NY (R#32-R#43)
        db 0,0Ch,0FFh,0FFh      ; ARG, LOP, WM

cmd_fill:                       ; B 8 bits: LMMV 5Ah over (128, 128), 64 x 32
        call prog_step
        ld a,96h
        call rdb_fill
        ld hl,8080h
        ld de,RDB
        ld ix,cg_b8
        call cg_set
        call zrw
        call ce_wait
        ld a,36
        out (VP4),a
        call iod
        ld hl,lmmv_r
        ld b,14
cf_1:   ld a,(hl)
        out (VP3),a
        call iod
        inc hl
        djnz cf_1
        ld a,52
        ld e,20h
        call wr_reg
        call ce_wait
        ld hl,8080h
        ld de,RDB
        call cg_set
        call zrr
        ld bc,2048
        ld a,5Ah
        jp cmp_c
lmmv_r: dw 128,128,64,32        ; DX, DY, NX, NY (R#36-R#43)
        db 0,0Ch,0FFh,0FFh,5Ah,5Ah  ; ARG, LOP, WM, FC

rdb_fill:
        ld hl,RDB
        ld de,RDB+1
        ld bc,2047
        ld (hl),a
        ldir
        ret
cmp_n:  ld hl,0                 ; BC bytes of PATB against RDB: HL = those that differ
        ld (errc),hl
        ld hl,PATB
        ld de,RDB
cn_1:   ld a,(de)
        cp (hl)
        call nz,err_inc
        inc hl
        inc de
        dec bc
        ld a,b
        or c
        jr nz,cn_1
        ld hl,(errc)
        ret
cmp_tp: ld hl,0                 ; the same, PATB's 0 pixels leaving the background (96h)
        ld (errc),hl
        ld hl,PATB
        ld de,RDB
ct_1:   ld a,(hl)
        call tp4
        ex de,hl
        cp (hl)
        ex de,hl
        call nz,err_inc
        inc hl
        inc de
        dec bc
        ld a,b
        or c
        jr nz,ct_1
        ld hl,(errc)
        ret
cmp_c:  ld (c_val),a            ; BC bytes of RDB against A
        ld hl,0
        ld (errc),hl
        ld hl,RDB
cq_1:   ld a,(c_val)
        cp (hl)
        call nz,err_inc
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,cq_1
        ld hl,(errc)
        ret
err_inc:
        push hl
        ld hl,(errc)
        inc hl
        ld (errc),hl
        pop hl
        ret
tp4:    push bc
        ld c,a
        and 0F0h
        jr nz,tq_1
        ld a,90h
tq_1:   ld b,a
        ld a,c
        and 0Fh
        jr nz,tq_2
        ld a,06h
tq_2:   or b
        pop bc
        ret

; --- the interrupts (P1, the display on)
int_t:  call prog_step
        ld hl,md_p1
        ld a,82h
        call set_mode
        ld a,10                 ; HI at line 100, x 0
        ld e,100
        call wr_reg
        ld a,11
        ld e,0
        call wr_reg
        ld a,12
        ld e,0
        call wr_reg
        ld a,9
        ld e,0
        call wr_reg
        ld a,7
        out (VP6),a
        in a,(99h)
        call cnt_0
        call win_start
iw_1:   in a,(VP6)              ; the flags polled, the interrupts off
        and 3
        jr z,iw_3
        out (VP6),a
        rra
        jr nc,iw_2
        ld hl,(cnt_a)
        inc hl
        ld (cnt_a),hl
iw_2:   rra
        jr nc,iw_3
        ld hl,(cnt_b)
        inc hl
        ld (cnt_b),hl
iw_3:   in a,(99h)
        rla
        jr nc,iw_4
        ld hl,(cnt_c)
        inc hl
        ld (cnt_c),hl
iw_4:   call win_tick
        jr nz,iw_1
        ld hl,(cnt_a)
        ld (ints),hl
        ld hl,(cnt_b)
        ld (ints+2),hl
        ld hl,(cnt_c)
        ld (ints+4),hl
        call prog_step
        ld a,1
        call w_im1
        ld (ints+6),hl
        ld (intall),de
        ld a,2
        call w_im1
        ld (ints+8),hl
        ld (intall+2),de
        call prog_step
        ld a,1
        call w_im2
        ld (ints+10),hl
        ld (intall+4),de
        ld a,2
        call w_im2
        ld (ints+12),hl
        ld (intall+6),de
        call prog_step
        xor a                   ; the V9958's frame interrupt alone (IM 1, H.TIMI)
        ld (imask),a
        call hooks_on
        call cnt_0
        call win_start
        ei
iv_1:   call win_tick
        jr nz,iv_1
        di
        call hooks_off
        ld hl,(cnt_c)
        ld (ints+14),hl
        ret

cnt_0:  ld hl,0
        ld (cnt_a),hl
        ld (cnt_b),hl
        ld (cnt_c),hl
        ret
w_arm:  call cnt_0              ; the V9990's flags cleared, R#9 = imask, the second started
        ld a,7
        out (VP6),a
        ld a,(imask)
        ld e,a
        ld a,9
        call wr_reg
        jp win_start
w_off:  ld a,9
        ld e,0
        call wr_reg
        ld a,7
        out (VP6),a
        ret
w_im1:  ld (imask),a            ; IM 1 through the BIOS (H.KEYI): HL = interrupts with the flag, DE = all
        call hooks_on
        call ie0_off
        call w_arm
        im 1
        ei
wa_1:   call win_tick
        jr nz,wa_1
        di
        call w_off
        call ie0_on
        call hooks_off
        ld hl,(cnt_b)
        ld de,(cnt_a)
        ret
w_im2:  ld (imask),a            ; IM 2 (the table at IM2T, any vector reaches IM2J), as the game
        ld hl,IM2T
        ld de,IM2T+1
        ld bc,256
        ld (hl),0E5h
        ldir
        ld a,0C3h
        ld (IM2J),a
        ld hl,isr2
        ld (IM2J+1),hl
        call ie0_off
        call w_arm
        ld a,IM2T/256
        ld i,a
        im 2
        ei
wb_1:   call win_tick
        jr nz,wb_1
        di
        im 1
        call w_off
        call ie0_on
        ld hl,(cnt_b)
        ld de,(cnt_a)
        ret
isr2:   push af
        push hl
        ld hl,(cnt_a)
        inc hl
        ld (cnt_a),hl
        in a,(99h)
        in a,(VP6)
        ld hl,imask
        and (hl)
        jr z,is_1
        out (VP6),a
        ld hl,(cnt_b)
        inc hl
        ld (cnt_b),hl
is_1:   pop hl
        pop af
        ei
        reti
isr1:   ld hl,(cnt_a)           ; H.KEYI: every interrupt (the BIOS keeps the registers)
        inc hl
        ld (cnt_a),hl
        in a,(VP6)
        ld hl,imask
        and (hl)
        ret z
        out (VP6),a
        ld hl,(cnt_b)
        inc hl
        ld (cnt_b),hl
        ret
isrt:   ld hl,(cnt_c)           ; H.TIMI: the V9958's frame
        inc hl
        ld (cnt_c),hl
        ret
hooks_on:
        ld hl,H_KEYI
        ld de,hk_save
        ld bc,10
        ldir
        ld hl,isr1
        ld de,H_KEYI
        call hk_put
        ld hl,isrt
        ld de,H_TIMI
hk_put: ld a,0C3h
        ld (de),a
        inc de
        ld a,l
        ld (de),a
        inc de
        ld a,h
        ld (de),a
        inc de
        ld a,0C9h
        ld (de),a
        inc de
        ld (de),a
        ret
hooks_off:
        ld hl,hk_save
        ld de,H_KEYI
        ld bc,10
        ldir
        ret
ie0_off:
        ld a,(RG1SAV)
        and 0DFh
        out (99h),a
        ld a,81h
        out (99h),a
        in a,(99h)
        ret
ie0_on: ld a,(RG1SAV)
        out (99h),a
        ld a,81h
        out (99h),a
        ret

win_start:                      ; a second: 255,682 counts of the system timer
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

; --- the OPL4
opl_t:  call prog_step
        ld a,0C4h
        ld (o_stp),a
        in a,(0C4h)
        ld (o_st0),a
        ld c,0C4h
        call opl_det
        ld (o_det),a
        cp 0C0h
        jr nz,ot_1
        ld c,0C6h               ; NEW = NEW2 = 1 (105h): the wave part's registers
        ld a,05h
        ld e,03h
        call fm_w
        ld a,02h
        call wv_r
        ld (o_id),a
        call wv_ram
        call busy_t
ot_1:   in a,(0C0h)
        ld (o_c0st),a
        ld c,0C0h
        call opl_det
        ld (o_c0det),a
        ld a,0C4h
        ld (o_stp),a
        ret
opl_det:                        ; C = an OPL's status port: A = the status's bits 7-5 after timer 1 ran out (C0h: an
        ld a,c                  ; OPL), 0 when it reads FFh, 1 when its flags do not clear
        ld (o_stp),a
        in a,(c)
        inc a
        ret z
        ld a,04h
        ld e,60h
        call fm_w
        ld a,04h
        ld e,80h
        call fm_w
        call o_st
        and 0E0h
        ld a,1
        ret nz
        ld a,02h
        ld e,0FFh
        call fm_w
        ld a,04h
        ld e,21h
        call fm_w
        call tw100
        call o_st
        and 0E0h
        push af
        ld a,04h
        ld e,60h
        call fm_w
        ld a,04h
        ld e,80h
        call fm_w
        pop af
        ret
o_st:   push bc
        ld a,(o_stp)
        ld c,a
        in a,(c)
        pop bc
        ret
fm_w:   out (c),a               ; C = the address port, A = the register, E = the value (data at C + 1)
        call o_wait
        inc c
        out (c),e
        call o_wait
        dec c
        ret
o_wait: push bc                 ; BUSY polled 255 times at most (the longest kept), then about 4 us
        ld a,(o_stp)
        ld c,a
        ld b,0
ow_1:   in a,(c)
        rra
        jr nc,ow_2
        inc b
        ld a,b
        cp 255
        jr c,ow_1
ow_2:   ld a,(o_bmax)
        cp b
        jr nc,ow_3
        ld a,b
        ld (o_bmax),a
ow_3:   ld b,12
ow_4:   djnz ow_4
        pop bc
        ret
wv_w:   out (7Eh),a             ; the wave part's register A = E
        call o_wait
        ld a,e
        out (7Fh),a
        jp o_wait
wv_r:   out (7Eh),a
        call o_wait
        in a,(7Fh)
        ret
tw100:  in a,(0E6h)             ; 100 counts (391 us), at most 65,536 turns
        ld d,a
        ld hl,0
tw_1:   in a,(0E6h)
        sub d
        cp 100
        ret nc
        dec hl
        ld a,h
        or l
        jr nz,tw_1
        ret
wv_ram: ld a,02h                ; the wave RAM from 200000h in 128 KiB blocks (signatures k, k xor A5h, k from
        call wv_r               ; block 15 down, read back from 0 up: a mirror shows a later block's)
        and 1Eh
        or 01h
        ld e,a
        ld a,02h
        call wv_w
        ld b,15
wm_1:   push bc
        ld a,b
        call wv_adr
        pop bc
        push bc
        ld e,b
        ld a,6
        call wv_w
        ld a,b
        xor 0A5h
        ld e,a
        ld a,6
        call wv_w
        ld e,b
        ld a,6
        call wv_w
        pop bc
        dec b
        jp p,wm_1
        ld b,0
wm_2:   push bc
        ld a,b
        call wv_adr
        ld a,6
        call wv_r
        ld d,a
        ld a,6
        call wv_r
        ld e,a
        ld a,6
        call wv_r
        ld l,a
        pop bc
        ld a,b
        xor 0A5h
        ld c,a
        ld a,d
        cp b
        jr nz,wm_3
        ld a,e
        cp c
        jr z,wm_4
wm_3:   ld a,e                  ; (a read latch: the signature one byte later)
        cp b
        jr nz,wm_5
        ld a,l
        cp c
        jr nz,wm_5
wm_4:   inc b
        ld a,b
        cp 16
        jr c,wm_2
wm_5:   ld a,b
        ld (o_ram),a
        ld a,02h
        call wv_r
        and 1Eh
        ld e,a
        ld a,02h
        jp wv_w
wv_adr: add a,a                 ; A = the block: registers 3-5 = 20h + 2A, 0, 0
        add a,20h
        ld e,a
        ld a,3
        call wv_w
        ld e,0
        ld a,4
        call wv_w
        ld e,0
        ld a,5
        jp wv_w
busy_t: xor a                   ; BUSY's longest over 32 FM writes (20h-3Fh, keys off) and 32 wave writes (register 5)
        ld (o_bmax),a
        ld b,32
bt_1:   push bc
        ld a,b
        add a,1Fh
        ld e,0
        ld c,0C4h
        call fm_w
        pop bc
        djnz bt_1
        ld a,(o_bmax)
        ld (o_bfm),a
        xor a
        ld (o_bmax),a
        ld b,32
bt_2:   push bc
        ld e,b
        ld a,5
        call wv_w
        pop bc
        djnz bt_2
        ld a,(o_bmax)
        ld (o_bwv),a
        ret

; --- the result code: a bit for each finding that is not as expected
mkcode: ld a,(v9ok)
        or a
        jr nz,mk_1
        xor a
        call setbit
        jp mk_o
mk_1:   ld a,(rgbad)
        ld hl,rgbad+1
        or (hl)
        inc hl
        or (hl)
        ld a,1
        call nz,setbit
        ld a,(vszn)
        cp 4
        ld a,2
        call nz,setbit
        ld c,0
mk_2:   push bc
        call terr
        pop bc
        jr z,mk_3
        ld hl,tbit
        ld b,0
        add hl,bc
        ld a,(hl)
        call setbit
mk_3:   inc c
        ld a,c
        cp 15
        jr c,mk_2
        ld a,(lmto)
        ld hl,lmto+1
        or (hl)
        inc hl
        or (hl)
        ld a,9
        call nz,setbit
        ld a,(paler)
        ld hl,palrr
        or (hl)
        ld a,12
        call nz,setbit
        ld hl,cmde
        ld b,10
        ld a,(cetmo)
mk_4:   or (hl)
        inc hl
        djnz mk_4
        or a
        ld a,13
        call nz,setbit
        ld hl,(ints)
        call inr60
        ld hl,(ints+2)
        call z,inr60
        ld a,14
        call nz,setbit
        ld hl,(ints+6)
        call inr60
        ld hl,(ints+8)
        call z,inr60
        ld a,15
        call nz,setbit
        ld hl,(ints+10)
        call inr60
        ld hl,(ints+12)
        call z,inr60
        ld a,16
        call nz,setbit
        ld hl,(ints+4)
        ld de,45*256+65
        call inr
        ld hl,(ints+14)
        ld de,45*256+65
        call z,inr
        ld a,17
        call nz,setbit
mk_o:   ld a,(o_det)
        cp 0C0h
        jr z,mk_5
        ld a,18
        call setbit
        jr mk_6
mk_5:   ld a,(o_id)
        and 0E0h
        cp 20h
        ld a,19
        call nz,setbit
        ld a,(o_ram)
        or a
        ld a,20
        call z,setbit
        ld a,(o_bfm)
        cp 255
        ld a,23
        call z,setbit
        ld a,(o_bwv)
        cp 255
        ld a,23
        call z,setbit
mk_6:   ld a,(isr8)
        or a
        ld a,21
        call z,setbit
        ld a,(tmok)
        or a
        ld a,22
        call z,setbit
        ret
tbit:   db 3,4,5,6,6,6,7,7,7,7,7,8,9,10,11    ; each test's bit
terr:   xor a                   ; C = a test: NZ when a column saw errors
te_1:   push af
        call resp
        ld a,(hl)
        inc hl
        or (hl)
        jr nz,te_2
        pop af
        inc a
        cp 3
        jr c,te_1
        xor a
        ret
te_2:   pop af
        or 1
        ret
inr60:  ld de,55*256+65         ; NZ when HL is not in 55-65
inr:    ld a,h                  ; NZ when HL is not in D-E
        or a
        jr nz,ir_1
        ld a,l
        cp d
        jr c,ir_1
        ld a,e
        cp l
        jr c,ir_1
        xor a
        ret
ir_1:   or 1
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

v9_end: ld a,9                  ; the V9990 quiet: its interrupts off, the display off on entry 0's colour,
        ld e,0                  ; green when its tests (bits 1-17) passed, red when not
        call wr_reg
        ld a,7
        out (VP6),a
        call pal_0
        ld a,(rcode)
        ld hl,rcode+1
        or (hl)
        ld b,a
        ld a,(rcode+2)
        and 03h
        or b
        ld hl,c_grn
        jr z,ve_1
        ld hl,c_red
ve_1:   ld b,3
ve_2:   ld a,(hl)
        out (VP1),a
        call iod
        inc hl
        djnz ve_2
        ld a,15
        ld e,0
        call wr_reg
        ld a,8
        ld e,02h
        jp wr_reg
c_grn:  db 0,24,0
c_red:  db 24,0,0
