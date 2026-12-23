; msx/far28.asm: the twenty-eighth far bank (FAR28_BANK: tools/mkrom.py's twenty-eighth --far; M6b3b, 2026-11-25),
; mapped at A000h while its code runs: the fixed fighters (the wall turret $1F and the floor spike $17 of maps 5-7) and
; every map's fighter tables, out of FAR23, whose room map 6's 40 fighters (1,321 B of tables) overran (M6b3). M6_ON 1
; builds only: the Makefile adds this bank then, and M6_ON 0 builds keep msx/fighters.inc in FAR23, main's byte for byte.
; Reached through msx/isr.asm fx_far from msx/sdinit_far.asm, msx/solids.asm and msx/scroll.asm (FAR23's entries,
; same offsets: msx/equ.inc ff_init23-ff_job23 with FAR28_BANK). Its code is msx/fighters.inc and msx/pjfire.inc
; unchanged (the turrets' shots: pj_fire, a copy of FAR23's). Nothing here maps A000h nor reads B800h-BFFFh (the MSX
; Pico+ rule).
        include "main_labels.inc"
        org FAR_AT
j_ff_init28: jp x_ff_init       ; (msx/sdinit_far.asm x_sd_init's end) the map's fighters
j_ff_tick28: jp x_ff_tick       ; (msx/solids.asm x_sd_tick) their tick and their pictures' requests
j_pj_fire28: jp x_pj_fire       ; (FAR23's offset kept; FAR23's own pj_fire23 serves the other callers)
j_ff_hook28: jp x_ff_hook       ; (msx/scroll.asm sdh_ff, through fx_far) C = 40h + a fighter, DE -> its cell's words
j_ff_job28:  jp x_ff_job        ; (msx/solids.asm sdf_go, through fx_far) the fighters' solid's job

        include "fighters.inc"

        include "pjfire.inc"

        include "flames.inc"    ; (the flames' ages: pj_fire's flame, x_ff_tick)

        if RBV
        include "rjcmeet.inc"   ; (the dome robots' region: x_ff_job's dry pass, msx/rbjob.inc's)
        endif

        if V9K
; --- (oc4, 2026-12-23) round 8's (map 6), at the bank's end so that every other byte stays at its place
ffh_sh:                         ; (ffh2) shot_hit for the fighter at IX: on map 6 with marks of its own for weapons 2 and 3 (sh_hit: once through
        ld a,(st_map)           ; everybody, $3D2A), by its slot of the 24: J8_FM's three groups of eight, in sh_hit's place while it is asked
        cp 6                    ; (msx/v9k/v9gate5.asm j5i_hs does the same for the crowd). cur_slot is put back by the caller
        jp nz,shot_hit
        push ix
        pop hl
        ld de,-FF_S
        add hl,de
        ld a,l                  ; (its slot x FF_LEN, below 120)
        ld c,-1
ffhs1:  inc c
        sub FF_LEN
        jr nc,ffhs1
        ld a,c
        and 7
        ld (cur_slot),a
        ld a,c
        rrca
        rrca
        rrca
        and 3
        ld e,a
        add a,a
        add a,e
        add a,J8_FM&255
        ld l,a
        ld h,J8_FM/256
        push hl
        call ffhsw
        call shot_hit
        pop hl
        push af
        call ffhsw
        pop af
        ret
ffhsw:  ld de,sh_hit            ; HL -> a group's NSHOTS bytes: changed with sh_hit's
        ld b,NSHOTS
ffhw1:  ld c,(hl)
        ld a,(de)
        ld (hl),a
        ld a,c
        ld (de),a
        inc hl
        inc de
        djnz ffhw1
        ret
ffd_m:  ld a,(st_map)           ; (fdm2) a fighter's death: A = st_map; on map 6 its explosion in the explosions' table at the arcade's own place,
        cp 6                    ; 8 under the turret's and the spike's, 80 over the laser's (tools/v9k/oc1/ocbooms.py: eleven runs), and not back
        ret nz
        pop hl
        ld hl,(FF_REC)
        ld a,(hl)
        ld bc,8
        cp 018h
        jr nz,ffdm1
        ld bc,-80
ffdm1:  push bc
        call ff_xy
        pop bc
        ex de,hl
        add hl,bc
        ex de,hl
        jp ex_spawn
        if (NSHOTS-3) | (FF_SLOTS*FF_LEN > 256)
        error "msx/far28.asm: ffh_sh takes 3 shots and slots within 256 bytes"
        endif
        endif

        if $ > 0B800h
        error "msx/far28.asm: code at B800h on (the MSX Pico+ rule)"
        endif
