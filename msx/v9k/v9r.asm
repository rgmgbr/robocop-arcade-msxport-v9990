; msx/v9k/v9r.asm (the far bank FAR31, assembled at 0100h and run from page 0's RAM: msx/v9k/v9boot.asm copies it):
; the V9990 renderer of the edition's first test ROM (K3c, 2026-11-30), map 1 in P1.
;
; It reads the logic's state after each picture's ticks (docs/V9990_SPLIT.md, "The render inputs") and draws it on
; the V9990 with map 1's converted data (tools/v9k/mkv9game.py: build/v9k/game/v9k.inc and the blobs V9H, V9P, V9C1-3):
; - both layers (A the front, B the back), each world column's name-table entries written into the 64-column rings as
;   the camera moves, the scroll registers the arcade's (front = the camera, back = 256 + a quarter: the parallax);
; - the sprites: the HUD's blocks first, then RoboCop's shots, RoboCop, the bullets, the enemies' slots (street,
;   field, hostage) and ED-209, each a picture of the arcade's pieces (its cells, uploaded into a 216-slot VRAM cache
;   at 30000h, mirrored or flipped as they go in); a piece with MXC06's flash bit every other picture;
; - the HUD (layout A): the arcade's text characters at their places from the logic's values, its colours by K3b's
;   raster palette swaps (the vertical blank and the line interrupts at V9_IL_MID and V9_IL_LOW).
; The datasheet's rules (docs/V9990_PLAN.md's ledger, K0): register runs whole with interrupts off, the full VRAM
; address at each change, R#14 before each palette run, palette writes only where no pixel shows those entries.
; The picture is prepared in RAM and the VRAM's cells and HUD blocks written while the display runs (only slots no
; table shown or being built uses); the scroll, the sprite table and the columns go in at the next vertical blank
; (v9_irq), so the screen never shows half a picture.

        include "main_labels.inc"
        include "v9k.inc"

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
V9_STEND:  equ 3C6Ah            ; (F16) word: st_load's end (msx/v9k/v9boot.asm VS_STEND: CELLBUF's, free at a set-up)
cblob:     equ 3CA0h            ; (K3p) 4: the cell blobs' first banks (VARS9+34's 3 before: K3o's cells passed 1,536)
car_on:    equ 3CA4h            ; (K3p) 1: the shown picture's window shows the police car (its band's colours)
car_nx:    equ 3CA5h            ; (K3p) the same, the picture being built
car_ph:    equ 3CA6h            ; (K3p) 1: this frame's car band still to begin (the line interrupt at V9_CAR_IL)
car_lnx:   equ 3CA7h            ; (K3p) word: the light's names for the picture being built (a row of car_lt)
lmp_t0:    equ 3CA9h            ; (K3u) the picture's tick before the traffic light's lamp spawns (its trigger)
        if CMDB+21 > cblob
        error "msx/v9k/v9r.asm: cblob overlaps CMDB"
        endif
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
HSAT:      equ 2F80h            ; (K3e) 4 x 2 x V9_NBLK: the HUD's part of the table (after KEYMAP)
HLINE:     equ 3F00h            ; (K3e) 212: the HUD's line counts
        if (KEYMAP+V9_NKEY+4 > HSAT) | (HSAT+8*V9_NBLK > SLOTKEY)
        error "msx/v9k/v9r.asm: HSAT overlaps KEYMAP or SLOTKEY"
        endif
HUDP:      equ 38C0h            ; a HUD block's phase (its two pairs of slots alternate: the shown pair is never written)

HEAD:      equ V9H_BANK
                                ; V9_TESTID (msx/equ.inc, K3r): the test ROM's number shown in the HUD (0: none)
        if XS_BB+(XS_N1-XS_NA)*SL_LEN > V9R_AT
        error "msx/v9k/v9r.asm: map 1's second run of crowd slots (msx/ram.inc XS_BB, K3r) meets the renderer's code"
        endif
ED_X:      equ tc_slot          ; ED-209's object (msx/ed209.asm EDO): x, y, body frame, facing, gun frame
ED_Y:      equ tc_slot+2
ED_F:      equ tc_slot+4
ED_FACE:   equ tc_slot+5
ED_GF:     equ tc_slot+13
ED_SM:     equ tc_slot+46       ; (K3f) its smoke's frame 1-4 (+$43; 0 none: msx/ed209.asm ex_sm)
VBM_ON:     equ ERAM_END+2       ; (K3f) the crates' explosion (msx/boom.asm, ED-209's bytes before it comes): 2 shown
VBM_X:      equ ERAM_END+3       ; word: its box's map x
VBM_YB:     equ ERAM_END+5       ; its box's page line
VBM_F:      equ ERAM_END+7       ; its picture 1-6

        org 0100h
        jp v9_init              ; 0100h
        jp v9_pic               ; 0103h
        jp v9_irq               ; 0106h
        jp v9_round             ; 0109h
        jp v9_stop              ; 010Ch

; --- the chip's access, K0's rules
wadr:                           ; the VRAM write address A:DE (A = bits 18-16), the run whole (interrupts off)
        push af
        di
        xor a
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        pop af
        out (V9_REG),a
        ei
        ret
wadr_x:                         ; (K3d) the same, the run whole whatever the interrupts' state, which it keeps (cols_write:
        push af                 ; the set-up's, interrupts off, and the blank's, on: a nested HI's swap selects R#10 and
        ld a,i                  ; R#14, which would split a run begun here)
        jp po,wx_off
        di
        pop af
        call wadr_i
        ei
        ret
wx_off: pop af
wadr_i:                         ; the same, interrupts left as they are (the interrupt routine's, the set-up's)
        push af
        xor a
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        pop af
        out (V9_REG),a
        ret

; --- set-up
v9_init:                        ; power-on (interrupts off): P1, the palettes, map 1's patterns, the display off
        xor a                   ; (K4c) cell_send uploads the sprites' cells (no remap)
        ld (rmph),a
        call hy_zero            ; (K4d) the crowds' counts from power-on
        ld a,2
        out (V9_SYS),a
        xor a
        out (V9_SYS),a
        out (06Fh),a            ; (RH2, F3) P#F 0: a Video9000-type board (the V9990 with a superimposer) shows the
                                ; V9990 alone (its reset value 10h shows the V99x8's); a GFX9000-type board ignores it
        ld hl,NSWAP             ; the nibble swap table
        xor a
vin1:   ld c,a
        rrca
        rrca
        rrca
        rrca
        ld (hl),a
        inc l
        ld a,c
        inc a
        jr nz,vin1
        call v9_stop
        ld hl,rg_p1
        ld a,6
        out (V9_SEL),a
        ld bc,23*256+V9_REG
        otir
        ld a,(sh_8)
        ld (cur8),a
        ld a,HEAD
        call map8
        ld a,14
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld hl,08000h+V9_PAL
        ld bc,192*256+V9_PALP
        otir
        ld hl,08000h+V9_SW_BLANK        ; the swaps' runs into RAM (the interrupt maps no bank)
        ld de,SWRAM
        ld bc,V9_GLYPH-V9_SW_BLANK
        ldir
        ld a,V9C1_BANK
        ld (cblob),a
        if V9_NCBLOB > 1
        ld a,V9C2_BANK
        ld (cblob+1),a
        endif
        if V9_NCBLOB > 2
        ld a,V9C3_BANK
        ld (cblob+2),a
        endif
        if V9_NCBLOB > 3
        ld a,V9C4_BANK          ; (K3p) the fourth blob (cells 1,536 on: K3o's flash put the car's cells there, unmapped)
        ld (cblob+3),a
        endif
        if V9_NCBLOB > 4
        error "msx/v9k/v9r.asm: more than 4 cell blobs"
        endif
        ld a,V9P_BANK+V9_FA_B   ; layer A's patterns at 00000h, B's at 40000h
        ld bc,V9_FA_N
        ld e,0
        call blob_up
        ld a,V9P_BANK+V9_BA_B
        ld bc,V9_BA_N
        ld e,4
        call blob_up
        call sat_hide
        ld hl,lmmm_t            ; (K3f) LMMM's constant registers, then the store
        ld de,CMDB
        ld bc,21
        ldir
        call st_load
        ld a,(cur8)
        jp map8

blob_up:                        ; A = the first bank, BC = the bytes, E = A18-16 (DE 0): whole banks at 8000h
        push bc
        push af
        ld a,e
        ld de,0
        call wadr_i
        pop af
        pop bc
bu1:    push af
        push bc
        call map8
        pop bc
        ld hl,08000h
        ld a,b
        cp 020h
        jr c,bu_last
        sub 020h
        ld b,a
        push bc
        ld e,32
bu2:    ld bc,V9_VRAM
        otir
        dec e
        jr nz,bu2
        pop bc
        pop af
        inc a
        ld d,a
        ld a,b
        or c
        ret z
        ld a,d
        jr bu1
bu_last:
        ld e,b
        ld a,c
        or a
        jr z,bu4
        ld b,c
        ld c,V9_VRAM
        otir
bu4:    ld a,e
        or a
        jr z,bu6
bu5:    ld bc,V9_VRAM
        otir
        dec e
        jr nz,bu5
bu6:    pop af
        ret

sat_hide:                       ; every sprite hidden (D, below the display)
        ld hl,SATBUF
        ld b,125
sh1:    ld (hl),0E0h
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),010h
        inc hl
        djnz sh1
        xor a                   ; (K3i) every entry hidden: none to hide at the next table
        ld (sat_top),a
        ld a,3
        ld de,0FE00h
        call wadr_i
        ld hl,SATBUF
        ld bc,250*256+V9_VRAM   ; 2 x 250
        otir
        ld b,250
        otir
        ret

v9_stop:                        ; (restart, interrupts off) the V9990's interrupts off, no picture waiting
        ld a,9
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        xor a
        ld (v9_ready),a
        ret

