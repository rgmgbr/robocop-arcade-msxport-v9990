; msx/far17.asm: the seventeenth far bank (FAR17_BANK: tools/mkrom.py's seventeenth --far; map 3's own, F8b,
; 2026-11-22), mapped at A000h while its code runs. Its jump table first, in msx/equ.inc's order (mkrom checks it).
; Its callers, through msx/isr.asm fx_far: msx/pvload_far.asm x_w2pv19 (FAR19) at the map's start, the screen off and
; the VDP idle; msx/far6.asm x_ty_queue (the type bank) at a slab's record; msx/drumvdp.asm bk_tick_d (FAR5) each tick
; of map 3; msx/liftvdp.asm lv_step (FAR5) at each step of the slabs' job. Nothing here maps A000h itself; the fixed
; routines that leave another bank there are called through msx/isr.asm fx_keep. The code ends below B800h (the
; MSX Pico+ rule).
;
; --- Map 3's falling slabs, three at a time (type $12, obj_12 $1D744; docs/dossiers/F8_map3.md 4.3). The arcade
; spawns each of map 3's ten records (four groups: 703, 719, 735 at y 744; 407, 439 at 527; 951, 967 at 511; 1191,
; 1223, 1238 at 376, the members of a group under one trigger) as an object of its own, so a group's slabs roll at
; once, 15-32 px apart on the same lines. The street's one slot would drop or delay two of three, and three in sprites
; would be 9 a line beside his 5, so here:
; - Their logic is map 4's (msx/far10.asm x_o12 through the type bank's record tr_12s, queue 3: no queue), each in a
;   block of its own (the field slots' blocks, free in map 3, which has no gunman up high: fo_blk + 1 + 41 k, en_type
;   to en_land; its en_on in SB_ON, so that the field slots' loop never sees one), run each tick through the fixed
;   code's en_step as the slot H runs (msx/ramx.asm h_step: cur_slot 7, the working block saved and put back), after
;   en_update (from bk_tick_d: ED-209's phase 0 of the tick; cur_slot 4 + k, its own bit in sh_hit). His punch's reach (en_close) goes into gr_close, which
;   the next tick's en_update reads (one tick late).
; - Their pictures (tools/msxslab.py's slabpic.inc: 50 x 14, both facings) are drawn into the play field by the VDP,
;   behind RoboCop's sprites (the arcade's list 4 is in front: a written difference), with no cache of the page: a
;   job composes a band of whole cells from the map's tiles (HMMM from the tile cache, msx/tiles.asm tc_get, as
;   msx/pressvdp.asm does), puts every slab meeting it over them (LMMM TIMP: the slabs it moves at their new places,
;   the others where they are drawn), then copies the band onto the V9938's page being built (none while its build is
;   parked before those lines: bp_skip's test) and onto the page shown (vm_copy). Nothing drawn before is trusted, so
;   overlapping slabs and the stair flights in the tiles come out right. VRAM (page 3, the field caches' lines, free
;   in map 3): the pictures at x 0-49 of 864-877 (facing 0) and 878-891 (facing 1), the scratch at x 64-191 of
;   864-911 (8 cells by 48 lines).
; - The other VDP objects: their jobs wait while their union meets the slabs' region (LVD + 0-4: the fixed code's
;   df_meet reads it while LV_ANY is 1; map 3 has no lift), and a slabs' job never starts where their pictures lie
;   (msx/liftvdp.asm lv_obst on the job's box, LVD + 13-17). Its job is ed_job SB_JOB (msx/equ.inc), one command a
;   feeder call; it starts only when the scroll's work allows (bksc_h, as a mover's).
; RAM (map 3: the lifts' slots, LF_RAM + 0-97; no lift, press or magnet there): SBR below.
        include "main_labels.inc"
        org FAR_AT
j_sb_load17: jp x_sb_load       ; (x_w2pv19, every map's start) map 3: the slabs' pictures into page 3, none drawn
j_sb_new17:  jp x_sb_new        ; (msx/far6.asm x_ty_queue: queue 3) a slab's record into a free block
        if V9K                  ; (nf5) (bk_tick_d, map 3) nothing: j_sb_rul17's, in the arcade's turn
j_sb_tick17: ret
        ds 2, 0
        else
j_sb_tick17: jp x_sb_tick       ; (bk_tick_d, map 3) the slabs' ticks, then their job, if any
        endif
j_sb_step17: jp x_sb_step       ; (lv_step, ed_job SB_JOB) the job's next command
j_o13_17:   jp x_o13           ; (F8b5; msx/far6.asm o13_tick) a clamp's tick, in its block
j_sb_job17:  jp sb_job          ; (FIX32: msx/pvdp.asm pcl_sb, the V9938's new column built) a job's choice
j_sb_st17:   jp sb_stale        ; (FIX42: msx/vscroll_far.asm cy_slab) IX -> a drawn entry, C = it: NZ when stale
j_sb_rul17:  jp x_sb_tick       ; (nf5; msx/v9k/v9gate5.asm j5i_sp) the slabs' and the clamps' ticks

        include "slabpic.inc"
        include "clamppic.inc"  ; (F8b5) the clamps' pictures as pieces (tools/msxclamp.py)
        include "gren_ram.inc"  ; (gn_copy's state: the copies' gc_*)

ed_job:    equ ED_PH+6          ; (msx/far5.asm's: the one VDP job)
SB_N:      equ 5                ; entries: 0-2 the slabs (the arcade's groups: three at most), (F8b5) 3-4 the clamp pair
SB_NS:     equ 3                ;   (the slabs' blocks first)
SBR:       equ LF_RAM
SB_ON:     equ SBR              ; 5: each block's en_on (0: free)
SB_D:      equ SBR+5            ; 5 x 5, drawn: the picture's box's map x (word, FFFFh none), its top's map line (word),
                                ;   its kind (bit 0 the facing, bits 1-2 the picture: 0 a slab, 1 frame 1, 2 frame 2)
                                ;   (hw63s: the V9990 edition draws no picture into the V9958; SBR + 5 to + 68 are msx/far6.asm T5_N's there)
SB_W:      equ SBR+30           ; 5 x 5, wanted this tick (the same)
SBJ:       equ SBR+55           ; the job:
SBJ_C0:    equ SBJ              ;   the band's first cell column,
SBJ_NC:    equ SBJ+1            ;   its cells across (1-10),
SBJ_Y0:    equ SBJ+2            ;   its first map line (word; the page line its low byte),
SBJ_NL:    equ SBJ+4            ;   its lines (1-128),
SBJ_ST:    equ SBJ+5            ;   the step: 0 the tiles, 1 the pictures, 2-3 the page being built (the band's halves),
                                ;   4-5 the page shown, 6 the end,
SBJ_I:     equ SBJ+6            ;   the tiles' line in the band / the entry,
SBJ_J:     equ SBJ+7            ;   the tiles' column in the band / the entry's piece,
SBJ_M:     equ SBJ+8            ;   the entries it moves (bit k),
SBJ_X0:    equ SBJ+9            ;   the copy's map x (word, even),
SBJ_W:     equ SBJ+11           ;   its width (even),
SBJ_PH:    equ SBJ+12           ;   a copy's first call done (1)
SBU:       equ SBJ+13           ; 8: a union being made: x0, x1, y0, y1 (words; x1, y1 past the last); SBJ+21, +22 the
                                ;   tile step's line in the tile and lines
SBJ_O:     equ SBJ+23           ; (F8b5) the entries whose picture it takes off only (bit k)
SBJ_HF:    equ SBJ+24           ; (F8b5) the pictures' pass (0: the band's lines 0-63, 1: 64-127, folded)
SBJ_FD:    equ SBJ+25           ; (F8b5) 1: the band folded (over 64 lines: lines 64-127 in the scratch at x + 80)
SBT:       equ SBR+91           ; (F8b5) 7: the unions' and the pieces' temporaries (to SBR + 97)
SB_E:      equ SBR+81           ; 5 x 2 (F8b3; F8b5 two bytes): each entry's cells drawn: the first byte's bit i its
                                ;   box's column x / 16 + i, the second's bit j its row y / 16 + j, those the page held
                                ;   when its job began (sb_eset), less those the page has given up since (sb_shrink): a
                                ;   cell the scroll then draws from the tiles is not in it, and it is drawn again (sb_stale)
        if (SB_D-LF_RAM-5) | (SB_N-5)
        error "msx/far17.asm: msx/vscroll_far.asm cy_slab's SB_D (LF_RAM + 5) and SB_N (5)"
        endif
        if (SB_E+2*SB_N > SBT) | (SBT+7-LVD > 0)
        error "msx/far17.asm: the slabs' RAM meets LVD"
        endif
SB_SAV:    equ MAPRAM+060h      ; (F8b5) SL_LEN: the working block while the entries run (map 3's 48 rows' table
        if SB_SAV+SL_LEN > MAPRAM+0E0h   ;   ends at MAPRAM + 95; ST3 at MAPRAM + 0E0h)
        error "msx/far17.asm: SB_SAV meets ST3"
        endif
SB_PY:     equ 864              ; the slabs' pictures: page 3, x 0-49 of 864-877 and 878-891
SB_SX:     equ 50               ; (F8b5) the scratch: x 50-209 of 864-927 (map 3's page 3 holds no field object and no
SB_SY:     equ 864              ;   weapon's pictures: msx/pvload_far.asm w2pv): 10 cells by 64 lines, or folded 5 cells
SB_SC:     equ 10               ;   by 128 lines
SB_SL:     equ 64
SB_FX:     equ 80               ;   (the fold's second half: x + 80)
CP_SLOT:   equ 112              ; (F8b5) the clamps' cells: the tile cache's slots 112 on (row 7: lines 624-639), held
        if SBP_W-50 | SBP_H-14 | SBP_L+24 | SBP_T+13
        error "msx/far17.asm: slabpic.inc's picture is not the 50 x 14 from (x - 24, y - 13) the code is made for"
        endif
        if (SB_PY+2*SBP_H-1)/128 - SB_PY/128
        error "msx/far17.asm: the slabs' pictures cross a 16 KB block"
        endif
        if CP_CELLS > 16
        error "msx/far17.asm: clamppic.inc's cells over row 7's 16 slots"
        endif
OFS_T:     equ 0                ; a block's fields (en_type first)
OFS_FR:    equ en_frame-en_type
OFS_X:     equ en_x-en_type
OFS_Y:     equ en_y-en_type
OFS_F:     equ en_face-en_type
OFS_DEAD:  equ en_dead-en_type
OFS_HID:   equ en_hid-en_type

; --- the map's start (the screen off, the VDP idle): map 3's pictures into page 3, no slab, none drawn
x_sb_load:
        ld a,(st_map)
        cp 3
        ret nz
        ld hl,SBR
        ld b,SB_E+2*SB_N-SBR
sbl0:
        ld (hl),0
        inc hl
        djnz sbl0
        if V9K                  ; (nf2) the V9990 edition draws them from their blocks: no picture into the V9958, no cell held
        ret
        endif
        call sb_dnone
        ld hl,sb_pic0           ; (sb_pic1 follows: 2 x 14 rows of 25 bytes, 128 bytes apart in VRAM)
        ld de,SB_PY*128-SB_PY*128/16384*16384
        ld b,2*SBP_H
sbl1:
        push bc
        ex de,hl
        ld a,SB_PY*128/16384
        call vram_ati
        ex de,hl
        ld bc,(SBP_W/2)*256+VDP_DATA
        otir
        push hl
        ld hl,128
        add hl,de
        ex de,hl
        pop hl
        pop bc
        djnz sbl1
        ld c,CP_CELLS           ; (F8b5) the clamps' cells: the tile cache's slots CP_SLOT on held (tc_ref 2: the clock
        ld b,CP_SLOT            ; passes them; the first screen's tiles they held let go: the pages keep them), then
sbl2:                           ; their bytes (clamppic.inc's cp_load: page 2, the VDP idle, the screen off)
        push bc
        ld l,b
        ld h,0
        ld de,tc_ref
        add hl,de
        ld (hl),2
        ld l,b
        ld h,0
        add hl,hl
        ld de,tc_tile
        add hl,de
        ld e,(hl)
        ld (hl),0FFh
        inc hl
        ld d,(hl)
        ld (hl),0FFh
        ld a,d
        and e
        inc a
        jr z,sbl3
        ld hl,tc_slot
        add hl,de
        ld (hl),0FFh
sbl3:
        pop bc
        inc b
        dec c
        jr nz,sbl2
        ld hl,cp_load
sbl4:
        ld a,(hl)               ; x / 2 (FFh: the end), line - 512, width / 2, lines
        cp 0FFh
        ret z
        ld e,a
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
sbl5:
        push bc
        push de
        push hl
        ld a,d                  ; the row's address in page 2: 16 KB block 4 (lines 512-639), D x 128 + E
        srl a
        ld h,a
        ld a,d
        rrca
        and 080h
        or e
        ld l,a
        ld a,4
        call vram_ati
        pop hl
        pop de
        pop bc
        push bc
        ld b,c
        ld c,VDP_DATA
        otir
        pop bc
        inc d
        djnz sbl5
        jr sbl4
sb_dnone:                       ; none drawn, none wanted
        ld hl,SB_D
        ld b,2*SB_N
sbd1:
        ld (hl),0FFh
        inc hl
        ld (hl),0FFh
        inc hl
        inc hl
        inc hl
        inc hl
        djnz sbd1
        ret

sb_kind:                        ; (F8b5) IX -> a block: C = its picture's kind (bit 0 the facing; a slab 0-1, a clamp 2 +
        ld a,(ix+OFS_F)         ; 2 (frame - 1) + its facing), DE = its box's left from its x, (SB_SAV) its top from its
                                ; y (SB_SAV free outside the blocks' ticks)
        and 1
        ld c,a
        ld a,(ix+OFS_T)
        cp 013h
        jr z,sbk_c
        ld de,SBP_T-256
        ld (SB_SAV),de
        ld de,SBP_L-256
        ret
sbk_c:
        ld a,(ix+OFS_FR)
        dec a
        and 1
        add a,a
        add a,c
        ld c,a                  ; (0-3: clamppic.inc's picture)
        add a,a
        ld e,a
        ld d,0
        ld hl,cpk_t
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push de
        ld de,-256              ; (the map's lines: world y - 256, as the slabs' SBP_T - 256)
        add hl,de
        pop de
        ld (SB_SAV),hl
        ld hl,cpk_l
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,-256              ; (the map's x: world x - 256)
        add hl,de
        ex de,hl
        inc c
        inc c                   ; (its kind: 2-5)
        ret
sb_blk:                         ; A = a slab: HL -> its block (en_type's place); DE spent
        ld hl,fo_blk+1
        ld de,SL_LEN
        or a
        ret z
sbb1:
        add hl,de
        dec a
        jr nz,sbb1
        ret
sb_on:                          ; A = a slab: HL -> its SB_ON byte
        ld hl,SB_ON
        add a,l
        ld l,a
        ret nc
        inc h
        ret

; --- a slab's record (the spawner, sp_idx its index + 1, the working block free): spawned into a free block (none
; free: passed over, as the arcade's object list never is short of slots: I). (LINT1) A clamp pair's records share
; their trigger and come in one spawner pass, variant 1 first (sp_slot's carry loops), so variant 1 takes the lower
; free block and variant 2 never sits in block 3 below it: x_sb_tick runs block 3 first, and x_o13's escape (v2
; clears ST3_E) finds both. A spawner taking one record a tick would break that.
x_sb_new:
        push ix
        push iy
        ld bc,SB_NS             ; (F8b5) a slab into blocks 0-2, a clamp ($13) into 3-4
        ld a,(ix+0)
        cp 013h
        jr nz,sbn1
        ld bc,SB_NS*256+SB_N
sbn1:
        ld a,b
        call sb_on
        ld a,(hl)
        or a
        jr z,sbn2
        inc b
        ld a,b
        cp c
        jr c,sbn1
        jr sbn_out
sbn2:
        ld c,b
        push bc
        ld a,(sp_idx)
        dec a
        ld hl,en_spawn
        call fx_keep
        pop bc
        push bc                 ; (F8b6) the block kept: the copy's BC left C 0, so that every new slab or clamp turned
        ld a,c                  ; block 0 on (a clamp pair on map 3's start: block 0 empty, type 0, its tick a jump to
        call sb_blk             ; 0000h; a second or third slab at once never shown)
        ex de,hl
        ld hl,en_type
        ld bc,SL_LEN-1
        ldir
        pop bc
        ld a,c
        call sb_on
        ld a,(en_on)
        ld (hl),a
        xor a                   ; (the working block free again)
        ld (en_on),a
sbn_out:
        pop iy
        pop ix
        ret

; --- each tick (bk_tick_d, map 3): each slab's tick in the working block (msx/ramx.asm h_step's way), its wanted
; picture, then a job when one moved and the VDP's job is free
x_sb_tick:
        if V9K == 0             ; (nf5: in this edition msx/v9k/v9gate5.asm j5i_cp, before the objects)
        ld a,(CL_P)             ; (F8b6) the clamps' push of the last tick ($FFB3C8, one byte) replaces this tick's x step
        or a                    ; (player_move_by; MAME's push run: x = his last x + the push, his walk's step lost) on
        jr z,sbt_p              ; the ground or in the air; used once
        ld e,a
        xor a
        ld (CL_P),a
        ld a,(r_state)
        cp 2
        jr nc,sbt_p
        ld a,e
        ld l,a
        rla
        sbc a,a
        ld h,a
        ld de,(r_lastx)
        add hl,de
        ld (rx),hl
sbt_p:
        endif
        push ix
        push iy
        ld hl,SB_ON
        ld b,SB_N
        xor a
sbt0:
        or (hl)
        inc hl
        djnz sbt0
        or a
        jp z,sbt_w
        ld hl,en_on
        ld de,SB_SAV
        ld bc,SL_LEN
        ldir
        ld a,(cur_slot)
        push af
        xor a
sbt1:
        push af
        call sb_on
        ld a,(hl)
        or a
        jr z,sbt3
        ld (en_on),a
        pop af
        push af
        call sb_blk
        ld de,en_type
        ld bc,SL_LEN-1
        ldir
        pop af                  ; (cur_slot 4 + k: the field slots' numbers, free in map 3, so that each slab has its
        push af                 ; own bit in sh_hit, a shot's slots already hit; the hostage's is 7; F8b5: the clamps'
        add a,4                 ; blocks 3-4 take 2 and 3)
        cp 4+SB_NS
        jr c,sbt1a
        sub SB_NS+2
sbt1a:
        ld (cur_slot),a
        ld a,(en_flash)         ; a hit's flash ticks
        or a
        jr z,sbt2
        dec a
        ld (en_flash),a
sbt2:
        xor a
        ld (en_close),a
        call en_wait            ; (while he draws his gun: none runs, as task_19)
        jr nz,sbt2a
        xor a
        ld (en_hid),a
        ld hl,en_step
        call fx_keep
sbt2a:
        ld a,(en_close)         ; (his punch's reach: en_update's start, after this, makes it this tick's: the next
        ld hl,gr_close          ; tick's fist)
        or (hl)
        ld (hl),a
        pop af
        push af
        call sb_blk
        ex de,hl
        ld hl,en_type
        ld bc,SL_LEN-1
        ldir
        pop af
        push af
        call sb_on
        ld a,(en_on)
        ld (hl),a
sbt3:
        pop af
        inc a
        cp SB_N
        jr c,sbt1
        pop af
        ld (cur_slot),a
        ld hl,SB_SAV
        ld de,en_on
        ld bc,SL_LEN
        ldir
sbt_w:                          ; each slab's wanted picture: live, not dying, not hidden
        if V9K                  ; (nf2) none in the V9990 edition: no job of the V9958's (SB_JOB would never end there, its feed off)
        pop iy
        pop ix
        ret
        endif
        xor a
sbw1:
        push af
        ld e,a
        add a,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld iy,SB_W
        add iy,de               ; IY -> its wanted entry
        ld a,(ed_job)           ; (F8b2) a slab the job under way moves keeps the job's wanted picture until the job's
        cp SB_JOB               ; end (sb_done makes it the one drawn): taken anew each tick, it recorded as drawn a
        jr nz,sbw1a             ; place the job never drew, and the next job left the picture drawn behind (the walks'
        pop af                  ; trails)
        push af
        call sb_bit
        ld hl,SBJ_M
        and (hl)
        jr nz,sbw2
sbw1a:
        ld (iy+0),0FFh
        ld (iy+1),0FFh
        pop af
        push af
        call sb_on
        ld a,(hl)
        or a
        jr z,sbw2
        pop af
        push af
        call sb_blk
        push hl
        pop ix                  ; IX -> its block
        ld a,(ix+OFS_DEAD)
        or (ix+OFS_HID)
        jr nz,sbw2
        call sb_kind            ; (F8b5) C = its kind, DE = its box's left from x, (SB_SAV) its top from y
        ld l,(ix+OFS_X)
        ld h,(ix+OFS_X+1)
        add hl,de
        ld a,h                  ; (F8b4) x -1 is FFFFh, "none": a slab rolling off the map's left edge would vanish
        and l                   ; for that tick; it is drawn at -2 then (one pixel left, one tick; checkframe reads
        inc a                   ; the place drawn)
        jr nz,sbw1b
        dec hl
sbw1b:
        ld (iy+0),l
        ld (iy+1),h
        ld (iy+4),c
        ld l,(ix+OFS_Y)
        ld h,(ix+OFS_Y+1)
        ld de,(SB_SAV)
        add hl,de
        ld (iy+2),l
        ld (iy+3),h
sbw2:
        pop af
        inc a
        cp SB_N
        jr c,sbw1
        call sb_shrink
        ld a,(ed_job)
        or a
        call z,sb_job
        call sb_region
        pop iy
        pop ix
        ret

; --- the job's choice: the slabs whose wanted picture differs from the one drawn, the first one's old and new
; rectangles, then the others' while the union fits the scratch (8 cells, 48 lines; the first alone too big: its
; picture taken off this time, then drawn by the next job); cut to the map rows the ring holds and to the columns the
; page holds; none where another VDP picture lies (lv_obst) or while the scroll's work comes first (bksc_h)
SBV:       equ SB_SAV           ; (8: the union before a slab's, SB_SAV free outside the slabs' ticks)
sb_job:
        ld a,(SBJ_M)            ; (F8b7) the scan starts after the last job's first entry (round robin): from entry 0
        ld hl,SBJ_O             ; each time, the left clamp (3), moving a pixel every tick or two, took every job and the
        or (hl)                 ; right one (4) waited the whole approach, drawn at its spawn place (the Expert's lab
        ld c,0                  ; start: ticks 41-194)
        jr z,sbj0b
sbj0a:
        inc c
        rrca
        jr nc,sbj0a
        ld a,c
        cp SB_N
        jr c,sbj0b
        ld c,0
sbj0b:
        ld hl,0FFFFh
        ld (SBU),hl
        xor a
        ld (SBJ_M),a
        ld (SBJ_O),a
        ld (SBJ_HF),a
        ld b,SB_N
sbj1:
        push bc
        ld a,c
        call sb_ents            ; IX -> drawn, IY -> wanted
        call sb_same
        call z,sb_stale         ; (F8b3) the same place, but cells the page holds now that were not drawn
        jr z,sbj_nx
        ld hl,SBU
        ld de,SBV
        ld bc,8
        ldir
        push ix
        pop hl
        call sb_uadd
        push iy
        pop hl
        call sb_uadd
        call sb_fits
        pop bc
        push bc
        jr nc,sbj3
        ld a,c
        call sb_bit
        ld hl,SBJ_M
        or (hl)
        ld (hl),a
        jr sbj_nx
sbj3:
        ld hl,SBV
        ld de,SBU
        ld bc,8
        ldir
        ld a,(SBJ_M)
        ld hl,SBJ_O
        or (hl)
        jr nz,sbj_nx            ; (others taken: this one waits)
        pop bc
        push bc
        ld a,c
        call sb_bit
        ld b,a
        ld a,(ix+0)
        and (ix+1)
        inc a
        jr z,sbj3w
        push bc
        push ix
        pop hl
        call sb_uadd
        pop bc
        ld a,b
        ld (SBJ_O),a
        jr sbj_nx
sbj3w:
        push bc
        push iy
        pop hl
        call sb_uadd
        pop bc
        ld a,b
        ld (SBJ_M),a
sbj_nx:
        pop bc
        inc c
        ld a,c
        cp SB_N
        jr c,sbj_n1
        ld c,0
sbj_n1:
        djnz sbj1
        ld a,(SBJ_M)
        ld hl,SBJ_O
        or (hl)
        ret z
        ld hl,(SBU)
        ld a,h
        and l
        inc a
        jp z,sb_dn0             ; (nothing drawn nor wanted: their state only)
        ld a,(st_flags)         ; the rows the ring holds (the maps of one page: all)
        rrca
        jr nc,sbj5
        ld a,(dr0)
        call sb_x16
        ex de,hl
        ld hl,(SBU+4)
        call sb_max
        ld (SBU+4),hl
        ld a,(dr1)
        inc a
        call sb_x16
        ex de,hl
        ld hl,(SBU+6)
        call sb_min
        ld (SBU+6),hl
sbj5:
        ld hl,(SBU+6)
        ld de,(SBU+4)
        or a
        sbc hl,de
        jp c,sb_dn0             ; (none of it in those rows: their state only)
        jp z,sb_dn0
        ld a,l
        ld (SBJ_NL),a
        ld (SBJ_Y0),de
        cp SB_SL+1              ; (F8b5) over 64 lines: folded
        ld a,0
        adc a,a
        xor 1
        ld (SBJ_FD),a
        ld hl,(SBU)             ; (F8b4) the map's left edge: a slab rolling off it (x < 0) cut to column 0. Its column
        bit 7,h                 ; -1 (FFh) gave a copy at map x 4080, none of it in the page, so the job's slabs were
        jr z,sbj6               ; recorded drawn while their old picture stayed (the Expert's walk from tick 488)
        ld hl,(SBU+2)
        dec hl
        bit 7,h
        jp nz,sb_dn0            ; (all of it left of the map: their state only)
        ld hl,0
        ld (SBU),hl
sbj6:
        ld hl,(SBU)             ; the cells: x0 / 16 to (x1 - 1) / 16
        call sb_d16
        ld (SBJ_C0),a
        ld c,a
        ld hl,(SBU+2)
        dec hl
        call sb_d16
        sub c
        inc a
        ld (SBJ_NC),a
        call sb_held            ; the copy: the cells cut to the columns the page holds
        push hl
        ld a,(SBJ_C0)
        call sb_x16
        call sb_max
        ld (SBJ_X0),hl
        ld a,(SBJ_C0)
        ld hl,SBJ_NC
        add a,(hl)
        call sb_x16
        pop de
        call sb_min
        ld de,(SBJ_X0)
        or a
        sbc hl,de
        jp c,sb_dn0             ; (none of it in the page: their state only)
        jp z,sb_dn0
        ld a,l
        ld (SBJ_W),a
        ld hl,(SBJ_X0)          ; the job's box against the other VDP pictures (msx/liftvdp.asm lv_obst)
        ld (LVD+13),hl
        ld a,(SBJ_Y0)
        ld (LVD+15),a
        ld a,(SBJ_W)
        ld (LVD+16),a
        ld a,(SBJ_NL)
        ld (LVD+17),a
        ld a,FAR5_BANK
        ld hl,lv_obst5
        call fx_far
        ld a,(LVD+16)
        or a
        ret z                   ; (one lies there: the next tick)
        ld a,(st_flags)         ; (F5x2) the vertical maps: none while a row job is under way, as a mover's (bk_scroll):
        rrca                    ; dr0-dr1 change only at its end, so a band cut to them took the departing row's tiles
        jr nc,sbj7              ; and put them over the new row's columns drawn so far, which stayed so (the Expert's
        ld a,(rj_on)            ; map 3, 135 s: map x 288-383 of lines 723-742 showed lines 467-486)
        or a
        jr z,sbj7
        ld a,(vbl_count)        ; (FIX34) and the next row job waits for it, as for a mover's (vm_rq: msx/vscroll_far.asm
        inc a                   ; vr_want, msx/bikevdp.asm bk_scroll). While he climbed under the slabs the row jobs came
        ld (vm_rq),a            ; one after another and the job never started: the rows coming in at the view's top showed
        ret                     ; the tiles with no slab for 12 ticks (e_c3: the Expert's ticks 290-301, the HB-F1XDJ's 2148)
sbj7:
        ld a,FAR5_BANK
        ld hl,bksc_h5
        call fx_far
        ret nz                  ; (the scroll's work first)
        call sb_eset            ; (F8b3) the cells its slabs get: the page's at its start
        ld hl,SB_HLD            ; (FIX42) a row's end under a slab (SB_HLD 2): this job, begun after it, holds the
        srl (hl)                ; camera's y until its end (1; msx/vscroll_far.asm sb_rdone, x_cam_yapply)
        xor a
        ld (SBJ_ST),a
        ld (SBJ_I),a
        ld (SBJ_J),a
        ld (SBJ_PH),a
        ld (gn_part),a
        ld (vm_vp),a
        inc a
        ld (LV_ANY),a
        ld a,SB_JOB
        ld (ed_job),a
        ret

sb_dn0:                         ; (F8b3) no job: the slabs' cells the page holds now (none in the cases above), then
        call sb_eset            ; their state
sb_done:                        ; the job's slabs: drawn at their wanted places (bit k), or not drawn (bit 4 + k)
        ld hl,SB_HLD            ; (FIX42) the camera's hold for a job begun after a row's end under a slab: over
        res 0,(hl)
        ld c,0
sbe1:
        ld a,c
        call sb_ents
        ld a,c
        call sb_bit
        ld b,a
        ld a,(SBJ_M)
        and b
        jr z,sbe2
        push bc
        push iy
        pop hl
        push ix
        pop de
        ld bc,5
        ldir
        pop bc
sbe2:
        ld a,(SBJ_O)
        and b
        jr z,sbe3
        ld (ix+0),0FFh
        ld (ix+1),0FFh
sbe3:
        inc c
        ld a,c
        cp SB_N
        jr c,sbe1
        ret

; --- the slabs' region for the other VDP objects (the fixed code's df_meet, LV_ANY 1): the union of the pictures
; drawn and, while the job runs, its box (width and lines at most 255: the groups lie far apart, I)
sb_region:
        ld hl,0FFFFh
        ld (SBU),hl
        ld c,0
sbr1:
        ld a,c
        call sb_ents
        push ix
        pop hl
        push bc
        call sb_uadd
        pop bc
        inc c
        ld a,c
        cp SB_N
        jr c,sbr1
        ld a,(ed_job)
        cp SB_JOB
        jr nz,sbr2
        ld hl,(SBU)             ; (the job's box: x0, x0 + width, y0, y0 + lines)
        ld de,(SBJ_X0)
        ld a,h
        and l
        inc a
        jr nz,sbr1a
        ld h,d                  ; (nothing drawn: the box alone)
        ld l,e
        ld (SBU),hl
        ld (SBU+2),hl
        ld hl,(SBJ_Y0)
        ld (SBU+4),hl
        ld (SBU+6),hl
sbr1a:
        ld hl,(SBU)
        call sb_min
        ld (SBU),hl
        ld a,(SBJ_W)
        ld l,a
        ld h,0
        add hl,de
        ex de,hl
        ld hl,(SBU+2)
        call sb_max
        ld (SBU+2),hl
        ld de,(SBJ_Y0)
        ld hl,(SBU+4)
        call sb_min
        ld (SBU+4),hl
        ld a,(SBJ_NL)
        ld l,a
        ld h,0
        add hl,de
        ex de,hl
        ld hl,(SBU+6)
        call sb_max
        ld (SBU+6),hl
sbr2:
        ld hl,(SBU)
        ld a,h
        and l
        inc a
        jr nz,sbr3
        xor a                   ; (nothing: no region)
        ld (LVD+3),a
        ld (LV_ANY),a
        ret
sbr3:
        bit 7,h                 ; (FIX43b) a slab rolling off the map's left edge (its drawn x FFDEh, F8b4) put the union's
        jr z,sbr3a              ; x below 0; df_meet (msx/field.asm dmq_box) and the checker read the region's x unsigned,
        ld hl,0                 ; so it met nothing left of x 256 (the escadas replay, test141: the strip x 8-76). From x 0:
sbr3a:                          ; nothing is drawn left of it (the band starts at SBJ_X0 >= 0)
        ld (LVD),hl
        ld a,(SBU+4)
        ld (LVD+2),a
        ex de,hl
        ld hl,(SBU+2)
        call sb_cap
        ld (LVD+3),a
        ld de,(SBU+4)
        ld hl,(SBU+6)
        call sb_cap
        ld (LVD+4),a
        ld a,1
        ld (LV_ANY),a
        ret
sb_cap:                         ; A = HL - DE, 255 at most
        or a
        sbc hl,de
        ld a,h
        or a
        ld a,l
        ret z
        ld a,255
        ret

sb_ents:                        ; A = a slab: IX -> its drawn entry, IY -> its wanted one (C, B kept)
        ld e,a
        add a,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld ix,SB_D
        add ix,de
        ld iy,SB_W
        add iy,de
        ret
sb_same:                        ; IX, IY -> two entries: Z when the same picture (both none, or the 5 bytes alike)
        ld a,(ix+0)
        and (ix+1)
        ld b,a
        ld a,(iy+0)
        and (iy+1)
        and b
        inc a
        ret z
        ld b,5
        push ix
        push iy
sbs1:
        ld a,(ix+0)
        cp (iy+0)
        jr nz,sbs2
        inc ix
        inc iy
        djnz sbs1
sbs2:
        pop iy
        pop ix
        ret
sb_uadd:                        ; HL -> an entry: its box (by its kind: sb_wh) into the union SBU (none: nothing; IX, IY
        ld e,(hl)               ; kept)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        and e
        inc a
        ret z
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(hl)
        push bc                 ; (y0)
        push de                 ; (x0)
        call sb_wh
        ld a,c
        ld (SBT),a              ; (its lines)
        pop de
        ld l,b
        ld h,0
        add hl,de
        ld (SBT+2),hl           ; (x1)
        pop bc                  ; DE = x0, BC = y0
        ld hl,(SBU)
        ld a,h
        and l
        inc a
        jr nz,sbu1
        ld (SBU),de             ; (the union empty: this rectangle)
        ld hl,(SBT+2)
        ld (SBU+2),hl
        ld (SBU+4),bc
        ld a,(SBT)
        ld l,a
        ld h,0
        add hl,bc
        ld (SBU+6),hl
        ret
sbu1:
        call sb_min
        ld (SBU),hl
        ld de,(SBT+2)
        ld hl,(SBU+2)
        call sb_max
        ld (SBU+2),hl
        ld d,b
        ld e,c
        ld hl,(SBU+4)
        call sb_min
        ld (SBU+4),hl
        ld a,(SBT)
        ld l,a
        ld h,0
        add hl,de
        ex de,hl
        ld hl,(SBU+6)
        call sb_max
        ld (SBU+6),hl
        ret
sb_wh:                          ; (F8b5) A = a kind: B = its box's width, C = its lines (DE spent, HL kept)
        cp 2
        jr nc,swh_c
        ld bc,SBP_W*256+SBP_H
        ret
swh_c:
        push hl
        sub 2
        ld e,a
        ld d,0
        ld hl,cpk_w
        add hl,de
        ld b,(hl)
        ld hl,cpk_h
        add hl,de
        ld c,(hl)
        pop hl
        ret
sb_fits:                        ; C when the union fits the scratch: 10 cells across ((x1 - 1) / 16 - x0 / 16 < SB_SC) and
        ld hl,(SBU)             ; 64 lines at most, or (F8b5) folded, 5 cells and 128 lines
        call sb_d16
        ld c,a
        ld hl,(SBU+2)
        dec hl
        call sb_d16
        sub c
        ld b,a
        ld hl,(SBU+6)
        ld de,(SBU+4)
        or a
        sbc hl,de
        ld a,h
        or a
        ret nz                  ; (NC: 256 lines or more)
        ld a,l
        cp SB_SL+1
        jr nc,sbf_f
        ld a,b
        cp SB_SC
        ret
sbf_f:
        cp 2*SB_SL+1
        ret nc
        ld a,b
        cp SB_SC/2
        ret
sb_held:                        ; DE = the first map x the page holds, HL = past its last (sb_hc's columns)
        call sb_hc
        ld a,b
        call sb_x16
        push hl
        ld a,c
        inc a
        call sb_x16
        pop de
        ret
sb_hc:                          ; B = the first map column the page holds, C = its last (B > C: none; A, HL spent): the
        ld a,(is9958)           ; V9938's page shown (d_base, a multiple of 16 on map 3); the V9958's columns drawn
        or a                    ; within [cx - 1, cx + 17] (msx/liftvdp.asm lv_page), (F8b3) less the one the column
        jr nz,shc58             ; job is drawing: col_hi or col_lo take it at its start (v58_columns) and its tiles go
        ld hl,(d_base)          ; on over a job's copy (the cells a slab's job drew there lost)
        call sb_d16
        ld b,a
        add a,15
        ld c,a
        ld a,(b_state)          ; (FIX32) and the page being built's new column once drawn (3: the next flip shows it,
        cp 3                    ; e_m3_135.4): msx/pvdp.asm pcl_sb has the slabs drawn there first
        ret nz
        ld a,(b_dir)
        inc a
        jr nz,shc_r
        dec b                   ; (a left build's: d_base / 16 - 1)
        ret
shc_r:
        inc c                   ; (a right one's: d_base / 16 + 16)
        ret
shc58:
        ld hl,(cam_x)
        call sb_d16
        ld c,a                  ; C = cx
        or a
        jr z,shc1
        dec a
shc1:
        ld b,a                  ; B = max(cx - 1, col_lo)
        ld a,(col_lo)
        cp b
        jr c,shc2
        ld b,a
shc2:
        ld a,c
        add a,17
        ld c,a                  ; C = min(cx + 17, col_hi)
        ld a,(col_hi)
        cp c
        jr nc,shc3
        ld c,a
shc3:
        ld a,(cj_row)
        cp CJ_END
        ret nc                  ; (no column under way)
        ld a,(cj_col)
        cp c
        jr nz,shc4
        dec c
        ret
shc4:
        cp b
        ret nz
        inc b
        ret

; --- (F8b3) what each slab's record of a drawn picture covers. F8b2's FS-A1GT opening: a slab spawned 256 lines above
; the ring's rows was recorded as drawn though its job had nothing to copy (sb_job's cut), and a scroll that later draws
; those rows or columns from the tiles would have left it out until it moved (one at rest: until he came within 96 px)
sb_hm:                          ; HL -> an entry (x, y words: not none; its kind): D = its box's columns the page holds now
        push hl                 ; (bit i: x / 16 + i), E = its rows (bit j: y / 16 + j) (B, C, HL spent, IX, IY kept)
        inc hl
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        call sb_wh
        dec b
        dec c
        ld (SBT),bc             ; (its lines - 1, its width - 1)
        call sb_hc              ; B-C: the columns held
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl                 ; (SP) -> its y
        push de
        ex de,hl
        call sb_d16
        ld d,a                  ; D = its first column
        pop hl
        push de
        ld a,(SBT+1)
        ld e,a
        ld d,0
        add hl,de
        call sb_d16
        pop de
        ld e,a                  ; E = its last
        ld hl,1                 ; H: the bits, L: the cell's
        call shm_run
        ld a,h
        pop hl
        push af                 ; (SP): the columns' bits
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its top's map line
        ld bc,000FFh            ; (the maps of one page: every row)
        ld a,(st_flags)
        rrca
        jr nc,shm1
        ld a,(dr0)              ; (the vertical maps: the ring's rows)
        ld b,a
        ld a,(dr1)
        ld c,a
shm1:
        ex de,hl
        push hl
        call sb_d16
        ld d,a                  ; D = its first row
        pop hl
        push de
        ld a,(SBT)
        ld e,a
        ld d,0
        add hl,de
        call sb_d16
        pop de
        ld e,a                  ; E = its last
        ld hl,1
        call shm_run
        pop af
        ld d,a
        ld e,h
        ret
shm_run:                        ; D-E: the cells, B-C: those held, L: the first one's bit: H |= the held ones' bits
        ld a,d
        cp b
        jr c,shr1
        ld a,c
        cp d
        jr c,shr1
        ld a,h
        or l
        ld h,a
shr1:
        sla l
        ld a,d
        inc d
        cp e
        jr nz,shm_run
        ret
sb_eptr:                        ; (F8b5) A = an entry: HL -> its SB_E bytes (DE kept)
        add a,a
        ld l,a
        ld h,0
        push de
        ld de,SB_E
        add hl,de
        pop de
        ret
sb_eset:                        ; the job's entries (SBJ_M): SB_E their cells the page holds at their wanted places, none
        xor a                   ; for those it takes off (SBJ_O); the others' kept
sbes1:
        push af                 ; (SP) = k
        call sb_bit
        ld b,a
        ld de,0
        ld a,(SBJ_M)
        and b
        jr nz,sbes2
        ld a,(SBJ_O)
        and b
        jr z,sbes4              ; (not in the job)
        jr sbes3
sbes2:
        pop af
        push af
        call sb_ents            ; IY -> its wanted entry
        ld de,0
        ld a,(iy+0)
        and (iy+1)
        inc a
        jr z,sbes3              ; (none wanted: none)
        push iy
        pop hl
        call sb_hm
sbes3:
        pop af
        push af
        call sb_eptr
        ld (hl),d
        inc hl
        ld (hl),e
sbes4:
        pop af
        inc a
        cp SB_N
        jr c,sbes1
        ret
sb_shrink:                      ; each tick: SB_E less the cells the page no longer holds (a column or row it gives up
        xor a                   ; may come back from the tiles), at the place drawn, or at the wanted one for the entries
sbk1:                           ; the job under way moves; none for those it takes off
        push af                 ; (SP) = k
        call sb_ents
        pop af
        push af
        call sb_bit
        ld b,a
        ld a,(ed_job)
        cp SB_JOB
        jr nz,sbk2
        ld a,(SBJ_M)
        and b
        jr nz,sbk_w
        ld a,(SBJ_O)
        and b
        jr nz,sbk_nx
sbk2:
        push ix
        pop hl
        jr sbk3
sbk_w:
        push iy
        pop hl
sbk3:
        ld a,(hl)
        inc hl
        and (hl)
        dec hl
        inc a
        jr z,sbk_nx             ; (none)
        call sb_hm
        pop af
        push af
        call sb_eptr
        ld a,(hl)
        and d
        ld (hl),a
        inc hl
        ld a,(hl)
        and e
        ld (hl),a
sbk_nx:
        pop af
        inc a
        cp SB_N
        jr c,sbk1
        ret
sb_stale:                       ; (sb_same's Z) IX -> a drawn entry, C = its entry: NZ when the page now holds cells of
        ld a,(ix+0)             ; it that SB_E lacks (C, IX, IY kept)
        and (ix+1)
        inc a
        ret z                   ; (none drawn)
        push bc
        push ix
        pop hl
        call sb_hm
        pop bc
        ld a,d
        or a
        ret z                   ; (no column of it held)
        ld a,e
        or a
        ret z                   ; (no row)
        ld a,c
        call sb_eptr
        ld a,(hl)
        cpl
        and d
        ld b,a
        inc hl
        ld a,(hl)
        cpl
        and e
        or b
        ret
sb_bit:                         ; A = a slab: A = 1 << it (B spent)
        ld b,a
        inc b
        ld a,80h
sbt_b:
        rlca
        djnz sbt_b
        ret
sb_x16:                         ; HL = A x 16
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ret
sb_d16:                         ; A = HL / 16 (HL < 4096)
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        srl h
        rra
        ret
sb_max:                         ; HL = max(HL, DE), signed (DE kept)
        push hl
        or a
        sbc hl,de
        pop hl
        ret p
        ld h,d
        ld l,e
        ret
sb_min:                         ; HL = min(HL, DE), signed (DE kept)
        push hl
        or a
        sbc hl,de
        pop hl
        ret m
        ld h,d
        ld l,e
        ret

; --- the job (lv_step, ed_job SB_JOB; the VDP idle): a command a call; a step that issues none goes on at once
x_sb_step:
        push ix
        push iy
sbs_lp:
        call sbs_one
        ld a,(ed_job)           ; (F8b7) a job with a clamp (entries 3-4): its commands one after another, and the next
        cp SB_JOB               ; job (sbs_one's end: the other clamp's) started and run at once, so that the pair's
        jr nz,sbs_x             ; pictures change within one call, not a job (4-6 ticks) apart
        ld a,(SBJ_M)
        ld hl,SBJ_O
        or (hl)
        and 018h
        jr z,sbs_x
        call sb_b2b
        jr z,sbs_x
sbs_w:
        call vdp_busy
        rrca
        jr c,sbs_w
        jr sbs_lp
sbs_x:
        pop iy
        pop ix
        ret
sb_b2b:                         ; (F8b7) NZ: the pair's changes in one picture: in the grip (CL_G: its jumps, the death's
        ld a,(CL_G)             ; -+ 54, the frames at its end), or a clamp whose frame changes (the trigger, both at once)
        or a                    ; or whose picture goes (both hidden at once). Z: one command a call, as the slabs', while
        ret nz                  ; they close in a pixel a tick (each drawn within a few pixels of its place, the lift's
        ld hl,SB_W+15           ; rule): back to back there, the pace fell from 19.8 to 9.7 ticks a second (Expert)
        ld de,SB_D+19
        call sbq1
        ret nz
        ld hl,SB_W+20
        ld de,SB_D+24
sbq1:                           ; HL -> a clamp's wanted entry, DE -> its drawn kind: NZ when the wanted is none and the
        ld a,(hl)               ; drawn is not, or the kinds differ
        inc hl
        and (hl)
        inc a
        jr z,sbq2
        inc hl
        inc hl
        inc hl
        ld a,(de)
        cp (hl)
        ret
sbq2:
        ex de,hl
        dec hl
        dec hl
        dec hl
        ld a,(hl)
        dec hl
        and (hl)
        inc a
        ret
sbs_one:
        ld a,(SBJ_ST)
        or a
        jr z,sbs_tile
        dec a
        jp z,sbs_pic
        cp 5
        jp c,sbs_cp             ; (2-5: the copies)
        call sb_done            ; 6: the end (its last copy done): (F8b2) the pictures' state first, then the job's end, so
        xor a                   ; that no VBL between them sees the new pictures with no job and the old state (the
        ld (ed_job),a           ; HB-F1XDJ's walk, tick 224: the slab 3 px off its drawn place in RAM)
        ld a,FAR5_BANK
        ld hl,bp_out5
        call fx_far
        call sb_job             ; (F8b7) the next job at once (the entries still to draw: the other clamp's picture)
        jp sb_region
sbs_next:
        ld hl,SBJ_ST
        inc (hl)
        xor a
        ld (SBJ_I),a
        ld (SBJ_J),a
        ld (SBJ_PH),a
        ld (SBJ_HF),a
        jr sbs_one

sbs_tile:                       ; 0: the band's cells from the tile cache, a cell's lines in the band a command
        ld a,(SBJ_I)
        ld hl,SBJ_NL
        cp (hl)
        jr nc,sbs_next
        ld e,a
        ld d,0
        ld hl,(SBJ_Y0)
        add hl,de               ; HL = the line's map line
        ld a,l
        and 15
        ld (SBJ+21),a           ; (its first line in the tile)
        ld b,a
        ld a,16
        sub b
        ld b,a
        ld a,(SBJ_NL)
        sub e
        cp b
        jr c,sbt_n
        ld a,b
sbt_n:
        ld b,a                  ; (F8b5) nor past the fold: 64 - (its line mod 64)
        ld a,(SBJ_I)
        and SB_SL-1
        neg
        add a,SB_SL
        cp b
        jr c,sbt_n2
        ld a,b
sbt_n2:
        ld (SBJ+22),a           ; (its lines)
        call sb_d16             ; A = the map row
        push af
        ld a,(SBJ_J)
        ld hl,SBJ_C0
        add a,(hl)
        add a,a
        ld c,a
        ld b,0
        pop af
        call map_word           ; DE = the cell's word
        ld a,d
        and 1
        ld d,a
        call tc_get             ; A = its slot
        ld c,a
        and 15                  ; SX = 16 (slot mod 16)
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p),a
        ld a,c                  ; SY = 512 + 16 (slot / 16) + the first line
        and 0F0h
        ld hl,SBJ+21
        add a,(hl)
        ld (cmd_p+2),a
        ld a,2
        ld (cmd_p+3),a
        ld a,(SBJ_I)            ; DX = the scratch's x for the column (folded: lines 64 on at x + 80), DY its line
        cp SB_SL
        ld a,0
        jr c,sbt_dx
        ld a,SB_FX
sbt_dx:
        ld b,a
        ld a,(SBJ_J)
        rlca
        rlca
        rlca
        rlca
        add a,SB_SX
        add a,b
        ld (cmd_p+4),a
        ld a,(SBJ_I)
        and SB_SL-1
        add a,SB_SY&255
        ld (cmd_p+6),a
        ld a,SB_SY/256
        ld (cmd_p+7),a
        ld a,16
        ld (cmd_p+8),a
        ld a,(SBJ+22)
        ld (cmd_p+10),a
        ld a,(SBJ_J)            ; (the next column; past the last, the next lines)
        inc a
        ld hl,SBJ_NC
        cp (hl)
        jr c,sbt_j
        ld a,(SBJ_I)
        ld hl,SBJ+22
        add a,(hl)
        ld (SBJ_I),a
        xor a
sbt_j:
        ld (SBJ_J),a
        ld a,0D0h               ; (HMMM)
        jp sb_go

sbs_pic:                        ; 1: each entry's pieces meeting the band over the tiles (LMMM TIMP): those the job moves at
        ld a,(SBJ_I)            ; their wanted places, the others where they are drawn; (F8b5) folded, a second pass for
        cp SB_N                 ; the band's lines 64 on
        jr c,sbp1
        ld a,(SBJ_FD)
        or a
        jp z,sbs_next
        ld a,(SBJ_HF)
        or a
        jp nz,sbs_next
        inc a
        ld (SBJ_HF),a
        xor a
        ld (SBJ_I),a
        ld (SBJ_J),a
sbp1:
        ld c,a
        call sb_ents
        ld a,c
        call sb_bit
        ld b,a
        ld hl,SBJ_O
        and (hl)
        jr nz,sbp_nx            ; (its picture taken off: not drawn)
        ld a,(SBJ_M)
        and b
        jr z,sbp2
        push iy
        pop ix
sbp2:
        ld a,(ix+0)
        and (ix+1)
        inc a
        jr z,sbp_nx
        ld a,(ix+4)
        call sb_pcs             ; HL -> its pieces (their count first)
        ld a,(SBJ_J)
        cp (hl)
        jr nc,sbp_nx
        inc a
        ld (SBJ_J),a
        dec a
        ld e,a
        add a,a
        add a,e
        add a,a
        inc a
        ld e,a
        ld d,0
        add hl,de
        call sb_piece
        jr nc,sbs_pic
        ld a,098h               ; (LMMM, TIMP)
        jp sb_go
sbp_nx:
        ld hl,SBJ_I
        inc (hl)
        xor a
        ld (SBJ_J),a
        jr sbs_pic
sb_pcs:                         ; (F8b5) A = a kind: HL -> its pieces (a slab's one, a clamp's clamppic.inc cp_pcs)
        cp 2
        jr nc,spc_c
        ld hl,sb_pc_s
        ret
spc_c:
        sub 2
        add a,a
        ld e,a
        ld d,0
        ld hl,cp_pcs
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
sb_pc_s:   db 1, 0, 0, SBP_W, SBP_H, 0, 0   ; (its line: SB_PY, + SBP_H for facing 1)
sb_piece:                       ; IX -> an entry, HL -> one of its pieces (dx, dy, width, height, VRAM x, line - 512): C
        ld e,(hl)               ; and cmd_p's LMMM for its part in the band's pass (x: [max(px, bx0), min(px + w, bx1)),
        inc hl                  ; y: [max(py, wy0), min(py + h, wy1))), NC when none
        ld d,0
        push hl
        ld l,(ix+0)
        ld h,(ix+1)
        add hl,de
        ld (SBT),hl             ; (px)
        pop hl
        ld e,(hl)
        inc hl
        push hl
        ld l,(ix+2)
        ld h,(ix+3)
        add hl,de
        ld (SBT+2),hl           ; (py)
        pop hl
        ld a,(hl)
        ld (SBT+4),a            ; (w)
        inc hl
        ld a,(hl)
        ld (SBT+5),a            ; (h)
        inc hl
        ld a,(hl)
        ld (SBT+6),a            ; (its VRAM x)
        inc hl
        ld a,(hl)
        push af                 ; (its line - 512)
        ld a,(SBJ_C0)
        call sb_x16
        ld (SBU),hl             ; (bx0)
        ld de,(SBT)
        call sb_max
        ld (SBU+2),hl           ; (cx0)
        ld a,(SBT+4)
        ld l,a
        ld h,0
        add hl,de
        ex de,hl
        ld a,(SBJ_C0)
        ld hl,SBJ_NC
        add a,(hl)
        call sb_x16
        call sb_min
        ld de,(SBU+2)
        or a
        sbc hl,de
        jp m,sbp_none           ; (FIX40) signed: at the map's left edge the band starts at column 0 and a picture wholly
        jp z,sbp_none           ; left of it (x + width <= 0, a slab falling off the girder's end) has x1 - cx0 < 0. The
                                ; unsigned test (jp c) let it through as NX = 256 - the gap: an LMMM TIMP of the scratch's
                                ; own top lines over the band's lower ones, then copied onto the page (the user's escadas
                                ; replay, test139: the flight's top at x 0-79 under the girder, from 327.5 s, lasting)
        ld a,l
        ld (cmd_p+8),a          ; NX
        ld hl,(SBU+2)
        ld de,(SBT)
        or a
        sbc hl,de
        ld a,(SBT+6)
        add a,l
        ld (cmd_p),a            ; SX = its VRAM x + cx0 - px
        ld hl,(SBU+2)
        ld de,(SBU)
        or a
        sbc hl,de
        ld a,(SBJ_HF)
        or a
        ld a,l
        jr z,sbpx
        add a,SB_FX
sbpx:
        add a,SB_SX
        ld (cmd_p+4),a          ; DX = the scratch's x + cx0 - bx0 (+ 80 in the fold's pass)
        ld hl,(SBJ_Y0)
        ld a,(SBJ_HF)
        or a
        jr z,sbpy
        ld de,SB_SL
        add hl,de
sbpy:
        ld (SBU+6),hl           ; (wy0)
        ld de,(SBT+2)
        call sb_max
        ld (SBU+4),hl           ; (cy0)
        ld a,(SBT+5)
        ld l,a
        ld h,0
        add hl,de
        push hl                 ; (py + h)
        ld a,(SBJ_NL)
        ld l,a
        ld h,0
        ld de,(SBJ_Y0)
        add hl,de
        push hl                 ; (y0 + the band's lines)
        ld hl,(SBU+6)
        ld de,SB_SL
        add hl,de
        pop de
        call sb_min             ; (wy1)
        pop de
        call sb_min
        ld de,(SBU+4)
        or a
        sbc hl,de
        jr c,sbp_none
        jr z,sbp_none
        ld a,l
        ld (cmd_p+10),a         ; NY
        ld hl,(SBU+4)
        ld de,(SBT+2)
        or a
        sbc hl,de               ; (cy0 - py)
        pop af
        ld e,a
        ld d,2                  ; (a clamp's cell: page 2, 512 + its line)
        ld a,(ix+4)
        cp 2
        jr nc,sbpsy
        ld de,SB_PY
        rrca
        jr nc,sbpsy
        ld de,SB_PY+SBP_H
sbpsy:
        add hl,de
        ld (cmd_p+2),hl         ; SY
        ld hl,(SBU+4)
        ld de,(SBU+6)
        or a
        sbc hl,de
        ld a,l
        add a,SB_SY&255
        ld (cmd_p+6),a          ; DY = the scratch's line
        ld a,SB_SY/256
        ld (cmd_p+7),a
        scf
        ret
sbp_none:
        pop af
        or a
        ret

sbs_cp:                         ; 2-5 (A = 1-4): the band's halves onto the V9938's page being built (2, 3), then onto
        dec a                   ; the page shown (4, 5); a second half only when folded
        ld c,a
        and 1
        ld (SBJ_HF),a
        jr z,sbcp1
        ld a,(SBJ_FD)
        or a
        jp z,sbs_next
sbcp1:
        ld a,c
        cp 2
        jr nc,sbs_cp0
sbs_cp1:                        ; the page being built (none while its build is parked before the half's lines: bp_skip's
        ld a,(SBJ_PH)           ; test; its bands to come copy them from the page shown)
        or a
        jr nz,sbc1x
        inc a
        ld (SBJ_PH),a
        ld a,(bp_pk)
        or a
        jr z,sbc1g
        call sb_half
        ld a,e
        add a,d
        jr nc,sbc1k
        jr nz,sbc1g
sbc1k:
        ld a,(bp_sv+6)
        ld hl,bp_sv+10
        add a,(hl)
        ld b,a
        ld a,e
        cp b
        jp nc,sbs_next
sbc1g:
        ld c,1
        call sb_gc
sbc1x:
        call sb_vmcp            ; (NC: a part issued, more to come; C: its last part issued: the next step at the
        ret nc                  ; next call, the VDP idle again)
        jr sbs_adv
sbs_cp0:                        ; the page shown
        ld a,(SBJ_PH)
        or a
        jr nz,sbc0x
        inc a
        ld (SBJ_PH),a
        ld c,0
        call sb_gc
sbc0x:
        call sb_vmcp
        ret nc
sbs_adv:
        ld hl,SBJ_ST
        inc (hl)
        xor a
        ld (SBJ_PH),a
        ret
sb_half:                        ; (F8b5) E = the half SBJ_HF's first page line (low byte), D = its lines
        ld a,(SBJ_NL)
        ld d,a
        ld a,(SBJ_Y0)
        ld e,a
        ld a,(SBJ_HF)
        or a
        jr nz,sbh1
        ld a,d
        cp SB_SL+1
        ret c
        ld d,SB_SL
        ret
sbh1:
        ld a,e
        add a,SB_SL
        ld e,a
        ld a,d
        sub SB_SL
        ld d,a
        ret
sb_vmcp:
        ld a,FAR5_BANK
        ld hl,vm_copy5
        jp fx_far
sb_gc:                          ; C = the page (0 shown, 1 being built): gc_* for the band's copy
        xor a
        ld (gc_dir),a
        ld (gn_part),a
        ld (vm_vp),a
        ld a,c
        ld (gc_pg),a
        ld hl,(SBJ_X0)
        ld (gc_x),hl
        call sb_half
        ld a,e
        ld (gc_y),a
        ld a,d
        ld (gc_h),a
        ld a,(SBJ_W)
        ld (gc_w),a
        ld a,(SBJ_C0)
        call sb_x16
        ex de,hl
        ld hl,(SBJ_X0)
        or a
        sbc hl,de
        ld a,(SBJ_HF)
        or a
        ld a,l
        jr z,sbgc1
        add a,SB_FX
sbgc1:
        add a,SB_SX
        ld (gc_ox),a
        ld hl,SB_SY
        ld (gc_oy),hl
        ret
sb_go:                          ; A = the command: cmd_p's other bytes, then issued
        ld (cmd_p+14),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld hl,cmd_p
        jp vdp_cmd_go
; --- (F8b5) type $13, the clamp pair (obj_13 $48C0 after obj_13_act $1D8CC, REA; docs/dossiers/F8_map3.md 4.4), run in
; its block by en_step (msx/far6.asm tr_13's o13_tick), cur_slot 2 (block 3) or 3 (block 4). Its fields: en_ph bit 0 set
; up (+$3B bit 0), bit 1 closing (+$3B bit 1, kept once closed), bit 2 closed (+$3B bit 2), bit 3 triggered (+$29);
; en_ticks the delay (+$3E); en_svx its stop's x (+$3C); en_svf the windows won last heard (+$40; bit 7: its explosion
; asked); en_burst the closing sound's count (+$44). CL_G is the grip ($FFB3C6 bit 1), ST3_E his escape (bit 5).
x_o13:
        ld a,(en_dead)
        or a
        jp nz,o13_dead
        if V9K                  ; (nf5) his death in their grip ($9412, player_hit_check $18184: the grip's bit is on still): the new life
        ld a,(CL_G)             ; begins between them again, his state 3 at once, the pair 16 px on either side of him, $0E twice, and the
        or a                    ; window opens on that; in its first tick they break (o13nl below), 600 points each, and he goes on from his
        jr z,o13n               ; state 0 (MAME n5d4 917-921)
        ld a,(ST3_E)
        ld hl,r_state
        or (hl)
        ld hl,r_f236
        bit 6,(hl)
        jr nz,o13n
        or a
        jr nz,o13n
        ld (ST3_W),a
        ld a,3
        ld (r_state),a
        dec a
        ld (CL_G),a
        ld a,252                ; (s3_frame's, no window won: the picture's)
        ld (r_comp),a
        ld a,01Ch
        ld (r_body),a
o13n:
        endif
        ld hl,en_ph
        bit 0,(hl)
        jr nz,o13a
        set 0,(hl)              ; $1D8FE: frame 1, the delay 24, facing the variant - 1, its stop 68 px to the middle
        xor a
        ld (en_svf),a
        ld (en_burst),a
        if V9K
        ld (en_anim),a          ; (nf5: the sound's count; en_burst its class, +$27: 0 while they stand open, MAME n5kl 1235-1258: his
        endif                   ; shots fly through them, n5kl 1235-1245, his fist too, and they never touch him)
        inc a
        ld (en_frame),a
        ld a,24
        ld (en_ticks),a
        ld a,(en_var)
        dec a
        and 1
        ld (en_face),a
        ld hl,(en_x)
        ld de,68
        jr z,o13s
        ld de,-68
o13s:
        add hl,de
        ld (en_svx),hl
o13a:
        ld a,(en_ph)            ; $1D93E: not triggered nor closed, |ry - y| <= 64 and his x within 16 px of its x + 88
        and 00Ch                ; (facing 0; x - 88 facing 1): triggered
        jr nz,o13b
        call o13_dy
        ld de,65
        or a
        sbc hl,de
        jr nc,o13b
        ld hl,(en_x)
        ld de,88
        ld a,(en_face)
        or a
        jr z,o13t
        ld de,-88
o13t:
        add hl,de
        ld de,(rx)
        or a
        sbc hl,de
        call abs_hl
        ld de,17
        or a
        sbc hl,de
        jr nc,o13b
        ld hl,en_ph
        set 3,(hl)
o13b:
        ld a,(en_ph)            ; $1D9C8: triggered, not closing nor closed: the delay's 25th tick frame 2, closing
        and 00Eh
        cp 008h
        jr nz,o13c
        ld hl,en_ticks
        ld a,(hl)
        dec (hl)
        or a
        jr nz,o13c
        ld a,2
        ld (en_frame),a
        if V9K
        ld a,8                  ; (nf5; $1D9C8) from here on his shots and his fist meet them
        ld (en_burst),a
        endif
        ld hl,en_ph
        set 1,(hl)
o13c:
        ld hl,0                 ; $1D9FA: no speed; closing (triggered, bit 1, not closed): 0.578 px a tick to the middle
        ld (en_vx),hl           ; ($9400 in 16.16), sound $19 every 5 ticks, closed at its stop
        ld a,(en_ph)
        and 00Eh
        cp 00Ah
        jr nz,o13d
        ld hl,00094h
        ld a,(en_face)
        or a
        jr z,o13v
        ld hl,-00094h
o13v:
        ld (en_vx),hl
        if V9K
        ld hl,en_anim
        else
        ld hl,en_burst
        endif
        ld a,(hl)
        dec (hl)
        or a
        jr nz,o13v1
        ld (hl),4
        ld a,019h
        call sfx
o13v1:
        ld hl,(en_x)
        ld de,(en_svx)
        or a
        sbc hl,de
        jr nz,o13d
        ld hl,en_ph
        set 2,(hl)
o13d:
        ld a,(en_ph)            ; $1DAFE: bit 1 and |ry - y| <= 64: the push ($1DB32 facing 0: 0 <= rx - x < 16 gives
        bit 1,a                 ; 16 - (rx - x); $1DB5A facing 1: -16 <= rx - x < 0 gives -(rx - x + 16)) replaces his
        jr z,o13e               ; x step (player_move_by $182BA) in his next tick (F8b6, MAME: the push computed from his
        ld a,(r_state)          ; moved x and the clamp's x before its move, stored in CL_P; x_sb_tick applies it)
        if V9K
        cp 5                    ; (hw61: $1DAFE asks for no state of his; 5 and 6 have no move, and a push from them would wait for the
        else                    ; new life's first tick. His moves take it: msx/v9k/v9gate5.asm j5i_ax)
        cp 2
        endif
        jr nc,o13e
        call o13_dy
        ld de,65
        or a
        sbc hl,de
        jr nc,o13e
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        ld a,(en_face)
        or a
        jr nz,o13p1
        ld a,h
        or a
        jr nz,o13e
        ld a,l
        cp 16
        jr nc,o13e
        neg
        add a,16
        jr o13p
o13p1:
        ld a,h
        inc a
        jr nz,o13e
        ld a,l
        cp 0F0h
        jr c,o13e
        add a,16
        jr z,o13e               ; (0: no push)
        neg
o13p:
        ld (CL_P),a             ; (F8b6, MAME: the push this tick, his next tick's x step: x_sb_tick)
o13e:
        ld a,(en_ph)            ; $1DA64: closed, his state 3, |ry - y| <= 32: its x his - T[windows won] (facing 0) or
        bit 2,a                 ; + T (facing 1) at once (T $1DAFA: 16, 21, 28); sound $0E when the windows won
        jr z,o13f               ; change, but after his escape
        ld a,(r_state)
        cp 3
        jr nz,o13f
        call o13_dy
        ld de,33
        or a
        sbc hl,de
        jr nc,o13f
        ld a,(ST3_W)
        cp 3
        jr c,o13w
        inc a                   ; (F8b6) FFh, his death asked: T's byte 255, $1DBF9's 54 (REA; MAME's death run: the pair
        jr nz,o13f              ; at his x -+ 54 on his last tick in state 3, sound $0E)
        ld de,54
        jr o13w1
o13w:
        ld e,a
        ld d,0
        ld hl,o13_tab
        add hl,de
        ld e,(hl)
o13w1:
        ld hl,(rx)
        or a
        sbc hl,de
        ld a,(en_face)
        or a
        jr z,o13g
        add hl,de
        add hl,de
o13g:
        ld de,(en_x)
        or a
        sbc hl,de
        ld h,l
        ld l,0
        ld (en_vx),hl
        ld a,(ST3_E)
        or a
        jr nz,o13f
        ld a,(ST3_W)
        and 07Fh                ; (F8b6: FFh kept as 7Fh, bit 7 the explosion's flag)
        ld hl,en_svf
        cp (hl)
        jr z,o13f
        ld (hl),a
        ld a,00Eh
        call sfx
o13f:
        if V9K == 0             ; (nf5: o13n and o13nl are the arcade's way)
        ld a,(CL_G)             ; (I: $9412's new life sets bit 5 too: his state 0 again with the grip on and no
        or a                    ; grip asked)
        jr z,o13f1
        ld a,(r_state)
        or a
        jr nz,o13f1
        ld a,(r_f236)
        bit 6,a
        jr nz,o13f1
        ld a,1
        ld (ST3_E),a
        endif
o13f1:
        ld a,(ST3_E)            ; obj_13 $48C0: bit 5 (his escape): both take 64 and die, v2 clears it; no partner:
        or a                    ; the grip off
        jr nz,o13_free
        ld a,(en_var)           ; v1 closed with v2 closed: the grip (bit 1), his state 3 (as map 4's cl_catch; I: on
        cp 1                    ; the ground or in the air)
        if V9K
        jr nz,o13nl
        else
        ret nz
        endif
        ld a,(en_ph)
        bit 2,a
        ret z
        call o13_mate
        ret nc
        ld de,en_ph-en_type
        add hl,de
        bit 2,(hl)
        ret z
        ld a,(CL_G)
        or a
        ret nz
        if V9K
        ld hl,r_f236            ; (hw61) in a new life's 128 ticks without losses ($FFB54F) $9412 lets him go in this very tick, whatever
        ld a,(r_invul)          ; he does, and both break in the next: he is never held (MAME e13 1786-1787). So ends nearly every death
        cp 33                   ; between a pair that closes. (The port's last 33 are over by then in the arcade: its objects take a turn
        jr nc,o13gr             ; more in a new life's first tick, then stand for 34 while he draws his gun; MAME q1c let go, q2c held)
        bit 6,(hl)              ; ($18184 asks for nothing while a change of his state waits, $FFB236 bit 6: he who lands or leaves the
        ret nz                  ; ground in the very tick in which they close is in that state for a tick first (held in the air then, 5 px
        ld a,(r_state)          ; up), and an asked death stays: they ask again in their next tick)
        cp 5                    ; (hw61: from a knock and from his state 2 too: $497A asks for nothing, and $18184 puts state 3 before 4;
        ld a,1                  ; while he dies the grip's bit alone: his new life begins in their grip and they break at once, o13n
        ld (CL_G),a             ; above, MAME: a death in the closing tick and one 8 ticks before it)
        ret nc
        xor a
        ld (ST3_W),a            ; (ST3_E is 0 here)
        ld a,3
o13g1:  ld (r_next),a
        set 6,(hl)
        ret
o13gr:  ld a,2                  ; (the second clamp's turn, this tick's next, sets bit 5: o13nl)
        ld (CL_G),a
        xor a
        jr o13g1
        else
        ld a,(r_state)
        cp 2
        ret nc
        ld a,1
        ld (CL_G),a
        xor a
        ld (ST3_E),a
        ld (ST3_W),a
        ld a,3
        ld (r_next),a
        ld hl,r_f236
        set 6,(hl)
        ret
        endif
        if V9K
o13nl:  ld a,(CL_G)             ; (nf5) v2, the second of the two: both stand at his sides in the new life's grip: bit 5, his state 0 asked
        cp 2                    ; ($9412, the grace's ticks), for the next tick
        ret nz
        dec a
        ld (ST3_E),a
        dec a
        ld (r_next),a
        ld hl,r_f236
        set 6,(hl)
        ret
        endif
o13_free:                       ; (CR1) through fx_keep: at its death en_damage's score_add and hop map the type bank
        ld a,64                 ; (FAR6) at A000h and leave it there (msx/enemies.asm tyx); a plain call returned into
        ld hl,en_damage         ; FAR6's bytes at this address (its weapon 3 loop: RAM written at random, the crash
        call fx_keep            ; on map 3's course at tick 1118)
        ld a,(en_var)
        cp 1
        jr z,o13r1
        xor a
        ld (ST3_E),a
        if V9K                  ; (nf5) the grip is off in this tick (MAME n5c 1949: $FFB3C6 06h, then 0): kept to the next one, the dead
        ld (CL_G),a             ; clamps asked his state 0 again (o13_dead) over the fall of a catch in the air (a tick late, 2 px on)
        endif
o13r1:
        call o13_mate
        ret c
        xor a
        ld (CL_G),a
        ret
o13_dead:                       ; ($48C0 with +$16) dead with the grip on: the grip off, his state 0 asked; then as
        ld a,(CL_G)             ; msx/far10.asm o8_dead: hidden, sound $25 once, the explosion asked (msx/boom.asm)
        or a
        jr z,o13d1
        xor a
        ld (CL_G),a
        ld (r_next),a
        ld hl,r_f236
        set 6,(hl)
o13d1:
        ld a,1
        ld (en_hid),a
        if V9K                  ; (nf5: its explosion and $25 come in the kill's tick: msx/far6.asm td_boom)
        ret
        else
        ld hl,en_svf
        bit 7,(hl)
        ret nz
        set 7,(hl)
        ld a,025h
        call sfx
        ld a,(ED_PH)
        or a
        ret nz
        ld hl,BM_Q0
        ld a,(hl)
        inc hl
        or (hl)
        dec hl
        jr z,o13d2
        ld hl,BM_Q1
        ld a,(hl)
        inc hl
        or (hl)
        dec hl
        ret nz
o13d2:
        ld de,(en_x)
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld a,(en_y)
        ld (hl),a
        ret
        endif
o13_dy:                         ; HL = |ry - its y|
        ld hl,(ry)
        ld de,(en_y)
        or a
        sbc hl,de
        jp abs_hl
o13_mate:                       ; C, HL -> the other clamp block's en_type when it holds a clamp of the other variant
        ld a,(cur_slot)         ; (obj_find_tv $4984); NC none
        cp 2
        ld a,4
        jr z,om1
        dec a
om1:
        ld b,a
        call sb_on
        ld a,(hl)
        or a
        ret z
        ld a,b
        call sb_blk
        ld a,(hl)
        cp 013h
        jr nz,om_no
        push hl
        ld de,en_var-en_type
        add hl,de
        ld a,(en_var)
        xor (hl)
        pop hl
        cp 3
        jr nz,om_no
        scf
        ret
om_no:
        or a
        ret
o13_tab:   db 16, 21, 28        ; $1DAFA: his grip's half-width by the windows won

x_end17:
        if x_end17-0B800h > 0
        error "msx/far17.asm: the code reaches B800h (the MSX Pico+ rule)"
        endif
