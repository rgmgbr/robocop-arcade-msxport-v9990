# tools/v9k/tm3b/tb_go.tcl (TM3B, 2026-12-03): the run queue as run ($SP: the session scratchpad); see docs/V9990_PLAN.md TM3B.
# TM3B's runs in one lane (2026-12-03): tick-locked walks (K4f's keys, but in the play each tick's input is set at
# read_input's ri3 from the tick's number: right, right+fire every 6 ticks, a jump every 25th) of test ROM 26 and of
# TM3B's lab build (V9_TESTID 26), and the forced-BUSY lab; every V9990 and OPL4 access logged (tm3a_io.tcl); a
# V9990 frame dumped (rg_dump9) after each upload of a picture whose tick is a multiple of 30; then tm2c's front runs.
set K $SP/v9k/tm3a
set W $SP/tm3b_work
source $K/tools/v9k/k4f/k4f_go.tcl
source $K/tools/v9k/tm3a/tm3a_io.tcl
proc tb_put {line} { puts $::tb_fh $line }
proc tb_seg8 {} { expr {([debug read ioports 0xFC] & 0x1F) == 8} }
proc tb_arm {} {
    catch {close $::tb_fh}
    set ::tb_fh [open [file join $::v9r_out tb.txt] w]
    set ::tb_play 0; set ::tb_tick 0; set ::tb_pend {0 0}; set ::tb_done [dict create]
    debug set_bp $::rg_label(v9_round) {[pc_in_slot 3 0] && [tb_seg8]} tb_round
    debug set_bp $::rg_label(ri3) {} tb_ri3
    debug set_bp $::rg_label(v9_pic) {[pc_in_slot 3 0] && [tb_seg8]} tb_pic
    debug set_bp $::tb_upret {[pc_in_slot 3 0] && [tb_seg8]} tb_up
}
proc tb_round {} { incr ::tb_play; set ::tb_tick 0; tb_put [format "R %.4f %d" [machine_info time] $::tb_play] }
proc tb_ri3 {} {
    if {$::tb_play == 0 || [peek 0xCE05] == 2} return
    incr ::tb_tick
    set ph [expr {$::tb_tick / 6}]
    set c [expr {($ph & 1) ? 24 : 8}]
    if {$ph % 25 == 24} { set c [expr {$c | 32}] }
    reg c $c
    tb_put [format "T %.4f %d %d %s" [machine_info time] $::tb_play $::tb_tick [k4f_hex 0xE020 32]]
}
proc tb_pic {} { set ::tb_pend [list $::tb_play $::tb_tick] }
proc tb_up {} {
    lassign $::tb_pend p t
    tb_put [format "U %.4f %d %d" [machine_info time] $p $t]
    if {$p > 0 && $t % 30 == 0 && ![dict exists $::tb_done $p,$t]} {
        dict set ::tb_done $p,$t 1
        rg_dump9 [file join $::v9r_out [format p%dt%05d $p $t]] - $t
    }
}
if {[info procs k4f_arm0] eq ""} { rename k4f_arm k4f_arm0 }
proc k4f_arm {} { k4f_arm0; tio_arm [file join $::v9r_out io.txt]; tb_arm }
if {[info procs v9r_end0] eq ""} { rename v9r_end v9r_end0 }
proc v9r_end {} {
    tio_disarm
    catch {close $::tb_fh}
    catch v9r_end0
    set f [open [file join $::v9r_out DONE] w]; puts $f [machine_info time]; close $f
    after realtime 1 tq_next
}
proc tb_run {upret args} { set ::tb_upret $upret; k4f_run {*}$args }

set M Panasonic_FS-A1GT+gfx9000+moonsound
set O $SP/v9k/k4m_b2/game_v9k_test26
set N $W/lab26/game_v9k_test26
set ::tq [list \
  [list tb_run 0x0633 $SP/tm3a_work/t26.rom $O.far31.labels $O.far30.labels $M $W/WO 41 200 walk {} {}] \
  [list tb_run 0x0630 $N.rom $N.far31.labels $N.far30.labels $M $W/WN 41 200 walk {} {}] \
  [list tb_run 0x0630 $W/lab26/forced.rom $N.far31.labels $N.far30.labels $M $W/WF 41 110 walk {} {}] ]
proc tq_next {} {
    set f [open $::W/tq.txt a]; puts $f "next [clock seconds] [llength $::tq]"; close $f
    if {![llength $::tq]} {
        catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
        catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
        source $::K/tools/v9k/tm2c.tcl
        tc_init $::W/TC
        set ::tc_q [list [list old $SP/tm3a_work/t26.rom $SP/v9k/k4m_b2/game_v9k_test26 Panasonic_FS-A1GT+gfx9000+moonsound 41 game] \
                         [list new $::W/lab26/game_v9k_test26.rom $::W/lab26/game_v9k_test26 Panasonic_FS-A1GT+gfx9000+moonsound 41 game] \
                         [list nopl $::W/lab26/game_v9k_test26.rom $::W/lab26/game_v9k_test26 Panasonic_FS-A1GT+gfx9000 41 game]]
        tc_next
        return
    }
    set c [lindex $::tq 0]
    set ::tq [lrange $::tq 1 end]
    uplevel #0 $c
}
