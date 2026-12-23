; msx/fighters.inc: the fixed fighters, the wall turret $1F and the floor spike $17 (F10b-M6b3; msx/far23.asm's header
; tells their pictures and logic), and every map's fighter tables (ff_tab.inc). Included by msx/far23.asm in M6_ON 0
; builds (main's code byte for byte) and by msx/far28.asm in M6_ON 1 builds (M6b3b: map 6's 1,321 B of tables did
; not fit FAR23).
        include "ff_tab.inc"    ; (tools/mkrom.py ff_table: by map 2-7, the fighters' records)

FR_TYPE:   equ 0                ; a record (tools/mkrom.py FF_ROM): its type ($1F, $17),
FR_VAR:    equ 1                ;   variant,
FR_X:      equ 2                ;   x, y (words: the spawn list's, trigger + offset),
FR_Y:      equ 4
FR_TX:     equ 6                ;   its trigger's x, y (words),
FR_TY:     equ 8
FR_E:      equ 10               ;   its energy by the Difficulty,
FR_COL:    equ 11               ;   its column (x - 7 - 256) / 16,
FR_ROW:    equ 12               ;   its column's top row
FR_LEN:    equ 13
FS_F:      equ 0                ; its logic (FF_S): bits 0-1 the turret's state (+$38), bit 2 spawned, bit 3 dead, bits
FS_T:      equ 1                ;   4-5 its ticks (+$3A) & 3, bit 6 this punch has hit it; the turret's +$1C, the spike's
FS_C:      equ 2                ;   step ticks (+$1C); the turret's shots to fire (+$3C), the spike's step (+$19); the
FS_FR:     equ 3                ;   picture wanted (its frame while drawn, 0 none); its energy
FS_E:      equ 4
        if FR_LEN-FF_ROM
        error "msx/far23.asm: FR_LEN is not tools/mkrom.py's FF_ROM"
        endif

x_ff_hook:                      ; (F10b2: msx/ramx.asm sd_hook, through msx/scroll.asm sdh_ff's fx_far; the fixed code
        ex de,hl                ; had no room) C = 40h + a fixed fighter, DE -> its cell's words (the map's own tile,
        ld a,c                  ; its run's first, its place j in its column; in the blob at 8000h): DE = its tile by
        and 03Fh                ; its state s in the map's words (FF_MP): s <= j the map's own, else the run's first
        add a,a                 ; + s - j - 1; NZ
        add a,FF_MP&255
        ld e,a
        if M7_ON                ; (F12a5) the map's page (map 7's FF_MP7)
        ld a,(FF_BASE+1)
        ld d,a
        else
        ld d,FF_MP/256
        endif
        if M6_ON
        ld a,(st_map)           ; (M6S2c B0) the vertical maps (st_map >= 6; M6S2d): the state on the pages (FF_SH). The
        cp 6                    ; row job drew the state wanted (FF_MP) while the cells' job waited on a meet (dc's course:
        jr c,fhk_mp             ; fighter 19 at ring row 41, FF_MP 3 and FF_SH 4 for 45+ ticks), so that cell disagreed
        inc e                   ; with the fighter's others and with the checks; x_ff_job's copies now end with FF_SH =
                                ; FF_MP at once (ffj_sh). Maps 1-5 keep main's logic (FIX26's m6check: map 5's st_edh)
fhk_mp:
        endif
        ld a,(de)
        inc hl
        inc hl
        inc hl
        inc hl
        sub (hl)
        dec hl
        dec hl
        dec hl
        dec hl
        jr z,fhk_t
        jr nc,fhk_run
        xor a
        jr fhk_t
fhk_run:
        dec a
        inc hl
        inc hl
fhk_t:
        add a,(hl)
        ld e,a
        inc hl
        ld a,(hl)
        adc a,0
        ld d,a
        or h                    ; (HL in the blob at 8000h: NZ)
        ret

x_ff_job:                       ; (F10b4: msx/solids.asm sdf_go, through fx_far, at the fighters' solid's job's start: cr_jc
        ld a,(show_pending)     ; 0, cr_js 1, the VDP idle; FAR6's 46-cell walk until F10b4) the cells that change of the
        or a                    ; fighters whose FF_MP differs from FF_SH, in one picture as FAR6's burst (F7t1c): nothing
        jr nz,ffj_wait          ; while a picture waits; a dry pass (sd_meet once a cell: none may lie under a box the VDP
        inc a                   ; drew), then each cell's copies (the page being built, then the shown one or the ring),
        call ffj_walk           ; each issued as the last ends. Z, NC: the job done (cr_jk 0), or waiting (sd_wv: feed_step's
        jr nz,ffj_wait          ; fs0 tries again at the next VBL; cr_jc and cr_js kept). FAR6's job temporaries (sd_tbc,
        ld a,2                  ; sd_thl, sd_k1s) and one word on the stack hold the walk
        call ffj_walk
        call vdp_wait           ; (SPD4 V1) its last copy ended: the job ends with the VDP idle, as before
        xor a
        ld (sd_rb),a
        ld a,(FF_K)
        add a,(H_BLK+SDO_SH)&255
        ld l,a
        adc a,(H_BLK+SDO_SH)/256
        sub l
        ld h,a
        ld a,(cr_jst)           ; (the solid's state on the pages, as sdd1)
        ld (hl),a
        if M6_ON
        ld a,(st_map)           ; (M6S2d) the vertical maps only (st_map >= 6)
        cp 6
        call nc,ffj_sh
        endif
        xor a
        ld (cr_jk),a
        ret
        if M6_ON
ffj_sh:                         ; (M6S2c B0, maps >= 6) the copies done: each FF_MP into its FF_SH at once (ff_pic did it at
        xor a                   ; (SPD2 F1: the change list empty)
        ld (FF_CN),a
        call ff_map             ; the next tick: a row drawn between took the old state through x_ff_hook's FF_SH)
        ret z
        ld b,(hl)
        if M7_ON
        ld hl,(FF_BASE)
        else
        ld hl,FF_MP
        endif
ffjs1:
        ld a,(hl)
        inc l
        ld (hl),a
        inc l
        djnz ffjs1
        ret
        endif
ffj_wait:                       ; (as sdf_wait)
        xor a
        ld (sd_rb),a
        ld (sd_mst),a
        ld a,(vbl_count)
        ld (sd_wv),a
        xor a
        ret

ffj_walk:                       ; A = the pass, 1 dry (NZ: a cell meets a box drawn) or 2 the copies: each fighter whose
        ld (sd_rb),a            ; FF_MP differs from FF_SH, its places j below the larger state (at most its cells, as
        call ff_map             ; ff_meet), each whose tile differs (sdf_mine's test)
        ret z
        ld b,(hl)
        inc hl
        ld (FF_REC),hl
        ld c,0
        ld (sd_tbc),bc          ; (B the fighters left, C the index)
        ld a,(st_map)
        add a,a
        add a,(ff_ctab-4)&255
        ld l,a
        adc a,(ff_ctab-4)/256
        sub l
        ld h,a
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld (sd_thl),hl          ; (its cells' tiles: tools/mkrom.py ff_ctab)
        if M6_ON
        xor a                   ; (SPD2 F1) the change list's records only, in their order (ff_pic's marks: each record
        ld (FF_CP),a            ; whose FF_MP differs from its FF_SH), each found at once: FF_REC by its index, sd_thl
ffw_l:                          ; by its slot's FF_SCI, sd_tbc as main's walk left them (the same bytes at a tick's start)
        ld a,(FF_CP)
        ld e,a
        ld a,(FF_CN)
        sub e
        jp z,fwl_end
        ld a,e
        inc a
        ld (FF_CP),a
        add a,FF_CN&255
        ld l,a
        ld h,FF_CN/256          ; (the list in one page: msx/ram.inc)
        ld c,(hl)               ; C = its index
        call ff_map             ; HL -> the map's count (A, DE spent)
        ld a,(hl)
        sub c
        ld b,a                  ; B = the records from it on
        ld (sd_tbc),bc
        inc hl
        push hl
        ld l,c
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        add hl,hl
        add hl,de               ; its index x 13
        if FR_LEN-13
        error "msx/fighters.inc: ffw_l takes FR_LEN 13"
        endif
        pop de
        add hl,de
        ld (FF_REC),hl
        ld a,c
        add a,FF_ST&255
        ld l,a
        ld h,FF_ST/256          ; (FF_ST in one page: msx/ram.inc)
        ld a,(hl)               ; 1 + its slot (a record listed keeps its slot: its picture has not settled)
        add a,(FF_SCI-1)&255
        ld l,a
        ld h,FF_SCI/256
        ld l,(hl)
        ld h,0
        add hl,hl
        add hl,hl               ; its first cell's 4 bytes in ff_ctab
        ex de,hl
        ld a,(st_map)
        add a,a
        add a,(ff_ctab-4)&255
        ld l,a
        adc a,(ff_ctab-4)/256
        sub l
        ld h,a
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        add hl,de
        ld (sd_thl),hl
        endif
ffw_f:
        ld a,c
        add a,a
        add a,FF_MP&255
        ld l,a
        if M7_ON                ; (F12a5) the map's page (map 7's FF_MP7)
        ld a,(FF_BASE+1)
        ld h,a
        else
        ld h,FF_MP/256
        endif
        ld a,(hl)
        inc l
        cp (hl)
        jp z,ffw_nf
        jr nc,ffw_mx
        ld a,(hl)
ffw_mx:
        ld e,a                  ; E = the larger state
        ld hl,(FF_REC)
        ld d,1                  ; D = its cells (tools/levelprops.py FIGHTER_CELLS: $1F 1, $17 5)
        ld a,(hl)
        cp 01Fh
        jr z,ffw_n1
        if M6_ON
        cp 018h                 ; (M6b4b) the laser: its 7 cells, every one walked (its state 1 shows the top cell
        ld d,7                  ; alone, the walk's places below the larger state would miss it)
        jr nz,ffw_n5
        ld e,d
        jr ffw_n1
ffw_n5:
        endif
        ld d,5
ffw_n1:
        ld a,d
        cp e
        jr nc,ffw_pl
        ld e,a
ffw_pl:
        push de                 ; (D the cells, E the places, while its places are walked)
        xor a
        ld (sd_k1s),a           ; (j)
ffw_j:
        if M6_ON
        push af
        call ff_q               ; (M6b4b) FF_Q: cell A's place j for ffj_tile
        pop af
        endif
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,(sd_thl)
        add hl,de               ; HL -> place j's tiles
        ld a,(sd_tbc)
        add a,a
        add a,FF_MP&255
        ld e,a
        if M7_ON                ; (F12a5) the map's page (map 7's FF_MP7)
        ld a,(FF_BASE+1)
        ld d,a
        else
        ld d,FF_MP/256
        endif
        ld a,(de)
        call ffj_tile
        push bc
        inc e
        ld a,(de)
        call ffj_tile
        pop hl
        or a
        sbc hl,bc
        jp z,ffw_nj             ; (the same tile on the pages: not copied)
        add hl,bc
        ld (cr_tile),hl
        ld hl,(FF_REC)
        ld de,FR_COL
        add hl,de
        ld a,(hl)               ; its column: the cell's strip (sdf_mine's: map x, 16, column)
        ld (cr_strip+3),a
        ld e,a
        ld d,0
        ex de,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld (cr_strip),hl
        ex de,hl
        ld a,16
        ld (cr_strip+2),a
        inc hl
        pop de
        push de
        ld a,d
        add a,(hl)              ; its top row + its cells - 1 - j
        dec a
        ld hl,sd_k1s
        sub (hl)
        ld (cr_row),a
        ld a,(st_flags)         ; (the vertical maps: its row drawn, dr0 to dr1; else its row's job draws it)
        rrca
        jr nc,ffw_rok
        ld a,(cr_row)
        ld hl,dr0
        cp (hl)
        jp c,ffw_nj
        ld hl,dr1
        cp (hl)
        jr z,ffw_rok
        jp nc,ffw_nj
ffw_rok:
        ld a,(sd_rb)
        dec a
        jr nz,ffw_cp
        ld a,mt10&255           ; the dry pass: under a box drawn by the VDP, or a job of theirs half done (msx/far10.asm
        call f10c               ; sd_meet): the job waits
        jr nz,ffw_met
        if RBV
        call rj_cmeet           ; (F10f4) under the dome robots' pictures (msx/rbjob.inc; f10e3.md 3: the cell gap)
        jr nz,ffw_met
        endif
        ld hl,(cr_strip)        ; (F10c4b) a play-field object's job under way over the cell (msx/field.asm fo_jmeet):
        ld a,(cr_row)           ; its scratch holds the cell's old tile already, and its copies would put that back
        add a,a                 ; over the new one (m5j on the HB-F1XDJ at 55.46 s: 2 px of the old tile beside the
        add a,a                 ; new). The job waits, as the grenades' and the explosion's do (msx/field.asm's rule)
        add a,a
        add a,a
        ld b,16
        ld e,b
        call fo_jmeet
        jr nz,ffw_met
        if M6_ON
        call ff_cgm             ; (M6b5) under a cage's box drawn: 2, a meeting the copies cannot keep, waits
        cp 2
        jr nz,ffw_cgd
        or a
        jr ffw_met
ffw_cgd:
        endif
        ld a,(sd_mo)            ; (F5x: the mover's box drawn alone over it: FAR6's mover's cache is not taken here, the
        or a                    ; job waits as before F5x)
        jp z,ffw_nj
ffw_met:
        pop de
        ret
ffw_cp:
        if M6_ON
        call ff_cgm             ; (M6b5) under a cage's box drawn (1): its first byte into the block's cache, then each
        cp 1                    ; side's copy split (fcg_side)
        jr nz,ffw_cg0
        call fcg_cache
        ld a,1
        jr ffw_cg1
ffw_cg0:
        xor a
ffw_cg1:
        ld (FG_M),a
        endif
        ld a,1                  ; the copies: side 1 (the page being built), then 0 (the shown one or the ring)
ffw_sd:
        ld (cr_js),a
        ld ix,cr_strip
        ld hl,sd_fw             ; (msx/ramx.asm x_sd_fw maps FAR6 after fo_where: fx_keep maps this bank back)
        call fx_keep            ; Z: that page shows it, DE = its x there, fo_pg the page
        jr nz,ffw_ns
        ld (cr_cb+4),de         ; DX (sdf_free's command)
        ld a,(cr_row)
        add a,a
        add a,a
        add a,a
        add a,a
        ld (cr_cb+6),a          ; DY = 16 row, on its page
        ld a,(fo_pg)
        ld (cr_cb+7),a
        ld de,(cr_tile)
        ld hl,tc_slot           ; (SPD4 V1) a tile the cache lacks is loaded by the CPU with the VDP idle (msx/tiles.asm):
        add hl,de               ; the copy before may still run, as the walk no longer waits on each one
        ld a,(hl)
        inc a
        call z,vdp_wait
        call tc_get             ; A = its slot in the tile cache
        ld e,a
        and 15
        rlca
        rlca
        rlca
        rlca
        ld (cr_cb),a            ; SX = 16 (slot mod 16)
        ld a,e
        and 0F0h
        ld (cr_cb+2),a          ; SY = 512 + 16 (slot / 16)
        ld a,2
        ld (cr_cb+3),a
        ld hl,16
        ld (cr_cb+8),hl
        ld (cr_cb+10),hl
        xor a
        ld (cr_cb+1),a
        ld (cr_cb+12),a
        ld (cr_cb+13),a
        ld a,0D0h
        ld (cr_cb+14),a
        if M6_ON
        ld a,(FG_M)
        or a
        jp nz,fcg_side
        endif
        ld hl,cr_cb
        call vdp_cmd            ; (SPD4 V1) issued once the last command ends: the walk does not wait on this one
ffw_ns:
        ld a,(cr_js)
        sub 1
        jr nc,ffw_sd
        jp ff_fop               ; (F10d4) the cell into the field caches that hold it, then on
ffw_nj:
        ld hl,sd_k1s
        inc (hl)
        pop de
        ld a,e
        cp (hl)
        ld a,(hl)
        push de
        jp nz,ffw_j
        pop de
ffw_nf:
        if M6_ON
        jp ffw_l                ; (SPD2 F1) the list's next record (M6b5's scan of every record is gone)
fwl_end:
        xor a
        ret
        else
        ld hl,(FF_REC)
        ld de,FR_LEN
        add hl,de
        ld (FF_REC),hl
        ld hl,(sd_thl)
        ld de,FF_CSTEP
        add hl,de
        ld (sd_thl),hl
        ld bc,(sd_tbc)
        inc c
        dec b
        ld (sd_tbc),bc
        jp nz,ffw_f
        xor a
        ret
        endif

        if M6_ON
; (M6b5) The cages of maps 6-7 (msx/cagevdp.asm: two blocks, LVD and CG2, each +0 the box drawn's map x (word, even),
; +2 its first page line, +3 its width (0: none), +4 its lines, +11 its cache's origin, +12 its lift (bits 0-3) and its
; cache (bit 7)) keep the background under a cage drawn in a cache, which the block's next job lays back. sd_meet tests
; a cage's job's union, not the boxes drawn: a cell redrawn under one came back old with the cage's next move, and its
; copy covered the cage's column (M6b3c: lift 3's box's last byte, map x 496-497, over the wall turret's columns 0-1;
; checkframe 402/430). ff_cgm: the block whose box drawn meets the cell (cr_strip's map x, cr_row's line): A = 0 none;
; 1 the box's last byte is the cell's first and the cage's column 31 lies on the cell's column 0 (opaque on all 80
; rows: tools/msxcage.py's picture), map 6's only meeting (both shafts' boxes, x - 15 odd): the cell's rows FG_C0 to
; FG_C1 - 1 lie under the box, from its row FG_U, and FG_CX, FG_CL place the cell's first byte in the block's cache;
; 2 any other meeting: the job waits, sd_meet's rule. A cell meets one block at most (a shaft's cages lie 128 px
; apart, 80 lines each; the shafts 448 px). BC, DE, HL spent; IX kept.
ff_cgm:
        ld a,(st_flags)         ; (the vertical maps' cages only)
        rrca
        jr nc,fcg_0
        ld a,(lf_n)
        or a
        jr z,fcg_0
        if M7_ON                ; (F12a2) the rest in FAR29 (msx/cgmeet.inc), maps 6-7 only: FAR28 full with map 7's tables
        ld a,FAR29_BANK
        ld hl,FAR_AT+21         ; (msx/far29.asm j29_cgm)
        jp fx_far
fcg_0:
        xor a
        ret
fcg_cache:
        ld a,FAR29_BANK
        ld hl,FAR_AT+24         ; (j29_cgc)
        jp fx_far
fcg_side:
        ld a,FAR29_BANK
        ld hl,FAR_AT+27         ; (j29_cgs: its copies; then the walk's next cell here)
        call fx_far
        jp ffw_ns
        else
CGM_FAR:   equ 0
        include "cgmeet.inc"
        endif
        endif

ffj_tile:                       ; A = a state s, HL -> place j's words (sd_k1s j): BC = its tile, s <= j the map's own,
        push hl                 ; else the run's first + s - j - 1 (x_ff_hook's rule; A spent, DE, HL kept)
        ld b,a
        if M6_ON
        ld a,(FF_Q)             ; (M6b4b) the cell's place by its type (ff_q)
        else
        ld a,(sd_k1s)
        endif
        ld c,a
        ld a,b
        sub c
        jr z,fjt_own
        jr c,fjt_own
        dec a
        inc hl
        inc hl
        add a,(hl)
        ld c,a
        inc hl
        ld a,(hl)
        adc a,0
        ld b,a
        pop hl
        ret
fjt_own:
        ld c,(hl)
        inc hl
        ld b,(hl)
        pop hl
        ret
        if M6_ON
ff_q:                           ; (M6b4b) A = a cell p of the fighter at FF_REC (0 its lowest): FF_Q its place j
        push hl                 ; (tools/levelprops.py fighter_place): the laser's top cell (p 6) 0, its six below 1;
        ld hl,(FF_REC)          ; the turret's and the spike's p (A spent; BC, DE, HL kept)
        ld l,(hl)
        cp 6
        ld h,a
        ld a,l
        jr z,fq6
        cp 018h
        ld a,h
        jr nz,fq_x
        ld a,1
        jr fq_x
fq6:
        cp 018h
        ld a,h
        jr nz,fq_x
        xor a
fq_x:
        ld (FF_Q),a
        pop hl
        ret
ff_sci:                         ; (SPD2 F1, at a spawn) C = the slot of the record at FF_REC: FF_SCI + C its first cell
        push bc                 ; in ff_ctab, the cells of the map's records before it (the turret 1, the spike 5, the
        call ff_map             ; laser 7: tools/mkrom.py ff_ctab, main's walk's sd_thl); A, DE, HL spent
        inc hl
        ld de,(FF_REC)
        ld b,0
fsc1:
        ld a,l
        cp e
        jr nz,fsc2
        ld a,h
        cp d
        jr z,fsc_x
fsc2:
        ld a,(hl)
        inc b
        cp 01Fh
        jr z,fsc3
        inc b
        inc b
        inc b
        inc b
        cp 018h
        jr nz,fsc3
        inc b
        inc b
fsc3:
        ld a,l
        add a,FR_LEN
        ld l,a
        jr nc,fsc1
        inc h
        jr fsc1
fsc_x:
        ld a,b
        pop bc
        ld hl,FF_SCI
        ld e,c
        ld d,0
        add hl,de
        ld (hl),a
        ret
        endif

ff_map:                         ; HL -> the map's table (count, records), Z: none (A, DE spent)
        ld a,(st_map)
        sub 2
        jr c,ffm_no
        add a,a
        ld e,a
        ld d,0
        ld hl,ff_tab
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or h
        ret
ffm_no:
        xor a
        ret

x_ff_init:                      ; (x_sd_init's end, the solids set up) each fighter not spawned, its picture state
        if RBV
        if M6_ON                ; (M6b3b) in FAR28: FAR23's rb_init through fx_far
        ld a,FAR23_BANK
        ld hl,rb_init23
        call fx_far
        else
        call rb_init            ; (F10f2) map 5: the dome robots' blocks free
        endif
        endif
        call ff_map             ; the arcade's first frame (the turret's 1: drawn from its spawn, off the view's right
        ret z                   ; edge; the spike's 0: hidden), on the pages and in the map's words; the solid of
        if M7_ON                ; (F12a5) the pairs' home: map 7's 96 rows fill FF_MP's (msx/ram.inc FF_MP7)
        push hl
        ld hl,FF_MP
        ld a,(st_map)
        cp 7
        jr c,ffb_7
        ld hl,FF_MP7
ffb_7:
        ld (FF_BASE),hl
        pop hl
        endif
        ld b,(hl)               ; kind 5 found
        inc hl
        ld (FF_LOR),hl          ; (PACE2) x_ff_tick's first fighter: the map's first
        if M6_ON
        if M7_ON
        ld de,(FF_BASE)
        else
        ld de,FF_MP             ; (M6b3) the stream: each record waiting (FF_ST 0), its picture its first frame (the
        endif
        push hl                 ; turret's 1, the spike's 0) in FF_MP and FF_SH; its logic (FS_*) set at its spawn
        ld hl,FF_ST             ; (fsw_s0) as main's here; every slot free
ffi1:
        ld (hl),0
        inc hl
        ex (sp),hl
        ld a,(hl)               ; FR_TYPE
        cp 01Fh
        ld a,1
        jr z,ffi2
        xor a
ffi2:
        ld (de),a
        inc de
        ld (de),a
        inc de
        push de
        ld de,FR_LEN
        add hl,de
        pop de
        ex (sp),hl
        djnz ffi1
        pop hl
        ld hl,FF_OWN
        ld b,FF_SLOTS
ffi6:
        ld (hl),0FFh
        inc hl
        djnz ffi6
        xor a
        ld (FF_LIVE),a
        ld (FF_PEAK),a
        ld (FF_OVF),a
        else
        ld ix,FF_S
        if M7_ON
        ld de,(FF_BASE)
        else
        ld de,FF_MP
        endif
ffi1:
        push bc
        xor a
        ld (ix+FS_F),a
        ld (ix+FS_T),a
        ld (ix+FS_C),a
        ld a,(hl)               ; FR_TYPE
        cp 01Fh
        ld a,1
        jr z,ffi2
        xor a
ffi2:
        ld (ix+FS_FR),a
        ld (de),a               ; (FF_MP, then FF_SH: F10b2's interleaved pair)
        inc de
        ld (de),a
        inc de
        push de
        ld de,FR_E
        add hl,de
        ld a,(hl)
        ld (ix+FS_E),a
        ld de,FR_LEN-FR_E
        add hl,de
        ld de,FF_LEN
        add ix,de
        pop de
        pop bc
        djnz ffi1
        endif
        xor a
        ld (FF_JOB),a
        ld (FF_COOL),a
        if M6_ON
        ld (FF_CN),a            ; (SPD2 F1) the change list empty: every FF_MP is its FF_SH
        endif
        ld (FF_LON),a           ; (PACE2) none skipped yet (x_ff_tick's head), and
        ld hl,FF_S
        ld (FF_LOX),hl
        inc a
        ld (FF_DIRTY),a         ;   ff_pic's compare due
        ld a,(cr_jk+1)          ; the solid of kind 5
        ld b,a
        ld c,0
        ld hl,PAL_RAM+SDR_OBJ+SO_KIND
        ld de,SO_LEN
ffi3:
        ld a,(hl)
        cp 5
        jr z,ffi4
        add hl,de
        inc c
        djnz ffi3
ffi4:
        ld a,c
        ld (FF_K),a
        ret

x_ff_tick:                      ; (x_sd_tick) each fighter's tick while task_19 runs the objects (en_wait: not while
        call ff_map             ; he draws his gun), then the pictures
        ret z
        ld a,(FF_COOL)
        or a
        jr z,fft0
        dec a
        ld (FF_COOL),a
fft0:
        call en_wait
        if M6_ON
        jp nz,ff_pic            ; (M6b3: the stream's walk lies between)
        else
        jr nz,ff_pic
        endif
        push hl
        call fa_tick            ; (F10c) the flames' ages (maps 5 and 7: their flamethrowers)
        pop hl
        if M6_ON
        ld b,(hl)               ; (M6b3) the stream: every record in its order, the first waiting one past the view's
        inc hl                  ; edge holding the rest (ff_right); a live one's logic in its slot
        ld de,FF_ST
        ld c,0                  ; (P1FTR) C 0: no free slot known yet (fsw_w)
fsw_0:                          ; (M6b5) the leading gone records (FFh) stepped over in registers, ~57 T each (the walk's
        ld a,(de)               ; ~136 T did nothing more for them)
        inc a
        jr nz,fsw_1
        inc de
        ld a,l
        add a,FR_LEN
        ld l,a
        jr nc,fsw_0c
        inc h
fsw_0c:
        djnz fsw_0
        jp ff_pic
fsw_1:                          ; HL -> a record, DE -> its status, B the records left, A its status + 1, not 0 (P1FTR:
        push bc                 ; fsw_0 and fsw_m step over the gone ones), C 1 when IX holds the free slot (fsw_w)
        push de
        ld (FF_REC),hl
        sub 2                   ; A = its slot (status - 1); carry: waiting (status 0)
        jr c,fsw_w
        ld c,a                  ; (P1FTR) ff_slot inline: IX -> FF_S + FF_LEN x its slot (BC spent: pushed)
        add a,a
        add a,a
        add a,c
        ld c,a
        ld b,0
        ld ix,FF_S
        add ix,bc
        bit 3,(ix+FS_F)
        jp z,fsw_go             ; (SPD2: ff_sci's call put it out of jr's reach)
        ld a,e                  ; dead: its slot freed once its picture settled, its FS_FR in FF_MP and FF_SH (a job
        sub FF_ST&255           ; of ours cannot change it then; FF_ST's and FF_MP's bytes lie in one page each)
        add a,a
        add a,FF_MP&255
        ld l,a
        if M7_ON                ; (F12a5) the map's page (map 7's FF_MP7)
        ld a,(FF_BASE+1)
        ld h,a
        else
        ld h,FF_MP/256
        endif
        ld a,(ix+FS_FR)
        cp (hl)
        jp nz,fsw_n
        inc l
        cp (hl)
        jp nz,fsw_n
        ld a,(de)
        ld c,a
        ld a,0FFh
        ld (de),a               ; (its record gone)
        ld b,0
        ld hl,FF_OWN-1
        add hl,bc
        ld (hl),a               ; (its slot free)
        ld hl,FF_LIVE
        dec (hl)
        jp fsw_n                ; (P1FTR: jp, out of jr's reach)
fsw_w:                          ; waiting: task_07's spawn (ff_spawn) in a free slot (C its number; FFh none, IX ->
        dec c                   ; FF_NS: the test alone). (P1FTR) C 1: the record before was waiting and stayed, so IX
        jr z,fsw_w2             ; holds the slot ff_fslot finds (none taken or freed since), its FS_F 0 already
        call ff_fslot
        ld (ix+FS_F),0
fsw_w2:
        call ff_spawn
        bit 2,(ix+FS_F)
        jr nz,fsw_sp
        call ff_right           ; its trigger past the view's edge (right; M6b3: above on the vertical maps): the
        jp nc,fsw_nw            ; rest wait too (the map's records come in their triggers' order), their tests not made
        pop de
        pop bc
        jp ff_pic
fsw_sp:
        call ff_fslot           ; (P1FTR) C its number again (fsw_w2 may have skipped it: the same slot, IX the same)
        ld a,c
        inc a
        jr nz,fsw_s0
        ld hl,FF_OVF            ; (no slot free: it waits, counted)
        inc (hl)
        jr fsw_n
fsw_s0:
        pop de                  ; its status: 1 + its slot
        push de
        ld (de),a
        ld a,e
        sub FF_ST&255
        ld hl,FF_OWN
        ld b,0
        add hl,bc
        ld (hl),a               ; the slot's record
        ld hl,(FF_REC)          ; its logic as main's x_ff_init sets it: FS_F spawned (ff_spawn), FS_T and FS_C 0,
        ld (ix+FS_T),b          ; FS_FR its first frame (the turret's 1, the spike's 0: its FF_MP's), FS_E its energy
        ld (ix+FS_C),b
        ld a,(hl)
        cp 01Fh
        ld a,1
        jr z,fsw_s1
        xor a
fsw_s1:
        ld (ix+FS_FR),a
        ld de,FR_E
        add hl,de
        ld a,(hl)
        ld (ix+FS_E),a
        call ff_sci             ; (SPD2 F1) its first cell in ff_ctab, by its slot C
        ld hl,FF_LIVE           ; the slots taken, their most
        inc (hl)
        ld a,(hl)
        inc hl
        cp (hl)
        jr c,fsw_go
        ld (hl),a
fsw_go:
        ld hl,(FF_REC)
        ld a,(hl)
        cp 01Fh
        jr nz,fsw_s
        call ff_turret
        jr fsw_x
fsw_s:
        cp 018h                 ; (M6b4b) the ceiling laser
        jr nz,fsw_k
        if V9K
        call ff_la6             ; (oc4: with a pause of its own between its touches, msx/far28.asm; the spike too on map 6)
        else
        call ff_laser
        endif
        jr fsw_x
fsw_k:
        if V9K
        call ff_sp6
        else
        call ff_spike
        endif
fsw_x:
        bit 3,(ix+FS_F)         ; (killed this tick)
        call z,ff_gone
fsw_n:                          ; (fsw_x falls in here)
        ld hl,(FF_REC)
        ld de,FR_LEN
        add hl,de
        pop de
        inc de
        pop bc
        ld c,0                  ; (P1FTR) no free slot known (a live record's IX, a slot taken or freed)
fsw_m:
        dec b                   ; (the walk is longer than djnz reaches)
        jp z,ff_pic
        ld a,(de)               ; (P1FTR) the gone records after a live or waiting one stepped over in registers too
        inc a                   ; (84 T each, was 136), FF_REC written as fsw_1 wrote it
        jp nz,fsw_1
        ld (FF_REC),hl
        inc de
        ld a,l
        add a,FR_LEN
        ld l,a
        jr nc,fsw_m
        inc h
        jr fsw_m
fsw_nw:                         ; (P1FTR) a waiting record that stayed: C 1 for the next one (fsw_w)
        ld hl,(FF_REC)
        ld de,FR_LEN
        add hl,de
        pop de
        inc de
        pop bc
        ld c,1
        jr fsw_m
        else
        ld a,(FF_LON)           ; (PACE2) the leading dead fighters are skipped: dead stays dead till x_ff_init, and
        ld c,a                  ; a dead fighter's tick does nothing. FF_LON of them, FF_LOR and FF_LOX the next one's
        ld a,(hl)               ; record and logic
        sub c
        jr z,ff_pic
        ld b,a
        ld hl,(FF_LOR)
        ld ix,(FF_LOX)
fft_h:
        bit 3,(ix+FS_F)         ; (the head dead now: skipped from now on)
        jr z,fft1
        ld de,FR_LEN
        add hl,de
        ld (FF_LOR),hl
        ld de,FF_LEN
        add ix,de
        ld (FF_LOX),ix
        ld a,(FF_LON)
        inc a
        ld (FF_LON),a
        djnz fft_h
        jr ff_pic
fft1:
        push bc
        ld (FF_REC),hl
        bit 3,(ix+FS_F)         ; (dead: nothing)
        jr nz,fft_n
        bit 2,(ix+FS_F)
        jr nz,fft_go
        call ff_spawn
        bit 2,(ix+FS_F)
        jr nz,fft_go
        call ff_right           ; (F10b2) its trigger right of the view: the rest wait too (the map's records come in
        jr nc,fft_n             ; their triggers' order), their tests not made
        pop bc
        jr ff_pic
fft_go:
        ld hl,(FF_REC)
        ld a,(hl)
        cp 01Fh
        jr nz,fft_s
        call ff_turret
        jr fft_x
fft_s:
        call ff_spike
fft_x:
        bit 3,(ix+FS_F)         ; (killed this tick)
        call z,ff_gone
fft_n:
        ld hl,(FF_REC)
        ld de,FR_LEN
        add hl,de
        ld de,FF_LEN
        add ix,de
        pop bc
        djnz fft1
        endif
                                ; (falls into ff_pic)
        if V9K                  ; (om2) the V9990 edition has no job of the V9958's: each live one's picture (FS_FR, which page 0 draws)
ff_pic: call ff_map             ; is taken as shown at once, so that a dead one's slot is freed at its next turn (fsw_1)
        ret z
        ld b,(hl)
        ld hl,FF_ST
        ld de,(FF_BASE)
ffv1:   ld a,(hl)
        inc hl
        dec a
        cp FF_SLOTS
        jr nc,ffv2              ; (waiting, gone)
        push hl
        ld l,a
        add a,a
        add a,a
        add a,l
        add a,(FF_S+FS_FR)&255
        ld l,a
        adc a,(FF_S+FS_FR)/256
        sub l
        ld h,a
        ld a,(hl)
        ld (de),a
        inc e
        ld (de),a
        dec e
        pop hl
ffv2:   inc e
        inc e
        djnz ffv1
        ret
        endif
        if V9K == 0
ff_pic:                         ; the pictures: a job of ours ended (no job under way): the pages show FF_MP; then
        ld a,(cr_jk)            ; each picture wanted that differs from the pages' into FF_MP, and the solids' job
        or a                    ; asked for those whose column a page may show (msx/far10.asm xan_far's rule), else
        ret nz                  ; into FF_SH at once
        call ff_map
        ret z
        ld b,(hl)
        inc hl
        ld a,(FF_JOB)
        or a
        jr z,ffp1
        xor a
        ld (FF_JOB),a
        if M6_ON
        ld (FF_CN),a            ; (SPD2 F1) the change list empty
        endif
        push hl
        push bc
        if M7_ON
        ld hl,(FF_BASE)
        else
        ld hl,FF_MP             ; (each FF_MP into its FF_SH)
        endif
ffp0:
        ld a,(hl)
        inc l
        ld (hl),a
        inc l
        djnz ffp0
        pop bc
        pop hl
ffp1:                           ; (F10b3) the fast path, a fighter whose picture is the pages': ~90 T (was ~225, map
        ld a,(FF_DIRTY)         ; 5's 13 fighters every tick). (PACE2) Not at all while no FS_FR was written since a
        or a                    ; compare that left none waiting (ffc_m): then every FS_FR equals its FF_SH, the job
        ret z                   ; having copied FF_MP there
        xor a
        ld (FF_DIRTY),a
        ld c,a
        push hl                 ; (the map's first record)
        if M7_ON
        ld de,(FF_BASE)
        inc de
        else
        ld de,FF_MP+1           ; DE -> its FF_SH (FF_MP's pairs lie in one page: msx/ram.inc)
        endif
        if M6_ON
        ld hl,FF_ST             ; (M6b3) FF_SP -> its status: a live one's picture wanted is its slot's FS_FR (HL ->
        ld (FF_SP),hl           ; it for ffp_ch); a waiting or gone one's is its FF_SH (its first frame; its last,
ffp2:                           ; settled)
        ld hl,(FF_SP)
ffp2s:                          ; (M6b5) the records in no slot (waiting, gone) stepped over in registers, ~52 T each
        ld a,(hl)               ; (was ~89 T: FF_SP through RAM each)
        inc hl
        dec a
        cp FF_SLOTS
        jr c,ffp2l
        inc e
        inc e
        djnz ffp2s
        pop hl
        jp ffp_rq                ; (LZ1: jp, past ffc2's held look)
ffp2l:
        ld (FF_SP),hl
        ld l,a                  ; (P1FTR) HL -> its slot's FS_FR straight, FF_S + FF_LEN x the slot + FS_FR (was ff_slot,
        add a,a                 ; then IX into HL: 159 T, now 46; ff_pic reads no IX)
        add a,a
        add a,l
        add a,(FF_S+FS_FR)&255
        ld l,a
        adc a,(FF_S+FS_FR)/256
        sub l
        ld h,a
        ld a,(de)
        cp (hl)
        jr nz,ffp_ch
ffp_nx:
        inc e
        inc e
        djnz ffp2
        pop hl
        jr ffp_rq
        if FS_FR-3
        error "msx/far23.asm: ff_pic's stream takes FS_FR 3"
        endif
        else
        ld hl,FF_S+FS_FR        ; HL -> its picture wanted
ffp2:
        ld a,(de)
        cp (hl)
        jr nz,ffp_ch
ffp_nx:
        inc e
        inc e
        ld a,FF_LEN
        add a,l
        ld l,a
        adc a,h
        sub l
        ld h,a
        djnz ffp2
        pop hl
        jr ffp_rq
        endif
ffp_ch:                         ; a picture wanted that differs from the pages': its record (by its index), then
        push bc                 ; off every page FF_MP and FF_SH take it at once, else FF_MP when none of its cells
        push de                 ; that change meets a box the VDP drew (ff_meet), and the job is asked
        push hl
        ld b,(hl)               ; B = the state wanted
        ld a,e
        sub (FF_MP+1)&255
        rrca                    ; A = its index
        ld hl,6
        add hl,sp
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl                ; HL -> the first record
        ld de,FR_LEN
        inc a
ffc1:
        dec a
        jr z,ffc2
        add hl,de
        jr ffc1
ffc2:
        ld (FF_REC),hl
        if M6_ON
        ld a,(cpu_r8)           ; (LZ1) the ceiling laser's held look on the Z80 machines (robocop2's BEAM_ANIM=0): its
        or a                    ; beam (frames 2-5) shows frame LA_HOLD, drawn as the beam turns on and kept till it
        jr nz,ffc2t             ; turns off; its logic (FS_FR, the cycle, the touch) the arcade's. The turbo R's R800
        ld a,(hl)               ; draws every frame, as before
        cp 018h
        jr nz,ffc2t
        ld a,b
        cp 2
        jr c,ffc2t
        ld b,LA_HOLD
        pop hl                  ; (HL -> its FS_FR, DE -> its FF_SH)
        pop de
        ld a,(de)
        cp b
        jr z,ffc_n              ; the pages show it already: nothing to draw
        push de
        push hl
        ld hl,(FF_REC)
ffc2t:
        endif
        ld de,FR_COL
        add hl,de
        ld e,(hl)               ; its column
        call ff_far
        pop hl
        pop de
        jr nz,ffc_off
        push de
        push hl
        push bc
        dec e                   ; (DE -> its FF_MP)
        ld hl,(FF_REC)
        call ff_meet
        pop bc
        pop hl
        pop de
        jr nz,ffc_m             ; (met: it waits, alone)
        dec e
        ld a,b
        ld (de),a               ; FF_MP: the map's words take it at once, the job copies its cells
        inc e
        if M6_ON
        ld a,e                  ; (SPD2 F1) its index into the change list, after the others' (the compare walks the
        sub (FF_MP+1)&255       ; records in their order: the list keeps it; it held none at the compare's start, the
        rrca                    ; job's end or ffp0 having emptied it, and a live record is marked once: FF_SLOTS at
        ld hl,FF_CN             ; most)
        inc (hl)
        ld c,(hl)
        ld b,0
        add hl,bc
        ld (hl),a
        endif
        pop bc
        ld c,1
        jp ffp_nx
ffc_off:
        ld a,b
        ld (de),a               ; off every page: the pages' state and the map's words take it at once
        dec e
        ld (de),a
        inc e
ffc_n:
        pop bc
        jr ffp_nx
ffc_m:
        ld a,1                  ; (PACE2) it waits: the compare again next time
        ld (FF_DIRTY),a
        jr ffc_n
ffp_rq:
        ld a,c
        or a
        ret z
        ld (FF_JOB),a           ; the solids' job for the fighters' solid (msx/solids.asm sd_show's request; its
        ld (cr_jst),a           ; state stays 1, as x_sd_init set it)
        ld (cr_js),a
        ld a,(FF_K)
        inc a
        ld (cr_jk),a
        xor a
        ld (cr_jc),a
        ret
        endif

ff_fop:                         ; (F10d4, from ffw_walk after a cell's copies, its stack as at ffw_nj) the cell (cr_strip: its
        ld a,(st_flags)         ; map x; cr_row, cr_tile) into each field object's cache whose rectangle holds part of it,
        rrca                    ; in a strip captured already (msx/field.asm: a strip's background is captured once). Else
        jp c,ffw_nj             ; the object's next picture put the cell's old state back (map 5's boss arena: a fighter's
        xor a                   ; 2 px at x 14-15 under a gunman's rectangle). Not drawn again here: a redraw would cover
ffo_k:                          ; the boss where its rectangle lies under him (lab a). The vertical maps are left as they were.
        ld (cr_cb+12),a         ; k (R#44: HMMM does not read it)
        ld e,a
        ld d,0
        ld hl,fo_cap
        add hl,de
        ld a,(hl)
        or a
        jp z,ffo_nx
        ld b,a                  ; B = its strips captured
        ld hl,fo_mx
        add hl,de
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld c,a                  ; C = its map x's low byte
        ex de,hl
        ld hl,(cr_strip)
        or a
        sbc hl,de
        ld de,16
        add hl,de               ; HL = the cell's x - its x + 16: 1 to FO_W + 15 when they meet
        ld a,h
        or a
        jp nz,ffo_nx
        ld a,l
        or a
        jp z,ffo_nx
        cp FO_W+16
        jp nc,ffo_nx
        sub 16
        ld h,a                  ; H = dx (-15 to FO_W - 1)
        ld a,c
        and 15
        add a,h                 ; (dx + its x mod 16) / 16: the strip
        rrca
        rrca
        rrca
        rrca
        and 15
        jr z,ffo_s1
ffo_s0:
        srl b
        dec a
        jr nz,ffo_s0
ffo_s1:
        bit 0,b
        jp z,ffo_nx             ; (not captured: its capture will take the pages, the cell on them)
        ld a,h
        or a
        jp m,ffo_xn
        ld l,0                  ; L = the cell's first column taken, E = its column in the rectangle, A = the width
        ld e,a
        ld a,FO_W
        sub h
        cp 16
        jr c,ffo_w
        ld a,16
        jr ffo_w
ffo_xn:
        neg
        ld l,a
        ld e,0
        ld a,16
        sub l
ffo_w:
        ld (cr_cb+8),a          ; NX
        ld a,l
        ld (cr_cb),a            ; (SX: the slot's x added below)
        ld a,(cr_cb+12)
        ld b,a
        inc b
        ld a,e
        jr ffo_d1
ffo_d0:
        add a,FO_W
ffo_d1:
        djnz ffo_d0
        ld (cr_cb+4),a          ; DX = FO_W k + its column
        ld a,(cr_cb+12)
        ld e,a
        ld d,0
        ld hl,fo_py
        add hl,de
        ld a,(cr_row)
        add a,a
        add a,a
        add a,a
        add a,a
        sub (hl)                ; the cell's page line less the rectangle's
        jr c,ffo_yn
        cp FO_H
        jp nc,ffo_nx
        ld e,a                  ; E = its line in the rectangle, D = the cell's first line taken, A = the height
        ld d,0
        ld a,FO_H
        sub e
        cp 16
        jr c,ffo_h
        ld a,16
        jr ffo_h
ffo_yn:
        cp 241
        jp c,ffo_nx
        neg
        ld d,a
        ld e,0
        ld a,16
        sub d
ffo_h:
        ld (cr_cb+10),a         ; NY
        ld hl,(fc_y)
        ld a,e
        add a,l
        ld l,a
        adc a,h
        sub l
        ld h,a
        ld (cr_cb+6),hl         ; DY = the caches' line + its line
        push de
        ld de,(cr_tile)
        ld hl,tc_slot           ; (SPD4 V1) a tile the cache lacks is loaded by the CPU with the VDP idle (msx/tiles.asm):
        add hl,de               ; the copy before may still run, as the walk no longer waits on each one
        ld a,(hl)
        inc a
        call z,vdp_wait
        call tc_get             ; A = its slot (the copies just took it)
        pop de
        ld c,a
        and 0F0h
        add a,d
        ld (cr_cb+2),a          ; SY = 512 + 16 (slot / 16) + its first line
        ld a,2
        ld (cr_cb+3),a
        ld a,c
        and 15
        rlca
        rlca
        rlca
        rlca
        ld hl,cr_cb
        add a,(hl)
        ld (hl),a               ; SX = 16 (slot mod 16) + its first column
        xor a
        ld (cr_cb+1),a
        ld (cr_cb+5),a
        ld (cr_cb+9),a
        ld (cr_cb+11),a
        ld (cr_cb+13),a
        ld a,0D0h
        ld (cr_cb+14),a
        call vdp_cmd            ; (SPD4 V1) issued once the last command ends: the walk does not wait on this one
ffo_nx:
        ld a,(cr_cb+12)
        inc a
        cp FO_N
        jp c,ffo_k
        jp ffw_nj

ff_meet:                        ; (F10b3) HL -> a record, B = the state wanted, DE -> its FF_MP (FF_SH next): NZ when
        inc de                  ; a cell that changes (place j below the larger of the two states: the turret's one, a
        ld a,(de)               ; spike's up to 5) meets a box the VDP drew (msx/far10.asm sd_meet, through f10c: a
        cp b                    ; grenade's, the mover's, an explosion's, a projectile's), Z when none does (BC, DE,
        jr nc,fme1              ; HL spent; IX kept). The job's dry pass held every fighter's cells till such a box
        ld a,b                  ; had gone, and walked the solids' cells again each VBL meanwhile (a4/b1: a grenade
fme1:                           ; on a spike's column held the job 3.2 s on the Expert; map 5's ticks)
        ld b,a                  ; B = the places that change
        ld c,1                  ; C = its cells (tools/levelprops.py FIGHTER_CELLS: $1F 1, $17 5)
        ld a,(hl)
        cp 01Fh
        jr z,fme2
        if M6_ON
        cp 018h                 ; (M6b4b) the laser: its 7 cells, all of them once a state changes (as the walk)
        ld c,7
        jr nz,fme5
        inc b
        dec b
        jr z,fme2
        ld b,c
        jr fme2
fme5:
        endif
        ld c,5
fme2:
        ld a,b
        cp c
        jr c,fme3
        ld b,c
fme3:
        ld a,b
        or a
        ret z
        ld de,FR_COL
        add hl,de
        ld a,(hl)               ; its column: the cells' strip (sdf_mine's: map x, 16, column)
        ld (cr_strip+3),a
        ld e,a
        ld d,0
        ex de,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld (cr_strip),hl
        ex de,hl
        ld a,16
        ld (cr_strip+2),a
        inc hl
        ld a,(hl)               ; its top row + its cells - 1: place 0's row
        add a,c
        dec a
fme4:
        ld (cr_row),a
        push bc
        push ix
        ld a,mt10&255
        call f10c
        pop ix
        pop bc
        ret nz
        ld a,(cr_row)
        dec a
        djnz fme4
        xor a
        ret

ff_far:                         ; E = a column: NZ when it lies over 17 columns left of the screen or over 33 right of
        ld a,(st_flags)         ; its left edge (msx/far10.asm xan_far: out of every page), Z otherwise and on the
        rrca                    ; vertical maps (A, D spent)
        jr c,ffr_on
        ld a,(cam_x+1)
        rlca
        rlca
        rlca
        rlca
        and 0F0h
        ld d,a
        ld a,(cam_x)
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        or d
        ld d,a                  ; D = cam_x / 16
        ld a,e
        add a,17
        cp d
        jr c,ffr_off
        ld a,d
        add a,33
        cp e
        jr c,ffr_off
ffr_on:
        xor a
        ret
ffr_off:
        or 1
        ret

ff_sxa:                         ; HL += A, signed (DE kept)
        push de
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        pop de
        ret
ff_rec:                         ; HL -> the fighter's record (FF_REC)
        ld hl,(FF_REC)
        ret
ff_xy:                          ; HL = its x, DE = its y
        ld hl,(FF_REC)
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push de
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop hl
        ret

ff_spawn:                       ; task_07's rule (msx/enemies.asm spawner): spawned when its trigger lies in the view,
        ld hl,(FF_REC)          ; x in [the camera, + 256] (the arcade's camera x: cam_x + 256), y in [cam_y, cam_y +
        ld de,FR_TX             ; 256] (the map's records come in their triggers' order: one out of the view holds
        add hl,de               ; none of these)
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        ld de,(cam_x)
        or a
        sbc hl,de
        dec h                   ; (less 256)
        pop de
        ret c
        ld a,h
        dec a
        jr nz,ffs1
        ld a,l                  ; (256 itself)
        or a
        ret nz
        jr ffs2
ffs1:
        inc a
        ret nz
ffs2:
        ex de,hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        ld de,(cam_y)
        or a
        sbc hl,de
        ret c
        ld a,h
        dec a
        jr nz,ffs3
        ld a,l
        or a
        ret nz
        jr ffs4
ffs3:
        inc a
        ret nz
ffs4:
        set 2,(ix+FS_F)
        ret

ff_right:                       ; (F10b2) C: the fighter's trigger lies right of the view, past the arcade's camera x
        ld a,(st_flags)         ; + 256 (cam_x + 512); NC otherwise and on the vertical maps (BC, DE, HL spent)
        rrca
        if M6_ON
        jr c,ff_above           ; (M6b3) the vertical maps: its trigger above the view
        else
        ccf
        ret nc
        endif
        ld hl,(FF_REC)
        ld de,FR_TX
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(cam_x)
        ld bc,513
        add hl,bc
        or a
        sbc hl,de
        ret

        if M6_ON
ff_above:                       ; (M6b3) task_07's walk on a vertical map (map 6): C when the fighter's trigger lies
        ld hl,(FF_REC)          ; above the view (y < cam_y, ff_spawn's top). Map 6's records 14-39 come in falling
        ld de,FR_TY             ; trigger y, and 0-13 (y 1055 on) never lie above it (cam_y 1024 at most): one above
        add hl,de               ; the view holds the rest, as on main's horizontal maps (BC, DE, HL spent)
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(cam_y)
        ex de,hl
        or a
        sbc hl,de
        ret

ff_slot:                        ; (M6b3) A = 1 + a slot: IX -> its logic (A spent; BC, DE, HL kept)
        push de
        dec a
        ld e,a
        add a,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld ix,FF_S
        add ix,de
        pop de
        ret
        if FF_LEN-5
        error "msx/far23.asm: ff_slot takes FF_LEN 5"
        endif

ff_fslot:                       ; (M6b3) a free slot: C its number, IX -> it; none: C FFh, IX -> FF_NS (A, HL spent;
        ld hl,FF_OWN            ; DE kept; SPD5: B spent too, its one caller fsw_w sets B before any use)
        ld bc,FF_SLOTS          ; (SPD5) the first FFh by CPIR, 21 T a slot against the loop's 51
        ld a,0FFh
        cpir
        jr nz,ffs_n
        dec hl                  ; (HL -> its byte, A = 1 + its number: as the loop left them)
        ld a,FF_SLOTS-1
        sub c
        ld c,a
        inc a
        jr ff_slot
ffs_n:
        ld c,0FFh               ; (HL = FF_OWN + FF_SLOTS, A = FF_SLOTS: as the loop left them)
        ld a,FF_SLOTS
        ld ix,FF_NS
        ret
        endif

ff_gone:                        ; (F10b2) obj_after's removal ($76AE; obj_margins $78EA, read in REA: $1F x 128, y 256,
        ld hl,(FF_REC)          ; $17 x 128, y 128): gone at x <= camera - 128 or x > camera + 384 (the arcade's camera
        ld c,(hl)               ; x: cam_x + 256), y <= cam_y - my or y > cam_y + 256 + my: dead (bit 3) with nothing
        inc hl                  ; more, its picture left as it is (128 px or more off the view). (P1FTR) Its type, x
        inc hl                  ; and y read once (was ff_xy, then FF_REC again: about 395 T, now 300)
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = x
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push hl                 ; (y)
        ex de,hl
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-129
        add hl,de               ; x - cam_x - 129: 0 .. 511 kept
        pop de
        ld a,h
        cp 2
        jr nc,ffg_out
        ld hl,(cam_y)
        ex de,hl
        or a
        sbc hl,de               ; y - cam_y
        ld de,255               ; the turret's y + 255: 0 .. 767 kept
        ld b,3
        ld a,c                  ; (its type)
        cp 01Fh
        jr z,ffg_y
        ld de,127               ; the spike's y + 127: 0 .. 511 kept
        dec b
ffg_y:
        add hl,de
        ld a,h
        cp b
        ret c
ffg_out:
        set 3,(ix+FS_F)
        ret

; --- the wall turret (obj_1f $12A36, REA): each tick +$3A + 1 (its tick count; bits 4-5 of FS_F hold it & 3), then by
; its state (+$38): 0 ($12A7A) +$1C 120, state 1; 1 ($12A88) +$1C - 1: at 0 state 2 and the aim, else the aim when +$3A
; & 3 is 0; the aim: his direction from it in 16 (dir16_up $11A46, 0 up) gives its frame (turret_frames $12ADA: 4 5 6
; 7 7 7 6 5 4 3 2 1 1 1 2 3), +$3C 3; 2 ($12AFA) when +$3A & 3 is 0, a shot (obj_muzzle by its frame, turret_muzzles
; $6E92: dx, dy, speed 16, direction 7-1; proj_spawn: type 5, its sound $28) and +$3C - 1: at 0 state 0; 3 (dead)
; hidden. walk1: a burst 123-124 ticks after its spawn, its shots 4 ticks apart (records 36, 41, 43). It never touches
; him (+$27 bit 0 alone: a target of his shots and his punch); energy 2 (class 1); 400 points.
ff_turret:
        ld a,(ix+FS_F)          ; +$3A + 1
        ld b,a
        add a,010h
        xor b
        and 030h
        xor b
        ld (ix+FS_F),a
        and 3
        jr z,ftu_0
        dec a
        jr z,ftu_1
        dec a
        jr z,ftu_2
        ret
ftu_0:
        ld (ix+FS_T),120
        inc (ix+FS_F)           ; (state 1)
        jr ftu_hit
ftu_1:
        dec (ix+FS_T)
        jr nz,ftu_1a
        inc (ix+FS_F)           ; (state 2) and the aim
        jr ftu_aim
ftu_1a:
        ld a,(ix+FS_F)
        and 030h
        jr nz,ftu_hit
ftu_aim:
        call ff_xy
        call ff_dir16
        ld e,a
        ld d,0
        ld hl,tu_frames
        add hl,de
        ld a,(hl)
        ld (ix+FS_FR),a
        ld hl,FF_DIRTY          ; (PACE2) every FS_FR write sets FF_DIRTY (ff_pic's compare); H is not 0
        ld (hl),h
        ld (ix+FS_C),3
        jr ftu_hit
ftu_2:
        ld a,(ix+FS_F)
        and 030h
        jr nz,ftu_hit
        call ff_xy              ; its muzzle by its frame
        push de
        ld a,(ix+FS_FR)
        dec a
        ld c,a
        add a,a
        add a,c
        ld c,a
        ld b,0
        push hl
        ld hl,tu_muz
        add hl,bc
        ld b,h
        ld c,l                  ; BC -> dx, dy, the direction
        pop hl
        ld a,(bc)
        call ff_sxa             ; HL = x + dx
        ex (sp),hl
        inc bc
        ld a,(bc)
        call ff_sxa             ; HL = y + dy
        ex de,hl
        inc bc
        ld a,(bc)               ; A = the direction
        pop hl
        ld bc,16*256+5          ; (speed 16, type 5)
        push ix
        call x_pj_fire
        pop ix
        dec (ix+FS_C)
        jr nz,ftu_hit
        ld a,(ix+FS_F)          ; (state 0)
        and 0FCh
        ld (ix+FS_F),a
ftu_hit:                        ; his shots on its box (0, -8, 8, 8 by every frame: $D334's for $1F)
        call ff_xy
        ld bc,-8
        ex de,hl
        add hl,bc
        ex de,hl
        ld bc,8*256+8
        call ff_box
        call ff_near            ; (PACE2) one near test
        ret nc
        call ff_shots           ; (om4: his fist never reaches a turret, nor turns his attack into a punch: punch_ok $4CF6 is 0 for $1F
        ret z                   ; and $17; MAME: he draws and shoots 3 to 27 px from one)
        jp ff_dmg               ; (A: 1 for weapons 0 and 1, 4 weapon 2, 12 weapon 3)

tu_frames:                      ; turret_frames ($12ADA) by direction 0-15 (0 up, 4 right)
        db 4,5,6,7,7,7,6,5,4,3,2,1,1,1,2,3
tu_muz:                         ; turret_muzzles ($6E92) by frame 1-7: dx, dy, the direction (speed 16 each)
        db -6,-4,7, -4,-2,6, -2,-2,5, 2,0,4, 2,-3,3, 5,-2,2, 8,-4,1

; --- the floor spike (obj_17 $8DCE, REA): frozen unless obj_in_view_low ($939A: cam_x - 16 < x <= cam_x + 272, cam_y
; - 16 < y <= cam_y + 336); +$1C counts down: at 0 the next step (+$19, 0-9) and +$1C its time (spike_times $8E86: the
; variant's wait, v1 90, v2 60, v3 30, then 2 a step), sound $29 as it leaves step 0; its frame spike_frames[step]
; ($8ED2: 0 1 2 3 4 5 4 3 2 1), drawn (+$29) and a target that touches him (+$27 3) in steps 1-9. walk1: v1, v2, v3
; rise at ticks 126, 132, 138 (their first ticks in view), then every 118, 88 and 58 ticks. Armoured ($4B74: weapon 3
; only); touch -10 (no knock-back); energy 1 (class 0); 1,000 points; boxes (0, -8f, 8, 8f) in frame f.
ff_spike:
        call ff_xy              ; obj_in_view_low
        push de
        ld de,(cam_x)
        or a
        sbc hl,de
        dec h                   ; x less the arcade's camera x (cam_x + 256) in -15 .. 272
        ld de,16
        add hl,de
        dec hl                  ; x - cam_x + 15 in 0 .. 287
        ld de,288
        or a
        sbc hl,de
        pop hl
        ret nc
        ld de,(cam_y)
        or a
        sbc hl,de
        ld de,15
        add hl,de               ; y - cam_y + 15 in 0 .. 351
        ld de,352
        or a
        sbc hl,de
        ret nc
        ld a,(ix+FS_T)
        or a
        jr z,fsp_step
        dec (ix+FS_T)
        jr fsp_box
fsp_step:
        ld a,(ix+FS_C)          ; the next step
        inc a
        cp 10
        jr c,fsp1
        xor a
fsp1:
        ld (ix+FS_C),a
        ld e,a
        ld d,0
        ld hl,sp_frames
        add hl,de
        ld b,(hl)
        ld (ix+FS_FR),b
        ld hl,FF_DIRTY          ; (PACE2: as ftu_aim)
        ld (hl),h
        ld c,2
        or a
        jr nz,fsp2
        ld hl,(FF_REC)             ; step 0: the variant's wait
        inc hl
        ld e,(hl)
        ld d,0
        ld hl,sp_wait-1
        add hl,de
        ld c,(hl)
fsp2:
        ld (ix+FS_T),c
        dec a
        jr nz,fsp_box
        ld a,029h               ; (step 1: sound $29)
        call sfx
fsp_box:
        ld a,(ix+FS_FR)         ; drawn: its box (0, -8f, 8, 8f)
        or a
        ret z
        add a,a
        add a,a
        add a,a
        ld c,a                  ; C = 8f
        call ff_xy
        ld a,e
        sub c
        ld e,a
        ld a,d
        sbc a,0
        ld d,a
        ld b,8
        call ff_box
        call ff_near            ; (PACE2: as ftu_hit; om4: no fist, as there)
        jr nc,fsb2
        call ff_shots           ; armoured: weapon 3's shots alone damage it; 0 and 1's are spent on it
        jr z,fsb2
        cp 12
        jr nz,fsb0
        call ff_dmg
        bit 3,(ix+FS_F)
        ret nz
        jr fsb2
fsb0:
        if V9K == 0             ; (om5: without a sound: sound_class $4C90 + $17 is 0; no $1D in the 21 recordings of round 7)
        dec a
        ld a,01Dh
        call z,sfx
        endif
fsb2:                          ; its touch (obj_step5): not during the gun's draw, nor his states 4 and 6; 24 ticks
        ld a,(FF_COOL)          ; between touches
        or a
        ret nz
        ld a,(r_seq)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        if V9K == 0             ; (om5: his state 4 alone, $562C)
        cp 6
        ret z
        endif
        call robo_body
        call box_hit
        ret z
        ld a,24
        ld (FF_COOL),a
        ld a,10*DAMAGE_X        ; ($599C: 10)
        jp robo_loss

sp_wait:                        ; spike_times ($8E86) step 0 by variant 1-3 (the step's +$1C: its ticks less 1)
        db 90,60,30
sp_frames:                      ; spike_frames ($8ED2) by step 0-9
        db 0,1,2,3,4,5,4,3,2,1

        if M6_ON
; --- (M6b4b) the ceiling laser (obj_18 $8EDC, REA; docs/ARCADE_ANALYSIS.md, docs/dossiers/F11_map6.md 4), map 6's six
; as fixed-fighter cells (seven a laser: its top cell place 0, the six below place 1; tools/levelprops.py
; fighter_place). Its first tick +$29 1, +$27 1, frame 1: the emitter alone, a target that does not touch. Then frozen
; outside obj_in_view ($935E: camera x - 16 < x <= camera x + 272, camera y - 16 < y <= camera y + 272); +$1C counts
; down, at 0 the next of 13 steps: leaving step 0, sound $27 and the beam (laser_frames $8FF6: frames 2 3 4 5 three
; times, 2 ticks each, +$27 3: the beam touches, his loss 10, touch_loss $599C), then step 0, the emitter alone for
; laser_times[variant][0] + 1 ticks ($8F98: 60, 90, 30). On the first tick in view after the set-up +$1C is 0: the
; beam at once. Cycles of 85, 115 and 55 ticks. Armoured (armour_table $4B74: weapon 3 and his punch only), energy 1
; (class 0), 500 points; the hit box the emitter's (0, -104, 8, 8), the touch box the beam's (0, -48, 8, 48).
; FS_F bit 0: set up; FS_C the step (0 the emitter, 1-12 the beam); FS_T the step's ticks left (+$1C).
ff_laser:
        bit 0,(ix+FS_F)
        jr nz,fla_run
        set 0,(ix+FS_F)         ; the set-up (its first tick): frame 1, +$1C 0, step 0
        ld (ix+FS_FR),1
        ld (ix+FS_T),0
        ld (ix+FS_C),0
        ld hl,FF_DIRTY          ; (PACE2: as ftu_aim)
        ld (hl),h
        jr fla_box
fla_run:
        call ff_xy              ; obj_in_view
        push de
        ld de,(cam_x)
        or a
        sbc hl,de
        dec h                   ; x less the arcade's camera x (cam_x + 256)
        ld de,16
        add hl,de
        dec hl                  ; x - cam_x + 15 in 0 .. 287
        ld de,288
        or a
        sbc hl,de
        pop hl
        ret nc
        ld de,(cam_y)
        or a
        sbc hl,de
        ld de,15
        add hl,de               ; y - cam_y + 15 in 0 .. 287
        ld de,288
        or a
        sbc hl,de
        ret nc
        ld a,(ix+FS_T)
        or a
        jr z,fla_step
        dec (ix+FS_T)
        jr fla_box
fla_step:
        ld a,(ix+FS_C)          ; the next step (0-12)
        inc a
        cp 13
        jr c,fla1
        xor a
fla1:
        ld (ix+FS_C),a
        or a
        jr nz,fla_b
        ld hl,(FF_REC)             ; step 0: frame 1 for the variant's wait
        inc hl
        ld e,(hl)
        ld d,0
        ld hl,la_wait-1
        add hl,de
        ld c,(hl)
        ld b,1
        jr fla_set
fla_mid:                        ; (LZ1) steps 2-12: on the Z80 machines the held look draws nothing new (ff_pic's
        ld a,(cpu_r8)           ; compare shows frames 2-5 as LA_HOLD), so no compare is due; the R800's as before
        or a
        jr z,fla_wr
        jr fla_set
fla_b:
        ld c,a                  ; steps 1-12: frames 2 3 4 5, 2 ticks each
        dec a
        and 3
        add a,2
        ld b,a
        dec c
        ld c,1
        jr nz,fla_mid
        push bc                 ; (step 1: sound $27)
        ld a,027h
        call sfx
        pop bc
fla_set:
        ld hl,FF_DIRTY
        ld (hl),h
fla_wr:
        ld (ix+FS_FR),b
        ld (ix+FS_T),c
fla_box:
        call ff_xy              ; the hit box: the emitter's (0, -104, 8, 8)
        ld bc,-104
        ex de,hl
        add hl,bc
        ex de,hl
        ld bc,8*256+8
        call ff_box
        call ff_near            ; (PACE2: as ftu_hit)
        jr nc,flb_f
        call ff_shots           ; armoured (the spike's rule): weapon 3's shots alone damage it; 0 and 1's spent ($1D)
        jr z,flb1
        cp 12
        jr nz,flb0
        call ff_dmg
        bit 3,(ix+FS_F)
        ret nz
        jr flb1
flb0:
        if V9K                  ; (oc4, round 8) without a sound (sound_class $4C90 + $18 is 0), and his fist does not reach it nor turn his
flb1:   jr flb2                 ; attack into a punch (punch_ok $4CF6 is 0 for $18, as for $17 and $1F: MAME n8t)
        ds 21, 0                ; (every other byte of this bank stays at its place)
        else
        dec a
        ld a,01Dh
        call z,sfx
flb1:
        call ff_punch
        jr z,flb2
        ld a,4
        call ff_dmg
        bit 3,(ix+FS_F)
        ret nz
        jr flb2
        endif
flb_f:
        call ff_unp
flb2:                           ; the beam's touch (frames 2-5): the spike's rule (obj_step5; 24 ticks between touches),
        ld a,(ix+FS_FR)         ; its box (0, -48, 8, 48)
        cp 2
        ret c
        ld a,(FF_COOL)
        or a
        ret nz
        ld a,(r_seq)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        if V9K                  ; (oc4: his state 4 alone, $562C, as the spike's)
        ds 3, 0
        else
        cp 6
        ret z
        endif
        call ff_xy
        ld bc,-48
        ex de,hl
        add hl,bc
        ex de,hl
        ld bc,8*256+48
        call ff_box
        call robo_body
        call box_hit
        ret z
        ld a,24
        ld (FF_COOL),a
        ld a,10*DAMAGE_X        ; ($599C: 10)
        jp robo_loss
la_wait:                        ; laser_times ($8F98) step 0 by variant 1-3 (the step's +$1C: its ticks less 1)
        db 60,90,30
LA_HOLD:   equ 2                ; (LZ1) the beam's frame held on the Z80 machines (ff_pic's ffc2): frame 2 is the nearest
                                ; of the four to the arcade's look over the lit period (mean dE76 33.3 against the
                                ; arcade's frames 2-5, frames 5 / 4 / 3 37.0 / 39.4 / 40.7; build/archive/m2/pace/lz1.md)
        endif
; --- hits
ff_box:                         ; HL = x, DE = y, B, C = half w, h: bx_b
        ld (bx_b),hl
        ld (bx_b+2),de
        ld a,b
        ld (bx_b+4),a
        ld a,c
        ld (bx_b+5),a
        ret
ff_near:                        ; (F10b2) C when bx_b's x lies within 48 px of the screen (cam_x + 208 to + 559: msx/
        ld hl,(bx_b)            ; magnet.asm mg_near's rule): his shots (alive from the camera + 8 to + 263, boxes 24
        ld de,(cam_x)           ; px at most) and his fist reach no box farther
        or a
        sbc hl,de
        ld de,-(256-48)
        add hl,de
        ld de,352
        or a
        sbc hl,de
        ret
ff_shots:                       ; bx_b set, near (ff_near's C: the callers test it, PACE2): the first of his shots on it
                                ; spent (msx/enemies.asm shot_hit, through slot 7 for weapon 2's once-a-slot bits, as
                                ; msx/boss4.asm sh_box): NZ and A its damage (1 weapons 0 and 1, 4 weapon 2, 12 weapon
                                ; 3), Z none (F10b2: none off the screen)
                                ; (F10b5) shot_hit only when a shot's x lies within its half width + 33 px of the
        ld a,(bx_b+4)           ; box's: a shot's boxes reach 24 px from its x at most (shot_boxes, shot_boxes2,
        add a,33                ; weapon 3's 24), and shot_hit changes nothing without a hit
        ld c,a
        ld hl,shots
        ld b,NSHOTS
ffh_s:
        ld a,(hl)
        inc a
        jr z,ffh_n              ; (free)
        push hl
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(bx_b)
        or a
        sbc hl,de
        call abs_hl
        ld a,h
        or a
        jr nz,ffh_f
        ld a,l
        cp c
        jr nc,ffh_f
        pop hl
        jr ffh1
ffh_f:
        pop hl
ffh_n:
        ld de,SHOT_LEN
        add hl,de
        djnz ffh_s
        xor a
        ret
ffh1:
        ld a,(cur_slot)
        push af
        if V9K                  ; (om4) map 5: weapons 2 and 3 once through each of them (a shot of weapon 3 broke one of two spikes: MAME n7t
        ld a,(st_map)           ; 1505): the numbers 3 to 6 by the record, four in a row of the list's never the same. 7 stays the boss's
        cp 5
        ld a,7
        jr nz,ffh2
        ld a,(FF_REC)           ; (13 bytes a record: its low byte mod 4 is the record's number, less a constant)
        and 3
        add a,3
ffh2:
        else
        ld a,7
        endif
        ld (cur_slot),a
        push ix
        if V9K
        call ffh_sh             ; (oc4: map 6's have marks of their own, msx/far28.asm)
        else
        call shot_hit
        endif
        pop ix
        pop bc
        push af
        ld a,b
        ld (cur_slot),a
        pop af
        ret
ff_punch:                       ; bx_b set: NZ when his punch strikes it now (once a punch: FS_F bit 6); when his fist
        ld a,(r_f236)           ; meets it and he is not punching, his attack punches (close_any: msx/solids.asm
        bit 1,a                 ; sd_punch's rule)
        jr nz,fpu1
        res 6,(ix+FS_F)
fpu1:
        ld a,(r_state)          ; (his states 2 on, or aiming up: no fist)
        cp 2
        jr nc,fpu_no
        ld a,(r_aim)
        or a
        jr z,fpu_no
        ld hl,(bx_b)            ; (F10b2) its box 64 px or more from him across (off the screen: ff_unp, PACE2): his
                                ; fist (19 px ahead, half width 11) cannot meet it (half width 8): the boxes not built
        ld de,(rx)
        or a
        sbc hl,de
        call abs_hl
        ld a,h
        or a
        jr nz,fpu_no
        ld a,l
        cp 64
        jr nc,fpu_no
        call fist_box
        call box_hit
        jr z,fpu_no
        ld a,(r_f236)
        bit 1,a
        jr nz,fpu2
        ld a,1
        ld (close_any),a
fpu_no:
        xor a
        ret
fpu2:
        bit 6,(ix+FS_F)
        jr nz,fpu_no
        set 6,(ix+FS_F)
        or 1
        ret
ff_unp:                         ; (PACE2) ff_punch on a box off the screen (ff_near NC): its one side effect, Z
        ld a,(r_f236)
        bit 1,a
        jr nz,fpu_no
        res 6,(ix+FS_F)
        jr fpu_no
ff_dmg:                         ; A = the damage: its energy less it; at 0 dead (state 3, hidden: the map's own
        ld c,a                  ; tile), its points, its explosion (msx/boom.asm, the crates' request) with $25
        ld a,(ix+FS_E)
        sub c
        jr z,fdm1
        jr c,fdm1
        ld (ix+FS_E),a
        ret
fdm1:
        ld (ix+FS_E),0
        ld a,(ix+FS_F)
        or 00Bh                 ; (dead, state 3)
        ld (ix+FS_F),a
        ld b,(ix+FS_FR)         ; (B: the frame it had: the spike's explosion at its middle)
        ld (ix+FS_FR),0
        ld hl,FF_DIRTY          ; (PACE2: as ftu_aim)
        ld (hl),h
        ld hl,(FF_REC)
        ld a,(hl)
        ld de,0400h
        cp 01Fh
        jr z,fdm2
        ld de,1000h
        if M6_ON
        cp 018h                 ; (M6b4b) the laser: 500 (points_table $1E1A)
        jr nz,fdm2
        ld de,0500h
        endif
fdm2:
        push bc
        call score_de
        ld a,025h
        call sfx
        pop bc
        if V9K
        call ffd_m              ; A = st_map (oc4: map 6's have theirs from there, msx/far28.asm). (om4) map 5's in the explosions' table (msx/ram2.asm x4_exs), at the arcade's own place, 8 under the object's
        cp 5                    ; ($5136 by type), as its people's and its robots' (msx/far6.asm td_boom)
        jr nz,fdm5
        call ff_xy
        ex de,hl
        ld bc,8
        add hl,bc
        ex de,hl
        jp ex_spawn
fdm5:
        endif
        ld hl,(FF_REC)             ; the explosion 24 px under its box's centre (the crates'): the turret's y - 8, the
        ld a,(hl)               ; spike's y - 8f
        ld c,8
        cp 01Fh
        jr z,fdm3
        if M6_ON
        cp 018h                 ; (M6b4b) the laser: its box's centre, y - 104
        ld c,104
        jr z,fdm3
        endif
        ld a,b
        add a,a
        add a,a
        add a,a
        ld c,a
fdm3:
        call ff_xy
        ld a,e
        sub c
        ld e,a
        ld a,d
        sbc a,0
        ld d,a
        ex de,hl
        ld bc,24
        add hl,bc
        ex de,hl
        push hl                 ; (msx/solids.asm sd_bmreq: the first of BM_Q0 and BM_Q1 free; none free, none)
        ld hl,(BM_Q0)
        ld a,h
        or l
        ld hl,BM_Q0
        jr z,fdm4
        ld hl,(BM_Q1)
        ld a,h
        or l
        ld hl,BM_Q1
        jr z,fdm4
        pop hl
        ret
fdm4:
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
        inc hl
        ld (hl),e
        ret

; --- dir16_up ($11A46): HL = its x, DE = its y: A = his way from it in 16 (0 up, 4 right, 8 down, 12 left). (om4) The arcade's own rule:
; it divides |dy| by |dx|, then divides the remainder without its 65536, so the fraction is lost: the quotient's whole part alone is
; compared with 50, 171, 383 and 1287 (/ 256): 0 level, 1 two steps from it, 2 to 5 three, from 6 on straight up or down, one step never.
; dx 0: up when he is above, else right; dy 0: right, or down when he is left of it ($11ADE). (MAME n7p 166: a turret's shots across, where
; the exact slope sent them down; msx/far10.asm of_dir16, rounds 4 and 5's, keeps the exact one)
ff_dir16:
        push hl
        ld hl,(ry)
        or a
        sbc hl,de
        ld a,h
        pop de                  ; DE = its x
        push af                 ; (S: he is above)
        call abs_hl
        push hl                 ; |dy|
        ld hl,(rx)
        or a
        sbc hl,de
        ld a,h
        pop de                  ; DE = |dy|
        push af                 ; (S: he is left)
        call abs_hl             ; HL = |dx|
        ld a,h
        or l
        jr z,fdr_x
        ld a,d
        or e
        jr z,fdr_y
        ex de,hl
        ld bc,6*256             ; C = |dy| / |dx|, 6 at most
fdr_q:  or a
        sbc hl,de
        jr c,fdr_e
        inc c
        djnz fdr_q
fdr_e:  ld a,c
        or a
        jr z,fdr_k
        cp 6
        ld a,4
        jr z,fdr_k
        dec c
        ld a,2
        jr z,fdr_k
        inc a
        jr fdr_k
fdr_x:  pop af
        pop af
        ld a,4
        ret p
        xor a
        ret
fdr_y:  pop af
        pop bc
        ld a,4
        ret p
        add a,a
        ret
fdr_k:
        ld c,a                  ; C = k (0 level, 4 straight up or down)
        pop af                  ; (left?)
        ld b,4
        jp p,fdr4
        ld b,12
fdr4:
        pop af                  ; (above?)
        ld a,b
        jp m,fdr_up
        cp 4                    ; below: right 4 + k, left 12 - k
        ld a,b
        jr nz,fdr5
        add a,c
        ret
fdr5:
        sub c
        ret
fdr_up:
        cp 4                    ; above: right 4 - k, left 12 + k (16: 0)
        jr nz,fdr6
        sub c
        ret
fdr6:
        add a,c
        and 15
        ret

; --- a projectile at its own speed
