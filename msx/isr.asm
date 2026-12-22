; msx/isr.asm (included by msx/game.asm): the interrupts (IM 2 from RAM): the HUD's split and the
; VBL.

; (isr_install: msx/gameinit_far.asm, in the far bank FAR2 since F1, docs/FULL_PORT_PLAN.md)


isr_vbl:                        ; the VBL (interrupts off): the effects' refill first, then the play
        ld a,(st_flags)         ; field's registers and colours back for the next frame (the split
        rrca                    ; set the strip's), a tick's display. The vertical maps (F4): R#23
        call c,iv_vert          ; first, so that the R#19s the refill arms go with it, and a stray
        call pcm_vbl_go         ; FH from the change acknowledged
        ld a,(st_flags)
        rrca
        call c,iv_fh
        push de
        ld hl,vbl_count         ; when one waits, the HUD's clock
        inc (hl)
        xor a                   ; (b6v) the van's flip, if one waited, shown from this VBL on
        ld (vf_win),a
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: no display registers, colours, commands
        jp iv_clock
        endif
        ld a,(show_pending)
        or a
        jr z,iv_regs
        ld a,(nx_a)
        ld (cur_a),a
        ld a,(nx_b)
        ld (cur_b),a
        ld a,(nx_r5)
        ld (CUR_R5),a           ; (cf4b: table A's; the switch's B its ^ 28h)
        out (VDP_CTRL),a
        ld a,080h+5
        out (VDP_CTRL),a
        ld a,(NX_SW)            ; (cf4b) its switch's line (0: one table)
        ld (CUR_SW),a
        ld a,(nx_r6)
        out (VDP_CTRL),a
        ld a,080h+6
        out (VDP_CTRL),a
        ld a,(pal_pending)      ; a new colour grade (a test build's keys 1-3) shows with this display
        or a
        jr z,iv_regs
        xor a
        ld (pal_pending),a
        out (VDP_CTRL),a        ; R#16 = 0: the palette from colour 0
        ld a,080h+16
        out (VDP_CTRL),a
        call pal_of
        ld bc,02000h+VDP_PAL
        otir
iv_regs:
        ld a,(CUR_SW)           ; (cf4b) a picture with a second table: table A's R#5 again for the frame's
        ld (SW_DUE),a           ; top, the switch due (sw_arm: its line interrupt before the one armed)
        or a
        jr z,c4v0
        ld a,(CUR_R5)
        out (VDP_CTRL),a
        ld a,080h+5
        out (VDP_CTRL),a
        call sw_arm
c4v0:
        ld a,(is9958)
        or a
        jr z,iv38
        ld a,(cur_a)
        out (VDP_CTRL),a
        ld a,080h+26
        out (VDP_CTRL),a
        ld a,(cur_b)
        out (VDP_CTRL),a
        ld a,080h+27
        out (VDP_CTRL),a
        ld a,3
        out (VDP_CTRL),a
        ld a,080h+25
        out (VDP_CTRL),a        ; SP2 + MSK
        jr iv_spr
iv38:
        ld a,(cur_a)
        out (VDP_CTRL),a
        ld a,080h+2
        out (VDP_CTRL),a        ; R#2: the page
        ld a,(r18_now)          ; R#18 the scroll's: changed, no command may run (msx/vdp.asm cmd_stop)
        ld hl,cur_b
        cp (hl)
        call nz,cmd_stop
        ld a,(cur_b)
        ld (r18_now),a
        out (VDP_CTRL),a
        ld a,080h+18
        out (VDP_CTRL),a
TGB_IV:    equ 25               ; (m2rel) the test build's block below; a release keeps its room, as msx/input.asm,
        if TAG                  ;   enemies.asm and hud.asm keep their test blocks' (TGB_*): the fixed code's layout is the
                                ;   test ROMs' in every build (the other assemblies read its labels: msx/far6.asm's w1_img
                                ;   and tgi_img fill robo_sprites' room from 5800h to rs_s8, 1 byte left)
iv_tg:
        ld a,(hud_diag)         ; (a test build's key 9: the strip's R#18 the play field's, no change at the
        or a                    ; split; key 0: 0 again)
        jr z,iv_d0
        ld a,(cur_b)
iv_d0:
        ld (split_list+4),a     ; (R#18's value in every list; the vertical maps' bytes 0 and 2 are R#2's
        ld hl,st_flags          ; and R#23's)
        bit 0,(hl)
        jr nz,iv_spr
        ld (split_list),a
        ld (split_list+2),a
        if $-iv_tg-TGB_IV
        error "msx/isr.asm: the test build's block is not TGB_IV bytes (a release's room for it)"
        endif
        else
        jr iv_spr               ; (m2rel) a release: the block's room, skipped
        ds TGB_IV-2
        endif
iv_spr:
        ld a,028h
        out (VDP_CTRL),a
        ld a,080h+8
        out (VDP_CTRL),a        ; sprites on, TP (colour 0 as palette 0: the border is entry 1, black)
        ld a,8
        out (VDP_CTRL),a
        ld a,080h+16
        out (VDP_CTRL),a        ; R#16 = 8: the stage's colours 8-15 back
        call pal_of
        push hl
        ld de,16
        add hl,de
        ld bc,01000h+VDP_PAL
        otir
        xor a                   ; (the gate open: the main program issues after this routine, well past
        ld (cmd_gate),a         ; the R#18 written above)
        pop hl
        ld a,(cpu_r8)           ; the R800: colours 0-7 again too, the palette's pointer left at 8 for
        or a                    ; the split (isr8_rom, which then writes no R#16)
        jr z,iv_shz
        ld b,16
        otir
        jr iv_shpal
iv_shz:
        ld a,(st_flags)         ; (the vertical maps' Z80 split writes no R#16 either: R#16 = 8)
        rrca
        jr nc,iv_shpal
        ld a,8
        out (VDP_CTRL),a
        ld a,080h+16
        out (VDP_CTRL),a
iv_shpal:
        call cmd_kick           ; (the VDP at work again before the music: msx/vdp.asm)
        ld a,(show_pending)
        or a
        jr z,iv_clock
vh_applied:                     ; (the checks' breakpoint: a tick's display is now set, RAM matches it)
        xor a
        ld (show_pending),a
        ld (flip_wait),a
iv_clock:                       ; (TM1: the TIME counts logic ticks now: msx/frame.asm tk_go, msx/hud.asm hud_clock)
        pop de
        if V9K                  ; (RH2, F2) inside the V9990's blank work (msx/v9k/v9r.asm v9_irq, V9_BUSY bit 0): the
        ld a,(V9_BUSY)          ; music after it (bit 7: due; v9_irq calls snd_isr at its end), so that the sprite
        or a                    ; table, the columns and the overlays keep to the blank (a tune's notes on the OPL4
        jr z,snd_isr            ; took 55 lines there)
        ld a,081h
        ld (V9_BUSY),a
        ret
        endif
snd_isr:                        ; the music (msx/sound.asm in bank SND_BANK at 8000h, the SCC's
        if V9K                  ; registers at 9800h with it), then the main program's banks back.
        ld hl,SND_RUN           ; It runs with interrupts on (up to 90 lines at a tune's notes): the
        ld a,(hl)               ; effects' line interrupts come through, and map back the shadows,
        inc (hl)                ; the music's own meanwhile (msx/sound.asm map_sa); the main
        or a                    ; program's on the stack. (SR1, V9K) The re-entry guard: every caller
        ret nz                  ; enters with the interrupts off (iv_clock, msx/v9k/v9r.asm v9_irq,
        endif                   ; msx/far3.asm fis2, far9.asm bis1, far13.asm nis2). A call while a
        ld hl,(sh_8)            ; tick runs (at a tune's start on the OPL4: a V9958 VBL through
        push hl                 ; iv_clock, or v9_irq's deferred call) only counts one more tick due
        ld a,SND_BANK           ; in SND_RUN and returns: no bank changed, no driver code run (a tick
        ld (sh_8),a             ; run inside another cut its FM address/data pairs: M1J). The running
        ld (BANK_8000),a        ; call's snd_tick (msx/sound.asm x_snd_run) runs the ticks counted
        ei                      ; meanwhile at its end, one after another, the interrupts off between
        call snd_tick           ; them; then the banks back
        di
        pop hl
        ld (sh_8),hl
        if V9K
        jp pcm_back             ; (SR1) the banks back from sh_a and sh_8, as below (the fixed code's room)
        else
        ld a,h
        ld (BANK_A000),a
        ld a,l
        ld (BANK_8000),a
        ret
        endif

iv_vert:                        ; (the vertical maps) R#23: the tick's with its display; the R#19s'
        ld a,(show_pending)     ; offset; the V9958's R#2, the ring's pages (the split's page 3 before)
        or a
        jr z,ivv1
        ld a,(nx_r23)
        ld (cur_r23),a
ivv1:
        if V9K                  ; (m2e) the V9990 edition's V9958 keeps the boot's message on the vertical maps too: no
        ret                     ; R#23, R#2 or r19_adj (R#23 stays 0, r19_adj isr_install's 256 - VIEW_Y). The three bytes
        nop                     ; of the MSX2 edition's ld a,(cur_r23), so that nothing after moves; map 1 never comes
        nop                     ; here (st_flags bit 0: msx/v9k/v9ovf.asm, docs/V9990_PLAN.md M2E)
        else
        ld a,(cur_r23)
        endif
        out (VDP_CTRL),a
        ld a,080h+23
        out (VDP_CTRL),a
        ld a,(cur_r23)
        sub VIEW_Y
        ld (r19_adj),a
        ld a,(is9958)
        or a
        ret z
        ld a,03Fh
        out (VDP_CTRL),a
        ld a,080h+2
        out (VDP_CTRL),a
        ret
iv_fh:                          ; S#1 read: an FH latched meanwhile acknowledged (robocop2's iv_list), then
        if V9K                  ; (m2e) none in the V9990 edition: R#23 never changes there (iv_vert), so no FH comes
        ret                     ; from it (the two bytes of ld a,1; map 1 never comes here)
        nop
        else
        ld a,1                  ; S1_GAP turns before R#15 = 0: in 9-22 frames of 2,400 (test89, maps 2 and
        endif
        out (VDP_CTRL),a        ; 3) an FH had risen in the vertical blank, and the write came 4.7 us after
        ld a,08Fh               ; the read that took it (the Hotbit lost writes closer than 21/29 us)
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        ld b,S1_GAP
ivf1:
        djnz ivf1
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        ret

sw_arm:                         ; (cf4b; the VBL's and the effects' line interrupts, interrupts off) the switch
        if V9K                  ; (K4d) never in the V9990 edition: the V9958 keeps the boot's message, and on the R800
        ret                     ; SW_RAM holds no routine (msx/isrfar.asm x_isr_copy copies sw_isr_rom for the Z80 only)
        else
        ld a,(SW_DUE)           ; due this frame before the line interrupt armed (LAST_R19; maps 1 and 5: R#19
        or a                    ; in the display's order, no wrap; the effects' lines kept apart, msx/swfar.asm
        ret z                   ; pl_snap): its line interrupt in that one's place, ISR_RAM's head its routine
        ld hl,LAST_R19          ; (sw_isr, which arms the other again: sw_rearm)
        cp (hl)
        ret nc
        out (VDP_CTRL),a
        ld a,080h+19
        out (VDP_CTRL),a
        ld a,0C3h
        ld (ISR_RAM),a
        ld hl,SW_RAM
        ld (ISR_RAM+1),hl
        ret
        endif                   ; (D1) the MSX2 path above is dead in the V9990 edition: assembled out (room)
sw_pcm:                         ; (cf4b; PCM_ISR, its FH just read) the switch due on this very line (the
        ld a,(SW_DUE)           ; planner put it on an effects' line, whose refill runs 6-17 lines: msx/
        or a                    ; swfar.asm pl_snap): table B's R#5 first, its first byte about 130 T-states
        ret z                   ; after the read of S#1 (the Hotbit's 29 us)
        ld hl,LAST_R19
        cp (hl)
        ret nz
        ld a,(CUR_R5)
        xor 028h
        out (VDP_CTRL),a
        ld a,080h+5
        out (VDP_CTRL),a
        xor a
        ld (SW_DUE),a
        ret
sw_rearm:                        ; (sw_isr) the line interrupt the switch took the place of: R#19 and ISR_RAM's
        ld a,(LAST_R19)         ; head (the effects' routine or the split's, msx/sound.asm head_pcm, arm_split)
        out (VDP_CTRL),a
        ld a,080h+19
        out (VDP_CTRL),a
        ld a,(pcm_head)
        or a
        jr z,c4b1
        ld a,0C3h
        ld (ISR_RAM),a
        ld hl,PCM_ISR
        ld (ISR_RAM+1),hl
        ret
c4b1:
        ld hl,(isr_head)
        ld (ISR_RAM),hl
        ld a,(isr_head+2)
        ld (ISR_RAM+2),a
        ret

pcm_vbl_go:                     ; (isr_vbl) the effects' requests and the VBL's refill (msx/sound.asm)
        ld a,SND_BANK
        ld (BANK_8000),a
        call pcm_vbl
        jr pcm_back
pcm_fline:                      ; (the front's line interrupt: msx/far3.asm fisr_rom) the effects' refill:
        ld a,SND_BANK           ; event PCM_SPL at FR_R19S (the split's in the game), else a line's
        ld (BANK_8000),a
        ld a,(pcm_ev)
        cp PCM_SPL
        jr z,pfl5
        call pcm_line
        jr pcm_back
pfl5:
        call pcm_split
        jr pcm_back
pcm_split_go:                   ; (after the split's writes, both CPUs) their refill, R#19 for the next
        ld a,SND_BANK
        ld (BANK_8000),a
        call pcm_split
pcm_back:
        ld a,(sh_a)
        ld (BANK_A000),a
        ld a,(sh_8)
        ld (BANK_8000),a
        ret


en_sfx:                         ; A = an event of the working slot's enemy: its sound (msx/sound.asm)
        ld hl,en_snd
snd_far:                        ; HL = an entry of msx/sound.asm, A its argument: run with bank 3Fh at
        ex af,af'               ; 8000h (map8), the main program's bank back after (AF' not kept)
        ld a,(sh_8)
        push af
        ld a,SND_BANK
        call map8
        ex af,af'
        call jp_hl
        pop af
        jp map8
jp_hl:
        jp (hl)

sfx:                            ; A = an arcade sound command (msx/sound.asm's sfx_tab): queued for the
        if LAB == 61            ; (lab 61, never shipped: SPD1's bound, no effect queued: the PCM's cost)
        ret
        endif
        push af                 ; VBL (a full ring drops it); all registers kept
        push bc
        push hl
        ld c,a
        ld a,(sfx_qt)
        ld l,a
        inc a
        and 7
        ld b,a
        ld a,(sfx_qh)
        cp b
        jr z,sfx_x
        ld h,0
        push de
        ld de,sfx_qb
        add hl,de
        pop de
        ld (hl),c
        ld a,b
        ld (sfx_qt),a           ; (after its byte: the VBL reads only what is written)
sfx_x:
        pop hl
        pop bc
        pop af
        ret

pump:                           ; (in the tick's long loops) the motorcycle's job (msx/bikevdp.asm): its
        push af                 ; next command when the VDP is idle and no column is being drawn, every
        push bc                 ; register but IX and the caller's banks kept. The feeder runs between the
        ld bc,(cmd_left)        ; tick's stages only: the VDP waited for it up to 17 ms at a time (test42).
        ld a,(cmd_redo)         ; First a stopped command or a cut one's next band (msx/vdp.asm vdp_busy
        or b                    ; issues them), from here too since test46
        or c
        jr z,pmp_0
        call vdp_busy           ; (b6i: a band still running, or the next one just issued, ends the pump:
        rrca                    ; its second poll below could only find the VDP busy too)
        jr c,pmp_x
pmp_0:
        ld a,(ED_PH+6)          ; (since test70 a grenade's job, 32 on, and ED-209's picture's, ex_job, too:
        cp 32                   ; theirs took a command a feed_step, 4-5 ticks a job.) FIX28: a step may
        jr nc,pmp_j             ; move the VRAM address (map 3's slabs load a tile, tc_get): pmp_fd tells
        ld a,(ex_job)           ; the streams of VRAM writes that call the pump to set theirs again
        or a
        jr z,pmp_x
pmp_j:
        ld a,(cj_row)
        cp CJ_END
        jr nc,pmp_k
        ld a,(bp_in)            ; (a column being drawn: only a mover's job let into the V9938's page
        or a                    ; build, F5's b3b)
        jr z,pmp_x
pmp_k:
        call vdp_busy
        rrca
        jr c,pmp_x
        push de
        push hl
        push iy
        ld hl,(sh_8)            ; (sh_8, sh_a)
        push hl
        ld a,FAR_BANK
        call mapa
        call ed_feed
pmp_fed:                        ; (b6d: msx/van.asm x_vb_feed knows the pump's call by this return address)
        pop hl
        ld a,l
        call map8
        ld a,h
        call mapa
        ld a,1                  ; (FIX28) a job's step ran: the caller's VRAM address may have moved
        ld (pmp_fd),a
        pop iy
        pop hl
        pop de
pmp_x:
        pop bc
        pop af
        ret

vpoll:                          ; (b6i) while map 2's van fights (its two pages on, vf_on) and the VDP is idle:
        push af                 ; the pump (the van's next band or job step); else nothing. Every register kept.
        ld a,(vf_on)            ; msx/frame.asm tk_go calls it after en_update and before edt: the tick went
        or a                    ; 19 ms there without a poll (the field slots, fo_tick, cr_tick) while the VDP
        jr z,vpl_x              ; stood idle with the van's next command ready (37 % of the fight on the
        ld a,2                  ; HB-F1XDJ). More polls (the field slots' loop, the sprite budget) cost more
                                ; ticks than they gave pictures (b6i labs p1c, p4c)
        di
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)         ; S#2 (R#15 left 2, as vdp_busy leaves it)
        ei
        rrca
        jr c,vpl_x
        pop af
        jp pump
vpl_x:
        pop af
        ret

map8:                           ; A at 8000h-9FFFh, A000h-BFFFh: every bank switch of the main program
        ld (sh_8),a             ; goes through these (the VBL's sound maps its own banks, then these
        ld (BANK_8000),a        ; back; the shadow first: an interrupt in between finds it right)
        ret
mapa:
        ld (sh_a),a
        ld (BANK_A000),a
        ret

; --- FAR5 (msx/far5.asm, the engine bank) from FAR's ED-209 code: the motorcycle's VDP picture
; (msx/bikevdp.asm, FAR's until room r1). bk_tick_w (et_w0) and bk_clear_w (bm_load): FAR5 mapped, the
; entry run, FAR mapped back (A and HL spent). bk_feed_w (x_ed_feed, A = the job's step): FAR5 mapped and
; its entry jumped to; it returns to x_ed_feed's caller (pump, which maps its banks back, or x_edf)
bk_tick_w:
        ld hl,bk_tick5
        jr bkw_go
bk_clear_w:
        ld hl,bk_clear5
bkw_go:
        ld a,FAR5_BANK
        call mapa
        call jp_hl
        ld a,FAR_BANK
        jp mapa
bk_feed_w:
        push af
        ld a,FAR5_BANK
        call mapa
        pop af
        jp bk_feed5
f6_call:                        ; (b4h, FAR5's msx/drumvdp.asm) HL = an entry of FAR6: run with FAR6 at A000h, then
        ld a,FAR6_BANK          ; FAR5 back (A spent; the flags, BC, DE, HL as the entry left them)
        call mapa
        call jp_hl
        ld a,FAR5_BANK
        jp mapa

bb_call:                        ; (F5's b6, msx/ed209.asm in FAR) HL = an entry of the map's boss bank (st_bbank):
        push af                 ; run with it at A000h, A kept for it, then FAR back (A and the flags as the
        ld a,(st_bbank)         ; entry left them)
        call mapa
        pop af
        call jp_hl
        push af
        ld a,FAR_BANK
        call mapa
        pop af
        ret

bk_ai_x:                        ; (msx/thrower.asm x_ai3, type $05; F5's b5b) map 1: msx/bike.asm x_bk_ai (RAM3);
        ld a,(st_map)           ; maps 2-7: FAR7's msx/bike2.asm (map 2's rules: the cell 72 px ahead, the
        cp 2                    ; walls' restart), A000h left on FAR7 (as tyx leaves the type bank)
        jp c,bk_ai
        ld a,FAR7_BANK
        call mapa
        jp bk2_ai

pc_get:                         ; (F5's b5b, FAR7's msx/pieces.asm) HL -> a row's pool entry (bank, offset), A: 0
        push de                 ; RoboCop's pool, else the enemies'; DE -> a 32-byte buffer, C = a line, B = the
        push bc                 ; lines (1-16): the pattern's bytes C.. and 16 + C.. into the buffer's C.. and
        or a                    ; 16 + C..; then FAR7 back at A000h (8000h kept; AF, BC, DE, HL spent)
        jr nz,pgt_e
        call pool_src
        jr pgt_1
pgt_e:
        call pool_src_e
pgt_1:
        pop bc
        ld h,0
        ld l,c
        add hl,de               ; HL -> the pattern's line C
        pop de
        ex de,hl
        push bc
        ld b,0
        add hl,bc
        ex de,hl                ; DE -> the buffer's line C
        pop bc
        push bc
        push de
        push hl
        ld c,b
        ld b,0
        ldir                    ; (the left column's lines)
        pop hl
        ld bc,16
        add hl,bc
        ex de,hl
        pop hl
        add hl,bc
        ex de,hl                ; (the right column's)
        pop bc
        ld c,b
        ld b,0
        ldir
        ld a,FAR7_BANK
        jp mapa

pc_fuse:                        ; (F5's b5b, FAR7's msx/pieces.asm) HL -> a row's pool entry, A: 0 RoboCop's pool,
        push de                 ; else the enemies'; DE -> its left column's keep bytes, IX -> its right column's
        push bc                 ; (8000h), C = its first line, B = the lines (1-16), PC_VA its pattern's line C in
        or a                    ; VRAM: each line's byte ANDed with its keep byte, straight to the VDP (no buffer);
        jr nz,pfu_e             ; then FAR7 back at A000h (AF, BC, DE, HL spent)
        call pool_src
        jr pfu_1
pfu_e:
        call pool_src_e
pfu_1:
        pop bc
        ld h,0
        ld l,c
        add hl,de               ; HL -> the pattern's line C
        pop de
        push bc
        push hl
        ld hl,(PAL_RAM+SDR_PC+PC_VA)
        ld a,7
        call vram_ati
        pop hl
        pop bc
        push bc
        push hl
pfu_2:
        ld a,(de)               ; (56 T-states a byte)
        and (hl)
        out (VDP_DATA),a
        inc hl
        inc de
        djnz pfu_2
        ld hl,(PAL_RAM+SDR_PC+PC_VA)
        ld de,16
        add hl,de
        ld a,7
        call vram_ati
        pop hl
        add hl,de               ; (the right column's)
        pop bc
        push ix
        pop de
pfu_3:
        ld a,(de)
        and (hl)
        out (VDP_DATA),a
        inc hl
        inc de
        djnz pfu_3
        ld a,FAR7_BANK
        jp mapa

far4_go:                        ; (FAR2's set-up, msx/gameinit_far.asm) HL = an entry of FAR4 (msx/far4.asm,
        ld a,FAR4_BANK          ; the set-up bank): run with FAR4 at A000h, then FAR2 back (A spent)
far_go:                         ; (the same, A = the bank: the map's type bank's ty_init)
        call mapa
        call jp_hl
        ld a,FAR2_BANK
        jp mapa

        if M6_ON
b6_spg:                         ; (M6c3c) the split's refill call (msx/isrfar.asm isr_rom, isr8v_rom), pointed here in their
        call pcm_split_go       ; RAM copy at map 6's spawn on the V9958 (msx/boss6.asm b6_isrp; FAR2 has no room): then
        ld a,FAR20_BANK         ; FAR20's hook (msx/boss6.asm x_b6_sk), its bank put back from sh_a
        ld (BANK_A000),a
        call b6_sk
b6_skd:                         ; (A 1: a band issued; the lab's beam probe)
        ld a,(sh_a)
        ld (BANK_A000),a
        ret
        endif
fx_keep:                        ; (b6h) HL = a routine of the fixed code that may leave another bank at A000h
        ld b,a                  ; (en_spawn's FAR4 and type bank, en_step's type bank: msx/van.asm's riders, run
        ld a,(sh_a)             ; from the boss bank): run with A as given, then the caller's bank there again, as
        push af                 ; f4_keep (B spent first)
        ld a,b
        jr fk_go
f4_keep:                        ; (b6v) HL = an entry of FAR4: run with FAR4 at A000h, then the caller's bank there
        ld a,(sh_a)             ; again (gn_copy in any bank, msx/van.asm in the boss bank): the entry's A, flags
        push af                 ; and DE kept (BC spent)
        ld a,FAR4_BANK
        jr fk_map
fx_far:                         ; (ROOM1) the far-to-far call: A = a far bank, HL = an entry there, called from code
        ld b,a                  ; in another far bank (or anywhere): run with that bank at A000h, then the caller's
        ld a,(sh_a)             ; bank back. C, DE, HL, IX, IY go in as given, A = the bank (B spent); A, F, DE, HL,
        push af                 ; IX, IY come back as the entry leaves them (BC spent: fk_go). The caller's bank is
        ld a,b                  ; read from sh_a and kept on the stack, so calls nest. Each switch is mapa's two
fk_map:                         ; stores inline (B1, SPD3: sh_a written before the bank register, as mapa does: the
        ld (sh_a),a             ; VBL's sound saves and maps back sh_8, sh_a, pcm_back maps sh_a's bank). Its cost:
        ld (BANK_A000),a        ; 167 T from the caller's call to its return (233 T before B1), besides the entry's
fk_go:                          ; own code; 184 T with the caller's ld a and ld hl (a call within one bank: 17 T)
        call jp_hl
        pop bc
        push af
        ld a,b
        ld (sh_a),a
        ld (BANK_A000),a
        pop af
        ret

cold_jp:                        ; HL = an entry of the cold code (msx/cold_far.asm: room r2's FAR4, FAR19 since ROOM1):
        push af                 ; jumped to with FAR19 at A000h, A and F kept; its own ret returns to the caller's
        ld a,FAR19_BANK         ; caller, FAR19 left mapped (a call into a far bank maps its own bank first:
        call mapa               ; the callers are the tick's, whose next far call maps its own)
        pop af
        jp (hl)

pal_of:                         ; HL -> the shown grade's 32 palette bytes (the map's grades: pal_base,
        ld a,(grade)            ; msx/far4.asm x_map_set)
        rrca
        rrca
        rrca                    ; x 32 (the grade < 8)
        ld l,a
        ld h,0
        ld de,(pal_base)
        add hl,de
        ret

        if RBV
; --- (RD2) map 5's dome robots' list to its end, the Z80 waiting (msx/rbjob.inc): at their tick's start (msx/far23.asm
; x_rb_tick, RB_SAV then free again) and before a picture is shown (msx/frame.asm picture). Its commands as the pump issues
; them (x_ed_feed's job RB_JOB first), whenever the VDP is idle; every register and the caller's banks kept. (RD3b) A list
; built while another job held the channel (RJ_CH, ed_job that job's) is drained with that job's last commands first
rb_drain:
        push af
        push bc
        push de
        push hl
        push ix
        push iy
        ld hl,(sh_8)            ; (sh_8, sh_a)
        push hl
        ld bc,0                 ; (a guard: 65536 polls)
rbd1:
        ld a,(RJ_CH)            ; (RD3b) a list waiting (the job holding the channel served first, to its end), or
        or a                    ; under way
        jr z,rbd_x
        dec bc
        ld a,b
        or c
        jr z,rbd_x
        push bc
        call vdp_busy
        rrca
        jr c,rbd2
        ld a,FAR_BANK
        call mapa
        call ed_feed
rbd2:
        pop bc
        jr rbd1
rbd_x:
        pop hl
        ld a,l
        call map8
        ld a,h
        call mapa
        pop iy
        pop ix
        pop hl
        pop de
        pop bc
        pop af
        ret
        endif
