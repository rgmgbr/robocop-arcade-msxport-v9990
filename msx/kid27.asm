; msx/kid27.asm (included by msx/far22.asm with M7_ON 1; F12c2, 2026-11-27): map 7's kidnapper $27 (obj_27 $C45C, his
; actions $C4B4) and the OMNI president $28 (obj_28 $C6CA): their logic (docs/dossiers/F12_map7.md 4; MAME run6's log,
; build/dossier/F12_map7/run6). Their pictures are not drawn yet ($27 the $03 taker's VDP actor, $28 the hostage slot's
; sprites: tools/msxkid.py); his hits in action 8 and the end states are F12c3's.
; - obj_27 (V REA): his action, then his facing (+$14: RoboCop's x < his), then, from action 2 on, $28's speed = his
;   (+$0A: the drag; the engine moves both by it after the tick).
; - Actions (V the dossier; the ticks V run6): 1 waits for the camera past 512 (the port's 256); 2 (its first tick
;   spawns $25: msx/ed25.asm e5v_sp) walks right 2.0 a tick, 128 ticks, frames 1-3 every 3 ticks, and the next tick is
;   action 3's; 3 waits for the camera at 768 (the port's 512: t02_map7 gives the camera back once $25 and its missiles
;   are gone, k7_lk); 4: +$27 4, sound $41, 48 ticks; 5 walks left 1.5 for (random & 31) + 16 ticks; 6 stands 8 ticks
;   and fires once; 7 walks right 1.5 until x > camera + 224; 8 shows frame 4 16 ticks, fires once, +$27 5 (a target:
;   his only window); then 5 again.
; - obj_28 (V run6): frames 5 and 6 by turns every 9 ticks; from $27's action 4 on, +$27 1 (he stops RoboCop's shots),
;   0 while $27 shows frame 4.
        if V9K == 0             ; (ot2: msx/v9k/v9boss9.asm includes both, by their folder)
        include "kid27.inc"     ; (F12c15) the state's equates, shared with msx/kid27e.asm (FAR29)
        endif

k7_init:                        ; the boss point (msx/ed25.asm x_e25_vt's phase 0 to 1): $27 in action 1, $28 held
        ld hl,K7SL              ; (F12c4) his slot K7SL too: off (msx/bikevdp.asm bk_tick reads it from now on)
        ld b,KID_END-K7SL
        xor a
k7i0:
        ld (hl),a
        inc hl
        djnz k7i0
        ld hl,K7_X0
        ld (k7_x),hl
        ld (k8_x),hl
        ld a,1
        ld (k7_act),a
        ld (k7_f),a
        ld (k7_an),a
        ld (k7_face),a
        ld a,6
        ld (k8_f),a
        ld a,K8_PH
        ld (k8_an),a
        ret

k7_lk:                          ; t02_map7's locks: every lock while $25 or one of its missiles is about (cam_blk |= 0Fh,
        ld a,(e5_on)            ; $FFB540's), then the arcade's 4 alone (its state 5: $FFB540 = 4; V REA t02_map7), and
        cp 4                    ; the camera follows him to the map's end, 768 (the port's 512), where $27's action 3
        jp c,e5v_lk             ; waits ((F12c8) e5_on 4: he, his missiles and his two pages gone, msx/ed25pic.asm e7_free)
        ld a,4
        ld (cam_blk),a
        ret

k7_tick:                        ; every tick from the boss point (msx/ed25.asm e5v_27)
        ld hl,0
        ld (k7_dx),hl
        ld a,(k7_act)
        add a,a
        ld e,a
        ld d,0
        ld hl,k7_tab
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call k7_jp
        ld de,(k7_dx)           ; the engine's move: his x, and $28's from action 2 on (the drag)
        ld hl,k7_xf
        call k7_mv
        ld a,(k7_act)
        cp 2
        jr c,k7t1
        ld de,(k7_dx)
        ld hl,k8_xf
        call k7_mv
