; msx/far5.asm: the fifth far bank (FAR5_BANK: tools/mkrom.py's fifth --far), the engine bank: code that
; runs every tick, mapped at A000h while it runs as msx/far.asm's (room r1, 2026-11-14:
; build/archive/m2/room/r1.md). Its jump table first, in msx/equ.inc's order (mkrom checks it). Its
; callers are the fixed code's stubs (msx/isr.asm bk_tick_w, bk_clear_w, bk_feed_w): they map it and
; map back the bank their caller runs from. Nothing here maps A000h, and nothing here maps the sound's
; bank (3Fh) at 8000h itself (en_sfx's snd_far maps 8000h back before it returns): the MSX Pico+ rule
; (B800h-BFFFh) holds for code anywhere in this bank.
        include "main_labels.inc"
        org FAR_AT
j_bk_tick5:  jp bk_tick_d        ; (et_w0, ED-209's phase 0 in FAR: the motorcycle's box, then b4h's flying drum)
j_bk_clear5: jp bk_clear         ; (bm_load in FAR: the stage's first tick)
j_bk_feed5:  jp x_bk_feed        ; (x_ed_feed in FAR: the motorcycle's job, ed_job 48 on)
j_pm_tick5:  jp pm_tick          ; (F7t3c: msx/press.asm pm_early in FAR12 through fx_far) a lagging press's job first
j_lv_page5:  jp mg_lvp5          ; (F7t1f) for map 4's magnets (msx/magvdp.asm in FAR14, through fx_far)
j_lv_obst5:  jp lv_obst          ;   (F8b: lv_obst, bksc_h, bp_out and vm_copy for map 3's slabs' job, msx/far17.asm)
j_bksc_h5:   jp bksc_h
j_bp_out5:   jp bp_out
j_vm_copy5:  jp vm_copy
        if M6_ON                ; (M6a5b: only with map 6 in the ROM; without it main's code byte for byte)
j_x5_bpskip: jp x5_bpsk          ; (M6a2) maps 6-7's cage (msx/cagevdp.asm in FAR21, through fx_far)
        endif
                                ; (ROOM1: the play-field objects' job, msx/fojob.asm, and the ITEM marker and the
                                ; grenade as a target, msx/m1far.asm, went to FAR18 with their entries)
ed_job:    equ ED_PH+6         ; (msx/ed209.asm's EDR+6: the one VDP job, shared with ED-209's, the crates'
                               ; explosion's and the grenades')
        include "gren_ram.inc"  ; (gn_copy's state, msx/gren.asm's)
        include "bikevdp.asm"   ; (the motorcycle's VDP picture, FAR's until room r1: docs/F5_DESIGN.md 6.2)
        if V9K                  ; (ot0) the V9990 edition: its sections' heads alone, the piece BIKEH in another bank's end
        include "bikeh_tab.inc" ; (tools/v9k/ot0/mkplaces.py): its V9958 shows no picture, nothing reads one (msx/vdp.asm outi64)
        else
        include "bike_tab.inc"
        endif
        include "tkpics.inc"    ; (F5's b2: the hostage taker's pictures and bank, tools/msxtaker.py via tools/mkrom.py)
GC_CMD:    equ cmd_p            ; (cf2h: gncopy.asm's command and its issue)
GC_ISSUE:  equ vdp_cmd_go
GC_VF:     equ 0               ; (b6v: the motorcycle never runs with the van's two pages)
GC_WR:     equ 0
        include "gncopy.asm"    ; (its own copy of msx/gren.asm's gn_copy: F5_DESIGN's vm_copy)
        include "drumvdp.asm"   ; (b4h: the flying drum, SO-05)
        if M6_ON                ; (M6a5b: only with map 6 in the ROM; without it main's code byte for byte)
x5_bpsk:                        ; (M6a2) bp_skip with the rectangle's first line in E (fx_far brings the bank in A)
        ld a,e
        jp bp_skip
        endif
        include "liftvdp.asm"   ; (F7b: the lifts' pictures, option A; RoboCop on the ground went to FAR10 for the room)
        include "pressvdp.asm"  ; (F7t3b: map 4's presses' moving parts, ed_job 80 on)
mg_lvp5:                        ; (F7t1f) lv_page for FAR14: past its last in HL (fx_far spends BC)
        call lv_page
        ld h,b
        ld l,c
        ret
mg_late5:                       ; (F7t1f, msx/drumvdp.asm bk_tick_d after the presses') map 4's magnets' job's want
        ld a,(st_map)           ; (msx/magvdp.asm x_mv_tick, FAR14; IX, IY kept); F7t1h: only on map 4, when x_mg_tick
        cp 4                    ; left a want (MG_WANT) and no job runs
        ret nz
        ld a,(MG_WANT)
        or a
        ret z
        ld a,(ed_job)
        or a
        ret nz
        ld a,FAR14_BANK
        ld hl,mv_tick14
        jp fx_far
mg_step5:                       ; (F7t1f, msx/liftvdp.asm lv_step: ed_job MG_JOB) their job's step (x_mv_step)
        ld a,FAR14_BANK
        ld hl,mv_step14
        jp fx_far
