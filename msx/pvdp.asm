; msx/pvdp.asm (included by msx/far4.asm, run from FAR4 at A000h): item D of characters first (cf2d,
; docs/CHARACTERS_FIRST.md, the user's decisions of 2026-11-15: no projectile is ever lost, no enemy pair cut
; for one). A shot of his or an enemy's bullet that finds no room as a sprite (cf2's tier 3: no room for its
; pixels' lines, or no entry left in the table's 32) is drawn into the play field by the VDP for the rest of
; its life, as the grenade is (msx/gren.asm), in the colours of its sprite.
;
; Each projectile has a slot (his shots 0-2, the bullets 3-8: pv_slot, msx/ram.inc) holding its last place:
; where the VDP drew it (bit 15 of its x), or where its sprite stood in the last picture. At a picture
; (x_pv_pic, robo_sprites' end, before show_set) a projectile left out of the table for the first time
; becomes the VDP's (pv_sh, pv_eb) and, when its sprite stood in the picture shown, the VDP draws it there
; at once, under that sprite: the new table, without it, is shown at the next VBL, so no picture shows it
; twice or not at all. After the picture's VBL (x_pv_run, from feed_step) one job moves every VDP projectile
; to its place in that picture: the boxes that change are taken in groups (their old and new boxes'
; unions meeting), each group composed in the scratch (the page under its union, each old box's
; background from its cache, each new box's background into its cache, each picture LMMM TIMP from its
; 4-bpp copy: the projectiles' colours hold no entry 0) and copied once onto the V9938's page being built
; and the page shown (the V9958's ring, split at its page edge: gn_copy). Its commands go one after
; another, the Z80 waiting on the VDP (a few ms). It runs while no other VDP object's job is half done
; over the place (ed_job, ex_job: theirs share gn_copy's state; a field object's job over a group: that
; group waits), on the V9938 between two bands of a page build (vdp_busy's park, F5_DESIGN 6.5): the page
; being built gets the new picture where its bands are made, its bands to come copy it from the page shown.
; Every map (cf2g): its VRAM below; on the vertical maps a job's lines are a frame's (PVF_RF), its copies cut at the
; ring's page line 255.

; VRAM (cf2g, the same places in every map; page 3, lines of 128 bytes): the field atlas's upload (fo_init, lines
; 768-863) leaves x 146-255 of 808-838, x 184-255 of 800-807 and x 236-255 of 768-799 out of its frames (the
; atlas's table, the same in every map's atlas); the grenades' pictures and two caches lie at x 0-163 of 840-855
; (GN_Y, GN_CX, msx/bikevdp.asm vm_ocache); the field caches and scratch at x 0-215 of 864-927 (FC_Y: maps 1, 3-7)
; or, in map 2, the second atlas at 856-926 (FLD8_Y: its frames at x 0-235 to line 887, 0-183 to 895, 0-145
; after); the explosion and the grenades' scratch at 928-959, the sprite tables at 960-1007, the vertical maps'
; HUD strip at 1012-1023 (HUD_Y3). The pictures: pv_ktab; the caches: pv_ctab
PV_SX:     equ 164              ; the scratch: x 164-255, lines 808-839 (pv_hold: two rows of five 18-px places)
PV_SY:     equ 808
PV_SW:     equ 92
PV_SH:     equ 32
PV_KINDS:  equ 14               ; his shots' kinds 0-4, the bullets' 5-12, the spark 13 (SPR_SHOTS' records)
PV_BW:     equ 18               ; a box: its picture's 16 px at either x parity, copied by bytes
PV_HK:     equ 5                ; (cf2g) a held group's members at most (pv_hold; more: pv_bigm)
PV_RY:     equ 6                ; (cf2g) the vertical maps' frame: the view at its lines PV_WY to PV_WY + PLAY_H - 1
PV_WY:     equ VIEW_Y-PV_RY
ed_job:    equ ED_PH+6          ; (msx/ed209.asm's: the one VDP job of the grenades, the explosion, the mover)

; the job's frame on the stack (IX): its own bytes, then its items (PVI bytes each: the slot (bit 7 done,
; bit 6 a member of the group being composed, bit 5 stood), the old box's lines (0: none drawn), map x (word,
; even) and first page line; the new box's lines (0: none), its picture's map x (word), the box's first line,
; the picture's first row with pixels, its kind)
PVF_N:     equ 0                ; the items
PVF_SW:    equ 1                ; FFh: the picture's job; else the slot switched in
PVF_CH:    equ 2                ; the group grew
PVF_OLD:   equ 3                ; 1: the group's old boxes left out (restored apart)
PVF_VDP:   equ 4                ; 1: the VDP is the job's (the build parked if it was under way)
PVF_G:     equ 5                ; the group's union: x0 (word), x1 (word, past its right), y0, y1 (past it)
PVF_T:     equ 11               ; an item's union (the same layout)
PVF_SI:    equ 17               ; FFh: the group's members composed together; else the one slot composed
PVF_AX:    equ 18               ; (cf2f: under 128, the frame's IX + d reach)
PVF_AY:    equ PVF_AX+2         ; (cf2f, pv_hold) two boxes, A and B: map x (word), first line, lines, their place
PVF_AH:    equ PVF_AX+3         ; in the scratch (x from PV_SX); their shared part: its x in each (OA, OB), width,
PVF_AR:    equ PVF_AX+4         ; first line in each (YA, YB), lines (N2); the members (M0, M1: their items) and
PVF_BX:    equ PVF_AX+5         ; their count (K)
PVF_BY:    equ PVF_AX+7
PVF_BH:    equ PVF_AX+8
PVF_BR:    equ PVF_AX+9
PVF_OA:    equ PVF_AX+10
PVF_OB:    equ PVF_AX+11
PVF_W:     equ PVF_AX+12
PVF_YA:    equ PVF_AX+13
PVF_YB:    equ PVF_AX+14
PVF_N2:    equ PVF_AX+15
PVF_M0:    equ PVF_AX+16        ; (cf2g: PV_HK members, a word each)
PVF_K:     equ PVF_AX+26
PVF_AQ:    equ PVF_AX+27        ; (cf2g) A's and B's places' row in the scratch: 0 (R_N) or 16 (R_O)
PVF_BQ:    equ PVF_AX+28
PVF_RF:    equ PVF_AX+29        ; (cf2g) the job's frame: its lines are the page's less this (0 in the maps of one
PVF_OD:    equ PVF_AX+30        ;   page; the vertical maps' r19_adj + PV_RY); (cf2g, phd_out) the old boxes copied
PVF_IT:    equ PVF_AX+31        ; the items
PVI:       equ 17               ; (cf2h: bytes 11-16 the item's union of its two boxes, pv_un's PVF_T: pg0)
PVF_GC:    equ PVF_IT+PVI*PV_N  ; (cf2e) gn_copy's state as the job found it (GNR+23 to GNR+35: gn_part, GN_ANY,
PVF:       equ PVF_GC+13        ;   gn_rr, gc_*): another object's job may be half done, the job runs between

                                ;   its commands (its rectangle repaired by x_pv_fix where they meet)

; --- the map's start: x_pv_init (no projectile the VDP's; D on), in msx/sprinit_far.asm (FAR7 since b6v: the
; start-up code left FAR4 to give D room)

; --- (cf2g) the pictures, after the field's atlas (x_game_init: fo_init's upload covers lines 768-863): each
; kind's rows with pixels, 4 bpp, in its colour rows' colours, at its place (pv_ktab); IY kept
x_pv_pics:
        push iy
        ld a,(spr_hb)
        call map8
        ld hl,08000h+SPR_SHOTS
        ld c,0
pvi2:
        push hl
        call pvi_kind
        pop hl
        ld de,48
        add hl,de
        inc c
        ld a,c
        cp PV_KINDS
        jr c,pvi2
        pop iy
        ret

pvi_kind:                       ; HL -> a kind's record (its pattern's left half, right half, colour rows),
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: no picture into VRAM
        ret
        endif
        push bc                 ; C = the kind: its rows with pixels into VRAM (BC kept)
        push hl
        pop iy
        ld a,c
        call pv_kp              ; HL -> its entry: its first row, its rows, its x, its row 0's line - 768
        ld b,(hl)               ; (B: the row)
        inc hl
        ld a,(hl)
        add a,b
        ld c,a                  ; (C: past its last)
        inc hl
        ld a,(hl)
        rrca
        ld e,a                  ; (E: its x / 2)
        inc hl
        ld d,(hl)               ; (D: its row 0's line - 768)
pvk1:
        push bc
        push de
        ld a,b                  ; 18000h + 128 (line - 768) + x / 2: A16-A14 6
        add a,d
        srl a
        ld h,a
        ld a,0
        rra
        or e
        ld l,a
        ld a,6
        call vram_ati
        push iy
        pop hl
        ld e,b
        ld d,0
        add hl,de
        ld b,(hl)               ; the row's left half
        ld de,16
        add hl,de
        ld e,(hl)               ; its right half (D 0)
        ld a,l
        add a,16
        ld l,a
        jr nc,pvk2
        inc h
pvk2:
        ld a,(hl)
        and 15
        ld c,a                  ; its colour
        ld d,b                  ; DE: its 16 pixels, the leftmost in bit 15
        ld b,8
pvk3:
        xor a
        sla e
        rl d
        jr nc,pvk4
        ld a,c
        add a,a
        add a,a
        add a,a
        add a,a
pvk4:
        sla e
        rl d
        jr nc,pvk5
        or c
pvk5:
        out (VDP_DATA),a
        djnz pvk3
        pop de
        pop bc
        inc b
        ld a,b
        cp c
        jr c,pvk1
        pop bc
        ret

; --- a picture (robo_sprites, the table and its colour rows written, before show_set): each sprite's place
; kept (its plane x, its first row's line, its kind; pv_sb the plane's left edge); a projectile left out for
; the first time the VDP's, drawn at once at its sprite's place when it had one; the job due
x_pv_pic:
        ld hl,pv_due
        ld a,(hl)
        rla
        ret nc                  ; (D off)
        res 1,(hl)              ; (PV_FLAGS: this picture's)
        res 2,(hl)
        and 2
        jr z,pvp_q
pv_late:                        ; (the last picture's job never ran: its projectiles stood; the lab's count)
        set 1,(hl)
pvp_q:
        push de
        ld hl,(pv_sh)           ; (cf2h: L pv_sh, H pv_eb as they were; the bits set below are the switch-ins)
        push hl
        ld hl,sh_tab            ; his shots (sh_tab's rows: y, x, pattern, kind)
        ld iy,pv_slot
        ld bc,NSHOTS*256+1      ; (C: the shot's bit)
pps1:
        ld a,(pv_sh)
        and c
        jr nz,pps9              ; (the VDP's: the job's)
        ld a,(hl)
        call cp_hide
        jr z,pps_n              ; (off the plane)
        inc hl
        ld d,(hl)               ; (its plane x)
        inc hl
        inc hl
        ld e,(hl)               ; (its kind)
        dec hl
        dec hl
        dec hl
        bit 7,e
        jr z,pps_k
        ld a,e                  ; (b4f) weapon 2's two sprites: kinds 15 and 14 where D holds their pictures
        call pv_w2kd            ; (map 2), else left out as before
        jr c,pps_n
        ld e,a
pps_k:
        ld a,(shot_hid)
        and c
        jr nz,pps_v             ; (left out: the VDP's from now)
        ld (iy+0),d
        ld (iy+1),0
        ld a,(hl)
        inc a
        ld (iy+2),a
        ld (iy+3),e
        jr pps9
pps_n:
        ld (iy+3),0FFh
        jr pps9
pps_v:
        ld a,(pv_sh)
        or c
        ld (pv_sh),a
pps9:
        ld de,4
        add hl,de
        add iy,de
        sla c
        djnz pps1
        ld ix,eb_tab            ; the bullets
        ld bc,EB_NV*256+1
ppb1:
        ld a,(ix+13)
        rrca
        jr nc,ppb_n             ; (none on the plane)
        push bc
        call eb_kind            ; (its kind, kept for the job in +13 bits 3-6: eb_place clears them)
        pop bc
        ld e,a
        add a,a
        add a,a
        add a,a
        or (ix+13)
        ld (ix+13),a
        ld a,(pv_eb)
        and c
        jr nz,ppb9
        bit 1,(ix+13)
        jr nz,ppb_v
        ld a,(ix+15)
        ld (iy+0),a
        ld a,(ix+13)
        rlca
        and 1                   ; (EC: its x 32 to the left)
        ld (iy+1),a
        ld a,(ix+14)
        inc a
        ld (iy+2),a
        ld (iy+3),e
        jr ppb9
ppb_n:
        ld a,(pv_eb)
        and c
        jr nz,ppb9
        ld (iy+3),0FFh
        jr ppb9
ppb_v:
        ld a,(pv_eb)
        or c
        ld (pv_eb),a
ppb9:
        ld de,EB_LEN
        add ix,de
        ld de,4
        add iy,de
        sla c
        djnz ppb1
        pop hl                  ; (cf2h) E, D: the switch-ins (pv_sh's bits set now, pv_eb's), one job for all,
        ld a,l                  ; before pv_sb moves to the new plane (their places are the picture shown's)
        cpl
        ld e,a
        ld a,(pv_sh)
        and e
        ld e,a
        ld a,h
        cpl
        ld d,a
        ld a,(pv_eb)
        and d
        ld d,a
        or e
        call nz,pv_swin
        ld hl,(spr_base)        ; (the places' plane)
        ld (pv_sb),hl
        ld hl,pv_due
        set 0,(hl)
        pop de
        ret

pv_swin:                        ; E, D = the projectiles left out for the first time (his shots', the bullets' bits):
        push de                 ; (cf2h) one job draws each whose sprite stood in the picture shown there, before
        ld hl,pv_slot+3         ; the new table is shown, under that sprite (the build parked, the Z80 waiting for
        ld bc,NSHOTS*256+4      ; it: a band at most); cf2g ran a job for each. None when no sprite stood there
psv1:                           ; (its place's kind FFh)
        srl e
        jr nc,psv2
        ld a,(hl)
        inc a
        jr nz,psv_go
psv2:
        ld a,l
        add a,c
        ld l,a
        jr nc,psv3
        inc h
psv3:
        djnz psv1
        ld a,d
        or a
        jr z,psv9
        ld e,d
        ld d,0
        ld b,EB_NV
        jr psv1
psv9:
        pop de
        ret
psv_go:
        pop de
        call pv_free
        jr nz,pv_gap
        push de
        call pv_fixd
        pop de
        ld b,0FEh
        call pv_job
pvsw9:
        ret
pv_gap:                         ; (another object's job half done: it shows from the job after the VBL; the
        ld hl,pv_due            ; lab's count: a breakpoint here)
        set 2,(hl)
        ret

; --- the picture's job (feed_step, pv_due bit 0): after its VBL, no other object's job half done
x_pv_run:
        ld a,(show_pending)
        or a
        ret nz                  ; (its table not shown yet)
        ld a,(pv_sh)
        ld hl,pv_eb
        or (hl)
        jr z,pvr9               ; (none the VDP's: no job)
        call pv_free
        ret nz
        call pv_gnhalf          ; (F10d6) nor while a grenade's union is half copied
        ret nz
        call pv_fixd
pv_go:                          ; (the lab's count of jobs: a breakpoint here)
        ld b,0FFh
        call pv_job
pvr9:
        ld hl,pv_due
        res 0,(hl)
        ret

pv_fixd:                        ; (cf2e) a repair due (pv_due bit 4): the command's bands done, then x_pv_fix,
        ld a,(pv_due)           ; before the job puts its frame on the stack (BC, HL, IY kept)
        and 010h
        ret z
        push bc
        push hl
        push iy
        call vdp_wait
        call x_pv_fix
        pop iy
        pop hl
        pop bc
        ret

pv_free:                        ; Z: the job may run (cf2e: always; cf2d's waited while another VDP object's
        xor a                   ; job was half done. Now the job runs between that job's commands, gn_copy's
        ret                     ; state kept in its frame, and x_pv_fix repairs what their commands meet)

pv_gnhalf:                      ; (F10d6) NZ while a grenade's job has copied its union onto the page being built
        ld a,(ed_job)           ; and not yet onto the page shown (ed_job 38: gj37 made, gj38 due; msx/gren.asm).
        cp 38                   ; A group's union is read from the page shown, which still holds the grenade's
        jr nz,pgh0              ; old picture there; its copy put that onto the page being built, over the
        ld a,(vf_on)            ; grenade's new union (the Expert's stray in map 5's fight, t764-t804, 3 x 6 px
        or a                    ; at x 177-179). The picture's job waits for gj38, the next ED feed (pv_due bit 0
        ret nz                  ; kept). The V9958 makes no copy onto a page being built, save while map 2's van
        ld a,(is9958)           ; has its two pages (gn_copy). A switch-in (psv_go) does not wait: pv_gap would
        or a                    ; leave its projectile out of a picture
        jr nz,pgh0
        inc a
        ret
pgh0:
        xor a
        ret

pv_vdp:                         ; the VDP for the job: a page build's bands under way parked at the end of
        ld (ix+PVF_VDP),1       ; this one (vdp_busy, F5_DESIGN 6.5), the Z80 waiting for it; and idle (cf2e:
        ld a,(is9958)           ; not a command whose repair is due, nor one parked already: their bands go on)
        or a                    ; (b6w) map 2's van's bands too (vf_on): b6v let D wait for all of them, the Z80
        jr nz,pvv1              ; idle up to the van's whole command (its restore 13 bands)
        ld a,(pv_due)
        and 010h
        jr nz,pvv1
        ld a,(bp_pk)
        or a
        jr nz,pvv1
        ld a,(bp_in)            ; (F12c35) nor while a mover's job runs inside the build (bp_in): the build waits for
        or a                    ; it, its bands parked or done, so bands under way are the job's own command. Parked,
        jr nz,pvv1              ; pv_unpark left them for the job's end (bp_out), after its next steps: map 2's
                                ; motorcycle's step 50 (the scratch into its cache, 25 + 39 lines) ran after its
                                ; slabs and took the picture into the cache, a 34 x 39 ghost (the Expert, d0168 on)
        ld a,(cmd_left)
        ld hl,cmd_left+1
        or (hl)
        jr z,pvv1
        ld a,1
        ld (bp_req),a
pvv1:
        call vdp_busy
        rrca
        jr c,pvv1
        ld (bp_req),a           ; (b6c: A = 0, vdp_busy's idle) the request served: the build's bands parked, or
        ret                     ; done on their own. Left set, it parked the next band state vdp_busy met as the
                                ; build's: D's own command that the VBL stopped (cmd_stop) and cmd_kick cut into
                                ; bands, then pv_rest recorded it and x_pv_fix redid its copy from the scratch,
                                ; the projectile drawn, into the box's cache: a picture left standing (c_m3)

pv_unpark:                      ; the job's end: the build's bands back when parked for it (never left parked:
        ld hl,(cmd_left)        ; feed_step would draw its column's cells before them); not the mover's (bp_in).
        ld a,h                  ; (b6c) D's own bands first (a command the VBL stopped goes on as bands: cmd_kick's
        or l                    ; band_grow): done inside the job, so that no park takes them for a build's (the
        call nz,vdp_wait        ; next job's pv_vdp, a mover's request) and no repair copies the scratch again
        xor a
        ld (bp_req),a
        ld a,(bp_in)
        or a
        ret nz
        ld hl,bp_pk
        or (hl)
        ret z
        ld (hl),0
        call vdp_wait           ; (the job's last command done: the band state is the build's again)
        ld hl,bp_sv
        ld de,last_cmd
        ld bc,19
        ldir
        ld (ix+PVF_CH),1        ; (cf2f: its bands to come checked against the boxes drawn now, pv_rest)
        jp vdp_busy             ; (idle, cmd_left nonzero: its next band issued)

pv_rest:                        ; (cf2f, case 1) a command parked across the job was not recorded (no box on
        ld a,(cmd_own)          ; (b6w: but never map 2's van's: its last step draws the projectiles over its
        or a                    ; rectangle itself; recorded, the repair took its restore's clean background
        ret nz                  ; into the caches of the boxes on the page shown: holes in the van after D)
        ld a,(pv_due)           ; its lines when it was issued), but its bands to come may meet a box the job
        and 010h                ; drew since (a switch-in, a move): a read would take the projectile into its
        ret nz                  ; copy (ED-209's scratch, then its cache: a ghost), a write would cover it and
        ld a,1                  ; leave its cache stale (ED-209's pixels lost where it is restored). Its lines
        ld (cmd_lock),a         ; from the band under way (or the band done, when the gate kept the next) to
        ld hl,(last_cmd+10)     ; its end checked as vdp_cmd_go checks a command (pv_chk, NY + cmd_left for
        push hl                 ; the moment; the VBL's cmd_kick keeps off meanwhile): x_pv_fix repairs once
        ld de,(cmd_left)        ; it is done. The band done again is harmless: the repair repeats what the
        add hl,de               ; page and the caches already hold there
        ld (last_cmd+10),hl
        call pv_chk
        pop hl
        ld (last_cmd+10),hl
        xor a
        ld (cmd_lock),a
        ret

pv_swm:                         ; (cf2h) B = a slot: NZ when the job switches it in (its bit in PVF_G, PVF_G+1;
        push hl                 ; BC, DE, HL kept)
        call pv_flp
        pop hl
        push de
        ld e,a
        ld a,b
        cp NSHOTS
        ld a,(ix+PVF_G)
        jr c,psw1
        ld a,(ix+PVF_G+1)
psw1:
        and e
        pop de
        ret
pv_isvp:                        ; B = a slot: NZ when its projectile is the VDP's (C, DE, HL kept)
        push hl
        call pv_flp
        and (hl)
        pop hl
        ret
pv_clrvp:
        push hl
        call pv_flp
        cpl
        and (hl)
        ld (hl),a
        pop hl
        ret
pv_flp:                         ; B = a slot: HL -> pv_sh or pv_eb, A = its bit
        ld hl,pv_sh
        ld a,b
        cp NSHOTS
        jr c,pvf1
        inc hl
        sub NSHOTS
pvf1:
        push hl
        ld hl,pv_bits
        add a,l
        ld l,a
        jr nc,pvf2
        inc h
pvf2:
        ld a,(hl)
        pop hl
        ret
pv_bits:   db 1,2,4,8,16,32,64,128
pv_cache:                       ; A = a slot: E = its cache's x, D = its line - 768 (page 3; HL, BC kept)
        cp 8
        jr c,pvc1
        ld de,128*256+146       ; (slot 8 in map 2: x 146, line 896; its second atlas holds x 216-235 to 887)
        ld a,(ms_set)           ; (F10d4) map 2's layout only (msx/far4.asm x_map_set: its field caches in page 2, ms_set
        and 2                   ; bit 1). fld8_b is FL28_BANK on every map 2-7; on maps 3-7 x 146-163 of 896-911 is field
        ret nz                  ; cache 4's (FC_Y): map 5's slot-8 boxes wrote their backgrounds into its gunman's cache
        ld a,8
pvc1:
        push hl
        add a,a
        ld e,a
        ld d,0
        ld hl,pv_ctab
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop hl
        ret
pv_ctab:                        ; (cf2g) by slot: its cache's x, its line - 768 (18 x 16, page 3, no other
        db 236,0                ; object's place on any map: x 236-253 of 768-799 and of 856-887, x 216-251 of
        db 236,16               ; 888-919, slot 8 x 216-233 of 856-871 or in map 2 x 146-163 of 896-911)
        db 236,88
        db 236,104
        db 216,120
        db 234,120
        db 216,136
        db 234,136
        db 216,88
pv_kr:                          ; A = a kind: D = its first row with pixels, E = its rows (HL, BC kept)
        push hl
        call pv_kp
        ld d,(hl)
        inc hl
        ld e,(hl)
        pop hl
        ret
pv_kxy:                         ; A = a kind: L = its picture's x, H = its row 0's line - 768 (BC, DE kept)
        call pv_kp
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
pv_kp:                          ; A = a kind: HL -> its pv_ktab entry (BC, DE kept)
        push de
        cp 14
        jr c,pkp1
        xor 1                   ; (b4f) 15, 14: weapon 2's sprites 1 and 2, the pictures of the aim pv_w2k
        ld e,a                  ; holds (msx/pvw2.inc: entry 14 + 2 aim + sprite - 1)
        ld a,(pv_w2k)
        add a,a
        add a,e
pkp1:
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,pv_ktab
        add hl,de
        pop de
        ret
pv_ktab:                        ; (cf2g) by kind: its first row with pixels, its rows (as pj_pix finds them in the
        db 7,3,146,62           ; patterns), its picture's x, its row 0's line - 768: the rows packed into page 3's
        db 7,3,164,76           ; parts free on every map (x 146-161 of 808-839, x 184-247 of 800-806, x 164-227
        db 0,16,146,40          ; of 840-853). The shots' patterns are stage 1's in every map's set (tools/mkrom.py
        db 3,11,164,69          ; checks it), so the rows are the same everywhere
        db 3,11,180,69
        db 6,3,180,77
        db 6,3,196,77
        db 3,7,184,29
        db 3,7,200,29
        db 6,7,216,26
        db 6,7,232,26
        db 1,11,196,71
        db 4,11,212,68
        db 1,13,146,55
        include "pvw2.inc"      ; (b4f) kinds 14-23: weapon 2's pictures (pv_kp)
        include "pvw3.inc"      ; (F7d, tools/msxw3.py) entries 24-33: weapon 3's (pv_w2k 5-9), map 4's

pv_w2kd:                        ; (b4f) A = a shot row's kind, weapon 2's 80h or 90h: A = 15 or 14, NC; C when
        and 010h                ; this map holds no picture of weapon 2's for D (pv_w2k FFh: left out). Sprite
        xor 010h                ; 2 is kind 14: its up picture's 16 rows as kind 15 would make pv_slot's byte
        rrca                    ; FFh, none
        rrca
        rrca
        rrca
        add a,14
        push hl
        ld hl,pv_w2k
        bit 7,(hl)
        jr nz,pwk_no
        ld hl,w2_k              ; (F7d) weapon 3's up-right and up-left (w2_k 8, 9): their sprite 1's picture has
        bit 3,(hl)              ; 16 rows, kind 14's; their sprite 2 kind 15 (tools/msxw3.py pvw3.inc)
        jr z,pwk_ok
        xor 1
pwk_ok:
        pop hl
        or a
        ret
pwk_no:
        pop hl
        scf
        ret

; --- the job: B = FFh the picture's (every projectile the VDP's), else the slot switched in (at its sprite's
; place). Its items: each projectile whose box changes (an item's slot byte: bits 0-3 the slot, 4 gone, 5
; stood, 6 a member of the group being composed, 7 done)
pv_job:
        ld hl,pv_w2k            ; (b4f) weapon 2's pictures this job draws: its shot's aim (msx/solids.asm w2_k,
        bit 7,(hl)              ; this picture's), kept for x_pv_fix and checkframe until the next job
        jr nz,pvj0
        ld a,(w2_k)
        ld (hl),a
pvj0:
        ld hl,-PVF
        add hl,sp
        ld sp,hl
        push hl
        pop ix
        ld (ix+PVF_G),e         ; (cf2h: a switch-in job's slots, B FEh; PVF_G is free till the first group)
        ld (ix+PVF_G+1),d
        push bc                 ; (B: the job's kind)
        ld de,PVF_GC            ; (gn_copy's state kept: another job may be half done)
        add hl,de
        ex de,hl
        ld hl,GNR+23
        ld bc,13
        ldir
        pop bc
        ld hl,pv_due            ; (D's own commands from here: vdp_cmd_go records none)
        set 3,(hl)
        xor a
        ld (ix+PVF_N),a
        ld (ix+PVF_VDP),a
        ld (ix+PVF_OLD),a
        ld (ix+PVF_SW),b
        ld (ix+PVF_SI),0FFh
        ld a,(st_flags)         ; (cf2g) the job's frame (PVF_RF): 0 in the maps of one page; on the vertical maps
        rrca                    ; the view's first page line (cur_r23, the picture shown) less PV_WY: the job's
        ld a,0                  ; boxes, old and new, lie within 15 lines of the view (pv_box) and the camera moves
        jr nc,pjf1              ; 6 lines a tick, so none passes the frame's line 255
        ld a,(r19_adj)
        add a,PV_RY
pjf1:
        ld (ix+PVF_RF),a
        push ix
        pop iy
        ld de,PVF_IT
        add iy,de               ; (IY -> the next item)
        ld a,(ix+PVF_SW)
        cp 0FFh
        jr z,pj0
        ld b,0                  ; (cf2h) the switch-ins (PVF_G: his shots' bits, PVF_G+1 the bullets'), each an
        ld hl,pv_slot           ; item at its sprite's place when it had one; (cf2f) every other projectile the VDP
pjw2:                           ; drew an item that does not change: a group its box meets takes it in (its
        call pv_swm             ; background back, its cache taken again, its picture over: no cache ever holds
        jr z,pjw4               ; another's picture)
        inc hl
        inc hl
        inc hl
        ld a,(hl)               ; (no sprite there: none)
        dec hl
        dec hl
        dec hl
        inc a
        jr z,pjw3
        call pv_isw
        jr pjw5
pjw4:
        call pv_isvp
        jr z,pjw3
        call pv_istay
pjw5:
        jr z,pjw3
        inc (ix+PVF_N)
        call pv_inext
pjw3:
        inc hl
        inc hl
        inc hl
        inc hl
        inc b
        ld a,b
        cp PV_N
        jr c,pjw2
        jr pg0
pj0:
        ld a,(pv_eb)            ; the VDP's projectiles: bits 0-2 his shots, 3-8 the bullets (DE: the mask)
        ld e,a
        ld a,(pv_sh)
        ld d,0
        ld b,3
pj0a:
        sla e
        rl d
        djnz pj0a
        or e
        ld e,a                  ; (DE: the mask)
        ld hl,pv_slot
        ld b,0
pj1:
        srl d
        rr e
        jr nc,pj9
        push de
        call pv_ijob            ; (NZ: an item)
        jr z,pj8
        ld de,PVI
        add iy,de
        inc (ix+PVF_N)
pj8:
        pop de
pj9:
        ld a,d
        or e
        jr z,pg0
        inc hl
        inc hl
        inc hl
        inc hl
        inc b
        jr pj1
pg0:                            ; (cf2h) each item's union once (pv_un, its bytes 11-16): the groups below meet
        call pv_items           ; and grow by them (pv_meet_g, pv_grow: cf2g made each again for every pair)
        ld a,b
        or a
        jr z,pg1
pg0a:
        push bc
        call pv_un
        push iy
        pop hl
        ld de,11
        add hl,de
        ex de,hl                ; (DE -> its union)
        push ix
        pop hl
        ld bc,PVF_T
        add hl,bc
        ld bc,6
        ldir
        call pv_inext
        pop bc
        djnz pg0a
pg1:                            ; a group: the first item not done, then each whose union meets the group's
        call pv_items
        ld a,b
        or a
        jr z,pj_slots
pg2:
        ld a,(iy+0)             ; (cf2f: neither done nor unchanged, bit 5: an unchanged one never starts a group)
        and 0A0h
        jr z,pg3
        call pv_inext
        djnz pg2
        jr pj_slots
pg3:
        set 6,(iy+0)
        call pv_un
        call pv_tg
        ld a,(ix+PVF_N)         ; (a lone item: its group)
        dec a
        jr z,pg4b
pg4:
        ld (ix+PVF_CH),0
        call pv_items
pg5:
        push bc
        ld a,(iy+0)
        and 0C0h
        jr nz,pg6
        call pv_meet_g          ; (cf2h: its union made once, pg0)
        jr nc,pg6
        set 6,(iy+0)
        call pv_grow
        ld (ix+PVF_CH),1
pg6:
        call pv_inext
        pop bc
        djnz pg5
        ld a,(ix+PVF_CH)
        or a
        jr nz,pg4
pg4b:
        call pv_group
        call pv_items           ; (its members done)
pg7:
        bit 6,(iy+0)
        jr z,pg8
        res 6,(iy+0)
        set 7,(iy+0)
pg8:
        call pv_inext
        djnz pg7
        jr pg1
pj_slots:                       ; the places: each item's new box drawn (or none; one gone is no longer the
        call pv_items           ; VDP's), a group that stood keeps its places
        ld a,b
        or a
        jr z,pj_end
pjs1:
        push bc
        bit 5,(iy+0)
        jr nz,pjs3
        ld a,(iy+0)
        and 15
        ld b,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,pv_slot
        add hl,de
        ld a,(iy+5)
        or a
        jr z,pjs2
        ld a,(iy+6)
        ld (hl),a
        inc hl
        ld a,(iy+7)
        or 080h
        ld (hl),a
        inc hl
        ld a,(iy+8)
        add a,(ix+PVF_RF)       ; (cf2g: the page's line)
        ld (hl),a
        inc hl
        ld a,(iy+5)
        dec a
        add a,a
        add a,a
        add a,a
        add a,a
        or (iy+10)
        ld (hl),a
        jr pjs3
pjs2:
        inc hl
        inc hl
        inc hl
        ld (hl),0FFh
        bit 4,(iy+0)
        call nz,pv_clrvp
pjs3:
        call pv_inext
        pop bc
        djnz pjs1
pj_end:
        ld a,(cmd_redo)         ; (cf2i) the job's last command kept by the gate (the split shut it after the
        or (ix+PVF_VDP)         ; command before: msx/vdp.asm vi_later) issued and done before the job ends,
        call nz,vdp_wait        ; not by the next VBL's cmd_kick a picture later (a box across page line 255
                                ; torn: its part from line 0 a frame late, lab 97's poked bullet on map 2).
                                ; (FIX37) And whenever the job took the VDP (PVF_VDP), its last command done too:
                                ; left running, the main program went on to the next picture's show_set and its
                                ; VBL came with the union's copy onto the page shown half done (on the V9938 the
                                ; VBL stopped it and cmd_kick issued it again from its first line), so the picture
                                ; applied lacked the box's last rows: the bullet's leading rows, or all of it
                                ; (mapa 8's fight on the Expert, r8's d2288-d4944; the HB-F1XDJ's diagonal shots)
        ld (ix+PVF_CH),0        ; (cf2f: 1 once pv_unpark put a command's bands back)
        ld a,(ix+PVF_VDP)
        or a
        call nz,pv_unpark       ; (gn_copy's state back: the commands are issued, the VDP needs none of it)
        push ix
        pop hl
        ld de,PVF_GC
        add hl,de
        ld de,GNR+23
        ld bc,13
        ldir
        call pv_span
        ld hl,pv_due
        res 3,(hl)
        ld a,(ix+PVF_CH)
        or a
        call nz,pv_rest         ; (after pv_span: the boxes as drawn now)
        ld hl,PVF
        add hl,sp
        ld sp,hl
        ret

pv_span:                        ; pv_ly0, pv_ly1: the page lines of every box drawn (pv_ly1 0: none), the
        ld hl,pv_slot+2         ; filter of vdp_cmd_go's record (msx/vdp.asm pv_chk)
        ld bc,PV_N*256+0FFh     ; (C: the least first line, E: the most end)
        ld e,0
psp1:
        dec hl
        bit 7,(hl)
        inc hl
        jr z,psp2
        inc hl
        ld a,(hl)
        dec hl
        inc a
        jr z,psp2
        dec a
        rrca
        rrca
        rrca
        rrca
        and 15
        inc a
        add a,(hl)              ; (its end, past it)
        jr c,psp_w              ; (cf2g: at 256 or past it, the vertical maps' ring)
        cp e
        jr c,psp3
        ld e,a
psp3:
        ld a,(hl)
        cp c
        jr nc,psp2
        ld c,a
psp2:
        inc hl
        inc hl
        inc hl
        inc hl
        djnz psp1
        ld a,c
        ld (pv_ly0),a
        ld a,e
        ld (pv_ly1),a
        ret
psp_w:                          ; (pv_ly1 FFh: to the page's end, msx/vdp.asm pv_chk; past 255 the box goes on
        ld e,0FFh               ; from line 0)
        jr z,psp3
        ld c,0
        jr psp2

pv_items:                       ; IY -> the first item, B = the items
        push ix
        pop iy
        ld de,PVF_IT
        add iy,de
        ld b,(ix+PVF_N)
        ret
pv_inext:                       ; IY -> the next item (DE spent)
        ld de,PVI
        add iy,de
        ret

pv_isw:                         ; B = the slot switched in, HL -> its place (a sprite's), IY -> its item: none
        ld (iy+0),b             ; drawn, its new box there (NZ: an item); B, HL kept
        ld (iy+1),0
        push hl
        push bc
        ld e,(hl)
        inc hl
        ld a,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        ld d,0
        ld hl,(pv_sb)
        add hl,de
        rrca
        jr nc,pis1
        ld de,-32
        add hl,de
pis1:
        ld e,b
        call pv_box
        pop bc
        pop hl
        ld a,(iy+5)
        or a
        ret

pv_ijob:                        ; B = a slot of the VDP's, HL -> its place, IY -> an item: its box drawn and its
        ld (iy+0),b             ; box now; NZ when they differ (an item); a projectile gone with none drawn
        ld (iy+1),0             ; no longer the VDP's (Z); B, HL kept
        push hl
        inc hl
        bit 7,(hl)
        jr z,pij1
        inc hl
        inc hl
        ld a,(hl)
        inc a
        jr z,pij1
        dec a
        rrca
        rrca
        rrca
        rrca
        and 15
        inc a
        ld (iy+1),a             ; (its lines)
        dec hl
        ld a,(hl)
        sub (ix+PVF_RF)         ; (cf2g: the job's frame)
        ld (iy+4),a
        dec hl
        ld a,(hl)
        and 07Fh
        ld (iy+3),a
        dec hl
        ld a,(hl)
        and 0FEh
        ld (iy+2),a
pij1:
        push bc
        call pv_now
        ld (iy+5),0
        or a
        jr nz,pij2
        set 4,(iy+0)            ; (gone)
pij2:
        cp 2
        call z,pv_box
        pop bc
        pop hl
        ld a,(iy+1)
        or (iy+5)
        jr nz,pij3
        bit 4,(iy+0)
        call nz,pv_clrvp
        xor a
        ret
pij3:
        ld a,(iy+1)
        or a
        jr z,pij_y
        ld a,(iy+5)
        or a
        jr z,pij_y
        push hl
        ld a,(hl)
        cp (iy+6)
        jr nz,pij_n
        inc hl
        ld a,(hl)
        and 07Fh
        cp (iy+7)
        jr nz,pij_n
        inc hl
        ld a,(iy+8)
        add a,(ix+PVF_RF)
        cp (hl)
        jr nz,pij_n
        inc hl
        ld a,(iy+5)
        dec a
        add a,a
        add a,a
        add a,a
        add a,a
        or (iy+10)
        cp (hl)
pij_n:
        pop hl
        ret nz
        set 5,(iy+0)            ; (cf2f, case 1: unchanged, still an item, bit 5: a group its box meets takes it
        or 1                    ; in; cf2e's left it out, so a group drawn over it took its picture into a cache,
        ret                     ; and its own restore later erased the other's: map 1's ghosts at ED-209)
pij_y:
        or 1
        ret

pv_istay:                       ; (cf2f) B = a slot, HL -> its place, IY -> an item: when the VDP drew it, an
        ld (iy+0),b             ; item that does not change (bit 5), its new box its old one; NZ then (B, C, HL
        ld (iy+1),0             ; kept)
        push hl
        push bc
        inc hl
        bit 7,(hl)
        jr z,pst_n
        inc hl
        inc hl
        ld a,(hl)
        inc a
        jr z,pst_n
        dec a
        ld c,a                  ; (its lines - 1, its kind)
        and 15
        ld (iy+10),a
        call pv_kr              ; D = the first row with pixels, E = the rows
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 15
        inc a
        ld (iy+1),a
        ld (iy+5),a
        ld c,a
        dec hl
        ld a,(hl)
        sub (ix+PVF_RF)         ; (cf2g: the job's frame)
        ld (iy+4),a
        ld (iy+8),a
        cp VIEW_Y               ; (a box cut at the view's top shows its picture's last rows: maps 1 and 5)
        jr nz,pvt1
        ld a,e
        sub c
        jr c,pvt1
        add a,d
        ld d,a
pvt1:
        ld (iy+9),d
        dec hl
        ld a,(hl)
        and 07Fh
        ld (iy+3),a
        ld (iy+7),a
        dec hl
        ld a,(hl)
        ld (iy+6),a
        and 0FEh
        ld (iy+2),a
        set 5,(iy+0)
        pop bc
        pop hl
        or 1
        ret
pst_n:
        pop bc
        pop hl
        xor a
        ret

pv_now:                         ; B = a slot: its projectile in this picture (the table's rows, kept till the
        ld a,b                  ; next): A = 0 none (free, the VDP's grenade), 1 off the sprite plane (weapon
        cp NSHOTS               ; 2's where D holds no picture of it), 2 on it: HL = its picture's map x, C = its
        jr nc,pn_eb             ; first row's line, E = its kind
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,shots
        add hl,de
        ld a,(hl)
        inc a
        ld c,a                  ; (b4f: C 0, the slot free: its row holds a projectile only as weapon 2's second
        ld a,b                  ; sprite, kind 90h, msx/solids.asm x_sd_w2d)
        add a,a
        add a,a
        ld e,a
        ld hl,sh_tab
        add hl,de
        inc c
        dec c
        jr nz,pn_s1
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        dec hl
        dec hl
        dec hl
        cp 090h
        ld a,0
        ret nz
pn_s1:
        ld a,(hl)
        call cp_hide
        ld a,1
        ret z
        ld c,(hl)
        inc c
        inc hl
        ld e,(hl)
        inc hl
        inc hl
        ld a,(hl)
        bit 7,a
        jr z,pn_k
        call pv_w2kd            ; (b4f: weapon 2's, kinds 15 and 14; none where D holds no picture of it: off)
        jr nc,pn_k
        ld a,1
        ret
pn_k:
        ld hl,(spr_base)
        add hl,de
        ld e,a
        ld a,2
        ret
pn_eb:
        sub NSHOTS
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,eb_tab
        add hl,de
        ld a,(hl)
        or a
        ret z
        cp GR_FLY               ; (a grenade in flight or rolling: the VDP's own, msx/gren.asm)
        jr c,pne1
        cp GR_ROLL+19
        jr nc,pne1
        ld de,12
        add hl,de
        ld a,(hl)
        or a
        ret z
        dec hl
        dec hl
        jr pne2
pne1:
        ld de,10
        add hl,de
pne2:
        inc hl
        inc hl
        inc hl                  ; (+13)
        ld a,(hl)
        rrca
        ld a,1
        ret nc
        ld a,(hl)
        inc hl
        ld c,(hl)
        inc c
        inc hl
        ld e,(hl)
        ld d,0
        ld hl,(spr_base)
        add hl,de
        bit 7,a
        jr z,pne3
        ld de,-32
        add hl,de
pne3:
        rrca
        rrca
        rrca
        and 15
        ld e,a
        ld a,2
        ret

pv_box:                         ; IY -> an item; HL = the picture's map x, C = its first row's line, E = its
        ld (iy+5),0             ; kind: the item's new box where it may be drawn (the play field's lines; the
        ld (iy+6),l             ; V9958's drawn columns; some of it on the V9938's page), else none (lines 0)
        ld (iy+7),h
        ld (iy+10),e
        bit 7,h
        ret nz                  ; (left of the map)
        ld a,e
        call pv_kr              ; D = the first row with pixels, E = the rows
        ld (iy+9),d
        ld a,c                  ; (cf2g) the job's frame's line
        sub (ix+PVF_RF)
        ld c,a
        ld a,(st_flags)
        rrca
        jp c,pbx_v
        ld a,c                  ; the box's first line in 16 bits (a row's line 240-255: above line 0)
        ld l,a
        ld h,0
        cp 240
        jr c,pbx1
        dec h
pbx1:
        ld a,d
        add a,l
        ld l,a
        jr nc,pbx2
        inc h
pbx2:
        ld a,h
        or a
        jr nz,pbx_up
        ld a,l
        cp VIEW_Y
        jr nc,pbx3
pbx_up:                         ; (its lines above the view cut off)
        ld a,VIEW_Y
        sub l
        cp e
        ret nc
        ld b,a
        add a,(iy+9)
        ld (iy+9),a
        ld a,e
        sub b
        ld e,a
        ld l,VIEW_Y
pbx3:
        ld a,l
        cp VIEW_Y+PLAY_H
        ret nc
        add a,e
        jr c,pbx4
        cp VIEW_Y+PLAY_H+1
        jr c,pbx5
pbx4:
        ld a,VIEW_Y+PLAY_H
        sub l
        ld e,a
pbx5:
        ld (iy+8),l
        ld a,(is9958)
        or a
        jr z,pbx38
        ld a,(iy+6)             ; V9958: its box's columns within the ring's drawn ones, the column being
        and 0FEh                ; drawn not among them
        ld l,a
        ld h,(iy+7)
        call pv_col
        ld c,a
        ld a,(col_lo)
        cp c
        jr z,pbx6
        ret nc
pbx6:
        ld a,l
        add a,PV_BW-1
        ld l,a
        jr nc,pbx7
        inc h
pbx7:
        call pv_col
        ld b,a
        ld a,(col_hi)
        cp b
        ret c
        ld a,(cj_row)
        cp CJ_END
        jr nc,pbx_ok
        ld a,(cj_col)
        cp c
        jr c,pbx_ok
        dec a
        cp b
        jr nc,pbx_ok
        ret
pbx38:
        ld a,(iy+6)             ; V9938: some of it on the page shown (gn_copy cuts the rest)
        and 0FEh
        ld l,a
        ld h,(iy+7)
        ld bc,PV_BW
        add hl,bc
        ld bc,(d_base)
        or a
        sbc hl,bc
        ret c
        ret z
        ld a,h
        or a
        jr z,pbx_ok
        dec a
        ret nz
        ld a,l
        cp PV_BW
        ret nc
pbx_ok:
        ld (iy+5),e
        ret
pbx_v:                          ; (cf2g) the vertical maps: the whole box when it meets the view (the frame's lines
        ld a,c                  ; PV_WY to PV_WY + PLAY_H - 1). Its lines past the view lie within 15 of it, in the
        add a,d                 ; rows drawn beside the view's (dr0-dr1, docs/FULL_PORT_PLAN.md F4), and no box is
        ret c                   ; cut, so its rows are its picture's
        ld l,a
        cp PV_WY+PLAY_H
        ret nc
        add a,e
        cp PV_WY+1
        ret c
        jp pbx5
pv_col:                         ; HL = a map x: A = its column (HL kept)
        push hl
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        srl h
        rra
        pop hl
        ret

pv_un:                          ; IY -> an item: its union of the box drawn and the new one (PVF_T)
        ld (ix+PVF_T+0),0FFh    ; (empty: x0 7FFFh, x1 0, y0 FFh, y1 0)
        ld (ix+PVF_T+1),07Fh
        ld (ix+PVF_T+2),0
        ld (ix+PVF_T+3),0
        ld (ix+PVF_T+4),0FFh
        ld (ix+PVF_T+5),0
        ld a,(iy+1)
        or a
        jr z,pun1
        ld e,a
        ld l,(iy+2)
        ld h,(iy+3)
        ld c,(iy+4)
        call pun_add
pun1:
        ld a,(iy+5)
        or a
        ret z
        ld e,a
        ld l,(iy+6)
        ld h,(iy+7)
        ld c,(iy+8)
pun_add:                        ; HL = a picture's map x, C = its box's first line, E = its lines: into PVF_T
        res 0,l
        ld a,(ix+PVF_T+0)
        sub l
        ld a,(ix+PVF_T+1)
        sbc a,h
        jr c,pua1
        ld (ix+PVF_T+0),l
        ld (ix+PVF_T+1),h
pua1:
        ld a,l
        add a,PV_BW
        ld l,a
        jr nc,pua2
        inc h
pua2:
        ld a,(ix+PVF_T+2)
        sub l
        ld a,(ix+PVF_T+3)
        sbc a,h
        jr nc,pua3
        ld (ix+PVF_T+2),l
        ld (ix+PVF_T+3),h
pua3:
        ld a,c
        cp (ix+PVF_T+4)
        jr nc,pua4
        ld (ix+PVF_T+4),a
pua4:
        add a,e
        cp (ix+PVF_T+5)
        ret c
        ld (ix+PVF_T+5),a
        ret
pv_tg:                          ; G := T
        ld b,6
        push ix
        pop hl
        ld de,PVF_T
        add hl,de
        push ix
        pop de
        ex de,hl
        push bc
        ld bc,PVF_G
        add hl,bc
        pop bc
        ex de,hl
ptg1:
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        djnz ptg1
        ret
pv_meet_g:                      ; C when IY's union (cf2h: its bytes 11-16, pg0) meets G
        ld l,(iy+11)
        ld h,(iy+12)
        ld e,(ix+PVF_G+2)
        ld d,(ix+PVF_G+3)
        or a
        sbc hl,de
        ret nc
        ld l,(ix+PVF_G+0)
        ld h,(ix+PVF_G+1)
        ld e,(iy+13)
        ld d,(iy+14)
        or a
        sbc hl,de
        ret nc
        ld a,(iy+15)
        cp (ix+PVF_G+5)
        ret nc
        ld a,(ix+PVF_G+4)
        cp (iy+16)
        ret
pv_grow:                        ; G := G and IY's union (cf2h: its bytes 11-16)
        ld l,(iy+11)
        ld h,(iy+12)
        ld e,(ix+PVF_G+0)
        ld d,(ix+PVF_G+1)
        or a
        sbc hl,de
        jr nc,pgr1
        add hl,de
        ld (ix+PVF_G+0),l
        ld (ix+PVF_G+1),h
pgr1:
        ld l,(iy+13)
        ld h,(iy+14)
        ld e,(ix+PVF_G+2)
        ld d,(ix+PVF_G+3)
        or a
        sbc hl,de
        jr c,pgr2
        add hl,de
        ld (ix+PVF_G+2),l
        ld (ix+PVF_G+3),h
pgr2:
        ld a,(iy+15)
        cp (ix+PVF_G+4)
        jr nc,pgr3
        ld (ix+PVF_G+4),a
pgr3:
        ld a,(iy+16)
        cp (ix+PVF_G+5)
        ret c
        ld (ix+PVF_G+5),a
        ret

; --- a group (PVF_G, the items with bit 6): composed in the scratch and copied once when its union fits
; there; past the scratch
; (a fast projectile: its old and new boxes far apart): its old boxes restored from their caches, then each
; new box composed alone (the lab's counts: breakpoints at pv_stand, pv_big)
pv_group:                       ; (cf2e: no group waits for a field object's job: x_pv_fix repairs where
pgp0:                           ; their commands meet)
        ld l,(ix+PVF_G+2)
        ld h,(ix+PVF_G+3)
        ld e,(ix+PVF_G+0)
        ld d,(ix+PVF_G+1)
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,pv_big
        ld a,l
        cp PV_SW+1
        jr nc,pv_big
        ld a,(ix+PVF_G+5)
        sub (ix+PVF_G+4)
        cp PV_SH+1
        jr nc,pv_big
        jp pv_comp
pv_big:
        ld a,(ix+PVF_VDP)
        or a
        call z,pv_vdp
        call pv_items           ; (cf2f, item 2) its members: up to PV_HK (pv_hold, cf2g), or more
        ld c,0
pbm1:
        bit 6,(iy+0)
        jr z,pbm2
        ld a,c
        cp PV_HK
        jr nc,pbm3
        push iy                 ; (its item into PVF_M0 + 2 m)
        pop de
        push ix
        pop hl
        add a,a
        add a,PVF_M0
        add a,l
        ld l,a
        jr nc,pbm4
        inc h
pbm4:
        ld (hl),e
        inc hl
        ld (hl),d
pbm3:
        inc c
pbm2:
        call pv_inext
        djnz pbm1
        ld (ix+PVF_K),c
        ld a,c
        cp PV_HK+1              ; (cf2g: up to PV_HK held)
        jp c,pv_hold
pv_bigm:                        ; (more: the lab's count) after a VBL, each old box restored, each new box's
        call pv_sync            ; background taken into its cache from the page, then each picture drawn in
        call pv_items           ; the slots' order: no cache ever holds another's picture
pbg1:
        push bc
        bit 6,(iy+0)
        jr z,pbg2
        ld a,(iy+1)
        or a
        jr z,pbg2
        ld (gc_h),a
        ld a,(iy+0)
        and 15
        call pv_cache
        ld a,e
        ld (gc_ox),a
        ld l,d
        ld h,3
        ld (gc_oy),hl
        ld l,(iy+2)
        ld h,(iy+3)
        ld (gc_x),hl
        ld a,(iy+4)
        ld (gc_y),a
        ld a,PV_BW
        ld (gc_w),a
        call pv_topages
pbg2:
        call pv_inext
        pop bc
        djnz pbg1
        call pv_items           ; (cf2f) each new box's background, from the page shown, into its cache
pbc1:
        push bc
        bit 6,(iy+0)
        jr z,pbc2
        ld a,(iy+5)
        or a
        jr z,pbc2
        ld (gc_h),a
        ld a,(iy+0)
        and 15
        call pv_cache
        ld a,e
        ld (gc_ox),a
        ld l,d
        ld h,3
        ld (gc_oy),hl
        ld l,(iy+6)
        ld h,(iy+7)
        res 0,l
        ld (gc_x),hl
        ld a,(iy+8)
        ld (gc_y),a
        ld a,PV_BW
        ld (gc_w),a
        ld a,1
        ld (gc_dir),a
        xor a
        ld (gc_pg),a
        call pv_gcopy
        call pv_beyond
pbc2:
        call pv_inext
        pop bc
        djnz pbc1
        ld (ix+PVF_OLD),2       ; then each new box alone, its picture over the page as it is now
        call pv_items
pbg3:
        push bc
        push iy
        bit 6,(iy+0)
        jr z,pbg4
        ld a,(iy+5)
        or a
        jr z,pbg4
        ld a,(iy+0)
        and 15
        ld (ix+PVF_SI),a
        ld (ix+PVF_T+0),0FFh
        ld (ix+PVF_T+1),07Fh
        ld (ix+PVF_T+2),0
        ld (ix+PVF_T+3),0
        ld (ix+PVF_T+4),0FFh
        ld (ix+PVF_T+5),0
        ld e,(iy+5)
        ld l,(iy+6)
        ld h,(iy+7)
        ld c,(iy+8)
        call pun_add
        call pv_tg
        call pv_comp
pbg4:
        pop iy
        call pv_inext
        pop bc
        djnz pbg3
        ld (ix+PVF_OLD),0
        ld (ix+PVF_SI),0FFh
        ret

pv_sync:                        ; (cf2f) the VDP idle, then the next VBL's interrupt done: the copies that follow
        call vdp_wait           ; start in the blanking (the play field's lines not shown till its end)
        ld hl,vbl_count
        ld a,(hl)
psy1:
        cp (hl)
        jr z,psy1
psy9:                           ; (the lab's probe: the time here and at pon9)
        ret

; --- (cf2f, item 2) a big group of one or two projectiles (their old and new boxes past the scratch): each
; old box's background held in the scratch (x PV_SX + 36 + 18 m), each new box composed in it (x PV_SX + 18 m:
; the page under it, the old boxes' backgrounds over the parts they share with it, into its cache, then every
; member's picture over it in the slots' order), all onto the page being built, then after a VBL all onto the
; page shown, back to back, the old boxes first: no picture shows a projectile missing or twice (cf2e restored
; the old boxes, then composed the new ones: a VBL between them 15-36 times a replay on the V9938)
pv_hold:
        ld c,0                  ; C = m: each old box's background into its place in the scratch
phd1:
        call phd_m
        ld a,(iy+1)
        or a
        jr z,phd2
        push bc
        ld a,c
        call phd_rx
        add a,PV_SX
        ld e,a                  ; (DX, DY: its place R_O m, the scratch's second row)
        ld d,PV_SY-768+16
        push de
        ld a,(iy+0)
        and 15
        call pv_cache
        ex de,hl                ; (SX, SY: its cache)
        pop de
        ld b,(iy+1)
        ld c,PV_BW
        ld a,0D0h
        call pv_p3
        pop bc
phd2:
        call phd_nx
        jr c,phd1
        ld c,0                  ; each new box: the page under it, the old boxes' parts over it
phd3:
        call phd_m
        ld a,(iy+5)
        or a
        jr z,phd6
        call pv_rn_b            ; (B: this new box, at R_N m)
        ld (ix+PVF_BR),a
        call pv_rb_gc
        ld a,1
        ld (gc_dir),a
        xor a
        ld (gc_pg),a
        push bc                 ; (gn_copy spends C, the member's number)
        call pv_gcopy
        call pv_beyond
        ld c,0
phd4:
        call phd_m
        ld a,(iy+1)
        or a
        jr z,phd5
        call pv_ro_a            ; (A: member j's old box, at R_O j)
        call pv_isect
        jr nc,phd5
        call pv_bgpart
phd5:
        call phd_nx
        jr c,phd4
        pop bc
phd6:
        call phd_nx
        jr c,phd3
        ld c,0                  ; each new box's background into its cache
phd7:
        call phd_m
        ld a,(iy+5)
        or a
        jr z,phd8
        push bc
        ld a,c
        call phd_rx
        add a,PV_SX
        ld l,a                  ; (SX, SY: its place R_N m)
        ld h,PV_SY-768
        push hl
        ld a,(iy+0)
        and 15
        call pv_cache           ; (DX, DY: its cache)
        pop hl
        ld b,(iy+5)
        ld c,PV_BW
        ld a,0D0h
        call pv_p3
        pop bc
phd8:
        call phd_nx
        jr c,phd7
        ld c,0                  ; every member's picture over each new box, in the slots' order
phd9:
        call phd_m
        ld a,(iy+5)
        or a
        jr z,phd12
        call pv_rn_b
        ld (ix+PVF_BR),a
        push bc
        ld c,0
phd10:
        call phd_m
        ld a,(iy+5)
        or a
        jr z,phd11
        call pv_rn_a
        call pv_isect
        jr nc,phd11
        call pv_picpart
phd11:
        call phd_nx
        jr c,phd10
        pop bc
phd12:
        call phd_nx
        jr c,phd9
        ld a,1                  ; the page being built (gn_copy: none but the V9938's, its copy made), then
        call phd_out            ; after a VBL the page shown
        call pv_sync
        xor a
        call phd_out
        call vdp_wait
pon9:                           ; (the lab's probe: the copies done)
        ret
phd_out:                        ; A = gc_pg: (cf2g) member by member, every old box its new box meets (its own
        ld (gc_pg),a            ; first), then the new box, so that no projectile is missing longer than its own
        xor a                   ; copies while the beam runs down the frame (cf2f copied every old box, then every
        ld (gc_dir),a           ; new one: three or more members ran into the display); then the old boxes left
        ld (ix+PVF_OD),a        ; (a gone member's)
        ld c,a
pho1:
        call phd_m
        ld a,(iy+5)
        or a
        jr z,pho5
        ld b,0
pho2:
        call pho_old
        inc b
        ld a,b
        cp (ix+PVF_K)
        jr c,pho2
        call phd_m
        call pv_rn_b
        ld (ix+PVF_BR),a
        call pv_rb_gc
        push bc
        call pv_gcopy
        pop bc
pho5:
        call phd_nx
        jr c,pho1
        ld c,0
pho6:
        ld b,c
        call pho_old
        call phd_nx
        jr c,pho6
        ret
pho_old:                        ; (cf2g) B = j, C = m: old box j onto the page when it has one not copied yet and
        push bc                 ; j = m or it meets new box m (BC kept)
        ld a,b
        call pho_msk
        and (ix+PVF_OD)
        jr nz,pho_x
        push bc
        ld c,b
        call phd_m              ; (IY -> j)
        pop bc
        ld a,(iy+1)
        or a
        jr z,pho_x
        ld a,b
        cp c
        jr z,pho_cp
        push bc
        call phd_m              ; (IY -> m: B := its new box)
        call pv_rn_b
        pop bc
        push bc
        ld c,b
        call phd_m              ; (IY -> j: A := its old box)
        call pv_ro_a
        pop bc
        call pv_isect
        jr nc,pho_x
pho_cp:
        ld c,b
        call phd_m
        call pv_ro_b
        ld (ix+PVF_BR),a
        call pv_rb_gc
        call pv_gcopy
        pop bc
        push bc
        ld a,b
        call pho_msk
        or (ix+PVF_OD)
        ld (ix+PVF_OD),a
pho_x:
        pop bc
        ret
pho_msk:                        ; A = a member: A = its bit (HL kept)
        push hl
        ld hl,pv_bits
        add a,l
        ld l,a
        jr nc,phk1
        inc h
phk1:
        ld a,(hl)
        pop hl
        ret
phd_m:                          ; C = m: IY -> member m (PVF_M0 + 2 m)
        ld a,c
        add a,a
        add a,PVF_M0
        push ix
        pop hl
        add a,l
        ld l,a
        jr nc,phm1
        inc h
phm1:
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push hl
        pop iy
        ret
phd_nx:                         ; C + 1: C (carry) while a member is left
        inc c
        ld a,c
        cp (ix+PVF_K)
        ret
phd_rx:                         ; A = m: its place's x in the scratch (18 m)
        ld b,a
        add a,a
        add a,a
        add a,a
        add a,b
        add a,a
        ret
pv_ro_a:                        ; IY -> member C's item: A := its old box (its place R_O)
        ld l,(iy+2)
        ld h,(iy+3)
        ld (ix+PVF_AX),l
        ld (ix+PVF_AX+1),h
        ld a,(iy+4)
        ld (ix+PVF_AY),a
        ld a,(iy+1)
        ld (ix+PVF_AH),a
        ld (ix+PVF_AQ),16
        ld a,c
        call phd_rx
        ld (ix+PVF_AR),a
        ret
pv_rn_a:                        ; A := member C's new box (its place R_N)
        ld l,(iy+6)
        ld h,(iy+7)
        res 0,l
        ld (ix+PVF_AX),l
        ld (ix+PVF_AX+1),h
        ld a,(iy+8)
        ld (ix+PVF_AY),a
        ld a,(iy+5)
        ld (ix+PVF_AH),a
        ld (ix+PVF_AQ),0
        ld a,c
        call phd_rx
        ld (ix+PVF_AR),a
        ret
pv_ro_b:                        ; B := member C's old box (its place R_O, the scratch's second row); A = 18 C
        ld (ix+PVF_BQ),16
        ld l,(iy+2)
        ld h,(iy+3)
        ld a,(iy+4)
        ld e,(iy+1)
        jr prb1
pv_rn_b:                        ; B := member C's new box (R_N, the first row); A = 18 C
        ld (ix+PVF_BQ),0
        ld l,(iy+6)
        ld h,(iy+7)
        res 0,l
        ld a,(iy+8)
        ld e,(iy+5)
prb1:
        ld (ix+PVF_BX),l
        ld (ix+PVF_BX+1),h
        ld (ix+PVF_BY),a
        ld (ix+PVF_BH),e
        ld a,c
        jp phd_rx
pv_rb_gc:                       ; gc_* for B and its place in the scratch (gc_dir, gc_pg as set)
        ld l,(ix+PVF_BX)
        ld h,(ix+PVF_BX+1)
        ld (gc_x),hl
        ld a,(ix+PVF_BY)
        ld (gc_y),a
        ld a,(ix+PVF_BH)
        ld (gc_h),a
        ld a,PV_BW
        ld (gc_w),a
        ld a,(ix+PVF_BR)
        add a,PV_SX
        ld (gc_ox),a
        ld a,(ix+PVF_BQ)
        ld l,a
        ld h,0
        ld de,PV_SY
        add hl,de
        ld (gc_oy),hl
        ret
pv_isect:                       ; the part A and B share (both 18 wide): C (carry) when any; PVF_OA, PVF_OB its x
        push bc                 ; in each, PVF_W its width, PVF_YA, PVF_YB its first line in each, PVF_N2 its lines
        ld l,(ix+PVF_BX)
        ld h,(ix+PVF_BX+1)
        ld e,(ix+PVF_AX)
        ld d,(ix+PVF_AX+1)
        or a
        sbc hl,de               ; (B's x - A's)
        ld a,h
        or a
        jr z,pis2
        inc a
        jr nz,pis_n
        ld a,l
        neg
        jr z,pis_n
        cp PV_BW
        jr nc,pis_n
        ld (ix+PVF_OB),a        ; (B left of A)
        ld (ix+PVF_OA),0
        jr pis3
pis2:
        ld a,l
        cp PV_BW
        jr nc,pis_n
        ld (ix+PVF_OA),a
        ld (ix+PVF_OB),0
pis3:
        ld a,PV_BW
        sub (ix+PVF_OA)
        sub (ix+PVF_OB)
        ld (ix+PVF_W),a
        ld a,(ix+PVF_AY)        ; the lines: the later first, the earlier end
        ld b,(ix+PVF_BY)
        cp b
        jr nc,pis4
        ld a,b
pis4:
        ld d,a
        ld a,(ix+PVF_AY)
        add a,(ix+PVF_AH)
        ld e,a
        ld a,(ix+PVF_BY)
        add a,(ix+PVF_BH)
        cp e
        jr c,pis5
        ld a,e
pis5:
        sub d
        jr z,pis_n
        jr c,pis_n
        ld (ix+PVF_N2),a
        ld a,d
        sub (ix+PVF_AY)
        ld (ix+PVF_YA),a
        ld a,d
        sub (ix+PVF_BY)
        ld (ix+PVF_YB),a
        pop bc
        scf
        ret
pis_n:
        pop bc
        or a
        ret
pv_bgpart:                      ; the shared part from A's place in the scratch onto B's (HMMM)
        push bc
        ld a,(ix+PVF_AR)
        add a,PV_SX
        add a,(ix+PVF_OA)
        ld l,a
        ld a,(ix+PVF_YA)
        add a,(ix+PVF_AQ)
        add a,PV_SY-768
        ld h,a
        ld a,(ix+PVF_BR)
        add a,PV_SX
        add a,(ix+PVF_OB)
        ld e,a
        ld a,(ix+PVF_YB)
        add a,(ix+PVF_BQ)
        add a,PV_SY-768
        ld d,a
        ld c,(ix+PVF_W)
        ld b,(ix+PVF_N2)
        ld a,0D0h
        call pv_p3
        pop bc
        ret
pv_picpart:                     ; IY -> A's member: its picture's part within the shared part over B's place
        push bc                 ; (LMMM TIMP: its 16 columns at the map x's parity in its box)
        ld a,(iy+6)
        and 1
        ld e,a                  ; E = p, the picture's first column in its box
        ld a,(ix+PVF_OA)        ; c0 = max(OA, p), c1 = min(OA + W, p + 16)
        cp e
        jr nc,ppp1
        ld a,e
ppp1:
        ld d,a                  ; D = c0
        ld a,(ix+PVF_OA)
        add a,(ix+PVF_W)
        ld l,a
        ld a,e
        add a,16
        cp l
        jr c,ppp2
        ld a,l
ppp2:
        sub d                   ; (c1 - c0)
        jr z,ppp_x
        jr c,ppp_x
        ld c,a                  ; NX
        ld a,(iy+10)            ; SX = its picture's x + c0 - p (cf2g: pv_ktab's)
        call pv_kxy
        ld a,l
        add a,d
        sub e
        ld l,a
        ld a,(iy+9)             ; SY: its first row + the part's line in A
        add a,(ix+PVF_YA)
        add a,h
        ld h,a
        ld a,d                  ; DX: B's place + OB + c0 - OA
        sub (ix+PVF_OA)
        add a,(ix+PVF_OB)
        add a,(ix+PVF_BR)
        add a,PV_SX
        ld e,a
        ld a,(ix+PVF_YB)
        add a,(ix+PVF_BQ)
        add a,PV_SY-768
        ld d,a
        ld b,(ix+PVF_N2)
        ld a,098h
        call pv_p3
ppp_x:
        pop bc
        ret

pv_sel:                        ; IY -> an item: NZ when it is composed now (a member; the one slot, PVF_SI)
        bit 6,(iy+0)
        ret z
        ld a,(ix+PVF_SI)
        inc a
        jr z,psl1
        dec a
        xor (iy+0)
        and 15
        jr nz,psl0
psl1:
        or 1
        ret
psl0:
        xor a
        ret

pv_comp:                        ; the group (PVF_G) in the scratch: the page under it, its members' old boxes'
        ld a,(ix+PVF_VDP)       ; background (unless PVF_OLD), their new boxes' into their caches, their
        or a                    ; pictures; then onto the page being built and the page shown
        call z,pv_vdp
        ld l,(ix+PVF_G+0)
        ld h,(ix+PVF_G+1)
        ld (gc_x),hl
        ld a,(ix+PVF_G+4)
        ld (gc_y),a
        ld a,(ix+PVF_G+2)
        sub l
        ld (gc_w),a
        ld a,(ix+PVF_G+5)
        sub (ix+PVF_G+4)
        ld (gc_h),a
        ld a,PV_SX
        ld (gc_ox),a
        ld hl,PV_SY
        ld (gc_oy),hl
        ld a,1
        ld (gc_dir),a
        xor a
        ld (gc_pg),a
        call pv_gcopy
        call pv_beyond
        ld a,(ix+PVF_OLD)       ; the old boxes' background from their caches
        or a
        jr nz,pcm3
        call pv_items
pcm1:
        push bc
        call pv_sel
        jr z,pcm2
        ld a,(iy+1)
        or a
        jr z,pcm2
        ld l,(iy+2)
        ld h,(iy+3)
        ld c,(iy+4)
        call pv_sxy
        push de
        ld a,(iy+0)
        and 15
        call pv_cache
        ex de,hl
        pop de
        ld b,(iy+1)
        ld c,PV_BW
        ld a,0D0h
        call pv_p3
pcm2:
        call pv_inext
        pop bc
        djnz pcm1
pcm3:
        ld a,(ix+PVF_OLD)       ; (cf2f: 2, a big group's: its caches taken already)
        cp 2
        jr z,pcm5z
        call pv_items           ; the new boxes' background into their caches
pcm4:
        push bc
        call pv_sel
        jr z,pcm5
        ld a,(iy+5)
        or a
        jr z,pcm5
        ld l,(iy+6)
        ld h,(iy+7)
        ld c,(iy+8)
        call pv_sxy
        push de
        ld a,(iy+0)
        and 15
        call pv_cache
        pop hl
        ld b,(iy+5)
        ld c,PV_BW
        ld a,0D0h
        call pv_p3
pcm5:
        call pv_inext
        pop bc
        djnz pcm4
pcm5z:
        call pv_items           ; the pictures (LMMM TIMP)
pcm6:
        push bc
        call pv_sel
        jr z,pcm7
        ld a,(iy+5)
        or a
        jr z,pcm7
        ld l,(iy+6)
        ld h,(iy+7)
        ld c,(iy+8)
        call pv_sxy
        ld a,(iy+6)
        and 1
        add a,e
        ld e,a
        ld a,(iy+10)            ; (cf2g: its picture's place, pv_ktab)
        call pv_kxy
        ld a,(iy+9)
        add a,h
        ld h,a
        ld b,(iy+5)
        ld c,16
        ld a,098h
        call pv_p3
pcm7:
        call pv_inext
        pop bc
        djnz pcm6
        ld l,(ix+PVF_G+0)       ; (gc_* again: the capture's)
        ld h,(ix+PVF_G+1)
        ld (gc_x),hl
        ld a,(ix+PVF_G+4)
        ld (gc_y),a
        ld a,(ix+PVF_G+2)
        sub l
        ld (gc_w),a
        ld a,(ix+PVF_G+5)
        sub (ix+PVF_G+4)
        ld (gc_h),a
        ld a,PV_SX
        ld (gc_ox),a
        ld hl,PV_SY
        ld (gc_oy),hl
pv_topages:                     ; gc_* from page 3 onto the page being built (the V9938's, its copy made),
        xor a                   ; then onto the page shown
        ld (gc_dir),a
        inc a
        ld (gc_pg),a
        call pv_gcopy
        xor a
        ld (gc_pg),a
pv_gcopy:                       ; gn_copy as set (gc_*), each part once the VDP is idle. (cf2g) gc_y is the job's
        ld a,(gc_y)             ; frame's line: the page's is it + PVF_RF, and a copy across the vertical ring's
        push af                 ; page line 255 goes in two, to 255 and then from line 0 (the copies never wrap,
        add a,(ix+PVF_RF)       ; as vm_copy's); gc_* as they were after
        ld (gc_y),a
        ld c,a
        ld a,(gc_h)
        push af
        add a,c
        jr z,pgc0               ; (to 256 itself, or within the page: one copy)
        jr nc,pgc0
        xor a
        sub c
        ld (gc_h),a             ; (the lines to 255)
        push af
        call pgc_go
        pop bc                  ; (B: those lines)
        ld hl,(gc_oy)
        push hl
        ld e,b
        ld d,0
        add hl,de
        ld (gc_oy),hl
        xor a
        ld (gc_y),a
        pop hl
        pop af                  ; (A: all the lines)
        push af
        push hl
        sub b
        ld (gc_h),a             ; (the rest, from line 0)
        call pgc_go
        pop hl
        ld (gc_oy),hl
        jr pgc9
pgc0:
        call pgc_go
pgc9:
        pop af
        ld (gc_h),a
        pop af
        ld (gc_y),a
        ret
pgc_go:
        xor a
        ld (gn_part),a
pgc1:
        call vdp_wait
        call gn_copy
        jr nc,pgc1
        ret

pv_beyond:                      ; (cf2f, case 1) after a capture from the page shown (gc_*: the rectangle, its
        ld a,(is9958)           ; place in page 3): on the V9938 with a right build's copy issued (b_state 2, 3), the
        or a                    ; part past the page shown's right edge (d_base + 256) taken again from the page
        ret nz                  ; being built, its column (the cells drawn there and what was drawn since; rows
        ld a,(b_state)          ; not drawn yet get their cell later, repaired): no scratch or cache is ever stale
        cp 2                    ; there (cf2e left that part as it was: drawn onto the page being built once
        ret c                   ; ready, a ghost after the flip). gc_x, gc_w, gc_ox changed, gc_pg 0 again
        ld a,(b_dir)
        inc a
        ret z
        ld hl,(gc_x)            ; the rectangle's end past the edge?
        ld a,(gc_w)
        ld e,a
        ld d,0
        add hl,de
        ld de,(d_base)
        inc d
        or a
        sbc hl,de               ; (its end - the edge)
        ret c
        ret z
        ld a,(gc_w)             ; the part: from the edge (or all of it, past the edge)
        cp l
        jr c,pby1
        jr z,pby1
        sub l                   ; (the columns before the edge)
        ld (gc_x),de
        ld e,a
        ld a,(gc_ox)
        add a,e
        ld (gc_ox),a
        ld a,l
        ld (gc_w),a
pby1:
        ld a,1
        ld (gc_pg),a
        ld a,(b_state)          ; (read as when ready: gn_copy keeps every copy out of the column while it is
        push af                 ; drawn, reads too, and this part is the column's; rows not drawn yet get their
        ld a,3                  ; cell later, repaired)
        ld (b_state),a
        call pv_gcopy
        pop af
        ld (b_state),a
        xor a
        ld (gc_pg),a
        ret

pv_sxy:                         ; HL = a picture's map x, C = its box's first line: E = its box's x in the
        res 0,l                 ; scratch, D = its line there (- 768)
        ld e,(ix+PVF_G+0)
        ld d,(ix+PVF_G+1)
        or a
        sbc hl,de
        ld a,l
        add a,PV_SX
        ld e,a
        ld a,c
        sub (ix+PVF_G+4)
        add a,PV_SY-768
        ld d,a
        ret

pv_p3:                          ; L = SX, H = SY - 768, E = DX, D = DY - 768 (page 3 both), C = NX, B = NY, A =
        push af                 ; the command: issued once the VDP is idle (cf2h: written into last_cmd and
        push bc                 ; issued by pv_iss)
        push de
        push hl
        call vdp_wait
        pop hl
        pop de
        pop bc
        ld a,l
        ld (last_cmd),a
        ld a,h
        ld (last_cmd+2),a
        ld a,e
        ld (last_cmd+4),a
        ld a,d
        ld (last_cmd+6),a
        ld a,3
        ld (last_cmd+3),a
        ld (last_cmd+7),a
        ld a,c
        ld (last_cmd+8),a
        ld a,b
        ld (last_cmd+10),a
        xor a
        ld (last_cmd+1),a
        ld (last_cmd+5),a
        ld (last_cmd+9),a
        ld (last_cmd+11),a
        ld (last_cmd+12),a
        ld (last_cmd+13),a
        pop af
        ld (last_cmd+14),a
pv_iss:                         ; (cf2h) D's own command, written into last_cmd once the VDP was idle (vdp_wait:
        ld a,1                  ; no band left, none stopped), issued as vdp_cmd_go issues one, less its copy
        ld (cmd_lock),a         ; into last_cmd, its repair check and pv_chk's record (D's own: pv_due bit 3,
        ld a,(last_cmd+9)       ; none due inside a job) and band_cut where no band is cut (NX under 32: 50
        or a                    ; lines a band, LMMM 25; NY under 26)
        jr nz,pss_b
        ld a,(last_cmd+8)
        cp 32
        jr nc,pss_b
        ld a,(last_cmd+10)
        cp 26
        jr c,pss_g
pss_b:
        call band_cut
        jr pss_i
pss_g:                          ; (b6w) uncut: no band height of an earlier command left in cmd_bh, where the
        ld a,0FFh               ; VBL's cmd_kick (band_grow) cut this one when the split stopped it, its rest
        ld (cmd_bh),a           ; issued only after the beam had passed (msx/vdp.asm band_cut does the same)
pss_i:
        call vdp_issue
        xor a
        ld (cmd_lock),a
        ret

; --- the repair (cf2e, F5_DESIGN 6.2 item 6 for item D): another VDP object's command that wrote onto a shown
; page, or read from one, where a projectile drawn by the VDP stands (msx/vdp.asm vdp_cmd_go's record: pv_due
; bit 4, last_cmd its last band, pv_dy0 its first band's DY) is done. For each box it met, the part it met: a
; write's own operation again into the box's cache (the background now under the projectile) and the
; projectile's picture over the page there; a read's again from the box's cache (its copy gets the background,
; never the projectile: no ghost). The VDP idle (vdp_cmd_go's callers have seen it so, feed_step asks).
PXF_OP:    equ 0                ; the command (R#46) and its colour (R#44)
PXF_CL:    equ 1
PXF_RD:    equ 2                ; 1: a read (the shown page its source)
PXF_PX:    equ 3                ; word: the page side's x (0-255)
PXF_PY:    equ 5                ; word: its first line (0-511)
PXF_W:     equ 7                ; word: its width, then its lines
PXF_H:     equ 9
PXF_OX:    equ 11               ; word: the other side's x, then its first line
PXF_OY:    equ 13
PXF_BX:    equ 15               ; word: the box's x on that page (signed)
PXF_X0:    equ 17               ; word: the part met, x0 and x1 (past it)
PXF_X1:    equ 19
PXF_Y0:    equ 21               ; its page lines, y0 and y1 (past it)
PXF_Y1:    equ 22
PXF_S:     equ 23               ; the slot
PXF_C:     equ 24               ; a command's 15 bytes
PXF_BB:    equ PXF_C+15         ; (cf2f) 1: the page side the V9938's page being built in its column's state
PXF_PT:    equ PXF_C+16         ; (cf2g) the box's part: 0 from its first line (2 after: a part past the vertical
PXF_PS:    equ PXF_C+17         ;   ring's line 255 to do), 1 that part from line 0 (pxf_y01). (b6w) A write's pass:
PXF_MK:    equ PXF_C+18         ;   1 every box's cache, then 2 every picture (a later box's cache took an earlier
PXF_KL:    equ PXF_C+20         ; (FIX50) pxf_xk's clip of x0, x1: [KL, KH) (KH 0: 256)
PXF_KH:    equ PXF_C+21
PXF:       equ PXF_C+22         ;   box's picture where they meet: map 2's bullet over his shot, a stale strip after D)
                                ; (SPD7) PXF_MK: word, bit s set when pass 1 found slot s's box meeting the rectangle
                                ;   (pxf_set). Pass 2 tests only those (pxf_bit), and none when it is 0: its tests are
                                ;   pass 1's (pxf_box: the same 18-wide x, the same lines, nothing they read changed
                                ;   between the passes), so it issues the same commands. Mapa 8's slowest 10 s spent
                                ;   9.4 ms a tick here, most of it on pass 2's boxes that met nothing (C1's profile)
x_pv_fix:
        ld hl,pv_due
        res 4,(hl)
        set 3,(hl)              ; (D's own commands from here)
        ld hl,-PXF
        add hl,sp
        ld sp,hl
        push hl
        pop ix
        ld (ix+PXF_BB),0        ; (cf2f: the V9958's boxes never on a page being built)
        ld a,(last_cmd+14)
        ld (ix+PXF_OP),a
        ld a,(last_cmd+12)
        ld (ix+PXF_CL),a
        ld hl,(last_cmd+8)      ; the whole rectangle: NX (DIX: from the right)
        ld (ix+PXF_W),l
        ld (ix+PXF_W+1),h
        ld de,(last_cmd+4)
        ld bc,(last_cmd)
        ld a,(last_cmd+13)
        and 4
        jr z,pxf1
        dec hl                  ; (NX - 1)
        ex de,hl
        or a
        sbc hl,de
        ex de,hl                ; DE = DX - NX + 1
        push hl
        ld h,b
        ld l,c
        pop bc
        or a
        sbc hl,bc
        ld b,h
        ld c,l                  ; BC = SX - NX + 1
pxf1:
        ld (ix+PXF_OX),c        ; (for now: the source's x, the destination's)
        ld (ix+PXF_OX+1),b
        ld (ix+PXF_PX),e
        ld (ix+PXF_PX+1),d
        ld hl,(last_cmd+6)      ; the lines: down from the first band's DY (pv_dy0), or (DIY) up from it
        ld de,(last_cmd+10)
        ld a,(last_cmd+13)
        and 8
        jr nz,pxf_up
        add hl,de               ; DY + NY - DY0: the lines
        ld de,(pv_dy0)
        or a
        sbc hl,de
        ld (ix+PXF_H),l
        ld (ix+PXF_H+1),h
        ld hl,(last_cmd+6)      ; SY - (DY - DY0): the source's first line
        or a
        sbc hl,de
        ex de,hl
        ld hl,(last_cmd+2)
        or a
        sbc hl,de
        ld de,(pv_dy0)
        jr pxf2
pxf_up:
        or a                    ; DY - NY + 1: the destination's first line, DY0 - it + 1 the lines
        sbc hl,de
        inc hl
        push hl
        ex de,hl
        ld hl,(pv_dy0)
        or a
        sbc hl,de
        inc hl
        ld (ix+PXF_H),l
        ld (ix+PXF_H+1),h
        ld hl,(last_cmd+2)      ; SY - NY + 1
        ld de,(last_cmd+10)
        or a
        sbc hl,de
        inc hl
        pop de
pxf2:                           ; HL = the source's first line, DE = the destination's
        ld (ix+PXF_OY),l
        ld (ix+PXF_OY+1),h
        ld (ix+PXF_PY),e
        ld (ix+PXF_PY+1),d
        ld (ix+PXF_RD),0
        ld a,(ix+PXF_OP)        ; a read: a copy (HMMM, LMMM) from the shown pages (0-1)
        and 0F0h
        cp 0D0h
        jr z,pxf3
        cp 090h
        jr nz,pxf5
pxf3:
        ld a,h
        cp 2
        jr nc,pxf5              ; (its source off them: a write)
        ld a,d
        cp 2
        jr c,pxf_pp             ; (page to page: none; vdp_cmd_go records none)
        ld (ix+PXF_RD),1        ; (a read: the page side the source: swap)
        ld b,4
        push ix
pxf4:
        ld a,(ix+PXF_PX)
        ld c,(ix+PXF_OX)
        ld (ix+PXF_OX),a
        ld (ix+PXF_PX),c
        inc ix
        djnz pxf4
        pop ix
        ld a,(ix+PXF_PY+1)
        jr pxf6
pxf_pp:
        ld a,(pv_due)           ; (b6v) but the van's last step's (pv_due bit 5, msx/van.asm vf3): its rectangle
        and 020h                ; of the hidden page, page to itself, as a write: each box's part taken into its
        jr z,pxf_x              ; cache from there (the van's picture under it) and its picture drawn over it
pxf5:
        ld a,(ix+PXF_PY+1)      ; a write: onto the shown pages only
        cp 2
        jr nc,pxf_x
pxf6:
        ld (ix+PXF_PS),1
        ld (ix+PXF_MK),0        ; (SPD7) no slot met yet
        ld (ix+PXF_MK+1),0
pxf6a:
        ld (ix+PXF_S),0
pxf7:
        bit 1,(ix+PXF_PS)       ; (SPD7) pass 2: only the slots pass 1 met
        jr z,pxf7a
        ld a,(ix+PXF_S)
        call pxf_bit
        jr z,pxf8
pxf7a:
        ld (ix+PXF_PT),0
        call pxf_box
        ld a,(ix+PXF_PT)        ; (cf2g: 2, a box across the ring's line 255: its part from line 0)
        cp 2
        jr nz,pxf8
        dec (ix+PXF_PT)
        call pxf_box
pxf8:
        inc (ix+PXF_S)
        ld a,(ix+PXF_S)
        cp PV_N
        jr c,pxf7
        bit 0,(ix+PXF_RD)       ; (b6w) a write: the pictures in a pass of their own, every cache taken first
        jr nz,pxf_x
        ld a,(ix+PXF_MK)        ; (SPD7) pass 1 met no box: pass 2 would draw none
        or (ix+PXF_MK+1)
        jr z,pxf_x
        inc (ix+PXF_PS)
        ld a,(ix+PXF_PS)
        cp 3
        jr c,pxf6a
pxf_x:
        call vdp_wait
        ld hl,pv_due
        res 3,(hl)
        ld hl,PXF
        add hl,sp
        ld sp,hl
        ret

; --- (FIX23; build/archive/m2/f10/bm3g.md 2) the V9938's new column built (msx/scroll.asm fs38, b_state 3 now): while
; it was built, x_pv_fix (cf2f case 1) and gn_copy kept item D's pictures out of it on the page being built, so a
; projectile standing there lost its lines in it at the flip (map 5, 93.6 s: the column's cells over a bullet). Its
; rectangle of the page being built is repaired as a write onto itself, as msx/crane.asm vf3_d's (pv_due bit 5): each
; box's part taken into its cache from there (the cells), then its picture drawn over it. A repair due first (last_cmd
; is its record). Only with D on and a box drawn that meets the column; never on the van's two pages. Z, NC; sh_8's
; bank, IX and IY kept
x_pv_col:
        ld a,(st_map)           ; (FIX32) map 3: the slabs the column meets drawn there first (pcl_sb)
        cp 3
        call z,pcl_sb
        ld a,(pv_due)
        rla
        jp nc,pcl_n
        ld a,(pv_ly1)
        or a
        jp z,pcl_n
        ld a,(vf_on)
        or a
        jp nz,pcl_n
        ld a,(b_dir)            ; only when a box drawn meets the column (each repair took 3.0 ms on the average,
        inc a                   ; 5.3 at most, on the Expert: 27 of map 5's 80 columns in 77-97 s had a box drawn)
        ld hl,17
        jr z,pcl_d
        ld hl,17-240
pcl_d:
        ld de,(b_base)          ; DE = 17 - the column's x - b_base: a box's map x + DE = its x on the page being
        or a                    ; built - the column's x + 17, 0-32 when its 18 columns meet the column's 16
        sbc hl,de
        ex de,hl
        push ix
        push iy
        ld ix,pv_slot
        ld b,PV_N
pcl_s:
        ld a,(ix+3)
        inc a
        jr z,pcl_sn
        bit 7,(ix+1)
        jr z,pcl_sn
        ld l,(ix+0)
        ld a,(ix+1)
        and 07Fh
        ld h,a
        add hl,de
        ld a,h
        or a
        jr nz,pcl_sn
        ld a,l
        cp 33
        jr c,pcl_go
pcl_sn:
        inc ix
        inc ix
        inc ix
        inc ix
        djnz pcl_s
        jr pcl_x
pcl_go:
        ld a,(sh_8)
        push af
        call vdp_wait
        ld a,(pv_due)
        and 010h
        call nz,x_pv_fix
        ld a,(b_dir)            ; HMMM the column onto itself (never issued): x 240 (a right build) or 0 (a left
        inc a                   ; one), the play field's lines of the page being built
        jr z,pcl1
        ld a,240
pcl1:
        ld (last_cmd),a
        ld (last_cmd+4),a
        ld a,16
        ld (last_cmd+8),a
        ld a,PLAY_H
        ld (last_cmd+10),a
        ld a,VIEW_Y
        ld (last_cmd+2),a
        ld (last_cmd+6),a
        ld a,(d_page)
        xor 1
        ld (last_cmd+3),a
        ld (last_cmd+7),a
        xor a
        ld (last_cmd+1),a
        ld (last_cmd+5),a
        ld (last_cmd+9),a
        ld (last_cmd+11),a
        ld (last_cmd+12),a
        ld (last_cmd+13),a
        ld a,0D0h
        ld (last_cmd+14),a
        ld hl,(last_cmd+6)
        ld (pv_dy0),hl
        ld hl,pv_due
        set 5,(hl)
        call x_pv_fix
        ld hl,pv_due
        res 5,(hl)
        pop af
        call map8
pcl_x:
        pop iy
        pop ix
pcl_n:
        xor a
        ret

; (FIX32) map 3's slabs on the V9938's new column (e_m3_135.4, the Expert, 135.49 s): their job's copy onto the page
; being built leaves the column out while it is drawn (gn_copy, b_state 2), and its tiles came after the job's copy, so
; a slab's cells there were the tiles' when the flip showed the page (117 px at x 0-9). Now, the column drawn (b_state 3,
; msx/far17.asm sb_hc counts it), a job under way ends and the slabs the column meets are drawn (sb_stale: their record
; lacks its cells) onto the page being built, all at once, before the flip may show it. At most 256 job steps.
pcl_sb:
        push ix
        push iy
        ld a,(ed_job)
        or a
        jr nz,psb1              ; (a job under way: it ends first, then chooses the next itself)
        ld a,FAR17_BANK
        ld hl,sb_job17
        call fx_far
psb1:
        ld b,0
psb2:
        ld a,(ed_job)
        cp SB_JOB
        jr nz,psb_x             ; (none, or another object's job: the slabs after the flip, as before)
        push bc
psb3:
        call vdp_busy
        rrca
        jr c,psb3
        ld a,FAR17_BANK
        ld hl,sb_step17
        call fx_far
        pop bc
        djnz psb2
psb_x:
        pop iy
        pop ix
        ret

pxf_box:                        ; slot PXF_S: when drawn on the page side's page and meeting the rectangle,
        ld a,(ix+PXF_S)         ; its part repaired
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld iy,pv_slot
        add iy,de
        bit 7,(iy+1)
        ret z
        ld a,(iy+3)
        inc a
        ret z
        ld l,(iy+0)             ; its box's map x (even)
        ld a,(iy+1)
        and 07Fh
        ld h,a
        res 0,l
        ld a,(vf_on)            ; (b6v) the van's two pages: the box on either, at d_base
        or a
        jr nz,pxb_vf
        ld a,(is9958)           ; its x on the page: V9958 the ring's (x mod 512, its page bit 8), V9938
        or a                    ; the page shown's (d_base) or the page being built's (b_base)
        jr z,pxb38
        ld a,h
        and 1
        cp (ix+PXF_PY+1)
        ld h,0
        jr z,pxb2
        ld a,l                  ; (F8a5) on the other page: its part past its page's right edge, at x 0 of
        cp 256-PV_BW+1          ; the next (the ring's edge, gn_copy's second copy) is on the side's page at
        ret c                   ; x - 256 (signed); before, a box across the edge never had that part repaired:
        dec h                   ; the motorcycle's read took his shot into its background, a ghost left on map 2)
        jr pxb2
pxb38:
        ld (ix+PXF_BB),0
        ld a,(d_page)
        cp (ix+PXF_PY+1)
        ld de,(d_base)
        jr z,pxb1
        xor 1
        cp (ix+PXF_PY+1)
        ret nz
        ld a,(b_state)
        cp 2
        ret c
        jr nz,pxb1b
        ld (ix+PXF_BB),1
pxb1b:
        ld de,(b_base)
        jr pxb1
pxb_vf:
        ld (ix+PXF_BB),0
        ld de,(d_base)
        or a
        sbc hl,de
        ld a,(is9958)           ; (FIX50) the V9958's two pages with the view's x 0 at page x x0 > 0 (map 7's fight:
        or a                    ; msx/gncopy.asm gcw) hold a box's columns at page x 256 to 255 + x0e at x 0 of either
        jr z,pxb2               ; page, and none of them left of x0e at its own x. So two parts, each met and repaired
        ld a,(cam_x)            ; on its own: [0, x0e) at its x - 256, then [x0e, 256) at its x. Before, the first was
        sub e                   ; never met: ED-209's sliver (msx/ed25pic.asm) or the background's at x 0-2 left a
        jr z,pxb2               ; box's cache stale (its old background drawn back over ED-209 at view x 253-255) or
        inc a                   ; wiped its picture there unrepaired (PERF1's r9f d1804, d1808, d1852)
        and 0FEh
        ld (ix+PXF_KL),0
        ld (ix+PXF_KH),a        ; (part 1: x0e)
        push af
        push hl
        push iy
        dec h
        call pxb2k
        pop iy
        pop hl
        pop af
        ld (ix+PXF_KL),a        ; (part 0: from x0e)
        ld (ix+PXF_KH),0
        jr pxb2k
pxb1:
        or a
        sbc hl,de
pxb2:
        ld (ix+PXF_KL),0        ; (FIX50: no clip)
        ld (ix+PXF_KH),0
pxb2k:
        ld (ix+PXF_BX),l
        ld (ix+PXF_BX+1),h
        ld de,PV_BW             ; x0 = max(box, page side), x1 = min(box + 18, page side + W)
        call pxf_xk
        ret nc
        ld a,(iy+3)             ; y0 = max(box, page side), y1 = min(box + lines, page side + H)
        rrca
        rrca
        rrca
        rrca
        and 15
        inc a
        ld b,a                  ; (its lines)
        call pxf_y01
        ret nc
        ld a,(ix+PXF_S)         ; (SPD7) met: its bit for pass 2 (HL spent: nothing below reads pxf_y01's HL)
        call pxf_set
        ld a,(ix+PXF_S)
        call pv_cache           ; E = the cache's x, D = its line - 768
        ld a,(ix+PXF_X0)        ; the cache's part: x + x0 - box, line + y0 - box's
        sub (ix+PXF_BX)
        add a,e
        ld e,a
        ld a,(ix+PXF_Y0)
        sub (iy+2)
        add a,d
        ld d,a
        call pxf_c0             ; (the command block: the operation, NX, NY of the part; HL -> it)
        bit 0,(ix+PXF_RD)
        jr z,pxb_w
        ld (ix+PXF_C+0),e       ; a read: from the cache's part onto its copy's place
        ld (ix+PXF_C+1),0
        ld a,d
        ld (ix+PXF_C+2),a
        ld (ix+PXF_C+3),3
        call pxf_oth
        ld (ix+PXF_C+4),e
        ld (ix+PXF_C+5),d
        ld (ix+PXF_C+6),l
        ld (ix+PXF_C+7),h
        jp pxf_go
pxb_w:                          ; a write: its operation again from its source's part into the cache's
        ld a,(ix+PXF_PS)        ; (b6w: pass 1 that only, pass 2 the picture only)
        cp 2
        jr z,pxb_pic
        ld (ix+PXF_C+4),e
        ld (ix+PXF_C+5),0
        ld a,d
        ld (ix+PXF_C+6),a
        ld (ix+PXF_C+7),3
        call pxf_oth
        ld (ix+PXF_C+0),e
        ld (ix+PXF_C+1),d
        ld (ix+PXF_C+2),l
        ld (ix+PXF_C+3),h
        jp pxf_go
pxb_pic:
        ld l,(ix+PXF_BX)        ; then the picture's part over the page: its x the box's + the map x's
        ld h,(ix+PXF_BX+1)      ; parity, 16 wide
        ld a,(iy+0)
        and 1
        ld e,a
        ld d,0
        add hl,de
        ld (ix+PXF_BX),l
        ld (ix+PXF_BX+1),h
        ld de,16
        call pxf_xk
        ret nc
        ld a,(ix+PXF_BB)        ; (cf2f, case 1) the page being built in its column's state: the picture kept
        or a                    ; out of the column, as gn_copy keeps every copy there (a repair's picture in it
        scf                     ; was never taken off: 3-pixel ghosts on map 1 once the page was shown). b6w: the
        call nz,pxf_col         ; carry set first: else (BB 0) "or a" cleared it and the "ret nc" below left
        ret nc                  ; before the picture, so no write's repair drew the projectile again since cf2f
        ld a,(iy+3)
        and 15
        call pv_kr              ; D = its first row with pixels, E = its rows
        ld a,(iy+3)
        rrca
        rrca
        rrca
        rrca
        and 15
        inc a                   ; (the box's lines: fewer than its rows when cut at the view's top)
        ld c,a
        ld a,(iy+2)
        cp VIEW_Y
        jr nz,pxb3
        ld a,e
        sub c
        jr c,pxb3
        add a,d
        ld d,a
pxb3:
        ld a,(iy+3)             ; (cf2g: its picture's place, pv_ktab)
        and 15
        call pv_kxy
        ld a,(ix+PXF_Y0)        ; the picture's row: its first + y0 - the box's line
        sub (iy+2)
        add a,d
        add a,h
        ld (ix+PXF_C+2),a
        ld (ix+PXF_C+3),3
        ld a,l                  ; its x: the picture's + x0 - the box's picture x
        add a,(ix+PXF_X0)
        sub (ix+PXF_BX)
        ld (ix+PXF_C+0),a
        ld (ix+PXF_C+1),0
        ld a,(ix+PXF_X0)        ; onto the page: x0, the page's line y0
        ld (ix+PXF_C+4),a
        ld (ix+PXF_C+5),0
        ld a,(ix+PXF_Y0)
        ld (ix+PXF_C+6),a
        ld a,(ix+PXF_PY+1)
        ld (ix+PXF_C+7),a
        call pxf_c0
        ld (ix+PXF_C+14),098h   ; (LMMM TIMP)
pxf_go:                         ; the command block issued once the VDP is idle
        call vdp_wait
        push ix
        pop hl
        ld de,PXF_C
        add hl,de
        jp vdp_cmd_go

pxf_col:                        ; (cf2f) x0, x1 out of the column: a right build's x1 at most 240, a left build's
        ld a,(b_dir)            ; x0 at least 16 (both 0-256 here); C when some part is left
        inc a
        jr z,pxc_l
        ld a,(ix+PXF_X1+1)
        or a
        jr nz,pxc1
        ld a,(ix+PXF_X1)
        cp 240
        jr c,pxc2
pxc1:
        ld (ix+PXF_X1),240
        ld (ix+PXF_X1+1),0
pxc2:
        ld a,(ix+PXF_X0)
        cp (ix+PXF_X1)
        ret
pxc_l:
        ld a,(ix+PXF_X0)
        cp 16
        jr nc,pxc3
        ld (ix+PXF_X0),16
pxc3:
        ld a,(ix+PXF_X1+1)
        or a
        scf
        ret nz
        ld a,(ix+PXF_X0)
        cp (ix+PXF_X1)
        ret

pxf_c0:                         ; the block's NX, NY (the part), colour, ARG 0, the operation (DE kept)
        ld a,(ix+PXF_X1)
        sub (ix+PXF_X0)
        ld (ix+PXF_C+8),a
        ld (ix+PXF_C+9),0
        ld a,(ix+PXF_Y1)
        sub (ix+PXF_Y0)
        ld (ix+PXF_C+10),a
        ld (ix+PXF_C+11),0
        ld a,(ix+PXF_CL)
        ld (ix+PXF_C+12),a
        ld (ix+PXF_C+13),0
        ld a,(ix+PXF_OP)
        ld (ix+PXF_C+14),a
        ret

pxf_oth:                        ; the other side's part: E-D = its x (word), HL = its line (DE of the cache
        push de                 ; spent): x + x0 - the page side's x, line + y0 - its line
        ld a,(ix+PXF_X0)
        sub (ix+PXF_PX)
        ld e,a
        ld d,0
        ld l,(ix+PXF_OX)
        ld h,(ix+PXF_OX+1)
        add hl,de
        ex de,hl
        ld a,(ix+PXF_Y0)
        sub (ix+PXF_PY)         ; (page lines: the low bytes)
        ld c,a
        ld b,0
        ld l,(ix+PXF_OY)
        ld h,(ix+PXF_OY+1)
        add hl,bc
        pop bc                  ; (the cache's DE dropped)
        ret

pxf_set:                        ; (SPD7) A = a slot: its bit set in PXF_MK (HL spent)
        cp 8
        jr nc,pxs8
        call pxf_bp
        or (ix+PXF_MK)
        ld (ix+PXF_MK),a
        ret
pxs8:
        ld (ix+PXF_MK+1),1      ; (slot 8, the last: PV_N 9)
        ret
pxf_bit:                        ; (SPD7) A = a slot: NZ when its bit is set in PXF_MK (HL spent)
        cp 8
        jr nc,pxt8
        call pxf_bp
        and (ix+PXF_MK)
        ret
pxt8:
        ld a,(ix+PXF_MK+1)
        or a
        ret
pxf_bp:                         ; A = 0-7: A = its bit (pv_bits; HL spent)
        ld hl,pv_bits
        add a,l
        ld l,a
        jr nc,pxp1
        inc h
pxp1:
        ld a,(hl)
        ret

pxf_x01:                        ; DE = a width from PXF_BX: x0, x1 against the page side's [PX, PX + W); C when
        ld c,e                  ; they meet (x0 < x1). (SPD7) A box that starts at or past the side's end, or ends
        ld l,(ix+PXF_PX)        ; at or before its x, leaves before x0 and x1 are made: neither could meet (x1 is
        ld h,(ix+PXF_PX+1)      ; at most both ends, x0 at least both starts), and no caller reads x0 or x1 after
        ld e,(ix+PXF_W)         ; NC. Those that pass are made as before. (C: the width, 16 or 18)
        ld d,(ix+PXF_W+1)
        add hl,de               ; (the side's end)
        ld e,(ix+PXF_BX)
        ld d,(ix+PXF_BX+1)      ; (DE: the box's x)
        or a
        sbc hl,de
        jr z,pxx_no
        jp m,pxx_no             ; (the box starts at or past the side's end)
        add hl,de
        push hl                 ; (the side's end)
        ld l,c
        ld h,0
        add hl,de               ; (the box's end)
        push de                 ; (the box's x)
        ld e,(ix+PXF_PX)
        ld d,(ix+PXF_PX+1)
        or a
        sbc hl,de
        jr z,pxx_n2
        jp m,pxx_n2             ; (the box ends at or before the side's x)
        add hl,de
        pop bc                  ; (BC: the box's x)
        ex (sp),hl              ; (HL: the side's end; the box's end on the stack)
        pop de
        call pxf_min            ; HL = min(HL, DE) (signed)
        ld (ix+PXF_X1),l
        ld (ix+PXF_X1+1),h
        ld e,(ix+PXF_PX)        ; (the side's x)
        ld d,(ix+PXF_PX+1)
        ld l,c                  ; (the box's x)
        ld h,b
        call pxf_max
        ld (ix+PXF_X0),l
        ld (ix+PXF_X0+1),h
        ld e,(ix+PXF_X1)
        ld d,(ix+PXF_X1+1)
        ex de,hl
        or a
        sbc hl,de               ; x1 - x0 > 0
        jr z,pxx_no
        bit 7,h
        jr nz,pxx_no
        scf
        ret
pxx_n2:
        pop de                  ; (SPD7: the box's x and the side's end dropped)
        pop de
pxx_no:
        or a
        ret

pxf_xk:                         ; (FIX50) pxf_x01, then x0, x1 kept within [KL, KH) (KH 0: 256); C when they meet
        call pxf_x01            ; (pxf_x01's C: x0 0-255, x1 1-256)
        ret nc
        ld a,(ix+PXF_KL)
        cp (ix+PXF_X0)
        jr c,pxk1
        ld (ix+PXF_X0),a        ; (x0 at least KL)
pxk1:
        ld a,(ix+PXF_KH)
        or a
        jr z,pxk3
        ld c,a
        ld a,(ix+PXF_X1+1)
        or a
        jr nz,pxk2
        ld a,c
        cp (ix+PXF_X1)
        jr nc,pxk3
pxk2:
        ld (ix+PXF_X1),c        ; (x1 at most KH)
        ld (ix+PXF_X1+1),0
pxk3:
        ld a,(ix+PXF_X1+1)
        or a
        scf
        ret nz                  ; (x1 256: past x0)
        ld a,(ix+PXF_X0)
        cp (ix+PXF_X1)          ; (C: x0 < x1)
        ret

pxf_y01:                        ; B = the box's lines: y0, y1 (page lines) of its part against the side's; C when
        ld e,(iy+2)             ; they meet. (cf2g) PXF_PT 0: from its first line, to 256 at most (then 2 when it
        ld d,0                  ; goes on past line 255, the vertical maps' ring); 1: that part, from line 0
        ld l,b
        ld h,d
        add hl,de               ; (its end, past it)
        ld a,(ix+PXF_PT)
        or a
        jr z,pxy0
        dec h
        ld e,d
        jr pxy1
pxy0:
        ld a,h
        or a
        jr z,pxy1
        ld a,l
        or a
        jr z,pxy1               ; (to 256 itself)
        ld (ix+PXF_PT),2
        ld hl,256
pxy1:                           ; DE = the part's first line, HL = its end; the side's: PY's low byte, + its lines
        push hl
        ld l,(ix+PXF_PY)
        ld h,0
        ld c,(ix+PXF_H)
        ld b,(ix+PXF_H+1)
        push hl
        add hl,bc
        ex (sp),hl
        call pxf_max            ; (y0)
        ld (ix+PXF_Y0),l
        pop de
        ex (sp),hl
        call pxf_min            ; (y1)
        ld (ix+PXF_Y1),l        ; (256 as 0: the lines are y1 - y0 in 8 bits)
        pop de
        or a
        sbc hl,de
        jr z,pxy_n
        bit 7,h
        jr nz,pxy_n
        scf
        ret
pxy_n:
        or a
        ret

pxf_min:                        ; HL = the less of HL, DE (signed)
        push hl
        or a
        sbc hl,de
        pop hl
        jp m,pxm1
        ex de,hl
pxm1:
        ret
pxf_max:                        ; HL = the greater of HL, DE (signed)
        push hl
        or a
        sbc hl,de
        pop hl
        ret p
        ex de,hl
        ret

; --- (b6v) gn_copy's page being built while map 2's van has two pages (vf_on, msx/gncopy.asm): the hidden page
; (d_page ^ 1, at d_base). Z: DE = d_base, A = that page, the copy goes on. NZ: the van's job draws the hidden page
; within vf_ux..vf_uh (vf_job) and the copy meets that rectangle: it is left out (the scratch's background there is
; the page shown's, not the van's picture being drawn), its part on the page kept in VF_DL as inclusive bounds (x0,
; x1, y0, y1; the last entry grows once all are taken), and the job's last step copies it from the page shown,
; outside its rectangle (msx/van.asm vf3). gc_* as gn_copy has them; BC, HL spent
x_vf_hcopy:
        ld de,(d_base)
        ld a,(vf_job)
        or a
        jp z,vfh_go
        ld hl,(gc_x)
        or a
        sbc hl,de               ; HL = its page x (signed)
        push hl
        ld a,(gc_w)
        ld c,a
        ld b,0
        add hl,bc
        dec hl                  ; its last column
        ex (sp),hl
        ld a,h                  ; x0 = max(its first, 0); none on the page past 255
        or a
        jr z,vfh1
        jp p,vfh_pop
        ld l,0
vfh1:
        ld b,l                  ; B = x0
        pop hl
        ld a,h                  ; x1 = min(its last, 255); none on the page before 0
        or a
        jr z,vfh2
        jp m,vfh_go
        ld l,255
vfh2:
        ld c,l                  ; C = x1
        ld a,(vf_ux)            ; against the job's columns [ux, ux + uw)
        ld e,a
        ld a,c
        cp e
        jr c,vfh_go
        ld a,(vf_uw)            ; (0: the whole width, 256, map 4's boss job: F7f2)
        or a
        jr z,vfh3
        add a,e
        jr c,vfh3
        ld e,a
        ld a,b
        cp e
        jr nc,vfh_go
vfh3:
        ld a,(gc_y)             ; and its lines [uy, uy + uh): D = y0, E = y1
        ld d,a
        ld a,(gc_h)
        add a,d
        dec a
        ld e,a
        ld a,(vf_uy)
        ld h,a
        ld a,e
        cp h
        jr c,vfh_go
        ld a,(vf_uh)
        add a,h
        ld h,a
        ld a,d
        cp h
        jr nc,vfh_go
        ld hl,vf_dn             ; (met: kept)
        ld a,(hl)
        cp VF_DN
        jr nc,vfh_grow
        inc (hl)
        add a,a
        add a,a
        ld l,a
        ld h,0
        push de
        ld de,VF_DL
        add hl,de
        pop de
        ld (hl),b
        inc hl
        ld (hl),c
        inc hl
        ld (hl),d
        inc hl
        ld (hl),e
        or 1
        ret
vfh_grow:
        ld hl,VF_DL+4*VF_DN-4
        ld a,b
        cp (hl)
        jr nc,vfg1
        ld (hl),a
vfg1:
        inc hl
        ld a,c
        cp (hl)
        jr c,vfg2
        ld (hl),a
vfg2:
        inc hl
        ld a,d
        cp (hl)
        jr nc,vfg3
        ld (hl),a
vfg3:
        inc hl
        ld a,e
        cp (hl)
        jr c,vfg4
        ld (hl),a
vfg4:
        or 1
        ret
vfh_pop:
        pop hl
vfh_go:
        ld de,(d_base)
        ld a,(d_page)
        xor 1
        cp a
        ret
