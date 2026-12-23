; msx/v9k/v9map7.asm (FAR45, om2, 2026-12-22): round 7, the OMNI headquarters (the code's map 5), on the V9990. It is
; msx/v9k/v9map5.asm's own (FAR41, round 5) with this round's numbers: the same jump table at the same places, the same names,
; so that the parts that the rounds share (FAR34, FAR37, page 0's calls) reach the one or the other by the map alone
; (msx/v9k/v9map4.asm r4_ob, msx/v9k/v9bflow.asm f35). The files of the rounds after the fourth bear the ROUND's number, the
; code's own numbers are the arcade's maps: st_map is 5 here.
;
; - r4_in: round 6's end (the shooting range's rating over, from FAR34's fb_end): the bonus round used the whole V9990, so it is
;   set up as at the front's end (FAR30's vb_init), this map's set, the loader's work left to the text's frames, then the
;   round's text, "Emergency call! OMNI Headquarters has been taken.", and the restart into round 7 (st_carry: the score, the
;   lives, the round, the energy and its maximum go over).
; - r4_d4i: the same text in a D4 build's start by the 7 key, after the round's set-up (msx/rtext.asm x_rt_intro).
; - r4_end: the round's end, its clear's text typed (FAR34's fl_go): its points (50,000), then the end of this build: the front's
;   lasting views back, the record's name entry or the front, as test ROM 64 had it after round 6.
; - r4_set, r4_rs, r4_rnd, r4_lcl: as round 5's.
; - r4_sol, r4_grn, r4_hud, r4_cell: the picture's parts called from page 0 (msx/v9k/v9pic4.asm, v9hud4.asm: one source for the
;   three rounds, V9R7 1 here).
; Page 0 itself is round 4's (msx/v9k/v9r4.asm, V9R7 1): the two rounds scroll alike, the front the camera itself, the back at
; (camera x >> 2) + 192. docs/V9990_ROUND7_PLAN.md 3. (om2b) The pictures are the round's own (tools/v9k/om2/mkv9p7.py from step om3's data:
; build/archive/om3/format.md): all of them, the boss's and his place's too, are in the V9990's memory from the set-up on.

V9R5:      equ 0                ; (msx/v9k/v9map5.asm: 1)
V9R7:      equ 1
        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9mt.inc"
        include "far30x.inc"    ; FAR30's, FAR31's (page 0's), FAR33's and FAR34's own labels
        include "far31x.inc"
        include "far33x.inc"
        include "far34x.inc"
        include "far6x.inc"     ; (FAR6's: TG_AT, TG_GO)
        include "v9ovf.inc"     ; the hit flash's RAM (G_ON)
        include "v9rul4.inc"    ; (jy10) the rules' page
        if V9R8
        include "v9rul8.inc"    ; (oc4) map 6's
        else
        include "v9rul7.inc"    ; (om4) map 5's
        endif
        include "v9ram4.inc"    ; map 4's memory: its page 0, the mapper's segments, the hooks
        include "v9ram7.inc"    ; what map 5 has of its own there
        if V9R8
        if V9R9
        include "v9p9.inc"      ; (ot2b) map 7's
        else
        include "v9p8.inc"      ; (oc2b) map 6's
        endif
        include "v9ram8.inc"    ; and what it has of its own in page 0
        else
        include "v9p7.inc"      ; map 5's data in the ROM, its values, its objects' numbers
        endif

R4_TW:     equ 15               ; the VBLs from the black's start to the text's, less one (as after the first shooting range)
R4_NOKEY:  equ 0FFFFh           ; RTX_KEY = RTX_END = this: no store key left (it ends no chain of fl_key's)

        org FAR_AT
j_r4_in35:   jp r4_in
j_r4_end35:  jp r4_end
j_r4_rnd35:  jp r4_rnd
j_r4_scon35: jp r4_none         ; (the arrest's two: round 4's alone)
j_r4_scof35: jp r4_none
j_r4_set35:  jp r4_set
j_r4_d4i35:  jp r4_d4i
j_r4_lcl35:  jp r7t_lcl          ; (oc4: round 8's too, by its rules' page)
r4_jt2: jp r4_rs                ; (msx/v9k/v9ram4.inc: r4_rs35 on)
        jp r4_solb
        jp r4_hud
        jp r4_cell
        jp r4_grn
        jp r4_pats
        jp r4_wpx
        jp r4_wpv
        jp h4_tab
        if (r4_jt2 != r4_rs35) | ($ != r4_tab35+3)
        error "msx/v9k/v9map7.asm: its jump table off msx/v9k/v9ram4.inc"
        endif
        if X30_V9_SEG != R4_RSEG
        error "msx/v9k/v9ram4.inc: R4_RSEG is not msx/v9k/v9boot.asm's V9_SEG"
        endif

r4_f30: ld a,FAR30_BANK         ; HL = a routine of FAR30's, FAR34's (C, DE as given)
        jp fx_far
r4_f34: ld a,FAR34_BANK
        jp fx_far

r4_in:                          ; (page 0 on the BIOS, IM 2 and the bonus round's interrupt routine on; never back)
        di
        in a,(0A8h)             ; page 0 on the renderer's RAM from here to the restart
        or 3
        out (0A8h),a
        call r4_off             ; the V9990's interrupts off (the display is: msx/v9k/v9bonus.asm b9_off)
        ld a,2
        ld (V9_HOLD),a
        xor a
        ld (v9_ready),a
        ld (X34_RTX_MODE),a
        ld a,(vbl_count)
        ld (X34_RTX_T0),a       ; the black's start, for the text's first frame
        ld (X34_RTX_VT),a
        ei                      ; (the sound meanwhile: its routine is in page 3)
        ld hl,X34_fl_v9fr       ; a frame of the V9990's begun with the display off before the palette goes in
        call r4_f34
        ld a,(sh_8)
        push af
        ld a,M7_MAP             ; map 5's set, as at the front's end (msx/v9k/v9boot.asm v9b_fend), its store's keys left
        ld (v9_mreq),a          ; out (fl_go's way: r0_stload's jump on a RET)
        if V9R8                 ; (oc4) the map from here on: the set's own work goes by it (msx/v9k/v9map4.asm r4_ob). With round 7's still there it was
        ld (st_map),a           ; round 7's r4_set, and round 8 out of round 7 had its page 0 and its rules' page
        endif
        ld hl,(r0_stload+1)
        ld (X34_RTX_JSV),hl
        ld a,0C9h
        ld (X34_RTX_RET),a
        ld hl,X34_RTX_RET
        ld (r0_stload+1),hl
        ld hl,X30_vbi1          ; (vb_init without the soft reset: power-on's only, TM3B)
        call r4_f30
        ld hl,(X34_RTX_JSV)
        ld (r0_stload+1),hl
        pop af
        call map8
        ld a,M7_MAP
        ld (st_map),a           ; (the text's, rt_text)
        ld hl,ld_key            ; the loader's turns in the text's frames: r0_stkey, which FAR34's fl_key calls for a key
        ld (r0_stkey+1),hl      ; (RTX_KEY below RTX_END: one always left)
        ld hl,0
        ld (X34_RTX_KEY),hl
        inc hl
        ld (X34_RTX_END),hl
        call r4_text
        ld hl,X31_st_key
        ld (r0_stkey+1),hl
r4i1:   call ld_go              ; what is left of it (an attack's press ends the text early)
        jr z,r4i1
        call r4_pats            ; the layers' patterns, where T was
        ld hl,X34_fl_hook       ; map 2's shutters on
        call r4_f34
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
        ld a,4                  ; the front's mode 2: the next round (FAR34's fl_rs: st_carry, the energy and its maximum
        ld (X34_RTX_MODE),a     ; kept)
        ld hl,X34_fl_rs
        ld a,FAR34_BANK
        jp far_go

r4_off:                         ; the V9990's interrupts off, its flags cleared
        ld a,9
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        ret

r4_text:                        ; round 7's text typed on T (layer A's bitmap, lines 16-231: msx/v9k/v9text.asm), from the
        ld hl,X34_fl_tsn        ; VBL RTX_T0 + R4_TW + 1 on; the display off and map 5's pens back after it. T covers the
        call r4_f34             ; front's patterns, none of the store's rows
        ld hl,X34_fl_ton
        call r4_f34
        ld c,R4_TW
        ld hl,X34_fl_wait
        call r4_f34
        ld c,1
        ld hl,X34_fl_text
        call r4_f34
        ld hl,X34_fl_step       ; (its last VBL shown)
        call r4_f34
        ld hl,X34_fl_dofw       ; (EQ1) a whole frame of the V9990's with the display off before T's pens and scroll change
        call r4_f34
        ld hl,R4_NOKEY
        ld (X34_RTX_KEY),hl
        ld (X34_RTX_END),hl
        ld hl,X34_fl_treg
        jp r4_f34

r4_pats:                        ; the round's patterns from their segments (r7_pt): the walk's two layers', the boss's place's, his own
        ld hl,r7_pt
r7p1:   ld a,(hl)               ; (a segment; 0: the end)
        or a
        ret z
        push af
        inc hl
        ld b,(hl)               ; the KB
        inc hl
        push bc
        ld a,(hl)               ; the write address: A18-16, DE
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        call r4_wad
        pop bc
        ld e,(hl)               ; the first byte in page 1
        inc hl
        ld d,(hl)
        inc hl
        pop af
        push hl
        ex de,hl
        call r4po1
        pop hl
        jr r7p1
r4po1:  push bc                 ; A = a segment, B = the KB, HL -> them: through page 1, a KB a turn, the interrupts' state kept
        ld d,a
        ld a,i
        push af
        ld a,d
        di
        ld bc,V9_VRAM
        ld e,4
        call M4O1
        pop af
        jp po,r4po2
        ei
r4po2:  ld a,d
        pop bc
        djnz r4po1
        ret
        if V9R9                 ; (ot2b) round 9's (build/archive/ot3/format.md 4): the scenery's in two parts from 0 of layer B's half, its first 8 KB and the talk's
r7_pt:  db R4_BSEG, R9_S0_N/1024, 4             ; from line 1024 of layer A's half on (the top row's front, the letters); from 0 of layer A's as on round 8; behind
        dw 0, R4_WIN                            ; block 1's end the pod facing right (facing left the loader has made it: msx/v9k/v9load4.asm ldb)
        db R4_CSEG0, R9_S1_N/1024, 4
        dw R9_S0_N, R4_WIN
        db R4_BSEG, 8, 2
        dw 0, R4_WIN
        db R4_BSEG, R9_TLK_N/1024, 2
        dw 32*(N9_TALK-N9_AROW), R4_WIN+R9_S0_N
        db R4_FSEG0, V8_WLK_N/1024, 0
        dw 0, R4_WIN
        db R4_ASEG0, V8_RB0_N/1024, 0
        dw V8_WLK_N, R4_WIN
        db R4_ASEG1, 11, 0
        dw V8_WLK_N+V8_RB0_N, R4_WIN
        db R4_ASEG1, 4, 1
        dw 14*1024, R4_WIN+11*1024
        db R4_FSEG0, V8_RB2_N/1024, 1
        dw 18*1024, R4_WIN+V8_WLK_N
        db R4_CSEG0, R9_POD_N/1024, 1
        dw 32*(N9_RB0+N9_PODN+1+N9_RSKIP-2048), R4_WIN+R9_S1_N
        db 0
        if (32*(N9_RB0+N9_PODN+1+N9_RSKIP-2048) != 0E800h) | (N9_AROW != 4096) | (32*N9_AROWN != 8192) | (32*N9_SPATS > R9_S0_N+R9_S1_N) | (N9_TALK-N9_AROW < N9_AROWN)
        error "msx/v9k/v9map7.asm: round 9's patterns are not where r7_pt takes them"
        endif
        else
        if V9R8                 ; (oc2b) round 8's (build/archive/oc3/format.md 4, 5): the scenery's from 0 of layer B's half; from 0 of layer A's what
r7_pt:  db R4_BSEG, V8_SCN_N/1024, 4            ; the walk's names need (the beams, the spikes), and behind it block 0 of the big robots, 26 of its half
        dw 0, R4_WIN                            ; rows, the last nine 50 KB further on; the other blocks the loader has made (msx/v9k/v9load4.asm ldb)
        db R4_FSEG0, V8_WLK_N/1024, 0
        dw 0, R4_WIN
        db R4_ASEG0, V8_RB0_N/1024, 0
        dw V8_WLK_N, R4_WIN
        db R4_ASEG1, 11, 0
        dw V8_WLK_N+V8_RB0_N, R4_WIN
        db R4_ASEG1, 4, 1
        dw 14*1024, R4_WIN+11*1024
        db R4_FSEG0, V8_RB2_N/1024, 1
        dw 18*1024, R4_WIN+V8_WLK_N
        db 0
        if (V8_WLK_N != 2048) | (V8_RB0_N != 15*1024) | (V8_RB1_N != 15*1024) | (V8_RB2_N != 5*1024) | (V8_SCN_N & 1023)
        error "msx/v9k/v9map7.asm: round 8's patterns are not where r7_pt and ldb take them"
        endif
        else
r7_pt:  db R4_FSEG0, V4_FRO0_N/1024, 0          ; the front: layer A's patterns from 0
        dw 0, R4_WIN
        db R4_BSEG, V4_BAC0_N/1024, 4           ; the back: layer B's from 0
        dw 0, R4_WIN
        db R4_BSEG, V7_PLA_N/1024, 4            ; the boss's place: layer B's from N7B_FIRST
        dw 32*N7B_FIRST, R4_WIN+V7_PLA_O
        db R4_ASEG0, V7_BO0_N/1024, 0           ; the boss: layer A's from N7_BPAT0 and N7_BPAT1
        dw 32*N7_BPAT0, R4_WIN
        db R4_ASEG1, V7_BO1_N/1024, 3
        dw 32*(N7_BPAT1-6144), R4_WIN
        db R4_ASEG2, V7_BO2_N/1024, 3
        dw 32*(N7_BPAT1-6144)+V7_BO1_N, R4_WIN
        db 0
        if (V4_FRO0_N & 1023) | (V4_BAC0_N & 1023) | (V7_PLA_N & 1023) | (V7_BO0_N & 1023) | (V7_BO1_N & 1023) | (V7_BO2_N & 1023)
        error "msx/v9k/v9map7.asm: r4_pats sends whole KB"
        endif
        if (N7_BPAT1 < 6144) | (32*(N7_BPAT1-6144)+V7_BO1_N+V7_BO2_N > 0FE00h) | (32*N7_BPAT0+V7_BO0_N > 1C00h*4)
        error "msx/v9k/v9map7.asm: the boss's patterns meet the windows' D or the sprite table"
        endif
        endif
        endif
r4_wad: ld c,a                  ; the VRAM's write address A:DE, the run whole, the interrupts' state kept
        ld a,i
        ld a,c
        jp pe,r0_wadr           ; (on: with its DI and EI)
        jp r0_wadri

r4_d4i:                         ; (D4: the round's set-up done, page 0 on the BIOS) the text when D4's start owes it
        in a,(0A8h)             ; (RTX_MODE 8: FAR34's fl_d4s); by play it was typed before the restart
        push af
        or 3
        out (0A8h),a
        ld a,(X34_RTX_MODE)
        cp 8
        jr nz,r4d9
        xor a
        ld (X34_RTX_MODE),a
        ld a,(vbl_count)
        ld (X34_RTX_T0),a
        ld (X34_RTX_VT),a
        ld hl,R4_NOKEY
        ld (X34_RTX_KEY),hl
        ld (X34_RTX_END),hl
        call r4_text
        call r4_pats            ; what T took: the front's and the boss's patterns, the names, the rings' columns at the camera again
        di
        call r7_names
        if V9R8 = 0             ; (oc2b: no columns on map 6)
        ld hl,RING_F            ; (RING_B after it)
        ld b,128
r4d1:   ld (hl),0FFh
        inc hl
        djnz r4d1
        ld a,1
        ld (cq_more),a
        call r0_colsq
        call r0_colsw
        endif
        ei
r4d9:   pop af
        out (0A8h),a
        ret

r4_end:                         ; (FAR34's fl_go: the clear's text over, the display black; page 0 on its RAM, IM 2)
        if V9R9                 ; (ot2) round 9's: from FAR37's s4_e9, its last picture on the screen, the interrupts and the tune ($39) on. The arcade's ending
        di                      ; begins on that picture (its fade: step ote). Until it is here: black, and the game ends as it did after round 8
        ld a,8
        out (V9_SEL),a
        ld a,2
        out (V9_REG),a
        ld a,15
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld (v9_r15),a
        ei
        ld hl,X34_fl_v9fr       ; a whole frame of it before the bands' interrupts go off (docs/HW_V9990.md rule 15)
        call r4_f34
        di
        call r4_off
        ld a,2
        ld (V9_HOLD),a
        ei
        ld c,5                  ; layer A in the walk's bank, whosever it was (msx/v9k/v9pic8.asm m8_win)
        ld hl,m8_win53
        ld a,M7_FM
        call fx_far
        di                      ; page 0 on the renderer's own segment (FAR37's s4_seg8)
        ld a,R4_RSEG
        out (0FCh),a
        xor a
        ld (v9_ready),a
        ei
        ld a,MQ_STOP
        ld (mus_q),a
        else
        ld a,MQ_STOP            ; the arcade's $01 as the texts' black begins (round 4's: jy9)
        ld (mus_q),a
        ld hl,X34_fl_award      ; 50,000 (msx/far2.asm award_tab; fl_award gives st_map x 10,000), round 8's 60,000
        call r4_f34
        endif
        if V9R9 = 0
        ld hl,r4_in35           ; (oc2) round 8: its text, its set, its restart (this file once more, FAR50; never back); (ot2) round 9 the same (FAR54)
        if V9R8
        ld a,FAR54_BANK
        else
        ld a,FAR50_BANK
        endif
        jp far_go
        ds 23, 0                ; (the build's end stood here: what these rounds run of their banks stays at its place)
        else
        di                      ; the game ends here in this build
        call r4_off
        xor a                   ; no map's set is loaded for the next game: map 1's whole (msx/v9k/v9rset.asm v9_mapset)
        ld (v9_map),a
        ld (v9_stmap),a
        ld a,2
        ld (V9_HOLD),a
        ei                      ; (the sound meanwhile)
        ld hl,X34_m2_vpon       ; the front's lasting views, which the play overwrote
        call r4_f34
        ld hl,X34_m2_rec        ; the record's name entry or the front (never back)
        ld a,FAR34_BANK
        jp far_go
        endif

r4_set:                         ; (FAR30's mp_stm, page 0 on the renderer's RAM, map 5's sites written) map 5's page 0: the
        ld hl,0                 ; renderer's copied into segment R4_SEG, 2 KB a turn
        ld de,4000h
        ld b,8
r4s1:   push bc
        ld bc,0800h
        call m4_cp9
        pop bc
        djnz r4s1
        ld hl,r4_ovl            ; its pieces over it (msx/v9k/v9r4.asm)
        call m4_lay
        ld hl,m7_set49          ; the round's own objects' (msx/v9k/v9mach7.asm)
        ld a,M7_FM
        call fx_far
        if V9R8 = 0
        ld hl,FAR_AT            ; the boss's (msx/v9k/v9boss7.asm)
        ld a,FAR46_BANK
        call fx_far
        endif
        ld hl,r5_rulf           ; the rules' page (msx/v9k/v9gate7.asm)
        ld a,M7_FG
        call fx_far
        ld de,M4_GMAP1          ; the hit flash's tables (GT0: r4_grn's, when it is first asked for)
        ld b,GT1/256+40h
        call r4_gt
        ld de,M4_GMAP2
        ld b,GT2/256+40h
        call r4_gt
        ld de,M4_GMAP3
        ld b,GT3/256+40h
        call r4_gt
        ld hl,r4_ldi            ; the loader (msx/v9k/v9load4.asm)
        ld de,R4_LD
        ld bc,r4_lde-r4_ldi
        ldir
        ld hl,ld_main
        ld (R4_LDS-2),hl
        ld hl,(r0_stload+1)     ; its work left to a text's frames (r4_in, as it leaves the store's keys)?
        ld de,X34_RTX_RET
        or a
        sbc hl,de
        ld a,0FBh               ; (EI)
        jr z,r4s4
        ld a,i                  ; no: all of it now
        ld a,0
        jp po,r4s5
        ld a,0FBh
r4s5:   ld (ld_ei),a
r4s6:   call ld_go
        jr z,r4s6
        if V9R8                 ; (oc2b) the store's first key is an own cell: v9_mapset's next r0_stload does nothing (msx/v9k/v9load4.asm)
        ld hl,ld_unh
        ld (r0_stload+1),hl
        endif
        jp r4_pats
r4s4:   ld (ld_ei),a
        ret
r4_gt:  push bc                 ; DE = 16 pens: the table of a byte's two pens at page B of segment R4_SEG (through page 1)
        ld hl,R4_LDR
        call r4g1
        pop de
        ld e,l                  ; (0)
        ld bc,256
        jp m4_cp9
        if V9R9
r7_gt1: ld a,(X31_scn_cur)      ; (ot2b; msx/v9k/v9r4.asm m4_scn, a new scene, page 0 on R4_SEG) the hit flash's tables of the banks 1 and 3: from scene 2 on, the
        cp M7_SC0+2             ; top row with the city, the two men's skin and clothes stand there. Made again, and the green copies made with the old ones
        ld de,M7_GMAP1L         ; forgotten, only when the set changes
        ld bc,M7_GMAP3L
        jr nc,r7g3
        ld de,M4_GMAP1
        ld bc,M4_GMAP3
r7g3:   ld hl,2
        add hl,de
        ld a,(GT1+2)            ; (the pen 2's green tells which set is there: tests/test_ot2b.py)
        cp (hl)
        ret z
        push bc
        ld hl,GT1
        call r7_gtf
        pop de
        ld hl,GT3
        call r7_gtf
        jr r7g2
r7_gtf: push de                 ; DE = 16 pens, HL = a page: the table of a byte's two pens there, as r4g1's in a sixth of its time (0.4 ms for 2.3: the camera
        pop bc                  ; walks over the line meanwhile). BC = the pens
r7f1:   push bc
        ld a,l
        rrca
        rrca
        rrca
        rrca
        add a,c
        ld c,a
        jr nc,r7f2
        inc b
r7f2:   ld a,(bc)
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        pop bc
        push bc
        ld d,16
r7f3:   ld a,(bc)
        inc bc
        or e
        ld (hl),a
        inc l
        dec d
        jr nz,r7f3
        pop bc
        ld a,l
        or a
        jr nz,r7f1
        ret
        else
r7_gt1: ld de,M4_GMAP1          ; (msx/v9k/v9r4.asm m4_scn, a new scene, page 0 on R4_SEG) the hit flash's table of bank 1, where the last scene has
        ld a,(X31_scn_cur)      ; the robots' colours and the others the sniper's; the green copies made with the last table are forgotten
        if V9R8                 ; (round 8: all but the first)
        cp M7_SC0
        jr z,r7g1
        else
        cp M7_SC0+2
        jr nz,r7g1
        endif
        ld de,M7_GMAP1L
r7g1:   ld hl,GT1
        call r4g1
        endif
r7g2:   ld hl,GDIR
        ld de,GDIR+1
        ld bc,255
        ld (hl),0
        ldir
        ret
r4g1:   ld a,l                  ; DE = 16 pens, HL = a page: the table there
        rrca
        rrca
        rrca
        rrca
        call r4_gp
        add a,a
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,l
        call r4_gp
        or c
        ld (hl),a
        inc l
        jr nz,r4g1
        ret
        include "v9lay4.inc"
r4_gp:  push hl                 ; A = DE's entry A mod 16
        and 0Fh
        ld l,a
        ld h,0
        add hl,de
        ld a,(hl)
        pop hl
        ret
        if (R4_LDR | GT1 | GDIR) & 255
        error "msx/v9k/v9map7.asm: the hit flash's tables are built on a page"
        endif

r4_rs:                          ; (FAR35's r4_rs: the interrupts off, page 0 on V9_SEG) the round's set-up goes on in
        ld hl,2F00h             ; map 5's page 0: the renderer's state as v9b_rclr and v9s_round have made it,
        ld de,6F00h
        ld bc,1100h
        call m4_cp9
        ld hl,v9_mreq           ; the map's (MV),
        ld de,v9_mreq+4000h
        ld bc,MV_AT+MT_LEN9-v9_mreq
        call m4_cp9
        ld hl,OVL0              ; the set-up's routines (rs_copy)
        ld de,OVL0+4000h
        ld bc,M4_LE+60h-OVL0
        call m4_cp9
        ld hl,X34_fl_unhk       ; map 2's shutters' hooks off in the renderer's own page 0, where the next game starts (this
        call r4_f34             ; set-up comes back through its copy: RTX_R's, whose v9_round ends with FAR34's m2_rnd, m4_rnd)
        ld hl,r0_mul16
        ld de,r0_mul16+4000h
        ld bc,3
        call m4_cp9
        ld a,R4_SEG
        out (0FCh),a
        ld hl,KEYMAP            ; no cell in a slot (what lies past the last key is code: M7_R3)
        ld de,KEYMAP+1
        if V9R8                 ; (oc2b) in two runs: no record names the keys 176 to 1087, and page 0 has code and bytes there (msx/v9k/v9ram8.inc)
        ld bc,P4_KA1_N-1
        ld (hl),0
        ldir
        ld hl,KEYMAP+P4_KA2
        ld de,KEYMAP+P4_KA2+1
        ld bc,P4_NKEY-P4_KA2-1
        else
        ld bc,P4_NKEY-1
        endif
        ld (hl),0
        ldir
        if V9R8
        xor a                   ; no names wait
        ld (M8_NQ),a
        if (KEYMAP+P4_KA1_N != M4_HR) | (KEYMAP+P4_KA2 != M8_NQE) | (KEYMAP+P4_NKEY > G_RAM)
        error "msx/v9k/v9map7.asm: the hole in map 6's keys' map is not msx/v9k/v9ram8.inc's"
        endif
        else
        if KEYMAP+P4_NKEY > M7_R3
        error "msx/v9k/v9map7.asm: map 5's keys reach M7_R3 (msx/v9k/v9ram7.inc)"
        endif
        endif
        ld hl,M7_Q              ; the drawing's own bytes
        ld de,M7_Q+1
        ld bc,255
        ld (hl),0
        ldir
        ld hl,G_RAM             ; no hit flash, no green copy
        ld de,G_RAM+1
        ld bc,GT1-G_RAM-1
        ld (hl),0
        ldir
        ld hl,XS_BB
        ld de,XS_BB+1
        ld bc,V9R_AT-XS_BB-1
        ld (hl),0
        ldir
        ld hl,M4_VAR
        ld de,M4_VAR+1
        ld bc,M4_VAR_N-1
        ld (hl),0
        ldir
        ld hl,M2_LOW0           ; map 2's HUD's variables (the stretches', m2_hud's)
        ld de,M2_LOW0+1
        ld bc,X31_scn_check-M2_LOW0-1
        ld (hl),0
        ldir
        ld hl,R4_WM             ; the slots' copies: DY's high byte, the write mask
        ld (CMDB+14),hl
        ld hl,1536
        ld (CMDB+6),hl
        ld hl,0
        ld (CMDB+4),hl
        ld a,V7_NLOW4           ; the quick HUD's tables: this map's behind maps 4's and 3's, no stretch with a part 1; the windows' places
        ld (m4_nb),a            ; are round 4's (m4_wc, m4_ws 0)
        ld a,V7_LOWP2
        ld (m4_np2),a
        if V9R8                 ; (oc2b) but map 6's scenery stands where round 7's windows have theirs: the places of round 5's (msx/v9k/v9map5.asm r4_rs)
        ld hl,M8_WC
        ld (m4_wc),hl
        ld hl,M8_WS
        ld (m4_ws),hl
        endif
        ld a,0FFh
        ld (M2_STCUR),a
        ld (m4_gt0),a
        call r7_names
        call H4_RND
        ld hl,v9zero            ; entry 17 black until r4_rnd: v9_round's end shows it, the display off, for a line (R#15
        call r4_p17             ; 17: map 1's black, a dark red here)
        call m4_cam
        if V9R8                 ; (oc2b: no band on map 6)
        xor a
        else
        ld a,(M4_AR)            ; (a new life at the boss's place: his band from the first frame on)
        endif
        ld (lt_on),a
        jp m4_scn

r4_p17: ld a,14                 ; (the interrupts off) the palette's entry 17 from HL
        out (V9_SEL),a
        ld a,17*4
        out (V9_REG),a
        ld bc,3*256+V9_PALP
        otir
        ret
r4_rnd:                         ; (FAR34's m4_rnd: v9_round's end, the interrupts off; the backdrop is entry 0 again)
        ld hl,1*256+38          ; the police car's light: its second picture (an_phase 1) for the first 38 ticks (an_tick; msx/props.asm an_update),
        ld (an_tick),hl         ; after an_init's own (msx/gameinit_far.asm), as rounds 4 and 5
        ld a,(sh_8)
        push af
        ld a,(v9_hbank)
        call map8
        ld hl,08000h+V9_PAL+3*17
        call r4_p17
        pop af
        call map8
r4_tg:                          ; The V9958's tile cache keeps no books on this map, as on maps 4 and 3 (msx/v9k/v9map4.asm r4_tg says why):
        ld a,(ED_PH)            ; tc_get writes by the tiles that tc_tile names, and the boss's state lives in tc_slot (msx/boss5.asm
        or a                    ; B5O: from tc_slot+448). From the round's start tc_get returns at once; off this map its first call
        ret nz                  ; puts its own 3 bytes back (in the fight: on already). tc_tile is not filled with FFh here as there:
                                ; the crowd's slots lie in it (msx/ram.inc XS7_A), and no slot is held on this map (no motorcycle, no
                                ; flying drum: msx/bikevdp.asm bk_slot, the only other reader)
        ld a,(cpu_r8)
        or a
        ret z
        ld hl,r4_tgi
        ld de,X6_TG_AT
        ld bc,r4_tge-r4_tgi
        ldir
        ld hl,XS7_A             ; The crowd's memory zeroed once more: the set-up drew its first picture through tc_get after
        ld de,XS7_A+1           ; msx/v9k/v9gate5.asm r5_ram had zeroed it (its tiles' numbers in the first run's slots, ones in the
        ld bc,J7_END-XS7_A-1    ; third's: two enemies at (257, 257)). Nobody comes before the first tick
        ld (hl),0
        ldir
        ld hl,X6_TG_GO
        ld (tc_get+1),hl
        ld a,0C3h               ; (jp nn; the interrupts are off)
        ld (tc_get),a
        ret
r4_tgi: ld a,(st_map)           ; (msx/far6.asm tgi_img with this map's number)
        cp M7_MAP
        ret z
        ld a,i                  ; (P/V: the interrupts' state)
        di
        ld hl,tc_slot           ; (tc_get's own first instruction)
        ld (tc_get+1),hl
        ld a,021h
        ld (tc_get),a
        jp po,tc_get
        ei
        jp tc_get
r4_tge:
        if X6_TG_AT+r4_tge-r4_tgi > rs_s8
        error "msx/v9k/v9map7.asm: r4_tgi past robo_sprites' room (msx/far6.asm TG_AT)"
        endif
r4_names:                       ; (the interrupts off) both layers' names 0 (7C000h-7FFFFh: pattern 0, blank): LMMV over
        call r4_ce              ; layer B's space of P1's commands (msx/v9k/v9boot.asm vfc's: x 512 on, line 1920)
        ld a,32
        out (V9_SEL),a
        ld hl,r4_ncmd
        ld bc,21*256+V9_REG
        otir
        ret
r7_names:                       ; (the interrupts off) the names blank, then the boss's place's into layer B's first rows, which the walk never shows:
        if V9R8                 ; (oc2b) map 6 has no such place: the scenery's 64 rows by the camera (msx/v9k/v9mach7.asm m8_names)
        call r4_names
        call r4_ce
        ld hl,m8_names53
        if V9R9
        ld a,M9_FP              ; (ot2b) the ring of the shaft's rows, the fight's picture, the city, the front (msx/v9k/v9pic9.asm n9_names)
        else
        ld a,M7_FM
        endif
        jp fx_far
        else
        call r4_names           ; the switch is the scrolls' alone (msx/v9k/v9r4.asm m4_cam)
        call r4_ce
        ld a,(sh_8)
        push af
        ld a,V7M_BANK
        call map8
        ld hl,V7_PLACE_A
        ld de,0E000h+128*N7B_ROW        ; (V9_NT_B is its row 4)
        ld a,27
r7n1:   push af
        ld a,7
        call r0_wadri
        ld bc,64*256+V9_VRAM
        otir
        ex de,hl
        ld bc,128
        add hl,bc
        ex de,hl
        pop af
        dec a
        jr nz,r7n1
        pop af
        jp map8
        endif
r4_ce:  ld hl,X34_fl_ce
        jp r4_f34
r4_ncmd:
        dw 0,0, 512,1920, 256,128       ; SX, SY, DX, DY, NX, NY
        db 0, 0Ch                       ; ARG, LOP (the source)
        dw 0FF00h, 0, 0                 ; WM (layer B's half), FC (0), BC
        db 20h                          ; LMMV

r7t_lcl: call T5_09             ; (om4) a tick's call: page 0 on the picture's segment, then on the rules' again (msx/v9k/v9rul7.inc)
        call r4_lcl
        jp T5_15
r4_lcl: ld bc,0                 ; (om2b) the last picture shown first, as the closing waits for it itself (msx/v9k/v9shut4.asm s4_rdyw; capped):
r4lc1:  ld a,(v9_ready)         ; its blank (M7_VI) gives the boss's band its own dark grey in the windows' pen once more
        or a
        jr z,r4lc2
        djnz r4lc1
        dec c
        jr nz,r4lc1
r4lc2:
        if V9R8 = 0
        call M7_LTZ             ; then the band leaves that pen black (msx/v9k/v9mach7.asm)
        endif
        ld a,FAR37_BANK         ; (msx/cold_far.asm sd_life, on map 5: FAR35's r4t_lcl) a new life's closing (msx/v9k/v9shut4.asm sh_lcl)
        ld hl,FAR_AT+3
        jp fx_far

r4_none: ret

        include "v9r4.asm"      ; map 5's page 0
        include "v9load4.asm"   ; its loader
        include "v9pic4.asm"    ; the picture's parts in this bank
        include "v9hud4.asm"    ; the HUD by stretch
        if V9R9
        include "T9_M4_GMAP1.inc"
        include "T9_M7_GMAP1L.inc"
        include "T9_M4_GMAP2.inc"
        include "T9_M4_GMAP3.inc"
        include "T9_M7_GMAP3L.inc"
        else
        if V9R8
        include "T8_M4_GMAP1.inc"
        include "T8_M7_GMAP1L.inc"
        include "T8_M4_GMAP2.inc"
        include "T8_M4_GMAP3.inc"
        else
        include "T7_M4_GMAP1.inc"       ; the hit flash's pens by the piece's bank (r4_set: GT1-GT3; bank 1's in the last scene: r7_gt1)
        include "T7_M7_GMAP1L.inc"
        include "T7_M4_GMAP2.inc"
        include "T7_M4_GMAP3.inc"
        endif
        endif
r4_x:                           ; FAR45's end
