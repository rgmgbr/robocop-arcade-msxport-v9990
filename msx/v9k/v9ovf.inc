; msx/v9k/v9ovf.inc (m2a, 2026-12-12): msx/v9k/v9ovf.asm's tables' places and variables (K4c, K4d), out of it so
; that the renderer's code in ROM banks (msx/v9k/v9rset.asm in FAR30, msx/v9k/v9draw.asm in FAR33) reads the same
; map. Equates only; after msx/v9k/v9ram.inc (HSAT, SLOTKEY, GWORK, OBJT, OB_MAX, VARS9).

OV_MAX:   equ 36               ; (K3k: 80 before, K3m: 72, K3o: 70; map 1's scenes are all (c): no override; maps 2-7's (b) props will want room back)
OVL0:     equ HSAT-12*OV_MAX   ; (K3v: below HSAT and REMAP2, 2C10h before; (K3k: 2A00h before the bullets' and the car's keys; K3m: 2A40h before the bike's flash; K3o: 2A70h before his hit's flash, 410 keys) OV_MAX x 6: a picture's overrides (name-table address, the map's entry, the canvas's)
OVL1:     equ OVL0+6*OV_MAX
OBJB:     equ 3000h            ; 4 x OB_MAX: its cells: first and last world column, first and last row + 2
OBJI:     equ 30C0h            ; (K4d) 2 x OB_MAX: each object's id (an enemy's slot block; a prop: FFh, its order)
HYS:      equ 2F00h            ; (K4d) HY_N x 8: the objects out lately (the hysteresis): id (0: free), state (bit 7 out,
HY_N:     equ 16               ; bit 6 seen this picture), count (out: pictures in a row with room; in: pictures since its
HY_HOLD:  equ 12               ; return), word: the pictures out. Out: HY_HOLD pictures in a row with room before it comes
HY_WIN:   equ 25               ; back; a leave within HY_WIN pictures of a return counts as a toggle
        if (OVL1+6*OV_MAX > HSAT) | (HYS+8*HY_N > GWORK) | (OBJB+4*OB_MAX > OBJT) | (OBJT+2*OB_MAX > OBJI) | (OBJI+2*OB_MAX > SLOTKEY) | (HYS&255) | (OBJB&255) | (KEYMAP+V9_NKEY+4 > HYS)
        error "msx/v9k/v9ovf.asm: its tables overlap the renderer's"
        endif