v9_round:                       ; (isr_install, interrupts off) the round's first picture: the cache empty, the
        xor a                   ; (K3k) no punch's spark at a round's start (player_vars zeroes $FFB26D; and the
        ld (pk_f),a             ; power-on RAM)
        ld (pk_vis),a
        ld hl,KEYMAP            ; rings filled at the camera, the display and the interrupts on
        ld de,KEYMAP+1
        ld bc,V9_NKEY+4
        ld (hl),0
        ldir
        ld hl,SLOTKEY
        ld de,SLOTKEY+1
        ld bc,512-1
        ld (hl),0FFh
        ldir
        ld hl,SLOTPIC
        ld de,SLOTPIC+1
        ld bc,255
        ld (hl),0FEh
        ldir
        ld hl,RING_F
        ld de,RING_F+1
        ld bc,127
        ld (hl),0FFh
        ldir
        ld hl,HUDL
        ld de,HUDL+1
        ld bc,4*V9_NBLK-1
        ld (hl),0FFh
        ldir
        xor a                   ; (K3e) the HUD's table part built again
        ld (hud_ok),a
        ld (hurt9),a            ; (T14) no hit flash in the round's first picture (hurt9 held the power-on RAM's byte)
        ld hl,HUDP
        ld de,HUDP+1
        ld bc,V9_NBLK
        ld (hl),0
        ldir
        ld hl,VARS9
        ld de,VARS9+1
        ld bc,12
        ld (hl),0
        ldir
        xor a
        ld (hand),a
        ld (v9_ticks),a
        ld (v9_ticks+1),a
        ld a,(sh_8)
        ld (cur8),a
        call cam_regs
        call obj_car            ; (K3p) the police car's band from the round's first frame (the street shown)
        ld a,(car_nx)
        ld (car_on),a
        call ovf_round          ; (K4c) the scene's colours, no object in layer A
        ld a,1                  ; (K3i) cols_queue runs whatever the camera
        ld (cq_more),a
        ld a,16                 ; every window column of both layers now (5 a pass)
