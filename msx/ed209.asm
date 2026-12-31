; msx/ed209.asm (included by msx/far.asm, run from the far bank): ED-209, stage 1's boss (type $2C,
; obj_2c $B606). docs/ARCADE_ANALYSIS.md "ED-209", docs/ENGINE2_PLAN.md "ED-209 ... the plan".
;
; It holds no sprite slot: its logic is here, called once a tick (ed_tick), and its body, gun and smoke
; are drawn into the play field by the VDP (tools/msxed209.py's cells, at 80 %: the user's choice,
; 2026-11-09), a command at a time from the feeder (ed_feed). The camera stays at the map's end from its
; arrival to the stage's end (it never goes back), so the tile cache's VRAM (page 2) holds the
; background under it (the cache), the scratch where a picture is composed and some of its cells, a
; part of the display page not shown holds the others (x 32-239, lines 0-233: the V9958's ring half
; not shown, the V9938's page not shown), and the tile cache's RAM holds its state. The VDP cannot
; mirror a copy: VRAM holds one facing's 15 cells, the other's are loaded when it turns (the cells of
; its picture first; it is drawn as it was meanwhile). The world keeps the arcade's places and strides;
; its pictures, boxes and the gun's and smoke's places are 80 % of the arcade's about its feet (V9K: all
; of them the arcade's own: K3h, fx71, fx73).
; (ED_PH, the phase, is msx/equ.inc's: msx/weapons.asm's HUD reads it.)

EDR:       equ ERAM_END        ; its state that lasts (the room between ERAM_END and RAM2_AT; ED_PH first)
ed_cnt:    equ EDR+1           ; word: the phase's ticks
ed_mask:   equ EDR+3           ; word: the cells in VRAM (bit k: cell k, tools/msxed209.py's order)
ed_ldf:    equ EDR+5           ; the facing of the cells in VRAM or being loaded (0 right, 1 left)
ed_job:    equ EDR+6           ; the one job (0 none, else its next command's step; x_edf reads it): the
                               ; crates' explosion's (16 on), a grenade's (32 on), the motorcycle's (48 on)
ed_lk:     equ EDR+7           ; the cell being loaded (FFh: none)
ed_ll:     equ EDR+8           ; its lines loaded
ed_src:    equ EDR+9           ; word: its next line's bytes, in the bank ed_sbk at 8000h
ed_sbk:    equ EDR+11
ed_vl:     equ EDR+12          ; word: its next line's VRAM line (0-1023)
ed_vx:     equ EDR+14          ; its x in VRAM bytes, its bytes a line, its lines
ed_vw:     equ EDR+15
ed_vh:     equ EDR+16
ed_bud:    equ EDR+17          ; word: the bytes left to load this tick
ED_CHUNK:  equ 1024            ; the bytes loaded a tick in the fight (whole lines)
ED_SLOPE:  equ 704             ; its arrival's schedule: the bytes a tick from count 16 (44 x 704 > ED_SET)
ED_ALL:    equ 07FFFh          ; all 15 cells
ED_TCHN:   equ 80              ; (fx73) ed_touch's and ed_want's lengths, the same in both editions: nothing behind them moves
ED_WANTN:  equ 197

EDO:       equ tc_slot         ; its object (the tile cache's RAM: unused once the camera stays put)
ex_x:      equ EDO             ; word: world x (its feet)
ex_y:      equ EDO+2           ; word: world y
ex_f:      equ EDO+4           ; its body's frame 1-8 (+$12)
ex_face:   equ EDO+5           ; 1: it faces left (+$14)
ex_act:    equ EDO+6           ; its action 0-3 (+$18)
ex_tk:     equ EDO+7           ; word: the action's ticks (+$1A)
ex_str:    equ EDO+9           ; the ticks to its next stride (+$1C)
ex_x0:     equ EDO+10          ; word: where its walk began (+$3A)
ex_gc:     equ EDO+12          ; its gun's counter (+$46)
ex_gf:     equ EDO+13          ; its gun's frame 1-3 (+$38)
ex_dir:    equ EDO+14          ; its shells' direction (+$45)
ex_hp:     equ EDO+15          ; its energy (+$17)
ex_ret:    equ EDO+16          ; 1: its retreat began (+$44 bit 0)
ex_cool:   equ EDO+17          ; ticks before its touch costs RoboCop again
ex_vx:     equ EDO+18          ; this tick's stride (-16, 0, +16)
ex_fl:     equ EDO+19          ; its flash's ticks (FUN_4BA2's +$2B)
ex_dx:     equ EDO+20          ; word: the picture drawn: its x (0: none), frame, facing, gun frame,
ex_df:     equ EDO+22          ; flash (1) and smoke frame (0 none; tools/checkframe.py reads them)
ex_dface:  equ EDO+23
ex_dgf:    equ EDO+24
ex_dfl:    equ EDO+25
ex_dsm:    equ EDO+26
ex_cx:     equ EDO+27          ; word: the cache's world x (its left; its width ex_cw: 0 none)
ex_cw:     equ EDO+29
ex_ux:     equ EDO+30          ; word: the job's rectangle (the cache's and the new box's union, in
ex_uw:     equ EDO+32          ; the view)
ex_nx:     equ EDO+33          ; word: the job's picture, as the one drawn
ex_nf:     equ EDO+35
ex_nface:  equ EDO+36
ex_ngf:    equ EDO+37
ex_nfl:    equ EDO+38
ex_nsm:    equ EDO+39
ex_nbx:    equ EDO+40          ; word: the job's new box (its left) and width, in the view
ex_nbw:    equ EDO+42
ex_cl:     equ EDO+43          ; the stage's clear: its next event (msx/ram.inc clr_ev)
ed_anc:    equ EDO+44          ; word: a cell's place from the feet (dx, dy)
ex_sm:     equ EDO+46          ; its smoke's frame 1-4 (+$43; 0: none)
ex_smt:    equ EDO+47          ; the ticks to its smoke's next frame (+$40)
ex_op:     equ EDO+48          ; a cell's copy: LMMM with TIMP (98h), TNOT (9Ch) or TOR (9Ah); (fx73) V9K, which copies none:
                               ; 1 when this punch has hit it (+$31 bit 0; ed_fist)
; ex_job (EDR+19, msx/ram.inc): its picture's job, apart from ed_job (test70)
                               ; (49-51: the stage's clear's clr_vt and clr_vl, msx/ram.inc)
eg_w:      equ EDO+52          ; a grenade's part of the job's union (eg_rect): its width and lines, its
eg_h:      equ EDO+53          ; place in the grenade's box (dx, dy) and in the union (sx, sy)
eg_dx:     equ EDO+54
eg_dy:     equ EDO+55
eg_sx:     equ EDO+56
eg_sy:     equ EDO+57
EDO_LEN:   equ 58
ED_X0:     equ 1856            ; its arrival (ed209_spawn $B99A)
ED_Y:      equ 479
; ED_HP, its energy, is rom.inc's (tools/spawnlist.py --diff, the Makefile's DIFF): ed209_spawn's D2 $116
; (+$17 22) through energy_by_difficulty $5E18 by its class 2 ($5ED0[$2C]): Easy 11, Normal and Hard 22
; (the port's Hard since 2026-11-14, the user's choice), Hardest 33
ED_TOP:    equ ED_Y-256+ED_BOX_DY  ; its box's top line on a page
        if (ED_Y-256+ED_BOX_DY-123) | (ED_BOX_W-108) | (ED_CY-512)
        error "msx/ed209.asm: msx/omirror.asm's OM_TOP, OM_SX, OM_CY differ"
        endif
ED_SX:     equ ED_BOX_W        ; the scratch's x in page 2 (the cache's 0), both at line ED_CY
x_ed_tick:                      ; (the tick, after the enemies) (F7t3g: FAR's room) in FAR16, msx/far16.asm x_edt16:
        ld a,FAR16_BANK         ; a hostage's death's shake counts its ticks, the round's first tick ends (st_step),
        ld hl,edt16             ; and the crates' explosion, a request or a step kept waiting, takes a free job
        call fx_far             ; before the grenades' tick below
zxt0:                           ; the stage's first tick: the crates'
        ld a,(ED_PH)            ; explosion's pictures and the grenades' (msx/boom.asm, msx/gren.asm);
        or a                    ; the grenades every tick; then its phase
        jr nz,zxt1
        ld a,(bm_ld)
        or a
        call z,bm_load
zxt1:
        if V9K == 0             ; (K3h) the grenades' V9958 pictures (msx/gren.asm): none in the V9990 edition, which draws
        call gn_tick            ; them from eb_tab (msx/v9k/v9r.asm obj_bullets, kinds 14-17); ed_job stays theirs no more
        endif
        ld a,(st_bbank)         ; (F5's b6) a map with a boss bank: its boss there (map 2's van, msx/van.asm),
        or a                    ; the motorcycle's picture through its phases, the crates' explosion before
        jr z,zxt2               ; them
        call bk_tick_w
        ld a,(ED_PH)
        or a
        call z,bm_tick
        ld hl,vb_tick
        jp bb_call
zxt2:
        ld a,(ED_PH)
        or a
        jr z,et_w0
        dec a
        jr z,et_come
        dec a
        jp z,ed_fight
        dec a
        jp z,ed_clear
        ret                     ; (phase 4: the shutter asked, msx/far2.asm x_flow_go)
et_w0:                          ; (before it: the crates' explosion, msx/boom.asm, whose state shares its
        call bk_tick_w          ; bytes: its arrival waits for the explosion's end, and for no job left;
        call bm_tick            ; the motorcycle's picture, msx/bikevdp.asm, in its bytes 24 on)
        ld a,(bm_on)            ; half done: et_wait clears it)
        or a
        ret nz
        ld a,(ed_job)
        or a
        ret nz
et_wait:                        ; the camera at the map's end: its arrival counted (task_01: the
        ld a,(st_one)           ; music's fade and the pause, about 64 ticks): map 1's boss
        or a
        ret z
        ld hl,(cam_x)
        ld de,CAM_MAX
        or a
        sbc hl,de
        if CR2W == 1
        jr nc,etw_e
        xor a                   ; (CR2W 1, the user's way A, 2026-12-12) the street's hold undecided while the camera
        ld (G_CR2),a            ; moves
        ret
etw_e:  ld a,(G_CR2)            ; the hold, decided once a round at the street's end: 1 on (street records still wait
        or a                    ; then: in the street's queue or apart), 2 off (none: ED-209 at its time, as before)
        jr nz,etw_d
        ld a,(sp_q)
        ld hl,sp_ap
        ld b,7                  ; (SP_APN, msx/v9k/v9gate.asm)
etw_a:  or (hl)
        inc hl
        djnz etw_a
        if CR5F & (CR6F == 0)
        ld hl,sp_q+2*SPQ_LEN    ; (CR5F 1, test ROM 43) or a gunman up high still in the field slots' queue (map 1's
        or (hl)                 ; record 48, the field gunman near the street's end, never came in test ROMs 40-42).
        endif                   ; (CR6F 1, test ROM 44, the user's option 3: not waited for: he comes in its fight)
        or a
        ld a,2
        jr z,etw_s
        dec a
etw_s:  ld (G_CR2),a
etw_d:  dec a                   ; while on, its arrival waits until the street's queue and those apart are empty, no
        jr nz,etw_go            ; street walker is on the window and (CR5F 1, CR6F 0) the field slots' queue is empty
                                ; (msx/v9k/v9gate.asm v9g_blog)
        ld a,FAR24_BANK
        ld hl,g_blogf
        call fx_far
        ret c
etw_go:
        else
        ret c
        endif
        if CR2W == 3
        ld a,FAR24_BANK         ; (CR2, lab builds) its arrival waits for map 1's street backlog (msx/v9k/v9gate.asm
        ld hl,g_blogf           ; v9g_blog: the street's queue and those apart empty, no street walker on the window)
        call fx_far
        ret c
        endif
        if CR2W == 2
        xor a
        ld (G_CR2),a
        endif
        ld a,1
        ld (ED_PH),a
        ld a,MQ_FADE            ; (task_01's fade of the stage's tune, $C2-$DE)
        ld (mus_q),a
        ld hl,0
        ld (ed_cnt),hl
        xor a
        ld (ed_job),a
        ret
et_come:                        ; (counted once the play field's work is over: no column being drawn,
        ld a,(cj_row)           ; no V9938 page being built, no crates' cells: their tiles come into
        cp CJ_END               ; page 2, the tile cache, which its cells are about to take)
        ret c
        ld a,(cr_jk)
        or a
        ret nz
        ld a,(is9958)
        or a
        jr nz,etc0
        ld a,(b_state)
        cp 2
        ret z
etc0:
        if V9K                  ; (K4k) count 16 brings its object (ed_init): on a map with the crowd gate its entrance
        ld a,(ed_cnt)           ; waits, the count held at 15, while its picture and shells would put a line of the window
        cp 15                   ; over 16 with what is there (msx/v9k/v9gate.asm v9g_edin: G_EDIN ticks at most, counted
        jr nz,etc1              ; in g_edin, 0 at the round's opening); it never waits for a queue (the arcade's time)
        ld a,FAR24_BANK
        ld hl,g_edinf
        call fx_far
        ret nc
etc1:
        endif
        ld hl,(ed_cnt)
        inc hl
        ld (ed_cnt),hl
        ld de,16                ; (the last columns drawn first: then its VRAM is its)
        or a
        sbc hl,de
        ret c
        call z,ed_init
        ld hl,(ed_bud)          ; (its cells on a schedule: ED_SLOPE bytes of credit a tick, spent by the
        ld de,ED_SLOPE          ; lines loaded here and by those wait_tick loads in its idle time,
        add hl,de               ; x_ed_idle: all 30 722 bytes by count 60 with no idle time at all (the
        ld (ed_bud),hl          ; MSX2's), and the turbo R's idle time loads them with its ticks no
        bit 7,h                 ; longer: test71 loaded 1 KB a tick, its ticks 2 VBLs to 3 for 1.2 s)
        call z,el_run
        ld hl,(ed_cnt)
        ld de,64
        or a
        sbc hl,de
        ret c
        call ed_full
        ret nz                  ; (still loading)
        ld a,2                  ; ed209_spawn: its fight; the ENEMY bar; its tune ($38, the MSX's 2)
        ld (ED_PH),a
        ld (mus_q),a
        xor a                   ; (its voice's count, $FFB554, from its arrival)
        ld (ed_vc),a
        ld a,1
        ld (b_on),a
        ld a,ED_HP/8            ; (hud_enemy_init $3418: $FFB578 = the energy >> 3, 1 at least: 22 / 8)
        ld (b_step),a
        ld a,ED_HP
        ld (b_hp),a
        ret

ed_init:                        ; (count 16) its object (ed209_spawn's: x 1856, y 479, variant 1: facing
        ld hl,EDO               ; left, energy 22), its cells' load (the left facing's), and the
        ld b,EDO_LEN            ; V9958's ring left of the view given up (its half not shown holds
eii1:                           ; cells: no play-field object's or crate's strip may go there)
        ld (hl),0
        inc hl
        djnz eii1
        ld hl,ED_X0
        ld (ex_x),hl
        ld hl,ED_Y
        ld (ex_y),hl
        ld a,1
        ld (ex_f),a
        ld (ex_face),a
        ld (ex_gf),a
        ld (ed_ldf),a
        ld a,ED_HP
        ld (ex_hp),a
        ld a,48                 ; its first 48 ticks
        ld (ex_tk),a
        ld a,CAM_MAX/16-1
        ld (col_lo),a
        ld a,0FFh
        ld (ed_lk),a
        ld hl,0
        ld (ed_mask),hl
        ld (ed_bud),hl          ; (the schedule's credit, et_come)
        ret

; --- its cells: those VRAM lacks of the facing ed_ldf (tools/msxed209.py's blob ED: per facing, its cells
; one after another, 4 bits a pixel), a line at a time, each line at its place (page 2's lines, or the
; free page's: y 1024 on); the cells of its picture first (ed_pick). ed_bud: the bytes still allowed
; (each line takes its bytes from it): in the fight ED_CHUNK a tick, at its arrival a schedule (et_come)
ed_load:                        ; (the fight, ed_want)
        call ed_full
        ret z                   ; (VRAM holds them all)
        call ed_turning         ; (while it turns, still, three times as much: the turn's wait short)
        ld hl,ED_CHUNK          ; (after the call, which takes HL: test64-70 set the budget before it,
        jr z,eld1               ; so it was an address, ~53 KB, and a facing's 30 KB came in one tick:
        ld hl,3*ED_CHUNK        ; the game stood ~0.5 s before ED-209's arrival and after each turn)
eld1:
        ld (ed_bud),hl
el_run:                         ; (ed_bud 0-32767) lines till ed_bud is spent (<= 0) or VRAM holds all
        call el_ln
        ret c
        ld hl,(ed_bud)
        dec hl
        bit 7,h
        jr z,el_run
        ret

x_ed_idle:                      ; (wait_tick while it waits for the VBL, ED_PH 1: msx/frame.asm) a line
        ld a,(st_bbank)         ; (F5's b6: not a boss bank's map)
        or a
        ret nz
        ld a,(ed_cnt)           ; of its cells in the idle time, from count 16 (ed_init) and while
        cp 16                   ; et_come would load (no crates' cells being drawn), its bytes taken
        ret c                   ; from the schedule's credit
        ld a,(cr_jk)
        or a
        ret nz
        call ed_full
        ret z
el_ln:                          ; a line (C: VRAM holds them all), its bytes taken from ed_bud
        ld a,(ed_lk)
        inc a
        jr nz,el_line           ; (a cell under way)
        call ed_pick
        ret c                   ; (VRAM holds them all)
        call el_start
el_line:
        ld a,(ed_sbk)
        call map8
        ld hl,(ed_vl)           ; the VRAM pointer: A16-A14 = its line / 128, A13-A0 = (its line mod
        ld a,l                  ; 128) x 128 + x / 2
        rla
        ld a,h
        rla
        ld b,a
        ld a,l
        and 127
        srl a
        ld h,a
        ld a,0
        rra
        ld l,a
        ld a,(ed_vx)
        or l
        ld l,a
        ld a,b
        call vram_ati
        ld hl,(ed_src)
        ld a,(ed_vw)
        ld b,a
        ld e,a
        ld d,0
        push hl
        add hl,de
        ld a,h                  ; (its end past the bank's: the bank's part, then the next bank's)
        pop hl
        ld c,VDP_DATA
        cp 0A0h
        jr c,el_one
        ld a,l
        neg
        ld b,a
        ld a,(ed_vw)
        sub b
        push af
        call outi_b
        ld hl,ed_sbk
        inc (hl)
        ld a,(hl)
        call map8
        ld hl,08000h
        pop af
        jr z,el_lend
        ld b,a
el_one:
        call outi_b
el_lend:
        ld (ed_src),hl
        ld hl,(ed_vl)
        inc hl
        ld (ed_vl),hl
        ld hl,ed_ll
        inc (hl)
        ld a,(ed_vh)
        cp (hl)
        jr nz,el_bud
        ld a,(ed_lk)            ; (the cell in VRAM)
        call ed_cset
        ld a,0FFh
        ld (ed_lk),a
el_bud:
        ld a,(ed_vw)
        ld e,a
        ld d,0
        ld hl,(ed_bud)
        or a
        sbc hl,de
        ld (ed_bud),hl
        or a                    ; (NC: a line loaded)
        ret

ed_full:                        ; Z: VRAM holds all its cells
        ld hl,(ed_mask)
        ld de,ED_ALL
        or a
        sbc hl,de
        ret

el_start:                      ; A = the cell to load: its place, size and bytes
        ld (ed_lk),a
        ld c,a
        xor a
        ld (ed_ll),a
        ld a,(ed_ldf)
        ld b,a
        ld a,c
        call ed_cell            ; HL -> its entry (x, y, w, h words)
        ld a,(hl)
        srl a
        ld (ed_vx),a
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        call ed_vline
        ld (ed_vl),de
        ld a,(hl)
        srl a
        ld (ed_vw),a
        inc hl
        inc hl
        ld a,(hl)
        ld (ed_vh),a
        ld a,(ed_ldf)           ; its bytes: ed_off by facing and cell; their bank at 8000h, their
        ld b,a                  ; address there
        ld a,(ed_lk)
        call ed_cidx
        add hl,hl
        ld de,ed_off
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,d
        rlca
        rlca
        rlca
        and 7
        if V9K == 0
        add a,ED_BANK
        else                    ; (m2d) the V9990 edition: ED's blob is a one-bank stub (ED's first bank, tools/mkrom.py's
        ld a,ED_BANK            ; ED from the Makefile's V9K rule): every cell's bytes from it at the same cost (ld a,n for
        endif                   ; add a,n), so the transfer to the turbo R's V9958 keeps its length and time (m2a: the V9K
                                ; path reaches el_start, ED-209's fight start waits for it); banks 16-22 go to map 2
        ld (ed_sbk),a
        ld a,d
        and 1Fh
        or 80h
        ld d,a
        ld (ed_src),de
        ret

ed_pick:                        ; A = the next cell to load (NC; C: none left): its body's frame, its
        ld a,(ex_f)             ; gun's and its smoke's first, then the frames next to its own, then
        dec a                   ; the rest
        call ed_cbit
        ret z
        ld a,(ex_gf)
        add a,7
        call ed_cbit
        ret z
        ld a,(ex_sm)
        or a
        jr z,epk1
        add a,10
        call ed_cbit
        ret z
epk1:
        ld hl,ed_near
        ld b,7
epk2:
        ld a,(ex_f)
        dec a
        add a,(hl)
        and 7
        call ed_cbit
        ret z
        inc hl
        djnz epk2
        xor a
epk3:
        call ed_cbit
        ret z
        inc a
        cp ED_CELLS
        jr c,epk3
        scf
        ret
ed_near:                        ; the frames next to its body's: + 1, - 1, + 2, ...
        db 1,7,2,6,3,5,4

ed_cbit:                        ; A = a cell (0-14): Z (and NC) when VRAM lacks it; A, BC, HL kept
        push bc
        push hl
        ld c,a
        ld b,a
        inc b
        ld hl,(ed_mask)
ecb1:
        srl h
        rr l
        djnz ecb1
        sbc a,a
        ld a,c
        pop hl
        pop bc
        ret

ed_cset:                        ; A = a cell: VRAM holds it
        ld hl,1
        or a
        jr z,ecs2
        ld b,a
ecs1:
        add hl,hl
        djnz ecs1
ecs2:
        ld de,(ed_mask)
        ld a,l
        or e
        ld l,a
        ld a,h
        or d
        ld h,a
        ld (ed_mask),hl
        ret

ed_cidx:                        ; A = a cell, B = a facing: HL = its index (facing x 15 + cell)
        dec b
        jr nz,eci1
        add a,ED_CELLS
eci1:
        ld l,a
        ld h,0
        ret

ed_cell:                        ; A = a cell, B = a facing: HL -> its ed_tab entry (x, y, w, h, dx, dy)
        call ed_cidx
        add hl,hl
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        ld de,ed_tab
        add hl,de
        ret

ed_vline:                       ; DE = a cell's y: DE = its VRAM line (y 1024 on: the free page's)
        ld a,d
        cp 4
        ret c
        call ed_fpage
        ld d,a
        ret

ed_fpage:                       ; A = the free page: the V9958's 0 (its ring's half not shown), the
        ld a,(is9958)           ; V9938's page not shown
        or a
        ld a,0
        ret nz
        ld a,(d_page)
        xor 1
        ret

; --- its fight (obj_2c and its actions)
ed_fight:
        ld a,FAR16_BANK         ; (FIX49) its voice: msx/far16.asm ed_voice (this bank's room)
        ld hl,edv16
        call fx_far
        ld hl,ex_fl             ; its flash's ticks
        ld a,(hl)
        or a
        jr z,zef0
        dec (hl)
zef0:
        ld a,(ex_hp)            ; its energy 0 (variant 1): no more hits, its smoke (+$43: frames 1-4, a
        or a                    ; step every 2 ticks, +$40); its retreat once x <= camera + 192
        jr nz,zef1
        ld hl,ex_smt
        ld a,(hl)
        or a
        jr z,zefs
        dec (hl)
        jr zefr
zefs:
        ld (hl),1
        ld a,(ex_sm)
        and 3
        inc a
        ld (ex_sm),a
zefr:
        ld a,(ex_ret)
        or a
        jr nz,zef1
        ld hl,(cam_x)
        ld de,256+192
        add hl,de
        ld de,(ex_x)
        or a
        sbc hl,de
        jr c,zef1
        ld a,1
        ld (ex_ret),a
        ld a,3
        ld (ex_act),a
        xor a
        ld (ex_tk),a
        ld (ex_str),a
zef1:
        xor a
        ld (ex_vx),a
        call ed_turning         ; turning (a picture drawn, its facing not yet the new one: the other
        jp nz,ef_after          ; facing's cells load meanwhile): it waits, still and silent, till the new
        ld a,(ex_act)           ; picture is up where the old was (test63 walked and fired on meanwhile:
        or a                    ; the old picture froze, then the new one jumped there)
        jr nz,ef2
        ld hl,ex_tk             ; 0 ($B688): its first 48 ticks, still; then action 1
        dec (hl)
        jr nz,ef_after
        ld a,1
        ld (ex_act),a
        jr ef_after
ef2:
        dec a
        ld bc,-16*256+2         ; 1 ($B6FC): walk left, then action 2; 2 ($B888): walk right, then 1
        jr z,ef3
        dec a
        ld bc,16*256+1
        jr z,ef3
        call ed_retreat         ; 3 ($B8F6): the retreat
        ld a,(ED_PH)
        cp 2
        ret nz                  ; (gone)
        jr ef4
ef3:
        call ed_walk
ef4:
        call ed_gun_tick
ef_after:
        ld a,(ex_vx)            ; obj_after: x by its stride
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(ex_x)
        add hl,de
        ld (ex_x),hl
        call ed_hits
        call ed_touch
        ld a,(ex_hp)
        ld (b_hp),a
        jp ed_want

ed_turning:                     ; NZ while it turns: a picture drawn (ex_dx) whose facing is not ex_face
        ld hl,ex_dx
        ld a,(hl)
        inc hl
        or (hl)
        ret z
        ld a,(ex_face)
        ld hl,ex_dface
        cp (hl)
        ret

ed_walk:                        ; B = its stride's x, C = the other action
        ld a,(ex_tk)            ; (its first tick: where its walk began)
        or a
        jr nz,ew1
        inc a
        ld (ex_tk),a
        ld hl,(ex_x)
        ld (ex_x0),hl
ew1:
        ld hl,(ex_x)            ; |x - its start| >= $B76C[variant] (208): the other way
        ld de,(ex_x0)
        or a
        sbc hl,de
        call abs_hl
        ld de,208
        or a
        sbc hl,de
        jr c,ew2
        ld a,c
        ld (ex_act),a
        xor a
        ld (ex_tk),a
        pop hl                  ; (the arcade returns there: no gun this tick)
        jr ef_after
ew2:
        ld a,(ex_str)
        or a
        jr z,ew3
        dec a
        ld (ex_str),a
        ret
ew3:
        call ed_lags            ; (its picture a stride behind: the stride waits)
        ret nz
        ld a,b
        ld (ex_vx),a
        ld a,8
        ld (ex_str),a
        jp ed_stride

ed_retreat:                     ; x past camera + 336: gone (the stage's clear); else a stride right
        ld hl,(cam_x)           ; every 4 ticks
        ld de,256+336
        add hl,de
        ld de,(ex_x)
        or a
        sbc hl,de
        jr nc,zer1
        if CR2W == 2
        ld a,FAR24_BANK         ; (CR2, a lab build) gone: map 1's street backlog first (msx/v9k/v9gate.asm v9g_blog), its
        ld hl,g_blogf           ; room no longer kept (g_edon: G_CR2 1); ED_PH stays 2 till it is over
        call fx_far
        ld a,0
        rla
        ld (G_CR2),a
        or a
        ret nz
        endif
        ld a,3
        ld (ED_PH),a
        ld a,MQ_STOP            ; (the arcade's $C0 and $01: silence)
        ld (mus_q),a
        ld a,1
        call sfx
        xor a
        ld (b_on),a
        ld (t_run),a            ; (the clock stops)
        ld (ex_cl),a
        ld h,a
        ld l,a
        ld (clr_vt),hl
        ld a,(vbl_count)
        ld (clr_vl),a
        ld a,0FFh               ; (the HUD's row made again: STAGE CLEAR, msx/weapons.asm)
        ld (h_e),a
        jp ed_unpaint
zer1:
        ld a,(ex_str)
        or a
        jr z,zer2
        dec a
        ld (ex_str),a
        ret
zer2:
        call ed_lags
        ret nz
        ld a,16
        ld (ex_vx),a
        call ed_stride
        ld a,3
        ld (ex_str),a
        ret

ed_lags:                        ; NZ while its picture (drawn, or its job's) is not at its x: a stride
        ld a,(ex_cw)            ; waits for it, so that the picture is never more than a stride behind
        or a                    ; (two strides apart the old picture had to be taken off first: it
        ret z                   ; vanished, then came back strides on; a retreat's stride every 4
        ld hl,(ex_dx)           ; ticks outran an MSX2's job). Nothing of it in view: Z
        ld a,(ex_job)
        dec a
        cp 9
        jr nc,elg1
        ld hl,(ex_nx)           ; (its job's steps 1-9 draw ex_nx)
elg1:
        ld de,(ex_x)
        or a
        sbc hl,de
        ret

ed_stride:                      ; FUN_B956: its frame + 1 walking its facing's way, else - 1 (1-8 round)
        ld a,(ex_vx)
        rlca
        and 1                   ; (1: to the left)
        ld hl,ex_face
        cp (hl)
        ld hl,ex_f
        jr nz,est1
        inc (hl)
        ld a,(hl)
        cp 9
        jr c,est_st
        ld (hl),1
        jr est_st
est1:
        dec (hl)
        jr nz,est_st
        ld (hl),8
est_st:                         ; its stomp ($B9BC: $BDBC[frame] 0, frames 1 and 5): sound $20
        ld a,(hl)
        cp 1
        jr z,est_s
        cp 5
        ret nz
est_s:
        ld a,020h
        jp sfx

; --- its voice ($B9DE, each tick of its fight): every 16 ticks the sound at the step (its count / 16,
; 16 steps) of the table the ENEMY bar's full cells choose ($FFB550, $343A): 4-8 its words ($44, $42,
; $4E), 3 none, 2 to 0 its growl ($43), the more often the weaker it is
; FUN_B772: its gun (not while it smokes): every 64 ticks it aims at RoboCop from (x, y - 80) and fires
; three shells 4 ticks apart (proj_spawn: type 5, speed 22, its aim's direction), from the gun's
; muzzle ($BE06 by frame and $BE26 by gun frame, at 80 %; (fx71) V9K: the arcade's own, as it is drawn there:
; ed209_tab.inc's ed_gun_at and ed_muzzle)
ed_gun_tick:
        ld a,(ex_hp)
        or a
        ret z
        ld a,(ex_gc)
        or a
        jr nz,eg1
        ld a,64
eg1:
        dec a
        ld (ex_gc),a
        cp 32
        jr z,eg_aim
        cp 28
        jr z,eg_fire
        cp 24
        ret nz
        jr eg_fire
eg_aim:
        ld hl,(ex_x)            ; obj_dir16 from (x, y - 80): en_dir16 on the working slot's place (free
        ld (en_x),hl            ; after the enemies' tick)
        ld hl,(ex_y)
        ld de,-80
        add hl,de
        ld (en_y),hl
        call en_dir16
        and 15
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,ed_aims
        add hl,de
        ld a,(hl)
        ld (ex_face),a
        inc hl
        ld a,(hl)
        ld (ex_dir),a
        inc hl
        ld a,(hl)
        ld (ex_gf),a
eg_fire:
        ld a,(ex_f)             ; the muzzle: x +- (gun place + its frame's muzzle), y + the same
        dec a
        add a,a
        ld e,a
        ld d,0
        ld hl,ed_gun_at
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        ld a,(ex_gf)
        dec a
        add a,a
        ld e,a
        ld hl,ed_muzzle
        add hl,de
        ld a,(hl)
        add a,c
        ld c,a
        inc hl
        ld a,(hl)
        add a,b
        ld b,a
        ld a,(ex_face)
        or a
        ld a,c
        jr z,egf1
        neg
egf1:
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(ex_x)
        add hl,de
        ld a,(ex_vx)
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        push hl
        ld a,b
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(ex_y)
        add hl,de
        ex de,hl
        pop hl
        ld a,(ex_dir)
        ld c,5
        jp eb_fire

ed_aims:                        ; $BDC6 by direction 0-15: its facing, the shells' direction, the gun frame
        db 0,1,1,0, 0,1,1,0, 0,2,2,0, 0,3,3,0, 0,3,3,0, 1,5,3,0, 1,6,2,0, 1,7,1,0
        db 1,7,1,0, 1,7,1,0, 1,7,1,0, 1,7,1,0, 1,7,1,0, 0,1,1,0, 0,1,1,0, 0,1,1,0

; --- its hits: his shots against its head and body ($D334 -> $D71A by frame, at 80 %: ed209_tab.inc's
; ed_box_hd and ed_bobs, dx mirrored; (fx73) V9K: the arcade's own); a hit costs it 1 and makes it flash; at 0 its points (1000), no
; more hits (+$27 0). His punch never reaches them in the arcade while he stands (his fist's box ends a pixel under its
; body's), nor here: at 80 % its body would come within his fist's reach, so the punch is left out (V9K: in a jump beside it he
; reaches it, as in the arcade: ed_fist); his
; shots across pass under them in both (RoboCop shoots up, or jumps)
; (fx73) V9K: his shots with every box of theirs, weapon 1's its own (ed_shot_m)
ed_hits:
        ld a,(ex_hp)
        or a
        ret z
        ld b,2
        ld hl,ed_box_hd
eh_box:
        push bc
        push hl
        call ed_box_b           ; bx_b: this box
        ld ix,shots
        ld b,NSHOTS
ehs1:
        push bc
        ld a,(ix+0)
        cp 0FFh
        jr z,ehs4
        if V9K
        call ed_shot_m          ; (fx73) every box of its, weapon 1's its own
        ds 3,0
        else
        call ed_shot_a          ; bx_a: the shot's first box
        call box_hit
        endif
        jr z,ehs4
        ld a,01Dh               ; (obj_step3 on the armoured: sound $1D)
        call sfx
        if V9K
        ld a,0CBh               ; (K3n) its spark two ticks on, one step further (shot_spark)
        call sk_put
        endif
        ld (ix+0),0FFh          ; the shot spent
        ld hl,r_nshots
        ld a,(hl)
        or a
        jr z,ehs2
        dec (hl)
ehs2:
        ld a,1
        call ed_damage
ehs4:
        ld de,SHOT_LEN
        add ix,de
        pop bc
        djnz ehs1
        pop hl
        ld de,6
        add hl,de
        pop bc
        djnz eh_box
        ret

ed_box_b:                       ; HL -> a box (dx, dy, half w, h): bx_b at its x, y, its frame's bob
        push hl                 ; added (ed_bobs)
        ld a,(ex_f)
        dec a
        ld e,a
        ld d,0
        ld hl,ed_bobs
        add hl,de
        ld c,(hl)
        pop hl
ed_box_c:                       ; (C added to its dy)
        ld a,(hl)
        ld e,a
        ld a,(ex_face)
        or a
        ld a,e
        jr z,ebb1
        neg
ebb1:
        ld e,a
        rla
        sbc a,a
        ld d,a
        push hl
        ld hl,(ex_x)
        add hl,de
        ld (bx_b),hl
        pop hl
        inc hl
        ld a,(hl)
        add a,c
        ld e,a
        rla
        sbc a,a
        ld d,a
        push hl
        ld hl,(ex_y)
        add hl,de
        ld (bx_b+2),hl
        pop hl
        inc hl
        ld a,(hl)
        ld (bx_b+4),a
        inc hl
        ld a,(hl)
        ld (bx_b+5),a
        ret

ed_shot_a:                      ; IX -> his shot: bx_a its first box (shot_kind3, shot_boxes; F7e: weapon
        cp 48                   ; 3's codes 48-63 its one box, msx/enemies.asm sbw3: shot_kind3 holds 32)
        ld hl,sbw3
        if V9K
        ret nc                  ; ((fx73) HL -> its list: ed_shot_m)
        else
        jr nc,esa_b
        endif
        ld e,a
        ld d,0
        ld hl,shot_kind3
        add hl,de
        ld a,(hl)
        add a,a
        ld e,a
        ld hl,shot_boxes
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        if V9K
        ret
        endif
esa_b:                          ; (V9K: HL -> the byte before a box: bx_a it; HL on its last byte)
        inc hl                  ; (its count; the first box)
        ld a,(hl)
        ld e,a
        rla
        sbc a,a
        ld d,a
        push hl
        ld l,(ix+2)
        ld h,(ix+3)
        add hl,de
        ld (bx_a),hl
        pop hl
        inc hl
        ld a,(hl)
        ld e,a
        rla
        sbc a,a
        ld d,a
        push hl
        ld l,(ix+5)
        ld h,(ix+6)
        add hl,de
        ld (bx_a+2),hl
        pop hl
        inc hl
        ld a,(hl)
        ld (bx_a+4),a
        inc hl
        ld a,(hl)
        ld (bx_a+5),a
        ret

ed_damage:                      ; A = the damage: its energy less it, its flash (FUN_4BA2: +$2B = 2, 2
        ld c,a                  ; ticks); at 0 its points (1000)
        ld a,(ex_hp)
        or a
        ret z
        sub c
        jr nc,zedm1
        xor a
zedm1:
        ld (ex_hp),a
        ld a,2
        ld (ex_fl),a
        ld a,(ex_hp)
        or a
        ret nz
        ld de,01000h
        jp score_de

; its touch ($CCD0 -> $D176, at 80 %: ed209_tab.inc's ed_touch_boxes, the feet, the legs and the head,
; not by frame; (fx73) V9K: the arcade's own, by frame): RoboCop loses 10 x DAMAGE_X, it loses 1 and knocks him back 32 px away from it ($596E:
; msx/knock.asm); 24 ticks between touches, which wait while he is knocked back (obj_step5 $560E)
ed_touch:
        if V9K                  ; (fx73) obj_step4 and 5 as the arcade has them (msx/boss6l.asm h6_fist, b6_touch: rounds 8 and 9's). What does
        ld a,(ex_sm)            ; not fit here stands in the room of the V9958's picture, behind ed_want: no address of the bank moves
        or a                    ; beaten, from the tick after ($B614 clears +$27): neither his fist nor its touch (it went on hurting him)
        ret nz
        ld a,(r_aim)            ; his fist, but aiming up ($C924)
        or a
        call nz,ed_fist
        ld a,(r_seq)            ; its touch ($560E): not while he draws or holsters his gun, nor in his state 4
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        ld hl,ex_cool
        ld a,(hl)
        or a
        jr z,zet1
        dec (hl)
        ret
zet1:
        call robo_body
        ld a,(ex_f)             ; its frame's list
        dec a
        and 3
        ld e,a
        ld d,0
        ld hl,ed_tchi
        add hl,de
        ld e,(hl)
        ld hl,ed_touch_boxes
        add hl,de
        ld b,(hl)
        inc hl
zet2:
        push bc
        push hl
        ld c,0
        call ed_box_c
        call box_hit
        pop hl
        pop bc
        jr nz,et3
        ld de,4
        add hl,de
        djnz zet2
        ret
        if $-ed_touch > ED_TCHN
        error "msx/ed209.asm: ed_touch is longer than the MSX2 edition's: what stands behind it would move"
        endif
        ds ED_TCHN-($-ed_touch),0
        else
        ld a,(r_seq)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        cp 6
        ret z
        ld a,(ex_cool)
        or a
        jr z,zet1
        dec a
        ld (ex_cool),a
        ret
zet1:
        call robo_body
        ld hl,ed_touch_boxes
        ld b,3
zet2:
        push bc
        push hl
        ld c,0
        call ed_box_c
        call box_hit
        pop hl
        pop bc
        jr nz,et3
        ld de,4
        add hl,de
        djnz zet2
        ret
et3:
        ld a,24
        ld (ex_cool),a
        ld a,10*DAMAGE_X
        call robo_loss
        ld hl,(ex_x)
        ld (r_kfrom),hl
        ld a,32
        ld (r_knock),a
        ld a,1
        jr ed_damage
        endif

; --- the stage's clear: STAGE CLEAR in the HUD (msx/weapons.asm), the clock stopped; stage 2 is not
; ported: it stays there (phase 4; init again hung on the turbo R, whose game runs from its RAM)
ed_clear:                       ; the stage's clear: msx/far2.asm x_ed_clr (this bank was full). (F7e) Maps
        ld a,(st_map)           ; 3-7 (x_map_end's clear, no boss bank): et_w0's pictures go on, the motorcycle's
        dec a                   ; (it rides on after his holster), the lifts' and the drum's, as map 2's do
        call nz,bk_tick_w
        jp clear_far2

; --- its picture: the job (ed_feed, a VDP command at a time) when its x, frame, facing, gun frame,
; flash or smoke differ from those drawn and VRAM holds its cells; meanwhile those VRAM lacks are
; loaded (the other facing's when it turns: it is drawn as it was until its picture's cells are in)
ed_want:
        if V9K                  ; (K3h) no V9958 picture of it in the V9990 edition (msx/v9k/v9r.asm obj_ed draws it from
        ret                     ; ex_x, ex_f, ex_face, ex_gf, ex_sm): no job, no cache (ex_job and ex_cw stay 0), so
        else                    ; ed_lags never holds a stride and ed_unpaint has nothing to put back
        ld a,(ex_job)
        or a
        ret nz                  ; (a job running)
        ld a,(ex_face)
        ld hl,ed_ldf
        cp (hl)
        jr z,ew_l1
        ld (hl),a
        ld hl,0
        ld (ed_mask),hl
        ld a,0FFh
        ld (ed_lk),a
ew_l1:
        call ed_load
        ld a,(ed_ldf)
        ld (ex_nface),a
        ld hl,(ex_x)
        ld (ex_nx),hl
        ld a,(ex_f)
        ld (ex_nf),a
        ld a,(ex_gf)            ; (its gun is drawn while it fights; smoking too: +$42 is never set
        ld (ex_ngf),a           ; in stage 1)
        ld a,(ex_fl)
        or a
        jr z,ew_l2
        ld a,1
ew_l2:
        ld (ex_nfl),a
        ld a,(ex_sm)
        ld (ex_nsm),a
        ld a,(ex_nf)            ; its picture's cells in VRAM?
        dec a
        call ed_cbit
        ret z
        ld a,(ex_ngf)
        add a,7
        call ed_cbit
        ret z
        ld a,(ex_nsm)
        or a
        jr z,ew_l3
        add a,10
        call ed_cbit
        ret z
ew_l3:
        ld hl,ex_dx
        ld a,(hl)
        inc hl
        or (hl)
        jr z,ew_go              ; (none drawn yet)
        ld hl,(ex_dx)
        ld de,(ex_nx)
        or a
        sbc hl,de
        jr nz,ew_go
        ld hl,ex_df             ; (frame, facing, gun frame, flash, smoke)
        ld de,ex_nf
        ld b,5
ew_l4:
        ld a,(de)
        cp (hl)
        jr nz,ew_go
        inc hl
        inc de
        djnz ew_l4
        ret
ew_go:
        ld a,(ex_cw)            ; more than a stride from the picture drawn (strides piled up while its
        or a                    ; cells loaded): the old picture off first (job 11), then a new one (a
        jr z,ew_g1              ; union stays within a box and a stride: ED_BOX_W; none in view: a new one)
        ld hl,(ex_nx)
        ld de,(ex_dx)
        or a
        sbc hl,de
        call abs_hl
        ld de,17
        or a
        sbc hl,de
        jp nc,ed_unpaint
ew_g0:
        ld a,(ex_dface)         ; a turn and a stride together: the turn first (the box and a stride
        ld hl,ex_nface          ; only fit ED_BOX_W)
        cp (hl)
        jr z,ew_g1
        ld hl,ex_dx
        ld a,(hl)
        inc hl
        or (hl)
        jr z,ew_g1
        ld hl,(ex_dx)
        ld (ex_nx),hl
ew_g1:
        call ed_nbox            ; the new box in the view, and the union with the cache; its first step
        ld a,2                  ; the strip from the page (x_ed_feed issues it after a grenade's job
        ld (ex_job),a           ; under way)
        ret
        endif
        if V9K                  ; (fx73) the room of that text: his fist, the end of ed_touch and his shots' boxes
ed_fist:                        ; A = r_aim: his fist ($54F2) on its body's box: he reaches it in a jump alone (its head's box, never without
        call fist_box           ; its body's: he would have to be 57 px up)
        ld hl,ed_box_hd+6
        call ed_box_b
        call box_hit
        ld c,a                  ; (1: within his fist's reach)
        ld hl,ex_op
        ld a,(r_f236)
        bit 1,a
        jr z,edf1
        ld a,(r_state)
        cp 2
        jr c,edf2
edf1:   ld (hl),0               ; not punching: the mark goes, and within its reach his attack is a punch ($FFB3C6 bit 2)
        ld a,c
        ld hl,close_any
        or (hl)
        ld (hl),a
        ret
edf2:   ld a,c
        or a
        ret z
        ld a,(hl)
        or a
        ret nz
        inc (hl)                ; once a punch: the spark, $0B, a loss of 4
        call pk_set
        ld a,00Bh
        call sfx
        ld a,4
        jp ed_damage
et3:                            ; it touches him: 24 ticks to the next; its own loss first ($4D24: 1), his (10), then the knock: none in a
        ld a,24                 ; new life's ticks, and the tick's first toucher's side holds
        ld (ex_cool),a
        ld a,1
        call ed_damage
        ld a,10*DAMAGE_X
        call robo_loss
        ld a,(r_invul)
        ld hl,r_knock
        or (hl)
        ret nz
        ld (hl),32
        ld hl,(ex_x)
        ld (r_kfrom),hl
        ret
ed_w1i:                         ; weapon 1's lists by its direction mod 8, from here: how many, then dx, dy, half w, h each
        db ed_w1v-ed_w1i, ed_w1d-ed_w1i-1, ed_w1d-ed_w1i-2, ed_w1d-ed_w1i-3, ed_w1a-ed_w1i-4, ed_w1e-ed_w1i-5, ed_w1e-ed_w1i-6, ed_w1e-ed_w1i-7
ed_w1v: db 1, 0,0,4,8           ; $CBD6
ed_w1d: db 2, 2,-3,4,8, -2,4,4,8        ; $CBE0
ed_w1a: db 1, 2,2,8,4           ; $CBF2
ed_w1e: db 2, 2,-3,4,4, -2,2,4,4        ; $CBFC
ed_shot_m:                      ; (ed_hits) A = his shot's code, IX -> it: NZ when one of its boxes meets bx_b ($4A8E takes them by its weapon and
        ld c,a                  ; its direction: weapon 1's from $CB96, larger than weapon 0's, which the port gives it on the street)
        sub 16
        cp 16
        ld a,c
        jr nc,esm1
        and 7
        ld e,a
        ld d,0
        ld hl,ed_w1i
        add hl,de
        ld e,(hl)
        add hl,de
        jr esm2
esm1:   call ed_shot_a          ; (the other weapons': its kind's)
esm2:   ld b,(hl)               ; how many
esm3:   push bc
        call esa_b
        push hl
        call box_hit
        pop hl
        pop bc
        ret nz
        djnz esm3
        ret
        if $-ed_want > ED_WANTN
        error "msx/ed209.asm: ed_shot_m ends past ed_want's room: what stands behind it would move"
        endif
        ds ED_WANTN-($-ed_want),0
        endif

ed_nbox:                        ; ex_nbx/ex_nbw: the new box clipped to the view; ex_ux/ex_uw: its union
        ld de,ED_BOX0_DX        ; with the cache's (they overlap or touch: a stride at most apart)
        ld c,ED_BOX0_W
        ld a,(ex_nface)
        or a
        jr z,enb1
        ld de,ED_BOX1_DX
        ld c,ED_BOX1_W
enb1:
        ld hl,(ex_nx)
        add hl,de
        call ed_clip            ; HL = its left, C = its width in view (0: none)
        ld (ex_nbx),hl
        ld a,c
        ld (ex_nbw),a
        ld a,(ex_cw)
        or a
        jr z,enb_new            ; (no cache: the new box alone)
        ld a,c
        or a
        jr nz,enb2
        ld hl,(ex_cx)           ; (the new box out of view: the cache's, to clear it)
        ld (ex_ux),hl
        ld a,(ex_cw)
        ld (ex_uw),a
        ret
enb_new:
        ld (ex_ux),hl
        ld a,c
        ld (ex_uw),a
        ret
enb2:
        ld de,(ex_cx)           ; left = min(nbx, cx)
        or a
        sbc hl,de
        add hl,de
        jr c,enb3
        ex de,hl
enb3:
        ld (ex_ux),hl
        ld hl,(ex_cx)           ; right = max(cx + cw, nbx + nbw)
        ld a,(ex_cw)
        call ed_add_a
        ex de,hl
        ld hl,(ex_nbx)
        ld a,(ex_nbw)
        call ed_add_a
        or a
        sbc hl,de
        add hl,de
        jr nc,enb4
        ex de,hl
enb4:
        ld de,(ex_ux)           ; width = right - left
        or a
        sbc hl,de
        ld a,l
        ld (ex_uw),a
        ret

ed_add_a:                       ; HL += A
        add a,l
        ld l,a
        ret nc
        inc h
        ret

ed_clip:                        ; HL = a world left, C = its width: clipped to the view [V, V + 256),
        ld de,(cam_x)           ; V = cam_x + 256: HL its left, C its width (0: none)
        inc d
        push hl
        or a
        sbc hl,de               ; HL = left - V
        jr nc,ecl_r0
        ld a,h                  ; left of the view by -HL
        inc a
        jr nz,ecl_none          ; (256 or more)
        ld a,l
        neg
        jr z,ecl_none
        cp c
        jr nc,ecl_none
        ld b,a
        ld a,c
        sub b
        ld c,a
        pop hl
        ex de,hl                ; HL = V
        jr ecl_r
ecl_r0:
        pop hl
ecl_r:
        push hl                 ; room = V + 256 - left
        ex de,hl
        ld hl,(cam_x)
        inc h
        inc h
        or a
        sbc hl,de
        jr c,ecl_none
        jr z,ecl_none
        ld a,h
        or a
        jr nz,ecl_ok
        ld a,l
        cp c
        jr nc,ecl_ok
        ld c,a
ecl_ok:
        pop hl
        ld b,0
        ret
ecl_none:
        pop hl
        ld bc,0
        ret

ed_unpaint:                     ; (gone) its last picture taken off: the cache back onto the page
        ld a,(ex_cw)
        or a
        ret z
        ld hl,(ex_cx)
        ld (ex_ux),hl
        ld (ex_nbx),hl
        ld (ex_uw),a
        xor a
        ld (ex_nbw),a
        ld a,23                 ; (the job's last step: the cache onto the page; FIX49: 23, the gunmen into it, first)
        ld (ex_job),a
        ret

; --- the job: a VDP command a call, the VDP idle (ed_feed from the feeder). Steps:
; 1 the cache's part of the union into the scratch; 2 the rest of the union from the shown page into
; the scratch; 3 the scratch into the cache (its new background); 4-5 its body (LMMM, TIMP; flashing:
; TNOT then TOR, every pixel of it 15, the hits' green) into the scratch; 6-7 its gun, as its body;
; 8 its smoke (its energy 0); 9 the scratch onto the shown page (the V9958's ring; the V9938's shown
; page: the camera never moves again, no page is built); 10 the job's end, the VDP idle again;
; 11 (gone) the cache onto the page. Since test70 a grenade drawn where the union is goes over it
; (msx/gren.asm): the job runs 2, 12-13 (each grenade's cache, what is under it, over the strip taken
; from the page), 1, 3-8, 14-19 (each grenade's cache given what is under it now, its picture over
; the scratch), 9: neither picture ever holds the other's pixels as its background. A grenade's job
; waits while this one is at 12-13 or 14-19, 9, 11 over its boxes (eg_meet); this one's commands come
; after a grenade's.
x_ed_feed:                      ; the next command: the one job's (ed_job: in its fight a grenade's, a
        ld a,(ed_job)           ; few short commands) first, else its picture's (ex_job; test70: one job
        or a                    ; for both, a grenade's every tick kept its picture waiting; by turns a
        jr nz,xfd_o             ; command each, its long ones held the grenade's still for 5 ticks).
        if RBV
        ld a,(RJ_CH)            ; (RD3b) the robots' list waiting for the channel takes it once free (msx/rbjob.inc
        cp RB_JOB               ; dl_build; RJ_CH is 0 on every other map). (FIX25) Only RB_JOB: a stray byte there
        jr z,xfd_t              ; never becomes a job (E2FDh's 80h, map 4's ar_joy, was taken for one: the job's
        endif                   ; command never ended, and the talk box's vdp_wait hung). FAR's last free byte
        ld a,(ex_job)           ; Its picture's VRAM is page 2's and the free page's, a grenade's page 3's
        jr zxf0                 ; lines 928 on
        if RBV
xfd_t:
        ld (ed_job),a
        endif
xfd_o:
        cp 32
        jr c,zxf1
        cp 48
        jr c,zxf2
        sub 48
        jp bk_feed_w            ; (48 on: the motorcycle's, msx/bikevdp.asm in FAR5)
zxf2:
        sub 32
        jp x_gn_feed            ; (32 on: a grenade's, msx/gren.asm)
zxf1:
        sub 16
        jp nc,x_bm_feed         ; (16 on: the crates' explosion's, msx/boom.asm)
        xor a                   ; (none of the steps: no job)
        ld (ed_job),a
        ret
zxf0:                           ; A = its step 1-19
        ld hl,st_bbank          ; (F5's b6: a boss bank's picture, msx/van.asm)
        inc (hl)
        dec (hl)
        ld hl,vb_feed
        jp nz,bb_call
        add a,a
        ld e,a
        ld d,0
        ld hl,ej_tab-2
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp (hl)
ej_tab: dw ej1, ej2, ej3, ej4, ej5, ej6, ej7, ej8, ej9, ej10, ej11, ej12, ej13, ej14, ej15, ej16
        dw ej17, ej18, ej19, ej20, ej20, ej20, ej20
ej20:                           ; (FIX49) 20-23: map 1's gunmen in the arcade's order (msx/omirror.asm x_omst)
        ld hl,omst18
        ld a,FAR18_BANK
        jp fx_far
ej10:                           ; the last command done, the VDP idle again: the job is over (the checks
        xor a                   ; take a picture with ex_job 0 as the one drawn)
        ld (ex_job),a
        ret
ej1:                            ; the cache's part: [cx, cx + cw) to scratch x (cx - ux), when any
        ld a,20                 ; (FIX49: then 20, the gunmen's background, msx/omirror.asm)
        ld (ex_job),a
        ld a,(ex_cw)
        or a
        ret z
        ld hl,(ex_cx)
        ld de,(ex_ux)
        or a
        sbc hl,de
        ld a,l
        add a,ED_SX
        ld e,a                  ; DX
        ld a,(ex_cw)
        ld c,a                  ; NX
        ld d,0                  ; SX 0, SY the cache's, DY the cache's
        ld hl,ED_CY
        jp ed_hmmm_p2
ej2:                            ; the rest: the union less the cache's part, from the shown page
        ld a,12
        ld (ex_job),a
        ld a,(ex_cw)
        or a
        jr nz,ej2a
        ld hl,(ex_ux)           ; (no cache: all of the union)
        ld a,(ex_uw)
        jr ej2c
ej2a:
        ld hl,(ex_cx)           ; the strip left of the cache's, or right of it
        ld de,(ex_ux)
        or a
        sbc hl,de
        ld a,l
        or a
        jr z,ej2b
        ld hl,(ex_ux)           ; [ux, cx)
        jr ej2c
ej2b:
        ld a,(ex_uw)            ; [cx + cw, ux + uw)
        ld hl,ex_cw
        sub (hl)
        ret z                   ; (none)
        push af
        ld hl,(ex_cx)
        ld a,(ex_cw)
        ld e,a
        ld d,0
        add hl,de
        pop af
ej2c:                           ; HL = its world left, A = its width: from the shown page
        or a
        ret z
        ld c,a
        push hl
        ld de,(ex_ux)
        or a
        sbc hl,de
        ld a,l
        add a,ED_SX
        pop hl
        push af                 ; (DX in the scratch)
        push bc
        call ed_page_x          ; A = its x on the shown page, B = the page (0, 1)
        pop de
        ld c,e                  ; (NX back)
        pop de
        ld e,d                  ; E = DX
        ld d,a                  ; D = SX
        ld a,b
        jp ed_from_page
ej3:                            ; the new box's part of the scratch (its background) into the cache:
        ld hl,(ex_nbx)          ; the cache holds the box alone (a union then spans a box and a stride)
        ld (ex_cx),hl
        ld a,(ex_nbw)
        ld (ex_cw),a
        or a
        jr nz,ej3b
        ld a,14                 ; (no box in view: the union's background back onto the page, the
        ld (ex_job),a           ; grenades over it)
        ret
ej3b:
        ld c,a
        ld a,21                 ; (FIX49: 21, the gunmen behind it, then 4)
        ld (ex_job),a
        ld de,(ex_ux)
        or a
        sbc hl,de
        ld a,l
        add a,ED_SX
        ld d,a                  ; SX: the scratch at nbx - ux
        ld e,0                  ; DX
        ld hl,ED_CY
        jp ed_hmmm_p2
ej4:                            ; its body: its frame's cell over the scratch
        ld a,5
        ld (ex_job),a
        call ej_op
        jr ej_body
ej5:                            ; (flashing: its body again, TOR)
        ld a,6
        ld (ex_job),a
        ld a,(ex_nfl)
        or a
        jr z,ej6
        ld a,09Ah
        ld (ex_op),a
ej_body:
        ld a,(ex_nf)
        dec a
        ld de,0                 ; (its place: its feet)
        jr ed_cell_go
ej6:                            ; its gun at the gun's place for its frame (dx mirrored facing left)
        ld a,7
        ld (ex_job),a
        call ej_op
        jr ej_gun
ej7:                            ; (flashing: its gun again, TOR)
        ld a,8
        ld (ex_job),a
        ld a,(ex_nfl)
        or a
        jr z,ej8
        ld a,09Ah
        ld (ex_op),a
ej_gun:
        ld a,(ex_nf)
        dec a
        add a,a
        ld e,a
        ld d,0
        ld hl,ed_gun_at
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,(ex_nface)
        or a
        jr z,ejg1
        ld a,e
        neg
        ld e,a
ejg1:
        ld a,(ex_ngf)
        add a,7                 ; (cells 8-10)
        jr ed_cell_go
ej8:                            ; its smoke: at (x, y + ed_smoke_dy by frame), when it smokes
        ld a,22                 ; (FIX49: 22, the gunmen in front of it, then 14)
        ld (ex_job),a
        ld a,(ex_nsm)
        or a
        ret z
        ld a,098h
        ld (ex_op),a
        ld a,(ex_nf)
        dec a
        ld e,a
        ld d,0
        ld hl,ed_smoke_dy
        add hl,de
        ld d,(hl)
        ld e,0
        ld a,(ex_nsm)
        add a,10                ; (cells 11-14)
ed_cell_go:                     ; A = a cell, E = dx, D = dy of its place from its feet: the cell over
        push de                 ; the scratch, LMMM with ex_op, clipped to the new box
        ld hl,ex_nface
        ld b,(hl)
        call ed_cell
        pop de
        jp ed_lmmm_cell
ej9:                            ; the scratch onto the shown page at the union
        ld a,10
        ld (ex_job),a
        ld hl,(ex_nx)           ; (drawn)
        ld (ex_dx),hl
        ld hl,ex_nf
        ld de,ex_df
        ld bc,5
        ldir
        ld a,(ex_uw)
        or a
        ret z
        ld c,a
        ld hl,(ex_ux)
        call ed_page_x
        ld e,a                  ; DX
        ld d,ED_SX              ; SX
        ld a,b
        jp ed_to_page
ej11:                           ; (gone) the cache onto the page
        ld a,10
        ld (ex_job),a
        xor a
        ld (ex_cw),a
        ld a,(ex_uw)
        or a
        ret z
        ld c,a
        ld hl,(ex_ux)
        call ed_page_x
        ld e,a
        ld d,0
        ld a,b
        jp ed_to_page
; --- the grenades over its picture (steps 12-19, test70)
ej12:                           ; grenade 0's cache over its part of the scratch
        ld a,13
        ld (ex_job),a
        xor a
        jr eg_bg
ej13:                           ; grenade 1's; then the cache's part (step 1)
        ld a,1
        ld (ex_job),a
eg_bg:                          ; A = a slot
        call eg_rect
        ret z
        call eg_cache           ; SX, SY: its cache's part
        call eg_scr_d           ; DX, DY: the scratch's
        ld a,0D0h               ; (HMMM)
        jp eg_go
ej14:                           ; grenade 0: the scratch's part into its cache (what is under it now)
        ld a,15
        ld (ex_job),a
        xor a
        jr eg_keep
ej17:
        ld a,18
        ld (ex_job),a
        ld a,1
eg_keep:
        call eg_rect
        ret z
        call eg_cache           ; DX, DY: its cache's part
        ld hl,(cmd_p)
        ld (cmd_p+4),hl
        ld hl,(cmd_p+2)
        ld (cmd_p+6),hl
        call eg_scr             ; SX, SY: the scratch's
        ld (cmd_p),a
        ld (cmd_p+2),hl
        xor a
        ld (cmd_p+1),a
        ld a,0D0h
        jp eg_go
ej15:                           ; grenade 0's picture: its mask (LMMM AND), then its colours (TIMP)
        ld a,16
        ld (ex_job),a
        xor a
        ld bc,00091h
        jr eg_pic
ej16:
        ld a,17
        ld (ex_job),a
        xor a
        ld bc,01098h
        jr eg_pic
ej18:
        ld a,19
        ld (ex_job),a
        ld a,1
        ld bc,00091h
        jr eg_pic
ej19:                           ; (then the scratch onto the page: step 9)
        ld a,9
        ld (ex_job),a
        ld a,1
        ld bc,01098h
eg_pic:                         ; A = a slot, B = 0 (its mask) or 16 (its colours), C = the command: the
        push bc                 ; picture's part within the grenade's part [dx, dx + w): its columns
        call eg_rect            ; [go, go + 16) of the box
        pop bc
        ret z
        ld a,(iy+5)             ; go
        ld e,a
        ld a,(eg_dx)
        sub e                   ; dx - go: the picture's first column in its part (or before it)
        ld d,0                  ; D = the columns skipped at the part's left (go - dx when positive)
        jr nc,egp1
        neg
        ld d,a
        xor a
egp1:
        ld l,a                  ; L = the picture's column at the part's left (or its first)
        ld a,(eg_w)
        sub d                   ; the part's width less the skip
        ret z
        ret c
        ld h,a
        ld a,16
        sub l                   ; the picture's columns from L on
        ret z
        ret c
        cp h
        jr c,egp2
        ld a,h
egp2:
        ld (cmd_p+8),a          ; NX
        ld a,(iy+4)             ; SX = 32 x its picture + B + L, SY = GN_Y + dy
        and 3
        rrca
        rrca
        rrca                    ; (x 32)
        add a,b
        add a,l
        ld (cmd_p),a
        xor a
        ld (cmd_p+1),a
        ld a,(eg_dy)
        ld e,a
        ld d,0
        ld hl,GN_Y
        add hl,de
        ld (cmd_p+2),hl
        push de
        call eg_scr             ; DX, DY: the scratch's part, DX on by the columns skipped (D)
        pop de
        add a,d
        ld (cmd_p+4),a
        ld (cmd_p+6),hl
        xor a
        ld (cmd_p+5),a
        ld a,c
        jr eg_go2               ; (NX set)
eg_go:                          ; A = the command; SX, SY, DX, DY set: NX = eg_w, NY = eg_h
        push af
        ld a,(eg_w)
        ld (cmd_p+8),a
        pop af
eg_go2:
        ld (cmd_p+14),a
        xor a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld a,(eg_h)
        ld (cmd_p+10),a
        ld hl,cmd_p
        jp vdp_cmd_go
eg_cache:                       ; SX, SY: the grenade's cache's part (x GN_CX or GN_CX + GN_BW by slot,
        push iy                 ; + dx; line GN_Y + dy). IY -> the slot
        pop hl
        ld de,gn_s
        or a
        sbc hl,de
        ld a,GN_CX
        jr z,egc1
        ld a,GN_CX+GN_BW
egc1:
        ld hl,eg_dx
        add a,(hl)
        ld (cmd_p),a
        xor a
        ld (cmd_p+1),a
        ld a,(eg_dy)
        ld e,a
        ld d,0
        ld hl,GN_Y
        add hl,de
        ld (cmd_p+2),hl
        ret
eg_scr_d:                       ; DX, DY: the scratch's part
        call eg_scr
        ld (cmd_p+4),a
        ld (cmd_p+6),hl
        xor a
        ld (cmd_p+5),a
        ret
eg_scr:                         ; A = the scratch's part's x (ED_SX + sx), HL = its line (ED_CY + sy)
        ld a,(eg_sy)
        ld e,a
        ld d,0
        ld hl,ED_CY
        add hl,de
        ld a,(eg_sx)
        add a,ED_SX
        ret

eg_rect:                        ; A = a slot: NZ when its grenade's drawn box meets the job's union (x [ux,
        call gn_six             ; ux + uw), its box's lines): eg_* their common part. IY -> the slot
        ld a,(iy+2)
        inc a
        ret z                   ; (none drawn)
        ld a,(ex_uw)
        or a
        ret z
        ld l,(iy+1)
        ld h,(iy+2)
        ld de,WORLD_X0
        add hl,de               ; HL = its box's world left
        ld de,(ex_ux)
        push hl
        or a
        sbc hl,de
        jr c,egr1
        ld a,h                  ; its left at or right of ux: sx = left - ux, dx 0
        or a
        jr nz,egr_no
        ld a,l
        ld hl,ex_uw
        cp (hl)
        jr nc,egr_no
        ld (eg_sx),a
        ld c,a
        ld a,(hl)
        sub c
        cp GN_BW
        jr c,egr0
        ld a,GN_BW
egr0:
        ld (eg_w),a
        xor a
        ld (eg_dx),a
        pop hl
        jr egr_y
egr1:                           ; its left before ux: dx = ux - left, sx 0
        ld a,h
        inc a
        jr nz,egr_no
        ld a,l
        neg
        cp GN_BW
        jr nc,egr_no
        ld (eg_dx),a
        ld c,a
        ld a,GN_BW
        sub c
        ld hl,ex_uw
        cp (hl)
        jr c,egr2
        ld a,(hl)
egr2:
        ld (eg_w),a
        xor a
        ld (eg_sx),a
        pop hl
        jr egr_y
egr_no:
        pop hl
        xor a
        ret
egr_y:                          ; its lines against the box's (ED_TOP, ED_BOX_H)
        ld a,(iy+3)
        sub ED_TOP
        jr c,egr3
        cp ED_BOX_H
        jr nc,egr_no2
        ld (eg_sy),a
        ld c,a
        ld a,ED_BOX_H
        sub c
        cp GN_BH
        jr c,egr4
        ld a,GN_BH
egr4:
        ld (eg_h),a
        xor a
        ld (eg_dy),a
        or 1
        ret
egr3:
        neg
        cp GN_BH
        jr nc,egr_no2
        ld (eg_dy),a
        ld c,a
        ld a,GN_BH
        sub c
        ld (eg_h),a
        xor a
        ld (eg_sy),a
        or 1
        ret
egr_no2:
        xor a
        ret

eg_meet:                        ; HL = a grenade's box's map x, A = its width: NZ while this job is at its
        ld c,a                  ; steps 12-13 (the page's strip read, the grenades not yet out of it) or
        ld a,(ex_job)           ; 14-19, 9, 11 (their caches and pictures from their places, the page
        cp 9                    ; written) and the box meets the union (msx/gren.asm: its job waits). At
        jr z,egm_on             ; 1-8 a grenade's job runs first (its commands come first) and these
        cp 11                   ; steps take its new place; at 2 or 10 the page is not in use
        jr c,egm_no
egm_on:
        ld de,WORLD_X0
        add hl,de
        ld de,(ex_ux)
        or a
        sbc hl,de
        jr c,egm1
        ld a,h
        or a
        jr nz,egm_no
        ld a,(ex_uw)
        cp l
        jr z,egm_no
        jr c,egm_no
        or 1
        ret
egm1:
        ld a,h
        inc a
        jr nz,egm_no
        ld a,l
        neg
        cp c
        jr nc,egm_no
        or 1
        ret
egm_no:
        xor a
        ret

ej_op:                          ; ex_op: TIMP, or (flashing) TNOT first
        ld a,(ex_nfl)
        or a
        ld a,098h
        jr z,ejo1
        ld a,09Ch
ejo1:
        ld (ex_op),a
        ret

ed_page_x:                      ; HL = a world x in the view: A = its x on the shown page, B = the page
        ld de,-WORLD_X0         ; (V9958: the ring, x mod 512; V9938: d_page from d_base)
        add hl,de
        ld a,(is9958)
        or a
        jr z,epx38
        ld a,h
        and 1
        ld b,a
        ld a,l
        ret
epx38:
        ld de,(d_base)
        or a
        sbc hl,de
        ld a,(d_page)
        ld b,a
        ld a,l
        ret

; the commands (cmd_p: SX, SY, DX, DY, NX, NY, CLR, ARG, CMD as R#32-R#46)
ed_hmmm_p2:                     ; HMMM in page 2: D = SX, E = DX, C = NX, HL = SY = DY (ED_BOX_H lines)
        ld (cmd_p+2),hl
        ld (cmd_p+6),hl
        ld a,d
        ld (cmd_p),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld a,e
        ld (cmd_p+4),a
        jr ed_hmmm_go
ed_from_page:                   ; HMMM from the shown page (A = 0, 1), D = SX, E = DX in the scratch, C = NX
        ld (cmd_p+3),a          ; SY high: the page
        ld a,ED_TOP
        ld (cmd_p+2),a
        ld a,d
        ld (cmd_p),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld a,e
        ld (cmd_p+4),a
        ld hl,ED_CY
        ld (cmd_p+6),hl
        jr ed_hmmm_go
ed_to_page:                     ; HMMM to the shown page (A = 0, 1) from page 2: D = SX, E = DX, C = NX
        ld (cmd_p+7),a          ; DY high: the page
        ld a,ED_TOP
        ld (cmd_p+6),a
        ld a,d
        ld (cmd_p),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld a,e
        ld (cmd_p+4),a
        ld hl,ED_CY
        ld (cmd_p+2),hl
ed_hmmm_go:
        ld a,c
        ld (cmd_p+8),a
        xor a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld a,ED_BOX_H
        ld (cmd_p+10),a
        ld a,0D0h               ; HMMM
        ld (cmd_p+14),a
        ld hl,cmd_p
        jp vdp_cmd_go

ed_lmmm_cell:                   ; HL -> a cell (x, y, w, h, dx, dy words), E = dx, D = dy of its place
        ld (ed_anc),de          ; from the feet: LMMM (ex_op) into the scratch at the cell's place,
        ld e,(hl)               ; clipped to the new box's part in view [nbx, nbx + nbw)
        inc hl
        ld d,(hl)
        inc hl
        ld (cmd_p),de           ; SX
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d                  ; SY (from 1024: the free page's line)
        cp 4
        jr c,elm0
        call ed_fpage
        ld d,a
elm0:
        ld (cmd_p+2),de
        ld a,(hl)
        ld (cmd_p+8),a          ; NX (w < 256)
        inc hl
        inc hl
        ld a,(hl)
        ld (cmd_p+10),a         ; NY
        inc hl
        inc hl
        ld a,(hl)               ; its dx from the anchor (a byte: |dx| < 128)
        inc hl
        inc hl
        ld c,(hl)               ; its dy
        ld hl,ed_anc
        add a,(hl)              ; + the place's dx from the feet
        ld b,a                  ; B = its left from the feet
        inc hl
        ld a,c
        add a,(hl)              ; + the place's dy
        sub ED_BOX_DY           ; its line from the box's top
        ld l,a
        ld h,0
        ld de,ED_CY
        add hl,de
        ld (cmd_p+6),hl         ; DY
        ld a,b                  ; its world left: x + B
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(ex_nx)
        add hl,de
        ld de,(ex_nbx)          ; cut on the left: left < nbx
        or a
        sbc hl,de
        jr nc,elc1
        ld a,l                  ; (cut = -HL, less than the cell's width or none drawn)
        neg
        ld c,a
        ld a,(cmd_p+8)
        sub c
        ret c
        ret z
        ld (cmd_p+8),a
        ld a,(cmd_p)            ; SX + cut
        add a,c
        ld (cmd_p),a
        jr nc,elc0
        ld hl,cmd_p+1
        inc (hl)
elc0:
        ld hl,0                 ; (now at nbx)
elc1:
        add hl,de               ; HL = the left drawn (world)
        push hl
        ld de,(ex_ux)           ; DX = left - ux + ED_SX
        or a
        sbc hl,de
        ld a,l
        add a,ED_SX
        ld (cmd_p+4),a
        xor a
        ld (cmd_p+5),a
        pop hl                  ; cut on the right: left + NX > nbx + nbw
        ld a,(cmd_p+8)
        call ed_add_a
        ex de,hl                ; DE = its right
        ld hl,(ex_nbx)
        ld a,(ex_nbw)
        call ed_add_a           ; HL = the box's right
        or a
        sbc hl,de               ; HL = box's right - its right
        jr nc,elc2
        ld a,(cmd_p+8)          ; (past it by -HL)
        add a,l
        ret nc                  ; (none left)
        ret z
        ld (cmd_p+8),a
elc2:
        xor a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld a,(ex_op)            ; LMMM, TIMP (or TNOT, TOR)
        ld (cmd_p+14),a
        ld hl,cmd_p
        jp vdp_cmd_go

        if (ex_cx-tc_slot-27) | (ex_cw-tc_slot-29) | (ex_ux-tc_slot-30) | (ex_uw-tc_slot-32) | (ex_nbw-tc_slot-42) | (ex_dfl-tc_slot-25) | (ex_hp-tc_slot-15)
        error "msx/ed209.asm: msx/omirror.asm's or msx/far16.asm's ED-209 offsets differ"
        endif
