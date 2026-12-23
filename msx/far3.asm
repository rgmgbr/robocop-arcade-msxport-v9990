; msx/far3.asm: the third far bank (FAR3_BANK: tools/mkrom.py's third --far), mapped at A000h while
; its code runs, as msx/far.asm: the front (docs/PORT_PLAN.md, "The game's flow"): the attract (BEST
; PLAYERS, PRIME DIRECTIVES, the title) and the intro story after the start. It runs before the stage's
; set-up (msx/game.asm restart), with its own interrupt routine; its helpers are copies of
; msx/far2.asm's (each far bank its own: they cannot call each other).
        include "main_labels.inc"
        include "v9k/fvmac.inc"
        org FAR_AT
j_front:     jp x_front
j_map_end_far: jp x_map_end    ; (the tick: a map without its boss yet, msx/frame.asm map_end)
                                ; (M1G) no cheat slot here: every cheat build's F5 and F4 are FAR19's (msx/far19.asm,
                                ; msx/cheatkeys.inc): the slot's 3 bytes and a ret put the full bank 4 bytes over

; --- helpers
fx_vbl:                         ; the next VBL (the interrupt routine counts them); the V9938's bands
        ld a,(vbl_count)        ; of a long command go on meanwhile (vdp_busy)
        ld c,a
fx_vblc:                        ; (FZ1) till vbl_count leaves C, capped at 65,536 polls (a status read each: over 0.2 s
        push de                 ; on the R800, never reached while a frame interrupt counts); then the count moves on
        ld de,0                 ; here, so that no wait of the front stops for good (BC, DE, HL kept)
fv1:
        push bc
        v_busy
        pop bc
        ld a,(vbl_count)
        cp c
        jr nz,fv2
        dec de
        ld a,d
        or e
        jr nz,fv1
        push hl
        ld hl,vbl_count
        inc (hl)
        pop hl
fv2:    pop de
        ret
fx_waitn:                       ; B VBLs (0: 256)
        push bc
        call fx_vbl
        pop bc
        djnz fx_waitn
        ret

fx_hmmv:                        ; HMMV 256 x B lines of the byte C at page line DE (both pixels C's)
        push bc
        push de
        call fx_clr
        pop de
        pop bc
        ld (fx_cmd+6),de        ; DY
        ld a,b
        ld (fx_cmd+10),a        ; NY
        ld a,c
        ld (fx_cmd+12),a        ; CLR
        ld a,0C0h
        jr fx_go
fx_hmmm:                        ; HMMM 256 x B lines from page line HL to page line DE
        push bc
        push de
        push hl
        call fx_clr
        pop hl
        ld (fx_cmd+2),hl        ; SY
        pop de
        ld (fx_cmd+6),de        ; DY
        pop bc
        ld a,b
        ld (fx_cmd+10),a        ; NY
        ld a,0D0h
fx_go:
        ld (fx_cmd+14),a
        ld a,1
        ld (fx_cmd+9),a         ; NX = 256
        ld hl,fx_cmd
        v_jcmd
fx_clr:
        ld hl,fx_cmd
        ld b,15
fcl1:
        ld (hl),0
        inc hl
        djnz fcl1
        ret

; HL -> a text record (front.inc, tools/msxfront.py: x / 2, its line, its width in bytes, 8 rows);
; DE = the page line of its line 0 (0-1023); A = 0 written as it is, 1 its 0 nibbles keep the picture
; (each row read into TXT_BUF, merged, written back: the game over's text over the scene; the buffer
; is the map's RAM, the stage over by then, or the title's)
txt_draw:
        ld (fx_tmode),a
        ld c,(hl)               ; C = x / 2
        inc hl
        ld a,(hl)
        inc hl
        ld b,(hl)               ; B = the width
        inc hl
        push hl
        ld l,a
        ld h,0
        add hl,de
        ex de,hl                ; DE = the page line
        pop hl
        ld a,8
td1:
        push af
        push bc
        push de
        push hl
        call td_row
        pop hl
        pop de
        pop bc
        ld a,l
        add a,b
        ld l,a
        jr nc,td2
        inc h
td2:
        inc de
        pop af
        dec a
        jr nz,td1
        ret
td_row:                         ; DE = the page line, C = x / 2, B = the width, HL -> the row's bytes
        if V9K
        ld a,(fx_tmode)         ; (TM3G) the merge with no VRAM read: tdv
        or a
        jr nz,tdv
        endif
        push hl
        call line_addr          ; A, HL: the VRAM address
        ld (fx_addr),hl
        ld (fx_addr+2),a
        if V9K == 0
        ld a,(fx_tmode)
        or a
        jr z,tdr_w
        push bc
        ld a,(fx_addr+2)
        di
        v_oc                    ; the reading address
        ld a,08Eh
        v_oc
        ld a,l
        v_oc
        ld a,h
        and 03Fh
        v_oc
        ei
        ld hl,TXT_BUF
        ld c,VDP_DATA
        v_ind
        pop bc
        pop hl                  ; HL -> the text, DE -> the buffer
        push bc
        ld de,TXT_BUF
tm1:
        ld a,(hl)
        or a
        jr z,tm4                ; (both pixels the picture's)
        ld c,a
        push bc
        ld a,(de)
        ld b,a
        ld a,c
        and 0F0h
        jr nz,tm2
        ld a,b
        and 0F0h
        or c
        ld c,a
tm2:
        ld a,c
        and 00Fh
        jr nz,tm3
        ld a,b
        and 00Fh
        or c
        ld c,a
tm3:
        ld a,c
        ld (de),a
        pop bc
tm4:
        inc hl
        inc de
        djnz tm1
        pop bc
        ld hl,TXT_BUF
        push hl
        endif
tdr_w:
        ld hl,(fx_addr)
        ld a,(fx_addr+2)
        di
        v_vat
        ei
        pop hl
        ld c,VDP_DATA
        v_otd
        ret
        if V9K
tdv:                            ; (TM3G) the glyph's 8 rows onto layer A's lines 1544-1551 at x / 2 = C (the sprite
        push hl                 ; cache's first slots, emptied at each round's start; never read back), then after
        ld a,(fx_tmode)         ; the 8th one LMMM with TP into the page's 8 lines: their 0 nibbles keep the picture,
        ld l,a                  ; as the V9938's read and merge did. fx_tmode counts the rows (1-8, then 9)
        inc a
        ld (fx_tmode),a
        dec l
        ld a,l
        rrca
        and 080h
        add a,c
        ld h,a
        di
        xor a
        out (064h),a            ; R#0-R#2: 30400h + 128 (row - 1) + C
        ld a,h
        out (063h),a
        ld a,l
        srl a
        add a,004h
        out (063h),a
        ld a,3
        out (063h),a
        ei
        pop hl
        push bc
        ld c,060h
        otir
        pop bc
        ld a,(fx_tmode)
        cp 9
        ret nz
        push de
        push bc
        call fx_clr
        pop bc
        pop hl
        ld de,-7
        add hl,de
        ld (fx_cmd+6),hl        ; DY: the glyph's first line
        ld a,c
        add a,a
        ld (fx_cmd),a           ; SX
        ld (fx_cmd+4),a         ; DX
        ld hl,1544
        ld (fx_cmd+2),hl        ; SY (no V9938 line: msx/v9k/v9front.asm leaves it layer A's)
        ld a,b
        add a,a
        ld (fx_cmd+8),a         ; NX (0: 256)
        ld a,8
        ld (fx_cmd+10),a        ; NY
        ld a,098h               ; LMMM, TIMP
        ld (fx_cmd+14),a
        ld hl,fx_cmd
        call FV_CMD
        jp FV_WAIT
        endif
line_addr:                      ; DE = a page line (0-1023), C = x / 2 -> A = A16-A14, HL = A13-A0
        ld a,e                  ; (BC, DE kept)
        and 07Fh
        srl a                   ; (E bit 0 into the carry)
        ld h,a
        ld a,0
        rra
        or c
        ld l,a
        ld a,d
        add a,a
        bit 7,e
        ret z
        inc a
        ret

fx_close:
        ld c,104
        call fc_phase
        ld c,105
fc_phase:                       ; C = the set's line above the centre (the last to go; from C mod 2 up)
        ld a,c
        ld (fx_src),a
        and 1
        ld (fx_line),a
fcp1:
        call fx_vbl
        ld b,2
fcp2:
        push bc
        ld a,(fx_line)
        push af
        call fc_line
        pop af
        cpl
        sub 44
        call fc_line
        pop bc
        ld a,(fx_src)
        ld c,a
        ld a,(fx_line)
        cp c
        ret z
        add a,2
        ld (fx_line),a
        djnz fcp2
        jr fcp1
fc_line:                        ; A = a line: black in page 1 (the front's screens; its R#23 is 0)
        ld e,a
        ld d,1
        ld bc,1*256+000h
        jp fx_hmmv

; --- the title (restart, before the stage's set-up: the RAM zeroed, IM 1): SCREEN 5, the arcade's
; title screen (its attract's frame 1840: tools/msxfront.py) with the port's credit (no PUSH START
; BUTTON!: the arcade shows it only with a credit, and the port has no coins; the user, 2026-11-11);
; attack or jump starts. Returns with the display off, IM 1 and the variables it used zeroed.
x_front:
        di
        if V9K                  ; (K10a, TM3G) the V9990 in P1 (msx/v9k/v9front.asm): the front's pages on its output
        call FV_INIT
        ld a,FAR30_BANK         ; (TM2D) the palette black in the V9990's vertical blank, FR_DQB cleared: msx/v9k/
        ld hl,FAR_AT+24         ; v9boot.asm v9b_fblk (fx_far: FAR3 back)
        call fx_far
        xor a                   ; (TM3H) no cursor rows saved in VRAM yet (bp_rows)
        ld (BP_VS),a
        endif
        ld a,SND_BANK           ; the sound's state and chips (the intro story's tune; under B800h here:
        call map8               ; the MSX Pico+ rule)
        call snd_init
        call pcm_front          ; (the effects with the front's own line interrupts: fisr_rom)
        xor a                   ; (no sound waiting: the map's RAM held a game's)
        ld (FR_PEND),a
        ld a,SPR_BANK
        call map8
        ld a,03Fh               ; (the front's routine writes R#2 from FR_R2 at each VBL: page 1 first)
        ld (FR_R2),a
        ld hl,fr_regs
fr1:
        ld a,(hl)
        cp 0FFh
        jr z,fr2
        v_oc
        inc hl
        ld a,(hl)
        v_oc
        inc hl
        jr fr1
fr2:
        ld a,(RG9SAV)
        or 080h                 ; 212 lines, the machine's own 50/60 Hz
        v_oc
        ld a,080h+9
        v_oc
        xor a
        v_oc
        ld a,080h+16
        v_oc                    ; R#16 = 0
        ld b,32
fr3:
        xor a                   ; (the palette black)
        v_op
        djnz fr3
        ei
        if V9K                  ; (TM3I) the front's clock from here (msx/v9k/v9boot.asm v9b_fview): fr_isr below at the
        ld a,FAR30_BANK         ; B1 draft's time (its whole-VRAM clear, the title, the credit), whatever P1's commands
        ld hl,FAR_AT+36         ; take. Layer B's lines 0-511 (pages 2-3) are being cleared since v9b_fblk; then the
        call fx_far             ; views' commands, layer A's lines 212-511 (page 0 under the title, page 1) in three,
        if LAB != 55            ; the last one not waited for: the title's lines 0-211, written by the CPU, meanwhile
        ld de,0                 ; (om0) those lines cleared first, the title unpacked meanwhile: only its runs are written
        ld bc,212*256+000h
        call fx_hmmv
        ld hl,zt_title
        call zj_far
        endif
        ld de,212
        ld bc,44*256+000h
        call fx_hmmv
        ld de,256
        ld bc,128*256+000h
        call fx_hmmv
        ld de,384
        ld bc,128*256+000h
        call fx_hmmv
        else
        ld de,0                 ; the whole VRAM black (an NY of 0: 1,024 lines), before the pictures
        ld bc,0*256+000h
        call fx_hmmv
        v_wait
        endif
        call fr_title           ; (the title into page 0, the port's credit under it)
        ld hl,tx_port1
        ld de,0
        ld a,1
        call txt_draw
        ld hl,tx_port2
        ld de,0
        ld a,1
        call txt_draw
        if V9K                  ; (TM3I) the draft's time (msx/v9k/v9boot.asm v9b_ftw)
        ld a,FAR30_BANK
        ld hl,FAR_AT+39
        call fx_far
        endif
        ld hl,fr_isr            ; (FZ1: msx/far15.asm x_fr_isr, far3's room) the VBL's routine (its count, the music's player)
        call zj_far
        ld a,(front_mode)       ; (F13b) mode 4: the name entry (msx/far15.asm bt_entry, page 1 black and shown),
        cp 4                    ; then the attract (front_mode 0)
        jr nz,fe0
        ld a,FAR15_BANK
        ld hl,bt_entry
        call kb_map
fe0:
        ld bc,06201h
        v_wrreg                 ; the display on
        ld a,(front_mode)       ; (a press in the demo: the story at once)
        or a
        jp nz,fr_go
fr_cycle:                       ; the attract: BEST PLAYERS (bp_screen), PRIME DIRECTIVES typed on page 1,
        ld a,5                  ; (the attract's tune $31 from the round's start: tune 5, tools/msxmusic.py
        ld (mus_q),a            ; MUSIC; the arcade's frame 10, again at each round)
        if V9K & (LAB != 55)    ; (om0) the film's unpacking made ready: fr_wait's turns do it (msx/v9k/v9zt.asm), within a
        ld hl,zt_film           ; second or so of BEST PLAYERS, long before the effects of PRIME DIRECTIVES
        call zj_far
        endif
        call bp_screen          ; its cursor blinking, the film, the title on page 0, then COMMAND.COM
        jp nz,fr_go             ; and the demo; again. Attack or jump starts at any time
        ld hl,pd_pal
        call fs_pal
        xor a
        ld (STY_DLY),a
        ld hl,pd_glyph
        ld (STY_GT),hl
        ld a,1
        ld (STY_PAGE),a
        ld hl,pd_text
        call pd_type
        jp nz,fr_go
        ld b,6                  ; (the cursor 48 VBLs + 2: the arcade's 990-1040)
fc_blink:
        push bc
        call fs_curoff
        ld b,4
        call fr_wait
        jr nz,fc_go1
        call fs_curon
        ld b,4
        call fr_wait
fc_go1:
        pop bc
        jp nz,fr_go
        djnz fc_blink
        ld b,2
        call fr_wait
        jp nz,fr_go
        call fr_film            ; the holster, the gun, the silhouette (the arcade's 1040-1392)
        jp nz,fr_go
        ld hl,title_pal
        call fs_pal
        if V9K                  ; (TM3O) the VBL the film ended at: the countdown counts from it (P1's fill and copy
        ld a,(vbl_count)        ; below hold the CPU past the next VBL in openMSX; B1's ended before it)
        ld (STY_T0),a
        endif
        ld a,01Fh               ; (the title's page)
        ld (FR_R2),a
        ld de,256               ; (page 1 black again meanwhile)
        ld bc,212*256+000h
        call fx_hmmv
        call lg_prep            ; (page 1: the logo alone, for the arcade's 1876)
        ld hl,1876-FILM_END     ; (the arcade's title with its texts till its frame 1876; its entrance in
        if V9K                  ; the film)
        ld a,(STY_T0)           ; (TM3O) less the VBLs since the film's end
        ld b,a
        ld a,(vbl_count)
        sub b
        ld e,a
        ld d,0
        or a
        sbc hl,de
        endif
        ld (STY_T0),hl
fr_loop:
        ld b,1
        call fr_wait
        jp nz,fr_go
        ld hl,(STY_T0)
        dec hl
        ld (STY_T0),hl
        ld de,1876-1664         ; (the voice $46 at the arcade's 1664)
        or a
        sbc hl,de
        ld a,046h
        call z,sfx
        ld hl,(STY_T0)
        ld a,h
        or l
        jr nz,fr_loop
        call fr_logo            ; (1876-2006: the logo alone, its static)
        jp nz,fr_go
        call fx_vbl             ; (the next VBL: black, page 1)
        ld hl,pd_pal
        call fs_pal
        ld a,03Fh
        ld (FR_R2),a
        ld a,1                  ; COMMAND.COM (the arcade's frames 2006-2194): typed a character a VBL,
        ld (STY_DLY),a          ; the cursor blinking 31 times
        ld hl,cm_text
        call pd_type
        jp nz,fr_go
        ld b,31
cm_blink:
        push bc
        ld a,b                  ; (the arcade's second $2F at 2135: 16 blinks on)
        cp 15
        ld a,02Fh
        call z,sfx
        call fs_curoff
        ld b,2
        call fr_wait
        jr nz,cm_go
        call fs_curon
        ld b,2
        call fr_wait
cm_go:
        pop bc
        jp nz,fr_go
        djnz cm_blink
        ld a,MQ_STOP            ; (the arcade's $01 at 2192: silence before the demo)
        ld (mus_q),a
        ld a,1
        call sfx
        ld de,256               ; (page 1 black again)
        ld bc,212*256+000h
        call fx_hmmv
        ld c,1                  ; (R6b) BEST PLAYERS' picture unpacked meanwhile into page 1 (black, its pens 1-7
        ld hl,zj_new            ; black in pd_pal) once the clear is done: bp_screen then only waits
        call zj_far
        ld b,34
fc_pre:
        push bc
        call fr_waitz
        pop bc
        jp nz,fr_go
        djnz fc_pre
        jp fr_cycle             ; the attract again: no demo (the user's choice, 2026-11-11; the arcade
                                ; plays one from its frame 2193, its recorded inputs did not fit the
                                ; port's enemies and one found on the port did not convince)
fr_go:
        ld a,FAR15_BANK         ; (F13b) the play time from 0 (msx/far15.asm bt_start: the arcade's $1586 from the
        ld hl,bt_start          ; start)
        call kb_map
        if V9K                  ; (TM3H) its VBLs and palette alone: fr_story's own fs_dark clears pages 0-1 two VBLs
        call fsd_k              ; later, the palette black meanwhile (one command less to wait for)
        else
        call fs_dark            ; (the story's pictures again: the attract's film takes pages 2 and 3)
        endif
        call fr_spic
        call fr_story           ; the arcade's intro story
        if V9K & (LAB != 55)
        call ZT_ALL             ; (oc0) map 1's patterns: what would be left of them
        endif
fr_out:
        di                      ; the start: the display off, no line interrupt, IM 1, the inputs as at
        ld bc,02201h            ; power-on
        v_wrreg
        di
        ld a,006h               ; R#0: G4 without IE1 (the BIOS's routine would not acknowledge FH)
        v_oc
        ld a,080h+0
        v_oc
        ld a,SND_BANK           ; the chips silent now: without the front's routine nothing would update
        call map8               ; them till the game's set-up (a tune's notes and noise held meanwhile)
        call snd_init
        ld a,SPR_BANK           ; (the SCC's registers away from B800h-BFFFh: the MSX Pico+)
        call map8
        if V9K                  ; (K10a) the V9990's frame interrupt off, then P1 and map 1's data again (the front's
        ld a,FAR30_BANK         ; pages took its patterns): msx/v9k/v9boot.asm v9b_fend (fx_far: FAR3 back)
        ld hl,FAR_AT+6
        call fx_far
        ld a,NIM_TAB/256        ; (HR1) not the BIOS's routine: the neutral one (msx/equ.inc NIM_TAB), IM 2 as it is
        ld i,a
        else
        im 1
        endif
        xor a
        ld (isr_own),a          ; (the BIOS's routine again: vdp_busy puts R#15 back to 0)
        ld (joy),a
        ld (joy_old),a
        ld (joy_new),a
        ld (fire_held),a
        ld (fire_held+1),a
        ei
        ret
fr_regs:                        ; R#n value pairs (the port's order: value, 80h + n)
        db 022h,081h            ; display off, the VBL interrupt
        db 006h,080h            ; G4 (SCREEN 5), no line interrupt
        db 01Fh,082h            ; page 0
        db 000h,087h            ; border colour 0
        db 00Ah,088h            ; no sprites
        db 000h,092h            ; R#18 0
        db 000h,097h            ; R#23 0
        db 000h,099h            ; V9958: R#25 (no SP2, no mask), R#26, R#27 0 (after a game: the ring's;
        db 000h,09Ah            ;  a V9938 has no such registers)
        db 000h,09Bh
        db 0FFh
fr_title:                       ; the picture (blob TITLE, 27,136 bytes) into page 0 from line 0
        if V9K & (LAB != 55)    ; (om0) its runs of bytes, unpacked above and played as the film's (msx/v9k/v9zt.asm)
        jp fr_film
        else
        di
        xor a
        ld h,a
        ld l,a
        v_vat
        ei
        ld a,TITLE_BANK
        ld e,4                  ; (banks)
z2ft1:
        push af
        call map8
        ld hl,08000h
        ld d,32                 ; (256-byte blocks a bank)
        ld a,e
        dec a
        jr nz,z2ft2
        ld d,10                 ; (the last bank's 2,560)
z2ft2:
        ld bc,VDP_DATA          ; (B = 0: 256 bytes an OTIR)
ft3:
        v_otd
        dec d
        jr nz,ft3
        pop af
        inc a
        dec e
        jr nz,z2ft1
        ret
        endif
fr_spic:                        ; (R6b) the story's pictures (blob STORY packed: tools/zxpics.py's four streams, a picture
        ld c,0                  ; each at VRAM lines 512, 608, 768 and 864) as msx/far15.asm's job 0: unpacked in the
        ld hl,zj_new            ; plain build's load time (ST_LOAD: its OTIR's VBLs, so the story starts at the same
        call zj_far             ; VBL after the start) and then in the story's waits (fs_waitz), each scene waiting
        if V9K & (LAB != 55)    ; (oc0) and map 1's patterns after them, in the same waits (zje1's turns; msx/v9k/v9zt.asm)
        ld hl,zt_pat
        call zj_far
        endif
        if V9K                  ; only for its own picture (fr_story). (K10b) The V9990 edition: no load time, the
        xor a                   ; arcade's 28 frames from the start to the first picture (MAME: the start at 260, its
        else                    ; tune $32 at 271), the pictures unpacked in the story's own waits
        ld a,ST_LOAD
        ld bc,ST_LOAD8*256+ST_LOAD50
        call zj_slot
        endif
        ld hl,vbl_count
        add a,(hl)
        ld c,a
zj_end:                         ; (C = a VBL count: the job unpacked till vbl_count reaches it, then that VBL waited for
        push bc                 ; if the job ended first)
        ld hl,zj_run
        call zj_far
        pop bc
zje1:
        ld a,(vbl_count)
        if V9K & (LAB != 55)
        ld b,a
        sub c
        ret p
        push bc
        ld c,b
        inc a                   ; (oc0) a turn of the thread till that VBL (msx/v9k/v9zt.asm), but in the last one: what
        call nz,fr_turn         ; follows the wait starts at its VBL, not at the end of a turn's last copy
        call fx_vblc            ; (FZ1: the next VBL, capped)
        else
        sub c
        ret p
        push bc
        call fx_vbl             ; (FZ1: the next VBL, capped)
        endif
        pop bc
        jr zje1
        if V9K & (LAB != 55)
fr_turn:                        ; a turn of the unpacking under way, if any, till vbl_count leaves C (not while an effect plays by
        ld a,(ZT_ON)            ; the line interrupts: no copy of its holds them off); AF, HL spent
        dec a
        ld hl,pcm_on
        or (hl)
        ret nz
        push bc
        call ZT_GO
        pop bc
        ret
        endif
zj_slot:                        ; A = a load's VBLs on the Z80 at 60 Hz, B the R800's, C the Z80's at 50 Hz (the plain
        ld e,a                  ; build's OTIR on the Expert, the FS-A1GT, 5/6 of the Expert's): A = the machine's
        ld a,(cpu_r8)           ; (D kept)
        or a
        ld a,b
        ret nz
        ld a,(RG9SAV)
        and 2
        ld a,c
        ret nz
        ld a,e
        ret
zj_far:                         ; (R6b) HL = msx/far15.asm zj_new, zj_run or zj_need, C its argument
        ld a,FAR15_BANK
        jp fx_far
fs_waitz:                       ; (R6b) B VBLs as fx_waitn, the story's job unpacked meanwhile (msx/far15.asm zj_run)
        ld a,(vbl_count)        ; till the last of them starts
        add a,b
        dec a
        ld c,a
        push bc
        ld hl,zj_run
        call zj_far
        pop bc
        inc c
        jr zje1
ST_LOAD:   equ 20               ; (R6b) the story's load: the plain build's VBLs from fr_spic to fr_story (R6's logs:
ST_LOAD8:  equ 26               ; the Expert, the HB-F1XDJ and the C-BIOS MSX2+ 20, the FS-A1GT 26; 50 Hz 5/6 of 20.7)
ST_LOAD50: equ 17
BP_LOAD:   equ 15               ; (R6b, R6c) BEST PLAYERS' load: the plain build's VBLs from bp_screen to its palette,
BP_LOAD8:  equ 16               ; the same at power-on, after the ending and in the attract's cycle (R6c's logs: the
BP_LOAD50: equ 13               ; Expert 15.1-15.3, the FS-A1GT 16.4; the V9958's HB-F1XDJ and C-BIOS MSX2+ 13.8-14.0;
BP_LOAD58: equ 14               ; 50 Hz 5/6 of them). R6b's 13 was the V9958's alone
BP_LOAD5850: equ 12

; --- the intro story (after the start; msx/front.inc's st_*, tools/msxfront.py: MAME frame by frame):
; four scenes, each its palette, its picture sliding in (a step every 2 VBLs at least: its commands
; drawn in the page not shown, which the VBL then shows), its text typed a character a VBL behind the
; cursor, 15 VBLs (FS_HOLD, 45 since b6j: the user's departure), a VBL's flash, black; then the riot's text, its
; cursor blinking. The arcade's frames
; from the start: 28 black, the scenes' black after their flash 10, 16, 13, 11.
fr_story:
        ld hl,st_glyph
        ld (STY_GT),hl
        call fs_dark
        ld b,11                 ; (the arcade: the story's tune $32 11 frames after the start, the first
        call fs_waitz           ; picture 28)
        ld a,3                  ; (tune 3: tools/msxmusic.py MUSIC)
        ld (mus_q),a
        ld b,17
        call fs_waitz
        xor a
        ld (STY_N),a
        if V9K                  ; (HW63) the typing cursor at the first text's own first cell, below the picture. fs_type's
        ld a,(st_text0+1)       ; FEh blanks the cell the cursor stands at once the picture is drawn; after START amid the
        ld (STY_Y),a            ; attract's typed screens (PRIME DIRECTIVES, BEST PLAYERS, COMMAND.COM) that cell was theirs:
        ld a,(st_text0+2)       ; a black hole of 8 x 8 dots in the story's first picture for as long as it stood
        ld (STY_X),a
        endif
z2fs1:
        ld a,(STY_N)            ; (R6b) the scene's picture unpacked: no more than 3 - n streams unfinished
        cpl
        add a,4
        ld c,a
        ld hl,zj_need
        call zj_far
        ld a,(STY_N)
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,st_scenes
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE -> its steps
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push hl                 ; (its text)
        push de
        ld a,(STY_N)
        rrca
        rrca
        rrca                    ; (x 32)
        ld e,a
        ld d,0
        ld hl,st_pal
        add hl,de
        call fs_pal
        pop hl
        call fs_slide
        pop hl
        call fs_type
        call fs_curoff
        ld b,FS_HOLD            ; (b6j: a finished picture and its text held FS_HOLD VBLs, the arcade's 15)
        call fs_waitz
        call fs_flash
        call fs_dark
        ld a,(STY_N)
        ld e,a
        ld d,0
        ld hl,fs_gaps
        add hl,de
        ld b,(hl)
        call fs_waitz
        ld hl,STY_N
        inc (hl)
        ld a,(hl)
        cp 4
        jr c,z2fs1
        ld a,MQ_STOP            ; (the arcade stops the tune before the riot's text)
        ld (mus_q),a
        ld hl,st_pal+3*32       ; the riot's text in the last scene's white
        call fs_pal
        ld hl,st_riot
        call fs_type
        ld b,3*8                ; (its cursor: 2 VBLs on, 2 off; 96 VBLs, three times the arcade's 32: the user's
                                ; order 2026-11-18, as RT_HOLD for the texts between the maps)
fs2:
        push bc
        call fs_curoff
        ld b,2
        call fx_waitn
        call fs_curon
        ld b,2
        call fx_waitn
        pop bc
        djnz fs2
        ret
FS_HOLD:   equ 3*15             ; (b6j, the user's order 2026-11-18: each of the four pictures, its slide and text
                                ; done, stays three times the arcade's 15 frames before its flash; the slides, the
                                ; typing, the flash and the black between as the arcade's)
fs_gaps:
        db 10,16,13,11

fs_slide:                       ; HL -> the steps (a count, its 15-byte commands), FFh
        if V9K                  ; (TM3H) each step's commands from the VBL that showed the last step's page (the draft's
        ld a,(vbl_count)        ; start less one VBL: the page they draw is hidden from then); its page shown at the
        ld (STY_T0),a           ; draft's VBL (the step's start + 1), and only after they end. P1's commands may take up
fsv1:   ld a,(hl)               ; to two frames (openMSX: 19.5 ms for the largest step, B1's 3.4 ms); later, a step
        inc hl                  ; is shown later, never torn
        ld b,a
        inc a
        jr z,fsv_t              ; (FFh: the end, at the draft's VBL)
        inc b
        jr fsv3
fsv2:   push bc
        push hl
        v_cmd
        pop hl
        ld bc,15
        add hl,bc
        pop bc
fsv3:   djnz fsv2
        push hl
        v_wait
        call fsv_t              ; (the draft's start of this step reached)
        ld a,(STY_STEP)
        ld (STY_PAGE),a
        rrca
        rrca
        rrca
        or 01Fh
        ld (FR_R2),a            ; (shown at the next VBL)
        ld a,(STY_STEP)
        xor 1
        ld (STY_STEP),a
        call fx_vbl             ; (shown: the next step's page is hidden)
        ld hl,STY_T0
        inc (hl)
        inc (hl)
        pop hl
        jr fsv1
fsv_t:  ld a,(STY_T0)           ; till vbl_count reaches STY_T0
        ld c,a
        if LAB == 55
        jp zje1                 ; (FZ1: zj_end's wait, capped)
        else
fsv_t1: ld a,(vbl_count)        ; (zj_end's wait, with no turn of the thread: the slides' steps are tight)
        sub c
        ret p
        push bc
        call fx_vbl
        pop bc
        jr fsv_t1
        endif
        else
        ld a,(hl)
        cp 0FFh
        ret z
        inc hl
        ld b,a
        ld a,(vbl_count)
        ld (STY_T0),a
        inc b
        jr fsl2
fsl1:
        push bc
        push hl
        v_cmd
        pop hl
        ld bc,15
        add hl,bc
        pop bc
fsl2:
        djnz fsl1
        push hl
        v_wait
        ld a,(STY_STEP)          ; (the page this step drew: page 0 the even steps')
        ld (STY_PAGE),a
        rrca
        rrca
        rrca
        or 01Fh
        ld (FR_R2),a            ; (shown at the next VBL)
        ld a,(STY_STEP)
        xor 1
        ld (STY_STEP),a
fsl3:
        call fx_vbl
        ld a,(STY_T0)
        ld b,a
        ld a,(vbl_count)
        sub b
        cp 2
        jr c,fsl3
        pop hl
        jr fs_slide
        endif

fs_type:                        ; HL -> a text (FEh, its line, its column; glyphs; FFh): a glyph a VBL
        ld a,(hl)
        inc hl
        cp 0FFh
        ret z
        cp 0FEh
        jr nz,fty1
        push hl
        call fs_curoff
        pop hl
        ld a,(hl)
        ld (STY_Y),a
        inc hl
        ld a,(hl)
        ld (STY_X),a
        inc hl
        jr fs_type
fty1:
        push hl
        call fs_glyph
        ld hl,STY_X
        inc (hl)
        call fs_curon
        call fx_vbl
        pop hl
        jr fs_type
fs_curoff:                      ; the cursor's cell blank, or the cursor (glyph 1)
        xor a
        jr fs_glyph
fs_curon:
        ld a,1
fs_glyph:                       ; A = a glyph (of STY_GT's) at the cursor (STY_X, STY_Y) of the page
        ld l,a                  ; shown (STY_PAGE)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,(STY_GT)
        add hl,de
        ld a,(STY_Y)
        ld e,a
        ld a,(STY_PAGE)
        ld d,a
        ld a,(STY_X)
        add a,a
        add a,a
        ld c,a
        ld b,8
fg1:
        push bc
        push hl
        call line_addr
        di
        v_vat
        ei
        pop hl
        ld bc,4*256+VDP_DATA
        v_otd
        pop bc
        inc de
        djnz fg1
        ret

pd_type:                        ; HL -> a text as fs_type's, a glyph every 3 or 4 VBLs (3.5: the arcade's
        ld a,(hl)               ; directives), the inputs read: NZ when attack or jump starts; 0FDh n:
        inc hl                  ; the sound n there (the arcade's)
        cp 0FFh
        ret z
        cp 0FDh
        jr nz,pdt0
        ld a,(hl)
        inc hl
        push hl
        call sfx
        pop hl
        jr pd_type
pdt0:
        cp 0FCh                 ; 0FCh n: the sound n when the effect playing ends (the effects have one
        jr nz,pdt00             ; slot; the arcade plays both: fr_wait starts it)
        ld a,(hl)
        inc hl
        ld (FR_PEND),a
        jr pd_type
pdt00:
        cp 0FEh
        jr nz,pdt1
        push hl
        call fs_curoff
        pop hl
        ld a,(hl)
        ld (STY_Y),a
        inc hl
        ld a,(hl)
        ld (STY_X),a
        inc hl
        jr pd_type
pdt1:
        push hl
        call fs_glyph
        ld hl,STY_X
        inc (hl)
        call fs_curon
        ld a,(STY_DLY)          ; (0: 3 VBLs on even columns, 4 on odd; else that many)
        ld b,a
        or a
        jr nz,pdt2
        ld a,(STY_X)
        and 1
        add a,3
        ld b,a
pdt2:
        call fr_wait
        pop hl
        ret nz
        jr pd_type
fr_waitz:                       ; (R6b) fr_wait for one VBL, the job unpacked till it starts if the VDP is idle (the
        ld b,1                  ; inputs read after the job's slice: at most a quarter of a frame late)
        push bc
        ld a,(vbl_count)
        ld c,a
        push bc
        v_busy
        rrca
        jr c,frz1
        pop bc
        push bc
        inc c
        ld hl,zj_run
        call zj_far
frz1:
        pop bc
frz2:
        call fx_vblc            ; (FZ1: capped)
        jr frw_go
fr_wait:                        ; B VBLs (0: 256), the inputs read at each: NZ when attack or jump starts
        push bc
        if V9K & (LAB != 55)
        ld a,(vbl_count)
        ld c,a
        call fr_turn            ; (om0) the film's unpacking under way: a turn of it till the VBL
        call fx_vblc
        else
        call fx_vbl
        endif
frw_go:
        ld a,(FR_PEND)          ; (a sound waiting for the effects' slot: msx/sound.asm pcm_on)
        or a
        jr z,frw1
        ld a,(pcm_on)
        or a
        jr nz,frw1
        ld a,(FR_PEND)
        call sfx
        xor a
        ld (FR_PEND),a
frw1:
        ld a,(BP_ON)            ; (BEST PLAYERS: its picture's shades, a step of their cycle)
        or a
        call nz,bp_pulse
        call read_input
        pop bc
        ld a,(joy_new)
        and 030h
        ret nz
        djnz fr_wait
        ret

; --- BEST PLAYERS (the attract's first screen; tools/msxfront.py, the arcade's frames 0-672): the red
; RoboCop (blob BPP) on page 1, its 7 shades cycled every VBL (BPD's cycle and palettes, blob BPD at
; 8000h meanwhile); BEST PLAYERS and the header typed a letter every 3 VBLs, the table a column a VBL,
; over the picture (a glyph's 0 pixels keep it; the green cursor saves and puts back the two rows it
; covers); the shades till the arcade's frame 604, the closing at 628, black till 706. NZ: started.
bp_screen:
        ld hl,0                 ; (the static's noise into page 2 meanwhile, 256 bytes a VBL: sn_step)
        ld (NZ_ADR),hl
        ld hl,0ACE1h
        ld (NZ_RND),hl
        ld a,1
        ld (STY_PAGE),a
        ld a,(vbl_count)        ; (R6b: the load's VBLs counted from here, BP_LOAD as the plain build's)
        push af
        ld a,(zj_id)            ; (the picture unpacked already in the attract's last wait: fr_cycle)
        dec a
        ld hl,ZJ_N
        or (hl)
        jr z,bps0
        ld de,256               ; (page 1 black, then the picture from line BP_TOP; an NY of 0 would be
        ld bc,212*256+000h      ; 1,024 lines: test54 lost the title and the story's pictures so)
        call fx_hmmv
        v_wait
        ld c,1                  ; (R6: blob BPP packed, BP_LINES lines: tools/zxpics.py; R6b: msx/far15.asm's job 1)
        ld hl,zj_new
        call zj_far
bps0:
        ld a,0FFh
        ld (zj_id),a
        pop de                  ; (D: the screen's first VBL)
        ld a,(is9958)           ; (R6c: the plain build's load by the VDP, whichever way the picture came)
        or a
        ld a,BP_LOAD
        ld bc,BP_LOAD8*256+BP_LOAD50
        jr z,bps1
        ld a,BP_LOAD58
        ld c,BP_LOAD5850
bps1:
        call zj_slot
        add a,d
        ld c,a
        call zj_end             ; (the job, if any, till the plain build's load ends)
        ld c,0                  ; (the rest: at power-on and after the name entry, with no wait before)
        ld hl,zj_need
        call zj_far
        ld a,BPD_BANK
        call map8
        ld hl,BPD_PAL           ; (F13c: at the next VBL, before bp_wait's first bp_pulse. Written at once till F13c, it
        ld b,32                 ; landed mid-frame, on line 38 of the Expert's shown frame after the name entry; only
        xor a                   ; pens 8-15 changed, none of them on the page yet)
        call fr_pq
        ld a,03Fh
        ld (FR_R2),a
        ld hl,BPD_GLYPH
        ld (STY_GT),hl
        xor a
        ld (BP_T),a
        ld hl,0
        ld (STY_T0),hl          ; (VBLs since the screen's start)
        inc a
        ld (BP_ON),a
        ld b,20                 ; (the arcade's first letter at its frame 20)
        call bp_wait
        ret nz
        ld hl,BPD_TITLE
        ld c,3
        call bp_type
        ret nz
        ld hl,BPD_HEAD
        ld c,3
        call bp_type
        ret nz
        ld a,FAR15_BANK         ; (F13b) the table's rows from RAM (msx/far15.asm bt_rows: HL -> their text)
        ld hl,bt_rows
        call kb_map
        ld c,1
        call bp_type
        ret nz
bps4:
        ld b,1                  ; (the shades on till VBL 584: the arcade's 604)
        call bp_wait
        ret nz
        ld hl,(STY_T0)
        ld de,584
        or a
        sbc hl,de
        jr c,bps4
bps5:
        ld a,(BP_T)             ; (till the cycle's step 0: the picture dark)
        ld e,a
        ld d,0
        ld hl,BPD_WAVE
        add hl,de
        ld a,(hl)
        or a
        jr z,bps6
        ld b,1
        call bp_wait
        ret nz
        jr bps5
bps6:
        xor a
        ld (BP_ON),a
        ld b,24                 ; (the arcade's closing at 628)
        call bp_wait
        ret nz
        call fx_close
        ld b,10                 ; (black, then the static at the arcade's 686-708 with its crackle, black
        call bp_wait            ; again till the directives)
        ret nz
        call sn_show
        ret nz
        ld b,2
        jp bp_wait
bp_wait:                        ; fr_wait, the screen's VBLs counted (STY_T0), the static's noise written
        push bc
        ld b,1
        call fr_wait
        call z,sn_step
        pop bc
        ret nz
        ld hl,(STY_T0)
        inc hl
        ld (STY_T0),hl
        djnz bp_wait
        xor a
        ret
bp_pulse:                       ; the picture's 7 shades at this VBL of their cycle: entries 1-7
        ld a,(BP_T)
        inc a
        cp BPD_CYCLE
        jr c,bpu1
        xor a
bpu1:
        ld (BP_T),a
        ld e,a
        ld d,0
        ld hl,BPD_WAVE
        add hl,de
        ld a,(hl)
        ld l,a                  ; (x 14)
        ld h,0
        add hl,hl
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,hl
        or a
        sbc hl,de
        ld de,BPD_PALS
        add hl,de
        di
        ld a,1
        v_oc
        ld a,080h+16
        v_oc
        ld bc,00E00h+VDP_PAL
        v_otp
        ei
        ret
bp_type:                        ; HL -> a text (as fs_type's), C = VBLs a glyph: drawn over the picture
        ld a,(hl)               ; behind the cursor; NZ: started
        inc hl
        cp 0FFh
        jr z,bpt_end
        cp 0FEh
        jr nz,bpt1
        push hl
        push bc
        call bp_curoff
        pop bc
        pop hl
        ld a,(hl)
        add a,0                 ; (page 1's line: STY_PAGE)
        ld (STY_Y),a
        inc hl
        ld a,(hl)
        ld (STY_X),a
        inc hl
        push hl
        push bc
        call bp_curon
        pop bc
        pop hl
        jr bp_type
bpt1:
        push hl
        push bc
        push af
        call bp_curoff
        pop af
        call bp_glyph
        ld hl,STY_X
        inc (hl)
        call bp_curon
        pop bc
        push bc
        ld b,c
        call bp_wait
        pop bc
        pop hl
        ret nz
        jr bp_type
bpt_end:
        call bp_curoff
        xor a
        ret
bp_glyph:                       ; A = a glyph over the picture at the cursor: its 0 pixels keep it
        or a
        ret z                   ; (a space: nothing)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,BPD_GLYPH
        add hl,de
        ld de,BP_REC+3          ; (a text record of one cell: x / 2, its line, 4, its 32 bytes)
        ld bc,32
        ldir
        ld a,(STY_X)
        add a,a
        add a,a
        ld (BP_REC),a
        ld a,(STY_Y)
        ld (BP_REC+1),a
        ld a,4
        ld (BP_REC+2),a
        ld hl,BP_REC
        ld de,256               ; (page 1)
        ld a,1
        jp txt_draw
bp_curon:                       ; the cursor at (STY_X, STY_Y): the two rows under its bar kept, then
        ld hl,BP_SAVE           ; the bar drawn
        call bp_rows
        ld a,1
        jr bp_glyph
bp_curoff:                      ; the two rows under the cursor back
        ld hl,BP_SAVE
        ld a,040h
bp_rows:                        ; HL -> 8 bytes; A = 0 read them from the cursor's rows 5-6, 40h write
        ld (BP_DIR),a           ; them there
        if V9K                  ; (TM3G, TM3H) no VRAM read: msx/far15.asm bk_rows
        ld hl,bk_rows
        jp zj_far
        else
        ld a,(STY_Y)
        add a,5
        ld e,a
        ld d,1                  ; (page 1)
        ld b,2
bpr1:
        push bc
        push hl
        ld a,(STY_X)
        add a,a
        add a,a
        ld c,a
        call line_addr          ; A, HL: the row's address
        di
        v_oc
        ld a,08Eh
        v_oc
        ld a,l
        v_oc
        ld a,(BP_DIR)
        or h
        and 07Fh
        v_oc
        ei
        pop hl
        ld bc,4*256+VDP_DATA
        ld a,(BP_DIR)
        or a
        jr nz,bpr2
        v_ind
        jr bpr3
bpr2:
        v_otd
bpr3:
        pop bc
        inc de
        djnz bpr1
        ret
        endif

fs_pal:                         ; HL -> 32 palette bytes
        if V9K
        v_wait                  ; (TM3H) fs_dark's clear ended before any colour shows
        endif
fs_paln:                        ; (TM3O) the film's (no wait: its commands run into hidden pages over several VBLs)
        di
        xor a
        v_oc
        ld a,080h+16
        v_oc
        ld bc,02000h+VDP_PAL
        v_otp
        ei
        ret
fs_flash:                       ; a VBL of (230, 230, 230) everywhere: all 16 entries (6, 6, 6)
        call fx_vbl
        di
        xor a
        v_oc
        ld a,080h+16
        v_oc
        ld b,16
ffl1:
        ld a,066h
        v_op
        ld a,006h
        v_op
        djnz ffl1
        ei
        ret
fs_dark:                        ; the next VBL black (the palette), pages 0-1 cleared, page 0 shown
        if V9K                  ; (TM3H) pages 0-1 cleared by one command (layer A's lines 0-467), not waited for (P1's
        call fsd_p              ; takes 70 ms in openMSX, B1's pair 15 ms): it ends in the black that follows (fs_pal
        call fx_clr             ; waits for it before any colour), and fs_dark returns after the next VBL, as the B1
        ld hl,468               ; draft's did (its pair ended 2 ms after it), whatever the command's time
        ld (fx_cmd+10),hl
        ld a,0C0h
        call fx_go
        jp fx_vbl
fsd_k:  call fsd_p
        jp fx_vbl
fsd_p:
        endif
        call fx_vbl
        di
        xor a
        v_oc
        ld a,080h+16
        v_oc
        xor a
        ld b,32
fdk1:
        v_op
        djnz fdk1
        ei
        ld (STY_STEP),a
        ld (STY_PAGE),a
        ld a,01Fh
        ld (FR_R2),a
        if V9K
        ret
        else
        ld de,0
        ld bc,212*256+000h
        call fx_hmmv
        ld de,256
        ld bc,212*256+000h
        call fx_hmmv
        v_jwait
        endif

; --- the attract's film (blobs FILM1, FILM2 at 8000h, tools/msxfilm.py: the arcade's frames 1040-1636 one by
; one): RoboCop's holster opening and his hand drawing the gun on page 1, the gun rising and firing and
; his silhouette before the rising fire in pages 1 and 2 (their pictures kept in page 3), the white
; flash. Its commands: 00 the end; 01 n: till n VBLs after the last 01's target (none when late: the
; film keeps the arcade's time); 02 the palette (32 bytes); 03 a run of bytes to VRAM (A16-A14,
; A13-A8, A7-A0, n, n bytes); 04 a VDP command (15 bytes) after the last; 05 R#2 from the next VBL,
; after the last command; 06 the next bank; 07 till the last command is done. NZ: attack or jump.
; (om0) The V9990 edition reads them unpacked in the mapper's segments ZT_SEG on, two banks each, through page 0 (msx/v9k/v9zt.asm).
fr_film:
        if V9K & (LAB != 55)
        call ZT_ALL             ; (what is left of the unpacking: nothing, as a rule)
        in a,(0A8h)             ; page 0 on the RAM's slot till the film's end: IM 2 and the front's code need no BIOS
        or 3
        out (0A8h),a
        call ffm_go
        push af
        ld a,ZT_P0
        out (0FCh),a
        in a,(0A8h)
        and 0FCh
        out (0A8h),a
        pop af
        ret
ffm_go:
        ld a,(vbl_count)
        ld (FILM_T),a
        xor a
        ld (FILM_B),a
        call ffm_bk
        else
        ld a,(vbl_count)
        ld (FILM_T),a
        ld a,FILM1_BANK
        ld (FILM_B),a
        call map8
        ld hl,08000h
        endif
ffm0:
        ld a,(hl)
        inc hl
        or a
        ret z
        dec a
        jr nz,ffm2
        ld a,(FILM_T)
        add a,(hl)
        inc hl
        ld (FILM_T),a
ffm1:
        ld a,(vbl_count)
        ld b,a
        ld a,(FILM_T)
        sub b
        jr z,ffm0
        jp m,ffm0
        push hl
        ld b,1
        call fr_wait
        pop hl
        ret nz
        jr ffm1
ffm2:
        dec a
        jr nz,ffm3
        call fs_paln
        jr ffm0
ffm3:
        dec a
        jr nz,ffm4
        ld a,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld e,(hl)
        inc hl
        push hl
        ex de,hl
        di
        v_vat
        ei
        pop hl
        ld b,(hl)
        inc hl
        ld c,VDP_DATA
        v_otd
        jr ffm0
ffm4:
        dec a
        jr nz,ffm5
        call ffm_wait
        push hl
        v_cmd
        pop hl
        ld de,15
        add hl,de
        jr ffm0
ffm5:
        dec a
        jr nz,ffm6
        call ffm_wait
        ld a,(hl)
        inc hl
        ld (FR_R2),a
        jr ffm0
ffm6:
        dec a
        jr z,ffm7
        dec a
        jr nz,ffm6s
        call ffm_wait           ; 07
        jp ffm0
ffm6s:
        dec a
        jr z,ffm6t
        ld a,MQ_STOP            ; 09: the tune stops (the arcade's attract: its last note at 1327, the
        ld (mus_q),a            ; fire's $24 at 1332)
        jp ffm0
ffm6t:
        ld a,(hl)               ; 08 n: the sound n (the arcade's at that frame)
        inc hl
        push hl
        call sfx
        pop hl
        jp ffm0
ffm7:
        if V9K & (LAB != 55)
        ld a,(FILM_B)
        inc a
        ld (FILM_B),a
        call ffm_bk
        jp ffm0
ffm_bk: ld hl,0                 ; A = the film's bank from 0 on: page 0 on its segment, HL its first byte there
        srl a
        jr nc,ffb1
        ld h,020h
ffb1:   add a,ZT_SEG
        out (0FCh),a
        ret
        else
        ld a,(FILM_B)           ; (FILM1's banks, then FILM2's)
        inc a
        cp FILM1_BANK+FILM1_BANKS
        jr nz,ffm8
        ld a,FILM2_BANK
ffm8:
        ld (FILM_B),a
        call map8
        ld hl,08000h
        jp ffm0
        endif
ffm_wait:
        push hl
        v_wait
        pop hl
        ret

; --- the static (the arcade's attract: TV noise between BEST PLAYERS and PRIME DIRECTIVES, frames 686-
; 708, and on the logo's faces after the title, 1883-2001, the crackle $2E every 2 frames)
sn_step:                        ; (BEST PLAYERS, each VBL) 256 bytes of page 2's noise (lines 512-723:
        ld hl,(NZ_ADR)          ; 27,136 bytes, 106 VBLs), each pixel an entry 8-15 at random
        ld de,27136
        or a
        sbc hl,de
        ret nc
        ld hl,(NZ_ADR)
        push hl
        inc h
        ld (NZ_ADR),hl
        pop hl
        ld a,h                  ; (10000h + HL: A16-A14 4 + H's top 2 bits, A13-A0 HL's rest)
        rlca
        rlca
        and 3
        or 4
        di
        v_vat
        ei
        ld de,(NZ_RND)
        ld b,0
nzs1:
        call sn_rnd
        v_od
        djnz nzs1
        ld (NZ_RND),de
        xor a
        ret
sn_rnd:                         ; DE: a 16-bit xorshift (7, 9, 8); A: two pixels, entries 8-15
        ld a,d
        rra
        ld a,e
        rra
        xor d
        ld d,a
        ld a,e
        rra
        ld a,d
        rra
        xor e
        ld e,a
        xor d
        ld d,a
        ld a,e
        or 088h
        ret
sn_show:                        ; page 2's noise shown 22 VBLs, entries 8-15 random greys every 2 (the
        ld a,05Fh               ; static brightening), the crackle with each change. NZ: started
        ld (FR_R2),a
        ld b,11
nzw1:
        push bc
        ld a,02Eh
        call sfx
        pop bc
        push bc
        ld a,11
        sub b
        ld c,a                  ; (the greys from level C: 2 + 5 step / 16, 2 to 5)
        add a,a
        add a,a
        add a,c
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,2
        ld c,a
        ld b,8
        ld a,8
        call sn_greys
        ld b,2
        call fr_wait
        pop bc
        jr nz,nzw2
        djnz nzw1
nzw2:
        ld a,03Fh               ; (page 1: black)
        ld (FR_R2),a
        ret
sn_greys:                       ; B entries from A, each a grey of level C + 0-3 (7 at most)
        ld de,(NZ_RND)
        di
        v_oc
        ld a,080h+16
        v_oc                    ; R#16 = A
ngr1:
        ld a,c                  ; (level 0: black)
        or a
        jr z,ngr2
        call sn_rnd
        and 3
        add a,c
        cp 8
        jr c,ngr2
        ld a,7
ngr2:
        ld l,a                  ; (a blue grey: R = G = L, B = L + 1 to 7; black stays black)
        rlca
        rlca
        rlca
        rlca
        ld h,a
        ld a,l
        or a
        jr z,ngr3
        inc a
        cp 8
        jr c,ngr3
        ld a,7
ngr3:
        or h
        v_op                    ; (R << 4 | B, G)
        ld a,l
        v_op
        djnz ngr1
        ei
        ld (NZ_RND),de
        ret
lg_prep:                        ; (the title's start) page 1: the logo alone, page 0's lines 36-91
        ld hl,lg_cmd
        v_jcmd
lg_cmd:                         ; HMMM: page 0's lines 36-91 to page 1's
        dw 0,36,0,256+36,256,56
        db 0,0,0D0h
fr_logo:                        ; the arcade's 1876-2006: the logo alone (page 1, the texts gone), its
        ld a,03Fh               ; faces dark 1880-1883, then a static of random greys every 2 frames
        ld (FR_R2),a            ; with the crackle $2E (1884-2003), black at 2006. NZ: started
        ld b,4
        call fr_wait
        ret nz
        ld c,0
        call lg_faces
        ld b,4
        call fr_wait
        ret nz
        ld b,60
flg1:
        push bc
        ld a,02Eh
        call sfx
        ld c,4
        call lg_faces
        ld b,2
        call fr_wait
        pop bc
        ret nz
        djnz flg1
        ld b,2
        call fr_wait
        ret nz
        ld hl,pd_pal            ; (COMMAND.COM's palette: the logo's entries black at once, then page 1
        call fs_pal             ; black under it)
        if V9K                  ; (TM3O) the logo's lines 36-91 alone, the rest of page 1 black since lg_prep: P1's fill
        ld de,256+36            ; of the page held the CPU past the next VBL in openMSX, B1's ended before it
        ld bc,56*256+000h
        else
        ld de,256
        ld bc,212*256+000h
        endif
        call fx_hmmv
        v_wait
        xor a
        ret
lg_faces:                       ; the logo's faces (the title's entries 2, 3, 5, 6, 7): C 0 black, else
        ld hl,lg_ent            ; each a random grey from level C
        ld b,5
lgf1:
        push bc
        push hl
        ld a,(hl)
        ld b,1
        call sn_greys
        pop hl
        pop bc
        inc hl
        djnz lgf1
        ret
lg_ent:
        db 2,3,5,6,7

fr_pq:                          ; (F13c) HL -> B palette bytes (B <= 32) for the entries from A: written by fisr_rom at
        push af                 ; the next VBL, in the blank (after a write still waiting)
        ld de,0                 ; (FZ1) capped at 65,536 polls (over 0.2 s on the R800), then the write waiting dropped
fpq1:
        ld a,(FR_PQN)
        or a
        jr z,fpq2
        ex (sp),hl
        ex (sp),hl
        dec de
        ld a,d
        or e
        jr nz,fpq1
        ld (FR_PQN),a
fpq2:
        ld de,FR_PQB
        ld c,b
        push bc
        ld b,0
        ldir
        pop bc
        pop af
        ld (FR_PQI),a
        ld a,b
        ld (FR_PQN),a
        ret

        include "front.inc"
        include "film.inc"

; --- a map without its boss yet (st_one 0, msx/frame.asm map_end; never map 6: FIX31, nor map 7: F12a2): its end, the camera at its last x and
; RoboCop within 40 px of the view's right edge, starts the stage's clear as ED-209's retreat does in map
; 1 (its phase 3: msx/far2.asm x_ed_clr, the arcade's sequence: his holster, $4A, $4C, the jingle $3B, the
; shutter). In FAR3 since test92 (the fixed code's room)
x_map_end:
        ld a,(ED_PH)
        or a
        ret nz
        if M6_ON                ; (FIX31) map 6 (round 8) has its boss: it ends only at its robots' defeat (msx/boss6.asm).
        ld a,(st_map)           ; Its right end (x 768) is reached on its lower floors, at the shafts of x 736, with the
        cp 6                    ; camera at its last x: test134 ended the map there, at the first lift (rx 728 on 1F),
        if M7_ON                ; and the ending followed. (F12a2) Map 7 (round 9) too: vertical, its boss ($25, F12b)
        ret nc                  ; at the top's right end; it ends only at his defeat. ret nc: maps 6-7, the same bytes
        else                    ; and T-states as ret z on maps 1-5
        ret z
        endif
        endif
        ld hl,(cam_x)
        ld de,(st_cam_max)
        or a
        sbc hl,de
        ret c
        ld hl,(st_xend)
        ld de,-40
        add hl,de
        ex de,hl
        ld hl,(rx)
        or a
        sbc hl,de
        ret c
        ld a,3
        ld (ED_PH),a
        ld a,MQ_STOP            ; (the arcade's $C0 and $01: silence)
        ld (mus_q),a
        ld a,1
        call sfx
        xor a
        ld (t_run),a            ; (the clock stops)
        ld (clr_ev),a
        ld h,a
        ld l,a
        ld (clr_vt),hl
        ld a,(vbl_count)
        ld (clr_vl),a
        ld a,0FFh               ; (the HUD's row made again: STAGE CLEAR, msx/weapons.asm)
        ld (h_e),a
        ret

