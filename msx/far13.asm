; msx/far13.asm: the thirteenth far bank (FAR13_BANK: tools/mkrom.py's thirteenth --far), mapped at A000h while its
; code runs: the ending, round 10 (step F13a; docs/dossiers/F9F13_bonus2_ending.md sections 4.1, 4.2 and 5).
; msx/far2.asm fg_next asks the front's mode 3 for round 10 (round_table's map 8), as for round 3's bonus round;
; restart (msx/game.asm) maps FAR9, and msx/far9.asm x_bonus passes round 10 on to here. The ending leaves
; through fg_next (round 11: the attract) after score code $37.
;
; The arcade's states ($1C4C0, a step an arcade frame; the dossier's section 5, V):
;   1    78 steps: every palette group fades to black (here the screen is black already); the last step sends
;                  tune $33 ($1C5D8);
;   2    82 steps: the maps copied, the fade in, +4 a step ($1BF9E);
;   3     6 steps: a hold ($1C71A);
;   4  2705 steps: the credits up a line every 2 steps ($1C996), the skyline a pixel every 2 ($1C96A, $FF8930);
;   5   127 steps: THE END & ALL OVER held ($1C784), the skyline still sliding;
;   6    58 steps: sound $01 (silence, $1C79E), the fade to black, -4 a step;
; then score code $37 (+270,000) and the round's end. The arcade goes on to its BEST PLAYERS entry (tune $3D):
; F13b's, nd_after; until it is built, the attract.
; The steps come at the arcade's 57.44 Hz from the VBLs' accumulator (msx/far9.asm's rule: 245/256 a VBL at
; 60 Hz, 1 + 38/256 at 50 Hz). The column's line s and the skyline's x as MAME shows them (V, tools/msxending.py's
; check: every snapshot of state 4 exact): s = -192 + k / 2 and x = (k - 1) / 2 at state 4's step k.
;
; The picture (tools/msxending.py, blob END and ending_tab.inc): SCREEN 5, pages 0 and 1 shown in turn, each built
; whole, the sprites off. Page 2 holds the skyline strip (512 x 128: x 0-255 at lines 512-639, 256-511 at 640-767),
; page 3 the car and RoboCop (144 x 128 at lines 768-895, the windows 0), the glyph atlas (lines 896-927, 16
; glyphs a line, in their colours) and the credits' ring (x 152-247 over page 3's 256 lines: the column's line n
; at ring line n mod 256, each row typed there before it reaches the window). A picture is built each time the
; skyline's x reaches a new multiple of 4 pixels (the Z80: the dossier's fallback, about every 8 VBLs; a picture
; takes about 78 ms on the V9938) or of 2 (the R800: the arcade's speed, about every 4 VBLs): the skyline's
; rectangles from the strip (HMMM, a second copy where the strip wraps or crosses its halves; tools/msxending.py's
; least-time cover of the windows), the car's pixels they cover (LMMM TIMP, precomputed commands),
; the credits' window (HMMM from the ring, a second copy at its wrap): the arcade's lines outside 64-191 hidden
; by its per-line scroll become the copy's clean window. The palette is written by the interrupt routine at the
; VBL, never in mid-picture.
        include "main_labels.inc"
        org FAR_AT
j_nd_entry:  jp x_ending

; --- RAM (the map's RAM: no map in this mode; C400h on, under PAL_RAM)
ND:        equ MAPRAM+0400h
nd_cmd:    equ ND               ; 15: R#32-R#46 of the next VDP command
nd_st:     equ ND+15            ; the state, 1-6 (7: over)
nd_n:      equ ND+16            ; word: the state's steps left
nd_k:      equ ND+18            ; word: states 4-5's step count
nd_v:      equ ND+20            ; the fade's level, 0-255 (+4 a step)
nd_s:      equ ND+21            ; word: the column's line at the window's top (signed)
nd_sx:     equ ND+23            ; word: the skyline's x, 0-511
nd_row:    equ ND+25            ; the next row to type
nd_rp:     equ ND+26            ; word: its record in nd_rowt
nd_pg:     equ ND+28            ; the page shown (0, 1)
nd_hp:     equ ND+29            ; the page being built
nd_ls:     equ ND+30            ; 2 words: the s each page holds
nd_lx:     equ ND+34            ; 2 words: the skyline's x each page holds
nd_acc:    equ ND+38            ; the steps' accumulator
nd_lv:     equ ND+39            ; the VBL count last seen
nd_rate:   equ ND+40            ; the accumulator's step a VBL
nd_hb:     equ ND+41            ; the built page's first VRAM line's high byte (0, 1)
nd_t:      equ ND+42            ; 8: a slab's x, line, width, lines; the source x (word); a copy's width
ND_PALQ:   equ ND+50            ; 1: the interrupt routine writes ND_PALB at the next VBL
ND_PALB:   equ ND+51            ; 32: the palette to show
nd_po:     equ ND+83            ; word: nd_col's line of the column as the page held it
nd_pn:     equ ND+85            ; word: its line now
nd_rs:     equ ND+87            ; the open run's first line (FFh: none)
nd_L:      equ ND+88            ; the window's line
nd_mask:   equ ND+89            ; the skyline's x in a picture: x AND nd_mask (x_ending: ND_MASK8 or ND_MASKR)
nd_zp:     equ ND+90            ; (R6b) 1: the first pictures not built yet (job 2 unpacking in state 1: nd_vblz)
nd_v0:     equ ND+91            ; (R6b) the VBL count at x_ending's start
ND_LEN:    equ 92
ND_LOAD:   equ 49               ; (R6b) the plain build's VBLs from x_ending to the display on (R6b's logs: the Expert,
ND_LOAD8:  equ 53               ;   the HB-F1XDJ and the C-BIOS MSX2+ 49, the FS-A1GT's R800 53; 50 Hz: 5/6 of 49)
ND_LOAD50: equ 41
ND_MASK8:  equ 0FCh             ; the Z80: a picture each 4 pixels, about every 8 VBLs (the dossier's fallback: a
                                ; picture takes 78 ms on the V9938, more than 4 VBLs; F13a's measure)
ND_MASKR:  equ 0FEh             ; the R800: a picture each 2 pixels (the arcade's speed), about every 4 VBLs

PIC_Y:     equ 42               ; the picture's and the column's first line (MAME's line 56, 240 lines -> 212)
TXT_X:     equ 152              ; the credits' text: x 152-247, 96 pixels (V)
CAR_L:     equ 768              ; page 3: the car's first line
ATL_L:     equ 896              ;   the atlas's
STRIP_L:   equ 512              ; page 2: the strip's first half
S_START:   equ -192             ; the column's line at the window's top when state 4 starts (V)

x_ending:                       ; (restart's mode 3 via msx/far9.asm: interrupts off, IM 1, the RAM cleared but st_carry)
        di
        call nd_idle0           ; (no command running before R#18 and R#23: the Hotbit's rule)
        ld a,SND_BANK
        call map8
        call snd_init
        call pcm_front
        if M7_ON                ; (F12c19) the tune map 7's end left playing ($39: msx/far2.asm fx_restart_m kept it in
        ld hl,SND_KEEP          ; SND_KEEP) goes on from where it was; ns1 sends $33 after the black, as the arcade does
        ld de,SNDR+2
        ld bc,SNDR_END-SNDR-2
        ldir
        ld a,(opl_on)           ; (S1ab) an OPL's tune: its carriers and keys written again (msx/opl4/player.asm)
        or a
        jr z,xo1
        call opl_res
        jr xo2
xo1:
        ld hl,mus_v+11          ; each voice's MV_CHG (msx/sound.asm): its volume, period and waveform written again,
        ld de,16                ; snd_init having silenced the chips (MV_SIZE 16)
        ld b,8
xe0:
        ld (hl),7
        add hl,de
        djnz xe0
        ld a,0FFh               ; (M1: every voice's bit)
        ld (mus_chg),a
        ld a,7                  ; the PSG's mixer as the tune set it (port A0h the address, A1h the data)
        out (0A0h),a
        ld a,(psg_mix)
        out (0A1h),a
xo2:
        endif
        ld a,SPR_BANK
        call map8
        ld hl,nd_regs
xe1:
        ld a,(hl)
        cp 0FFh
        jr z,xe2
        out (VDP_CTRL),a
        inc hl
        ld a,(hl)
        out (VDP_CTRL),a
        inc hl
        jr xe1
xe2:
        ld a,(RG9SAV)
        or 080h                 ; 212 lines, the machine's own 50/60 Hz
        out (VDP_CTRL),a
        ld a,080h+9
        out (VDP_CTRL),a
        ld hl,ND                ; the ending's RAM
        ld de,ND+1
        ld bc,ND_LEN-1
        ld (hl),0
        ldir
        call nd_palset          ; (all black: ND_PALB zeroed, written now)
        ld a,(vbl_count)        ; (R6b: the load's VBLs from here)
        ld (nd_v0),a
        ld a,1Fh                ; page 0 shown
        ld (FR_R2),a
        call nisr_on
        ld hl,st_carry          ; (the score, lives and round carried: fg_next carries them on)
        ld de,score
        ld bc,4
        ldir
        ld a,(st_carry+4)
        ld (lives),a
        ld a,(st_carry+5)
        ld (st_round),a
        ld a,0FFh               ; (no map: a cheat build's keys stay off, msx/far3.asm x_cheat_keys)
        ld (st_map),a
        ld a,(RG9SAV)           ; (the steps' rate: the arcade's 57.44 Hz from 60 or 50 VBLs a second)
        and 2
        ld a,245
        jr z,xe3
        ld a,38                 ; (294 - 256: a step a VBL more, nd_loop)
xe3:
        ld (nd_rate),a
        ld a,(cpu_r8)           ; (the picture's step: msx/turbor.asm's R800 flag)
        or a
        ld a,ND_MASK8
        jr z,xe3b
        ld a,ND_MASKR
xe3b:
        ld (nd_mask),a
        ld de,0                 ; the four pages black
xe4:
        push de
        ld b,0
        xor a
        call nd_clr
        pop de
        inc d
        ld a,d
        cp 4
        jr nz,xe4
        call nd_idle
        ld c,2                  ; (R6b) blob END packed (one stream, VRAM 10000h-1CFFFh: page 2, the strip; page 3,
        ld hl,zj_new            ; the car and the atlas, lines 768-927, each 72 bytes and the 0 of its other 56, the
        call nd_zj              ; page black already; tools/zxpics.py) as msx/far15.asm's job 2: unpacked till the
        ld a,(nd_v0)            ; plain build's display on (ND_LOAD), then in state 1's black (nd_vblz), the first
        ld e,a                  ; pictures built (nd_pics0) once it ends
        ld a,(cpu_r8)
        or a
        ld a,ND_LOAD8
        jr nz,xe5
        ld a,(RG9SAV)
        and 2
        ld a,ND_LOAD50
        jr nz,xe5
        ld a,ND_LOAD
xe5:
        add a,e
        ld c,a
        push bc
        ld hl,zj_run
        call nd_zj
        pop bc
xe6:
        ld a,(vbl_count)
        sub c
        jp m,xe6
        ld a,1
        ld (nd_zp),a
        ld a,1                  ; state 1, 78 steps
        ld hl,78
        call nd_new
        ld a,(vbl_count)
        ld (nd_lv),a
        ld bc,06201h            ; the display on (black), the VBL interrupt
        call wrreg

nd_loop:
        call nd_vblz
        ld a,(vbl_count)        ; the steps due: the VBLs since the last pass, each worth nd_rate/256
        ld hl,nd_lv
        ld b,(hl)
        ld (hl),a
        sub b
        ld b,a
        ld c,0                  ; C = the steps
nl1:
        ld a,(nd_rate)
        ld hl,nd_acc
        add a,(hl)
        ld (hl),a
        jr nc,nl2
        inc c
nl2:
        ld a,(nd_rate)          ; (50 Hz: 1 + 38/256 a VBL)
        cp 245
        jr z,nl3
        inc c
nl3:
        djnz nl1
        ld a,c
        or a
        jr z,nd_loop
nl4:
        push bc
        call nd_step
        pop bc
        ld a,(nd_st)
        cp 7
        jr z,nd_over
        dec c
        jr nz,nl4
        ld a,(nd_pg)            ; a picture when the skyline's even x moved (the column's line moves with it)
        add a,a
        ld e,a
        ld d,0
        ld hl,nd_lx
        add hl,de
        ld a,(nd_sx)
        xor (hl)
        ld c,a
        ld a,(nd_mask)
        and c
        jr nz,nl5
        inc hl
        ld a,(nd_sx+1)
        xor (hl)
        jr z,nd_loop
nl5:
        call nd_pic
        jr nd_loop

nd_over:                        ; (state 6's end, the arcade's frame 4010) score code $37: +270,000 ($1DBA + 4 x $37)
        ld hl,st_carry+1        ; into the carried score's 100,000s and 10,000s (its second BCD byte)
        ld a,(hl)
        add a,027h
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        adc a,0
        daa
        ld (hl),a
        ld hl,st_carry
        ld de,score
        ld bc,4
        ldir
nd_after:                       ; the arcade's next: the BEST PLAYERS entry (F13b: msx/far15.asm bt_end, the score
        ld a,FAR15_BANK         ; in score, RD "AL"; the record if it qualifies, its name entry, then the attract)
        ld hl,bt_end
        jp kb_map

; --- a step of $1C4C0's states (an arcade frame)
nd_step:
        ld hl,(nd_n)
        dec hl
        ld (nd_n),hl
        ld a,(nd_st)
        dec a
        jr z,ns1
        dec a
        jr z,ns2
        dec a
        jr z,ns3
        dec a
        jr z,ns4
        dec a
        jr z,ns5
ns6:                            ; 6: the fade to black, -4 a step
        call nd_v4
        call nd_fade_out
        ld a,h
        or l
        ret nz
        ld a,7
        ld (nd_st),a
        ret
ns1:                            ; 1: black; its last step sends tune $33 (the MSX's tune 1, tools/msxmusic.py)
        ld a,h
        or l
        ret nz
        call nd_need
        ld a,1
        ld (mus_q),a
        xor a
        ld (nd_v),a
        ld a,2
        ld hl,82
        jp nd_new
ns2:                            ; 2: the fade in, +4 a step
        call nd_v4
        call nd_fade_in
        ld a,h
        or l
        ret nz
        ld a,3
        ld hl,6
        jp nd_new
ns3:
        ld a,h
        or l
        ret nz
        ld a,4
        ld hl,2705
        jp nd_new
ns4:                            ; 4: the column up a line at the even steps (from 2), the skyline at the odd (from 3)
        push hl
        call nd_kx
        pop hl
        jr c,ns4b
        jr z,ns4b
        push hl
        ld hl,(nd_s)
        inc hl
        ld (nd_s),hl
        pop hl
ns4b:
        ld a,h
        or l
        ret nz
        ld a,5
        ld hl,127
        jp nd_new
ns5:                            ; 5: the skyline only
        push hl
        call nd_kx
        pop hl
        ld a,h
        or l
        ret nz
        ld a,MQ_STOP            ; sound $01: silence
        ld (mus_q),a
        xor a
        ld (nd_v),a
        ld a,6
        ld hl,58
nd_new:                         ; A = the state, HL = its steps (a label for the timeline's probe)
        ld (nd_st),a
        ld (nd_n),hl
        ret
nd_kx:                          ; states 4-5: k + 1; at an odd k from 3 the skyline's x + 1 (mod 512). C: k odd;
        ld hl,(nd_k)            ; Z: k 0
        inc hl
        ld (nd_k),hl
        bit 0,l
        jr z,nkx1
        ld a,h
        or a
        jr nz,nkx0
        ld a,l
        cp 3
        jr c,nkx2
nkx0:
        ld hl,(nd_sx)
        inc hl
        ld a,h
        and 1
        ld h,a
        ld (nd_sx),hl
nkx2:
        scf
        ret
nkx1:
        ld a,h
        or l
        ret                     ; (NC; Z if k wrapped to 0: never)
nd_v4:                          ; the fade's level + 4, up to 255
        ld a,(nd_v)
        add a,4
        jr nc,nv1
        ld a,255
nv1:
        ld (nd_v),a
        ret

; --- the palette: nd_pal's 3-bit colours faded to level k = round(nd_v x 7 / 255): in, each component at most
; k; out, each less k (at least 0); asked of the interrupt routine
nd_lvl:                         ; A = k from nd_v
        ld a,(nd_v)
        ld hl,nd_thr
        ld b,0
nlv1:
        cp (hl)
        jr c,nlv2
        inc hl
        inc b
        ld c,a
        ld a,b
        cp 7
        ld a,c
        jr nz,nlv1
nlv2:
        ld a,b
        ret
nd_thr:
        db 19, 55, 92, 128, 164, 201, 237
nd_fade_in:
        push hl
        call nd_lvl
        ld c,a
        ld b,0                  ; (0: at most k)
        jr nf0
nd_fade_out:
        push hl
        call nd_lvl
        ld c,a
        ld b,1                  ; (1: less k)
nf0:
        ld hl,nd_pal
        ld de,ND_PALB
        ld a,32
nf1:
        push af
        ld a,(hl)               ; R << 4 | B
        push af
        rrca
        rrca
        rrca
        rrca
        and 7
        call nf_c
        rlca
        rlca
        rlca
        rlca
        ld (de),a
        pop af
        and 7
        call nf_c
        ex de,hl
        or (hl)
        ld (hl),a
        ex de,hl
        inc hl
        inc de
        ld a,(hl)               ; G
        call nf_c
        ld (de),a
        inc hl
        inc de
        pop af
        sub 2
        jr nz,nf1
        ld a,1
        ld (ND_PALQ),a
        pop hl
        ret
nf_c:                           ; A = a component: min(A, C) (B 0) or max(0, A - C) (B 1)
        push af
        ld a,b
        or a
        jr nz,nfc1
        pop af
        cp c
        ret c
        ld a,c
        ret
nfc1:
        pop af
        sub c
        ret nc
        xor a
        ret
nd_palset:                      ; ND_PALB to the VDP now (the interrupts off)
        di
        xor a
        out (VDP_CTRL),a
        ld a,080h+16
        out (VDP_CTRL),a
        ld hl,ND_PALB
        ld bc,32*256+VDP_PAL
        otir
        ei
        ret

; --- a picture into the page not shown: the skyline's slabs and the car, the rows due, the column's window;
; then that page shown from the next VBL
nd_pic:
        ld a,(nd_pg)
        xor 1
        ld (nd_hp),a
        call nd_sky
        call nd_type
        call nd_col
        call nd_idle            ; (the page whole before it is shown)
nd_pice:                        ; (the picture built: the checks' probe)
        ld a,(nd_hp)
        ld (nd_pg),a
        rrca
        rrca
        rrca
        or 1Fh                  ; (R#2: 1Fh page 0, 3Fh page 1)
        ld (FR_R2),a
        ret

nd_sky:                         ; nd_hp's page: the slabs at nd_sx (its even pixel), the car over them
        ld a,(nd_hp)
        ld (nd_hb),a
        add a,a
        ld e,a
        ld d,0
        ld hl,nd_lx
        add hl,de
        ld de,(nd_sx)
        ld (hl),e
        inc hl
        ld (hl),d
        ld hl,nd_slab
        ld b,EN_SKY
nsk1:
        push bc
        ld de,nd_t
        ld bc,4
        ldir
        push hl
        ld hl,(nd_sx)           ; the source's x: (sx + x0) mod 512, sx to ND_MASK, x0 even
        ld a,(nd_mask)
        and l
        ld l,a
        ld a,(nd_t)
        ld e,a
        ld d,0
        add hl,de
        ld a,h
        and 1
        ld h,a
        res 0,l
        ld (nd_t+4),hl
        ld a,l                  ; the first copy's width: to the half's end at most
        neg                     ; (256 - x; 0 when x = 0: 256)
        ld c,a
        ld a,(nd_t+2)
        jr z,nsk2
        cp c
        jr c,nsk2
        ld a,c
nsk2:
        ld (nd_t+6),a           ; (the first copy's width)
        call nsk_hmmm           ; (x, its half's line) -> (x0, the line), the width, the lines
        ld a,(nd_t+6)
        ld c,a
        ld a,(nd_t+2)
        sub c
        jr z,nsk3
        ld (nd_t+2),a           ; the rest: from the other half's x 0
        ld a,(nd_t)
        add a,c
        ld (nd_t),a
        ld hl,(nd_t+4)
        ld a,h
        xor 1
        ld h,a
        ld l,0
        ld (nd_t+4),hl
        ld a,(nd_t+2)
        ld (nd_t+6),a
        call nsk_hmmm
nsk3:
        pop hl
        pop bc
        dec b
        jp nz,nsk1
        ld hl,nd_carb           ; then the car's pixels those rectangles cover: LMMM TIMP from page 3, each a
        ld b,EN_CARR            ; command's 15 bytes as the converter made them for page 0
nsk4:
        push bc
        ld de,nd_cmd
        ld bc,15
        ldir
        push hl
        ld a,(nd_hb)
        ld hl,nd_cmd+7
        add a,(hl)
        ld (hl),a
        call nd_go
        pop hl
        pop bc
        djnz nsk4
        ret
nsk_hmmm:                       ; HMMM (nd_t+4: the source x, its half) -> the slab's x0 and line, nd_t+6 wide
        push bc
        ld hl,(nd_t+4)
        ld a,l
        ld (nd_cmd+0),a
        ld a,(nd_t)
        ld (nd_cmd+4),a
        xor a
        ld (nd_cmd+1),a
        ld (nd_cmd+5),a
        ld a,h                  ; the half's first line: 512 or 640
        rrca
        and 80h
        ld l,a
        ld h,STRIP_L/256
        ld a,(nd_t+1)
        call nd_addl
        ld (nd_cmd+2),hl
        call nsk_dy
        ld a,(nd_t+6)
        ld (nd_cmd+8),a
        ld a,0D0h
        call nd_wh
        pop bc
        ret
nsk_dy:                         ; the slab's line in the page built
        ld a,(nd_hb)
        ld h,a
        ld l,PIC_Y
        ld a,(nd_t+1)
        call nd_addl
        ld (nd_cmd+6),hl
        ret
nd_addl:                        ; HL + A
        add a,l
        ld l,a
        ret nc
        inc h
        ret
nd_wh:                          ; A = the command; nd_cmd+8 the width (0: 256), the slab's lines; go
        ld (nd_cmd+14),a
        ld a,(nd_cmd+8)
        or a
        ld a,0
        jr nz,nwh1
        inc a
nwh1:
        ld (nd_cmd+9),a
        ld a,(nd_t+3)
        ld (nd_cmd+10),a
        xor a
        ld (nd_cmd+11),a
        ld (nd_cmd+12),a
        ld (nd_cmd+13),a
        jp nd_go

nd_car:                         ; HL = a page's line (H the page): the car and its windows, 144 x 128, from page 3
        ld (nd_cmd+6),hl
        ld hl,CAR_L
        ld (nd_cmd+2),hl
        ld hl,0
        ld (nd_cmd+0),hl
        ld (nd_cmd+4),hl
        ld hl,144
        ld (nd_cmd+8),hl
        ld hl,128
        ld (nd_cmd+10),hl
        xor a
        ld (nd_cmd+12),a
        ld (nd_cmd+13),a
        ld a,0D0h
        ld (nd_cmd+14),a
        jp nd_go

nd_type:                        ; the rows due into the ring: row n while 8n <= s + 136 (below the window)
        ld a,(nd_row)
        cp EN_ROWS
        ret nc
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ex de,hl                ; DE = 8n
        ld hl,(nd_s)
        ld bc,136
        add hl,bc
        or a
        sbc hl,de               ; (s + 136 - 8n: signed)
        ret m
        ld a,(nd_row)           ; the row's 8 lines in the ring cleared
        add a,a
        add a,a
        add a,a
        ld (nd_t+1),a           ; (its ring line)
        ld hl,CAR_L
        call nd_addl
        ld (nd_cmd+6),hl
        ld a,TXT_X
        ld (nd_cmd+4),a
        xor a
        ld (nd_cmd+5),a
        ld (nd_cmd+12),a
        ld (nd_cmd+13),a
        ld (nd_cmd+9),a
        ld (nd_cmd+11),a
        ld a,96
        ld (nd_cmd+8),a
        ld a,8
        ld (nd_cmd+10),a
        ld a,0C0h               ; HMMV
        ld (nd_cmd+14),a
        call nd_go
        ld hl,(nd_rp)
        ld b,(hl)               ; the glyphs: (x, index) pairs
        inc hl
        ld a,b
        or a
        jr z,nt2
nt1:
        push bc
        ld a,(hl)               ; the destination: TXT_X + x, the ring line
        add a,TXT_X
        ld (nd_cmd+4),a
        inc hl
        ld a,(hl)               ; the atlas: x (index & 15) x 8, line ATL_L + (index >> 4) x 8
        inc hl
        push hl
        ld c,a
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld (nd_cmd+0),a
        ld a,c
        and 0F0h
        rrca
        ld hl,ATL_L
        call nd_addl
        ld (nd_cmd+2),hl
        xor a
        ld (nd_cmd+1),a
        ld (nd_cmd+5),a
        ld (nd_cmd+9),a
        ld (nd_cmd+11),a
        ld a,(nd_t+1)
        ld hl,CAR_L
        call nd_addl
        ld (nd_cmd+6),hl
        ld a,8
        ld (nd_cmd+8),a
        ld (nd_cmd+10),a
        ld a,0D0h
        ld (nd_cmd+14),a
        call nd_go
        pop hl
        pop bc
        djnz nt1
nt2:
        ld (nd_rp),hl
        ld hl,nd_row
        inc (hl)
        jp nd_type

nd_col:                         ; the column's window in the page built: its lines where a text row shows now or
        ld a,(nd_hp)            ; showed in the page's last picture, from the ring (HMMM, a run of lines a copy)
        add a,a
        ld e,a
        ld d,0
        ld hl,nd_ls
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = the page's s, HL -> its high byte
        ld bc,(nd_s)
        ld a,c
        cp e
        jr nz,ncl0
        ld a,b
        cp d
        ret z
ncl0:
        ld (hl),b
        dec hl
        ld (hl),c
        ld (nd_po),de
        ld (nd_pn),bc
        ld a,0FFh
        ld (nd_rs),a
        xor a
        ld (nd_L),a
ncl1:
        ld a,(nd_pn)            ; (the ring's wrap: a run ends there)
        or a
        call z,ncl_cut
        ld hl,(nd_pn)
        call nd_tx
        ld b,a
        push bc
        ld hl,(nd_po)
        call nd_tx
        pop bc
        or b
        jr z,ncl3
        ld a,(nd_rs)            ; a text line now or then: a run starts unless one is open
        inc a
        jr nz,ncl4
        ld a,(nd_L)
        ld (nd_rs),a
        jr ncl4
ncl3:
        call ncl_cut            ; empty now and then: the open run ends
ncl4:
        ld hl,(nd_pn)
        inc hl
        ld (nd_pn),hl
        ld hl,(nd_po)
        inc hl
        ld (nd_po),hl
        ld hl,nd_L
        inc (hl)
        ld a,(hl)
        cp 128
        jr nz,ncl1
ncl_cut:                        ; the open run copied, from its first line to nd_L's; none open after
        ld a,(nd_rs)
        cp 0FFh
        ret z
        ld b,a
        ld a,0FFh
        ld (nd_rs),a
        ld a,(nd_L)
        sub b
        ret z
        ld (nd_t+3),a           ; the lines
        ld c,a
        ld a,(nd_pn)            ; the first's ring line: (s + L) mod 256 less the lines
        sub c
        ld (nd_t+1),a
        ld a,(nd_hb)
        ld h,a
        ld a,b
        add a,PIC_Y
        ld l,a
        jp nd_ccopy
nd_tx:                          ; HL = a column's line (signed): A = its row's text flag (0 outside the table)
        bit 7,h
        jr nz,ntx0
        ld de,-8*EN_ROWS
        add hl,de
        jr c,ntx0
        ld de,8*EN_ROWS
        add hl,de
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld de,nd_txt
        add hl,de
        ld a,(hl)
        or a
        ret
ntx0:
        xor a
        ret
nd_ccopy:                        ; HL = the destination line; nd_t+1 the ring line, nd_t+3 the lines
        push bc
        ld (nd_cmd+6),hl
        ld a,(nd_t+1)
        ld hl,CAR_L
        call nd_addl
        ld (nd_cmd+2),hl
        ld a,TXT_X
        ld (nd_cmd+0),a
        ld (nd_cmd+4),a
        xor a
        ld (nd_cmd+1),a
        ld (nd_cmd+5),a
        ld a,96
        ld (nd_cmd+8),a
        ld a,0D0h
        call nd_wh
        pop bc
        ret

; --- the VDP
nd_idle0:                       ; (interrupts off: the set-up's start) no command running
        call nd_s2
        rrc b
        jr c,nd_idle0
        ret
nd_idle:                        ; no command running (the interrupts on between the polls: no VBL lost)
        di
        call nd_s2
        ei
        rrc b
        jr c,nd_idle
        ret
nd_s2:                          ; B = S#2 (the interrupts off)
        ld a,2
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        ld b,a
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        ret
nd_go:                          ; nd_cmd's 15 bytes to R#32-R#46, once the last command ended
        call nd_idle
        di
        ld a,32
        out (VDP_CTRL),a
        ld a,080h+17
        out (VDP_CTRL),a
        ld hl,nd_cmd
        ld bc,15*256+09Bh
        otir
        ei
        ret
nd_clr:                         ; D = a page: its 256 lines black (HMMV)
        ld e,0
        ld (nd_cmd+6),de
        ld hl,0
        ld (nd_cmd+4),hl
        ld (nd_cmd+12),hl
        ld hl,256
        ld (nd_cmd+8),hl
        ld (nd_cmd+10),hl
        ld a,0C0h
        ld (nd_cmd+14),a
        jp nd_go
nd_pics0:                       ; (R6b) the first picture in both pages, once job 2 ended (x_ending's till R6)
        ld hl,256*0+PIC_Y       ; the first picture in both pages: the car (its windows 0), the skyline at x 0
        call nd_car
        ld hl,256*1+PIC_Y
        call nd_car
        xor a
        ld (nd_hp),a
        call nd_sky
        ld a,1
        ld (nd_hp),a
        call nd_sky
        ld hl,S_START
        ld (nd_s),hl
        ld (nd_ls),hl
        ld (nd_ls+2),hl
        ld hl,nd_rowt
        ld (nd_rp),hl
        call nd_idle
        xor a
        ld (nd_zp),a
        ret
nd_zj:                          ; (R6b) HL = msx/far15.asm zj_new, zj_run or zj_need, C its argument
        ld a,FAR15_BANK
        jp fx_far
nd_vblz:                        ; (R6b) nd_vbl; till the first pictures are built (state 1's black), job 2 unpacked till
        ld a,(nd_zp)            ; the next VBL starts, the pictures built when it ends
        or a
        jr z,nd_vbl
        ld a,(vbl_count)
        ld b,a
        push bc
        inc a
        ld c,a
        ld hl,zj_run
        call nd_zj
        or a
        call z,nd_pics0
        pop bc
nvz1:
        ld a,(vbl_count)
        cp b
        jr z,nvz1
        ret
nd_need:                        ; (R6b) state 1's end: the first pictures built if they are not yet
        ld a,(nd_zp)
        or a
        ret z
        ld c,0
        ld hl,zj_need
        call nd_zj
        jr nd_pics0
nd_vbl:                         ; the next VBL (the interrupt routine counts them)
        ld a,(vbl_count)
        ld b,a
nvb1:
        ld a,(vbl_count)
        cp b
        jr z,nvb1
        ret

; --- the interrupt routine: msx/far9.asm bisr_rom's, with the palette asked (ND_PALQ) written at the VBL
nisr_on:
        di
        ld a,(TB_KIND)          ; (TRB1) a Z80 turbo: the standard clock from here, the game's routines' exits too
        and 3                   ; (TB_MODE 1: msx/cold_far.asm x_tb_isr)
        jr z,nio_tb
        ld a,1
        ld (TB_MODE),a
        out (041h),a
nio_tb:
        ld hl,IM2_TAB
        ld de,IM2_TAB+1
        ld bc,256
        ld (hl),IM2_VEC
        ldir
        ld hl,nisr_rom
        ld de,ISR_RAM
        ld bc,NISR_LEN
        ldir
        ld a,IM2_TAB/256
        ld i,a
        im 2
        ld a,1
        ld (isr_own),a
        ld a,FR_R19S            ; R#19: the effects' last refill (msx/sound.asm pcm_schf)
        out (VDP_CTRL),a
        ld a,080h+19
        out (VDP_CTRL),a
        ld a,016h               ; R#0: G4, IE1 (the effects' line interrupts)
        out (VDP_CTRL),a
        ld a,080h+0
        out (VDP_CTRL),a
        ei
        ret
nisr_rom:                       ; (run at ISR_RAM) a line interrupt: the effects' refill; the VBL: R#2, the palette
        push af                 ; asked, the count, the effects, the music
        push bc
        push de
        push hl
        push ix
        ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1
        in a,(VDP_CTRL)         ; S#1 (the read acknowledges FH)
        ld c,a
        ld b,S1_GAP             ; (no VDP write closer than 21/29 us to the read that took FH: the Hotbit's)
nisg:
        djnz nisg
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 0
        rrc c
        jr nc,nis0
        call pcm_fline
        jr nis1
nis0:
        in a,(VDP_CTRL)         ; S#0: acknowledges VBLANK
        rlca
        jr nc,nis1
        ld a,(FR_R2)
        out (VDP_CTRL),a
        ld a,080h+2
        out (VDP_CTRL),a
        ld a,(ND_PALQ)
        or a
        jr z,nis2
        xor a
        ld (ND_PALQ),a
        out (VDP_CTRL),a
        ld a,080h+16
        out (VDP_CTRL),a
        ld hl,ND_PALB
        ld bc,32*256+VDP_PAL
        otir
nis2:
        ld hl,vbl_count
        inc (hl)
        call pcm_vbl_go
        call snd_isr
nis1:
        pop ix
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
NISR_LEN:  equ $-nisr_rom

nd_regs:                        ; R#n value pairs (the port's order: value, 80h + n)
        db 022h,081h            ; display off, the VBL interrupt
        db 006h,080h            ; G4 (SCREEN 5), no line interrupt (nisr_on: IE1)
        db 01Fh,082h            ; page 0
        db 000h,087h            ; border colour 0
        db 00Ah,088h            ; sprites off, 64K chips
        db 0DFh,085h            ; (the sprite tables, unused: 1EE00h, 1F000h)
        db 003h,08Bh
        db 03Eh,086h
        db 000h,092h            ; R#18 0
        db 000h,097h            ; R#23 0
        db 000h,099h            ; V9958: R#25-R#27 0 (a V9938 has no such registers)
        db 000h,09Ah
        db 000h,09Bh
        db 0FFh

        include "ending_tab.inc"