k7t1:
        ld hl,(rx)              ; his facing: RoboCop's x < his
        ld de,(k7_x)
        or a
        sbc hl,de
        ld a,0
        jr nc,k7t2
        inc a
k7t2:
        ld (k7_face),a
        ld a,(k7_act)           ; (F12c15) $27 gone ($FFB758 0): obj_28 runs v28_walk, not his held frames (k7_a10)
        cp 10
        ret nc
        ld hl,k8_an             ; $28's frames 5 and 6 every 9 ticks
        dec (hl)
        jr nz,k7t3
        ld (hl),9
        ld a,(k8_f)
        xor 3
        ld (k8_f),a
k7t3:
        ld a,(k7_act)           ; his shield from $27's action 4 on: open while $27 shows frame 4
        cp 4
        ret c
        ld a,(k7_f)
        cp 4
        ld a,0
        jr z,k7t4
        inc a
k7t4:
        ld (k8_sh),a
        ret
k7_jp:
        jp (hl)
k7_tab:
        dw k7_ret, k7_a1, k7_a2, k7_a3, k7_a4, k7_a5, k7_a6, k7_a7, k7_a8, k7_a9, k7_a10

k7_mv:                          ; HL -> a fraction, then its word: += DE (8.8, signed)
        ld a,d
        add a,a
        sbc a,a
        ld c,a
        ld a,(hl)
        add a,e
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,d
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,c
        ld (hl),a
k7_ret:
        ret

k7_go:                          ; A = the next action, its first tick to come
        ld (k7_act),a
        ld a,1
        ld (k7_new),a
        ld hl,0
        ld (k7_tk),hl
        ret

k7_first:                       ; NZ (and the flag cleared) on an action's first tick
        ld hl,k7_new
        ld a,(hl)
        ld (hl),0
        or a
        ret

k7_count:                       ; the action's ticks + 1: A = their low byte
        ld hl,(k7_tk)
        inc hl
        ld (k7_tk),hl
        ld a,l
        ret

k7_walk:                        ; frames 1-3 by turns every 3 ticks
        ld hl,k7_an
        dec (hl)
        ret nz
        ld (hl),3
        ld hl,k7_f
        ld a,(hl)
        inc a
        cp 4
        jr c,k7w0
        ld a,1
k7w0:
        ld (hl),a
        ret

