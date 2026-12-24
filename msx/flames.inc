; msx/flames.inc: the flames' ages (F10c: fa_zero, fa_at, fa_tick; msx/far23.asm's). Included by msx/far23.asm in
; place and, in M6_ON 1 builds, by msx/far28.asm (pj_fire's flame, x_ff_tick's ages: M6b3b).
        if V9K                  ; (om4) any of the 20 shots may be a flame: its age and whether it has hit him in the entry's last two bytes
fa_zero:                        ; (the V9958's sprite of it: not used here), 1 in the tick it is fired. Map 5's are counted by eb_update,
        ld (ix+14),1            ; before their move ($71E2; msx/v9k/v9gate5.asm J7_MV)
        ld (ix+15),0
        ret
fa_tick:                        ; each flame's age + 1; past 16 gone. Not here on maps 5 to 7 (ot4: 6 and 7 too), whose eb_update counts it:
        ld a,(st_map)           ; counted twice, round 9's flames went after 8 ticks, the arcade's after 15 (MAME n9n 39)
        cp 5
        ret nc
        ld a,(r_seq)            ; (not while he draws his gun: task_17 waits, msx/bullets.asm eb_update)
        and 3
        ret nz
        ld ix,eb_tab
        ld b,EB_N
        ld de,EB_LEN
fat1:
        ld a,(ix+0)
        cp 6
        jr nz,fat2
        inc (ix+14)
        ld a,(ix+14)
        cp 17
        jr c,fat2
        ld (ix+0),0
fat2:
        add ix,de
        djnz fat1
        ret
        else
fa_zero:                        ; IX -> a bullet: its age 0
        call fa_at
        ld (hl),0
        ret
fa_at:                          ; IX -> a bullet: HL -> its age (A spent)
        push ix
        pop hl
        ld a,l
        sub eb_tab&255
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,FF_AGE&255
        ld l,a
        ld h,FF_AGE/256
        ret
fa_tick:                        ; each flame's age + 1; past 15 gone ($71EE, before task_17's move: 15 moves)
        ld a,(r_seq)            ; (not while he draws his gun: task_17 waits, msx/bullets.asm eb_update)
        and 3
        ret nz
        ld ix,eb_tab
        ld b,EB_NV
fat1:
        ld a,(ix+0)
        cp 6
        jr nz,fat2
        call fa_at
        inc (hl)
        ld a,(hl)
        cp 16
        jr c,fat2
fat_gone:
        ld (ix+0),0
fat2:
        ld de,EB_LEN
        add ix,de
        djnz fat1
        ret
        endif
