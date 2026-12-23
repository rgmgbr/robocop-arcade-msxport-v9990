# tools/v9k/oc2/way8.tcl (oc2, 2026-12-23): round 8's ways in and out and its deaths in a headless openMSX, FS-A1GT + gfx9000 + MoonSound, under the real chip's rules (tools/v9k/hv1/chip.tcl).
# Before sourcing: ::oc_o the runs' folder, ::oc_p the plain D4 build's prefix, ::oc_f5 the cheat build's. START comes at 36 s, on the title (the GT is that slow to start). The courses:
#   way  the cheat build: round 7 from the 7 key, F5 at 58 s (round 7's end, its texts, round 8's text, its opening), F5 at 73 s (round 8's end, its texts, the name entry), to 125 s
#   die  the plain build: round 8 from the 8 key, nobody at the keys; the thugs of 1F take his three lives, each with its windows and his return, GAME OVER, the front, to 155 s
# Then tools/v9k/hv1/chip.py --check OUT PREFIX --only way,die and the pictures by eye (tools/v9k/bn2/shot.py).
set ::cq_only {}
set ::cq_p $::oc_p
set ::cq_f5 $::oc_f5
set ::cq_o $::oc_o
source [file join [file dirname [file normalize [info script]]] .. hv1 chipq.tcl]
set ::cq_shots {57 59 60 61 62 62.5 63 63.5 64 64.5 65 65.5 66 66.5 67 67.5 68 68.5 69 69.5 70 71 72 74 75 76 77 78 79 80 81 82 83 84 86 88 92 100 120}
cq_run way $cq_gt $::cq_f5 125 {0 - 36.00 7A 36.30 7 50.0 -} {58 73}
set ::cq_shots {38 42 46 50 52 53 54 55 56 60 62 63 64 65 66 67 68 69 70 73 74 75 76 77 79 82 83 84 85 86 87 88 89 90 92 96 110 150}
cq_run die $cq_gt $::cq_p 155 {0 - 36.00 8A 36.30 8 55.0 -}
