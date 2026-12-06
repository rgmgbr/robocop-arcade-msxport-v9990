# tools/v9k/or1/or1io.tcl (OR1, 2026-12-06): every access to the OPL4's ports, in and out (7Eh-7Fh the wave part,
# C4h-C7h the FM and the status), logged from a fresh power-on into DIR/TAG.io, for tools/v9k/or1/or1an.py:
#   T0 T1 N d PORT VALUE PC SLOT BLOCK IFF DMIN DMAX
#   - one line an access, or a run of the same read in a row (the same port, PC and value), or of data writes to 7Fh
#     from the same PC; T0/T1 the run's first and last times (s), N its accesses, DMIN/DMAX the least and the most
#     time between two of them (us; - for one);
#   - VALUE: the value written (a run: the last), or for a read what openMSX gives (debug read ioports: openMSX's
#     model, no proof of a real chip's status);
#   - SLOT: the slot selected in PC's page; BLOCK: the cartridge's ROM block mapped at PC (its romblocks debuggable);
#     IFF: the interrupt flags (reg iff).
# - While the wave part's register 06h (the memory's data) is selected, its accesses are summed up instead, in a
#   line "MEM T0 T1 writes W reads R status S pcs {..} dmin DMIN dmax DMAX first {64 bytes}" at the next select.
# - "CPU z80|r800 T" at each change of the active CPU. DIR/TAG.pc: for each PC (slot, block) seen, 64 bytes from PC-24.
# Set-ups: or1_ref (a ROM alone, the key schedule ::or1_keys: {time row mask hold} ...) and or1_arm/or1_disarm (the
# logging alone, inside another run's script: tools/v9k/or1/or1ours.tcl).