vr1:    push af
        call cols_queue
        call cols_write
        pop af
        dec a
        jr nz,vr1
        call sat_hide
        ld hl,nxreg
        call scroll_w
        ld a,(cur8)
        call map8
        ld a,8                  ; (K3p) the display off until the round's first picture: the arcade shows black before
        out (V9_SEL),a          ; it (MAME on the port's keys: ticks 0-1 black, the street from tick 2), where the
        ld a,002h               ; V9990 showed the bare street for about 2.3 s (T13); the backdrop black meanwhile
        out (V9_REG),a          ; (R#15: bank 1's entry 1, black in every band; bank 0's entry 0 is a grey)
        ld a,15
        out (V9_SEL),a
        ld a,17
        out (V9_REG),a
        ld a,V9_IL_MID
        call set_il
        ld a,12
        out (V9_SEL),a
        xor a
        out (V9_REG),a          ; R#12 IX 0
        ld a,7
        out (V9_INT),a
        ld a,9
        out (V9_SEL),a
        ld a,3
        out (V9_REG),a          ; R#9: IEV and IEH
        ret

rg_p1:  db 05h,0,02h,0,0,0,0,1,0,0,0, V9_SCROLL_Y&255,V9_SCROLL_Y/256,0,0, V9_SCROLL_Y&255,V9_SCROLL_Y/256,0,0, 0Ch,0,0,0
                                ; R#6-R#28: P1 (512 wide, 4 bits), the display off, sprites on, 512 KiB, the
                                ; interrupts off, R#13 layer A bank 1 and B bank 0, the scrolls, R#25 the window 30000h

; --- the camera: the scroll registers and the columns
cam_regs:                       ; nxreg from cam_x: front x = cam_x + 256, back = 256 + cam_x / 4 (9 bits each)
        ld hl,(cam_x)
        ld de,256
        add hl,de
        ld (camxw),hl
        ld a,l
        and 7
        ld (nxreg),a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
        and 03Fh
        ld (nxreg+1),a
        ld hl,(cam_x)
        srl h
        rr l
        srl h
        rr l
        ld de,256
        add hl,de
        ld (tmpw),hl            ; the back's world x
        ld a,l
        and 7
        ld (nxreg+2),a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
        and 03Fh
        ld (nxreg+3),a
        ld hl,(cam_y)
        ld de,36
        add hl,de
        ld (camyw),hl
        ret

cols_queue:                     ; (K3i) only when a layer's column changed or columns are still owed (5 queued last time):
        ld hl,(camxw)           ; with the camera's columns still, the rings hold every window column (K3h's cols_queue,
        ld a,l                  ; 1.2 ms a picture, found none to queue on most pictures)
        and 0F8h
        ld l,a
        ld de,(tmpw)
        ld a,e
        and 0F8h
        ld e,a
        ld a,(cq_more)
        or a
        jr nz,cqm1
        ld bc,(cq_lf)
        sbc hl,bc
        add hl,bc
        jr nz,cqm1
        ex de,hl
        ld bc,(cq_lb)
        or a
        sbc hl,bc
        add hl,bc
        ex de,hl
        jr nz,cqm1
        xor a
        ld (COLQ),a
        ret
cqm1:   ld (cq_lf),hl
        ld (cq_lb),de
        call cq_all
        ld a,(COLQ)
        cp 5
        ccf
        sbc a,a
        ld (cq_more),a
        ret
cq_all:                         ; the window's columns not in the rings into COLQ (at most 5 a picture)
        xor a
        ld (COLQ),a
        ld (cqf),a
        ld hl,(camxw)           ; layer A: world columns x/8 - 1 to x/8 + 34
        ld ix,RING_F
        ld bc,V9_FC_C0*256+V9_FC_N
        ld d,36
        ld a,V9P_BANK+V9_FC_B
        call cq_layer
        ld a,080h
        ld (cqf),a
        ld d,36                 ; (F16) while the police car is shown (car_nx: the last picture's), layer B's view is layer
        ld a,(car_nx)           ; A's x + V9_CAR_K8 columns (obj_car), past the back's own: its columns queued too (T16's
        or a                    ; v9check, whole columns of layer B wrong at the first walk; hidden by layer A there)
        jr z,cqa1
        ld a,(nxreg+1)
        ld hl,nxreg+3
        sub (hl)
        add a,V9_CAR_K8
        and 03Fh
        cp 32
        jr nc,cqa1
        add a,d
        ld d,a
cqa1:   ld hl,(tmpw)
        ld ix,RING_B
        ld bc,V9_BC_C0*256+V9_BC_N
        ld a,V9P_BANK+V9_BC_B
cq_layer:                       ; HL = the layer's world x, IX = its ring, B = its first column, C = its columns,
        ld (recb),a             ; A = its first bank, D the columns walked from x/8 - 1 (F16; 36 the window's)
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        dec l
        ld h,d
cq1:    ld a,l
        sub b
        jr c,cq_next
        cp c
        jr nc,cq_next
        ld (cqd),a
        ld a,l
        ld (cqw),a
        push hl
        push bc
        and 03Fh
        ld e,a
        ld d,0
        push ix
        pop hl
        add hl,de
        ld a,(cqw)
        cp (hl)
        jr z,cq_have
        ld a,(COLQ)
        cp 5
        jr nc,cq_have
        ld a,(cqw)
        ld (hl),a               ; (the ring holds it from the blank that writes it)
        ld a,(COLQ)             ; the entry: 1 + 2 x NROWS bytes
        ld b,a
        inc a
        ld (COLQ),a
        ld hl,COLQ+1
        ld de,1+2*V9_NROWS
        inc b
        dec b
        jr z,cq4
cq3:    add hl,de
        djnz cq3
cq4:    ld a,(cqw)
        and 03Fh
        ld b,a
        ld a,(cqf)
        or b
        ld (hl),a
        inc hl
        push hl
        ld a,(cqf)              ; the data: the stream's column (B's after A's: V9_BC_I0), bank recb + it / COLS_PB,
        or a                    ; at (it mod COLS_PB) x 2 x NROWS
        ld a,(cqd)
        ld b,0
        jr z,cq5
        add a,V9_BC_I0          ; (K3d) past 255 (layer B's columns from its 64th: V9_BC_I0 192), one bank on: K3c's
        jr nc,cq5               ; 8-bit index wrapped to the stream's first columns (v9check: layer B's tiles wrong from
        add a,256-V9_COLS_PB    ; world column 96, back x 768)
        inc b
cq5:    cp V9_COLS_PB
        jr c,cq6
        sub V9_COLS_PB
        inc b
        jr cq5
cq6:    ld l,a
        push bc
        ld de,2*V9_NROWS
        call mul16
        pop bc
        ld de,08000h
        add hl,de
        ld a,(recb)
        add a,b
        call map8
        pop de
        ld bc,2*V9_NROWS
        ldir
cq_have:
        pop bc
        pop hl
cq_next:
        inc l
        dec h
        jp nz,cq1
        ret

mul16:                          ; HL = L x DE (L < 256)
        ld a,l
        ld hl,0
        ld b,8
ml1:    add hl,hl
        rla
        jr nc,ml2
        add hl,de
ml2:    djnz ml1
        ret

cols_write:                     ; COLQ's columns into the name tables (the blank's, or the set-up's)
        ld hl,COLQ
        ld a,(hl)
        or a
        ret z
        ld b,a
        inc hl
cw1:    push bc
        ld a,(hl)
        inc hl
        ld c,a
        and 03Fh
        add a,a
        ld e,a
        ld d,V9_NT_A/256
        bit 7,c
        jr z,cw2
        ld d,V9_NT_B/256
cw2:    ld b,V9_NROWS
cw3:    ld a,7
        call wadr_x
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        ld a,e
        add a,128
        ld e,a
        jr nc,cw4
        inc d
cw4:    djnz cw3
        pop bc
        djnz cw1
        xor a
        ld (COLQ),a
        ret

scroll_w:                       ; HL = R#19, R#20, R#23, R#24 (the runs whole)
        ld a,19
        out (V9_SEL),a
        ld a,(hl)
        out (V9_REG),a
        inc hl
        ld a,(hl)
        out (V9_REG),a
        inc hl
        ld a,23
        out (V9_SEL),a
        ld a,(hl)
        out (V9_REG),a
        inc hl
        ld a,(hl)
        out (V9_REG),a
        ret

set_il:                         ; R#10 = A, R#11 = 0: the line interrupt's line
        push af
        ld a,10
        out (V9_SEL),a
        pop af
        out (V9_REG),a
        xor a
        out (V9_REG),a
        ret

swap:                           ; HL = runs: their count, then each R#14 (the first entry x 4), 3n, the bytes
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret z
sw1:    push bc
        ld a,14
        out (V9_SEL),a
        ld a,(hl)
        inc hl
        out (V9_REG),a
        ld b,(hl)
        inc hl
        ld c,V9_PALP
        otir
        pop bc
        djnz sw1
        ret

; --- the interrupt (from the stub: AF, BC, DE, HL saved, page 0 on this RAM, interrupts off)
v9_irq:
        in a,(V9_INT)
        ld b,a
        bit 1,b
        jr z,vq_v
        ld a,2                  ; HI: the line interrupt, acknowledged first
        out (V9_INT),a
        ld a,(hud_st)
        inc a
        ld (hud_st),a
        dec a
        jr nz,vq_h2
        ld a,(car_on)           ; (K3p) the police car's band: its colours from line V9_CAR_IL to the bottom band's swap
        ld (car_ph),a
        or a
        ld a,V9_IL_LOW          ; (line V9_IL_MID) the layers' colours back after the top band
        jr z,vq_m1
        ld a,V9_CAR_IL
vq_m1:  call set_il
        ld hl,SWRAM+V9_SW_MID-V9_SW_BLANK
        call swap
        jr vq_v
vq_h2:  dec a
        jr nz,vq_v
        ld a,(car_ph)
        or a
        jr z,vq_h3
        xor a                   ; (K3p, line V9_CAR_IL) the car's colours into layer A's free entries; the bottom band next
        ld (car_ph),a
        inc a
        ld (hud_st),a
        ld a,V9_IL_LOW
        call set_il
        ld hl,SWRAM+V9_SW_CAR-V9_SW_BLANK       ; (K3t) layer A's two entries, then bank 0's 15 (tools/v9k/v9car.py)
        call swap
        jr vq_v
vq_h3:  ld hl,SWRAM+V9_SW_LOW-V9_SW_BLANK      ; (line V9_IL_LOW) the bottom band's colours
        call swap
vq_v:   bit 0,b
        ret z
        ld a,1                  ; VI: the vertical blank
        out (V9_INT),a
        xor a
        ld (hud_st),a
        ld a,V9_IL_MID
        call set_il
        ld a,(v9_ready)         ; (K4c) a new scene's colours with its first picture, before the runs write them
        or a
        jr z,vq_s
        ld a,(scn_pend)
        or a
        call nz,scn_apply
vq_s:   ld hl,SWRAM             ; the top band's colours (the bottom band's put back)
        call swap
        ld hl,(v9_frames)
        inc hl
        ld (v9_frames),hl
        ld hl,V9_VBL            ; (K3e) the game's pace: msx/frame.asm wait_tick
        inc (hl)
        ld a,(v9_ready)
        or a
        ret z
        ld a,1                  ; (RH2, F2) the blank's work running: a V9958 VBL meanwhile leaves the music to its end
        ld (V9_BUSY),a          ; (msx/isr.asm iv_clock)
        ei                      ; the picture: the scroll, the sprite table, the columns (the game's interrupts
        di                      ; may come in meanwhile; a nested HI's swap selects other registers, so each register
        ld hl,nxreg             ; run is made with them off: K3d)
        call scroll_w
        ld a,(V9_HOLD)          ; (K10a) the round's opening (msx/v9k/v9boot.asm v9b_open): the display kept off
        or a
        jr nz,vq_nd
        ld a,8                  ; (K3p) the display on from the round's first picture (R#8 and R#15 each picture)
        out (V9_SEL),a
        ld a,082h
        out (V9_REG),a
        ld a,15
        out (V9_SEL),a
        xor a
        out (V9_REG),a
vq_nd:
        ld a,3
        ld de,0FE00h
        call wadr_i
        ei
        ld hl,SATBUF            ; (K3i) the entries in use or just left only (sat_n x 4 bytes; those past them stay hidden):
        ld a,(sat_n)            ; K3h sent all 500 bytes every picture
        ld c,V9_VRAM
        cp 64
        jr c,vqt1
        ld b,0                  ; (64 entries: 256 bytes)
        otir
        sub 64
vqt1:   add a,a
        add a,a
        jr z,vqt2
        ld b,a
        otir
vqt2:   call cols_write
        call car_vbl            ; (K3p) the police car's band and light as this picture's
        call ovr_write          ; (K4c) the name table's entries of the objects in layer A
        di
        ld hl,V9_BUSY           ; (RH2, F2) the music a V9958 VBL left meanwhile (bit 7), now (msx/isr.asm snd_isr: the
        ld a,(hl)               ; interrupts on inside, off again at its end)
        ld (hl),0
        rla
        call c,snd_isr
        xor a
        ld (v9_ready),a
        ld hl,(v9_shown)
        inc hl
        ld (v9_shown),hl
        ret

; --- the picture
v9_pic:
        ld hl,0                 ; the last picture shown first (a capped wait: never more than a few frames)
        ld (v9_wait),hl
vp0:    ld a,(v9_ready)
        or a
        jr z,vp1
        ld hl,(v9_wait)
        inc hl
        ld (v9_wait),hl
        ld a,h
        cp 0F0h
        jr c,vp0
        ret                     ; (the V9990 gone silent: no picture)
vp1:    push ix
        push iy
        ld a,(sh_8)
        ld (cur8),a
        call cam_regs
        call scn_check          ; (K4c) the camera's scene
        call cols_queue
        xor a
        ld (nsat),a
        call hud_build          ; (K3i: LINECNT is cleared in hud_sprites' build only; its copy covers lines 0-211)
        call hud_sprites
        xor a                   ; (K4c) the objects' marks (msx/v9k/v9ovf.asm): their classes
        ld (nobj),a
        ld (ocls),a
        call obj_shots
        call obj_spark          ; (K3k)
        call obj_robo
        call obj_bullets
        ld a,1
        call ov_cls
        call obj_slots
        xor a
        call ov_cls
        call obj_boom
        ld a,2
        call ov_cls
        call obj_crates
        call obj_lmp            ; (K3t) map 1's traffic light's lamp, then (K3k) the police car, a prop as the crates
        xor a
        call ov_cls
        call obj_ed
        call ovf_run            ; (K4c) the lines over 16: objects into layer A, or left out
        call sat_close
        call ce_wait            ; (K3f) the last cell copied
        ld hl,(v9_npic)
        inc hl
        ld (v9_npic),hl
        ld hl,(v9_ticks)
        inc hl
        ld (v9_ticks),hl
        ld a,1
        ld (v9_ready),a
        pop iy
        pop ix
        ld a,(cur8)
        jp map8

sat_close:                      ; the last table's entries past this one hidden (K3i: those past both are hidden already, and
        ld a,(nsat)             ; the blank uploads the longer of the two: sat_n); the lines' counts over 16 summed
        ld c,a
        ld a,(sat_top)
        cp c
        jr nc,scz1
        ld a,c
scz1:   ld (sat_n),a
        ld b,a
        ld a,c
        ld (sat_top),a
        ld a,b
        sub c
        jr z,sc2
        ld b,a
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
sc1:    ld (hl),0E0h
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),010h
        inc hl
        djnz sc1
sc2:    ld hl,LINECNT
        ld b,212
        ld de,(v9_ovf)
sc3:    ld a,(hl)
        sub 17
        jr c,sc4
        inc a
        add a,e
        ld e,a
        jr nc,sc5
        inc d
sc5:    ld a,(hl)
        ld c,a
        ld a,(v9_ovmax)
        cp c
        jr nc,sc4
        ld a,c
        ld (v9_ovmax),a
sc4:    inc hl
        djnz sc3
        ld (v9_ovf),de
        ret

; put_s: A = slot, ax16/ay16 + (C = ox, B = oy) the place, D = the bank (0-3). Off the screen: nothing. CY: placed
put_s:  push af
        ld a,c
        ld l,a
        rla
        sbc a,a
        ld h,a                  ; HL = ox
        ld a,d
        ld (pbank),a
        ld de,(ax16)
        add hl,de
        push hl                 ; x
        ld a,b
        ld l,a
        rla
        sbc a,a
        ld h,a
        ld de,(ay16)
        add hl,de               ; y
        ex de,hl
        pop bc                  ; BC = x, DE = y
        ld hl,15                ; x in -15..255, y in -15..211
        add hl,bc
        ld a,h
        or a
        jr z,ps_x
        dec a
        jr nz,ps_off
        ld a,l
        cp 15
        jr nc,ps_off
ps_x:   ld hl,15
        add hl,de
        ld a,h
        or a
        jr nz,ps_off
        ld a,l
        cp 212+15
        jr nc,ps_off
        ld a,(nsat)
        cp 125
        jr nc,ps_off
        pop af
        push bc
        push de
        call put_raw
        pop de
        pop bc
        scf
        ret
ps_off: pop af
        or a
        ret

put_raw:                        ; A = slot, BC = x, DE = y (in range), (blk_k) = the bank
        push af
        ld a,(nsat)
        ld l,a
        inc a
        ld (nsat),a
        ld h,0
        add hl,hl
        add hl,hl
        push de
        ld de,SATBUF
        add hl,de
        pop de
        ld a,e
        dec a
        ld (hl),a               ; byte 0: y - 1
        inc hl
        pop af
        ld (hl),a               ; byte 1: the slot
        inc hl
        ld (hl),c               ; byte 2: x's low 8 bits
        inc hl
        ld a,(pbank)
        rrca
        rrca
        and 0C0h
        ld c,a
        ld a,b
        and 3
        or c
        ld (hl),a               ; byte 3: the bank (bits 7-6), x's bits 9-8
        ld a,e                  ; the lines' counts (y from -15)
        bit 7,d
        jr z,pr1
        add a,16
        ld b,a                  ; the lines from 0
        xor a
        jr pr2
pr1:    cp 212-15               ; (K3e) wholly above line 212 (y 0-196): the 16 lines without a bound test
        jr nc,pr1b
        ld hl,LINECNT
        ld l,a
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        ret
pr1b:   ld b,16
pr2:    ld hl,LINECNT
        ld l,a
pr3:    ld a,l
        cp 212
        ret nc
        inc (hl)
        inc l
        djnz pr3
        ret

; --- the cache: A:HL... key = cell id x 4 + flips; returns A = the slot (CY: none free)
slot_of:                        ; DE = the piece's word (K3f: its key, the store index 0-0FFFh; bit 12 bank 3, 13 the flash)
        ld a,d
        and 0Fh
        ld h,a
        ld l,e                  ; HL = the key
        ld (tmpw),hl
        push de
        ld de,KEYMAP
        add hl,de
        pop de
        ld a,(hl)
        or a
        jr z,so_new
        dec a
        push af
        ld l,a
        ld h,SLOTPIC/256
        ld a,(v9_npic)
        ld (hl),a
        pop af
        or a
        ret
so_new: push hl                 ; the clock hand: a slot no table shown or being built uses (SLOTPIC not this
        ld a,(v9_npic)          ; picture nor the last)
        ld c,a
        ld a,(hand)
        ld b,V9_HUD_SLOT0
so1:    inc a
        cp V9_HUD_SLOT0
        jr c,so2
        xor a
so2:    ld l,a
        ld h,SLOTPIC/256
        ld e,a
        ld a,(hl)
        cp c
        jr z,so3
        inc a
        cp c
        jr z,so3
        jr so_got
so3:    ld a,e
        djnz so1
        pop hl
        ld hl,(v9_miss)
        inc hl
        ld (v9_miss),hl
        scf
        ret
so_got: ld a,e
        ld (hand),a
        ld (hl),c               ; SLOTPIC = this picture
        ld l,a                  ; the old key out
        add a,a
        ld l,a
        ld a,e
        ld h,SLOTKEY/256
        rlca
        and 1
        add a,h
        ld h,a                  ; HL = SLOTKEY + 2 x slot
        push hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,h
        cp 0FFh
        jr z,so4
        ld bc,KEYMAP
        add hl,bc
        ld (hl),0
so4:    pop hl
        ld bc,(tmpw)
        ld (hl),c
        inc hl
        ld (hl),b
        pop hl                  ; the key's KEYMAP byte
        ld a,e
        inc a
        ld (hl),a
        ld a,e
        push af
        call cell_up            ; (tmpw) = the key
        pop af
        or a
        ret

cell_up:                        ; (K3f) A = the slot, (tmpw) = the key: the cell copied from the store into the slot by the
        ld c,a                  ; command engine (LMMM, CE 0 first; R#52 last); only while v9_ready is 0. A key past the
        ld hl,(tmpw)            ; store (V9_NSTORE on): the CPU's upload, as K3e's
        ld de,V9_NSTORE
        or a
        sbc hl,de
        jr nc,cu_cpu
        ld a,c
        and 0Fh
        add a,a
        add a,a
        add a,a
        add a,a
        ld (CMDB+4),a           ; DX = (slot mod 16) x 16
        ld a,c
        and 0F0h
        ld l,a
        ld h,0
        ld de,1536
        add hl,de
        ld (CMDB+6),hl          ; DY = 1536 + (slot / 16) x 16 (30000h)
        ld hl,(tmpw)
        ld a,l
        and 0Fh
        add a,a
        add a,a
        add a,a
        add a,a
        ld (CMDB),a             ; SX = (key mod 16) x 16
        call st_line
        ld (CMDB+2),hl          ; SY = the key's store line
        call ce_wait
        ld hl,CMDB
        ld a,i                  ; the run whole (the interrupts' state kept)
        push af
        di
        ld a,32
        out (V9_SEL),a
        ld bc,21*256+V9_REG
        otir
        pop af
        ret po
        ei
        ret
cu_cpu: ld a,c                  ; the slot's place: 30000h + (slot mod 16) x 8 + (slot / 16) x 2048
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld e,a
        ld a,c
        and 0F0h
        rrca
        ld d,a
        ld a,3
        ld (dsth),a
        push de
        ld hl,(tmpw)
        call st_key             ; (tmpw) = the cell id x 4 + flips
        pop de
        jp cell_send
st_key:                         ; HL = a key: (tmpw) = its cell id x 4 + flips (STKEY, from the head's bank V9_STK_B)
        add hl,hl
        ld a,h
        rlca
        rlca
        rlca
        and 7
        add a,HEAD+V9_STK_B
        call map8
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (tmpw),de
        ret
ce_wait:                        ; (K3f) the command engine idle (CE, P#5 bit 0), a capped wait
        ld bc,0
cew1:   in a,(V9_STAT)
        rrca
        ret nc
        dec bc
        ld a,b
        or c
        jr nz,cew1
        ret
st_line:                        ; (K3f) HL = a key: HL = its store line (rows of 16 from V9_ST_Y1, then from 1792)
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
        cp V9_ST_R1
        jr c,stl1
        sub V9_ST_R1
        ld l,a
        ld de,1792
        jr stl2
stl1:   ld de,V9_ST_Y1
stl2:   ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ret
st_load:                        ; (K3f, power-on) every key's cell from its blob into its store place, flipped as it goes
        ld hl,0
stld1:  push hl
        call st_key
        pop hl
        push hl
        ld a,l
        and 0Fh
        add a,a
        add a,a
        add a,a
        push af                 ; its x in bytes
        call st_line
        xor a                   ; the address = line x 128: A18-16 = line / 512
        srl h
        rr l
        rra
        ld d,l
        ld e,a
        ld a,h
        ld (dsth),a
        pop af
        or e
        ld e,a
        call cell_send
        pop hl
        inc hl
        ld a,(V9_STEND)         ; (F16) the keys to load, set by msx/v9k/v9boot.asm: V9_NSTORE at a restart, after the
        cp l                    ; story only those under the front's pages (its B1 pages: layer A's lines 0-511)
        jr nz,stld1
        ld a,(V9_STEND+1)
        cp h
        jr nz,stld1
        ret

cell_send:                      ; (tmpw) = cell id x 4 + flips, (dsth):DE = the place's first line: the cell from its blob,
        push de                 ; flipped as it goes (K3e's upload; the interrupts' state kept)
        ld hl,(tmpw)
        ld a,l
        and 3
        ld (flipk),a            ; flips
        srl h
        rr l
        srl h
        rr l                    ; HL = the id
        ld a,h                  ; blob = id / 512, bank = (id / 64) mod 8, offset (id mod 64) x 128
        rrca
        and 7
        ld e,a
        ld d,0
        push hl
        ld hl,cblob
        add hl,de
        ld b,(hl)
        pop hl
        ld a,l
        rlca
        rlca
        and 3
        ld c,a
        ld a,h
        and 1
        add a,a
        add a,a
        or c
        add a,b
        call map8
        ld a,l
        and 03Fh
        ld h,0
        ld l,a
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; x 128
        ld de,08000h
        add hl,de
        pop de                  ; DE = its first line
        ld a,(flipk)
        rrca
        jr nc,cu_y0
        ld a,d                  ; flip Y: from its last line (+15 x 128) up
        add a,7
        ld d,a
        ld a,e
        add a,80h
        ld e,a
        jr nc,cu_y0
        inc d
cu_y0:  ld b,16
cu_ln:  push bc
        ld a,(dsth)             ; the line's VRAM address, the run whole
        call wadr_x
        ld a,(rmph)             ; (K4c) a cell for layer A: its colours remapped
        or a
        jr nz,cu_rm
        ld a,(flipk)
        bit 1,a
        jr nz,cu_fx
        ld bc,8*256+V9_VRAM
        otir
        jr cu_nx
cu_fx:  push de                 ; flip X: the line's bytes from its last, their nibbles swapped
        ld de,7
        add hl,de
        ld d,NSWAP/256
        ld b,8
cu_fx1: ld e,(hl)
        ld a,(de)
        out (V9_VRAM),a
        dec hl
        djnz cu_fx1
        ld de,9
        add hl,de
        pop de
        jr cu_nx
cu_rm:  push de                 ; (K4c) through the remap table (rmph), then the nibbles swapped under flip X
        ld a,(flipk)
        bit 1,a
        jr nz,cu_rx
        ld a,(rmph)
        ld d,a
        ld b,8
cu_r1:  ld e,(hl)
        ld a,(de)
        out (V9_VRAM),a
        inc hl
        djnz cu_r1
        pop de
        jr cu_nx
cu_rx:  ld de,7
        add hl,de
        ld b,8
cu_r2:  ld a,(rmph)
        ld d,a
        ld e,(hl)
        ld a,(de)
        ld e,a
        ld d,NSWAP/256
        ld a,(de)
        out (V9_VRAM),a
        dec hl
        djnz cu_r2
        ld de,9
        add hl,de
        pop de
cu_nx:  ld a,(flipk)            ; the next line: +128, or -128 under flip Y
        rrca
        ld a,e
        jr c,cu_up
        add a,128
        ld e,a
        jr nc,cu_n2
        inc d
        jr cu_n2
cu_up:  sub 128
        ld e,a
        jr nc,cu_n2
        dec d
cu_n2:  pop bc
        djnz cu_ln
        ret

lmmm_t: equ v9lmmm             ; (K3f) LMMM's constant registers; (F16) in the fixed code (msx/game.asm), this code's room

cell_vram:
        ld e,a
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld d,a
        ld e,c
        ld hl,CELLBUF
        ld b,16
cv1:    push bc
        ld a,3
        call wadr
        ld bc,8*256+V9_VRAM
        otir
        ld a,e
        add a,128
        ld e,a
        jr nc,cv2
        inc d
cv2:    pop bc
        djnz cv1
        ret

; --- a picture record: HL = its number; its pieces placed from ax16, ay16
pic_rec:
        ld a,h
        cp 0FFh
        ret z
        call om_mark            ; (K4c) an object
        ld e,l                  ; the index: 3 bytes a record, from the head's bank V9_INDEX_B
        ld d,h
        add hl,hl
        add hl,de               ; 3n
        ld a,h
        rlca
        rlca
        rlca
        and 7
        add a,HEAD+V9_INDEX_B
        call map8
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        add a,HEAD
        ld (recb),a
        ex de,hl                ; HL = the record (at 8000h in bank recb)
        call map8
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret z
pr_1:   push bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)               ; ox
        inc hl
        ld b,(hl)               ; oy
        inc hl
        push hl
        bit 5,d                 ; MXC06's flash: every other picture
        jr z,pr_2
        ld a,(v9_npic)
        rrca
        jr nc,pr_n
pr_2:   push bc
        push de
        ld a,(nsat)             ; (the table full: no more)
        cp 125
        jr nc,pr_full
        call slot_of
        jr c,pr_full
        pop de
        pop bc
        push af
        ld a,d
        rlca
        rlca
        rlca
        rlca
        and 1
        add a,2                 ; bank 2, or 3 with bit 12
        ld d,a
        pop af
        call put_s
        ld a,(sh_8)             ; (the cache's upload mapped another bank: the record's again, only then: K3h)
        ld hl,recb
        cp (hl)
        ld a,(hl)
        call nz,map8
        jr pr_n
pr_full:
        pop de
        pop bc
pr_n:   pop hl
        pop bc
        djnz pr_1
        ret

; --- the objects
anchor:                         ; HL = world x, DE = world y: ax16 = x - (cam_x + 256), ay16 = y - (cam_y + 36)
        push de
        ld de,(camxw)
        or a
        sbc hl,de
        ld (ax16),hl
        pop hl
        ld de,(camyw)
        or a
        sbc hl,de
        ld (ay16),hl
        ret

obj_robo:                       ; RoboCop: a whole body, or legs and torso (and the flash): player_put_frame
        ld hl,(rx)
        ld de,(ry)
        call anchor
        ld a,HEAD
        call map8
        ld a,(r_left)
        and 1
        ld c,a
        ld a,(r_body)
        cp 0FFh
        jr z,orb_pose
        sub 01Eh
        ret c
        cp 02Ah
        ret nc
        add a,a
        add a,c
        ld l,a
        ld h,0
        push hl
        call orb_hurt           ; (K3o) his hit's flash: the green bodies (ENTAB's V9_BODYG on)
        pop hl
        ld de,V9_BODYG
        jr nz,orb_g
        add hl,hl
        ld de,08000h+V9_BODY
        jr orb_go
orb_pose:
        ld a,(r_torso)
        ld hl,torsos
        ld b,9
        ld e,0
orb1:   cp (hl)
        jr z,orb2
        inc hl
        inc e
        djnz orb1
        ret
orb2:   ld a,(r_legs)
        sub 0Ah
        ret c
        cp 0Bh
        ret nc
        ld l,a                  ; ((legs x 9 + slot) x 2 + flash) x 2 + left
        add a,a
        add a,a
        add a,a
        add a,l
        add a,e
        ld l,a
        ld h,0
        add hl,hl
        ld a,(r_flh)
        and 1
        or l
        ld l,a
        add hl,hl
        ld a,l
        or c
        ld l,a
        push hl
        call orb_hurt           ; (K3o) his hit's flash: the green compositions (ENTAB's V9_ROBOG on)
        pop hl
        ld de,V9_ROBOG
        jr nz,orb_g
        add hl,hl
        ld de,08000h+V9_ROBO
orb_go: add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp pic_rec
torsos: db 048h,000h,001h,002h,003h,004h,015h,016h,017h
orb_g:  add hl,de
        jp ent_rec
orb_hurt:                       ; (K3o) NZ while his hit's flash shows: player_put_frame draws him in palette 15 (greens)
        ld a,(r_hurt)           ; while $FFB25C (8 at player_loss, less 1 a tick): MAME on the port's keys shows it in the
        ld hl,hurt9             ; 8 pictures after the loss's (313-320 for 312): r_hurt as the last picture had it
        ld c,(hl)               ; (HL, C spent; the caller's index kept on the stack)
        ld (hl),a
        ld a,c
        or a
        ret

obj_slots:                      ; the enemies: the street's two slots, the field's five, the hostage
        ld ix,sl_blk
        ld b,2
        call os_run
        ld ix,fo_blk
        ld b,5
        call os_run
        ld a,(st_map)           ; (K3d) the crowd slots (docs/V9990_CROWDS.md): map 1's XS_N1 blocks at XS_B1, map 2's
        ld ix,XS_B1             ; XS_N2 at XS_B2 (en_on's layout)
        ld b,XS_NA
        dec a
        call z,os_run
        if XS_NA < XS_N1        ; (K3r) map 1's second run, page 0's RAM (msx/ram.inc XS_BB)
        ld a,(st_map)
        ld ix,XS_BB
        ld b,XS_N1-XS_NA
        dec a
        call z,os_run
        endif
        ld a,(st_map)
        ld ix,XS_B2
        ld b,XS_N2
        cp 2
        call z,os_run
        ld a,(h_on)             ; (K3d) the hostage's block only while she runs: elsewhere H_BLK's bytes are the map's
        or a                    ; (map 1: MAPRAM's cells; test 1's v9_miss, one a picture, was this block)
        ret z
        ld ix,H_BLK
        ld b,1
os_run: push bc
        call os_one
        ld de,SL_LEN
        add ix,de
        pop bc
        djnz os_run
        ret
os_one: ld a,(ix+0)
        or a
        ret z
        ld a,(ix+en_hid-en_on)
        or a
        jr z,os_vis
        ld a,(ix+en_type-en_on) ; (K3m) hidden: the motorcycle ($05) hides itself from the V9958's sprites (msx/bike.asm:
        cp 005h                 ; msx/bikevdp.asm draws it into the play field), as does the explosion its slot becomes on
        jr z,os_vis             ; its death's tick ($0E, its first picture): both drawn here as the arcade's (draw_05
        cp 00Eh                 ; $8B54, draw_0e $54BA); any other hidden object is left out
        ret nz
os_vis: ld a,(ix+en_type-en_on)
        cp 040h
        ret nc
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,08000h+V9_ETYPE
        add hl,de
        ld a,HEAD
        call map8
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its base
        inc hl
        ld c,(hl)               ; C = its frames
        inc hl
        ld a,(hl)
        bit 7,a
        jr z,os_miss
        ld b,0                  ; B = 1: +$13 12's pictures (K3f: 2nf, a hit's flash, +$2B: palette 15's)
        rrca
        jr nc,os1
        ld a,(ix+en_flash-en_on)
        or a
        jr z,os0
        ld a,c
        add a,a
        ld b,a
        jr os1
os0:    ld a,(ix+en_pal-en_on)
        cp 12
        jr nz,os1
        ld b,c
os1:    ld a,(ix+en_frame-en_on)
        dec a
        cp c
        jr nc,os_miss
        add a,b                 ; ((pv x nf + frame - 1) x 3 + kind) x 2 + face
        ld l,a
        ld h,0
        ld c,l
        ld b,h
        add hl,hl
        add hl,bc
        ld a,(ix+en_f1e-en_on)
        cp 3
        jr c,os2
        xor a
os2:    ld c,a
        ld b,0
        add hl,bc
        add hl,hl
        ld a,(ix+en_face-en_on)
        and 1
        ld c,a
        add hl,bc
        add hl,de
        push hl
        ld l,(ix+en_x-en_on)
        ld h,(ix+en_x-en_on+1)
        ld e,(ix+en_y-en_on)
        ld d,(ix+en_y-en_on+1)
        ld a,(ix+en_type-en_on) ; (K3m) an explosion ($0E): the logic's place is the arcade's less 8 (msx/bike.asm ex_at,
        cp 00Eh                 ; msx/weapons.asm x_ex_spawn: the MSX2's 2/3 picture has its middle 16 above it, the
        jr nz,os3               ; arcade's 24); drawn here at 1:1 (draw_0e $54BA's records), so 8 lower: the arcade's
        ld a,e
        add a,8
        ld e,a
        jr nc,os3
        inc d
os3:    call anchor
        pop hl
ent_rec:                        ; HL = an ENTAB number: its record
        add hl,hl
        ld a,h
        rrca
        rrca
        rrca
        rrca
        rrca
        and 7
        add a,HEAD+V9_ENTAB_B
        call map8
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp pic_rec
os_miss:
        ld hl,(v9_miss)
        inc hl
        ld (v9_miss),hl
        ret

obj_boom:                       ; (K3f) the crates' explosion before ED-209 comes (msx/boom.asm: bm_on 2, bm_f 1-6): the
        ld a,(ED_PH)            ; arcade's $0E at its place (x, y + 24) = the box's less BM_DX, BM_DY
        or a
        ret nz
        ld a,(VBM_ON)
        cp 2
        ret nz
        ld a,(VBM_F)
        dec a
        cp 6
        ret nc
        push af
        ld a,(VBM_YB)           ; (K3s) its page line + 256: the world's y that anchor takes (it was drawn 256 lines
        ld l,a                  ; up, off the window: no explosion showed, the crates' nor the grenade's)
        ld h,1
        ld de,-V9_BM_DY
        add hl,de
        ex de,hl
        ld hl,(VBM_X)
        ld bc,WORLD_X0-V9_BM_DX
        add hl,bc
        call anchor
        pop af                  ; its record: V9_EXPL_BASE + (f - 1) x 6 (kind 0, facing 0)
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        ld de,V9_EXPL_BASE
        add hl,de
        jp ent_rec

obj_crates:                     ; (K3f) map 1's crates and pickups (msx/crates.asm cr_st, the pickup's blink as its cts1)
        ld a,(st_map)
        dec a
        ret nz
        ld c,0                  ; C = the stack
ocr1:   ld a,c
        cp V9_NCR
        ret nc
        push bc
        ld hl,cr_st
        ld b,0
        add hl,bc
        ld a,(hl)
        ld (blk_k),a            ; its state: bit 0 the top crate, 1 the lower, 2 the pickup
        ld hl,cr_ptm+1
        add hl,bc
        add hl,bc
        bit 7,(hl)
        jr z,ocr2
        ld a,(cr_tk)
        and 4
        jr z,ocr2
        ld hl,blk_k
        res 2,(hl)
ocr2:   ld a,c                  ; its entries at V9_CRT + 18 x the stack: record, x, y
        add a,a
        add a,a
        add a,a
        add a,a
        add a,c
        add a,c
        ld e,a
        ld d,0
        ld b,3
        ld a,1
ocr3:   push bc
        push af
        push de
        ld hl,blk_k
        and (hl)
        jr z,ocr4
        ld a,HEAD
        call map8
        ld hl,08000h+V9_CRT
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push bc
        push de
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop hl
        call anchor
        pop hl
        call pic_rec
ocr4:   pop de
        ld hl,6
        add hl,de
        ex de,hl
        pop af
        add a,a
        pop bc
        djnz ocr3
        pop bc
        inc c
        jr ocr1

obj_ed: ld a,(ED_PH)            ; ED-209 (draw_2c): its smoke over its gun over its body
        or a
        ret z
        ld hl,(ED_X)
        ld a,h
        or l
        ret z
        ld a,(ED_F)
        dec a
        cp 8
        ret nc
        ld (blk_k),a
        ld de,(ED_Y)
        call anchor
        ld a,(ED_SM)            ; (K3f) its smoke (+$43 1-4) at y + SMDY by its body frame, x its anchor's
        dec a
        cp 4
        jr nc,oe_ns
        add a,a
        ld c,a
        ld a,(ED_FACE)
        and 1
        add a,c
        ld c,a
        ld a,HEAD
        call map8
        ld a,(blk_k)
        ld e,a
        ld d,0
        ld hl,08000h+V9_SMDY
        add hl,de
        ld a,(hl)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(ay16)
        push hl
        add hl,de
        ld (ay16),hl
        ld l,c
        ld h,0
        ld de,V9_SM_BASE
        add hl,de
        call ent_rec
        pop hl
        ld (ay16),hl
