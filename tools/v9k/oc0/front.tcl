# tools/v9k/oc0/front.tcl (oc0, 2026-12-23): the power-on, the front and round 1's opening in a headless openMSX, on two builds one after the other, under the real chip's rules (tools/v9k/hv1/chip.tcl).
# Before sourcing: ::oc_o the runs' folder, ::oc_new and ::oc_ref the two builds' prefixes. The courses, each into OUT/new and OUT/ref:
#   gt   FS-A1GT, gfx9000, MoonSound: the power-on, the whole attract, START on the title at 36 s, round 1 up to 66 s
#   st   FS-A1ST, gfx9000, no OPL4: the power-on, START amid BEST PLAYERS at 12 s, round 1 up to 42 s
#   att  FS-A1ST, no key at all for 110 s: two rounds of the attract
# Then tools/v9k/hv1/chip.py --same OUT/ref OUT/new (every picture's memory, palette and registers) and --check OUT/new PREFIX --only gt,st,att (docs/HW_V9990.md's rules).
set ::cq_only {}
set ::cq_p $::oc_new
set ::cq_f5 $::oc_new
set ::cq_o $::oc_o/new
set ::cq_shots {3 6 12 20 30 35 40 46 52 54 56 58 60}
source [file join [file dirname [file normalize [info script]]] .. hv1 chipq.tcl]
foreach {d p} [list new $::oc_new ref $::oc_ref] {
    set ::cq_o $::oc_o/$d
    cq_run gt $cq_gt $p 66 {0 - 36.00 A 36.30 -}
    cq_run st $cq_st $p 42 {0 - 12.00 A 12.30 -}
    cq_run att $cq_st $p 110 {0 -}
}
