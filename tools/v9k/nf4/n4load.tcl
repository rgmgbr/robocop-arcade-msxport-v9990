# tools/v9k/nf4/n4load.tcl (nf4, 2026-12-19): what the V9990's screen shows while a round is loaded, for tools/v9k/nf4/n4load.py: a frame
# every tenth of a second from a moment on until the round's first tick, and a second of its play. Part of a ::bn_hook of
# tools/v9k/bn2/bn2.tcl, after tools/v9k/jy4/burst.tcl. Set before it:
#   ::nl_from T    the machine's time to start at; "round 4's clear": with tools/v9k/nf2/r45.tcl sourced before this file
#   ::nl_map M     the map whose first tick ends it (3: round 5; 4: round 4)
#   ::nl_dt S      seconds between two frames (default 0.1)
# Writes OUT/load.jyb (tools/v9k/jy4/burst.tcl's records) and OUT/load.txt: "from T", "tick T" (the first tick), "end T".
if {![info exists ::nl_dt]} { set ::nl_dt 0.1 }
set ::nl_on 0
set ::nl_f [open [file join $::bn_o load.txt] w]
set ::jb_f [open [file join $::bn_o load.jyb] w]
fconfigure $::jb_f -translation binary -buffering full -buffersize 262144
set ::jb_keep 1
set ::jb_crc -1
proc nl_put {k} { puts $::nl_f "$k [format %.4f [machine_info time]]" }
proc nl_start {} {
    if {$::nl_on} return
    set ::nl_on 1
    nl_put from
    nl_frame
}
proc nl_frame {} {
    if {$::nl_on != 1} return
    if {!$::jb_on} {
        set ::jb_on 1
        set ::jb_n 1
        set ::jb_i 0
        set ::jb_vr 0
        set ::jb_last ""
        set ::jb_cond [debug set_condition 1 jb_wait]
    }
    after time $::nl_dt nl_frame
}
proc nl_tick {} {
    if {$::nl_on != 1 || [info exists ::nl_t1] || [peek $::rg_label(st_map)] != $::nl_map} return
    set ::nl_t1 [machine_info time]
    nl_put tick
    after time 1.0 nl_stop
}
proc nl_stop {} {
    set ::nl_on 2
    after time 0.1 { nl_put end; close $::nl_f; close $::jb_f; unset ::jb_f; set ::jb_keep 0; bn_done }
}
unset -nocomplain ::nl_t1
debug set_bp $::rg_label(tk_go) {} nl_tick
if {$::nl_from eq "round 4's clear"} {
    catch {rename nl_r45_put {}}
    rename r45_put nl_r45_put
    proc r45_put {k} { nl_r45_put $k; if {$k == 4} nl_start }
} else {
    after time [expr {$::nl_from - [machine_info time]}] nl_start
}