oe_ns:  ld a,(ED_GF)
        dec a
        cp 3
        jr nc,oe_body
        push af
        ld a,HEAD
        call map8
        ld a,(blk_k)
        add a,a
        ld l,a
        ld h,0
        ld de,08000h+V9_EDGUN
        add hl,de
        ld c,(hl)               ; gx (facing right), gy
        inc hl
        ld b,(hl)
        ld a,(ED_FACE)
        and 1
        jr z,oe1
        ld a,c
        neg
        ld c,a
oe1:    ld hl,(ax16)            ; the gun's anchor
        push hl
        ld a,c
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        ld (ax16),hl
        ld hl,(ay16)
        push hl
        ld a,b
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        ld (ay16),hl
        pop de
        pop bc
        pop af
        push bc
        push de
        add a,a
        ld l,a
        ld a,(ED_FACE)
        and 1
        add a,l
        ld l,a
        ld h,0
        ld de,V9_EDG_BASE
        add hl,de
        call ent_rec
        pop hl
        ld (ay16),hl
        pop hl
        ld (ax16),hl
oe_body:
        ld a,(blk_k)
        add a,a
        ld l,a
        ld a,(ED_FACE)
        and 1
        add a,l
        ld l,a
        ld h,0
        ld de,V9_ED_BASE
        add hl,de
        jp ent_rec

obj_bullets:                    ; the enemies' bullets (eb_tab: type, direction, x, y; task_14 $73A2): one cell each,
        ld ix,eb_tab            ; centred. (K3k) The picture by the direction +1 (0-15: proj_dirs' picture and flips,
        ld b,EB_N               ; mkv9game's V9_EBD_BASE: types 0-2, then type 5, ED-209's shells), the spark $167
obu1:   push bc                 ; while +12 counts (task_14's +$1F, not for type 6), the grenade's frames by +1 16-19
        ld a,(ix+0)
        or a
        jr z,obu2
        ld c,a
        ld hl,V9_EB_BASE+8      ; the spark
        ld a,(ix+12)
        or a
        jr z,obu4
        ld a,c
        cp 6
        jr nz,obu3
obu4:   ld a,(ix+1)
        cp 16
        jr c,obu5
        sub 16                  ; the grenade's frames 1-4 (msx/thrower.asm grt_frame)
        cp 4
        jr nc,obu2
        ld l,a
        ld h,0
        ld de,V9_GR_BASE
        add hl,de
        jr obu3
obu5:   ld l,a
        ld h,0
        ld de,V9_EBD_BASE
        add hl,de
        ld a,c
        cp 5
        jr nz,obu3
        ld de,16
        add hl,de
obu3:   push hl
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+6)
        ld d,(ix+7)
        call anchor
        pop hl
        call ent_rec
        call obu_flash          ; (K3n)
obu2:   ld de,EB_LEN
        add ix,de
        pop bc
        djnz obu1
        ret

obu_flash:                      ; (K3n) a bullet's muzzle flash (task_14's second FUN_74BA while +$1E: $389CE by type and
        ld a,(ix+0)             ; picture, palette 4, centred on the first place +$18/+$1A, flipped in X as the bullet):
        dec a                   ; types 1-2 here (the gunmen's; not ED-209's shells, type 5, nor 6), on its first two
        cp 2                    ; ticks (+13: the ticks it has moved, msx/bullets.asm), not as a spark (+12). The first
        ret nc                  ; place: its place less a step for each move and the one of its first tick (eb_step).
        ld a,(ix+12)            ; MAME: types 1-2's flash two ticks at the muzzle (K3n, map 1's 9,000 ticks)
        or a
        ret nz
        ld a,(ix+1)
        cp 16
        ret nc
        ld a,(ix+13)
        cp 2
        ret nc
        inc a
        ld b,a                  ; the steps back
        push bc
        ld a,(ix+9)
        rla
        sbc a,a
        ld c,a                  ; vx's sign
        ld d,(ix+2)
        ld l,(ix+3)
        ld h,(ix+4)
obf1:   ld a,d
        sub (ix+8)
        ld d,a
        ld a,l
        sbc a,(ix+9)
        ld l,a
        ld a,h
        sbc a,c
        ld h,a
        djnz obf1
        pop bc
        push hl                 ; the first place's x
        ld a,(ix+11)
        rla
        sbc a,a
        ld c,a
        ld d,(ix+5)
        ld l,(ix+6)
        ld h,(ix+7)
obf2:   ld a,d
        sub (ix+10)
        ld d,a
        ld a,l
        sbc a,(ix+11)
        ld l,a
        ld a,h
        sbc a,c
        ld h,a
        djnz obf2
        ex de,hl
        pop hl
        call anchor
        ld l,(ix+1)
        ld h,0
        ld de,V9_EBF_BASE
        add hl,de
        jp ent_rec

