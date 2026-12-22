# tools/v9k/eq2/eyesq.tcl (eq2v, 2026-12-21): whole games kept frame by frame (tools/v9k/eq2/eyes.tcl), one after another in a headless openMSX, for
# tools/v9k/eq2/look.py. Before sourcing:
#   ::eq_o     the runs' folder;  ::eq_p, ::eq_f5, ::eq_inv   the prefixes of a D4 build (plain, CHEAT=1, CHEAT=1 INVULN=1; PRE.rom with its labels beside it)
#   ::eq_only  the courses: those of tools/v9k/hv1/chipq.tcl by their names (r1 r2 r4c r5c bn f5 f5d o1 o2 o4 o5 g1 g2 i5 idle), then "chain" (rounds 2, 3, 4 and
#              5 by keys to their real ends, the name entry, the front), then "soak" (::eq_seeds, tools/v9k/eq1/soak.tcl's own form). "more": ::eq_more's, each a
#              list as chipq.tcl's cq_run takes it (NAME MACHINE PREFIX SECONDS KEYS ?F5S? ?HOOK? ?EXTRA?)
# The chain needs an openMSX just booted, alone in its ::eq_then's line, and labels beside its ROM as tools/v9k/nft57/chain57.tcl reads them (vq_<name>/, made by
# tools/v9k/m2t45/mkp45.sh).
#   ::eq_tail  the chain's seconds from round 2's clear on (540);  ::eq_then {FILE ...}  lists like this one's own, sourced one after another when it is over
# The files of a course lie in ::eq_o/NAME (the chain's marks in chain/, a seed's in soak/sNNNNN). ::eq_o/EYES.done when all is over.
foreach {n v} {eq_only {r1} eq_more {} eq_seeds {} eq_tail 540 eq_f5 "" eq_inv "" eq_then {}} { if {![info exists ::$n]} { set ::$n $v } }
set ::EQ_DIR [file dirname [file normalize [info script]]]
set ::EQ_T [file dirname $::EQ_DIR]
file mkdir $::eq_o
file delete [file join $::eq_o EYES.done]
proc eq_read {f} { set h [open $f]; set t [read $h]; close $h; return $t }
proc eq_eyes {o} { source [file join $::EQ_DIR eyes.tcl]; ey_on $o }
proc eq_map {t l} {
    foreach {a b} $l { if {[string first $a $t] < 0} { error "eyesq: not found: $a" } }
    string map $l $t
}
proc eq_done {} {
    set f [open [file join $::eq_o EYES.done] w]
    close $f
    if {[llength $::eq_then]} { set g [lindex $::eq_then 0]; set ::eq_then [lrange $::eq_then 1 end]; after realtime 1 [list uplevel #0 [list source $g]] }
}
# what is left: the courses, the chain, the seeds
proc eq_go {} {
    set l {}
    foreach n $::eq_only { if {$n ni {chain soak}} { lappend l $n } }
    if {[llength $l]} {
        set ::eq_only [lsearch -all -inline -regexp $::eq_only {^(chain|soak)$}]
        set ::cq_o $::eq_o; set ::cq_p $::eq_p; set ::cq_f5 $::eq_f5; set ::cq_inv $::eq_inv; set ::cq_only $l; set ::cq_rule 1; set ::cq_crc 0
        set f [file join $::EQ_T hv1 chipq.tcl]
        uplevel #0 [eq_map [eq_read $f] [list {[info script]} $f {source [file join $::CQ_DIR chip.tcl]; ch_on $::bn_o $::bn_end} {eq_eyes $::bn_o} \
            {cq_run zero $cq_gt $::cq_p 12 {0 -}} {cq_run zero $cq_gt $::cq_p 12 {0 -}; foreach c $::eq_more { cq_run {*}$c }; set ::eq_more {}}]]
        lappend ::bn_queue eq_next
        return
    }
    if {"chain" in $::eq_only} {
        set ::eq_only [lsearch -all -inline -not -exact $::eq_only chain]
        foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }
        foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }
        file mkdir $::eq_o/chain
        foreach {v d} [list c54_n $::eq_p c54_o $::eq_o/chain/ c54_m G c54_tail $::eq_tail c54_dt 1000.0] { set ::$v $d }
        after machine_switch { after time 2 { eq_eyes $::eq_o/chain } }      ;# (the labels are read by then)
        uplevel #0 [list source [file join $::EQ_T nft57 chain57.tcl]]
        eq_wait $::eq_o/chain/c54.done
        return
    }
    if {"soak" in $::eq_only} {
        set ::eq_only [lsearch -all -inline -not -exact $::eq_only soak]
        foreach {v d} [list sk_p $::eq_p sk_f5 $::eq_f5 sk_inv $::eq_inv sk_o $::eq_o/soak sk_seeds $::eq_seeds sk_more 0 sk_chip 0 sk_every 100000.0] { set ::$v $d }
        uplevel #0 [list source [file join $::EQ_T eq1 soak.tcl]]
        if {[info commands eq_sk_hook] ne ""} { rename eq_sk_hook "" }
        rename sk_hook eq_sk_hook
        proc sk_hook {} { eq_sk_hook; eq_eyes $::bn_o }
        eq_wait $::eq_o/soak/ALL
        return
    }
    eq_done
}
# (the last script of bn2's queue: bn_qnext would start a machine after it)
proc eq_next {} { after realtime 1 eq_go; return -level 2 }
proc eq_wait {f} { if {[file exists $f]} { catch { ey_off }; after realtime 2 eq_go } else { after realtime 2 [list eq_wait $f] } }
eq_go
