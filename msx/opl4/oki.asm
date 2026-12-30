; msx/opl4/oki.asm: the OKI's phrases (commands $3E-$4F) on an OPL4's wavetable (docs/OPL4_STUDY.md, step S1c).
; In the sound bank (msx/opl4/player.asm includes it). msx/sound.asm pcm_req hands a command over (ok_cmd) when
; opl_on says an OPL4 with wave RAM (6 or more); msx/opl4/okiload.asm (FAR16) has put the phrases there at power-on:
; tone 384 + (command - 3Eh), release 1.0.0's own PCM of each (8-bit, 7849.9 Hz), its loop on a zero after its end.
; The arcade's OKI MSM6295 has four voices; its driver sends before each phrase a stop byte, (~status & 0Fh) << 3
; with the chosen voice's bit (docs/ARCADE_ANALYSIS.md "Commands"): only the idle voices and the one it takes
; stop, so a phrase on another voice plays on. Each command has its voice (MAME's writes to the OKI, oki_tab), and
; here the voice is slot 0-3: the phrase silences what its slot plays and starts. (OR2) The slot's writes in the order
; of an OPL4 game that plays right on real machines: TL 7Fh with level direct (silent at once), key off, octave,
; F-number, the tone (its header loads), TL with level direct, key on, with no wait for the header's load (the manual,
; p. 19, bars only the tone's header registers meanwhile). (fx58) The interrupts off for a register at a time (ok_ws: its
; select and its data, some 57 us), not for the whole start: its 456 us held the V9990's line interrupts up to 7 lines, and
; the HUD's bands have 3 to spare; on a real machine, whose two video chips drift, a start fell on a band now and then
; (some lines at the HUD's edge in the wrong colours for a frame). The slot's countdown is 0 meanwhile, so that ok_tick
; leaves the slot alone. Every phrase ends with its key off, as that game ends every sound: ok_cnt counts the VBLs to its end
; (its length / 128 x 5/4 + 2, at most 255, at 60 Hz: the chip's 7848.8 Hz is 130.8 bytes a VBL; x 27/32 at 50 Hz,
; 157.0 bytes a VBL),
; and ok_tick then sets TL 7Fh with level direct and keys the slot off; till then, the loop on the zero.
; With 128 KiB of wave RAM, $4B (round 9's) stands in $4F's place from that round's start-up on (ots: msx/opl4/okiload.asm
; okl_sw). Without an OPL nothing here runs.
; (S1f) With any OPL (opl_on nonzero) the stage clear's jingle $3B, the arcade's YM3812 tune that v1.0.0 plays as
; an effect (the SCC's PCM), is the OPL player's tune OPL_TUNES (msx/opl4/player.asm, tools/opl4/opl4music.py):
; ok_jg asks for it through mus_q, which opl_tick reads in the same VBL (snd_isr follows pcm_vbl_go everywhere).
; (fx72) V9K, 256 KiB of wave RAM or more: ED-209's shell $28 is a nineteenth phrase, OK_SHL, tone 402, on slot 1, the OKI's second voice's (the
; hostages' $47 and $4F, which no fight with an ED-209 has). Started, counted and ended as the others.

ok_cnt: equ mus_on              ; (OR2) 4 bytes: each slot's VBLs to its phrase's end (0: none). v1.0.0's mus_on to
                                ; mus_fade (msx/ram.inc), which only its own music player uses: never with an OPL;
                                ; zeroed by snd_init
OK_SHL: equ 18                  ; (fx72) the phrase behind $4F: ED-209's shell $28

ok_cmd:                         ; C = the command (pcm_req's pq_cmd, opl_on nonzero); not the OPL's: back to pq_c1
        ld a,c
        cp 03Bh                 ; (S1f) the clear's jingle, the YM3812's tune: the OPL's (ok_jg), never the SCC's
        jp z,ok_jg
        if V9K
        call ok_its             ; (HW61) a phrase of the OPL4's: the music's tick starts it, right after this VBL's part
        jp nc,pq_c1
        ret
ok_play:                        ; (HW61; msx/sound.asm x_snd_tick, before the tune's own tick, the interrupts on) the phrases among the
        ld hl,ok_qh             ; requests that the VBL has taken since the last tick, in their order. Until test ROM 60 the VBL's part
        ld a,(sfx_qh)           ; sent them, 9 lines each with the V9958's interrupts held (the effects' ring ran dry) or the V9990's
        cp (hl)                 ; blank work held up. Here both come through, as amid a tune's notes, and a tick that comes amid the
        ret z                   ; blank's work waits for its end (msx/isr.asm iv_clock)
        ld a,(hl)
        ld e,a
        inc a
        and 7
        ld (hl),a
        ld d,0
        ld hl,sfx_qb
        add hl,de
        ld c,(hl)
        call ok_its
        call c,okc1
        call sr_now             ; an effect's ring filled behind each: the V9990's blank work may come in next, and line 0's refill late
        jr ok_play
ok_its:                         ; C = a command: carry, E = the phrase, when it is the OPL4's
        ld de,0A00h+OK_SHL      ; (fx72) ED-209's shell $28, the phrase behind $4F, with 256 KiB of wave RAM or more (opl_on 0Ah on): asked for as
        ld a,c                  ;   a projectile's type 5 (msx/bullets.asm eb_fire), as the ring holds it, or by its command (msx/sound.asm pcm_req
        cp 055h                 ;   has turned the one into the other). One of the YM2203's sounds, it had the SCC's one slot, which his gun and its
        jr z,oki1               ;   stomp hold for nearly the whole fight: here it sounds beside them, as in the arcade
        cp 028h
        jr z,oki1
        sub 03Eh
        cp 18
        ret nc
        ld e,a
        ld d,6                  ; (opl_on 6: 128 KiB, which hold every phrase of the OKI's that a round asks for: msx/opl4/okiload.asm okl_sw; no wave
oki1:                           ;   RAM, opl_on 1-3: v1.0.0's path)
        ld a,(opl_on)
        cp d
        ccf
        ret
        else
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
        endif
okc1:                           ; E = the phrase (0-17; (fx72) OK_SHL)
        ld hl,oki_tab
        if V9K
        ld d,0
        add hl,de
        else
        ld a,e
        add a,l
        ld l,a
        endif
        ld a,(hl)               ; bits 7-6 the OKI's voice: the slot
        rlca
        rlca
        and 3
        ld c,a
        ld a,(hl)               ; bits 5-0 TL / 2: register 50h's TL x 2 and LD (the level at once)
        and 03Fh
        if OPL_UP
        sub OPL_UP              ; (FX1) up by the music's rise (msx/equ.inc OPL_UP), to full (TL 0) at most
        jr nc,okc_up
        xor a
okc_up:
        endif
        add a,a
        add a,a
        inc a
        ld b,a
        ld hl,ok_cnt            ; (fx58) the slot's countdown 0 till its new one, at the end
        ld a,c
        add a,l
        ld l,a
        ld (hl),0
        push hl
        ld a,e                  ; L = the tone's low 8 bits (384 + the phrase)
        add a,080h
        ld l,a
        ld de,050FFh            ; TL 7Fh with level direct: silent at once
        call ok_ws
        ld de,06800h            ; key off (pan 0)
        call ok_ws
        ld de,038E3h            ; OCT -2, FN's high bits: 44,100 x 2^(OCT-1) x 1458 / 1024 = 7848.8 Hz (the PCM's
        call ok_ws              ; 7849.9; S1c's first run with OCT -3 played an octave low in openMSX)
        ld de,02065h            ; FN 434's low 7 bits and the tone's bit 8
        call ok_ws
        ld d,008h               ; the tone: its header loads (status bit 1, LD: about 300 us, the datasheet)
        ld e,l
        call ok_ws
        if LAB == 55            ; (PR5, the probe build only) the status right after the tone's write: LD (bit 1)
        in a,(0C4h)             ; still set when TL and the key on follow (msx/equ.inc P5_LDA; PR5b: P5J_LDH sets
        call P5J_LDH            ; P5_LDS too, the start seen)
        endif
        ld d,050h               ; its TL with level direct
        ld e,b
        call ok_ws
        ld de,06880h            ; the key on (pan 0: both sides)
        call ok_ws
        ld h,0                  ; the countdown: sfx_tab's row of 3Eh + the phrase (its length at +3, with 64 zeros; L =
        add hl,hl               ; 80h + the phrase)
        add hl,hl
        add hl,hl
        ld de,sfx_tab+3-8*042h
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        add hl,hl               ; H = the length / 128 (its bit 8 in the carry: then the most, 255)
        ld a,h
        jr c,okc2
        ld e,a                  ; and a quarter more: the ticks due run back to back after a late one, so the tick
        srl a                   ; may come faster than the VBL for a while (13 % in OR2's walk, ED-209's voice cut
        srl a                   ; 90 ms early without it); the slot then loops on its zero a little longer
        add a,e
        jr c,okc2
        cp 0FEh
        jr c,okc3
okc2:
        ld a,0FDh
okc3:
        add a,2
        ld e,a
        ld a,(pcm_pal)          ; 50 Hz: x 27/32
        or a
        jr z,okc4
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
okc4:
        pop hl
        ld (hl),e
        ret
        if (ok_cnt & 0FFh) > 0FCh
        error "msx/opl4/oki.asm: ok_cnt crosses a 256-byte page (ok_cmd adds to L only)"
        endif
ok_ws:                          ; the slot's register D + C = E, the interrupts off meanwhile (fx58: then as they were, P/V):
        ld a,d                  ; nobody else's access of the wave part comes between its select and its data
        add a,c
        ld d,a
        ld a,i
        push af
        di
        call wv_w
        pop af
        ret po
        ei
        ret
ok_jg:                          ; (S1f) the jingle on the OPL (a request pending in this VBL gives way: the last wins)
        ld a,OPL_TUNES
        ld (mus_q),a
        ret

ok_tick:                        ; (OR2; msx/sound.asm x_snd_tick, every VBL with an OPL) each slot's countdown: at its
        ld hl,ok_cnt            ; phrase's end TL 7Fh with level direct, then the key off (BC, DE, HL lost)
        ld c,0
okt1:
        ld a,(hl)
        or a
        jr z,okt2
        dec (hl)
        jr nz,okt2
        ld de,050FFh
        call ok_ws
        ld de,06800h
        call ok_ws
okt2:
        inc hl
        inc c
        ld a,c
        cp 4
        jr c,okt1
        ret

        include "oki_tab.inc"   ; tools/opl4/okiwave.py
        if V9K
        include "oki_shell.inc" ; (fx72) the phrase OK_SHL's, on slot 1 (tools/v9k/fx72/mkshell.py). Its countdown is by the row behind $4F's, the
        endif                   ;   pair $3F+$48's, which is 186 samples longer than its own: a VBL more on its zero (tests/test_fx72.py)
        if (V9K == 0) & ((oki_tab & 0FFh) > 0EEh)
        error "msx/opl4/oki.asm: oki_tab crosses a 256-byte page (okc1 adds to L only)"
        endif
