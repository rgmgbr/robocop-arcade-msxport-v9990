; msx/v9k/v9tail.asm (nf0, 2026-12-19): ZX0 streams from the ends of the effects' banks into RAM, for a round's loader (a thread
; like round 4's, msx/v9k/v9load4.asm: ldt is its ldz with the bank's end watched). An include for the loader's block in RAM.
;
; THE ENDS. Only A000h-B7FFh of a bank of effects can be played (banks SFX_BANK, 64, to 122), so the last 2 KB of each
; are free for other data: 59 pieces, 120,832 bytes. tools/mkrom.py --tail NAME=file lays the streams over them one after another, with no
; gap: a stream begins anywhere at 9800h-9FFFh of a bank (its place when the bank is at 8000h) and goes on from 9FFFh to the next bank's
; 9800h. rom.inc gives NAME_BANK and NAME_AT, its first byte's place, and NAME_LEN, its bytes. The SCC's registers never lie
; over them: no bank of these has its low six bits all 1 (mkrom refuses one).
; The pieces need not be gathered into RAM first: ldt reads the stream where it lies, a bank after the other. A stream in a whole
; bank or at the end of any other works as with ldz, so one table (ldt_tab) serves both kinds.
;
; WHAT THE LOADER GIVES, before the include:
;   ldy      (a label) called after every copy with every register to keep: the thread's turn may end there (or a RET)
;   LDT_P1   (equ) the segment that page 1 shows between the copies (round 4: R4_P1)
;   map8, sh_8 of the fixed code, which must be in page 1 then. Interrupts: the sound's maps its banks at 8000h and A000h and puts sh_8 and sh_a
;   back, so it may go on playing; only the copies through page 1 run with the interrupts off.
;   LDT_CUT  (equ, om0) 0: a copy goes through in one piece, the interrupts off till its end (rounds 4 and 5: nothing is shown but a text).
;   Else 1-128: in pieces of at most that many bytes, the interrupts let in after each (the front's: msx/v9k/v9zt.asm)
; WHAT IT CALLS:
;   ldt_tab  HL -> B entries: db segment, bank; dw address (round 4's ld_zt): each stream into its segment at LDT_WIN (equ: round
;            4's R4_WIN). AF, BC, DE, HL spent; 8000h stays on the last stream's bank
;   ldt      one stream: HL its address, its bank at 8000h (map8), DE the place in page 1; ldt_s+1 holds the segment
;   ldt_ei   a byte: EI's code when the thread runs with the interrupts on, else NOP's (the loader writes it, as ldz_ei)
;            (ot2b) round 9's: a segment + 80h: behind the stream before it, not at LDT_WIN
ldt_tab:
        push bc
        ld a,(hl)
        inc hl
        if V9R9
        ld (ldt_o+1),de         ; (where the last one ended)
        ld b,a
        and 7Fh
        endif
        ld (ldt_s+1),a
        ld a,(hl)
        inc hl
        call map8
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        ld de,LDT_WIN
        if V9R9
        bit 7,b
        jr z,ldt_o1
ldt_o:  ld de,0
ldt_o1:
        endif
        call ldt
        pop hl
        pop bc
        djnz ldt_tab
        ret

ldt:                            ; a ZX0 stream (tools/zx0.py: version 2, forward) from HL to DE
        ld bc,0FFFFh
        push bc
        inc bc
        ld a,80h
ldt1:   call ldt_e              ; literals: from the stream, over the bank's end
        call ldt_l
        add a,a
        jr c,ldt3
        call ldt_e              ; from the last offset
ldt2:   ex (sp),hl
        push hl
        add hl,de
        call ldt_c
        pop hl
        ex (sp),hl
        add a,a
        jr nc,ldt1
ldt3:   pop bc                  ; from a new one
        ld c,0FEh
        call ldt_g
        inc c
        ret z
        ld b,c
        ld c,(hl)
        inc l
        call z,ldt_h
        rr b
        rr c
        push bc
        ld bc,1
        call nc,ldt_b
        inc bc
        jr ldt2
ldt_e:  inc c                   ; Elias gamma, interlaced
ldt_g:  add a,a
        jr nz,ldt_k
        ld a,(hl)
        inc l
        call z,ldt_h
        rla
ldt_k:  ret c
ldt_b:  add a,a
        rl c
        rl b
        jr ldt_g
ldt_h:  inc h                   ; L has wrapped: HL's next page (A and the carry kept), or
        bit 5,h
        ret z
ldt_n:  push af                 ;   past 9FFFh the next bank's 9800h
        ld a,(sh_8)
        inc a
        call map8
        ld hl,9800h
        pop af
        ret
ldt_l2: push bc                 ; (the run reaches A000h, or ends there)
        xor a
        sub l
        ld c,a
        ld a,0A0h
        sbc a,h
        ld b,a                  ; BC = what this bank holds of it (no borrow: HL is under A000h)
        ex (sp),hl
        sbc hl,bc
        ex (sp),hl              ; (SP) = the rest
        call ldt_c
        call ldt_n
        pop bc
        ld a,b
        or c
        jr nz,ldt_l1
        pop af
        ret
ldt_l:  push af                 ; BC literals from HL: in one copy, or cut at 9FFFh
ldt_l1: push hl
        add hl,bc
        ld a,h
        pop hl
        cp 0A0h
        jr nc,ldt_l2
        pop af
ldt_c:  push af                 ; LDIR with the stream's segment in page 1
        if LDT_CUT
ldt_c1: ld a,b                  ; (om0) a piece of LDT_CUT bytes while more than that is left
        or a
        jr nz,ldt_c2
        ld a,c
        cp LDT_CUT+1
        jr c,ldt_c3
ldt_c2: push bc
        ld bc,LDT_CUT
        call ldt_c4
        ex (sp),hl
        ld bc,-LDT_CUT
        add hl,bc
        ex (sp),hl
        pop bc
        jr ldt_c1
ldt_c3: call ldt_c4
        pop af
        jp ldy
ldt_c4:
        endif
        di
ldt_s:  ld a,0
        out (0FDh),a
        ldir
        ld a,LDT_P1
        out (0FDh),a
ldt_ei: nop
        if LDT_CUT
        ret
        else
        pop af
        jp ldy
        endif
ldt_end:
