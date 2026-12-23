; msx/v9k/v9part9.asm (FAR55, in msx/v9k/v9mach9.asm; ot2, 2026-12-23): map 7's boss bank's tick: the camera's stop at the boss point and which of its
; four parts round 9's picture is in (docs/V9990_ROUND9_PLAN.md 3.1), then the rules (msx/ed25.asm x_e25_vt).
;
; THE PART is one byte, and this is the one place that changes it: 0 the shaft, 1 the walk along the top row, 2 the fight, 3 the run to the row's end and
; the rescue. m9_ask is what the rules ask for (0 at the round's start: msx/gameinit_far.asm zeroes it with ED_PH), m9_shown what the picture on the screen
; is made for: THE DRAWING'S to write, in the blank that shows the first picture of the new part. A new life changes neither.
; - 0 and 1: 1 once the camera has gone M9_ROW dots to the right, 0 when it is back at the shaft. Layers and names of either part show the same from the
;   arcade's camera x 256 to 320 (cam_x 0 to 64); he needs 30 ticks from the one to that end, and 40 from cam_x 0 back to lift 7.
; - 2 when the camera stands in the fight (the tick after the boss point), for good. The arcade's camera stops at 515, or at 514 when it comes by an even
;   dot; here always at M9_CX, by its last step.
; - 3 once ED-209's last explosion is over (msx/ed25.asm e5_on 3). The camera is his again only when that part is shown (msx/v9k/v9boss9.asm e7_tick).
M9_CX:     equ 259              ; cam_x in the fight (the arcade's 515)
M9_CXE:    equ 512              ;   and at the row's end (768)
M9_ROW:    equ 4
m9_vt:
        ld a,(m9_ask)           ; (no drawing waits for it yet: shown a tick later. Step ot2b takes these two lines out)
        ld (m9_shown),a
        ld a,(ED_PH)
        or a
        jr nz,m9v2
        ld hl,M9_CX             ; the climb and the walk: the camera goes no further
        ld (st_cam_max),hl
        ld hl,(cam_x)
        ld a,h
        or a
        jr nz,m9v1
        ld a,l
        or a
        jr z,m9v9               ; 0
        cp M9_ROW
        jr c,m9v0
        ld a,1
        jr m9v9
m9v1:   ld a,0+M9_CX&255        ; the boss point's tick (x_e25_vt finds it below: cam_x 256 to 259): the step that camera_decide would take from his
        sub l                   ;   place is the way to M9_CX; the locks are on from the next tick
        ld (cam_rem),a
        ld a,1
        jr m9v9
m9v2:   ld a,(e5_on)
        cp 3
        jr nc,m9v3
        ld a,(cam_x)
        cp 0+M9_CX&255
        ld a,1
        jr nz,m9v9
        inc a
        jr m9v9
m9v3:   jr z,m9v4
        ld hl,M9_CXE            ; (4: his missiles are gone too: msx/kid27.asm k7_lk frees the right side)
        ld (st_cam_max),hl
m9v4:   ld a,3
m9v9:   ld (m9_ask),a
m9v0:   jp x_e25_vt
