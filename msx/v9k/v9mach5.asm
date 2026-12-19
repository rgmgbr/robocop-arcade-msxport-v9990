; msx/v9k/v9mach5.asm (nf2's frame, 2026-12-19; its code is step nf4's; included at the end of msx/v9k/v9shut4.asm, FAR37): what the
; floors of round 5 (map 3, the narcotics factory) draw beside the crowd and RoboCop: the slabs, the clamps, him held by them, the
; bar, weapon 2's and 3's shots, the sniper's fire. msx/v9k/v9mach4.asm (FAR38, round 4's machines) is the model: the code and the hooks
; go into map 3's page 0 when its set is loaded, into the rooms M5_R4 and M5_R4B (msx/v9k/v9ram5.inc); what runs seldom stays in this
; bank and is called through fx_far. The hooks and where the rules keep each thing: build/archive/nf2/iface.md.

m5_set: ld hl,m5_ovl            ; (FAR41's r4_set, at the set's load: page 0 on V9_SEG, R4_SEG's copy made and msx/v9k/v9r5.asm's
        jp m4_lay               ;   pieces over it; every register free but IX, IY)
        include "v9lay4.inc"
m5_ovl:                         ; the list: "dw place, length", the bytes; none yet
        dw 0