k7_a1:                          ; (1, $C4F8) the camera past 512 (the port's 256): action 2, $25 armed (e5_on 1: its
        ld hl,(cam_x)           ; spawn at action 2's first tick)
        ld de,257
        or a
        sbc hl,de
        ret c
        ld a,1
        ld (e5_on),a
        ld a,2
        jp k7_go

k7_a2:                          ; (2, $C514) right 2.0 a tick, 128 ticks (256 px); the next tick is action 3's
        ld a,(k7_tk)
        cp 128
        jr c,k7a2m
        ld a,3
        jp k7_go
k7a2m:
        call k7_count
        ld hl,0200h
        ld (k7_dx),hl
        jp k7_walk

k7_a3:                          ; (3, $C57C) the camera at 768 (the port's 512)
        ld hl,(cam_x)
        ld de,512
        or a
        sbc hl,de
        ret nz
        ld a,4
        jp k7_go

k7_a4:                          ; (4, $C58E) +$27 4 (gravity, no target), sound $41, 48 ticks
        call k7_first
        jr z,k7a4t
        ld a,4
        ld (k7_tg),a
        ld a,041h
        call sfx
k7a4t:
        call k7_count
        cp 48
        ret c
        ld a,5
        jp k7_go

k7_a5:                          ; (5, $C5BC) left 1.5 a tick for (random & 31) + 16 ticks, frames 1-3
        call k7_first
        jr z,k7a5t
        ld a,4
        ld (k7_tg),a
        ld a,1
        ld (k7_f),a
        ld a,r                  ; (I) the arcade's random word $FF8008: the refresh register here
        and 31
        add a,16
        ld (k7_n),a
k7a5t:                          ; (F12c3, V REA $C5E2-$C614: the speed -1.5 stays through the last tick, which moves
        ld hl,0FE80h            ; him but skips the walk's frames; action 6's first tick clears it, $C622. The walk's
        ld (k7_dx),hl           ; counter, +$1D, is written by the walk only: it runs on through the actions, so k7_an
        ld hl,k7_n              ; is not set at an action's start)
        dec (hl)
        jp nz,k7_walk
        ld a,6
        jp k7_go

k7_a6:                          ; (6, $C616) still 8 ticks, one shot at the first
        call k7_first
        call nz,k7_fire
        call k7_count
        cp 8
        ret c
        ld a,7
        jp k7_go

k7_a7:                          ; (7, $C63C) right 1.5 while x <= camera + 224 (the port's cam_x + 480). F12c3, V REA:
                                ; the speed +1.5 set at its first tick stays through the tick that finds x past it, which
                                ; moves him once more but skips the walk's frames ($C66A), until action 8's first tick
                                ; clears it ($C6A4): every walk back ends at 995 (V run6). F12c2 tested 226 and did not
                                ; move in that tick: the same 995, one tick late
        call k7_first
        ld hl,0180h
        ld (k7_dx),hl
        ld hl,(cam_x)
        ld de,480
        add hl,de
        ld de,(k7_x)
        or a
        sbc hl,de
        jp nc,k7_walk
        ld a,8
        jp k7_go

k7_a8:                          ; (8, $C692) frame 4 for 16 ticks, one shot at the first, +$27 5 (a target); then 5
        call k7_first
        jr z,k7a8t
        ld a,4
        ld (k7_f),a
        ld a,5
        ld (k7_tg),a
        call k7_fire
k7a8t:
        call k7_hit             ; (F12c15) his only window (+$27 5): RoboCop's shots on him; a hit: action 9 from now
        ld a,(k7_act)
        cp 9
        ret nc
        call k7_count
        cp 16
        ret c
        ld a,4                  ; (V run6: action 5's first row shows +$27 4 already)
        ld (k7_tg),a
        ld a,5
        jp k7_go

k7_hit:                         ; (F12c15) out of FAR22 for its room (msx/far22.asm's B800h): msx/kid27e.asm in FAR29
        ld hl,FAR_AT+30         ; (msx/far29.asm j29_k7h) his hit test
        jr k7_f29
k7_a9:
        ld hl,FAR_AT+33         ; (j29_k7d) dying, then gone
        jr k7_f29
k7_a10:
        ld hl,FAR_AT+36         ; (j29_k7e) the end states
k7_f29:
        ld a,FAR29_BANK
        jp fx_far

k7_fire:                        ; obj_muzzle + proj_spawn: type 1 (msx/bullets.asm eb_fire: speed 22, its sound) from his
        ld a,(k7_f)             ; gun: (I) its tip in his pictures (tools/msxkid.py frames, facing left): frames 1-3
        cp 4                    ; (-30, -47), frame 4 (-46, -42); mirrored facing right. The direction: 8 left, 0 right
        ld c,-30
        ld b,-47
        jr nz,k7f0
        ld c,-46
        ld b,-42
k7f0:
        ld a,(k7_face)
        or a
        jr nz,k7f1
        ld a,c
        neg
        ld c,a
k7f1:
        ld a,b
        ld l,a
        add a,a
        sbc a,a
        ld h,a
        ld de,K7_Y
        add hl,de
        push hl
        ld a,c
        ld l,a
        add a,a
        sbc a,a
        ld h,a
        ld de,(k7_x)
        add hl,de
        pop de
        ld a,(k7_face)
        or a
        ld a,0
        jr z,k7f2
        ld a,8
k7f2:
        ld c,1
        jp eb_fire

; --- (F12c4) $27's picture: the $03 taker's machinery (msx/bikevdp.asm, class VM_TY2, the blob KD27 of tools/msxkid.py
; --rom) draws the slot K7SL, which bk_tick takes on map 7 from the boss point. The slot is on once $25 and its missiles
; are gone (k7_lk's test, e5_on 3): until then page 2's rows 0-5 and 8-13 are $25's homes (msx/ed25pic.asm), which the
; taker's home (rows 7-15) meets. Its fields: the mover's reads only (x, y, frame, facing; dead, speeds and air 0).
        if V9K == 0             ; (ot2) the V9990 edition draws both from the state above (msx/v9k/v9boss9.asm)
k7_slot:
        ld a,(e5_on)            ; ((F12c8) e5_on 4: msx/ed25pic.asm e7_free; M26's bytes are the tile cache's from then)
        cp 4
        jr c,k7s_off
        ld a,(k7_act)           ; (F12c15) dying or gone: nothing drawn (his frames 8 and 9 show nothing: V run6 snaps)
        cp 9
        jr nc,k7s_off
        ld a,VM_TY2
        ld (K7SL+en_type-en_on),a
        ld hl,(k7_x)
        ld (K7SL+SL_X),hl
        ld hl,K7_Y
        ld (K7SL+SL_Y),hl
        ld a,(k7_f)
        ld (K7SL+en_frame-en_on),a
        ld a,(k7_face)
        ld (K7SL+en_face-en_on),a
        ld a,1
        ld (K7SL),a
        ret
k7s_off:
        xor a
        ld (K7SL),a
        ret

k8_draw:                        ; (F12c9) $28 (option A, F12c2's face) in hardware sprites, shown with $27 (k7_slot: e5_on
        ld a,(e5_on)            ; 4): his EN2 picture (tools/msxenemies.py --arc, map 7's palette; the Makefile's
        cp 4                    ; m27enemies7) through sprite slot 1's draw block, as msx/crane.asm's riders: the
        ret c                   ; budget keeps RoboCop's layers and 8 a line (msx/budget.asm). Sprites are in front
        ld a,(sl_blk+SL_LEN)    ; of the play field, so in front of $27 (drawn there by the VDP), as in the arcade.
        or a                    ; Slot 1 taken by an enemy (none spawns past the boss point): not drawn this tick
        ret nz
        ld hl,en_on             ; the working block: $28's type, held frame (5-6, k7_tick), the drag's x, his y,
        ld b,SL_LEN             ; facing 0 (I: MAME run6 snap 0076 draws his sprites flipped where $27's facing
        xor a                   ; left are not: obj_draw's facing 0), palette and gun 0 (EN2's any-palette entry)
k8d0:
        ld (hl),a
        inc hl
        djnz k8d0
        inc a
        ld (en_on),a
        ld a,028h
        ld (en_type),a
        ld hl,(k8_x)
        ld (en_x),hl
        ld hl,K7_Y
        ld (en_y),hl
        ld a,(k8_f)
        ld (en_frame),a
        ld a,(k8_fc)            ; (F12c15) his facing (+$14): 0 held, 1 from $27's end (sub-state 6), v28_walk's after
        ld (en_face),a
        ld a,(cur_slot)
        push af
        ld a,1                  ; (slot 1's draw block: msx/enemies.asm db_ptr)
        ld (cur_slot),a
        ld hl,en_prep
        call fx_keep
        pop af
        ld (cur_slot),a
        ld hl,en_on             ; his block into slot 1's with en_on 0: free for the spawner, while the budget's
        ld de,sl_blk+SL_LEN     ; anchor (msx/budget.asm bsc_ax) and tools/checkframe.py read its x, y, type and
        ld bc,SL_LEN            ; frame
        ldir
        xor a
        ld (sl_blk+SL_LEN),a
        ld (en_on),a
        ret
        endif
        if KID-K7SL-K7SL_LEN
        error "msx/kid27.asm: KID is not right after K7SL"
        endif
