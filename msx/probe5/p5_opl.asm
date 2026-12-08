; msx/probe5/p5_opl.asm: the probe's own OPL4 accesses (PR5; PR5b): the wave part's registers (BUSY polled before each,
; with its deadline), way B's phrase start (LD WAIT), the wave RAM read back (the signature, the 18 headers: D8, the
; phrases), S#0's F polled meanwhile (D3: the VBLs while the interrupts are off). Their timebase is P5J_T6
; (msx/probe5/p5_tb.asm). The headers are read with the game's rule (register 6 selected before every read, the latch's
; read dropped first: D8), the signature and the phrases' bytes with PR5's (register 6 selected once: the review's U10),
; so that a machine where only one of the two works shows it.

; (B) LD WAIT: msx/opl4/oki.asm ok_cmd's writes and countdown (way A, test ROM 36's), with LD (C4h bit 1) polled clear
; after the tone's write (the header's load, about 300 us: PDF pp. 13 [10], 19 [16]) before TL and the key on. (D7) The
; manual does not ask for this wait: during a header's load it bars only that channel's wave table number, LFO, VIB, AR,
; D1R, DL, D2R, RC, RR and AM (PDF p. 19 [16]), not TL or the key on; B asks whether a real chip sounds otherwise. (D1)
; The wait ends at LD clear, or at 255 counts (1.0 ms) or a wrap of its 8-bit count (p5_dl): LATE. (N3) The starts whose
; first read saw LD set are counted. Interrupts off meanwhile.
p5_okb:                         ; A = the phrase (command - 3Eh)
        ld (p5v_e),a
        ld hl,oki_tab
        add a,l
        ld l,a
        jr nc,q5o0
        inc h
q5o0:   ld a,(hl)               ; bits 7-6 the slot
        rlca
        rlca
        and 3
        ld c,a
        ld a,(hl)               ; bits 5-0 TL / 2: TL x 2 and LD (the level at once)
        and 03Fh
        add a,a
        add a,a
        inc a
        ld b,a
        ld a,(p5v_e)
        add a,080h
        ld l,a
        di                      ; (its callers run with the interrupts on)
        ld de,050FFh            ; TL 7Fh with level direct
        call p5_wsl
        ld de,06800h            ; key off
        call p5_wsl
        ld de,038E3h            ; OCT -2, FN's high bits (ok_cmd's)
        call p5_wsl
        ld de,02065h            ; FN's low bits, the tone's bit 8
        call p5_wsl
        ld d,008h               ; the tone: its header loads
        ld e,l
        call p5_wsl
        call P5J_T6             ; the wait's start
        ld h,a
        xor a
        ld (p5v_bw),a
        in a,(P5_FMS)           ; (N3) the first read: LD clear, no wait (0: "<1 POLL")
        and 2
        jr z,q5o3
        ld a,(p5v_bls)          ; LD set at the first read
        inc a
        jr z,q5o1
        ld (p5v_bls),a
q5o1:   call P5J_T6             ; (D1) the wait so far, its deadline
        sub h
        push hl
        ld hl,p5v_bw
        call p5_dl
        pop hl
        jr nc,q5o2
        in a,(P5_FMS)
        and 2
        jr nz,q5o1
        ld a,(p5v_bw)           ; LD clear: the wait at the poll that saw it so
        jr q5o3
q5o2:   ld a,(p5v_bto)          ; the deadline: LATE (255 at most), the wait 255
        inc a
        jr z,q5o2a
        ld (p5v_bto),a
q5o2a:  ld a,255
q5o3:   ld (p5v_bl),a
        ld h,a
        ld a,(p5v_bm)
        cp h
        jr nc,q5o4
        ld a,h
        ld (p5v_bm),a
q5o4:   ld hl,p5v_bn
        inc (hl)
        ld d,050h               ; TL with level direct
        ld e,b
        call p5_wsl
        ld de,06880h            ; the key on
        call p5_wsl
        ld a,(p5v_e)            ; the countdown, ok_cmd's: sfx_tab's row (3Eh + the phrase), its length at +3
        add a,03Eh
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,sfx_tab+3
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        add hl,hl
        ld a,h
        jr c,q5o5
        ld e,a
        srl a
        srl a
        add a,e
        jr c,q5o5
        cp 0FEh
        jr c,q5o6
q5o5:   ld a,0FDh
q5o6:   add a,2
        ld e,a
        ld a,(pcm_pal)          ; 50 Hz: x 27/32
        or a
        jr z,q5o7
        ld a,e
        srl a
        srl a
        srl a
        ld d,a
        srl a
        srl a
        add a,d
        cpl
        inc a
        add a,e
        ld e,a
