# tools/v9k/ote/otesound.tcl (ote, 2026-12-24): the ending's sound beside round 1's in a headless openMSX, for otesound.py: tools/v9k/hs1/hspass.tcl's runs (OUT/COURSE/wire.txt, opl4.wav).
# Before sourcing: ::os_o the runs' folder, ::os_p the plain D4 build's prefix. START is asked for again and again, the 0 key held in the ending's courses; then nobody at the keys.
#   end1, r1   FS-A1GT with a MoonSound: the ending to the front, round 1 from START; the FM left, the wave part right
#   end0, r0   FS-A1ST without an OPL4: the same, every sound in the middle
set ::OS_D [file dirname [file dirname [file normalize [info script]]]]
proc os_press {zero} {
    if {[peek $::rg_label(st_round)] || [peek $::rg_label(st_map)] == 255} { hp_mark "begins"; after time 0.2 { keymatrixup 8 0xFF; keymatrixup 0 0x01 }; return }
    if {$zero} { keymatrixdown 0 0x01 }
    if {[incr ::os_k] & 1} { keymatrixdown 8 0x01 } else { keymatrixup 8 0xFF }
    after time [expr {$::os_k & 1 ? 0.9 : 1.1}] [list os_press $zero]
}
set ::hs_queue {}
foreach {n m zero all end} {end1 Panasonic_FS-A1GT+gfx9000+moonsound 1 0 112 r1 Panasonic_FS-A1GT+gfx9000+moonsound 0 0 100 end0 Panasonic_FS-A1ST+gfx9000 1 1 112 r0 Panasonic_FS-A1ST+gfx9000 0 1 100} {
    lappend ::hs_queue "foreach {v d} {hp_f5 {} hp_seed 41 hp_pause {} hp_again 0 hp_wav 1} { set ::\$v \$d }; set ::hp_n {$::os_p}; set ::hp_o {$::os_o/$n}; set ::hp_machine $m; set ::hp_all $all; set ::hp_end $end; set ::hp_keys {0 -}; set ::os_k 0; set ::hp_hook {after time 10 {os_press $zero}}; source {[file join $::OS_D hs1 hspass.tcl]}"
}
source [file join $::OS_D hs1 hslib.tcl]
hs_qnext
