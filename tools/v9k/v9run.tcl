# tools/v9k/v9run.tcl (K3d, 2026-11-30): a run of the V9990 edition's game ROM on a fresh machine, for the checks.
#
# v9r_go ROM LABELS MACHINE OUT SEED END DUMPS [KEYS [BURSTS]]   (BURSTS: {T N ...}, v9r_burst's)
#   a fresh MACHINE (openMSX's machine+extensions, e.g. Panasonic_FS-A1GT+gfx9000), random power-on RAM and V9990
#   VRAM and palette from SEED (rg_ram_random), the ROM in slot 1 (Konami SCC), unthrottled; the keys KEYS (rg_keys'
#   timeline; default the shooting walk of tools/openmsx_walk.tcl, ::fxkeys); at each emulated second of DUMPS a
#   band dump (rg_dump9: the frame's three palettes, tools/openmsx_game.tcl) into OUT/dSSS.S; at END s
#   OUT/v9r_res.txt and the machine paused.
# OUT/v9r_log.txt: a line at each dump request and at the end, "t T ticks N", N the logic ticks (tk_go's
#   breakpoint, from LABELS) so far; the renderer's own counters are in each dump's .v9vars (VARS9).
# OUT/v9r_res.txt: "end T ticks N vars <64 numbers>" (VARS9 at the last V9990 interrupt's exit), written last.
# OUT/v9r_miss.txt (with ::v9r_miss set to the label os_miss's address in page 0, v9r.asm's labels): a line a
#   miss, "t T type X frame F" (at most 200).
set ::V9R_DIR [file dirname [file normalize [info script]]]
source [file join $::V9R_DIR .. openmsx_game.tcl]
source [file join $::V9R_DIR .. openmsx_walk.tcl]

proc v9r_go {rom labels machine out seed end dumps {keys ""} {bursts ""}} {
    set ::v9r_bursts $bursts
    # an earlier run's breakpoints and watchpoints outlive its machine: none of them here
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    set ::v9b_bp ""
    set ::v9b_q {}
    set ::v9b_st wait
    file mkdir $out
    foreach f [glob -nocomplain -directory $out d*.v9* v9r_*.txt] { file delete $f }
    set ::v9r_out $out
    set ::v9r_done 0
    set ::v9r_nt 0
    set ::v9r_nm 0
    rg_labels $labels
    if {$keys eq ""} { set keys $::fxkeys }
    rg_fresh $machine $rom [list v9r_start $seed $end $dumps $keys]
}
proc v9r_log {line} {
    set f [open [file join $::v9r_out v9r_log.txt] a]
    puts $f $line
    close $f
}
proc v9r_start {seed end dumps keys} {
    rg_ram_random $seed
    rg_keys $keys
    debug set_bp $::rg_label(tk_go) {} {incr ::v9r_nt}
    if {[info exists ::v9r_miss]} {
        debug set_bp $::v9r_miss {[pc_in_slot 3 0]} v9r_miss_hit
    }
    foreach t $dumps {
        after time $t [list v9r_dump $t]
    }
    foreach {t n} $::v9r_bursts { v9r_burst $t $n }
    after time $end v9r_end
}
proc v9r_dump {t} {
    v9r_log [format "t %.3f ticks %d" [machine_info time] $::v9r_nt]
    rg_dump9 [file join $::v9r_out [format d%05.1f $t]] - $::v9r_nt
}
proc v9r_miss_hit {} {
    if {[incr ::v9r_nm] > 200} return
    set f [open [file join $::v9r_out v9r_miss.txt] a]
    puts $f [format "t %.3f ix %04X type %02X frame %02X" [machine_info time] [reg ix] \
        [peek [expr {([reg ix] + 1) & 0xFFFF}]] [peek [expr {([reg ix] + 6) & 0xFFFF}]]]
    close $f
}
proc v9r_end {} {
    rg_v9stub
    set ::v9r_bp [debug set_bp [lindex $::v9b_at 1] {} v9r_take]
}
proc v9r_take {} {
    debug remove_bp $::v9r_bp
    v9r_log [format "t %.3f ticks %d" [machine_info time] $::v9r_nt]
    set f [open [file join $::v9r_out v9r_res.txt] w]
    puts $f [format "end %.3f ticks %d vars %s" [machine_info time] $::v9r_nt [rg_bytes memory 0x3900 512]]
    close $f
    set ::pause on
    set ::v9r_done 1
}

# v9r_burst T N: at T s, N band dumps of N V9990 frames in a row (OUT/dSSS.S_KK): the dense dumps of a scene change
proc v9r_burst {t n} {
    after time $t [list v9r_burst_go $t $n]
}
proc v9r_burst_go {t n} {
    v9r_log [format "t %.3f ticks %d burst %d" [machine_info time] $::v9r_nt $n]
    for {set k 0} {$k < $n} {incr k} {
        rg_dump9 [file join $::v9r_out [format d%05.1f_%02d $t $k]] - $::v9r_nt
    }
}