q5o7:   ld hl,mus_on            ; (ok_cnt: msx/opl4/oki.asm, mus_on's 4 bytes)
        ld a,c
        add a,l
        ld l,a
        jr nc,q5o8
        inc h
q5o8:   ld (hl),e
        ei
        ret
p5_wsl:                         ; the slot's register D + C = E
        ld a,d
        add a,c
        ld d,a
        jp p5_ww

; --- the wave part's accesses: BUSY polled before each (a deadline of 26 counts, counted), the datasheet's waits after
p5_ww:                          ; register D = E (BC, DE, HL kept)
        call p5_wbz
        ld a,d
        out (P5_WVA),a
        call p5_wdl
        call p5_wbz
        ld a,e
        out (P5_WVD),a
p5_wdl: push bc                 ; (msx/opl4/player.asm fm_dl: at least 3.07 us on the R800; A and the flags kept)
        ld b,4
q5o9:   djnz q5o9
        pop bc
        ret
p5_wbz: in a,(P5_FMS)           ; BUSY (bit 0) clear, at most 26 counts (about 100 us; A lost)
        rrca
        ret nc
        push bc
        call P5J_T6
        ld b,a
q5oa:   in a,(P5_FMS)
        rrca
        jr nc,q5ob
        call P5J_T6
        sub b
        cp 26
        jr c,q5oa
        ld a,(p5v_wto)
        inc a
        jr z,q5ob
        ld (p5v_wto),a
q5ob:   pop bc
        ret
p5_wrr:                         ; A = the wave part's register A (D lost)
        ld d,a
        call p5_wbz
        ld a,d
        out (P5_WVA),a
        call p5_wdl
p5_wrd: call p5_wbz             ; A = the selected register's data (register 6: the memory's next byte)
        in a,(P5_WVD)
        jr p5_wdl
p5_wr6: ld a,6                  ; (D8) A = the memory's next byte the game's way (msx/opl4/okiload.asm okl_rd, oi_ram's
        jr p5_wrr               ; okl_rr: register 6 selected before every read; D lost)
p5_wa3:                         ; the wave memory's address C:HL (registers 3-5; okl_adr's)
        ld d,3
        ld e,c
        call p5_ww
        ld d,4
        ld e,h
        call p5_ww
        ld d,5
        ld e,l
        jp p5_ww
p5_wadr:                        ; the wave memory's address C:HL (registers 3-5), then register 6 selected once (the
        call p5_wa3             ; signature's and the phrases' readback: PR5's, the address going up at every read, PDF
        call p5_wbz             ; p. 19 [16]; the review's U10)
        ld a,6
        out (P5_WVA),a
        call p5_wdl
        ld a,(p5v_lat)          ; (oi_ram's read latch: a read first, as x_ok_load's)
        or a
        ret z
        jr p5_wrd

; --- the readback: the signature, then each phrase's header and bytes (x_ok_load's order and places) -----------------
p5_rb:
        ld a,(p5v_on)
        cp 6
        ret c
        ld hl,0                 ; (a Z80: each phrase's first P5_PSZ bytes, the reads being slow)
        ld a,(P5_TRT)
        or a
        jr nz,q5r0
        ld hl,P5_PSZ
q5r0:   ld (p5v_rbl),hl
        ld a,0FFh               ; (D8) no bad header yet
        ld (p5v_hfb),a
        di
        ld de,0211h             ; the memory's access on (x_ok_load's)
        call p5_ww
        ld c,20h
        ld hl,OKL_MAGP
        call p5_wadr
        ld hl,p5v_sig
        ld b,4
q5rb0:  call p5_wrd
        ld (hl),a
        inc hl
        djnz q5rb0
        ld hl,0100h             ; the phrases from 200100h, one after the other
        ld (p5v_ra),hl
        ld a,20h
        ld (p5v_ra+2),a
        xor a
q5rb1:  cp 0Dh
        call nz,p5_rb1
        inc a
        cp 18
        jr c,q5rb1
        ld a,(p5v_on)           ; $4B with 256 KiB or more (with 128 KiB okl_one never writes its header, 20009Ch-2000A7h:
        cp 0Ah                  ; then neither is read)
        ld a,0Dh
        call nc,p5_rb1
        ld a,(sh_8)             ; the main program's bank at 8000h again
        ld (BANK_8000),a
        ld de,0210h             ; the memory's access off (as x_ok_load leaves it)
        call p5_ww
        ei
        ret
p5_rb1:                         ; phrase A (A kept): its header (D8), then its bytes, the length less 63, against its row's
        push af
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,sfx_tab+8*03Eh
        add hl,de
        push hl
        pop ix
        call p5_hd1             ; (A the phrase; p5v_ra its start)
        call p5_fpl
        ld hl,(p5v_ra)          ; its place in the wave RAM; the next one's after it
        ld a,(p5v_ra+2)
        ld c,a
        push hl
        call p5_wadr
        pop hl
        ld e,(ix+3)
        ld d,(ix+4)
        ex de,hl
        ld bc,-63
        add hl,bc
        push hl                 ; the length
        add hl,de
        ld (p5v_ra),hl
        jr nc,q5rb2
        ld hl,p5v_ra+2
        inc (hl)
