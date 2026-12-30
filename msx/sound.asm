; msx/sound.asm: the music at the VBL (docs/SOUND_PLAN.md), run from ROM bank 3Fh mapped at 8000h:
; the Konami SCC mapper shows the SCC's registers at 9800h whenever 3Fh is written to 9000h, the
; bank's first 6 KB at 8000h-97FFh with them, so the player and the SCC share the window.
; tools/mkrom.py --snd assembles it after msx/game.asm with that build's labels and puts it in bank
; 3Fh (SND_BANK, the ROM's last of 64). msx/isr.asm's snd_isr maps it and calls snd_tick from the
; VBL, interrupts off, then maps the main program's banks back (sh_8, sh_a: map8, mapa).
;
; The tunes: tools/msxmusic.py's blob MUS (music_tab.inc: mus_tab), the arcade's YM3812 voices on the
; SCC's 5 and the PSG's 3: a header (the voices' kinds, channels, streams' and loops' offsets in
; the blob: bank MUS_BANK + offset / 8192, address A000h + offset % 8192), the waveforms (32 bytes
; each, in the header's bank), then a stream a voice: records of a duration in ticks (1-255) and a
; ctl byte (bits 0-3 the volume; bit 4 a period word follows; bit 5 a waveform's number follows),
; 0 the stream's end (on from its loop). A tick a VBL at 60 Hz (the arcade's 17.5 ms tick is
; 16.7 ms here: the rhythm exact, 5 % quicker); at 50 Hz the tune's step adds a tick to some VBLs
; (the arcade's tempo). The SCC's voices 3 and 4 share one waveform (the original SCC's): the
; tables give voice 4 voice 3's.
;
; The main program asks through mus_q (msx/ram.inc): 1-MUS_TUNES a tune from its start, MQ_FADE
; the arcade's fade (its 15 volume steps, FADE_T VBLs each, then silence), MQ_STOP silence.
;
; The effects (docs/SOUND_PLAN.md, "The sound effects"): the arcade's own sounds, each command's
; recorded alone in MAME, as 8-bit PCM (tools/msxsfx.py: blob SFX from bank SFX_BANK, sfx_tab.inc).
; One at a time on SCC channel 2, theirs alone (tools/msxmusic.py leaves it silent: the music never
; loses a voice to them; test37 lent channels 3-4 and 2, and the chords came and went with every
; shot). The channel's 32-byte waveform is a ring: its period
; 455 plays a sample every 456 clocks (two display lines, 7849.9 Hz), from position 0 when the effect
; starts (the deformation register's bit 5: a frequency write restarts the waveform; real SCCs and
; openMSX do it), and the refills write the samples due by the next one, PS_M ahead of the read
; point, at fixed lines: the VBL (212), line interrupts at 0, 50, 100 and 150, and the split's (its
; writes end near line 202). At 50 Hz (313 lines, none to aim at between 254 and the next frame's 0)
; a sample every 3 lines, two of every three: the VBL, 250, 0, 66, 132 and the split.
; (HW61) The V9990 edition's refills follow the turbo R's own timer, not the lines: each writes as many samples as were played
; since the last (ps_ref60), so that the ring is full after every refill, whenever it comes. The V9990's
; interrupts hold the V9958's off, up to 17 lines (the HUD's bands), and on a real machine, whose two video chips drift against
; each other, they fall on any line. By the lines, a start held off more than some four lines let every later refill write over
; samples not played yet (the effect rough from end to end), a refill held off more than seven came too late. Six refills a
; frame (PCM_NEV: at most 43 lines apart, but from the VBL to line 0, where the music's end fills the ring once more:
; x_snd_run) bear 17 lines anywhere.
; The main program asks with sfx (msx/isr.asm: a ring of 8 commands, read at the VBL).

        include "main_labels.inc"

        org SND_AT
        if V9K
j_snd_tick:  jp x_snd_run        ; (SR1) the tick, then the ticks due meanwhile (msx/isr.asm snd_isr's guard)
        else
j_snd_tick:  jp x_snd_tick
        endif
j_snd_init:  jp x_snd_init
        if V9K
j_pcm_vbl:   jp w_pcm_vbl        ; (RH2, F2) the refills with the V9990's interrupts on (rfi_on)
        else
j_pcm_vbl:   jp x_pcm_vbl
        endif
j_pcm_line:  jp x_pcm_line
        if V9K
j_pcm_split: jp w_pcm_split
        else
j_pcm_split: jp x_pcm_split
        endif
j_en_snd:    jp x_en_snd
j_pcm_front: jp x_pcm_front
j_opl_res:   jp x_opl_res        ; (S1ab, msx/opl4/player.asm)
j_pw_fw:     jp fw1              ; (PW1) msx/opl4/pwdet.asm's (FAR16) calls: an FM register D = E (A 0 bank 0, 2 bank 1), the
j_pw_wr:     jp wv_r             ;   wave part's register A read, BUSY and LD polled clear, B ms, the start-up's registers, the
j_pw_rdy:    jp oi_rdy           ;   voices' level and the keys off (msx/opl4/player.asm)
j_pw_ms:     jp oi_ms
j_pw_set:    jp oi_set
j_pw_fm:     jp oi_fm
        if (j_pw_fw-pw_fw) | (j_pw_fm-pw_fm)
        error "msx/sound.asm: the jump table is not msx/equ.inc's (pw_fw, pw_fm)"
        endif

SCC_WAVE:   equ 09800h          ; 32 bytes a channel (channels 0-3; 4 plays 3's)
SCC_FREQ:   equ 09880h          ; 2 bytes a channel: the period's low 8 bits, its high 4
SCC_VOL:    equ 0988Ah          ; a byte a channel (0-15)
SCC_ON:     equ 0988Fh          ; bits 0-4: the channels on
PSG_A:      equ 0A0h
PSG_W:      equ 0A1h
FADE_T:     equ 3               ; VBLs a fade step (the arcade's $C2-$DE: 15 steps in 0.7 s)
SCC_DEF:    equ 098E0h          ; the deformation register (the SCC's; the SCC-I's in SCC mode at 98C0h)
SCC_DEF2:   equ 098C0h
PER_60:     equ 455             ; the effects' period: a sample every 456 clocks (two lines)
PER_50:     equ 683             ;   at 50 Hz every 684 (three lines)
PCM_LD:     equ 32              ; (HW61, V9K, 60 Hz) the samples of the ring from the one being played on after a refill: all of it, the
                                ;   last one written over the one that has just been played
PCM_MUL:    equ 2012            ;   a sample is 456 clocks, a count of the turbo R's timer 14: 65,536 x 14 / 456 = 2,012.07
BANK_NEW:   equ 6080            ; the blob's new bytes a bank (64 more: the next bank's first ones),
                                ; all below B800h: the MSX Pico+ shows the SCC there too while 3Fh is at
                                ; 9000h (tools/msxsfx.py PAGE; the tunes alike: rd)

PS_ON:      equ 0               ; an effect's slot (PS_SIZE bytes from pcm_s): 0 free, 1 playing, 2 its
                                ;   last samples written (silent at the next refill), 3 to start at
                                ;   the next event, 4 restarted (its first refill and volume due)
PS_REM:     equ 1               ;   60 Hz: samples due more (the write-ahead, at a start); 50 Hz: lines
PS_BANK:    equ 2               ;   the next sample's bank (PS_REM to PS_BASE in the 60 Hz refill's order)
PS_PTR:     equ 3               ;   word: its address (A000h-BFBFh)
PS_LEFT:    equ 5               ;   word: samples left in the blob
PS_K:       equ 7               ;   the next write's address in the SCC (low byte: PS_BASE + 0-31)
PS_BASE:    equ 8               ;   its waveform's (low byte: 60h channel 3, 40h channel 2)
PS_CH:      equ 9               ;   its SCC channel
PS_VOL:     equ 10              ;   its volume (sfx_tab)
PS_PH:      equ 11              ;   at 50 Hz: 1 when the next sample is a pair's second
PS_OWN:     equ 12              ;   its channels' bits (pcm_own)
PS_USE:     equ 13              ;   the arcade's channels it uses (sfx_tab)
PS_PRI:     equ 14              ;   its priority
PS_AGE:     equ 15              ;   its start's number (pcm_age)
PS_CMD:     equ 16              ;   the command
PS_M:       equ 17              ;   samples written ahead of the read point (slot 1's refill comes
                                ;   after slot 0's: 6 against 5)
PS_HOLD:    equ 18              ;   nonzero: his punch's $3F (state 3) held by the last batch (pv_hold)
PS_SIZE:    equ 20

MV_PTR:     equ 0               ; a voice (MV_SIZE bytes from mus_v): word, its next record
MV_BANK:    equ 2               ;   its bank
MV_LEFT:    equ 3               ;   ticks left of the record in effect (0: none)
MV_LPTR:    equ 4               ;   word: its loop's first record
MV_LBANK:   equ 6               ;   its bank
MV_VOL:     equ 7               ;   the volume
MV_PER:     equ 8               ;   word: the period (SCC 12 bits, PSG tone 12, noise 5)
MV_WAVE:    equ 10              ;   the waveform's number (SCC)
MV_CHG:     equ 11              ;   to write: bit 0 the volume, 1 the period, 2 the waveform
MV_KIND:    equ 12              ;   0 SCC, 1 PSG tone, 2 PSG noise
MV_CH:      equ 13              ;   its channel (SCC 0-4, PSG 0-2)
MV_BIT:     equ 14              ;   (M1) its bit in mus_chg: voice k's is 1 << k
MV_SIZE:    equ 16

x_snd_init:                       ; (init, before the interrupt routine) no tune, the chips silent
        ld hl,mus_q
        if V9K                  ; (fx72) in one go, the effects' bytes being right behind the music's: the bank is full
        ld b,SFXR_END-mus_q
        if SNDR_END != SFXR
        error "msx/sound.asm: the effects' bytes are not right behind the music's (msx/ram.inc)"
        endif
        if SFXR_END-mus_q > 255
        error "msx/sound.asm: over 255 bytes to clear"
        endif
        else
        ld b,SNDR_END-mus_q
        endif
si_clr:
        ld (hl),0
        inc hl
        djnz si_clr
        if V9K == 0
        ld hl,SFXR              ; (isr_install saves isr_head afterwards)
        ld b,SFXR_END-SFXR
si_clr2:
        ld (hl),0
        inc hl
        djnz si_clr2
        endif
        call opl_init           ; (S1ab) an OPL4 or an OPL3 at C4h (msx/opl4/player.asm)
        ld hl,ps_init           ; the effects' slot: SCC channel 2
        ld de,pcm_s+PS_CH
        ld bc,4
        ldir
        ld a,5
        ld (pcm_s+PS_M),a
        ld a,040h
        ld (pcm_s+PS_BASE),a
        ld hl,pcm_sch
        ld a,(RG9SAV)           ; (bit 1: a PAL VDP)
        and 2
        ld (pcm_pal),a
        jr z,si_tab
        ld hl,pcm_schp
si_tab:
        ld (pcm_tab),hl
        ld hl,pcm_isr_rom       ; the effects' line interrupt routine into RAM
        ld de,PCM_ISR
        ld bc,PCM_ISR_LEN
        ldir
        xor a
        ld (SCC_DEF),a
        ld (SCC_DEF2),a
        ld a,01Fh
        ld (SCC_ON),a
snd_quiet:                      ; the SCC's and the PSG's volumes 0 (but the effects' channels), the
        ld bc,0501h             ; PSG's tones and noise off
        ld e,0
sqv1:
        ld a,(pcm_own)
        and c
        call z,scc_vol          ; (A = 0)
        inc e
        sla c
        djnz sqv1
        ld e,0
        ld a,8
        call psg_w
        ld a,9
        call psg_w
        ld a,10
        call psg_w
        ld e,0BFh               ; (bit 7 set, 6 clear: the joystick's port A in, port B out)
        ld a,7
psg_w:                          ; PSG register A = E
        out (PSG_A),a
        ld a,e
        out (PSG_W),a
        ret

x_snd_tick:                       ; (snd_isr, every VBL, interrupts off; bank 3Fh at 8000h) uses all
        push ix                 ; but the alternate registers; A000h left on a music bank
        push de
        ld a,01Fh               ; (the channels on again every VBL: a store the MSX Pico+'s SCC missed
        ld (SCC_ON),a           ; must not keep them silent, robocop2's rule)
        ld a,(opl_on)           ; (S1ab) an OPL4 or an OPL3 at C4h: the tunes are its (msx/opl4/player.asm)
        or a
        jr nz,stk_opl
        ld a,(mus_q)
        or a
        call nz,mus_cmd
        ld a,(mus_on)
        or a
        jr z,stk_x
        call mus_adv
        ld a,(mus_pal)
        or a
        jr z,stk_o
        ld hl,mus_acc
        add a,(hl)
        ld (hl),a
        call c,mus_adv
stk_o:
        call mus_fd
        call mus_out
stk_x:
        ld a,14                 ; (the PSG's address left on the joysticks' register)
        out (PSG_A),a
        pop de
        pop ix
        ret
stk_opl:
        push iy
        if V9K
        call ok_play            ; (HW61) the OKI's phrases asked for (msx/opl4/oki.asm)
        endif
        call opl_tick
        call ok_tick            ; (OR2) the OKI's phrases keyed off at their ends (msx/opl4/oki.asm)
        pop iy
        jr stk_x

; --- a request (mus_q): A = 1-MUS_TUNES a tune from its start, MQ_FADE the fade, MQ_STOP silence
mus_cmd:
        ld hl,mus_q
        ld (hl),0
        cp MQ_FADE
        jp z,mc_fade
        jp nc,mus_stop
        dec a
        cp MUS_TUNES
        ret nc
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld hl,mus_tab
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        call mus_at
        ld (mus_wb),a
        call map_sa
        inc hl                  ; (the voices' number: 8)
        ld a,(RG9SAV)           ; the 50 Hz step (bit 1: a PAL VDP; 0 at 60 Hz)
        and 2
        jr z,mc1
        ld a,(hl)
mc1:
        ld (mus_pal),a
        inc hl
        inc hl                  ; (the waveforms' number)
        inc hl
        push hl
        ld de,8*8
        add hl,de
        ld (mus_wp),hl          ; the waveforms after the voices' 8 bytes each
        pop hl
        ld ix,mus_v
        ld b,8
        ld c,0BFh               ; the mixer: all off, port B out (built from the voices' kinds)
mc_v:
        ld a,(hl)
        ld (ix+MV_KIND),a
        inc hl
        ld e,(hl)
        ld (ix+MV_CH),e
        inc hl
        dec a
        jr z,mc_tone
        dec a
        jr nz,mc_s
        ld a,e                  ; noise on: bit 3 + channel clear
        add a,3
        jr mc_bit
mc_tone:
        ld a,e                  ; tone on: bit channel clear
mc_bit:
        push bc
        ld b,a
        inc b
        ld a,080h
mc_r:
        rlca
        djnz mc_r
        cpl
        pop bc
        and c
        ld c,a
mc_s:
        push bc
        call mc_ofs             ; the stream's start
        ld (ix+MV_BANK),a
        ld (ix+MV_PTR),e
        ld (ix+MV_PTR+1),d
        call mc_ofs             ; its loop
        ld (ix+MV_LBANK),a
        ld (ix+MV_LPTR),e
        ld (ix+MV_LPTR+1),d
        pop bc
        ld (ix+MV_LEFT),1
        xor a
        ld (ix+MV_VOL),a
        ld (ix+MV_CHG),a
        dec a
        ld (ix+MV_WAVE),a       ; (none written yet: the first one is)
        ld a,8                  ; (M1) its bit in mus_chg
        sub b
        call ch_bit
        ld (ix+MV_BIT),a
        ld de,MV_SIZE
        add ix,de
        djnz mc_v
        ld a,c
        ld (psg_mix),a
        call snd_quiet          ; (uses BC: the mixer back from psg_mix)
        ld a,(psg_mix)
        ld e,a
        ld a,7
        call psg_w
        xor a
        ld (mus_fade),a
        ld (mus_fdt),a
        ld (mus_acc),a
        ld (mus_chg),a
        inc a
        ld (mus_on),a
        ld (mus_cd),a           ; (every voice's first record at the first tick)
        ld (mus_min),a
        ret
mc_ofs:                         ; HL -> a 3-byte offset: A = its bank, DE = its address; HL past it
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        inc hl
        push hl
        call mus_at
        ex de,hl
        pop hl
        ret
mus_at:                         ; C:DE = an offset in the blob: A = its bank, HL = its address
        ld a,d
        and 01Fh
        or 0A0h
        ld h,a
        ld l,e
        ld a,d
        rlca
        rlca
        rlca
        and 7
        ld d,a
        ld a,c
        add a,a
        add a,a
        add a,a
        or d
        add a,MUS_BANK
        ret
mc_fade:
        ld a,(mus_on)
        or a
        ret z
        ld a,FADE_T
        ld (mus_fdt),a
        ret
mus_stop:
        xor a
        ld (mus_on),a
        ld (mus_fdt),a
        jp snd_quiet

; --- a tick: each voice's record ends, the next one read (its fields to write). The voices are walked
; only when the earliest record ends (mus_cd ticks after the last walk, which found it mus_min long):
; each voice is mus_min shorter then, those at 0 read their next record, in the voices' order as every
; tick did up to test74 (the music took 4 % of the MSX2's Z80 walking them every VBL)
mus_adv:
        ld hl,mus_cd
        dec (hl)
        ret nz
        ld a,(mus_min)          ; (M1: a record read sets its voice's bit in mus_chg only when it changes a field)
        ld c,a                  ; C = the ticks since the last walk
        ld e,0FFh               ; (M1, SPD3) E = the next walk's span: the least of the ticks left, found below
        ld hl,mus_v+MV_LEFT     ; (PERF1 SND) the walk unrolled: H stays (the voices in one page), L set a voice;
                                ; a record ended: IX the voice, mv_rec (B, C, DE kept), its new ticks back in A
        ld a,(hl)
        or a
        jr z,ma0n                ; (no record: left alone, as before)
        sub c
        ld (hl),a
        jr nz,ma0c
        ld ix,mus_v+0*MV_SIZE
        call mv_rec
        ld hl,mus_v+0*MV_SIZE+MV_LEFT
        ld a,(hl)
ma0c:
        cp e
        jr nc,ma0n
        ld e,a
ma0n:
        ld l,(mus_v+1*MV_SIZE+MV_LEFT)&255
        ld a,(hl)
        or a
        jr z,ma1n                ; (no record: left alone, as before)
        sub c
        ld (hl),a
        jr nz,ma1c
        ld ix,mus_v+1*MV_SIZE
        call mv_rec
        ld hl,mus_v+1*MV_SIZE+MV_LEFT
        ld a,(hl)
ma1c:
        cp e
        jr nc,ma1n
        ld e,a
ma1n:
        ld l,(mus_v+2*MV_SIZE+MV_LEFT)&255
        ld a,(hl)
        or a
        jr z,ma2n                ; (no record: left alone, as before)
        sub c
        ld (hl),a
        jr nz,ma2c
        ld ix,mus_v+2*MV_SIZE
        call mv_rec
        ld hl,mus_v+2*MV_SIZE+MV_LEFT
        ld a,(hl)
ma2c:
        cp e
        jr nc,ma2n
        ld e,a
ma2n:
        ld l,(mus_v+3*MV_SIZE+MV_LEFT)&255
        ld a,(hl)
        or a
        jr z,ma3n                ; (no record: left alone, as before)
        sub c
        ld (hl),a
        jr nz,ma3c
        ld ix,mus_v+3*MV_SIZE
        call mv_rec
        ld hl,mus_v+3*MV_SIZE+MV_LEFT
        ld a,(hl)
ma3c:
        cp e
        jr nc,ma3n
        ld e,a
ma3n:
        ld l,(mus_v+4*MV_SIZE+MV_LEFT)&255
        ld a,(hl)
        or a
        jr z,ma4n                ; (no record: left alone, as before)
        sub c
        ld (hl),a
        jr nz,ma4c
        ld ix,mus_v+4*MV_SIZE
        call mv_rec
        ld hl,mus_v+4*MV_SIZE+MV_LEFT
        ld a,(hl)
ma4c:
        cp e
        jr nc,ma4n
        ld e,a
ma4n:
        ld l,(mus_v+5*MV_SIZE+MV_LEFT)&255
        ld a,(hl)
        or a
        jr z,ma5n                ; (no record: left alone, as before)
        sub c
        ld (hl),a
        jr nz,ma5c
        ld ix,mus_v+5*MV_SIZE
        call mv_rec
        ld hl,mus_v+5*MV_SIZE+MV_LEFT
        ld a,(hl)
ma5c:
        cp e
        jr nc,ma5n
        ld e,a
ma5n:
        ld l,(mus_v+6*MV_SIZE+MV_LEFT)&255
        ld a,(hl)
        or a
        jr z,ma6n                ; (no record: left alone, as before)
        sub c
        ld (hl),a
        jr nz,ma6c
        ld ix,mus_v+6*MV_SIZE
        call mv_rec
        ld hl,mus_v+6*MV_SIZE+MV_LEFT
        ld a,(hl)
ma6c:
        cp e
        jr nc,ma6n
        ld e,a
ma6n:
        ld l,(mus_v+7*MV_SIZE+MV_LEFT)&255
        ld a,(hl)
        or a
        jr z,ma7n                ; (no record: left alone, as before)
        sub c
        ld (hl),a
        jr nz,ma7c
        ld ix,mus_v+7*MV_SIZE
        call mv_rec
        ld hl,mus_v+7*MV_SIZE+MV_LEFT
        ld a,(hl)
ma7c:
        cp e
        jr nc,ma7n
        ld e,a
ma7n:
        ld a,e
        ld (mus_cd),a
        ld (mus_min),a
        ret
        if (((mus_v+MV_LEFT)&255)+7*MV_SIZE)/256
        error "msx/sound.asm: mus_v's voices cross a page (mus_adv's walk adds to L only)"
        endif
mv_rec:                         ; (B, C, DE kept)
        push bc
        ld a,(ix+MV_BANK)
        call map_sa
        ld l,(ix+MV_PTR)
        ld h,(ix+MV_PTR+1)
        call rd
        or a
        jr nz,mr1
        ld a,(ix+MV_LBANK)      ; the stream's end: on from its loop
        ld (ix+MV_BANK),a
        call map_sa
        ld l,(ix+MV_LPTR)
        ld h,(ix+MV_LPTR+1)
        call rd
mr1:
        ld (ix+MV_LEFT),a
        call rd
        ld c,a
        and 00Fh
        cp (ix+MV_VOL)
        jr z,mr2
        ld (ix+MV_VOL),a
        set 0,(ix+MV_CHG)
mr2:
        bit 4,c
        jr z,mr3
        call rd
        ld (ix+MV_PER),a
        call rd
        ld (ix+MV_PER+1),a
        set 1,(ix+MV_CHG)
mr3:
        bit 5,c
        jr z,mr4
        call rd
        cp (ix+MV_WAVE)
        jr z,mr4
        ld (ix+MV_WAVE),a
        set 2,(ix+MV_CHG)
mr4:
        ld (ix+MV_PTR),l
        ld (ix+MV_PTR+1),h
        ld a,(ix+MV_CHG)        ; (M1) a field to write: the voice's bit in mus_chg
        or a
        jr z,mr5
        ld a,(ix+MV_BIT)
        ld hl,mus_chg
        or (hl)
        ld (hl),a
mr5:
        pop bc
        ret
rd:                             ; A = (HL), HL on (past B7FFh: A000h of the next bank; tools/msxmusic.py
        ld a,(hl)               ; PAGE: the MSX Pico+ shows the SCC at B800h-BFFFh too, 3Fh at 9000h)
        inc l                   ; (PERF1 SND) H looked at only when L wraps: HL is in A000h-B7FFh here
        ret nz
        inc h
        bit 3,h                 ; (HL A000h-BFFFh: B8h-BFh have bits 3 and 4 set)
        ret z
        bit 4,h
        ret z
        ld h,0A0h
        push af
        inc (ix+MV_BANK)
        ld a,(ix+MV_BANK)
        call map_sa
        pop af
        ret

; --- the fade: every FADE_T VBLs a step (the volumes 1 lower), silent after 15
mus_fd:
        ld a,(mus_fdt)
        or a
        ret z
        dec a
        ld (mus_fdt),a
        ret nz
        ld a,FADE_T
        ld (mus_fdt),a
        ld hl,mus_fade
        inc (hl)
        ld a,(hl)
        cp 15
        jp nc,mus_stop
        ld ix,mus_v
        ld b,8
        ld de,MV_SIZE
mf1:
        set 0,(ix+MV_CHG)
        add ix,de
        djnz mf1
        ld a,0FFh               ; (M1) every voice's bit
        ld (mus_chg),a
        ret

; --- the chips: each voice's changes (mus_chg: a bit a voice with some to write, voice k's 1 << k). (M1, SPD3)
; Only the voices with changes are visited, in the voices' order, up to the last one: the chips get the same
; writes in the same order as when all eight were walked (a voice's MV_CHG is nonzero exactly when its bit is set)
mus_out:
        ld hl,mus_chg
        ld a,(hl)
        or a
        ret z
        ld (hl),0
        ld b,a                  ; B = the voices left (bit 0 the next one); (PERF1 SND) unrolled: srl's Z says
                                ; none left after this one
        srl b
        jr nc,mo0n
        ld ix,mus_v+0*MV_SIZE
        ld a,(ix+MV_CHG)
        or a
        call nz,mo_voice        ; (B kept)
        inc b
        dec b
mo0n:
        ret z
        srl b
        jr nc,mo1n
        ld ix,mus_v+1*MV_SIZE
        ld a,(ix+MV_CHG)
        or a
        call nz,mo_voice        ; (B kept)
        inc b
        dec b
mo1n:
        ret z
        srl b
        jr nc,mo2n
        ld ix,mus_v+2*MV_SIZE
        ld a,(ix+MV_CHG)
        or a
        call nz,mo_voice        ; (B kept)
        inc b
        dec b
mo2n:
        ret z
        srl b
        jr nc,mo3n
        ld ix,mus_v+3*MV_SIZE
        ld a,(ix+MV_CHG)
        or a
        call nz,mo_voice        ; (B kept)
        inc b
        dec b
mo3n:
        ret z
        srl b
        jr nc,mo4n
        ld ix,mus_v+4*MV_SIZE
        ld a,(ix+MV_CHG)
        or a
        call nz,mo_voice        ; (B kept)
        inc b
        dec b
mo4n:
        ret z
        srl b
        jr nc,mo5n
        ld ix,mus_v+5*MV_SIZE
        ld a,(ix+MV_CHG)
        or a
        call nz,mo_voice        ; (B kept)
        inc b
        dec b
mo5n:
        ret z
        srl b
        jr nc,mo6n
        ld ix,mus_v+6*MV_SIZE
        ld a,(ix+MV_CHG)
        or a
        call nz,mo_voice        ; (B kept)
        inc b
        dec b
mo6n:
        ret z
        srl b
        jr nc,mo7n
        ld ix,mus_v+7*MV_SIZE
        ld a,(ix+MV_CHG)
        or a
        call nz,mo_voice        ; (B kept)
        inc b
        dec b
mo7n:
        ret z
        ret
mo_voice:                       ; A = its changes (B kept)
        push bc
        ld c,a
        ld (ix+MV_CHG),0
        ld e,(ix+MV_CH)
        ld d,0
        ld a,(ix+MV_KIND)
        or a
        jr nz,mo_psg
        ld hl,cb_tab            ; the SCC: a channel the effects hold is left to them (they give its
        add hl,de               ; voice everything again when they let it go); (PERF1 SND) its bit from
        ld a,(pcm_own)          ; cb_tab (ch_bit's loop took 96-164 T)
        and (hl)
        jr nz,mo_x
        bit 2,c
        call nz,mo_wave         ; (C, DE kept)
        ld hl,mo_sccj           ; (PERF1 SND) then the period (low, high) and the volume, stored through (nn)
        add hl,de               ; as scc_per and scc_vol do, by channel E's own code
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp (hl)
mo_x:
        pop bc
        ret
mo_vol:                         ; A = the voice's volume less the fade's steps (0 at least)
        ld a,(mus_fade)
        neg
        add a,(ix+MV_VOL)
        ret p
        xor a
        ret
mo_wave:                        ; its waveform into SCC channel E's (channel 4 plays 3's: none; a voice
        ld a,e                  ; without one, FFh, none either)
        cp 4
        ret z
        ld a,(ix+MV_WAVE)
        inc a
        ret z
        push bc
        push de
        ld a,(mus_wb)
        call map_sa
        ld l,(ix+MV_WAVE)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,(mus_wp)
        add hl,bc
        ex de,hl                ; DE = the waveform, L = the channel
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,SCC_WAVE
        add hl,bc
        ex de,hl
        ld bc,32
        ldir
        pop de
        pop bc
        ret
mo_psg:                         ; the PSG: E = its channel; A = 1 a tone, 2 the noise
        if SCCFX_ON
        push af                 ; (SND1) voice A lent to an effect's noise: the music's writes wait
        ld a,e
        or a
        jr nz,mops1
        ld a,(pcm_s+PS_ON)
        cp 5
        jr nz,mops1
        ld a,(pcm_s+PS_BANK)
        or a
        jr z,mops1
        pop af
        jp mo_x
mops1:
        pop af
        endif
        dec a
        jr nz,mop_n
        bit 1,c
        jr z,mop_v
        ld a,e
        add a,a
        out (PSG_A),a
        ld a,(ix+MV_PER)
        out (PSG_W),a
        ld a,e
        add a,a
        inc a
        out (PSG_A),a
        ld a,(ix+MV_PER+1)
        out (PSG_W),a
        jr mop_v
mop_n:
        bit 1,c
        jr z,mop_v
        ld a,6
        out (PSG_A),a
        ld a,(ix+MV_PER)
        out (PSG_W),a
mop_v:
        bit 0,c
        if SCCFX_ON
        jp z,mo_x               ; (SND1: mo_psg's lend test puts mo_x out of a relative jump's reach)
        endif
        if 1-SCCFX_ON
        jr z,mo_x
        endif
        ld a,e
        add a,8
        out (PSG_A),a
        call mo_vol
        out (PSG_W),a
        if SCCFX_ON
        jp mo_x
        endif
        if 1-SCCFX_ON
        jr mo_x
        endif

cb_tab: db 1,2,4,8,16              ; (PERF1 SND) ch_bit's values, channel 0-4
mo_sccj: dw mo_s0, mo_s1, mo_s2, mo_s3, mo_s4
mo_s0:                          ; (C: bit 1 the period, bit 0 the volume; BC on the stack)
        bit 1,c
        jr z,mo_s0v
        ld a,(ix+MV_PER)
        ld (SCC_FREQ+0),a
        ld a,(ix+MV_PER+1)
        ld (SCC_FREQ+1),a
mo_s0v:
        bit 0,c
        jr z,mo_s0x
        call mo_vol
        ld (SCC_VOL+0),a
mo_s0x:
        pop bc
        ret
mo_s1:                          ; (C: bit 1 the period, bit 0 the volume; BC on the stack)
        bit 1,c
        jr z,mo_s1v
        ld a,(ix+MV_PER)
        ld (SCC_FREQ+2),a
        ld a,(ix+MV_PER+1)
        ld (SCC_FREQ+3),a
mo_s1v:
        bit 0,c
        jr z,mo_s1x
        call mo_vol
        ld (SCC_VOL+1),a
mo_s1x:
        pop bc
        ret
mo_s2:                          ; (C: bit 1 the period, bit 0 the volume; BC on the stack)
        bit 1,c
        jr z,mo_s2v
        ld a,(ix+MV_PER)
        ld (SCC_FREQ+4),a
        ld a,(ix+MV_PER+1)
        ld (SCC_FREQ+5),a
mo_s2v:
        bit 0,c
        jr z,mo_s2x
        call mo_vol
        ld (SCC_VOL+2),a
mo_s2x:
        pop bc
        ret
mo_s3:                          ; (C: bit 1 the period, bit 0 the volume; BC on the stack)
        bit 1,c
        jr z,mo_s3v
        ld a,(ix+MV_PER)
        ld (SCC_FREQ+6),a
        ld a,(ix+MV_PER+1)
        ld (SCC_FREQ+7),a
mo_s3v:
        bit 0,c
        jr z,mo_s3x
        call mo_vol
        ld (SCC_VOL+3),a
mo_s3x:
        pop bc
        ret
mo_s4:                          ; (C: bit 1 the period, bit 0 the volume; BC on the stack)
        bit 1,c
        jr z,mo_s4v
        ld a,(ix+MV_PER)
        ld (SCC_FREQ+8),a
        ld a,(ix+MV_PER+1)
        ld (SCC_FREQ+9),a
mo_s4v:
        bit 0,c
        jr z,mo_s4x
        call mo_vol
        ld (SCC_VOL+4),a
mo_s4x:
        pop bc
        ret

map_sa:                         ; (the music) A at A000h, sh_a too: the music runs with interrupts on and
        ld (sh_a),a             ; the effects' line interrupt maps the shadows back
        ld (BANK_A000),a
        ret

ch_bit:                         ; A = 1 << A (an SCC channel's bit)
        push bc
        ld b,a
        inc b
        ld a,080h
cb1:
        rlca
        djnz cb1
        pop bc
        ret

; --- the effects -------------------------------------------------------------------------------
ps_init:    db 2,0,0,004h           ; (PS_CH, PS_VOL, PS_PH, PS_OWN of the slot)

x_pcm_vbl:                      ; (the VBL, interrupts off) the VBL's refill first (the waveforms run
        push de                 ; on it), then the requests: a new effect starts at the next line
        push ix                 ; interrupt of theirs
        ld a,(hs_on)            ; (F13b) the play time (msx/far15.asm), every VBL of every mode while it runs
        or a
        call nz,bt_vbl
        if SCCFX_ON
        ld a,(pcm_s+PS_ON)      ; (SND1) a synthesized effect's tick
        cp 5
        call z,syn_tick
        endif
        ld a,(pcm_on)
        or a
        ld a,0
        call nz,pcm_sync        ; event 0
        ld a,(sfx_qh)           ; (the batch's first request: pv_hold reads its last)
        push af
pv_q:
        ld a,(sfx_qh)
        ld hl,sfx_qt
        cp (hl)
        jr z,pv_s
        ld e,a
        ld d,0
        ld hl,sfx_qb
        add hl,de
        inc a
        and 7
        ld (sfx_qh),a
        ld a,(hl)
        call pcm_req
        if V9K                  ; (HW61) P#6 bit 0: the V9990's frame waits for the end of this (V9_GATE), and with more than some four of them
        in a,(066h)             ; its line 227 passes, the whole frame in the bottom band's colours: the rest of the batch goes at the next VBL
        rrca                    ; (sfx_qb keeps it; one goes in each at least, also out of the play, where that flag stays)
        jr nc,pv_q
        else
        jr pv_q
        endif
pv_s:
        pop bc
        call pv_hold
        ld a,(pcm_new)          ; one to start with none playing: their line interrupts from the next
        or a
        jr z,pv_x
        ld a,(pcm_on)
        or a
        jr nz,pv_x
        inc a
        ld (pcm_on),a
        ld (pcm_ev),a
        ld hl,(pcm_tab)         ; (the VBL's entry: its next line interrupt's R#19)
        inc hl
        ld a,(hl)
        call arm_r19
        call head_pcm
pv_x:                           ; (eq1s, A2; HW61) not in the V9990 edition: its R#23 stays 0 on every map (msx/isr.asm iv_vert), so
        if V9K == 0             ; R#19 is map 1's on all of them (docs/HW_OPL4.md C5)
        ld a,(st_flags)         ; (the vertical maps, F4: no effect playing, the split's R#19 again,
        rrca                    ; with this frame's R#23: the split left a line already passed)
        jr nc,pv_x2
        ld a,(pcm_on)
        or a
        call z,arm_split
pv_x2:
        endif
        pop ix
        pop de
        ret

; B = sfx_qh before this batch. His punch's $3F and the thug's cry come in one tick, but a VBL may fall
; between their requests (0.2-1.7 ms apart): then the cry, in the next batch, would cut $3F after a
; frame. So when a batch's last request is $3F and it waits in the slot (state 3), it is held one VBL:
; not started, the channel silent. In the next batch a cry makes the pair (pq_cmd: state 3, $3F);
; anything else is asked as before against it, and after that batch it starts (or what took its place),
; a VBL late. Nothing else is held.
pv_hold:
        ld hl,pcm_s+PS_HOLD     ; the one held by the last batch: it starts now (pq_take has asked for
        ld a,(hl)               ; a sound that took its place already)
        or a
        jr z,ph1
        ld (hl),0
        ld a,(pcm_s+PS_ON)
        cp 3
        jr nz,ph1
        ld a,1
        ld (pcm_new),a
ph1:
        ld a,(sfx_qh)           ; this batch's last request
        cp b
        ret z                   ; (none)
        dec a
        and 7
        ld e,a
        ld d,0
        ld hl,sfx_qb
        add hl,de
        ld a,(hl)
        cp 03Fh
        ret nz
        ld a,(pcm_s+PS_ON)      ; $3F waiting in the slot
        cp 3
        ret nz
        ld a,(pcm_s+PS_CMD)
        cp 03Fh
        ret nz
        ld (pcm_s+PS_HOLD),a
        xor a
        ld (pcm_new),a
        ld ix,pcm_s             ; (a sound it took the slot from stops now: its refills have ended)
        jp ps_quiet

x_pcm_line:                     ; (the front's line interrupt, msx/isr.asm pcm_fline) its refill; the
        push ix                 ; switch's line before the next (cf4b)
        ld a,(pcm_ev)
        call pcm_sync
        pop ix
        jp sw_arm
        if V9K
rfi_on:                         ; (RH2, F2) a V9958 refill with the interrupts on, ISR_RAM's routine V9_GATE meanwhile
        push af                 ; (FZ1) never with a front's routine at ISR_RAM (pcm_fr 1: msx/far3.asm fisr_rom, far13's
        ld a,(pcm_fr)           ; nisr_rom; the shooting range's 2 is a jump: HW61). That is code from its first byte, and
        dec a                   ; V9_GATE's address over its 2nd and 3rd bytes made it "push af / jp (hl)": an interrupt
        jr z,rfo_fr             ; amid the refill (the V9990's frame, its clock drifting against the V9958's) jumped
        pop af                  ; through HL (test ROM 31's crash at BEST PLAYERS' typing on an FPGA V9990)
        ld hl,(ISR_RAM+1)       ; (msx/v9k/v9boot.asm v9_gate): the V9990's interrupts reach its dispatcher, so the
        ld (V9_NEST),hl         ; HUD's raster swaps keep their lines (the refills held them off up to 6.6 lines);
        ld hl,V9_GATE           ; any other comes back with the interrupts off and waits for the refill's end. HL lost
        ld (ISR_RAM+1),hl
        ei
        ret
rfo_fr: pop af                  ; (FZ1) the front's refill with the interrupts off, as its routine calls it (x_pcm_vbl's
        ret                     ; rule); rfi_off then finds no V9_GATE there and leaves ISR_RAM alone
w_pcm_vbl:                      ; (RH2, F2) j_pcm_vbl's and j_pcm_split's refills (msx/isr.asm pcm_vbl_go, pcm_split_go)
        call rfi_on
        call x_pcm_vbl
        jr rfi_off
w_pcm_split:
        call rfi_on
        call x_pcm_split
rfi_off:                        ; the interrupts off, ISR_RAM's routine back unless the refill set another (DE, HL lost)
        di
        ld hl,(ISR_RAM+1)
        ld de,V9_GATE
        or a
        sbc hl,de
        ret nz
        ld hl,(V9_NEST)
        ld (ISR_RAM+1),hl
        ret
        endif
x_pcm_lf:                       ; (PACE1) PCM_ISR's own call (interrupts off, AF, BC, DE, HL kept there):
        if V9K                  ; (RH2, F2) the refill with the V9990's interrupts on (msx/isr.asm): rfi_on and rfi_off by hand
        ld hl,PCM_ISR           ; (HW61, time), ISR_RAM being on PCM_ISR here; no switch in this edition (sw_arm)
        ld (V9_NEST),hl
        ld hl,V9_GATE
        ld (ISR_RAM+1),hl
        ei
        ld a,(pcm_s+PS_ON)      ; (HW61, time) the usual one, the slot playing (1: nothing to start then), 60 Hz: pcm_sync's steps
        dec a                   ; without what cannot be here (the VBL next, a slot that has ended, ISR_RAM's head)
        jr nz,plf_g
        ld a,(pcm_pal)
        or a
        jr nz,plf_g
        ld hl,pcm_ev
        inc (hl)
        call ps_ref60
        ld a,(pcm_ev)           ; (the next event) this one's entry: the next line interrupt's R#19 (0: the split's)
        add a,a
        ld e,a
        ld d,0
        ld hl,(pcm_tab)
        add hl,de
        dec hl
        ld a,(hl)
        or a
        jr z,plf_s
        ld hl,r19_adj
        add a,(hl)
        out (VDP_CTRL),a
        ld a,080h+19
        out (VDP_CTRL),a
plf_x:  di
        ld hl,(V9_NEST)
        ld (ISR_RAM+1),hl
        jp pcm_back
plf_g:  ld a,(pcm_ev)
        call pcm_sync
        jr plf_x
plf_s:  call arm_split
        jr plf_x
        else
        ld a,(pcm_ev)           ; the refill, the switch's line (sw_arm's own first test inline), then the
        call pcm_sync           ; main program's banks back; pcm_sync keeps IX itself
        ld a,(SW_DUE)
        or a
        call nz,sw_arm
        jp pcm_back
        endif

x_pcm_front:                    ; (the front, after snd_init) the effects there: its own interrupt
        xor a                   ; routine takes their line interrupts (msx/far3.asm fisr_rom) and R#23
        ld (r19_adj),a          ; is 0, so the lines are the display's own (pcm_schf), the last refill
        ld (st_flags),a
        inc a
        ld (pcm_fr),a
        ld hl,pcm_schf          ; at line FR_R19S in the split's place
        ld a,(pcm_pal)
        or a
        jr z,xpf1
        ld hl,pcm_schfp
xpf1:
        ld (pcm_tab),hl
        ret

x_pcm_split:                    ; (after the split's writes) their refill; without effects the R800's
        push de                 ; R#19 back on its split's first line (the Z80's stays the split's)
        ld a,(pcm_on)
        or a
        jr z,xpp1
        ld a,PCM_SPL
        call pcm_sync
        jr xpp2
xpp1:
        ld a,(pcm_fr)           ; (the front: no split)
        or a
        jr nz,xpp2
        ld a,(cpu_r8)
        or a
        ld a,SPLIT_R19E
        call nz,arm_r19
xpp2:                           ; (eq1s, A2; HW61: not in the V9990 edition, as pv_x above: it parked R#19 on line 244, past the
        if V9K == 0             ; picture)
        ld a,(st_flags)         ; (the vertical maps, F4: under the strip's R#23 an R#19 armed for the
        rrca                    ; play field could match a line of the strip: a line already passed
        jr nc,xpp3              ; there till the VBL arms the next with its R#23)
        ld a,HUD_R23+PLAY_H
        out (VDP_CTRL),a
        ld a,080h+19
        out (VDP_CTRL),a
xpp3:
        endif
        pop de
        ret

; A = the event (0 the VBL, 1 on the line interrupts, PCM_SPL the split): the starting slots restarted, each
; slot's samples due by the next event, then R#19 and ISR_RAM's head for the next line interrupt (the
; split's when none plays; after the split the VBL comes first, through the split's routine)
bt_vbl:                         ; (F13b) the play time, a VBL: the arcade's frames, a second each 58 ($155A, from irq6_vbl
        push bc                 ; at each of its 57.444853 Hz frames: $39 + 1), BCD seconds, minutes at 60
        ld hl,(hs_acc)          ; (msx/far15.asm). F13c: the frames due a VBL in 8.16 fixed point (hs_fr, hs_acc):
        ld a,(RG9SAV)           ; 57.444853 / 59.9227 at 60 Hz, 1 + 9,520 / 65,536 = 57.444853 / 50.1589 at 50 Hz
        and 2                   ; (bit 1: a PAL VDP). F13b's 245/256 and 294/256 were 0.17 % slow and 0.28 % quick
        ld de,62826
        ld b,0
        jr z,btv1
        ld de,9520
        inc b
btv1:
        add hl,de
        ld (hs_acc),hl
        ld a,(hs_fr)
        adc a,b
        pop bc
        cp 58
        jr nc,btv2
        ld (hs_fr),a
        ret
btv2:
        sub 58
        ld (hs_fr),a
        ld a,(hs_sec)
        add a,1
        daa
        cp 060h
        jr c,btv3
        ld a,(hs_min)
        add a,1
        daa
        ld (hs_min),a
        xor a
btv3:
        ld (hs_sec),a
        ret
pcm_sync:
        ld e,a
        inc a
        cp PCM_NEV
        jr c,ps0
        xor a
ps0:
        ld (pcm_ev),a
        if V9K                  ; (HW61, time) the usual one, the slot playing (PS_ON 1; pcm_new comes with 3: nothing to start
        ld a,(pcm_s+PS_ON)      ; then), 60 Hz: the refill at once, the schedule's entry after it
        dec a
        jr nz,psv
        ld a,(pcm_pal)
        or a
        jr nz,psv
        push de                 ; (E: the event)
        call ps_ref60
        pop de
        ld d,0
        ld hl,(pcm_tab)
        add hl,de
        add hl,de
        inc hl
        ld c,(hl)
        jr ps1c                 ; (PS_ON is 1 or 2, pcm_on stays)
psv:
        endif
        ld d,0
        ld hl,(pcm_tab)
        add hl,de
        add hl,de
        ld b,(hl)               ; B = the lines to the next event
        inc hl
        ld c,(hl)               ; C = the next line interrupt's R#19 (0: the split's)
        if V9K == 0
        ld a,(pcm_new)          ; (PACE1) the fast path: nothing to start and the slot playing (state 1:
        or a                    ; ps_slot's ps_refill), IX untouched; any other state the general one,
        jr nz,psg               ; which keeps IX itself
        ld a,(pcm_s+PS_ON)
        dec a
        jr nz,psg
        push de                 ; (E: the event)
        push bc
        call ps_refill
        pop bc
        pop de
        jr ps1
        endif
psg:
        push ix
        push de
        push bc
        ld a,(pcm_new)
        or a
        call nz,ps_starts
        pop bc
        push bc
        ld ix,pcm_s
        ld a,(ix+PS_ON)
        or a
        call nz,ps_slot
        pop bc
        pop de
        pop ix
ps1:
        ld a,(pcm_s+PS_ON)
        if SCCFX_ON
        cp 5                    ; (SND1: a synthesized effect takes no line interrupt)
        jr nz,ps1b
        xor a
ps1b:
        endif
        ld (pcm_on),a
        or a                    ; (test38-39 tested ps_slot's flags here: an effect ending at the split's
        jr z,arm_split          ; refill left R#19 on line 0 with the split's routine in ISR_RAM, and
                                ; every frame till the next effect showed the strip's registers)
ps1c:
        ld a,c
        or a
        jr z,arm_split          ; (the split's next)
        ld hl,r19_adj           ; (arm_r19 inline: HL is free here)
        add a,(hl)
        ld (LAST_R19),a
        out (VDP_CTRL),a
        ld a,080h+19
        out (VDP_CTRL),a
        ld a,e
        cp PCM_SPL
        ret z                   ; (after the split: the VBL first, through the split's routine)
head_pcm:                       ; ISR_RAM: jp PCM_ISR (not in the front: msx/far3.asm's routine takes
        ld a,(pcm_head)         ; the line interrupts there; PACE1: pcm_head first, set while they play)
        or a
        ret nz
        ld a,(pcm_fr)
        or a
        ret nz
        inc a
        ld (pcm_head),a
        ld a,0C3h
        ld (ISR_RAM),a
        ld hl,PCM_ISR
        if V9K
        jr set_isr
        else
        ld (ISR_RAM+1),hl
        ret
        endif
arm_split:                      ; the split's line interrupt next, its routine's first bytes back (the
        ld a,(pcm_fr)           ; front: its line FR_R19S, its own routine kept)
        or a
        ld a,FR_R19S
        jr nz,arm_r19
        if V9K == 0             ; (HW61: the V9990 edition runs on the R800 alone)
        ld a,(cpu_r8)
        or a
        ld a,SPLIT_R19Z
        jr z,asp1
        endif
        ld a,SPLIT_R19E
asp1:
        call arm_r19
        ld a,(pcm_head)
        or a
        ret z
        xor a
        ld (pcm_head),a
        if V9K
        ld hl,(isr_head+1)
set_isr:                        ; (TM2E) HL = ISR_RAM's next routine (its jump's target; the opcode stays C3h). While a
        push de                 ; refill runs with the interrupts on (rfi_on: ISR_RAM on V9_GATE) it goes to V9_NEST,
        push hl                 ; which rfi_off puts back with them off: arm_split's three LDIs with them on let an
        ld hl,(ISR_RAM+1)       ; interrupt between the second and the third jump to CF00h (TM2E's lab run with the
        ld de,V9_GATE           ; V9958 at 50 Hz: the game crashed at 63 s; a real turbo R's two clocks drift so), and
        or a                    ; a routine set by the refill took the V9958's interrupts inside it (V9958 accesses
        sbc hl,de               ; amid the refill's R#19 writes)
        pop hl
        pop de
        jr z,sti1
        ld (ISR_RAM+1),hl
        ret
sti1:   ld (V9_NEST),hl
        ret
        else
        ld hl,isr_head
        ld de,ISR_RAM
        ldi
        ldi
        ldi
        ret
        endif
arm_r19:                        ; R#19 = A + r19_adj (the vertical maps' play field: its R#23 - VIEW_Y,
        push hl                 ; F4; 0 in maps 1 and 5 and in the front); kept in LAST_R19 (cf4b: sw_arm)
        ld hl,r19_adj
        add a,(hl)
        pop hl
        ld (LAST_R19),a
        out (VDP_CTRL),a
        ld a,080h+19
        out (VDP_CTRL),a
        ret

ps_starts:                      ; the slots to start: their channels taken and silent, their waveforms
        xor a                   ; restarted from position 0 (bit 5 of the deformation register: a
        ld (pcm_new),a          ; frequency write restarts the channel's)
        ld a,020h
        ld (SCC_DEF),a
        ld (SCC_DEF2),a
        ld ix,pcm_s
        call pst
        xor a
        ld (SCC_DEF),a
        ld (SCC_DEF2),a
        ret
pst:
        ld a,(ix+PS_ON)
        cp 3
        ret nz
        ld (ix+PS_ON),4
        ld a,(ix+PS_OWN)
        ld hl,pcm_own
        or (hl)
        ld (hl),a
        call ps_quiet
        if SCCFX_ON
        call syn_try            ; (SND1) a synthesized row on the Z80 machines: played at the VBL
        ret z
        endif
        ld a,(ix+PS_BASE)
        ld (ix+PS_K),a
        ld (ix+PS_PH),0
        ld a,(pcm_pal)
        or a
        if V9K
        ld a,PCM_LD             ; (HW61) 60 Hz: the ring filled at its first refill
        else
        ld a,(ix+PS_M)          ; (60 Hz: PS_M samples more at its first refill)
        endif
        ld de,PER_60
        jr z,pst1
        if V9K
        ld a,(ix+PS_M)
        endif
        ld c,a                  ; (50 Hz: PS_M x 3 lines)
        add a,a
        add a,c
        ld de,PER_50
pst1:
        ld (ix+PS_REM),a
        ld c,e
        ld b,d
        ld e,(ix+PS_CH)
        if V9K
        ld a,i                  ; (HW61) position 0 and the refills' clock from here, the interrupts off between them: a band of the
        di                      ; V9990's there (17 lines) would leave the ring 8 samples short to the effect's end. As they were
        push af                 ; after it (P/V)
        call scc_per
        call pcm_now
        ld (pcm_t0),hl
        ld hl,0
        ld (pcm_fra),hl
        pop af
        ret po
        ei
        ret
pcm_now:                        ; HL = the turbo R's timer (a count 3.911 us): E7h on both sides of E6h, the count moves between
        in a,(0E7h)             ; the reads (the handbook); A lost
        ld h,a
        in a,(0E6h)
        ld l,a
        in a,(0E7h)
        cp h
        jr nz,pcm_now
        ret
        else
        jp scc_per              ; (position 0 from here)
        endif

ps_slot:                        ; IX = a slot (A its state), B = the lines to the next event
        cp 3
        ret z
        if SCCFX_ON
        cp 5
        ret z                   ; (SND1: synthesized, the VBL's)
        endif                   ; (asked after this event's restarts)
        cp 2
        jr z,ps_free
        cp 4
        jp nz,ps_refill
        ld (ix+PS_ON),1         ; (restarted: its first refill, then its volume)
        call ps_refill
        ld e,(ix+PS_CH)
        ld a,(ix+PS_VOL)
        jp scc_vol

ps_free:                        ; silent; its channels the music's again (their voices written anew)
        call ps_quiet
        ld (ix+PS_ON),0
        ld a,(ix+PS_OWN)
        ld c,a
        cpl
        ld hl,pcm_own
        and (hl)
        ld (hl),a
        if V9K                  ; (HW61) no tune plays on channel 2, the effects' only one here (tools/msxmusic.py), and ps_quiet has silenced
        ret                     ; it: its voice is not written again. The tick could be amid that write as the next effect took the channel:
        else                    ; period 0 and volume 0 over it, a shot without a sound
        ld a,(opl_on)           ; (S1ab) with an OPL, mus_v is its player's
        or a
        ret nz
        push ix
        ld ix,mus_v
        ld b,8
pf1:
        ld a,(ix+MV_KIND)
        or a
        jr nz,pf2
        ld a,(ix+MV_CH)
        call ch_bit
        and c
        jr z,pf2
        ld (ix+MV_CHG),7
        ld a,(ix+MV_BIT)        ; (M1) the voice's bit
        ld hl,mus_chg
        or (hl)
        ld (hl),a
pf2:
        ld de,MV_SIZE
        add ix,de
        djnz pf1
        pop ix
        ret
        endif

ps_quiet:                       ; its channels' volumes 0 (slot 0: channel 4 too, its waveform being 3's)
        ld e,(ix+PS_CH)
        xor a
        call scc_vol
        ld a,(ix+PS_OWN)
        and 010h
        ret z
        ld e,4
        xor a
        jp scc_vol

        if SCCFX_ON
; --- (SND1) the effects as SCC voices with PSG noise (tools/msxsccfx.py, blob SCX: a row of 4 bytes a
; command from byte 3, the SCC stream's offset and the PSG stream's, 0 none; the waveform table's offset
; in bytes 0-1). On the Z80 machines in play a row with streams plays at the VBL on SCC channel 2 (the
; effects' own) and PSG voice A (lent by the music while the effect's noise lasts): the slot's state 5,
; its PCM fields reused: PS_PTR the SCC stream, PS_LEFT the PSG stream, PS_REM and PS_K their ticks
; left, PS_PH the 50 Hz count (6 ticks in 5 VBLs), PS_BANK 1 while voice A is lent. The turbo R, the
; front and the rows without streams (the voices, the pairs) keep the PCM. A000h maps the blob
; (BANK_A000 only: the line interrupt's and the VBL's exits map sh_a's bank back).
syn_try:                        ; IX = pcm_s (state 4, channel 2 taken): Z when started as state 5
        ld a,(cpu_r8)
        ld hl,pcm_fr
        or (hl)
        jr nz,syn_no
        ld a,(ix+PS_CMD)
        cp 050h
        jr nc,syn_no
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,0A000h+3
        add hl,de
        ld a,SCX_BANK
        ld (BANK_A000),a
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        ld a,d
        or e
        or b
        or c
        jr z,syn_no
        ld hl,0                 ; (an offset 0: none)
        ld a,d
        or e
        jr z,syt0
        ld hl,0A000h
        add hl,de
syt0:
        ld (pcm_s+PS_PTR),hl
        ld hl,0
        ld a,b
        or c
        jr z,syt0b
        ld hl,0A000h
        add hl,bc
syt0b:
        ld (pcm_s+PS_LEFT),hl
        ld a,1
        ld (pcm_s+PS_REM),a
        ld (pcm_s+PS_K),a
        xor a
        ld (pcm_s+PS_PH),a
        ld (pcm_s+PS_BANK),a
        ld (ix+PS_ON),5
        call syn_rec            ; (its first records now)
        xor a
        ret
syn_no:
        or 1
        ret

syn_tick:                       ; (the VBL, state 5) a tick; at 50 Hz every fifth VBL two
        ld a,(pcm_pal)
        or a
        jr z,syn_rec
        ld hl,pcm_s+PS_PH
        inc (hl)
        ld a,(hl)
        cp 5
        jr c,syn_rec
        ld (hl),0
        call syn_rec
        ld a,(pcm_s+PS_ON)
        cp 5
        ret nz
syn_rec:                        ; both streams a tick on
        ld a,SCX_BANK
        ld (BANK_A000),a
        ld hl,(pcm_s+PS_PTR)
        ld a,h
        or l
        jr z,syr_p
        ld a,(pcm_s+PS_REM)
        dec a
        jr nz,syr_s9
        ld a,(hl)
        or a
        jr nz,syr_s1
        ld (SCC_VOL+2),a        ; (the end: silent)
        ld h,a
        ld l,a
        ld (pcm_s+PS_PTR),hl
        jr syr_p
syr_s1:
        ld (pcm_s+PS_REM),a
        inc hl
        ld c,(hl)               ; C = ctl
        inc hl
        bit 4,c
        jr z,syr_s2
        ld a,(hl)
        ld (SCC_FREQ+4),a
        inc hl
        ld a,(hl)
        ld (SCC_FREQ+5),a
        inc hl
syr_s2:
        bit 5,c
        jr z,syr_s3
        ld a,(hl)
        inc hl
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,(0A000h)
        add hl,de
        ld de,0A000h
        add hl,de
        ld de,SCC_WAVE+040h
        push bc
        ld bc,32
        ldir
        pop bc
        pop hl
syr_s3:
        ld (pcm_s+PS_PTR),hl
        ld a,c
        and 15
        ld (SCC_VOL+2),a
        jr syr_p
syr_s9:
        ld (pcm_s+PS_REM),a
syr_p:
        ld hl,(pcm_s+PS_LEFT)
        ld a,h
        or l
        jr z,syr_e
        ld a,(pcm_s+PS_K)
        dec a
        jr nz,syr_p9
        ld a,(hl)
        or a
        jr nz,syr_p1
        ld h,a
        ld l,a
        ld (pcm_s+PS_LEFT),hl
        call syn_psg_off
        jr syr_e
syr_p1:
        ld (pcm_s+PS_K),a
        inc hl
        ld c,(hl)               ; C = ctl
        inc hl
        bit 7,c
        jr z,syr_p2
        ld a,6
        out (PSG_A),a
        ld a,(hl)
        out (PSG_W),a
        inc hl
syr_p2:
        ld (pcm_s+PS_LEFT),hl
        ld a,(pcm_s+PS_BANK)
        or a
        jr nz,syr_p3
        inc a
        ld (pcm_s+PS_BANK),a
        ld a,7                  ; voice A: its tone off, the noise on (the ports' bits the tune's)
        out (PSG_A),a
        ld a,(psg_mix)
        or 001h
        and 0F7h
        out (PSG_W),a
syr_p3:
        ld a,8
        out (PSG_A),a
        ld a,c
        and 15
        out (PSG_W),a
        ld a,14                 ; (the PSG's address left on the joysticks' register)
        out (PSG_A),a
        jr syr_e
syr_p9:
        ld (pcm_s+PS_K),a
syr_e:
        ld hl,(pcm_s+PS_PTR)
        ld de,(pcm_s+PS_LEFT)
        ld a,h
        or l
        or d
        or e
        ret nz
        call syn_stop           ; (both ended: the slot free)
        push ix
        ld ix,pcm_s
        call ps_free
        pop ix
        ret

syn_stop:                       ; channel 2 silent, voice A back to the music (BC, DE, HL kept)
        push hl
        push de
        push bc
        xor a
        ld (SCC_VOL+2),a
        call syn_psg_off
        pop bc
        pop de
        pop hl
        ret

syn_psg_off:                    ; voice A back to the music if lent: silent, the tune's mixer, the
        ld a,(pcm_s+PS_BANK)    ; music's voices on it written anew
        or a
        ret z
        xor a
        ld (pcm_s+PS_BANK),a
        ld a,8
        out (PSG_A),a
        xor a
        out (PSG_W),a
        ld a,7
        out (PSG_A),a
        ld a,(psg_mix)
        out (PSG_W),a
        ld a,14
        out (PSG_A),a
        ld a,(opl_on)           ; (S1ab) with an OPL, mus_v is its player's
        or a
        ret nz
        push ix
        ld ix,mus_v
        ld b,8
spo1:
        ld a,(ix+MV_KIND)
        or a
        jr z,spo2
        ld a,(ix+MV_CH)
        or a
        jr nz,spo2
        ld (ix+MV_CHG),7
        ld a,(ix+MV_BIT)
        ld hl,mus_chg
        or (hl)
        ld (hl),a
spo2:
        ld de,MV_SIZE
        add ix,de
        djnz spo1
        pop ix
        ret
        endif

; The SCC's registers stored as Konami's games store them, each to a fixed address (ld (nn),a): the
; MSX Pico+ (the user's SX-2) misses one store in four through (hl) or (de) right after the
; instruction's own fetch, never one through (nn) (robocop2's docs/MSX_ARCHITECTURE.md, measured on
; that machine 2026-10-22); the waveforms go with ldir or ldi (each store right after a load).
scc_vol:                        ; A = a volume, E = the channel (0-4); BC, DE kept
        ld hl,scv_t
        jr scc_jp
scc_per:                        ; BC = a period, E = the channel (0-4); BC, DE kept
        ld hl,scp_t
scc_jp:
        push de
        ld d,0
        add hl,de
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        pop de
        jp (hl)
scv_t:  dw scv0, scv1, scv2, scv3, scv4
scp_t:  dw scp0, scp1, scp2, scp3, scp4
scv0:   ld (SCC_VOL),a
        ret
scv1:   ld (SCC_VOL+1),a
        ret
scv2:   ld (SCC_VOL+2),a
        ret
scv3:   ld (SCC_VOL+3),a
        ret
scv4:   ld (SCC_VOL+4),a
        ret
scp0:   ld a,c
        ld (SCC_FREQ),a
        ld a,b
        ld (SCC_FREQ+1),a
        ret
scp1:   ld a,c
        ld (SCC_FREQ+2),a
        ld a,b
        ld (SCC_FREQ+3),a
        ret
scp2:   ld a,c
        ld (SCC_FREQ+4),a
        ld a,b
        ld (SCC_FREQ+5),a
        ret
scp3:   ld a,c
        ld (SCC_FREQ+6),a
        ld a,b
        ld (SCC_FREQ+7),a
        ret
scp4:   ld a,c
        ld (SCC_FREQ+8),a
        ld a,b
        ld (SCC_FREQ+9),a
        ret

; B = the lines to the next event: the samples due by then (PS_M ahead of the read point) from the
; blob into the waveform, at most those left (the blob's zeros after each sound play on until the
; next refill silences it)
ps_refill:                      ; (PACE1: the one slot, pcm_s, by its addresses at 60 Hz; IX not needed)
        ld a,(pcm_pal)
        or a
        if V9K
        jp nz,pr_palw
ps_ref60:                       ; (HW61) 60 Hz: the samples played since the last refill, by the turbo R's timer; from its reading
        ld a,(pcm_s+PS_BANK)    ; to the first byte as short as can be: the ring's lead is a line's too
        ld (BANK_A000),a
pr_now:
        in a,(0E7h)             ; (pcm_now's)
        ld h,a
        in a,(0E6h)
        ld l,a
        in a,(0E7h)
        cp h
        jr nz,pr_now
        ld de,(pcm_t0)
        ld (pcm_t0),hl
        or a
        sbc hl,de               ; the counts since then (since position 0, at a start)
        ld bc,PCM_MUL
        db 0EDh,0C3h            ; muluw hl,bc (the R800's): DE the samples, HL the next one's part in 65,536ths
        ld bc,(pcm_fra)
        add hl,bc
        ld (pcm_fra),hl
        ld hl,pcm_s+PS_REM
        ld a,e
        adc a,(hl)              ; (at a start: the ring's PCM_LD first)
        ld (hl),0
        ld c,a                  ; C = the samples due
        or a
        ret z                   ; (none: the last refill was just now)
        sub PCM_LD+1
        jr nc,pr_over
pr_due:
        ld b,0
        ld hl,(pcm_s+PS_LEFT)   ; less those, at most those left
        or a
        sbc hl,bc
        jr z,pr_last
        jr c,pr_few
pr_left:
        ld (pcm_s+PS_LEFT),hl
        ld hl,(pcm_s+PS_PTR)    ; HL = the samples
        ld a,(pcm_s+PS_K)
        ld e,a
        ld d,098h               ; DE = the waveform's place (channel 2's, PS_BASE 40h)
        ld a,060h
        sub e                   ; the room to the waveform's end
        cp c
        jr nc,pr_o1
        push bc
        ld c,a
        ldir
        pop bc
        sub c
        neg
        ld c,a                  ; (the rest from its start)
        ld e,040h
pr_o1:
        ldir
        ld a,e
        cp 060h                 ; (at the waveform's end: its start)
        jr nz,pr_o2
        ld a,040h
pr_o2:
        ld (pcm_s+PS_K),a
        ex de,hl                ; DE = the samples' address
        jr pr_bank
pr_few:                         ; (fewer left: those, then none)
        add hl,bc
        ld c,l
        ld hl,0
pr_last:
        ld a,2
        ld (pcm_s+PS_ON),a      ; (all written: silent at the next refill)
        ld a,c
        or a
        jr nz,pr_left
        ret
pr_over:
        inc a                   ; more than the ring holds (the interrupts were off for long, or came between a start and this):
        ld hl,pcm_s+PS_K        ;   the ring anew from the sample being played on (the effect goes on where it was)
        add a,(hl)
        and 01Fh
        or 040h
        ld (hl),a
        ld c,PCM_LD
        jr pr_due
        else
        jr nz,pr_palw
        ld hl,pcm_s+PS_REM
        ld a,b                 ; 60 Hz: a sample every two lines (the lines even), and the write-ahead
        rrca                    ; at a start
        add a,(hl)
        ld (hl),0
        ld c,a                  ; C = the samples due
        inc hl                  ; (PS_BANK)
        ld a,(hl)
        ld (BANK_A000),a
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = their address
        inc hl                  ; (PS_LEFT) less those, at most those left
        ld a,(hl)
        sub c
        ld b,a
        inc hl
        ld a,(hl)
        sbc a,0
        jr nc,pr_n
        dec hl                  ; (fewer left: those, then none)
        ld c,(hl)
        inc hl
        xor a
        ld b,a
pr_n:
        ld (hl),a
        dec hl
        ld (hl),b
        or b
        jr nz,pr_go
        ld a,2
        ld (pcm_s+PS_ON),a      ; (all written: silent at the next refill)
        ld a,c
        or a
        ret z
pr_go:
        ld a,(pcm_s+PS_BASE)
        ld b,a                  ; B = the waveform's base
        ld a,(pcm_s+PS_K)
        ex de,hl                ; HL = the samples
        ld e,a
        ld d,098h               ; DE = the waveform's place
        ld a,b
        add a,32
        sub e                   ; the room to the waveform's end
        cp c
        jr nc,pr_1
        push bc
        ld c,a
        ld b,0
        ldir
        pop bc
        sub c
        neg
        ld e,b                  ; (the rest from its start)
        ld c,a
pr_1:
        ld a,b
        ld b,0
        ldir
        add a,32                ; (at the waveform's end: its start)
        cp e
        jr nz,pr_2
        sub 32
        ld e,a
pr_2:
        ld a,e
        ld (pcm_s+PS_K),a
        ex de,hl                ; DE = the samples' address
        endif
pr_bank:                        ; DE = the samples' address: past the bank's new bytes (B7C0h on), the
        ld a,d                  ; next bank
        cp 0B7h
        jr c,pr_st
        jr nz,pr_nx
        ld a,e
        cp 0C0h
        jr c,pr_st
pr_nx:
        ld hl,-BANK_NEW
        add hl,de
        ex de,hl
        ld hl,pcm_s+PS_BANK
        inc (hl)
pr_st:
        ld (pcm_s+PS_PTR),de
        ret
pr_palw:                        ; (50 Hz) pr_pal on the slot by IX
        push ix
        ld ix,pcm_s
        call pr_pal
        pop ix
        ret

pr_pal:                         ; 50 Hz: a sample every 3 lines, two of every three from the blob
        ld a,(ix+PS_REM)
        add a,b
        ld e,a
        ld d,0
        ld hl,div3
        add hl,de
        ld c,(hl)               ; C = the samples due (the lines / 3)
        ld a,c
        add a,a
        add a,c
        neg
        add a,e
        ld (ix+PS_REM),a        ; (the lines left over)
        ld a,(ix+PS_LEFT+1)     ; at most two thirds of those left (the reads within the blob's zeros)
        or a
        jr nz,pr_p5
        ld e,(ix+PS_LEFT)
        if V9K
        ld a,e                  ; (HW61: 64 left and more never bind, 32 are due at most; div3 is 82 long)
        cp 64
        jr nc,pr_p5
        endif
        ld hl,div3
        add hl,de
        ld a,(hl)
        add a,a
        cp c
        jr nc,pr_p5
        ld c,a
pr_p5:
        ld a,c
        or a
        jp z,pr_pend
        ld a,(ix+PS_BANK)
        ld (BANK_A000),a
        ld l,(ix+PS_PTR)
        ld h,(ix+PS_PTR+1)
        push hl
        ld e,(ix+PS_K)
        ld d,098h
        ld a,(ix+PS_BASE)
        add a,32
        sub e                   ; the room to the waveform's end
        ld b,0
        cp c
        jr nc,pp_1
        push bc
        ld c,a
        call dcopy
        pop bc
        ld a,(ix+PS_BASE)
        add a,32
        sub (ix+PS_K)           ; (the room again)
        neg
        add a,c
        ld c,a                  ; (the rest from the waveform's start)
        ld e,(ix+PS_BASE)
        ld b,0
pp_1:
        call dcopy
        ld a,(ix+PS_BASE)
        add a,32
        cp e
        jr nz,pp_2
        ld e,(ix+PS_BASE)
pp_2:
        ld (ix+PS_K),e
        pop de                  ; the left less those read
        push hl
        or a
        sbc hl,de
        ex de,hl
        ld l,(ix+PS_LEFT)
        ld h,(ix+PS_LEFT+1)
        or a
        sbc hl,de
        jr c,pr_pz
        jr nz,pr_pl
pr_pz:
        ld hl,0
        ld (ix+PS_ON),2
pr_pl:
        ld (ix+PS_LEFT),l
        ld (ix+PS_LEFT+1),h
        pop de
        jp pr_bank
pr_pend:
        ld (ix+PS_ON),2
        ret

dcopy:                          ; (50 Hz) BC = C samples (1-32): two of every three from HL into DE;
        ld a,(ix+PS_PH)         ; PS_PH 1 when the next is a pair's second
        or a
        jr z,dc_p0
        ldi                     ; (a pair's second, its third left out)
        inc hl
        xor a
        ld (ix+PS_PH),a
        or c
        ret z
dc_p0:
        ld a,c
        srl a                   ; the pairs
        jr z,dc_1
dc_p:
        ldi
        ldi
        inc hl
        dec a
        jr nz,dc_p
dc_1:
        ld a,c                  ; (the LDIs counted C down: 1 if one is left)
        or a
        ret z
        ldi                     ; (a pair's first)
        ld (ix+PS_PH),1
        ret

div3:                           ; (50 Hz) n / 3, n 0-255 (HW61, V9K: n 0-81: a start's 15 lines and the longest 63, 2 left over)
        db 0,0,0,1,1,1,2,2,2,3,3,3,4,4,4,5,5,5,6,6,6,7,7,7,8,8,8,9,9,9,10,10
        db 10,11,11,11,12,12,12,13,13,13,14,14,14,15,15,15,16,16,16,17,17,17,18,18,18,19,19,19,20,20,20,21
        if V9K
        db 21,21,22,22,22,23,23,23,24,24,24,25,25,25,26,26,26,27
        else
        db 21,21,22,22,22,23,23,23,24,24,24,25,25,25,26,26,26,27,27,27,28,28,28,29,29,29,30,30,30,31,31,31
        db 32,32,32,33,33,33,34,34,34,35,35,35,36,36,36,37,37,37,38,38,38,39,39,39,40,40,40,41,41,41,42,42
        db 42,43,43,43,44,44,44,45,45,45,46,46,46,47,47,47,48,48,48,49,49,49,50,50,50,51,51,51,52,52,52,53
        db 53,53,54,54,54,55,55,55,56,56,56,57,57,57,58,58,58,59,59,59,60,60,60,61,61,61,62,62,62,63,63,63
        db 64,64,64,65,65,65,66,66,66,67,67,67,68,68,68,69,69,69,70,70,70,71,71,71,72,72,72,73,73,73,74,74
        db 74,75,75,75,76,76,76,77,77,77,78,78,78,79,79,79,80,80,80,81,81,81,82,82,82,83,83,83,84,84,84,85
        endif

; A = a command (at the VBL): sfx_tab's entry; a stop silences the slot if on its channels; a sound
; takes the slot when it plays on one of its YM2203 voices (the arcade's: a new effect there replaces
; the old), when free, or when its priority is not above the new one's (the stage clear's voice and
; jingle 3, voices 2, effects and his shots 1, the enemies' bullets 0).
; His punch's $3F and the cry of the thug it kills come in one batch ($3F first: msx/enemies.asm
; en_hits, then en_damage or en_death), as the arcade sends them in one frame for the OKI to play at
; once: a cry, $48 or $49, while the slot holds $3F (or a pair) asked in this batch and not started
; (state 3: every earlier one has started by this batch's requests) plays the pair, the arcade's mix of
; both, in their place (its row the cry's + 8: tools/msxsfx.py PAIRS).
pcm_req:
        cp 050h                 ; (50h-5Fh a projectile's type, 60h-63h his weapon: their commands)
        jr c,pq_cmd
        sub 050h
        cp 014h
        ret nc
        ld e,a
        ld d,0
        ld hl,pq_pseudo
        add hl,de
        ld a,(hl)
        or a
        ret z
pq_cmd:
        ld c,a
        ld a,(opl_on)           ; (S1c, S1f) an OPL: msx/opl4/oki.asm ok_cmd (the clear's jingle $3B the OPL's tune;
        or a                    ;   with wave RAM the OKI's phrases on its wavetable; the other commands back at
        jp nz,ok_cmd            ;   pq_c1)
pq_c1:
        ld a,c
        sub 048h
        cp 2
        jr nc,pq_row            ; (not a cry $48, $49)
        ld a,(pcm_s+PS_ON)
        cp 3
        jr nz,pq_row
        ld a,(pcm_s+PS_CMD)
        cp 03Fh
        jr z,pq_pair
        and 0FEh                ; (a pair's rows 50h, 51h: the last cry's)
        cp 050h
        jr nz,pq_row
pq_pair:
        ld a,c
        add a,8
        ld c,a
pq_row:
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,sfx_tab
        add hl,de
        push hl
        ld de,5
        add hl,de
        ld b,(hl)               ; B = its channels
        inc hl
        ld d,(hl)               ; D = its priority
        pop hl
        bit 7,b
        jp nz,pq_stop
        push hl
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        or (hl)
        pop hl
        ret z                   ; (no sound)
        ld ix,pcm_s             ; (the one slot: playing on one of its YM2203 voices, the arcade's
        call pq_share           ; replaces it; else free, or not of higher priority: the newer of
        jr z,pq_take            ; equals)
        ld a,(ix+PS_ON)
        or a
        jr z,pq_take
        ld a,d
        cp (ix+PS_PRI)
        ret c
pq_take:                        ; HL = the entry, C = the command, B = its channels, D = its priority
        if SCCFX_ON
        ld a,(ix+PS_ON)         ; (SND1) a synthesized effect gives way: silent, its noise's voice back
        cp 5
        call z,syn_stop
        endif
        ld (ix+PS_CMD),c
        ld (ix+PS_USE),b
        ld (ix+PS_PRI),d
        ld a,(pcm_age)
        inc a
        ld (pcm_age),a
        ld (ix+PS_AGE),a
        ld a,(hl)
        add a,SFX_BANK
        ld (ix+PS_BANK),a
        inc hl
        ld a,(hl)
        ld (ix+PS_PTR),a
        inc hl
        ld a,(hl)
        ld (ix+PS_PTR+1),a
        inc hl
        ld a,(hl)
        ld (ix+PS_LEFT),a
        inc hl
        ld a,(hl)
        ld (ix+PS_LEFT+1),a
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        if OPL_UP
        ld c,a                  ; (FX1) with an OPL4 (opl_on's bits 1-0 2; bits 6-2 its wave RAM) the SCC's volume up
        ld a,(opl_on)           ;   by the music's rise (fx_up)
        and 3
        cp 2
        ld a,c
        jr nz,pq_v
        ld b,0
        push hl
        ld hl,fx_up
        add hl,bc
        ld a,(hl)
        pop hl
pq_v:
        endif
        ld (ix+PS_VOL),a
        ld (ix+PS_ON),3
        ld a,1
        ld (pcm_new),a
        ret
        if OPL_UP
fx_up:  db 0,7,13,15,15,15,15,15,15,15,15,15,15,15,15,15 ; (FX1) an SCC volume x 10^(16.5/20), 15 at most (with an OPL4)
        if OPL_UP - 22
        error "msx/sound.asm: fx_up is OPL_UP 22's (16.5 dB): make it anew"
        endif
        endif
pq_share:                       ; Z: the slot plays on one of B's YM2203 voices
        ld a,(ix+PS_ON)
        or a
        jr z,pqs_no
        ld a,(ix+PS_USE)
        and b
        and 03Fh
        jr z,pqs_no
        xor a
        ret
pqs_no:
        or 1
        ret
pq_pseudo:                      ; proj_spawn's $70C8 by type; player_attack's $185E7 by weapon (his
        db 00Ah,00Fh,010h,00Ah,014h,028h,011h,014h,00Ah,014h,0,0,030h,0,0,0
        db 007h,018h,009h,004h  ; shots louder, tools/msxsfx.py GUN: weapon 3's $0A in row $04)
pq_stop:                        ; B = 80h + the channels: the slot silent if on them
        ld a,b
        and 07Fh
        ld b,a
        ld ix,pcm_s
pqk:
        ld a,(ix+PS_ON)
        or a
        ret z
        ld a,(ix+PS_USE)
        and b
        ret z
        push bc
        if SCCFX_ON
        ld a,(ix+PS_ON)
        cp 5
        call z,syn_stop
        endif
        call ps_free
        pop bc
        ret

; The effects' line interrupt routine, copied to PCM_ISR by x_snd_init (relative jumps only): ISR_RAM
; jumps there while the next line interrupt is theirs (pcm_sync); without FH (a VBL, not expected
; there) it reads S#0 as the split's routine does.
pcm_isr_rom:
        push af
        if V9K                  ; (K3i) the V9990's interrupt (P#6 VI or HI) first, as msx/isrfar.asm isr8_rom: without it a
        in a,(066h)             ; V9990 flag that came while ISR_RAM held this routine was never cleared, and its /INT
        and 3                   ; brought the R800 straight back here (two V9958 reads and RETI, a loop): about 17 ms of
        jp nz,V9_DISP           ; each picture's 49 on map 1 with the crowds on (K3i's PC samples), and the HUD's swaps late
        endif
        push bc
        push de
        push hl
        ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1
        in a,(VDP_CTRL)         ; S#1 (the read acknowledges FH)
pis_s1:
        rrca
        jr nc,pis_s0
        if V9K == 0
        call sw_pcm             ; (cf4b: the switch due on this line first, msx/isr.asm)
        endif
        ld a,SND_BANK
        ld (BANK_8000),a
        call x_pcm_lf           ; (PACE1: the refill, then the main program's banks back: msx/isr.asm pcm_back)
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 0 (the VBL never comes here with FH: from line 150's refill
        jr pis_x                ; to the VBL's, ISR_RAM holds the split's routine)
pis_s0:
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 0
        in a,(VDP_CTRL)         ; S#0 (acknowledges VBLANK)
        rlca
        call c,isr_vbl
pis_x:
        pop hl
        pop de
        pop bc
        pop af
pis_ei:
        ei
        reti
PCM_ISR_LEN: equ $-pcm_isr_rom
        if V9K == 0             ; (K3i: the V9990 edition runs on the R800 only, never through the Z80 turbo's stubs)
        if (pis_s1-pcm_isr_rom-14) | (pis_ei-pcm_isr_rom-TB_PCEI)
        error "msx/sound.asm: the Z80 turbo's stub (msx/cold_far.asm x_tb_isr) no longer fits pcm_isr_rom"
        endif
        endif
        if PCM_ISR_LEN > PCM_ISR_MAX
        error "msx/sound.asm: pcm_isr_rom past PCM_ISR_MAX (msx/equ.inc): the stack lies above it"
        endif
        if V9K                  ; (SR1) msx/ram.inc SND_RUN (msx/isr.asm snd_isr's guard) in the room past the routine
        if PCM_ISR+PCM_ISR_LEN > SND_RUN
        error "msx/sound.asm: pcm_isr_rom over SND_RUN (msx/ram.inc)"
        endif
        endif

; A = an event of the working slot's enemy (msx/enemies.asm, through snd_far with this bank at 8000h):
; the arcade's sound for it, queued (sfx). 0 its death (obj_damage): type 4 $47, the $4C90 = 1 types
; $48 (the thugs but $01 and $02, who cry at their death's first step); 1 its death's first step
; (obj_step6): type $01 on the street $48, type $02 $49; 2 a type $01 off the street (it falls) $49;
; 3 his punch lands (obj_step4): $3F on the thugs, else $0B; 4 his shot hits (obj_step3): the
; armoured ($4C90 = 2) $1D; 5 it comes (obj_spawn's FUN_5F7A): every tenth of the thugs $45
x_en_snd:
        ld c,a
        ld a,(en_type)
        ld b,a
        ld a,c
        or a
        jr nz,es1
        ld a,b
        cp 004h
        ld a,047h
        jp z,sfx
        ld a,b
        cp 003h
        ret c
        call es_thug
        ret nz
        ld a,048h
        jp sfx
es1:
        dec a
        jr nz,es2
        ld a,b
        cp 001h
        ld a,048h
        jp z,sfx
        ld a,b
        cp 002h
        ret nz
es_49:
        ld a,049h
        jp sfx
es2:
        dec a
        jr z,es_49
        dec a
        jr nz,es3
        ld a,b
        call es_thug
        ld a,03Fh
        jp z,sfx
        ld a,00Bh
        jp sfx
es3:
        dec a
        jr nz,es4
        ld a,b
        ld hl,arm_types
        ld bc,13
        cpir
        ret nz
        ld a,01Dh
        jp sfx
es4:
        ld a,b
        call es_thug
        ret nz
        ld hl,snd_spn
        inc (hl)
        ld a,(hl)
        cp 10
        ret c
        ld (hl),0
        ld a,045h
        jp sfx
es_thug:                        ; A = a type: Z for the thugs ($55D6 = 1)
        ld hl,thug_types
        ld bc,10
        cpir
        ret
thug_types: db 001h,002h,003h,008h,009h,00Fh,01Dh,027h,028h,02Bh
arm_types:  db 005h,00Ch,010h,011h,012h,013h,014h,016h,021h,022h,023h,024h,02Ch

; the refills' schedule (per event: the lines to the next one, the next line interrupt's R#19 = its
; line + R#23's 34, 0 the split's); the split's refill comes near line 200 (its writes end at 202)
        if V9K                  ; (HW61) at 60 Hz the refills go by the timer (ps_refill), the first bytes tell the lines only:
pcm_sch:                        ; the VBL at 212, lines 0, 43, 86, 128, the split's (SPLIT_R19E: line 170)
        db 50,34
        db 43,77
        db 43,120
        db 42,162
        db 42,0
        db 42,34
pcm_schp:                       ; 50 Hz (313 lines), by the lines: the VBL, lines 250, 0, 57, 114, the split's
        db 38,28
        db 63,34
        db 57,91
        db 57,148
        db 56,0
        db 42,28
pcm_schf:                       ; the front's (R#23 0; R#19 0 would read as the split's: line 2): the VBL, lines 2, 43, 86, 128,
        db 52,2                 ; FR_R19S
        db 41,43
        db 43,86
        db 42,128
        db 42,0
        db 42,2
pcm_schfp:                      ; its 50 Hz: the VBL, lines 250, 2, 57, 114, FR_R19S
        db 38,250
        db 65,2
        db 55,57
        db 57,114
        db 56,0
        db 42,250
        if ($-pcm_schfp-2*PCM_NEV) | (pcm_schfp-pcm_schf-2*PCM_NEV) | (pcm_schf-pcm_schp-2*PCM_NEV) | (pcm_schp-pcm_sch-2*PCM_NEV)
        error "msx/sound.asm: a refills' schedule is not PCM_NEV events long"
        endif
        else
pcm_sch:                        ; 60 Hz (262 lines, every entry even): the VBL at 212, lines 0, 50,
        db 50,34                ; 100, 150, the split (its refill near line 202)
        db 50,84
        db 50,134
        db 50,184
        db 52,0
        db 10,34
pcm_schp:                       ; 50 Hz (313 lines): the VBL, lines 250 (past the VBL's work with the
        db 38,28                ; interrupts off), 0, 66, 132, the split
        db 63,34
        db 66,100
        db 66,166
        db 70,0
        db 10,28

pcm_schf:                       ; the front's (R#23 0; R#19 0 would read as the split's: line 2): 60 Hz,
        db 52,2                 ; the VBL at 212, lines 2, 50, 100, 150, FR_R19S
        db 48,50
        db 50,100
        db 50,150
        db 48,0
        db 14,2
pcm_schfp:                      ; 50 Hz (313 lines): the VBL, lines 250, 2, 66, 132, FR_R19S
        db 38,250
        db 65,2
        db 64,66
        db 66,132
        db 66,0
        db 14,250
        endif

        include "opl4/player.asm" ; (S1ab) the OPL4's FM: opl_init, opl_tick, opl_res
        include "music_tab.inc"  ; (mus_tab: here, after the code; before the org it came first)
        if V9K
        if MUS_TUNES < 11
        error "music_tab.inc has no tune 11 (msx/arrest9k.asm AR_TUNS): run make music"
        endif
        include "sfx_tabv.inc"   ; (bn2: the same rows, with the shooting bonus round's beep, burst, count and gun,
        else                     ; tools/v9k/bn2/mkbnsfx.py)
        include "sfx_tab.inc"    ; (sfx_tab, tools/msxsfx.py)
        endif
SFX_TAB_END:
        if SFX_TAB_END-sfx_tab < 052h*8
        error "sfx_tab.inc has no rows 50h-51h (his punch's pairs, pq_cmd): run make sfx"
        endif

        if V9K
x_snd_run:                      ; (SR1, V9K) j_snd_tick, from msx/isr.asm snd_isr (interrupts on): the tick, then
        call sr_due             ; (HW61: an effect's ring first: the tick may come at the end of the V9990's blank work, 60 lines
        call x_snd_tick         ; after the VBL's refill) each tick a call counted while it ran (SND_RUN, snd_isr's re-entry guard), one
        di                      ; after another with the interrupts off between them; back with the interrupts
        ld hl,SND_RUN           ; off and SND_RUN 0 (snd_isr then maps the main program's banks back). Here, after
        dec (hl)                ; the tables, so that no other code of the bank moves. HL lost
        jr z,sr_end
        ei
        jr x_snd_run
sr_end:                         ; (HW61) an effect's ring filled once more: from the VBL's refill to line 0's there are 50 lines, and
        ld a,(pcm_s+PS_ON)      ; not every V9958 is known to raise a line interrupt between them. Not at 50 Hz (its refills go by
        dec a                   ; the lines), nor amid a refill that this tick's caller cut (V9_GATE at ISR_RAM). DE kept, as
        ret nz                  ; x_snd_tick does
        ld a,(pcm_pal)
        or a
        ret nz
        push de
        ld hl,(ISR_RAM+1)
        ld de,V9_GATE
        sbc hl,de               ; (carry 0)
        jr z,sr_x
        call rfi_on
        call ps_ref60
        call rfi_off
sr_x:   pop de
        ret
sr_due:                         ; (HW61) after each channel of the OPL4 player's tick that had something to write (msx/opl4/player.asm och_tell):
        ld a,(pcm_s+PS_ON)      ; a tune's many notes take up to 90 lines, past line 0. The same if the last refill is 1 to 2 ms old,
        dec a                   ; the music's bank back at A000h after it. A, HL, BC lost
        ret nz
        in a,(0E7h)
        ld hl,pcm_t0+1
        sub (hl)
        cp 2
        ret c
sr_now: di                      ; (at once; the interrupts on. ISR_RAM's routine is not another's meanwhile)
        call sr_end
        ld a,(sh_a)
        ld (BANK_A000),a
        ei
        ret
        endif

SND_END:
        if SND_END > 09800h
        error "msx/sound.asm: over 97FFh (the SCC's registers from 9800h)"
        endif
        if $ > OP_PGT
        error "msx/sound.asm: the sound bank reaches the OPL pages' table (97C8h)"
        endif
