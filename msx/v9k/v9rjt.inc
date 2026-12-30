; msx/v9k/v9rjt.inc (m2a, 2026-12-12): page 0's jump table (msx/v9k/v9r.asm at V9R_AT), for the renderer's code in ROM
; banks: msx/v9k/v9hud.asm and msx/v9k/v9rset.asm in FAR30, msx/v9k/v9draw.asm in FAR33. Each far bank is assembled
; apart from FAR31 (tools/mkrom.py: the main program's labels only), so it calls page 0's routines through these
; entries; msx/v9k/v9r.asm checks each entry's place against them. Page 0 must show the renderer's RAM (V9_SEG) when
; they run (v9_pic and the set-up's callers see to it). Equates only (no "j_" names: mkrom checks those against
; msx/equ.inc's entry points).
r0_init:    equ V9R_AT+0        ; v9_init (jp to FAR30's: msx/v9k/v9rset.asm)
r0_pic:     equ V9R_AT+3        ; v9_pic
r0_irq:     equ V9R_AT+6        ; v9_irq
r0_round:   equ V9R_AT+9        ; v9_round (jp to FAR30's)
r0_stop:    equ V9R_AT+12       ; v9_stop (jp to FAR30's)
r0_putraw:  equ V9R_AT+15       ; put_raw (K3v: msx/v9k/v9hud.asm names it put_raw)
r0_mul16:   equ V9R_AT+18       ; mul16 (msx/v9k/v9hud.asm: mul16; msx/v9k/v9boot.asm calls V9R_AT+18)
r0_wadr:    equ V9R_AT+21       ; wadr (cell_vram's place until m2a: cell_vram is in msx/v9k/v9hud.asm now)
r0_stload:  equ V9R_AT+24       ; st_load
r0_wadri:   equ V9R_AT+27       ; wadr_i
r0_camregs: equ V9R_AT+30       ; cam_regs
r0_objcar:  equ V9R_AT+33       ; obj_car
r0_colsq:   equ V9R_AT+36       ; cols_queue
r0_colsw:   equ V9R_AT+39       ; cols_write
r0_scrollw: equ V9R_AT+42       ; scroll_w
r0_setil:   equ V9R_AT+45       ; set_il
r0_scnchk:  equ V9R_AT+48       ; scn_check
r0_scnapp:  equ V9R_AT+51       ; scn_apply
r0_obent:   equ V9R_AT+54       ; ob_ent
r0_stkey:   equ V9R_AT+57       ; st_key
r0_cewait:  equ V9R_AT+60       ; ce_wait
r0_csend:   equ V9R_AT+63       ; cell_send
r0_anchor:  equ V9R_AT+66       ; anchor
r0_entrec:  equ V9R_AT+69       ; ent_rec
R0_END:     equ V9R_AT+72       ; the table's end (the renderer's code from here)
r0_bwrun:   equ V9R_AT+26Fh      ; (hw61) bw_run itself (no entry: the table is full), its place checked in msx/v9k/v9r.asm
r0_bwln:    equ r0_bwrun+13     ; its line: BC (the runs left, V9_PALP) on the stack, D the bytes left, HL -> them
; FAR33's entries (msx/v9k/v9draw.asm's jump table at FAR_AT), for page 0's stubs (through fx_far)
d3_stub:    equ FAR_AT+0        ; the stub entry point: map 2's drawers (steps m2d, m2e, m2i, m2j)
d3_canvas:  equ FAR_AT+3        ; (b) the canvas: ovf_draw's odr4 on (msx/v9k/v9ovf.asm before m2a)
d3_ed:      equ FAR_AT+6        ; ED-209's pieces (obj_ed past its test)
d3_boom:    equ FAR_AT+9        ; the crates' explosion (obj_boom past its tests)
d3_spark:   equ FAR_AT+12       ; his punch's spark (obj_spark past its test)
d3_flash:   equ FAR_AT+15       ; a bullet's muzzle flash (obu_flash past its tests; IX the bullet)
d3_shell:   equ FAR_AT+18       ; (fx71) the shells, eb_tab's type 5, with the flash at ED-209's gun (obj_robs)
; FAR30's entries for page 0's set-up (msx/v9k/v9boot.asm's jump table: M1C's free places)
s0_init:    equ FAR_AT+18       ; v9_init
s0_round:   equ FAR_AT+21       ; v9_round
s0_stop:    equ FAR_AT+27       ; v9_stop
