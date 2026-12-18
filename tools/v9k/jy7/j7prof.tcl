# tools/v9k/jy7/j7prof.tcl (jy7, 2026-12-18): where the R800 is while the fight runs (ED_PH 2): the PC every ::j7pr_dt seconds, with the bank at
# A000h for what runs there, in two heaps: "pic" from m4_pic to v9_ready, "tick" the rest. OUT/prof.txt: heap bank PC count.
if {![info exists ::bl39]} { bn_labels 39 }
bn_labels 35
bn_labels 31
if {![info exists ::j7pr_dt]} { set ::j7pr_dt 0.00004 }
array set ::j7pr {}
set ::j7pr_h tick
set ::j7pr_on 0
proc j7pr_s {} {
    if {!$::j7pr_on} return
    set pc [reg PC]
    set b [expr {$pc >= 0xA000 && $pc < 0xC000 ? [peek $::rg_label(sh_a)] : $pc >= 0x8000 && $pc < 0xA000 ? [peek $::rg_label(sh_8)] : 0}]
    incr ::j7pr($::j7pr_h,$b,$pc)
    after time $::j7pr_dt j7pr_s
}
debug set_bp $::bl35(m4_pic) {} {
    set ::j7pr_h pic
    if {[peek $::rg_label(ED_PH)] == 2 && !$::j7pr_on} { set ::j7pr_on 1; j7pr_s }
    if {[peek $::rg_label(ED_PH)] != 2} { set ::j7pr_on 0 }
}
debug set_bp $::bl35(m4z3) {} {set ::j7pr_h tick}
proc j7pr_w {} {
    set f [open [file join $::bn_o prof.txt] w]
    foreach {k v} [array get ::j7pr] { puts $f "[string map {, { }} $k] $v" }
    close $f
}
proc j7pr_t {} { j7pr_w; after time 5 j7pr_t }
after time 5 j7pr_t