proc or1_arm {dir tag} {
    file mkdir $dir
    set ::or1_dir $dir; set ::or1_tag $tag
    set ::or1_io [open $dir/$tag.io w]; set ::or1_pcf [open $dir/$tag.pc w]
    set ::or1_cpu ""; set ::or1_sel -1; set ::or1_run ""; set ::or1_mem ""; array unset ::or1_pcs
    set ::or1_rb ""
    foreach d [debug list] { if {[string match -nocase *romblocks* $d]} { set ::or1_rb $d } }
    puts $::or1_io "# romblocks {$::or1_rb} debuggables: [join [lsearch -all -inline -nocase -regexp [debug list] {moon|ymf|opl|wave|rom}] {, }]"
    set ::or1_wp {}
    lappend ::or1_wp [debug set_watchpoint write_io {0x7E 0x7F} {} {or1_acc w}]
    lappend ::or1_wp [debug set_watchpoint write_io {0xC4 0xC7} {} {or1_acc w}]
    lappend ::or1_wp [debug set_watchpoint read_io {0x7E 0x7F} {} {or1_acc r}]
    lappend ::or1_wp [debug set_watchpoint read_io {0xC4 0xC7} {} {or1_acc r}]
    set ::or1_armed 1
}
proc or1_disarm {} {
    if {![info exists ::or1_armed] || !$::or1_armed} return
    set ::or1_armed 0
    foreach w $::or1_wp { catch {debug remove_watchpoint $w} }
    or1_flush; or1_memflush
    close $::or1_io; close $::or1_pcf
}
proc or1_where {pc} {
    set slot "?"; catch {set slot [join [get_selected_slot [expr {$pc >> 14}]] -]}
    set blk "--"
    if {$::or1_rb ne "" && $pc >= 0x4000 && $pc < 0xC000} { catch {set blk [debug read $::or1_rb $pc]} }
    set k "[format %04X $pc] $slot $blk"
    if {![info exists ::or1_pcs($k)]} {
        set ::or1_pcs($k) 1
        set a [expr {($pc - 24) & 0xFFFF}]
        binary scan [debug read_block memory $a 64] H* hx
        puts $::or1_pcf "$k [format %04X $a] $hx"
    }
    return [list $slot $blk]
}
proc or1_flush {} {
    if {$::or1_run eq ""} return
    lassign $::or1_run t0 t1 n d p v pc slot blk iff dmin dmax
    if {$n == 1} { set dmin -; set dmax - } else { set dmin [format %.2f $dmin]; set dmax [format %.2f $dmax] }
    puts $::or1_io "[format %.7f $t0] [format %.7f $t1] $n $d [format %02X $p] [format %02X $v] [format %04X $pc] $slot $blk $iff $dmin $dmax"
    set ::or1_run ""
}
proc or1_memflush {} {
    if {$::or1_mem eq ""} return
    lassign $::or1_mem t0 t1 nw nr ns pcs dmin dmax first lw
    puts $::or1_io "MEM [format %.7f $t0] [format %.7f $t1] writes $nw reads $nr status $ns pcs {$pcs} dmin [format %.2f $dmin] dmax [format %.2f $dmax] first {$first}"
    set ::or1_mem ""
}
proc or1_acc {d} {
    set p $::wp_last_address
    set t [machine_info time]
    set pc [reg pc]
    if {$d eq "w"} { set v $::wp_last_value } else { set v -1; catch {set v [debug read ioports $p]} }
    set cpu "?"; catch {set cpu [get_active_cpu]}
    if {$cpu ne $::or1_cpu} { or1_flush; or1_memflush; puts $::or1_io "CPU $cpu [format %.7f $t]"; set ::or1_cpu $cpu }
    # the memory's data (06h selected): summed up
    if {$::or1_sel == 6 && !($d eq "w" && $p != 0x7F)} {
        or1_flush
        set pcx [format %04X $pc]
        if {$::or1_mem eq ""} { set ::or1_mem [list $t $t 0 0 0 {} 1e9 0 {} -1] }
        lassign $::or1_mem t0 t1 nw nr ns pcs dmin dmax first lw
        if {[lsearch -exact $pcs "$d$pcx"] < 0} { lappend pcs "$d$pcx"; or1_where $pc }
        if {$d eq "w"} {
            if {$lw >= 0} { set g [expr {($t - $lw) * 1e6}]; if {$g < $dmin} { set dmin $g }; if {$g > $dmax} { set dmax $g } }
            set lw $t; incr nw
            if {[llength $first] < 64} { lappend first [format %02X $v] }
        } elseif {$p == 0x7F} { incr nr } else { incr ns }
        set ::or1_mem [list $t0 $t $nw $nr $ns $pcs $dmin $dmax $first $lw]
        return
    }
    if {$d eq "w" && ($p == 0x7E || ($p >= 0xC4 && $p <= 0xC7))} { or1_memflush }
    if {$d eq "w" && $p == 0x7E} { set ::or1_sel $v }
    lassign [or1_where $pc] slot blk
    set iff [reg iff]
    if {$::or1_run ne ""} {
        lassign $::or1_run t0 t1 n d0 p0 v0 pc0 slot0 blk0 iff0 dmin dmax
        if {$d eq $d0 && $p == $p0 && $pc == $pc0 && (($d eq "r" && $v == $v0) || ($d eq "w" && $p == 0x7F))} {
            set g [expr {($t - $t1) * 1e6}]
            if {$g < $dmin} { set dmin $g }; if {$g > $dmax} { set dmax $g }
            set ::or1_run [list $t0 $t [expr {$n + 1}] $d $p $v $pc $slot $blk $iff $dmin $dmax]
            return
        }
        or1_flush
    }
    set ::or1_run [list $t $t 1 $d $p $v $pc $slot $blk $iff 1e9 0]
}

# --- a ROM alone: FS-A1GT + gfx9000 + moonsound, the ROM in slot 1 -----------------------------------------------
proc or1_ref {rom romtype dir tag end} {
    set ::pause on
    after realtime 0.1 [list or1_ref_go $rom $romtype $dir $tag $end]
}
proc or1_ref_go {rom romtype dir tag end} {
    file mkdir $dir
    set lf [open $dir/run.log a]
    machine Panasonic_FS-A1GT
    set ok ""
    foreach rt [list $romtype ASCII16-X ASCII16] {
        if {[catch {carta insert $rom -romtype $rt} e]} { puts $lf "carta $rt error $e" } else { set ok $rt; break }
    }
    puts $lf "carta: romtype {$ok}: [carta]"; flush $lf
    foreach x {gfx9000 moonsound} { if {[catch {ext $x} e]} { puts $lf "ext $x error $e" } }
    catch {rg_ram_random 7}
    set ::throttle off
    set ::mute off
    or1_arm $dir $tag
    foreach k $::or1_keys {
        lassign $k t row mask hold
        after time $t [list keymatrixdown $row $mask]
        after time [expr {$t + $hold}] [list keymatrixup $row $mask]
    }
    if {[info exists ::or1_rec] && $::or1_rec} { after time 1.0 [list catch [list record start -audioonly -mono $dir/$tag.wav]] }
    after time $end [list or1_ref_end $dir]
    puts $lf "start rom $rom end $end"
    close $lf
    set ::pause off
}
proc or1_ref_end {dir} {
    catch {record stop}
    or1_disarm
    set ::pause on
    set f [open $dir/ALLDONE w]; puts $f done; close $f
}