q5rb2:  pop bc
        ld hl,(p5v_rbl)         ; (at most p5v_rbl bytes, if set)
        ld a,h
        or l
        jr z,q5rb3
        or a
        sbc hl,bc
        jr nc,q5rb3
        ld bc,(p5v_rbl)
q5rb3:  ld a,(ix+0)
        add a,SFX_BANK
        ld (p5v_bk),a
        ld (BANK_8000),a
        ld l,(ix+1)             ; (A000h-B7BFh in the row: 8000h-97BFh here)
        ld h,(ix+2)
        res 5,h
        ld de,0
q5rb4:  call p5_wrd
        cp (hl)
        jr z,q5rb5
        inc de
q5rb5:  inc hl
        ld a,h
        cp 097h
        jr nz,q5rb6
        ld a,l
        cp 0C0h
        jr nz,q5rb6
        ld a,(p5v_bk)           ; the bank's 6080 new bytes over: the next bank's first
        inc a
        ld (p5v_bk),a
        ld (BANK_8000),a
        ld hl,08000h
q5rb6:  dec bc
        ld a,c                  ; (D3) S#0's F every 64 bytes (a Z80's 64 reads: about 4 ms)
        and 03Fh
        call z,p5_fpl
        ld a,b
        or c
        jr nz,q5rb4
        ld a,d
        or e
        jr z,q5rb7
        ld hl,p5v_rbp
        inc (hl)
q5rb7:  ld hl,(p5v_rbb)
        add hl,de
        jr nc,q5rb8
        ld hl,0FFFFh
q5rb8:  ld (p5v_rbb),hl
        ld hl,p5v_rbn
        inc (hl)
        pop af
        ret
p5_hd1:                         ; (D8) phrase A's header (IX its row, p5v_ra its start) at 200000h + 12 x A, read back
        push af                 ; the game's way against the 12 bytes okl_one writes (msx/opl4/okiload.asm):
        ld (p5v_e),a            ; the start (8-bit: bits 7-6 0), the loop (the length less 64), the end (the length less 63,
        ld hl,p5v_ra+2          ; negated), okl_hdr's 5 bytes (p5_ohd). A kept
        ld de,p5v_hx
        ld a,(hl)
        ld (de),a
        inc de
        dec hl
        ld a,(hl)
        ld (de),a
        inc de
        dec hl
        ld a,(hl)
        ld (de),a
        inc de
        ld l,(ix+3)             ; the length less 63, less 1: the loop
        ld h,(ix+4)
        ld bc,-64
        add hl,bc
        ld a,h
        ld (de),a
        inc de
        ld a,l
        ld (de),a
        inc de
        inc hl                  ; the end: the length less 63, negated
        ld a,l
        cpl
        ld l,a
        ld a,h
        cpl
        ld h,a
        inc hl
        ld a,h
        ld (de),a
        inc de
        ld a,l
        ld (de),a
        inc de
        ld hl,p5_ohd
        ld bc,5
        ldir
        ld a,(p5v_e)            ; its place
        ld l,a
        add a,a
        add a,l
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld c,20h
        call p5_wa3             ; the game's readback rule (x_ok_load's signature check, oi_ram's): the address, the
        ld a,(p5v_lat)          ; latch's read dropped when OKL_LAT is 1, then register 6 selected before every read
        or a
        call nz,p5_wr6
        ld hl,p5v_hx
        ld b,12
        ld e,0
q5hd1:  call p5_wr6
        cp (hl)
        jr z,q5hd2
        inc e
q5hd2:  inc hl
        djnz q5hd1
        ld hl,p5v_hn
        inc (hl)
        ld a,e
        or a
        jr z,q5hd3
        ld d,0                  ; (216 bytes at most)
        ld hl,(p5v_hbb)
        add hl,de
        ld (p5v_hbb),hl
        ld a,(p5v_hfb)          ; the first such header (in the load's order): its command
        inc a
        jr nz,q5hd3
        ld a,(p5v_e)
        add a,03Eh
        ld (p5v_hfb),a
q5hd3:  pop af
        ret
p5_ohd: db 000h,0F0h,000h,0FFh,000h  ; (D8) msx/opl4/okiload.asm okl_hdr's bytes (LFO/VIB, AR/D1R, DL/D2R, RC/RR, AM;
                                ; that bank is not mapped here): keep them alike

        include "oki_tab.inc"   ; (tools/opl4/okiwave.py: each phrase's slot and TL, as msx/opl4/oki.asm's)
        include "sfx_tab.inc"   ; (tools/msxsfx.py: each command's bank, address and length, as msx/sound.asm's)
