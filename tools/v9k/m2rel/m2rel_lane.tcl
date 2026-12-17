# tools/v9k/m2rel/m2rel_lane.tcl (m2rel, 2026-12-17): the release's untagged ROM on fresh machines, one course after
# another in one openMSX session (tools/v9k/v9run.tcl v9r_go: a fresh MACHINE, random power-on RAM and V9990 VRAM from
# SEED, the ROM in slot 1, unthrottled). Before sourcing: ::rl_o (the runs' folder, a trailing /) and ::rl_list, a list of
# {NAME ROM LABELS MACHINE SEED END KEYS DUMPS}:
#   KEYS idle: no key from the reset; play: SPACE at 10.00-10.30 s (the title's start), then from 26 s right and
#   right+fire in turn every 0.2 s, a jump every 25th (tools/v9k/k4f/k4f_go.tcl k4f_keys's walk);
#   DUMPS: the emulated seconds of a V9990 dump (rg_dump9: OUT/dSSS.S.v9*; tools/v9k/v9sheet.py renders them).
# Each course's folder ${::rl_o}NAME gets v9r_log.txt (a line a dump: the logic ticks so far), rl_pc.txt (a line a dump:
# the time, PC, SP, the main code's banks) and at its end v9r_res.txt and v9958.txt (the turbo R's own V9958: its TEXT1
# name table's 27 rows as text). ${::rl_o}rl.done when every course has ended.
set ::RL_K [file normalize [file join [file dirname [info script]] .. .. ..]]
foreach id [after info] { if {[regexp {^(v9r_|rg_|rl_)} [lindex [after info $id] 0]]} { after cancel $id } }
source $::RL_K/tools/v9k/v9run.tcl
proc rl_keys {mode end} {
    if {$mode eq "idle"} { return {0 -} }
    set k {0 - 10.00 A 10.30 -}
    set n 0
    for {set t 2600} {$t < $end * 100} {incr t 20} {
        incr n
        lappend k [format %.2f [expr {$t / 100.0}]] [expr {$n % 25 == 0 ? "RJ" : ($n % 2 ? "RA" : "R")}]
    }
    return $k
}
proc rl_put {name line} { set f [open [file join $::v9r_out $name] a]; puts $f $line; close $f }
proc rl_pc {t} {
    rl_put rl_pc.txt [format "t %.3f pc %04X sp %04X ticks %d" [machine_info time] [reg pc] [reg sp] $::v9r_nt]
}
proc rl_text {} {
    set v [rg_bytes VRAM 0 1080]
    set f [open [file join $::v9r_out v9958.txt] w]
    for {set r 0} {$r < 27} {incr r} {
        set s ""
        foreach c [lrange $v [expr {$r * 40}] [expr {$r * 40 + 39}]] {
            append s [expr {$c >= 32 && $c < 127 ? [format %c $c] : "."}]
        }
        puts $f $s
    }
    close $f
}
if {[info commands rl_start0] eq ""} { rename v9r_start rl_start0 }
proc v9r_start {seed end dumps keys} {
    rl_start0 $seed $end $dumps $keys
    foreach t $dumps { after time $t [list rl_pc $t] }
}
# (cr2_go.tcl cr2_vend) the end at the next V9990 frame's exit when the game's dispatcher is in, else at once
proc v9r_end {} {
    rl_text
    if {[rg_v9stub]} { set ::v9r_bp [debug set_bp [lindex $::v9b_at 1] {} v9r_take]; return }
    set ::v9r_bp [debug set_bp 0xFFFF {} {}]
    v9r_take
}
proc rl_seq {items done} {
    if {![llength $items]} { set f [open $done w]; puts $f done; close $f; return }
    lassign [lindex $items 0] name rom lab machine seed end keys dumps
    set o ${::rl_o}$name
    file mkdir $o
    file delete -force [file join $o v9r_res.txt] [file join $o rl_pc.txt] [file join $o v9958.txt]
    v9r_go $rom $lab $machine $o $seed $end $dumps [rl_keys $keys $end]
    after realtime 5 [list rl_wait [file join $o v9r_res.txt] [lrange $items 1 end] $done]
}
proc rl_wait {f rest done} {
    if {[file exists $f]} { rl_seq $rest $done; return }
    if {[info exists ::rg_error]} { set g [open $done w]; puts $g "error $::rg_error"; close $g; return }
    after realtime 5 [list rl_wait $f $rest $done]
}
file mkdir $::rl_o
file delete -force ${::rl_o}rl.done
rl_seq $::rl_list ${::rl_o}rl.done
