; msx/bike_ram.inc (included by msx/far.asm and by msx/bikevdp.asm in FAR5): the motorcycle's VDP
; picture's state and constants (msx/bikevdp.asm's header). FAR keeps them (msx/gren.asm reads BK_ANY,
; and its labels are where tools/gate reads them) since the picture's code moved to FAR5
; (docs/F5_DESIGN.md 6.2 step 1).
BK_SX:     equ 144             ; the scratch: page 2, x 144-255, lines 672-767 (the tile cache's columns
BK_SY:     equ 672             ; 9-15, rows 10-15): a union of up to 112 x 96 (the job lags the bike by
BK_UW:     equ 112             ; a few ticks; the wheelie's last box and riding's first, 93 lines)
BK_UH:     equ 96
BK_CX:     equ 64              ; the cache: x 64-143, lines 688-767 (columns 4-8, rows 11-15): a box of
BK_CY:     equ 688             ; up to 80 x 80
BK_W:      equ 80
BK_BY:     equ 640             ; the vertical maps' band: its first line (page 2, the tile cache's row 8)
BKR:       equ GNR+36          ; F224h-F23Fh (the dumps' F200h-F23Fh: tools/checkframe.py reads it)
bk_res:    equ BKR             ; 1: the tile cache's blocks held
bk_set:    equ BKR+1           ; the set in the bands: 2 x set + facing (FFh: none)
bk_dx:     equ BKR+2           ; word: the box drawn: its map x (FFFFh: none), line, width, height,
bk_dy:     equ BKR+4           ;   picture, facing, the picture's map x (word, its left before the clip)
bk_dw:     equ BKR+5
bk_dh:     equ BKR+6
bk_dp:     equ BKR+7
bk_df:     equ BKR+8
bk_dpx:    equ BKR+9
bk_nx:     equ BKR+11          ; word: the new box: map x, line, width, height, picture, facing
bk_ny:     equ BKR+13
bk_nw:     equ BKR+14
bk_nh:     equ BKR+15
bk_np:     equ BKR+16
bk_nf:     equ BKR+17
bk_px:     equ BKR+18          ; word: the new picture's map x (its left, before the clip)
bk_ux:     equ BKR+20          ; word: the union: map x, line, width, height
bk_uy:     equ BKR+22
bk_uw:     equ BKR+23
bk_uh:     equ BKR+24
bk_sl:     equ BKR+25          ; the job's next slab
BK_ANY:    equ BKR+26          ; 1: a picture on the pages (gn_tick: the crates' redraw waits)
bk_pw:     equ BKR+27          ; the new picture's width
BKR_LEN:   equ 28
BKT:       equ pcm_s+20        ; F2FAh: the effects' second slot, unused since test38: the temporaries
                               ; (BKT+0 to +13; its last byte is msx/ram.inc's pcm_fr)
bk_vl:     equ BKT             ; word: the new picture's part shown: its left (map x), width
bk_vw:     equ BKT+2
bk_ptr:    equ BKT+3           ; word: bk_load's next byte
bk_v:      equ BKT+5           ; word: its next row's VRAM address
bk_rr:     equ BKT+7           ; word: (bk_box) the range's right
bk_part:   equ BKT+10          ; step 48's strip (0-3: left, right, above, below the old box)
bk_jt:     equ BKT+11          ; the ticks the job under way has taken so far,
bk_k:      equ BKT+12          ;   and the last one's (0-3): the picture is drawn that far ahead
vm_mir:    equ BKT+13          ; 1: the set in the band was loaded mirrored (bk_load through ld_mir: docs/
                               ; F5_DESIGN.md 2.4; BKT+15 to +18: tk_lset on, below; then pcm_fr)
vm_one:    equ BKT+14          ; the actor's class stores one facing (the taker, F5's b2): its sets one bank
                               ; each, a table per facing in it (bk_seta), the other facing loaded mirrored
tk_lset:   equ BKT+15          ; (one facing stored) the set being loaded a few slabs a tick (FFh: none),
tk_lsl:    equ BKT+16          ;   its next slab, and the next one's bytes (word): msx/bikevdp.asm tk_load
tk_lptr:   equ BKT+17
VM_TY0:    equ 005h            ; (b6p) the movers' types, vm_ctab's (msx/bikevdp.asm): the motorcycle and the
VM_TY1:    equ 003h            ;   hostage taker; msx/van.asm vq_mover waits for them before page 2 is the van's
SL_VX:     equ en_vx-en_on
SL_VY:     equ en_vy-en_on
SL_AIR:    equ en_air-en_on
bk_feed:   equ BKT+9           ; 1: bk_tick called from the job's end (the feeder: no set loaded, its
                               ; callers keep their banks at 8000h)
SL_TYPE:   equ en_type-en_on
SL_FRAME:  equ en_frame-en_on
SL_FACE:   equ en_face-en_on
SL_DEAD:   equ en_dead-en_on
