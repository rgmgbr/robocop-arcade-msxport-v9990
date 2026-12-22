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
; The thread is the rounds' loaders' (msx/v9k/v9load4.asm: ld_go, ldy) with a stack of its own; a copy keeps the interrupts off for
; LDT_CUT bytes at most (about 70 us), so the frame's work in the vertical blank is never late.
ZT_SP:     equ MAPRAM+0700h        ; the thread's stack's top, down to C598h (the name entry's and BEST PLAYERS' bytes, BT_W, end there)
        if (BT_W+408 > ZT_SP-300) | (ZT_SP > FV_AT)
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
        ld (zt_t+1),hl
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
zt_t:   ld hl,0
zt_n:   ld b,0
        call ldt_tab
zt_m1:  ld a,2                  ; the end: ZT_ON 2, and any turn more comes back at once
        ld (ZT_ON),a
        call zt_m2
        jr zt_m1
zt_m2:  push af
        jr zty1
zt_sp0: dw 0
zt_sp1: dw 0
zt_bk:  db 0
zt_tf:  db ZT_SEG,ZTF0_BANK     ; the film's streams, 16 KiB each (tools/v9k/om0/mkfront.py): the segment, the stream's first byte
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
