; msx/ramx.asm: the code overlay of maps 2-7, run from MAPRAM at RAMX_AT up to RAMX_END (msx/equ.inc;
; docs/F5_DESIGN.md 1.3). tools/mkrom.py (--ramx) assembles it after msx/game.asm with that build's
; labels (main_labels.inc) into RAM2's bank at RAMX_SRC, after RAM3's room; x_game_init
; (msx/gameinit_far.asm) copies it to RAMX_AT at the start of every map but 1. In map 1 MAPRAM holds
; the map's words there: the fixed code calls in only behind a test of a byte outside MAPRAM (DR_MIR,
; which only maps 2-7 set). Its entry points are the jump table below, in the order msx/equ.inc names
; them (mkrom checks: j_NAME at NAME). The hot code of maps 2-7 goes here, not into the fixed code.

        include "main_labels.inc"

        org RAMX_AT
j_outm32:    jp x_outm32
j_en2_rec:   jp x_en2_rec
        if V9K
j_xs_loop2:  jp x_xs_loop2
j_xs_turn2:  jp x_xs_turn2
j_tk_now:    jp x_tk_now
j_sm2x:      jp x_sm2x          ; (m2h2, b16) msx/shots.asm's maps 2-7 bounds (sm_m27)
        if (j_xs_loop2-xs_loop2) | (j_xs_turn2-xs_turn2) | (j_tk_now-tk_now) | (j_sm2x-sm2x)
        error "msx/ramx.asm: m2h's entries not at msx/ram.inc's xs_loop2, xs_turn2, tk_now, sm2x"
        endif

; --- (m2h) map 2's crowd slots and its hostage pairs without the MSX2 edition's caps (docs/V9990_MAP2_PLAN.md T3, its m2h
; section; msx/ram.inc XS_N2T, H2_BLK, PS_X, h_rec2, tk_new). In this edition the V9958's mirrored uploads (outm32) and
; EN2's search (en2_rec) never run (msx/frame.asm picture returns before robo_sprites, msx/budget.asm en_prep at once):
; their room holds this code. Map 1 never runs it (its words lie in MAPRAM here).
x_outm32:
x_en2_rec:
        ret
x_xs_loop2:                     ; (msx/enemies.asm eu_xs, map 2) the crowd slots as map 1's loop (eux2-eux4), XS_N2 at
        ld hl,XS_B2             ; XS_B2 then XS_N2B at XS_BB; a free one takes its record at once (x_xs_turn2)
        ld (xs_ptr),hl
        ld a,XS_S
        ld (cur_slot),a
xl2a:
xl2_p:  call pump               ; (an entry point the logic calls, as map 1's loop does: tools/renderlint.py FIX; jy5: on
                                ; map 4 a call of x_hit_s: msx/v9k/v9gate4.asm r4_ram, in this RAM copy)
        call sl_in
        ld a,(en_on)
        or a
        call z,x_xs_turn2
        ld hl,en_flash
        ld a,(hl)
        or a
        jr z,xl2b
        dec (hl)
