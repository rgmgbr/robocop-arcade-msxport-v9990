; msx/v9k/v9gate.asm (K4f, 2026-12-02; included by msx/v9k/v9boot.asm: the far bank FAR30, run at A000h): the crowd gate.
; The user's rule (2026-12-02, option 1): when the crowd would pass 16 sprites on a line, the next enemy waits out of the
; window until there is room (one dies or moves away); every character is shown, in its own colours, without flicker.
; It is the rule for every map; G_MAPS names the maps whose gate is built (map 1, K4f). docs/V9990_PLAN.md, K4f.
; - Where: the spawn queues. msx/enemies.asm spt_q asks v9g_gate (through g_hook) before a queue's head comes into a free
;   slot (the street slot, the up-high slot, the field slots, the crowd slots: every enemy of map 1 comes that way). No
;   room on its lines: it stays in its queue, never spawned (never seen, never acting on RoboCop), and comes at the first
;   tick with room, placed as any waiting enemy is (msx/enemies.asm spt_rec: from its edge, moved by the camera's move
;   since its record came into view; a gunman up high rises in the view; msx/ram2.asm x_q_exp drops none on a gated map).
; - The room on a line of the head's first picture (frame 1, its record's palette): the last picture's count as shown
;   (LINECNT: the HUD, RoboCop, his shots, the bullets, the props, ED-209, the enemies), less the enemies' entries in that
;   picture, plus every live enemy's cells now, wherever it is (one that came in the last ticks and has not walked into
;   the window yet counts: no two come into the same room), plus the head's own cells, plus each walker's death ($2B,
;   $01, $1D, the head too: lying it is 4 a line on its feet's band, K4a; g_feet keeps 4 there less its lowest row's
;   cells), plus the motorcycle ahead (g_ahead: a $05 among the spawner's next 4 records within 768 pixels, its frame-1
;   cells: it is never held, so its room is kept before it comes); the head comes when every one of its lines stays
;   within 16 - its margin. The margin is for what grows with nothing coming in: RoboCop's wide frames, his shots and the
;   bullets, an enemy's frame wider than its first, ED-209 and its bullets, walkers that close in on RoboCop's line and die
;   there. The street's queue (0: the walkers $2B, $01, $1D) keeps G_MARGIN_W (6) free, the others G_MARGIN (3). K4f's
;   runs: margins 2 and 4 without g_feet and g_ahead let lines pass 16 at the cross street; 3 with them none there, but a
;   long run passed 16 (17-18 a line) at the round's end (walkers closing in, ED-209 and its bullets) and at camera 1066.
; - One decision a queue a tick (g_tick, counted by msx/enemies.asm g_spw): a head refused waits the whole tick.
; - Deterministic for the same keys: a decision reads the last picture's counts, so it is taken only in a tick right after
;   a picture. v9g_more (msx/frame.asm tk_more) ends a burst of ticks before any tick that may decide: while a queue holds
;   an enemy, or while the spawner's next record is within reach of the next tick's camera.
; - Never held (g_never): the motorcycle and its rider ($05); the hostage's taker and the hostage ($03, $04) and map 2's
;   van children (records 68 on), for the maps whose gates come later. RoboCop, his shots, ED-209, the police car, the
;   props, the crates' explosion and the boss's arrival never come through the queues, so the gate never sees them.
; - (K4g) ED-209 and its shells: their room kept ahead (g_ed), from the camera it comes at until it is gone: the most its
;   picture puts on each line (body, gun, smoke, any frame) and its 3 shells on every line a shell can fall through, in
;   place of its last picture's entries. On its legs' lines that leaves no room for a street walker with the street's
;   margin (6 + 3 shells + RoboCop's 2-3 over 16), so the street's walkers wait through its fight; the gunmen up high
;   come as its top rows and smoke leave room. The rest of the never-held list grows a line by little: the police car
;   and the crates are props ((b) or (c) as before), the crates' explosion is 3 a line at most in place of its crate,
;   his shots 3 at most on his gun's line (within the margins); map 1 has no hostage.
; - (K4i) The round's opening (V9_HOLD: msx/game.asm till msx/v9k/v9boot.asm v9b_open's end): no picture of the round
;   yet (the renderer's counts are the last round's, or power-on RAM's) and nothing on the window but what comes now: the
;   heads come, as the arcade's first group does at its first tick. The street's margin is G_MARGIN_W (K4i's runs:
;   docs/V9990_PLAN.md).
; - (K4k) ED-209 at the arcade's time (test ROM 24's): its room kept from the camera's end for every queue (g_edon); the
;   heads that wait for it come when its lines have room, in its fight or after it. Its entrance alone may wait (v9g_edin,
;   msx/ed209.asm et_come at its count 16, G_EDIN ticks at most): while its picture and shells would put a line of the
;   window over 16 with what is there. An object in the air (the motorcycle's jump, a walker's jump, a gunman's fall) is
;   counted where it lands too, on the street's ground (g_live, G_GND): K4j's 6 pictures over 16 were the motorcycle
;   landing on lines a walker let in during its jump had taken.
; - (K4m) Each enemy's room by its type's pictures (V9_ENVT, tools/v9k/mkv9game.py; g_env): on each line, the most
;   cells any of its pictures puts there (every frame, kind and facing: its walk, its attacks, its death flung up, lying
;   4 wide; the motorcycle's with its explosions'), from its y, as an upper bound in 6 pieces at most. The head counts
;   its room at its record's y (its lines: g_espan), a live enemy its room where it is and, above the street's ground
;   in the air, dying or within 64 px of it, where it lands (G_GND) too; the motorcycle ahead its room at its record's
;   y. K4m's sweep (tools/v9k/k4m): with frame 1, the frame now and the death's room on the frame's lowest band, the
;   pictures after a decision passed its prediction by up to 9 a line (thugs flung up and lying, the motorcycle's
;   frames, frames 10 lines lower than frame 1's), and the motorcycle's scene put 17-18 on lines 172-174.
; - (K4m) A queue refused in this tick already waits at once (the same test as gg1's, before the pushes and the banks).
; - The record (the checks' labels): g_came (DE = the ticks the enemy that comes now waited); g_nh holds, g_sw their ticks
;   summed, g_mw the longest (from power-on: msx/v9k/v9boot.asm's renderer RAM is not cleared between rounds).

; - (CR4, test ROM 42) Before the cross street (G_CR4X), the gate by exact reserves (CR3's design A2), margin 0: a head
;   comes when every line
;   of its reserve stays within 16 with everything else's reserve: the HUD's entries now and its growth (G_HUDM, the one
;   bound not proven), RoboCop's room through his jumps (and a crate's top while crates may be on the window), his shots
;   and the spark (weapon 1's fan while he may hold it), the bullets and grenades in flight, every live enemy's reserve
;   (its room for the rest of its life: its hops, falls and jumps, its death lying; a shooter's bullets to come), the
;   play field's explosion where one may come, the motorcycle about to come, ED-209 and its shells while kept. The
;   reserves: tools/v9k/mkv9game.py write_cr4_reserves (v9cls.inc). docs/V9990_PLAN.md, CR4.
G_MAPS:   equ 03h               ; the maps with the gate (bit m - 1: map m): map 1's (K4f) and map 2's (m2tg, g2_gate)
G_MAP1:   equ 01h               ; (m2tg) the maps whose gate reads the last picture (g_map: K4f's, with tk_more's picture
                                ; before each tick that may decide); map 2's reads the logic's state only (g2_gate)
        if (G_MAPS & G_MAP1) != G_MAP1
        error "msx/v9k/v9gate.asm: G_MAP1 outside G_MAPS"
        endif
G_CR4X:   equ 560               ; (CR4) the exact reserves on the street's first part: camxw (cam_x + 256) under 560, so
                                ; cam_x under 304, the street's thugs alone. Not cr1_ana.py's "before the cross street"
                                ; (cam_x under 560, camxw under 816: CR5's correction of CR4's comment, the ROM unchanged).
                                ; From camxw 560 on test ROM 41's test (CR4's runs with the exact
                                ; reserves everywhere: the gunmen's falls and bullets to come, the crates' explosions and
                                ; weapon 1 left the street after the cross street at 1.2 enemies and ED-209 never came)
G_MARGIN: equ 3                 ; sprites a line kept free for what grows on the window with nothing coming in
G_MARGIN_W: equ 6               ; the same for the street's queue (0): its walkers close in on RoboCop's line and lie 4 wide
                                ; (K4f's 6 kept: K4i's runs with 2 let a line reach 19-20 after an entry at 14 or less, a
                                ; rise of 6, though each hold of test ROM 24 let in alone passed no line over 16)
g_cl:     equ g_mx              ; (CR4) word: the head's reserve (g_mx, g_gy, g_bot and g_mc are K4f's, no longer used by
g_cy:     equ g_gy              ;   the head's test): its y, the past-last line of its span, the window's flags (g_zone:
g_s1:     equ g_bot             ;   bit 0 crates on or near the window, 1 weapon 1 possible, 2 a crate's explosion
g_zf:     equ g_mc              ;   possible, 3 a grenade's)
G_EDIN:   equ 150               ; (K4k) the most ticks ED-209's entrance waits for room on its lines (v9g_edin)
G_GND:    equ 479               ; (K4k) map 1's street, the ground an object in the air lands on (msx/bike.asm: the
                                ; motorcycle's jump; a walker's jump, a gunman's fall: en_air). (K4m) A number, not
                                ; G_EDY: an equate naming one defined further down is 0 here (z80asm), so K4k's
                                ; landings were counted at world y 0, off the window (the motorcycle's scene's lines
                                ; over 16); G_EDY's definition checks that they agree
        if GWORK != 3000h-128   ; (M1I) msx/v9k/v9boot.asm LC_SAVE (2F80h, 256) is GWORK and msx/v9k/v9ovf.asm OBJB (3000h)
        error "msx/v9k/v9gate.asm: GWORK is not LC_SAVE's 2F80h"
        endif
SP_APN:   equ 7                 ; (K4k) the street's records waiting apart at most (sp_ap; then the spawner waits, K4i)
        if (sp_ap < V9_MARK+4) | (g_nof > 3FFFh) | (g_nof != g_edin+1) | (g_edin != sp_ap+SP_APN)
        error "msx/v9k/v9gate.asm: sp_ap, sp_apc, g_edin not in page 0's bytes past V9_MARK"
        endif

; --- the gate (msx/enemies.asm g_hook, spt_q): C = a slot's queue (0 the street's, 1 up high, 2-6 the field slots'), its head
; waiting for a free slot: CY it comes now, NC it waits (BC spent: g_hook keeps them; IX, IY kept; 8000h's bank kept)
v9g_gate:
        call g_map
        jr c,gg_on
        jp g2_gate              ; (m2tg) no gate that reads the last picture here: map 2's own (g2_gate), else none
        nop                     ; (never run: the room of the 6 bytes before m2tg, now g2_gate's no-gate path)
        nop
        nop
gg_on:  ld a,1
        ld (g_on),a
        if CR2W == 1
        ld a,(st_one)           ; (CR2, test ROM 41; the user, 2026-12-12: no enemy comes at or after ED-209's death, the
        or a                    ; boss's: the round ends there, as the arcade's t02_map1) from its energy 0 (ED_PH 2 with
        jr z,gg_ed0             ; msx/ed209.asm ex_hp, EDO+15 = tc_slot+15, at 0) and through ED_PH 3-4 every queue's head
        ld a,(ED_PH)            ; waits (NC)
        cp 3
        ret nc
        cp 2
        jr nz,gg_ed0
        ld a,(tc_slot+15)
        or a
        ret z
gg_ed0:
        endif
        ld a,(V9_HOLD)          ; (K4i) the round's opening: no picture of the round yet, nothing on the window: it comes
        dec a                   ; (M1I: V9_HOLD 1-7Fh only. A new life's hold, bit 7 from msx/v9k/v9boot.asm v9b_lclose's
        cp 7Fh                  ; end to v9b_lopen's, decides as a play tick, on the death's last picture's counts kept
        ret c                   ; through the closing, as test ROM 31, which had no hold there) (CY: it comes)
        ld a,c                  ; (K4m) its queue refused in this tick already (gg_go's tests, in its order): it waits, no
        cp 3                    ; pushes, no bank (K4l's profile: these refusals, one a free slot, about 0.7 ms a tick)
        jr c,gge0
        ld a,2
gge0:   inc a
        ld b,a
        xor a
        scf
gge1:   rla
        djnz gge1
        ld b,a
        ld a,(g_tick)
        ld hl,g_rtk
        cp (hl)
        jr nz,gge2
        ld a,(g_ref)
        and b
        ret nz                  ; (NC)
gge2:   push ix
        push iy
        ld a,(sh_8)
        push af
        call gg_go
        pop de                  ; (D = the caller's bank at 8000h; the result's flags kept)
        push af
        ld a,d
        call map8
        pop af
        pop iy
        pop ix
        ret

g_map:                          ; CY: the round's map has map 1's gate, the one that reads the last picture (A, B spent)
        ld a,(st_map)
        ld b,a
        ld a,G_MAP1
gmp1:   rrca
        djnz gmp1
        ret

gg_go:  ld a,c                  ; (the field slots 2-6 share queue 2)
        cp 3
        jr c,gg0
        ld c,2
gg0:    ld a,(g_tick)           ; a new tick: no refusal yet
        ld hl,g_rtk
        cp (hl)
        jr z,gg1
        ld (hl),a
        xor a
        ld (g_ref),a
gg1:    ld a,c                  ; B = the queue's bit
        inc a
        ld b,a
        xor a
        scf
gg1b:   rla
        djnz gg1b
        ld b,a
        ld a,c
        ld (g_q),a
        ld a,(g_ref)            ; its head refused in this tick already: it waits (NC)
        and b
        ret nz
        ld a,(g_cert)           ; (K4g) its head refused for good while ED-209's room is kept (the static count, no
        and b                   ; picture read: the same answer in every tick): it waits again at once
        jr z,gg1d
        push bc
        call g_edon
        jp c,gg_no
        pop bc
        ld a,b                  ; (its room no longer kept: decided again)
        cpl
        ld hl,g_cert
        and (hl)
        ld (hl),a
gg1d:   push bc
        call spq_of             ; HL -> the queue: count, head, records
        inc hl
        ld e,(hl)
        inc hl
        ld d,0
        add hl,de
        ld a,(hl)               ; its head's record (bit 7: a replacement)
        and 07Fh
        ld b,a
        ld a,(st_map)           ; (map 2's van children, records 68 on: never held)
        cp 2
        jr nz,gg1c
        ld a,b
        cp 68
        jp nc,gg_yes
gg1c:   ld a,b
        call sp_rec             ; IX -> it (its map's list at 8000h)
        ld a,(ix+0)
        call g_never
        jp z,gg_yes
        ld (g_ty),a
        ld hl,(camxw)           ; (CR4) before the cross street: the exact reserves (gg_cr4); from it on, test ROM 41's
        ld de,G_CR4X
        or a
        sbc hl,de
        jr c,gg_cr4
        ld l,(ix+8)             ; (K4m) its room (V9_ENVT, g_env) at its record's y: every picture its type shows there, on
        ld h,(ix+9)             ; its room's lines (g_espan); frame 1 and its death's room before (K4m's sweep: pictures
        ld (g_mx),hl            ; after a decision passed its prediction by up to 9 a line)
        call g_espan
        jp c,gg_yes             ; (none on the window's lines)
        ld a,(g_n)
        ld b,a
        ld hl,GWORK
        xor a
go3:    ld (hl),a
        inc l
        djnz go3
        ld a,(g_ty)
        ld hl,(g_mx)
        call g_env
        call g_edon             ; (K4g) ED-209's room kept (never held: from the camera it comes at until it is gone):
        jr nc,go3a              ; its picture's most and its shells' on the head's lines first, the static count; over
        if CR6W                 ; with it the head is refused for good (no picture read: tk_more draws none for it).
        ld a,(g_q)              ; (CR6W 1, CR6's lab build) the field slots' queue (map 1's record 48) in its fight: ED-209
        cp 2                    ; by its last picture, as this gate counts everything else (not proven)
        jr z,go3a
        endif
        call g_edadd
        call g_over
        jp c,gg_cert
        call g_edsub            ; (then its last picture's entries and its shells' out of the counts below)
go3a:   call g_lines            ; + the last picture's counts
        call g_satsub           ; - the last picture's enemies
        call g_live             ; + every live enemy's cells now (and a living walker's death's room)
        call g_ahead            ; + the motorcycle's first picture while it is about to come (it is never held)
        call g_over             ; the street's queue keeps G_MARGIN_W free, the others G_MARGIN
        jp c,gg_no
        jp gg_yes
gg_cr4: ld a,(g_ty)             ; (CR4) its reserve (v9cls.inc, g_ccls: its room for the rest of its life by its type,
        ld b,(ix+1)             ; variant, gun and y, its bullets to come with it) at its record's y, on its lines
        ld c,(ix+12)            ; (g_cspan: all of them, in passes of 128 at most)
        ld e,(ix+8)
        ld d,(ix+9)
        ld h,0
        call g_ccls
        jp z,gg_yes             ; (none listed)
        ld (g_cl),hl
        ld (g_cy),de
        call g_cspan
        jp c,gg_yes             ; (none on the window's lines)
        call g_zone
gp1:    ld a,(g_top)            ; a pass: from g_top, 128 lines at most
        ld b,a
        ld a,(g_s1)
        sub b
        cp 129
        jr c,gp2
        ld a,128
gp2:    ld (g_n),a
        ld b,a
        ld hl,GWORK
        xor a
gg3:    ld (hl),a
        inc l
        djnz gg3
        ld hl,(g_cl)
        ld de,(g_cy)
        call g_cadd
        call g_edon             ; (K4g) ED-209's room kept (never held: from the camera it comes at until it is gone):
        jr nc,gg3a              ; its picture's most and its shells' on the head's lines first, the static count; over
        call g_edadd            ; with it the head is refused for good (no picture read: tk_more draws none for it)
        call g_ovr0
        jp c,gg_cert
gg3a:   call g_hudr             ; (CR4) + the HUD's entries now (HLINE) and its growth (G_HUDM)
        call g_rob              ; + RoboCop's room (his jumps, a crate's top while crates may be on the window)
        call g_shot             ; + his shots and the spark (weapon 1's fan while he may hold it)
        call g_bul              ; + the bullets and grenades in flight (ED-209's shells in g_edadd)
        call g_livc             ; + every live enemy's reserve
        call g_boom             ; + the play field's explosion where one may come
gg_ah:  call g_ahc              ; + the motorcycle about to come (it is never held)
        call g_ovr0             ; every line within 16 (margin 0)
        jp c,gg_no
        ld a,(g_n)              ; the next pass
        ld b,a
        ld a,(g_top)
        add a,b
        ld (g_top),a
        ld b,a
        ld a,(g_s1)
        cp b
        jr z,gg_yes
        jr nc,gp1
gg_yes: pop bc                  ; it comes: its wait counted
        ld a,c
        call g_wptr
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,d
        or e
        jr z,gy9
        xor a
        ld (hl),a
        dec hl
        ld (hl),a
        ld hl,(g_nh)
        inc hl
        ld (g_nh),hl
        ld hl,(g_sw)
        add hl,de
        ld (g_sw),hl
        ld hl,(g_mw)
        or a
        sbc hl,de
        jr nc,g_came
        ld (g_mw),de
g_came: scf                     ; (the checks' label: C = the queue, DE = the ticks the enemy that comes now waited)
        ret
gy9:    scf
        ret
gg_no:  pop bc                  ; it waits: its queue refused for this tick, one more tick of its head's wait
        ld a,(g_ref)
        or b
        ld (g_ref),a
        ld a,c
        call g_wptr
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc de
        ld (hl),d
        dec hl
        ld (hl),e
        or a
        ret

gg_cert:
        ld hl,g_cert            ; (K4g) refused for good while ED-209's room is kept
        ld a,(g_q)
        inc a
        ld b,a
        xor a
        scf
ggc1:   rla
        djnz ggc1
        or (hl)
        ld (hl),a
        jr gg_no

g_ovr0: ld c,17                  ; (CR4) CY: a line of the pass reaches 17 (margin 0)
        jr gov0
g_over: ld a,(g_q)              ; CY: a line of the span reaches 17 less the queue's margin (the street's G_MARGIN_W)
        or a
        ld c,17-G_MARGIN
        jr nz,gov0
        ld c,17-G_MARGIN_W
gov0:   ld hl,GWORK
        ld a,(g_n)
        ld b,a
        ld e,0                  ; (K4l) E: the line's count, the differences summed
gov1:   ld a,e
        add a,(hl)
        ld e,a
        cp c
        jr nc,gov2
        inc l
        djnz gov1
        or a
        ret
gov2:   scf
        ret

g_wptr: add a,a                 ; A = a queue: HL -> its head's wait (DE spent)
        ld l,a
        ld h,0
        ld de,g_wt
        add hl,de
        ret

g_never:                        ; A = a type: Z when it is never held
        cp 005h                 ; the motorcycle and its rider
        ret z
        cp 003h                 ; the hostage's taker and the hostage (maps 2-7: a script's pair)
        ret z
        cp 004h
        ret

; --- an object's picture as msx/v9k/v9r.asm os_vis and ent_rec, pic_rec find it (keep them in step)
g_pic:                          ; A = type, B = flash, C = palette, D = frame, E = +$1E, L = facing: HL = its ENTAB number,
        cp 040h                 ; CY none (8000h's bank spent)
        ccf
        ret c
        push hl
        push de
        push bc
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,08000h+V9_ETYPE
        add hl,de
        ld a,HEAD
        call map8
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its base
        inc hl
        ld c,(hl)               ; C = its frames
        inc hl
        ld a,(hl)
        pop hl                  ; H = flash, L = palette
        bit 7,a
        jr z,gpc_n2
        ld b,0                  ; B: +$13 12's pictures, or 2nf a hit's flash
        rrca
        jr nc,gpc1
        ld a,h
        or a
        jr z,gpc0
        ld a,c
        add a,a
        ld b,a
        jr gpc1
gpc0:   ld a,l
        cp 12
        jr nz,gpc1
        ld b,c
gpc1:   pop hl                  ; H = frame, L = +$1E
        ld a,h
        dec a
        cp c
        jr nc,gpc_n1
        add a,b
        ld c,l
        ld l,a
        ld h,0
        push de
        ld d,h
        ld e,l
        add hl,hl
        add hl,de               ; x 3
        ld a,c
        cp 3
        jr c,gpc2
        xor a
gpc2:   ld e,a
        ld d,0
        add hl,de               ; + its kind
        add hl,hl               ; x 2
        pop de
        add hl,de               ; + its base
        pop de                  ; E = facing
        ld a,e
        and 1
        ld e,a
        ld d,0
        add hl,de
        or a
        ret
gpc_n2: pop hl
gpc_n1: pop hl
        scf
        ret

g_rec:                          ; HL = an ENTAB number: HL -> its record's entries at 8000h, B of them (Z: none)
        add hl,hl
        ld a,h
        rrca
        rrca
        rrca
        rrca
        rrca
        and 7
        add a,HEAD+V9_ENTAB_B
        call map8
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,h
        cp 0FFh
        jr z,grc_n
        ld e,l
        ld d,h
        add hl,hl
        add hl,de               ; 3n
        ld a,h
        rlca
        rlca
        rlca
        and 7
        add a,HEAD+V9_INDEX_B
        call map8
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        add a,HEAD
        ex de,hl
        call map8
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret
grc_n:  xor a
        ret

; --- the lines
g_span:                         ; B entries from HL, (g_gy): (g_top), (g_bot) the first and last of their lines on the window
k4gs1:    inc hl
        inc hl
        inc hl
        ld a,(hl)               ; oy
        inc hl
        push hl
        push bc
        call g_first
        ld a,h
        or a
        jr z,gs_p
        inc a
        jr nz,gs_n
        ld a,l
        cp 0F1h
        jr c,gs_n
        add a,15
        ld e,a
        ld d,0
        jr gs_m
gs_p:   ld a,l
        cp 212
        jr nc,gs_n
        ld d,a
        add a,15
        cp 212
        jr c,gs_p2
        ld a,211
gs_p2:  ld e,a
gs_m:   ld a,(g_top)
        cp d
        jr c,gs_m2
        ld a,d
        ld (g_top),a
gs_m2:  ld a,(g_bot)
        cp e
        jr nc,gs_n
        ld a,e
        ld (g_bot),a
gs_n:   pop bc
        pop hl
        djnz k4gs1
        ret

g_first:                        ; A = a cell's oy: HL = its first line (g_gy + oy, signed)
        ld l,a
        rla
        sbc a,a
        ld h,a
        ld de,(g_gy)
        add hl,de
        ret

g_cells:                        ; B entries from HL, (g_gy): each cell's 16 lines counted by (g_d) in GWORK; (g_mx) its
        xor a                   ; lowest cells' first line + 4000h (0: none), (g_mc) the cells there
        ld (g_mx),a
        ld (g_mx+1),a
gc1:    inc hl
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        push hl
        push bc
        call g_first
        push hl
        ld de,4000h
        add hl,de
        ld de,(g_mx)
        or a
        sbc hl,de
        jr c,gc3                ; (above the lowest so far)
        ld a,h
        or l
        add hl,de
        ld (g_mx),hl
        ld hl,g_mc
        jr z,gc2
        ld (hl),0               ; (a new lowest row)
gc2:    inc (hl)
gc3:    pop hl
        call g_band
        pop bc
        pop hl
        djnz gc1
        ret

g_feet:                         ; A = a living object's type: a street walker ($2B, $01, $1D) lies 4 sprites wide on its
        cp 02Bh                 ; feet's band when it dies (K4a): the cells its lowest row lacks for that, counted there
        jr z,gf1
        cp 001h
        jr z,gf1
        cp 01Dh
        ret nz
gf1:    ld hl,(g_mx)
        ld a,h
        or l
        ret z
        ld a,(g_mc)
        sub 4
        ret nc
        neg
        ld (g_d),a
        ld de,-4000h
        add hl,de
        call g_band
        ld a,1
        ld (g_d),a
        ret

g_ahead:                        ; the spawner's next records: a motorcycle ($05) within a screen of its trigger counted as
        ld a,1                  ; it will come (frame 1): it is never held, so the room is kept for it
        ld (g_d),a
        ld a,(sp_idx)
        ld c,a
        ld b,4
gah1:   ld a,c
        ld hl,st_sn
        cp (hl)
        ret nc
        push bc
        call sp_rec
        ld a,(ix+0)
        cp 005h
        jr nz,gah2
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,512+256
        or a
        sbc hl,de
        jr nc,gah2
        ld l,(ix+8)             ; (K4m) its room (V9_ENVT: its pictures and its explosions') at its record's y
        ld h,(ix+9)
        ld a,005h
        call g_env
gah9:   pop bc
        ret
gah2:   pop bc
        inc c
        djnz gah1
        ret

g_band:                         ; HL = a band's first line (16 lines, signed): (g_d) into GWORK on those within the span
        ld a,(g_top)
        ld e,a
        ld d,0
        or a
        sbc hl,de
        ld a,h
        or a
        jr z,gb_p
        inc a
        ret nz
        ld a,l                  ; above the span's first line: those from it
        add a,16
        ret nc
        ret z
        ld b,a
        ld l,0
        ld a,(g_n)
        cp b
        jr nc,gb_go
        ld b,a
        jr gb_go
gb_p:   ld a,(g_n)
        ld b,a
        ld a,l
        cp b
        ret nc
        ld a,b
        sub l
        cp 16
        jr c,gb_c
        ld a,16
gb_c:   ld b,a
gb_go:  ld a,l                  ; (K4l) GWORK holds the lines' counts as differences (each line's less the line before):
        add a,b                 ; a band is +d at its first line and -d after its last (none at the span's end); g_over
        ld c,a                  ; and gi6 sum them up. Every count as before (mod 256), its 16 adds a band gone (K4l's
        ld a,l                  ; profile: the gate's band adds were a quarter of its time)
        add a,GWORK&255
        ld l,a
        ld h,GWORK/256
        ld a,(g_d)
        ld b,a
        add a,(hl)
        ld (hl),a
        ld a,(g_n)
        cp c
        ret z
        ld a,c
        add a,GWORK&255
        ld l,a
        ld a,(hl)
        sub b
        ld (hl),a
        ret

g_lines:                        ; the last picture's counts on the span's lines into GWORK
        ld a,(g_top)
        ld e,a
        ld d,LINECNT/256
        ld hl,GWORK
        ld a,(g_n)
        ld b,a
        ld c,0                  ; (K4l: as differences, C the line before's count)
gln1:   ld a,(de)
        sub c
        add a,(hl)
        ld (hl),a
        ld a,(de)
        ld c,a
        inc e
        inc l
        djnz gln1
        ret

g_satsub:                       ; the last picture's enemies (class 1) out of the counts: their table entries' lines
        ld a,-1
        ld (g_d),a
        ld a,(nobj)
        or a
        ret z
        cp OB_MAX+1
        ret nc                  ; (too many: not sorted; their entries stay counted, so the head waits)
        ld c,0
gss1:   ld a,(nobj)
        cp c
        ret z
        ld l,c
        ld h,0
        add hl,hl
        ld de,OBJT
        add hl,de
        ld b,(hl)               ; its first entry
        inc hl
        ld a,(hl)
        cp 1                    ; (bit 7: taken out, out of LINECNT already)
        jr nz,gss_n
        inc hl
        ld a,c
        inc a
        ld e,a
        ld a,(nobj)
        cp e
        ld a,(nsat)
        jr z,gss2
        ld a,(hl)               ; the next object's first entry
gss2:   sub b
        jr z,gss_n
        jr c,gss_n
        push bc
        ld e,a
        ld l,b
        ld h,0
        add hl,hl
        add hl,hl
        ld bc,SATBUF
        add hl,bc
        ld b,e
gss3:   ld a,(hl)               ; y - 1 (E0h: below the display)
        inc a
        push hl
        push bc
        call g_sband
        pop bc
        pop hl
        inc hl
        inc hl
        inc hl
        inc hl
        djnz gss3
        pop bc
gss_n:  inc c
        jr gss1

g_sband:                        ; A = a table entry's first line (mod 256: put_raw's y from -15 to 211)
        cp 212
        jr c,gsb_p
        cp 241
        ret c
        ld l,a
        ld h,0FFh
        jp g_band
gsb_p:  ld l,a
        ld h,0
        jp g_band

g_live:                         ; every live enemy's cells now (the slots as msx/v9k/v9r.asm obj_slots walks them), any x
        ld a,1
        ld (g_d),a
        ld ix,sl_blk
        ld b,2
        call gl_run
        ld ix,fo_blk
        ld b,FO_N
        call gl_run
        ld a,(st_map)
        cp 1
        jr nz,gl_m2
        ld ix,XS_B1
        ld b,XS_NA
        call gl_run
        if XS_NA < XS_N1
        ld ix,XS_BB
        ld b,XS_N1-XS_NA
        call gl_run
        endif
        jr gl_h
gl_m2:  cp 2
        jr nz,gl_h
        ld ix,XS_B2
        ld b,XS_N2
        call gl_run
gl_h:   ld a,(h_on)
        or a
        ret z
        ld ix,H_BLK
        ld b,1
gl_run: push bc
        call gl_one
        ld de,SL_LEN
        add ix,de
        pop bc
        djnz gl_run
        ret
gl_one: ld a,(ix+0)             ; (hidden or not: one hidden this tick may show the next)
        or a
        ret z
        ld l,(ix+en_y-en_on)    ; (K4m) its room (V9_ENVT, g_env) at its y: every picture its type shows (its frames, its
        ld h,(ix+en_y-en_on+1)  ; death flung up and lying; the explosion's 8 lower, as obj_slots draws it; the
        ld a,(ix+en_type-en_on) ; motorcycle's explosions with it), in place of its frame now and g_feet's room
        call g_env
        ld l,(ix+en_y-en_on)    ; above the street's ground (map 1's gate, the only one): where it lands too, when it is
        ld h,(ix+en_y-en_on+1)  ; in the air (a jump, a fall), dying (flung up, it falls and lies there) or within 64 px of
        ld de,G_GND             ; the ground (a hop, a fling: K4k's en_air alone missed the thugs the shots and the
        or a                    ; motorcycle fling); up high on its ledge, alive and on its feet: there only
        sbc hl,de
        ret nc
        ld a,(ix+en_air-en_on)
        or (ix+en_dead-en_on)
        jr nz,gl_l
        ld de,64
        add hl,de
        ret nc
gl_l:   ld a,(ix+en_type-en_on)
        ld hl,G_GND
        jp g_env

; --- (K4m) a type's room (V9_ENVT, tools/v9k/mkv9game.py): (dy, change) pairs from its first line (dy from its y), the
; last one past its last line; the bound of every picture of the type on each line, in 6 pieces at most
g_elist:                        ; A = a type: HL -> its pairs at 8000h (the head's bank mapped), B their count; Z none
        ld l,a
        ld h,0
        add hl,hl
        ld de,08000h+V9_ENVT
        add hl,de
        ld a,HEAD
        call map8
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or h
        ret z
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret
g_wl:   ld l,a                  ; A = a dy, DE = a world y: HL = its window line (DE + dy - camyw, signed; DE kept)
        rla
        sbc a,a
        ld h,a
        add hl,de
        push de
        ld de,(camyw)
        or a
        sbc hl,de
        pop de
        ret
g_espan:                        ; A = a type, HL = its world y: (g_top), (g_n) its room's lines on the window (at most 128,
        ex de,hl                ; the lowest); CY none there (or no room listed)
        push de
        call g_elist
        pop de
        scf
        ret z
        ld a,(hl)               ; its first line
        push hl
        call g_wl
        ex (sp),hl
        dec b
        ld c,b
        ld b,0
        add hl,bc
        add hl,bc
        ld a,(hl)               ; one past its last line
        call g_wl
        pop bc                  ; BC = its first line, HL = past its last (signed)
        bit 7,h
        jr nz,gsp_n
        ld a,h
        or a
        jr nz,gsp_e
        ld a,l
        cp 213
        jr c,gsp1
gsp_e:  ld l,212
gsp1:   bit 7,b
        jr nz,gsp_t
        ld a,b
        or a
        jr nz,gsp_n
        ld a,c
        jr gsp2
gsp_t:  xor a
gsp2:   ld h,a                  ; H = the first line, L = past the last (0-212)
        ld a,l
        sub h
        jr c,gsp_n
        jr z,gsp_n
        cp 129
        jr c,gsp3
        ld a,l
        sub 128
        ld h,a
        ld a,128
gsp3:   ld (g_n),a
        ld a,h
        ld (g_top),a
        or a
        ret
gsp_n:  scf
        ret
g_env:                          ; A = a type, HL = its world y: its room's pairs into GWORK (the differences: a pair above
        ex de,hl                ; the span on its first line, below it none)
        push de
        call g_elist
        pop de
        ret z
        push hl
        ld hl,(camyw)
        ex de,hl
        or a
        sbc hl,de
        ld a,(g_top)
        ld e,a
        ld d,0
        or a
        sbc hl,de
        ex de,hl                ; DE = its y's index in GWORK (signed)
        pop hl
ge1:    ld a,(hl)               ; dy
        inc hl
        ld c,(hl)               ; its change
        inc hl
        push hl
        ld l,a
        rla
        sbc a,a
        ld h,a
        add hl,de
        bit 7,h
        jr nz,ge_0
        ld a,h
        or a
        jr nz,ge_n
        ld a,(g_n)
        dec a
        cp l
        jr c,ge_n
        ld a,l
        jr ge_a
ge_0:   xor a
ge_a:   add a,GWORK&255
        ld l,a
        ld h,GWORK/256
        ld a,c
        add a,(hl)
        ld (hl),a
ge_n:   pop hl
        djnz ge1
        ret

; --- (K4g) ED-209's room, kept ahead: it is never held, its fight waits for no one and its shells grow its lines with
; nothing coming in (K4f's long run: walkers came while its lines had room, then its shells grew them to 17-18). From the
; camera it comes at (cam_x at CAM_MAX: msx/ed209.asm et_wait; ED_PH 0 there, then 1 and 2) until it is gone (ED_PH 3),
; each line of the span gets the most its picture puts there (V9_EDENV by the line's dy from its feet, made by
; tools/v9k/mkv9game.py: its body's frames 1-8 and facings, its gun's frames 1-3 or none, its smoke's 1-4 or none,
; normal or flashing) and its shells' most in flight (G_SHN) on every line from the highest a shell starts on (G_SHDY)
; down; its last picture's entries (g_eds to g_ede) and its shells' (g_shsub) come out of the count first.
G_EDY:    equ 479               ; ED-209's y on map 1 (msx/ed209.asm ED_Y, ed_init: keep them in step)
        if G_GND != G_EDY
        error "msx/v9k/v9gate.asm: G_GND is not map 1's street (G_EDY)"
        endif
G_EDX0:   equ 1856              ; (K4l) its arrival's x on map 1 (msx/ed209.asm ED_X0, ed_init: keep them in step)
G_SHDY:   equ -83               ; a shell's highest first line from its feet: the gun's place y - 80 at most ($BE08 by
                                ; frame), + 5 its across frame's ($BE28), less 8 (one cell centred); shells only fall
G_SHN:    equ 3                 ; its shells in flight at most: a volley of 3 every 64 ticks (FUN_B772); MAME's map 1
                                ; (K3a's capture, 9,000 ticks): 3 at most, and 3 on a line at most
G_SHI:    equ G_SHDY-V9_EDENV_DY
G_OBJI:   equ OBJT+2*OB_MAX     ; the objects' ids (msx/v9k/v9ovf.asm OBJI, 30C0h: keep in step)
        if (G_SHI < 0) | (G_SHI > 255)
        error "msx/v9k/v9gate.asm: G_SHDY outside V9_EDENV's lines"
        endif

g_edon: ld a,(ED_PH)            ; CY: ED-209's room is kept (map 1's gate): ED_PH 1-2, or 0 with the camera at CAM_MAX
        cp 3                    ; (K4k: test ROM 24's again, for every queue: K4j's wait for the backlog brought ED-209 by
        ret nc                  ; its cap, 12 s late; 3, 4: gone, the stage's clear)
        or a
        if CR2W == 2            ; (CR2W 2, a lab build) ED_PH 1-2: kept but while ED-209 has gone with the street's backlog
        jr z,ged0               ; still to come (G_CR2 1, msx/ed209.asm ed_retreat)
        ld a,(G_CR2)
        rrca
        ccf
        ret
ged0:
        else
        scf
        ret nz
        endif
        if (CR2W == 1) | (CR2W == 3)
        or a                    ; (CR2W 1, 3, lab builds: ED_PH 0 is NC, its room kept from its arrival, ED_PH 1, on;
        ret                     ; the scf above set CY: CR2's first builds kept every head out from the round's start)
        else
        ld hl,(cam_x)           ; (0: not come yet: from the camera it comes at, msx/ed209.asm et_wait)
        ld de,CAM_MAX
        or a
        sbc hl,de
        ccf
        ret
        endif

g_edsub:
        ld a,-1                 ; its last picture's entries out of the count
        ld (g_d),a
        ld a,(g_eds)
        ld c,a
        ld a,(g_ede)
        sub c
        jr z,ged2
        jr c,ged2
        ld b,a
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
ged1:   ld a,(hl)               ; y - 1
        inc a
        push hl
        push bc
        call g_sband
        pop bc
        pop hl
        inc hl
        inc hl
        inc hl
        inc hl
        djnz ged1
ged2:   jp g_shsub              ; its shells' too

g_edadd:
        ld hl,G_EDY             ; DE = the index in V9_EDENV of the span's first line
        ld de,(camyw)
        or a
        sbc hl,de
        ex de,hl
        ld a,(g_top)
        ld l,a
        ld h,0
        or a
        sbc hl,de
        ld de,-V9_EDENV_DY
        add hl,de
        ex de,hl
        ld a,HEAD
        call map8
        xor a                   ; (K4l: as differences, g_pv the line before's value)
        ld (g_pv),a
        ld hl,GWORK
        ld a,(g_n)
        ld b,a
ged3:   ld a,d
        or a
        jr z,ged4
        rla
        jr c,ged7               ; (above its picture: nothing)
        ld c,G_SHN              ; (below its picture: its shells)
        jr ged6
ged4:   ld c,0
        ld a,e
        cp G_SHI
        jr c,ged5
        ld c,G_SHN
ged5:   ld a,e
        cp V9_EDENV_N
        jr nc,ged6
        push hl
        ld hl,08000h+V9_EDENV
        add hl,de
        ld a,(hl)
        pop hl
        add a,c
        ld c,a
ged6:   ld a,(g_pv)
        neg
        add a,c
        add a,(hl)
        ld (hl),a
        ld a,c
        ld (g_pv),a
ged7:   inc l
        inc de
        djnz ged3
        ret

g_shsub:                        ; ED-209's shells in the last picture out of the count: the objects whose first entry is
        ld a,(nobj)             ; among the bullets' (g_ebs to g_ebe), each its eb_tab block (OBJI), of type 5 now
        or a
        ret z
        cp OB_MAX+1
        ret nc                  ; (too many: not sorted; their entries stay counted, so the head waits)
        ld c,0
gsh1:   ld a,(nobj)
        cp c
        ret z
        ld l,c
        ld h,0
        add hl,hl
        push hl
        ld de,OBJT
        add hl,de
        ld b,(hl)               ; B = its first entry
        pop hl
        ld de,G_OBJI
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its id
        ld a,b
        ld hl,g_ebs
        cp (hl)
        jr c,gsh_n
        ld hl,g_ebe
        cp (hl)
        jr nc,gsh_n
        ld a,(de)               ; its block's type: 5, ED-209's shell
        cp 5
        jr nz,gsh_n
        ld a,c                  ; its entries: to the next object's first, or nsat
        inc a
        ld hl,nobj
        cp (hl)
        ld a,(nsat)
        jr z,gsh2
        ld l,c
        ld h,0
        add hl,hl
        ld de,OBJT+2
        add hl,de
        ld a,(hl)
gsh2:   sub b
        jr z,gsh_n
        jr c,gsh_n
        push bc
        ld e,a
        ld l,b
        ld h,0
        add hl,hl
        add hl,hl
        ld bc,SATBUF
        add hl,bc
        ld b,e
gsh3:   ld a,(hl)
        inc a
        push hl
        push bc
        call g_sband
        pop bc
        pop hl
        inc hl
        inc hl
        inc hl
        inc hl
        djnz gsh3
        pop bc
gsh_n:  inc c
        jr gsh1

; --- tk_more on the V9990 (msx/frame.asm): NZ, the picture now, before a tick in which the gate may decide; Z otherwise
v9g_more:
        call g_map
        jr nc,gm_z
        call g_join             ; (K4k) the street's records apart join its queue as it has room (v9g_full)
        ld a,(sp_q)             ; an enemy waits in a queue (K4g: not the street's head refused for good while ED-209's
        or a                    ; room is kept: its answer reads no picture)
        jr z,gm0
        ld a,(g_cert)
        rrca
        jr nc,gm_nz
        call g_edon
        jr nc,gm_nz
gm0:    xor a
        ld hl,sp_q+SPQ_LEN
        or (hl)
        ld hl,sp_q+2*SPQ_LEN
        or (hl)
        ret nz
        ld a,(r_state)          ; (the stage's end: none comes)
        cp 5
        jr z,gm_z
        ld a,(sp_idx)           ; the spawner's next record within reach of the next tick's camera (its trigger at
        ld hl,st_sn             ; cam_x + 256 to + 512; a tick moves the camera 16 px at most)
        cp (hl)
        jr nc,gm_z
        push ix
        ld b,a
        ld a,(sh_8)
        push af
        ld a,b
        call sp_rec
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,512+17
        or a
        sbc hl,de               ; CY: it may come
        pop de
        ld a,d
        call map8
        pop ix
        ld a,0
        rla
        or a
        ret
gm_z:   xor a
        ret
gm_nz:  or 1
        ret

; --- (K4k) ED-209's entrance (msx/ed209.asm et_come, its count at 15, through fx_far): CY it comes now. Its picture's
; most on each of its lines (V9_EDENV: any frame of its body, gun and smoke; no shell yet), with the last picture's
; counts less its enemies' and every live enemy's cells now (an object's landing too, no death's room: g_nof), each line
; of the window within 16; else it waits a tick (NC, g_edin counted), G_EDIN ticks at most. (A first try with its shells
; and the deaths' rooms, the gate's room for a head, waited the most in every pass: the HUD, RoboCop and its shells
; alone fill its legs' lines.)
; It never waits for a queue: the queues' heads wait for its room (g_edon) from the camera's end.
v9g_edin:
        call g_map
        ccf
        ret c                   ; (no gate: at once)
        ld a,(g_edin)
        cp G_EDIN
        ccf
        ret c                   ; (waited the most: it comes)
        push ix
        push iy
        ld a,(sh_8)
        push af
        call gi_x
        pop de
        push af
        ld a,d
        call map8
        pop af
        pop iy
        pop ix
        ret c
        ld hl,g_edin            ; (it waits: counted)
        inc (hl)
        ret
gi_x:   ld hl,G_EDX0+V9_EDLX    ; (K4l) its arrival picture by its own cells: from count 16 to its first stride (ED_PH 1,
        ld de,(camxw)           ; then its fight's first 48 ticks, still) it stands at x 1856, facing left; its leftmost
        or a                    ; cell of any frame, gun and smoke (V9_EDLX, tools/v9k/mkv9game.py) right of the window
        sbc hl,de               ; puts none there: it comes (test ROM 24's 64 ticks); its cells come onto the window with
        bit 7,h                 ; its strides, walking in, the queues' heads kept off its lines (g_edon). Else its most
        jr nz,gi_go             ; a line, as K4k's
        ld de,256
        or a
        sbc hl,de
        jr c,gi_go
        scf
        ret
gi_go:  ld hl,G_EDY+V9_EDENV_DY ; HL = its first line on the window (signed), B its lines left
        ld de,(camyw)
        or a
        sbc hl,de
        ld b,V9_EDENV_N
gi1:    bit 7,h                 ; (above the window: the next line)
        jr z,gi2
        inc hl
        djnz gi1
        scf
        ret
gi2:    ld a,h                  ; (below the window: done)
        or a
        scf
        ret nz
        ld a,l
        cp 212
        ccf
        ret c
        ld (g_top),a
        ld c,b                  ; C = its lines left, B = this pass's: 128 at most, to the window's end
        ld a,b
        cp 128
        jr c,gi3
        ld a,128
gi3:    ld b,a
        ld a,212
        sub l
        cp b
        jr nc,gi4
        ld b,a
gi4:    ld a,b
        ld (g_n),a
        push hl
        push bc
        ld hl,GWORK
        xor a
gi5:    ld (hl),a
        inc l
        djnz gi5
        call gi_env             ; + its most a line
        call g_lines            ; + the last picture's counts
        call g_satsub           ; - the last picture's enemies
        ld a,1
        ld (g_nof),a
        call g_live             ; + every live enemy's cells now
        xor a
        ld (g_nof),a
        ld hl,GWORK
        ld a,(g_n)
        ld b,a
        ld e,0                  ; (K4l) E: the line's count, the differences summed
gi6:    ld a,e
        add a,(hl)
        ld e,a
        cp 17
        jr nc,gi_no
        inc l
        djnz gi6
        pop bc
        pop hl
        ld e,b                  ; (the next pass: its lines past this one's)
        ld d,0
        add hl,de
        ld a,c
        sub b
        ld b,a
        jr nz,gi1
        scf
        ret
gi_no:  pop bc                  ; (the checks' label: A = the count, (g_top) + the line's index in GWORK = L - GWORK)
        pop hl
        or a
        ret
gi_env: ld hl,G_EDY             ; V9_EDENV on the span's lines (the span within its lines: g_edadd's index, no shells)
        ld de,(camyw)
        or a
        sbc hl,de
        ex de,hl
        ld a,(g_top)
        ld l,a
        ld h,0
        or a
        sbc hl,de
        ld de,-V9_EDENV_DY
        add hl,de
        ex de,hl
        ld a,HEAD
        call map8
        ld hl,08000h+V9_EDENV
        add hl,de
        ld de,GWORK
        ld a,(g_n)
        ld b,a
        ld c,0                  ; (K4l: as differences, C the line before's)
gie1:   ld a,(de)
        add a,(hl)
        sub c
        ld (de),a
        ld c,(hl)
        inc hl
        inc e
        djnz gie1
        ret

; --- (K4i) the bike's record taken on a gated map (msx/enemies.asm sq_bike, through fx_far): at the street queue's head,
; the walkers waiting there kept behind it (msx/bike.asm sq_head drops them: test ROM 24's held walkers were left out
; there, K4i). CY done; NC the queue full (sq_head as before). It is never held (g_never): it comes at once.
v9g_bike:
        ld hl,sp_q
        ld a,(hl)
        cp SP_WAIT
        ret nc
        inc (hl)
        inc hl
        ld a,(hl)
        dec a
        and SP_WAIT-1
        ld (hl),a
        inc hl
        ld e,a
        ld d,0
        add hl,de
        ld a,(sp_idx)
        dec a
        ld (hl),a
        ld a,e
        ld c,0
        call spc_of
        ld de,(cam_x)
        ld (hl),e
        inc hl
        ld (hl),d
        scf
        ret

; --- (K4k) a street record read with the street's queue full on a gated map (msx/enemies.asm spq, C = its queue, through
; fx_far): CY on to sq_push (another queue, no gate, or room once those apart have joined); NC Z it waits apart (sp_ap,
; SP_APN places) and the spawner goes on with the next records, every queue's; NC NZ no place apart: the spawner reads it
; again at the next tick (sp_idx back one, K4i's rule). Those apart join the street's queue, lowest index first, as it
; has room (g_join: here and from v9g_more after each tick), with the camera of that moment (K4k's first try kept one
; apart: a second one held the spawner, records 45 and 48 never came).
v9g_full:
        ld a,c
        or a
        scf
        ret nz
        ld a,(g_on)
        or a
        scf
        ret z
        call g_join
        ld a,(sp_q)
        cp SP_WAIT
        ret c
        ld hl,sp_ap
        ld b,SP_APN
gfu0:   ld a,(hl)
        or a
        jr z,gfu2
        inc hl
        djnz gfu0
        ld hl,sp_idx
        dec (hl)
        or 1
        ret
gfu2:   ld a,(sp_idx)           ; (its index + 1)
        ld (hl),a
        xor a
        ret
g_join: ld a,(sp_q)             ; (room in the street's queue)
        cp SP_WAIT
        ret nc
        ld hl,sp_ap
        ld b,SP_APN
        ld c,0FFh               ; C = the lowest index + 1 apart, DE -> its place
gj1:    ld a,(hl)
        or a
        jr z,gj2
        cp c
        jr nc,gj2
        ld c,a
        ld e,l
        ld d,h
gj2:    inc hl
        djnz gj1
        ld a,c
        inc a
        ret z                   ; (none apart)
        xor a
        ld (de),a
        ld b,c
        dec b
        ld c,a
        ld hl,sp_q
        call sq_push            ; (msx/enemies.asm: at its end, with the camera of the moment)
        jr g_join

        if CR2W
; --- (CR2, 2026-12-12; lab builds only: tools/mkrom.py CR2W, CR2N; docs/V9990_PLAN.md, CR2) map 1's street backlog at
; the camera's end: the records the street's queue still holds there came after ED-209's fight in no build (refused for
; good while its room is kept, g_cert), so they never came. The ways measured: CR2W 1, ED-209 waits for the backlog
; (msx/ed209.asm et_wait; g_edon keeps its room from ED_PH 1 only); 2, the backlog comes after ED-209 has gone (msx/
; ed209.asm ed_retreat: ED_PH stays 2 with G_CR2 1, its room no longer kept, until the backlog is over; then its gone as
; before: the silence, STAGE CLEAR, the clear); 3, the scroll waits while CR2N or more street records wait (msx/scroll.asm
; camera_decide, v9g_scw), then as 1 at the camera's end.
; v9g_blog: CY while the street's backlog lasts: a record in its queue (sp_q) or apart (sp_ap), or a street walker on the
; window (types $2B, $01 but variant 4, $1D but variant 2: the ledge's walkers queue up high; in any slot, its x within
; the camera's range, (camera - 16, camera + 272] as obj_in_view's). A, B, DE, HL, IX spent.
; (CR5F 1, CR5, test ROM 43) Also while the field slots' queue (queue 2, the gunmen up high, $02) holds a record: map 1's
; record 48 (the field gunman near the street's end, trigger 1727) is in it at the camera's end and was refused for good
; once ED-209's room was kept (g_cert), so it never came in test ROMs 40-42. It comes under the gate from the cross street
; on (G_MARGIN), once the gunmen up high on the window leave room; a gunman up high already on the window does not hold
; ED-209 (the arcade's come during its fight). The field queue has no records apart (v9g_full: the street's alone).
; (CR5F 1) And first the street's records apart join its queue as it has room (g_join), every tick of the wait: g_join
; ran only when the spawner read a street record with its queue full or within a burst of ticks (v9g_more), so once
; every record had been read, at one tick a picture, those apart stayed apart for good and ED-209 never came (CR5's run
; KRTU, round 2: records 41, 43, 44, 46 and 47; test ROMs 41-42 the same; TIME ran out and RoboCop lost a life).
; (CR6F 1, CR6, test ROM 44, the user's option 3) The field slots' queue no longer holds ED-209 (a player who never shot
; the gunmen up high met TIME 0:00 there with no ED-209). Record 48 comes under this gate while ED-209's room is not kept;
; in its fight the gate's exact count has no room for him on any line (tools/v9k/cr6/cr6_room.py: ED-209's room, RoboCop's
; and his shots' make 23 a line on his lines before him), and no head comes from ED-209's energy 0.
v9g_blog:
        push ix
        if CR5F
        call g_join
        endif
        call gbl_all
        pop ix
        ret
gbl_all:
        ld a,(sp_q)
        or a
        scf
        ret nz
        if CR5F & (CR6F == 0)   ; (CR6F 1, test ROM 44: the field queue no longer holds ED-209; g_join above stays)
        ld a,(sp_q+2*SPQ_LEN)
        or a
        scf
        ret nz
        endif
        ld hl,sp_ap
        ld b,SP_APN
gbl0:   ld a,(hl)
        or a
        scf
        ret nz
        inc hl
        djnz gbl0
        if CR2V == 0            ; (CR2V 0: the queue and those apart only; CR2's first runs, CR2V 1: the bald throwers, $1D,
        or a                    ; stand on the window throwing while the lab's walk fires away from them, so ED-209 never
        ret                     ; came, K4j's builds' trouble too)
        endif
        ld ix,sl_blk
        ld b,2
        call gbl_run
        ret c
        ld ix,fo_blk
        ld b,FO_N
        call gbl_run
        ret c
        ld ix,XS_B1
        ld b,XS_NA
        call gbl_run
        if XS_NA < XS_N1
        ret c
        ld ix,XS_BB
        ld b,XS_N1-XS_NA
        call gbl_run
        endif
        ret
gbl_run:
        ld a,(ix+0)
        or a
        jr z,gbl_n
        ld a,(ix+en_type-en_on)
        cp 02Bh
        jr z,gbl_w
        cp 001h
        jr z,gbl_1
        cp 01Dh
        jr nz,gbl_n
        ld a,(ix+en_var-en_on)
        cp 2
        jr z,gbl_n
        jr gbl_w
gbl_1:  ld a,(ix+en_var-en_on)
        cp 4
        jr z,gbl_n
gbl_w:  ld l,(ix+en_x-en_on)     ; (on the window: x - (camera + WORLD_X0 - 16) in [1, 288])
        ld h,(ix+en_x-en_on+1)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,WORLD_X0-16
        or a
        sbc hl,de
        jr c,gbl_n
        jr z,gbl_n
        ld de,289
        or a
        sbc hl,de
        jr nc,gbl_n
gbl_y:  scf                     ; (the checks' label: IX -> the walker)
        ret
gbl_n:  ld de,SL_LEN
        add ix,de
        djnz gbl_run
        or a
        ret

        if CR2W == 3
; v9g_scw (msx/scroll.asm camera_decide, through fx_far): CY the camera holds this tick: on the gated map, before the
; camera's end, with CR2N or more street records waiting (sp_q and those apart)
v9g_scw:
        call g_map
        ret nc                  ; (no gate: no hold)
        ld hl,(cam_x)
        ld de,CAM_MAX
        or a
        sbc hl,de
        ret nc                  ; (at the end: no hold)
        ld a,(sp_q)
        ld c,a
        ld hl,sp_ap
        ld b,SP_APN
gsw0:   ld a,(hl)
        or a
        jr z,gsw1
        inc c
gsw1:   inc hl
        djnz gsw0
        ld a,c
        cp CR2N
        jr nc,gsw2
        xor a                   ; (fewer wait: no hold, and the next may last CR2T ticks again)
        ld (G_SCT),a
        ret
gsw2:
        if CR2T                 ; (CR2's first builds, no cap: the scroll held for good at camera 112, 44 s into the
        ld hl,G_SCT             ; walk: the motorcycle's room ahead, g_ahead, kept its 2 heads out while the scroll waited
        ld a,(hl)               ; for them) a hold lasts CR2T ticks at most, then the camera moves on till fewer wait
        cp CR2T
        ret nc
        inc (hl)
        endif
        scf
gsw_y:  ret                     ; (the checks' label: CY, the camera held; C = the records waiting)
        endif
        endif

; --- (CR4) the reserves (CR3's design A2: docs/V9990_PLAN.md, CR4). A reserve is a list of tools/v9k/mkv9game.py
; write_cr4_reserves (v9cls.inc): its entries' count, then 4 bytes each: dy (word), its anchor (0 the object's y, 1 the
; street's ground G_GND, 2 the window's line 0), its change; summed from the window's top, the most cells the object
; can put on each line for the rest of its life. Its first entry is its first line, its last one past its last.
g_ccls:                         ; A = a type, B = its variant, C = its gun (+$1E), DE = its world y, H = its death flag (0
        push af                 ; living): HL -> its reserve, NZ (Z: none listed). DE, BC kept (g_ctab: the first match;
        ld a,h                  ; FFh any)
        or a
        jr z,gcc0
        ld a,1
gcc0:   ld l,a                  ; L = the state (0 living, 1 dying)
        pop af
        push ix
        ld ix,g_ctab
gcc1:   ld h,a
        ld a,(ix+0)
        or a
        jr z,gcc_n
        cp h
        jr nz,gcc_x
        ld a,(ix+1)
        cp 0FFh
        jr z,gcc2
        cp b
        jr nz,gcc_x
gcc2:   ld a,(ix+2)
        cp 0FFh
        jr z,gcc3
        cp c
        jr nz,gcc_x
gcc3:   ld a,(ix+3)
        cp 0FFh
        jr z,gcc4
        cp l
        jr nz,gcc_x
gcc4:   ld a,(ix+5)             ; (y FFFFh: any; no world y has FFh above)
        cp 0FFh
        jr z,gcc_y
        cp d
        jr nz,gcc_x
        ld a,(ix+4)
        cp e
        jr nz,gcc_x
gcc_y:  ld l,(ix+6)
        ld h,(ix+7)
        pop ix
        or 1
        ret
gcc_x:  push de
        ld de,8
        add ix,de
        pop de
        ld a,h
        jr gcc1
gcc_n:  pop ix
        xor a
        ret

g_cline:                        ; HL -> an entry, DE = the object's world y: HL = its window line (signed; DE kept)
        push de
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(hl)
        or a
        jr z,gcl1
        ld de,G_GND
        dec a
        jr z,gcl1
        ld de,(camyw)
gcl1:   ex de,hl
        add hl,bc
        ld de,(camyw)
        or a
        sbc hl,de
        pop de
        ret

g_cspan:                        ; HL -> a reserve, DE = the object's world y: (g_top) its first line on the window, (g_s1)
        ld a,(hl)               ; past its last (1-212); CY none there
        or a
        scf
        ret z
        inc hl
        push af
        push hl
        call g_cline
        ex (sp),hl
        pop bc                  ; BC = its first line
        pop af
        push bc
        dec a
        add a,a
        add a,a
        ld c,a
        ld b,0
        add hl,bc
        call g_cline            ; HL = past its last
        pop bc
gcs_t0: bit 7,h                 ; ((m2tg) g2_cspan's way in: BC its first line, HL past its last)
        jr nz,gcs_n
        ld a,h
        or a
        jr nz,gcs_e
        ld a,l
        cp 213
        jr c,gcs1
gcs_e:  ld l,212
gcs1:   bit 7,b
        jr nz,gcs_t
        ld a,b
        or a
        jr nz,gcs_n
        ld a,c
        cp 212
        jr nc,gcs_n
        jr gcs2
gcs_t:  xor a
gcs2:   ld h,a                  ; H = its first line, L = past its last
        ld a,l
        sub h
        jr c,gcs_n
        jr z,gcs_n
        ld a,h
        ld (g_top),a
        ld a,l
        ld (g_s1),a
        or a
        ret
gcs_n:  scf
        ret

g_cadd:                         ; HL -> a reserve, DE = the object's world y: its changes into GWORK, the pass's lines (a
        ld a,(hl)               ; change above them on the first, below them none). DE, IX kept
        or a
        ret z
        ld b,a
        inc hl
gca1:   push bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(hl)               ; its anchor
        inc hl
        push hl
        push de
        or a
        jr z,gca2
        ld de,G_GND
        dec a
        jr z,gca2
        ld de,(camyw)
gca2:   ex de,hl
        add hl,bc
        ld de,(camyw)
        or a
        sbc hl,de               ; its window line
        ld a,(g_top)
        ld e,a
        ld d,0
        or a
        sbc hl,de               ; its index in GWORK (signed)
        pop de
        ex (sp),hl
        ld c,(hl)               ; its change
        inc hl
        ex (sp),hl
        bit 7,h
        jr nz,gca_0
        ld a,h
        or a
        jr nz,gca_n
        ld a,(g_n)
        dec a
        cp l
        jr c,gca_n
        ld a,l
        jr gca_a
gca_0:  xor a
gca_a:  add a,GWORK&255
        ld l,a
        ld h,GWORK/256
        ld a,c
        add a,(hl)
        ld (hl),a
gca_n:  pop hl
        pop bc
        djnz gca1
        ret

g_zone:                         ; (g_zf) the window's flags for this decision: crates on or near the window (camxw from
        ld hl,(camxw)           ; V9_CZ0 to V9_CZ1: RoboCop on a crate's top, weapon 1's pickup, a crate's explosion), or
        ld de,V9_CZ0            ; weapon 1 held or its shots (codes 16-31) still in flight
        or a
        sbc hl,de
        jr c,gz1
        ld hl,(camxw)
        ld de,V9_CZ1+1
        or a
        sbc hl,de
        jr nc,gz1
        ld a,7
        jr gz9
gz1:    ld a,(wp_cur)
        or a
        jr nz,gz8
        ld ix,shots
        ld b,NSHOTS
gz2:    ld a,(ix+0)
        and 0F0h
        cp 010h
        jr z,gz8
        ld de,SHOT_LEN
        add ix,de
        djnz gz2
        xor a
        jr gz9
gz8:    ld a,2
gz9:    ld (g_zf),a
        ret

g_hudr:                         ; the HUD's entries now (HLINE, its last build's counts) and its growth (gc_chud: G_HUDM 2
        ld a,(g_top)            ; on its lines, 0-31 and 196-211: not proven, a margin)
        ld e,a
        ld d,HLINE/256
        ld hl,GWORK
        ld a,(g_n)
        ld b,a
        ld c,0
ghd1:   ld a,(de)
        sub c
        add a,(hl)
        ld (hl),a
        ld a,(de)
        ld c,a
        inc e
        inc l
        djnz ghd1
        ld hl,gc_chud
        jp g_cadd

g_rob:  ld hl,gc_cr0            ; RoboCop's room: from the street up to his jump's top, or a crate's top's
        ld a,(g_zf)
        rrca
        jr nc,grb1
        ld hl,gc_crc
grb1:   jp g_cadd

g_shot: ld hl,gc_cs1            ; his shots and the spark: weapon 1's fan when possible, else weapon 0's
        ld a,(g_zf)
        and 2
        jr nz,gst1
        ld hl,gc_cs0
gst1:   jp g_cadd

g_bul:  ld ix,eb_tab            ; the bullets in flight (msx/bullets.asm eb_tab): across on their own lines, the others to
        ld b,EB_N               ; the street's spark or to the window's top, each muzzle flash (types 1-2, their first 2
gbu1:   push bc                 ; ticks) about its place; a grenade from 70 px over it to the street; ED-209's shells
        ld a,(ix+0)             ; in g_edadd while kept
        or a
        jr z,gbu9
        cp 5
        jr nz,gbu2
        call g_edon
        jr c,gbu9
        ld a,5
gbu2:   ld e,(ix+6)
        ld d,(ix+7)
        cp GR_ROLL
        jr nc,gbu_r
        cp GR_FLY
        jr nc,gbu_f
        ld c,a
        ld a,(ix+1)
        and 15
        ld hl,gc_cbac
        jr z,gbu_x
        cp 8
        jr z,gbu_x
        ld hl,gc_cbdn
        jr c,gbu_x
        ld hl,gc_cbup
gbu_x:  push bc
        call g_cadd
        pop bc
        ld a,c
        cp 3
        jr nc,gbu9
        ld a,(ix+13)
        cp 2
        jr nc,gbu9
        ld hl,gc_cbfl
        call g_cadd
        jr gbu9
gbu_f:  ld hl,gc_cgfl
        jr gbu_g
gbu_r:  ld hl,gc_cgrl
gbu_g:  ld a,(g_zf)
        or 8
        ld (g_zf),a
        call g_cadd
gbu9:   ld de,EB_LEN
        add ix,de
        pop bc
        djnz gbu1
        ret

g_livc: ld ix,sl_blk            ; every live enemy's reserve (the slots as msx/v9k/v9r.asm obj_slots walks them, as g_live)
        ld b,2
        call glc_run
        ld ix,fo_blk
        ld b,FO_N
        call glc_run
        ld a,(st_map)
        cp 1
        jr nz,glc_m2
        ld ix,XS_B1
        ld b,XS_NA
        call glc_run
        if XS_NA < XS_N1
        ld ix,XS_BB
        ld b,XS_N1-XS_NA
        call glc_run
        endif
        jr glc_h
glc_m2: cp 2
        jr nz,glc_h
        ld ix,XS_B2
        ld b,XS_N2
        call glc_run
glc_h:  ld a,(h_on)
        or a
        ret z
        ld ix,H_BLK
        ld b,1
glc_run:
        push bc
        call glc_one
        ld de,SL_LEN
        add ix,de
        pop bc
        djnz glc_run
        ret
glc_one:
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+en_type-en_on) ; (a living thrower: a grenade's explosion may come)
        cp 01Dh
        jr nz,glo1
        ld a,(ix+en_dead-en_on)
        or a
        jr nz,glo1
        ld a,(g_zf)
        or 8
        ld (g_zf),a
glo1:   ld a,(ix+en_type-en_on)
        ld b,(ix+en_var-en_on)
        ld c,(ix+en_f1e-en_on)
        ld e,(ix+en_y-en_on)
        ld d,(ix+en_y-en_on+1)
        ld h,(ix+en_dead-en_on)
        call g_ccls
        ret z
        jp g_cadd

g_boom: ld a,(ED_PH)            ; the play field's explosion (msx/boom.asm: one at a time, shown in ED_PH 0 only; bm_on
        or a                    ; at EDR + 2, EDR = ED_PH): one shown or asked for (BM_Q0, BM_Q1) anywhere a crate's or a
        ret nz                  ; grenade's may be, else a crate's while crates may be on the window, a grenade's while a
        ld a,(ED_PH+2)          ; thrower lives or a grenade flies
        ld hl,BM_Q0
        or (hl)
        inc hl
        or (hl)
        ld hl,BM_Q1
        or (hl)
        inc hl
        or (hl)
        ld a,(g_zf)
        jr z,gbm1
        or 0Ch
gbm1:   and 0Ch
        ret z
        ld hl,gc_cbmb
        cp 0Ch
        jr z,gbm2
        ld hl,gc_cbmc
        cp 4
        jr z,gbm2
        ld hl,gc_cbmg
gbm2:   jp g_cadd

g_ahc:  ld a,(sp_idx)           ; the motorcycle about to come (as g_ahead: a $05 among the spawner's next 4 records within
        ld c,a                  ; 768 px of its trigger): its reserve, its jump's too
        ld b,4
gac1:   ld a,c
        ld hl,st_sn
        cp (hl)
        ret nc
        push bc
        call sp_rec
        ld a,(ix+0)
        cp 005h
        jr nz,gac2
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,512+256
        or a
        sbc hl,de
        jr nc,gac2
        ld hl,gc_c05
        call g_cadd
        pop bc
        ret
gac2:   pop bc
        inc c
        djnz gac1
        ret

        include "v9cls.inc"     ; (CR4) the reserves (tools/v9k/mkv9game.py write_cr4_reserves, a build file)

; --- (m2tg, 2026-12-14) map 2's crowd gate: the user's rule (2026-12-02, option 1) on map 2, the arcade's round 2
; (docs/V9990_MAP2_PLAN.md m2t's list; docs/V9990_PLAN.md, M2TG). Its code and its tables (v9cls.inc's tail, after map 1's)
; lie past map 1's, so that map 1's bytes and their places stay as they were; map 1 never runs any of it (v9g_gate's
; jp g2_gate follows g_map's CY).
; - Map 1's picture path (K4m) on map 2's grounds: a queue's head comes when every window line of its reserve's band
;   stays within 16 less a margin (G2_MW the street's queue, G2_MO the others') with:
;   - the last picture's counts (msx/v9k/v9r.asm LINECNT, whole: the main loop builds no picture inside a tick);
;   - less RoboCop and his shots in it (g2_shs), plus their room from his y: every picture of his and his jump (map 1's
;     cr0) and his shots' (cs0, or cs1 while weapon 1's fan may fly: g_zone's choice);
;   - the van's room in its life (ED_PH 2: M2_VAN by window line, its parts as drawn);
;   - the motorcycle and the hostage's pair about to come (never held);
;   - the head's reserve: its room for the rest of its life by type, variant, gun and y (CR4's lists, from map 2's own
;     pictures, from the object's y, the ground under it, M2_G1 or M2_G2, or the window's line 0), or, once it has been
;     refused G2_PAT times, its type's pictures at its y alone (the user's "until there is room: one dies or moves
;     away": a whole life's room never comes while the crowd stays).
; - One decision a queue a picture (the counts are the last picture's), one entry a picture (g2_yes): every queue then
;   waits for the picture that shows it.
; - Never held: the van's children (records 68 on: its riders and the eight passengers, at their 33-tick timing), $05,
;   $03 and $04 (g_never). D1's end rule (the user, 2026-12-12: no enemy after a boss's death): from the van's energy 0
;   (ED_PH 2 with vn_hp 0, or ED_PH 3) no other head comes; it is dropped from its queue (it never came), so that the
;   passengers behind it in the street's queue come at their time. The street's backlog at T: msx/van.asm vt_set (D1).
; - The street's records apart (K4k, v9g_full) join its queue as it has room once a tick (g_join), as map 1's v9g_more
;   has them join.
M2_G1:    equ 479               ; the upper street's ground (world y): tools/v9k/mkv9game.py M2_G1, M2_G2 (keep in step)
M2_G2:    equ 735               ; the lower street's
G2_PAT:   equ 30                ; (m2tg) the decisions a head is refused on its reserve before its pictures alone count
G2_MW:    equ 2                 ; (m2tg) the street's queue's margin (map 1's 6 with the picture's RoboCop; 1 let lines reach 19-20)
G2_MO:    equ 1                 ; (m2tg) the other queues' (map 1's 3)
G2_PS:    equ 2                 ; (m2s16) 1: the van's passengers (records 70-77) wait for room as every head (g2_psy)
                                ; (m2van) 2: they wait for room on their own lines (g2_kid): their pictures in their
                                ; way out, fall and landing (g2c_pdoor), RoboCop and his shots by their room (crob,
                                ; cs0/cs1) as for every head, the rest as the last picture drew it (the van's riders,
                                ; gunman and smoke counted once: its room M2_VAN not added); never dropped (msx/van.asm
                                ; vn_unload waits for the eighth); G2_PSW refused decisions at most (the deadlock guard)
G2_PSM:   equ 0                 ; (m2van) the passengers' margin (every line within 16 less it)
G2_PSW:   equ 200               ; (m2van) the refused decisions (pictures) after which a passenger comes (the guard)
G2_GROW:  equ 0                 ; (m2tg2) 1: every live character counted by its room now (g2_cid, g2_live): KRGF 7 -> 0 over
                                ; 16, but 11-14 records never came on CLR, margins 2/1, 1/0 or 0/0 (docs/V9990_PLAN.md
                                ; M2TG2). Off: KRGF's 17th sprites are a solid's (C980h), the characters' 13 a line fit
g2_pic:   equ g_zf              ; (m2tg) the last picture a decision saw (v9_npic's low byte): map 1's g_zone flags' byte,
                                ; unused on map 2
M2_GT:    equ 511               ; the upper street's ground for every y to this one (tools/v9k/mkv9game.py M2_GT)
G2_VNHP:  equ tc_slot+81        ; msx/van.asm vn_hp (VN + 17, VN = tc_slot + 64): the van's energy (msx/van.asm checks it)

g2_gate:                        ; (v9g_gate, C = a slot's queue) map 2: CY its head comes now, NC it waits; other maps CY
        ld a,(st_map)
        cp 2
        jr z,g2_on
        xor a
        ld (g_on),a
        scf
        ret
g2_on:  ld a,1
        ld (g_on),a
        ld a,(V9_HOLD)          ; (K4i, M1I) the round's opening: no character on the window yet, it comes
        dec a
        cp 7Fh
        ret c
        ld a,c                  ; (K4m) its queue refused in this tick already: it waits, no pushes, no bank
        cp 3
        jr c,g2e0
        ld a,2
g2e0:   inc a
        ld b,a
        xor a
        scf
g2e1:   rla
        djnz g2e1
        ld b,a
        ld a,(g_tick)
        ld hl,g_rtk
        cp (hl)
        jr nz,g2e2
        ld a,(g_ref)
        and b
        ret nz                  ; (NC)
g2e2:   push ix
        push iy
        ld a,(sh_8)
        push af
        call g2_go
        pop de
        push af
        ld a,d
        call map8
        pop af
        jp g2_cy                ; (m2apt) pop iy, pop ix, ret, then on CY (its head comes) g_apt's look; g2_go at its
        ds 2,0                  ;   place (the 5 bytes of pop iy, pop ix, ret)

g2_go:  ld a,c                  ; (the field slots 2-6 share queue 2)
        cp 3
        jr c,g2g0
        ld c,2
g2g0:   ld a,(g_tick)           ; a new tick: those apart join the street's queue as it has room
        ld hl,g_rtk
        cp (hl)
        jr z,g2g1
        ld (hl),a
        push bc
        call g_join
        pop bc
        ld a,(v9_npic)          ; a new picture: no refusal yet (the counts are the last picture's: a queue's head is
        ld hl,g2_pic            ; decided once a picture, each tick costing a refusal's test at most)
        cp (hl)
        jr z,g2g1
        ld (hl),a
        xor a
        ld (g_ref),a
g2g1:   ld a,c                  ; B = the queue's bit
        inc a
        ld b,a
        xor a
        scf
g2g1b:  rla
        djnz g2g1b
        ld b,a
        ld a,c
        ld (g_q),a
        push bc
        call spq_of             ; HL -> the queue: count, head, records
        push hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,0
        add hl,de
        ld a,(hl)               ; its head's record (bit 7: a replacement)
        pop hl
        and 07Fh
        if G2_PS == 1
        cp 70                   ; (m2s16) a passenger (records 70-77): its room counted as every head's, from its place
        jr nc,g2g_ps            ; (g2_psy), and never dropped (the van's end waits for the eighth: msx/van.asm vn_unload)
        endif
        cp 68                   ; (the van's children: never held; m2s16: its riders, records 68-69)
        if G2_PS == 2
        jp nc,g2_kid            ; (m2van) the passengers (70-77) wait for room on their own lines
        else
        jp nc,gg_yes
        endif
        ld b,a
        ld a,(ED_PH)            ; (D1's end rule) from the van's energy 0 on: dropped from its queue, it never comes
        cp 3
        jp nc,g2_drop
        cp 2
        jr nz,g2g2
        ld a,(G2_VNHP)
        or a
        jp z,g2_drop
        if G2_PS == 1
        jr g2g2
g2g_ps: ld b,a
        endif
g2g2:   pop de                  ; refused already in this picture (one decision a queue a picture; one entry a picture,
        push de                 ; g2_yes): it waits, no wait counted (the van's children above never refused)
        ld a,(g_ref)
        and d
        jr z,g2g3
        pop bc
        xor a
        ret
g2g3:   ld a,b
        call sp_rec             ; IX -> it (its map's list at 8000h)
        ld a,(ix+0)
        call g_never
        jp z,gg_yes
        ld (g_ty),a
        ld a,(g_q)              ; (the user's rule: it waits until there is room, one dying or moving away) refused
        call g_wptr             ; G2_PAT decisions, its room is its pictures at its record's y (map 1's K4m head's), not
        ld e,(hl)               ; its reserve: the room for the rest of its life would never come while the crowd stays
        inc hl                  ; (the street's gunman under RoboCop's shots and his own bullets)
        ld d,(hl)
        ld hl,G2_PAT-1
        or a
        sbc hl,de
        ld a,(g_ty)
        jr c,g2hp
        ld b,(ix+1)             ; its reserve (v9cls.inc's tail, g2_ccls: by type, variant, gun and y) at its record's y
        ld c,(ix+12)
        ld e,(ix+8)
        ld d,(ix+9)
        if G2_PS == 1
        call g2_psy
        endif
        ld h,0
        call g2_ccls
        jr g2hq
g2hp:   call g2_elist           ; its type's pictures (g2_etab)
        ld e,(ix+8)
        ld d,(ix+9)
        if G2_PS == 1
        call g2_psy
        endif
g2hq:   jp z,gg_yes             ; (none listed)
        ld (g_cl),hl
        ld (g_cy),de
        call g2_cspan
        jp c,gg_yes             ; (none on the window's lines)
g2p1:   ld a,(g_top)            ; a pass: from g_top, 128 lines at most
        ld b,a
        ld a,(g_s1)
        sub b
        cp 129
        jr c,g2p2
        ld a,128
g2p2:   ld (g_n),a
        ld b,a
        ld hl,GWORK
        xor a
g2p3:   ld (hl),a
        inc l
        djnz g2p3
        ld hl,(g_cl)            ; the head's reserve
        ld de,(g_cy)
        call g2_add
g2k1:   call g_lines            ; + the last picture's counts (its HUD, RoboCop, his shots, the bullets, the van's parts,
g2k2:                           ; the props: msx/v9k/v9r.asm LINECNT, whole: the main loop builds no picture inside a tick)
g2k3:   call g2_shs             ; - RoboCop and his shots in it, + their room from his y: every picture of his (map 1's cr0)
        ld de,(ry)              ; and his shots' (map 1's cs0, cs1: weapon 1's fan while he holds it or its shots fly,
        ld hl,g2c_crob          ; else weapon 0's; g_zone's choice)
        call g2_add
g2k4:   call g2_wp
        ld hl,g2c_cs0
        jr z,g2k4a
        ld hl,g2c_cs1
g2k4a:  ld de,(ry)
        call g2_add
g2k5:
        if G2_GROW
        call g2_live            ; (m2tg2) + every live character's room now (its entries in the picture out: g2_shs)
        endif
g2k6:   ld a,(ED_PH)            ; + the van's room in its life (ED_PH 2: kept ahead of its entrance, as map 1's g_edon
        cp 2                    ; keeps ED-209's once its backlog wait is over; none while the van waits for the street's
        ld hl,g2c_cvan          ; backlog, D1: msx/van.asm vt_set)
        call z,g2_add
g2k7:   call g2_ahc             ; + the motorcycle and the hostage's pair about to come (never held)
g2k8:   ld a,(g_q)              ; every line within 16 less the queue's margin (what grows meanwhile: map 1's g_over)
        or a
        ld c,17-G2_MW
        jr z,g2k9
        ld c,17-G2_MO
g2k9:   call gov0
        jp c,gg_no
        ld a,(g_n)              ; the next pass
        ld b,a
        ld a,(g_top)
        add a,b
        ld (g_top),a
        ld b,a
        ld a,(g_s1)
        cp b
        jp z,g2_yes
        jr nc,g2p1
        jp g2_yes
g2_yes: ld a,0FFh               ; it comes, counted: every queue waits for the picture that shows it (its lines are the
        ld (g_ref),a            ; next picture's: msx/v9k/v9r.asm LINECNT)
        jp gg_yes
g2_drop:                        ; HL -> the queue: its head taken out (msx/enemies.asm spt_q's pop), its wait ended; NC
        dec (hl)
        inc hl
        ld a,(hl)
        inc a
        and SP_WAIT-1
        ld (hl),a
        pop bc
        ld a,c
        call g_wptr
        xor a
        ld (hl),a
        inc hl
        ld (hl),a
g2_dr:  or a                    ; (the checks' label: C = the queue, NC)
        ret

        if G2_PS == 2
; (m2van) a passenger at the street queue's head (records 70-77; HL -> the queue, the queue's BC on the stack: g2_go's).
; It waits until every line of its own lines stays within 16 less G2_PSM with RoboCop and his shots by their room and
; everything else as the last picture drew it, one decision a picture (g_ref), G2_PSW refused decisions at most.
g2_kid: cp 70
        jp c,gg_yes             ; (the riders, records 68-69: never held)
        ld b,a
        pop de                  ; refused already in this picture: it waits (g2g2's rule)
        push de
        ld a,(g_ref)
        and d
        jr z,gk1
        pop bc
        xor a
        ret
gk1:    ld a,b
        call sp_rec             ; IX -> its record
        ld a,(ix+0)
        ld (g_ty),a
        ld a,(g_q)              ; the deadlock guard: G2_PSW refused decisions
        call g_wptr
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,G2_PSW-1
        or a
        sbc hl,de
        jp c,gg_yes
        ld hl,g2c_pdoor         ; its own lines from its door's y (g2_psy: the van's ground + its record's y)
        ld e,(ix+8)
        ld d,(ix+9)
        call g2_psy
        ld (g_cl),hl
        ld (g_cy),de
        call g2_cspan
        jp c,gg_yes             ; (none on the window's lines)
gk_p1:  ld a,(g_top)            ; a pass: from g_top, 128 lines at most
        ld b,a
        ld a,(g_s1)
        sub b
        cp 129
        jr c,gk_p2
        ld a,128
gk_p2:  ld (g_n),a
        ld b,a
        ld hl,GWORK
        xor a
gk_p3:  ld (hl),a
        inc l
        djnz gk_p3
        ld hl,(g_cl)            ; its lines
        ld de,(g_cy)
        call g2_add
        call g_lines            ; + the last picture's counts (the van's parts, the bullets, the street as drawn)
        call g2_shs             ; - RoboCop and his shots in it, + their room from his y (as for every head)
        ld de,(ry)
        ld hl,g2c_crob
        call g2_add
        call g2_wp
        ld hl,g2c_cs0
        jr z,gk_p4
        ld hl,g2c_cs1
gk_p4:  ld de,(ry)
        call g2_add
        ld c,17-G2_PSM          ; every line within 16 less G2_PSM
        call gov0
        jp c,gg_no
        ld a,(g_n)              ; the next pass
        ld b,a
        ld a,(g_top)
        add a,b
        ld (g_top),a
        ld b,a
        ld a,(g_s1)
        cp b
        jp z,g2_yes
        jr nc,gk_p1
        jp g2_yes
g2c_pdoor:                      ; (m2van) a passenger's own sprites by line in its first 26 ticks (its way out at y 711,
        db 5                    ; its fall, its landing at 735), from its door's y: the most of each line over the eight
        dw -74                  ; passengers ($01, $09, $1D) of CLR, CLS and CLK on run r0 (W/m2van_runs/r0;
        db 0,2                  ; tools/v9k/m2van/m2van_penv.py): 2 on y-74..y-47, 3 on y-46..y+8, 2 on y+9..y+24, 1 on y+25..y+34
        dw -46
        db 0,1
        dw 9
        db 0,0FFh
        dw 25
        db 0,0FFh
        dw 35
        db 0,0FFh
        endif
        if G2_PS
g2_psy:                         ; (m2s16) IX -> a record, DE = its y: a passenger's (records 70-77 at 8000h + 17 n:
        push af                 ; msx/enemies.asm sp_rec) the van's ground's (735) + its own, as msx/enemies.asm vb_spawn
        push hl                 ; places it; AF, BC, HL kept
        push de
        push ix
        pop hl
        ld de,-(08000h+17*70)
        add hl,de
        pop de
        jr nc,gps9
        ld a,h
        or a
        jr nz,gps9
        ld a,l
        cp 17*8
        jr nc,gps9
        ld hl,735
        add hl,de
        ex de,hl
gps9:   pop hl
        pop af
        ret
        endif
g2_ccls:                        ; g_ccls on map 2's table (g2_ctab): A = a type, B = its variant, C = its gun (+$1E), DE =
        push af                 ; its world y, H = its death flag: HL -> its reserve, NZ (Z: none). DE, BC kept
        ld a,h
        or a
        jr z,g2cc0
        ld a,1
g2cc0:  ld l,a
        pop af
        push ix
        ld ix,g2_ctab
        jp gcc1

g2_cline:                       ; g_cline with map 2's grounds: HL -> an entry, DE = the object's world y: HL = its line
        push de
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(hl)
        call g2_base
        ex de,hl
        add hl,bc
        ld de,(camyw)
        or a
        sbc hl,de
        pop de
        ret
g2_base:                        ; A = an anchor, DE = the object's world y: DE = the anchor's world y (HL spent)
        or a
        ret z
        dec a
        jr nz,g2b2
        ld hl,M2_GT             ; (1) the ground under it: the upper street's to M2_GT (RoboCop stands at 480), else the
        or a                    ; lower's
        sbc hl,de
        ld de,M2_G1
        ret nc
        ld de,M2_G2
        ret
g2b2:   ld de,(camyw)           ; (2) the window's line 0
        ret

g2_cspan:                       ; g_cspan with map 2's grounds: HL -> a reserve, DE = the object's world y: (g_top) its first
        ld a,(hl)               ; line on the window, (g_s1) past its last (1-212); CY none there
        or a
        scf
        ret z
        inc hl
        push af
        push hl
        call g2_cline
        ex (sp),hl
        pop bc
        pop af
        push bc
        dec a
        add a,a
        add a,a
        ld c,a
        ld b,0
        add hl,bc
        call g2_cline
        pop bc
        jp gcs_t0               ; (g_cspan's tail: BC its first line, HL past its last)

g2_add:                         ; g_cadd with map 2's grounds: HL -> a reserve, DE = the object's world y: its changes into
        ld a,(hl)               ; GWORK, the pass's lines (a change above them on the first, below them none). DE, IX kept
        or a
        ret z
        ld b,a
        inc hl
g2a1:   push bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(hl)               ; its anchor
        inc hl
        push hl
        push de
        call g2_base
        ex de,hl
        add hl,bc
        ld de,(camyw)
        or a
        sbc hl,de               ; its window line
        ld a,(g_top)
        ld e,a
        ld d,0
        or a
        sbc hl,de               ; its index in GWORK (signed)
        pop de
        ex (sp),hl
        ld c,(hl)               ; its change
        inc hl
        ex (sp),hl
        bit 7,h
        jr nz,g2a_0
        ld a,h
        or a
        jr nz,g2a_n
        ld a,(g_n)
        dec a
        cp l
        jr c,g2a_n
        ld a,l
        jr g2a_a
g2a_0:  xor a
g2a_a:  add a,GWORK&255
        ld l,a
        ld h,GWORK/256
        ld a,c
        add a,(hl)
        ld (hl),a
g2a_n:  pop hl
        pop bc
        djnz g2a1
        ret

g2_shs:                         ; RoboCop and his shots in the last picture out of the count: the objects whose id (OBJI)
        ld a,-1                 ; is a slot of msx/shots.asm's shots or RoboCop's (shots + NSHOTS * SHOT_LEN: om_mark's IX
                                ; for him, as the pictures' dumps show it; g_shsub's way)
        ld (g_d),a
        ld a,(nobj)
        or a
        ret z
        cp OB_MAX+1
        ret nc                  ; (too many: not sorted; their entries stay counted, so the head waits)
        ld c,0
g2s1:   ld a,(nobj)
        cp c
        ret z
        ld l,c
        ld h,0
        add hl,hl
        push hl
        ld de,OBJT
        add hl,de
        ld b,(hl)               ; B = its first entry
        pop hl
        ld de,G_OBJI
        add hl,de
        ld e,(hl)
        inc hl
        ld a,(hl)               ; its id's page and offset: one of the shots' slots
        if G2_GROW
        ld d,a
        cp shots/256
        jr nz,g2s_c
        ld a,e
        sub shots&255
        jr c,g2s_c
        cp NSHOTS*SHOT_LEN+1
        jr c,g2s_y
g2s_c:  call g2_cid             ; (m2tg2) or a character's slot: its entries give way to its room now (g2_live)
        jr nc,g2s_n
g2s_y:
        else
        cp shots/256
        jr nz,g2s_n
        ld a,e
        sub shots&255
        jr c,g2s_n
        cp NSHOTS*SHOT_LEN+1
        jr nc,g2s_n
        endif
        ld a,c                  ; its entries: to the next object's first, or nsat
        inc a
        ld hl,nobj
        cp (hl)
        ld a,(nsat)
        jr z,g2s2
        ld l,c
        ld h,0
        add hl,hl
        ld de,OBJT+2
        add hl,de
        ld a,(hl)
g2s2:   sub b
        jr z,g2s_n
        jr c,g2s_n
        push bc
        ld e,a
        ld l,b
        ld h,0
        add hl,hl
        add hl,hl
        ld bc,SATBUF
        add hl,bc
        ld b,e
g2s3:   ld a,(hl)
        inc a
        push hl
        push bc
        call g_sband
        pop bc
        pop hl
        inc hl
        inc hl
        inc hl
        inc hl
        djnz g2s3
        pop bc
g2s_n:  inc c
        jr g2s1
        if ((shots&255)+NSHOTS*SHOT_LEN) > 255
        error "msx/v9k/v9gate.asm: g2_shs takes the shots' slots in one page"
        endif
g2_elist:                       ; A = a type: HL -> its room now (g2_etab), Z none
        ld hl,g2_etab
        ld b,a
g2el1:  ld a,(hl)
        or a
        ret z
        inc hl
        cp b
        jr z,g2el2
        inc hl
        inc hl
        jr g2el1
g2el2:  ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or h
        ret
g2_wp:  ld a,(wp_cur)           ; NZ: weapon 1's fan may fly (map 1's g_zone, gz1-gz8: weapon 1 or 2 held, or a shot of
        or a                    ; codes 16-31 in flight)
        ret nz
        push ix
        ld ix,shots
        ld b,NSHOTS
g2wp1:  ld a,(ix+0)
        and 0F0h
        cp 010h
        jr z,g2wp2
        push de
        ld de,SHOT_LEN
        add ix,de
        pop de
        djnz g2wp1
        pop ix
        xor a
        ret
g2wp2:  pop ix
        or a
        ret

g2_ahc: ld a,(sp_idx)           ; the motorcycle ($05) and the hostage's taker ($03, with his hostage) about to come: among
        ld c,a                  ; the spawner's next 4 records within 768 px of their trigger (g_ahc's way), at their
        ld b,4                  ; record's y
g2h1:   ld a,c
        ld hl,st_sn
        cp (hl)
        ret nc
        push bc
        call sp_rec
        ld a,(ix+0)
        ld hl,g2c_c05
        cp 005h
        jr z,g2h3
        ld hl,g2c_cpair
        cp 003h
        jr nz,g2h2
g2h3:   push hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,512+256
        or a
        sbc hl,de
        pop hl
        jr nc,g2h2
        ld e,(ix+8)
        ld d,(ix+9)
        call g2_add
g2h2:   pop bc
        inc c
        djnz g2h1
        ret

; --- (m2tg2, 2026-12-14) the present characters' growth (m2tg's KRGF 3075-3083: four street records let in one a picture
; met two solids on line 172 70 ticks later, 17-18 a line). Map 1's K4m way (g_satsub, then g_live's V9_ENVT rooms) on
; map 2's own objects: a character's second layers are class 0 objects with its slot's id, and XS_BB's run draws as
; class 0, so every entry of a character's id gives way (g2_shs through g2_cid), and every live character counts its
; type's pictures at its y (g2_etab: its frames and its death's, every palette and facing; the explosion's 8 lower) and,
; by map 1's gl_one rule, where it lands: in the air, dying, or within 64 px above its ground (g2_base's anchor 1).
        if G2_GROW
g2_cid:                         ; DE = an object's id: CY when it is one of map 2's characters' slots (g2_blks) that is
        push bc                 ; gone, or live with a room now (g2_etab); a type with none keeps its entries. BC, DE, HL kept
        push hl
        ld hl,g2_blks
g2ci1:  ld c,(hl)
        inc hl
        ld b,(hl)               ; BC = a block's first slot (0: the table's end)
        inc hl
        ld a,b
        or c
        jr z,g2ci_n
        push hl
        ld h,d
        ld l,e
        or a
        sbc hl,bc               ; HL = the id less the block's base
        ex (sp),hl
        ld c,(hl)
        inc hl
        ld b,(hl)               ; BC = past the block's last slot
        inc hl
        ex (sp),hl              ; (SP) -> the next block (the flags are sbc's)
        jr c,g2ci2              ; below the block
        push hl
        ld h,d
        ld l,e
        sbc hl,bc               ; (CY clear) the id less the block's end
        pop hl
        jr nc,g2ci2             ; past it
        ld bc,SL_LEN
g2ci3:  ld a,h                  ; a slot's first byte?
        or l
        jr z,g2ci4
        sbc hl,bc               ; (CY clear: or l)
        jr nc,g2ci3
g2ci2:  pop hl
        jr g2ci1
g2ci4:  pop hl
        push ix
        push de
        pop ix
        ld a,(ix+0)
        or a
        jr z,g2ci_y             ; gone since the picture: its entries out
        ld a,(ix+en_type-en_on)
        call g2_elist
        jr z,g2ci_x             ; no room listed for its type: its entries stay
g2ci_y: pop ix
        pop hl
        pop bc
        scf
        ret
g2ci_x: pop ix
g2ci_n: pop hl
        pop bc
        or a
        ret
g2_blks:                        ; map 2's characters' slots (msx/v9k/v9r.asm obj_slots' and FAR33 d3_scl2's runs): base, end
        dw sl_blk,sl_blk+2*SL_LEN
        dw fo_blk,fo_blk+FO_N*SL_LEN
        dw XS_B2,XS_B2+XS_N2*SL_LEN
        dw XS_BB,XS_BB+(XS_N1-XS_NA)*SL_LEN
        dw 0

g2_live:                        ; + every live character's room now, the slots of g2_blks (IX, BC, HL spent; DE kept)
        push de
        ld hl,g2_blks
g2lv1:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        or e
        jr z,g2lv9
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        push hl
        push de
        pop ix                  ; IX -> its first slot, BC past its last
g2lv2:  push bc
        call g2l_one
        pop bc
        ld de,SL_LEN
        add ix,de
        push ix
        pop hl
        or a
        sbc hl,bc
        jr c,g2lv2
        pop hl
        jr g2lv1
g2lv9:  pop de
        ret
g2l_one:                        ; IX -> a slot: + its type's pictures at its y, and where it lands (gl_one's rule)
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+en_type-en_on)
        call g2_elist           ; HL -> its room now, Z none
        ret z
        push hl
        ld e,(ix+en_y-en_on)
        ld d,(ix+en_y-en_on+1)
        call g2_add             ; (DE, IX kept)
        push de
        ld a,1
        call g2_base            ; DE = its ground's world y (HL spent)
        pop hl                  ; HL = its y
        or a
        sbc hl,de
        pop bc                  ; BC -> its room
        ret nc                  ; on its ground or under it
        ld a,(ix+en_air-en_on)
        or (ix+en_dead-en_on)
        jr nz,g2l_l
        push de
        ld de,64
        add hl,de
        pop de
        ret nc                  ; up high, alive and on its feet: there only
g2l_l:  ld h,b
        ld l,c
        jp g2_add               ; + where it lands
        endif

; --- (m2s16, 2026-12-17) map 2's solids by the props rule (c) (the user's "C e b", 2026-12-01: any prop but a still one
; whose colours hold in the scene's shared layer-A bank is left out whole, with hysteresis so that nothing blinks; the
; characters never give way to a prop: CR3's "props 0 for the characters"). Map 2's solids (msx/solids.asm: the crates,
; drums, pickups and bars, their ITEM markers, the flying drum) are sprites drawn after every character (FAR33's ds_sol,
; list 1, behind them: m2tf's order), so their entries are the table's last when FAR33 calls s16_sol after each one
; (msx/v9k/v9draw.asm dso_all, ds_df). A solid whose entries put a window line over 16 is taken out of the table whole:
; its entries off (nsat at its first), LINECNT less them, its marks off (nobj). One taken out stays out until its lines
; have had room S16_HOLD pictures in a row (map 1's props' rule: msx/v9k/v9ovf.asm hy_back), then it comes back; a
; picture without room on its lines starts its count again. A solid not drawn in the last picture (off the window, gone,
; a pickup's blink) starts in, and every state is in until map 2's first solids tick (m3_tkf 0: x_rs_clr zeroes it
; before every map 2, a new life's restart too). Map 1 never runs it: ds_sol is map 2's (d3_scl2, through page 0's
; sat_close2, the site mp_scl's map 2 value). Its RAM: S16_T (msx/v9k/v9ram.inc), map 2's in scn_tab's room.
        if $ > S16_SOL
        error "msx/v9k/v9gate.asm: the gate's code reaches s16_sol's place (msx/v9k/v9ram.inc S16_SOL)"
        endif
        if (S16_END > M2S_K) | (S16_N != SD_CAP+1) | ((S16_T & 0FF00h) != ((S16_END-1) & 0FF00h)) | (LINECNT & 255) | (SATBUF & 255)
        error "msx/v9k/v9gate.asm: S16_T's tables past M2S_K, across a page, or not a state a solid and the flying drum"
        endif
        ds S16_SOL-$, 0
s16_sol:                        ; (FAR33, through fx_far) E = the solid's first entry (nsat before it was drawn), C = its
        ld a,(m3_tkf)           ; index (0 .. S16_N - 1); IX kept
        or a
        jr nz,s16_1
        ld hl,S16_T             ; (map 2's first solids tick not run yet: every state in)
        ld b,2*S16_N
s16_0:  ld (hl),a
        inc hl
        djnz s16_0
s16_1:  ld a,(nsat)
        sub e
        ret z                   ; (none drawn: its state as it was)
        ret c
        ld b,a                  ; B = its entries
        ld a,c
        cp S16_N
        ret nc
        ld hl,S16_P             ; its last picture: not the last one, it starts in
        call s16_hl
        ld a,(v9_npic)
        ld d,(hl)
        ld (hl),a
        dec a
        sub d
        ld d,a                  ; D = 0: drawn in the last picture
        ld hl,S16_T
        call s16_hl
        ld a,d
        or a
        jr z,s16_2
        ld (hl),0
s16_2:  push hl
        push bc
        push de
        call s16_ent            ; HL -> its first entry
        ld d,0                  ; D = the most count on its lines
s16_m1: push bc
        push hl
        ld a,(hl)
        call s16_span
        ld b,a
s16_m2: ld a,(hl)
        cp d
        jr c,s16_m3
        ld d,a
s16_m3: inc l
        djnz s16_m2
        pop hl
        ld bc,4
        add hl,bc
        pop bc
        djnz s16_m1
        ld a,d
        pop de
        pop bc
        pop hl                  ; HL -> its state
        cp 17
        jr nc,s16_ov            ; a line of its over 16
        bit 7,(hl)
        ret z                   ; in, with room: drawn
        inc (hl)                ; out: one more picture with room in a row
        ld a,(hl)
        and 7Fh
        cp S16_HOLD
        jr c,s16_out
        ld (hl),0               ; back in the table, drawn from this picture
s16_bk: ld hl,(s16_nbk)         ; (the checks' label: a return)
        inc hl
        ld (s16_nbk),hl
        ret
s16_ov: bit 7,(hl)              ; out, no picture with room yet
        ld (hl),80h
        jr nz,s16_out
        ld hl,(s16_nlv)
        inc hl
        ld (s16_nlv),hl
s16_lv:                         ; (the checks' label: a leave)
s16_out:                        ; its entries off the table: LINECNT less them, nsat at its first, its marks off
        ld a,e
        ld (nsat),a
        call s16_ent
s16_o1: push bc
        push hl
        ld a,(hl)
        call s16_span
        ld b,a
s16_o2: dec (hl)
        inc l
        djnz s16_o2
        pop hl
        ld bc,4
        add hl,bc
        pop bc
        djnz s16_o1
        ld a,(nobj)             ; the objects marked from its first entry on (msx/v9k/v9ovf.asm om_mark), unless too many
        cp OB_MAX+1
        ret nc
s16_o3: or a
        ret z
        dec a
        ld l,a
        ld h,0
        add hl,hl
        ld bc,OBJT
        add hl,bc
        ld b,a
        ld a,(hl)
        cp e
        ret c
        ld a,b
        ld (nobj),a
        jr s16_o3
s16_hl: ld a,l                  ; HL += C
        add a,c
        ld l,a
        ret nc
        inc h
        ret
s16_ent:                        ; E = an entry: HL -> its bytes in SATBUF (BC, DE kept)
        ld l,e
        ld h,0
        add hl,hl
        add hl,hl
        ld a,h
        add a,SATBUF/256
        ld h,a
        ret
s16_span:                       ; A = an entry's byte 0 (its y - 1): HL -> its first line's count, A = its lines, as
        inc a                   ; msx/v9k/v9r.asm put_raw counts them (y -15 to 211; lines 0-211)
        cp 0F1h
        jr c,s16s1
        add a,16                ; (y -15 to -1: lines 0 to y + 15)
        ld hl,LINECNT
        ret
s16s1:  ld l,a
        ld h,LINECNT/256
        cp 212-15
        ld a,16
        ret c
        ld a,l                  ; (y 197 to 211: to line 211)
        neg
        add a,212
        ret

; --- (m2s16) sq_head on the V9990 edition (msx/ram2.asm x_sqh2, through fx_far; msx/enemies.asm sq_bike: the bike's
; record, $05, on a gated map with the street's queue full, v9g_bike's NC; any bike on the others). msx/bike.asm
; x_sq_head's rule put the bike alone in the queue and dropped every walker waiting there: main's quiet courses (QUI,
; QUS) lost records 46-62 so at tick 951, eight walkers, and m2s16's first build its clear courses' records 41-58 at 1177.
; Now, on a gated map with a place apart (sp_ap, K4k's), the queue's newest walker waits apart and the bike goes at the
; queue's head with the others kept behind it (v9g_bike); the one apart joins as the queue has room, lowest index first
; (g_join). Map 1, not a gated map, no place apart (8 queued and SP_APN apart), or a replacement's entry (bit 7):
; x_sq_head's rule (map 1's queue was never full at its bike in the checks' courses: tools/v9k/m2s16/lane_m1.tcl).
; (m2apt) g_apt's small entries (msx/v9k/v9gate.asm's end), here in the room before g_bkf's place
g2_cy:  pop iy                  ; (g2_gate's end, map 2 only) as it was; when its head comes (CY), g_apt's look first: the
        pop ix                  ; head's camera stamp read next (msx/enemies.asm spt_q) is its first one (registers as
        ret nc                  ; g2_gate leaves them)
        push af
        call g_apt
        pop af
        ret
gbk_m2a:                        ; (g_bkf, map 2 with the gate) g_apt's look first: a record joined since the last look has its
        call g_apt              ; first stamp back before the bike's rule moves the queue's newest apart; HL -> sp_q
        ld hl,sp_q
        ret
        if ($ > g_aptf) | (g_aptf+3 != g_bkff)
        error "msx/v9k/v9gate.asm: s16_sol reaches g_apt's entry, or it is not just before g_bkf (msx/equ.inc g_aptf, g_bkff)"
        endif
        ds g_aptf-$, 0
j_g_aptf:
        jp g_apt                ; (m2apt) g_aptf (msx/far8.asm vb_apt, through fx_far): map 2's records apart, their stamps
g_bkf:  ld a,(st_map)           ; map 1 keeps x_sq_head's rule (gbk_old, its copy): closed as test ROM 44 has it, it
        dec a                   ; changes only from ED-209's death on (the user, 2026-12-12; the main thread, at m2s16's
        jr z,gbk_old            ; merge)
        ld a,(g_on)
        or a
        jr z,gbk_old
        call gbk_m2a            ; (m2apt) g_apt's look, then HL -> sp_q (ld hl,sp_q's 3 bytes: gbk_old at its place)
        ld a,(hl)
        cp SP_WAIT
        jr c,gbk_old            ; (room: v9g_bike took it; never here)
        ld de,sp_ap
        ld b,SP_APN
gbk1:   ld a,(de)
        or a
        jr z,gbk2
        inc de
        djnz gbk1
        jr gbk_old
gbk2:   inc hl                  ; DE -> a place apart; HL -> the queue's head index
        ld a,(hl)
        dec a                   ; its newest: (head + SP_WAIT - 1) mod SP_WAIT, the queue full
        and SP_WAIT-1
        inc hl
        add a,l
        ld l,a
        adc a,h
        sub l
        ld h,a
        ld a,(hl)
        cp 80h
        jr nc,gbk_old
        inc a                   ; apart, as v9g_full keeps them (its index + 1)
        ld (de),a
        jp gbk_m2b              ; (m2apt) its first stamp kept with it (G_APK, G_APC), then the bike at the head, the others
        ds 4,0                  ;   behind it (CY; the 7 bytes of ld hl,sp_q, dec (hl), jp v9g_bike: gbk_old at its place)
gbk_old:                        ; (msx/bike.asm x_sq_head's rule, as it was there)
        ld hl,sp_q
        ld (hl),1
        inc hl
        ld a,(hl)
        inc hl
        ld e,a
        ld d,0
        add hl,de
        ld a,(sp_idx)
        dec a
        ld (hl),a
        ld a,e
        ld c,0
        call spc_of
        ld de,(cam_x)
        ld (hl),e
        inc hl
        ld (hl),d
        ret

; --- (m2apt) map 2's street records apart come from their edge, as the arcade's. A record read with the street's queue full
; waits apart (v9g_full: sp_ap, K4k's); the bike takes the queue's newest walker's entry, the walker waiting apart (g_bkf).
; Each joined the queue again with the camera of that moment (g_join's sq_push), and msx/enemies.asm sp_turn moves a
; street walker's place by the camera's move since its stamp: it came that much nearer the view's middle (m2vt's record
; 58, the bald thrower, read at port camera 832, came at x - camera 109 instead of the arcade's 271 and stood there).
; Here each place apart keeps its record's first stamp: the camera of its read (the look in the tick it went apart: every
; look of a tick sees the camera of the tick, msx/frame.asm camera_apply its first step) or its queue entry's (g_bkf). Once
; its record has left the place (joined: g_join), the look puts that stamp back on its queue entry, so that the record
; comes at the arcade's distance from its edge, whatever the camera's move (msx/enemies.asm spt_rec, its clamp at the
; street's end as before). The looks: each head that comes on map 2 (g2_cy: g2_gate's CY at its decision's end, before
; msx/enemies.asm spt_q reads the head's stamp; the round's opening's CY has none apart), g_bkf before it moves a walker
; apart, and each tick after the spawner while the street's
; queue is full (msx/far8.asm vb_apt, the van's bank's tick: a record goes apart only with the queue full, and the queue
; has room again only through a head taken or g_bkf, each with its look first, so that every record apart is seen in the
; tick it went apart, at its read's camera). A look at each call of the gate (113,620 on KRGF's map 2) moved map 2's
; pictures from its 55th tick (W/m2apt_runs/m1), a wrapper's call and return at each call (v3) from tick 227 on CLR
; (W/m2apt_runs/c3); these cost a jump at each decision and a test a tick until the queue fills. Map 1, closed as test
; ROM 44 has it, runs none of this: v9g_full, g_join and v9g_more are as before, and map 1 never reaches g2_gate
; (v9g_gate's g_map), g_bkf's map-2 part or FAR8's tick.
GAP_QR:   equ sp_q+2            ; the street queue's records (its ring: count, head, then SP_WAIT records)
        if ((G_APK&255)+SP_APN > 256) | ((G_APC&255)+2*SP_APN > 256) | ((GAP_QR&255)+SP_WAIT > 256) | ((sp_qc&255)+2*SP_WAIT > 256)
        error "msx/v9k/v9gate.asm: G_APK, G_APC, sp_q's street records or their camera words cross a page (m2apt's g_apt)"
        endif
g_apt:  push hl                 ; (registers kept) each place whose record changed since the last look
        push de
        push bc
        ld hl,sp_ap
        ld de,G_APK
        ld b,SP_APN
gap1:   ld a,(de)
        cp (hl)
        call nz,gap_p
        inc hl
        inc de
        djnz gap1
        pop bc
        pop de
        pop hl
        ret
gap_p:  push hl                 ; A = G_APK's byte (its record at the last look), HL -> sp_ap + p (its record now), DE ->
        push de                 ; G_APK + p (HL, DE, BC kept)
        push bc
        or a
        jr z,gap_c              ; (none there at the last look: a record new apart)
        dec a                   ; the record there at the last look has left the place: joined the street's queue (g_join)
        ld c,a
        ld a,e
        sub G_APK&255
        add a,a
        add a,G_APC&255
        ld e,a
        ld d,G_APC/256          ; DE -> its first stamp (G_APC + 2p)
        ld hl,sp_q
        ld b,(hl)               ; the records waiting
        inc hl
        ld a,(hl)               ; the head's entry
        inc b
        jr gap_f2
gap_f:  push af
        add a,GAP_QR&255
        ld l,a
        ld h,GAP_QR/256
        ld a,(hl)
        cp c
        jr z,gap_fx
        pop af
        inc a
        and SP_WAIT-1
gap_f2: djnz gap_f
        jr gap_0                ; (not waiting there: nothing to put back)
gap_fx: pop af                  ; A = its entry: its camera word (sp_qc + 2 x its entry, the street's queue) takes the stamp
        add a,a
        add a,sp_qc&255
        ld l,a
        ld h,sp_qc/256
        ex de,hl
        ldi
        ldi
gap_0:  pop bc
        pop de
        pop hl
        xor a                   ; the place's copy cleared
        ld (de),a
        ld a,(hl)               ; another record apart there now: new, its stamp the camera now
        or a
        ret z
        push hl
        push de
        push bc
gap_c:  ld a,(hl)               ; a record new apart: its first stamp, the camera now (the tick it went apart)
        ld (de),a
        ld a,e
        sub G_APK&255
        add a,a
        add a,G_APC&255
        ld l,a
        ld h,G_APC/256
        ld de,(cam_x)
        ld (hl),e
        inc hl
        ld (hl),d
        pop bc
        pop de
        pop hl
        ret
gbk_m2b:                        ; (gbk2) DE -> the place apart, its record's index + 1 there; the queue's newest entry (the
        ld a,e                  ; queue full) still holds that record and its stamp: both kept for g_apt (G_APK, G_APC)
        sub sp_ap&255
        ld c,a                  ; C = the place
        add a,G_APK&255
        ld l,a
        ld h,G_APK/256
        ld a,(de)
        ld (hl),a
        ld a,c
        add a,a
        add a,G_APC&255
        ld e,a
        ld d,G_APC/256          ; DE -> its stamp's word
        ld a,(sp_q+1)
        dec a
        and SP_WAIT-1           ; the newest entry: (head + SP_WAIT - 1) mod SP_WAIT
        add a,a
        add a,sp_qc&255
        ld l,a
        ld h,sp_qc/256
        ldi
        ldi
        ld hl,sp_q
        dec (hl)
        jp v9g_bike             ; the bike at the head, the others behind it (CY)
        if $ > 0C000h
        error "msx/v9k/v9gate.asm: FAR24 passes C000h (m2apt's g_apt)"
        endif
