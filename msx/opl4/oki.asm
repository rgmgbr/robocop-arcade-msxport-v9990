; msx/opl4/oki.asm: the OKI's phrases (commands $3E-$4F) on an OPL4's wavetable (docs/OPL4_STUDY.md, step S1c).
; In the sound bank (msx/opl4/player.asm includes it). msx/sound.asm pcm_req hands a command over (ok_cmd) when
; opl_on says an OPL4 with wave RAM (6 or more); msx/opl4/okiload.asm (FAR16) has put the phrases there at power-on:
; tone 384 + (command - 3Eh), release 1.0.0's own PCM of each (8-bit, 7849.9 Hz), its loop on a zero after its end.
; The arcade's OKI MSM6295 has four voices; its driver sends before each phrase a stop byte, (~status & 0Fh) << 3
; with the chosen voice's bit (docs/ARCADE_ANALYSIS.md "Commands"): only the idle voices and the one it takes
; stop, so a phrase on another voice plays on. Each command has its voice (MAME's writes to the OKI, oki_tab), and
; here the voice is slot 0-3: the phrase stops what its slot plays (a key-off, RR 15: at once) and starts.
; With 128 KiB of wave RAM, $4B (map 7's) is not there: it stays v1.0.0's (the SCC's PCM), as every other
; effect does. Without an OPL nothing here runs.
; (S1f) With any OPL (opl_on nonzero) the stage clear's jingle $3B, the arcade's YM3812 tune that v1.0.0 plays as
; an effect (the SCC's PCM), is the OPL player's tune OPL_TUNES (msx/opl4/player.asm, tools/opl4/opl4music.py):
; ok_jg asks for it through mus_q, which opl_tick reads in the same VBL (snd_isr follows pcm_vbl_go everywhere).

ok_cmd:                         ; C = the command (pcm_req's pq_cmd, opl_on nonzero); not the OPL's: back to pq_c1
        ld a,c
        cp 03Bh                 ; (S1f) the clear's jingle, the YM3812's tune: the OPL's (ok_jg), never the SCC's
        jr z,ok_jg
        sub 03Eh
        cp 18
        jp nc,pq_c1
        ld e,a
        ld a,(opl_on)
        cp 0Ah                  ; 256 KiB of wave RAM or more (opl_on 0Ah on): every phrase on the wavetable
        jr nc,okc1
        cp 6                    ; (no wave RAM, opl_on 1-3: v1.0.0's path)
        jp c,pq_c1
        ld a,e
        cp 0Dh                  ; ($4B: in the wave RAM with 256 KiB or more only)
        jp z,pq_c1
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
        ld a,(op_fix)           ; (TM2B) the status not used (op_fix): 80 counts (313 us, over the header load's
        or a                    ; ~300 us) in place of the poll
        ld h,200
        jr z,okc1b
        ld h,80
okc1b:
        in a,(0E6h)
        ld b,a
okc2:
        in a,(FM_A)
        and 2
        jr z,okc3
        in a,(0E6h)             ; (a deadline: 200 counts of the turbo R's timer, 782 us)
        sub b
        cp h
        jr c,okc2
okc3:
        ld de,06880h            ; the key on (pan 0: both sides)
ok_ws:                          ; the slot's register D + C = E
        ld a,d
        add a,c
        ld d,a
        jp wv_w
ok_jg:                          ; (S1f) the jingle on the OPL (a request pending in this VBL gives way: the last wins)
        ld a,OPL_TUNES
        ld (mus_q),a
        ret

        include "oki_tab.inc"   ; tools/opl4/okiwave.py
        if (oki_tab & 0FFh) > 0EEh
        error "msx/opl4/oki.asm: oki_tab crosses a 256-byte page (okc1 adds to L only)"
        endif
