; msx/v9k/v9ram.inc (K3v, 2026-12-01): the V9990 renderer's RAM in page 0 (mapper segment V9_SEG) and its ports, out of
; msx/v9k/v9r.asm, so that code of the renderer's in a ROM bank (msx/v9k/v9hud.asm in FAR30) reads the same map.
; Page 0: 0004h-00F9h map 1's second run of crowd slots (msx/ram.inc XS_BB); 0100h on the code (msx/v9k/v9r.asm,
; copied by msx/v9k/v9boot.asm), then OVL0-OVL1 and HSAT below REMAP2 (1E00h) and REMAP3 (1F00h); KEYMAP from 2000h
; to HYS (msx/v9k/v9ovf.asm: 2F00h), HYS, OBJB, OBJT and OBJI to 3100h; SLOTKEY and the rest to 3FFFh.

V9_VRAM:   equ 60h
V9_PALP:   equ 61h
V9_REG:    equ 63h
V9_SEL:    equ 64h
V9_STAT:   equ 65h
V9_INT:    equ 66h
V9_SYS:    equ 67h

KEYMAP:    equ 2000h            ; V9_NKEY: a key's slot + 1 (the store index; 0: none)
SLOTKEY:   equ 3100h            ; 2 x 256: each slot's key (FFFFh none)
SLOTPIC:   equ 3300h            ; 256: the picture that last used each slot
SATBUF:    equ 3400h            ; 125 x 4: the next sprite table
COLQ:      equ 3600h            ; the columns for the next blank: n, then each its ring column (bit 7: layer B), 2 x NROWS
HUDG:      equ 3780h            ; 6 x 32: the HUD's text rows (glyph numbers, 0 blank)
HUDL:      equ 3840h            ; 4 a block: the glyphs its cells hold
HUDM:      equ 38A0h            ; a block's banks (bit 0: bank 0's cell, bit 1: bank 1's)
RING_F:    equ 3A00h            ; 64: the world column (low byte) each ring column of layer A holds (FFh none)
RING_B:    equ 3A40h            ; 64: layer B's
SWRAM:     equ 3A80h            ; the swaps' runs (copied from the head: blank, mid, low)
CELLBUF:   equ 3C00h            ; 128: a HUD cell being uploaded
CMDB:      equ 3C80h            ; (K3f) 21: LMMM's R#32-R#52 (SX, SY, DX, DY, NX, NY, ARG, LOP, mask, FC, BC, OP)
NSWAP:     equ 3E00h            ; 256: each byte with its nibbles swapped (a mirrored cell's pixels)
LINECNT:   equ 3D00h            ; 256: the sprites on each line of the next table
VARS9:     equ 3900h
v9_ready:  equ VARS9            ; 1: a picture waits for the blank
hud_st:    equ VARS9+1          ; the line interrupts taken this frame
v9_npic:   equ VARS9+2          ; word: the pictures built
v9_frames: equ VARS9+4          ; word: the V9990's frames
v9_shown:  equ VARS9+6          ; word: the pictures shown
v9_ovf:    equ VARS9+8          ; word: the sprite-lines over 16 (the V9990 drops them), all pictures
v9_ovmax:  equ VARS9+10         ; the most on one line
v9_miss:   equ VARS9+11         ; word: pieces with no slot, objects with no picture
nxreg:     equ VARS9+13         ; 4: R#19, R#20, R#23, R#24 for the next blank
camxw:     equ VARS9+17         ; word: the world x of the screen's left (cam_x + 256)
camyw:     equ VARS9+19         ; word: cam_y + 36 (the window's first line, raster 36)
nsat:      equ VARS9+21         ; the next table's entries
hand:      equ VARS9+22         ; the cache's clock hand
ax16:      equ VARS9+23         ; word: an object's anchor, screen x
ay16:      equ VARS9+25         ; word: screen y (the V9990's line)
cur8:      equ VARS9+27         ; the caller's bank at 8000h
recb:      equ VARS9+28         ; a picture record's bank
blk_k:     equ VARS9+29
tmpw:      equ VARS9+30         ; word
v9_ticks:  equ VARS9+32         ; word: the pictures since the round began (the gate's pace: logic ticks are the game's)
hurt9:     equ VARS9+45         ; (K3o) r_hurt at the last picture (his hit's flash, obj_robo)
v9_r15:    equ VARS9+46         ; (TM1) R#15 as the renderer last wrote it (msx/v9k/v9boot.asm v9b_open: no read back)
v9_r8:     equ VARS9+47         ; (TM3B) R#8 as last written (v9_round 02h; v9b_open's end and v9_irq 82h): v9_r15 + 1
        if v9_r8 != v9_r15+1
        error "msx/v9k/v9ram.inc: v9_irq reaches v9_r15 as v9_r8 - 1"
        endif
CU_NST:    equ 0721h            ; (M1D; m2a: 0721h) cell_up's V9_NSTORE operand (msx/v9k/v9r.asm checks it): msx/v9k/v9boot.asm sets 0 from a
                               ; new life's closing to its opening's end (the store's rows under C and D out): the CPU uploads
V9_STEND:  equ 3C6Ah            ; (F16) word: st_load's end (msx/v9k/v9boot.asm VS_STEND: CELLBUF's, free at a set-up)
                                ; (m2a) cblob: 38E0h (16 blobs), below VARS9: 3CA0h-3CA3h free (m2r5: 3CA3h)
SC_ST:     equ 3CA0h            ; (m2r5) STAGE CLEAR (msx/v9k/v9text.asm sc_arm, sc_hud): 0 off, 1 armed, 2 shown
SC_PH:     equ 3CA1h            ; (m2r5) bit c: HUD block SC_B0 + c's phase when STAGE CLEAR's cell c went into it
SC_T:      equ 3CA2h            ; (m2r5) sc_swp's temp: a run's bytes (3n)
car_on:    equ 3CA4h            ; (K3p) 1: the shown picture's window shows the police car (its band's colours)
car_nx:    equ 3CA5h            ; (K3p) the same, the picture being built
car_ph:    equ 3CA6h            ; (K3p) 1: this frame's car band still to begin (the line interrupt at V9_CAR_IL)
car_lnx:   equ 3CA7h            ; (K3p) word: the light's names for the picture being built (a row of car_lt)
lt_nx:     equ 3CAAh            ; (K3v) the traffic light's block for the picture being built (obj_lt): 0 none, 1 its
                                ; phase's, 2 the sky's (once, after it leaves the window)
lt_on:     equ 3CABh            ; (K3v) 1: the shown picture shows the light (its runs counted in: lt_cnt)
lt_ph:     equ 3CACh            ; (K3v) 1: this frame's restore at V9_IL_LT still to come
lt_s:      equ 3CADh            ; (K3v) its block's first ring column in the back
lt_pat:    equ 3CAEh            ; (K3v) word: its block's first pattern
edfo:      equ 3CB0h            ; (K3v) word: ED-209's records' offset (its hit's flash: the green ones)
lmp_t0:    equ 3CA9h            ; (K3u) the picture's tick before the traffic light's lamp spawns (its trigger)
RTXRAM:    equ 3CC0h            ; (m2a) 64: the round's texts' drawer's (step m2r; free until it comes)
RTX_LEN:   equ 64
        if (CMDB+21 > car_on) | (edfo+2 > RTXRAM) | (RTXRAM+RTX_LEN > LINECNT)
        error "msx/v9k/v9ram.inc: CMDB, the car's and the light's bytes, edfo and RTXRAM overlap"
        endif
M2X_AT:    equ 0BFB0h           ; (m2r2) FAR30's entries for map 2's shutters (msx/v9k/v9boot.asm m2x_tab, at this fixed
M2X_FRAME: equ M2X_AT+0         ; place; msx/v9k/v9text.asm calls them through fx_far, each one's argument in C): vo_frame,
M2X_WAIT:  equ M2X_AT+3         ;   vo_wait (C frames), vo_r8 (R#8 = C), vo_umap (A = C), vo_mprep, vo_mfull, vo_msat,
M2X_R8:    equ M2X_AT+7         ;   vo_inval, vo_phase (C), vo_store, lc_keep, lc_back, PLAYER 1 and READY? as sprites,
M2X_UMAP:  equ M2X_AT+11        ;   GAME OVER as sprites, HL = vo_cmpr's return from mul16
M2X_MPREP: equ M2X_AT+15
M2X_MFULL: equ M2X_AT+18
M2X_MSAT:  equ M2X_AT+21
M2X_INVAL: equ M2X_AT+24
M2X_PHASE: equ M2X_AT+27
M2X_STORE: equ M2X_AT+30
M2X_LCKP:  equ M2X_AT+33
M2X_LCBK:  equ M2X_AT+36
M2X_RDY:   equ M2X_AT+39
M2X_OVR:   equ M2X_AT+55
M2X_VCM:   equ M2X_AT+63
M2X_VPON:  equ M2X_AT+70        ; (m2r3) vf_pon: the front's lasting views, as at power-on
M2X_END:   equ M2X_AT+73
M2V:       equ 3C00h            ; (m2r2) FAR30's shutter variables map 2's share (msx/v9k/v9boot.asm VC_V, checked there):
M2V_T:     equ M2V+44           ;   vo_t, vo_pal (6), vo_y, vo_t0, vo_fx to vo_r (8: map 2's compose's; FAR30's vo_comp
M2V_PAL:   equ M2V+54           ;   never runs on map 2), vo_ns, vo_cd (word), vcl_m, vcl_k, vo_life
M2V_Y:     equ M2V+62
M2V_LINE:  equ M2V+42           ;   (m2shl) vo_line, vo_n, vo_left: map 2's twin of vo_phase (msx/v9k/v9text.asm m2_phase)
M2V_N:     equ M2V+43
M2V_LEFT:  equ M2V+60
M2V_T0:    equ M2V+63
M2V_CMP:   equ M2V+64
M2V_NS:    equ M2V+72
M2V_CD:    equ M2V+108
M2V_CLM:   equ M2V+110
M2V_CLK:   equ M2V+111
M2V_LIFE:  equ M2V+112
M2V_CRDY:  equ 3924h            ;   V9_CRDY (VARS9+36)
v9_wait:   equ VARS9+37         ; word: the turns v9_pic waited for the blank (the last picture)
pbank:     equ VARS9+39         ; the palette bank of the sprite put_raw places
flipk:     equ VARS9+40         ; the flips of the cell cell_send loads
hmask:     equ VARS9+41         ; the banks a HUD block's cells use
cqw:       equ VARS9+42         ; (cols_queue) the world column, the data's, the layer's flag
cqd:       equ VARS9+43
cqf:       equ VARS9+44
GLY4:      equ VARS9+48         ; 4: a HUD block's glyphs
hud_chg:   equ VARS9+52         ; (K3e) a HUD block changed this picture
hud_ok:    equ VARS9+53         ; (K3e) HSAT and HLINE hold the HUD's last build (0 at a round's start)
hud_n:     equ VARS9+54         ; (K3e) its table entries
dsth:      equ VARS9+56         ; (K3f) cell_send's place, A18-16
cq_lf:     equ VARS9+186        ; (K3i) word: layer A's world x (to its column) at cols_queue's last run
cq_lb:     equ VARS9+188        ; (K3i) word: layer B's
cq_more:   equ VARS9+190        ; (K3i) nonzero: columns still owed (5 queued at the last run)
sat_top:   equ VARS9+191        ; (K3i) the entries the last table used (those past it are hidden in SATBUF and VRAM)
sat_n:     equ VARS9+192        ; (K3i) the entries the blank uploads (this table's, or the last one's if longer)
hud_same:  equ VARS9+193        ; (K3i) 1: the HUD's inputs as at its last build (hud_sprites copies its table part)
HSIG:      equ VARS9+194        ; (K3i) HSIG_N: the HUD's inputs at its last build
HSAT:      equ 1D60h            ; (K3e) 4 x 2 x V9_NBLK: the HUD's part of the table (K3v: below REMAP2, 2F80h before)
HLINE:     equ 3F00h            ; (K3e) 212: the HUD's line counts
; (K4f) the crowd gate (msx/v9k/v9gate.asm): its bytes from G_V9 (msx/equ.inc: g_tick, g_on first), after HLINE and below
; V9_MARK (3FF0h, msx/v9k/v9boot.asm), cleared at power-on; its work lines in the 128 bytes after HYS (msx/v9k/v9ovf.asm)
; (m2apt) the street's records waiting apart (msx/equ.inc sp_ap, SP_APN places): on map 2 each place's camera stamp, the
; camera when its record came into view (msx/v9k/v9gate.asm g_apf: read with the queue full; gbk2: its queue entry's
; stamp, the bike's rule), put back on its queue entry when it joins (g_jpush), so that it comes from its edge as the
; arcade's, not inside the view. In page 0's free room left by hc_rm (msx/v9k/v9ovf.asm checks its place), written before
; it is read (a place's stamp with its index).
SP_APC:    equ 1710h            ; SP_APN words (at most SP_APCN bytes)
SP_APCN:   equ 20
g_rtk:     equ G_V9+2           ; the tick of the refusals in g_ref
g_ref:     equ G_V9+3           ; bit q: queue q's head refused in that tick
g_wt:      equ G_V9+4           ; 3 words: the ticks each queue's head has waited so far
g_nh:      equ G_V9+10          ; word: the holds (enemies that waited for room, from power-on)
g_sw:      equ G_V9+12          ; word: their ticks, summed
g_mw:      equ G_V9+14          ; word: the longest
g_top:     equ G_V9+16          ; the head's first line on the window
g_bot:     equ G_V9+17          ; its last
g_n:       equ G_V9+18          ; the lines checked from g_top (at most 128)
g_d:       equ G_V9+19          ; +1 or -1: g_band's count
g_gy:      equ G_V9+20          ; word: an object's y on the window's lines (its world y - camyw)
g_mx:      equ G_V9+22          ; word: an object's lowest cells' first line + 4000h (msx/v9k/v9gate.asm g_cells)
g_mc:      equ G_V9+24          ; its cells there
g_ty:      equ G_V9+25          ; the head's type
g_q:       equ G_V9+26          ; (K4g) the queue being decided (0-2)
g_cert:    equ G_V9+27          ; (K4g) bit q: queue q's head refused for good while ED-209's room is kept (g_edon)
G_LEN:     equ 28
GWORK:     equ 2F80h            ; 128: the lines' counts from g_top
g_eds:     equ VARS9+252        ; (K4g) the last picture's sprite-table entries of ED-209 (msx/v9k/v9r.asm, around obj_ed):
g_ede:     equ VARS9+253        ;   its first and nsat after it (msx/v9k/v9gate.asm g_ed takes them out of the count)
g_ebs:     equ VARS9+254        ; (K4g) and the enemies' bullets' (around obj_bullets): an object whose first entry lies
g_ebe:     equ VARS9+255        ;   between them is a bullet, its id its eb_tab block (g_shsub: ED-209's shells, type 5)
OBJT:      equ 3080h            ; (K4c, from msx/v9k/v9ovf.asm) 2 x OB_MAX: each object's first table entry, its class (1
OB_MAX:    equ 32               ; enemy, 2 prop, 0 never moved; bit 7 taken out, bit 6 drawn into layer A)
nobj:      equ VARS9+58         ; (K4c) the objects marked this picture (0FFh: too many, no move this picture)
        if (HLINE+212 > G_V9) | (G_V9+G_LEN > 3FF0h) | (GWORK&127) | (GWORK+128 > 3000h)
        error "msx/v9k/v9ram.inc: the crowd gate's bytes overlap"
        endif
        if HSAT+8*V9_NBLK > 1E00h
        error "msx/v9k/v9ram.inc: HSAT passes REMAP2 (1E00h)"
        endif
HUDP:      equ 38C0h            ; a HUD block's phase (its two pairs of slots alternate: the shown pair is never written)
cblob:     equ 38E0h            ; (m2a) 16: the cell blobs' first banks (K3p's 4 at 3CA0h: up to V9_NCBLOB 16, below
                                ; VARS9, so that it never reaches v9_wait as at VARS9+34; HUDP's clear writes 21)
        if (HUDP+V9_NBLK+1 > cblob) | (cblob+16 > VARS9)
        error "msx/v9k/v9ram.inc: cblob meets HUDP or VARS9"
        endif

HEAD:      equ V9H_BANK         ; map 1's head: the shared tables' (the HUD's blocks and glyphs) and the code's assembled
                                ; values (map 1's); (m2d) a picture's code reads the loaded map's (v9_hbank, its sites)
; (m2d) maps as data (msx/v9k/v9rset.asm v9_mapset, tools/v9k/m2d/v9mt.py): page 0's map sites (MP_TAB, MP_N9 + 1 words:
; their operands, then scn_tab's place) just below OVL0 (1BB0h), and below them MV: the MT of the map loaded (MT_LEN9
; bytes, from the head's bank 0 at MT_AT), then v9_mreq below it. Their room is page 0's free room past the code.
ZX_RAM:    equ HSAT-192         ; (m2g) msx/v9k/v9unz.asm's zx_v9 in a set-up (in the overlay lists' room: 192 bytes)
MP_N9:     equ 53               ; tools/v9k/m2d/v9mt.py MP_N (msx/v9k/v9ovf.asm checks it; m2g: mp_cof; m2k: mp_b14,
                                ; mp_nbl; m2k2: map 2's eleven, below)
MT_LEN9:   equ 128              ; its MT_LEN
MV_AT:     equ 1AE8h            ; (m2k2) 170de76a's place: map 1's code reads MV's fields where it did (no byte moves)
MP_TAB:    equ 1A04h            ; (m2k2) moved below MV (with mp_desc after it, out of FAR30), so that MV stays
MPD_TAB:   equ MP_TAB+2*(MP_N9+1)  ; (m2k2) mp_desc (tools/v9k/m2d/v9mt.py v9mtd.inc, in page 0's copy): MP_N9 x 2
v9_mreq:   equ MV_AT-1          ; the map v9_init loads (msx/v9k/v9boot.asm: power-on 0, map 1's; v9b_fend the round's)
v9_map:    equ MV_AT+2          ; the map whose set is loaded (its MT's MTO_MAP; 0 at power-on)
v9_hbank:  equ MV_AT+33         ; its head's first bank (MTO_PAD, free in the MT: v9_mapset writes them)
v9_pbank:  equ MV_AT+34         ; its patterns' first bank
v9_hstk:   equ MV_AT+35         ; its head's bank + the keys' (MTO_STK_B)
v9_stmap:  equ MV_AT+36         ; the map whose keys the store holds (0: none)
; (m2k2) map 2 at no cost to map 1 (m2k's colours, m2k2): page 0's code is 170de76a's up to its end (15ABh); map 2's own
; page-0 code sits past it, reached only through map sites whose map 2 values point into M2JT (map 1's values are the
; operands the code was assembled with: tools/v9k/m2d/v9mt.py, m2d_sites.py). Then free room (m2e's), scn_key, map 2's
; scene table (SCNBUF) and REMAP1 in one copy of v9_mapset's (the scene table's place is a site), ov_ent's bank pages
; (OVB_TAB), MP_TAB and mp_desc, v9_mreq and MV. On map 2, map 1's scn_tab (0E29h, 240 B) is free too.
M2JT:      equ 15B0h            ; (m2k2) map 2's jump table: put_s2, m2_om8, scn_chk2, put_raw2, wadr2 (3 B each)
; (m2k3) map 2's bottom HUD group by stretch (A-F: msx/v9k/v9ovf.asm scn_chk2, wadr2, scroll_w2; msx/v9k/v9draw.asm
; m2k3's part): LOW's run of the stretch shown and of the next one in scn_tab's room (map 2's RAM: v9_mapset(1) copies
; map 1's scene table back); the stretch, its run's switch for the blank (msx/v9k/v9ovf.asm places them)
M2_LOW0:   equ 0E29h            ; (m2k3) 66: a stretch's LOW run (tools/v9k/m2k3/m2k3_low.py LOW_MAX)
M2_LOW1:   equ M2_LOW0+66       ; (m2k3) 66: the other
M2K3V:     equ 17BAh            ; (m2k3) st_cur (the stretch, 0FFh none), sw_pend (1: sw_new for mp_swo at the next
                                ;   blank with a picture), sw_new (word): map 2's page-0 data
d3_m2k3:   equ FAR_AT+0C00h     ; (m2k3) FAR33's part: +0 a new stretch (C; DE its run's slot), +3 a bottom cell (m2i: +6, +9, from 0C00h)
M2_STCUR:  equ M2K3V            ; (m2k4) FAR33's names for them: st_cur, sw_pend, sw_new (msx/v9k/v9ovf.asm checks)
M2_SWPEND: equ M2K3V+1
M2_SWNEW:  equ M2K3V+2
M2RM:      equ M2JT+27          ; (m2k4) map 2's page-0 remap of a bottom cell's pens (msx/v9k/v9ovf.asm m2rm), for FAR33
M2_NYREG:  equ 17A7h            ; (m2j2) page 0's nyreg and nyregb (msx/v9k/v9ovf.asm checks), for FAR33's Way A
M2_SCNP:   equ VARS9+73         ; (m2dth) msx/v9k/v9ovf.inc's scn_ptr (word; msx/v9k/v9van.asm checks), for FAR34's shutters
M2_VREC:   equ 64+47            ; (m2dth) Way A's VV_REC at tc_slot + M2_VREC, its frame 1 grid (msx/v9k/v9van.asm checks:
M2_VVR1:   equ 46               ;   VV_R1, VV_W, VV_H, VV_G1, VV_PB), for FAR34's shutters (the van kept through a new life)
M2_VVW:    equ 20
M2_VVH:    equ 11
M2_VVG1:   equ 66
M2_VVPB:   equ 7360
M2_VPH:    equ 3                ; (m2dth) offsets in VV_REC: VV_PH (8-9: the van in layer A), VV_K, VV_R0, VV_NC (word),
M2_VK:     equ 4                ;   VV_DH, VV_DS; m2_lcl keeps them at +22 (7 bytes) and m2_rnd puts them back (marker
M2_VR0:    equ 7                ;   +29 5Ah); +22 to +34 are free in Way A's record (msx/crane.asm's VN+69 on are map 3's)
M2_VDH:    equ 20
M2_VSV:    equ 22
M2_VMK:    equ 29
MP_SWO:    equ 043Bh            ; (m2k4) mp_swo (msx/v9k/v9r.asm): LOW's run's operand at +1 (msx/v9k/v9ovf.asm checks)
M2_WADR:   equ 0148h            ; (m2k4) wadr, map 1's place (checked there): FAR33's cells written past wadr2's site
M4V:       equ M2_LOW1+66       ; (m2k4) map 2's RAM in scn_tab's room past the LOW slots: the bottom blocks built ahead
pb_st:     equ M4V              ;   the stretch they are built for (0FFh: none)
pb_v:      equ M4V+1            ;   bit b: bottom block b's hidden pair holds them (its glyphs as HUDL holds)
sw_fl:     equ M4V+2            ;   bit b: block b flipped at this picture's switch (m3_cell keeps that pair)
pb_m:      equ M4V+3            ;   8: their masks (HUDM's bits)
m4_t:      equ M4V+11           ;   FAR33's temporaries: the switch's blocks, the block, the stretch, the slot, the mask,
m4_k:      equ M4V+12           ;   the glyphs' bank-0 parts
m4_st:     equ M4V+13
m4_sl:     equ M4V+14
m4_mk:     equ M4V+15
m4_g0:     equ M4V+16
m4_f:      equ M4V+17           ;   the switch's: a block built again (hud_ok 0); m4_hud's entries, x, y
m4_n:      equ M4V+18
m4_x:      equ M4V+19
m4_y:      equ M4V+20
M4V_N:     equ 21
M2H_S:     equ M4V+M4V_N        ; (m2r4) 2: map 2's HUD (msx/v9k/v9text.asm m2_hud): the score's two highest BCD bytes at
                                ;   its last picture (map 2's RAM in scn_tab's room, past M4V)
; (m2ts2) round 2's opening's store keys (msx/v9k/v9text.asm m2s_arm, m2s_tick): map 2's RAM at the top of scn_tab's room
M2S_K:     equ 0E29h+240-2      ; (m2ts2) 2: the next store key to send after the round's opening (0: none owed); cell_up's
                                ;   CU_NST equals it while keys are owed (v9text.asm checks it lies past M2H_S, in scn_tab)
; (m2s16) map 2's solids by the props rule (c) (msx/v9k/v9gate.asm s16_sol, FAR24; FAR33's ds_sol calls it after each):
; map 2's RAM in scn_tab's room past M2H_S, below M2S_K
S16_N:     equ 18               ; the solids' states: SD_CAP (msx/ram.inc: 17 objects), then the flying drum's
S16_DF:    equ S16_N-1          ;   (the flying drum's index)
S16_T:     equ M2H_S+2          ; S16_N: a solid's state: bit 7 out (left out whole), bits 0-6 then its pictures in a row
                                ;   with room on its lines; 0 in
S16_P:     equ S16_T+S16_N      ; S16_N: the picture each was drawn last (v9_npic's low byte)
s16_nlv:   equ S16_P+S16_N      ; word: the leaves (a solid taken out of the table, from in)
s16_nbk:   equ s16_nlv+2        ; word: the returns
S16_END:   equ s16_nbk+2
M2SH_RAM:  equ S16_END          ; (m2shl) 41: map 2's shutters' list walk and command run (msx/v9k/v9text.asm m2_rws),
M2SH_LEN:  equ 41               ;   copied there from FAR34 at each walk (the R800 reads the cartridge slowly): map 2's
                                ;   RAM in scn_tab's room past S16_END, below M2S_K
        if (M2SH_RAM < S16_END) | (M2SH_RAM+M2SH_LEN > M2S_K)
        error "msx/v9k/v9ram.inc: M2SH_RAM off scn_tab's free room (S16_END to M2S_K)"
        endif
S16_HOLD:  equ 12               ; the pictures in a row with room before a solid out comes back (map 1's props' HY_HOLD,
                                ;   msx/v9k/v9ovf.inc: msx/v9k/v9draw.asm checks they agree)
S16_SOL:   equ FAR_AT+1E00h     ; s16_sol's place in FAR24 (past the gate's code: msx/v9k/v9gate.asm checks it)
M4_AHEAD:  equ 160              ; (m2k4) the course s before a stretch's start from which its blocks are built ahead
scn_key:   equ 17BEh            ; (m2k) word: map 2's scene key (camxw + camyw)
SCNBUF:    equ 17C0h            ; (m2k) map 2's scene table (SCN_MAX), REMAP1 right after it (one copy)
SCN_MAX:   equ 320
REMAP1:    equ 1900h            ; (m2k) 256: bank 1's pixel pairs in layer A's entries (path (b); tools/v9k/m2d/v9mt.py)
OVB_TAB:   equ 1A00h            ; (m2k2) 4: ov_ent's remap page by palette bank (msx/v9k/v9draw.asm)
