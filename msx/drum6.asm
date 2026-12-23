; msx/drum6.asm (included by msx/far6.asm after msx/solids.asm, run from FAR6 at A000h): the flying drum's picture,
; and job's box (F5's b4h; msx/drumvdp.asm's header), FAR5's room being short: each tick, from FAR5's df_tick (its
; slots held or freed there) through the fixed code's f6_call (FAR6 mapped, then FAR5 back), its picture loaded when
; it flies off, the job's box (the box wanted, df_want's, none where another VDP object's picture lies) against the
; one drawn, and the job's union. NZ: a job to start.
DF_SW:     equ 112             ; (msx/drumvdp.asm's scratch: the street actor's, BK_SX: 112 x 96)
DF_SH:     equ 96
DFR:       equ PAL_RAM+SDR_DF
DFD:       equ H_BLK+SDO_DF

x_df_tick6:                     ; (msx/drumvdp.asm df_tick through f6_call: maps 2-7, ed_job 0) NZ when a job is
        if J5B | J7B | J8B      ; (nf2) round 5's copy (FAR44, f6_call's on map 3), (om2) round 7's (FAR48), (oc2) round 8's (FAR52): none, the V9958's feed is off there
        xor a                   ; (hw61r: and its own routines, up to df_load, are not in FAR44: 482 bytes)
        ret
        else
        ld ix,DFR               ; to start (its box and union set)
        ld a,(ix+DFL_ON)
        or a
        jr z,dft_off
        ld a,(ix+DFL_PIC)       ; its facing's picture in VRAM? Else loaded now, the VDP idle (a tile's copy may
        cp (ix+DFL_F)           ; be reading those slots), not from the job's end (bk_feed)
        jr z,dft_on
        ld a,(bk_feed)
        or a
        jr nz,dft_z
        call vdp_busy
        rrca
        jr c,dft_z
        call df_load
dft_z:
        xor a
        ret
dft_on:
        ld e,(ix+DFL_OBJ)       ; (its first picture once its cells are cleared: under its box they would
        ld d,0                  ; come back)
        ld hl,H_BLK+SDO_SH
        add hl,de
        ld a,(hl)
        or a
        jr nz,dft_z
        push ix
        pop hl
        ld de,DFL_NX
        add hl,de
        ld de,DFR+DFL_JX
        ld bc,5
        ldir
        ld a,(ix+DFL_F)
        ld (ix+DFL_JF),a
        ld a,(ix+DFL_JW)
        or a
        call nz,df_obst
        jr dft_cmp
dft_off:                        ; not flying: its picture off, then its slots free
        ld (ix+DFL_JW),0
        ld hl,(DFD)
        ld a,h
        and l
        inc a
        jr nz,dft_cmp
        jr dft_z
dft_cmp:                        ; the job's box against the one drawn: a job when they differ
        ld hl,(DFD)
        ld a,h
        and l
        inc a
        jr nz,dfc1
        ld a,(ix+DFL_JW)        ; (none drawn: a job when one is wanted)
        or a
        ret z
        jr df_job
dfc1:
        ld a,(ix+DFL_JW)
        or a
        jr z,df_job             ; (drawn, none wanted: its end)
        ld e,(ix+DFL_JX)
        ld d,(ix+DFL_JX+1)
        or a
        sbc hl,de
        jr nz,df_job
        ld a,(DFD+2)
        cp (ix+DFL_JY)
        jr nz,df_job
        ld a,(DFD+3)
        cp (ix+DFL_JW)
        jr nz,df_job
        ld a,(ix+DFL_JF)
        rrca
        or (ix+DFL_JS)
        ld hl,DFD+4
        cp (hl)
        ret z
df_job:
        call df_union           ; NZ: over the scratch: the picture drawn off first
        jr z,dfj1
        ld (ix+DFL_JW),0
        call df_union
dfj1:
        or 1
        ret

df_obst:                        ; the job's box none when it meets the mover's picture drawn, a grenade's or the
        ld de,(bk_dx)           ; crates' explosion's
        ld a,d
        and e
        inc a
        jr z,dfo1
        ld a,(bk_dw)
        ld b,a
        ld a,(bk_dy)
        ld c,a
        ld a,(bk_dh)
        call df_rm
        jr nz,dfo_no
