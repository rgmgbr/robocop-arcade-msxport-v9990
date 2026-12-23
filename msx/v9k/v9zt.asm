; msx/v9k/v9zt.asm (om0, 2026-12-22; included by msx/far15.asm in the V9990 edition): the front's two large pictures, packed. The
; title (27,136 bytes) and the attract's film (93,156) lay plain in 16 banks until test ROM 64; round 7 needs that room. They are ZX0
; streams now (tools/v9k/om0/mkfront.py) over the ends of the effects' banks (msx/v9k/v9tail.asm), unpacked into the mapper's segments
; ZT_SEG on, which nothing else uses while the front runs (rounds 4 and 5 fill them at their set-up), and read there through page 0,
; where IM 2 needs no BIOS, by the film's player (msx/far3.asm fr_film):
;   x_zt_title  the title, unpacked at once, while the VDP clears its lines: the runs of its bytes that are not black, a film of one
;               picture. It ends inside the time that the front's clock keeps (msx/v9k/v9boot.asm v9b_ftw), so the front's first frame
;               is the one it was
;   x_zt_film   the film: a thread made ready at the attract's start; it works in the waits of BEST PLAYERS (msx/far3.asm fr_wait: a turn,
;               ZT_GO, till the frame changes) for a second or so and is at its end some fifteen before the film begins (fr_film: ZT_ALL,
;               for what would be left)
; (oc0, 2026-12-23) And map 1's patterns, 55,296 bytes that lay plain in 7 banks and are read at a set-up alone (tools/v9k/oc0/mkpat.py):
; unpacked into the segments ZT_SEG to ZT_SEG+3, where the set-up reads them (msx/v9k/v9rset.asm blob_up). Two set-ups load map 1, and
; each has its unpacking before it:
;   x_zt_pat    a game's start (whatever its round: one way for all): the thread made ready as the story begins (msx/far3.asm fr_spic); it works in
;               the story's waits (fs_waitz) but for the last frame of each, once the story's own pictures are done, and fr_go sees
;               to its end (ZT_ALL) before the set-up. Nothing else writes those segments between the two
;   x_zt_pwr    the power-on (msx/v9k/v9boot.asm vb_found): inside the two seconds that the machine's own screen stands, counted here
;               by the turbo R's system timer as they were there; a turn of the thread lasts till the timer's next step
; The thread is the rounds' loaders' (msx/v9k/v9load4.asm: ld_go, ldy) with a stack of its own; a copy keeps the interrupts off for
; LDT_CUT bytes at most (about 70 us), so the frame's work in the vertical blank is never late.
ZT_SP:     equ MAPRAM+0700h        ; the thread's stack's top, down to C5B5h: under it (oc0) its streams' table, from C599h on (BEST PLAYERS' and
ZT_TAB:    equ BT_W+409            ; the name entry's bytes, BT_W, end before it with bt_skip: a thread that had no turn yet reads it after them)
ZT_NT:     equ 7                   ; (the longest table's entries)
ZP_SEG:    equ ZT_SEG              ; map 1's patterns: this segment and the three after it (msx/v9k/v9rset.asm blob_up)
        if (ZT_TAB+4*ZT_NT > ZT_SP-300) | (ZT_SP > FV_AT) | (bt_skip+1 > ZT_TAB)
        error "msx/v9k/v9zt.asm: the thread's stack"
        endif

x_zt_film:
        ld hl,zt_tf
        ld a,6
zt_new:                         ; the thread at its start for A streams from the table's entry HL on: its block into RAM, its stack's first
        push af                 ; words what a turn takes off it (AF, BC, DE, HL: any; the address)
        push hl
        ld hl,zt_rom
        ld de,ZT_AT
        ld bc,ZT_LEN
        ldir
        pop hl
        ld de,ZT_TAB            ; its table (the longest one's bytes: a shorter one's end says B)
        ld bc,4*ZT_NT
        ldir
        pop af
        ld (zt_n+1),a
        ld hl,zt_main
        ld (ZT_SP-2),hl
        ld hl,ZT_SP-10
        ld (zt_sp1),hl
        ld a,(sh_8)
        ld (zt_bk),a
        ld a,0FBh               ; (EI: the interrupts are on whenever a turn runs)
        ld (ldt_ei),a
        ld a,1
        ld (ZT_ON),a
        ret
x_zt_title:
        ld hl,zt_tt
        ld a,1
        call zt_new
        jp ZT_ALL
x_zt_pat:
        ld hl,zt_tp
        ld a,ZT_NP
        jr zt_new
x_zt_pwr:                       ; (TM2B) about two seconds: 2,000 steps of the timer's high byte (E7h, 1.0 ms each), and 32 x 65,536
        in a,(0E7h)             ; polls at most should it stand still (the thread is at its end after the first one then)
        ld c,a
        push bc
        call x_zt_pat
        ld hl,0E7DBh            ; (the turn's clock in ldy: "in a,(0E7h)" and a NOP in place of "ld a,(vbl_count)")
        ld (ldy+1),hl
        xor a
        ld (ldy+3),a
        pop bc
        ld b,32
        ld de,2000
        ld hl,0
ztp1:   push bc
        push de
        push hl
        ld a,(ZT_ON)
        dec a
        call z,ZT_GO
        pop hl
        pop de
        pop bc
        in a,(0E7h)
        cp c
        jr z,ztp2
        inc c                   ; (a step at a time: a turn that lasted for two counts both)
        dec de
        ld a,d
        or e
        jr nz,ztp1
        jr ztp3
ztp2:   dec hl
        ld a,h
        or l
        jr nz,ztp1
        djnz ztp1
ztp3:   jp ZT_ALL               ; (at its end since long)

zt_rom:
zt_o:   org ZT_AT
zt_all: ld a,(ZT_ON)            ; ZT_ALL: the thread to its end, if there is one under way
        dec a
        ret nz
        ld a,(vbl_count)
        ld c,a
        call zt_go
        jr zt_all
        if $ != ZT_GO
        error "msx/v9k/v9zt.asm: ZT_GO (msx/ram.inc)"
        endif
zt_go:  ld a,(sh_8)             ; ZT_GO: a turn, till vbl_count leaves C or the end (AF, BC, DE, HL spent; ZT_ON 1)
        push af
        ld a,c
        ld (zty_v+1),a
        ld (zt_sp0),sp
        ld sp,(zt_sp1)
        ld a,(zt_bk)
        call map8
        pop hl
        pop de
        pop bc
        pop af
        ret
ldy:    push af                 ; (msx/v9k/v9tail.asm, after each copy) the turn's end when the frame has changed
        ld a,(vbl_count)
zty_v:  cp 0
        jr nz,zty1
        pop af
        ret
zty1:   push bc
        push de
        push hl
        ld a,(sh_8)
        ld (zt_bk),a
        ld (zt_sp1),sp
        ld sp,(zt_sp0)
        pop af
        jp map8
zt_main:
zt_n:   ld b,0
        ld hl,ZT_TAB
zt_l1:  push bc                 ; (oc0) msx/v9k/v9tail.asm's ldt_tab, for halves of a segment too
        ld a,(hl)               ; the segment; its bit 7: the second 8 KiB
        inc hl
        ld d,LDT_WIN/256
        add a,a
        jr nc,zt_l2
        ld d,LDT_WIN/256+20h
zt_l2:  rrca
        ld (ldt_s+1),a
        ld a,(hl)
        inc hl
        call map8
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        push hl
        ld h,b
        ld l,c
        ld e,0
        call ldt
        pop hl
        pop bc
        djnz zt_l1
zt_m1:  ld a,2                  ; the end: ZT_ON 2, and any turn more comes back at once
        ld (ZT_ON),a
        call zt_m2
        jr zt_m1
zt_m2:  push af
        jr zty1
zt_sp0: dw 0
zt_sp1: dw 0
zt_bk:  db 0
LDT_P1:  equ 4                  ; (page 1's own segment: the fixed code, msx/turbor.asm code_to_ram)
LDT_WIN: equ 04000h
LDT_CUT: equ 64
        include "v9k/v9tail.asm"
zt_end:
ZT_LEN: equ zt_end-ZT_AT
        if zt_end > ZT_END
        error "msx/v9k/v9zt.asm: the block past ZT_END"
        endif
        org zt_o+ZT_LEN
; --- the tables (far bank FAR15's; zt_new copies one under the thread's stack): the segment (+ 80h: its second 8 KiB), the stream's first byte
zt_tf:  db ZT_SEG,ZTF0_BANK     ; the film's streams, 16 KiB each (tools/v9k/om0/mkfront.py)
        dw ZTF0_AT
        db ZT_SEG+1,ZTF1_BANK
        dw ZTF1_AT
        db ZT_SEG+2,ZTF2_BANK
        dw ZTF2_AT
        db ZT_SEG+3,ZTF3_BANK
        dw ZTF3_AT
        db ZT_SEG+4,ZTF4_BANK
        dw ZTF4_AT
        db ZT_SEG+5,ZTF5_BANK
        dw ZTF5_AT
zt_tt:  db ZT_SEG,ZTT0_BANK     ; the title's
        dw ZTT0_AT
zt_tp:  db ZP_SEG,V1P0_BANK     ; (oc0) map 1's patterns, 8 KiB each but the last (tools/v9k/oc0/mkpat.py)
        dw V1P0_AT
        db ZP_SEG+80h,V1P1_BANK
        dw V1P1_AT
        db ZP_SEG+1,V1P2_BANK
        dw V1P2_AT
        db ZP_SEG+81h,V1P3_BANK
        dw V1P3_AT
        db ZP_SEG+2,V1P4_BANK
        dw V1P4_AT
        db ZP_SEG+82h,V1P5_BANK
        dw V1P5_AT
        db ZP_SEG+3,V1P6_BANK
        dw V1P6_AT
ZT_NP:  equ 7
