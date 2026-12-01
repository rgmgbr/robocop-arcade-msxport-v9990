; msx/vdp.asm (included by msx/game.asm): the display registers a tick leaves, the cartridge's page
; 2, VDP basics, the tile cache.

show_set:                       ; the tick's display: scroll registers and the sprite set just written
        ld a,(spr_set)
        xor 1
        ld (spr_set),a
        ld bc,0DF3Eh            ; set 0: R#5 DFh (attributes 1EE00h), R#6 3Eh (patterns 1F000h)
        jr z,ss1
        ld bc,0D73Ch            ; set 1: R#5 D7h (1EA00h), R#6 3Ch (1E000h)
ss1:
        ld a,b
        ld (nx_r5),a
        ld a,c
        ld (nx_r6),a
        ld a,(st_flags)         ; (the vertical maps: R#23 = (cam_y - 256 + st_viewy) & 255)
        rrca
        jr nc,ss0
        ld hl,(cam_y)
        ld a,(st_viewy)
        add a,l
        ld hl,shk_y             ; (a hostage killed: the scenery shaken, its sprites' rows the other way:
        add a,(hl)              ; msx/cold_far.asm x_shk_sat, F5's b2)
        ld (nx_r23),a
ss0:
        ld a,(is9958)
        or a
        jr z,ss38
        call v58_regs
        ld a,(vf_on)            ; (b6v) the van's two pages: R#26 32 x the page shown (the camera at 1024: the
        or a                    ; ring's page 0 at R#26 0, page 1 at 32; F8c3: the ring's own coarse dropped, the
        jr z,ss_go              ; crane's camera at 1280 has it 32, and OR-ed it showed page 1 always; the three
        ld a,(d_page)           ; bosses' cameras are multiples of 256: R#27 0)
        rrca
        rrca
        rrca
        if M7_ON                ; (F12b2) the ring's coarse within its page kept: map 7's camera at 259 (R#26 33, its
        ld d,a                  ; other page's 1; R#27 5); 0 at the other bosses' cameras, multiples of 256
        ld a,b
        and 1Fh
        or d
        else
        nop
        endif
        ld b,a
        jr ss_go
ss38:
        call v38_regs
ss_go:
        ld a,b
        ld (nx_a),a
        ld a,c
        ld (nx_b),a
        ld a,1
        ld (show_pending),a
        ret

; --- the cartridge's slot in page 2 (8000h-BFFFh)
page2_rom:
        call RSLREG
        rrca
        rrca
        and 3
        ld c,a
        ld b,0
        ld hl,EXPTBL
        add hl,bc
        ld a,(hl)
        and 080h
        or c
        ld c,a
        inc hl
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        and 00Ch
        or c
        ld h,080h
        jp ENASLT

; --- VDP basics
; (vdp_detect, S#1's ID at the start: msx/cold_far.asm x_vdp_detect, FAR4, since room r2)

wrreg:                          ; B = value, C = register
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: R#15 (the status) and R#19 (the
        ld a,c                  ; line interrupts) only, the rest dropped (the interrupts on after, as below)
        cp 15
        jr z,wrr_v9
        cp 19
        jr z,wrr_v9
        ei
        ret
wrr_v9:
        endif
        di
        ld a,b
        out (VDP_CTRL),a
        ld a,c
        or 080h
        out (VDP_CTRL),a
        ei
        ret

; VDP commands and the V9938's R#18 (VRAM LAB 4 and LAB 5 on the user's MSX2 Hotbit, 2026-11-10;
; docs/PORT_PLAN.md "Real machines"): an R#18 change while a command runs sends some of the
; command's reads and writes to other addresses (test45's dots in the scenery), and a command started
; right after a change can be hit too; with the command stopped first, none (LAB 5: 0 wrong bytes in
; 5,700 stops). So the interrupt routine stops a running command (R#46 = 0) before it changes R#18
; (cmd_stop: the split's strip, the VBL's scroll) and shuts the gate till the VBL's writes are done;
; every command is kept (last_cmd) and starts only with the gate open (vdp_issue); vdp_busy issues a
; stopped one again (the game's commands are copies and fills from areas they do not write: issued
; again, the same result). A block command over about 5 ms of the VDP's work is cut into bands of
; its lines (band_cut; vdp_busy issues the next when one is done), so that each fits between a VBL
; and the next split: one over that would be stopped every frame and never end (LAB 5's first build
; on an LMMM of 240 x 16).
vdp_busy:                       ; A bit 0 = busy (B lost; C, DE, HL kept): the gate shut, a command
        ld a,(cmd_gate)         ; running, or the next band or a stopped command just issued (cmd_lock
        or a                    ; meanwhile: the VBL's cmd_kick keeps off). The interrupts off only for
        ret nz                  ; the read of S#2, as before test46 (longer, the split came up to 160 us
        inc a                   ; late). Once CE reads 0 the interrupt has nothing to stop
        ld (cmd_lock),a
        ld a,(isr_own)          ; Our interrupt routines set R#15 before each status read: R#15 is left
        or a                    ; at 2 and the interrupts are off only for its pair and the read, 59
        ld a,2                  ; T-states with the next instruction (F4b-1: the R#15 = 0 inside made it
        jr z,vb_bios            ; 114, the split's display off waited for it). The BIOS's (IM 1: the
        di                      ; front's start, the set-up) reads S#0 without: R#15 = 0 again first
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)         ; S#2
        ei
        ld b,a
vb_s2:
        bit 0,b
        jr nz,vb_run
        ld a,(cmd_redo)
        or a
        jr nz,vb_again
        ld a,(cmd_left+1)
        ld b,a
        ld a,(cmd_left)
        or b
        jr z,vb_x               ; (A = 0: idle)
        ld a,(bp_req)           ; (a band done, a mover's job asked to run before the next: the build
        or a                    ; parked, F5's b3b)
        jr nz,vb_park
        scf                     ; (the next band: band_next first; from cmd_redo's "or a" no carry)
vb_again:
        push hl                 ; (band_next uses DE and HL: test46's first builds lost them here, with
        push de                 ; the sprites' upload and the motorcycle's feed loop calling this)
        push bc
        call c,band_next
        xor a
        ld (cmd_redo),a
        call vdp_issue
        pop bc
        pop de
        pop hl
        ld b,1
vb_run: xor a
        ld (cmd_lock),a
        ld a,b
        ret
vb_x:   ld (cmd_lock),a
        ret
vb_park:                        ; (docs/F5_DESIGN.md 6.5, F5's b3b) the build's band state put aside (bp_sv),
        push hl                 ; no band left for the queue: the VDP idle for the mover's job, whose end
        push de                 ; puts it back (msx/bikevdp.asm bp_out)
        push bc
        ld hl,last_cmd
        ld de,bp_sv
        ld bc,19
        ldir
        ld (cmd_left),bc        ; (0)
        ld (bp_pk),a            ; (A = bp_req's 1)
        ld a,c
        ld (bp_req),a
        pop bc
        pop de
        pop hl
        xor a
        jr vb_x
vb_bios:                       ; (IM 1, isr_own 0: the BIOS's routine would read S#2 for S#0, never take
        di                      ; the VBL and run again at once, for ever)
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)         ; S#2
        ld b,a
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        ei
        jr vb_s2

vdp_wait:
        call vdp_busy
        rrca
        jr c,vdp_wait
        ret

vdp_cmd:                        ; HL -> 15 bytes for R#32-R#46, after the VDP is idle
        push hl
        call vdp_wait
        pop hl
vdp_cmd_go:                     ; the same, the caller having seen the VDP idle: kept (last_cmd), cut
        ld a,(pv_due)           ; into bands when large, issued (cmd_lock meanwhile). cf2e: the last
        and 010h                ; command, recorded as meeting the lines of the projectiles the VDP draws
        call nz,pv_fix_w        ; (item D), repaired first (msx/pvdp.asm x_pv_fix; HL kept); this one
        ld a,1                  ; recorded so (pv_chk)
        ld (cmd_lock),a
        ld a,(vf_own)           ; (b6w: whose, for msx/pvdp.asm pv_rest once its bands were parked)
        ld (cmd_own),a
        ld de,last_cmd
        ld bc,15
        ldir
        ld a,(pv_due)
        and 098h
        cp 080h
        call z,pv_chk
        call band_cut
        call vdp_issue
        xor a
        ld (cmd_lock),a
        ret
vdp_issue:                      ; last_cmd issued: R#17 with the interrupts off, R#32-R#45 with them on
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: no command
        ret
        endif
        ld hl,last_cmd          ; (the split's interrupt must not wait for them), R#46 only with the gate
        ld a,32                 ; open (else vdp_busy issues it again)
        di
        out (VDP_CTRL),a
        ld a,080h+17
        out (VDP_CTRL),a
        ei
        ld bc,0E00h+VDP_IND
vi_otir:                        ; (the vertical maps' R800 split, msx/isrfar.asm isr8v_rom: an interrupt
        otir                    ; from here to vi_go's OUTI puts R#17 back to 46 - B)
        ld a,(is9958)           ; (the V9958's gate never shuts: its interrupts not held off here, the
        or a                    ; split's display-off came a line late once in 5,500 so)
        jr nz,vi_go
        di
        ld a,(cmd_gate)
        or a
        jr nz,vi_later
vi_go:  outi                    ; R#46: the command starts
        ei
        ret
vi_later:
        ld a,1
        ld (cmd_redo),a
        ei
        ret

pv_chk:                         ; (cf2e, vdp_cmd_go) last_cmd, the command as asked, onto a shown page (0-1)
        ld a,(vf_own)           ; or from one (not page to page: a build's copies carry the pictures), its
        or a                    ; page lines meeting [pv_ly0, pv_ly1): recorded for x_pv_fix (pv_due bit 4,
        ret nz                  ; pv_dy0 its DY: band_cut and band_next move the rest). b6v: none of the van's
        ld a,(pv_ly1)           ; (vf_own: its job draws the hidden page and the projectiles there itself)
        or a
        ret z
        ld a,(last_cmd+14)
        and 0F0h
        cp 0C0h                 ; (HMMV, LMMV: a fill; HMMM, LMMM: a copy; no other kind)
        jr z,pck_w
        cp 080h
        jr z,pck_w
        cp 0D0h
        jr z,pck_c
        cp 090h
        ret nz
pck_c:
        ld a,(last_cmd+3)       ; (the source's page)
        cp 2
        jr nc,pck_w
        ld a,(last_cmd+7)
        cp 2
        ret c                   ; (page to page)
        ld a,(last_cmd+2)       ; (a read: its source's lines)
        jr pck_l
pck_w:
        ld a,(last_cmd+7)
        cp 2
        ret nc                  ; (off the shown pages)
        ld a,(last_cmd+6)
pck_l:                          ; A = its first page line (DIY: its last): [A - NY + 1, A + 1) or [A, A + NY)
        ld hl,(last_cmd+10)
        ld c,a
        ld a,h
        or a
        jr nz,pck_r             ; (256 lines or more: they meet)
        ld a,(last_cmd+13)
        and 8
        ld a,c
        jr z,pck1
        sub l
        inc a                   ; (DIY: its first line)
        jr nc,pck1
        xor a                   ; (from line 0: the page above wraps to 255; boxes lie in 34-233)
pck1:
        ld c,a
        ld hl,pv_ly1
        ld a,(hl)               ; (cf2g: FFh, the boxes to the page's end: msx/pvdp.asm pv_span)
        inc a
        ld a,c
        jr z,pck2
        cp (hl)
        ret nc                  ; (it starts past the boxes' end)
pck2:
        ld a,(last_cmd+10)      ; its end, past it (over 255: they meet)
        add a,c
        jr c,pck_r
        dec hl
        cp (hl)
        ret c                   ; (it ends before the boxes' first line)
        ret z
pck_r:
        ld hl,(last_cmd+6)
        ld (pv_dy0),hl
        ld hl,pv_due
        set 4,(hl)
        ret

band_cut:                       ; V9938: last_cmd, a block command (HMMV, HMMM: bytes, about 6 us each;
        ld hl,0                 ; LMMV, LMMM: pixels, about 9 us) over about 5 ms: NY cut to a band of
        ld (cmd_left),hl        ; cmd_bh lines (band_fast/band_slow by NX), cmd_left the lines after it.
        ld a,0FFh               ; (b6w: a command not cut keeps no band height of an earlier one, which
        ld (cmd_bh),a           ; cmd_kick's band_grow cut it by when the split stopped it)
        ld a,(is9958)           ; The V9958 never changes R#18 (its scroll is R#26/R#27): no stops, no
        or a                    ; bands (cut, its motorcycle's one copy into the shown ring took longer
        ret nz                  ; and a VBL showed it half done: test46's first build)
        ld a,(last_cmd+14)
        and 0F0h
        ld c,0
        cp 0C0h
        jr z,bc_nx
        cp 0D0h
        jr z,bc_nx
        inc c                   ; (LMMV, LMMM: half as many lines)
        cp 080h
        jr z,bc_nx
        cp 090h
        ret nz                  ; (no other kind is cut)
bc_nx:  ld a,(last_cmd+9)       ; NX / 16 (256: the last row)
        rrca
        ld a,(last_cmd+8)
        jr nc,bc1
        ld a,0F0h
bc1:    rrca
        rrca
        rrca
        rrca
        and 00Fh
        ld e,a
        ld d,0
        ld hl,band_fast
        add hl,de
        ld e,(hl)
        dec c
        jr nz,bc2
        srl e
bc2:    ld a,e
        ld (cmd_bh),a
        ld hl,(last_cmd+10)     ; NY
        or a
        sbc hl,de
        ret c                   ; (no larger than a band)
        ret z
        ld (cmd_left),hl
        ld (last_cmd+10),de     ; the first band
        ret
band_next:                      ; last_cmd: the next band: SY, DY on by the last band's NY (back with
        ld de,(last_cmd+10)     ; ARG's DIY; cmd_kick's bands may be grown), NY cmd_bh or what is left
        ld a,(last_cmd+13)
        and 008h
        jr z,bn1
        ld hl,0
        or a
        sbc hl,de
        ex de,hl
bn1:    ld hl,(last_cmd+2)
        add hl,de
        ld (last_cmd+2),hl
        ld hl,(last_cmd+6)
        add hl,de
        ld (last_cmd+6),hl
        ld hl,(cmd_left)
        ld a,(cmd_bh)
        ld e,a
        ld d,0
        or a
        sbc hl,de
        jr nc,bn2
        add hl,de               ; (the last band: what is left)
        ex de,hl
        ld hl,0
bn2:    ld (cmd_left),hl
        ld (last_cmd+10),de
        ret
band_fast:  db 100,50,33,25,20,16,14,12,11,10,9,8,7,7,6,6   ; (by NX / 16: 800 bytes or less, 800
                                ; pixels for LMMV, LMMM; 400 and 1,600 held the tick more often: test46)

cmd_kick:                       ; (the VBL, its writes done: msx/isr.asm) a stopped command or the next
        ld a,(cmd_lock)         ; band issued from the interrupt, so that the VDP works through the
        or a                    ; music's time (test46's first build left it idle till the main program
        ret nz                  ; came back: on the Hotbit a page build took a second); not while the
        ld a,(cmd_redo)         ; main program is at the queue (A, BC, DE, HL lost; R#15 left 2)
        or a
        jr nz,ck_redo
        ld hl,(cmd_left)
        ld a,h
        or l
        ret z
        ld a,2                  ; (the next band only with the VDP idle)
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        rrca
        ret c
        call band_next
ck_redo:                        ; (or a band the split stopped, again) HMMM, HMMV with the next band's
        call band_grow          ; lines too
        xor a
        ld (cmd_redo),a
        jp vdp_issue

band_grow:                      ; (cmd_kick) last_cmd stopped: an HMMx band of cmd_bh lines takes the next
        ld a,(last_cmd+14)      ; band's too (cmd_left less them: the VBL's issue has about 15 ms before
        and 0E0h                ; the split); one over cmd_bh (a grown band stopped again) goes back to
        cp 0C0h                 ; cmd_bh, the rest into cmd_left, so that a band always ends; a last band
        jr z,bgr0               ; under cmd_bh as it is. (b6w) While map 2's van has two pages (vf_on), LMMx
        cp 080h                 ; bands too: theirs are half as many lines, so two take an HMMx band's time (the
        ret nz                  ; van's LMMx bands, about 3 ms each on the Expert, waited for the next poll
        ld a,(vf_on)            ; between them)
        or a
        ret z
bgr0:
        ld a,(cmd_bh)
        ld e,a
        ld d,0
        ld hl,(last_cmd+10)
        or a
        sbc hl,de
        ret c
        jr z,bg_grow
        ex de,hl                ; (DE = NY - cmd_bh, HL = cmd_bh)
        ld (last_cmd+10),hl
        ld hl,(cmd_left)
        add hl,de
        ld (cmd_left),hl
        ret
bg_grow:
        ld hl,(cmd_left)        ; (DE = cmd_bh)
        ld a,h
        or l
        ret z
        sbc hl,de
        jr nc,bg1
        add hl,de               ; (less than a band left: all of it)
        ex de,hl
        ld hl,0
bg1:    ld (cmd_left),hl
        ld hl,(last_cmd+10)
        add hl,de
        ld (last_cmd+10),hl
        ret

cmd_stopg:                      ; (the V9938 split's gap, msx/isrfar.asm) a turn more, then cmd_stop
        ld b,1
csg1:   djnz csg1
cmd_stop:                       ; (the interrupt routine, V9938: R#18 about to change) the gate shut till
        ld a,1                  ; the VBL's writes are done; a running command stopped (R#46 = 0: none
        ld (cmd_gate),a         ; runs, nothing happens) for vdp_busy to issue again. The same time
        ld a,2                  ; whatever S#2 says: it is the split's gap (msx/isrfar.asm). R#15 left
        out (VDP_CTRL),a        ; at 2: every reader of a status register sets it first (A, F, HL lost)
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)         ; S#2: CE
        and 1
        ld hl,cmd_redo
        or (hl)
        ld (hl),a
        xor a
        out (VDP_CTRL),a
        ld a,080h+46
        out (VDP_CTRL),a        ; STOP
        ret
cmd_stop_end:                   ; (cmd_stopg-cmd_stop_end: msx/isrfar.asm copies it after the split's routine)

; Unrolled OUTIs (robocop2's outi32): 18 T-states a byte with the M1 wait, against OTIR's 23, still
; within the V9938's VRAM slot (robocop2 measured it with openMSX's too_fast_vram_access, none lost on
; the Expert; tools/openmsx_game.tcl rg_too_fast counts them here). C = the port, HL -> the bytes.
; outi_b: B bytes (1-255) through a jump into the chain's tail.
outi_b:                         ; (DE kept; over 64 bytes, 64 at a time through outi64 first: the
        ld a,b                  ; attribute table's 4 x 32 + 1 = 129 takes two)
        cp 65
        jr c,oib0
        sub 64
        ld b,a
        push bc
        call outi64
        pop bc
        jr outi_b
oib0:
        push de
        push hl
        ld a,64
        sub b
        ld l,a
        ld h,0
        add hl,hl               ; 2 bytes an OUTI
        ld de,outi64
        add hl,de               ; HL = the entry
        pop de                  ; DE = the bytes
        ex de,hl
        ex (sp),hl              ; (sp) = the bytes, HL = the caller's DE
        ex de,hl                ; DE = the caller's DE, HL = the entry
        ex (sp),hl              ; HL = the bytes, (sp) = the entry
        ret                     ; into the chain; its RET goes back to the caller
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: each OUTI's HL, B and Z
                                ; kept in its 2 bytes (outi_b enters the chain by its size)
outi64:
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
outi32:
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
outi16:
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        inc hl
        dec b
        else
outi64:
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
outi32:
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
outi16:
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        endif
        ret

vram_at:                        ; A = A16-A14, HL = A13-A0: VRAM writes from there (interrupts off)
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: no VRAM address
        ret
        else
        out (VDP_CTRL),a
        ld a,08Eh
        out (VDP_CTRL),a
        ld a,l
        out (VDP_CTRL),a
        ld a,h
        and 03Fh
        or 040h
        out (VDP_CTRL),a
        ret
        endif                   ; (D1) the MSX2 path above is dead in the V9990 edition: assembled out (room)
vram_ati:                       ; vram_at with the interrupts on, before and after: off only for each of
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: no VRAM address
        ret
        else
        di                      ; its port 99h pairs, R#14 and the address (no interrupt routine touches
        out (VDP_CTRL),a        ; either), 47 and 51 T-states. The callers' "di / call vram_at / ei" held
        ld a,08Eh               ; the split's interrupt up to 148 (F4b-1: its display off past line 200's
        out (VDP_CTRL),a        ; latch, line 200 shown for a frame, once in 2,400-7,500 frames)
        ei
        ld a,h                  ; (cf2i: the address's high byte made first, the second pair's interrupts
        and 03Fh                ; off 51 T-states with the RET, 61 before)
        or 040h
        push af
        ld a,l
        di
        out (VDP_CTRL),a
        pop af
        out (VDP_CTRL),a
        ei
        ret
        endif                   ; (D1) the MSX2 path above is dead in the V9990 edition: assembled out (room)

; (screen_init: msx/scrinit_far.asm, in the far bank: the fixed code's room)
; (cmd_tile0: msx/gameinit_far.asm, in the far bank FAR2 since F1, docs/FULL_PORT_PLAN.md)

; (map_load: msx/gameinit_far.asm, in the far bank FAR2 since F1, docs/FULL_PORT_PLAN.md)

