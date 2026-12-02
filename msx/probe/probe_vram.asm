; msx/probe/probe_vram.asm (included by probe_ram.asm): the V9990's registers, VRAM size and VRAM write/read tests.

v9_all: ld hl,md_b8             ; each game mode's registers as the game writes them, read back
        ld a,0C2h
        call set_mode
        ld a,2
        call chk_mode
        ld hl,md_b4
        ld a,0C2h
        call set_mode
        ld a,1
        call chk_mode
        ld hl,md_p1
        ld a,82h
        call set_mode
        xor a
        call chk_mode
        call prog_step
        call vsize
        call vtests
        call prog_step
        call pace
        ld hl,md_p1
        ld a,82h
        call set_mode
        call prog_step
        call pal_t
        call cmd_t
        ld a,(tmok)
        or a
        ret z
        jp int_t

; the game's modes: the count, then R#6 on (R#8 replaced by the caller's)
md_p1:  db 23, 05h,0,02h,0,0,0,0,1,0,0,0,24h,01h,0,0,24h,01h,0,0,0Ch,0,0,0  ; play: msx/v9k/v9r.asm rg_p1
md_b4:  db 19, 81h,00h,42h,0,0,0,0,00h,0,00h,0,00h,40h,0,0,0,0,0,0          ; title, front: v9front.asm fv_rg
md_b8:  db 3, 82h,00h,42h                                                   ; boot: v9boot.asm vo_rgb

set_mode:                       ; HL = a mode's table, A = R#8: one auto-increment run from R#6 by OTIR, as the game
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

