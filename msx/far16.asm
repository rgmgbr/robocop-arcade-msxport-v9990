; msx/far16.asm: the sixteenth far bank (FAR16_BANK: tools/mkrom.py's sixteenth --far; map 4's leftovers, F7t3b), mapped
; at A000h while its code runs. Its jump table first, in msx/equ.inc's order (mkrom checks it). Its callers, through
; msx/isr.asm fx_far: msx/pvload_far.asm x_w2pv19 (FAR19) at the map's start, the screen off and the VDP idle; (F7t3c)
; msx/pressvdp.asm (FAR5) each tick of map 4 with no VDP job, and at each band of a press's job.
; Nothing here maps A000h; the code ends below B800h (the MSX Pico+ rule).
        include "main_labels.inc"
        org FAR_AT
j_pm_load16: jp x_pm_load       ; map 4's presses' pictures into page 3 (msx/pressvdp.asm)
j_pm_need16: jp x_pm_need16     ; (F7t3c) what a press wants: NZ, a job (msx/press16.asm)
j_pm_band16: jp pm_band         ; (F7t3c) the press's job's next band: C, one; NC, none left (msx/press16.asm)
j_pm_bmc16:  jp x_pm_bmc16      ; (F7t3e) a band into the crates' explosion's cache: C, cmd_p's LMMM set (msx/press16.asm)
j_pm_bmr16:  jp x_pm_bmr16      ; (F7t3e) the crates' explosion's job step back at a press's job's end (msx/press16.asm)
j_edt16:     jp x_edt16         ; (F7t3g) msx/ed209.asm x_ed_tick's first steps (below)
j_pm_bmo16:  jp x_pm_bmo16      ; (F7t3h) the explosion's picture over a press's band: C, cmd_p's LMMM set (msx/press16.asm)
j_bmq16:     jp x_bmq16         ; (F7t3h) msx/boom.asm bm_tick: may a request be taken now (below)
j_edv16:     jp ed_voice        ; (FIX49) msx/ed209.asm ed_fight's voice, moved here for FAR's room
j_gbm16:     jp x_gbm16         ; (MAG6) msx/gren.asm gj44-gj46: a grenade's union and the crates' explosion's box (below)
j_okl16:     jp x_ok_load       ; (S1c) msx/opl4/player.asm opl_init: the OKI's slots silent, its phrases into an OPL4's wave RAM
j_pwd16:     jp x_pw_det        ; (PW1) msx/opl4/player.asm opl_init: the OPL4's detection in attempts (msx/opl4/pwdet.asm)
j_pww16:     jp x_pw_tick       ; (PW1) msx/opl4/player.asm opl_tick: the watch of an OPL4 kept without its proof
        if (j_pwd16-pwd16) | (j_pww16-pww16)
        error "msx/far16.asm: j_pwd16 or j_pww16 is not msx/equ.inc's"
        endif
        if j_edv16-edv16
        error "msx/far16.asm: j_edv16 is not msx/equ.inc's edv16"
        endif
        if j_gbm16-gbm16
        error "msx/far16.asm: j_gbm16 is not msx/equ.inc's gbm16"
        endif
        if j_okl16-okl16
        error "msx/far16.asm: j_okl16 is not msx/equ.inc's okl16"
        endif
        include "press_ram.inc"
        include "gren_ram.inc"  ; (MAG6: the grenade job's union, gn_ux-gn_uh)
        include "press16.asm"

xet_end:                        ; (F7t3h, msx/gren.asm gtk_end's test) A = a slot: FEh when its bullet is no longer a
        push ix                 ; grenade in flight or rolling (IX, IY kept)
        push iy
        call xen0
        pop iy
        pop ix
        ret
xen0:
        ld iy,GNR
        or a
        jr z,xen1
        ld iy,GNR+6
xen1:
        ld a,(iy+0)
        cp EB_N
        ret nc
        ld ix,eb_tab
        ld de,EB_LEN
        or a
        jr z,xen3
xen2:
        add ix,de
        dec a
        jr nz,xen2
xen3:
        ld a,(ix+0)
        cp GR_FLY
        jr c,xen_end
        cp GR_ROLL+19
        jr nc,xen_end
        ld a,(ix+12)
        or a
        ret z
xen_end:
        ld (iy+0),0FEh
        ret
x_bmq16:                        ; (F7t3h, from msx/boom.asm bm_tick) NZ when no request may be taken now: the crate's
        ld a,(cr_jk)            ; cells not yet on the pages, a job under way, or a grenade's end pending (its slot FEh:
        or a                    ; the explosion's capture would take the grenade's last picture into its box). x_edt16's
        ret nz                  ; rule, which bm_tick's own start lacked: a grenade that landed in the tick's gn_tick
        ld a,(ED_PH+6)          ; and asked for its explosion had it taken in the same tick (F7t3g's 2-26 px at y 163
        or a                    ; on map 4, the grenade's picture under the explosion's)
        ret nz
        ld a,(GNR)
        cp 0FEh
        jr z,bq_no
        ld a,(GNR+6)
        cp 0FEh
        jr z,bq_no
        if M6_ON
        ld a,(st_map)           ; (M6S2h) map 6: the dome robots' region (RG6: their pictures and the bombs' bursts,
        cp 6                    ; msx/rbjob.inc sbr6) over the request's box (bm_tick's): it waits, as df_meet's
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        jr c,bq_ok
        else
        jr nz,bq_ok             ; LVD on map 5; and the robots' items wait for the explosion (dl_ob6)
        endif
        ld a,(RG6+5)
        or a
        jr z,bq_ok
        ld hl,(BM_Q0)
        ld a,h
        or l
        jr z,bq_ok
        ld de,BM_DX-WORLD_X0
        add hl,de
        res 0,l
        ex de,hl                ; DE = its map x
        ld hl,(RG6)
        ld a,(RG6+3)
        ld c,a
        ld b,0
        add hl,bc
        or a
        sbc hl,de               ; the region's right (past) - its left
        jr z,bq_ok
        bit 7,h
        jr nz,bq_ok
        ld hl,BM_W
        add hl,de
        ld bc,(RG6)
        or a
        sbc hl,bc               ; its right (past) - the region's left
        jr z,bq_ok
        bit 7,h
        jr nz,bq_ok
        ld a,(BM_Q0+2)          ; its line, the region's (modulo 256)
        add a,BM_DY
        ld c,a
        ld hl,RG6+2
        sub (hl)
        ld hl,RG6+4
        cp (hl)
        jr c,bq_no
        ld a,(RG6+2)
        sub c
        cp BM_H
        jr c,bq_no