obj_spark:                      ; (K3k) his punch's spark (player_spark $19260: one cell $167, palette 4, centred on
        ld a,(pk_vis)           ; punch_spark_at's place, in his list after his frame: in front of him; 4 ticks,
        or a                    ; msx/props.asm pk_tick)
        ret z
        ld hl,(pk_x)
        ld de,(pk_y)
        bit 3,a                 ; (K3n) his shot spent by a hit (sk_put's CBh): one step on, where the arcade drew it
        jr z,osk1               ; last (shot_vel3's whole parts by its code: within a pixel)
        push de
        push hl
        ld a,(sk_c)
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,shot_vel3+1
        add hl,de
        ld a,(hl)
        inc hl
        inc hl
        ld c,(hl)
        pop hl
        call add_signed
        ex (sp),hl
        ld a,c
        call add_signed
        ex de,hl
        pop hl
osk1:   call anchor
        ld hl,V9_EB_BASE+8
        jp ent_rec

obj_lmp:                        ; (K3t) map 1's traffic light (the user's item 14): the arcade's lamp ($07, obj_07 $8C0A,
        ld a,(st_map)           ; spawn record $DC48, trigger (815, 304)) toggles every 16 ticks from its spawn, lit on
        dec a                   ; the second 16 (cell $8B). Here layer A's entry 7 in the top band (the blank's lamp run:
        jr nz,obj_car           ; tools/v9k/mkv9game.py), black or red from the camera's trigger on: (K3u) the phase by
        ld hl,(camxw)           ; round's tick, as MAME's on its walk (spawn at tick 253: lit 269-284, 301-316, ...)
        ld de,815-256
        or a
        sbc hl,de
        ld a,(v9_ticks)
        jr nc,olm2
        ld (lmp_t0),a           ; (K3u) before the trigger: the tick kept (the arcade spawns the lamp at the trigger's tick)
        jr obj_car
olm2:   ld hl,lmp_t0            ; (K3u) the ticks since its spawn: the arcade's +$1B from $10 turns its frame every 16
        sub (hl)                ; (K3t's rule, (t + 3) & 16, was MAME's walk's: the spawn at tick 253 only)
        dec a
        and 16
        jr z,olm1
        ld a,V9_LMP_RED
olm1:   ld (SWRAM+V9_SW_LMPR-V9_SW_BLANK),a
obj_car:                        ; (K3p) map 1's police car ($19, obj_19 $9004, at (295, 479), facing right) is layer A's own
        xor a                   ; patterns (tools/v9k/v9car.py: no sprite, so the crowds' rule never leaves it out). While
        ld (car_nx),a           ; the window shows it (the arcade frees it once it is behind the camera): its band's colours
        ld a,(st_map)           ; (car_on, the line interrupt at V9_CAR_IL) and its roof light's phase (an_update's, 4 ticks
        dec a                   ; each), whose names the blank writes
        ret nz
        ld hl,(camxw)
        ld de,295+V9_CAR_X1
        or a
        sbc hl,de
        ret nc
        ld hl,(nxreg)           ; (K3t) layer B's x scroll: layer A's + V9_CAR_K8 columns for the whole picture (layer A is
        ld a,h                  ; opaque over the window at these cameras), the car's body in the back's columns there
        add a,V9_CAR_K8         ; (tools/v9k/v9car.py)
        and 03Fh
        ld h,a
        ld (nxreg+2),hl
        ld a,(an_phase)
        and 3
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld de,V9_CAR_P0         ; (K3t) the light's first pattern this phase (layer A's; layer B's + V9_CAR_PBL - V9_CAR_P0)
        add hl,de
        ld (car_lnx),hl
        ld a,1
        ld (car_nx),a
        ret

car_vbl:                        ; (K3p) a new picture's blank: the car's band as the picture's, its light's names (2 rows of 2)
        ld a,(car_nx)
        ld (car_on),a
        or a
        ret z
        ld hl,(car_lnx)
        ld de,V9_CAR_NA0
        call cv_q
        ld bc,V9_CAR_PBL-V9_CAR_P0-4    ; (K3t) the light in layer B too
        add hl,bc
        ld de,V9_CAR_NBL0
cv_q:   ld bc,2*256+2
cv_blk:                         ; (K3t) HL = the first pattern, DE = the top row's name address: B rows of C names, the
        push bc                 ; patterns consecutive (HL past them on return)
        push de
        ld a,7
        call wadr_x
        pop de
        pop bc
        push bc
        ld b,c
cvk1:   ld a,l
        out (V9_VRAM),a
        ld a,h
        out (V9_VRAM),a
        inc hl
        djnz cvk1
        ld a,e
        add a,128
        ld e,a
        jr nc,cvk2
        inc d
cvk2:   pop bc
        djnz cv_blk
        ret


obj_shots:                      ; RoboCop's shots, from the logic's table (shots: code, x, y). (K3s) Not sh_tab: its rows
        ld ix,shots             ; are the V9958's sprite plane's, built by rs_shots in robo_sprites, which this edition's
        ld b,NSHOTS             ; picture (msx/frame.asm) never runs: they stayed 0, three shots at the window's corner
osh1:   push bc
        ld a,(ix+0)
        cp 0FFh                 ; (free)
        jr z,osh2
        ld l,(ix+2)             ; its place (x, y: the world's, as the bullets'), its picture centred on it; off the
        ld h,(ix+3)             ; window by more than a cell: none (the arcade keeps a shot to camera + 304)
        ld e,(ix+5)
        ld d,(ix+6)
        call anchor
        ld de,16
        add hl,de
        ld a,h
        or a
        jr nz,osh2
        ld hl,(ax16)
        add hl,de
        ld a,h
        or a
        jr z,osh4
        dec a
        jr nz,osh2
        ld a,l
        cp 32
        jr nc,osh2
osh4:   ld a,(ix+0)             ; its picture by the code (shot_kind3, as rs_shots' kind)
        and 31
        ld e,a
        ld d,0
        ld hl,shot_kind3
        add hl,de
        ld a,(hl)
        cp 5
        jr nc,osh2
        ld l,a
        ld h,0
        ld de,V9_SH_BASE
        add hl,de
        ld a,(ix+0)             ; (K3k) weapon 1's shots (codes 16-31: 16 + direction) in their own pictures
        sub 16                  ; ($150-$154, shot_frames $1583E[1])
        cp 16
        jr nc,osh3
        ld l,a
        ld h,0
        ld de,V9_W1_BASE
        add hl,de
osh3:   call ent_rec
osh2:   ld de,SHOT_LEN
        add ix,de
        pop bc
        djnz osh1
        ret

; --- the HUD (layout A): the text rows from the logic's values, the changed blocks into their slots
hud_build:
        ld hl,hsig_t            ; (K3i) the HUD's inputs (all that hud_build reads): as at the last build, with its table part
        ld de,HSIG              ; kept (hud_ok), nothing to build (hud_same: hud_sprites copies that part, as when no block
        ld b,HSIG_N             ; changed: K3h built the rows and compared every block's glyphs every picture)
        ld c,0
hsg1:   push bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(bc)
        ex de,hl
        cp (hl)
        ld (hl),a
        inc hl
        ex de,hl
        pop bc
        jr z,hsg2
        ld c,1
hsg2:   djnz hsg1
        ld a,(hud_ok)
        or a
        jr z,hsg3
        ld a,c
        or a
        jr nz,hsg3
        inc a
        ld (hud_same),a
        ret
hsg3:   xor a
        ld (hud_same),a
        ld hl,HUDG
        ld de,HUDG+1
        ld bc,6*32-1
        ld (hl),0
        ldir
        ld a,GL_TOP_0081        ; row 2: HI
        ld (HUDG+12),a
        if V9_TESTID            ; (K3d) a test ROM's number over 1UP (row 2, columns 1-2: the first block's blank half)
        ld a,GL_TOP_0030+V9_TESTID/10
        ld (HUDG+1),a
        ld a,GL_TOP_0030+V9_TESTID-V9_TESTID/10*10
        ld (HUDG+2),a
        endif
        ld a,GL_TOP_0082        ; row 3: 1UP
        ld (HUDG+32+1),a
        ld a,GL_TOP_0080
        ld (HUDG+32+2),a
        ld hl,score             ; the score: its digits from the first not zero (two at least), the last at column 10
        ld de,HUDG+32+3
        call digits8
        ld a,(score)            ; HI: 50000, or the score past it
        or a
        jr nz,hb_hs
        ld a,(score+1)
        cp 5
        jr nc,hb_hs
        ld hl,hi_def
        jr hb_hi
hb_hs:  ld hl,score
hb_hi:  ld de,HUDG+13
        call digits8
        ld hl,HUDG+64+15        ; row 4: TIME, the weapon's group
        ld (hl),GL_TOP_6100
        inc hl
        ld (hl),GL_TOP_6101
        inc hl
        ld (hl),GL_TOP_6102
        ld a,(wp_cur)           ; (K3h) the weapon's group from the logic, as the arcade's hud_weapon ($1A398): its icon
        ld hl,wpi0              ; ($1B2A6's lists: columns 26-27 of rows 4-5), ':' (column 28), then its rounds' two BCD
        or a                    ; digits ($1B30E: 20AC + 2 x the digit, its lower half + 1) or "Full" ($FFB248 bit 7)
        jr z,hb_wi
        ld hl,wpi1
        dec a
        jr z,hb_wi
        ld hl,wpi_n             ; (weapons 2 and 3, $306C-$306F and $2074-$207B: their glyphs come with the maps that give
hb_wi:  ld de,HUDG+64+26        ; them; blank meanwhile)
        ldi
        ldi
        ld de,HUDG+96+26
        ldi
        ldi
        ld a,GL_TOP_20AA
        ld (HUDG+64+28),a
        ld a,GL_TOP_20AB
        ld (HUDG+96+28),a
        ld a,(wp_ammo)
        ld hl,wpi_f             ; ("Full": 20C2/20C3, 20C0/20C1)
        bit 7,a
        jr nz,hb_wf
        ld c,a
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,a
        add a,GL_TOP_20AC
        ld (HUDG+64+29),a
        inc a
        ld (HUDG+96+29),a
        ld a,c
        and 0Fh
        add a,a
        add a,GL_TOP_20AC
        ld (HUDG+64+30),a
        inc a
        ld (HUDG+96+30),a
        jr hb_wd
hb_wf:  ld de,HUDG+64+29
        ldi
        ldi
        ld de,HUDG+96+29
        ldi
        ldi
hb_wd:
        ld a,(t_min)
        and 0Fh
        add a,GL_TOP_6030
        ld (HUDG+96+14),a
        ld a,GL_TOP_603A
        ld (HUDG+96+15),a
        ld a,(t_sec)
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,GL_TOP_6030
        ld (HUDG+96+16),a
        ld a,(t_sec)
        and 0Fh
        add a,GL_TOP_6030
        ld (HUDG+96+17),a
        ld hl,HUDG+128+9        ; row 29: POWER and its bar (r_emax / 8 cells, 8 a cell)
        ld (hl),GL_BOT_5084
        inc hl
        ld (hl),GL_BOT_5085
        inc hl
        ld (hl),GL_BOT_5086
        inc hl
        ld (hl),GL_BOT_5087
        ld a,(r_emax)
        rrca
        rrca
        rrca
        and 01Fh
        jr nz,hb1
        inc a
hb1:    cp 11
        jr c,hb2
        ld a,10
hb2:    ld b,a
        ld a,(r_energy)         ; (K3f) the arcade's codes: $64 full (red under 8 points, palette 2: I)
        ld c,GL_BOT_4064
        cp 8
        jr nc,hb3
        ld c,GL_BOT_2064
hb3:
        ld hl,HUDG+128+13
        call bar
        ld a,(b_on)             ; row 30: ENEMY and its bar in a boss fight
        or a
        ret z
        ld hl,enemy_t
        ld de,HUDG+160+8
        ld bc,5
        ldir
        ld a,(b_step)           ; (K3m) hud_enemy $343A: 8 cells of $2064, the first while the boss has energy, each next
        ld e,a                  ; one while what is left is a cell's worth (b_step: $FFB578, its energy at the start / 8,
        ld a,(b_hp)             ; 1 at least); the others blank (K3f drew 5 cells of 8 points each, as POWER's)
        or a
        ret z
        ld hl,HUDG+160+13
        ld (hl),GL_BOT_2064
        sub e
        jr nc,hbe1
        xor a
hbe1:   ld d,a
        ld b,7
hbe2:   inc hl
        ld a,d
        cp e
        ret c
        sub e
        ld d,a
        ld (hl),GL_BOT_2064
        djnz hbe2
        ret
bar:                            ; A = the value, B = the cells, C = the full cell's glyph, HL = the row (K3f: the arcade's
        ld e,a                  ; hud_power $1FF2: a point a pixel, the full cells, a partial one C + 8 - the points,
bar1:   ld a,e                  ; the empty ones C + 8: the glyph of $8F, K3m)
        sub 8
        jr c,bar2
        ld e,a
        ld a,c
        ld (hl),a
        jr bar3
bar2:   ld a,c
        add a,8
        sub e
        ld (hl),a
        ld e,0
bar3:   inc hl
        djnz bar1
        ret

digits8:                        ; HL = 4 BCD bytes (the highest first), DE = the row's place of the first digit:
        ld b,8                  ; the digits from the first not zero, the last two always (glyphs GL_TOP_0030 + d)
        ld c,0                  ; (C: a digit shown)
dg1:    ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        call dg_one
        ld a,(hl)
        call dg_one
        inc hl
        ld a,b
        or a
        jr nz,dg1
        ret
dg_one: and 0Fh
        jr nz,dg2
        bit 0,c
        jr nz,dg2
        ld a,b
        cp 3
        jr nc,dg3
        xor a
dg2:    ld c,1
        add a,GL_TOP_0030
        ld (de),a
dg3:    inc de
        dec b
        ret

hi_def: db 0,5,0,0
hsig_t: equ v9hsig             ; (K3u) the HUD's inputs: in the fixed code (msx/game.asm), this code's room
HSIG_N: equ V9HSIG_N
        if (GL_BOT_408F-GL_BOT_4064-8) | (GL_BOT_208F-GL_BOT_2064-8) | (GL_BOT_406B-GL_BOT_4064-7) | (GL_BOT_206B-GL_BOT_2064-7)
        error "msx/v9k/v9r.asm: the bars' glyphs are not $64-$6B then $8F in order (bar: C + 8 - the points)"
        endif
        if HSIG+HSIG_N > VARS9+256
        error "msx/v9k/v9r.asm: HSIG passes VARS9"
        endif
wpi0:   db GL_TOP_10C6,GL_TOP_10C4,GL_TOP_10C7,GL_TOP_10C5 ; (K3h) the icons: rows 4 then 5 ($1B2A6's lists)
wpi1:   db GL_TOP_7072,GL_TOP_7070,GL_TOP_7073,GL_TOP_7071
wpi_n:  db 0,0,0,0
wpi_f:  db GL_TOP_20C2,GL_TOP_20C0,GL_TOP_20C3,GL_TOP_20C1
        if GL_TOP_20BF-GL_TOP_20AC-19
        error "msx/v9k/v9r.asm: the weapon group's digits (GL_TOP_20AC-20BF) are not in order"
        endif
enemy_t: db GL_BOT_2045,GL_BOT_204E,GL_BOT_2045,GL_BOT_204D,GL_BOT_2059

hud_sprites:                    ; (K3e) two passes. Each block's 4 glyphs: changed, its cells (one a bank) written into
        ld a,(hud_same)         ; (K3i) the inputs unchanged: the last build's part
        or a
        jr nz,hs_same
        xor a                   ; its other pair of slots (hud_cells) and hud_chg set. Then the sprites: while no block
        ld (hud_chg),a          ; changed, the last build's table part and line counts copied (HSAT, HLINE: the HUD's
hs1:    ld (blk_k),a            ; sprites are the table's first); else built again and kept
        cp V9_NBLK
        jr nc,hs_two
        call hs_blk
        ld a,(hl)               ; the text row (0-5), the column, x, y
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a
        inc hl
        add a,(hl)
        ld e,a
        ld d,0
        ld hl,HUDG
        add hl,de
        ld a,(hl)
        ld (GLY4),a
        inc hl
        ld a,(hl)
        ld (GLY4+1),a
        ld de,31
        add hl,de
        ld a,(hl)
        ld (GLY4+2),a
        inc hl
        ld a,(hl)
        ld (GLY4+3),a
        ld a,(blk_k)            ; the same as its cells hold: no upload
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,HUDL
        add hl,de
        ld de,GLY4
        ld b,4
        ld c,0
hs4:    ld a,(de)
        cp (hl)
        jr z,hs5
        ld c,1
        ld (hl),a
hs5:    inc hl
        inc de
        djnz hs4
        ld a,c
        or a
        jr z,hs6
        ld (hud_chg),a
        call hud_cells
hs6:    ld a,(blk_k)
        inc a
        jr hs1
hs_two: ld a,(hud_chg)
        or a
        jr nz,hs_build
        ld a,(hud_ok)
        or a
        jr z,hs_build
hs_same:
        ld a,(hud_n)            ; the last build's part of the table
        ld (nsat),a
        ld hl,HSAT
        ld de,SATBUF
        call hs_copy
        ld hl,HLINE
        ld de,LINECNT
        ld bc,212
        ldir
        ret
hs_build:
        ld hl,LINECNT           ; (K3i) the lines' counts from 0 (moved here from v9_pic: the other path's copy of HLINE
        ld de,LINECNT+1         ; covers lines 0-211, and nothing writes lines 212-255)
        ld bc,255
        ld (hl),0
        ldir
        xor a
hs2:    ld (blk_k),a
        cp V9_NBLK
        jr nc,hs_keep
        call hs_blk
        inc hl
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)               ; (x, y)
        ld a,(blk_k)
        ld e,a
        ld d,0
        ld hl,HUDM
        add hl,de
        ld a,(hl)
        bit 0,a
        push af
        ld a,0
        call nz,hud_put
        pop af
        bit 1,a
        ld a,1
        call nz,hud_put
        ld a,(blk_k)
        inc a
        jr hs2
hs_keep:
        ld a,(nsat)
        ld (hud_n),a
        ld hl,SATBUF
        ld de,HSAT
        call hs_copy
        ld hl,LINECNT
        ld de,HLINE
        ld bc,212
        ldir
        ld a,1
        ld (hud_ok),a
        ret
hs_copy:                        ; A entries (4 bytes each) from HL to DE
        or a
        ret z
        add a,a
        add a,a
        ld c,a
        ld b,0
        ldir
        ret
hs_blk: ld a,HEAD               ; HL = block blk_k's entry + 1 (the head's bank mapped)
        call map8
        ld a,(blk_k)
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld de,08000h+V9_BLOCKS+1
        add hl,de
        ret

hud_put:                        ; A = the bank (0, 1): block blk_k's cell of that bank, its shown pair, at C, B
        push bc
        ld (pbank),a
        ld e,a
        ld a,(blk_k)
        ld l,a
        ld h,0
        ld a,(nsat)
        cp 125
        jr nc,hp_x
        push de
        ld de,HUDP
        add hl,de
        pop de
        ld a,(hl)
        add a,a
        add a,e
        ld e,a
        ld a,(blk_k)
        add a,a
        add a,a
        add a,e
        add a,V9_HUD_SLOT0
        ld e,b
        ld d,0
        ld b,0
        call put_raw
hp_x:   pop bc
        ret

hud_cells:                      ; blk_k's glyphs (GLY4): its phase flipped, its two cells (bank 0, bank 1) built and
        ld a,(blk_k)            ; written into the new pair
        ld e,a
        ld d,0
        ld hl,HUDP
        add hl,de
        ld a,(hl)
        xor 1
        ld (hl),a
        ld a,HEAD
        call map8
        xor a
        ld (hmask),a
        ld c,0                  ; C = the bank part
hc0:    ld b,0                  ; B = the place
hc1:    push bc
        ld hl,GLY4
        ld e,b
        ld d,0
        add hl,de
        ld a,(hl)
        ld de,zero32
        or a
        jr z,hc3
        dec a
        ld l,a
        ld h,0
        push bc
        ld de,65
        call mul16
        pop bc
        ld de,08000h+V9_GLYPH
        add hl,de
        ld a,c
        inc a
        and (hl)
        ld de,zero32
        jr z,hc3
        ld a,c
        inc a
        push hl
        ld hl,hmask
        or (hl)
        ld (hl),a
        pop hl
        inc hl
        ld a,c
        or a
        jr z,hc2
        ld de,32
        add hl,de
hc2:    ex de,hl
hc3:    ld hl,CELLBUF
        call hc_place
        pop bc
        inc b
        ld a,b
        cp 4
        jr c,hc1
        push bc
        ld a,(blk_k)
        ld e,a
        ld d,0
        ld hl,HUDP
        add hl,de
        ld a,(hl)
        add a,a
        add a,c
        ld e,a
        ld a,(blk_k)
        add a,a
        add a,a
        add a,e
        add a,V9_HUD_SLOT0
        call cell_vram
        pop bc
        inc c
        ld a,c
        cp 2
        jr c,hc0
        ld a,(blk_k)
        ld e,a
        ld d,0
        ld hl,HUDM
        add hl,de
        ld a,(hmask)
        ld (hl),a
        ret

hc_place:                       ; DE = 32 bytes (8 lines of 4) into CELLBUF at place B (0 TL, 1 TR, 2 BL, 3 BR)
        ld a,b
        and 1
        add a,a
        add a,a
        ld c,a                  ; 4 bytes right for TR, BR
        ld a,b
        and 2
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a                 ; 64 bytes down for BL, BR
        add a,c
        ld c,a
        ld b,0
        add hl,bc
        ld b,8
hp1:    push bc
        ld bc,4
        ex de,hl
        ldir
        ex de,hl
        ld bc,4
        add hl,bc
        pop bc
        djnz hp1
        ret
zero32: equ v9zero             ; (K3u) 32 zero bytes (a blank HUD quarter): in the fixed code (msx/game.asm)

        include "v9ovf.asm"     ; (K4c) the crowds past 16 sprites a line

        if $ > 2000h
        error "msx/v9k/v9r.asm: the code passes 2000h (the renderer's RAM)"
        endif
