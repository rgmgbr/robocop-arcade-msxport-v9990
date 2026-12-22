; msx/v9k/v9bflow.asm (FAR34, the last part of msx/v9k/v9flow.asm; bn2, 2026-12-18): the way into the shooting bonus
; round (rounds 3 and, (r6) after map 3, 6: the arcade's $12B2E reads no round byte; msx/far9.asm with msx/v9k/v9bonus.asm)
; and out of it.
;
; - fb_go: map 2's or map 3's end (fl_go), its clear text over, the display black and its points given. The round is the restart's
;   front mode 3, as in the MSX2 edition (msx/game.asm rs_det: bn_entry). The arcade's text comes 10 frames (167 ms) after
;   the last one. Its restart (fb_rs) is fl_rs's without the sound: all the game's RAM cleared, but st_carry (the score, the
;   lives, round 3), the energy and its maximum. (hs1) The whole start-up of the sound follows in the round's own part
;   (msx/v9k/v9bonus.asm b9_go: snd_init, then pcm_front, as the front's), as on every way into a round (docs/HW_OPL4.md):
;   from bn2 to test ROM 58 the sound went on through this one with its RAM kept, to save its 95 ms. The black's start goes
;   with it by the turbo R's system timer (FB_T0 in page 0's RAM, which a restart leaves alone), so that the round's text
;   starts at the arcade's frame, or at the first one after it once all is done (msx/v9k/v9bonus.asm b9_tw).
; - fb_d4 (D4 test builds): the 3 or the 6 key at START (msx/gameinit_far.asm: snd_init there, below B800h), a new game's
;   lives, energy and score; no black owed.
; - fb_end: the round's end (its rating over, or a cheat build's F5), from FAR9: (jy2) after round 3 round 4, map 4, by its text
;   (msx/v9k/v9map4.asm r4_in, FAR35); (r6) after round 6 the game's end of this build, as test ROM 63 had it after round 5:
;   the front's lasting views back, the record's name entry or the front.

FB_T0:     equ RTX_KEY          ; word: the black's start (E6h, E7h: 3.911 us a count)

fb_go:
        call m2_tim             ; (msx/v9k/v9text.asm: the high byte read again until it holds)
        ld (FB_T0),hl
        ds 3,0                  ; (9 bytes as before, so that nothing after them moves)
        ld hl,score             ; st_carry: the score, the lives, the next round (msx/far2.asm fg_next)
        ld de,st_carry
        ld bc,4
        ldir
        ld a,(lives)
        ld (de),a
        inc de
        ld a,(st_round)
        inc a
        ld (de),a
fb_rs:                          ; the restart: fl_rs's shutdown and clear, without its snd_init (b9_go's comes after the clear)
        di
        ld a,9                  ; the V9990's interrupts off, its flags cleared
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        ld a,SPR_BANK
        call map8
        ld a,(RG0SAV)           ; the V9958's: no line interrupt, its flags read (S#1, S#0)
        out (VDP_CTRL),a
        ld a,080h+0
        out (VDP_CTRL),a
        ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        ld b,S1_GAP
fbr1:   djnz fbr1
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        im 1
        ld a,(cpu_r8)
        ex af,af'
        ld sp,STK_TOP           ; restart's start (msx/game.asm)
        in a,(0A8h)
        and 0FCh
        out (0A8h),a
        ld a,(r_energy)
        ld c,a
        ld a,(r_emax)
        ld b,a
        exx
        ld hl,fb_ctab           ; the clear
fbr2:   ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,b
        or c
        jr z,fbr3
        push hl
        ld h,d
        ld l,e
        inc de
        ld (hl),0
        ldir
        pop hl
        jr fbr2
fbr3:   exx
        ld a,c
        ld (r_energy),a
        ld a,b
        ld (r_emax),a
        ex af,af'
        ld (cpu_r8),a
        ld a,3
        ld (front_mode),a
        jp rs_det
fb_ctab:                        ; (first byte, its length less one) C000h-F37Fh but the stack's top (two words) and st_carry
        dw 0C000h, STK_TOP-8-0C000h-1
        dw STK_TOP, st_carry-STK_TOP-1
        dw st_carry+ST_CARRY, 0F37Fh-st_carry-ST_CARRY
        dw 0, 0

