; msx/far6.asm: the sixth far bank (FAR6_BANK: tools/mkrom.py's sixth --far), the type bank: the new types
; of maps 2-7 (docs/F5_DESIGN.md 4; F5a's a7). A map's st_xbank names its type bank; ty_init (FAR2's
; set-up, through far_go) writes ty_idx, the types the bank plays there, and the fixed code's one-line
; hooks (msx/enemies.asm tyx) run the entries below for those types only, mapped at A000h, the jump table
; first at the offsets every type bank keeps (msx/equ.inc ty_init ..., mkrom checks). A hook leaves this
; bank at A000h. Nothing here maps A000h, nor the sound's bank 3Fh at 8000h itself (en_sfx's snd_far
; maps 8000h back before it returns): the MSX Pico+ rule (B800h-BFFFh) holds for code anywhere here. The
; fixed routines called from here map at most 8000h and put it back (gnd_probe's map_word, snd_far),
; or come back here through a hook (en_damage's score_add and hop: tyx maps this same bank).
;
; A type's record (TR_*, read here only; docs/F5_DESIGN.md 4.4): the arcade's numbers by type. ty_rp
; lists them; ty_maps gives each map's (type, record) pairs. F5a ships an empty list: map 2's types come
; with F5. Lab 93 (LAB=93, never shipped) plays the street thug $2B here in every map, its record the
; fixed code's own numbers, so that its run equals the product's tick by tick.
        include "main_labels.inc"
        if J4B                  ; (jy10) the junk yard's copy runs in the rules' page (msx/v9k/v9rul4.inc): an entry that only a
        include "v9k/v9rul4.inc" ; tick calls goes there; the others (the set-up's, wait_tick's drawing) stay in the cartridge
        include "far10x.inc"    ; (FAR10's and FAR12's own labels: msx/solids.asm x_sd_tick)
        include "far12x.inc"
R4S:       equ RS40
R4W:       equ RS40
        else
        if J5B                  ; (nf4) the narcotics factory's likewise (msx/v9k/v9rul5.inc): but for its middle, R4W's entries
        if J7B                  ; (om4) the OMNI headquarters' (FAR48: J5B 1 too)
        include "v9k/v9rul7.inc"
        else
        if J8B                  ; (oc4) round 8's (FAR52)
        include "v9k/v9rul8.inc"
        include "far23x.inc"    ; (FAR23's: a dome robot's tick)
        include "far28x.inc"    ; (oc8: FAR28's: the turrets', the spikes' and the lasers')
        else
        include "v9k/v9rul5.inc"
        endif
        endif
        include "far10x.inc"    ; (FAR10's and FAR17's: o0f_tick, o13_tick)
        include "far17x.inc"
R4S:       equ RS5_44
        else
R4S:       equ 0
        endif
R4W:       equ 0
        endif
J5S:       equ J5B-J78          ; (om4) 1: with map 3's slabs and clamps
        org FAR_AT
j_ty_init:   jp x_ty_init       ; (x_game_init, the map's set-up) ty_idx
j_ty_queue:  jp x_ty_queue-R4S  ; (sp_slot) its queue
j_ty_spawn:  jp x_ty_spawn-R4S  ; (en_spawn) its first action, its own set-up
j_ty_ai:     jp x_ty_ai-R4S     ; (x_ai3's end) its tick
j_ty_move:   jp x_ty_move-R4S   ; (en_move) its move and removal
j_ty_hits:   jp x_ty_hits-R4S   ; (en_hits) his shots, his punch, its touch
j_ty_death:  jp x_ty_death-R4S  ; (en_death) its death script
j_ty_hop:    jp x_ty_hop-R4S    ; (x_hop's end) its hop at its death
j_ty_pts:    jp x_ty_pts-R4S    ; (score_add's end) its points
j_ty_o1:     jp x_ty_o1-R4S     ; (o1_ai, map 2's rules) type $01's doorway and the van's riders
j_ty_o1s:    jp x_ty_o1s-R4S    ; (en_spawn, type $01) its first action
j_ty_o1k:    jp x_ty_o1k-R4S    ; (o1_ai's action 7) the kneel
        if V9K
j_sm_two6:   jp x_sm_two-R4S      ; (m2h2, b16: msx/ramx.asm x_sm2x) map 2's shots' bounds; F5x3's spare entry before
        if j_sm_two6-sm_two6
        error "msx/far6.asm: j_sm_two6 not at msx/ram.inc's sm_two6"
        endif
j_sd_tick6:  jp x_sd_tk2-R4S      ; (msx/ramx.asm's stubs: RAM2's cr_tick, cr_feed, cr_wallj in maps 2-7; m2h2: map 2's
        else                    ; bike's second explosion first, msx/far6.asm x_sd_tk2)
sd_spare6:   ds 3,0C9h          ; (F5x3) spare: the solids' set-up went to FAR19 (msx/sdinit_far.asm, sd_init19)
j_sd_tick6:  jp x_sd_tick       ; (msx/ramx.asm's stubs: RAM2's cr_tick, cr_feed, cr_wallj in maps 2-7)
        endif
j_sd_feed6:  jp x_sd_feed
j_sd_wallj6: jp x_sd_wallj-R4W
j_sd_w2new6: jp x_sd_w2new-R4W      ; (shot_new, weapon 2, through msx/ramx.asm's stub) its shot and its cost
j_sd_w2d6:   jp x_sd_w2d        ; (rs_shots' end, w2_on, through msx/ramx.asm's stub) its two sprites (F5's b4c)
j_ty_o1g:    jp x_ty_o1g-R4S        ; (o_gwalk, type $01) a wall met: a jump or a turn; a crate's top: walk off
j_df_tick6:  jp x_df_tick6      ; (b4h, msx/drumvdp.asm df_tick through f6_call) the flying drum's job's box (msx/drum6.asm)

; a record's fields
TR_QUEUE:  equ 0                ; the spawner's queue: 0 the street, 1 up high, 2 the field slots; FFh none
TR_FLAGS:  equ 1                ; TF_*
TF_CLASS:  equ 1                ;   its hit class in en_burst (the arcade's +$27, docs/F5_DESIGN.md 4.5: bits
TFB_CLASS: equ 0                ;   0, 1, 3 his shots and his punch, bit 1 its touch), set by its tick; else
TF_ARMOUR: equ 2                ;   always a target. Armoured ($4B74): of the shots, weapon 3 alone damages it
TFB_ARMOUR: equ 1
TF_NOPUNCH: equ 4               ;   his punch never reaches it
TFB_NOPUNCH: equ 2
TF_NOTOUCH: equ 8               ;   it never touches him
TFB_NOTOUCH: equ 3
TF_WALL:   equ 16               ;   obj_after's wall probe (+$27 bit 2: the walkers), 10 px ahead at y - 1:
TFB_WALL:  equ 4                ;   solid, its x kept and en_nshot 1 (+$2D: its action ends), not while dying
TF_OWNY:   equ 32               ;   its tick may take it off obj_after's probes and gravity (en_scr bit 0: the
TFB_OWNY:  equ 5                ;   chainsaw thug's high leap, +$27 3): the move adds vy alone, no wall probe;
                                ;   a touch in the air sets en_ph bit 0 (obj_step5's +$3D bit 0 for $09)
TF_WALL1:  equ 128              ;   (jy5) with TF_WALL: type $01's wall probe (msx/obj01.asm o1_wall: en_land), for o_gwalk
TFB_WALL1: equ 7
TF_GRAV:   equ 64               ;   (F7c) obj_after's gravity and ground probes on the ground too (+$27 bit 2: the
TFB_GRAV:  equ 6                ;   vertical maps run tm_air every tick, not only in the air): the rifle sniper
TR_TICK:   equ 2                ; word: its tick (ty_ai jumps there; the fixed code or this bank)
TR_SPAWN:  equ 4                ; word: its own set-up at its spawn (0: none)
TR_HITS:   equ 6                ; word: its hit boxes ($D334): words by frame - 1, each -> a list (count, then
                                ;   dx, dy, half w, half h each; dx as it faces right, negated when en_face
                                ;   is 1: the arcade's +$14)
TR_TOUCH:  equ 8                ; word: its touch boxes ($CCD0) the same way (0: its hit boxes)
TR_NF:     equ 10               ; its frames in those tables (a later frame takes the last one's)
TR_TLOSS:  equ 11               ; his loss at its touch ($599C) x DAMAGE_X
TR_OLOSS:  equ 12               ; its own loss at its touch ($4D24; 0: none, as $09)
TR_KNOCK:  equ 13               ; his knock-back's distance ($596E when $585A >= 0; 0: none; msx/knock.asm)
TR_BOUNCE: equ 14               ; word: its bounce off him, 8.8 ($58B6 when $585A <= 0; 0: none)
TR_DEATH:  equ 16               ; word: its death script (pose, ticks pairs; FFh the end; $4FB8)
TR_HOPX:   equ 18               ; word: its hop's x speed away from him, 8.8 ($5CA8)
TR_HOPY:   equ 20               ; word: its y speed ($5D60; 0: no hop)
TR_PTS:    equ 22               ; word: its points, BCD, as pts_tab's (D the high byte; $1DBA)
TR_MX:     equ 24               ; word: its removal margin across ($78EA)
TR_MY:     equ 26               ; word: up and down
TR_LEN:    equ 28

tr_of:                          ; A = a type the bank plays: HL -> its record (A, DE spent)
        add a,ty_idx&255
        ld l,a
        ld h,ty_idx/256
        ld a,(hl)               ; (its index + 1)
        add a,a
        ld l,a
        ld h,0
        ld de,ty_rp-2
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
tr_word:                        ; DE = a field's offset: HL -> the working slot's record's word there: HL = it
        ld a,(en_type)          ; (A spent)
        push de
        call tr_of
        pop de
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret

x_ty_init:                      ; (x_game_init, ty_idx zeroed by restart) the map's (type, record) pairs
        ld a,(st_map)           ; into ty_idx; o1_new, type $01's map 2 rules there (o1_maps)
        dec a
        ld e,a
        ld d,0
        ld hl,o1_maps
        add hl,de
        ld b,(hl)
        ld hl,o1_new
        ld (hl),b
        add a,a
        ld l,a
        ld h,0
        ld de,ty_maps
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
tyi1:
        ld a,(hl)               ; a type (0: the list's end)
        or a
        ret z
        ld (ty_any),a           ; (some type: the hot hooks' test, en_move and en_hits)
        inc hl
        add a,ty_idx&255
        ld e,a
        ld d,ty_idx/256
        ld a,(hl)               ; its record's index + 1
        inc hl
        ld (de),a
        jr tyi1

x_ty_queue:                     ; (sp_slot, IX -> its record at 8000h) C = its queue, NC; carry: none
        ld a,(ix+0)             ; (props, solids, a hostage: docs/F5_DESIGN.md 4.1). A hostage ($04) has no
        cp 004h                 ; queue: her record + 1 in h_rec, spawned with her taker (msx/ramx.asm h_step;
        jr nz,tyq1              ; her record right after his, one trigger: obj_spawn's pairing)
        ld a,(sp_idx)
        if V9K                  ; (m2h) into h_rec, or h_rec2 while h_rec's pair runs (msx/drum6.asm hq_put)
        call hq_put
        else
        ld (h_rec),a
        endif
        scf
        ret
tyq1:
        if V9K                  ; (m2h) map 2's taker made at once in the street slot (msx/drum6.asm tyq_m2)
        call tyq_m2
        else
        call tr_of
        endif
        ld a,(hl)               ; (TR_QUEUE)
        ld c,a
        cp 3
        jr z,tyq_sb
        if RBV
        cp 4                    ; (F10f2) queue 4: map 5's dome robots (msx/far23.asm's blocks), none in a queue
        jr z,tyq_rb
        endif
        ccf
        ret
        if RBV
tyq_rb:
        ld a,FAR23_BANK
        ld hl,rb_new23
        call fx_far
        scf
        ret
        endif
tyq_sb:                         ; (F8b) queue 3: map 3's slabs, three at once (msx/far17.asm), none in a queue
        ld a,FAR17_BANK
        ld hl,sb_new17
        call fx_far
        scf
        ret

x_ty_spawn:                     ; (en_spawn's end, IX -> its record at 8000h, B the record as queued) its
        ld a,(ix+13)            ; first action (+$18) and its delay (+$1A's low byte) as its action and its
        ld (en_act),a           ; action's ticks (docs/F5_DESIGN.md 5.2; its tick reads them), then its own
        ld a,(ix+14)            ; set-up
        ld (en_ticks),a
        ld de,TR_SPAWN
        call tr_word
        ld a,h
        or l
        ret z
        jp (hl)

; --- type $01 on map 2's rules (F5's b1; docs/F5_DESIGN.md 7.5; MAP2_TRUTH.md 4.3, 7.6): o1_maps by map
; 1-7 (1: o1_new; maps 3 and 5 keep stage 1's ways until their own steps)
o1_maps:
        if M6_ON                ; (M6a5b: only with map 6 in the ROM; without it main's code byte for byte)
        db 0, 1, J5B, 1, 1, 1, J8B      ; (F7a: map 4 on map 2's rules; F10a: map 5; M6a: map 6, its doorways' thugs; nf5: map 3; ot4: map 7 in FAR52)
        else
        db 0, 1, J5B, 1, 1, 0, 0
        endif
x_ty_o1s:                       ; (en_spawn, IX -> its record at 8000h) a first action FFh (a doorway, +$18)
        ld a,(o1_new)           ; with its wait (+$1A's low byte, +$1B) as its action and ticks
        or a
        jr nz,tos1
        ld a,(st_map)           ; (SPAWN5) map 3, on stage 1's ways, takes the arcade's doorways too (its 24 records):
        cp 3                    ; hidden at its door for its wait, then out of it (x_ty_o1's FFh, FEh), kept at the
        ret nz                  ; door by sp_turn. test127 had none: a queued doorway thug came walking where its door
        ld a,(ix+13)            ; had been in the view, mid-screen, with no door there (build/archive/m2/f10/spawn5.md)
        inc a
        ret nz
        ld hl,(en_x)            ; its door out of the view when its turn comes (the cap's wait): its moment has passed
        ld de,(cam_x)           ; (the arcade's thug came out as its record came into view): gone at sp_came, by
        or a                    ; en_ywin (y FFFFh)
        sbc hl,de
        dec h                   ; (x - cam_x 256-511: in the view's columns)
        jr nz,tos_gone
        ld hl,(en_y)
        ld de,(cam_y)
        or a
        sbc hl,de
        ld a,h                  ; (y - cam_y 0-255: in its lines)
        or a
        jr z,tos1
tos_gone:
        ld hl,-1
        ld (en_y),hl
        ret
tos1:
        ld a,(ix+13)
        cp 0FEh
        ret c
        ld (en_act),a
        ld a,(ix+14)
        ld (en_ticks),a
        if LAB == 97            ; (lab 97, never shipped: map 2's doorway thugs kneel, variant 2: T1-04)
        ld a,2
        ld (en_var),a
        endif
        ret
x_ty_o1:                        ; (o1_ai: +$18 FFh or FEh, or variant 5)
        ld a,(en_act)
        cp 0FEh
        jr nc,o1_door
        ld hl,(en_vx)           ; a rider (the van's +$23 bit 0: variant 5): its script with the speeds it
        push hl                 ; came with put back after it (the van gives them every tick: b6), no gravity
        ld hl,(en_vy)           ; (msx/enemies.asm en_move), a target and a touch as any $01 (+$27 3)
        push hl
        call o1_tick
        pop hl
        ld (en_vy),hl
        pop hl
        ld (en_vx),hl
        ret
o1_door:                        ; FFh: hidden, no target, no touch (msx/enemies.asm en_hits), +$1B counting
        inc a                   ; its wait down; when it is or becomes 0, FEh (still hidden this tick)
        jr nz,o1d_out
        inc a
        ld (en_hid),a
        ld hl,en_ticks
        ld a,(hl)
        or a
        jr z,o1d_fe
        dec (hl)
        ret nz
o1d_fe:
        ld a,0FEh
        ld (en_act),a
        xor a
        ld (en_anim),a
        ret
o1d_out:                        ; FEh ($61E2): frames 13, 14, 15, 16, five ticks each, facing right, no
        xor a                   ; target; then its script from its start, in this tick (o1_tick loads the
        ld (en_face),a          ; first pair: turned to him, a target)
        ld hl,en_anim
        or (hl)
        jr nz,o1d2
        ld a,(en_frame)
        cp 13
        jr nc,o1d1
        ld a,12
o1d1:
        inc a
        cp 17
        jr nc,o1d_go
        ld (en_frame),a
        ld (hl),5
o1d2:
        dec (hl)
        ret
o1d_go:
        xor a
        ld (en_act),a
        ld (en_ticks),a
        ld (en_scr),a
        ld (en_ph),a
        ld (hl),a
        jp o1_tick
x_ty_o1k:                       ; (action 7, variant 2) the kneel: on its first tick still, frame 5, turned to
        ld a,(o1_new)           ; him; nothing more (MAP2_TRUTH.md 4.3; map 1, 3 and 5: none, as before)
        or a
        ret z
        ld a,(en_ph)
        or a
        ret nz
        inc a
        ld (en_ph),a
        ld a,5
        ld (en_frame),a
        ld hl,0
        ld (en_vx),hl
        jp o_face

x_ty_ai:                        ; (x_ai3's end) its tick
                                ; (F12a4; FIX33: every build) only a type the bank plays: $01-$3F with a record (ty_idx nonzero); type 0
                                ;   (ty_idx's byte is ty_any, a type), a type past $3F or one without a record has
                                ;   no tick, so no jump lands outside ty_rp (F12a3: a stray block of type 0 jumped
                                ;   into the BIOS); tr_word's lookup inline: 172 T, not 222
        ld a,(en_type)
        dec a
        cp 03Fh
        ret nc
        add a,1+ty_idx&255     ; (no leading parenthesis: z80asm would read (nn))
        ld l,a
        ld h,ty_idx/256
        ld a,(hl)               ; (its record's index + 1)
        or a
        ret z
        add a,a
        ld l,a
        ld h,0
        ld de,ty_rp-2
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a                  ; HL -> its record
        ld de,TR_TICK
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp (hl)                 ; (DE = TR_TICK, as tr_word left it)
        if ((ty_idx&255)+40h > 100h) | (TR_TICK != 2)
        error "msx/far6.asm x_ty_ai: ty_idx's 64 bytes cross a page, or TR_TICK moved"
        endif

        if J4B | J5B
td_boom:                        ; (jy5; x_ty_death, the script's first step: the kill's own tick) map 4's trooper $08 and slab
                                ; $12: the explosion their script starts with ($5098 F2; MAME j4h 1412, j4s 1796) in the
                                ; table, at (0, -12) and (0, 8) ($5136 by type), sound $25, and they are drawn no more (gone
                                ; 2 ticks after: td_08). en_svf bit 7: msx/far10.asm o8_dead asks no other. DE kept
        ld a,(st_map)
        cp 4-J5B+2*J7B+3*J8B
        if J8B                  ; (ot4: one copy for maps 6 and 7)
        ret c
        else
        ret nz
        endif
        ld a,(en_type)          ; (nf5: map 3's slab, and its clamp $13 at (0, -24): msx/far17.asm o13_dead by the same bit)
        if J8B                  ; (oc4: maps 6 and 7's robot $1C alone, at (0, 0))
        ld hl,0
        cp 01Ch
        ret nz
        endif
        if J7B                  ; (om4: map 5's trooper $08, and its robot $1C at (0, 0))
        ld hl,-12
        cp 008h
        jr z,tdb1
        ld hl,0
        cp 01Ch
        ret nz
        endif
        if J78 == 0
        ld hl,-12-12*J5B
        cp 008h+00Bh*J5B
        jr z,tdb1
        ld hl,8
        cp 012h
        ret nz
        endif
tdb1:   push de
        ld de,(en_y)
        add hl,de
        ex de,hl
        ld hl,(en_x)
        call ex_spawn
        ld a,1
        ld (en_hid),a
        ld hl,en_svf
        set 7,(hl)
        ld a,025h
        call sfx
        pop de
        ret
        endif
x_ty_death:                     ; (en_death, DE = its step x 2) HL -> its death script (here: en_death reads it
        if J4B | J5B            ; at once), DE kept
        ld a,d
        or e
        call z,td_boom
        endif
        push de
        ld de,TR_DEATH
        call tr_word
        pop de
        ret

x_ty_pts:                       ; (score_add, from en_damage: the working slot's type) its points to the score
        ld a,(en_type)          ; (a hostage: none, her death's toll instead, ho_died)
        cp 004h
        jp z,ho_died
        ld de,TR_PTS
        call tr_word
        ex de,hl
        jp score_de

x_ty_hop:                       ; (x_hop, its death: en_damage cleared its speeds) its hop (FUN_5C64): the x
        ld a,(en_type)          ; speed away from him ($5CA8; right when its x is his or more, as x_hop's),
        call tr_of              ; the y speed ($5D60), in the air; none when the y speed is 0
        ld de,TR_HOPX
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)               ; BC = its x speed
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its y speed
        ld a,d
        or e
        ret z
        ld hl,(en_x)
        push de
        ld de,(rx)
        or a
        sbc hl,de
        pop de
        jr nc,tho1
        xor a                   ; (left of him: to the left)
        sub c
        ld c,a
        sbc a,a
        sub b
        ld b,a
tho1:
        ld (en_vx),bc
        ld (en_svx),bc          ; (its tick gives en_vx back from en_svx while it flies: x_dh's)
        ld (en_vy),de
        ld a,1
        ld (en_air),a
        ret

; --- its move and removal (obj_after; en_move's for the fixed code's types, with its own margins)
x_ty_move:                      ; (en_move) x by its bounce while it has one, else by its speed (8.8); gone
        ld a,(en_type)          ; when x - the view's left is -TR_MX or less or past 256 + TR_MX, or y - cam_y
        call tr_of              ; -TR_MY or less or past 256 + TR_MY ($78EA: en_move's are 128); a killed one
        push hl                 ; in the air falls to the street in maps 1 and 5 (en_fall), and on the
        pop iy                  ; vertical maps anyone in the air has type $01's gravity and probes (o1_phys)
        if J78 == 0             ; (om4: and on map 5)
        ld a,(st_flags)
        rrca
        jr c,tm0
        ld a,(en_air)
        or a
        call nz,en_fall
tm0:
        endif
        ld de,(en_bounce)
        ld a,d
        or e
        jr nz,tm1
        ld de,(en_vx)
tm1:
        ld a,d
        rla
        sbc a,a
        ld b,a
        ld c,d
        ld a,(en_xf)
        add a,e
        ld (en_xf),a
        ld hl,(en_x)
        adc hl,bc
        if J5B                  ; (hw62: obj_after asks for the margin with the new x, $76EE-$7712, and lets the wall's probe, $7762, give the
        push hl                 ; old one back only after it: a chainsaw man who came down against a wall as he left the view was asked for
        push bc                 ; at his old x, was still in, and came back)
        push de
        else
        bit TFB_WALL,(iy+TR_FLAGS)
        call nz,tm_wall
        ld (en_x),hl
        endif
        ld de,(cam_x)           ; (x - cam_x is x - the view's left + 256)
        or a
        sbc hl,de
        ld de,-257
        add hl,de
        ld e,(iy+TR_MX)
        ld d,(iy+TR_MX+1)
        call tm_win
        if J5B
        pop de
        pop bc
        pop hl
        jr c,tm_in
        ld (en_x),hl            ; (gone; its slot keeps the new x, as $76D4 writes it first)
        jr tm_gone
tm_in:
        bit TFB_WALL,(iy+TR_FLAGS)
        call nz,tm_wall
        ld (en_x),hl
        else
        jr nc,tm_gone
        endif
        if J78 == 0
        ld a,(st_flags)
        rrca
        jr nc,tm_y
        endif
        ld a,(en_air)
        or a
        jr nz,tm_ga
        bit TFB_GRAV,(iy+TR_FLAGS)
tm_ga:
        call nz,tm_air
tm_y:
        if J4B | J7B
        call J4_YW
        else
        ld hl,(en_y)
        endif
        ld de,(cam_y)
        or a
        sbc hl,de
        dec hl
        ld e,(iy+TR_MY)
        ld d,(iy+TR_MY+1)
        call tm_win
        ret c
tm_gone:
        xor a
        ld (en_on),a
        ret
        if J4B | J7B
J4_YW:     equ rs_s8            ; (jy5) HL = en_y; on map 4 whatever stands on the conveyor first goes with it (msx/v9k/v9gate4.asm
        endif                   ; j4_img, its first routine, at robo_sprites' rs_s8), on map 5 (om4) with the bridge's (v9gate5.asm j7i_yw)
tm_air:                         ; in the air on the vertical maps: type $01's gravity and probes (o1_phys),
        call tm_own             ; but in the chainsaw thug's high leap y by vy alone (his tick's gravity)
        jp z,o1_phys
        ld de,(en_vy)
        ld a,d
        rla
        sbc a,a
        ld b,a
        ld c,d
        ld a,(en_yf)
        add a,e
        ld (en_yf),a
        ld hl,(en_y)
        adc hl,bc
        ld (en_y),hl
        ret
tm_ny:                          ; (TF_OWNY: the chainsaw thug) DE = y + vy, the new y, as obj_after probes
        bit TFB_OWNY,(iy+TR_FLAGS)      ; the wall there: landing, the probe meets the ground and his x stays
        ret z                   ; (MAME: his last flight tick's x kept, 233.8 px across); HL kept
        ld a,(en_vy+1)
        push hl
        ld l,a
        rla
        sbc a,a
        ld h,a
        add hl,de
        ex de,hl
        pop hl
        ret
tm_own:                         ; NZ: the working slot's tick has taken it off obj_after's probes (TF_OWNY,
        bit TFB_OWNY,(iy+TR_FLAGS)      ; en_scr bit 0); A spent
        ret z
        ld a,(en_scr)
        and 1
        ret
tm_wall:                        ; (TF_WALL) HL = the new x, B its step's sign: the wall probe (obj_after
        if J4B | J5B
        bit TFB_WALL1,(iy+TR_FLAGS)
        jp nz,o1_wall
        endif
        xor a                   ; $76AE) at (new x +- 10, y - 1) on the side it moves to; solid and not
        ld (en_nshot),a         ; dying: the old x kept (HL), en_nshot 1 (+$2D); A, C, DE spent
        ld a,d
        or e
        ret z                   ; (no move)
        ld a,(en_dead)
        or a
        ret nz
        call tm_own             ; (no probe in the chainsaw thug's high leap)
        ret nz
        push de
        push hl
        ld de,10
        bit 7,b
        jr z,tmw1
        ld de,-10
tmw1:
        add hl,de
        ld de,(en_y)
        call tm_ny
        dec de
        push bc
        call gnd_probe
        pop bc
        pop hl
        pop de
        or a
        ret z
        ld a,1
        ld (en_nshot),a
        ld a,(en_xf)            ; (the old x whole, its fraction too: F5's b3b, the chainsaw thug's landing
        sub e                   ; x as MAME's)
        ld (en_xf),a
        if J5B                  ; (nf5: rising, the arcade writes the new x's whole part all the same)
        ld a,(en_air)
        or a
        jr z,tmw2
        ld a,(en_vy+1)
        rla
        ret c
tmw2:
        endif
        ld hl,(en_x)
        ret
tm_win:                         ; HL = the distance - 1 past the window's near edge (without the margin),
        add hl,de               ; DE = the margin: carry when HL + DE is 0 to 255 + 2 DE (unsigned: a place
        ex de,hl                ; before the window wraps past it), as en_move's and en_ywin's tests
        add hl,hl
        inc h
        ex de,hl
        or a
        sbc hl,de
        ret

; --- his shots, his punch and its touch (task_19's obj_step3-5; en_hits's for the fixed code's types,
; with its record's boxes, classes and numbers: docs/F5_DESIGN.md 4.4). IY -> its record throughout
; (nothing called here spends IY).
x_ty_hits:
        ld a,(en_type)
        call tr_of
        push hl
        pop iy
        call th_cls             ; 1. his shots (obj_step3), while its classes (bits 0, 1, 3) let them:
        and 0Bh                 ; against each of its hit boxes for its frame
        jr z,th_p
        call th_hl
        ld b,(hl)
        inc hl
th1:
        push bc
        push hl
        call th_box
        call th_scan
        pop hl
        pop bc
        jr c,th_p               ; (dead: obj_step3 stops there; obj_step4 and 5 still run)
        inc hl
        inc hl
        inc hl
        inc hl
        djnz th1
th_p:                           ; 2. his punch (obj_step4): its classes 0, 1, 3, not while he aims up (r_aim
        bit TFB_NOPUNCH,(iy+TR_FLAGS)   ; 0): his fist against its hit boxes; not punching, within it
        jr nz,th_t              ; (en_close: his attack punches); punching in his states 0-1, once a
        call th_cls             ; punch: the sound by class, damage 4
        and 0Bh
        jr z,th_t
        ld a,(r_aim)
        or a
        jr z,th_t
        call fist_box
        call th_hl
        call th_any
        push af
        ld a,(r_f236)
        bit 1,a
        jr z,thp3
        ld a,(r_state)
        cp 2
        jr c,thp4
thp3:
        xor a
        ld (en_hitp),a
        pop af
        jr z,th_t
        ld a,1
        ld (en_close),a
        jr th_t
thp4:
        pop af
        jr z,th_t
        ld a,(en_hitp)
        or a
        jr nz,th_t              ; (this punch has hit it already)
        inc a
        ld (en_hitp),a
        if J4B | J5B            ; (jy5) map 4: his punch's spark (obj_step4 $5570: punch_spark_at, on every type); the slab $12 is
        call pk_set             ; not hurt ($55AA: +$31 bit 1, its hop, and bit 2, its way: to the right when he is left of it),
        endif                   ; it hops away (msx/far10.asm x_o12)
        ld a,3
        call en_sfx
        if J4B | J5B
        ld a,(en_type)
        cp 012h
        jr nz,thp5
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de               ; (C: he is left of it)
        ld hl,en_ph
        res 4,(hl)
        jr nc,thp6
        set 4,(hl)
thp6:
        set 3,(hl)
        jr th_t
thp5:
        endif
        ld a,4
        call th_dmg
th_t:                           ; 3. its touch (obj_step5): not while he draws his gun; its 24 ticks' pause
        ld a,(r_seq)            ; cleared while its touch class (bit 1) is off, not counted in his states 4
        and 3                   ; and 6 nor while it bounces; its touch boxes against his body: his loss,
        ret nz                  ; its own, his knock-back, its bounce away from him
        bit TFB_NOTOUCH,(iy+TR_FLAGS)
        ret nz
        call th_cls
        and 2
        jr nz,tht0
        ld (en_cool),a
        ret
tht0:
        ld a,(r_state)
        cp 4
        ret z
        if J5B == 0             ; (nf5: obj_step5 $562C asks for his state 4 alone: whoever touches him as he dies dies too, MAME n5d1 136)
        cp 6
        ret z
        endif
        ld hl,(en_bounce)
        ld a,h
        or l
        ret nz
        ld a,(en_cool)
        or a
        jr z,tht1
        dec a
        ld (en_cool),a
        ret
tht1:
        call robo_body
        ld l,(iy+TR_TOUCH)
        ld h,(iy+TR_TOUCH+1)
        ld a,h
        or l
        jr nz,tht_l
        call th_hl
        jr tht_b
tht_l:
        call th_fr
tht_b:
        call th_any
        ret z
        ld a,24
        ld (en_cool),a
        bit TFB_OWNY,(iy+TR_FLAGS)      ; (the chainsaw thug touched in the air: his direction flipped every
        jr z,tht_a              ; tick until he lands, obj_step5's +$3D bit 0)
        ld a,(en_air)
        or a
        jr z,tht_a
        ld hl,en_ph
        set 0,(hl)
tht_a:
        ld a,(iy+TR_TLOSS)
        call robo_loss
        ld a,(iy+TR_OLOSS)
        or a
        call nz,th_dmg
        ld a,(iy+TR_KNOCK)
        or a
        jr z,tht2
        if J5B                  ; (hw62: $57C0 tst.b $FFB54F, $57C6 bne: in a new life's ticks without losses a toucher with a knock-back
        ld b,a                  ; leaves before it and before its bounce; the hostage and her taker hopped off him as he blinked. One
        ld a,(r_invul)          ; without, $57BC, bounces all the same)
        or a
        ret nz
        ld a,b
        endif
        if J5B                  ; (hw61: the tick's first toucher decides his side, $57E8: $FFB3C7 is written only while it is 0; two
        ld hl,r_knock           ; falling beams in one tick threw him to the wrong side)
        inc (hl)
        dec (hl)
        jr nz,tht2
        ld (hl),a
        else
        ld (r_knock),a
        endif
        ld hl,(en_x)
        ld (r_kfrom),hl
tht2:
        ld e,(iy+TR_BOUNCE)
        ld d,(iy+TR_BOUNCE+1)
        ld a,d
        or e
        ret z
        ld hl,(en_x)            ; (right of him or on him: to the right, as en_hits')
        ld bc,(rx)
        or a
        sbc hl,bc
        ex de,hl
        jp p,tht3
        xor a
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
tht3:
        ld (en_bounce),hl
        ret

th_cls:                         ; A = its classes now: en_burst (TF_CLASS), else every one (0Bh)
        bit TFB_CLASS,(iy+TR_FLAGS)
        ld a,0Bh
        ret z
        ld a,(en_burst)
        ret
th_hl:                          ; HL -> its hit boxes for its frame
        ld l,(iy+TR_HITS)
        ld h,(iy+TR_HITS+1)
th_fr:                          ; HL -> a table of words by frame - 1: HL -> its frame's list
        ld a,(en_frame)
        dec a
        cp (iy+TR_NF)
        jr c,thf1
        ld a,(iy+TR_NF)
        dec a
thf1:
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
th_box:                         ; HL -> a box (dx, dy, half w, half h): bx_b, at its place (HL kept)
        push hl
        ld a,(en_face)
        rrca
        ld a,(hl)
        jr nc,thb1
        neg
thb1:
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld bc,(en_x)
        ex de,hl
        add hl,bc
        ld (bx_b),hl
        ex de,hl
        inc hl
        ld a,(hl)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld bc,(en_y)
        ex de,hl
        add hl,bc
        ld (bx_b+2),hl
        ex de,hl
        inc hl
        ld a,(hl)
        ld (bx_b+4),a
        inc hl
        ld a,(hl)
        ld (bx_b+5),a
        pop hl
        ret
th_any:                         ; HL -> a box list: bx_a against each box: NZ on one (bx_b the last tried)
        ld b,(hl)
        inc hl
tha1:
        push bc
        call th_box
        push hl
        call box_hit
        pop hl
        pop bc
        ret nz
        inc hl
        inc hl
        inc hl
        inc hl
        djnz tha1
        xor a
        ret
th_scan:                        ; his shots against bx_b, in their order: each that meets it is spent (weapons
        ld ix,shots             ; 0 and 1, with the sound) or goes on through it (2 and 3: once a slot, sh_hit),
        ld b,NSHOTS             ; and damages it by its weapon ($4B70; armoured: weapon 3 alone); carry: it
ths1:                           ; died (no more)
        push bc
        ld a,(ix+0)
        cp 0FFh
        jr z,ths5
        call th_wpn             ; (weapons 2 and 3: not twice through this slot)
        cp 2
        jr c,ths2
        call th_shbit
        and (hl)
        jr nz,ths5
ths2:
m3h_sbx: call m3_sbx            ; (m2h3: th_sboxes there; map 2 tests his shots where this tick moves them)
        jr z,ths5
        call th_hit
        ld a,(en_dead)
        or a
        jr z,ths5
        pop bc
        scf
        ret
ths5:
        ld de,SHOT_LEN
        add ix,de
        pop bc
        djnz ths1
        or a
        ret
th_sboxes:                      ; IX -> a shot: NZ when one of its kind's boxes ($CB0E: shot_boxes by
        ld a,(ix+0)             ; shot_kind3; weapon 2's shot_boxes2, F5's b4b) meets bx_b (shot_hit's test)
        and 31                  ; (F7e: weapon 3's codes 48-63 index no further; its box is sb3's, below)
        ld e,a
        ld d,0
        ld hl,shot_kind3
        add hl,de
        ld a,(hl)
        add a,a
        ld e,a
        ld a,(ix+0)
        call th_wpn
        cp 3                    ; (F7c: weapon 3's one box, sb3)
        jr z,tsb_w3
        cp 2
        ld hl,shot_boxes
        jr nz,tsb0
        ld hl,shot_boxes2
tsb0:
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
tsb_b:
        ld b,(hl)
        inc hl
tsb1:
        push bc
        ld a,(hl)               ; dx
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld c,(ix+2)
        ld b,(ix+3)
        ex de,hl
        add hl,bc
        ld (bx_a),hl
        ex de,hl
        inc hl
        ld a,(hl)               ; dy
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld c,(ix+5)
        ld b,(ix+6)
        ex de,hl
        add hl,bc
        ld (bx_a+2),hl
        ex de,hl
        inc hl
        ld a,(hl)
        ld (bx_a+4),a
        inc hl
        ld a,(hl)
        ld (bx_a+5),a
        inc hl
        push hl
        call box_hit
        pop hl
        pop bc
        ret nz
        djnz tsb1
        xor a
        ret
tsb_w3:                         ; (F7c) weapon 3: its one box
        ld hl,sbw3
        jr tsb_b
th_hit:                         ; IX -> his shot on it: its weapon (th_wpn)
        if J5S                  ; (hw63: a slab or a clamp leaves it to a man of an earlier place in the arcade's table: t5_ask)
        call t5_ask
        ret c
        endif
        ld a,(ix+0)
        call th_wpn
        push af
        cp 2
        jr nc,tsh_go
        if J4B | J5B            ; (jy5) map 4: the spent shot's spark (shot_spark $1146A), as the fixed code's types have it
        ld a,0CBh               ; (msx/enemies.asm shot_hit)
        call sk_put
        endif
        ld (ix+0),0FFh          ; weapons 0 and 1: the shot spent, one shot less on the screen, the sound
        ld hl,r_nshots          ; (x_en_snd's event 4: $1D for the armoured class)
        ld a,(hl)
        or a
        jr z,tsh1
        dec (hl)
tsh1:
        ld a,4
        call en_sfx
        jr tsh2
tsh_go:
        call th_shbit           ; weapons 2 and 3 go on: this slot's bit
        or (hl)
        ld (hl),a
tsh2:
        pop af
        bit TFB_ARMOUR,(iy+TR_FLAGS)
        jr z,tsh3
        cp 3
        if J5B                  ; (hw62: $4B40-$4B4C leave obj_step3 at the first shot of weapons 0 to 2 that meets an armoured thing: one a
        jr nc,tsh3              ; tick is spent on it, the others fly on; all three of a burst ended in it at once)
        pop hl                  ; (the way back into th_scan and its loop's count go; the carry is still cp's: th1 leaves the boxes and the
        pop bc                  ; shots for his punch and its touch, as obj_step4 and obj_step5 still run)
        ret
        else
        ret c
        endif
tsh3:
        ld e,a
        ld d,0
        ld hl,th_wdmg
        add hl,de
        ld a,(hl)
        jp th_dmg
th_dmg:                         ; A = a damage to the working slot (en_damage): a hit on a held hostage costs
        ld c,a                  ; RoboCop 3 first and shows her frame 7 (obj_damage's type $04 test, draw_04:
        ld a,(en_type)          ; MAP2_TRUTH.md 5.5); the taker drawn by the VDP keeps no en_flash (his slot's
        cp 004h                 ; draw block is his hostage's then): his flash goes to his VDP picture (tk_fl,
                                ; msx/bikevdp.asm tk_frame; F5's b3)
        jr nz,thd2
        ld a,(en_act)
        dec a
        jr nz,thd1
        ld a,7
        ld (en_frame),a
thd1:
        push bc
        ld a,3*DAMAGE_X
        call robo_loss
        pop bc
        ld a,c
        jp en_damage
thd2:
        push af
        ld a,c
        call en_damage
        pop af
        cp 003h
        ret nz
        xor a
        ld (en_flash),a
        ld a,2
        ld (tk_fl),a
        ret
        if J5S
; --- (hw63) Whose turn comes first. The arcade's task_19 ($4776) gives its 30 objects their turns by their places, upward, and obj_spawn
; ($2822) puts a new one into the first free place; a shot of weapons 0 and 1 is the first one's that it meets. Here the slabs and the clamps
; have their turn before the crowd (msx/v9k/v9gate5.asm j5i_sp), so one of them would take a shot from a man whose place is an earlier one.
; So the bank keeps those places: a number for every object that the arcade has in its table, the lowest that nobody has, given once a tick after the crowd's
; turn (t5_num); and a slab or a clamp that a shot meets asks first whether a man with a lower number stands in its way too (t5_ask).
T5_N:      equ LF_RAM+5         ; the numbers, 0 none (msx/far17.asm's bytes for the V9958's pictures, SB_D on: free in this edition, 0 at
                                ;   the round's start, x_sb_load): the car's and the flights', then in t5_runs' order: the people's,
T5_FN:     equ 8                ;   the hostage's, the slabs' and the clamps', the explosions', the grenades'
T5_NP:     equ T5_N+T5_FN
T5_NF:     equ T5_NP+2+XS_N5T+1
T5_LEN:    equ T5_FN+2+XS_N5T+1+5+EX4_N+EB_N
T5_C:      equ T5_N+T5_LEN      ; the first number that may be free
T5_M:      equ T5_C+1           ; not 0: somebody has gone in this walk
        if (T5_M > LF_RAM+90) | ((T5_NF&255) > 250)
        error "msx/far6.asm: the numbers pass what x_sb_load clears, or the slabs' cross a page"
        endif
        ; (t5_fix, t5_runs, t5_num: at this file's end, in the rules' page's second piece of this bank)
t5_ask:                         ; (th_hit) IX -> his shot, that meets the working slot's thing: C when this is a slab or a clamp, the shot one of
        ld a,(iy+TR_FLAGS)      ; weapons 0 and 1, and a man with a lower number will stand in its way in his turn, after this one
        and TF_ARMOUR
        ret z
        ld a,(ix+0)
        call th_wpn
        cp 2
        ret nc
        ld a,(cur_slot)         ; C = its number (msx/far17.asm x_sb_tick: the slabs' slots are 4 to 6, the clamps' 2 and 3)
        sub 4
        jr nc,t5a1
        add a,5
t5a1:   add a,T5_NF&255
        ld l,a
        ld h,T5_NF/256
        ld c,(hl)
        push iy
        ld hl,(bx_b)            ; (its own box: th_scan goes on with it)
        push hl
        ld hl,(bx_b+2)
        push hl
        ld hl,(bx_b+4)
        push hl
        ld iy,sl_blk+SL_LEN     ; the people but the taker
        ld de,T5_NP+1
        ld b,1
        call t5_men
        ld iy,XS_B2
        ld b,XS_N2
        call nc,t5_men
        ld iy,XS_BB
        ld b,XS_N2B
        call nc,t5_men
        ld iy,XS_B5
        ld b,XS_N5
        call nc,t5_men
        pop hl
        ld (bx_b+4),hl
        pop hl
        ld (bx_b+2),hl
        pop hl
        ld (bx_b),hl
        pop iy
        ret
t5_men: ld a,(de)               ; IY -> B blocks, DE -> their numbers, C = the slab's: C, one of them takes the shot
        inc de
        or a
        jr z,t5m1               ; (nobody, or made in this very tick)
        cp c
        jr nc,t5m1
        push bc
        push de
        call t5_man
        pop de
        pop bc
        ret c
t5m1:   push bc
        ld bc,SL_LEN
        add iy,bc
        pop bc
        djnz t5_men
        ret                     ; (NC)
t5_man: ld a,(iy+en_dead-en_on) ; IY -> a man: C when the shot meets him where his turn will put him: his place with his speed, his box as
        or a                    ; msx/enemies.asm en_hits has it. Not the gunman $02 nor the chainsaw man $09, whose boxes are others, nor
        ret nz                  ; a $01 at his doorway
        ld a,(iy+en_type-en_on)
        cp 002h
        ret z
        cp 009h
        ret z
        dec a
        jr nz,t5b1
        ld a,(iy+en_act-en_on)
        cp 0FEh
        ret nc
t5b1:   ld a,(iy+en_frame-en_on)
        ld bc,8*256+30
        cp 5
        jr nz,t5b2
        ld c,17
t5b2:   cp 9
        jr nz,t5b3
        ld c,24
t5b3:   ld a,b
        ld (bx_b+4),a
        ld a,c
        ld (bx_b+5),a
        ld a,(iy+en_air-en_on)
        or a
        jr z,t5b4
        ld a,(iy+en_vy+1-en_on)
t5b4:   ld l,(iy+en_y-en_on)
        ld h,(iy+en_y+1-en_on)
        call t5_sum
        ld b,0
        or a
        sbc hl,bc
        ld (bx_b+2),hl
        ld a,(iy+en_vx+1-en_on)
        ld l,(iy+en_x-en_on)
        ld h,(iy+en_x+1-en_on)
        call t5_sum
        ld (bx_b),hl
        call m4_sbx             ; (weapon 1 by its own boxes, as th_scan)
        ret z                   ; (NC)
        push ix                 ; He takes one: when one of the shots before this one meets him too, that is his, and this one the slab's
t5b5:   ld de,-SHOT_LEN
        add ix,de
        push ix
        pop hl
        ld de,shots
        or a
        sbc hl,de
        jr c,t5b6               ; (C: no other before it)
        ld a,(ix+0)
        inc a
        jr z,t5b5
        call m4_sbx
        jr z,t5b5
        or a                    ; (NC)
t5b6:   pop ix
        ret
t5_sum: ld e,a                  ; HL += A, signed
        rla
        sbc a,a
        ld d,a
        add hl,de
        ret
        endif
th_wdmg:                        ; the damage by weapon ($4B70)
        db 1, 1, 4, 12
th_wpn:                         ; A = a shot's code: A = its weapon (0-7 weapon 0, 8-15 weapon 2: F5's b4b;
        cp 8                    ; 16-31 weapon 1; 32 on, the code's bits 4-5)
        jr c,thw0
        cp 16
        jr c,thw2
        rrca
        rrca
        rrca
        rrca
        and 3
        ret
thw0:
        xor a
        ret
thw2:
        ld a,2
        ret
th_shbit:                       ; IX -> shot k: HL -> sh_hit + k, A = the working slot's bit (DE spent)
        push ix
        pop hl
        ld de,-shots
        add hl,de
        ld a,l
        rrca
        rrca
        rrca
        if SHOT_LEN-8
        error "msx/far6.asm th_shbit: a shot is not 8 bytes"
        endif
        ld e,a
        ld d,0
        ld hl,sh_hit
        add hl,de
        ld a,(cur_slot)
        if J7B
        cp 7                    ; (om4: a robot, by its own number)
        jr nz,thsb0
        ld a,(J7_MK)
thsb0:
        endif
        ld e,a
        inc e
        ld a,080h
thsb1:
        rlca
        dec e
        jr nz,thsb1
        ret

; --- map 2's hostage pairs (F5's b2; docs/F5_DESIGN.md 7.1; MAP2_TRUTH.md 5, from REA obj_03 $8002, its
; actions $830A, obj_04 $834A, obj_04_blink $8526, draw_04 $854A): $03 the taker in the street slot,
; drawn by the VDP (msx/bikevdp.asm's class $03: his picture and, while he shows himself, her HELP
; bubble), $04 the hostage in the slot H (msx/ramx.asm h_step, after him in the tick: a step ahead of him;
; her sprites through the street slot's draw block). Her +$38 (the bubble's flag) in en_fire, +$43 (her
; age) in en_nshot, her held frame (+$12, 5 and 6) in en_svf, the bubble shown this tick in en_land (the
; taker's picture reads it from H_BLK). His +$38 in en_fire, +$2D (a wall met) in en_nshot, +$47 (his
; voice played) in en_svf, +$3A (his hostage gone: a target for good) in en_land, +$3C (where his back-off
; began) in en_svx; his class (+$27) in en_burst (TF_CLASS).
tk_scr:                         ; $832A: (action, ticks); FFh: until the action ends itself
        db 1,0FFh, 4,4, 3,2, 5,12, 4,4, 3,2, 5,12, 4,4, 3,2, 5,12, 7,0FFh, 2,4, 3,2, 5,12, 8,0FFh, 6,0
tk_acts:                        ; $830A: 1 walk in, 2 hide, 3 fire, 4 show, 5 recoil, 6 again, 7 back off,
        dw tk_walkin, tk_hide, tk_fire, tk_show, tk_recoil, tk_again, tk_back, tk_away  ; 8 walk away
tk_tick:                        ; (obj_03 $8002) off the sprite plane (drawn by the VDP: msx/bikevdp.asm); killed:
        if V9K                  ; the hop, its first pose held while he flies (x_dh); else his script's next
        call tk_first           ; (m2h: en_hid 1 and tk_new, msx/drum6.asm) pair when its ticks have run out (255:
        nop                     ; until the action ends itself), each
        nop
        else
        ld a,1
        ld (en_hid),a
        endif
        ld a,(en_dead)          ; new pair clearing the action's phase (+$19) and counter (+$1D); then the
        or a                    ; action
        jp nz,dh
        ld a,(en_ticks)
        or a
        jr nz,tkt1
        ld a,(en_scr)
        ld e,a
        ld d,0
        ld hl,tk_scr
        add hl,de
        ld a,(hl)
        ld (en_act),a
        inc hl
        ld a,(hl)
        ld (en_ticks),a
        ld a,e
        add a,2
        ld (en_scr),a
        xor a
        ld (en_ph),a
        ld (en_anim),a
        jr tkt2
tkt1:
        inc a
        jr z,tkt2
        ld hl,en_ticks
        dec (hl)
tkt2:
        ld a,(en_act)
        dec a
        and 7
        add a,a
        ld e,a
        ld d,0
        ld hl,tk_acts
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call tk_jp
        ld a,(en_land)          ; once no hostage of his is in the table (none in H, none to come with
        or a                    ; him): his class 7 for good (+$3A)
        jr nz,tkt7
        if V9K                  ; (m2h) h_rec2's pair too (msx/drum6.asm tk_hq)
        call tk_hq
        else
        ld a,(h_on)
        endif
        ld hl,h_rec
        or (hl)
        ret nz
        inc a
        ld (en_land),a
tkt7:
        ld a,7
        ld (en_burst),a
        ret
tk_jp:
        jp (hl)
tk_walkin:                      ; 1 ($8088): class 4; at its first tick +$38 0, 1.5 px a tick toward his
        ld a,4                  ; side, facing him; a new frame (1-3) every 4 ticks; it ends within 88 px of
        ld (en_burst),a         ; him or at a wall. His +$38 counts the ticks of it 88 px or more from him,
        ld a,(en_ph)            ; from his first in view (camera + 8 < x <= camera + 248), up to 26; his
        or a                    ; voice $4D at that first, once
        jr nz,tw1
        inc a
        ld (en_ph),a
        xor a
        ld (en_fire),a
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        ld hl,0180h
        ld a,0
        jr nc,tw0
        call neg_hl             ; (A spent)
        ld a,1
tw0:
        ld (en_face),a
        ld (en_vx),hl
tw1:
        ld a,3
        call tk_frm
        call tk_dist
        ld de,88
        or a
        sbc hl,de
        jr c,tk_end
        ld a,(en_fire)
        or a
        jr nz,tw2
        ld hl,(en_x)            ; (x - cam_x - 265 within 0-239: x - the view's left in 9-248)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-265
        add hl,de
        ld a,h
        or a
        jr nz,tk_wall
        ld a,l
        cp 240
        jr nc,tk_wall
        jr tw3
tw2:
        cp 25
        jr nz,tw2a
        inc a
        ld (en_fire),a
        jr tk_wall
tw2a:
        jr nc,tk_wall
tw3:
        ld hl,en_fire
        inc (hl)
        ld a,(en_svf)
        or a
        jr nz,tk_wall
        inc a
        ld (en_svf),a
        ld a,04Dh
        call sfx
tk_wall:                        ; (+$2D: a wall met in the last move, x_ty_move's probe) the action ends
        ld a,(en_nshot)
        or a
        ret z
tk_end:
        xor a
        ld (en_ticks),a
        ret
tk_skip:                        ; within 80 px of him: the action ends, two pairs skipped
        xor a
        ld (en_ticks),a
        ld hl,en_scr
        ld a,(hl)
        add a,4
        ld (hl),a
        ret
tk_hide:                        ; 2 ($815E): class 4; at its first tick within 80 px of him it ends (two
        ld a,4                  ; pairs skipped), else still, frame 4
        ld (en_burst),a
        ld a,(en_ph)
        or a
        ret nz
        call tk_near
        jr c,tk_skip
        ld a,1
        ld (en_ph),a
        ld a,4
        jr tk_still
tk_show:                        ; 4 ($829C): class 7; at its first tick still, and within 80 px of him it
        ld a,7                  ; ends (two pairs skipped), else frame 5
        ld (en_burst),a
        ld a,(en_anim)
        or a
        ret nz
        ld hl,0
        ld (en_vx),hl
        ld (en_vy),hl
        call tk_near
        jr c,tk_skip
        ld a,1
        ld (en_anim),a
        ld a,5
tk_still:                       ; A = a frame: still in it
        ld (en_frame),a
        ld hl,0
        ld (en_vx),hl
        ld (en_vy),hl
        ret
tk_fire:                        ; 3 ($8282): at its first tick a bullet of his +$1E's type (sound $0F) from his
        ld a,(en_anim)          ; muzzle (obj_muzzle: shown 46 px ahead, hidden 32, both 47 up, level)
        or a
        ret nz
        inc a
        ld (en_anim),a
        ld hl,tk_mz5
        ld a,(en_frame)
        cp 5
        jr z,tf1
        ld hl,tk_mz4
tf1:
        jp en_muzzle
tk_mz5:
        db 46, 256-47, 0
tk_mz4:
        db 32, 256-47, 0
tk_recoil:                      ; 5 ($82DE): at its first tick still, the frame + 2 (5 to 7, 4 to 6)
        ld a,(en_anim)
        or a
        ret nz
        inc a
        ld (en_anim),a
        ld a,(en_frame)
        add a,2
        jr tk_still
tk_again:                       ; 6 ($82F8): the script from its start
        xor a
        ld (en_ticks),a
        ld (en_anim),a
        ld (en_scr),a
        ret
tk_back:                        ; 7 ($81A0): class 4; 3 px a tick away from his facing (no turn), a new frame
        ld a,4                  ; every 3 ticks; it ends 32 px from its start or at a wall
        ld (en_burst),a
        ld a,(en_ph)
        or a
        jr nz,tb1
        inc a
        ld (en_ph),a
        ld hl,(en_x)
        ld (en_svx),hl
        call tk_rev
tb1:
        ld a,2
        call tk_frm
        ld hl,(en_x)
        ld de,(en_svx)
        or a
        sbc hl,de
        call abs_hl
        ld de,32
        or a
        sbc hl,de
        jp nc,tk_end
        jp tk_wall
tk_away:                        ; 8 ($8210): class 4; as the back-off until x > camera + 288 or x <= camera -
        ld a,4                  ; 32, or a wall
        ld (en_burst),a
        ld a,(en_ph)
        or a
        jr nz,ta1
        inc a
        ld (en_ph),a
        call tk_rev
ta1:
        ld a,2
        call tk_frm
        ld hl,(en_x)            ; (x - cam_x - 225 within 0-319: x - the view's left in -31..288)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-225
        add hl,de
        ld de,320
        or a
        sbc hl,de
        jp nc,tk_end
        jp tk_wall
tk_rev:                         ; 3.0 away from his facing: to the right when he faces left (+$14 1)
        ld hl,0300h
        ld a,(en_face)
        or a
        call z,neg_hl
        ld (en_vx),hl
        ret
tk_frm:                         ; A = the counter's start: a new frame (1-3) when it is 0, else it counts down
        ld hl,en_anim
        inc (hl)
        dec (hl)
        jr z,tfm1
        dec (hl)
        ret
tfm1:
        ld (hl),a
        ld hl,en_frame
        inc (hl)
        ld a,(hl)
        cp 4
        ret c
        ld (hl),1
        ret
tk_near:                        ; carry: within 80 px of him
        call tk_dist
        ld de,80
        or a
        sbc hl,de
        ret
tk_dist:                        ; HL = |his x - ours|
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        jp abs_hl

ho_tick:                        ; $04 (obj_04 $834A), in the slot H after her taker (slot 0's block): dying, her
        ld a,(en_dead)          ; death script only; her first tick frame 5; freed (+$18 2) she runs on, a new
        or a                    ; frame (1-3) every 2 ticks, gone outside the view and 16 px; held, her taker
        ret nz                  ; dying or gone frees her, else his x, y and speeds
        ld a,(en_act)
        or a
        jr nz,ho1
        inc a
        ld (en_act),a
        ld a,5
        ld (en_svf),a
        ld (en_frame),a
        ld a,1
ho1:
        cp 2
        jr nz,ho_held
        ld hl,en_anim
        ld a,(hl)
        or a
        jr nz,hof1
        ld a,(en_frame)
        inc a
        cp 4
        jr c,hof0
        ld a,1
hof0:
        ld (en_frame),a
        ld a,2
hof1:
        dec a
        ld (hl),a
        ld hl,(en_x)            ; (x - cam_x - 241 within 0-287: x - the view's left in -15..272)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-241
        add hl,de
        ld de,288
        or a
        sbc hl,de
        jr nc,ho_gone
        ld hl,(en_y)            ; (y - cam_y + 15 within 0-287)
        ld de,(cam_y)
        or a
        sbc hl,de
        ld de,15
        add hl,de
        ld de,288
        or a
        sbc hl,de
        ret c
ho_gone:
        xor a
        ld (en_on),a
        ret
ho_held:
        ld a,(sl_blk)           ; her taker: the street slot's live $03
        or a
        jp z,ho_free
        ld a,(sl_blk+en_type-en_on)
        cp 003h
        jr nz,ho_free
        ld a,(sl_blk+en_dead-en_on)
        or a
        jr nz,ho_free
        ld hl,en_nshot          ; (+$43, obj_04_blink: her age, 0-15)
        inc (hl)
        ld a,(hl)
        and 15
        ld (hl),a
        ld a,(sl_blk+en_burst-en_on)
        rrca                    ; his class's bit 0: he shows himself, the bubble (her +$38 1), she no target
        ld a,1
        jr c,hh1
        xor a                   ; else her class 3 once his +$38 is 25 or more
        ld (en_fire),a
        ld a,(sl_blk+en_fire-en_on)
        cp 25
        ld a,0
        jr c,hh2
        ld a,3
        jr hh2
hh1:
        ld (en_fire),a
        xor a
hh2:
        ld (en_burst),a
        ld hl,en_ticks          ; (+$1B) her frames 6, 5 ... 16 ticks each
        ld a,(hl)
        or a
        jr nz,hh3
        ld (hl),16
        ld a,(en_svf)
        inc a
        cp 7
        jr c,hh2a
        ld a,5
hh2a:
        ld (en_svf),a
hh3:
        dec (hl)
        ld a,(en_flash)         ; (a hit's flash: frame 7, draw_04)
        or a
        ld a,(en_svf)
        jr z,hh4
        ld a,7
hh4:
        ld (en_frame),a
        ld hl,sl_blk+SL_X       ; his x, y (as the arcade's longs: with their fractions) and speeds
        ld de,en_x
        ld bc,4
        ldir
        ld hl,sl_blk+en_xf-en_on
        ld de,en_xf
        ld bc,6
        ldir
        if (en_yf-en_xf-1) | (en_vx-en_xf-2) | (en_vy-en_xf-4)
        error "msx/far6.asm ho_tick: en_xf, en_yf, en_vx, en_vy not in a row"
        endif
        ld a,(en_fire)          ; the bubble this tick (draw_04: her +$38 and her age under 14)
        or a
        jr z,hh5
        ld a,(en_nshot)
        cp 14
        ld a,0
        jr nc,hh5
        inc a
hh5:
        ld (en_land),a
        ret
ho_free:                        ; (obj_04's release) her voice $4F, his energy + 6, 1,000 points (score code
        ld a,04Fh               ; $41), a ghost (class 0), 5 px a tick toward his side, frame 1
        call sfx
        ld a,(r_energy)
        add a,6
        push hl                 ; (UX1b: up to the maximum, r_emax)
        ld hl,r_emax
        cp (hl)
        jr c,hfr0
        ld a,(hl)
hfr0:
        pop hl
hfr1:
        ld (r_energy),a
        ld de,01000h
        call score_de
        xor a
        ld (en_burst),a
        ld (en_fire),a
        ld (en_land),a
        ld (en_anim),a
        ld (en_ticks),a
        ld a,2
        ld (en_act),a
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        ld hl,0500h
        ld a,0
        jr nc,hfr2
        call neg_hl             ; (A spent)
        ld a,1
hfr2:
        ld (en_face),a
        ld (en_vx),hl
        ld a,1
        ld (en_frame),a
        ret
ho_died:                        ; (en_damage at her death, through score_add: MAP2_TRUTH.md 5.5) 1,000 points
        ld hl,score+2           ; off the score (score_sub $1F3A: not below 0), the scenery shaken 30 ticks
        ld a,(hl)               ; (task_0f: msx/cold_far.asm x_shk_sat), RoboCop's state 2 for 49 ticks
        sub 010h                ; (not in his stage end nor his death); her cry $47 is en_sfx's (x_en_snd)
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        sbc a,0
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        sbc a,0
        daa
        ld (hl),a
        jr nc,hod1
        xor a
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
hod1:
        ld a,31
        ld (shk_t),a
        ld a,(r_state)
        cp 5
        ret nc
        ld a,2
        ld (r_next),a
        ld hl,r_f236
        set 6,(hl)
        ret

; --- $09, the chainsaw thug (F5's b3b; MAP2_TRUTH.md 6, docs/F5_DESIGN.md 7.2; REA obj_09 $11F14,
; obj_09_leap $122DE, obj_09_attack $12176): the street slot, sprites at 75 % (EN2). His fields: en_act his
; state (+$38: 0 set-up, 1 walk in, 2 pause, 3 leap, 4 walk to him, 5 attack, 6 back off), en_fire the
; ticks (+$1C: an even one moves every frame table on), en_anim the frame table's index (+$3B), en_ticks
; the pause's (+$3E), en_ph bit 7 a state's first tick done (+$3D bit 7), bit 0 a touch in mid-leap (+$3D
; bit 0: x_ty_hits), bit 1 the attack's first loop done (+$3C), en_svf his direction (0 right, 1 left),
; en_svx the take-off's y (+$40), en_scr bit 0 the leap's high part (+$27 3: x_ty_move adds vy alone).
sw_tick:
        ld a,(en_dead)
        or a
        jr z,sw0
        xor a                   ; (killed: the hop, with type $01's gravity and probes, its first pose
        ld (en_scr),a           ; held while he flies: x_dh; the death script: en_death)
        jp dh
sw0:
        ld hl,en_fire
        inc (hl)
        ld a,(en_act)
        cp 7
        ret nc
        add a,a
        ld e,a
        ld d,0
        ld hl,sw_states
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp (hl)
sw_states:
        dw sw_init, sw_in, sw_pause, sw_leap, sw_to, sw_saw, sw_back
sw_init:                        ; 0 ($11F62): frame 1, turned to him, his direction his way; then 1
        ld a,1
        ld (en_frame),a
        ld (en_act),a
        call sw_face
        ld (en_svf),a
        ret
sw_in:                          ; 1: once 16 <= |x - the view's left| < 240 the pause (on his second tick
        call sw_scr             ; when he comes 17 px left of the view); else 3 px a tick his way, a wall
        call abs_hl             ; turning him
        ld de,16
        or a
        sbc hl,de
        jr c,swi1
        ld de,240-16
        sbc hl,de
        jr nc,swi1
        ld a,2
        jr sw_set
swi1:
        call sw_wall
        jp sw_walk
sw_pause:                       ; 2: turned to him; 10 ticks, then the leap
        call sw_face
        ld hl,en_ph
        bit 7,(hl)
        jr nz,swp1
        set 7,(hl)
        ld a,10
        ld (en_ticks),a
swp1:
        ld hl,en_ticks
        dec (hl)
        ret nz
        ld a,3
sw_set:                         ; A = his next state: no speed, its frame table from the start, its flags
        ld (en_act),a           ; clear (the frame shown kept)
        ld hl,0
        ld (en_vx),hl
        xor a
        ld (en_anim),a
        ld (en_ph),a
        ret
sw_leap:                        ; 3 ($122DE): its first tick turned to him, his way at 5.4375 px a tick, vy
        ld hl,en_ph             ; -18, frame 19, the take-off's y kept, in the air. Then, before the move:
        bit 7,(hl)              ; landed, the walk to him; a wall met, no x for the rest of it; touched in
        jr nz,swl1              ; the air, his direction flipped every tick; from the first tick that
        set 7,(hl)              ; begins 80 px or more above the take-off his own gravity, vy + 1 first (at
        call sw_face            ; most 7) and no probe (+$27 3: x_ty_move), below it obj_after's (o1_phys):
        ld (en_svf),a           ; the rise 18, 17, 16, 15, 14, 12 ... 0, 158 px, 43 ticks in the air
        ld hl,0570h
        or a
        call nz,neg_hl
        ld (en_vx),hl
        ld hl,0EE00h
        ld (en_vy),hl
        ld a,19
        ld (en_frame),a
        ld hl,(en_y)
        ld (en_svx),hl
        ld a,1
        ld (en_air),a
        ret
swl1:
        ld a,(en_air)
        or a
        jr nz,swl2
        xor a                   ; (landed at the last move: state 4, no speed, turned to him, his way)
        ld (en_scr),a
        call sw_face
        ld (en_svf),a
        ld a,4
        jr sw_set
swl2:
        ld a,(en_nshot)
        or a
        jr z,swl3
        ld hl,0
        ld (en_vx),hl
swl3:
        if J5B                  ; (nf5: the arcade turns it after the next tick's move: from the second tick after the touch)
        ld hl,en_ph
        ld a,(hl)
        rrca
        jr nc,swl4
        set 1,(hl)
        rrca
        jr nc,swl4
        else
        ld a,(en_ph)
        rrca
        jr nc,swl4
        endif
        ld hl,(en_vx)
        call neg_hl
        ld (en_vx),hl
swl4:
        ld hl,(en_svx)
        ld de,(en_y)
        or a
        sbc hl,de
        if J5B                  ; (nf5: 80 px below it as above, $1232E: from there he falls through the floors)
        call m,neg_hl
        ld de,80
        or a
        sbc hl,de
        ld a,0
        else
        ld a,0
        jp m,swl5               ; (below the take-off: obj_after's)
        ld de,80
        sbc hl,de
        endif
        jr c,swl5
        ld hl,(en_vy)
        inc h
        bit 7,h
        jr nz,swl6
        ld a,h
        cp 8
        jr c,swl6
        ld hl,0700h
swl6:
        ld (en_vy),hl
        ld a,1
swl5:
        ld (en_scr),a
        ret
sw_to:                          ; 4: |dy| < 56 and 38 <= |dx| < 42: the attack; he turns to him only when
        call sw_dy              ; |dy| >= 56 and |dx| >= 192; 3 px a tick his way, a wall turning him
        ld de,56
        or a
        sbc hl,de
        jr nc,swt_far
        call tk_dist
        ld de,38
        or a
        sbc hl,de
        jr c,swt_go
        ld de,4
        or a
        sbc hl,de
        jr nc,swt_go
        ld a,5
        jp sw_set
swt_far:
        call tk_dist
        ld de,192
        or a
        sbc hl,de
        jr c,swt_go
        call sw_face
        ld (en_svf),a
swt_go:
        call sw_wall
sw_walk:                        ; 3 px a tick his way, facing it, the walk's frames
        ld a,(en_svf)
        ld (en_face),a
sw_walk2:                       ; (A = his way: the back-off keeps his facing)
        ld hl,0300h
        or a
        call nz,neg_hl
        ld (en_vx),hl
        ld hl,sw_wtab
        ld b,12
sw_frm:                         ; HL = a frame table, B its length: on a tick with +$1C even the next of it
        ld a,(en_fire)          ; (from the start after the last), the frame its entry
        rrca
        ld a,(en_anim)
        jr c,swf1
        inc a
        cp b
        jr c,swf0
        xor a
swf0:
        ld (en_anim),a
swf1:
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        ld (en_frame),a
        ret
sw_saw:                         ; 5 ($12176): turned to him every tick; the attack's frames, two loops, then
        call sw_face            ; the back-off; $13 on every tick of frame 11
        ld hl,sw_atab
        ld b,16
        call sw_frm
        ld a,(en_fire)
        rrca
        jr c,sws1
        ld a,(en_anim)
        or a
        jr nz,sws1
        ld hl,en_ph             ; (a loop's end)
        bit 1,(hl)
        set 1,(hl)
        jr z,sws1
        call sw_face            ; (the second: away from him, still facing him)
        xor 1
        ld (en_svf),a
        ld a,6
        call sw_set
sws1:
        ld a,(en_frame)
        cp 11
        ret nz
        ld a,013h
        jp sfx
sw_back:                        ; 6: 3 px a tick away from him, facing him; at the view's edge (|x - its
        call sw_scr             ; left| < 8 or >= 248) the pause, turned to him; a wall: his way turned,
        call abs_hl             ; the walk to him
        ld de,8
        or a
        sbc hl,de
        jr c,swb1
        ld de,240
        sbc hl,de
        jr c,swb2
swb1:
        call sw_face
        ld a,2
        jp sw_set
swb2:
        ld a,(en_nshot)
        or a
        jr z,swb3
        call sw_wall
        ld a,4
        jp sw_set
swb3:
        ld a,(en_svf)
        jp sw_walk2
sw_wall:                        ; a wall at the last move (x_ty_move's probe, +$2D): his way turned
        ld a,(en_nshot)
        or a
        ret z
        ld hl,en_svf
        ld a,(hl)
        xor 1
        ld (hl),a
        ret
sw_face:                        ; turned to him: en_face 0 right, 1 left (A)
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        ld a,0
        jr nc,swfc
        inc a
swfc:
        ld (en_face),a
        ret
sw_scr:                         ; HL = x - the view's left (cam_x + 256)
        ld hl,(en_x)
        ld de,(cam_x)
        or a
        sbc hl,de
        dec h
        ret
sw_dy:                          ; HL = |his y - ours|
        ld hl,(ry)
        ld de,(en_y)
        or a
        sbc hl,de
        jp abs_hl
sw_wtab:                        ; $12124: the walk
        db 1, 2, 1, 3, 4, 3, 5, 6, 5, 7, 8, 7
sw_atab:                        ; $12222: the thrust, three swings overhead, the thrust, three low sweeps
        db 11, 12, 9, 10, 9, 10, 9, 10, 11, 12, 14, 13, 14, 13, 14, 13

tr_09:                          ; the chainsaw thug: the street, always a target, the walls, his own leap
        if J5B                  ; (nf5: the factory's floors end: he walks off and falls, as obj_after's $09)
        db 0, TF_WALL|TF_OWNY|TF_GRAV
        else
        db 0, TF_WALL|TF_OWNY
        endif
        dw sw_tick, 0
        dw tb_09, 0             ; his boxes by frame, touching with them
        db 19                   ; frames
        db 8*DAMAGE_X, 0, 0     ; his loss 8, his own none (obj_step5 skips $09), no knock-back
        dw 0                    ; no bounce
        dw td_09
        dw 00300h, 0F600h       ; his hop: 3.0 across, -10.0 up
        dw 00600h               ; 600 points
        dw 128, 128             ; the margins
        if $-tr_09-TR_LEN
        error "msx/far6.asm: tr_09 is not TR_LEN bytes"
        endif
tb_09:                          ; $D334 by frame (MAP2_TRUTH.md 6.5): the walk, the hop, the fall and the
        dw tbx9a, tbx9a, tbx9a, tbx9a, tbx9a, tbx9a, tbx9a, tbx9a      ; leap with the saw's two boxes
        dw tbx9b, tbx9b, tbx9c, tbx9c, tbx9d, tbx9d                    ; behind him (the arcade's own
        dw tbx9a, tbx9a, tbx9a, tbx9a, tbx9a                           ; data), the overhead, the thrust,
tbx9a:                                                                  ; the low sweep
        db 3, 0,-24,8,24, -25,-40,16,8, -18,-32,8,16
tbx9b:
        db 2, 0,-24,8,24, 4,-64,4,16
tbx9c:
        db 2, 0,-24,8,24, 32,-28,16,4
tbx9d:
        db 2, 0,-24,8,24, 23,-7,8,4
td_09:                          ; $4FB8: the hop (held through it, then 5 ticks), falling 6, down 6, dead 16 (MAME: gone 55 ticks after the kill)
        if J5B
        db 15,5, 16,5, 17,5, 18,16, 0FFh,0FFh
        else
        db 15,4, 16,5, 17,5, 18,15, 0FFh,0FFh
        endif

tr_03:                          ; the taker: the street, his class by his tick, the walls
        db 0, TF_CLASS|TF_WALL
        dw tk_tick, 0           ; his tick (his hostage comes with the H step: msx/ramx.asm)
        dw tb_03, 0             ; his boxes, touching with them
        db 9                    ; frames
        db 3*DAMAGE_X, 1, 8     ; his loss 3, his own 1, RoboCop knocked back 8
        dw 0800h                ; he bounces at 8.0
        dw td_03                ; his death
        dw 00300h, 0F600h       ; his hop: 3.0 across, -10.0 up
        dw 00800h               ; 800 points
        dw 128, 64              ; the margins
        if $-tr_03-TR_LEN
        error "msx/far6.asm: tr_03 is not TR_LEN bytes"
        endif
tr_04:                          ; the hostage: no queue (h_rec), her class by her tick
        db 3, TF_CLASS
        dw ho_tick, 0
        dw tb_04, 0
        db 10
        db 1*DAMAGE_X, 1, 8     ; his loss 1 (and 3 for her damage: th_dmg), her own 1, knocked back 8
        dw 0400h                ; she bounces at 4.0
        dw td_04
        dw 0, 0                 ; no hop
        dw 0                    ; no points (her death: ho_died)
        dw 128, 64
        if $-tr_04-TR_LEN
        error "msx/far6.asm: tr_04 is not TR_LEN bytes"
        endif
tb_03:                          ; $D334 by frame: 1-4, 6 (and 8, 9) one box, 5 and 7 two
        dw tbx3a, tbx3a, tbx3a, tbx3a, tbx3b, tbx3a, tbx3b, tbx3a, tbx3a
tbx3a:
        db 1, 0,-26,8,26
tbx3b:
        db 2, 8,-24,8,24, -32,-42,10,6
tb_04:
        dw tbx4, tbx4, tbx4, tbx4, tbx4, tbx4, tbx4, tbx4, tbx4, tbx4
tbx4:
        db 1, 0,-23,8,23
td_03:                          ; $4FB8: hit (held through the hop), dead
        db 8,5, 9,16, 0FFh,0FFh
td_04:                          ; arms up, kneeling twice, lying
        db 7,5, 8,5, 9,5, 10,16, 0FFh,0FFh

; --- the types this bank plays, by map, and their records
        if LAB == 93
ty_maps:                        ; lab 93: the street thug $2B in every map, record 1
        dw ty_l93, ty_l93, ty_l93, ty_l93, ty_l93, ty_l93, ty_l93
ty_l93:
        db 02Bh, 1, 0
ty_rp:
        dw tr_2b
tr_2b:                          ; the fixed code's numbers for $2B (msx/enemies.asm en_move, en_hits, death_2b;
        db 0, 0                 ; msx/thrower.asm x_hop; msx/hud.asm pts_tab): the street, no class
        dw ai_2b, 0             ; its walk, no set-up
        dw tb_2b, 0             ; its boxes by frame, touching with them
        db 16                   ; frames
        db 3*DAMAGE_X, 1, 0     ; his loss 3, its own 1, no knock-back
        dw 0C00h                ; its bounce at 12.0
        dw td_2b                ; its death
        dw 00300h, 0F600h       ; its hop: 3.0 across, -10.0 up
        dw 00100h               ; 100 points
        dw 128, 128             ; the margins
        if $-tr_2b-TR_LEN
        error "msx/far6.asm: tr_2b is not TR_LEN bytes"
        endif
tb_2b:                          ; by frame: 5 crouched, 9 in the air, the others standing
        dw tbx_s, tbx_s, tbx_s, tbx_s, tbx_c, tbx_s, tbx_s, tbx_s
        dw tbx_a, tbx_s, tbx_s, tbx_s, tbx_s, tbx_s, tbx_s, tbx_s
tbx_s:
        db 1, 0,-30,8,30
tbx_c:
        db 1, 0,-17,8,17
tbx_a:
        db 1, 0,-24,8,24
td_2b:
        db 6,1, 7,5, 8,16, 0FFh,0FFh
        else
ty_maps:                        ; by map 1-7: its (type, record index + 1) pairs, 0 the end (map 2: the
        if M6_ON                ; (M6a5b: only with map 6 in the ROM; without it main's code byte for byte)
        if M7_ON                ; (F12a) map 7 in the ROM: its own list
        dw ty_m0, ty_m2, ty_m3, ty_m4, ty_m5, ty_m6, ty_m7
        else
        dw ty_m0, ty_m2, ty_m3, ty_m4, ty_m5, ty_m6, ty_m0      ; hostage pairs, F5's b2; map 4 the same
        endif
        else
        dw ty_m0, ty_m2, ty_m3, ty_m4, ty_m5, ty_m0, ty_m0
        endif
                                                                ; types, F7a, and the sniper, F7c)
ty_m0:
        db 0
; (F10c2) map 5: the rifle sniper $0F (its record at (303, 479), trigger 575: from behind), as on maps 3 and 4 (with it
; map 4's queue rules: msx/far10.asm x_q_push10); the jet-pack troopers $08 (26 records; docs/dossiers/F10_map5.md
; 7.1) by M5_CAP (rom.inc, tools/mkrom.py): 2 the product's, the user's choice (2026-11-23), the cap's option (b): two
; at once in sprites (the up-high slot, and the street slot while the street has none waiting: msx/far23.asm x_m5q);
; lab builds: 0 none, 1 option (a), one at a time in the up-high slot. build/archive/m2/f10/f10c2.md: the pace.
ty_m5:
        db 00Fh, 4
        if M5_CAP
        db 008h, 5
        endif
        if RBV                  ; (F10f2) the dome robots $1C (tr_1c: msx/far23.asm's blocks)
        db 01Ch, 9
        endif
        if J7B                  ; (om4) its $2B by map 4's record
        db 02Bh, TI_2B4
        endif
        db 0
ty_m2:
        db 003h, 1, 004h, 2, 009h, 3, 0
ty_m4:                          ; (F7c) map 4: map 2's types and the rifle sniper; (F7g) the jet-pack troopers, the
        if J4B                  ; junk slab; (jy5) the running thug $2B
        db 003h, 1, 004h, 2, 009h, 3, 00Fh, 4, 008h, 5, 012h, 6, 02Bh, TI_2B4, 0
        else
        db 003h, 1, 004h, 2, 009h, 3, 00Fh, 4, 008h, 5, 012h, 6, 0      ; junk slab
        endif
        if M6_ON                ; (M6a5b: only with map 6 in the ROM; without it main's code byte for byte)
ty_m6:                          ; (M6a) map 6: the rifle sniper (its record 17 at (607, 1247), F7c's type); its own types
        db 00Fh, 4              ; come with M6b ($1F, $1C, $17, $18, $11: not queued until then, sp_slot)
        if RBV
        db 01Ch, 9              ; (M6b2b) the dome robots: msx/far23.asm's blocks, one live at a time
        endif
        if J8B                  ; (oc4) the V9990 edition: in the crowd's slots, as many as come; its $2B by map 4's record
        db 02Bh, TI_2B4
        endif
        db 0
        if M7_ON
ty_m7:                          ; (F12a) map 7: the dome robots $1C (11 records, map 6's RB_CAP and paths: st_map >= 6); the
        if RBV                  ; thugs $01 and the thrower $1D are the base engine's, the bar $11 a solid; the fixed
        db 01Ch, 9              ; fighters ($1F, $17, $18) wait for their RAM (tools/levelprops.py FIGHTER_STAGES), and
        endif                   ; $27, $28 and $25 for F12b and F12c (no record: never queued)
        db 0
        endif
        endif
ty_m3:                          ; (F8b) map 3: the hostage pair, $09, the rifle sniper, the slabs three at once (tr_12s),
        if J5B
        db 003h, 1, 004h, 2, 009h, 3, 00Fh, 4, 012h, 7, 013h, 8, 02Bh, TI_2B4, 0        ; (nf5) its $2B by map 4's record
        else
        db 003h, 1, 004h, 2, 009h, 3, 00Fh, 4, 012h, 7, 013h, 8, 0       ; (F8b5) the clamp pair (tr_13)
        endif
ty_rp:                          ; the records by index (TR_*)
        dw tr_03, tr_04, tr_09, tr_0f, tr_08, tr_12, tr_12s, tr_13
        if RBV
        dw tr_1c
        endif
ty_rpe:
        if J4B | J5B
        dw tr_2b4
        endif
        endif
        if J4B | J5B
        if ty_rpe-ty_rp-2*TI_2B4+2
        error "msx/far6.asm: TI_2B4 is not tr_2b4's place in ty_rp"
        endif

; --- (jy5) map 4's running thug $2B (obj_2b $6A66, its one action obj_2b_walk $6AD6): obj_after's wall probe, gravity and ground
; probes, and obj_ground_walk as the $01 walks with them (msx/obj01.asm o1_wall, o1_phys, o_gwalk; TF_WALL1), which no other
; map's $2B needs: MAME j4x, ticks 126-147, the first three jump the deck's edge at x 445 and run on at y 719; without it they
; ran on under the deck at y 735. Its numbers are the fixed code's (msx/enemies.asm en_hits, death_2b, pts_tab; the hop
; msx/thrower.asm x_hop's); its boxes $D3E8 by frame, 5 (its jump's) the low one.
tr_2b4:
        db 0, TF_WALL|TF_GRAV|TF_WALL1
        dw o2b4_tick, 0
        dw tb_0f, 0
        db 8                    ; frames
        db 3*DAMAGE_X, 1, 0     ; his loss 3, its own 1, no knock-back
        dw 0C00h                ; it bounces at 12.0
        dw td_2b4
        dw 00300h, 0F600h
        dw 00100h               ; 100 points
        dw 128, 128
        if $-tr_2b4-TR_LEN
        error "msx/far6.asm: tr_2b4 is not TR_LEN bytes"
        endif
td_2b4: db 6,1, 7,5, 8,16, 0FFh,0FFh    ; $4FB8's (death_2b)
o2b4_tick:
        ld a,(en_dead)
        or a
        jp nz,dh
        ld a,(en_ticks)         ; its script: the walk, 255 ticks (until it ends itself: never)
        or a
        jr nz,o2b1
        dec a
        ld (en_ticks),a
        ld a,1
        ld (en_act),a
        xor a
        ld (en_ph),a
        ld (en_anim),a
o2b1:
        ld hl,0400h             ; on the walk's first tick: turned to him, 4 px a tick, frame 1
        call o1_start
        call o_gwalk
        ld a,(en_air)           ; its frames ($6B0E): 5 in the air, 1-4 on the ground, 3 ticks each
        ld (en_land),a
        or a
        ld a,5
        jp z,ea3
        ld (en_frame),a
        ret
        endif

; --- (F7c) type $0F, the rifle sniper (obj_0f $11B60, REA; maps 3-6, one each: map 4's record 29 at (1159, 623) on
; the girder): the street's queue (the cap's first slot: its pictures are 3 sprites a line at 75 %, single layers,
; so it shares no line with the street's enemy and RoboCop, 4 + 3 + 2 > 8: the up-high slot's enemies stand on
; the ledges; F7c's lab, 9 sprites on a line when it fell to the street from the up-high slot), always a target
; (+$27 7: his shots, its touch, gravity and the ground probes), turned at walls (+$2D), falling off ledges
; (o1_phys every tick: TF_GRAV); energy 8 (its record; 12 on hard),
; 800 points; its touch: his loss 3, its own 1, it bounces off at 12.0 ($2B's); killed: the hop 3.0 / -10.0, the
; death script $50A8 and its drop (msx/solids.asm sd_drop). Its states run in FAR10 (msx/far10.asm x_o0f10).
tr_0f:
        db 0, TF_WALL|TF_GRAV
        dw o0f_tick, 0
        dw tb_0f, 0             ; its boxes by frame ($D334 for $0F: the thugs' $D3E8), touching with them
        db 12                   ; frames
        db 3*DAMAGE_X, 1, 0     ; his loss 3, its own 1, no knock-back
        dw 0C00h                ; it bounces at 12.0
        dw td_0f
        dw 00300h, 0F600h       ; its hop: 3.0 across, -10.0 up
        dw 00800h               ; 800 points
        dw 128, 128             ; the margins
        if $-tr_0f-TR_LEN
        error "msx/far6.asm: tr_0f is not TR_LEN bytes"
        endif
tb_0f:                          ; $D3E8 by frame: 5 the low box (the thugs' crouch), 9 the air's
        dw tbf_s, tbf_s, tbf_s, tbf_s, tbf_c, tbf_s, tbf_s, tbf_s, tbf_a, tbf_s, tbf_s, tbf_s
tbf_s:
        db 1, 0,-30,8,30
tbf_c:
        db 1, 0,-17,8,17
tbf_a:
        db 1, 0,-24,8,24
td_0f:                          ; $50A8
        db 8,5, 9,5, 10,5, 11,5, 12,16, 0FFh,0FFh
o0f_tick:                       ; its tick in FAR10 (msx/far10.asm x_o0f10, through msx/ramx.asm f10c)
        if J5B                  ; (nf4) in the rules' page
        ld a,FAR10_BANK
        ld hl,X10_x_o0f10-RS5_10
        jp fx_far
        else
        ld a,o0f10&255
        jp f10c
        endif

; --- (F7g) type $08, the jet-pack trooper (obj_08 $11564, REA; map 4's records 45-47 at y 575, v2 and v1): the up-high
; slot's queue (its pictures 3 sprites a line at most: tools/msxenemies.py), always a target for his shots, never for
; his punch (+$27 3), its touch: his loss 1, it dies of it, no knock-back; energy 2 (its record), 500 points; killed:
; one explosion (the boom, msx/boom.asm) and gone ($5098: no hop). The thugs' boxes ($D3E8 for its frames 1-3: the
; sniper's table's first three). Its states run in FAR10 (msx/far10.asm x_o08), through o0f_tick's entry.
tr_08:
        if J4B | J7B            ; (jy5; om4: map 5's) his fist reaches it ($4CF6[8] 1, +$27 3 against obj_step4's $0B) and a touch takes 1 of its
        db 1, 0                 ; 2 ($4D24): MAME j4h, one dead by a punch at tick 1412, one touched at 1363 dead at its second
        else                    ; touch, 1455
        db 1, TF_NOPUNCH
        endif
        if J7B
        dw t8_tick, 0
        else
        dw o0f_tick, 0
        endif
        dw tb_0f, 0
        db 3                    ; frames
        if J4B | J7B
        db 1*DAMAGE_X, 1, 0     ; his loss 1, its own 1, no knock-back
        else
        db 1*DAMAGE_X, 99, 0    ; his loss 1, its own all of its energy, no knock-back
        endif
        dw 0
        dw td_08
        dw 0, 0                 ; no hop
        dw 00500h               ; 500 points
        dw 128, 128             ; the margins
        if $-tr_08-TR_LEN
        error "msx/far6.asm: tr_08 is not TR_LEN bytes"
        endif
        if J7B
t8_tick:                        ; (om4) map 5's: FAR10's tick, then, in the flight (en_act 1), his picture and his side by the arcade's own direction.
        ld a,(en_act)           ; dir16_up ($11A46) divides |dy| by |dx| and then the remainder, not the remainder x 65536, by |dx|: the fraction
        push af                 ; is lost, q = |dy| / |dx| counts whole: 0 level, 1 to 5 the slopes, 6 and more straight up or down. With dx 0 it
        ld hl,(en_y)            ; is level to the right; with dy 0 and RoboCop to the left, straight down. The pictures ($1164A, $1166A, $115F4):
        push hl                 ; 1 straight down, 2 the slopes and whenever he is not 0 to 63 px lower, level 2 (v0, v1) or 3 (v2). His shots leave
        call o0f_tick           ; by the last picture of the flight (obj_muzzle): v2's go level where the exact slope sent them down (MAME n7q 398)
        pop de
        pop af
        dec a
        ret nz
        ld hl,(ry)
        or a
        sbc hl,de               ; dy, from its y before the move
        push hl
        call abs_hl
        ex de,hl                ; DE = |dy|
        ld hl,(rx)
        ld bc,(en_x)            ; (its x moves after the tick: x_ty_move)
        or a
        sbc hl,bc
        ld a,h
        rlca
        and 1
        ld (en_face),a          ; to the left of it: 1
        call abs_hl             ; HL = |dx|
        ld a,h
        or l
        jr z,t8l
        ld a,d
        or e
        jr nz,t8a
        ld a,(en_face)
        or a
        jr z,t8l
        jr t8s
t8a:    or a
        push hl
        sbc hl,de
        pop hl
        jr z,t8b
        jr nc,t8l               ; |dy| < |dx|
t8b:    ld b,h
        ld c,l
        add hl,hl
        add hl,bc
        add hl,hl               ; 6 x |dx|
        ex de,hl
        or a
        sbc hl,de
        jr nc,t8s
        pop hl                  ; a slope
t8m:    ld a,2
        jr t8f
t8s:    xor a                   ; straight down, or up
        ld (en_face),a
        pop hl
        bit 7,h
        jr nz,t8m
        ld a,1
        jr t8f
t8l:    pop hl                  ; level
        ld a,h
        or a
        jr nz,t8m
        ld a,l
        cp 64
        jr nc,t8m
        ld a,(en_var)
        cp 2
        jr nz,t8m
        ld a,3
t8f:    ld (en_frame),a
        ret
        endif
; --- (F7g) type $12, the junk slab (obj_12 $1D744, REA; map 4's records 13 and 21-23): the street's queue (its picture
; 3 sprites a line, one band), hidden and no target until he is within 96 px ($1D77E: then +$27 |= $0B, its class in
; en_burst), armoured (weapon 3 alone damages it), its touch: his loss 10, knocked back 32; energy 1, 600 points;
; killed: one explosion and gone. Its box (0, -8, 24, 8) ($D334 for $12). Its tick in FAR10 (msx/far10.asm x_o12).
tr_12:
        db 0, TF_CLASS|TF_ARMOUR
        dw o0f_tick, sp_12
        dw tb_12, 0
        db 1                    ; frames
        db 10*DAMAGE_X, 0, 32   ; his loss 10, none of its own, knocked back 32
        dw 0
        dw td_08
        dw 0, 0                 ; no hop
        dw 00600h               ; 600 points
        dw 128, 128             ; the margins
        if $-tr_12-TR_LEN
        error "msx/far6.asm: tr_12 is not TR_LEN bytes"
        endif
tr_12s:                         ; (F8b) map 3's slabs: tr_12's numbers, queue 3 (x_ty_queue: msx/far17.asm's blocks)
        db 3, TF_CLASS|TF_ARMOUR
        dw o0f_tick, sp_12
        dw tb_12, 0
        db 1
        db 10*DAMAGE_X, 0, 32
        dw 0
        dw td_08
        dw 0, 0
        dw 00600h
        dw 128, 128
        if $-tr_12s-TR_LEN
        error "msx/far6.asm: tr_12s is not TR_LEN bytes"
        endif
; --- (F8b5) type $13, the clamp pair (obj_13 $48C0, obj_13_act $1D8CC, REA; map 3's two pairs, v1 left, v2 right): queue
; 3 (msx/far17.asm's blocks 3-4, drawn by the VDP with the slabs), armoured (weapon 3 alone of the shots; his punch 4),
; energy 28 (its records), its touch: his loss 8, knocked back 32 (touch_bounce $585A: I, not rechecked); killed: one
; explosion and gone, 600 points; its boxes by frame ($D334 and $CCD0 for $13, the same: frame 1 four along the arm,
; frame 2 (0, -40, 4, 40)). Its tick in FAR17 (msx/far17.asm x_o13: the grip, his state 3, the push).
tr_13:
        db 3, TF_ARMOUR|TF_CLASS*J5B    ; (nf5: its class by its frame, msx/far17.asm x_o13)
        dw o13_tick, 0
        dw tb_13, 0
        db 2                    ; frames
        db 8*DAMAGE_X, 0, 32    ; his loss 8, none of its own, knocked back 32
        dw 0
        dw td_08
        dw 0, 0                 ; no hop
        dw 00600h               ; 600 points
        dw 128, 128             ; the margins
        if $-tr_13-TR_LEN
        error "msx/far6.asm: tr_13 is not TR_LEN bytes"
        endif
tb_13:
        dw tbx13a, tbx13b
tbx13a:
        db 4, 12,-8,8,8, -28,-16,8,16, -44,-32,8,16, -52,-48,8,16
tbx13b:
        db 1, 0,-40,4,40
o13_tick:                       ; its tick in FAR17 (msx/far17.asm x_o13, through the far-to-far call)
        ld a,FAR17_BANK
        if J5B                  ; (nf4) in the rules' page
        ld hl,X17_x_o13-RS5_17B
        else
        ld hl,o13_17
        endif
        jp fx_far
        if RBV
; --- (F10f2) type $1C, the dome robot (obj_1c $12400, REA; maps 5-7; build/archive/m2/f10/f10f.md 1): queue 4
; (msx/far23.asm's blocks), turned at walls (+$2D: TF_WALL) and at edges (its tick's probe), always a target (+$27 7);
; its boxes the thugs' by frame ($D334 = $CCD0 = $D3E8: tb_0f, the frame its pose + 1); its touch: his loss 1, its
; own 1, his knock-back 16 ($596E), no bounce; energy 8 (its records); killed: one explosion and gone ($510C: F2,1),
; 500 points. Its tick in FAR23 (msx/far23.asm x_o1c). No pictures yet (F10f3), no bombs (F10f5).
tr_1c:
        if J8B
        db 4, TF_WALL|TF_OWNY   ; (oc4: the wall asked for at its new y: record 81's fall, MAME n8q 1931)
        else
        db 4, TF_WALL
        endif
        if J8B                  ; (oc4: its state 0 at its first tick, whatever its record says, as msx/far23.asm rb_spawn has it)
        dw o1c_tick, sp_1c
        else
        dw o1c_tick, 0
        endif
        if J78                  ; (om4) its boxes, for his shots, his fist and its touch, are its own: 32 px tall in every frame ($D334 and
        dw tb_1c, 0             ; $CCD0 by type 01Ch: $D6DA and $D0A0; the thugs' are $1B's entry): his standing shots go over it
        else
        dw tb_0f, 0
        endif
        db 12                   ; frames
        db 1*DAMAGE_X, 1, 16    ; his loss 1, its own 1, knocked back 16
        dw 0                    ; no bounce
        dw td_08                ; one explosion
        dw 0, 0                 ; no hop
        dw 00500h               ; 500 points
        dw 128, 128             ; the margins
        if $-tr_1c-TR_LEN
        error "msx/far6.asm: tr_1c is not TR_LEN bytes"
        endif
o1c_tick:                       ; its tick in FAR23 (msx/far23.asm x_o1c, through the far-to-far call)
        if J8B                  ; (oc4) map 6, up to ten of them: in the rules' page, this bank left at A000h
        ld a,(en_act)           ; made in the air, as the arcade's (+$2C 0): the first step finds the floor, or none (record 81, y 639, inside
        or a                    ; 6F: it falls into 5F, MAME n8q 1929 on)
        jr nz,o1c_t1
        inc a
        ld (en_air),a
o1c_t1:
        jp X23_x_o1c-RS8_23
sp_1c:  xor a
        ld (en_act),a
        ret
        endif
        ld a,FAR23_BANK
        ld hl,o1c23
        jp fx_far
        endif
        if J78
tb_1c:  dw tbx1c, tbx1c, tbx1c, tbx1c, tbx1c, tbx1c, tbx1c, tbx1c, tbx1c, tbx1c, tbx1c, tbx1c
tbx1c:  db 1, 0,-16,8,16
        endif
tb_12:
        dw tbx12
tbx12:
        db 1, 0,-8,24,8
sp_12:                          ; (its spawn) action FFh: the street's queue places it as recorded, on the junk pile
        ld a,0FFh               ; (msx/enemies.asm sp_turn: a doorway's thug's way), not from the view's edge; its
        ld (en_act),a           ; first tick puts 0 back
        ret
td_08:                          ; (F7g) $08's and $12's: hidden by their tick while the explosion shows, then gone
        if J4B | J5B            ; (jy5) ($5098 F2,1: gone 2 ticks after the kill's, MAME j4h 1412-1414)
        db 1,1, 0FFh,0FFh
        else
        db 1,2, 0FFh,0FFh
        endif

; --- type $01's walls and crates (b4e, T1-07; MAP2_TRUTH.md 2.3 and 4.3, REA obj_after $76AE, obj_ground_walk
; $65CC): in maps 2-7 a walker meeting a wall jumps it (a crate or a drum always; another wall when there is no
; ground 14 px ahead and 50 px up: its x speed halved, y speed -10, in the air) or turns back, and standing on a
; crate or a drum it walks off its end. The move's wall probe is the fixed code's (msx/obj01.asm o1_wall: its flags
; in en_land bits 1-2 for o_gwalk's next tick); here the decisions, and +$37 bit 0 asked of the landing probes
; again (the walker still where its move put it).
x_ty_o1g:                       ; (o_gwalk, on the ground) C = 1 or 3: a wall met in its last move (en_move's o1_wall
        ld a,c                  ; set en_land bit 1, and bit 2 for a crate's or a drum's box): 3, or no ground 14 px
        or a                    ; ahead and 50 px up ($65FE), it jumps (x speed halved, y speed -10, in the air): A 1;
        jr z,tog_top            ; else A 2 (it turns). C = 0, no ground 4 px ahead: A 1 when it stands on a crate or a
        cp 3                    ; drum (+$37 bit 0: the first of the landing probes, x + 9, x, x - 9 at y + 1, to meet
        jr z,tog_jump           ; ground), it walks off; else A 0 (it turns)
        ld de,14
        ld a,(en_vx+1)
        rla
        jr nc,tog2
        ld de,-14
tog2:
        ld hl,(en_x)
        add hl,de
        ld de,(en_y)
        ld a,e
        sub 50
        ld e,a
        jr nc,tog3
        dec d
tog3:
        call gnd_probe
        or a
        ld a,2
        ret nz
tog_jump:
        ld hl,(en_vx)
        sra h
        rr l
        ld (en_vx),hl
        ld hl,0F600h            ; (-10.0)
        ld (en_vy),hl
        ld a,1
        ld (en_air),a
        ret
tog_top:
        ld de,(en_y)
        inc de
        ld a,9
        call tog_at
        jr c,tog_t1
        xor a
        call tog_at
        jr c,tog_t1
        ld a,256-9
        call tog_at
        ld a,0
        ret nc
tog_t1:
        ld a,1
        ret z
        xor a
        ret
tog_at:                         ; A = dx: to_gk at (x + dx, DE)
        ld l,a
        rla
        sbc a,a
        ld h,a
        push de
        ld de,(en_x)
        add hl,de
        pop de
to_gk:                          ; HL = x, DE = y: NC no ground; C ground, then Z a crate's or a drum's box
        push hl                 ; (kind 0: the arcade's $181), NZ another ($81, $82, the bar's $281). BC, DE
        call gnd_probe          ; kept
        or a
        jr z,tgk_n
        ld a,h
        pop hl
        cp 082h
        jr nz,tgk_g
        call sd_in              ; (Z, A = the object; BC, DE, HL kept)
        jr nz,tgk_g
        push hl
        push de
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,PAL_RAM+SDR_OBJ+SO_KIND
        add hl,de
        ld a,(hl)
        pop de
        pop hl
        or a
        scf
        ret
tgk_g:
        or 1
        scf
        ret
tgk_n:
        pop hl
        ret

; --- maps 2-7's solids (F5's b4b)
        include "solids.asm"
        include "drum6.asm"     ; (b4h: the flying drum's picture, slots and job's box)

        if V9K
; --- (m2h, here and not in msx/drum6.asm: the logic's, tools/renderlint.py) map 2's hostage pairs without the MSX2 edition's caps (msx/ram.inc H2_BLK, h_rec2, tk_new; msx/ramx.asm
; x_h_step, x_tk_now), at the bank's end: map 1 runs none of it
hq_put:                         ; (x_ty_queue, A = her record + 1) into h_rec, or h_rec2 while h_rec's pair runs
        ld hl,h_rec
        inc (hl)
        dec (hl)
        jr z,hqp1
        ld b,a                  ; (map 2's only: maps 3-7 keep h_rec, H2_BLK is map 5's FF_RAM)
        ld a,(st_map)
        cp 2
        ld a,b
        jr nz,hqp1
        ld hl,h_rec2
hqp1:
        ld (hl),a
        ret
tyq_m2:                         ; (x_ty_queue's tyq1) map 2's taker: made at once in the street slot (msx/ramx.asm
        ld a,(ix+0)             ; x_tk_now: its carry, or C 0 and his queue, goes back to the spawner); else tr_of
        cp 003h
        jp nz,tr_of
        if J4B == 0             ; (jy5: map 4's pair, records 54 and 55, as map 2's: no test in FAR40, the junk yard's own)
        ld a,(st_map)
        cp 2
        jp nz,tyq_tk            ; (jy2: A is the map here, tr_of's is the type)
        endif
        ld a,(sl_blk)           ; the street slot's actor moved into a free crowd slot (as map 4's sniper parks it, F7j);
        or a                    ; another taker there, or no crowd slot free: his queue (tr_of's), for the street slot
        jr z,tqm_go
        ld a,(sl_blk+en_type-en_on)
        cp 003h
        jp z,tr_of
        ld hl,XS_B2
        ld b,XS_N2
        call tqm_f
        jr z,tqm_mv
        ld hl,XS_BB
        ld b,XS_N2B
        call tqm_f
        jp nz,tyq_tk            ; (jy2: A is a block's en_on here)
tqm_mv:
        ex de,hl
        ld hl,sl_blk
        ld bc,SL_LEN
        ldir
        xor a
        ld (sl_blk),a
tqm_go:
        pop hl                  ; (x_ty_queue's return dropped: x_tk_now returns to its caller, the spawner)
        jp tk_now
tqm_f:                          ; HL -> B crowd blocks: Z and HL -> the first free one; NZ none
        ld de,SL_LEN
tqf1:
        ld a,(hl)
        or a
        ret z
        add hl,de
        djnz tqf1
        ret
tk_first:                       ; (tk_tick's start) en_hid 1; tk_new 1 while his script has not begun: his first tick,
        ld a,1                  ; after which his hostage comes (msx/ramx.asm x_h_step)
        ld (en_hid),a
        ld a,(en_scr)
        or a
        ret nz
        inc a
        ld (tk_new),a
        ret
tk_hq:                          ; (tk_tick's end) A = h_on or h_rec2 (h_rec ORed after it): a pair's hostage in the table
        ld a,(h_rec2)
        ld hl,h_on
        or (hl)
        ret

; --- (m2h2, b11 and T5-07) the motorcycle's kill on map 2 as map 1's (msx/bike2.asm x_ex7 and x7_two, K3o): the
; arcade's three explosions at D, D + 2 and D + 11, the wheels with the third (MAME m2n: 1012, 1014, 1023). x7_two
; makes the second in a free crowd slot of map 1 only (st_map 1, XS_B1); here, once a tick after the slots' steps
; (cr_tick runs after en_update, msx/frame.asm), each first one (the street slot's or a crowd slot's) in x7_two's
; state takes a free crowd slot of map 2 (XS_B2's 9, then XS_BB's 6) as the second, alone (en_act 3), its first
; picture until the next tick: the state that x7_two leaves at the tick's end, whichever slot it took. The first
; goes on as the third with the wheels at its end (x_ex7, en_dstep 1). Map 1 never runs FAR6's solids.
x_sd_tk2:                       ; (j_sd_tick6) BC, DE, HL kept for x_sd_tick
        if J5B                  ; (hw63: map 2's is not run here; the arcade's places of round 5's objects)
        if J5S
        call t5_num
        endif
        jp x_sd_tick
        else
        ld a,(st_map)
        cp 2
        jp nz,x_sd_tick
        push bc
        push de
        push hl
        ld ix,sl_blk
        call x7_one
        ld ix,XS_B2
        ld b,XS_N2
        call x7_run
        ld ix,XS_BB
        ld b,XS_N2B
        call x7_run
        pop hl
        pop de
        pop bc
        jp x_sd_tick
x7_run:                         ; IX -> B crowd blocks: each looked at (m2pf2: x7_one's first two tests here, a free
        ld a,(ix+0)             ; block or one of another type passed over without its call)
        or a
        jr z,x7r_n
        ld a,(ix+en_type-en_on)
        cp 00Eh
        jr nz,x7r_n
        push bc
        call x7_one
        pop bc
x7r_n:  ld de,SL_LEN
        add ix,de
        djnz x7_run
        ret
x7_one:                         ; IX -> a block: the first explosion at the end of its picture 2's second tick, no
        ld a,(ix+0)             ; second yet (x7_two's test: en_act 0, en_frame 2, en_anim 1 after its tick, en_dstep 0)
        or a
        ret z
        ld a,(ix+en_type-en_on)
        cp 00Eh
        ret nz
        ld a,(ix+en_act-en_on)
        or a
        ret nz
        ld a,(ix+en_frame-en_on)
        cp 2
        ret nz
        ld a,(ix+en_anim-en_on)
        dec a
        ret nz
        ld a,(ix+en_dstep-en_on)
        or a
        ret nz
        ld hl,XS_B2
        ld b,XS_N2
        call tqm_f
        jr z,x7o1
        ld hl,XS_BB
        ld b,XS_N2B
        call tqm_f
        ret nz
x7o1:
        push hl
        pop iy
        ld b,SL_LEN
x7o2:
        ld (hl),0
        inc hl
        djnz x7o2
        ld (iy+0),1
        ld (iy+en_type-en_on),00Eh
        ld (iy+en_frame-en_on),1
        ld (iy+en_anim-en_on),1
        ld (iy+en_act-en_on),3  ; (alone: it ends after its own pictures)
        ld l,(ix+en_svx-en_on)  ; its place: the base less 16, 20 (msx/bike2.asm x7_tab's second)
        ld h,(ix+en_svx+1-en_on)
        ld de,-16
        add hl,de
        ld (iy+en_x-en_on),l
        ld (iy+en_x+1-en_on),h
        ld l,(ix+en_fire-en_on)
        ld h,(ix+en_fire+1-en_on)
        ld de,-20
        add hl,de
        ld (iy+en_y-en_on),l
        ld (iy+en_y+1-en_on),h
        ld (ix+en_dstep-en_on),1
        ld a,025h               ; (explosion_spawn's sound)
        jp sfx
        endif

; --- (m2h2, b16: W2-04) map 2's shots off the screen as map 1's (msx/shots.asm sm_one, K3n): the arcade's
; shot_offscreen ($11376), (camera, camera + 304] on both axes, the camera (cam_x + 256, cam_y): weapon 2's shot is
; freed at + 304, not + 263. IX -> a shot (msx/ramx.asm x_sm2x): C off (freed); NC NZ on; NC Z not map 2 (maps 3-7
; keep their bounds: their own steps).
x_sm_two:                       ; (jy5: map 4 too, in FAR40: shot_offscreen $11376 is every round's)
        if J4B | J5B            ; (jy5) FAR40, the junk yard's own (nf5: FAR44, the narcotics factory's): as map 2
        cp a
        else
        ld a,(st_map)
        cp 2
        endif
        jr z,xsm1
        xor a
        ret
xsm1:
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-(WORLD_X0+1)
        add hl,de
        ld de,304
        or a
        sbc hl,de               ; (unsigned: the negatives too; C in the view)
        ccf
        ret c
        ld l,(ix+5)
        ld h,(ix+6)
        ld de,(cam_y)
        or a
        sbc hl,de
        dec hl                  ; (y - cam_y - 1, unsigned)
        ld de,304
        or a
        sbc hl,de
        ccf
        ret c
        if J4B                  ; (jy9) past the map's end the street goes on in the arcade: a low arrow to the right ends there (2068, 608: MAME's
        ld a,(ix+3)             ; j4n, tick 1712), three ticks before the window's bound: his next three wait for it
        cp 2048/256
        jr c,xsm4
        ld hl,-608
        ld e,(ix+5)
        ld d,(ix+6)
        add hl,de
        ret c
xsm4:
        endif
        or 1
        ret
        endif

        if V9K
; --- (m2h3) map 2's logic, third round (docs/V9990_PLAN.md M2H3). Each entry is reached from a same-size hook on a
; path map 1 never runs (FAR6's solids and types tick on maps 2-7 only) and keeps maps 3-7 as they were.
m3_sbx:                         ; (th_scan's m3h_sbx) IX -> one of his shots: th_sboxes; on map 2 where this tick's move
        if J4B | J5B            ; (jy5) map 4: they have moved (msx/v9k/v9gate4.asm J4_PK): weapon 1's own boxes alone
        jp m4_sbx
        endif
        ld a,(st_map)           ; takes it (shots_move's add_88 by shot_vel3), then back: the arcade's task_0d moves his
        cp 2                    ; shots before task_19's tests (REA obj_step3 $4A40 reads +2, +6 as they are; MAME m2n:
        jp nz,th_sboxes         ; the taker's hit at 102 by the shot at x 530, its place after that tick's move); the
        ld a,(ix+0)             ; port's en_update runs before shots_move (msx/frame.asm), on every map
        cp 48
        jp nc,th_sboxes         ; (weapon 3: msx/solids.asm w3_tick moves it)
m5h_far: call m5_far            ; (m2pf2) out of reach this tick: th_sboxes's miss at once (Z, A 0), no move tried
        jp c,m5_miss
        ld l,(ix+1)
        ld h,(ix+2)
        push hl
        ld l,(ix+3)
        ld h,(ix+4)
        push hl
        ld l,(ix+5)
        ld h,(ix+6)
        push hl
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,shot_vel3
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        push ix
        pop hl
        inc hl                  ; x
        call add_88
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        push ix
        pop hl
        ld bc,4                 ; y
        add hl,bc
        call add_88
        call m4_sbx             ; (m2h4: th_sboxes there; weapon 1 by its own boxes, $CB96)
        pop hl                  ; (the flags kept: th_sboxes's NZ, a hit)
        ld (ix+5),l
        ld (ix+6),h
        pop hl
        ld (ix+3),l
        ld (ix+4),h
        pop hl
        ld (ix+1),l
        ld (ix+2),h
        ret
; (jy5) The junk yard shares them (J4B, in FAR40: REA solid_punch $1A59C, solid_draw $19FAE, shot_offscreen $11376 and obj_step3
; know no round): the crates and bars' flash and break, his punch's spark on them, the shots' bounds, weapon 1's boxes.
m3_tk:                          ; (sdt_go's m3h_tk, each tick before the objects, maps 2-7) cr_tk + 1; on map 2 first
        if (J4B | J5B) == 0
        ld a,(st_map)           ; the hit flash's pictures, then a crate broken in the last tick gone and its pickup
        cp 2                    ; shown (b14), and on its first solids tick cr_tk left as it is: the ITEM marker's steps
        jr nz,m3t_inc           ; and blink, the pickups' blink on cr_tk's bits as the arcade's on $FF800A, one tick
        endif
        call m4_tk              ; behind the port's (MAME m2n: the marker's steps at 901, 905, 909, 913; the port's at
        ld a,(hl)               ; 900, 904, 908, 912 with cr_tk = the round's tick)
        or a
        jr z,m3t1
        dec (hl)
m3t1:
        ld a,(m3_pc)
        or a
        call nz,m3_fin
        ld a,(m3_tkf)
        or a
        jr nz,m3t_inc
        inc a
        ld (m3_tkf),a
        ret
m3t_inc:
        ld hl,cr_tk
        inc (hl)
        ret
m3_brk:                         ; (sd_punch's m3h_brk) C = the crate or drum his punch breaks now, IX -> it: its state 0;
        if (J4B | J5B) == 0
        ld a,(st_map)           ; on map 2 a crate stays one more tick, shown in its hit flash (REA solid_punch $1A59C:
        cp 2                    ; +$11 = 4 and bit 5 at the punch; solid_draw $19FAE draws it with palette 15 while
        jr nz,m3b_now           ; +$11, then turns it into its pickup in the same call: one picture; MAME m2n: the
        endif
        call m4_brk             ; crate at (1152, 719) broken at 917, its pickup from 918) (m2h4: ld a,(ix+SO_TYPE) there)
        cp 00Ch
        jr z,m3b_now            ; (the drum flies off at once: b4h's df_start, MAME's place every tick)
        ld a,(m3_pc)            ; (a break still pending from this tick: done now)
        or a
        call nz,m3_fin
        ld a,c
        inc a
        call m4_pc              ; (m2h4: ld (m3_pc),a there, and the crate out of x_sd_in's rows)
        ld (m3_fli),a
        ld a,1
        ld (m3_flt),a
        ret
m3b_now:
        call sd_st
        ld (hl),0
        ret
m3_pk1:                         ; (sd_punch's m3h_pk) C = the pickup of the crate broken now: shown; on map 2 from the
        if (J4B | J5B) == 0
        ld a,(st_map)           ; next tick, with its crate's end (m3_tk, m3_fin)
        cp 2
        jr nz,m3p_now
        endif
        ld a,(m3_pc)
        or a
        jr z,m3p_now
        ld a,c
        inc a
        ld (m3_pp),a
        ret
m3p_now:
        call sd_st
        ld (hl),1
        ret
m3_fin:                         ; A = a broken crate's index + 1: its state 0, its pickup's (m3_pp) 1 (BC kept)
        push bc
        dec a
        ld c,a
        call sd_st
        ld (hl),0
        ld a,(m3_pp)
        or a
        jr z,m3f1
        dec a
        ld c,a
        call sd_st
        ld (hl),1
m3f1:
        xor a
        ld (m3_pc),a
        ld (m3_pp),a
        pop bc
        ret
m3_bfl:                         ; (sd_bar's m3h_bfl) his punch on a bar, C its index: sound $0B; on map 2 its hit flash
        ld a,00Bh               ; for two pictures (MAME m2n: palette 15 at 339-340, the punch at 339)
        call sfx
        if (J4B | J5B) == 0
        ld a,(st_map)
        cp 2
        ret nz
        endif
        ld a,c
        inc a
        call m4_bfl             ; (m2h4: ld (m3_fli),a there, and his punch's spark)
        ld a,2+J8B              ; (oc4: round 8's bars have their tick before m3_tk takes one: MAME's 21 hits, palette 15 in the hit's tick and the next)
        ld (m3_flt),a
        ret
; --- (m2h4) map 2's logic, fourth round (docs/V9990_PLAN.md M2H4): weapon 1's own shot boxes, the broken crate's wall,
; his punch's spark on the solids. Each entry is reached from a same-size hook in m2h3's map 2 code above.
;
; Weapon 1's boxes: obj_step3 ($4A8E) takes a shot's boxes from $CB0E's long by its weapon (+1), then that table's long by
; its direction (+$0A); weapon 1's table is $CB96 (REA read_bytes; only obj_step3 reads $CB0E). The shot's x goes into a
; cleared D0, so box_hit ($7DC2) never mirrors a shot's dx. The port gave weapon 1 weapon 0's kinds (RAM3's shot_kind3,
; which also picks the shots' pictures and must stay < 5 for msx/v9k/v9r.asm obj_shots). Map 2 reaches its own boxes:
; - his FAR6 types (the taker, the hostage, $09) through m3_sbx's call of m4_sbx;
; - the fixed code's types and the van (msx/van.asm vn_hits) through msx/enemies.asm shot_hit's sth_pb: m4_w1on, from
;   map 2's solids tick, copies w1_img into the RAM copy of page 1 (the turbo R's: msx/turbor.asm code_to_ram) at W1_AT,
;   in robo_sprites' room (msx/frame.asm picture returns before it in this edition: never run), and puts a call of W1_GO
;   at sth_pb. W1_GO puts sth_pb's ld hl,shot_boxes back at its first call off map 2 (a new game, the attract), and a
;   reset copies page 1 again. Map 1 before its clear never runs any of it (the hook is never on there).
W1_AT:     equ robo_sprites+25  ; (robo_sprites 57E7h .. rs_s8 586Fh: 5800h; a cheat build with INVULN: 2 bytes later, msx/
                                ; robocop.asm robo_loss's jr; past 57FFh: never the mapper's registers' range)
w1_img:                         ; (copied to W1_AT) weapon 1's boxes by direction ($CB96's 16 longs: count, then dx, dy,
w1i_v:     db 1, 0,0,4,8        ;   half w, h): 0 and 8 $CBD6 (0, 0, 4, 8);
w1i_d1:    db 2, 2,-3,4,8, -2,4,4,8     ; 1-3 and 9-11 $CBE0 (2, -3, 4, 8) and (-2, 4, 4, 8);
w1i_a:     db 1, 2,2,8,4        ;   4 and 12 $CBF2 (2, 2, 8, 4);
w1i_d2:    db 2, 2,-3,4,4, -2,2,4,4     ; 5-7 and 13-15 $CBFC (2, -3, 4, 4) and (-2, 2, 4, 4)
w1i_pt:                         ; by direction mod 8, their places at W1_AT
        dw W1_AT+w1i_v-w1_img, W1_AT+w1i_d1-w1_img, W1_AT+w1i_d1-w1_img, W1_AT+w1i_d1-w1_img
        dw W1_AT+w1i_a-w1_img, W1_AT+w1i_d2-w1_img, W1_AT+w1i_d2-w1_img, W1_AT+w1i_d2-w1_img
W1_PT:     equ W1_AT+w1i_pt-w1_img
        if W1_PTO-w1i_pt+w1_img
        error "msx/far6.asm: W1_PT is not msx/equ.inc's W1_PTO past W1_AT (msx/press.asm msh_lst)"
        endif
w1i_go:                         ; (shot_hit's sth_pb, through its call) IX -> his shot, DE = 2 x its kind (kept): HL such
        ld hl,shot_boxes        ; that sth1b's add hl,de gives its box list's pointer: weapon 1's own on map 2
        ld a,(st_map)
        cp 2+2*J4B+J5B+2*J7B+3*J8B      ; (jy5: the junk yard's copy, FAR40's, on map 4; nf5: FAR44's, on map 3; om4: FAR48's, on map 5; oc4: FAR52's)
        if J8B                  ; (ot4: maps 6 and 7)
        jr c,w1i_off
        else
        jr nz,w1i_off
        endif
        ld a,(ix+0)
        sub 16
        cp 16
        ret nc                  ; (weapons 0 and 2: shot_boxes, as before)
        and 7
        add a,a
        add a,W1_PT&255
        ld l,a
        ld h,W1_PT/256
        or a
        sbc hl,de
        ret
w1i_off:                        ; (off map 2: the hook off at once, sth_pb's ld hl,shot_boxes again)
        ld a,021h
        ld (sth_pb),a
        ld (sth_pb+1),hl
        ret
w1_end:
W1_GO:     equ W1_AT+w1i_go-w1_img
        if (W1_AT < robo_sprites+25) | (W1_AT < 05800h) | (W1_AT+w1_end-w1_img > rs_s8) | ((W1_PT&255)+16 > 256)
        error "msx/far6.asm: w1_img out of robo_sprites' room (57E7h..rs_s8), in the mapper's range or W1_PT across a page"
        endif
;
; (m2y) The V9958's column job off the van's RAM (docs/V9990_PLAN.md M2Y). On this edition tc_load loads nothing, but
; tc_get's bookkeeping (msx/tiles.asm tcg4: FFh into tc_slot[a victim's old tile]; tcg5: the victim into tc_slot[the new
; tile]) ran for every tile the spare time's column job (wait_tick > feed_step > feed_one > issue_tile) and the solids'
; cells (msx/solids.asm sdf_free) asked for, and bk_slot (msx/bikevdp.asm) wrote FFh into tc_slot[a held slot's tile]:
; tc_slot+64-511 is the van's state from its set-up on (msx/van.asm VN, VR_BLK; the ring lags the camera there). m4_w1on
; copies tgi_img to TG_AT (robo_sprites' room, after w1_img), sets tc_tile to FFFFh (no slot holds a tile, so bk_slot
; writes no tc_slot entry) and puts a jp TG_GO over tc_get's ld hl,tc_slot. TG_GO returns at once on map 2 (A any: the
; callers' slots feed only the V9958's copies, which show nothing here) and puts tc_get's 3 bytes back at its first call
; off map 2 (the next map's start-up, a new game, the attract), the interrupts off while they change, as they were.
TG_AT:     equ W1_AT+w1_end-w1_img
tgi_img:                        ; (copied to TG_AT) tc_get's entry through its jp, map 2: no tile, no bookkeeping
        ld a,(st_map)
        cp 2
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
tgi_end:
TG_GO:     equ TG_AT
        if TG_AT+tgi_end-tgi_img > rs_s8
        error "msx/far6.asm: tgi_img past robo_sprites' room (rs_s8)"
        endif
m4_tk:                          ; (m3_tk's map 2 part: ld hl,m3_flt there) shot_hit's hook on, then as before
        push bc
        push de
        call m4_w1on
        pop de
        pop bc
        ld hl,m3_flt
        ret
m4_w1on:                        ; shot_hit's hook on, once a round: w1_img at W1_AT, then sth_pb's call (the RAM copy of
        ld a,(cpu_r8)           ; page 1 only: cpu_r8 1 follows code_to_ram)
        or a
        ret z
        ld a,(tc_get)           ; (m2y) tc_get's hook on, once a round (above: tgi_img)
        cp 0C3h
        jr z,m4w_tg
        ld hl,tgi_img
        ld de,TG_AT
        ld bc,tgi_end-tgi_img
        ldir
        ld hl,tc_tile
        ld de,tc_tile+1
        ld bc,2*TC_SLOTS-1
        ld (hl),0FFh
        ldir
        ld a,i
        di
        ld hl,TG_GO
        ld (tc_get+1),hl
        ld a,0C3h               ; (jp nn)
        ld (tc_get),a
        jp po,m4w_tg
        ei
m4w_tg:
        ld a,(sth_pb)
        cp 0CDh
        ret z                   ; (on already)
        ld hl,w1_img
        ld de,W1_AT
        ld bc,w1_end-w1_img
        ldir
        ld hl,W1_GO
        ld (sth_pb+1),hl
        ld a,0CDh               ; (call nn: its operand first)
        ld (sth_pb),a
        ret
m4_sbx:                         ; (m3_sbx, map 2) IX -> his shot at its moved place: th_sboxes; weapon 1 by its own
        ld a,(ix+0)             ; boxes (w1_img's lists, here in FAR6)
        sub 16
        cp 16
        jp nc,th_sboxes
        and 7
        add a,a
        ld e,a
        ld d,0
        ld hl,w1i_pt
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld de,w1_img-W1_AT
        add hl,de
        jp tsb_b
m4_brk:                         ; (m3_brk's map 2 part: ld a,(ix+SO_TYPE) there) his punch lands on a crate or a drum:
        call pk_set             ; its spark (solid_punch $1A618: punch_spark_at, then sound $0B), as map 1's crates'
        ld a,(ix+SO_TYPE)       ; (msx/crates.asm ctp4)
        ret
m4_bfl:                         ; (m3_bfl's map 2 part: ld (m3_fli),a there) his punch lands on a bar: its spark too
        ld (m3_fli),a           ; (MAME m2s 340-341, m2s2 807-809)
        jp pk_set
m4_pc:                          ; (m3_brk's map 2 part: ld (m3_pc),a there; A = the crate's index + 1) the crate out of
        ld (m3_pc),a            ; every map row's mask at once: x_sd_in (RoboCop's probes, the walkers', the shots' and
        push af                 ; the bullets' stops) sees no wall from now, as solid_draw's same-call removal leaves
        push bc                 ; none for the next tick's player_ground; its state stays for the break's picture (b14)
        push de                 ; until m3_fin
        push hl
        ld hl,0FFFEh            ; (the mask to keep: all but its bit)
        dec a
        jr z,m4p2
        ld b,a
m4p1:   scf
        rl l
        rl h
        djnz m4p1
m4p2:   ex de,hl
        ld hl,PAL_RAM+SDR_MSK
        ld b,96
m4p3:   ld a,(hl)
        and e
        ld (hl),a
        inc hl
        ld a,(hl)
        and d
        ld (hl),a
        inc hl
        djnz m4p3
        pop hl
        pop de
        pop bc
        pop af
        ret
; --- (m2pf2) map 2's logic made cheaper: the same states, hits and events on every tick (docs/V9990_PLAN.md M2PF2)
m5_far:                         ; (m3_sbx's m5h_far, map 2) A = his shot's code (under 48), IX -> it: C when none of its
        cp 32                   ; boxes can meet bx_b where this tick's move takes it, else NC; A kept. Codes 0-31 (weapons
        jr nc,m5f_nc            ; 0, 2 and 1): shot_vel3's |vx| <= 12 px, 13 with add_88's carry; shot_boxes', shot_boxes2's
        push af                 ; and w1_img's |dx| + half w <= 24; a hit needs |x - bx_b's x| < bx_b's half w + 37, so
                                ; |x - bx_b's x| >= its half w + 40 is none (msx/enemies.asm shot_hit's PACE1 reject at
        ld l,(ix+2)             ; + 33, its shots not moved). Codes 32-47 (never made): NC, the whole test
        ld h,(ix+3)
        ld de,(bx_b)
        or a
        sbc hl,de
        call abs_hl
        ld a,(bx_b+4)
        add a,40
        ld e,a
        ld a,0
        adc a,a                 ; (any half width: DE = w + 40 whole, CF 0)
        ld d,a
        sbc hl,de
        jr c,m5f_in
        pop af
        scf
        ret
m5f_in: pop af
m5f_nc: or a
        ret
m5_miss:                        ; (m3_sbx) th_sboxes's miss: Z, A 0, CF 0
        xor a
        ret
tyq_tk:                         ; (jy2; tyq_m2 on a map other than 2, or no crowd slot free) the taker's own record: until
        ld a,(ix+0)             ; here the map's number, or a block's en_on, was looked up in its place: on map 4 type
        jp tr_of                ; $04's record, queue 3, map 3's slabs (msx/far17.asm): records 54 and 55's pair never came
        endif
        if J5S
; --- (hw63) the arcade's places of round 5's objects, kept once a tick (T5_N: before t5_ask, above)
t5_fix: db 0                    ; those that are no block here: the record, the camera's x (the port's) from which it is gone: the car
        dw 423-256
        db 1                    ; the six flights
        dw 871-256
        db 9
        dw 1183-256
        db 29
        dw 871-256
        db 59
        dw 1215-256
        db 68
        dw 1383-256
        db 79
        dw 1639-256
        db 92                   ; the bar (about there it has dropped)
        dw 1097-256
        if ($-t5_fix)-3*T5_FN
        error "msx/far6.asm: t5_fix is not T5_FN long"
        endif
t5_runs:                        ; where the others stand: the first one's place, the step, how many
        dw sl_blk
        db SL_LEN, 2
        dw XS_B2
        db SL_LEN, XS_N2
        dw XS_BB
        db SL_LEN, XS_N2B
        dw XS_B5
        db SL_LEN, XS_N5
        dw h_on
        db 1, 1
        dw LF_RAM               ; (SB_ON)
        db 1, 5
        dw EX5                  ; (T5_NE: up to here the spawner makes them, before the turns; from here on the turns do)
        db EX4_L, EX4_N
        dw eb_tab
        db EB_LEN, EB_N
T5_NE:     equ T5_NP+2+XS_N5T+1+5
        if ((SL_LEN|EX4_L|1)&16) | (EB_LEN-16)
        error "msx/far6.asm: t5_num knows the bullets' table by its step's bit 4"
        endif
        if XS_N2+XS_N2B+XS_N5-XS_N5T
        error "msx/far6.asm: t5_runs is not T5_LEN long"
        endif
t5_num:                         ; (x_sd_tk2) once a tick, after everybody's turn (BC, DE, HL kept)
        push bc
        push de
        push hl
        ld a,1
        ld (T5_C),a
        ld hl,t5_fix
        ld de,T5_N
t5f1:   ld c,(hl)
        inc hl
        push hl
        ld a,(de)
        inc a
        jr z,t5f9               ; (gone for good)
        dec a
        jr nz,t5f2
        ld a,c                  ; there from the tick in which the spawner has passed its record
        ld hl,sp_idx
        cp (hl)
        call c,t5_new
        jr t5f9
t5f2:   ld c,(hl)
        inc hl
        ld b,(hl)
        ld hl,(cam_x)
        or a
        sbc hl,bc
        jr c,t5f9
        ld a,0FFh
        ld (de),a
t5f9:   pop hl
        inc hl
        inc hl
        inc de
        ld a,e
        cp T5_NP&255
        jr nz,t5f1
        ld hl,t5_runs           ; the records' new ones get theirs while the places of who goes in this tick are still taken
t5r1:   ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        push bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ex (sp),hl              ; HL -> the run's first, C its step, B how many
t5r2:   ld a,(de)
        or a
        jr z,t5r3
        ld a,(hl)
        or a
        jr nz,t5r4
        ld a,(de)               ; gone: his number is free from the walk's end on (bit 7: t5_new)
        or 080h
        ld (de),a
        ld (T5_M),a
        jr t5r4
t5r3:   or (hl)
        call nz,t5_new
t5r4:   inc de
        ld a,b
        ld b,0
        add hl,bc
        ld b,a
        djnz t5r2
        pop hl
        ld a,e
        cp T5_NE&255
        jr nz,t5r1
        push hl
        ld hl,T5_M
        ld a,(hl)
        or a
        jr z,t5r7               ; (nobody has gone)
        ld (hl),b
        ld hl,T5_NP
        ld b,T5_NE-T5_NP
t5r5:   bit 7,(hl)
        jr z,t5r6
        ld (hl),0
t5r6:   inc hl
        djnz t5r5
t5r7:   pop hl
        ld a,1
        ld (T5_C),a
t5r8:   ld c,(hl)               ; what the turns have made: who is gone gives his number back at once
        inc hl
        ld b,(hl)
        inc hl
        push bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ex (sp),hl
t5r9:   ld a,(hl)
        bit 4,c                 ; (of the bullets' table the grenades alone, 64 on, are objects of the arcade's)
        jr z,t5s1
        and 0C0h
t5s1:   or a
        jr z,t5s2
        ld a,(de)
        or a
        call z,t5_new
        jr t5s3
t5s2:   ld (de),a
t5s3:   inc de
        ld a,b
        ld b,0
        add hl,bc
        ld b,a
        djnz t5r9
        pop hl
        ld a,e
        cp T5_C&255
        jr nz,t5r8
        pop hl
        pop de
        pop bc
        ret
t5_new: push hl                 ; DE -> its number: the lowest that nobody has, from T5_C on (A spent)
        push bc
        ld a,(T5_C)
t5n1:   call t5_has
        jr z,t5n2
        or 080h                 ; (who has gone in this very walk)
        call t5_has
        res 7,a
        jr nz,t5n3
t5n2:   inc a
        jr t5n1
t5n3:   ld (T5_C),a
        ld (de),a
        pop bc
        pop hl
        ret
t5_has: ld hl,T5_N              ; Z: somebody has the number A
        ld bc,T5_LEN
        cpir
        ret
        endif
