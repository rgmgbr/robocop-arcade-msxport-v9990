; msx/van.asm (included by msx/far8.asm, run from FAR8_BANK at A000h; F5's b6, FAR8 since b6b): map 2's boss point and its
; boss, the van $0C (t02_map2 $95EE, van_spawn $9FDA, obj_0c $1D394; MAP2_TRUTH.md 1.6, 1.7 and 7;
; docs/F5_DESIGN.md 6.7, 6.8a, 7.6, 7.7). msx/ed209.asm (FAR) sends a map with a boss bank (st_bbank) here
; through the fixed code's bb_call: its tick (x_ed_tick, after the grenades, the motorcycle's picture and,
; before T, the crates' explosion) and its picture's job steps (x_ed_feed, ex_job).
;
; The boss point: the camera's x at st_cam_max (the arcade's 1280) is T. From then the camera never scrolls
; left (cam_blk bit 2 each tick: $FFB540 |= 4), the tune fades (MQ_FADE) and, once the play field's work is
; over, the set-up runs: the background of the van's band built from the tile cache into the display page
; the view does not show (FP: the V9958's ring half, page 1; the V9938's page not shown), then the van's
; pieces (tools/msxvan.py, the blob VAN27) loaded into FP and page 2's tile rows 4-5. The tile cache's RAM
; then holds the van (VN, as ED-209's EDO). T + 63: the boss tune ($38, the MSX's 2) and the van at (1616,
; 735); its first tick T + 64 (its age 1), its drive, gun, hits, fall, stop and door as the arcade's.
; Its picture (b6v: the van on two alternating pages, docs/F5_DESIGN.md 6.6): once the set-up has its band's
; background and its pieces in page 2 (the street actor's home, the tile cache's rows, free from the boss point)
; and both display pages show the arena (vf_on), each picture is drawn on the page not shown (d_page ^ 1): the
; union of its box there, its box on the page shown and the new one restored from page 2, its pieces over it
; (LMMM TIMP; while it flashes TNOT then TOR: every pixel 15), then, in one step, the rectangles the other
; objects left out of that page meanwhile copied from the page shown (msx/far4.asm vf_hcopy), the grenades and
; item D's projectiles drawn over it there with their caches taken again from it, and the flip: the page is
; shown from the next VBL. Every other VDP object copies onto both pages (gn_copy, fo_where), never into the
; rectangle the van's job draws. At 100 % (the user's "fidelity always").

VQ_T:      equ ED_PH+3          ; word: the ticks since T (T: 0)
VQ_SET:    equ ED_PH+5          ; the set-up: 0 the background's tiles, 1 its copy into page 2 (once the street
                                ; actor's home is free), 2 the pieces' lines, 3 the pages (vf_on), 4 done
