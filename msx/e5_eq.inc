; msx/e5_eq.inc (ot5, 2026-12-23: out of msx/ed25.asm unchanged): map 7's ED-209 with the missile pod, $25, and its missiles, $26: where their state
; stands, for msx/ed25.asm (the MSX2 edition, FAR22) and, in the V9990 edition, for msx/v9k/v9ed9.asm (FAR58, the rules) and msx/v9k/v9boss9.asm (FAR55)
; ED-209's object: the same places as msx/ed209.asm's ex_* (keep them in step: ED's code draws, loads and hits it)
E5O:       equ tc_slot
e5_x:      equ E5O             ; word: world x (its feet)
e5_y:      equ E5O+2           ; word: world y
e5_f:      equ E5O+4           ; its body's frame 1-8 (+$12)
e5_face:   equ E5O+5           ; 1: it faces left (+$14)
e5_act:    equ E5O+6           ; its action 0-2 (+$18)
e5_tk:     equ E5O+7           ; word: +$1A
e5_str:    equ E5O+9           ; the ticks to its next stride (+$1C)
e5_x0:     equ E5O+10          ; word: where its walk began (+$3A)
e5_gc:     equ E5O+12          ; its gun's counter (+$46)
e5_gf:     equ E5O+13          ; its gun's frame 1-3 (+$38)
e5_dir:    equ E5O+14          ; its shells' direction (+$45)
e5_hp:     equ E5O+15          ; its energy (+$17; 0: its death script)
e5_vx:     equ E5O+18          ; this tick's stride (-16, 0, +16; +$A's whole pixels)
; its own (past ED's EDO_LEN, 58)
e5_stop:   equ E5O+58          ; the stomp's stop (+$41: 24 ticks)
e5_tube:   equ E5O+59          ; the last tube (+$40, 1-3)
e5_lob:    equ E5O+60          ; the lob's pose (+$44: 24 ticks; its picture, F12b)
e5_var:    equ E5O+61          ; its variant (+$01; 2: missiles near too, aimed at the launch's spot)
e5_die:    equ E5O+62          ; 0 alive; else its death script's next pair + 1 (FFh: gone)
e5_dw:     equ E5O+63          ; the pair's ticks left
M26:       equ E5O+64          ; the missiles: M26_N slots of M26_LEN
M26_N:     equ 3               ; (MAME: 2 at most at once in run4 and run6; F12c3: 3 again, the product's bytes, once
                               ; $27's state left the third slot's room, msx/kid27.asm KID)
M26_LEN:   equ 20
                               ; +0: 0 free, 1 its first tick to come, 2 flying
M26_XF:    equ 1               ; x: fraction, then the word (16.8: proj_dirs' units x 24 have no low byte)
M26_X:     equ 2
M26_YF:    equ 4
M26_Y:     equ 5
M26_VX:    equ 7               ; word: 8.8
M26_VY:    equ 9
M26_DIR:   equ 11              ; 0-15 (+$3E)
M26_CNT:   equ 12              ; ticks to its next turn (+$1A)
M26_AGE:   equ 13              ; word: its ticks (+$24; 256: gone)
M26_FL:    equ 15              ; the launch flash's ticks (0-8: a frame every 2)
M26_LX:    equ 16              ; word: the launch spot (+$3A, +$3C)
M26_LY:    equ 18
M26_FLOOR: equ 480             ; (I) the fight's floor: below it the ground (ground_probe)
E5_END:    equ M26+M26_N*M26_LEN
        if E5_END > tc_slot+256
        error "msx/ed25.asm: its state past the tile cache's first 256 bytes"
        endif

        if M7_ON
E5Q_T:     equ ED_PH+3         ; word: the ticks since T (as msx/boss5.asm B5Q_T, msx/boss6_eq.inc B6Q_T)
e5_on:     equ ED_PH+5         ; 1 byte: 0 none, 1 $27's action 2 due (armed), 2 $25 spawned
        endif
E5_PH:     equ E5O+16          ; 1: his punch has hit it (once a punch)
e5_cool:   equ E5O+17          ; ticks before its touch costs him again
e5_fl:     equ E5O+19          ; its hit's flash: ticks left (msx/ed25pic.asm draws it: ED-209's ex_fl)
e5_vc:     equ E5O+56          ; its voice's count ($FFB554, from its first tick; past E7R_END, kept by the set-up)
E5_BST:    equ 60/8            ; the ENEMY bar's cell (hud_enemy_init's $FFB578: its energy >> 3)
