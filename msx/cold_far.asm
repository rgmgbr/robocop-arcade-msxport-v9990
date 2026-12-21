; msx/cold_far.asm (included by msx/far19.asm since ROOM1; msx/far4.asm, the set-up bank FAR4, from room r2,
; 2026-11-14): the fixed
; code's cold parts, moved without a change of code: what runs at an event, never every tick of play
; (RoboCop's death, an enemy's spawn, a death's first step) and at the start (the VDP's detection).
; The fixed code reaches them through msx/isr.asm cold_jp (FAR19 mapped at A000h, A kept, the entry
; jumped to: its own ret returns to the stub's caller) and leaves FAR19 mapped, as every far call of
; the tick leaves its bank (a call into a far bank maps its own bank first). They call only fixed code
; that keeps A000h (sfx, time_init, sp_rec, en_sfx, gnd_probe) and never a type bank's hook (tyx:
; msx/enemies.asm en_spawn keeps those in the fixed code).

; --- RoboCop's death (msx/robocop.asm st_dying, his state 6: player_st6 $17E80): no control; the
; whole-body frames $22 and $23, 8 ticks each (player_frames' $19174), then a new life at his place
; (player_restart $3D78)
x_st_dying:
        ld a,(r_f237)
        bit 7,a
        jr nz,sd1
        or 080h
        ld (r_f237),a
        xor a
        ld (r_dphase),a
        ld (r_dtick),a
        ld (r_hurt),a
        ld a,03Eh               ; (player_st6: sound $3E)
        call sfx
sd1:
        ld a,(r_dphase)
        add a,022h
        ld (r_body),a
        ld a,(r_dtick)
        inc a
        and 7
        ld (r_dtick),a
        ret nz
        ld a,(r_dphase)
        inc a
        and 1
        ld (r_dphase),a
        ret nz
        ld hl,lives             ; the last life: the game over (msx/far2.asm), his last frame held
        if INVULN
        inc (hl)                ; (a cheat build, --invuln: a death that still comes takes no life)
        endif
        dec (hl)
        jr nz,sd_life
        ld a,FL_OVER
        ld (flow),a
        ld a,1
        ld (r_dphase),a
        ld a,023h
        ld (r_body),a
        ret
sd_life:
        if V9K                  ; (M1C) the arcade's closing shutter at a continue (player_restart $3D78: shutter_close
        ld a,(st_map)           ; $2A1A) over the death's last picture: its $30 (this one) once the shutter is ready, the
        cp 3                    ; rows 3 frames after it; the display then held black till the new life's first picture,
        ld a,FAR30_BANK         ; which msx/game.asm opens (msx/v9k/v9boot.asm v9b_lclose, v9b_lopen; jy2: map 4's
        ld hl,FAR_AT+45         ; FAR35's r4_lcl; nf2: map 3's by it, FAR41's)
        jr c,sdl1
        ld a,FAR35_BANK
        ld hl,r4_lcl35
sdl1:   call fx_far
        else
        ld a,030h
        call sfx
        endif
        call time_init          ; a new life: the stage's time again (player_restart $3D78), full energy,
        ld a,(r_emax)           ; INVUL ticks without losses; his place, his gun and the stage as they
        ld (r_energy),a         ; were (player_vars $3A74: state 0, aim right; the energy: its maximum, UX1b)
        ld a,INVUL
        ld (r_invul),a
        xor a
        ld (r_state),a
        ld (r_f236),a
        ld (r_f237),a
        ld (r_hurt),a
        ld a,2
        ld (r_aim),a
        if V9K                  ; (JYSTAND) he stands when the window opens, not as he died (sdl_st, at msx/far19.asm's end). In these
        jp sdl_st               ; six bytes' room: maps 1 and 2 keep every other byte at its place (tools/v9k/jy5/r12code.py)
        ds 3,0
        else
        ld a,8
        ld (r_dir),a
        ret
        endif

; --- an enemy's spawn (msx/enemies.asm en_spawn, obj_spawn $2822): A = a record (bit 7: a gunman's
; replacement): the enemy from it in the working slot, the object from zero, then the record's fields,
; frame 1. IX -> the record at 8000h (sp_rec) on the return: en_spawn's type hooks read it there.
x_en_spawn:
        push af                 ; (FIX49) map 1's virtual object slot (msx/omirror.asm x_omsp)
        ld c,a
        ld a,FAR18_BANK
        ld hl,omsp18
        call fx_far
        pop af
        push af
        and 07Fh
        call sp_rec
        ld hl,en_on
        ld b,SL_LEN
esp1:
        ld (hl),0
        inc hl
        djnz esp1
        ld a,(ix+0)
        ld (en_type),a
        ld a,(ix+1)
        ld (en_var),a
        ld l,(ix+6)
        ld h,(ix+7)
        ld (en_x),hl
        ld l,(ix+8)
        ld h,(ix+9)
        ld (en_y),hl
        ld a,(ix+10)
        ld (en_pal),a
        ld a,(ix+11)            ; (its energy: the record's on the build's Difficulty, energy_by_difficulty
        ld (en_hp),a            ; $5E18 applied by tools/spawnlist.py --diff)
        ld a,(ix+12)
        ld (en_f1e),a
        ld a,1
        ld (en_frame),a
        ld (en_on),a
        pop bc                  ; B = the record as queued
        ld a,(ix+0)             ; a gunman up high: a replacement has energy 1 on every Difficulty and
        cp 002h                 ; none of its own (obj_02_again $6A02); a record whose first action
        ret nz                  ; (+$18) is $Ex keeps its number + 1 in en_hitp (his punch's flag,
        ld a,b                  ; which the gunman's en_hits never uses) for one (en_damage: rp_add;
        add a,a                 ; every $Ex record of maps 1-7 is $E1: one replacement)
        jr c,esp2
        ld a,(ix+13)
        and 0F0h
        cp 0E0h
        ret nz
        inc b
        ld a,b
        ld (en_hitp),a
        ret
esp2:
        ld a,1
        ld (en_hp),a
        ret

; --- a death's first step (msx/enemies.asm en_death, obj_step6: at each pose's start, en_dtick 0): the
; cry at the first pose (type $01 on the street $48, else $49; $02 $49), and type $01 killed off the
; street a falling type $02 (o1_dies)
x_ed_first:
        ld a,(en_dstep)
        or a
        call z,ed_cry
