; msx/cheatkeys.inc (K4i, 2026-12-03; moved whole from msx/far3.asm): a cheat build's F5 and F4. msx/far3.asm
; includes it in cheat builds without TAG; msx/far19.asm in tagged cheat builds (the labs: FAR3 has had no room for
; it since TM2D, the lab 53 bytes over a bank). Each bank is assembled on its own, so the labels do not meet.
; --- a cheat build (tools/mkrom.py --cheat, robocop2's CHEAT for play tests): once a tick (msx/input.asm
; read_input through lab_keys), keyboard row 7: F5 the map's end at once (the music stopped, FL_CLEAR:
; msx/far2.asm x_flow_go's shutter, the clear's points and the next round, as at a stage's clear; the
; title after the last map), F4 the energy full. F5 acts once a press: armed (ck_arm) once seen up,
; from the round's start on (restart zeroes the RAM), so a key still held through the shutter skips
; one map. In a game only (st_map set): the front reads the inputs too (fr_wait), and there F5 would
; stop the title's tune and carry FL_CLEAR into the game. In this bank since FAR2 filled up (P7, F4's
; shutter fix); a slot after the front's, in cheat builds only.
x_cheat_keys:
        ld a,(st_map)
        or a
        ret z
        if INVULN               ; (--invuln, m2t53) the time out kills no more: at 0:01 t_sub is set back each tick, so
        ld a,(t_min)            ; msx/hud.asm hud_clock never reaches 0:00 and msx/shots.asm r_jumpcheck never sees it
        or a                    ; (the clock stops at 0:01; here since the fixed code's 16 KiB had no room for
        jr nz,xck0              ; r_jumpcheck's own jr)
        ld a,(t_sec)
        dec a
        jr nz,xck0
        call t_second
        ld (t_sub),a
xck0:
        endif
        ld a,7
        call kb_row             ; (0: pressed) bit 0 F4, bit 1 F5
        bit 0,a
        jr nz,xck1
        ld c,a
        ld a,(r_emax)           ; (UX1b: the maximum)
        ld (r_energy),a
        ld a,c
xck1:
        ld hl,ck_arm
        bit 1,a
        jr z,xck2
        ld (hl),1               ; (F5 up: armed)
        ret
xck2:
        ld a,(hl)
        or a
        ret z
        ld (hl),0
        ld a,(flow)             ; (none once an end is asked: a game over stays one)
        or a
        ret nz
        if V9K                  ; (hw62) not in this edition: rounds 8 to 10 are not in it, and F1 to F3 are the test ROMs' sound keys
        else                    ; (msx/opl4/pwmon.asm mn_key): one of them down with F5 asked for a round without a map
        ld a,6                  ; (F13a) F3 held with F5: the round's end leads to the ending (round 10 next:
        call kb_row             ; msx/far2.asm fg_next), the checks' route; row 6 bit 7 F3 (0: pressed)
        if M6_ON                ; (M6a5b: only with map 6 in the ROM; without it main's code byte for byte)
        ld c,9
        rlca
        jr nc,xck4
        ld c,7                  ; (M6a) F2 held with F5 (row 6 bit 6): to map 6, round 8 next, the checks' route
        rlca
        if M7_ON                ; (F12a) F1 held with F5 (row 6 bit 5): to map 7, round 9 next
        jr nc,xck4
        ld c,8
        rlca
        endif
        jr c,xck3
xck4:
        ld a,c
        else
        rlca
        jr c,xck3
        ld a,9
        endif
        ld (st_round),a
        endif
xck3:
        ld a,MQ_STOP            ; (the music and the effects silent at once, as at a map's end: msx/frame.asm
        ld (mus_q),a            ; map_end; then the shutter's sound $30 is never refused for a voice)
        ld a,1
        call sfx
        ld a,FL_CLEAR
        ld (flow),a
        ret
