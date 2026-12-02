; msx/probe3/p3_opl.asm (included by p3_ram.asm): T4, the OPL4. PR2 read FFh at C4h and C0h on the tester's machine,
; where a reference turbo R + V9990 + OPL4 game plays its music on the OPL4. Here, in this order:
; - raw reads of C4h-C7h (the FM's ports) and 7Eh-7Fh (the wave part's), three each, at the start (before any write,
;   the CPU as the BIOS left it) and again after the R800 is on;
; - the reference game's way (build/archive/tm1/tm1.md): C4h's status (FFh: none, to it); C4h's bits 1-0 (BUSY, LD)
;   polled clear before every access, 65,536 polls at most; 105h = 02h (C6h, C7h: NEW2 only); the wave part's ID
;   (register 2, bits 7-5 = 001); a short wave-memory write and read-back (register 2 = 11h, 3-5 = 200000h, 6);
; - the edition's own detection, as msx/opl4/player.asm oi_tst and opl_init do it: C4h not FFh; BUSY and LD clear
;   within 100 us; the timers' flags reset (04h = 60h, 80h) and read 0; timer 1 run (02h = FFh, 04h = 21h) for 391 us
;   and the status's bits 7-5 = C0h (IRQ and FT1); 105h = 03h; the wave part's ID.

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
        ld hl,raw1              ; again on the R800 (the game's CPU), still before any write
        call opl_raw
        call ref_t
        call g_t
opl_verd:                       ; ref_ok: C4h not FFh, no poll timed out, ID 001; mem_ok: the 4 bytes back (or one late)
        ld a,(ref_st)
        inc a
        jr z,ov_1
        ld a,(ref_to)
        or a
        jr nz,ov_1
        ld a,(ref_id)
        and 0E0h
        cp 20h
        jr nz,ov_1
        ld a,1
        ld (ref_ok),a
ov_1:   ld hl,ref_mem
        call ov_m
        jr z,ov_2
        ld hl,ref_mem+1
        call ov_m
        ret nz
ov_2:   ld a,1
        ld (mem_ok),a
        ret
ov_m:   ld de,ref_pat
        ld b,4
om_1:   ld a,(de)
        cp (hl)
        ret nz
        inc hl
        inc de
        djnz om_1
        ret

; --- the reference game's way
ref_t:  in a,(0C4h)
        ld (ref_st),a
        call ref_bz
        ld a,05h                ; 105h = 02h: NEW2 only
        out (0C6h),a
        call ref_bz
        ld a,02h
        out (0C7h),a
        call ref_bz
        ld a,02h                ; the wave part's register 2: the ID in bits 7-5
        out (7Eh),a
        call ref_bz
        in a,(7Fh)
        ld (ref_id),a
        ld de,0211h             ; register 2 = 11h (memory access, as its upload)
        call ref_ww
        call ref_adr            ; 200000h: 4 bytes by register 6
        call ref_bz
        ld a,6
        out (7Eh),a
        ld hl,ref_pat
        ld b,4
rt_1:   call ref_bz
        ld a,(hl)
        out (7Fh),a
        inc hl
        djnz rt_1
        call ref_adr            ; read back: 5 reads of register 6 (a read latch shows them one byte late)
        call ref_bz
        ld a,6
        out (7Eh),a
        ld hl,ref_mem
        ld b,5
rt_2:   call ref_bz
        in a,(7Fh)
        ld (hl),a
        inc hl
        djnz rt_2
        ld de,0210h             ; memory access off
ref_ww: call ref_bz             ; the wave part's register D = E, each access after the poll
        ld a,d
        out (7Eh),a
        call ref_bz
        ld a,e
        out (7Fh),a
        ret
ref_adr:
        ld de,0320h
        call ref_ww
        ld de,0400h
        call ref_ww
        ld de,0500h
        jr ref_ww
ref_pat: db 5Ah,0A5h,3Ch,0C3h
ref_bz:                         ; C4h's bits 1-0 polled until clear, 65,536 polls at most: the longest kept (ref_pol),
        push hl                 ; the timeouts counted (ref_to)
        push de
        ld hl,0
rz_1:   in a,(0C4h)
        and 3
        jr z,rz_2
        inc hl
        ld a,h
        or l
        jr nz,rz_1
        dec hl
        ld a,(ref_to)
        inc a
        jr z,rz_2
        ld (ref_to),a
rz_2:   ex de,hl
        ld hl,(ref_pol)
        or a
        sbc hl,de
        jr nc,rz_3
        ld (ref_pol),de
rz_3:   pop de
        pop hl
        ret

; --- the edition's own detection (msx/opl4/player.asm oi_tst at C4h, then opl_init's ID read)
g_t:    ld a,1
        ld (g_why),a
        in a,(0C4h)
        ld (g_st),a
        inc a
        ret z                   ; 1: C4h reads FFh
        ld a,2
        ld (g_why),a
        call g_bz
        ret c                   ; 2: BUSY or LD held over 100 us
        ld de,0460h             ; the timers masked, their flags reset
        call g_fw
        ld de,0480h
        call g_fw
        in a,(0C4h)
        and 0E0h
        ld (g_flg),a
        ld a,3
        ld (g_why),a
        ret nz                  ; 3: flags that do not clear
        ld de,02FFh             ; timer 1 at FFh, started: it overflows after 80 us
        call g_fw
        ld de,0421h
        call g_fw
        call tw100
        in a,(0C4h)
        and 0E0h
        ld (g_t1),a
        ld de,0460h
        call g_fw
        ld de,0480h
        call g_fw
        ld a,4
        ld (g_why),a
        ld a,(g_t1)
        cp 0C0h
        ret nz                  ; 4: no IRQ and FT1 after timer 1
        ld de,0503h             ; 105h = 03h (NEW, NEW2), as opl_init
        call g_fw2
        ld a,2                  ; the wave part's ID (opl_init's wv_r)
        out (7Eh),a
        call g_bz
        in a,(7Fh)
        ld (g_id),a
        and 0E0h
        cp 20h
        ld a,5
        jr nz,gt_1
        xor a
gt_1:   ld (g_why),a            ; 5: not the OPL4's ID; 0: found
        ret
g_fw:   ld c,0C4h               ; player.asm fm_w: the select, the poll, the data, the poll
        jr gf_1
g_fw2:  ld c,0C6h
gf_1:   out (c),d
        call g_bz
        inc c
        out (c),e
g_bz:   in a,(0C4h)             ; player.asm fm_bz: bits 1-0 polled for 26 counts of the system timer (~100 us) at
        and 3                   ; most, carry set when they never cleared; (the probe's own cap: 256 polls, for a
        jr z,gz_2               ; stopped timer)
        push bc
        in a,(0E6h)
        ld b,a
        ld c,0
gz_1:   in a,(0C4h)
        and 3
        jr z,gz_0
        dec c
        jr z,gz_3
        in a,(0E6h)
        sub b
        cp 26
        jr c,gz_1
gz_3:   scf
gz_0:   pop bc
gz_2:   ex (sp),hl
        ex (sp),hl
        ret
tw100:  in a,(0E6h)             ; (PR2) 100 counts (391 us), at most 65,536 turns
        ld d,a
        ld hl,0
tw_2:   in a,(0E6h)
        sub d
        cp 100
        ret nc
        dec hl
        ld a,h
        or l
        jr nz,tw_2
        ret