chk_mode:                       ; A = the mode (0 P1, 1 B4, 2 B8): its registers read back (R#13, R#14, R#28 write-only)
        ld (md_i),a
        ld hl,mdbuf
        ld c,6
        ld a,(md_n)
        ld b,a
ck_1:   ld a,c
        cp 13
        jr z,ck_3
        cp 14
        jr z,ck_3
        cp 28
        jr z,ck_3
        push bc
        push hl
        call rd_reg
        pop hl
        pop bc
        cp (hl)
        jr z,ck_3
        push hl
        push af
        ld a,(md_i)
        ld e,a
        ld d,0
        ld hl,rgbad
        add hl,de
        inc (hl)
        ld a,(hl)
        dec a
        jr nz,ck_2
        ld hl,rgreg
        add hl,de
        ld (hl),c
        ld hl,rgval
        add hl,de
        pop af
        ld (hl),a
        push af
ck_2:   pop af
        pop hl
ck_3:   inc hl
        inc c
        djnz ck_1
        ret

vsize:                          ; signatures at 70000h, 50000h, 30000h, 10000h, read back from 10000h up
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

gen_pat:                        ; PATB: byte i = (i's low XOR 29 x i's high) + seed, a new seed each time
        ld a,(seed)
        add a,35h
        ld (seed),a
        ld c,a
        ld hl,PATB
        ld d,0
gp_1:   ld a,d
        ld e,a
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a
        sub e
        sub e
        sub e
        ld e,a
        ld b,0
gp_2:   ld a,l
        xor e
        add a,c
        ld (hl),a
        inc hl
        djnz gp_2
        inc d
        ld a,h
        cp 0C0h
        jr nz,gp_1
        ret

cmp16:                          ; HL = the bytes of RDB that differ from PATB's (16 KiB)
        ld hl,PATB
        ld de,RDB
        ld bc,0
cm_1:   ld a,(de)
        cp (hl)
        jr z,cm_2
        inc bc
cm_2:   inc de
        inc hl
        ld a,h
        cp 0C0h
        jr nz,cm_1
        ld h,b
        ld l,c
        ret

; --- the reference pace (the Z80's plain loop, about 13 us a byte): lines of zr_bpl bytes (0 = 256) at zr_adr, zr_pitch apart, from or to zr_buf, on the Z80
zr16:   ld (zr_buf),hl          ; HL = the buffer: VRAM 0-3FFFh as 64 lines of 256
        ld hl,0
        ld (zr_adr),hl
        xor a
        ld (zr_adr+2),a
        ld (zr_bpl),a
        ld h,1
        ld (zr_pitch),hl
        ld a,64
        ld (zr_lines),a
        ret
zwrite16:                       ; PATB to VRAM 0 at the reference pace: HL = its counts
        ld hl,PATB
        call zr16
        call cpu_z80
        call tstart
        call zr_w
        call tstop
        ld (tmp_t),hl
        call cpu_r8
        ld hl,(tmp_t)
        ret
zread16:
        ld hl,RDB
        call zr16
zrr:    call cpu_z80
        call zr_r
        jp cpu_r8
zrw:    call cpu_z80
        call zr_w
        jp cpu_r8
zr_w:   ld a,(zr_lines)
        ld (zr_cnt),a
zw_1:   ld hl,(zr_adr)
        ld a,(zr_adr+2)
        call vwa
        ld hl,(zr_buf)
        ld a,(zr_bpl)
        ld e,a
zw_2:   ld a,(hl)
        out (VP0),a
        inc hl
        dec e
        jr nz,zw_2
        ld (zr_buf),hl
        call zr_next
        ld hl,zr_cnt
        dec (hl)
        jr nz,zw_1
        ret
zr_r:   ld a,(zr_lines)
        ld (zr_cnt),a
zq_1:   ld hl,(zr_adr)
        ld a,(zr_adr+2)
        call vra
        ld hl,(zr_buf)
        ld a,(zr_bpl)
        ld e,a
zq_2:   in a,(VP0)
        ld (hl),a
        inc hl
        dec e
        jr nz,zq_2
        ld (zr_buf),hl
        call zr_next
        ld hl,zr_cnt
        dec (hl)
        jr nz,zq_1
        ret
zr_next:
        ld hl,(zr_adr)
        ld de,(zr_pitch)
        add hl,de
        ld (zr_adr),hl
        ld a,(zr_adr+2)
        adc a,0
        ld (zr_adr+2),a
        ret

; --- the VRAM table: 3 columns (P1 display on, P1 display off, B1 4 bits display on) x 15 tests
vtests: xor a
        ld (col),a
vt_1:   ld a,(col)
        ld hl,md_p1
        ld b,82h
        or a
        jr z,vt_2
        ld b,02h
        dec a
        jr z,vt_2
        ld hl,md_b4
        ld b,0C2h
vt_2:   ld a,b
        call set_mode
        xor a
        ld (tst),a
vt_3:   call prog_step
        call gen_pat
        ld a,(tst)
        call vt_run             ; HL = the counts, RDB = what was read
        ld (tmp_t),hl
        call cmp16
        push hl
        ld a,(tst)
        ld c,a
        ld a,(col)
        call resp
        pop de
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld de,(tmp_t)
        ld (hl),e
        inc hl
        ld (hl),d
        ld hl,tst
        inc (hl)
        ld a,(hl)
        cp 15
        jr c,vt_3
        ld hl,col
        inc (hl)
        ld a,(hl)
        cp 3
        jr c,vt_1
        ret

resp:                           ; A = the column, C = the test: HL = its entry in resv
        ld b,a
        add a,a
        add a,a
        add a,a
        add a,a
        sub b
        add a,c
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,resv
        add hl,de
        ret

vt_run: or a                    ; A = the test
        jp z,t_ref
        dec a
        jp z,t_otir
        cp 10
        jr nc,vr_1
        dec a
        jp t_nop
vr_1:   sub 10
        jp z,t_z80
        dec a
        jp z,t_lmmc
        dec a
        jp z,t_inir
        jp t_rslow

t_ref:  call zwrite16           ; 0: the reference pace both ways
        push hl
        call zread16
        pop hl
        ret
t_otir: call vwa0               ; 1: the R800's OTIR (the game's way)
        call tstart
        ld hl,PATB
        ld bc,VP0
        ld e,64
        call mt_otir
        call tstop
        push hl
        call zread16
        pop hl
        ret
t_nop:  call build_wl           ; 2-10: OUTI and A NOPs a byte
        call vwa0
        call tstart
        ld hl,PATB
        ld bc,VP0
        ld e,64
        call wloop
        call tstop
        push hl
        call zread16
        pop hl
        ret
t_z80:  call vwa0               ; 11: the Z80's OTIR
        call cpu_z80
        call tstart
        ld hl,PATB
        ld bc,VP0
        ld e,64
        call mt_otir
        call tstop
        ld (tmp_t),hl
        call cpu_r8
        call zread16
        ld hl,(tmp_t)
        ret
t_inir: call zwrite16           ; 13: the R800's INIR
        call vra0
        call tstart
        ld hl,RDB
        ld bc,VP0
        ld e,64
        call mt_inir
        jp tstop
t_rslow:
        call zwrite16           ; 14: a slow R800 loop
        call vra0
        call tstart
        ld hl,RDB
        call mt_rslow
        jp tstop
t_lmmc: call ce_wait            ; 12: LMMC, TR polled, 256 polls a byte at most
        ld a,36
        out (VP4),a
        call iod
        ld a,(col)
        ld hl,lm_p1
        cp 2
        jr nz,tl_1
        ld hl,lm_b4
tl_1:   ld b,12
tl_2:   ld a,(hl)
        out (VP3),a
        call iod
        inc hl
        djnz tl_2
        ld a,52
        ld e,10h
        call wr_reg
        call tstart
        ld hl,PATB
        ld de,16384
tl_3:   ld b,0
tl_4:   in a,(VP5)
        rla
        jr c,tl_5
        djnz tl_4
        jr tl_to
tl_5:   ld a,(hl)
        out (VP2),a
        inc hl
        dec de
        ld a,d
        or e
        jr nz,tl_3
        call tstop
        ld (tmp_t),hl
        call ce_wait
        jr tl_6
tl_to:  call tstop
        ld (tmp_t),hl
        ld a,(col)
        ld e,a
        ld d,0
        ld hl,lmto
        add hl,de
        ld (hl),1
        ld a,52
        ld e,0
        call wr_reg
tl_6:   call zread16
        ld hl,(tmp_t)
        ret
lm_p1:  dw 0,0,256,128          ; DX, DY, NX, NY: 16 KiB at 0 (P1, layer A's space: a line 128 bytes, as the game)
        db 0,0Ch,0FFh,0FFh      ; ARG, LOP (copy), WM
lm_b4:  dw 0,0,256,128          ; B1 at 4 bits: a line 128 bytes
        db 0,0Ch,0FFh,0FFh

mt_otir: otir                    ; HL, C = the port, B = 0, E = 64 runs of 256
        dec e
        jr nz,mt_otir
        ret
mt_inir: inir
        dec e
        jr nz,mt_inir
        ret
mt_rslow:
        ld de,16384
rs_1:   in a,(VP0)
        ld (hl),a
        inc hl
        ld b,R8D
rs_2:   djnz rs_2
        dec de
        ld a,d
        or e
        jr nz,rs_1
        ret

build_wl:                       ; A = the NOPs: wloop = outi, A x nop, jr nz,wloop, dec e, jr nz,wloop, ret
        ld hl,wloop
        ld (hl),0EDh
        inc hl
        ld (hl),0A3h
        inc hl
        or a
        jr z,bw_2
        ld b,a
bw_1:   ld (hl),0
        inc hl
        djnz bw_1
bw_2:   ld (hl),20h
        inc hl
        call bw_off
        ld (hl),1Dh
        inc hl
        ld (hl),20h
        inc hl
        call bw_off
        ld (hl),0C9h
        ret
bw_off: ld de,wloop             ; (HL) = the offset back to wloop, HL past it
        ex de,hl
        or a
        sbc hl,de
        dec hl
        ex de,hl
        ld (hl),e
        inc hl
        ret

pace:                           ; the R800's OTIR to P#4 and INIR from P#5: ports that need no wait
        call tstart
        ld hl,PATB
        ld bc,VP4
        ld e,64
        call mt_otir
        call tstop
        ld (pace4),hl
        call tstart
        ld hl,RDB
        ld bc,VP5
        ld e,64
        call mt_inir
        call tstop
        ld (pace5),hl
        ret

ce_wait:                        ; CE polled 65,536 times at most (then the command stopped, cetmo set)
        ld bc,0
cw_1:   in a,(VP5)
        rra
        ret nc
        dec bc
        ld a,b
        or c
        jr nz,cw_1
        ld a,1
        ld (cetmo),a
        ld a,52
        ld e,0
        jp wr_reg
