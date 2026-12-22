; msx/crane.asm (included by msx/far25.asm, run from FAR25_BANK at A000h; F8c): map 3's boss point and its boss, the crane:
; the cab $16 (obj_16 $A25E), its wrecking ball $14 (obj_14 $A048, crane_pump $A376, sin_cos $A456) and its operator $01 v5
; (boss3_spawn $A518; docs/dossiers/F8_map3.md 5). msx/ed209.asm (FAR) sends map 3 here through the fixed code's bb_call,
; as map 2 to its van (msx/van.asm, whose machinery this file follows: the still camera, the set-up, the page flipping).
;
; The boss point: the camera's x at st_cam_max (the arcade's $600) is T. From then the camera never scrolls left
; ($FFB540 |= 4), the tune fades (task_01) and, once the play field's work is over, the set-up runs: the band's
; background (page lines BAND_Y0-BAND_Y1: world y 322-463, the view's columns) built from the tile cache into the page
; not shown (the V9958's ring half), copied into page 2 (lines 576-717, the page line + 510), then the pieces
; (tools/msxcrane.py, the blob CRN3) into page 2's free lines. T + 63: the boss tune (2) and the crane (1855, 431),
; its ball (1816, 320) and operator (1847, 407); their first tick T + 64.
; The logic is the arcade's tick for tick (V: a model of obj_16, obj_14 and crane_pump against longboss/bosslog.txt,
; 702 ticks the same, build/archive/m2/f8/f8c.md): the cab runs left at 2.5 to x < 1631, right at 2.5 to x >= 1769,
; then at 2.0 both ways; the ball's pivot (x - 36 + vx, y - 102); its angle (8.8, 64 down) moves by its speed, the
; speed 0.15625 toward 64 a tick ($1C at each change of side); crane_pump from the cab's first return: a crossing of
; the bottom outwards adds 0.75 (2.0 first at 2.5 or more, then the swing counter 1-4), the radius 88-136 grows by 8
; on even ticks swinging out (not on swing 1; $1B at 96) and shrinks on odd ticks swinging back.
; The picture: the cab, its operator (his pixels the cab leaves visible) and the ball drawn by the job on the page not
; shown, the cab's box and the ball's box each restored from page 2 (two rectangles), then the flip (msx/van.asm b6v).

CQ_T:      equ ED_PH+3          ; word: the ticks since T (T: 0)
CQ_SET:    equ ED_PH+5          ; the set-up: 0 the background's tiles, 1 its copy into page 2, 2 the pieces' lines,
                                ; 3 the pages (vf_on), 4 done
VQ_SET:    equ CQ_SET           ; (the van's names, for the copied set-up steps)
VQ_T:      equ CQ_T
VQ_R:      equ ED_PH+7          ; the background's next map row and column
VQ_C:      equ ED_PH+8
        if V9K
VQ_WF:     equ VQ_R             ; (eq1s; the V9938 set-up's, which never runs here) not 0 from T while the round's tune plays on, somebody
        endif                   ; still waiting; 0 once its fade is asked (VQ_T counts from there)
VQ_PC:     equ ED_PH+9          ; the loader's piece (crane_tab's row) and next line
VQ_PL:     equ ED_PH+10
VQ_PH:     equ ED_PH+20         ; 1: this punch of his has hit the window

VN:        equ tc_slot+64       ; the crane's state (the tile cache's RAM, free from the set-up's end)
cn_on:     equ VN               ; 0 none, 1 alive, 2 dying, 3 gone
cn_xf:     equ VN+1             ; x: its fraction (1/256) and pixels (word)
cn_x:      equ VN+2
cn_vx:     equ VN+4             ; word: its speed, 8.8 signed (+$A)
cn_st:     equ VN+6             ; +$18: 1 running left, 2 right
cn_pump:   equ VN+7             ; +$3A: the pump on (its first return)
cn_39:     equ VN+8             ; +$39: 1 after a crossing out, till the swing back crosses
cn_3b:     equ VN+9             ; +$3B: the swing counter 1-4
cn_3c:     equ VN+10            ; +$3C: 1 once the speed has reached 2.5
cn_age:    equ VN+11            ; word: its ticks (1 at T + 64; the radius steps on its parity)
cn_hp:     equ VN+13            ; its energy
cn_fl:     equ VN+14            ; the hit's flash: ticks left
cn_cool:   equ VN+15            ; ticks before its touch costs him again
cn_bcool:  equ VN+16            ; the ball's
cn_dt:     equ VN+17            ; word: its death's ticks
cn_de:     equ VN+19            ; the death's next explosion (cr_die's row)
bl_on:     equ VN+20            ; the ball: 1 on
bl_ang:    equ VN+21            ; word: its angle, 8.8 (+$38, +$39 its pixels: 64 straight down)
bl_spd:    equ VN+23            ; word: its speed, 8.8 signed (+$3C)
bl_r:      equ VN+25            ; its radius (+$44)
bl_px:     equ VN+26            ; words: its pivot (+$40, +$42)
bl_py:     equ VN+28
bl_x:      equ VN+30            ; words: its place
bl_y:      equ VN+32
bl_side:   equ VN+34            ; +$47: bit 0 past 64, bit 1 before it
bl_age:    equ VN+35            ; its ticks (0: none yet)
        if V9K
cn_2a:     equ VN+36            ; (nf6) the cab's +$2A: which of his shots of weapons 2 and 3 met it last (1 to NSHOTS; 0: none)
bl_2a:     equ VN+37            ;   the ball's
bl_tx:     equ VN+38            ; word: cr_sin's value at the ball's angle for its x, and for its y: the chain's drawing
bl_ty:     equ VN+184           ; word (msx/v9k/v9boss5r.asm; VN+40-183: the V9938 pictures' job)
        endif
cd_0:      equ VN+40            ; the pictures drawn: page 0's, page 1's, the job's: the cab's x (word, 0 none), its
cd_1:      equ VN+47            ;   flash, the ball's x (word, 0 none), its page line, the operator's pose (0 none)
cj_p:      equ VN+54            ;   (tools/checkframe.py reads them)
CD_N:      equ 7
cu_x:      equ VN+61            ; the job: the cab's rectangle (page x even, width even, first line, lines; width 0:
cu_w:      equ VN+62            ;   none), the ball's, the bounding one (vj_*: vf_ux's, the grenades')
cu_y:      equ VN+63
cu_h:      equ VN+64
bu_x:      equ VN+65
bu_w:      equ VN+66
bu_y:      equ VN+67
bu_h:      equ VN+68
vj_ux:     equ VN+69
vj_uw:     equ VN+70
vj_uy:     equ VN+71
vj_uh:     equ VN+72
vj_k:      equ VN+73            ; the piece being drawn and the pieces
vj_n:      equ VN+74
vj_s:      equ VN+75            ; the restore's sub-step (0 the cab's rectangle, 1 the ball's)
ur_x0:     equ VN+76            ; a union being made: x0, x1, y0, y1 (inclusive), 0FFh x0: none yet
ur_x1:     equ VN+77
ur_y0:     equ VN+78
ur_y1:     equ VN+79
ch_0:      equ VN+80            ; (F8c5) the chain of each picture: page 0's, page 1's, the job's: its pivot's x
ch_1:      equ VN+83            ;   less 1568 (CAM_PX + CH_PX), the ball's angle (bl_ang + 1), its radius; ball x 0 in the
ch_j:      equ VN+86            ;   picture's record (cd_0, cd_1): no chain (tools/checkframe.py reads them)
ch_dn:     equ VN+89            ; vf_dn at vf3's end (more by the flip: vf3 again)
ch_fs:     equ VN+90            ; x_ch's flip: spr_set + 80h then (0: shown)
ch_pic:    equ VN+183           ; (F8c6) 1 from a picture's mk_xy (x_ch) to the next logic tick (x_vb_tick): vf3 waits
CH_ROWS:   equ VN+91            ; the links' rows (y, x, pattern, EC), CH_MAX at most
CH_MAX:    equ 16
CH_PX:     equ 32               ; (the record's pivot x less CAM_PX + CH_PX: the pivot's x 1592-1821 in a byte)
CH_END:    equ CH_ROWS+4*CH_MAX
VG:        equ VN+242           ; (the van's) each grenade's part of the job's rectangle: met, its page x, line, dx, width, dy, lines
VG_LEN:    equ 7
VN_WT:     equ VN_PS+2
VR_BLK:    equ VN+260           ; the operator's block (the working slot's layout, SL_LEN), as the van's riders'
VR_SLOT:   equ 5                ; (his cur_slot at the spawn; each tick a free field slot's: vr_slot)
vj_l:      equ VR_BLK+SL_LEN    ; the job's pieces: (crane_tab's row, page x word, page line, op) a piece
VJ_MAX:    equ 2*CN_CAB+2
        if (vj_l+5*VJ_MAX > tc_slot+512) | (CH_END > VN_MK) | (VN_PS+4 > VR_BLK)
        error "msx/crane.asm: the crane's state does not fit the tile cache's RAM"
        endif
CR_REC:    equ 117              ; the operator's record (tools/spawnlist.py CRANE_CHILDREN: after map 3's 117)
VB_LINES:  equ 32               ; the pieces' lines loaded a tick
CN_X0:     equ 1855             ; boss3_spawn's places
CN_Y:      equ 431
CN_PY:     equ CN_Y-256         ; (page line = world y - 256: the camera at (1536, 256), R#23 34)
        if V9K
CN_HP:     equ 30               ; its energy: the arcade's at Normal ($A518: +$17 $1E; MAME, every run)
        else
CN_HP:     equ 15               ; its energy (Easy's 15: the port's Normal, the user's choice; F8c's brief)
        endif
BL_X0:     equ 1816
BL_Y0:     equ 320
OP_Y:      equ 407
CAM_PX:    equ 1536             ; the view's first world x: page x = world x - CAM_PX
CR_R0:     equ BAND_Y0/16       ; the background's map rows and columns (world row r: page lines 16 r)
CR_R1:     equ BAND_Y1/16
CR_C0:     equ (CAM_PX-256)/16

; --- the tick (bb_call from msx/ed209.asm x_ed_tick)
x_vb_tick:
        if V9K == 0             ; (nf6: the V9990 edition's chain is its own sprites, msx/v9k/v9boss5r.asm)
        ld a,(ED_PH)            ; (F8c5) from T + 63 the ITEM marker's sprites are the chain's: mk_n 0FFh, its
        cp 2                    ; rows made by msx/m1far.asm mk_xy through x_ch (msx/crane.asm's end)
        jr c,vt_mk
        ld a,0FFh
        ld (mk_n),a
        xor a                   ; (F8c6) a logic tick: the last picture's mk_xy is past (vf3 may run, ch_pic). Only
        ld (ch_pic),a           ; from T + 63: before the set-up VN is the tile cache's (a write there each tick of
vt_mk:                          ; the open play broke a 16 x 16 tile on the street, F8c6's course)
        endif
        ld a,(ED_PH)
        or a
        jr nz,vt_on
        ld hl,(cam_x)           ; (phase 0) the boss point: the camera at its last x
        ld de,(st_cam_max)
        or a
        sbc hl,de
        ret c
        if V9K == 0             ; (nf2) the V9990 edition has neither job: bm_on and ed_job are the V9958's, the crane at once
        ld a,(ED_PH+2)          ; (GUN3b) the crates' or a grenade's explosion ends first, its job too (msx/boom.asm
        ld hl,ED_PH+6           ; bm_on, ed_job): its state is ED_PH + 1-17, which the set-up's CQ_* and VQ_* take,
        or (hl)                 ; and bm_tick steps it only while ED_PH is 0. The turbo R's course came here 11 ticks
        ret nz                  ; after a grenade's end: its last picture stood on the pages all fight (ED-209's arrival
        endif                   ; waits likewise, msx/ed209.asm et_w0)
        ld a,1
        ld (ED_PH),a
        if V9K                  ; (eq1s) the fade is kr_wait's: when nobody waits any more, map 1's order (msx/ed209.asm et_wait)
        ds 5
        else
        ld a,MQ_FADE
        ld (mus_q),a
        endif
        if V9K                  ; (nf2, as m2j's in msx/van.asm) no V9938 set-up: VQ_SET 4 at T and VQ_T from -1, so that the
        ld hl,0FFFFh            ; tune and kr_init come at T + 63, the crane's first tick at T + 64
        ld (VQ_T),hl
        ld a,4
        ld (VQ_SET),a
        xor a
        ld (ED_PH+2),a          ; (bm_on: the play field's explosion, stepped in phase 0 alone, ends here)
        else
        ld hl,0
        ld (VQ_T),hl
        xor a
        ld (VQ_SET),a
        endif
        ld (VQ_PH),a
        ld (cn_on),a
        ld a,CR_R0
        ld (VQ_R),a             ; (eq1s: VQ_WF, the round's tune plays on)
        ld a,CR_C0
        ld (VQ_C),a
        ld hl,(st_cam_max)      ; (the V9958's ring left of the view given up, as the van's)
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
        jr vt_lock
vt_on:
        cp 3
        jr nz,vt_lock
        ld hl,cam_blk           ; (the clear: no scroll to the left still; the picture goes on)
        set 2,(hl)
        call cr_life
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
        ld hl,(VQ_T)            ; (the crane waits for its set-up)
        ld de,63
        or a
        sbc hl,de
        ret c
        ld hl,62
        ld (VQ_T),hl
        ret
vt_set:
        if V9K                  ; (nf6) whoever the crowd's gate still holds comes in first (msx/v9k/v9gate5.asm): nobody is ever left out;
        call kr_wait            ; those alive fight on beside the crane, as in the arcade. (eq1s) In map 1's order (kr_wait, msx/far25.asm):
        ret c                   ; the round's tune plays on till then, then its fade and the 63 ticks
        jp nz,cr_life
        jr vts1
        ds 17                   ; (kr_init and all after it stay at their places)
vts1:
        else
        ld hl,(VQ_T)
        ld de,63
        or a
        sbc hl,de
        ret c
        jp nz,cr_life
        endif
        ld a,2                  ; T + 63: the boss tune and the crane
        ld (ED_PH),a
        ld (mus_q),a
        jp kr_init

kr_init:                        ; boss3_spawn: the cab, the ball, the operator in his block
        ld hl,VN
        ld b,CH_END-VN          ; (F8c5: the chain's records and rows too)
ci1:
        ld (hl),0
        inc hl
        djnz ci1
        ld a,1
        ld (cn_on),a
        ld (bl_on),a
        ld (cn_st),a
        ld (cn_3b),a
        ld hl,CN_X0
        ld (cn_x),hl
        ld hl,-0280h            ; (-2.5)
        ld (cn_vx),hl
        ld a,CN_HP
        ld (cn_hp),a
        ld hl,04000h            ; the ball: angle 64, speed 2.5, radius 88, its pivot (x, y - 136) its first tick
        ld (bl_ang),hl
        ld hl,0280h
        ld (bl_spd),hl
        ld a,88
        ld (bl_r),a
        ld hl,BL_X0
        ld (bl_px),hl
        ld (bl_x),hl
        ld hl,BL_Y0-136
        ld (bl_py),hl
        ld hl,BL_Y0
        ld (bl_y),hl
        xor a
        ld (VN_PS),a
        ld (VN_PS+1),a
        ld (VN_WT),a
        ld (VN_WO),a
        ld hl,VN_MK             ; (msx/pieces.asm pq_van's: nothing masked)
        ld b,9
ci2:
        ld (hl),a
        inc hl
        djnz ci2
        if V9K == 0             ; (nf2) the V9990 edition's slots and gate let them come (docs/V9990_ROUND5_PLAN.md 2)
        ld (sp_q),a             ; (the van's crew rule: no arena enemy waits for a sprite slot)
        ld (sp_q+SPQ_LEN),a
        endif
        if V9K                  ; (nf6) he counts for no voice (obj_new $5C00, not obj_spawn: $45 at every tenth thug)
        ld a,(snd_spn)
        push af
        xor a
        ld (snd_spn),a
        endif
        ld hl,VR_BLK
        ld c,CR_REC
        ld a,VR_SLOT
        call vr_make
        if V9K
        pop af
        ld (snd_spn),a
        endif
        xor a                   ; (GUN3) en_spawn's vb_spawn takes his record (y -24) for map 2's van passenger and
        ld (VN_WO),a            ; sets VN_WO 25, which nothing counts down here: en_step then gave the street slot's
                                ; actor a ret for its tick all fight long (test128's $2B frozen in the arena, never
                                ; hit). His own tick never took that path (cur_slot 2 on: vr_slot)
        ld ix,VR_BLK            ; (placed from the cab: x - 8, its y 407; vb_spawn moved it from map 2's van)
        ld hl,CN_X0-8
        ld (ix+en_x-en_on),l
        ld (ix+en_x+1-en_on),h
        ld hl,OP_Y
        ld (ix+en_y-en_on),l
        ld (ix+en_y+1-en_on),h
        ret
vr_make:                        ; HL -> a rider's block, C = its record, A = its cur_slot (msx/van.asm's)
        push hl
        ld b,a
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

        if V9K == 0
; --- the operator's tick (msx/van.asm vr_tick, one rider): placed with the cab (obj_16: his speeds the cab's)
vr_tick:
        ld ix,VR_BLK
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+en_dead-en_on)
        or a
        jr nz,vrt1
        ld a,(cn_on)
        dec a
        jr nz,vrt1
        ld hl,(cn_x)
        ld de,-8
        add hl,de
        ld (ix+en_x-en_on),l
        ld (ix+en_x+1-en_on),h
vrt1:
        ld c,2+FO_N
        ld hl,VR_BLK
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
        endif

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



        if V9K
; --- (nf6) its life in the V9990 edition, in the arcade's order: task_19 ($473C) runs each object whole, one after the other, and boss3_spawn
; ($A518) makes them in this order: the cab (obj_16 $A25E: its turn, the ball's pivot, crane_pump, its voice; then its move, his shots on it,
; his punch, its touch, obj_step3 to 5, and, dying, its script's step, obj_step6); the ball (obj_14 $A048 and the same steps); the operator
; (obj_01). None of them runs while he draws his gun. A shot that could meet the cab and the operator is the cab's
cr_life:
        ld a,(cn_on)
        or a
        ret z
        call en_wait
        ret nz
        ld a,(cn_on)
        cp 3
        jp z,cl_gone
        call cf_cab
        call cf_ball
        call cf_op
        ld a,(cn_on)            ; the tick of its death: every bullet and grenade gone (proj_clear $2940), the operator's last one, fired
        cp 2                    ; behind it in the same tick, too (MAME n5ku, tick 4798)
        ret nz
        ld hl,(cn_dt)
        ld a,h
        or l
        ret nz
        ld hl,eb_tab
        ld de,EB_LEN
        ld b,EB_N
crl_eb:
        ld (hl),0
        add hl,de
        djnz crl_eb
        ld a,b                  ; from here on the clock stands ($FF8FB9 bit 0; MAME's in five fights), and with it no shot and no loss
        ld (t_run),a            ; (msx/v9k/v9gate5.asm j5i_fg)
        ret

cf_cab:
        ld hl,cn_fl             ; a hit's flash: two ticks in green, the hit's own and the next (+$2B)
        ld a,(hl)
        or a
        jr z,cfc1
        dec (hl)
cfc1:
        ld hl,(cn_age)
        inc hl
        ld (cn_age),hl
        ld a,(cn_on)
        dec a
        jr nz,cvc_d
        or h
        jr nz,cfc2
        ld a,l
        dec a
        jr nz,cfc2
        inc a                   ; its first tick: the ENEMY bar (hud_enemy_init $3418), a cell for CN_HP / 8 of energy
        ld (b_on),a
        ld a,CN_HP/8
        ld (b_step),a
        ld a,CN_HP
        ld (b_hp),a
cfc2:
        call cn_turn
        jr cfc4
cvc_d:                          ; dying, from the tick after its end: the operator killed (crane_kill_op $A580), the ball gone in the 12th
        ld hl,(cn_dt)           ; tick (crane_drop_ball $A5A6)
        inc hl
        ld (cn_dt),hl
        ld a,l
        cp 12
        jr nz,cfc3
        xor a
        ld (bl_on),a
cfc3:
        call op_kill
cfc4:
        call cn_pivot
        call cr_pump
        ld hl,(cn_age)          ; vehicle_voice ($3494): $4D in its ticks 49, 113 and 241, none once it dies
        ld a,(cn_on)
        dec a
        or h
        jr nz,cfc6
        ld a,l
        cp 49
        jr z,cfc5
        cp 113
        jr z,cfc5
        cp 241
        jr nz,cfc6
cfc5:
        ld a,04Dh
        call sfx
cfc6:
        ld a,(cn_on)
        dec a
        jr nz,cfc7
        ld hl,(cn_vx)           ; its move
        ld a,h
        rla
        sbc a,a
        ld b,a                  ; (B = its speed's sign)
        ld a,(cn_xf)
        add a,l
        ld (cn_xf),a
        ld a,h
        ld hl,(cn_x)
        adc a,l
        ld l,a
        ld a,b
        adc a,h
        ld h,a
        ld (cn_x),hl
        call cn_hits
        ld a,(cn_on)
        dec a
        ret z
        jp cr_boom              ; (its end: the death's first step in the same tick)
cfc7:
        call cr_boom            ; its explosions (cr_die: their ticks and places from the cab), the cab gone in the 118th tick
        ld a,(cn_dt)
        cp 118
        ret c
        ld a,3
        ld (cn_on),a
        ret

cf_ball:
        ld a,(bl_on)
        or a
        ret z
        call bl_tick
        ld hl,(cn_dt)           ; (from the tick after the cab's end it neither stops his shots nor touches him: obj_16 puts its +$27 to 0)
        ld a,h
        or l
        ret nz
        call bl_box             ; his shots on it: spent ($1D), no harm (damage_ok $4CC8[$14] 0); his fist goes through (punch_ok 0)
        ld c,1
cfb1:
        push bc
        ld hl,bl_2a
        call cs_one
        pop bc
        inc c
        ld a,c
        cp NSHOTS+1
        jr c,cfb1
        ld hl,cn_bcool          ; its touch: 4 of his energy, 32 px away
        call cn_free
        ret nz
        call robo_body
        call bl_box
        call box_hit
        ret z
        ld hl,(bl_x)
        ld de,cn_bcool
        jp cn_knock

cf_op:                          ; the operator in his own block all his life, nobody's place taken
        ld hl,VR_BLK
        ld a,(hl)
        or a
        ret z
        ld a,(cur_slot)
        push af
        ld de,en_on
        ld bc,SL_LEN
        ldir
        ld hl,en_flash
        ld a,(hl)
        or a
        jr z,cfo1
        dec (hl)
cfo1:
        xor a
        ld (en_close),a
        ld (en_hid),a
        ld a,(en_dead)
        or a
        jr nz,cfo2
        ld a,VR_SLOT            ; alive: obj_01's aim and fire at his place before the move, then the cab's speed (obj_16 gives him its
        ld (cur_slot),a         ; own): 8 px left of it; then his shots on him, his fist, his touch
        ld hl,en_ai
        call fx_keep
        ld hl,(cn_x)
        ld de,-8
        add hl,de
        ld (en_x),hl
        ld hl,en_hits
        call fx_keep
        ld a,(en_dead)
        or a
        jr z,cfo4
        ld hl,en_death          ; (killed now: his death's first step in this tick)
        jr cfo3
cfo2:
        ld a,1                  ; dying: the whole tick, his fall with it (en_step leaves the dying of a field slot, 2 to 7, where they are)
        ld (cur_slot),a
        ld hl,en_step
cfo3:
        call fx_keep
cfo4:
        ld a,(en_close)
        ld hl,close_any
        or (hl)
        ld (hl),a
        ld hl,en_on
        ld de,VR_BLK
        ld bc,SL_LEN
        ldir
        pop af
        ld (cur_slot),a
        ret
        else
; --- its life, a tick: the operator, the cab (obj_16), the pump (crane_pump), the ball (obj_14), the hits, the
; death, the end; then its picture's job when it differs from the one drawn
cr_life:
        ld a,(cn_on)
        or a
        ret z
        call vr_tick
        ld hl,cn_fl
        ld a,(hl)
        or a
        jr z,cl1
        dec (hl)
cl1:
        ld a,(cn_on)
        cp 3
        jp z,cl_gone
        ld hl,(cn_age)
        inc hl
        ld (cn_age),hl
        ld a,h                  ; (its first tick: the ENEMY bar, hud_enemy_init; its voice $4D at its ages 48,
        or a                    ; 112 and 240: vehicle_voice $3494, as the van's)
        jr nz,cl_run
        ld a,l
        dec a
        jr nz,cl_v
        inc a
        ld (b_on),a
        ld (b_step),a           ; (15 >> 3)
        ld a,CN_HP
        ld (b_hp),a
        jr cl_run
cl_v:
        ld a,l
        cp 48
        jr z,cl_vo
        cp 112
        jr z,cl_vo
        cp 240
        jr nz,cl_run
cl_vo:
        ld a,04Dh
        call sfx
cl_run:
        ld a,(cn_on)
        dec a
        call z,cn_turn          ; (alive: its turns; dying: still, vx 0)
        call cn_pivot
        call cr_pump
        call bl_tick
        ld a,(cn_on)            ; the cab's move (the mover after the objects' ticks)
        dec a
        jr nz,cl_dying
        ld a,(cn_vx+1)
        rla
        sbc a,a
        ld b,a                  ; (B = vx's sign)
        ld a,(cn_xf)
        ld hl,(cn_vx)
        add a,l
        ld (cn_xf),a
        ld a,h
        ld hl,(cn_x)
        adc a,l
        ld l,a
        ld a,b
        adc a,h
        ld h,a
        ld (cn_x),hl
        call cn_hits
        jp cr_want
cl_dying:                       ; its death: the explosions (cr_die: their ticks and places from the cab, longboss
        ld hl,(cn_dt)           ; f2130-f2356), the ball gone at its 12th tick (crane_drop_ball), the cab after 117
        inc hl
        ld (cn_dt),hl
        ld a,h
        or a
        jr nz,cld2
        ld a,l
        cp 12
        jr nz,cld1
        xor a
        ld (bl_on),a
cld1:
        call cr_boom
cld2:
        ld hl,(cn_dt)
        ld de,118
        or a
        sbc hl,de
        jp c,cr_want
        ld a,3                  ; (gone: its picture taken off)
        ld (cn_on),a
        xor a
        ld (bl_on),a
        jp cr_want
        endif
cr_boom:                        ; the explosions of the death's tick cn_dt (cr_die's rows: tick, dx, dy from the cab)
        ld a,(cn_de)
        cp CR_DIE_N
        ret nc
        ld e,a
        ld d,0
        ld hl,cr_die
        add hl,de
        add hl,de
        add hl,de
        ld a,(cn_dt)
        cp (hl)
        ret nz
        ld a,(cn_de)
        inc a
        ld (cn_de),a
        inc hl
        ld e,(hl)
        ld a,e
        rla
        sbc a,a
        ld d,a
        inc hl
        ld a,(hl)
        push de
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,CN_Y
        add hl,de
        ex de,hl                ; DE = its y
        pop bc
        ld hl,(cn_x)
        add hl,bc               ; HL = its x
        call ex_spawn           ; (msx/weapons.asm x_ex_spawn: a sprite one in a free slot; none free: none)
        if V9K                  ; (nf6: msx/ram2.asm x4_exs, EX5) the arcade's run in the pass that makes them: their second picture from this
        jr nc,crb1              ; tick on, gone after 10 (26 of 32 in MAME's n5n, all in n5x; the others come in a late pass)
        ld de,-5
        add hl,de               ; (HL was at its last byte)
        ld (hl),2
        inc hl
        ld (hl),2
crb1:
        endif
        ld a,025h
        call sfx
        jr cr_boom
cr_die:                         ; (V: longboss's $0E objects, f2130-f2356: (f - 2130) / 2, x - 1762, y - 431)
        db 0,0,16, 3,24,8, 6,-24&255,8, 9,44,12, 12,-44&255,12, 17,8,-4&255, 20,-8&255,-4&255, 25,16,-24&255
        db 28,-16&255,-24&255, 33,0,16, 36,24,8, 39,-24&255,8, 42,44,12, 45,-44&255,12, 50,0,-32&255
        db 53,16,-40&255, 56,-16&255,-40&255, 61,8,-4&255, 64,-8&255,-4&255, 69,0,-48&255, 72,20,-56&255
        db 75,-20&255,-56&255, 80,16,-24&255, 83,-16&255,-24&255, 88,0,-64&255, 91,12,-68&255, 94,-12&255,-68&255
        db 97,28,-72&255, 100,-28&255,-72&255, 107,0,-32&255, 110,16,-40&255, 113,-16&255,-40&255
CR_DIE_N:  equ ($-cr_die)/3
cl_gone:                        ; the end 7 ticks after (stage_clear_go: no $16, no explosion; the end states from
        ld hl,(cn_dt)           ; 14 frames after it is gone, longboss f2378)
        inc hl
        ld (cn_dt),hl
        if V9K
        ld de,118+5             ; (nf6: the silence 123 ticks after its end in MAME's n5n, n5x, n5kr)
        else
        ld de,118+7
        endif
        or a
        sbc hl,de
        call z,cr_end
        jp cr_want

cn_turn:                        ; obj_16's turns: left to x < 1631, then right at 2.5 to x >= 1769, then 2.0 both ways
        ld hl,(cn_age)          ; (the pump on from its first return)
        dec hl
        ld a,h
        or l
        ret z                   ; (its first tick: none)
        ld a,(cn_st)
        dec a
        ld hl,(cn_x)
        jr nz,ct_r
        ld de,1631
        or a
        sbc hl,de
        ret nc
        ld a,2
        ld (cn_st),a
        jr ct_neg
ct_r:
        ld de,1769
        or a
        sbc hl,de
        ret c
        ld a,1
        ld (cn_st),a
        ld (cn_pump),a
        ld hl,-0200h
        ld (cn_vx),hl
        ret
ct_neg:
        ld hl,(cn_vx)
        call cr_negw
        ld (cn_vx),hl
        ret
cr_negw:                        ; HL = -HL
        xor a
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
        ret

cn_pivot:                       ; the ball's pivot: (x - 36 + vx's pixels, y - 102); none on its first tick (its own)
        ld a,(bl_age)
        or a
        ret z
        ld a,(cn_vx+1)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(cn_x)
        add hl,de
        ld de,-36
        add hl,de
        ld (bl_px),hl
        ld hl,CN_Y-102
        ld (bl_py),hl
        ret

cr_pump:                        ; crane_pump $A376 (the cab's +$39, +$3B, +$3C; the ball's speed, angle, radius)
        ld a,(cn_pump)
        or a
        ret z
        ld a,(bl_on)
        or a
        ret z
        ld a,(cn_39)
        or a
        jr nz,cp_back
        ld a,(bl_spd+1)         ; speed >= 0 and angle >= 64: a crossing out
        rla
        jr c,cp_rad
        ld a,(bl_ang+1)
        cp 64
        jr c,cp_rad
        ld a,(cn_3c)
        or a
        jr z,cp1
        ld hl,cn_3b
        inc (hl)
        ld a,(hl)
        cp 5
        jr c,cp1
        ld (hl),1
cp1:
        ld hl,(bl_spd)
        ld de,-0280h
        add hl,de
        jr nc,cp2               ; (speed < 2.5)
        ld hl,0200h
        ld (bl_spd),hl
        ld a,1
        ld (cn_3c),a
cp2:
        ld hl,(bl_spd)
        ld de,00C0h
        add hl,de
        ld (bl_spd),hl
        ld a,1
        ld (cn_39),a
        jr cp_rad
cp_back:
        ld a,(bl_spd+1)         ; speed < 0 and angle < 64: the swing back has crossed
        rla
        jr nc,cp_rad
        ld a,(bl_ang+1)
        cp 64
        jr nc,cp_rad
        xor a
        ld (cn_39),a
        ret
cp_rad:
        ld a,(bl_ang+1)         ; the radius, past 64 only, never on swing 1
        cp 64
        ret c
        ld a,(cn_3b)
        dec a
        ret z
        ld a,(cn_age)
        ld c,a
        ld hl,bl_r
        ld a,(bl_spd+1)
        rla
        jr c,cpr_in
        ld a,(hl)               ; out: + 8 to 136 on even ticks ($1B at 96)
        cp 136
        ret nc
        bit 0,c
        ret nz
        cp 96
        jr nz,cpr1
        ld a,01Bh
        call sfx
        ld hl,bl_r
cpr1:
        ld a,(hl)
        add a,8
        ld (hl),a
        ret
cpr_in:
        ld a,(hl)               ; back: - 8 to 88 on odd ticks
        cp 88
        ret z
        bit 0,c
        ret z
        sub 8
        ld (hl),a
        ret

bl_tick:                        ; obj_14: the speed toward 64 ($1C at each change of side), the angle, its place:
        ld a,(bl_on)            ; the pivot + radius x sin_cos (each word floor((r x T) / 256), the table at $A496)
        or a
        ret z
        ld hl,bl_age
        ld a,(hl)
        inc a
        jr z,bt0
        ld (hl),a
bt0:
        ld a,(bl_ang+1)
        cp 64
        ld hl,(bl_spd)
        ld de,0028h
        jr c,bt1
        ld de,-0028h
        add hl,de
        ld (bl_spd),hl
        ld a,(bl_side)
        bit 0,a
        jr nz,bt3
        ld a,1
        jr bt2
bt1:
        add hl,de
        ld (bl_spd),hl
        ld a,(bl_side)
        bit 1,a
        jr nz,bt3
        ld a,2
bt2:
        ld (bl_side),a
        ld a,01Ch
        call sfx
bt3:
        ld hl,(bl_ang)
        ld de,(bl_spd)
        add hl,de
        ld (bl_ang),hl
        ld a,h                  ; D6 = a or 128 - a
        cp 64
        jr c,bt4
        ld a,128
        sub h
bt4:
        ld c,a                  ; C = D6
        ld a,64
        sub c
        call bt_mul             ; HL = r x T[64 - D6]
        if V9K
        ld (bl_tx),de
        endif
        ld a,(bl_ang+1)
        cp 64
        jr c,bt5
        ld de,255               ; (negative: floor = -((p + 255) >> 8))
        add hl,de
        ld l,h
        ld h,0
        call cr_negw
        jr bt6
bt5:
        ld l,h
        ld h,0
bt6:
        ld de,(bl_px)
        add hl,de
        ld (bl_x),hl
        ld a,c
        call bt_mul             ; HL = r x T[D6]
        if V9K
        ld (bl_ty),de
        endif
        ld l,h
        ld h,0
        ld de,(bl_py)
        add hl,de
        ld (bl_y),hl
        ret
bt_mul:                         ; A = an index 0-64: HL = bl_r x cr_sin[A] (C kept)
        add a,a
        ld e,a
        ld d,0
        ld hl,cr_sin
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = T (0-256)
        ld a,(bl_r)
        ld hl,0
        ld b,8
btm1:
        add hl,hl
        rla
        jr nc,btm2
        add hl,de
btm2:
        djnz btm1
        ret

        if V9K
; --- (nf6) his shots on the cab (obj_step3 $4A40), its window (-16, -56, 16, 24): every one of a tick counts, until its end; his punch there
; (obj_step4 $54F2): once a punch, its spark, $0B, 4 of energy; not punching, the cab within his fist makes his next attack a punch; its touch
; (obj_step5 $560E), the boxes (-8, -72, 24, 24) and (24, -24, 40, 24): 4 of his energy, 32 px away, and 1 of its own. Its end in the shots'
; step leaves the other two to run
cn_hits:
        call cn_win
        ld c,1
cnh1:
        push bc
        ld hl,cn_2a
        call cs_one
        jr z,cnh7
        ld c,a                  ; (every shot of the tick is spent on it, one behind the shot that has killed it too: MAME n5ku, tick 4798)
        ld a,(cn_on)
        dec a
        ld a,c
        call z,cn_damage
cnh7:
        pop bc
        inc c
        ld a,c
        cp NSHOTS+1
        jr c,cnh1
        ld a,(r_aim)            ; (aiming up: no fist)
        or a
        jr z,cnh5
        call fist_box
        call cn_win
        call box_hit
        ld b,a
        ld a,(r_f236)
        bit 1,a
        jr z,cnh3
        ld a,(r_state)
        cp 2
        jr c,cnh4
cnh3:
        xor a                   ; not punching
        ld (VQ_PH),a
        ld a,b
        ld hl,close_any
        or (hl)
        ld (hl),a
        jr cnh5
cnh4:
        ld a,b
        or a
        jr z,cnh5
        ld hl,VQ_PH
        bit 0,(hl)
        jr nz,cnh5
        ld (hl),1
        call pk_set
        ld a,00Bh
        call sfx
        ld a,4
        call cn_damage
cnh5:
        ld hl,cn_cool
        call cn_free
        ret nz
        call robo_body
        ld hl,-8
        ld de,-72
        ld bc,24*256+24
        call cn_box
        call box_hit
        jr nz,cnh6
        ld hl,24
        ld de,-24
        ld bc,40*256+24
        call cn_box
        call box_hit
        ret z
cnh6:
        ld hl,(cn_x)
        ld de,cn_cool
        call cn_knock
        ld a,1
cn_damage:                      ; A = the loss (obj_damage $4BC8): its energy less it, its flash 2 ticks; at 0, and at every loss of that
        ld c,a                  ; tick after it: 2,500 points, dying (every bullet and grenade goes: cr_life's end)
        ld a,2
        ld (cn_fl),a
        ld a,(cn_hp)
        sub c
        jr nc,cdm1
        xor a
cdm1:
        ld (cn_hp),a
        ld (b_hp),a
        or a
        ret nz
        ld h,a
        ld l,a
        ld (cn_vx),hl
        ld (cn_dt),hl
        ld (cn_de),a
        ld a,2
        ld (cn_on),a
        ld de,02500h
        jp score_de

cn_win:                         ; bx_b: the cab's window
        ld hl,-16
        ld de,-56
        ld bc,16*256+24
        jp cn_box

cn_free:                        ; HL -> a part's 24 ticks: Z when it can touch him in this tick (not in his gun's draw, not while he is thrown:
        ld a,(r_seq)            ; those ticks do not count)
        and 3
        ret nz
        ld a,(r_state)
        sub 4
        jr nz,cnf1
        inc a
        ret
cnf1:
        ld a,(hl)
        or a
        ret z
        dec (hl)
        inc a                   ; (NZ: A was 1 to 24)
        ret

cn_knock:                       ; HL = the toucher's x, DE -> its 24 ticks: 4 of his energy ($599C: the cab's and the ball's), 32 px away from it
        ld a,24                 ; ($596E), unless a touch of this tick has asked already ($FFB3C7)
        ld (de),a
        ld a,4*DAMAGE_X
        call robo_loss
        ld a,(r_knock)
        or a
        ret nz
        ld (r_kfrom),hl
        ld a,32
        ld (r_knock),a
        ret

cs_one:                         ; C = one of his shots (1 to NSHOTS), HL -> the object's +$2A, bx_b its box: A, NZ = the loss by it, else Z.
        push hl                 ; Weapons 0 and 1 (1): the shot spent, $1D. Weapons 2 and 3 (4 and 12) go on and cost nothing in the next ticks
        push bc                 ; while no other shot passes it by: +$2A holds the last one's number, and every shot in the air that misses clears
        ld a,(cur_slot)         ; it (obj_step3)
        push af
        ld a,6
        ld (cur_slot),a
        ld a,c
        dec a
        add a,a
        add a,a
        add a,a
        ld c,a
        ld b,0
        ld ix,shots
        add ix,bc
        ld a,(ix+0)
        inc a
        jr z,cso0               ; (none in the air: +$2A stays)
        call w2_bit             ; (the port's own mark of a shot, by slots, stays off here)
        cpl
        and (hl)
        ld (hl),a
        ld b,1
        call sth1               ; (msx/enemies.asm shot_hit, for this shot alone)
        ld e,a
        pop af
        ld (cur_slot),a
        pop bc
        pop hl
        ld a,e
        or a
        jr nz,cso1
        ld (hl),a
        ret
cso0:
        pop af
        ld (cur_slot),a
        pop bc
        pop hl
        xor a
        ret
cso1:
        cp 1
        jr nz,cso2
        ld a,01Dh
        call sfx
        ld a,1
        or a
        ret
cso2:
        ld a,c
        cp (hl)
        jr nz,cso3
        xor a
        ret
cso3:
        ld (hl),a
        ld a,e
        or a
        ret
        else
; --- its hits (obj_step3-5), alive only: his shots at its window (-16, -56, 16, 24) (the ball stops shots, no damage),
; his punch there, its touch (-8, -72, 24, 24) and (24, -24, 40, 24) (his loss 1, the cab's 1), the ball's touch (his
; loss 4, knock-back 32); its flash, the ENEMY bar, 2,500 points at 0
cn_hits:
        ld hl,-16
        ld de,-56
        ld bc,16*256+24
        call cn_box
        call cn_shot
        jr z,ch_ball
        cp 4
        jr z,ch_w2
        cp 12
        jr z,ch_w2
        ld a,01Dh
        call sfx
        ld a,1
ch_w2:
        call cn_damage
        ld a,(cn_hp)
        or a
        ret z
ch_ball:
        ld a,(bl_on)            ; (the ball: a shot on it spent)
        or a
        jr z,ch_punch
        call bl_box
        call cn_shot
ch_punch:
        ld a,(r_f236)           ; his punch (obj_step4): $0B, a loss of 4, once a punch
        bit 1,a
        jr z,chp_no
        ld a,(r_state)
        cp 2
        jr nc,chp_no
        ld a,(r_aim)
        or a
        jr z,chp_no
        call fist_box
        ld hl,-16
        ld de,-56
        ld bc,16*256+24
        call cn_box
        call box_hit
        jr z,ch_touch
        ld a,(VQ_PH)
        or a
        jr nz,ch_touch
        inc a
        ld (VQ_PH),a
        ld a,00Bh
        call sfx
        ld a,4
        call cn_damage
        ld a,(cn_hp)
        or a
        ret z
        jr ch_touch
chp_no:
        xor a
        ld (VQ_PH),a
ch_touch:                       ; the touches: not in his gun's draw, his state 4 or 6
        ld a,(r_seq)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        cp 6
        ret z
        ld hl,cn_bcool
        ld a,(hl)
        or a
        jr z,cht0
        dec (hl)
        jr cht2
cht0:
        ld a,(bl_on)
        or a
        jr z,cht2
        call robo_body
        call bl_box
        call box_hit
        jr z,cht2
        ld a,24
        ld (cn_bcool),a
        ld a,4*DAMAGE_X
        call robo_loss
        ld hl,(bl_x)
        ld (r_kfrom),hl
        ld a,32
        ld (r_knock),a
cht2:
        ld a,(cn_cool)
        or a
        jr z,cht3
        dec a
        ld (cn_cool),a
        ret
cht3:
        call robo_body
        ld hl,-8
        ld de,-72
        ld bc,24*256+24
        call cn_box
        call box_hit
        jr nz,cht4
        call robo_body
        ld hl,24
        ld de,-24
        ld bc,40*256+24
        call cn_box
        call box_hit
        ret z
cht4:
        ld a,24
        ld (cn_cool),a
        ld a,DAMAGE_X
        call robo_loss
        ld hl,(cn_x)
        ld (r_kfrom),hl
        ld a,32                 ; (F8c2: 32, as longboss: each cab touch moves him 33 px over 17 ticks, f838-f872)
        ld (r_knock),a
        ld a,1
cn_damage:                      ; A = the loss: its energy less it, its flash 2 ticks (the bar reads b_hp); at 0:
        ld c,a                  ; 2,500 points, dying (crane_kill_op, proj_clear)
        ld a,(cn_hp)
        or a
        ret z
        sub c
        jr nc,cdm1
        xor a
cdm1:
        ld (cn_hp),a
        ld (b_hp),a
        ld a,2
        ld (cn_fl),a
        ld a,(cn_hp)
        or a
        ret nz
        ld a,2
        ld (cn_on),a
        ld hl,0
        ld (cn_vx),hl
        ld (cn_dt),hl
        xor a
        ld (cn_de),a
        ld (cn_fl),a
        ld hl,eb_tab            ; (proj_clear $2940 at energy 0: every enemy projectile and grenade goes)
        ld de,EB_LEN
        ld b,EB_N
cdm2:
        ld (hl),0
        add hl,de
        djnz cdm2
        call op_kill
        call cr_boom
        ld de,02500h
        jp score_de
        endif

op_kill:                        ; crane_kill_op $A580: obj_damage on the operator (his death as a shot's)
        ld a,(VR_BLK)
        or a
        ret z
        ld a,(VR_BLK+en_dead-en_on)
        or a
        ret nz
        ld hl,VR_BLK
        ld de,en_on
        ld bc,SL_LEN
        ldir
        ld a,(cur_slot)
        push af
        ld a,VR_SLOT
        ld (cur_slot),a
        ld a,99
        ld hl,en_damage
        call fx_keep
        pop af
        ld (cur_slot),a
        ld hl,en_on
        ld de,VR_BLK
        ld bc,SL_LEN
        ldir
        ret

        if V9K == 0
cn_shot:                        ; bx_b: his shots on it (weapon 2's once-through mark: slot "7"); A, flags as shot_hit
        ld a,(cur_slot)
        push af
        ld a,7
        ld (cur_slot),a
        call shot_hit
        pop bc
        push af
        ld a,b
        ld (cur_slot),a
        pop af
        ret
        endif
cn_box:                         ; HL = dx, DE = dy, B = half w, C = half h: bx_b at the cab's x, y
        push bc
        ld bc,(cn_x)
        add hl,bc
        ld (bx_b),hl
        ld hl,CN_Y
        add hl,de
        ld (bx_b+2),hl
        pop bc
cnb1:
        ld a,b
        ld (bx_b+4),a
        ld a,c
        ld (bx_b+5),a
        ret
bl_box:                         ; bx_b: the ball's (its frame's 26 x 30 about its place: I)
        ld hl,(bl_x)
        ld (bx_b),hl
        ld hl,(bl_y)
        ld (bx_b+2),hl
        if V9K
        ld bc,16*256+16         ; (nf6: $D64C and $D00A, (0, 0, 16, 16); MAME: every blow of the ball in nine fights)
        else
        ld bc,13*256+15
        endif
        jr cnb1

cr_end:                         ; the clear (stage_clear_go $99E6; msx/van.asm vu_end's): the clock stopped, the music,
        ld a,(ED_PH)            ; the jingle's sequence (msx/far2.asm x_ed_clr)
        cp 3
        ret z
        if V9K == 0
        ld hl,cr_e10+2*CR_NG    ; (F8c3) entry 10 the map's own again
        call cr_pal
        endif
        ld hl,eb_tab
        ld de,EB_LEN
        ld b,EB_N
cre1:
        ld (hl),0
        add hl,de
        djnz cre1
        ld a,3
        ld (ED_PH),a
        ld a,MQ_STOP
        ld (mus_q),a
        ld a,1
        call sfx
        xor a
        if V9K == 0             ; (nf6: ENEMY and its empty bar stay to the round's end, as in the arcade and on round 4)
        ld (b_on),a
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


; --- its picture: the one wanted now (the cab's x, its flash, the ball's x and line, the operator's pose) against the
; one the page shown has; a job when they differ and none runs (b6v's rule)
cr_want:
        if V9K                  ; (nf2) none in the V9990 edition: its picture is page 0's (msx/v9k/v9boss5r.asm), from the crane's block VN
        ret
        endif
        ld a,(ex_job)
        or a
        ret nz
        ld a,(vf_on)
        or a
        ret z
        ld hl,0                 ; the cab (none once gone)
        ld a,(cn_on)
        cp 3
        jr z,cw1
        ld hl,(cn_x)
cw1:
        ld (cj_p),hl
        ld a,(cn_fl)
        or a
        jr z,cw2
        ld a,1
cw2:
        ld (cj_p+2),a
        ld hl,0                 ; the ball (none before its box is in the band: its first tick's y 271)
        ld a,(bl_on)
        or a
        jr z,cw3
        ld hl,(bl_y)
        ld de,-256+BALL_T
        add hl,de
        ld a,h
        or a
        jr nz,cw3b
        ld a,l
        cp BAND_YA
        jr c,cw3b
        ld hl,(bl_y)
        ld a,l
        sub 256&255
        ld (cj_p+5),a
        ld hl,(bl_x)
        jr cw3
cw3b:
        ld hl,0
cw3:
        ld (cj_p+3),hl
        ld ix,VR_BLK            ; the operator's pose
        call vr_pose
        ld (cj_p+6),a
        ld hl,ch_j              ; (F8c5) the chain: the pivot's page x, the angle, the radius (0s with no ball)
        ld a,(cj_p+3)
        ld b,a
        ld a,(cj_p+4)
        or b
        jr z,cw3c
        ld a,(bl_px)
        sub (CAM_PX+CH_PX)&255
        ld (hl),a
        inc hl
        ld a,(bl_ang+1)
        ld (hl),a
        inc hl
        ld a,(bl_r)
        jr cw3d
cw3c:
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
cw3d:
        ld (hl),a
        ld a,(d_page)           ; against the page shown's
        call cd_rec
        ld de,cj_p
        ld b,CD_N
        call cw4
        jr nz,cw_go
        ld a,(d_page)           ; (F8c5) and the chain's
        call ch_rec
        ld de,ch_j
        ld b,3
        call cw4
        jr nz,cw_go
        ret
cw4:                            ; NZ: the B bytes at DE and HL differ
        ld a,(de)
        cp (hl)
        ret nz
        inc hl
        inc de
        djnz cw4
        ret
cw_go:
        call cr_union
        ld a,(vj_uw)
        or a
        jr z,cw_none
        call cr_list
        ld hl,vj_ux             ; the rectangle the other objects' copies onto the hidden page keep out of
        ld de,vf_ux
        ld bc,4
        ldir
        xor a
        ld (vj_s),a
        inc a
        ld (vf_job),a
        ld (ex_job),a
        ret
cw_none:                        ; (nothing in view on either page)
        xor a
        call cw_set
        ld a,1
cw_set:                         ; A = a page: its picture the job's (F8c5: its chain's too)
        push af
        call cd_rec
        ex de,hl
        ld hl,cj_p
        ld bc,CD_N
        ldir
        pop af
        call ch_rec
        ex de,hl
        ld hl,ch_j
        ld bc,3
        ldir
        ret
cd_rec:                         ; A = a page: HL -> its picture's record
        ld hl,cd_0
        or a
        ret z
        ld hl,cd_1
        ret
ch_rec:                         ; (F8c5) A = a page: HL -> its chain's record
        ld hl,ch_0
        or a
        ret z
        ld hl,ch_1
        ret

cr_union:                       ; the cab's rectangle (its boxes on both pages and the new one: x CAB_L to CAB_R from
        call ur_none            ; its x, lines CAB_T-CAB_B), the ball's (BALL_L-BALL_R, BALL_T-BALL_B from its place),
        ld hl,cd_0              ; each clipped to the page and even; then the bounding one
        call ur_cab
        ld hl,cd_1
        call ur_cab
        ld hl,cj_p
        call ur_cab
        ld hl,cu_x
        call ur_put
        call ur_none
        ld hl,cd_0
        call ur_ball
        ld hl,cd_1
        call ur_ball
        ld hl,cj_p
        call ur_ball
        ld hl,bu_x
        call ur_put
        call ur_none            ; the bounding one
        ld a,(cu_w)
        or a
        jr z,cun1
        ld hl,cu_x
        call ur_rect
cun1:
        ld a,(bu_w)
        or a
        jr z,cun2
        ld hl,bu_x
        call ur_rect
cun2:
        ld hl,vj_ux
ur_put:                         ; HL -> a rectangle (x, w, y, h): the union made (none: w and h 0)
        ld a,(ur_x0)
        inc a
        jr nz,urp1
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        ret
urp1:
        dec a
        and 0FEh
        ld (hl),a
        ld c,a
        ld a,(ur_x1)
        or 1
        inc a                   ; (past the right, even; 0: 256, never reached: the crane's union is under 240)
        sub c
        inc hl
        ld (hl),a
        inc hl
        ld a,(ur_y0)
        ld (hl),a
        ld c,a
        ld a,(ur_y1)
        sub c
        inc a
        inc hl
        ld (hl),a
        ret
ur_none:
        ld a,0FFh
        ld (ur_x0),a
        ret
ur_rect:                        ; HL -> a rectangle (x, w, y, h; w > 0): into the union
        ld b,(hl)
        inc hl
        ld a,(hl)
        add a,b
        dec a
        ld c,a
        inc hl
        ld d,(hl)
        inc hl
        ld a,(hl)
        add a,d
        dec a
        ld e,a
        jr ur_add
ur_cab:                         ; HL -> a picture's record: its cab's box into the union
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,d
        or e
        ret z
        ex de,hl
        ld de,CAB_L-CAM_PX
        ld c,CAB_R-CAB_L
        call ur_xs
        ret c
        ld d,CN_PY+CAB_T
        ld e,CN_PY+CAB_B
        jr ur_add
ur_ball:                        ; HL -> a picture's record: its ball's box into the union
        inc hl
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        or e
        ret z
        ld a,(hl)
        push af
        ex de,hl
        ld de,BALL_L-CAM_PX
        ld c,BALL_R-BALL_L
        call ur_xs
        pop hl
        ret c
        ld a,h
        add a,BALL_T
        ld d,a
        ld a,h
        add a,BALL_B
        ld e,a
ur_add:                         ; B, C = x0, x1; D, E = y0, y1 (inclusive): into the union
        ld hl,ur_x0
        ld a,(hl)
        inc a
        jr nz,ua1
        ld (hl),b
        inc hl
        ld (hl),c
        inc hl
        ld (hl),d
        inc hl
        ld (hl),e
        ret
ua1:
        ld a,b
        cp (hl)
        jr nc,ua2
        ld (hl),b
ua2:
        inc hl
        ld a,(hl)
        cp c
        jr nc,ua3
        ld (hl),c
ua3:
        inc hl
        ld a,d
        cp (hl)
        jr nc,ua4
        ld (hl),d
ua4:
        inc hl
        ld a,(hl)
        cp e
        ret nc
        ld (hl),e
        ret
ur_xs:                          ; HL = a world x, DE = its box's left from it less CAM_PX, C = its width: B, C = its
        add hl,de               ; columns clipped to 0-255 (inclusive); C: none in the page
        ld a,c
        ld e,a
        ld d,0
        ex de,hl
        add hl,de               ; HL = past its right, DE = its left
        dec hl                  ; (its last)
        bit 7,h
        scf
        ret nz                  ; (its last left of the page)
        ld a,h
        or a
        jr z,uxs1
        ld hl,255
uxs1:
        ld c,l
        bit 7,d
        jr z,uxs2
        ld de,0
uxs2:
        ld a,d
        or a
        scf
        ret nz                  ; (its left past the page)
        ld b,e
        or a
        ret

cr_list:                        ; the pieces of the job's picture, bottom to top: (row, page x, page line, op)
        ld ix,vj_l
        ld b,0
        ld hl,(cj_p)            ; the cab's pieces (TIMP; flashing, TNOT then TOR: every pixel 15)
        ld a,h
        or l
        jr z,cl_op
        ld de,-CAM_PX
        add hl,de
        ld e,CN_PY
        ld c,CP_CAB
cl_c1:
        ld a,(cj_p+2)
        or a
        ld a,098h
        jr z,cl_c2
        ld a,09Ch
        call cl_put
        ld a,09Ah
cl_c2:
        call cl_put
        inc c
        ld a,c
        cp CP_CAB+CN_CAB
        jr c,cl_c1
        ld a,(cj_p+6)           ; the operator (his pixels the cab leaves visible), never flashing
        or a
        jr z,cl_op
        add a,CP_OP-1
        ld c,a
        ld de,OP_DX
        add hl,de
        ld a,CN_PY+OP_DY
        ld e,a
        ld a,098h
        call cl_put
cl_op:
        ld hl,(cj_p+3)          ; the ball over them
        ld a,h
        or l
        jr z,cl_end
        ld de,-CAM_PX
        add hl,de
        ld a,(cj_p+5)
        ld e,a
        ld c,CP_BALL
        ld a,098h
        call cl_put
cl_end:
        ld a,b
        ld (vj_n),a
        xor a
        ld (vj_k),a
        ret
cl_put:                         ; C = a row, HL = its object's page x, E = its page line, A = the op: one entry
        ld (ix+0),c
        ld (ix+1),l
        ld (ix+2),h
        ld (ix+3),e
        ld (ix+4),a
        inc ix
        inc ix
        inc ix
        inc ix
        inc ix
        inc b
        ret

; --- its job's steps (bb_call from msx/ed209.asm x_ed_feed, A = ex_job; the VDP idle): 1 the two rectangles' background
; from page 2; 2 the pieces, one a call; 3 the sync, the grenades, item D's, the flip (from feed_step); 20 on: the set-up
x_vb_feed:
        cp 3
        jr c,xvf1
        ld hl,2                 ; (bb_call's caller's return on the stack: the pump's, pmp_fed, or feed_step's)
        add hl,sp
        ld e,(hl)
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
        dec a
        jp z,vf3
        ret                     ; (F8c5: 4, the flip waits for the chain's rows, x_ch)
vf1:                            ; HMMM a rectangle's background (page 2's band: the page line + 510) -> the hidden page,
        ld a,(vf_win)           ; once the last flip is shown: the cab's, then the ball's
        or a
        ret nz
        ld a,(ch_fs)            ; (F8c5) the flip made in x_ch: shown once show_set has taken it (spr_set
        or a                    ; changed) and its VBL has passed (show_pending 0)
        jr z,vf1w
        and 1
        ld hl,spr_set
        cp (hl)
        ret z
        ld a,(show_pending)
        or a
        ret nz
        ld (ch_fs),a
vf1w:
        ld hl,vj_s
        ld a,(hl)
        inc (hl)
        or a
        ld hl,cu_x
        jr z,vf1a
        ld a,2
        ld (ex_job),a
        ld hl,bu_x
vf1a:
        ld a,(hl)               ; (x, w, y, h)
        ld (cmd_p),a
        ld (cmd_p+4),a
        inc hl
        ld a,(hl)
        or a
        ret z                   ; (none)
        ld (cmd_p+8),a
        inc hl
        ld a,(hl)
        ld (cmd_p+6),a
        sub 2
        ld (cmd_p+2),a          ; (SY: 512 + line - 2 = the line + 510)
        inc hl
        ld a,(hl)
        ld (cmd_p+10),a
        ld a,2
        ld (cmd_p+3),a
        call vf_hp
        ld (cmd_p+7),a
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
vf2:                            ; a piece: LMMM from its place onto the hidden page, cut to the page's columns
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
        ld e,a
        add a,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld ix,vj_l
        add ix,de
        ld a,(ix+0)             ; crane_tab's row: 9 bytes (ofs, x, line, w, h, dx, dy)
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ld de,crane_tab+2
        add hl,de
        ld a,(hl)               ; SX
        ld (cmd_p),a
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
        ld a,(hl)               ; its page x: the entry's + dx
        ld e,a
        rla
        sbc a,a
        ld d,a
        inc hl
        ld a,(hl)               ; its page line: the entry's + dy
        add a,(ix+3)
        ld (cmd_p+6),a
        ld l,(ix+1)
        ld h,(ix+2)
        add hl,de               ; HL = its page x
        bit 7,h
        jr z,vf2c
        ld a,l                  ; (left of the page: cut its first -x columns)
        neg
        ld c,a
        ld a,h
        inc a
        jp nz,vf2               ; (wholly left)
        ld a,(cmd_p+8)
        sub c
        jp c,vf2
        jp z,vf2
        ld (cmd_p+8),a
        ld a,(cmd_p)
        add a,c
        ld (cmd_p),a
        ld hl,0
vf2c:
        ld a,h                  ; (past the page's right: none)
        or a
        jp nz,vf2
        ld a,l
        ld (cmd_p+4),a
        ld a,(cmd_p+8)          ; past the page's right: cut
        add a,l
        jr nc,vf2e
        jr z,vf2e
        ld a,l
        neg
        ld (cmd_p+8),a
vf2e:
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        call vf_hp
        ld (cmd_p+7),a
        ld a,(ix+4)
        ld (cmd_p+14),a
        jp vn_go

; (b6v) step 3, from feed_step: the rectangles left out of the hidden page copied from the page shown, outside the job's
; two; the grenades over the bounding one there; item D's projectiles fixed in each of the two (msx/pvdp.asm x_pv_fix);
; then the flip
vf3:
        ld a,(ch_pic)           ; (F8c6) only between a logic tick and the next picture's mk_xy, and with item D's
        or a                    ; job of the picture shown done (pv_due bit 0): no D job then comes between vf3 and
        ret nz                  ; the flip (x_ch). One did (t169, the Expert's fight): its bullet's box, repaired
        ld a,(pv_due)           ; by vf3_d on the hidden page with its cache taken there, was restored on the page
        and 011h                ; shown from that cache (the cab's pixels: a 6 x 7 block), its copies onto the
        ret nz                  ; hidden page left out (VF_DL: vf3 again at each flip, the picture held 15 ticks)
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
        ld hl,cu_x
        call vf3_d
        ld hl,bu_x
        call vf3_d
        pop iy
        ld a,(vf_dn)            ; (F8c5) the flip is x_ch's, with the chain's rows of the picture flipped to
        ld (ch_dn),a            ; (the left-out rectangles now: more by then, and vf3 runs again)
        ld a,4
        ld (ex_job),a
        ret
vf3_d:                          ; HL -> a rectangle (x, w, y, h): item D's boxes there repaired (msx/van.asm vf3's)
        inc hl
        ld a,(hl)
        dec hl
        or a
        ret z
        push hl
        ld a,(hl)               ; last_cmd: HMMM the rectangle of the hidden page onto itself (never issued)
        ld (last_cmd),a
        ld (last_cmd+4),a
        inc hl
        ld a,(hl)
        ld (last_cmd+8),a
        inc hl
        ld a,(hl)
        ld (last_cmd+2),a
        ld (last_cmd+6),a
        inc hl
        ld a,(hl)
        ld (last_cmd+10),a
        pop hl
        call vf_hp
        ld (last_cmd+3),a
        ld (last_cmd+7),a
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
        ret nc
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
        jp vdp_wait

vf_sync:                        ; each rectangle of VF_DL, less the job's two: HMMM the page shown -> the hidden page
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

vs_rect:
        ld a,(cu_w)              ; (none: the whole rectangle)
        or a
        jp z,vsa_part
                        ; B, C, D, E: a rectangle less the job's: its parts above, below, left and right
        ld a,(cu_y)
        ld h,a                  ; H = uy
        ld a,d                  ; above: y0 .. min(y1, uy - 1)
        cp h
        jr nc,vsa1
        push de
        ld a,h
        dec a
        cp e
        jr nc,vsa0
        ld e,a
vsa0:
        call vsa_part
        pop de
vsa1:
        ld a,(cu_h)            ; below: max(y0, uy + uh) .. y1
        add a,h
        ld l,a                  ; L = uy + uh
        ld a,e
        cp l
        jr c,vsa2
        push de
        ld a,d
        cp l
        jr nc,vsa1a
        ld d,l
vsa1a:
        call vsa_part
        pop de
vsa2:                           ; within the job's lines: max(y0, uy) .. min(y1, uy + uh - 1)
        ld a,d
        cp h
        jr nc,vsa3
        ld d,h
vsa3:
        ld a,l
        dec a
        cp e
        jr nc,vsa4
        ld e,a
vsa4:
        ld a,e
        cp d
        ret c
        ld a,(cu_x)            ; left: x0 .. min(x1, ux - 1)
        ld h,a
        ld a,b
        cp h
        jr nc,vsa5
        push bc
        ld a,h
        dec a
        cp c
        jr nc,vsa4a
        ld c,a
vsa4a:
        call vsa_part
        pop bc
vsa5:
        ld a,(cu_w)            ; right: max(x0, ux + uw) .. x1 (none when the job's reaches the page's end)
        add a,h
        ret c
        ld h,a
        ld a,c
        cp h
        ret c
        ld a,b
        cp h
        jr nc,vsa_part
        ld b,h
vsa_part:                       ; (the cab's rectangle's parts) less the ball's; BC, DE, HL kept
        ld a,c
        cp b
        ret c
        ld a,e
        cp d
        ret c
        push bc
        push de
        push hl
        call vs_rectb
        pop hl
        pop de
        pop bc
        ret

vs_rectb:
        ld a,(bu_w)              ; (none: the whole rectangle)
        or a
        jp z,vs_part
                        ; B, C, D, E: a rectangle less the job's: its parts above, below, left and right
        ld a,(bu_y)
        ld h,a                  ; H = uy
        ld a,d                  ; above: y0 .. min(y1, uy - 1)
        cp h
        jr nc,vsb1
        push de
        ld a,h
        dec a
        cp e
        jr nc,vsb0
        ld e,a
vsb0:
        call vs_part
        pop de
vsb1:
        ld a,(bu_h)            ; below: max(y0, uy + uh) .. y1
        add a,h
        ld l,a                  ; L = uy + uh
        ld a,e
        cp l
        jr c,vsb2
        push de
        ld a,d
        cp l
        jr nc,vsb1a
        ld d,l
vsb1a:
        call vs_part
        pop de
vsb2:                           ; within the job's lines: max(y0, uy) .. min(y1, uy + uh - 1)
        ld a,d
        cp h
        jr nc,vsb3
        ld d,h
vsb3:
        ld a,l
        dec a
        cp e
        jr nc,vsb4
        ld e,a
vsb4:
        ld a,e
        cp d
        ret c
        ld a,(bu_x)            ; left: x0 .. min(x1, ux - 1)
        ld h,a
        ld a,b
        cp h
        jr nc,vsb5
        push bc
        ld a,h
        dec a
        cp c
        jr nc,vsb4a
        ld c,a
vsb4a:
        call vs_part
        pop bc
vsb5:
        ld a,(bu_w)            ; right: max(x0, ux + uw) .. x1 (none when the job's reaches the page's end)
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


cr_pal:                         ; (F8c3) HL -> entry 10 under each grade (crane_tab.inc cr_e10): into PAL_RAM's grades
        ld de,PAL_RAM+20        ; (the VBL writes entries 8-15 from pal_base each frame; entry 10 has no pixel in the
        ld a,CR_NG              ; boss view: 420 during the fight, the main thread's choice for the cab)
cpa1:
        ldi
        ldi
        ex de,hl
        ld bc,30
        add hl,bc
        ex de,hl
        dec a
        jr nz,cpa1
        ret
vn_fp:                          ; A = the set-up's free page (its lines' high byte) before the two pages: the
        ld a,(is9958)           ; V9958's ring half not shown (F8c3: the camera stops at 1280, so the ring shows
        or a                    ; page 1 from x 0, R#26 32: the half free is page 0; map 2's van at 1024 had 1),
        jr z,vf_hp              ; the V9938's page not shown
        ld a,(cam_x+1)
        cpl
        and 1
        ret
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
        if V9K                  ; (jy2) the V9990 edition leaves CRN3 out: all loaded at once, nothing into the V9958
        ld a,3
        ld (VQ_SET),a
        scf
        ret
        else
        ld a,(VQ_PC)            ; the caller (8 a call, about); C: none left
        cp CRN_N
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
        ld de,crane_tab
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
        push hl                 ; the bank: CRN3_BANK + HL / 8192
        ld a,h
        rlca
        rlca
        rlca
        and 7
        add a,CRN3_BANK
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
        endif



vq_job:                         ; A = ex_job, 20 on: the set-up's steps (20 the band's tiles, 21 its copy, 22 the pages)
        cp 21
        jp c,vq_tile
        jp z,vq_home
vq_pages:                       ; (22) the page shown onto the other one (the play field's lines), then the two pages
        ld a,(is9958)           ; on: the V9958's ring half shown (F8c3: page 1 at the camera's 1280, R#26 32;
        or a                    ; msx/van.asm's took page 0, its camera at 1024) at d_base the camera's x
        jr z,vqp1
        ld hl,(cam_x)
        ld (d_base),hl
        ld a,h
        and 1
        ld (d_page),a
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
        ld a,(cam_y)            ; (the view's first page line: map 3's view is the arcade's lines 48-247, st_viewy)
        ld hl,st_viewy
        add a,(hl)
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
        ld hl,cd_0              ; (no picture on either page)
        ld b,2*CD_N
vqp2:
        ld (hl),0
        inc hl
        djnz vqp2
        xor a
        ld (vf_job),a
        ld (vf_dn),a
        ld (ex_job),a
        inc a
        ld (vf_on),a            ; (from this command on, every copy onto both pages)
        ld hl,cr_e10            ; (F8c3) entry 10 the fight's (420) from the cab's first picture
        call cr_pal
        ld a,4
        ld (VQ_SET),a
        jp vn_go
vq_home:                        ; (21) HMMM FP's band (page lines BAND_Y0-BAND_Y1, x 0-255) -> page 2's lines + 510; the
        call vn_fp              ; pieces' lines next (they take x 0-BAND_X0 of the lines before BAND_YA: the cab's
        ld (cmd_p+3),a          ; boxes never reach them)
        ld a,BAND_Y0
        ld (cmd_p+2),a
        ld hl,BAND_HY
        ld (cmd_p+6),hl
        ld a,BAND_Y1-BAND_Y0+1
        ld (cmd_p+10),a
        xor a
        ld (cmd_p),a
        ld (cmd_p+1),a
        ld (cmd_p+4),a
        ld (cmd_p+5),a
        ld (cmd_p+8),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld (ex_job),a
        ld (VQ_PC),a
        ld (VQ_PL),a
        inc a
        ld (cmd_p+9),a          ; (NX 256)
        ld a,2
        ld (VQ_SET),a
        ld a,0D0h
        ld (cmd_p+14),a
        jp vn_go

vq_tile:                        ; (ex_job 20) the background's next cell: its part of FP's band from the tile cache
        ld a,(VQ_R)             ; (tc_get loads it when no slot holds it: the VDP is idle here)
        cp CR_R1+1
        jr c,vqt1
        xor a                   ; (all copied: its copy into page 2 next, once the street actor's home is free)
        ld (ex_job),a
        inc a
        ld (VQ_SET),a
        ret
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
        ld a,(VQ_C)             ; DX = its page x: 16 (c - CR_C0)
        sub CR_C0
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p+4),a
        ld a,16
        ld (cmd_p+8),a          ; NX
        ld a,(VQ_R)             ; DY = 16 r, the band's lines only
        rlca
        rlca
        rlca
        rlca
        and 0F0h
        ld c,a                  ; C = its first line
        ld b,16
        cp BAND_Y0
        jr nc,vqt3
        ld a,BAND_Y0            ; (the top row: from BAND_Y0)
        sub c
        ld e,a
        ld a,(cmd_p+2)
        add a,e
        ld (cmd_p+2),a
        ld a,16
        sub e
        ld b,a
        ld c,BAND_Y0
vqt3:
        ld a,c                  ; (the bottom row: to BAND_Y1)
        add a,b
        cp BAND_Y1+2
        jr c,vqt4
        ld a,BAND_Y1+1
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
        cp CR_C0+16
        jr c,vqt5
        ld (hl),CR_C0
        ld hl,VQ_R
        inc (hl)
vqt5:
        ld hl,cmd_p
        jp vdp_cmd_go

; --- (F8c5) the chain (draw_14 $A13E): a link every 8 px from the ball's pivot while d < r - 8, at the pivot +
; (floor(sin d / 256), floor(cos d / 256)) (sin_cos $A456 from the ball's angle, as bt's place), cell $424: one
; sprite a link (its 8 x 9 mask, tools/msxcrane.py ch_link, at LINK_L, LINK_T from its place; pattern slot
; MK_SLOT + 1, the ITEM marker's $166, never shown from T + 63) in the ITEM marker's rows: the table's last, behind
; every sprite, so the VDP leaves a link out, on the line that is over 8 only, before any other sprite (the links are
; 6-8 lines apart: two a line at most, V on longboss's 709 ticks). The links are those of the picture the page shown
; holds (ch_0, ch_1), so they move in the same picture as the ball: the job's flip is made here (x_ch from
; msx/robosprites.asm's mk_xy), before show_set takes d_page into nx_a, and the VBL that shows the sprite set
; shows the page (vf3 only readies it, ex_job 4). x_ch: A 0F0h (mk_xy) the flip and the rows, mk_n; A 0F1h (mk_col,
; E the set being written) the link's pattern, the rows and their colour rows into that set.
CH_PY:     equ CN_Y-102         ; the pivot's y (obj_16: the cab's y - 102)
ch_bx:     equ VN+170           ; word: the first link's sprite x on the plane
ch_ax:     equ VN+172           ; words: sin d, cos d (d = 8 k), their steps (8 sin, 8 cos)
ch_ay:     equ VN+174
ch_sx:     equ VN+176
ch_sy:     equ VN+178
ch_nl:     equ VN+180           ; the links still to place
ch_ng:     equ VN+181           ; FFh: the angle past 64 (x to the left)
ch_room:   equ VN+182           ; the rows that fit in the table
        if (ch_pic >= VN_PS) | (VN_MON >= ch_bx) | (ch_room >= ch_pic)
        error "msx/crane.asm: the chain's work past VN+169-199"
        endif

x_ch:                           ; (A 0F0h mk_xy's, 0F1h mk_col's, 0F2h robo_sprites rs_room's; else a ret:
        cp 0F1h                 ; msx/enemies.asm en_step's van_wo, never taken since GUN3 keeps VN_WO 0 on map 3)
        jp z,ch_col
        cp 0F2h
        jr z,ch_give
        cp 0F0h
        ret nz
        ld a,1                  ; (F8c6) from here to the next logic tick, item D's job of this picture to come:
        ld (ch_pic),a           ; no vf3 (its repair of D's boxes on the hidden page holds only up to the flip)
        push ix
        push iy
        call ch_flip
        call ch_rows
        pop iy
        pop ix
        ret

ch_flip:                        ; the job's picture ready (ex_job 4): the flip, unless more was left out of the hidden
        ld a,(ex_job)           ; page since vf3 or item D's or a play-field object's job is due (vf3 again)
        cp 4
        ret nz
        ld a,(vf_dn)
        ld hl,ch_dn
        cp (hl)
        jr nz,xcf_re
        ld a,(pv_due)
        and 010h
        jr nz,xcf_re
        ld a,(fo_busy)
        or a
        jr nz,xcf_re
        call vf_hp              ; the hidden page's picture is the job's; d_page goes to nx_a with show_set
        push af
        call cw_set
        pop af
        ld (d_page),a
        ld a,(spr_set)          ; (vf1 waits till it is shown)
        or 080h
        ld (ch_fs),a
        ld a,1                  ; (the window to the VBL, as vf3's was)
        ld (vf_win),a
        xor a
        ld (vf_dn),a
        ld (ex_job),a
        jp cr_want              ; (the next picture at once when it has changed since)
xcf_re:
        ld a,3
        ld (ex_job),a
        ret

ch_give:                        ; (GUN3b; msx/robosprites.asm rs_room, b_room just set from mk_n) characters first:
        ld a,(ED_PH)            ; when the enemies' rows pass b_room, the chain's last links give their planes to
        cp 2                    ; them (from T + 63, where mk_n is the links' count). GUN3's t3366: composition 180's
        ret c                   ; 16 rows, a gunman's 7, 10 links: his boots' cell had no plane. Not with a split
        ld a,(SW_SV)            ; planned (its room is SB_ROWS', not the 32's)
        or a
        ret nz
        ld a,(n_en)
        ld hl,b_room
        sub (hl)                ; A = the rows that do not fit
        ret c
        ret z
        ld hl,mk_n
        cp (hl)
        jr c,chg1
        ld a,(hl)               ; (the links' count at most)
chg1:
        ld c,a
        ld a,(hl)
        sub c
        ld (hl),a               ; mk_n less them (the model takes the first mk_n: tools/checkframe.py)
        ld hl,b_room
        ld a,(hl)
        add a,c
        ld (hl),a
        ret

ch_rows:                        ; mk_n = the links' sprites, their rows at CH_ROWS (the page shown's chain)
        xor a
        ld (mk_n),a
        ld a,(d_page)
        call cd_rec
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        or (hl)
        ret z                   ; (no ball, no chain)
        ld a,(d_page)
        call ch_rec
        push hl
        ld e,(hl)
        ld d,0
        ld hl,CAM_PX+CH_PX+LINK_L-WORLD_X0
        add hl,de
        ld de,(spr_base)
        or a
        sbc hl,de
        ld (ch_bx),hl
        pop hl
        inc hl
        ld b,(hl)               ; B = the angle
        inc hl
        ld a,(hl)
        rrca
        rrca
        rrca
        and 01Fh
        dec a
        ld (ch_nl),a            ; r / 8 - 1 links (r a multiple of 8)
        ld a,b
        cp 64
        jr c,xcr1
        ld a,128
        sub b
xcr1:
        ld c,a                  ; C = D6
        ld a,b
        sub 64
        sbc a,a
        cpl
        ld (ch_ng),a
        ld a,64
        sub c
        call ch_t8
        ld (ch_sx),hl
        ld a,c
        call ch_t8
        ld (ch_sy),hl
        ld hl,0
        ld (ch_ax),hl
        ld (ch_ay),hl
        ld a,32-SPR0            ; the room: the table's 32 less his rows, the shots', the bullets'
        ld hl,n_robo
        sub (hl)
        ld hl,n_sh
        sub (hl)
        ld hl,n_eb
        sub (hl)
        jr nc,xcr2
        xor a
xcr2:
        cp CH_MAX+1
        jr c,xcr2b
        ld a,CH_MAX
xcr2b:
        ld b,a
        ld a,(shk_y)            ; (a hostage's shake moves the marker's rows at mk_rows: 3 at most then)
        or a
        jr z,xcr2c
        ld a,b
        cp 4
        jr c,xcr2c
        ld b,3
xcr2c:
        ld a,b
        or a
        ret z
        ld (ch_room),a
        ld ix,CH_ROWS
xcr3:
        ld a,(ch_ng)
        or a
        ld hl,(ch_ax)
        jr z,xcr4
        ld de,255               ; (left: -floor(-(sin d) / 256) rounds up)
        add hl,de
        ld e,h
        ld d,0
        ld hl,(ch_bx)
        or a
        sbc hl,de
        jr xcr5
xcr4:
        ld e,h
        ld d,0
        ld hl,(ch_bx)
        add hl,de
xcr5:                           ; HL = its sprite x: -32..-1 with EC, off the plane across: none
        ld c,0
        ld a,h
        or a
        jr z,xcr6
        inc a
        jr nz,xcr_nx
        ld a,l
        cp 0E0h
        jr c,xcr_nx
        add a,32
        ld l,a
        ld c,080h
xcr6:
        ld a,(ch_ay+1)          ; its top's page line less 1 (216 a line up)
        add a,CH_PY-256+LINK_T-1
        cp 216
        jr nz,xcr7
        dec a
xcr7:
        ld (ix+0),a
        ld (ix+1),l
        ld (ix+2),4*MK_SLOT+4
        ld (ix+3),c
        inc ix
        inc ix
        inc ix
        inc ix
        ld hl,mk_n
        inc (hl)
        ld a,(ch_room)
        cp (hl)
        ret z
xcr_nx:
        ld hl,(ch_ax)
        ld de,(ch_sx)
        add hl,de
        ld (ch_ax),hl
        ld hl,(ch_ay)
        ld de,(ch_sy)
        add hl,de
        ld (ch_ay),hl
        ld hl,ch_nl
        dec (hl)
        jr nz,xcr3
        ret

ch_t8:                          ; A = an index 0-64: HL = 8 x cr_sin[A]
        add a,a
        ld e,a
        ld d,0
        ld hl,cr_sin
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        add hl,hl
        add hl,hl
        add hl,hl
        ret

ch_col:                         ; E = the set being written: the link's pattern (slot MK_SLOT + 1), the rows at
        push de                 ; mk_place, their colour rows (LINK_COL, EC)
        ld a,e
        or a
        ld hl,03000h+(MK_SLOT+1)*32
        jr z,xcc1
        ld hl,02000h+(MK_SLOT+1)*32
xcc1:
        ld a,7
        call vram_ati
        ld hl,ch_link
        ld b,9
xcc2:
        ld a,(hl)
        out (VDP_DATA),a
        inc hl
        djnz xcc2
        xor a
        ld b,32-9
xcc3:
        out (VDP_DATA),a
        djnz xcc3
        pop de
        push de
        ld a,(mk_place)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld a,e
        or a
        ld bc,02E00h            ; the attribute tables: 1EE00h, 1EA00h
        jr z,xcc4
        ld bc,02A00h
xcc4:
        add hl,bc
        ld a,7
        call vram_ati
        ld hl,CH_ROWS
        ld a,(mk_n)
        add a,a
        add a,a
        ld b,a
        ld c,VDP_DATA
        call outi_b
        pop de
        ld a,(mk_place)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,e
        or a
        ld bc,02C00h            ; the colour tables: 1EC00h, 1E800h
        jr z,xcc5
        ld bc,02800h
xcc5:
        add hl,bc
        ld a,7
        call vram_ati
        ld hl,CH_ROWS+3
        ld a,(mk_n)
        ld b,a
xcc6:
        ld a,(hl)
        or LINK_COL
        ld c,16
xcc7:
        out (VDP_DATA),a
        dec c
        jr nz,xcc7
        inc hl
        inc hl
        inc hl
        inc hl
        djnz xcc6
        ret