; type $01's death's first step (obj_step6): killed off the street (the ground under it not $81: the
; ledge) it becomes a falling type $02 (y - 32, variant 1) with the gunman's death (map 2's rules, F5's
; b1: with $01's hop, through the $82 floors to the street or out of the view; T1-10). In slot 1 only:
; the gunman's falling frame has 14 sprite rows, the street slot 12 pattern slots (a street thug
; killed in a jump's air keeps its own death and falls to the street: docs/PORT_PLAN.md).
o1_dies:
        ld a,(en_type)
        cp 001h
        ret nz
        ld a,(en_dstep)
        or a
        ret nz
        ld a,(cur_slot)
        or a
        jr z,o1d_st
        ld hl,(en_x)
        ld de,(en_y)
        inc de
        call gnd_probe
        cp 3
        ret z
        ld a,002h
        ld (en_type),a
        ld a,(en_var)           ; variant 1 (map 2's rules, bit 7 kept: its hop's speeds go on, gm_ai keeps
        and 080h                ; the x speed; map 1: it falls from y speed 0)
        or 1
        ld (en_var),a
        ld a,1
        ld (en_air),a
        ld hl,(en_y)
        ld de,-32
        add hl,de
        ld (en_y),hl
        ld a,(en_var)
        rla
        ret c
        ld hl,0
        ld (en_vy),hl
        ret
o1d_st:                         ; (the street slot on map 2's rules, T1-10, F5's b3: killed off the street, en_var
        ld a,(en_var)           ; bit 7 from o1_off) the arcade's arc, its $02 32 px higher: the same y - 32
        rla                     ; with $01's own frames (the slot's 12 pattern slots), through the $82 floors
        ret nc                  ; to the street $81 where the hop carries it there (from x 859: 772, 479)
        ld hl,(en_y)
        ld de,-32
        add hl,de
        ld (en_y),hl
        ret
ed_cry:                         ; (obj_step6's first step) its cry: for type $01 the street under it or
        ld a,(en_type)          ; not (msx/sound.asm x_en_snd: events 1, 2)
        cp 001h
        ld a,1
        jp nz,en_sfx
        ld hl,(en_x)
        ld de,(en_y)
        inc de
        call gnd_probe
        cp 3
        ld a,1
        jp z,en_sfx
        inc a
        jp en_sfx

; --- the VDP (msx/game.asm restart, after the RAM's clear: msx/vdp.asm's until room r2)
x_vdp_detect:                   ; (B lost) S#1's ID; then S1_GAP turns before R#15 = 0 (IE1 is off here, so
        ld a,1                  ; no FH is latched, but the Hotbit lost writes made right after a read of
        out (VDP_CTRL),a        ; S#1 that took one: a lost R#15 = 0 would leave S#1 to the BIOS's
        ld a,08Fh               ; interrupt routine, whose reads of S#0 then never take the VBL)
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        rrca
        and 01Fh
        ld (is9958),a
        ld b,S1_GAP
vdd1:
        djnz vdd1
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        ret

        if V9K
; --- (HR1) the neutral interrupt routine (msx/equ.inc NIM_TAB), from here to the game's next own one: every restart passes
; here with the interrupts off, before anything turns them on
nim_on: ld hl,NIM_TAB
        ld de,NIM_TAB+1
        ld bc,256
        ld (hl),NIM_VEC
        ldir
        ld hl,nim_rom
        ld de,NIM_RUN
        ld bc,16
        ldir
        ld a,NIM_TAB/256
        ld i,a
        im 2
        ret
nim_rom:                        ; (at NIM_RUN: R#15 is 0 here, as the BIOS's routine needed it; IE1 and the V9990's are off)
        push af
        in a,(VDP_CTRL)
        pop af
        ei
        ret
nim_r1: ds NIM_VEC*257-NIM_RUN-(nim_r1-nim_rom), 0
        jp NIM_RUN              ; (at NIM_VEC x 257)
nim_r2:
        if (nim_r2-nim_rom != 16) | (NIM_VEC*257+3 != NIM_TAB) | (NIM_RUN+16 != NIM_TAB)
        error "msx/cold_far.asm: the neutral interrupt routine is not the 16 bytes under its table"
        endif
        endif

; --- (TRB1) the Z80's turbo, used when the machine has one (the user's decision, 2026-11-28): the Panasonic MSX2+
; FS-A1WX, FS-A1WSX and FS-A1FX at 5.37 MHz (switched I/O ID 8: port 41h bit 0 = 0 for 5.37 MHz, bit 2 = 0 when the
; turbo exists, map.grauw.nl's I/O ports and openMSX's MSXMatsushita), and the OCM-PLD machines (1chipMSX, Zemmix Neo,
; SX-2, SM-X: their ID 212 answers 2Bh, and their own ID 8 is the Panasonic's, KdL's swioports.vhd). The turbo is the
; main program's only: the game's interrupt routines run at the standard clock (x_tb_isr's stubs), so the split, the
; switch and the effects' line events keep the 3.58 MHz timing they were measured with; the front, the bonus rounds,
; the set-up and the ending run at 3.58 MHz too. docs/SPEED_PLAN.md section 13; build/archive/m2/pace/trb1.md.
x_vdp_tb:                       ; (msx/far19.asm j_vdp_det19: restart's, interrupts off) the standard clock at every
        ld a,(TB_KIND)          ; restart (ID 8 selected since x_tb_detect: port 41h bit 0 = 1, 3.58 MHz, before
        and 3                   ; x_vdp_detect's S1_GAP turns; the game's interrupts give the turbo back, msx/isrfar.asm
        jr z,xvt1               ; xic_tb), the VDP's ID, then the turbo looked for at the first restart after power-on
        ld a,1
        out (041h),a
xvt1:
        call x_vdp_detect
        if V9K
        ld a,FAR30_BANK         ; (K3c) the V9990 (msx/v9k/v9boot.asm v9b_boot)
        ld hl,FAR_AT
        call fx_far
        call nim_on
        endif
        ld a,(TB_KIND)
        or a
        ret nz
x_tb_detect:
        ld hl,PW_RAM            ; (PW1) the OPL4 start-up's bytes (msx/ram.inc PW_RAM) zeroed once a power-on or a reset
        ld b,PW_LEN             ;   (TB_KIND 0, msx/turbor.asm cpu_detect), so that the next opl_init is the boot's
xtd0:   ld (hl),0
        inc hl
        djnz xtd0
        ld a,080h               ; none, unless found below
        ld (TB_KIND),a
        ld a,(cpu_r8)
        or a
        ret nz                  ; the turbo R: the R800 (msx/turbor.asm)
        ld a,(is9958)
        or a
        ret z                   ; the V9938: none (TB_RAM is its cmd_stopg copy's room)
        in a,(0AAh)
        and 0F0h
        or 4
        out (0AAh),a            ; keyboard row 4
        in a,(0A9h)
        and 8
        ret z                   ; N held at power-on: no turbo, the switched I/O ports never touched
        in a,(040h)
        cpl
        ld c,a                  ; the switched device selected now (its ID; 0 when none answers)
        ld b,081h
        ld a,0D4h
        out (040h),a
        in a,(040h)
        cp 02Bh
        jr nz,xtd_p
        ld a,1                  ; an OCM-PLD: smart command 01h, Turbo Pana Redirection off (KdL's default), so that
        out (041h),a            ; its ID 8 gives the true 5.37 MHz, not the custom speed
        inc b
xtd_p:
        ld a,8
        out (040h),a
        in a,(040h)
        cp 0F7h
        jr nz,xtd_none
        in a,(041h)
        and 4
        jr nz,xtd_none          ; ID 8 without the turbo (the turbo R, the other Panasonic machines)
        push bc
        ld a,1
        out (041h),a            ; 3.58 MHz
        call tb_count
        push hl
        xor a
        out (041h),a            ; 5.37 MHz
        call tb_count
        ld a,1
        out (041h),a            ; 3.58 MHz again (the front's)
        pop de                  ; DE: the count at 3.58 MHz, HL: with the turbo
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l                  ; 4 x the turbo's
        ld h,d
        ld l,e
        add hl,hl
        add hl,hl
        add hl,de               ; 5 x the standard's
        or a
        sbc hl,bc
        jr nc,xtd_off           ; the turbo's count at most 1.25 times: the clock did not change
        add hl,bc
        add hl,de
        add hl,de               ; 7 x
        or a
        sbc hl,bc
        pop bc
        jr c,xtd_none           ; over 1.75 times: another clock (a custom speed), not this one
        ld a,b
        ld (TB_KIND),a          ; ID 8 stays selected: the stubs switch through its port 41h
        ret
xtd_off:
        pop bc
xtd_none:
        ld a,c
        out (040h),a            ; the device that was selected (map.grauw.nl's example)
        ret

tb_count:                       ; HL = the turns of a 264-T loop (with the M1 waits) from one VBL flag (S#0 bit 7, R#15 0,
        in a,(VDP_CTRL)         ; interrupts off) to the next: 226 a frame at 3.58 MHz and 60 Hz, 339 at 5.37 MHz
tbc0:
        in a,(VDP_CTRL)
        rlca
        jr nc,tbc0
        ld hl,0
tbc1:
        ld b,16
tbc2:
        djnz tbc2
        inc hl
        in a,(VDP_CTRL)
        rlca
        jr nc,tbc1
        ret

x_tb_isr:                       ; (msx/isrfar.asm x_isr_copy through fx_far, a turbo found) the stubs into TB_RAM; the
        ld hl,tb_stubs          ; split's, the switch's and the effects' routines enter through them and leave through
        ld de,TB_RAM            ; tbs_out (their copies in RAM only: the ROM's bytes and the other machines' unchanged)
        ld bc,TB_LEN
        ldir
        ld hl,ISR_RAM+1
        ld de,TB_RAM
        call xti_jp
        ld hl,SW_RAM+1
        ld de,TB_RAM+tbs_sw-tb_stubs
        call xti_jp
        ld hl,PCM_ISR+4
        ld de,TB_RAM+tbs_pc-tb_stubs
        call xti_jp
        ld de,TB_RAM+tbs_out-tb_stubs
        ld hl,ISR_RAM+TB_SPEI
        call xti_jp
        ld hl,SW_RAM+TB_SWEI
        call xti_jp
        ld hl,PCM_ISR+TB_PCEI
xti_jp:                         ; jp DE written at HL (over ld a,1 and out's first byte; over ei and reti)
        ld (hl),0C3h
        inc hl
        ld (hl),e
        inc hl
        ld (hl),d
        ret

tb_stubs:                       ; (run at TB_RAM) each routine's 10 bytes from its ld a,1 to its read of S#1, the
tbs_sp:                         ; standard clock first (ID 8's port 41h bit 0 = 1, with the A of R#15's 1): the split's
        ld a,1
        out (041h),a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1
        in a,(VDP_CTRL)         ; S#1
        jp ISR_RAM+11
tbs_sw:                         ; the switch's
        ld a,1
        out (041h),a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        jp SW_RAM+11
tbs_pc:                         ; the effects'
        ld a,1
        out (041h),a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        jp PCM_ISR+14
tbs_out:                        ; their exits: TB_MODE's clock (0, the turbo), then the routine's own ei and reti
        push af
        ld a,(TB_MODE)
        out (041h),a
        pop af
        ei
        reti
tbs_mode:
        db 0
TB_LEN:    equ $-tb_stubs
        if (TB_RAM+tbs_mode-tb_stubs-TB_MODE) | (TB_RAM+TB_LEN > SW_RAM)
        error "msx/cold_far.asm: the Z80 turbo's stubs past TB_MODE or into SW_RAM"
        endif

; --- a hostage killed (F5's b2; MAP2_TRUTH.md 5.5; msx/far6.asm ho_died asks for both)
; RoboCop's state 2 (player_st2 $17D9E): 49 ticks still, no control; then state 0 (its change asked in the
; 49th, made at the next tick's start). The arcade draws him standing (player_frames' state 2 at $19102: the
; walk's legs $18FF4, the lift $19060, then the torso $20), head down and gun lowered. Frame $20 is a torso
; (its pieces 32 px up, as $48's): maps 2-7's set holds it over his standing legs $0A in the whole-body slot
; $20 (F5's b4d, the user's yes: tools/msxsprites.py BODY_M27; legs $0A whatever the walk's step, the slot
; being one composition a facing). Stage 1's set keeps that slot as the torso alone (frozen: no hostage in
; map 1), so a map that does not show maps 2-7's set yet (spr_hb = SPR_BANK) keeps b2's nearest pose: the
; legs $0A with the torso $48, his gun not raised. player_st2 clears $FFB254-$FFB257 and leaves the hit's
; flash ($FFB25C) to run out: the hit that killed her shows him green in his first ticks bowed (MAME,
; pair_hostage), so r_hurt is kept (b2 cleared it).
x_st_two:
        ld a,(r_f237)
        bit 7,a
        jr nz,st2a
        or 080h
        ld (r_f237),a
        ld a,48                 ; ($FFB254: 48 down to 0, the change asked at 0)
        ld (st2_t),a
        ld a,8                  ; ($FFB244 8: no direction)
        ld (r_dir),a
        xor a
        ld (r_flash),a          ; (no muzzle flash: the torsos $20 and $48 have none)
        ld (r_flh),a
st2a:
        if V9K == 0
        ld a,(spr_hb)           ; (maps 2-7's set: its head is the delta's, msx/far4.asm x_map_set)
        cp SPR_BANK
        else
        ld a,(ms_set)           ; (m2a) the V9990 edition keeps spr_hb SPR_BANK: maps 2-7's set is ms_set's bit 0
        and 1                   ; (msx/far4.asm x_map_set), where spr_hb was the delta's (st3's heads too: maps 3-4)
        endif
        ld a,020h               ; (the whole-body slot $20: legs $0A, torso $20)
        jr nz,st2b
        ld a,0FFh               ; (stage 1's set: a pose, legs and torso)
st2b:
        ld (r_body),a
        ld a,00Ah
        ld (r_legs),a
        xor a
        ld (r_lift),a
        ld a,048h
        ld (r_torso),a
        ld hl,st2_t
        ld a,(hl)
        dec (hl)
        or a
        ret nz
        ld (hl),a
        ld (r_next),a           ; (state 0)
        ld hl,r_f236
        set 6,(hl)
        ret

; the scenery's shake (task_0f $3262: both tile layers' y +4, -4 ... for 30 ticks): on the vertical maps
; R#23 takes shk_y (msx/vdp.asm show_set) and every sprite row's y the same, so that the sprites stay
; where they are as the arcade's do. One value a picture, +4 and -4 in turn while shk_t counts (the
; arcade's one a tick: a picture of 2 or 3 ticks would show one of them only), 0 once it has run out.
; A row never lands on 216 (the table's end): 215.
x_shk_sat:
        ld a,(shk_t)
        or a
        jr nz,xss1
        ld (shk_y),a
        ret
xss1:
        ld a,(st_flags)         ; (the maps of one page: none, their R#23 is fixed; no hostage there yet)
        rrca
        ret nc
        ld a,(shk_y)
        cp 4
        ld a,4
        jr nz,xss2
        ld a,-4
xss2:
        ld (shk_y),a
        ld c,a
        ld a,(n_en)             ; (the enemies', his, the bullets' and his shots' rows in sat_buf)
        ld hl,n_robo
        add a,(hl)
        ld hl,n_eb
        add a,(hl)
        ld hl,n_sh
        add a,(hl)
        ld hl,sat_buf
        call xss_rows
        ld a,(mk_n)             ; (the ITEM marker's)
        ld hl,mk_rows
xss_rows:                       ; HL -> A rows, C = the offset: each row's y + C
        or a
        ret z
        ld b,a
xsr1:
        ld a,(hl)
        add a,c
        cp 216
        jr nz,xsr2
        dec a
xsr2:
        ld (hl),a
        inc hl
        inc hl
        inc hl
        inc hl
        djnz xsr1
        ret
