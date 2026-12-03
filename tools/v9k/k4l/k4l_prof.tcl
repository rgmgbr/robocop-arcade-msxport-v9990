# tools/v9k/k4l/k4l_prof.tcl (K4l, 2026-12-03): a PC sampler over K4k's runs (tools/v9k/k4k/k4k_go.tcl, TM2F's walk
# through tools/v9k/paltime.tcl pt_run or k4f_run), for the pace's breakdown by routine (tools/v9k/k4l/k4l_prof.py).
# Set ::k4l_win {T0 T1 T0 T1 ...} (emulated seconds) and ::k4l_dt (s) before the run. Sampling costs no emulated time.
# OUT/k4l_prof.txt:
#   "PC ram0 sh_a sh_8 t tick npic"    a sample every ::k4l_dt within the windows (ram0: page 0 is slot 3-0's RAM, the
#                                      V9990 renderer's code; tick the harness's logic ticks; npic the pictures, 3902h)
#   "P t npic nsat recs tick"          each picture's table closed (msx/v9k/v9r.asm sc4): its sprites (nsat) and the
#                                      records drawn (om_mark's calls since the last picture)
proc k4l_on {t1} {
    set ::k4l_run 1
    set ::k4l_no 0
    set ::k4l_f [open [file join $::v9r_out k4l_prof.txt] a]
    k4l_tick $t1
}
proc k4l_tick {t1} {
    if {[machine_info time] >= $t1} { set ::k4l_run 0; close $::k4l_f; return }
    after time $::k4l_dt [list k4l_tick $t1]
    set pc [reg pc]
    set r0 0
    if {$pc < 0x4000 && [catch {expr {[pc_in_slot 3 0] ? 1 : 0}} r0]} { set r0 9 }
    catch {puts $::k4l_f [format "%04x %d %d %d %.5f %d %d" $pc $r0 [peek $::k4l_sa] [peek $::k4l_s8] \
        [machine_info time] $::v9r_nt [k4f_w16 0x3902]]}
}
proc k4l_obj {} { incr ::k4l_no }
# "G t tick queue" a full evaluation of a queue's head (msx/v9k/v9gate.asm gg1d); "I t tick" ED-209's entrance count (gi_go)
proc k4l_ev {} { if {$::k4l_run && [k4i_far]} { puts $::k4l_f [format "G %.5f %d %d" [machine_info time] $::v9r_nt [expr {[reg bc] & 255}]] } }
proc k4l_ei {} { if {$::k4l_run && [k4i_far]} { puts $::k4l_f [format "I %.5f %d" [machine_info time] $::v9r_nt] } }
proc k4l_pic {} {
    if {$::k4l_run} {
        puts $::k4l_f [format "P %.5f %d %d %d %d" [machine_info time] [k4f_w16 0x3902] [peek $::k4l_ns] $::k4l_no $::v9r_nt]
    }
    set ::k4l_no 0
}
# k4l_tw ARGS: TM2F's walk (procs.tcl k4i_tw: paltime.tcl pt_run) with the sampler armed after pt_arm (pt_run redefines
# k4f_arm once its k4f_arm0 exists, so the sampler hooks pt_arm, which paltime.tcl defines anew at each source)
proc k4l_arm {} {
    set ::k4l_run 0; set ::k4l_no 0
    set ::k4l_sa $::rg_label(sh_a); set ::k4l_s8 $::rg_label(sh_8); set ::k4l_ns $::rg_label(nsat)
    debug set_bp $::rg_label(om_mark) {[pc_in_slot 3 0]} k4l_obj
    debug set_bp [expr {$::rg_label(sc4) + 3}] {[pc_in_slot 3 0]} k4l_pic
    debug set_bp [k4i_L gg1d] {} k4l_ev
    if {[dict exists $::k4f_l30 gi_go]} { debug set_bp [k4i_L gi_go] {} k4l_ei }
    file delete -force [file join $::v9r_out k4l_prof.txt]
    foreach {t0 t1} $::k4l_win {
        after time [expr {$t0 - [machine_info time]}] [list k4l_on $t1]
    }
}
proc k4l_tw {args} {
    source $::K/tools/v9k/paltime.tcl
    unset -nocomplain ::pt_isr
    catch {rename k4l_pt0 ""}
    rename pt_arm k4l_pt0
    proc pt_arm {} { k4l_pt0; k4l_arm }
    pt_run {*}$args
}
