; msx/v9k/v9rul8.inc (oc4, 2026-12-23): round 8's ticks with page 0 on a segment of their own, as round 7's (msx/v9k/v9rul7.inc: the same
; shifts under the same names, since msx/v9k/v9gate5.asm and msx/far6.asm are built for either round; msx/v9k/v9rul4.inc: why and how).
;
; What the ticks have there beside the code (tools/v9k/rul4.py reads these lines, and the pieces' below):
;= 0000h 0100h the crowd's second run of slots (msx/ram.inc XS_BB), which lives here: t4_pi gives the picture its copy
; (ot4: not the gate's lines, GWORK, 2F80h-2FFFh, as on the other rounds: round 8's and 9's gate counts a floor, not lines; its code lies there)
;= 3902h 3904h msx/far19.asm sdl_st's, at a new life: it counts a picture on where maps 1 and 2 have their page 0; nothing here reads it
;= 3FC0h 4000h the gate's bytes (G_V9, sp_ap)
; The type bank's middle stays in the cartridge, as rounds 5's and 7's (msx/far6.asm R4W). The dome robots, up to ten of them in the crowd's slots, and
; their bombs, up to nine, are here. (oc8, 2026-12-23) And the turrets, the spikes and the lasers (msx/fighters.inc, FAR28), up to twenty alive in every
; tick on every floor, the lifts' tick (msx/lift_far.asm, FAR29) and the bars' turn (msx/solids.asm x_w3b6): in the cartridge they took 5.5 ms of a tick's
; 33. Their pieces lie in the page's holes, each with a shift of its own, and find one another (tools/v9k/rul4.py LINKED); what only a hit, a shot fired
; or a spawn needs stays in its bank, which is at A000h while they run
RS5_44:    equ 9F00h            ; the type bank, without that middle
RS5_17B:   equ 9D00h            ; (the clamps', in msx/far6.asm's words alone: nobody comes there on this map)
RS5_18:    equ 9D00h            ; a grenade's hits
RS5_10:    equ 7E00h            ; RoboCop's ground and knock-back, the sniper (and the troopers, whom this map has not)
RS5_43:    equ 7100h            ; the spawner, the solids' coming and going, the explosions' step, the crowd's gate (FAR51's here)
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
RS8_28:    equ 7F00h            ; the fighters: the walk over the round's 46 (its way in: msx/solids.asm x_sd_tick)
RS8_28B:   equ 9800h            ; a spawn's test, who is far
RS8_28C:   equ 8400h            ; the turret
RS8_28D:   equ 7800h            ; the spike
RS8_28E:   equ 7B00h            ; the laser
RS8_28F:   equ 9300h            ; a box, who is near, his shots
RS8_28G:   equ 9500h            ; the turret's aim
RS8_28H:   equ 7E00h            ; the pauses between two touches
RS8_28I:   equ 9400h            ; the flames' ages, a walk over the shots
RS8_28J:   equ 7D00h            ; the map's table
RS8_29:    equ 9200h            ; the lifts (their way in: msx/v9k/v9gate8.inc g8_lft)
RS8_29B:   equ 7100h
RS8_29C:   equ 8F00h
RS8_29D:   equ 8900h
RS8_52:    equ 7B00h            ; the bars' turn (msx/far52.asm j_w3_4)
;@ FAR28 RS8_28 x_ff_tick ff_fop
;@ FAR28 RS8_28B ff_rec ff_turret
;@ FAR28 RS8_28C ff_turret ff_spike
;@ FAR28 RS8_28D ff_spike ff_laser
;@ FAR28 RS8_28E ff_laser ff_box
;@ FAR28 RS8_28F ff_box ff_punch
;@ FAR28 RS8_28G ff_dir16 x_pj_fire
;@ FAR28 RS8_28H ff_sp6 ff_e6
;@ FAR28 RS8_28I fa_tick rj_cmeet
;@ FAR28 RS8_28J ff_map x_ff_init
;@ FAR29 RS8_29 lt_go lf_call
;@ FAR29 RS8_29 lf_call lf_check
;@ FAR29 RS8_29B lf_check lf_ride
;@ FAR29 RS8_29C lf_ride lf_down
;@ FAR29 RS8_29D lf_down x_lift_go
;@ FAR52 RS8_52 x_w3b6 w3bar

; page 1's own (msx/v9k/v9gate5.asm t5_img, in the RAM copy on map 6 alone), behind the crowd's (J6_AT)
T5_AT:     equ 5D80h
T5_15:     equ T5_AT            ; page 0 on the rules' segment, the V9990's interrupt by way of t4_iq (HL, A spent)
T5_09:     equ T5_AT+13         ; page 0 on the picture's, the interrupt as it was: for a routine of the renderer's that a tick calls
