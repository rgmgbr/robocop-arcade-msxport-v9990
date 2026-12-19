; msx/far18.asm: the eighteenth far bank (FAR18_BANK: tools/mkrom.py's eighteenth --far; ROOM1, 2026-11-22), mapped at
; A000h while its code runs: the modules that left FAR4 and FAR5 for their room, moved whole and unchanged:
; - the sprite budget's line work and the projectiles' rows (msx/bud_far.asm, FAR4's until ROOM1): msx/budget.asm
;   bud_core, msx/robosprites.asm robo_sprites map this bank and call bud18, pjr18, pjc18, cut18;
; - the play-field objects' job (msx/fojob.asm, FAR5's until ROOM1): feed_step (msx/scroll.asm) maps this bank for
;   fo_feed18 and for x_cr_feed's fo_where18; msx/ramx.asm x_sd_fw maps it for fo_where18; msx/fieldnb.asm's
;   fo_patch and fo_nbr, run from RAM inside fo_feed's steps, call ff_strip18, fo_go18, fo_frame18, fo_ent18;
; - map 1's ITEM marker and the grenade as a target (msx/m1far.asm, FAR5's until ROOM1): msx/crates.asm x_cr_tick
;   (mk_one18), msx/robosprites.asm (mk_xy18, mk_col18), msx/thrower.asm x_gr_tick (gr_hit18) map this bank first.
; Its jump table first, in msx/equ.inc's order (mkrom checks it). Nothing here maps A000h but m1far.asm's calls of
; FAR10 through msx/ramx.asm f10c, which map this bank back from sh_a. Its only sound path is en_sfx (snd_far maps
; 8000h back before it returns): the MSX Pico+ rule (B800h-BFFFh) holds for code anywhere in this bank. It lies after
; the blobs (tools/mkrom.py: the banks past the sound's).
        include "main_labels.inc"
        org FAR_AT
j_bud18:     jp x_bud           ; (msx/budget.asm bud_core) the budget's lines, the projectiles' tiers
j_pjr18:     jp x_pjr           ; (robo_sprites) the shots' and bullets' rows
j_pjc18:     jp x_pjc           ;   and colour rows
j_cut18:     jp x_cut32         ; (robo_sprites' sw_plan_go, cf4b) the 32's cuts after all
j_fo_feed18: jp fo_feed         ; (feed_step) the play-field objects' job (msx/fojob.asm)
j_fo_where18: jp fo_where       ; (x_cr_feed, run from RAM; msx/ramx.asm x_sd_fw)
j_ff_strip18: jp ff_strip       ; (fo_patch and fo_nbr, run from RAM, called from fo_feed's steps)
j_fo_go18:   jp fo_go
j_fo_frame18: jp fo_frame
j_fo_ent18:  jp fo_ent
j_mk_one18:  jp mk_one          ; (msx/crates.asm x_cr_tick, run from RAM) the ITEM marker (msx/m1far.asm)
j_mk_xy18:   jp mk_xy           ; (robo_sprites) its rows, its colour rows
j_mk_col18:  jp mk_col
j_gr_hit18:  jp gr_hit          ; (msx/thrower.asm x_gr_tick, run from RAM) the grenade as a target
j_hprep18:   jp x_hprep         ; (FIX27, msx/field.asm en_prep_h) slot 1's killed gunman and his field picture
j_omst18:    jp x_omst          ; (FIX49, msx/omirror.asm) ED-209's job's steps 20-23 (msx/ed209.asm ej20)
j_omsp18:    jp x_omsp          ;   an enemy's virtual slot (msx/cold_far.asm x_en_spawn)
j_omtk18:    jp x_omtk          ;   the tick's (msx/far16.asm x_edt16)
j_enem18:    jp x_en_emit       ; (PERF1, msx/robosprites.asm en_emit) the enemies' rows (msx/enrows_far.asm)
        if (j_omst18-omst18) | (j_omsp18-omsp18) | (j_omtk18-omtk18) | (j_enem18-enem18)
        error "msx/far18.asm: j_omst18 .. j_enem18 are not msx/equ.inc's"
        endif
ed_job:    equ ED_PH+6         ; (msx/ed209.asm's EDR+6: the one VDP job, msx/far5.asm's)
        include "gren_ram.inc"  ; (gn_copy's state, msx/gren.asm's: m1far.asm's fo_gmeet)
        include "bud_far.asm"   ; (cf2; FAR4's until ROOM1)
        include "fojob.asm"
        include "omirror.asm"   ; (FIX49) map 1's ED-209 and the gunmen up high in the arcade's slot order     ; (room r1; FAR5's until ROOM1)
        include "m1far.asm"     ; (the map 1 fidelity step; FAR5's until ROOM1)
        include "field_tab.inc" ; (INT9: fld_tab, the play-field objects' atlas table, 168 bytes, out of the fixed
                                ; code: its only reader is fo_ent, in this bank, and msx/fieldnb.asm reads (IY) right
                                ; after fo_ent18 with this bank still mapped)
        include "enrows_far.asm" ; (PERF1) en_emit's rows, out of the fixed code (msx/budget.asm's en_rows);
                                ; last, so that the bank's other code keeps its addresses
        if V9K
        include "gren4.asm"     ; (jy5) map 4's grenades, after all of it
        ds FAR_AT+01FFAh-$, 0
j_gr_hit5:   jp x_gr_hit5       ; (nf5) map 3's
j_gr_hit4:   jp x_gr_hit4       ; (msx/thrower.asm x_gr_tick on map 4: msx/ram.inc X4_S5)
        endif