xl2b:
        xor a
        ld (en_close),a
        ld (en_hid),a
        call en_wait
        call z,xs_step          ; (msx/game.asm: a passenger's way out of the van, else en_step)
        ld a,(en_close)
        ld hl,close_any
        or (hl)
        ld (hl),a
        call sl_out
        ld a,(en_on)            ; (a passenger's mark goes with it: msx/van.asm vue_x)
        or a
        jr nz,xl2e
        call xs_psp             ; (A is the mark's address here: 0 written)
        ld (hl),0
xl2e:
        ld hl,(xs_ptr)
        ld de,SL_LEN
        add hl,de
        ld a,(cur_slot)
        cp XS_S+XS_N2-1
        jr nz,xl2c
        ld hl,XS_BB
xl2c:
        ld (xs_ptr),hl
        ld hl,cur_slot
        inc (hl)
        ld a,XS_S+XS_N2T
        cp (hl)
        jr nz,xl2a
xl2_e:  jp rp_tick              ; (jy5: on map 4 a jp x_hit_e)
x_sm2x:                         ; (m2h2, b16: msx/shots.asm sm_m27, IX -> a shot, maps 2-7) FAR6's x_sm_two: C off the
        ld a,FAR6_BANK          ; screen (freed), NZ on it (on to the ground's test); Z NC maps 3-7: their bounds as before
        ld hl,sm_two6
        call fx_far
        jp c,sm_kill
        jp nz,sm_gnd
        ld l,(ix+2)
        jp sm_m27+3
x_xs_turn2:                     ; (x_xs_loop2; msx/enemies.asm xs_turn on map 2) a free crowd slot: the street queue's
        ld a,(r_state)          ; head of any type but the taker $03 (the street slot's: x_tk_now), the van's children
        cp 5                    ; too, else the head of the queue up high (as map 1's xs_up, K4j): the arcade's first
        ret z                   ; free object of 30 (obj_spawn $2822). None at the stage's end (sp_turn's rule)
        ld c,0
        call spq_of
        ld a,(hl)
        or a
        jr z,xt2u
        inc hl
        ld e,(hl)
        inc hl
        ld d,0
        add hl,de
        ld a,(hl)               ; the head's record
        push af
        and 07Fh
        call sp_rec
        pop bc                  ; (B = the record)
        ld a,(ix+0)
        cp 003h
        jr z,xt2u
        push bc
        ld c,0
        call spt_q
        pop bc
        ld a,(en_on)
        or a
        jr z,xt2u
        ld a,b                  ; a passenger (records VC_R1 + 2 on, msx/van.asm): marked while it holds the slot, its
        cp 70                   ; way out's ticks with it (msx/enemies.asm vb_spawn's VN_WO, for this slot only:
        ret c                   ; msx/game.asm xs_step)
        call xs_psp
        ld a,(VN_WO)
        or 080h
        ld (hl),a
        xor a
        ld (VN_WO),a
        ret
xt2u:
        ld c,1
        jp spt_q
x_tk_now:                       ; (msx/drum6.asm tyq_m2, map 2: a taker's record come into view, sp_idx past it, the
        xor a                   ; street slot freed for him) he is made there now, carry back to the spawner; his hostage
        ld (cur_slot),a
        ld a,(sp_idx)
        dec a
        call en_spawn
        ld hl,en_on
        ld de,sl_blk
        call slc_end-2*SL_LEN   ; (after his first tick, x_h_step: the same tick, as the arcade's pair)
        scf
        ret
        else

; --- a mirrored pattern (F5a a4, docs/F5_DESIGN.md 2.2): DE -> a pool entry's 32 pattern bytes at
; A000h (en_upload's pool_src_e; the VRAM address set): bytes 0-15 are the left column's 16 lines,
; 16-31 the right's. Sent as bitrev(16-31), then bitrev(0-15): the right column mirrored becomes the
; left. Each 16-byte half lies within one 256-byte page (a pool entry's place is a multiple of 16:
; ENE's 48-byte entries from a bank's start, EN2's tight pool), so the source steps with INC E. 38 T a
; byte (outi32: 18). AF, DE, HL changed.
x_outm32:
        push de
        ld hl,16
        add hl,de
        ex de,hl                ; DE -> bytes 16-31
        ld h,BITREV/256
        call om16               ; the right column, mirrored: the new left
        pop de                  ; bytes 0-15: the new right
om16:
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ld a,(de)
        inc e
        ld l,a
        ld a,(hl)
        out (VDP_DATA),a
        ret

; --- en_rec's search in EN2 (F5a a5, docs/F5_DESIGN.md 2.3; tools/sprblob.py en2_find is its model):
; the working slot's picture (en_type, en_pal +$13, en_f1e +$1E, en_frame, en_face) among its type's
; entries (ty_ix at 8000h, then 7 bytes each from 8044h: type, pal, gun, flags, frames, first id; the
; list ends at another type's entry or FFh): the first whose pal is FFh or +$13, and whose gun is 0, or
; 2 with +$1E 2 and frame - 1 < its frames. Its id: first + frame - 1 with one facing stored (DR_MIR =
; the facing xor the stored one), first + 2 (frame - 1) + the facing with both. Then as ENE's: the
; record (the index at 8000h + the word at 8040h, 3 bytes an id: bank from ene_b, offset) at 8000h,
; DR_BANK, B = n, HL -> m; B = 0 when the type has no picture. IY -> the draw block.
x_en2_rec:
        ld a,(ene_b)
        call map8
        ld hl,(en_type)         ; (L: the type)
        ld h,080h
        ld a,(hl)               ; ty_ix: its first entry
        cp 0FFh
        jr z,e2_none
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        or a
        sbc hl,de               ; 7 k
        ld de,08044h
        add hl,de               ; -> its entry
        ld a,(en_type)
        ld c,a
e2_next:
        ld a,(hl)
        cp c
        jr nz,e2_none           ; (another type's entry, or the end mark FFh)
        inc hl
        ld a,(hl)               ; pal
        inc a
        jr z,e2_pal             ; (FFh: any)
        dec a
        ld b,a
        ld a,(en_pal)
        cp b
        jr nz,e2_skip
e2_pal:
        inc hl
        ld a,(hl)               ; gun
        or a
        jr z,e2_hit
        ld a,(en_f1e)
        cp 2
        jr nz,e2_skip2
        inc hl
        inc hl
        ld a,(en_frame)
        dec a
        cp (hl)                 ; frame - 1 < its frames
        dec hl
        dec hl
        jr c,e2_hit
e2_skip2:
        dec hl
e2_skip:
        ld de,6                 ; (from its pal: the next entry)
        add hl,de
        jr e2_next
e2_none:
        ld b,0
        ret
e2_hit:                         ; HL -> its gun byte
        inc hl
        ld b,(hl)               ; flags
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its first id
        ld a,(en_frame)
        dec a
        ld l,a
        ld h,0
        ld a,(en_face)
        and 1
        bit 0,b
        jr nz,e2_one
        add hl,hl               ; both facings: first + 2 (frame - 1) + the facing
        add a,l
        ld l,a
        xor a                   ; (DR_MIR clear)
        jr e2_id
e2_one:
        srl b                   ; one facing: first + frame - 1; mirrored when the facing is not the
        xor b                   ; stored one (flags bit 1)
        and 1
        rrca                    ; (bit 7: DR_MIR's in the word's high byte)
e2_id:
        add hl,de               ; the id
        ld (iy+DR_PIC),l
        or h
        ld (iy+DR_PIC+1),a
        ld e,l
        ld d,h
        add hl,hl
        add hl,de               ; 3 id
        ld de,(08040h)
        add hl,de
        ld de,08000h
        add hl,de               ; -> its index entry
        ld a,(ene_b)
        add a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        call map8               ; its record's bank
        ld (iy+DR_BANK),a
        ld hl,08000h
        add hl,de
        ld b,(hl)
        inc hl                  ; -> m
        ret

        endif
        if V9K
x_h_step:                       ; (m2h) the slots H after the street slot's step, each by its byte (h_rec: H_BLK, h_rec2:
        ld a,7                  ; H2_BLK): her record + 1 waits for her taker's first tick in the street slot (tk_new,
        ld (cur_slot),a         ; msx/far6.asm tk_first), then FFh while she runs; h_on stays 0 (b2: the street slot takes
        ld hl,h_rec             ; enemies while she runs). A second pair still running then moves into H_BLK, whose byte
        ld de,H_BLK             ; keeps this step called (msx/enemies.asm en_update: h_on or h_rec)
        call hx_one
        ld hl,h_rec2
        ld de,H2_BLK
        call hx_one
        xor a
        ld (tk_new),a
        ld hl,h_rec
        or (hl)
        jr nz,hx_out
        ld a,(h_rec2)
        or a
        jr z,hx_out
        ld (hl),a
        xor a
        ld (h_rec2),a
        ld hl,H2_BLK
        ld de,H_BLK
        call slc_end-2*SL_LEN
hx_out:
        xor a
        ld (cur_slot),a
        ret
hx_one:                         ; HL -> her byte, DE -> her block
        ld a,(hl)
        or a
        ret z
        inc a
        jr z,hx_run
        ld a,(tk_new)           ; (to come: her taker in his first ticks in the street slot, alive)
        or a
        ret z
        ld a,(sl_blk)
        or a
        ret z
        ld a,(sl_blk+en_type-en_on)
        cp 003h
        ret nz
        ld a,(sl_blk+en_dead-en_on)
        or a
        ret nz
        ld (tk_new),a           ; (one hostage a taker)
        ld a,(hl)
        ld (hl),0FFh
        dec a
        push de
        push hl
        call en_spawn
        pop hl
        pop de
        jr hx_go
hx_run:
        push de
        push hl
        ex de,hl
        ld de,en_on
        call slc_end-2*SL_LEN
        ld hl,en_flash
        ld a,(hl)
        or a
        jr z,hx_r1
        dec (hl)
hx_r1:
        pop hl
        pop de
hx_go:
        push hl
        push de
        xor a
        ld (en_close),a
        ld (en_hid),a
        call en_wait
        call z,en_step
        ld a,(en_close)
        ld hl,close_any
        or (hl)
        ld (hl),a
        pop de                  ; (as before; e_m0 stays 0: en_prep returns at once in this edition, msx/budget.asm)
        ld (db_own0),de
        ld hl,en_on
        call slc_end-2*SL_LEN
        pop hl
        ld a,(en_on)
        or a
        ret nz
        ld (hl),a               ; (she is gone)
        ret
        else
; --- the hostage's slot H (F5's b2; docs/F5_DESIGN.md 7.1): en_update calls it after the street slot's
; step while h_on or h_rec is set (maps 2-7 only: the type bank's msx/far6.asm sets them). With h_rec her
; record is spawned once the street slot holds a live $03, her taker come this tick or before (the
; arcade spawns both at one trigger: she runs after him in the tick); then her step as a slot's (cur_slot
; 7), her sprites through the street slot's draw block while he is drawn by the VDP (its DR_ON 0; db_ptr
; gives slot 7 that block, db_own0 her block for the budget and tools/checkframe.py), her block back
; into H_BLK and h_on her en_on.
x_h_step:
        ld a,7
        ld (cur_slot),a
        ld a,(h_on)
        or a
        jr nz,hx_run
        ld a,(sl_blk)           ; (her taker in the street slot: spawned with him, her record + 1 in h_rec)
        or a
        jr z,hx_out
        ld a,(sl_blk+en_type-en_on)
        cp 003h
        jr nz,hx_out
        ld a,(sl_blk+en_dead-en_on)
        or a
        jr nz,hx_out
        ld a,(h_rec)
        dec a
        call en_spawn           ; (the working block: free after the street slot's sl_out)
        xor a
        ld (h_rec),a
        jr hx_go
hx_run:
        ld hl,H_BLK
        ld de,en_on
        call slc_end-2*SL_LEN
        ld a,(en_flash)         ; a hit's flash ticks
        or a
        jr z,hx_go
        dec a
        ld (en_flash),a
hx_go:
        xor a
        ld (en_close),a
        ld (en_hid),a
        call en_wait
        call z,en_step
        ld a,(en_close)
        ld hl,close_any
        or (hl)
        ld (hl),a
        ld a,(db_blk+DR_ON)     ; (the street slot's block: free while her taker is drawn by the VDP)
        or a
        jr nz,hx1
        call en_prep
        ld a,(e_m)
        ld (e_m0),a
        ld hl,H_BLK
        ld (db_own0),hl
hx1:
        ld de,H_BLK
        ld hl,en_on
        call slc_end-2*SL_LEN
        ld a,(H_BLK)
        ld (h_on),a
hx_out:
        xor a
        ld (cur_slot),a
        ret
        endif

; (h_step's entry at the overlay's last 3 bytes, RAMX_END - 3: an entry added to the table above would
; move every label after it, and the same-logic check names map 1's words in MAPRAM by them)
        ds q_dat-$, 0
        if V9K                  ; (jy5) q_dat's 60 bytes are code's here: none of F7j's rules runs (below)
; (jy5) map 4 alone, from here to q_dat's end: x_xs_loop2's places xl2_p and xl2_e changed by msx/v9k/v9gate4.asm r4_ram;
; map 2 runs the loop above with test ROM 54's bytes at test ROM 54's places (tests/test_jy5.py): a picture a little later
; changes what its gate decides
x_hit_s:                        ; (xl2_p) the marks of weapons 2 and 3 by slot: sh_hit's bytes hold 8 slots, w2_bit's bit is
        ld a,(cur_slot)         ; the slot mod 8. Before slot 8 its bytes change places with J4_HIT's first three, before
        and 7                   ; slot 16 with the second; after slot 22 back, in the other order
        call z,x_hit_sw
        jp pump
x_hit_e:                        ; (xl2_e) sh_hit the first slots' again
        call x_hit_sw
        jp rp_tick
x_hit_sw:
        ld a,(cur_slot)
        ld hl,J4_HIT
        cp XS_S+8
        jr c,xhs0               ; (slot 8)
        ld l,(J4_HIT+NSHOTS)&255
        jr z,xhs0               ; (slot 16)
        call xhs0               ; (the end)
        ld l,J4_HIT&255
xhs0:
        ld de,sh_hit
        ld b,NSHOTS
xhs1:
        ld c,(hl)
        ld a,(de)
        ld (hl),a
        ld a,c
        ld (de),a
        inc hl
        inc de
        djnz xhs1
        ret
        if ((J4_HIT&255)+2*NSHOTS > 256) | (XS_S-8)
        error "msx/ramx.asm: J4_HIT across a page, or XS_S not 8 (x_hit_sw)"
        endif
        ds qx_push-$, 0
        else
        ds qx_push-q_dat, 0     ; (F7j) map 4's queues' state (msx/ram.inc q_dat: zero at each map's start)
        endif
        if V9K
x_qx_push:                      ; (jy5) none of F7j's rules in this edition: map 4's records queue and come as map 2's (the
        ret                     ; crowd slots, the gate's places apart: msx/v9k/v9gate.asm v9g_full), in the arcade's order;
        ds qx_turn-$, 0         ; nobody parked, no one street slot and one up high
x_qx_turn:
        ret
        ds f10c-$, 0
        else
x_qx_push:                      ; (F7j; msx/enemies.asm's spawner, map 4) its push in FAR10 (msx/far10.asm x_q_push10),
        pop af                  ; then the next record
        ld a,q_push10&255
        call f10c
        jp spawner
x_qx_turn:                      ; (F7j; msx/enemies.asm sp_turn, map 4's street slot free) FAR10's x_q_turn10: carry,
        ld a,q_turn10&255       ; record B now (DE = cam_x, its own place); Z, the slot holds its parked actor again
        call f10c               ; (sp_turn returns); else the queue as before
        jr c,qxt1
        ret nz
        pop af
        ret
qxt1:
        pop af
        jp spt_rec
        endif
        if (x_qx_push-qx_push) | (x_qx_turn-qx_turn)
        error "msx/ramx.asm: qx_push or qx_turn not at msx/equ.inc's"
        endif
j_f10c:                         ; (F7c) FAR10's entries from FAR6 (the rifle sniper's states): A = the entry's low
        ld (f10_j+1),a          ; byte in FAR10's table; run there with BC, DE, HL as given, then the caller's bank
        ld a,(sh_a)             ; at A000h back (A and F as it leaves them)
        ld (f10_b+1),a
        ld a,FAR10_BANK         ; (F7t2a: msx/far10.asm x_prs10 patches this operand, + 10, and f10_b's, + 19)
        call mapa
f10_j:  call FAR_AT
        push af
f10_b:  ld a,0
        call mapa
        pop af
        ret
        if $-RAMX_END+3
        error "msx/ramx.asm: j_f10c is not 25 bytes before h_step (msx/equ.inc f10c)"
        endif
        if (f10_j-4-j_f10c-10) | (f10_b+1-j_f10c-19)
        error "msx/ramx.asm: j_f10c's bank and return operands not at + 10 and + 19 (msx/far10.asm x_prs10)"
        endif
j_h_step:    jp x_h_step
x_end:

; --- the overlay's second part, RAMX_END to RAMX2_END (F5's b4b): maps 2-7's solids (msx/solids.asm, FAR6,
; docs/F5_DESIGN.md 7.3). Map 1's words lie here too: tools/gate/mask_logic.txt masks @MAPRAM+1280..MAPRAM+1791.
j_sd_hook:   jp x_sd_hook       ; (map_word's end) a solid's cell: its tile
j_sd_in:     jp x_sd_in         ; (gnd_probe, pg_cell: a 0 cell) a solid's ground box
j_sd_fw:     jp x_sd_fw         ; (msx/solids.asm sd_feed) fo_where, in FAR5
j_sdc_tick:                     ; RAM2's jump table's entries in maps 2-7 (x_game_init): cr_tick, cr_feed and
        ld a,sd_tick6&255       ; cr_wallj run msx/solids.asm's (FAR6), the caller's bank at A000h back
        jr sdc
j_sdc_feed:
        ld a,sd_feed6&255
        jr sdc
j_sdc_w2:                       ; (shot_new, weapon 2)
        ld a,sd_w2new6&255
        jr sdc
j_sdc_w2d:                      ; (rs_shots' end, w2_on) weapon 2's shot's two sprites (F5's b4c)
        ld a,sd_w2d6&255
        jr sdc
j_sdc_wallj:
        ld a,sd_wallj6&255
sdc:                            ; A = the entry's low byte in FAR6's table (sd_tick6's page): run there with
        ld (sdc_j+1),a          ; BC, DE, HL as given; A and F back as it leaves them, A000h as it was
        ld a,(sh_a)
        ld (sdc_b+1),a
sdc_a:  ld a,FAR6_BANK          ; (jy5: FAR40's on map 4, here and at x_sm2x and sdfw_a: msx/v9k/v9gate4.asm r4_ram)
        call mapa
sdc_j:  call sd_tick6
        push af
sdc_b:  ld a,0
        call mapa
        pop af
        ret
        if (sd_tick6/256-sd_feed6/256) | (sd_tick6/256-sd_wallj6/256) | (sd_tick6/256-sd_w2new6/256) | (sd_tick6/256-sd_w2d6/256) | (((PAL_RAM+SDR_RIX)&255)+96 > 256)
        error "msx/ramx.asm sdc: FAR6's solids entries on two pages"
        endif

x_sd_fw:                        ; (FAR6's sd_feed, IX -> a strip, A the side) fo_where with FAR5 at A000h, then
        push af                 ; FAR6 back
        ld a,FAR18_BANK
        call mapa
        pop af
        call fo_where18
        push af
sdfw_a: ld a,FAR6_BANK
        call mapa
        pop af
        ret

        if V9K
        if (xl2_p-X4_X1) | (xl2_e-X4_X2) | (xl2e-X4_X3) | (x_hit_s-X4_HS) | (x_hit_e-X4_HE) | (x_sm2x-X4_B1) | (sdc_a-X4_B2) | (sdfw_a-X4_B3)
        error "msx/ramx.asm: map 4's places or entries not at msx/ram.inc's X4_"
        endif
        endif
x_sd_hook:                      ; (map_word's end, maps 2-7) DE = a cell's word, BC = its column x 2, mw_row its
        ld a,(mw_row)           ; row: where a solid's cell lies there, its tile by the states its objects
        add a,(PAL_RAM+SDR_RIX)&255     ; take in the map's words (SO_MP) in DE's bits 0-8, its ground bits
        ld (sdh_r+1),a          ; kept. BC, HL kept (here, not on the stack: map_word's deepest callers
sdh_r:  ld a,(PAL_RAM+SDR_RIX)  ; reach F334h on the C-BIOS MSX2). A row without one: back at once
        inc a
        ret z
        dec a
        ld (sdh_bc+1),bc
        ld (sdh_hl+1),hl
        ld (sdh_de+1),de
        ld l,a                  ; HL = sd_cell + 12 x the cell
        ld h,0
        add hl,hl
        add hl,hl
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        ld de,(sd_cell)
        add hl,de
        ld a,(sh_8)
        ld (sdh_8+1),a
        ld a,(sd_bank)
        call map8
        srl c                   ; C = the column
        ld a,(mw_row)
        ld b,a
sdh1:                           ; (the row's cells by column: one past the column, or of the next row, ends it)
        inc hl
        ld a,(hl)               ; its row
        cp b
        jr nz,sdh_none
        dec hl
        ld a,(hl)
        cp c
        jr z,sdh_hit0
        jr nc,sdh_none
        ld de,12
        add hl,de
        jr sdh1
sdh_hit0:
        inc hl
sdh_hit:
        inc hl
        ld a,(hl)               ; k1
        inc hl
        call sd_mp
        ld c,a                  ; C = k1's state
        ld a,(hl)               ; k2: FFh none, 80h + i a bar's cell i
        inc hl
        cp 0FFh
        jr z,sdh_one
        bit 6,a                 ; (F10b) 40h + a fixed fighter (msx/far23.asm): its tile by msx/scroll.asm sdh_ff (this
        call nz,sdh_ff          ; overlay has no room)
        jr nz,sdh_g
        bit 7,a
        jr z,sdh_two
        and 07Fh                ; a bar's cell i, f its frame: f <= i its background, f = i + 1 its foot,
        ld b,a                  ; else its shaft (F10b4: f - i clamped to 0-2, 4 bytes less)
        ld a,c
        sub b
        jr nc,sdh_bp
        xor a
sdh_bp:
        cp 2
        jr c,sdh_t
        ld a,2
        jr sdh_t
sdh_two:                        ; two objects: none 0, k1 1, k2 2, both 3
        call sd_mp
        neg                     ; (F10b: 2 bytes less) k2 present: 2
        sbc a,a
        and 2
sdh_k1:
        inc c
        dec c
        jr z,sdh_t
        inc a
        jr sdh_t
sdh_one:                        ; one object: its state, absent 0, present 1 (F7t1: the animated scenery's frame,
        ld a,c                  ; 0-3)
sdh_t:
        add a,a                 ; its tile
        ld e,a
        ld d,0
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = the tile
sdh_g:
        ld a,(sdh_de+2)         ; (the word as read: its ground bits)
        and 0FEh
        or d
        ld d,a
        jr sdh_b8
sdh_none:
sdh_de: ld de,0
sdh_b8:
sdh_8:  ld a,0
        call map8
sdh_out:
sdh_bc: ld bc,0
sdh_hl: ld hl,0
        ret

sd_mp:                          ; A = an object: A = its SO_MP (HL, BC kept; DE spent)
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,PAL_RAM+SDR_OBJ+SO_MP
        add hl,de
        ld a,(hl)
        pop hl
        ret

x_sd_in:                        ; (gnd_probe, pg_cell: a 0 cell, maps 2-7) HL = x, DE = y: Z when a solid's
        ld a,(cr_jk+1)          ; ground box holds the point (ground_probe's $181, $281: a crate, a drum, a
        or a                    ; bar, by its state), A = the object; NZ none. BC, DE, HL, IX kept (here, not
        jr nz,sdi0              ; on the stack: its callers are the deepest, F334h on the C-BIOS MSX2)
        inc a
        ret
sdi0:
        ld a,d                  ; its row, (y - 256) / 16: the objects whose box meets it (none: back at once,
        dec a                   ; HL, BC, DE as they were)
        cp 6
        jr nc,sdi_nz
        ld (sdi_rhl+1),hl
        ld l,e
        rlca
        rlca
        rlca
        rlca                    ; A = (y - 256) / 256 x 16 (under 96)
        srl l
        srl l
        srl l
        srl l
        add a,l
        add a,a
        add a,(PAL_RAM+SDR_MSK)&255
        ld l,a
        ld a,(PAL_RAM+SDR_MSK)/256
        adc a,0
        ld h,a
        ld a,(hl)
        inc hl
        or (hl)
        jr nz,sdi0b
        ld hl,(sdi_rhl+1)
sdi_nz:
        or 1
        ret
sdi0b:
        ld (sdi_rbc+1),bc
        ld c,(hl)
        dec hl
        ld b,c
        ld c,(hl)               ; BC: the objects whose box meets the row
        ld hl,(sdi_rhl+1)
        ld (sdi_rde+1),de       ; (the point: sdi_rhl's and sdi_rde's operands)
sdi0c:  ld (sdi_rix+2),ix
        ld ix,PAL_RAM+SDR_OBJ-SO_LEN
        ld a,0FFh
        ld (sdi_k+1),a
sdi1:
        ld a,b
        or c
        jp z,sdi_none
        ld de,SO_LEN            ; (F7s1: the next set bit found in registers, 47 T a clear bit against
        ld a,(sdi_k+1)          ; 92: BC is not 0, so a set bit ends the walk)
sdi1z:
        add ix,de
        inc a
        srl b
        rr c
        jr nc,sdi1z
        ld (sdi_k+1),a          ; its state
        ld hl,H_BLK+SDO_ST
        add a,l
        ld l,a
        ld a,(hl)
        or a
        jr z,sdi1
        ld (sdi_f+1),a          ; (its state)
        ld a,(ix+SO_KIND)
        cp 1
        jr z,sdi1               ; (a pickup: none)
        ld e,(ix+SO_GW)         ; x - w <= x' < x + w (first: most points lie far across)
        ld d,0
        ld l,(ix+SO_X)
        ld h,(ix+SO_X+1)
        ex de,hl
        or a
        sbc hl,de               ; w - x
        ex de,hl
        ld hl,(sdi_rhl+1)
        add hl,de               ; x' - x + w
        ld a,h
        or a
        jr nz,sdi1
        ld a,(ix+SO_GW)
sdi_x2: add a,a                 ; (oc4: these three bytes and sdi_y2's are a call on map 6: X8_SDX, X8_SDY)
        ld e,a
        ld a,l
        cp e
        jr nc,sdi1
        ld a,(ix+SO_KIND)
        cp 2
        ld e,(ix+SO_GH)
        ld l,(ix+SO_Y)
        ld h,(ix+SO_Y+1)
        jr nz,sdb1              ; (F7t2a2: every kind's box but a bar's; was jr c: kind 4, a press, as a crate's)
sdi_f:  ld a,0                  ; a bar in frame k: (0, -56 + 8k, 8, 8k): y - 56 < y' <= y - 56 + 16k
        add a,a
        add a,a
        add a,a
        ld e,a                  ; E = 8k
        ld a,l
        add a,e
        ld l,a
        jr nc,sdb0
        inc h
sdb0:
        push bc
        ld bc,-56
        add hl,bc               ; HL = its centre's y
        pop bc
sdb1:                           ; HL = the centre's y, E = the half height: y - h < y' <= y + h
        ld a,e
        ld (sdi_h+1),a
        ex de,hl
        ld hl,(sdi_rde+1)
        or a
        sbc hl,de               ; y' - y
sdi_h:  ld de,0
        add hl,de
sdi_y2: dec hl                  ; y' - (y - h) - 1 < 2h
        ld a,h
        or a
        jp nz,sdi1
        ld a,e
        add a,a
        ld d,a
        ld a,l
        cp d
        jp nc,sdi1
        ld a,(sdi_k+1)
        cp a                    ; (Z)
        jr sdi_out
sdi_none:
        or 1
sdi_out:
sdi_rbc: ld bc,0
sdi_rde: ld de,0
sdi_rhl: ld hl,0
sdi_rix: ld ix,0
        ret
sdi_k:  ld a,0                  ; (the object's index, its operand)
        if V9K
        if (sdi_x2-X8_SDX) | (sdi_y2-X8_SDY)
        error "msx/ramx.asm: x_sd_in's places not at msx/equ.inc's X8_SD"
        endif
        if (sdi0b-X4_SDI) | (sdi0c-X4_SDC) | (sdi_rbc+1-X4_SDB) | (sdi_rde+1-X4_SDD) | (sdi_rhl+1-X4_SDH)
        error "msx/ramx.asm: x_sd_in's places not at msx/equ.inc's X4_SD"
        endif
        endif

        ds RAMX2_END-21-$, 0    ; (F7t1: 5 bytes; F7t1c: 4; F5x: 0; F10b: 0) (msx/equ.inc: sd_mrq, sd_jt, sd_mst, sd_mo, sd_rb,
        ds 21, 0                ; sd_wv, sd_tix, sd_thl, sd_tbc, sd_k1s, sd_s8, mw_row, sd_bank, sd_cell, sd_nc, gp_y)
x2_end:
