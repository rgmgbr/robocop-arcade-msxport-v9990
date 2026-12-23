; msx/cagetrim.asm: x_cg_trim (M6a2), from msx/cagevdp.asm (oc0, 2026-12-23), an include of msx/far21.asm; and of msx/far2.asm in the builds that leave
; FAR21 out (FAROUT21, tools/mkrom.py --farout: the V9990 edition's, where the V9990 draws the cage and nobody runs the rest of that bank), since
; round 2's row jobs run it as every map's do.
; --- x_cg_trim (msx/vscroll_far.asm lv_trim, every map; C = the row a row job is about to draw): each lift's box drawn
; (LVD; map 6's CG2 too) leaves that ring row's lines, its cache's origin (+11) moving with its top; none left: none
; drawn. No job runs then (feed_step feeds edf before the rows)
x_cg_trim:
        ld a,c
        and 15
        add a,a
        add a,a
        add a,a
        add a,a
        ld c,a                  ; C = the ring row's first page line
        push ix
        ld ix,LVD
        ld a,(lf_n)             ; (maps 6-7's cages: both blocks; lf_n 0: LF_RAM+1 means nothing)
        or a
        jr z,ctr9
        ld a,(LF_RAM+1)
        dec a
        jr nz,ctr9
        if M7_ON                ; (FIX44) maps 6-7: a row job starts, cg_rowp's pass wanted for it (CG3's tail)
        ld a,0FFh
        ld (CG_RJR),a
        endif
        call ctr_one
        ld ix,CG2
        call ctr_one
        if M7_ON                ; (F12c22) map 7's third block, CG3, too (map 6: none drawn, +3 0); untrimmed, its rows
        ld ix,CG3               ;   were drawn over by the row jobs while it counted them drawn, its cache origin stale
        call ctr_one
        ld ix,CG4               ; (F12c29) and the fourth
        call ctr_one
        endif
        pop ix
        jp cg_any
ctr9:                           ; (M6a5b) no cage: F7b's lv_trim, main's: LV_ANY cleared only when the box drawn
        ld a,(ix+3)             ; goes, never when none was drawn (map 3's slabs hold it at 1 with no lift drawn:
        or a                    ; msx/far17.asm; M6a2's clear on every row job dropped it there)
        jr z,ctr10
        call ctr_one
        ld a,(LVD+3)
        or a
        jr nz,ctr10
        ld (LV_ANY),a           ; (the box drawn gone: none)
ctr10:
        pop ix
        ret
ctr_one:                        ; IX -> a block's box drawn, C = the row's first line (kept)
        ld a,(ix+3)
        or a
        ret z                   ; (none drawn; 0 in maps without lifts)
        ld a,(ix+2)
        sub c
        cp 16
        jr nc,ctr_b
        neg                     ; its top in the row: 16 - (line - C) lines out at the top
        add a,16
        ld b,a
        ld a,(ix+4)
        sub b
        jr c,ctr_gone
        jr z,ctr_gone
        ld (ix+4),a
        ld a,(ix+2)
        add a,b
        ld (ix+2),a
        ld a,(ix+11)
        add a,b
        cp CG_RN                ; (M6a6: the caches' ring)
        jr c,ctr_o
        sub CG_RN
ctr_o:
        ld (ix+11),a
        ret
ctr_b:
        ld a,(ix+4)             ; its last line in the row: (last - C) + 1 lines out at the bottom
        ld b,a
        ld a,(ix+2)
        add a,b
        dec a
        sub c
        cp 16
        ret nc
        inc a
        ld e,a
        ld a,b
        sub e
        jr c,ctr_gone
        jr z,ctr_gone
        ld (ix+4),a
        ret
ctr_gone:
        ld (ix+3),0
        ret
        if FAROUT21
cg_any:                         ; (msx/cagevdp.asm's, which is not there then) LV_ANY: a block's picture drawn (no job runs)
        ld a,(CG2+3)
        ld hl,LVD+3
        or (hl)
        if M7_ON
        ld hl,CG3+3
        or (hl)
        ld hl,CG4+3
        or (hl)
        endif
        ld (LV_ANY),a
        ret
        endif
