# tools/v9k/jy4/j4run.tcl (jy4, 2026-12-18): what map 4's picture is made from and what it makes, every picture of a run, for
# tools/v9k/jy4/j4chk.py. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, beside the pilot (tools/v9k/jy2/r4pilot.tcl), after
# tools/v9k/jy4/burst.tcl.
#   ::j4_every N   the V9990's frame that first shows every Nth picture (burst.tcl's records, all in OUT/j4.jyb; 0: none)
#   ::j4_max N     at most so many frames (default 600)
#   ::j4_rows {T N ...}   and from the time T on N frames of the V9990 in a row, whatever picture they show (no flicker: each
#                  must be the whole picture that the last blank took; default none)
#   ::j4_map {M R} the map and the round it is for (default {4 4}; round 5, step nf4: {3 5}, after its pilot, tools/v9k/nf2/r5pilot.tcl)
# Writes OUT/j4.bin, a record a picture: "J4P1", v9_npic at its start (word), the length of what follows packed (int), the
#   start's and the end's time (doubles), then, zlib: at its start (m4_pic) C000h-FFFFh, 0000h-00FFh, 1B80h-1BFFh, 3900h-39FFh;
#   at its end (v9_ready 1) 3100h-32FFh (SLOTKEY), 3400h-35FFh (SATBUF), 3900h-39FFh, 3D00h-3DFFh (LINECNT).
# A frame in j4.jyb is followed by a record "N", v9_npic as the picture it shows had it at its start (word).
if {![info exists ::j4_every]} { set ::j4_every 0 }
if {![info exists ::j4_max]} { set ::j4_max 600 }
if {![info exists ::j4_rows]} { set ::j4_rows {} }
if {![info exists ::j4_map]} { set ::j4_map {4 4} }
set ::j4_rdy -1
set ::j4_shown -1
bn_labels 31
set ::j4_on 0
set ::j4_shots 0
set ::j4_f [open [file join $::bn_o j4.bin] w]
fconfigure $::j4_f -translation binary -buffering full -buffersize 262144
set ::jb_f [open [file join $::bn_o j4.jyb] w]
fconfigure $::jb_f -translation binary -buffering full -buffersize 262144
set ::jb_keep 1
set ::jb_crc -1
proc j4_w {a} { expr {[peek $a] + 256 * [peek [expr {$a + 1}]]} }
proc j4_begin {} {
    if {$::j4_vr < 0} { set ::j4_vr 0; set ::j4_sc [debug set_condition 1 j4_sync] }
    set ::j4_on 1
    set ::j4_n [j4_w 0x3902]
    set ::j4_t0 [machine_info time]
    set ::j4_ram "[debug read_block memory 0xC000 0x4000][debug read_block memory 0 256][debug read_block memory 0x1B80 128][debug read_block memory 0x3900 256]"
}
proc j4_end {} {
    set ::j4_on 0
    set d [zlib compress "$::j4_ram[debug read_block memory 0x3100 512][debug read_block memory 0x3400 512][debug read_block memory 0x3900 256][debug read_block memory 0x3D00 256]" 1]
    puts -nonewline $::j4_f "J4P1[binary format sidd $::j4_n [string length $d] $::j4_t0 [machine_info time]]$d"
    if {$::j4_every && $::j4_shots < $::j4_max && $::j4_n % $::j4_every == 0 && !$::jb_on && [peek $::rg_label(flow)] == 0} j4_arm
}
# the frame that shows it: the first display after the next blank's start (the blank's interrupt takes the picture that is
# ready). The displays' starts are a whole number of frames from the one found at the run's first picture.
set ::J4_P [expr {262 * $::JB_LN}]
set ::j4_sy ""
set ::j4_vr -1
proc j4_sync {} {
    set vr [expr {[debug read ioports 0x65] & 0x40}]
    if {$::j4_vr == 64 && !$vr} { debug remove_condition $::j4_sc; set ::j4_sy [machine_info time] }
    set ::j4_vr $vr
}
proc j4_next {} {
    set t [machine_info time]
    set k [expr {ceil(($t - $::j4_sy - 212 * $::JB_LN) / $::J4_P)}]
    expr {$::j4_sy + ($k + 1) * $::J4_P - $t}
}
proc j4_arm {} {
    if {$::j4_sy eq ""} return
    set ::j4_fr $::j4_n
    incr ::j4_shots
    set ::jb_on 1
    set ::jb_n 1
    set ::jb_i 0
    set ::jb_last ""
    after time [j4_next] {set ::jb_t0 [machine_info time]; jb_first}
}
# frames in a row: the picture shown is the last one that a blank took (v9_ready 1, then 0)
proc j4_row {n} {
    if {$::jb_on || $::j4_sy eq "" || [peek $::rg_label(flow)]} { after time 0.05 [list j4_row $n]; return }
    set ::jb_on 1
    set ::jb_n $n
    set ::jb_i 0
    set ::jb_last ""
    after time [j4_next] {set ::jb_t0 [machine_info time]; jb_first}
}
foreach {t n} $::j4_rows { after time [expr {$t - [machine_info time]}] [list j4_row $n] }
debug set_watchpoint write_mem 0x3900 {} {if {$::wp_last_value == 1} { set ::j4_rdy $::j4_n } elseif {$::wp_last_value == 0} { set ::j4_shown $::j4_rdy }}
catch {rename j4_jb_end {}}
rename jb_end j4_jb_end
proc jb_end {} {
    if {$::jb_n > 1} { set ::j4_fr $::j4_shown }    ;# (the blank's routine clears v9_ready after the frame's first line)
    jb_put N 211 [binary format s $::j4_fr]
    j4_jb_end
}
set ::j4_c "\[peek $::rg_label(st_map)\] == [lindex $::j4_map 0] && \[peek $::rg_label(st_round)\] == [lindex $::j4_map 1]"
debug set_bp $::bl31(v9_pic) $::j4_c j4_begin
debug set_watchpoint write_mem 0x3900 {$::j4_on && $::wp_last_value == 1} j4_end
catch {rename bn_done_j4 {}}            ;# (bn2.tcl is read again for each run of a queue)
rename bn_done bn_done_j4
proc bn_done {} {
    set ::j4_on 0
    foreach f {j4_f jb_f} { if {[info exists ::$f]} { close [set ::$f]; unset ::$f } }
    set ::jb_keep 0
    foreach f {r4_f r5_f} { catch {flush [set ::$f]} }  ;# (the pilot's log: a course cut by its time leaves its last lines in the channel)
    bn_done_j4
}
