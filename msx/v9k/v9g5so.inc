; msx/v9k/v9g5so.inc (nf5, 2026-12-19; a file of its own since ot4, 2026-12-23): r5_ram's s5_so0, in msx/v9k/v9gate5.asm once: before s5_sol, or (J8B: FAR51)
; behind the rules' page's piece.
s5_so0: ld a,(cr_jk+1)          ; (r5_ram) none there: their states 0, but for the bar's (an object of the arcade's, record 92)
        or a
        ret z
        ld b,a
        ld c,0
s5o1:   push bc
        call s5_ix
        ld a,(ix+SO_KIND)
        cp 2
        ld a,0
        if J78                  ; (map 5's $1B, kind 3, and its fighters, kind 5, stand from the start)
        call c,s5_set
        else
        call nz,s5_set
        endif
        pop bc
        inc c
        djnz s5o1
        ret
