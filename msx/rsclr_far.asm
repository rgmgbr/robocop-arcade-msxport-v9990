; msx/rsclr_far.asm (TB134b): restart's clear, x_rs_clr, moved verbatim out of msx/far2.asm (F7s3's place) so that
; FAR2 has room for CAD's BOSS4 block (x_cad_set's cs_nb4). Included by msx/far29.asm in M6_ON 1 builds (reached
; through j29_rs: msx/equ.inc rs_clr, RS_BANK), by msx/far2.asm otherwise (j_rs_clr). It reads and writes RAM only
; and calls nothing: any far bank holds it.
; --- restart's clear (msx/game.asm restart; moved here by F7s3 for the fixed code's room): A = cpu_r8 + 2 x
; the front's mode, the stack empty at STK_TOP. The game's RAM (C000h-F37Fh) zeroed: a real machine powers on
; with anything there (the Hotbit's HUD showed STAGE CLEAR from a stray ED_PH, hud_init running before its
; clear; on C-BIOS test43's pump ran a stray motorcycle job): no state is ever read unset. The front's mode 2
; (A 4-5, the next round) keeps st_carry (the score, lives and round: msx/far2.asm x_flow_go). The stack's
; own bytes are zeroed too, so the return address is taken off it first and jumped to at the end.
x_rs_clr:
        pop ix
        if V9K
        and 1                   ; (K3c) the V9990 test ROM: always a new game (the clear of modes 0-1), then round 1
        endif
        exx                     ; (UX1b) C' the energy, B' its maximum: a new game's, ENERGY both (the arcade's
        ld hl,r_energy          ; $3872 in $3834), kept below in the front's modes 2-4 (UX1b2: here, not in
        ld de,r_emax            ; msx/gameinit_far.asm robo_init, and through HL' and DE': FAR2 had 14 bytes
        ld bc,ENERGY*257        ; too many with the product's CAD=3,8,4,2,2)
        exx
        ld hl,0C000h            ; (the Hotbit's HUD showed STAGE CLEAR from a stray ED_PH, hud_init
        ld de,0C001h            ; running before its clear; on C-BIOS test43's pump ran a stray
        ld bc,0F37Fh-0C000h     ; motorcycle job): no state is ever read unset
        cp 4                    ; (the front's mode 2, A 4-5: the next round; all but st_carry, the
        jr c,xr_clr             ; score, lives and round it carries: msx/far2.asm x_flow_go)
        exx                     ; (UX1b) and the energy and maximum: the arcade's round_carry $3BF8 saves
        ld c,(hl)               ; $FFB242/3 at a round's end, $3A84-$3A96 and $9DDC/$9DE6 reload them (mode 4,
        ex de,hl                ; F13b's entry: msx/far15.asm sets both to ENERGY with st_carry's clear)
        ld b,(hl)
        ex de,hl
        exx
        ld bc,st_carry-0C000h-1
        ld (hl),0
        ldir
        ld hl,st_carry+ST_CARRY
        ld de,st_carry+ST_CARRY+1
        ld bc,0F37Fh-st_carry-ST_CARRY
xr_clr:
        ld (hl),0
        ldir
        exx                     ; (UX1b) the energy and maximum back (HL' r_energy, DE' r_emax)
        ld (hl),c
        ex de,hl
        ld (hl),b
        exx
        ld b,a
        and 1
        ld (cpu_r8),a
        ld a,b
        rrca
        and 07Fh
        ld (front_mode),a
        if V9K
        cp 2                    ; (K10a) the front as release 1.0.0's (power-on, a game over: the attract); (K3c) map
        jr nz,xr_v9f            ; 1's end: round 1 again (the front's mode 2 with st_carry a new game's)
        ld a,LIVES
        ld (st_carry+4),a
        ld a,1
        ld (st_carry+5),a
xr_v9f:
        endif
        jp (ix)