VQ_R:      equ ED_PH+7          ; the background's next map row and column
VQ_C:      equ ED_PH+8
VQ_PC:     equ ED_PH+9          ; the loader's piece (van_tab's row) and next line
VQ_PL:     equ ED_PH+10
VAN_D1:    equ 1                ; (m2j) D1 (a): 1 the van waits for the street's backlog at T + 63 (0: it comes at once)
VAN_BLW:   equ 1800             ; (m2j) its cap in ticks (m2tg: 300 -> 1800, a deadlock guard only: map 1's et_wait has none)
VAN_BLE:   equ 150              ; (eq1s) and after the fade's 63 ticks: map 1's G_EDIN (msx/v9k/v9gate.asm), ED-209's last wait
VAN_BY:    equ 32               ; (eq1s) px right of the window's edge where a walker who has just come still counts (record 63's 48)
VQ_WF:     equ ED_PH+7          ; (eq1s; VQ_R, the V9938 set-up's, which never runs here) not 0 from T while the round's tune plays
                                ; on, somebody still waiting; 0 once its fade is asked (VQ_T counts from there)
VQ_RND:    equ ED_PH+17         ; word: the coin's generator (never 0)
VQ_PH:     equ ED_PH+20         ; 1: this punch of his has hit the window
; (kept: ED_PH+2 bm_on, +6 ed_job, +11-16 the explosion's requests, +19 ex_job, +24 on the motorcycle's)

VN:        equ tc_slot+64       ; the van (the tile cache's RAM, free from the set-up's end; tc_slot+43-52
vn_on:     equ VN               ;   are the clear's): 0 none, 1 driving, 2 fallen and rolling, 3 stopped
vn_xf:     equ VN+1             ; x: its fraction (1/256) and pixels (word)
vn_x:      equ VN+2
vn_v:      equ VN+4             ; word: +$40, 8.8 signed
vn_vx:     equ VN+6             ; word: this tick's speed, 8.8
vn_age:    equ VN+8             ; word: its ticks (1 at T + 64)
vn_gc:     equ VN+10            ; $FFB76C: the gun's countdown (signed)
vn_gd:     equ VN+11            ; $FFB76D: the gunman's frame (low nibble), his flash's (high)
vn_ge:     equ VN+12            ; $FFB76E: their timer (FFh: none)
vn_wh:     equ VN+13            ; +$38: the wheels' frame 1-2, +$3E their timer
vn_wt:     equ VN+14
vn_rock:   equ VN+15            ; word: its turning line, +$3C (x0 - 72)
vn_hp:     equ VN+17            ; its energy
        if vn_hp != tc_slot+81  ; (m2tg) msx/v9k/v9gate.asm G2_VNHP (map 2's gate: D1's end rule)
        error "msx/van.asm: vn_hp is not msx/v9k/v9gate.asm's G2_VNHP"
        endif
vn_fl:     equ VN+18            ; the hit's flash: ticks left
vn_cool:   equ VN+19            ; ticks before its touch costs him again
vn_sm:     equ VN+20            ; the smoke's frame 1-4 (0: none), its timer
vn_smt:    equ VN+21
vn_door:   equ VN+22            ; the door's frame (0: none)
vn_st:     equ VN+23            ; word: the ticks since its stop (S: 0)
vn_np:     equ VN+25            ; $FFB76F: the passengers made
vn_d1:     equ VN+26            ; 1: D + 1 next (its last step of the drive, then the fall)
vd_x:      equ VN+27            ; the picture drawn: x (word, 0: none), wheels, gunman, his flash, the hit's
vd_wh:     equ VN+29            ; flash, smoke, door (tools/checkframe.py reads them)
VD_N:      equ 6
vj_x:      equ VN+35            ; the job's picture (the same layout)
vj_wh:     equ VN+37
vj_ux:     equ VN+43            ; the job: the union's page x (even), width (even), first page line, lines;
vj_uw:     equ VN+44            ; the piece being drawn and the pieces
vj_uy:     equ VN+45
vj_uh:     equ VN+46
vj_k:      equ VN+47
vj_n:      equ VN+48
vj_l:      equ VN+49            ; 24 x (van_tab's row, dx, dy, op)
VN_LEN:    equ 49+4*24
VC_R1:     equ 68               ; its children's first record (tools/spawnlist.py: the riders, then the eight
                                ; passengers)
VAN_X0:    equ 1616             ; van_spawn's place (its y: VAN_Y's page line VAN_PY on map 2's ring)
VAN_Y:     equ 735
VAN_PY:    equ VAN_Y&255
VAN_HP:    equ 12               ; its energy, Normal and Hard (energy_by_difficulty: Easy 6, Hardest 18)
VAN_STOP:  equ 1440             ; the camera's x + 160: its stop
VB_R0:     equ 21               ; the background's map rows and columns: the band y 637-740 (page lines
VB_R1:     equ 30               ; 125-228) and x 1352-1535 (page x 72-255) at the camera's last place; (b6h) built
                                ; from the riders' first line (VS_Y0, rows 21-22 more), their strip above the band
VB_C0:     equ 68
VB_X0:     equ 72               ; (the band's page x and lines: FP holds the same there)
VB_Y0:     equ 125
VB_Y1:     equ 229
VB_LINES:  equ 32               ; the pieces' lines loaded a tick (544 lines, 13.7 KB: 17 ticks)
VB_HX:     equ 32               ; (b6v) the band's background in page 2 (x 32-215, lines 624-727: the street
VB_HY:     equ 624              ;   actor's home): page x VB_X0 at VB_HX, page line VB_Y0 at VB_HY
VD1:       equ VN+150           ; (b6v) page 1's picture (vd_x: page 0's), the same layout
VG:        equ VN+242           ; (b6v) each grenade's part of the job's rectangle: met, its page x, line, dx,
VG_LEN:    equ 7                ;   width, dy, lines
VN_WT:     equ VN_PS+2          ; (b6b) the ticks the passengers have waited for an enemy of the arena in the
VN_WAIT:   equ 200              ;   street slot, in the view; at VN_WAIT it goes (the map's end never waits on it)
        if VN_LEN+64 > 512
        error "msx/van.asm: the van's state past tc_slot's 512 bytes"
        endif
; (b6h) its two riders ($01 v5, van_spawn: x - 40 and x - 16, y - 80), drawn by its job over its parts, no sprite (the
; user's "c, por fidelidade", 2026-11-17): their blocks (the working slot's layout, SL_LEN each, run there by vr_tick),
; the poses drawn (vd_r page 0's, VD1R page 1's, vj_r the job's, a byte a rider: 0 none, else 1 + (frame - 6) + 3 x
; facing: tools/msxvan.py VP_RB, VP_RG) and the restore's sub-step (vj_s: 1-2 the strip above the band)
vd_r:      equ VN+145
vj_r:      equ VN+147
vj_s:      equ VN+149
VD1R:      equ VD1+8
VR_BLK:    equ VN+260           ; (after VG's two grenades, VN+242-255)
VR_SLOT:   equ 5                ; (their cur_slot at the spawn; each tick a free field slot's: vr_slot)
RIDER_DY:  equ -80              ; (their y from the van's; x - 40, x - 16: vl_rider's callers)
        if (VR_BLK+2*SL_LEN > tc_slot+512) | (VD1R+2 > VN_PS) | (VN+242+2*VG_LEN > VR_BLK) | (VN_MK < VD1R+2) | (VN_MON >= VN_PS)
        error "msx/van.asm: the riders' state does not fit the tile cache's RAM"
        endif
        if (VR_BLK != VN_PS+60) | (vn_gd != tc_slot+75) | (vn_sm != tc_slot+84) | (vn_fl != tc_slot+82) | (VN+127 != tc_slot+64+47+80)
        error "msx/van.asm: msx/v9k/v9van.asm's VV_RB, VV_VGD, VV_VSM or VV_VFL off the van's state (m2j3)"
        endif
; (m2j3) msx/v9k/v9van.asm's vv_part: the crew's blocks in front of layer A (vn_flist), in vj_l's room past Way A's
VN_FL:     equ VN+127           ; state (VN+47-VN+126): the count, then VN_FLX words
VN_FLX:    equ 8
VN_WOF:    equ 9                ; (a passenger's way out: list 5 with fewer ticks left)
        if (VN_FL+1+2*VN_FLX > vd_r) | (XS_N2T != XS_N2+XS_N2B)
        error "msx/van.asm: VN_FL past vj_l's room, or the crowd slots' runs"
        endif

        if V9K                  ; (m2j3) FAR8's entries for msx/v9k/v9van.asm (FAR33, through fx_far), past msx/far8.asm's
vn_jsort:  jp vn_sort           ; table: FAR_AT+9 vv_part's table order, FAR_AT+12 the door's VRAM step
vn_jdoor:  jp vn_dstep
        if vn_jsort != FAR_AT+9
        error "msx/van.asm: vn_jsort off FAR_AT+9 (msx/v9k/v9van.asm calls it there)"
        endif
        endif
; --- the tick (bb_call from msx/ed209.asm x_ed_tick)
x_vb_tick:
        ld a,(ED_PH)
        or a
        jr nz,vt_on
        ld hl,(cam_x)           ; (phase 0) the boss point: the camera at its last x
        ld de,(st_cam_max)
        or a
        sbc hl,de
        ret c
        ld a,1
        ld (ED_PH),a
        if V9K & VAN_D1         ; (eq1s) the fade is vt_set's: when nobody waits any more, map 1's order (msx/ed209.asm et_wait)
        ds 5
        else
        ld a,MQ_FADE
        ld (mus_q),a
        endif
        if V9K                  ; (m2j, msx2.md (b) 10) the V9990 edition draws the van with no V9938 set-up: VQ_SET 4 at
        ld hl,0FFFFh            ; T (vq_load never runs, nor its holds: b5's movers dropped, b6's street actor evicted),
        ld (VQ_T),hl            ; and VQ_T from -1, so that VQ_T 63 is T + 63: the tune and van_spawn at T + 63, the van's
                                ; first tick at T + 64 (BP-02)
        ld a,4
        ld (VQ_SET),a
        xor a
        ld (VN+50),a            ; (m2j2) Way A's job from its first step (msx/v9k/v9van.asm VV_PH, in vj_l's room)
        ld (VN_FL),a            ; (m2j3) no crew in front yet
        ld (VN+67),a            ; (m2j3) the door: layer B's second half, its first step (msx/van.asm VV_DH, VV_DS)
        ld (VN+68),a
        else
        ld hl,0
        ld (VQ_T),hl
        xor a
        ld (VQ_SET),a
        endif
        ld (VQ_PH),a
        ld a,VB_R0
        ld (VQ_R),a             ; (eq1s: VQ_WF, the round's tune plays on)
        ld a,VB_C0
        ld (VQ_C),a
        ld hl,(st_cam_max)      ; (the V9958's ring left of the view given up, as ED-209's)
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        dec l
        ld a,l
        ld (col_lo),a
        if V9K                  ; (m2j4) the coin's seed: the logic's ticks at T (msx/equ.inc g_tick, mod 256), so that
        ld a,(g_tick)           ; the van's path follows the play's ticks, never the pictures' rate (vbl_count). The
        else                    ; arcade's coin, $FF8008 bit 0, sums its frame waits' idle turns and their count (REA
        ld a,(vbl_count)        ; $17BA, $17E8, $1D534): its own ticks' spare time, no generator of its own, and none
        endif                   ; that our pictures share
        or 1
        ld (VQ_RND),a
        ld (VQ_RND+1),a
        jr vt_lock
vt_on:
        cp 3
        jr nz,vt_lock
        ld hl,cam_blk           ; (the clear: no scroll to the left still, t02_map2's every tick; the van's
        set 2,(hl)              ; smoke and picture go on)
        call van_life
        jp clear_far2
vt_lock:
        ld hl,cam_blk           ; no scroll to the left
        set 2,(hl)
        ld hl,(VQ_T)
        inc hl
        ld (VQ_T),hl
        ld a,(VQ_SET)
        cp 4
        jr z,vt_set
        call vq_load            ; (the pieces' lines, once the background is built)
        ld hl,(VQ_T)            ; (the van waits for its set-up: none before it is in VRAM)
        ld de,63
        or a
        sbc hl,de
        ret c
        ld hl,62
        ld (VQ_T),hl
        ret
vt_set:
        if V9K & VAN_D1         ; (m2j, D1 (a): docs/V9990_MAP2_PLAN.md D1) the street's backlog comes in first and the van waits for it,
        ld a,(ED_PH)            ; as ED-209 does on map 1. ED_PH 2 on: the van's life
        cp 2
        jp nc,van_life
        ld a,(VQ_WF)            ; (eq1s, 2026-12-21) in map 1's order (msx/ed209.asm et_wait), which rounds 2, 4 and 5 had the other way
        or a                    ; round (the fade at T, then the wait: up to 62 s with no music): the round's tune plays on while
        jr z,vts0               ; anybody still waits; when nobody does, the fade, the arcade's 63 ticks, the van with its tune.
        call vt_who             ; Nobody at T: the fade at T and the van at T + 63, the arcade's ticks
        ret c                   ; (VQ_T counts from T: vt_xs2c's cap)
        xor a
        ld (VQ_WF),a
        ld h,a
        ld l,a
        ld (VQ_T),hl
        ld a,MQ_FADE
        ld (mus_q),a
        ret
vts0:   ld hl,(VQ_T)
        ld de,63
        or a
        sbc hl,de
        ret c
        ld de,VAN_BLE           ; (a walker who has come on the window meanwhile holds it VAN_BLE ticks at most, as map 1's
        sbc hl,de               ; v9g_edin holds ED-209)
        call c,vt_who
        ret c
        else
        ld hl,(VQ_T)
        ld de,63
        or a
        sbc hl,de
        jr c,vt_wait
        jp nz,van_life
        endif
vts_go: ld a,2                  ; the boss tune and the van with its riders
        ld (ED_PH),a
        ld (mus_q),a
        call vn_init
vt_wait:
        ret
        if V9K & VAN_D1
vt_who:                         ; (eq1s) CY: somebody still waits. The records apart join the street's queue as it has room (v9g_blog's
        ld a,FAR24_BANK         ; g_join; its answer, map 1's slots, is not asked for here)
        ld hl,g_blogf
        call fx_far
        ld a,(sp_q)             ; a record in the street's queue or apart: no cap, as et_wait has none (nobody is left out, and
        ld hl,sp_ap             ; nobody comes at or after the van's death)
        ld b,VT_APN
vtw1:   or (hl)
        inc hl
        djnz vtw1
        or a
        scf
        ret nz
        jp vt_xs2c              ; or a street walker: VAN_BLW ticks at most (msx/far8.asm), then vt_xs2
vt_xs2: ld hl,vt_tab            ; (m2tg, D1) CY while a street walker of any slot is on the window or about to come on it
vtx1:   ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret z
        push hl
        push de
        pop ix
        call vt_run             ; (msx/far8.asm)
        pop hl
        jr nc,vtx1
        ret
VT_APN:    equ 7                ; (msx/v9k/v9gate.asm SP_APN)
vt_tab: dw sl_blk               ; map 2's slots that hold a walker
        db 2
        dw fo_blk
        db FO_N
        dw XS_B2
        db XS_N2
        dw XS_BB
        db XS_N2B
        ds 3
        ds 5                    ; (vn_init and all after it stay at their places)
        endif

vn_init:                        ; van_spawn: the van at (1616, 735), energy 12, its riders queued
        ld hl,VN
        ld b,49
vi1:
        ld (hl),0
        inc hl
        djnz vi1
        ld a,1
        ld (vn_on),a
        ld hl,VAN_X0
        ld (vn_x),hl
        ld a,VAN_HP
        ld (vn_hp),a
        ld a,1
        ld (vn_gd),a
        ld a,0FFh
        ld (vn_ge),a
        xor a
        ld (VN_PS),a
        ld (VN_PS+1),a
        ld (VN_WT),a
        ld (VN_WO),a
        ld hl,VN_MK             ; (b6j) no slot of the street block masked by the body in either set
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        if V9K == 0             ; (m2j, msx2.md (b) 4: on the V9990 edition they come, as the arcade's; no mover's hold
        ld (sp_q),a             ; writes the van's RAM there: bk_slot writes tc_slot only for a tile the cache holds, and
        ld (sp_q+SPQ_LEN),a     ; tc_load loads none) (b6b, the crew's rule) the arena's enemies still waiting for a
        endif                   ; sprite slot never come (none may start a mover: its home's hold writes the tile cache's
        ld hl,0                 ; RAM, the van's); (b6h) its two riders (van_spawn) made at once in their blocks,
        ld (vd_r),hl            ; no sprite slot (vr_tick runs them, the job draws them); none drawn yet
        ld (vj_r),hl
        ld (VD1R),hl
        ld (vj_s),a
        ld hl,VR_BLK
        ld c,VC_R1
        ld a,VR_SLOT
        call vr_make
        ld hl,VR_BLK+SL_LEN
        ld c,VC_R1+1
        ld a,VR_SLOT+1
vr_make:                        ; HL -> a rider's block, C = its record, A = its cur_slot: en_spawn in the working
        push hl                 ; slot (the record's fields, frame 1, placed from the van: vb_spawn; the type
        ld b,a                  ; bank's first action), then into the block
        ld a,(cur_slot)
        push af
        ld a,b
        ld (cur_slot),a
        ld a,c
        ld hl,en_spawn
        call fx_keep
        pop af
        ld (cur_slot),a
        pop de
        ld hl,en_on
        ld bc,SL_LEN
        ldir
        ret

; --- (b6h) the riders' ticks: each as en_update runs a slot (msx/enemies.asm): its block into the working slot, its
; flash, task_19's wait, en_step (its script: aim and fire, its move, his shots and fist, its death), close_any; then
; its block back. Killed, it leaves the van's picture for a free sprite slot (its fall, as obj_step6 makes it): the
; slot up high first, its sprites this tick (as msx/field.asm fo_handover); else the street slot, drawn from the next
; tick (en_prep orders the street slot's pairs first: none added after en_update); none free, its death runs on in
; its block, unseen, moved as a slot's would be, till its end (as a killed gunman up high whose fall finds slot 1 held,
; msx/field.asm fo_handover). Marked a rider there (VN_PS 1): the map's end waits for the passengers only.
vr_tick:
        ld c,2+FO_N
        ld hl,VR_BLK
        call vr_slot
        push bc
        call vr_one
        pop bc
        ld hl,VR_BLK+SL_LEN
        call vr_slot
vr_one:                         ; HL -> a rider's block, A = its cur_slot
        ld c,a
        ld a,(hl)
        or a
        ret z
        ld a,(cur_slot)
        push af
        ld a,c
        ld (cur_slot),a
        push hl
        ld de,en_on
        ld bc,SL_LEN
        ldir
        ld hl,en_flash
        ld a,(hl)
        or a
        jr z,vro1
        dec (hl)
vro1:
        xor a
        ld (en_close),a
        ld (en_hid),a
        ld a,(en_dead)          ; (B: dying since an earlier tick)
        ld b,a
        call en_wait
        jr nz,vro_out
        push bc
        ld hl,en_step
        call fx_keep
        pop bc
        ld a,(en_close)
        ld hl,close_any
        or (hl)
        ld (hl),a
        ld a,(en_on)
        or a
        jr z,vro_out
        ld a,(en_dead)
        or a
        jr z,vro_out
        dec b                   ; (killed in an earlier tick with no sprite slot free: its death runs on here,
        jr nz,vro_h             ; moved as a slot's would be: en_step leaves a dying object of a slot from 2 on
        ld hl,en_move           ; where it is, msx/enemies.asm ets4, the field slots' gunmen)
        call fx_keep
vro_h:                          ; (b6i) the slot up high takes it at its kill or the first tick it is free, its
        ld de,sl_blk+SL_LEN     ; sprites in that tick (as fo_handover): the rest of its fall seen (VN-19). Not
        ld a,(de)               ; the street slot: the dying $02's falling frame has 14 sprite rows, the street
        or a                    ; slot 12 pattern slots (msx/cold_far.asm o1_dies; b6h's fallback there was never
        jr nz,vro_out           ; met by a run)
        ld hl,en_on
        ld bc,SL_LEN
        ldir
        ld a,1
        ld (VN_PS+1),a
        ld hl,en_prep           ; (slot 1's draw block: cur_slot is neither 0 nor 7, msx/enemies.asm db_ptr)
        call fx_keep
        xor a
        ld (en_on),a
vro_out:
        pop de
        ld hl,en_on
        ld bc,SL_LEN
        ldir
        pop af
        ld (cur_slot),a
        ret

vr_slot:                        ; C = the field slot taken last (2 + FO_N: none yet): A = C = the next free one below,
        push hl                 ; its cur_slot for a rider's tick (weapon 2's once-through bit, msx/enemies.asm
vsl0:                           ; shot_hit: no live object shares it; map 2's arena fills field slot 5 at its boss);
        dec c                   ; none free (never at map 2's boss): 7, the van's
        ld a,c
        cp 2
        jr c,vsl_n
        call sl_ptr_a
        ld a,(hl)
        or a
        jr nz,vsl0
        ld a,c
        pop hl
        ret
vsl_n:
        ld a,7
        pop hl
        ret

vr_pose:                        ; IX -> a rider's block: A = its pose as the job draws it (0: none, or dying: its
        xor a                   ; fall is a sprite slot's; frames 6-8 only, $01's aim, which its script never leaves
        cp (ix+0)               ; from its first tick)
        ret z
        cp (ix+en_dead-en_on)
        jr nz,vrp0
        ld a,(ix+en_frame-en_on)
        sub 6
        cp 3
        jr nc,vrp0
        bit 0,(ix+en_face-en_on)
        jr z,vrp1
        add a,3
vrp1:
        inc a
        ret
vrp0:
        xor a
        ret

vn_queue:                       ; C = a child's record, B = its sprite slot: into the slot's queue (sq_push,
        push bc                 ; the camera of the moment)
        ld c,b
        call spq_of
        pop bc
        ld b,c
        jp sq_push

; --- its life, a tick: the drive ($1D450), the gun, the wheels, its hits, its fall, its stop and door, its
; voice, then its picture's job when it differs from the one drawn
van_life:
        ld a,(vn_on)
        or a
        ret z
        call vr_tick            ; (b6h) its riders first (b6b's order: sprite slot 1's, before the van's tick)
        if V9K                  ; (m2j3, b7) no enemy of the arena gives its slot up to the crew: the passengers come
        xor a                   ; into map 2's crowd slots (msx/ramx.asm x_xs_turn2) and wait for one there as every
        ld (VN_WT),a            ; character does; a killed rider's death runs in his block, drawn (b8:
        else                    ; msx/v9k/v9van.asm vv_spr)
        ld c,1                  ; (b6b, the crew's rule) each sprite slot the crew waits for: the slot up high,
        call vn_evict           ; then the street slot, where the passengers (the map's end) wait VN_WT ticks
        ld c,0                  ; at most for an enemy of the arena that stays in the view (the arcade's own:
        call vn_evict           ; a street thug that bounced off him on Hard stands for good, vx 0; obj_run_c
        ld hl,VN_WT             ; $59CA clears +$A at the bounce's end)
        jr z,vl_w0
        inc (hl)
        ld a,(hl)
        cp VN_WAIT
        jr c,vl_w1
        xor a
        ld (sl_blk),a           ; (its en_on 0)
vl_w0:
        ld (hl),0
vl_w1:
        endif
        ld hl,vn_fl             ; (the hit's flash: the damage's tick and the next)
        ld a,(hl)
        or a
        jr z,vl_a
        dec (hl)
vl_a:
        ld hl,(vn_age)
        inc hl
        ld (vn_age),hl
        ld a,h
        or a
        jr nz,vl_go
        ld a,l
        dec a
        jr nz,vl_v
        ld (vn_wt),a            ; ($1D3EC at its first tick: wheels 1, +$3C = x - 72, +$40 = -12.0,
        inc a                   ; the gun's countdown 96; the ENEMY bar)
        ld (vn_wh),a
        ld (b_on),a
        ld (b_step),a           ; (hud_enemy_init: 12 >> 3)
        ld a,VAN_HP
        ld (b_hp),a
        ld hl,(vn_x)
        ld de,-72
        add hl,de
        ld (vn_rock),hl
        ld hl,-12*256
        ld (vn_v),hl
        ld a,96
        ld (vn_gc),a
vl_v:
        ld a,l                  ; its voice $4D at its ages 48, 112 and 240 (vehicle_voice $3494)
        cp 48
        jr z,vl_vo
        cp 112
        jr z,vl_vo
        cp 240
        jr nz,vl_go
vl_vo:
        ld a,04Dh
        call sfx
vl_go:
        ld a,(vn_on)
        dec a
        jp nz,vl_down
        call vl_drive
        ld a,(vn_d1)            ; (D + 1: its last step of the drive, then the fall: the gunman gone, the
        or a                    ; smoke on)
        jr z,vl_hits
        ld a,2
        ld (vn_on),a
        xor a
        ld (vn_gd),a
        dec a
        ld (vn_ge),a
        ld a,1
        ld (vn_sm),a
        ld a,2
        ld (vn_smt),a
        jp vn_want
vl_hits:
        call vn_hits
        jp vn_want
vl_drive:
        ld a,(vn_gc)            ; a sign flip on a coin at the countdown's 80, 64, 16 and 0
        and 02Fh
        jr nz,vd1
        call vn_coin
        jr nz,vd1
        ld hl,(vn_v)
        call vn_neg
        ld (vn_v),hl
vd1:
        ld hl,(vn_x)            ; at its turning line: -10.0
        ld de,(vn_rock)
        or a
        sbc hl,de
        jr c,vd2
        ld hl,-10*256
        ld (vn_v),hl
vd2:
        ld hl,(vn_v)            ; + 0.1875; its speed: +-2.0 by its sign while the integer part (floor) is
        ld de,030h              ; 2 or more either way, else +$40
        add hl,de
        ld (vn_v),hl
        ld a,h
        add a,2
        cp 1
        jr c,vd_clamp
        cp 4
        jr c,vd3b
vd_clamp:
        bit 7,h
        ld hl,0200h
        jr z,vd3b
        ld hl,0FE00h
vd3b:
        ld (vn_vx),hl
        ld a,(vn_ge)            ; the gunman's timer: his flash off at 5, his frame 1 again at its end
        inc a
        jr z,vd4
        dec a
        cp 5
        jr nz,vd3c
        ld hl,vn_gd
        ld a,(hl)
        and 0Fh
        ld (hl),a
        ld a,5
vd3c:
        dec a
        ld (vn_ge),a
        inc a
        jr nz,vd4
        ld hl,vn_gd
        ld a,(hl)
        and 0F0h
        or 1
        ld (hl),a
vd4:
        ld hl,vn_gc             ; the gun: its countdown's borrow fires a shell (type 5, direction 7, from
        dec (hl)                ; x - 80, y - 48; proj_spawn: sound $28), every 81 ticks
        jp p,vd5
        ld (hl),80
        ld a,012h
        ld (vn_gd),a
        ld a,8
        ld (vn_ge),a
        ld hl,(vn_x)
        ld de,-80
        add hl,de
        ld de,VAN_Y-48
        ld a,7
        ld c,5
        call eb_fire
vd5:
        ld hl,vn_wt             ; the wheels: a frame every 3 ticks
        dec (hl)
        jp p,vn_move
        ld (hl),2
        ld hl,vn_wh
        ld a,(hl)
        xor 3
        ld (hl),a
vn_move:                        ; obj_after: x += vx (16.8); its riders on the roof by as much (they never come
        ld hl,(vn_x)            ; down by themselves: obj_0c_riders $1D6F0 gives them its speeds every tick)
        push hl
        call vn_mv
        pop de
        ld hl,(vn_x)
        or a
        sbc hl,de
        ret z
        ex de,hl                ; DE = the pixels moved
        ld b,2
        ld ix,VR_BLK            ; (b6h: their blocks)
vmr1:
        ld a,(ix+0)             ; (a live rider: $01 variant 5, not dying)
        or a
        jr z,vmr2
        ld a,(ix+en_type-en_on)
        dec a
        jr nz,vmr2
        ld a,(ix+en_var-en_on)
        cp 5
        jr nz,vmr2
        ld a,(ix+en_dead-en_on)
        or a
        jr nz,vmr2
        ld l,(ix+en_x-en_on)
        ld h,(ix+en_x+1-en_on)
        add hl,de
        ld (ix+en_x-en_on),l
        ld (ix+en_x+1-en_on),h
vmr2:
        push de
        ld de,SL_LEN
        add ix,de
        pop de
        djnz vmr1
        ret
vn_mv:
        ld hl,(vn_vx)
        ld a,h
        ld e,a
        rla
        sbc a,a
        ld d,a                  ; DE = the pixels, sign-extended
        ld a,(vn_xf)
        add a,l
        ld (vn_xf),a            ; (the fraction's carry into the pixels)
        ld hl,(vn_x)
        adc hl,de
        ld (vn_x),hl
        ret

vl_down:                        ; (vn_on 2-3) fallen: rolling left at 1.0, the wheels turning, till its x is
        dec a                   ; under 1440 (S: it stops, $1A, the door), then still; its smoke for
        jr nz,vdn_s             ; good, the door open 8 ticks after S
        ld hl,-0100h
        ld (vn_vx),hl
        call vn_wheels
        call vn_smoke
        call vn_move
        ld hl,(vn_x)
        ld de,VAN_STOP
        or a
        sbc hl,de
        jp nc,vn_want
vdn_stop:
        ld a,3
        ld (vn_on),a
        ld a,1
        ld (vn_door),a
        ld a,01Ah               ; (b6i) the arcade asks $19, then $1A 36 us later (pc $1D5C2, $1D606); its sound
        call sfx                ; driver keeps the last command it read, so the YM2203 plays $1A alone (MAME's
                                ; fight run: $1A's patch and key-on F0h on FM voice 0, none of $19's on voice 1).
                                ; One request: no VBL between two, no frame of $19 before $1A cuts it
        ld hl,0
        ld (vn_st),hl
        ld (vn_vx),hl
        jp vn_want
vdn_s:
        ld hl,(vn_st)
        inc hl
        ld (vn_st),hl
        ld a,l
        cp 8
        jr nz,vdn_p
        ld a,h
        or a
        jr nz,vdn_p
        ld a,2
        ld (vn_door),a
vdn_p:
        call vn_unload
vdn_t:
        call vn_smoke
        jp vn_want

vn_unload:                      ; obj_0c_unload: a passenger every 33 ticks from S + 40 (van_unload_one's table,
        ld a,(vn_np)            ; records VC_R1 + 2 on; $FFB76F counts them); then the end ($95EE): the eighth
        cp 8                    ; made and none left in a queue or a sprite slot
        jr nc,vu_end
        ld hl,(vn_st)
        if V9K                  ; (m2j3, b7) queued a tick before: made at S + 40 + 33 n as the arcade's (the crowd's
        ld de,-39               ; turn serves the queue in the next tick: msx/ramx.asm x_xs_turn2)
        else
        ld de,-40
        endif
        add hl,de
        ret nc
        ld e,a                  ; (S + 40 + 33 n)
        ld d,0
        ld b,33
        ld c,0
vun1:
        ld a,e
        or a
        jr z,vun2
        ld a,c
        add a,b
        ld c,a
        dec e
        jr vun1
vun2:
        ld a,h
        or a
        ret nz
        ld a,l
        cp c
        ret nz
        ld a,(vn_np)
        inc a
        ld (vn_np),a
        add a,VC_R1+1
        ld c,a                  ; C = its record, B = the street slot (every passenger, $01 v4's too: the
        ld b,0                  ; slot up high is the riders')
        jp vn_queue
vu_end:
        ld a,(ED_PH)            ; (once)
        cp 3
        ret z
        ld hl,VN_PS             ; a passenger's slot freed: unmarked
        ld de,sl_blk
        call vue_s
        ld hl,VN_PS+1
        ld de,sl_blk+SL_LEN
        call vue_s
        ld a,(VN_PS)            ; (FFh a passenger, 1 a rider: msx/enemies.asm vb_spawn)
        inc a
        ret z
        ld a,(VN_PS+1)
        inc a
        ret z
        ld c,0                  ; none waiting in the street's queue or the one up high
        call vue_q
        ret nz
        if V9K                  ; (m2h) and no passenger in map 2's crowd slots (vue_x; the same 6 bytes)
        call vue_x
        ret nz
        nop
        nop
        else
        ld c,1
        call vue_q
        ret nz
        endif
        ld hl,eb_tab            ; (b6b, EN-02: proj_clear $2940, objs_end_clear $5EFE) every enemy projectile
        ld de,EB_LEN            ; and grenade goes (D's and the grenades' pictures follow their bullets)
        ld b,EB_N
vue_e1:
        ld (hl),0
        add hl,de
        djnz vue_e1
        ld a,3                  ; the clear (stage_clear_go $99E6; msx/far3.asm x_map_end's): the clock
        ld (ED_PH),a            ; stopped, the music, the jingle's sequence (msx/far2.asm x_ed_clr)
        ld a,MQ_STOP
        ld (mus_q),a
        ld a,1
        call sfx
        xor a
        if V9K                  ; (m2j3) ENEMY stays, its bar empty, to the round's end: MAME m2n's 2100-2340 (STAGE
        else                    ; CLEAR over the arena, not in the HUD's row)
        ld (b_on),a             ; (ENEMY off: STAGE CLEAR in the HUD's row, msx/weapons.asm x_w_hud, as ED-209's clear)
        endif
        ld (t_run),a
        ld (clr_ev),a
        ld h,a
        ld l,a
        ld (clr_vt),hl
        ld a,(vbl_count)
        ld (clr_vl),a
        ld a,0FFh
        ld (h_e),a
        ret
vue_s:                          ; HL -> a slot's mark, DE -> its block: the mark cleared when the slot is free
        ld a,(de)
        or a
        ret nz
        ld (hl),a
        ret
vue_q:                          ; C = a slot: NZ when its queue holds a passenger (records VC_R1 + 2 on)
        call spq_of
        ld b,(hl)               ; (its count, head, records)
        inc hl
        ld a,(hl)
        inc hl
        ld e,a
vuq1:
        ld a,b
        or a
        ret z
        push hl
        ld a,e
        and SP_WAIT-1
        ld c,a
        ld a,l
        add a,c
        ld l,a
        jr nc,vuq2
        inc h
vuq2:
        ld a,(hl)
        pop hl
        sub VC_R1+2
        cp 8
        jr c,vuq_yes
        inc e
        dec b
        jr vuq1
vuq_yes:
        or 1
        ret

x_vb_run:                       ; (b6b; msx/enemies.asm en_step, the street slot's passenger while VN_WO) obj_run_b
        ld hl,VN_WO             ; $49B0 (MAP2_TRUTH.md 7.7, VN-21): its ticks 1-16 right at 2 px a tick on y 711,
        ld a,26                 ; frames 1, 2, 3 five ticks each and 4 at the 16th, under the van's body and over
        sub (hl)                ; its door (list 2): (b6j, VN-20) drawn, its pixels left of the body's last opaque
        dec (hl)                ; column (x + 64) masked out by msx/pieces.asm pq_van; 17-24 it falls (list 5, over
        cp 17                   ; the van, whole: y 711, 712, 714, 717, 721, 726, 732, 735); not a target, no touch
        jr nc,vr_fall           ; (+$27 0, 4); at 25 it has landed: its type's own tick from its start (x 1511, y
        ld c,a                  ; 735) next tick
        ld hl,(en_x)
        inc hl
        inc hl
        ld (en_x),hl
        xor a
        ld (en_face),a
        ld a,c
        dec a
        ld b,0
vr1:
        inc b
        sub 5
        jr nc,vr1
        ld a,b
        ld (en_frame),a
        ret
vr_fall:
        cp 25
        ret nc
        sub 17
        cp 7
        jr c,vr2
        ld a,3
vr2:
        ld e,a
        ld d,0
        ld hl,(en_y)
        add hl,de
        ld (en_y),hl
        ret

vn_evict:                       ; (b6b) C = a sprite slot: while one of the crew waits for it, an enemy of the
        call spq_of             ; arena holding it gives it up when it is wholly out of the locked view (its
        ld a,(hl)               ; sprite's 16 px each side of its x): the arcade keeps it off the screen
        or a                    ; (obj_after removes it 128 px out), but no slot can wait for an enemy no
        ret z                   ; shot can reach (b6's deadlock: a street thug 23 px left of the view). NZ:
        ld hl,VN_PS             ; one of the arena holds it in the view while the crew waits; else Z
        ld b,0
        add hl,bc
        ld a,(hl)
        or a
        jr nz,vev_z             ; (the crew's own: a rider, a passenger)
        ld hl,sl_blk
        dec c
        jr nz,vev1
        ld hl,sl_blk+SL_LEN
vev1:
        ld a,(hl)               ; (en_on)
        or a
        ret z
        push hl
        ld de,SL_X
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl                ; HL = its x
        ld de,(cam_x)
        or a
        sbc hl,de               ; its x - the camera (the view: 256-511; unsigned: left of the camera is big)
        ld de,256-16
        sbc hl,de
        pop de
        jr c,vev_out            ; x + 16 left of the view's first pixel
        ld bc,256+32
        sbc hl,bc
        ret c                   ; (x - 16 within the view)
vev_out:
        xor a
        ld (de),a               ; (en_on 0: gone, as obj_after's removal)
        ret
vev_z:
        xor a
        ret

vn_wheels:
        ld hl,vn_wt
        dec (hl)
        ret p
        ld (hl),2
        ld hl,vn_wh
        ld a,(hl)
        xor 3
        ld (hl),a
        ret
vn_smoke:                       ; its frames 1-4, one every 3 ticks
        ld hl,vn_smt
        dec (hl)
        ret p
        ld (hl),2
        ld hl,vn_sm
        ld a,(hl)
        inc a
        cp 5
        jr c,vsm1
        ld a,1
vsm1:
        ld (hl),a
        ret

vn_neg:                         ; HL = -HL
        xor a
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
        ret

vn_coin:                        ; Z: the coin's even side (the arcade's $FF8008 bit 0: its frame waits'
        ld hl,(VQ_RND)          ; idle turns; here a 16-bit LFSR, x^16 + x^14 + x^13 + x^11)
        ld a,h
        rrca
        rrca
        xor h
        rrca
        xor h
        rrca
        rrca
        xor h
        rrca
        and 1
        add hl,hl
        or l
        ld l,a
        ld (VQ_RND),hl
        and 1
        ret

; --- its hits (obj_step3-5; MAP2_TRUTH 7.4), alive only: his shots at the cab window (-52, -64, 4, 16),
; his punch there, its touch (0, -42, 80, 42); its flash, the ENEMY bar, 1,000 points at D
vn_hits:
        ld a,(vn_on)
        dec a
        ret nz
        ld a,(vn_d1)
        or a
        ret nz
        ld hl,-52
        ld de,-64
        ld bc,4*256+16
        call vn_box
        ld a,(cur_slot)         ; (weapon 2's once-through mark: the van's own bit 7, slot "7")
        push af
        ld a,7
        ld (cur_slot),a
        call shot_hit
        pop bc
        push af
        ld a,b
        ld (cur_slot),a
        pop af
        jr z,vh_punch
        cp 4
        jr z,vh_w2
        cp 12                   ; (F7e: weapon 3, a loss of 12, through it once: obj_step3's +$2A)
        jr z,vh_w2
        ld a,01Dh               ; (weapons 0 and 1: $1D, a loss of 1)
        call sfx
        ld a,1
vh_w2:
        call vn_damage
        ld a,(vn_hp)
        or a
        ret z
vh_punch:
        ld a,(r_f236)           ; his punch (obj_step4): $0B, a loss of 4, once a punch
        bit 1,a
        jr z,vhp_no
        ld a,(r_state)
        cp 2
        jr nc,vhp_no
        ld a,(r_aim)
        or a
        jr z,vhp_no
        call fist_box
        ld hl,-52
        ld de,-64
        ld bc,4*256+16
        call vn_box
        call box_hit
        jr z,vh_touch
        ld a,(VQ_PH)
        or a
        jr nz,vh_touch
        inc a
        ld (VQ_PH),a
        ld a,00Bh
        call sfx
        ld a,4
        call vn_damage
        ld a,(vn_hp)
        or a
        ret z
        jr vh_touch
vhp_no:
        xor a
        ld (VQ_PH),a
vh_touch:                       ; its touch: not in his gun's draw, his state 4 or 6; 24 ticks between
        ld a,(r_seq)            ; touches, counted out of his state 4 (obj_step5; ED-209's ed_touch)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        cp 6
        ret z
        ld a,(vn_cool)
        or a
        jr z,vht1
        dec a
        ld (vn_cool),a
        ret
vht1:
        call robo_body
        ld hl,0
        ld de,-42
        ld bc,80*256+42
        call vn_box
        call box_hit
        ret z
        ld a,24
        ld (vn_cool),a
        ld a,DAMAGE_X           ; (his loss 1)
        call robo_loss
        ld hl,(vn_x)
        ld (r_kfrom),hl
        ld a,48
        ld (r_knock),a
        ld a,1
vn_damage:                      ; A = the loss: its energy less it, its flash 2 ticks (the bar reads b_hp);
        ld c,a                  ; at 0: 1,000 points, D (no explosion, no sound)
        ld a,(vn_hp)
        or a
        ret z
        sub c
        jr nc,vdm1
        xor a
vdm1:
        ld (vn_hp),a
        ld (b_hp),a
        ld a,2
        ld (vn_fl),a
        ld a,(vn_hp)
        or a
        ret nz
        ld a,1
        ld (vn_d1),a
        ld de,01000h
        jp score_de

vn_box:                         ; HL = dx, DE = dy, B = half w, C = half h: bx_b at the van's x, y
        push bc
        ld bc,(vn_x)
        add hl,bc
        ld (bx_b),hl
        ld hl,VAN_Y
        add hl,de
        ld (bx_b+2),hl
        pop bc
        ld a,b
        ld (bx_b+4),a
        ld a,c
        ld (bx_b+5),a
        ret

; --- its picture: the one wanted now (x, wheels, gunman, his flash, the hit's flash, smoke, door) against
; the one drawn; a job when they differ and none runs
vn_want:
        if V9K                  ; (m2j) the V9990 edition: no V9938 picture job (msx/v9k draws the van); (m2j3) the
        jp vn_flist             ; picture's front blocks instead
        endif
        ld a,(ex_job)
        or a
        ret nz
        ld hl,vj_x
        ld de,(vn_x)
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld a,(vn_wh)
        ld (hl),a
        inc hl
        ld a,(vn_gd)
        ld c,a
        and 0Fh
        ld (hl),a
        inc hl
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        ld (hl),a
        inc hl
        ld a,(vn_fl)
        or a
        jr z,vwj1
        ld a,1
vwj1:
        ld (hl),a
        inc hl
        ld a,(vn_sm)
        ld (hl),a
        inc hl
        ld a,(vn_door)
        ld (hl),a
        ld ix,VR_BLK            ; (b6h) the riders' poses
        call vr_pose
        ld (vj_r),a
        ld ix,VR_BLK+SL_LEN
        call vr_pose
        ld (vj_r+1),a
        ld a,(d_page)           ; (b6v) against the picture the page shown has
        call vd_rec
        ld de,vj_x
        ld b,2+VD_N
vwj2:
        ld a,(de)
        cp (hl)
        jr nz,vwj_go
        inc hl
        inc de
        djnz vwj2
        ld a,(d_page)
        call vd_rr
        ld de,(vj_r)
        ld a,e
        cp (hl)
        jr nz,vwj_go
        inc hl
        ld a,d
        cp (hl)
        ret z
vwj_go:
        call vj_union           ; the union of its boxes on both pages and the new one, in the view
        ld a,(vj_uw)
        or a
        jr z,vwj_none
        call vj_list
        ld hl,vj_ux             ; (b6v) the rectangle the other objects' copies onto the hidden page keep out of
        ld de,vf_ux
        ld bc,4
        ldir
        ld a,1
        ld (vf_job),a
        ld (ex_job),a
        ret
vwj_none:                        ; (wholly out of view on both pages: nothing to draw)
        xor a
        call vwj_set
        ld a,1
vwj_set:                        ; A = a page: its picture the job's (b6h: its riders too)
        push af
        call vd_rec
        ex de,hl
        ld hl,vj_x
        ld bc,2+VD_N
        ldir
        pop af
        call vd_rr
        ld de,(vj_r)
        ld (hl),e
        inc hl
        ld (hl),d
        ret
vd_rec:                         ; (b6v) A = a page: HL -> its picture's record (vd_x page 0's, VD1 page 1's)
        ld hl,vd_x
        or a
        ret z
        ld hl,VD1
        ret
vd_rr:                          ; (b6h) A = a page: HL -> its riders' poses (vd_r page 0's, VD1R page 1's)
        ld hl,vd_r
        or a
        ret z
        ld hl,VD1R
        ret

vj_box:                         ; HL -> a picture's record (x, 0: none; its door last): B = its box's page x left,
        push hl                 ; C = past its right, clipped to the view (B = C: none). The box: x - 87 to
        ld de,2+VD_N-1          ; x + 81 (+ 97 with its door; b6v: each record's own door)
        add hl,de
        ld c,(hl)
        pop hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or h
        jr z,vjb_none
        ld de,-1280-87
        add hl,de               ; (the page x of x - 87; the camera at 1280: page x = world x - 1280)
        push hl
        ld de,81+87
        add hl,de
        ld a,c                  ; (the door: +16)
        or a
        jr z,vjb0
        ld de,16
        add hl,de
vjb0:
        ex de,hl                ; DE = the right
        pop hl
vjb1:
        ld a,h                  ; clip HL to [0, 256), DE to [0, 256]
        or a
        jr z,vjb2
        jp p,vjb_none
        ld hl,0
vjb2:
        ld a,d
        or a
        jr z,vjb3
        jp m,vjb_none
        ld de,256
vjb3:
        ld a,e
        sub l
        jr z,vjb_none
        ld b,l
        ld a,d
        or a
        ld c,e
        ret z
        ld c,0                  ; (C = 0: past 255)
        ret
vjb_none:
        ld bc,0
        ret

vj_union:                       ; vj_ux, vj_uw: [min left, max right) of the boxes drawn on pages 0 and 1 and the
        ld hl,vd_x              ; new one, even (b6v: the hidden page's box and the shown page's, which no other
        call vj_box             ; object keeps there, and the new one); vj_uy, vj_uh: the band's lines (from y - 98
        ld d,b                  ; with smoke in any of the three, else y - 82)
        ld e,c                  ; (D, E: the union so far; D = E: none)
        ld hl,VD1
        push de
        call vj_box
        pop de
        call vu_add
        ld hl,vj_x
        push de
        call vj_box
        pop de
        call vu_add
        ld a,d
        cp e
        jr nz,vu2a
        xor a                   ; (none in view)
        ld (vj_uw),a
        ret
vu2a:
        ld a,d
        and 0FEh
        ld (vj_ux),a
        ld l,a
        ld a,e                  ; (its right, 0: 256; the width even, to 256 at most)
        or a
        jr z,vu5
        inc a
        and 0FEh
vu5:
        sub l
        ld (vj_uw),a
        ld hl,(vd_r)            ; (b6h) a rider on either page or in the new picture: from the riders' first line
        ld a,h                  ; (the strip above the band, VS_Y0)
        or l
        ld hl,(VD1R)
        or h
        or l
        ld hl,(vj_r)
        or h
        or l
        ld a,VS_Y0
        ld c,VB_Y1-VS_Y0
        jr nz,vu6
        ld a,(vd_x+2+4)
        ld hl,VD1+2+4
        or (hl)
        ld hl,vj_x+2+4
        or (hl)
        ld a,VAN_PY-82
        ld c,88
        jr z,vu6
        ld a,VAN_PY-98
        ld c,104
vu6:
        ld (vj_uy),a
        ld a,c
        ld (vj_uh),a
        ret
vu_add:                         ; D, E := their union with B, C (D = E or B = C: none; C, E 0: 256)
        ld a,b
        cp c
        ret z
        ld a,d
        cp e
        jr nz,vua1
        ld d,b
        ld e,c
        ret
vua1:
        ld a,b
        cp d
        jr nc,vua2
        ld d,b
vua2:
        ld a,c                  ; (the last pixels compared: 0 - 1 = 255)
        dec a
        ld h,a
        ld a,e
        dec a
        cp h
        ret nc
        ld e,c
        ret

vj_list:                        ; the pieces of the job's picture, bottom to top: (row, dx, dy, op)
        ld ix,vj_l
        ld b,0
        ld a,(vj_x+2+5)         ; the door (list 1, under the body; b6v: each frame's pieces, VN_DOOR1 and
        or a                    ; VN_DOOR2 of them, tools/msxvan.py)
        jr z,vl1
        ld c,VP_DOOR1
        ld e,VN_DOOR1
        dec a
        jr z,vl0
        ld c,VP_DOOR2
        ld e,VN_DOOR2
vl0:
        call vl_rows
vl1:
        ld c,VP_BODY1           ; the body's pieces (VN_BODY1)
        ld e,VN_BODY1
        call vl_rows
        ld a,(vj_wh)            ; the wheels (each wheel's own piece)
        dec a
        add a,a
        add a,VP_WHEELL
        ld c,a
        call vl_put0
        inc c
        call vl_put0
        ld a,(vj_x+2+4)         ; the smoke: its cloud three times
        or a
        jr z,vl2
        add a,VP_SMOKE-1
        ld c,a
        ld de,0
        call vl_put
        ld de,52*256+20
        call vl_put
        ld de,68*256+(-36&255)
        call vl_put
vl2:
        ld a,(vj_x+2+1)         ; the gunman and his flash
        or a
        jr z,vl3
        add a,VP_GUNMAN-1
        ld c,a
        call vl_put0
vl3:
        ld a,(vj_x+2+2)
        or a
        jr z,vl4
        ld c,VP_FLASH
        call vl_put0
vl4:
        ld a,(vj_r)             ; (b6h) the riders over its parts (their boots over the roof's edge), never flashing
        ld de,(-40&255)*256+(RIDER_DY&255)
        ld c,VP_RG
        call vl_rider
        ld a,(vj_r+1)
        ld de,(-16&255)*256+(RIDER_DY&255)
        ld c,VP_RG+6
        call vl_rider
        ld a,b
        ld (vj_n),a
        xor a
        ld (vj_k),a
        ret
vl_rider:                       ; (b6h) A = a rider's pose (0: none), D, E = its place from the van's, C = its gun's
        or a                    ; row for pose 1: its body's three slices, then its gun over them (TIMP)
        ret z
        push af
        dec a
        ld l,a
        add a,a
        add a,l
        add a,VP_RB
        call vlr_put
        inc a
        call vlr_put
        inc a
        call vlr_put
        pop af
        dec a
        add a,c
vlr_put:                        ; A = a row: its entry (A kept)
        ld (ix+0),a
        ld (ix+1),d
        ld (ix+2),e
        ld (ix+3),098h
        inc ix
        inc ix
        inc ix
        inc ix
        inc b
        ret
vl_rows:                        ; (b6v) C = a frame's first row, E = its pieces: each one entry (C kept on)
        push de
        call vl_put0
        pop de
        inc c
        dec e
        jr nz,vl_rows
        ret
vl_put0:
        ld de,0
vl_put:                         ; C = a row, D = dx, E = dy: one entry (TIMP), or two (TNOT, TOR) while it
        ld a,(vj_x+2+3)         ; flashes
        or a
        ld a,098h
        jr z,vp1
        ld (ix+0),c
        ld (ix+1),d
        ld (ix+2),e
        ld (ix+3),09Ch
        inc ix
        inc ix
        inc ix
        inc ix
        inc b
        ld a,09Ah
vp1:
        ld (ix+0),c
        ld (ix+1),d
        ld (ix+2),e
        ld (ix+3),a
        inc ix
        inc ix
        inc ix
        inc ix
        inc b
        ret

; --- its job's steps (bb_call from msx/ed209.asm x_ed_feed, A = ex_job; the VDP idle): 1 the union's
; background from FP into the scratch; 2 the pieces, one a call; 3 the scratch onto the shown page; 4 its
; end. 20 on: the set-up's background, a tile a call.
; (b6d) The pump's rule (msx/isr.asm pump): a step issues VDP commands only and keeps IX. Its callers hold IX
; across it (robo_rows his record's entries, eb_update the bullet) and may be writing a VRAM stream (ru_pat his
; patterns, enu2 an enemy's, the HUD's cells). b6's steps broke both: vf2 left IX on vj_l (his rows read from
; the van's list: RoboCop vanished into garbage while the van drove), and the set-up's tile step can load a
; tile by the CPU (tc_get), moving the VRAM address of the stream under way (his patterns or an enemy's
; written into the tile cache). So IX is kept, and the set-up's steps run from feed_step only.
x_vb_feed:
        cp 3
        jr c,xvf1
        ld hl,2                 ; (bb_call's caller's return on the stack: the pump's, pmp_fed, or feed_step's)
        add hl,sp               ; (b6v: step 3 and the set-up's steps from feed_step only: their commands one
        ld e,(hl)               ; after another, the field objects' jobs done)
        inc hl
        ld d,(hl)
        ld hl,pmp_fed
        or a
        sbc hl,de
        ret z                   ; (from the pump: not now)
xvf1:
        push ix
        call xvf0
        pop ix
        ret
xvf0:
        cp 20
        jp nc,vq_job
        dec a
        jr z,vf1
        dec a
        jp z,vf2
        jp vf3
vf1:                            ; HMMM the band's background (page 2) -> the hidden page (ux, uy), once the last
        ld a,(vf_win)           ; flip is shown (that page off the screen); (b6h) with a rider, the union starts
        or a                    ; above the band (VS_Y0): the band's part, then the strip's from its two homes
        ret nz                  ; (vj_s 1, 2), each a call
        ld a,(vj_s)
        or a
        jr nz,vf1_s
        ld a,2
        ld (ex_job),a
        ld a,(vj_ux)
        ld (cmd_p+4),a
        sub VB_X0-VB_HX
        ld (cmd_p),a
        ld a,(vj_uy)
        ld c,a                  ; (C = the union's first line)
        cp VB_Y0
        jr nc,vf1b
        ld a,1                  ; (the strip's next)
        ld (vj_s),a
        ld (ex_job),a
        ld a,VB_Y0
vf1b:
        ld (cmd_p+6),a
        sub VB_Y0-(VB_HY-512)
        ld (cmd_p+2),a
        ld a,2
        ld (cmd_p+3),a
        call vf_hp
        ld (cmd_p+7),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld a,(cmd_p+6)          ; (its lines: the union's from the band's first)
        sub c
        ld c,a
        ld a,(vj_uh)
        sub c
        jp vn_hmmn
vf1_s:                          ; (b6h) A = vj_s 1-3: the strip's piece A (tools/msxvan.py VS_HOMES: lines from VS_Y0, VS_N1,
        ld hl,VS_H1Y            ; VS_N2, then the rest to VB_Y0 - 1, each at x 0 of its home), the union's columns from
        ld de,VS_Y0*256+VS_N1   ; VS_X0 (b6i: the band's first x, the union's least); after the third the pieces
        ld b,2
        dec a
        jr z,vf1s1
        ld hl,VS_H2Y
        ld de,(VS_Y0+VS_N1)*256+VS_N2
        ld b,3
        dec a
        jr z,vf1s1
        ld hl,VS_H3Y
        ld de,(VS_Y0+VS_N1+VS_N2)*256+VB_Y0-VS_Y0-VS_N1-VS_N2
        ld a,2
        ld (ex_job),a
        ld b,0
vf1s1:
        ld a,b
        ld (vj_s),a
        ld (cmd_p+2),hl         ; SY: its home's line
        ld a,(vj_ux)            ; DX = max(ux, VS_X0), SX = DX - VS_X0, NX = uw - (DX - ux)
        ld c,a
        cp VS_X0
        jr nc,vf1s2
        ld a,VS_X0
vf1s2:
        ld (cmd_p+4),a
        sub c
        ld c,a
        ld a,(vj_uw)
        sub c
        ld (cmd_p+8),a
        ld a,(cmd_p+4)
        sub VS_X0
        ld (cmd_p),a
        ld a,d
        ld (cmd_p+6),a
        call vf_hp
        ld (cmd_p+7),a
        ld a,e
vs_hmm:                         ; (A = NY; cmd_p's SX, SY, DX, DY, NX's low byte set) HMMM
        ld (cmd_p+10),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld a,0D0h
        ld (cmd_p+14),a
        jp vn_go
vf2:                            ; a piece: LMMM from its place onto the hidden page, clipped to the union
        ld a,(vj_k)
        ld hl,vj_n
        cp (hl)
        jr nz,vf2a
        ld a,3                  ; (none left: the last step next, from feed_step)
        ld (ex_job),a
        ret
vf2a:
        inc a
        ld (vj_k),a
        dec a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld ix,vj_l
        add ix,de
        ld a,(ix+0)             ; van_tab's row: 9 bytes (ofs, x, line, w, h, dx, dy)
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ld de,van_tab+2
        add hl,de
        ld a,(hl)               ; SX
        ld (cmd_p),a
        xor a
        ld (cmd_p+1),a
        inc hl
        ld e,(hl)               ; SY (page 2)
        inc hl
        ld d,(hl)
        inc hl
        ld (cmd_p+2),de
        ld a,(hl)               ; NX
        ld (cmd_p+8),a
        inc hl
        ld a,(hl)               ; NY
        ld (cmd_p+10),a
        inc hl
        ld a,(hl)               ; its page x: the job's x - 1280 + dx (+ the entry's dx)
        add a,(ix+1)
        ld e,a
        rla
        sbc a,a
        ld d,a
        inc hl
        ld a,(hl)               ; its page line: VAN_PY + dy (+ the entry's dy)
        add a,(ix+2)
        add a,VAN_PY
        ld (cmd_p+6),a          ; DY
        ld hl,(vj_x)
        add hl,de
        ld de,-1280
        add hl,de               ; HL = its page x
        ld a,(vj_ux)
        ld e,a
        ld d,0
        or a
        sbc hl,de               ; HL = its x in the union (>= 0: the union holds the box)
        jp m,vf2_cutl
vf2c:
        ld a,h                  ; (wholly past the union's right: none)
        or a
        jr nz,vf2_none
        ld a,(vj_uw)
        ld b,a
        ld a,l
        cp b
        jr nc,vf2_none
        ld a,(vj_ux)            ; DX: the union's x + its x in it
        add a,l
        ld (cmd_p+4),a
        ld a,(cmd_p+8)          ; past the union's right: cut
        add a,l
        jr c,vf2d
        cp b
        jr c,vf2e
        jr z,vf2e
vf2d:
        ld a,b
        sub l
        ld (cmd_p+8),a
vf2e:
        xor a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        call vf_hp
        ld (cmd_p+7),a
        ld a,(ix+3)
        ld (cmd_p+14),a
        jp vn_go
vf2_cutl:                       ; (left of the union: never, its box within it)
vf2_none:
        jp vf2

; (b6v) step 3, from feed_step (a repair of item D's and the field objects' jobs done first): the rectangles left
; out of the hidden page copied from the page shown, outside the job's; the grenades over it there (both caches
; taken from it first: each holds its box's clean background), then item D's projectiles (msx/pvdp.asm x_pv_fix
; for the rectangle as written, page to itself: each box's part into its cache, its picture over it); then the
; flip: the page's picture is the job's, d_page and the shown page's register (R#2 on the V9938, R#26 on the
; V9958: bit 5 the page) set for the next VBL. One call: no other object's job runs between them, so the
; caches and the page shown agree from that VBL on.
vf3:
        ld a,(pv_due)
        and 010h
        ret nz
        ld a,(fo_busy)
        or a
        ret nz
        push iy
        ld a,1
        ld (vf_own),a
        call vf_sync
        call vf_gren
        xor a
        ld (vf_own),a
        call vdp_wait
        ld a,(vj_ux)            ; last_cmd: HMMM the rectangle of the hidden page onto itself (never issued)
        ld (last_cmd),a
        ld (last_cmd+4),a
        ld a,(vj_uy)
        ld (last_cmd+2),a
        ld (last_cmd+6),a
        call vf_hp
        ld (last_cmd+3),a
        ld (last_cmd+7),a
        ld a,(vj_uw)
        ld (last_cmd+8),a
        ld a,(vj_uh)
        ld (last_cmd+10),a
        xor a
        ld (last_cmd+1),a
        ld (last_cmd+5),a
        ld (last_cmd+9),a
        ld (last_cmd+11),a
        ld (last_cmd+12),a
        ld (last_cmd+13),a
        ld a,0D0h
        ld (last_cmd+14),a
        ld hl,(last_cmd+6)
        ld (pv_dy0),hl
        ld a,(pv_due)           ; (D on in this map: its boxes repaired there)
        rla
        jr nc,vf3a
        ld hl,pv_due
        set 5,(hl)
        ld a,(sh_8)
        push af
        ld hl,pv_fix4
        call f4_keep
        pop af
        call map8
        ld hl,pv_due
        res 5,(hl)
        call vdp_wait
vf3a:
        pop iy
        call vf_hp              ; the flip: the hidden page's picture is the job's
        push af
        call vwj_set
        pop af
        ld b,a
        rrca
        rrca
        rrca
        ld c,a                  ; C = the page as bit 5
        di
        ld a,(cur_a)
        and 0DFh
        or c
        ld (cur_a),a
        ld a,(nx_a)
        and 0DFh
        or c
        ld (nx_a),a
        ld a,b
        ld (d_page),a
        ld a,1                  ; (the window to the VBL: the page that was shown keeps the job's rectangle
        ld (vf_win),a           ; out, vf_job kept, till the next job's own)
        ei
        xor a
        ld (vf_dn),a
        ld (ex_job),a
        jp vn_want              ; (the next picture at once when the van has moved since: no wait for its tick)

vf_sync:                        ; each rectangle of VF_DL, less the job's: HMMM the page shown -> the hidden page
        ld a,(vf_dn)
        or a
        ret z
        cp VF_DN+1
        jr c,vs0
        ld a,VF_DN
vs0:
        ld b,a
        ld hl,VF_DL
vs1:
        push bc
        ld b,(hl)               ; B, C = x0, x1; D, E = y0, y1 (inclusive)
        inc hl
        ld c,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld e,(hl)
        inc hl
        push hl
        call vs_rect
        pop hl
        pop bc
        djnz vs1
        ret
vs_rect:                        ; B, C, D, E: a rectangle less the job's: its parts above, below, left and right
        ld a,(vj_uy)
        ld h,a                  ; H = uy
        ld a,d                  ; above: y0 .. min(y1, uy - 1)
        cp h
        jr nc,vsr1
        push de
        ld a,h
        dec a
        cp e
        jr nc,vsr0
        ld e,a
vsr0:
        call vs_part
        pop de
vsr1:
        ld a,(vj_uh)            ; below: max(y0, uy + uh) .. y1
        add a,h
        ld l,a                  ; L = uy + uh
        ld a,e
        cp l
        jr c,vsr2
        push de
        ld a,d
        cp l
        jr nc,vsr1a
        ld d,l
vsr1a:
        call vs_part
        pop de
vsr2:                           ; within the job's lines: max(y0, uy) .. min(y1, uy + uh - 1)
        ld a,d
        cp h
        jr nc,vsr3
        ld d,h
vsr3:
        ld a,l
        dec a
        cp e
        jr nc,vsr4
        ld e,a
vsr4:
        ld a,e
        cp d
        ret c
        ld a,(vj_ux)            ; left: x0 .. min(x1, ux - 1)
        ld h,a
        ld a,b
        cp h
        jr nc,vsr5
        push bc
        ld a,h
        dec a
        cp c
        jr nc,vsr4a
        ld c,a
vsr4a:
        call vs_part
        pop bc
vsr5:
        ld a,(vj_uw)            ; right: max(x0, ux + uw) .. x1 (none when the job's reaches the page's end)
        add a,h
        ret c
        ld h,a
        ld a,c
        cp h
        ret c
        ld a,b
        cp h
        jr nc,vs_part
        ld b,h
vs_part:                        ; B, C, D, E: HMMM the page shown (x B, line D) -> the hidden page, C - B + 1 x
        ld a,c                  ; E - D + 1 (none when empty); BC, DE, HL kept
        cp b
        ret c
        ld a,e
        cp d
        ret c
        push bc                 ; (b6w: no vdp_wait here, vg_go waits once cmd_p is written: vdp_wait loses B,
        push de                 ; and B was this part's x: the copy went out as x 0 and 256 wide, the page
        push hl                 ; shown's whole lines over the van's rectangle, D's shots there into its caches)
        ld a,b
        ld (cmd_p),a
        ld (cmd_p+4),a
        ld a,d
        ld (cmd_p+2),a
        ld (cmd_p+6),a
        ld a,(d_page)
        ld (cmd_p+3),a
        xor 1
        ld (cmd_p+7),a
        ld a,c
        sub b
        inc a
        ld (cmd_p+8),a
        ld a,e
        sub d
        inc a
        ld (cmd_p+10),a
        ld a,0D0h
        call vg_go
        pop hl
        pop de
        pop bc
        ret

vf_gren:                        ; the grenades over the job's rectangle of the hidden page: both caches' parts first
        xor a                   ; (what is under them now: the van's picture), then slot 0's picture, slot 1's
        call vg_rect            ; over it (as tools/checkframe.py pastes them)
        ld a,1
        call vg_rect
        xor a
        call vg_cache
        ld a,1
        call vg_cache
        xor a
        call vg_pics
        ld a,1
vg_pics:                        ; A = a slot: its mask (LMMM AND), then its colours (TIMP) over its part
        push af
        ld bc,00091h
        call vg_pic
        pop af
        ld bc,01098h
        jp vg_pic
vg_six:                         ; A = a slot: IY -> its gn_s record, IX -> its VG
        ld iy,gn_s
        ld ix,VG
        or a
        ret z
        ld iy,gn_s+GS_LEN
        ld ix,VG+VG_LEN
        ret
vg_rect:                        ; A = a slot: VG its drawn box's part of the job's rectangle (+0 0: none). A box
        call vg_six             ; drawn lies wholly on the page (msx/gren.asm gn_inview)
        ld (ix+0),0
        ld a,(iy+2)
        and (iy+1)
        inc a
        ret z                   ; (none drawn)
        ld l,(iy+1)
        ld h,(iy+2)
        ld de,(d_base)
        or a
        sbc hl,de
        ld a,h
        or a
        ret nz
        ld b,l                  ; B = its box's page x
        ld a,(vj_ux)
        ld c,a                  ; x0 = max(box, ux)
        ld a,b
        cp c
        jr nc,vgr1
        ld a,c
vgr1:
        ld d,a
        ld a,(vj_uw)            ; its last column: min(box + 17, ux + uw - 1)
        add a,c
        dec a
        ld e,a
        ld a,b
        add a,GN_BW-1
        cp e
        jr c,vgr2
        ld a,e
vgr2:
        sub d
        ret c
        inc a
        ld (ix+4),a             ; the width
        ld a,d
        ld (ix+1),a             ; its page x
        sub b
        ld (ix+3),a             ; dx
        ld b,(iy+3)             ; its lines likewise: y0 = max(box, uy), the last min(box + 15, uy + uh - 1)
        ld a,(vj_uy)
        ld c,a
        ld a,b
        cp c
        jr nc,vgr3
        ld a,c
vgr3:
        ld d,a
        ld a,(vj_uh)
        add a,c
        dec a
        ld e,a
        ld a,b
        add a,GN_BH-1
        cp e
        jr c,vgr4
        ld a,e
vgr4:
        sub d
        ret c
        inc a
        ld (ix+6),a             ; the lines
        ld a,d
        ld (ix+2),a             ; its page line
        sub b
        ld (ix+5),a             ; dy
        ld (ix+0),1
        ret
vg_cache:                       ; A = a slot: its part of the hidden page into its cache's part (x GN_CX or
        call vg_six             ; GN_CX + GN_BW by slot, + dx; line GN_Y + dy)
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+1)
        ld (cmd_p),a
        ld a,(ix+2)
        ld (cmd_p+2),a
        call vf_hp
        ld (cmd_p+3),a
        push iy
        pop hl
        ld de,gn_s
        or a
        sbc hl,de
        ld a,GN_CX
        jr z,vgc1
        ld a,GN_CX+GN_BW
vgc1:
        add a,(ix+3)
        ld (cmd_p+4),a
        ld e,(ix+5)
        ld d,0
        ld hl,GN_Y
        add hl,de
        ld (cmd_p+6),hl
        ld a,(ix+4)
        ld (cmd_p+8),a
        ld a,(ix+6)
        ld (cmd_p+10),a
        ld a,0D0h
vg_go:                          ; A = the command, cmd_p's SX, SY, DX, DY (words) and NX, NY's low bytes set: the
        ld (cmd_p+14),a         ; rest 0, issued once the VDP is idle
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        call vdp_wait
        ld hl,cmd_p
        jp vdp_cmd_go
vg_pic:                         ; A = a slot, B = 0 (its mask) or 16 (its colours), C = the command: the picture's
        push bc                 ; part within its part [dx, dx + w): its columns [go, go + 16) of the box
        call vg_six
        pop bc
        ld a,(ix+0)
        or a
        ret z
        ld a,(iy+5)             ; go
        ld e,a
        ld a,(ix+3)
        sub e                   ; dx - go
        ld d,0                  ; D = the part's columns before the picture's first
        jr nc,vgp1
        neg
        ld d,a
        xor a
vgp1:
        ld l,a                  ; L = the picture's column at the part's left
        ld a,(ix+4)
        sub d
        ret z
        ret c
        ld h,a
        ld a,16
        sub l
        ret z
        ret c
        cp h
        jr c,vgp2
        ld a,h
vgp2:
        ld (cmd_p+8),a          ; NX
        ld a,(iy+4)             ; SX = 32 x its picture + B + L, SY = GN_Y + dy
        and 3
        rrca
        rrca
        rrca
        add a,b
        add a,l
        ld (cmd_p),a
        ld a,(ix+1)             ; DX = its page x + D, DY its page line on the hidden page
        add a,d
        ld (cmd_p+4),a
        ld a,(ix+2)
        ld (cmd_p+6),a
        call vf_hp
        ld (cmd_p+7),a
        ld e,(ix+5)
        ld d,0
        ld hl,GN_Y
        add hl,de
        ld (cmd_p+2),hl
        ld a,(ix+6)
        ld (cmd_p+10),a
        ld a,c
        jp vg_go

vn_hmmm:                        ; (cmd_p's SX, SY, DX, DY set) HMMM the union's width and lines
        ld a,(vj_uh)
vn_hmmn:                        ; (b6h) A lines
        ld (cmd_p+10),a
        ld a,(vj_uw)
        ld (cmd_p+8),a
        xor a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld a,0D0h
        ld (cmd_p+14),a
vn_go:                          ; (b6v) cmd_p issued as the van's own (msx/vdp.asm pv_chk records none)
        ld a,1
        ld (vf_own),a
        ld hl,cmd_p
        call vdp_cmd_go
        xor a
        ld (vf_own),a
        ret

vn_fp:                          ; A = the set-up's free page (its lines' high byte) before the two pages: the
        ld a,(is9958)           ; V9958's 1 (the ring's half not shown), the V9938's not shown
        or a
        ld a,1
        ret nz
vf_hp:                          ; (b6v) A = the hidden page (on either VDP once vf_on)
        ld a,(d_page)
        xor 1
        ret

; (b6p) vq_mover, at step 21's start: carry while the street slot holds an object of a mover's type (msx/bike_ram.inc
; VM_TY0, VM_TY1: msx/bikevdp.asm vm_ctab's; it takes its home in the tick it comes: bk_res); else the movers' records
; still waiting in the street's queue are dropped from it, the others kept in their order. From step 21 page 2's street
; actor's home holds the van's background and pieces, and the tile cache's RAM its state (VN): vn_init's crew rule (no
; mover starts: its home's hold writes them) holds from here, for the movers. In the user's session of test109
; (2026-11-18) the last motorcycle (record 67), queued behind a thug at T, came 0.2 s after step 21's copy and took
; that home back (bk_hold): every later picture of the van restored its box from the motorcycle's sets, scratch and
; cache. The queue's last records are in at T (the map's list ends before the boss point; the van's own children,
; no movers, come after vn_init); a mover that waits now would only come if the slot freed before T + 63.
vq_mover:
        ld a,(sl_blk)           ; (its en_on)
        or a
        jr z,vqm0
        ld a,(sl_blk+SL_TYPE)
        call vq_mtype
        ret c
vqm0:
        ld a,(sh_8)             ; (sp_rec maps the map's list at 8000h: put back after)
        push af
        push ix
        ld a,(sp_q+1)
        ld c,a                  ; C = the entry read (from the head)
        ld e,a                  ; E = the entry written
        ld a,(sp_q)
        ld b,a                  ; B = the records
        inc b
        jr vqm4
vqm1:
        push bc
        push de
        ld a,c
        and SP_WAIT-1
        ld e,a
        ld d,0
        ld hl,sp_q+2
        add hl,de
        ld a,(hl)               ; a record (bit 7: a gunman's replacement, never a mover)
        or a
        jp m,vqm2
        call sp_rec
        ld a,(ix+0)             ; its type
        call vq_mtype
vqm2:
        pop de
        pop bc
        jr c,vqm3               ; (a mover's: dropped)
        push bc
        push de
        ld a,c                  ; kept: its record and camera word into the entry written
        and SP_WAIT-1
        ld l,a
        ld a,e
        and SP_WAIT-1
        ld e,a
        ld d,0
        ld h,d
        push hl
        ld bc,sp_q+2
        add hl,bc
        ld a,(hl)
        ld hl,sp_q+2
        add hl,de
        ld (hl),a
        pop hl
        add hl,hl
        ld bc,sp_qc
        add hl,bc
        ex de,hl
        add hl,hl
        add hl,bc
        ex de,hl
        ldi
        ldi
        pop de
        pop bc
        inc e
vqm3:
        inc c
vqm4:
        djnz vqm1
        ld a,(sp_q+1)           ; the records kept
        ld b,a
        ld a,e
        sub b
        ld (sp_q),a
        pop ix
        pop af
        or a                    ; (NC: step 21 starts)
        jp map8
vq_mtype:                       ; A = a type: carry when a mover's
        cp VM_TY0
        jr z,vqy1
        cp VM_TY1
        jr z,vqy1
        or a
        ret
vqy1:
        scf
        ret

; --- the set-up: the background (vq_tile, a job step a call: each map cell of rows VB_R0-VB_R1, columns
; VB_C0-79, its part inside FP's band copied from the tile cache), started when the play field's work is
; over; (b6v) then, once no street actor holds its home (b6p: nor is in the street slot; the movers waiting for
; it dropped, vq_mover), the band copied into page 2 (vq_home); the pieces'
; lines (vq_load, VB_LINES a tick) into page 2; then the page shown copied onto the other one and the two
; pages on (vq_pages)
vq_load:
        ld a,(VQ_SET)
        or a
        jr z,vq_bg
        cp 2
        jr z,vq_lines
        ld a,(ex_job)           ; (1, 3: the job's step, once the last is done)
        or a
        ret nz
        ld a,(VQ_SET)
        cp 3
        ld a,22
        jr z,vql1
        ld a,(BKR)              ; (1: the street actor's home free, msx/bike_ram.inc bk_res, and no drum in flight)
        ld hl,DF_ANY
        or (hl)
        jr z,vqew1
        ld a,(DF_ANY)           ; (F7f2) a street actor out of the view gives up its home: the arcade's boss comes
        or a                    ; whatever lives (a hostage taker past the view's edge held it for good: a softlock).
        ret nz                  ; Its slot emptied as an enemy leaving the camera's range (msx/enemies.asm em_gone);
        ld a,(sl_blk)           ; the mover frees its home at its next tick (msx/bikevdp.asm bkt_free)
        or a
        ret z
        ld hl,(sl_blk+2)        ; (its x; the view's world x: cam_x + 256 to cam_x + 511)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,256
        sbc hl,de
        jr c,vqeev
        ld a,h
        or a
        ret z
vqeev:
        xor a
        ld (sl_blk),a
        ret
vqew1:
        call vq_mover           ; (b6p) nor a mover in the street slot; the movers waiting for it dropped
        ret c
        ld a,21
        jr vql1
vq_bg:
        ld a,(ex_job)           ; (the background: its job started once no column, row or page job runs)
        or a
        ret nz
        ld a,(cj_row)
        cp CJ_END
        ret c
        ld a,(rj_on)
        or a
        ret nz
        ld a,(cr_jk)
        or a
        ret nz
        ld a,(cam_rem)
        or a
        ret nz
        ld a,(is9958)
        or a
        jr nz,vql0
        ld a,(b_state)
        dec a
        cp 2
        ret c
vql0:
        ld a,20
vql1:
        ld (ex_job),a
        ret
vq_lines:
        ld b,VB_LINES
vq_ln:
        push bc
        call vq_line
        pop bc
        ret c                   ; (all loaded)
        djnz vq_ln
        ret

vq_line:                        ; the next piece's next line, its bytes (w / 2) taken from HL's budget by
        ld a,(VQ_PC)            ; the caller (8 a call, about); C: none left
        cp VAN_N
        jr c,vqn1
        ld a,3
        ld (VQ_SET),a
        scf
        ret
vqn1:
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ld de,van_tab
        add hl,de
        push hl
        pop ix                  ; IX -> its row
        ld a,(VQ_PL)
        ld c,a                  ; C = the line
        ld l,(ix+0)             ; its blob offset + line x w / 2
        ld h,(ix+1)
        ld a,(ix+5)
        srl a
        ld b,a                  ; B = its bytes a line
        ld e,a
        ld d,0
        ld a,c
        or a
        jr z,vqn3
vqn2:
        add hl,de
        dec a
        jr nz,vqn2
vqn3:
        if V9K == 0             ; (m2a: the V9990 edition draws the van from its own bank; VAN27 a stub there, the
        push hl                 ; line still counted) the bank: VAN27_BANK + HL / 8192
        ld a,h
        rlca
        rlca
        rlca
        and 7
        add a,VAN27_BANK
        call map8
        pop hl
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        push hl
        push bc
        ld e,(ix+3)             ; the VRAM line: its line + C (page 2's)
        ld d,(ix+4)
        ld l,c
        ld h,0
        add hl,de               ; HL = the VRAM line
        ld a,l                  ; A16-A14 = line / 128; A13-A0 = (line mod 128) x 128 + x / 2
        rla
        ld a,h
        rla
        ld b,a
        ld a,l
        and 127
        srl a
        ld h,a
        ld a,0
        rra
        ld l,a
        ld a,(ix+2)
        srl a
        or l
        ld l,a
        ld a,b
        call vram_ati
        pop bc
        pop hl
        ld c,VDP_DATA
        call outi_b
        endif
        ld hl,VQ_PL
        inc (hl)
        ld a,(ix+6)
        cp (hl)
        jr nz,vqn5
        ld (hl),0
        ld hl,VQ_PC
        inc (hl)
vqn5:
        or a
        ret

vn_vinit:                       ; (the set-up done) the van's state cleared: none yet
        ld hl,VN
        ld b,49
vvi1:
        ld (hl),0
        inc hl
        djnz vvi1
        ret

vq_job:                         ; (b6v) A = ex_job, 20 on: the set-up's steps
        cp 21
        jp c,vq_tile
        jp z,vq_home
        cp 23
        jp nc,vq_strip
vq_pages:                       ; (22) the page shown onto the other one (the play field's lines), then the two
        ld a,(is9958)           ; pages on: the V9958's page 0 shown (R#26 0) at d_base the camera's x; the
        or a                    ; V9938's build none (the camera never moves again)
        jr z,vqp1
        xor a
        ld (d_page),a
        ld hl,(cam_x)
        ld (d_base),hl
vqp1:
        xor a
        ld (b_state),a
        ld (cmd_p),a
        ld (cmd_p+1),a
        ld (cmd_p+4),a
        ld (cmd_p+5),a
        ld (cmd_p+8),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        inc a
        ld (cmd_p+9),a          ; (NX 256)
        ld a,VIEW_Y
        ld (cmd_p+2),a
        ld (cmd_p+6),a
        ld a,PLAY_H
        ld (cmd_p+10),a
        ld a,(d_page)
        ld (cmd_p+3),a
        xor 1
        ld (cmd_p+7),a
        ld a,0D0h
        ld (cmd_p+14),a
        ld hl,vd_x              ; (no picture on either page)
        ld b,2+VD_N
vqp2:
        ld (hl),0
        inc hl
        djnz vqp2
        ld hl,VD1
        ld b,2+VD_N
vqp3:
        ld (hl),0
        inc hl
        djnz vqp3
        ld h,b                  ; (b6h) nor riders
        ld l,b
        ld (vd_r),hl
        ld (VD1R),hl
        ld a,b
        ld (vj_s),a
        xor a
        ld (vf_job),a
        ld (vf_dn),a
        ld (ex_job),a
        inc a
        ld (vf_on),a            ; (from this command on, every copy onto both pages)
        ld a,4
        ld (VQ_SET),a
        jp vn_go
vq_home:                        ; (21) HMMM FP's band -> page 2's (VB_HX, VB_HY): the pieces' lines next
        call vn_fp
        ld (cmd_p+3),a
        ld a,VB_X0
        ld (cmd_p),a
        ld a,VB_Y0
        ld (cmd_p+2),a
        ld a,VB_HX
        ld (cmd_p+4),a
        ld hl,VB_HY
        ld (cmd_p+6),hl
        ld a,256-VB_X0
        ld (cmd_p+8),a
        ld a,VB_Y1-VB_Y0
        ld (cmd_p+10),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld a,0D0h
        ld (cmd_p+14),a
        ld a,23                 ; (b6h: the strip next)
        ld (ex_job),a
        jp vn_go
vq_strip:                       ; (b6h, 23-25) HMMM FP's strip above the band (the riders' heads: lines VS_Y0 to
        ld hl,VS_H1Y            ; VB_Y0 - 1, x VS_X0-255) into its three homes (x 0), a piece a step; then the pieces'
        ld de,VS_Y0*256+VS_N1   ; lines (VQ_SET 2)
        ld b,24
        cp 23
        jr z,vqs1
        ld hl,VS_H2Y
        ld de,(VS_Y0+VS_N1)*256+VS_N2
        ld b,25
        cp 24
        jr z,vqs1
        ld hl,VS_H3Y
        ld de,(VS_Y0+VS_N1+VS_N2)*256+VB_Y0-VS_Y0-VS_N1-VS_N2
        xor a
        ld (VQ_PC),a
        ld (VQ_PL),a
        ld b,a
        ld a,2
        ld (VQ_SET),a
vqs1:
        ld a,b
        ld (ex_job),a
        ld (cmd_p+6),hl         ; DY: its home's line, DX 0
        xor a
        ld (cmd_p+4),a
        ld a,VS_X0
        ld (cmd_p),a
        ld a,d
        ld (cmd_p+2),a          ; SY: FP's line
        call vn_fp
        ld (cmd_p+3),a
        ld a,256-VS_X0
        ld (cmd_p+8),a
        ld a,e
        jp vs_hmm

vq_tile:                        ; (ex_job 20) the background's next cell: its part in FP's band from the tile
        ld a,(VQ_R)             ; cache (tc_get loads it when no slot holds it: the VDP is idle here)
        cp VB_R1+1
        jr c,vqt1
        xor a                   ; (all copied: the pieces' lines next, the tile cache's RAM the van's)
        ld (ex_job),a
        ld (VQ_PC),a
        ld (VQ_PL),a
        inc a
        ld (VQ_SET),a
        jp vn_vinit
vqt1:
        ld c,a
        ld a,(VQ_C)
        add a,a
        ld e,a
        ld d,0
        push bc
        ld b,d
        ld c,e
        ld a,(VQ_R)
        call map_word           ; DE = its cell's word
        pop bc
        ld a,d
        and 1
        ld d,a
        call tc_get             ; A = its slot
        ld e,a
        and 15
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p),a            ; SX = 16 (slot mod 16)
        ld a,e
        and 0F0h
        ld (cmd_p+2),a          ; SY = 512 + 16 (slot / 16)
        ld a,2
        ld (cmd_p+3),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld a,(VQ_C)             ; DX = its page x (16 c - 1024), the first column's left 8 px left out
        sub VB_C0
        rlca
        rlca
        rlca
        rlca
        add a,VB_C0*16-1024     ; (page x = 16 (c - VB_C0) + 64)
        ld b,16
        cp VB_X0
        jr nc,vqt2
        ld a,8
        ld b,a
        ld hl,cmd_p
        add a,(hl)
        ld (hl),a
        ld a,VB_X0
vqt2:
        ld (cmd_p+4),a
        ld a,b
        ld (cmd_p+8),a          ; NX
        ld a,(VQ_R)             ; DY = (16 r) & 255, the band's lines only
        rlca
        rlca
        rlca
        rlca
        and 0F0h
        ld c,a                  ; C = its first line
        ld b,16
        cp VS_Y0
        jr nc,vqt3
        ld a,VS_Y0              ; (the top row: from VS_Y0, b6h)
        sub c
        ld e,a
        ld a,(cmd_p+2)
        add a,e
        ld (cmd_p+2),a
        ld a,16
        sub e
        ld b,a
        ld c,VS_Y0
vqt3:
        ld a,c                  ; (the bottom row: to VB_Y1)
        add a,b
        cp VB_Y1+1
        jr c,vqt4
        ld a,VB_Y1
        sub c
        ld b,a
vqt4:
        ld a,c
        ld (cmd_p+6),a
        ld a,b
        ld (cmd_p+10),a
        call vn_fp
        ld (cmd_p+7),a
        ld a,0D0h
        ld (cmd_p+14),a
        ld hl,VQ_C              ; the next cell
        inc (hl)
        ld a,(hl)
        cp VB_C0+12
        jr c,vqt5
        ld (hl),VB_C0
        ld hl,VQ_R
        inc (hl)
vqt5:
        ld hl,cmd_p
        jp vdp_cmd_go

        if V9K
; --- (m2j3) for msx/v9k/v9van.asm's vv_part (FAR33): the van's crew in front of layer A by the arcade's lists, as slot
; blocks (the renderer's marks' ids): a passenger once out of the van (list 5: its way out's ticks left under VN_WOF,
; VN_WO for the street slot's, its PS_X byte's for a crowd slot's: msx/game.asm xs_step; MAME m2n: 16 ticks in list 2)
; and a killed rider in the slot up high (VN_PS + 1 = 1). Each tick, at its end (vn_want): VN_FL its count, its words
; after it (VN_FLX at most), in vj_l's room past Way A's state (VN+127 on: the V9938 job's, never run here).
vn_flist:
        ld hl,VN_FL+1
        ld b,0
        ld a,(VN_PS)            ; the street slot's passenger
        inc a
        jr nz,vfl1
        ld a,(VN_WO)
        cp VN_WOF
        ld de,sl_blk
        call c,vfl_add
vfl1:   ld a,(VN_PS+1)          ; the slot up high's rider
        dec a
        ld de,sl_blk+SL_LEN
        call z,vfl_add
        ld de,XS_B2             ; the crowd slots: XS_B2's run, then XS_BB's
        ld ix,PS_X
        ld c,XS_N2T
vfl2:   ld a,(ix+0)
        cp 80h
        jr c,vfl3
        and 7Fh
        cp VN_WOF
        call c,vfl_add
vfl3:   inc ix
        push hl
        ld hl,SL_LEN
        add hl,de
        ex de,hl
        pop hl
        dec c
        ld a,c
        cp XS_N2T-XS_N2
        jr nz,vfl4
        ld de,XS_BB
vfl4:   or a
        jr nz,vfl2
        ld a,b
        ld (VN_FL),a
        ret
vfl_add:
        ld a,b
        cp VN_FLX
        ret nc
        inc b
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ret

; vn_sort (FAR_AT+9): C > 0 sprite table entries from DE, those with bit 5 of byte 3 clear (in front of layer A) first,
; then the others, each part's order kept (the others through the room at IX, C x 4 bytes at most)
vn_sort:
        ld h,d
        ld l,e
        push ix
        ld b,c
        ld c,0
vso1:   inc hl
        inc hl
        inc hl
        bit 5,(hl)
        dec hl
        dec hl
        dec hl
        jr nz,vso_b
        push bc
        ldi
        ldi
        ldi
        ldi
        pop bc
        jr vso_n
vso_b:  inc c
        ld a,(hl)
        ld (ix+0),a
        inc hl
        ld a,(hl)
        ld (ix+1),a
        inc hl
        ld a,(hl)
        ld (ix+2),a
        inc hl
        ld a,(hl)
        ld (ix+3),a
        inc hl
        inc ix
        inc ix
        inc ix
        inc ix
vso_n:  djnz vso1
        pop hl
        ld a,c
        or a
        ret z
        ld b,0
        sla c
        rl b
        sla c
        rl b
        ldir
        ret

        include "v9k.inc"       ; (m2j3) V9_NBLK for v9ram.inc's checks (equates only)
        include "v9k/v9ram.inc" ; (m2j3) V9_VRAM, V9_SEL, V9_REG, SATBUF
        include "v9k/v9rjt.inc" ; (m2j3) r0_wadr
        include "m2j2.inc"      ; (tools/v9k/m2j2/mkv9van.py) VV_DOOR, VV_DC0, VV_DN1, VV_DN2 (its tables unused here)
; (m2j3) the door into layer B (list 1, behind the body: draw_0c's $39978, frame 1 at S, frame 2 at S + 8). FAR33's
; vv_hook calls vn_dstep (FAR_AT+12) each picture from Way A's step 9 (v9_ready 0: the VRAM's pointers and SATBUF are
; ours; each pointer set with the interrupts off). Its steps (VV_DS): 0 to D (the smoke on); 1-4 the shown half's 28
; rows of names copied into the ring's first half, 7 a picture (nothing else names layer B in the arena: m2j3's dumps);
; 5 and 6 the frames' cells laid over the cells named there, into patterns VD_P0 on (the blob's VV_DOOR,
; tools/v9k/m2j2/mkv9van.py: 0 the scenery's pixel); 7 at S frame 1's names into the first half, which the next blank
; shows (VV_DH 1: msx/v9k/v9van.asm vr0's nyregb); 8 at S + 8 frame 2's into the second half, shown again (VV_DH 0).
VV_DH:     equ VN+67            ; msx/v9k/v9van.asm VV_REC+20: 1 while layer B shows the ring's first half
VV_DS:     equ VN+68            ; VV_REC+21: the door's step
VV_DR:     equ VN+54            ; VV_REC+7 (VV_R0): the window's first name row at T
VD_P0:     equ 2048             ; (m2tf) the door's patterns (VV_DN1 + VV_DN2 of 40: 2048-2087), past v9van.asm's VV_NCX
VD_RR:     equ 14               ; VV_DR0's ring row from VV_R0's (the arena's window: world y 540 at its top line)
VD_BUF:    equ SATBUF+256       ; a cell's 32 bytes (SATBUF free while v9_ready is 0)
        if (VV_DN1+VV_DN2 > 40) | (VV_DS >= tc_slot+64+47+35)
        error "msx/van.asm: the door's cells past their 40 patterns, or its state past Way A's free bytes"
        endif
vn_dstep:
        ld a,(VV_DS)
        cp 9
        ret nc
        cp 7
        jr nc,vds_s
        cp 5
        jr nc,vds_f
        or a
        jr nz,vds_c
        ld a,(vn_sm)            ; 0: from D + 1
        or a
        ret z
        ld a,1
        ld (VV_DS),a
vds_c:  dec a                   ; 1-4: rows 7 (n - 1) on
        ld c,a
        add a,a
        add a,a
        add a,a
        sub c
        ld c,a
        ld b,7
vdc1:   push bc
        ld a,(VV_DR)
        add a,c
        add a,32
        call vd_nrow            ; the shown half's row
        ld a,7
        call vd_row             ; (HV1: read whole, then written: the 21 bytes that did both in turn on P#0; no byte moves)
        jr vdc3
        ds 16, 0
vdc3:   pop bc
        inc c
        ld a,c
        cp 28
        jr nc,vds_n
        djnz vdc1
        jr vds_n
vds_f:  ld hl,V9VN_AT+VV_DOOR   ; 5, 6: a frame's cells into their patterns
        ld de,VD_P0
        cp 5
        jr z,vdf1
        ld de,VD_P0+VV_DN1
        ld bc,1+33*VV_DN1
        add hl,bc
vdf1:   ld a,(sh_8)
        push af
        ld a,V9VN_BANK
        call map8
        ld b,(hl)
        inc hl
vdf2:   push bc
        push de
        call vd_cell
        pop de
        inc de
        pop bc
        djnz vdf2
        pop af
        call map8
vds_n:  ld hl,VV_DS
        inc (hl)
        ret
vds_s:  ld b,a                  ; 7 (S: the door 1), 8 (S + 8: 2)
        sub 6
        ld c,a
        ld a,(vn_door)
        cp c
        ret c
        ld a,(sh_8)
        push af
        ld a,V9VN_BANK
        call map8
        ld hl,V9VN_AT+VV_DOOR
        ld de,VD_P0
        ld a,(VV_DR)
        add a,VD_RR
        ld c,a                  ; frame 1 into the first half
        ld a,b
        cp 7
        jr z,vds_s1
        ld de,VD_P0+VV_DN1
        push bc
        ld bc,1+33*VV_DN1
        add hl,bc
        pop bc
        ld a,c                  ; frame 2 into the second
        add a,32
        ld c,a
vds_s1: ld (VD_BUF),de           ; (the next cell's pattern)
        ld b,(hl)
        inc hl
vds_s2: push bc
        ld a,(hl)               ; its row and column: its name there
        rrca
        rrca
        and 3Fh
        add a,c
        call vd_nrow
        ld a,(hl)
        and 3
        add a,VV_DC0
        and 63
        add a,a
        add a,e
        ld e,a
        ld a,7
        call r0_wadr
        ld de,(VD_BUF)
        ld a,e
        out (V9_VRAM),a
        ld a,d
        out (V9_VRAM),a
        inc de
        ld (VD_BUF),de
        ld bc,33
        add hl,bc
        pop bc
        djnz vds_s2
        pop af
        call map8
        ld a,(VV_DS)
        sub 7
        xor 1
        ld (VV_DH),a            ; (7: 1, 8: 0)
        jr vds_n
vd_cell:                        ; HL -> a cell (its place, 32 bytes), DE = its pattern: laid over the scenery's; HL past
        push de
        ld a,(VV_DR)
        add a,VD_RR+32          ; (the shown half's name there: the same in both halves until step 7)
        ld c,a
        ld a,(hl)
        rrca
        rrca
        and 3Fh
        add a,c
        call vd_nrow
        ld a,(hl)
        and 3
        add a,VV_DC0
        and 63
        add a,a
        add a,e
        ld e,a
        inc hl
        push hl
        ld a,7
        call vd_radr
        in a,(V9_VRAM)
        ld l,a
        in a,(V9_VRAM)
        and 1Fh
        ld h,a                  ; HL = the scenery's pattern
        call vd_pa
        ld hl,VD_BUF
        ld b,8
vdk1:   push bc
        call vd_radr
        ld bc,4*256+V9_VRAM
        inir
        call vd_line
        pop bc
        djnz vdk1
        pop hl                  ; the door's 32 bytes over them (a nibble 0: the scenery's)
        ld de,VD_BUF
        ld b,32
vdk2:   ld a,(hl)
        and 0F0h
        jr nz,vdk3
        ld a,(de)
        and 0F0h
vdk3:   ld c,a
        ld a,(hl)
        and 0Fh
        jr nz,vdk4
        ld a,(de)
        and 0Fh
vdk4:   or c
        ld (de),a
        inc hl
        inc de
        djnz vdk2
        ex (sp),hl              ; HL = its pattern, the cells' pointer kept
        call vd_pa
        ld hl,VD_BUF
        ld b,8
vdk5:   push bc
        call r0_wadr
        ld bc,4*256+V9_VRAM
        otir
        call vd_line
        pop bc
        djnz vdk5
        pop hl
        ret
vd_line:                        ; A:DE + 128 (the next line of a pattern)
        push af
        ld a,e
        add a,128
        ld e,a
        jr nc,vdl1
        inc d
vdl1:   pop af
        ret
vd_nrow:                        ; A = a name row (mod 64) -> DE = 0E000h + row x 128 (layer B's names at 7E000h)
        and 63
        ld d,a
        rrca
        and 80h
        ld e,a
        ld a,d
        srl a
        or 0E0h
        ld d,a
        ret
vd_radr:                        ; the VRAM read address A:DE (A = bits 18-16), A kept
        push af
        di
        ld a,3
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        pop af
        out (V9_REG),a
        ei
        ret
vd_pa:                          ; HL = layer B's pattern -> A:DE its line 0 (40000h + n / 32 x 1 KiB + n % 32 x 4)
        ld a,l
        and 31
        add a,a
        add a,a
        ld e,a
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h                  ; n / 32 = H after 3 shifts (n < 8192)
        add a,a
        add a,a
        ld d,a                  ; x 1 KiB: bits 15-10 in D
        ld a,h
        rrca
        rrca
        rrca
        rrca
        rrca
        rrca
        and 3
        add a,4
        ret
        endif
