# tools/v9k/ot2/way9.tcl (ot2, 2026-12-23): round 9's ways in and out and its deaths in a headless openMSX, FS-A1GT + gfx9000 + MoonSound, under the real chip's rules (tools/v9k/hv1/chip.tcl).
# Before sourcing: ::ot_o the runs' folder, ::ot_p the plain D4 build's prefix, ::ot_f5 the cheat build's. START comes at 36 s, on the title (the GT is that slow to start). The courses:
#   way  the cheat build: round 8 from the 8 key, F5 at 58 s (round 8's end, its texts, round 9's text, its opening), F5 at 82 s (round 9's end: what comes after it), to 135 s
#   die  the plain build: round 9 from the 9 key, nobody at the keys; the thugs of the foot take his three lives, each with its windows and his return, GAME OVER, the front, to 135 s
# Then tools/v9k/hv1/chip.py --check OUT PREFIX PREFIX_cheat --only way,die and the pictures by eye (tools/v9k/bn2/shot.py).
set ::cq_only {}
set ::cq_p $::ot_p
set ::cq_f5 $::ot_f5
set ::cq_o $::ot_o
source [file join [file dirname [file normalize [info script]]] .. hv1 chipq.tcl]
set ::cq_shots {57 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 90 92 94 96 100 110 120 130}
cq_run way $cq_gt $::cq_f5 135 {0 - 36.00 8A 36.30 8 50.0 -} {58 82}
set ::cq_shots {38 42 46 50 52 54 55 56 58 60 62 64 66 68 70 72 74 76 78 80 82 84 86 88 90 92 94 96 98 100 104 108 112 116 120 130}
cq_run die $cq_gt $::cq_p 135 {0 - 36.00 9A 36.30 9 55.0 -}
