; msx/opl4/okiload.asm: the OKI's phrases into an OPL4's wave RAM (docs/OPL4_STUDY.md, step S1c), in FAR16 (msx/far16.asm
; includes it; its jump table's j_okl16). msx/opl4/player.asm opl_init calls it at every snd_init once an OPL4 is
; found (msx/isr.asm fx_far: this bank at A000h, the sound's bank 3Fh at 8000h), IX = sfx_tab's row of $3E.
; - (OR2) Every slot is silenced and keyed off before this by msx/opl4/player.asm opl_init (the start-up).
; - With wave RAM (opl_on 6 or more) and no signature OKL_MAG at 2000F8h: the phrases loaded, the signature last, then
;   (PW1) read back: wrong, the wave RAM counts as absent (opl_on 2) till the next snd_init.
;   snd_init runs at each game's start and end too: then the signature is there and nothing loads again. A reset
;   keeps the wave RAM; a power-on finds random bytes there, so it loads.
; The data: release 1.0.0's own PCM of the OKI's commands $3E-$4F (tools/msxsfx.py: MAME's output at 7849.9 Hz,
; 8-bit signed, as the SCC plays it; no ROM room of its own): sfx_tab's rows give each one's bank (from SFX_BANK),
; its address (A000h on; the blob's banks hold 6080 new bytes, then the next one's first 64) and its length with
; 64 zeros after it. Each goes to the wave RAM from 200100h with one zero (its loop), its 12-byte header (tone
; 384 + the phrase) at 200000h + 12 x the phrase: 8-bit, the start, the loop on the zero, the end; LFO and VIB
; 0, AR 15, D1R 0, DL 0, D2R 0, RC 15, RR 15, AM 0 (the OKI's sound as it is, cut at once at a key-off).
; The order: $3E-$4A, $4C-$4F (17 phrases, 129,725 bytes), then $4B with 256 KiB or more (opl_on 0Ah on); 128 KiB
; ends at 21FFFFh. (ots) There $4B, the voice of round 9's talk (4,325 bytes), takes the place of the last one, $4F (5,358:
; the freed hostage's, round 2's alone), at round 9's own start-up, and $4F comes back at the next one (okl_sw): some 50 ms,
; in the black. The banks are read at 8000h (the code runs at A000h), the interrupts off meanwhile (the VBL's
; sound maps 8000h itself), bank 3Fh mapped back after.
; (OR2) The waits, as the YMF278B's manual (p. 12) and an OPL4 game that plays right on real machines: BUSY (status
; bit 0; LD never) polled clear before each register select and before each data access (okl_bz: at most 403 us; a
; timeout, or op_fix already set, leaves the status unused), then fixed waits after the select and the data (okl_dl,
; at least 3.07 us: the datasheet's 88 master clocks are 2.60 us); the phrases' bytes at a fixed pace with no status
; read, as that game loads its own (at least 3 us a byte; its 2.8 us works on real machines). The whole load is
; bounded: about 0.5 s of bytes, plus the deadlines.
; (fx72, V9K) Behind $4B, with 256 KiB or more, ED-209's shell $28 (2,000 bytes, 21 ms): 136,052 bytes in all.
; RAM: OPLR (opl_init's scratch then, as oi_ram's): +0 the data's next address (3 bytes), +4 the phrase's
; bank, +5 the rows' base; oi_ram's OKL_LAT (1: a memory read gives the byte before) kept; op_fix (+126) read.

OKL_MAG:   equ 00F8h            ; the signature: 2000F8h-2000FBh
OKL_SHL:   equ 18                 ; (fx72) ED-209's shell $28 (msx/opl4/oki.asm OK_SHL): its header at 2000D8h, its bytes behind $4B's, 256 KiB or more
OKL_LAT:   equ OPLR+125         ; (TM2B: +126 is op_fix now) oi_ram's read latch flag
op_fix:    equ OPLR+126         ; (TM2B) msx/opl4/player.asm's op_fix (opl_init sets it; okl_bz may)

x_ok_load:
        call oi_ram             ; (S1d) the wave RAM's size into opl_on first
        ld a,(opl_on)
        cp 6
        ret c                   ; (no wave RAM)
        ld de,0F800h+OPL_MIX    ; the mix (F8h, F9h: bits 2-0 left, 5-3 right; 0 dB, -3, -6, -9 ... -18 dB in 3 dB steps,
        call okl_wr             ;   7 off: the manual, PDF p. 24 [21]): the FM at -18 dB (the reset's -9 dB, 1Bh; LV1:
                                ;   OPL_MIX, the reset's with OPL_BAL 0), the
        ld de,0F900h            ;   wave part at 0 dB, so that the voices stand against the music as near the arcade's
        call okl_wr             ;   balance as the PCM's full scale allows (S1c's measurement in build/archive/s1c/s1c.md)
        ld (OPLR+5),ix
        ld de,0211h             ; register 2: tones 384-511's headers at 200000h; the memory's access on
        call okl_wr
        ld hl,OKL_MAG
        call okl_ard
        ld hl,okl_sig
        ld b,4
okl1:
        call okl_rd
        cp (hl)
        jr nz,okl_go
        inc hl
        djnz okl1
        jr okl_sw               ; (loaded already)
okl_go:
        ld a,i                  ; (the interrupts off: P/V their state)
        push af
        di
        if LAB == 55            ; (PR5, the probe build only) the load's start (msx/equ.inc P5_TG)
        call P5J_TMR
        ld (P5_TG),hl
        endif
        ld hl,0100h
        ld (OPLR),hl
        ld a,20h
        ld (OPLR+2),a
        xor a
okl2:
        cp 0Dh
        call nz,okl_one
        inc a
        cp 18
        jr c,okl2
        ld a,(opl_on)
        cp 0Ah
        jr c,okl_4
        ld a,0Dh                ; $4B with 256 KiB or more,
        call okl_one
        if V9K
        ld a,OKL_SHL            ; (fx72) and ED-209's shell $28
        call okl_one
        endif
okl_4:
        ld hl,OKL_MAG           ; the signature, last (ots: and the byte behind it, okl_sw's)
        call okl_a20
        ld hl,okl_sig
        ld b,5
okl3:
        ld e,(hl)
        call okl_wd
        inc hl
        djnz okl3
        ld hl,OKL_MAG           ; (PW1) the signature read back: wrong (writes that did not land: a chip not working), the
        call okl_ard            ;   wave RAM counts as absent (opl_on's bits 6-2 cleared: the voices on v1.0.0's path,
        ld hl,okl_sig           ;   msx/opl4/oki.asm ok_cmd's pq_c1; the FM's mix back to the reset's -9 dB, as without
        ld b,5                  ;   the phrases); the next snd_init finds no signature and loads again
okl_r4:
        call okl_rd
okl_rb: cp (hl)                 ; (the checks' faults: a wrong byte here)
        jr nz,okl_bad
        inc hl
        djnz okl_r4
        jr okl_ok
okl_bad:
        ld a,(opl_on)
        and 3
        ld (opl_on),a
        ld de,0F81Bh
        call okl_wr
        if V9_TESTID
        ld hl,pw_bk             ; (the black box, msx/ram.inc: bit 5)
        set 5,(hl)
        endif
okl_ok:
        if LAB == 55            ; (PR5) the load's end, the signature written (P5_TE)
        call P5J_TMR
        ld (P5_TE),hl
        endif
        pop af
        jp po,okl_sw
        ei
okl_sw:                         ; (ots) 128 KiB: $4B or $4F, whichever this passage's round may ask for, in the last phrase's place;
        ld a,(opl_on)           ;   the byte behind the signature says which one lies there
        sub 6
        cp 4
        jr nc,okl_x             ; (more: every phrase has its own place; or the load above failed)
        ld a,(st_map)
        cp 7                    ; round 9 (the code's map 7): the talk's $4B
        ld b,0Dh
        jr z,okw1
        ld b,11h
okw1:
        ld hl,OKL_MAG+4
        call okl_ard
        call okl_rd
        cp b
        jr z,okl_x
        ld hl,12*11h            ; the place: $4F's header, which stays as it is
        call okl_ard
        ld hl,OPLR+2
        ld c,3
okw2:
        call okl_rd
        ld (hl),a
        dec hl
        dec c
        jr nz,okw2
        ld a,i
        push af
        di
        push bc
        ld b,c                  ; (0: neither of them, until all its bytes are there: a reset meanwhile)
        call okl_mk
        pop af                  ; (A = the phrase)
        call okl_one            ; (A kept)
        ld b,a
        call okl_mk
        pop af
        jp po,okl_x
        ei
okl_x:
        ld de,0210h             ; the memory's access off (the headers' place kept)
        if V9K * V9_TESTID
        call okl_wr
        jp mn_load              ; (MN1) the monitor's LOAD line (msx/opl4/pwmon.asm)
        endif
okl_wr:                         ; the wave part's register D = E (BC, DE, HL kept)
        call okl_bz
        ld a,d
        out (07Eh),a
        call okl_dl
        call okl_bz             ; (OR2) BUSY before the data too
        ld a,e
        out (07Fh),a
        if LAB == 55
        if P5BB                 ; (PR6's black box: msx/equ.inc P5J_BBW)
        call P5J_BBW
        endif
        endif
okl_dl:                         ; (TM2B) the fixed wait after an access: with its call, 4 DJNZ turns are at least 3.07 us
        push bc                 ; (A and the flags kept)
        ld b,4
okd1:   djnz okd1
        pop bc
        ret
okl_bz:                         ; (OR2) before an access: BUSY (bit 0) polled clear for at most 103 counts of the system
        ld a,(op_fix)           ; timer (E6h, 3.911 us each: 403 us); a timeout sets op_fix, so that no later access
        or a                    ; polls. A lost
        ret nz
okl_s1: in a,(0C4h)
        rrca
        ret nc
        push bc
        if LAB == 55            ; (PR5) the timebase (msx/equ.inc P5J_T6: no E6h read on a Z80)
        call P5J_T6
        else
        in a,(0E6h)
        endif
        ld b,a
okb1:
okl_s2: in a,(0C4h)
        rrca
        jr nc,okb0
        if LAB == 55            ; (PR5) the timebase (msx/equ.inc P5J_T6: no E6h read on a Z80)
        call P5J_T6
        else
        in a,(0E6h)
        endif
        sub b
        if LAB == 55            ; (PR5) the longest wait (P5_WVM), the deadline (P5_FXW)
        push hl
        ld hl,P5_WVM
        cp (hl)
        jr c,$+3
        ld (hl),a
        pop hl
        endif
        cp 103
        jr c,okb1
        ld a,1
        ld (op_fix),a
        if LAB == 55
        ld (P5_FXW),a
        endif
okb0:   pop bc
        ret
okl_mk:                         ; (ots) the byte behind the signature = B: the phrase in the last place
        ld hl,OKL_MAG+4
        call okl_a20
        ld e,b
okl_wd:                         ; E to the wave memory (register 6; its address goes on)
        ld d,6
        jr okl_wr
okl_rd:                         ; A = the wave memory's next byte
        call okl_bz
        ld a,6
        out (07Eh),a
        call okl_dl
        call okl_bz             ; (OR2) BUSY before the read too
        in a,(07Fh)
        if LAB == 55
        if P5BB                 ; (PR6's black box: msx/equ.inc P5J_BBR)
        call P5J_BBR
        endif
        endif
        jr okl_dl
okl_ard:                        ; (ots) the same for a read: a latch's first byte taken too
        call okl_a20
        ld a,(OKL_LAT)
        or a
        ret z
        jr okl_rd
okl_a20:                        ; (ots) the wave memory's address 20h:HL
        ld c,20h
okl_adr:                        ; the wave memory's address C:HL (registers 3-5)
        ld d,3
        ld e,c
        call okl_wr
        ld d,4
        ld e,h
        call okl_wr
        ld d,5
        ld e,l
        jr okl_wr

okl_one:                        ; phrase A (command 3Eh + A; (fx72) OKL_SHL: 28h): its header, then its bytes (A kept)
        push af
        if LAB == 55            ; (PR5, the probe build only) the phrase's load timed (msx/equ.inc P5_TP; PR5b, U5:
        call P5J_LP0            ; P5J_LP0, P5J_LDT at each bank, P5J_LP1 at the end, so that no time wraps)
        endif
        ld l,a                  ; its row: sfx_tab + 8 x (3Eh + A)
        ld h,0
        if V9K
        cp OKL_SHL
        jr nz,okl_ro
        ld hl,028h-03Eh
okl_ro:
        endif
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,(OPLR+5)
        add hl,de
        push hl
        pop ix
        ld l,a                  ; its header at 200000h + 12 x A
        add a,a
        add a,l
        add a,a
        add a,a
        ld l,a
        ld h,0
        call okl_a20
        ld a,(OPLR+2)           ; 8-bit (bits 7-6 0), the start's bits 21-16, 15-8, 7-0
        ld e,a
        call okl_wd
        ld a,(OPLR+1)
        ld e,a
        call okl_wd
        ld a,(OPLR)
        ld e,a
        call okl_wd
        ld l,(ix+3)             ; HL = its bytes: the length less 63 (its sound and one zero)
        ld h,(ix+4)
        ld de,-63
        add hl,de
        push hl
        dec hl                  ; the loop: the last byte (a zero)
        ld e,h
        call okl_wd
        ld e,l
        call okl_wd
        ld a,h                  ; the end, stored negated: the loop's inverse
        cpl
        ld e,a
        call okl_wd
        ld a,l
        cpl
        ld e,a
        call okl_wd
        ld hl,okl_hdr
        ld b,5
okl4:
        ld e,(hl)
        call okl_wd
        inc hl
        djnz okl4
        ld hl,(OPLR)            ; its bytes at the data's next address
        ld a,(OPLR+2)
        ld c,a
        call okl_adr
        call okl_bz
        ld a,6                  ; (register 6 selected: the bytes to 7Fh)
        out (07Eh),a
        call okl_dl
        ld a,(ix+0)
        add a,SFX_BANK
        ld (OPLR+4),a
        ld l,(ix+1)             ; (A000h-B7BFh in the row: 8000h-97BFh here)
        ld h,(ix+2)
        res 5,h
        pop de
        push de
        ld (BANK_8000),a        ; (from here the rows are not mapped: IX not read again)
        ld c,07Fh
okl5:                           ; (TM2B) no status read: a byte every 22 R800 cycles at least (3.07 us; the datasheet's
        outi                    ; 88 master clocks are 2.60 us, the reference game's pace 2.51 us)
        push hl
        pop hl
        ld a,h
        cp 097h
        jr nz,okl6
        ld a,l
        cp 0C0h
        jr nz,okl6
        ld hl,OPLR+4            ; the bank's 6080 new bytes over: the next bank's first
        inc (hl)
        ld a,(hl)
        ld (BANK_8000),a
        ld hl,08000h
        if LAB == 55            ; (PR5b, U5) the bank's time added to the phrase's (msx/equ.inc P5J_LDT)
        call P5J_LDT
        endif
okl6:
        dec de
        ld a,d
        or e
        jr nz,okl5
        ld a,SND_BANK           ; the sound's bank back at 8000h (sfx_tab's rows)
        ld (BANK_8000),a
        pop de                  ; the data's next address
        ld hl,(OPLR)
        add hl,de
        ld (OPLR),hl
        jr nc,okl7
        ld hl,OPLR+2
        inc (hl)
okl7:
        if LAB == 55            ; (PR5) its counts into P5_LSUM (24 bits), the longest in P5_LMAX, P5_LDN + 1 (PR5b:
        call P5J_LP1            ; P5J_LP1, DE the phrase's bytes; 24 bits a phrase, its loads over 200 ms counted)
        endif
        pop af
        ret

okl_hdr:   db 000h,0F0h,000h,0FFh,000h  ; LFO/VIB, AR/D1R, DL/D2R, RC/RR, AM
okl_sig:   db "OKI",20,11h              ; the signature, with the set's number (ots: 18 up to test ROM 67, whose $4B was no voice; fx72: 19 up to test
                                        ;   ROM 71, without ED-209's shell: a cartridge that still holds such a set loads again), and which phrase lies
                                        ;   in the last place (okl_sw)

okl_rr:                         ; (S1d) A = the wave part's register A (oi_ram's)
        push af
        call okl_bz
        pop af
        out (07Eh),a
        call okl_dl
        call okl_bz             ; (OR2) BUSY before the read too
        in a,(07Fh)
        jp okl_dl

oi_ram:                         ; (S1d: from msx/opl4/player.asm, the sound bank full) the wave RAM's size (from 200000h, 128 KiB a block, its mirrors in mind:
        ld a,2                  ; the signatures written from block 15 down, each block read back from 0
        call okl_rr               ; up, a mirror showing a later block's); its bytes kept (S1c's samples)
        and 1Eh
        ld (OPLR+127),a         ; (register 2 but its ID: memory access on meanwhile)
        or 1
        ld e,a
        ld d,2
        call okl_wr
        ld hl,OPLR              ; each block's first 4 bytes kept at OPLR + 4k
        ld c,0
or_s:
        call or_adr
        ld b,4
or_s1:
        ld a,6
        call okl_rr
        ld (hl),a
        inc hl
        djnz or_s1
        inc c
        bit 4,c
        jr z,or_s
        ld c,15                 ; the signatures: k, k xor A5h, k
or_w:
        call or_adr
        ld e,c
        call or_wd
        ld a,c
        xor 0A5h
        ld e,a
        call or_wd
        ld e,c
        call or_wd
        dec c
        jp p,or_w
        ld c,0                  ; read back: k, k xor A5h at its first byte or its second (a read latch)
or_r:
        call or_adr
        ld a,6
        call okl_rr
        ld b,a
        ld a,6
        call okl_rr
        ld d,a
        ld a,6
        call okl_rr
        ld e,a
        ld a,b
        cp c
        jr nz,or_r1
        ld a,c
        xor 0A5h
        cp d
        ld a,0
        jr z,or_r2
or_r1:
        ld a,d
        cp c
        jr nz,or_n
        ld a,c
        xor 0A5h
        cp e
        jr nz,or_n
        ld a,1
or_r2:
        ld (OKL_LAT),a         ; (1: the reads lag a byte, a latch: the kept bytes from the second)
        inc c
        bit 4,c
        jr z,or_r
or_n:
        ld a,c                  ; C = the blocks found (from 200000h on): into opl_on's bits 6-2
        add a,a
        add a,a
        ld hl,opl_on
        or (hl)
        ld (hl),a
        ld c,15                 ; the blocks' bytes back, from block 15 down (a mirror's last: its own)
or_b:
        call or_adr
        ld a,c
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld de,OPLR
        add hl,de
        ld a,(OKL_LAT)
        add a,l
        ld l,a
        ld b,3
or_b1:
        ld e,(hl)
        call or_wd
        inc hl
        djnz or_b1
        dec c
        jp p,or_b
        ld a,(OPLR+127)         ; memory access off
        ld e,a
        ld d,2
        jp okl_wr
or_adr:                         ; the wave part's address: block C's first byte (200000h + C x 20000h)
        ld a,c
        add a,a
        add a,20h
        ld e,a
        ld d,3
        call okl_wr
        ld de,0400h
        call okl_wr
        ld de,0500h
        jp okl_wr
or_wd:                          ; a byte E to the wave memory (register 6: the address goes on)
        push de
        ld d,6
        call okl_wr
        pop de
        ret

