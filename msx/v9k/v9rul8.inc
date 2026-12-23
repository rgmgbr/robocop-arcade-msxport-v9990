; msx/v9k/v9rul8.inc (oc4, 2026-12-23): round 8's ticks with page 0 on a segment of their own, as round 7's (msx/v9k/v9rul7.inc: the same
; shifts under the same names, since msx/v9k/v9gate5.asm and msx/far6.asm are built for either round; msx/v9k/v9rul4.inc: why and how).
;
; What the ticks have there beside the code (tools/v9k/rul4.py reads these lines, and the pieces' below):
;= 0000h 0100h the crowd's second run of slots (msx/ram.inc XS_BB), which lives here: t4_pi gives the picture its copy
;= 2F80h 3000h the gate's lines (GWORK)
;= 3902h 3904h msx/far19.asm sdl_st's, at a new life: it counts a picture on where maps 1 and 2 have their page 0; nothing here reads it
;= 3FC0h 4000h the gate's bytes (G_V9, sp_ap)
; The type bank's middle stays in the cartridge, as rounds 5's and 7's (msx/far6.asm R4W); so do the turrets, the spikes and the lasers
; (msx/far28.asm). The dome robots, up to ten of them in the crowd's slots, and their bombs, up to nine, are here
RS5_44:    equ 9F00h            ; the type bank, without that middle
RS5_17B:   equ 9D00h            ; (the clamps', in msx/far6.asm's words alone: nobody comes there on this map)
RS5_18:    equ 9D00h            ; a grenade's hits
RS5_10:    equ 7E00h            ; RoboCop's ground and knock-back, the sniper (and the troopers, whom this map has not)
RS5_43:    equ 7000h            ; the spawner, the solids' coming and going, the explosions' step, the crowd's gate (FAR51's here)
RS5_2:     equ 6F00h            ; the camera
RS8_23:    equ 8B00h            ; a dome robot's tick
RS8_27:    equ 7F00h            ; the bombs'
RS8_27B:   equ 8A00h            ; (their list's walk)
;@ FAR52 RS5_44 tr_of x_sd_feed
;@ FAR52 RS5_44 x_df_tick6 j5_e44
;@ FAR18 RS5_18 gr4_h gr_deck
;@ FAR10 RS5_10 pg_cell of_x64
;@ FAR51 RS5_43 r5_spw r5_rul
;@ FAR2 RS5_2 x_cam_ydecide x_vrows
;@ FAR23 RS8_23 x_o1c rb_pcs
;@ FAR27 RS8_27 x_dbm_tick bu_slot
;@ FAR27 RS8_27B dbm_upd6 dbm_e6

; page 1's own (msx/v9k/v9gate5.asm t5_img, in the RAM copy on map 6 alone), behind the crowd's (J6_AT)
T5_AT:     equ 5D80h
T5_15:     equ T5_AT            ; page 0 on the rules' segment, the V9990's interrupt by way of t4_iq (HL, A spent)
T5_09:     equ T5_AT+13         ; page 0 on the picture's, the interrupt as it was: for a routine of the renderer's that a tick calls
