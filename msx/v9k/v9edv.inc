; ROBOCOP (Data East, 1988), the MSX turbo R + V9990 edition: the logic's ED-209 and crates' explosion as the
; renderer reads them (aliases of msx/ed209.asm's EDO in tc_slot and msx/boom.asm's bytes from ERAM_END), for page 0
; (msx/v9k/v9r.asm) and FAR33 (msx/v9k/v9draw.asm). (m2a) Out of msx/v9k/v9r.asm into their own file, not into
; msx/v9k/v9ram.inc: msx/far24.asm includes that one, and tools/ramlint.py reads its names as the logic's own RAM
; (these alias the logic's, read only).

ED_X:      equ tc_slot          ; ED-209's object (msx/ed209.asm EDO): x, y, body frame, facing, gun frame
ED_Y:      equ tc_slot+2
ED_F:      equ tc_slot+4
ED_FACE:   equ tc_slot+5
ED_GF:     equ tc_slot+13
ED_FL:     equ tc_slot+19       ; (K3v) its hit's flash ticks (msx/ed209.asm ex_fl: two a hit)
ED_SM:     equ tc_slot+46       ; (K3f) its smoke's frame 1-4 (+$43; 0 none: msx/ed209.asm ex_sm)
VBM_ON:     equ ERAM_END+2       ; (K3f) the crates' explosion (msx/boom.asm, ED-209's bytes before it comes): 2 shown
VBM_X:      equ ERAM_END+3       ; word: its box's map x
VBM_YB:     equ ERAM_END+5       ; its box's page line
VBM_F:      equ ERAM_END+7       ; its picture 1-6
