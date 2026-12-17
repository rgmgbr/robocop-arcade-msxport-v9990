; msx/hud.asm (included by msx/game.asm): the HUD (layout C): the strip, its clock, the score.

; --- the HUD: layout C (the user's choice, 2026-11-08), a strip of 12 lines under the play field,
; one row of the arcade's text-layer characters (tools/msxhud.py: its cells in HUD_BANK, their
; places HUD_*): POWER and its bar, TIME, then 1UP and the score, or ENEMY and the boss's bar in a
; boss fight. The strip lives in page lines HUD_Y-HUD_Y+11 of pages 0 and 1 (the play field's
; columns and page builds stop above it); the split (isr_rom) shows it with its own scroll and
; colours. Each tick the row is made from the values (latched in h_*) and the cells that changed are
; written into VRAM by the CPU (both pages on the V9938, whose display flips between them).
; (hud_init: msx/gameinit_far.asm, in the far bank FAR2 since F1, docs/FULL_PORT_PLAN.md)

time_init:                      ; the stage's time ($231E: stage 1's 3:00), running: at the game's start
        call t_second           ; and each new life (player_restart $3D78; its sound $30, $26E6: msx/far2.asm
                                ; plays it with the shutter's opening, robocop.asm at a new life)
        ld (t_sub),a            ; (the map's: $2348)
        ld a,(st_time)
        ld (t_min),a
        xor a
        ld (t_sec),a
        inc a
        ld (t_run),a
        ret
t_second:                       ; A = the logic ticks of a second (TM1, 2026-11-28): the arcade's $14FA takes a second
        ld a,29                 ; each 58 frames (57.44 Hz), and its logic steps every 2 frames: 29 ticks. Counted in the
        ret                     ; tick, so a machine's slower pace costs the player no time (the user: "o TIME tambem
                                ; corre mais rapido do que o tick do proprio jogo ... para o jogo nao ficar injusto")

hud_clock:                      ; each logic tick's (TM1: msx/frame.asm tk_go; it ran in the VBL before, as the arcade's
        ld a,(t_run)            ; $14FA, which counts every frame, even one the game skips: irq6_vbl calls it outside
                                ; its frame-ready test): a second off the time each t_second ticks, down to 0:00
                                ; (RoboCop's state 0 then dies, r_jumpcheck); held ticks (msx/frame.asm tick) count none
        or a
        ret z
        ld hl,t_sub
        dec (hl)
        ret nz
        call t_second
        ld (hl),a
        ld hl,t_sec
        ld a,(hl)
        or a
        jr nz,hcl1
        ld a,(t_min)
        or a
        ret z                   ; (0:00 stays)
        dec a                   ; (the minutes: one BCD digit)
        ld (t_min),a
        ld (hl),059h
        jr hcl2
hcl1:
        sub 1
        daa
        ld (hl),a
TGB_HC:    equ 12               ; (m2rel) a release keeps the test builds' blocks' room (msx/isr.asm TGB_IV): hcl2's
TGB_HU:    equ 8                ;   and hud_update's
hcl2:
        if TAG
        ld a,(b_demo)           ; a test build's ENEMY (key 4): its boss loses a point a second
        or a
        ret z
        ld hl,b_hp
        dec (hl)
        ret nz
        ld (hl),64
        if $-hcl2-TGB_HC
        error "msx/hud.asm: hcl2's test build's block is not TGB_HC bytes (a release's room for it)"
        endif
        else
        ret                     ; (m2rel) a release: the block's room
        ds TGB_HC-1
        endif
        ret

hud_update:                     ; this tick's strip: the values read; when one changed, latched (h_*),
        if TAG                  ; the row made and the cells that changed drawn
        ld a,FAR19_BANK         ; (M6d) a test build's key 4 (msx/far19.asm x_boss_key through fx_far: the fixed
        ld hl,bk_far19          ;   code's room, 32 bytes or more free in the fullest build with map 6 in)
        call fx_far
        if $-hud_update-TGB_HU
        error "msx/hud.asm: hud_update's test build's block is not TGB_HU bytes (a release's room for it)"
        endif
        else
        jr $+TGB_HU             ; (m2rel) a release: the block's room, skipped
        ds TGB_HU-2
        endif
        ld a,(r_energy)
        ld (hn_blk),a
        ld hl,(t_min)           ; the minutes and the seconds in one read (TM1: the tick's clock changes them,
        ld (hn_blk+h_tmin-h_e),hl   ; msx/frame.asm tk_go; h_tsec after h_tmin)
        if t_sec-t_min-1
        error "msx/hud.asm: hud_update reads t_min and t_sec as a word"
        endif
        if h_tsec-h_tmin-1
        error "msx/hud.asm: hud_update writes h_tmin and h_tsec as a word"
        endif
        ld a,(b_hp)
        ld (hn_blk+h_bhp-h_e),a
        ld a,(b_on)
        ld (hn_blk+h_bon-h_e),a
        ld a,(b_step)
        ld (hn_blk+h_bstep-h_e),a
        ld hl,score
        ld de,hn_blk+h_score-h_e
        ld bc,4
        ldir
        ld a,(lives)            ; (a life lost: a new row, h_e forced to differ)
        ld hl,h_lv
        cp (hl)
        jr z,hu0
        ld (hl),a
        ld a,0FFh
        ld (h_e),a
hu0:
        ld hl,hn_blk
        ld de,h_e
        call w_chk              ; (a new count of his weapon: a new row)
        ld b,0+h_bstep+1-h_e     ; (0+: z80asm reads "h_..." as the register H)
hu1:
        ld a,(de)
        cp (hl)
        jr nz,hu2
        inc hl
        inc de
        djnz hu1
        ret                     ; (the same values: the same row)
hu2:
        ld hl,hn_blk
        ld de,h_e
        ld bc,h_bstep+1-h_e
        ldir
        call hud_row
        call w_hud              ; (his weapon's count: msx/weapons.asm)
        jp hud_draw


hud_lay:                        ; (UX1b) A = the POWER bar's cells: r_emax / 8 (hud_power $1FF2), 1-10 (the
        ld a,(r_emax)           ; strip has room for 10: tools/msxhud.py runtime_layout); only A and F change
        rrca
        rrca
        rrca
        and 1Fh
        jr nz,hly1
        inc a
hly1:
        cp 11
        ret c
        ld a,10
        ret

hud_gapx:                       ; (UX1b) A = the blank cell before the time's digits (the V9958's shift,
        call hud_lay            ; hud_cell): 8 + the bar's cells while TIME's label shows (6 cells at most),
        cp 7                    ; 4 + them after; only A and F change
        jr nc,hgx1
        add a,4
hgx1:
        add a,4
        ret

hud_row:                        ; h_row from the latched values, as the arcade prints them
        ld hl,h_row
        ld b,32
hr0:
        ld (hl),HC_BLANK
        inc hl
        djnz hr0
        ld hl,h_row+HUD_POW_X   ; POWER (text 10)
        ld a,HC_POW_0
        ld b,4
hr1:
        ld (hl),a
        inc a
        inc hl
        djnz hr1
        ld hl,h_row+HUD_BAR_X   ; its bar (hud_power $1FF2): a pixel a point, the full cells, one
        ld a,(h_e)              ; partial, then the empty ones; red under 8 points
        ld d,a
        ld c,HC_BB_0
        cp 8
        jr nc,hr2
        ld c,HC_BR_0
hr2:
        call hud_lay            ; (UX1b) the maximum's length, as the arcade's (hud_power $1FF2: max / 8 cells,
        ld b,a                  ; 40 -> 60 -> 80 after perfect bonus rounds)
hr3:
        ld a,d
        cp 8
        jr c,hr4
        sub 8
        ld d,a
        ld a,c                  ; full
        jr hr6
hr4:
        or a
        ld a,c
        jr nz,hr5
        add a,8                 ; empty
        jr hr6
hr5:
        add a,8                 ; a partial cell: $64 + 8 - the points
        sub d
        ld d,0
hr6:
        ld (hl),a
        inc hl
        djnz hr3
        ld a,(h_tmin)           ; TIME (hud_time $2292): red under 0:30
        or a
        jr nz,hr7               ; (carry clear)
        ld a,(h_tsec)
        cp 030h
hr7:
        ld bc,HC_TYL_0*256+HC_TY_0
        ld e,HC_TY_COL
        jr nc,hr8
        ld bc,HC_TRL_0*256+HC_TR_0
        ld e,HC_TR_COL
hr8:
        call hud_lay            ; (UX1b) TIME a cell after the bar while the bar has 6 cells at most; from 7 its
        cp 7                    ; label gives way and the digits follow the gap (hud_gapx)
        jr nc,hr8b
        add a,5
        ld hl,h_row             ; (h_row at a page's start: L the column)
        ld l,a
        ld a,b
        ld (hl),a
        inc hl
        inc a
        ld (hl),a
        inc hl
        inc a
        ld (hl),a
hr8b:
        call hud_gapx           ; M:SS after the gap
        inc a
        ld hl,h_row
        ld l,a
        ld a,(h_tmin)
        and 0Fh
        add a,c
        ld (hl),a
        inc hl
        ld (hl),e
        inc hl
        ld a,(h_tsec)
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,c
        ld (hl),a
        inc hl
        ld a,(h_tsec)
        and 0Fh
        add a,c
        ld (hl),a
        ld a,(h_bon)
        or a
        jr z,hr_score
        ld hl,h_row+HUD_EN_X    ; ENEMY (text 17) and its 8 cells (hud_enemy $343A): the first while the
        ld (hl),HC_EN_E         ; boss has energy, each next one while what is left is a cell's worth
        inc hl
        ld (hl),HC_EN_N
        inc hl
        ld (hl),HC_EN_E
        inc hl
        ld (hl),HC_EN_M
        inc hl
        ld (hl),HC_EN_Y
        ld hl,h_row+HUD_EBAR_X
        ld a,(h_bstep)
        ld e,a
        ld a,(h_bhp)
        or a
        ret z
        ld (hl),HC_BR_0
        inc hl
        sub e
        jr nc,hr9
        xor a
hr9:
        ld d,a
        ld b,7
hr10:
        ld a,d
        cp e
        ret c
        sub e
        ld d,a
        ld (hl),HC_BR_0
        inc hl
        djnz hr10
        ret
hr_score:                       ; his lives (the arcade's 1UP's two cells: one player only, the user's
        ld hl,h_row+HUD_UP_X    ; choice 2026-11-11), then the score's digits, no leading zeros but the
        ld (hl),HC_LIFE         ; last two ($1FBE): 7 of its 8 (the 8th, 10 000 000 points, gave its
        inc hl                  ; cell to his weapon's count: msx/weapons.asm)
        ld a,(h_lv)             ; (the lives beyond this one: 2 at the start, 0 on the last; the user,
        or a                    ; 2026-11-11)
        jr z,hrs0
        dec a
hrs0:
        add a,HC_SC_0
        ld (hl),a
        ld hl,h_row+HUD_SC_X
        ld de,h_score
        ld bc,0400h             ; B: the bytes, C: 1 once a digit shows
        jr hsc3                 ; (the first byte: its low digit only)
hsc1:
        ld a,b
        dec a
        jr nz,hsc2
        ld c,1                  ; (the last byte: both its digits)
hsc2:
        ld a,(de)
        rrca
        rrca
        rrca
        rrca
        call hs_dig
hsc3:
        ld a,(de)
        call hs_dig
        inc de
        djnz hsc1
        ret
hs_dig:                         ; A's low digit into (HL), unless a leading zero; HL + 1
        and 0Fh
        jr nz,hsd1
        bit 0,c
        jr z,hsd2
hsd1:
        ld c,1
        add a,HC_SC_0
        ld (hl),a
hsd2:
        inc hl
        ret

hud_draw:                       ; the cells whose number changed, into the strip
        if V9K == 0             ; (m2a) the V9990 edition: HUD a stub; hud_init's first row (msx/gameinit_far.asm, each
        ld a,HUD_BANK           ; map's start) still comes here, but hc_page's K3g return reads no cell
        call map8
        endif
        ld hl,h_row            ; (PACE1: h_row at a page's start, both rows in one page: L the column)
        ld de,h_shown
        ld b,32
hd1:
        ld a,(de)
        cp (hl)
        jr nz,hd3
hd2:
        inc l
        inc e
        djnz hd1
        ret
hd3:
        ld a,(hl)
        ld (de),a
        push hl
        push de
        push bc
        ld e,l
        call hud_cell
        call pump
        pop bc
        pop de
        pop hl
        jr hd2
        if (h_row&255) | ((h_shown&255)+32 > 256)
        error "msx/hud.asm: h_row not at a page's start or h_shown crosses one (hud_draw)"
        endif

hud_cell:                       ; A = a cell, E = its column: its 8 lines of 4 bytes into the strip,
        ld l,a                  ; page 0, and page 1 on the V9938. V9958: the strip's left 8 px masked as
        ld a,(is9958)           ; the play field's (R#25 MSK): the cells left of HUD_GAP_X (the blank
        or a                    ; before the time's digits) a column right, the gap's own not drawn
        jr z,hcg1               ; (test67's strip stood 8 px left of the picture)
        call hud_gapx           ; (UX1b: the gap moves with the bar)
        cp e
        ret z
        jr c,hcg1
        inc e
hcg1:
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,08000h
        add hl,bc               ; HL -> its 32 bytes
        ld a,e
        add a,a
        add a,a
        ld e,a
        ld d,0
        push hl
        ld hl,(hud_va)
        add hl,de
        ex de,hl                ; DE = A13-A0 of its first line
        pop hl
        ld a,(hud_hi)
        call hc_page
        ld a,(hud_two)          ; (page 1's copy: the V9938's maps of one page)
        or a
        ret z
        ld bc,-32
        add hl,bc
        ld a,(hud_hi)
        add a,2
hc_page:                        ; A = A16-A14, DE = A13-A0, HL -> 32 bytes: 8 lines of 4
        ld (hc_hi),a
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: HL past the 32 bytes, as below
        ld bc,32
        add hl,bc
        ret
        endif
        push de
        ld b,8
hcp1:
        push bc
        ld a,(hc_hi)
        di
        out (VDP_CTRL),a
        ld a,08Eh
        out (VDP_CTRL),a        ; R#14 = A16-A14 (each pair alone with the interrupts off, msx/vdp.asm
        ei                      ; vram_ati: the split's interrupt waits no longer than one)
        ld a,e
        di
        out (VDP_CTRL),a
        ld a,d
        or 040h
        out (VDP_CTRL),a        ; write from A13-A0
        ei
        ld c,VDP_DATA
        outi
        outi
        outi
        outi
        ex de,hl
        ld bc,128
        add hl,bc
        ex de,hl
        pop bc
        djnz hcp1
        pop de
        ret

score_add:                      ; A = a killed enemy's type: its points ($1D5C, the table at $1DBA by type,
        ld hl,pts_tab           ; $20 and up at type + $30), BCD, to the score (99999999 at most)
        ld b,PTS_N
sca1:
        cp (hl)
        inc hl
        jr z,sca2
        inc hl
        inc hl
        djnz sca1
        jp ty_pts_x             ; (another: a type of the map's type bank, msx/far6.asm ty_pts; else none)
sca2:
        ld d,(hl)
        inc hl
        ld e,(hl)
score_de:                       ; DE = points (BCD) to the score
        ld hl,score+3
        ld a,(hl)
        add a,e
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        adc a,d
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        adc a,0
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        adc a,0
        daa
        ld (hl),a
        ret nc
        ld a,099h
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        ret
pts_tab:                        ; type, points (BCD, high byte first): the street thug 100, the gunman and
        if LAB != 93            ; the thug who shoots 200 (lab 93: $2B's from the type bank's record)
        db 02Bh, 001h, 000h
        endif
        db 002h, 002h, 000h
        db 001h, 002h, 000h
        db 005h, 008h, 000h     ; the motorcycle 800
        db 01Dh, 003h, 000h     ; the bald thrower 300 ($1DBA + 4 x $1D; his grenade none: it is not shot)
PTS_N:     equ ($-pts_tab)/3

kb_row:                         ; A = a keyboard row -> A = its keys (0: pressed, as NEWKEY), read from the
        push bc                 ; PPI (the BIOS's interrupt no longer fills NEWKEY). cf2i: the interrupts
        ld b,a                  ; off for the row's select and read only (40 T-states with the POP; no
        in a,(0AAh)             ; interrupt routine of ours touches the PPI), 65 before
        and 0F0h
        or b
        di
        out (0AAh),a
        in a,(0A9h)
        ei
        pop bc
        ret
