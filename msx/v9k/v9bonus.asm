; msx/v9k/v9bonus.asm (included by msx/far9.asm in the V9K build; bn2, 2026-12-18): the shooting bonus round on the
; V9990, in P1 (docs/V9990_BONUS_PLAN.md). msx/far9.asm keeps the round's rules; here are its set-up, its two texts (the
; intro and the rating, msx/rtext.asm's typing), its interrupts and its pictures. The V9958 keeps the boot's message: only
; its interrupts' registers are written (R#0's IE1, R#19, R#15).

V9B_VRAM:  equ 60h
V9B_PAL:   equ 61h
V9B_REG:   equ 63h
V9B_SEL:   equ 64h
V9B_STAT:  equ 65h
V9B_INT:   equ 66h
B9_T0P0:   equ 3CD7h            ; page 0's RAM: msx/v9k/v9bflow.asm FB_T0, the black's start by the system timer
B9_BLK:    equ 10               ; the black frames between map 2's clear text and the round's (MAME: 10492-10501)
B9_FRT:    equ 4266             ; a V9990 frame in the system timer's counts (3.911 us)

; --- the RAM (C000h-CCFFh: no map, no front in this mode; BN, the rules' state, at C400h)
B9R_AT:    equ MAPRAM           ; the routines run from RAM (b9r_rom), then their bytes
B9V:       equ MAPRAM+0380h
b9_t0:     equ B9V              ; word: the black's start
b9_rdy:    equ B9V+2            ; 1: a picture waits for the blank
b9_nv:     equ B9V+3            ; the V9958's frames since the V9990's last VI

b9_go:                          ; (msx/game.asm's restart, the front's mode 3: interrupts off, IM 1, page 0 on the BIOS)
        in a,(0A8h)             ; the black's start (page 0's RAM)
        ld b,a
        or 3
        out (0A8h),a
        ld hl,(B9_T0P0)
        ld a,b
        out (0A8h),a
        ld (b9_t0),hl
        ld a,SND_BANK           ; (the sound's RAM came through the restart, msx/v9k/v9bflow.asm fb_rs: no snd_init)
        call map8
        call pcm_front
        ld a,SPR_BANK
        call map8
        call b9_ion             ; the round's interrupt routine
        call b9_tset            ; the V9990: P1's registers, T black, the texts' pens
        ld a,0FFh               ; (a cheat build's F5: msx/far19.asm's cheat keys want a map)
        ld (st_map),a
        call b9_don
b9_tw:  call rt_vbl             ; the text's first character B9_BLK frames after the black's first: rt_type's first VBL
        in a,(0E6h)             ; is the next
        ld l,a
        in a,(0E7h)
        ld h,a
        ld de,(b9_t0)
        or a
        sbc hl,de
        ld de,B9_FRT*(B9_BLK-1)-B9_FRT/2
        or a
        sbc hl,de
        jr c,b9_tw
        ld hl,RTX_BONUS
        call b9_type
        call bn_init
        jp bn_loop

b9_type:                        ; HL -> RTX_BONUS's word: its text typed on T, then black (the display off)
        push hl
        ld a,(sh_8)
        ld (rt_8000),a
        ld a,RTX_BANK
        call map8
        ld a,2                  ; (as the other rounds' texts: msx/rtext.asm x_rt_stage)
        ld (rt_base),a
        pop hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call rt_type
        call rt_vbl             ; (its last frame shown)
        call b9_doff
        ld a,(rt_8000)
        jp map8
bn_type:   equ b9_type

b9_black:                       ; (bn_over) the range gone: T black for the rating
        call bn_vbl
        call b9_tset
        jp b9_don

b9_tv:                          ; a text's frame (msx/rtext.asm rt_vbl): the next VBL
        ld a,(vbl_count)
        ld b,a
b9tv1:  ld a,(vbl_count)
        cp b
        jr z,b9tv1
        ret

bn_vbl:    equ b9_tv
bn_pic:                         ; (a picture after the steps: to come with bn1's data)
        ret

; --- the V9990's set-up for a text: the display off, P1's registers, T black, its names, the pens
b9_tset:
        call b9_doff
        di
        ld a,6
        out (V9B_SEL),a
        ld hl,b9_regs
        ld bc,23*256+V9B_REG
        otir
        ei
        call b9_ce
        ld hl,b9_tblk           ; T: LMMV pixel 1 on layer A's lines 16-231
        call b9_cmd
        ld hl,64                ; its names: rows 0-26, columns 0-31 (7C000h, 128 bytes a row)
        ld de,0C000h
        ld b,27
b9t1:   push bc
        ld a,7
        di
        call b9_wadr
        ei
        ld b,32
b9t2:   ld a,l
        out (V9B_VRAM),a
        ld a,h
        out (V9B_VRAM),a
        inc hl
        djnz b9t2
        ex de,hl
        ld bc,128
        add hl,bc
        ex de,hl
        pop bc
        djnz b9t1
        di                      ; the pens: entry 0 (the backdrop) and 1 black, 13 red, 14 white
        ld a,14
        out (V9B_SEL),a
        xor a
        out (V9B_REG),a
        ld hl,b9_tpal
        ld bc,48*256+V9B_PAL
        otir
        ei
        jp b9_ce

b9_don: ld a,082h               ; the display on
        jr b9_r8
b9_doff:
        ld a,002h
b9_r8:  ld b,a
        ld a,i
        di
        push af
        ld a,8
        out (V9B_SEL),a
        ld a,b
        out (V9B_REG),a
        pop af
        ret po
        ei
        ret

b9_wadr:                        ; (interrupts off) the VRAM write address A (A18-A16), DE
        push af
        xor a
        out (V9B_SEL),a
        ld a,e
        out (V9B_REG),a
        ld a,d
        out (V9B_REG),a
        pop af
        out (V9B_REG),a
        ret

b9_ce:  ld de,0                 ; no command running (65,536 polls at most)
b9ce1:  in a,(V9B_STAT)
        rrca
        ret nc
        dec de
        ld a,d
        or e
        jr nz,b9ce1
        ret
b9_cmd:                         ; HL -> R#32-R#52 (21 bytes), no command running
        ld a,i
        di
        push af
        ld a,32
        out (V9B_SEL),a
        ld bc,21*256+V9B_REG
        otir
        pop af
        ret po
        ei
        ret
b9_tblk:   dw 0,0, 0,16, 256,216        ; SX, SY, DX, DY, NX, NY
        db 0, 0Ch               ; ARG, LOP (the source)
        dw 0FFFFh, 01111h, 0    ; WM, FC (pixel 1), BC
        db 20h                  ; LMMV
b9_regs:   db 05h, 0, 02h, 1    ; R#6-R#9: P1 (512 wide, 4 bits), NTSC, the display off, the frame's interrupt on
        db 0, 0, 0, 0           ; R#10-R#13: no line, both layers' palettes bank 0
        db 0, 0, 0              ; R#14-R#16: the backdrop entry 0
        db 0, 0, 0, 0, 0, 0, 0, 0       ; R#17-R#24: the scrolls 0
        db 0Ch, 0, 0, 0         ; R#25: the sprites' patterns; R#26-R#28 as msx/v9k/v9rset.asm rg_p1
        if $-b9_regs-23
        error "msx/v9k/v9bonus.asm: b9_regs is not R#6-R#28"
        endif
b9_tpal:   ds 13*3, 0
        db 28,2,7, 28,28,28, 0,0,0      ; the arcade's red and white (msx/v9k/v9text.asm fl_prw)

; --- the interrupts
b9_ion:                         ; IM 2, the routine in RAM (B9R_AT, entered from ISR_RAM), both chips' interrupts on
        di
        ld hl,b9r_rom
        ld de,B9R_AT
        ld bc,B9R_LEN
        ldir
        ld hl,IM2_TAB
        ld de,IM2_TAB+1
        ld bc,256
        ld (hl),IM2_VEC
        ldir
        ld a,0C3h
        ld (ISR_RAM),a
        ld hl,B9R_AT
        ld (ISR_RAM+1),hl
        ld a,IM2_TAB/256
        ld i,a
        im 2
        xor a
        ld (b9_rdy),a
        ld (b9_nv),a
        inc a
        ld (isr_own),a
        ld a,FR_R19S            ; the V9958's: R#19 the effects' last refill (msx/sound.asm pcm_schf), R#0 its own
        out (VDP_CTRL),a        ; with IE1 (TEXT1: the boot's message)
        ld a,080h+19
        out (VDP_CTRL),a
        ld a,(RG0SAV)
        or 010h
        out (VDP_CTRL),a
        ld a,080h+0
        out (VDP_CTRL),a
        ld a,7                  ; the V9990's: its frame
        out (V9B_INT),a
        ld a,9
        out (V9B_SEL),a
        ld a,1
        out (V9B_REG),a
        ei
        ret

; The routines run from RAM at B9R_AT: a label L of them is L+B9D there.
b9r_rom:
B9D:       equ B9R_AT-b9r_rom
b9_isr:                         ; the interrupt routine: the V9990's frame, then the V9958's line (the effects' refill)
        push af                 ; or frame (the effects, the music), as the front's (msx/far15.asm fisr_rom)
        push bc
        push de
        push hl
        push ix                 ; (the refill and the music may leave IX changed; the round's code holds a slot in it)
        in a,(V9B_INT)
        rrca
        jr nc,b9i1
        ld a,1
        out (V9B_INT),a
        call b9_vi+B9D
b9i1:   ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1
        in a,(VDP_CTRL)         ; S#1 (the read acknowledges FH)
        ld c,a
        ld b,S1_GAP
b9i2:   djnz b9i2
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 0
        rrc c
        jr nc,b9i3
        call pcm_fline
        jr b9i9
b9i3:   in a,(VDP_CTRL)         ; S#0: acknowledges VBLANK
        rlca
        jr nc,b9i9
        ld hl,b9_nv             ; (msx/far15.asm FZ1) the V9990's frame not seen for 3 of the V9958's: its work here, so
        inc (hl)                ; that the round goes on should a VI stop coming
        ld a,(hl)
        cp 3
        call nc,b9_vi+B9D
        call pcm_vbl_go
        call snd_isr
b9i9:   pop ix
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti

b9_vi:                          ; (interrupts off) the V9990's frame: its count
        xor a
        ld (b9_nv),a
        ld hl,vbl_count
        inc (hl)
        ret
B9R_LEN:   equ $-b9r_rom
        if B9R_AT+B9R_LEN > B9V
        error "msx/v9k/v9bonus.asm: the RAM routines past B9V"
        endif

b9_box:    ds 60*6, 0           ; (the targets' boxes: to come with bn1's data)
