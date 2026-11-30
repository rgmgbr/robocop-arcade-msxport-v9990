; msx/opl4/oki.asm: the OKI's phrases (commands $3E-$4F) on an OPL4's wavetable (docs/OPL4_STUDY.md, step S1c).
; In the sound bank (msx/opl4/player.asm includes it). msx/sound.asm pcm_req hands a command over (ok_cmd) when
; opl_on says an OPL4 with wave RAM (6 or more); msx/opl4/okiload.asm (FAR16) has put the phrases there at power-on:
; tone 384 + (command - 3Eh), release 1.0.0's own PCM of each (8-bit, 7849.9 Hz), its loop on a zero after its end.
; The arcade's OKI MSM6295 has four voices; its driver sends before each phrase a stop byte, (~status & 0Fh) << 3
; with the chosen voice's bit (docs/ARCADE_ANALYSIS.md "Commands"): only the idle voices and the one it takes
; stop, so a phrase on another voice plays on. Each command has its voice (MAME's writes to the OKI, oki_tab), and
; here the voice is slot 0-3: the phrase stops what its slot plays (a key-off, RR 15: at once) and starts.
; With 128 KiB of wave RAM, $4B (map 7's) is not there: it stays v1.0.0's (the SCC's PCM), as every other
; effect does. Without an OPL4 nothing here runs.

ok_cmd:                         ; C = the command (pcm_req's pq_cmd); not an OKI phrase here: back to pq_c1
        ld a,c
        sub 03Eh
        cp 18
        jp nc,pq_c1
        ld e,a
        cp 0Dh                  ; ($4B: in the wave RAM with 256 KiB or more only, opl_on 0Ah on)
        jr nz,okc1
        ld a,(opl_on)
        cp 0Ah
        jp c,pq_c1
okc1:
        ld hl,oki_tab
        ld a,e
        add a,l
        ld l,a
        ld a,(hl)               ; bits 7-6 the OKI's voice: the slot
        rlca
        rlca
        and 3
        ld c,a
        ld a,(hl)               ; bits 5-0 TL / 2: register 50h's TL x 2 and LD (the level at once)
        and 03Fh
        add a,a
        add a,a
        inc a
        ld b,a
        ld a,e                  ; L = the tone's low 8 bits (384 + the phrase)
        add a,080h
        ld l,a
        ld de,06800h            ; the slot's key off (RR 15: the OKI's stop)
        call ok_ws
        ld d,050h
        ld e,b
        call ok_ws
        ld de,02065h            ; FN 434's low 7 bits and the tone's bit 8
        call ok_ws
        ld de,038E3h            ; OCT -2, FN's high bits: 44,100 x 2^(OCT-1) x 1458 / 1024 = 7848.8 Hz (the PCM's
                                ; 7849.9; S1c's first run with OCT -3 played an octave low in openMSX)
        call ok_ws
        ld d,008h               ; the tone: its header loads (status bit 1, LD: about 300 us, the datasheet)
        ld e,l
        call ok_ws
        in a,(0E6h)
        ld b,a
okc2:
        in a,(FM_A)
        and 2
        jr z,okc3
        in a,(0E6h)             ; (a deadline: 200 counts of the turbo R's timer, 782 us)
        sub b
        cp 200
        jr c,okc2
okc3:
        ld de,06880h            ; the key on (pan 0: both sides)
ok_ws:                          ; the slot's register D + C = E
        ld a,d
        add a,c
        ld d,a
        jp wv_w

        include "oki_tab.inc"   ; tools/opl4/okiwave.py
        if (oki_tab & 0FFh) > 0EEh
        error "msx/opl4/oki.asm: oki_tab crosses a 256-byte page (okc1 adds to L only)"
        endif