dfo1:
        ld hl,gn_s
        call dfo_gn
        jr nz,dfo_no
        ld hl,gn_s+GS_LEN
        call dfo_gn
        jr nz,dfo_no
        ld a,(LVD+3)            ; (F7b: the lift's picture drawn, msx/liftvdp.asm; 0 in maps without lifts)
        or a
        jr z,dfo2
        ld b,a
        ld de,(LVD)
        ld a,(LVD+2)
        ld c,a
        ld a,(LVD+4)
        call df_rm
        jr nz,dfo_no
dfo2:
        ld a,(ED_PH+2)          ; (bm_on, msx/boom.asm: its box at ED_PH + 3, + 5)
        or a
        ret z
        ld de,(ED_PH+3)
        ld a,(ED_PH+5)
        ld c,a
        ld b,BM_W
        ld a,BM_H
        call df_rm
        ret z
dfo_no:
        ld (ix+DFL_JW),0
        ret
dfo_gn:                         ; HL -> a grenade's slot: NZ when its box drawn meets the job's box
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        and e
        inc a
        ret z
        ld c,(hl)
        ld b,GN_BW
        ld a,GN_BH
df_rm:                          ; DE = a box's map x, B its width, C its first page line, A its lines: NZ when it
        ld h,a                  ; meets the job's box (lines modulo 256)
        ld a,c
        sub (ix+DFL_JY)
        cp DF_H
        jr c,dfr_x
        neg
        cp h
        jr nc,dfr_no
dfr_x:
        ld l,(ix+DFL_JX)
        ld h,(ix+DFL_JX+1)
        or a
        sbc hl,de
        jr c,dfr_l
        ld a,h                  ; (the job's box right of its x: within its width?)
        or a
        jr nz,dfr_no
        ld a,l
        cp b
        jr dfr_c
dfr_l:
        ld a,l                  ; (left of it: its x within the job's box?)
        cpl
        ld l,a
        ld a,h
        cpl
        ld h,a
        inc hl
        ld a,h
        or a
        jr nz,dfr_no
        ld a,l
        cp (ix+DFL_JW)
dfr_c:
        jr nc,dfr_no
        or 1
        ret
dfr_no:
        xor a
        ret

df_union:                       ; the job's union (DFD + 5 on) of the box drawn and the job's box (JW 0: none), its
        ld hl,(DFD)             ; sides even: NZ when over the scratch
        ld a,h
        and l
        inc a
        ld a,(ix+DFL_JW)
        jr nz,dfu_d
        call dfu_nb             ; (none drawn: the job's box)
        ld a,(ix+DFL_JY)
        jr dfu_one
dfu_d:
        or a
        jr nz,dfu_two
        call dfu_db             ; (none wanted: the box drawn)
        ld a,(DFD+2)
dfu_one:
        ld c,DF_H
        jr dfu_set
dfu_two:
        call dfu_db
        push de                 ; (the box drawn's right, then its left)
        push hl
        call dfu_nb
        pop bc
        push hl
        or a
        sbc hl,bc
        pop hl
        jr c,dfu1
        ld h,b                  ; (left: the leftmost)
        ld l,c
dfu1:
        pop bc
        ex de,hl
        push hl
        or a
        sbc hl,bc
        pop hl
        jr nc,dfu2
        ld h,b                  ; (right: the rightmost)
        ld l,c
dfu2:
        ex de,hl                ; HL = the left, DE = past the right
        ld a,(DFD+2)            ; lines: from the higher box's, modulo 256
        ld b,a
        ld a,(ix+DFL_JY)
        sub b
        cp 128
        jr c,dfu3
        neg
        ld b,(ix+DFL_JY)
dfu3:
        add a,DF_H
        jr c,dfu_big
        ld c,a
        ld a,b
dfu_set:                        ; HL = the left, DE = past the right, A = the first line, C = the lines
        ld (DFD+7),a
        ld a,c
        ld (DFD+9),a
        cp DF_SH+1
        jr nc,dfu_big
        res 0,l
        inc de
        res 0,e
        ld (DFD+5),hl
        ex de,hl
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,dfu_big
        ld a,l
        ld (DFD+8),a
        cp DF_SW+1
        jr nc,dfu_big
        xor a
        ret
dfu_big:
        or 1
        ret
dfu_db:                         ; HL = the box drawn's x, DE = past its right
        ld hl,(DFD)
        ld a,(DFD+3)
        jr dfu_e
dfu_nb:                         ; the job's box's
        ld l,(ix+DFL_JX)
        ld h,(ix+DFL_JX+1)
        ld a,(ix+DFL_JW)
dfu_e:
        ld e,a
        ld d,0
        ex de,hl
        add hl,de
        ex de,hl
        ret

df_load:                        ; its facing's picture from the blob DF27 (8000h: $E's rows, then $F's) into page 2's
        if V9K == 0             ; (m2a: the V9990 edition draws it from its own bank; DF27 a stub there, only its
        ld a,(sh_8)             ; facing kept) lines 672-718, x 0-31 (VRAM 15000h on: R#14 5)
        push af
        ld a,DF27_BANK
        call map8
        ld hl,08000h
        ld a,(ix+DFL_F)
        or a
        jr z,dfl1
        ld hl,08000h+16*DF_H
dfl1:
        ld de,01000h
        ld b,DF_H
dfl2:
        push bc
        ex de,hl
        ld a,5
        call vram_ati
        ex de,hl
        ld bc,16*256+VDP_DATA
        otir
        push hl
        ld hl,128
        add hl,de
        ex de,hl
        pop hl
        pop bc
        djnz dfl2
        endif
        ld a,(ix+DFL_F)
        ld (ix+DFL_PIC),a
        if V9K == 0
        pop af
        jp map8
        else
        ret
        endif
        endif                   ; (J5B)