bq_ok:
        endif
        xor a
        ret
bq_no:
        or a
        ret
x_edt16:                        ; (F7t3g, from msx/ed209.asm x_ed_tick, every map, every tick) a hostage's death's shake
        ld a,FAR18_BANK         ; (FIX49) map 1's slot mirror and a cut gunman's redraw (msx/omirror.asm x_omtk)
        ld hl,omtk18
        call fx_far
        ld hl,shk_t             ; counts its ticks (msx/cold_far.asm x_shk_sat, F5's b2); the round's first tick is
        ld a,(hl)               ; over: the objects, run once in it, wait for his gun's draw from the next (maps 2-7:
        or a                    ; msx/enemies.asm en_wait, msx/gameinit_far.asm robo_init)
        jr z,xet1
        dec (hl)
xet1:
        ld hl,st_step
        ld a,(hl)
        cp 3
        jr nz,xet2
        dec (hl)
xet2:                           ; then the crates' explosion before the grenades: ed_tick runs gn_tick before bm_tick,
        if V9K                  ; (TM3F: none in the V9990 edition, whose bm_tick takes a request and steps it alone,
        ret                     ; msx/boom.asm)
        endif
        ld a,(ED_PH)            ; and a grenade that moves takes each tick's free job, so while the bald thrower's
        or a                    ; grenades flew a grenade's own explosion (bm_reqc) waited unshown 126 ticks and more
        ret nz                  ; on map 1 (F7t3g's lab; F7t3f's kill lab on map 4: a step kept 200 ticks). (Its
        ld a,(ED_PH+1)          ; bytes are ED-209's once it comes; nothing before its pictures are in VRAM)
        or a
        ret z
        ld a,(ED_PH+6)          ; (ed_job)
        or a
        ret nz
        ld a,(ED_PH+2)          ; (bm_on)
        or a
        jr nz,xet_st
        xor a                   ; (F7t3h) each slot whose bullet is no longer a grenade marked FEh now, as gn_tick's
        call xet_end            ; gtk_end does later in the tick: the bullet's end asked for its explosion in this
        ld a,1                  ; tick's eb_update, before gn_tick, and the request was taken here with the slot not
        call xet_end            ; yet FEh (the product's 2-31 px grenade remnants at y 163 on map 4, INT5, F7t3g)
        ld a,(GNR)              ; (a grenade's end first, its slot FEh: its cache not yet back on the pages; the
        cp 0FEh                 ; explosion's capture took the grenade's last picture into its box: 2-11 px on map 1,
        ret z                   ; F7t3g's lab)
        ld a,(GNR+6)
        cp 0FEh
        ret z
        ld hl,(BM_Q0)           ; (none: a request takes the job now, as bm_tick's own start; its first picture's tick
        ld a,h                  ; counted as bm_tick counts it, which runs again later in this tick)
        or l
        ret z
        ld a,FAR_BANK
        ld hl,bm_tickf
        call fx_far
        ld a,(ED_PH+2)
        cp 2
        ret nz
        ld hl,ED_PH+8           ; (bm_t)
        inc (hl)
        ret
xet_st:                         ; (a step: msx/press.asm bm_first, FAR12)
        ld a,FAR12_BANK
        ld hl,bmf12
        jp fx_far

x_pm_load:                      ; (map 4) tools/msxpress.py's presspic.inc at msx/equ.inc's PM_* places
        ld a,(st_map)
        cp 4
        if V9K                  ; (HW59) none into the V9958 (msx/magvdp.asm x_mv_load's reason)
        ret
        else
        ret nz
        endif
        ld hl,pm_plat
        ld de,PM_PY*128+PM_PX/2
        ld bc,32*256+20         ; (both halves: 32 rows of 20 bytes)
        call pml_rect
        ld de,PM_CY*128+PM_CX/2
        ld bc,23*256+8
        call pml_rect
        ld de,PM_OY*128+PM_OX/2 ; (three cells side by side: 16 rows of 24 bytes, from 3 x 16 rows of 8)
        ld b,3
pml1:
        push bc
        push de
        ld bc,16*256+8
        call pml_rect
        pop de
        ex de,hl
        ld bc,8
        add hl,bc
        ex de,hl
        pop bc
        djnz pml1
        ret
pml_rect:                       ; HL -> rows of C bytes, B rows, DE = the VRAM address (17 bits less its top: page
        push bc                 ;   3 is in its upper half): written row by row, 128 bytes apart
        push de
        ld a,d                  ; (A = the 16 KB block: page 3's lines are blocks 6-7)
        rlca
        rlca
        and 3
        add a,4
        ld b,a
        ld a,d
        and 03Fh
        ld d,a
        ex de,hl
        ld a,b
        call vram_ati           ; (HL = the address in the block)
        ex de,hl
        pop de
        pop bc
        push bc
        ld b,c
        ld c,VDP_DATA
        otir
        pop bc
        push hl
        ld hl,128
        add hl,de
        ex de,hl
        pop hl
        djnz pml_rect
        ret
        include "presspic.inc"
        if (PM_PY/128-(PM_PY+31)/128) | (PM_CY/128-(PM_CY+22)/128) | (PM_OY/128-(PM_OY+15)/128)
        error "msx/far16.asm: a press picture crosses a 16 KB block"
        endif
        if pm_pend-pm_plat-(32*20+23*8+3*16*8)
        error "msx/far16.asm: presspic.inc's size is not PM_*'s"
        endif
        if $ > 0B800h
        error "msx/far16.asm: code at B800h on (the MSX Pico+ rule)"
        endif

; --- (FIX49) msx/ed209.asm's ed_voice, moved here for FAR's room: its voice ($B9DE's), every 16 ticks
ed_voice:
        ld hl,ed_vc
        inc (hl)
        ld a,(hl)
        and 15
        ret nz
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 15
        ld l,a                  ; L = the step
        ld a,(b_step)           ; the full cells: the first while any energy is left, the next ones
        ld c,a                  ; while a cell's worth is (B)
        ld b,0
        ld a,(tc_slot+15)      ; (ex_hp)
        or a
        jr z,zev3
        inc b
        sub c
        jr nc,zev1
        xor a
zev1:
        ld d,7
zev2:
        cp c
        jr c,zev3
        sub c
        inc b
        dec d
        jr nz,zev2
zev3:
        ld a,b
        cp 4
        jr c,zev4
        ld a,4
zev4:
        add a,a
        add a,a
        add a,a
        add a,a
        add a,l
        ld e,a
        ld d,0
        ld hl,ed_vtab
        add hl,de
        ld a,(hl)
        or a
        ret z
        jp sfx
ed_vtab:                        ; ($BA28's tables: 0, 1, 2, 3 full cells, then 4-8)
        db 043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h
        db 043h,0,0,043h,0,0,043h,0,0,043h,0,0,043h,0,0,0
        db 0,043h,0,0,0,0,043h,0,0,0,0,043h,0,0,0,0
        db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        db 0,044h,0,0,042h,0,0,0,0,0,04Eh,0,0,0,0,0


; (MAG6, from msx/gren.asm gj44-gj46) a grenade's job where its union meets the crates' explosion's box (msx/boom.asm:
; ED-209 not come, the explosion shown or being taken off, its picture bm_df on the pages, so its cache taken), the
; presses' pm_bmc way: E = 0 its cache into the scratch there (the background under its picture), 1 the scratch into
; its cache there (the grenades' pictures in it: its next pictures and its end keep them), 2 its picture on the pages
; over the scratch there (LMMM TIMP). C with cmd_p set, its command too; NC: none (no explosion, or no meet)
x_gbm16:
        ld a,(ED_PH)
        or a
        jp nz,gbm_no
        ld a,(ED_PH+2)          ; (bm_on 2 or 3)
        sub 2
        cp 2
        jp nc,gbm_no
        ld a,(ED_PH+9)          ; (bm_df 1-6)
        dec a
        cp 6
        jp nc,gbm_no
        ld d,a
        push de                 ; (D = bm_df - 1, E = the step)
        ld hl,(ED_PH+3)         ; the columns: the box's map x - the union's (within -128..127, else apart)
        ld de,(gn_ux)
        or a
        sbc hl,de
        ld a,l
        rla
        sbc a,a
        cp h
        jp nz,gbm_pop
        ld a,(gn_uw)
        ld b,a
        ld a,l
        ld c,BM_W
        call gbm_clip           ; (D: the first in the union, E: in the box, A: their columns)
        jp c,gbm_pop
        ld (cmd_p+8),a          ; NX
        ld a,d
        add a,GN_SX
        ld (cmd_p+4),a          ; DX: the scratch's
        ld a,e
        ld (cmd_p),a            ; (the box's column: the cache's or the picture's x below)
        ld a,(gn_uy)            ; the lines: the box's page line - the union's (modulo 256)
        ld c,a
        ld a,(gn_uh)
        ld b,a
        ld a,(ED_PH+5)
        sub c
        ld c,BM_H
        call gbm_clip
        jp c,gbm_pop
        ld (cmd_p+10),a         ; NY
        ld l,d
        ld h,0
        ld bc,GN_SY
        add hl,bc
        ld (cmd_p+6),hl         ; DY: the scratch's
        ld l,e
        ld h,0
        ld bc,BM_Y
        add hl,bc
        ld (cmd_p+2),hl         ; SY: the cache's and the pictures' (BM_Y's lines)
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        pop de
        ld a,e
        cp 2
        jr z,gbm_pic
        ld a,(cmd_p)
        add a,BM_CX
        ld (cmd_p),a
        ld a,0D0h               ; (HMMM)
        ld (cmd_p+14),a
        dec e
        scf
        ret nz                  ; (0: the cache into the scratch)
        ld hl,(cmd_p)           ; (1: the scratch into the cache)
        ld de,(cmd_p+4)
        ld (cmd_p),de
        ld (cmd_p+4),hl
        ld hl,(cmd_p+2)
        ld de,(cmd_p+6)
        ld (cmd_p+2),de
        ld (cmd_p+6),hl
        scf
        ret
gbm_pic:                        ; (2: picture D's part: its x D * BM_W + the column)
        ld a,(cmd_p)
        inc d
gbp1:
        dec d
        jr z,gbp2
        add a,BM_W
        jr gbp1
gbp2:
        ld (cmd_p),a
        ld a,098h               ; (LMMM TIMP)
        ld (cmd_p+14),a
        scf
        ret
gbm_pop:
        pop de
gbm_no:
        or a
        ret
gbm_clip:                       ; (msx/gren.asm gn_clip's) A = a part's offset from the union's start (signed), C =
        ld e,0                  ; its size, B = the union's: D = its first in the union, E = its first cut off, A =
        bit 7,a                 ; the union's part of it; C (flag): none
        jr z,gbc1
        neg
        ld e,a
        ld a,c
        sub e
        jr c,gbc_no
        jr z,gbc_no
        ld c,a
        xor a
gbc1:
        ld d,a
        ld a,b
        sub d
        jr c,gbc_no
        jr z,gbc_no
        cp c
        jr c,gbc2
        ld a,c
gbc2:
        or a
        ret
gbc_no:
        scf
        ret

        include "opl4/okiload.asm" ; (S1c) x_ok_load: the OKI's phrases into an OPL4's wave RAM (j_okl16)
        include "opl4/pwdet.asm" ; (PW1) x_pw_det, x_pw_tick: the OPL4's detection in attempts and its watch (j_pwd16, j_pww16)
        if V9K * V9_TESTID
        include "opl4/pwmon.asm" ; (MN1) the V9990 edition's test builds: the OPL4 monitor on the turbo R's own screen
        endif
        if $ > 0B800h
        error "msx/far16.asm: code at B800h on (the MSX Pico+ rule: x_ok_load runs with bank 3Fh at 9000h)"
        endif
