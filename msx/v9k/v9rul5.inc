; msx/v9k/v9rul5.inc (nf4, 2026-12-19): round 5's ticks with page 0 on a segment of their own, as round 4's (msx/v9k/v9rul4.inc: why and
; how; the mapper's segment R4_RUL, 15, is the round's that is played). Before it a third of a tick in the factory's fullest places ran
; from the cartridge.
;
; What the ticks have there beside the code (tools/v9k/rul4.py reads these lines, and the pieces' below):
;= 0000h 0100h the crowd's second run of slots (msx/ram.inc XS_BB), which lives here: t4_pi gives the picture its copy
;= 2F80h 3000h the gate's lines (GWORK)
;= 3902h 3904h msx/far19.asm sdl_st's, at a new life: it counts a picture on where maps 1 and 2 have their page 0; nothing here reads it
;= 3FC0h 4000h the gate's bytes (G_V9, sp_ap)
; A piece is a bank's code from a label up to another, at its own place less its shift. Two pieces of one bank with different shifts do not
; know each other: what one asks of the other is the cartridge's, which is at A000h meanwhile. The type bank's middle, msx/solids.asm's
; feed, the walls that solids are to him and the shots of weapons 2 and 3, stays in the cartridge (msx/far6.asm R4W): 1 tick in 10 needs it
RS5_44:    equ 9F00h            ; the type bank, without that middle
RS5_17B:   equ 9D00h            ; a clamp's tick
RS5_18:    equ 9D00h            ; a grenade's hits
RS5_10:    equ 7E00h            ; RoboCop's ground and knock-back, the sniper; the slabs
RS5_17:    equ 7E00h            ; the slabs' and the clamps' turns
RS5_43:    equ 7000h            ; the spawner, the solids' coming and going, the explosions' step, the crowd's gate
RS5_2:     equ 6F00h            ; the camera
;@ FAR44 RS5_44 tr_of x_sd_feed
;@ FAR44 RS5_44 x_df_tick6 j5_e44
;@ FAR17 RS5_17B x_o13 x_end17
;@ FAR18 RS5_18 gr4_h gr_deck
;@ FAR10 RS5_10 pg_cell of_x64
;@ FAR10 RS5_10 x4_o12 x4_e12
;@ FAR17 RS5_17 sb_blk sb_job
;@ FAR43 RS5_43 r5_spw r5_rul
;@ FAR2 RS5_2 x_cam_ydecide x_vrows

; page 1's own (msx/v9k/v9gate5.asm t5_img, in the RAM copy on map 3 alone), behind the crowd's and the crane's (J6_AT)
T5_AT:     equ 5D80h
T5_15:     equ T5_AT            ; page 0 on the rules' segment, the V9990's interrupt by way of t4_iq (HL, A spent)
T5_09:     equ T5_AT+13         ; page 0 on the picture's, the interrupt as it was: for a routine of the renderer's that a tick calls
