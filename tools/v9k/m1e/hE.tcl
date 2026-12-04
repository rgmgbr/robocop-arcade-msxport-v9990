# M1E closings harness (M1D's run B form, SP/m1d_work/hR2.tcl): a dump at every V9990 frame from each kill (r_state 6)
# through the new life's opening, and through each round end's closing (flow 1); with each dump the renderer's SLOTKEY
# (3100h-32FFh, at the dump's VI exit) as .v9slot; paltime's log; every V9990/OPL4 access (io.txt); the $30 calls.
# Set before sourcing: ::E_out ::E_kills ::E_clears ::E_end.
set ::SPD /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
set ::C $::SPD/v9k/m1c
set ::E_base $::SPD/m1e_work/rom32/game_v9k_test32
set ::v9r_out $::E_out
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/clean.tcl
m1e_clean
file mkdir $::v9r_out
source $::C/tools/openmsx_game.tcl
source $::C/tools/v9k/paltime.tcl
source $::C/tools/v9k/tm3a/tm3a_io.tcl
rg_labels $::E_base.labels
if {[info procs v9b_out0] eq ""} { rename v9b_out v9b_out0 }
proc v9b_out {} {
    set st $::v9b_st; set q0 [lindex $::v9b_q 0]
    v9b_out0
    if {$st eq "vi" && $::v9b_st eq "frame"} {
        set f [open [lindex $q0 0].v9slot w]; puts $f [rg_bytes memory 0x3100 512]; close $f
    }
}
set ::m_fh [open $::v9r_out/log.txt w]
set ::m_dump 0
proc m_log {s} { puts $::m_fh [format "%.6f %s" [machine_info time] $s]; flush $::m_fh }
proc m_vbl {} { if {$::m_dump} { rg_dump9 [file join $::v9r_out [format d%07.3f [machine_info time]]] [peek $::rg_label(V9_VBL)] - } }
proc m_sfx {} { m_log "sfx30 vbl [peek $::rg_label(V9_VBL)] hold [peek $::rg_label(V9_HOLD)] flow [peek $::rg_label(flow)] lives [peek $::rg_label(lives)]" }
proc m_end {} {
    m_log [format "END pc %04X hold %02X r8 %02X flow %d lives %d" [reg pc] [peek $::rg_label(V9_HOLD)] [debug read {Sunrise GFX9000 regs} 8] [peek $::rg_label(flow)] [peek $::rg_label(lives)]]
    catch tio_disarm
    catch {flush $::pt_fh; close $::pt_fh}
    close $::m_fh
    close [open $::v9r_out/ALLDONE w]
    if {[info exists ::E_after]} { set a $::E_after; unset ::E_after; after realtime 1 $a } else { set ::pause on }
}
# (M1E) a kill that holds: r_state 6 poked every 20 ms while it is not 6, till a life is lost (2 s at most; a single
# poke at a fixed time was undone in run A, its tick's state written after it)
proc m_kill {n} {
    if {[peek $::rg_label(lives)] < $::m_lives} { m_log "life lost"; return }
    if {[peek $::rg_label(r_state)] != 6} { poke $::rg_label(r_state) 6 }
    if {$n > 0} { after time 0.02 [list m_kill [expr {$n - 1}]] }
}
proc m_boot {} {
    rg_ram_random 41
    rg_v9_random 41
    if {![info exists ::pt_cal]} { set ::pt_cal 1.0 }
    pt_arm
    tio_arm $::v9r_out/io.txt
    debug set_bp $::rg_label(sfx) {[reg a] == 0x30} m_sfx
    debug set_watchpoint write_mem $::rg_label(V9_VBL) {} m_vbl
    after time 15.0 {keymatrixdown 8 1}
    after time 15.4 {keymatrixup 8 1}
    foreach t $::E_kills {
        after time $t "m_log kill; set ::m_lives \[peek $::rg_label(lives)\]; m_kill 100"
        after time [expr {$t - 0.05}] {set ::m_dump 1}; after time [expr {$t + 4.2}] {set ::m_dump 0}
    }
    foreach t $::E_clears {
        after time $t "m_log clear; poke $::rg_label(flow) 1"
        after time [expr {$t - 0.1}] {set ::m_dump 1}; after time [expr {$t + 2.2}] {set ::m_dump 0}
    }
    after time $::E_end m_end
}
rg_fresh Panasonic_FS-A1GT+gfx9000+moonsound $::E_base.rom m_boot
