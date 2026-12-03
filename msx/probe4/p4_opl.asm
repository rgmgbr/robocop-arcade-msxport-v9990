; msx/probe4/p4_opl.asm (included by p4_ram.asm): the OPL4 as test ROM 28 finds and drives it.
; - (PR3) raw reads of C4h-C7h (the FM's ports) and 7Eh-7Fh (the wave part's), three each, at the start (before any
;   write, the CPU as the BIOS left it) and again on the R800;
; - (TM2B) msx/opl4/player.asm opl_init's detection, the reference game's way: C4h's status; if anything drives it (not
;   FFh), BUSY and LD (bits 1-0) polled clear for about 250 ms at most (oi_bz; a timeout sets op_fix: fixed waits);
;   105h = 03h (C6h, C7h); the wave part's ID (register 2, bits 7-5 = 001): an OPL4, its timers stopped and masked;
; - (TM3B) the wave part's accesses each after BUSY and LD read clear (player.asm wv_w, wv_bz: 200 counts of the
;   system timer, 782 us, at most; a deadline sets op_fix): 4 bytes written into the wave memory at 200000h
;   (register 2 = 11h, 3-5, 6) and 5 read back (a read latch may show them one byte late).
; The probe keeps each wait's time and the deadlines reached.

opl_raw:                        ; HL = 18 bytes: C4h, C5h, C6h, C7h, 7Eh, 7Fh read three times each (no write)
        ld de,or_ports
        ld b,6
or_1:   ld a,(de)
        inc de
        push bc
        ld c,a
        ld b,3
or_2:   in a,(c)
        ld (hl),a
        inc hl
        call iod
        djnz or_2
        pop bc
        djnz or_1
        ret
or_ports: db 0C4h,0C5h,0C6h,0C7h,7Eh,7Fh

opl_t:  call prog_step
        xor a                   ; (opl_init, TM2B) the OPL4 first, as the reference game finds it, no timer test
        ld (o_fix),a
        in a,(0C4h)
        ld (o_st),a
        inc a
        jr nz,ot_s
        inc a                   ; C4h FFh: the status never read (fixed waits)
        ld (o_fix),a
        jr ot_n
ot_s:   call oi_bz
ot_n:   ld a,(o_fix)
        ld (o_fix0),a
        ld de,0503h             ; 105h = 03h (NEW, NEW2)
        call fm_w2
        ld a,2                  ; the wave part's ID
        call wv_r
        ld (o_id),a
        and 0E0h
        cp 20h
        ret nz                  ; not an OPL4
        ld a,1
        ld (o_on),a
        ld de,0460h             ; its timers stopped and masked, their flags and its IRQ reset
        call fm_w
        ld de,0480h
        call fm_w
        ld de,0211h             ; (TM3B) the wave memory: register 2 = 11h, 200000h, 4 bytes by register 6
        call wv_w
        call o_adr
        ld hl,o_pat
        ld b,4
ow_1:   ld d,6
        ld e,(hl)
        call wv_w
        inc hl
        djnz ow_1
        call o_adr              ; read back: 5 reads of register 6, each after BUSY and LD clear
        ld hl,o_mem
        ld b,5
ow_2:   call wv_bz
        ld a,6
        call wv_r
        ld (hl),a
        inc hl
        djnz ow_2
        ld de,0210h             ; memory access off
        call wv_w
        ld hl,o_mem             ; the 4 bytes back (or one late)
        call ov_m
        jr z,ow_3
        ld hl,o_mem+1
        call ov_m
        ret nz
ow_3:   ld a,1
        ld (o_memok),a
        ret
ov_m:   ld de,o_pat
        ld b,4
om_1:   ld a,(de)
        cp (hl)
        ret nz
        inc hl
        inc de
        djnz om_1
        ret
o_pat:  db 5Ah,0A5h,3Ch,0C3h
o_adr:  ld de,0320h
        call wv_w
        ld de,0400h
        call wv_w
        ld de,0500h
        jr wv_w

fm_w2:  ld c,0C6h               ; (player.asm) bank 1's register D = E
        jr fw_1
fm_w:   ld c,0C4h               ; bank 0's register D = E
fw_1:   out (c),d
        call fm_dl
        inc c
        out (c),e
fm_dl:  push bc                 ; (TM2B) the fixed wait after an access
        ld b,4
fdl_1:  djnz fdl_1
        pop bc
        ret
wv_w:   call wv_bz              ; (TM3B) the wave part's register D = E, each access after BUSY and LD read clear
        ld a,d
        out (7Eh),a
        call fm_dl
        call wv_bz
        ld a,e
        out (7Fh),a
        jr fm_dl
wv_r:   out (7Eh),a             ; A = the wave part's register A
        call fm_dl
        in a,(7Fh)
        jr fm_dl
wv_bz:  ld a,(o_fix)            ; (TM3B) C4h's bits 1-0 polled clear while op_fix is 0, 200 counts (782 us) at most:
        or a                    ; past it op_fix 1 (the status not used again). (the probe) the longest wait kept,
        ret nz                  ; the deadlines counted
        push bc
        in a,(0E6h)
        ld b,a
wbz_1:  in a,(0C4h)
        and 3
        jr z,wbz_2
        in a,(0E6h)
        sub b
        cp 200
        jr c,wbz_1
        ld a,1
        ld (o_fix),a
        ld a,(o_wvto)
        inc a
        ld (o_wvto),a
wbz_2:  in a,(0E6h)
        sub b
        ld b,a
        ld a,(o_wvmax)
        cp b
        jr nc,wbz_3
        ld a,b
        ld (o_wvmax),a
wbz_3:  pop bc
        ret
oi_bz:  call tread              ; (TM2B) BUSY and LD polled clear for about 250 ms at most: 250 steps of E7h (1.0 ms),
        ld (t0),hl              ; 4 x 65,536 polls should the timer stand still; a timeout sets op_fix. (the probe)
        in a,(0E7h)             ; its time kept (o_bzt, counts)
        ld c,a
        ld de,250
        ld hl,0
        ld b,4
obz_1:  in a,(0C4h)
        and 3
        jr z,obz_4
        in a,(0E7h)
        cp c
        jr z,obz_2
        ld c,a
        dec de
        ld a,d
        or e
        jr z,obz_3
obz_2:  dec hl
        ld a,h
        or l
        jr nz,obz_1
        djnz obz_1
obz_3:  ld a,1
        ld (o_fix),a
obz_4:  call tsince
        ld (o_bzt),hl
        ret