ocls:     equ VARS9+57         ; the class of the objects being placed
OC_FLASH: equ 4                ; (fx71) the class of the flash at ED-209's gun: out of the picture when a line is over 16, as a
                               ; prop of a (c) scene; never drawn into layer A (ovf_draw's scenes ask for bits 0 and 1), nor
                               ; one of the crowd's (msx/v9k/v9gate.asm g_satsub: 1)
v9_ovobj: equ VARS9+59         ; word: objects drawn into layer A (all pictures)
v9_ovcut: equ VARS9+61         ; word: objects left out ((c), or no room in the canvas)
ovl_new:  equ VARS9+64         ; word: the list being built
ovl_old:  equ VARS9+66         ; word: the list shown
ovn_new:  equ VARS9+68
ovn_old:  equ VARS9+69
cv_set:   equ VARS9+70         ; the canvas set of the picture being built
scn_cur:  equ VARS9+71         ; the scene (0FFh: none yet)
scn_pend: equ VARS9+72         ; 1: its colours wait for the blank that shows the picture
scn_ptr:  equ VARS9+73         ; word: its record (V9_SCN_REC bytes: start, flags, map2, map3, entries 1-15)
g_c0:     equ VARS9+75         ; the canvas: its first world column (mod 256), its first row + 2, its columns, rows
g_r0:     equ VARS9+76
g_w:      equ VARS9+77
g_h:      equ VARS9+78
rmph:     equ VARS9+79         ; cell_send's remap table page (0: none)
CMASKB:   equ VARS9+80         ; 4 x 12: the canvas's cells to draw, a bit a cell
g_cy:     equ VARS9+128        ; word: the canvas's first line
rslot:    equ VARS9+130        ; the last remap slot
ov_sel:   equ VARS9+131        ; objects taken out this picture
ov_ptr:   equ VARS9+132        ; word: the next override record
c_rec:    equ VARS9+134        ; word
c_k:      equ VARS9+136        ; the scene's flags
c_j:      equ VARS9+137        ; a canvas row
c_i:      equ VARS9+138        ; a canvas column, ov_each's pass
c_mr:     equ VARS9+139        ; a map row
c_wc:     equ VARS9+140        ; a world column
ov_pics:  equ VARS9+141        ; word: pictures with objects taken out
CMD2:     equ VARS9+144        ; 21: LMMM's R#32-R#52 for the canvas (cell_up's CMDB untouched)
nprop:    equ VARS9+165        ; (K4d) the props marked so far (their ids)
hy_nout:  equ VARS9+166        ; word: the leaves (an object out of the table, from in)
hy_ntog:  equ VARS9+168        ; word: the leaves within HY_WIN pictures of a return (toggles)
hy_nback: equ VARS9+170        ; word: the returns
hy_sumd:  equ VARS9+172        ; word: the pictures out, summed over the returns
hy_maxd:  equ VARS9+174        ; word: the longest stay out (pictures)
hy_full:  equ VARS9+176        ; word: leaves with no free entry (back the next picture)
hy_md:    equ VARS9+178        ; hy_run's mode
hy_pass:  equ VARS9+179        ; ovf_pick's pass
hy_id:    equ VARS9+180        ; word
hy_ptr:   equ VARS9+182        ; word
hy_many:  equ VARS9+184        ; word: pictures with more than OB_MAX objects (not sorted)
V9_SCN_REC: equ 80
; (m2i) the hit flash by remap (msx/v9k/v9ovf.asm m2_om8, put_s2; msx/v9k/v9draw.asm d3_green), in KEYMAP's tail past map
; 2's keys (tools/v9k/m2d/mkv9map2.py checks them below G_RAM's): a round's start (v9b_rclr) clears it up to map 1's
; V9_NKEY + 4, so G_OK and the directory start at 0 and the tables are built again at the first green piece
G_RAM:    equ 2BE0h
G_ON:     equ G_RAM+0          ; non-zero while a flashing remap type's record is drawn
G_OK:     equ G_RAM+1          ; GT1 and GT3 built
G_B:      equ G_RAM+2          ; the piece's bank code (3 or 6)
G_T:      equ G_RAM+3
G_K:      equ G_RAM+4          ; word: the piece's key + 1 (the tag)
G_E:      equ G_RAM+6          ; word: its directory entry
GDIR:     equ 2C00h            ; 64 x (slot, tag): the green copies made, by tag mod 64
GT1:      equ 2D00h            ; bank 1's pens to the greens, a byte's two at once (cell_send's remap table)
GT3:      equ 2E00h            ; bank 3's
L4_N:     equ G_RAM+8          ; (m2i) list 4's explosions waiting for d3_scl2 (msx/v9k/v9ovf.asm m2_om8): their count, 80h
L4_MAX:   equ 4                ;   while d3_scl2 draws them; L4Q: their slot blocks (IX), L4_MAX words
L4Q:      equ G_RAM+10
G_TKT:    equ G_RAM+18         ; (m2i2) the taker's hit flash: the tick (cr_tk) it ends at, G_TKF 1 while it holds
G_TKF:    equ G_RAM+19         ;   (msx/v9k/v9draw.asm ds_tk)
G_W2B:    equ G_RAM+20         ; (m2i2) weapon 2's shots' entries on their way to the HUD's end: 3 x 4 bytes (ds_w2)
M2OS:     equ M2K3V-6          ; (m2i) page 0's jp os_run, jp os_one for FAR33 (msx/v9k/v9ovf.asm m2os)
