; msx/magnet.asm (included by msx/far14.asm, run from FAR14_BANK at A000h; F7t1e, 2026-11-22): map 4's magnets on their
; chains, $21 (obj_21 $927C, obj_21_sound $930A; REA; docs/ARCADE_ANALYSIS.md "$21, the magnet on a chain"). Not a
; type of the enemies' slots: the three records (2, 15 and 32 of map 4's list) are scenery that hurts, as the press's
; (msx/press.asm). Each magnet's life starts at the tick the spawner takes its record (sp_idx past it: task_07, then
; the object's first update in the same tick, as MAME's age 1), so msx/frame.asm runs x_mg_tick after en_update.
; - The tick (obj_21, then the move by +$0E): at its spawn +$38 = y, the drop at once: +$1A = 16 (+$3A), +12 px a
;   tick, +$27 3, sound $12; while the count is not 0 it counts down; at 0 the rise, -8 px a tick, +$27 1; rising
;   while its start y is less than y, else the drop again. MAME (F7t1b): 511 -> 715 in 17 ticks, 26 up to 507, 17 down
;   to 711, 25 up to 511: a 43 + 42 tick cycle.
; - Sound $12 at each drop's start when x is within (camera - 32, camera + 288] ($930A; cam_x + 256 the arcade's).
; - Its hit box ($D334 for $21 -> $D120: (0, -4, 8, 4)), the bottom's middle, a target in both states (+$27 bit 0):
;   armoured ($4B74): his weapon 0 and 1 shots are spent on it with $1D (sound class 2, $4C90), weapon 2 goes through,
;   weapon 3 (12) and his punch (4: the MSX2 edition's, not the arcade's) kill it (energy 1); its touch only while it drops (+$27 bit 1), the same box: his
;   loss 20 (x DAMAGE_X), knocked back 32 (the thugs' touch rule: msx/enemies.asm eh_touch).
; - Killed: 1,000 points ($1DBA + 4 x $51, the score code type + $30: 00001000h), its death script $50FE (F2,1 FF: one
;   explosion, the pair 2 ticks, then gone): the crates' explosion at (x, y + 8) (msx/boom.asm through bm_req) with $25.
; - The picture: msx/magvdp.asm (F7t1f).
MGS:       equ LF_RAM+56       ; C138h: 3 slots of MG_LEN in the lifts' slots 4-5 map 4 leaves free (msx/lift_far.asm
MG_LEN:    equ 8               ;   x_lift_init clears them at the map's start)
MG_ST:     equ 0               ; 0 not spawned, 1 down, 2 up, 3 dying, 4 gone
MG_C:      equ 1               ; the drop's count (+$1A), the death's ticks
MG_Y:      equ 2               ; y (word, the arcade's world)
MG_X:      equ 4               ; x (word)
MG_DY:     equ 6               ; (F7t1f) its picture: the y drawn less 480 (0: none; msx/magvdp.asm)
MG_DC:     equ 7               ;   the columns drawn (bits 5-7: column C - 1, the chain's C, C + 1), the first row (0-4)
                               ; (its start y, the records' +$38, is mg_tab's)
MG_DROP:   equ 16              ; the records' +$1A
        if MGS+3*MG_LEN > LVD
        error "msx/magnet.asm: the magnets' slots reach the lift's picture (LVD)"
        endif

x_mg_tick:                      ; (msx/frame.asm after en_update, the R800 only: TM1) map 4's magnets
        ld a,(st_map)
        cp 4
        ret nz
        if V9K
        call en_wait            ; (jy5) the objects wait while he draws his gun at the round's start, the magnets too
        ret nz                  ; (task_19; MAME j4x: the first one still at y 523 to tick 35; it ran 34 ticks ahead here)
        endif
        ld ix,MGS
        ld hl,mg_tab
        ld b,3
mgt1:
        push bc
        push hl
        call mg_one
        pop hl
        ld de,5
        add hl,de
        ld de,MG_LEN
        add ix,de
        pop bc
        djnz mgt1
        jp mv_want1             ; (F7t1h) the tick's want for mg_late5 (msx/magvdp.asm)

mg_tab:                         ; record index, x, y (spawnlist.py, map 4)
        db 2
        dw 487, 511
        db 15
        dw 711, 495
        db 32
        dw 1239, 511

mg_one:                         ; IX -> a slot, HL -> its mg_tab entry
        ld a,(ix+MG_ST)
        or a
        jr nz,mo_live
        ld a,(sp_idx)           ; not yet: born when the spawner has taken its record (sp_idx past it)
        cp (hl)
        ret c
        ret z
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (ix+MG_X),e
        ld (ix+MG_X+1),d
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (ix+MG_Y),e
        ld (ix+MG_Y+1),d
        jr mo_drop              ; (its first update: the drop at once)
mo_live:
        cp 3
        jr nc,mo_dying
        dec a
        jr nz,mo_up
        ld a,(ix+MG_C)          ; 1: down while the count is not 0
        or a
        jr z,mo_rise
        dec (ix+MG_C)
        ld de,12
        jr mo_move
mo_rise:
        ld (ix+MG_ST),2
        ld de,-8
        jr mo_move
mo_up:
        inc hl                  ; 2: up while its start y (mg_tab's) < y
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld e,(ix+MG_Y)
        ld d,(ix+MG_Y+1)
        or a
        sbc hl,de
        ld de,-8
        jr c,mo_move
mo_drop:
        ld (ix+MG_ST),1
        ld (ix+MG_C),MG_DROP
        call mg_sound
        ld de,12
mo_move:
        ld l,(ix+MG_Y)
        ld h,(ix+MG_Y+1)
        add hl,de
        ld (ix+MG_Y),l
        ld (ix+MG_Y+1),h
        call mg_near            ; (F7t1h) off the screen no shot, punch or touch reaches it
        ret nc
        if V9K                  ; (jy5) his shots (msx/press.asm x_msh, in FAR12): 0 and 1 spent with $1D, 3 kills it; never his
        call mg_box             ; punch (REA punch_ok $4CF6[$21] 0; MAME j4f: its box in his fist's for 15 ticks, its energy
        push ix                 ; still 1), and beside it his attack shoots
        ld c,01Dh
        ld a,FAR12_BANK
        ld hl,msh12
        call fx_far
        pop ix
        cp 3
        jp z,mg_kill
        else
        call mg_shots
        ret c
        call mg_punch
        ret c
        endif
        ld a,(ix+MG_ST)
        dec a
        ret nz                  ; (its touch only while it drops: +$27 3)
        jp mg_touch
mo_dying:                       ; 3: its death script's pair (F2,1: 2 ticks), then gone
        ret nz
        dec (ix+MG_C)
        ret nz
        ld (ix+MG_ST),4
        ret

mg_sound:                       ; $930A: $12 when x is within (camera - 32, camera + 288]
        ld l,(ix+MG_X)
        ld h,(ix+MG_X+1)
        ld de,(cam_x)           ; (cam_x: the map's x, the arcade's less 256)
        or a
        sbc hl,de
        ld de,224+1
        or a
        sbc hl,de               ; x - (camera - 32) - 1, camera = cam_x + 256: 0 to 319
        ld de,320
        or a
        sbc hl,de
        ret nc
        if V9K                  ; (hw62h) not in the round's first tick, whose picture READY? covers for 1.2 seconds: the opening asks for the
        ld a,(V9_HOLD)          ; hum itself, 8 frames before the shutter's $30, as in the arcade (msx/v9k/v9shut4.asm sho2; $12 at frame 291,
        dec a                   ; $30 at 299)
        ret z
        endif
        ld a,012h
        jp sfx

mg_near:                        ; (F7t1h) C when its x is within 48 px of the screen (cam_x + 256 to + 511)
        ld l,(ix+MG_X)
        ld h,(ix+MG_X+1)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-(256-48)
        add hl,de               ; (x - cam_x - 208: 0 to 351 near)
        ld de,352
        or a
        sbc hl,de
        ret

mg_box:                         ; bx_b = its box ($D120): centre (x, y - 4), half 8 x 4
        ld l,(ix+MG_X)
        ld h,(ix+MG_X+1)
        ld (bx_b),hl
        ld l,(ix+MG_Y)
        ld h,(ix+MG_Y+1)
        ld de,-4
        add hl,de
        ld (bx_b+2),hl
        ld hl,4*256+8
        ld (bx_b+4),hl
        ret

mg_touch:                       ; its touch while it drops: his loss 20, knocked back 32 from its x
        ld a,(r_seq)            ; (the thugs' rule: msx/enemies.asm eh_touch)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        cp 6
        ret z
        call robo_body
        call mg_box
        call box_hit
        ret z
        ld a,20*DAMAGE_X
        call robo_loss
        ld l,(ix+MG_X)
        ld h,(ix+MG_X+1)
        ld (r_kfrom),hl
        ld a,32
        ld (r_knock),a
        ret

        if V9K == 0
mg_punch:                       ; his fist over its box (msx/solids.asm sd_fist's rule): punching, 4 kills it; else
        ld a,(r_state)          ; his attack punches. Carry: killed
        cp 2
        ret nc
        ld a,(r_aim)
        or a
        ret z
        call fist_box
        call mg_box
        call box_hit
        jr z,mp_no
        ld a,(r_f236)
        bit 1,a
        jr nz,mg_kill
        ld a,1
        ld (close_any),a
mp_no:
        or a
        ret

mg_shots:                       ; his shots on its box (msx/far6.asm th_scan's rule): weapons 0 and 1 spent with $1D,
        ld iy,shots             ; 2 through it, 3 kills it. Carry: killed
        ld b,NSHOTS
ms0:
        push bc
        ld a,(iy+0)
        cp 0FFh
        jr z,ms9
        ld l,(iy+2)             ; (F7t1h) a shot 40 px or more off its x: no box of it reaches the magnet's (weapon
        ld h,(iy+3)             ; 3's half width 24 + its 8 the widest)
        ld e,(ix+MG_X)
        ld d,(ix+MG_X+1)
        or a
        sbc hl,de
        ld de,40
        add hl,de
        ld de,80
        or a
        sbc hl,de
        jr nc,ms9
        ld a,(iy+0)
        call mg_wpn
        cp 2
        jr z,ms9
        push af
        call mg_sbox
        pop bc
        jr z,ms9
        ld a,b
        cp 3
        jr z,ms_kill
        ld (iy+0),0FFh          ; weapons 0 and 1: spent, one shot less on the screen, the sound
        ld hl,r_nshots
        ld a,(hl)
        or a
        jr z,ms1
        dec (hl)
ms1:
        ld a,01Dh
        call sfx
ms9:
        ld de,SHOT_LEN
        add iy,de
        pop bc
        djnz ms0
        or a
        ret
ms_kill:
        pop bc
        endif
mg_kill:                        ; killed: 1,000 points, the explosion at (x, y + 8) with $25, 2 ticks, gone
        ld (ix+MG_ST),3
        ld (ix+MG_C),2
        ld de,01000h
        call score_de
        ld l,(ix+MG_Y)
        ld h,(ix+MG_Y+1)
        ld de,8
        add hl,de
        ex de,hl
        ld l,(ix+MG_X)
        ld h,(ix+MG_X+1)
        call mg_boom
        ld a,025h
        call sfx
        scf
        ret

mg_boom:                        ; HL = x, DE = y: msx/ram2.asm bm_req's way (RAM2 is not in main_labels; msx/far10.asm's
        if V9K                  ; $08): the first of BM_Q0 and BM_Q1 free, none while ED-209's bytes are taken or both
        jp ex_spawn             ; are. (jy5) The V9990 edition: the explosions' table (msx/ram2.asm x_exs4; the magnets are
        endif                   ; map 4's alone)
        ld a,(ED_PH)
        or a
        ret nz
        push hl
        ld hl,BM_Q0
        ld a,(hl)
        inc hl
        or (hl)
        dec hl
        jr z,mgb1
        ld hl,BM_Q1
        ld a,(hl)
        inc hl
        or (hl)
        dec hl
        jr z,mgb1
        pop hl
        ret
mgb1:
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
        inc hl
        ld (hl),e
        ret

        if V9K == 0
mg_wpn:                         ; A = a shot's code: A = its weapon (msx/far6.asm th_wpn: 0-7 weapon 0, 8-15 weapon 2,
        cp 8                    ; 16 on the code's bits 4-5)
        jr c,mw0
        cp 16
        jr c,mw2
        rrca
        rrca
        rrca
        rrca
        and 3
        ret
mw0:
        xor a
        ret
mw2:
        ld a,2
        ret

mg_sbox:                        ; IY -> a shot, A = its weapon (0, 1 or 3): NZ when one of its boxes meets the magnet's
        push af                 ; (msx/far6.asm th_sboxes)
        call mg_box
        pop af
        cp 3
        ld hl,sbw3
        jr z,msb_b
        ld a,(iy+0)
        and 31
        ld e,a
        ld d,0
        ld hl,shot_kind3
        add hl,de
        ld a,(hl)
        add a,a
        ld e,a
        ld hl,shot_boxes
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
msb_b:
        ld b,(hl)
        inc hl
msb1:
        push bc
        ld a,(hl)               ; dx
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld c,(iy+2)
        ld b,(iy+3)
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
        ld c,(iy+5)
        ld b,(iy+6)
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
        djnz msb1
        xor a
        ret
        endif
