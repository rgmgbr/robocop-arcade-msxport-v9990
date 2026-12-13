; msx/v9k/v9unz.asm (m2g, 2026-12-13): map 2's ZX0 unpacker for msx/v9k/v9rset.asm mp_unz.
; zx_v9: a ZX0 stream (version 2, the forward "standard" format of tools/zx0.py; offsets of at most 256) into
; the V9990's VRAM, after msx/far15.asm zx_unz (without its slices: v9_mapset runs with the interrupts off and the display
; black). HL -> the stream at 8000h (its bank mapped; a stream never crosses its bank's end), the VRAM's write address
; set (auto-increment); the bytes to port V9_VRAM, the last 256 in the ring at SATBUF (page-aligned: free in v9_mapset,
; whose sat_hide rebuilds it after). The last offset's low byte is zv_off's operand (256: 0); AF' the bit buffer.
; AF, BC, DE, HL, AF' spent. Assembled for ZX_RAM (msx/v9k/v9ram.inc) by tools/v9k/map2.mk's v9p2; its bytes go to the
; end of far bank FAR32 (tools/v9k/m2g/mkv9p2.py, tools/mkrom.py --fartail), from where mp_unz copies them to ZX_RAM, in
; the overlay lists' room below HSAT: ovf_round empties both lists after any set-up, and the V9990's interrupts are off
; until v9s_round's end, so no one reads them meanwhile.
        include "v9unz.inc"     ; V9_VRAM, SATBUF, HSAT and ZX_RAM: msx/v9k/v9ram.inc's lines (tools/v9k/map2.mk v9p2)
        if SATBUF & 0FFh
        error "msx/v9k/v9unz.asm: zx_v9's ring (SATBUF) is not on a page"
        endif
        org ZX_RAM
zx_v9:
        ld de,SATBUF            ; E: the ring's next place
        ld a,1
        ld (zv_off+1),a         ; the last offset: 1
        ld a,080h
        ex af,af'               ; the bit buffer: empty
zv_lit: call zv_eli             ; literals: BC of them; B its low byte (0: 256), C the 256s it begins plus 1
        ld a,c
        dec bc
        inc b
        ld c,b
        ld b,a
zv_l1:  ld a,(hl)
        out (V9_VRAM),a
        ld (de),a
        inc hl
        inc e
        djnz zv_l1
        dec c
        jr nz,zv_l1
        ex af,af'               ; after literals: 0 a copy from the last offset, 1 from a new one
        add a,a
        call z,zv_rl
        jr c,zv_new
        ex af,af'
        call zv_eli             ; BC = its length
zv_cp:  push hl                 ; a copy of BC bytes from the last offset back, from the ring (B, C as above)
        ld a,c
        dec bc
        inc b
        ld c,b
        ld b,a
zv_off: ld a,1
        ld l,a
        ld a,e
        sub l
        ld l,a
        ld h,d
zv_c1:  ld a,(hl)
        out (V9_VRAM),a
        ld (de),a
        inc l
        inc e
        djnz zv_c1
        dec c
        jr nz,zv_c1
        pop hl
        ex af,af'               ; after a copy: 0 literals, 1 a copy from a new offset
        add a,a
        call z,zv_rl
        jr c,zv_new
        ex af,af'
        jr zv_lit
zv_new: ld bc,1                 ; (the bit buffer in A) the offset's high part + 1, its data bits inverted
zm1:    add a,a
        call z,zv_rl
        jr c,zm2
        add a,a
        call z,zv_rl
        ccf
        rl c
        rl b
        jr zm1
zm2:    ex af,af'
        dec b
        ret z                   ; (256: the stream's end, HL past it)
        ld a,c
        and 1
        rrca
        ld c,a                  ; (v x 128) & 255: v 1 or 2
        ld a,(hl)               ; the low byte: (127 - (offset - 1) % 128) x 2 + the length's first bit
        inc hl
        srl a
        push af
        ld b,a
        ld a,c
        sub b
        ld (zv_off+1),a         ; the offset's low byte (256: 0)
        pop af
        ld bc,1
        jr c,zn2                ; (that bit 1: the length - 1 is 1)
        ex af,af'
        add a,a
        call z,zv_rl
        rl c
        rl b
        call ze1
zn2:    inc bc                  ; BC = the length
        jr zv_cp
zv_eli: ld bc,1                 ; BC = an interlaced Elias gamma value (ze1: the bit buffer in A, BC the value so far)
        ex af,af'
ze1:    add a,a
        call z,zv_rl
        jr c,ze2
        add a,a
        call z,zv_rl
        rl c
        rl b
        jr ze1
ze2:    ex af,af'
        ret
zv_rl:  ld a,(hl)               ; (the marker left A, the carry its bit) A = the next byte shifted up, the marker in bit
        inc hl                  ; 0, the carry its top bit
        rla
        ret
        if $ > HSAT
        error "msx/v9k/v9unz.asm: zx_v9 passes the overlay lists' room (HSAT)"
        endif