fb_d4:                          ; (st_carry's lives and round set by the caller, its score 0; interrupts off or on, IM 1)
        di
        in a,(0A8h)             ; page 0 on its RAM (the renderer's segment is there since v9b_boot)
        or 3
        out (0A8h),a
        in a,(0E7h)             ; (the black's 141.8 ms, b9_tw's, long past: 0.16 s ago)
        sub 160
        ld (FB_T0+1),a
        xor a
        ld (FB_T0),a
        ld (r_energy),a         ; (0: msx/far9.asm bn_init's new game, both ENERGY)
        ld (r_emax),a
        jp fb_rs

fb_end: ld a,(st_round)         ; the round's end (page 0 on the BIOS, the round's interrupt routine on)
        cp 6
        jr z,fb_e6
        ld hl,r4_in35           ; (jy2) round 3's: round 4, its text first (msx/v9k/v9map4.asm, never back)
        jr f35a
fb_e6:  di                      ; (r6) round 6's: the game ends here in this build
        in a,(0A8h)
        or 3
        out (0A8h),a
        ld a,9                  ; the V9990's interrupts off, its flags cleared
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld (v9_map),a           ; no map's set is loaded for the next game: map 1's whole (msx/v9k/v9rset.asm v9_mapset)
        ld (v9_stmap),a
        ld a,7
        out (V9_INT),a
        ld a,2
        ld (V9_HOLD),a
        inc a
        ld (st_map),a           ; (the record's RD: round 5's, the last with a map)
        ei                      ; (the sound meanwhile: IM 2, the routine in page 3)
        call m2_vpon            ; the front's lasting views, which the play overwrote
        jp m2_rec               ; the record's name entry or the front (never back)
f35:    ld a,(st_map)           ; HL = an entry of FAR35's; (nf2) on map 3 the same entry of FAR41's (msx/v9k/v9map5.asm)
        cp 3
        ld a,FAR41_BANK
        jr z,f35b
f35a:   ld a,FAR35_BANK
f35b:   jp fx_far

m4_rnd:                         ; (m2_rnd: a round's start on the maps with map 2's shutters, interrupts off, page 0 on its
        ld a,(st_map)           ; RAM) map 4's, (nf2) map 3's: FAR35's, FAR41's r4_rnd, then Z; else ED_PH's test
        cp 3
        jr c,m4e1
        push bc
        push de
        push hl
        ld hl,r4_rnd35
        call f35
        pop hl
        pop de
        pop bc
        xor a
        ret
m4_edph:                        ; A = ED_PH, 0 on maps 3 and 4 (their bosses' phases are none of the van's)
        ld a,(st_map)
        cp 3
        ld a,0
        ret nc
m4e1:   ld a,(ED_PH)
        or a
        ret

; (HV1, 2026-12-20) A STAGE CLEAR colour (msx/v9k/v9text.asm sc_hud's first picture, every round) in a line's blank, as map 1's
; bands (msx/v9k/v9r.asm bandw; docs/HW_V9990.md rule 7): the picture is built while the V9990 draws the one before it, and
; a palette byte written then shows as a dot on the real chip (TM2A). The routine runs in RAM (the R800 reads the cartridge
; slowly: a line's blank would be over), in CELLBUF: free there, the map's HUD has uploaded its cells. The interrupts are off
; 20 us at most at a time (the HUD's line interrupt waits no longer), so a line's end is looked for in short tries.
SC_PALW:   equ 8                ; a try's reads of the status after the first (~1.1 us each)
sc_pal:                         ; A = the entry, HL -> its R, G, B; interrupts on at the end
        add a,a
        add a,a
        push af
        ld de,CELLBUF           ; its bytes, then the routine
        ld bc,3
        ldir
        ld hl,sc_palr
        ld bc,sc_pale-sc_palr
        ldir
        pop af
        ld d,a                  ; D = R#14
        ld hl,CELLBUF
        jp CELLBUF+3
sc_palr:                        ; (at CELLBUF + 3: relative jumps only)
        ld e,0                  ; 256 tries (~3 ms) at most
scr1:   ld bc,SC_PALW*256+V9_PALP
        di
        ld a,14
        out (V9_SEL),a
        ld a,d
        out (V9_REG),a
        in a,(V9_STAT)          ; HR 0: a line's picture (HR 1: its blank is under way, the next line's then)
        and 20h
        jr nz,scr3
scr2:   in a,(V9_STAT)          ; HR 1: the picture's end, the right border
        and 20h
        jr nz,scr4
        djnz scr2
scr3:   ei
        dec e
        jr nz,scr1
        di                      ; past the cap: written all the same
scr4:   ld a,V9_BANDD           ; past the right border
scr5:   dec a
        jr nz,scr5
        outi
        outi
        outi
        ei
        ret
sc_pale:
        if sc_pale-sc_palr+3 > 64
        error "msx/v9k/v9bflow.asm: sc_palr passes CELLBUF's first 64 bytes"
        endif

        ds fb_endx-$, 0         ; the entries' fixed places (msx/equ.inc)
        jp fb_end
        jp fb_d4
