; msx/v9k/v9ram8.inc (oc2b, 2026-12-23): what map 6 (round 8, OMNI's own building) has of its own in page 0, beside what it has of rounds 4's and 7's
; (msx/v9k/v9ram4.inc, v9ram7.inc). Equates only; after those and v9p8.inc.
;
; The keys' map (KEYMAP, a byte a cell of the store) has two holes on this map, since no record names the keys 176 to 1087 and 1328 to 1455
; (build/archive/oc3/format.md 3; tests/test_oc3.py). A round's start clears the keys 0-175 and 1088 on (msx/v9k/v9map7.asm r4_rs), so that the first
; hole keeps the code that is laid with the set, and the second begins each round with zeros:
;   20B0h-2121h M4_HR, the quick HUD's loops; 2122h-212Fh M7_R3, msx/v9k/v9mach7.asm's count over 16;
M8_R1:     equ M7_R3E           ;   2130h-2223h (244 B): msx/v9k/v9pic8.asm's code in page 0
M8_R1E:    equ M8_R1+244
        if V9R9
M8_NQ:     equ M8_R1E+7         ;   222Bh-243Fh (533 B): the names that wait for the blank (below), behind m9_cs
        else
M8_NQ:     equ M8_R1E           ;   2224h-243Fh (540 B): the names that wait for the blank (below)
        endif
M8_NQE:    equ KEYMAP+P4_KA2
M8_B3:     equ KEYMAP+P4_KB2    ;   2530h-255Ch (45 B): bank 3's fifteen colours for the picture that changes them, ready in RAM
M8_W:      equ M8_B3+48         ;   2560h-25AFh (80 B): msx/v9k/v9pic8.asm's bytes, 0 at a round's start
M8_WE:     equ KEYMAP+P4_KB1
; The queue of names: a list of entries that the blank of the picture they were made with sends whole (H4_VBL, M8_SEND), before the layers' new scroll
; can show one of them. An entry: how many rows (1-64; + 128: its names are words; 0: the list's end), the BYTES a row of the queue (0: 256), the first
; name's address in 7:0000h (word), then the rows. A name of one byte has the high byte 0. A row stands 128 bytes under the one before
; What they take of the blank, in lines (measured: tools/v9k/oc2b/r8blank.py): a row of N bytes, words, 0.2 + N x 0.0305 (30 bytes 1.1, 256 bytes 8.0). The
; names begin on line 217 or so and an eighth of the picture's sprites later; the V9958's interrupts amid the blank take up to twelve; the last line is 261
M8_LINES:  equ 28               ; the lines for names, less an eighth of the last picture's sprites
M8_LBEAM:  equ 4                ; a beam (14 rows of 4 bytes),
M8_LSPIK:  equ 3                ; a spike (10 rows of 4),
M8_LRING:  equ 9                ; a place of the ring (256 bytes),
M8_LWIPE:  equ 5                ; a wiped row (128 bytes)
m8_qp:     equ M8_W             ; word: its next free place
m8_k:      equ M8_W+2           ; how many of the ring's 32 places hold the lower row (msx/v9k/v9pic8.asm m8_ring)
m8_vf:     equ M8_W+3           ; what layer A holds in the picture that is made: 0 the walk's names, 1 the two big robots' (M4_AR's last value)
m8_vp:     equ M8_W+4           ; R#13 for the blank that shows this picture, with bank 3's colours (0: no change)
m8_wp:     equ M8_W+5           ; the rows of the robots' names that are still to be wiped, from the lowest on (m4_cam: their layer waits for it)
m8_gf:     equ M8_W+6           ; the pictures of the twelve beams and spikes as layer A has them, by m8_grp
m8_gi:     equ M8_W+18          ; the group of m8_grp that comes first (0, or the one that had to wait)
m8_left:   equ M8_W+19          ; the lines that this picture's blank still has for names
m8_bh:     equ M8_W+21          ; 1: a beam or a spike stands near the window: who is behind layer A has bit 5
m8_ts:     equ M8_W+22          ; the turrets' energies, and whether a hit's two ticks run, by slot (msx/v9k/v9pic8.asm m8_tu1)
m8_e15:    equ M8_W+46          ; bank 1's entry 15 while a window has moved its run (m8_win)
        if V9R9
; (ot2b) map 7's own (msx/v9k/v9pic9.asm), and m8_vf, m8_wp under its names; m8_gf holds its ten beams and spike
m9_pt:     equ m8_vf            ; the part that the picture is made for: 0 the shaft, 1 the top row, 2 the fight, 3 after it. The blank that shows it writes it
                                ;   into m9_shown
m9_fr:     equ m8_wp            ; how many of the front's 14 rows of tiles, world x 256 to 511, stand in layer A's columns 0 to 31 (the top row),
m9_fe:     equ M8_W+20          ;   how many of its x 768 to 1023 (written while he fights); 15: the city's 33rd column too
m9_bk:     equ M8_W+74          ; layer A's palette bank in the picture that is made (FFh: none has been made since the set-up)
m9_ow:     equ M8_W+75          ; whose bank 3 is in it: 0 the crowd's, 1 the two men's, 2 ED-209's, 3 ED-209's in a hit
m9_t0:     equ M8_W+76          ; the tick (cr_tk) of the fight's first picture
m9_hit:    equ M8_W+77          ; not 0: ED-209 is shown in a hit (step ot5: msx/v9k/v9boss9.asm m8_rob writes it with every picture)
m9_cg:     equ M8_W+78          ; (n9_cg's own) how far from the window a cage counts as on it
m9_cm:     equ M8_W+79          ; the lifts whose cages stand in layer A, a bit each (the first one's is bit 0),
m9_cs:     equ M8_R1E           ;   and where, seven bytes: the lift's y / 2, its low 8 bits (the ring of 64 rows of names is 512 dots)
        endif
m8_pw:     equ M8_W+49          ; (oc7) 1: layer A has POWER in the picture that is made (msx/v9k/v9hud8.asm); 2: none has been made since the set-up
m8_tt:     equ M8_W+50          ; the ticks of those hits (cr_tk), by slot: M8_TT bytes behind m8_ts, in its page
M8_TT:     equ m8_tt-m8_ts
        if V9R9
M8_WN:     equ 80
        else
M8_WN:     equ 22+24+3+1+24
        endif
; (round 7's turrets and lights have their bytes at M7_W + 45, by its records: map 6 has other fighters, and these)
m8_fn:     equ m7_tu            ; the dome robots' fires in the picture that is made, 8 at the most, and the entries of each in the sprites' table: its
m8_fl:     equ m7_tu+1          ;   first (+ 128: it gives way), the one behind its last (msx/v9k/v9pic8.asm m8_fir, m8_ftc, m8_frt)
M8_FN:     equ 8
M8_OVER:   equ 67               ; (oc8) the entries that a list may have past the table's 125 while it is made, over COLQ's room (this map queues no column):
                                ;   msx/v9k/v9mach7.asm m7_end takes them out again. (nsat and a record's pieces stay under 256)
        if (SATBUF+4*(125+M8_OVER) > HUDG) | (125+M8_OVER > 192)
        error "msx/v9k/v9ram8.inc: a list longer than the table reaches the HUD's rows"
        endif
M8_RUN1:   equ SWRAM+88         ; bank 1's run of the blank: its R#14, its 39 bytes' count, the entries 3 to 15 (tools/v9k/oc2b/mkv9p8.py asks)
        if (m8_fl+2*M8_FN > m7_gs) | ((m8_fn/256) != ((m8_fl+2*M8_FN-1)/256)) | ((m8_ts/256) != ((m8_tt+23)/256))
        error "msx/v9k/v9ram8.inc: the fires' places or the turrets' ticks have no room"
        endif
        if (M8_W+M8_WN > M8_WE) | (M8_B3+45 > M8_W) | (P4_KA1_N != 176) | (P4_KA2 != 1088) | (P4_KB2+P4_KB2_N != 1328) | (P4_KB1 != 1456)
        error "msx/v9k/v9ram8.inc: the holes in map 6's keys' map are not where these rooms stand"
        endif
M8_VBL:    equ M8_R1            ; H4_VBL: the queue, then H8_ROB
M8_SEND:   equ M8_R1+13         ;   HL -> a list in the queue's form: to the V9990 (the interrupts on, a blank; AF, BC, DE, HL spent)
H8_ROB:    equ M8_R1+10         ;   a RET and two free bytes: a JP there runs in every picture's blank behind the queue
M8_VI:     equ M8_R1+119        ;   (m4_vi, the VI that shows a picture whose m8_vp is not 0; A = it) layer A changes hands
; --- the windows' places in layer B's half (msx/v9k/v9shut4.asm S4_C, S4_SV): round 5's (msx/v9k/v9ram5.inc), since the scenery stands in round 7's
M8_WC:     equ 192-64           ;   m4_wc: C at the lines 192-415,
M8_WS:     equ 160-40           ;   m4_ws: the kept names at 160-191
; --- entries of FAR53 (msx/v9k/v9mach7.asm's jump table)
m8_names53: equ FAR_AT+18       ; (a set-up, the interrupts off, page 0 on R4_SEG) layer B's 64 rows by the camera, the bytes above
m8_pic53:  equ FAR_AT+21        ; (msx/v9k/v9r4.asm m4_pcq, every picture) the names that come with this picture
; (ot2b: on map 7 these two and the windows' m8_win53 are FAR57's, msx/v9k/v9pic9.asm, at the same places)
m9_rob55:  equ FAR_AT+18        ; and FAR55's entry there
