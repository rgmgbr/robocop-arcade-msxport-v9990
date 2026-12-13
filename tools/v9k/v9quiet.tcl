# tools/v9k/v9quiet.tcl (K3g, 2026-11-30): the turbo R's own V9958 keeps the boot's message in the V9990 edition.
#
# vq_go ROM ROMDIR MACHINE OUT SEED END CHECKS [KEYS]   (or vq_init + vq_with_v9run, then tools/v9k/v9run.tcl's v9r_go)
#   A fresh MACHINE (openMSX's machine+extensions, e.g. Panasonic_FS-A1GT+gfx9000) with ROM in slot 1
#   (tools/openmsx_game.tcl rg_fresh), random power-on RAM from SEED, the keys KEYS (rg_keys' timeline; default
#   tools/openmsx_walk.tcl's shooting walk, ::fxkeys). ROMDIR holds the build's labels (game_v9k.labels,
#   game_v9k.far2.labels).
#   Armed at the renderer's start (V9R_AT = 0100h in the RAM: v9_init, after the boot's message and its two
#   seconds): the V9958's state then is the reference (its whole VRAM, its display registers R#0 without IE1, R#1
#   without IE0, R#2-R#13, R#18, R#23, R#25-R#27, and its palette).
#   - Every write to the V9958's ports 98h-9Bh after that is a fault, except the ones that leave the screen alone:
#     R#15 (the status register's number), R#19 (the line interrupt's line), R#0 and R#1 with only IE1 or IE0
#     changed. OUT/vq_io.txt: a line a site, "KIND pc PC blk BLOCK n COUNT first t T VALUE" (BLOCK: the ROM's 8 KiB
#     block at the PC's page, or bios / ram).
#   - At each second of CHECKS (from the arming) and 8 s after each x_flow_go (a round's end or a game over), the
#     V9958's state against the reference: OUT/vq_res.txt "check T ok" or "check T FAULT ...".
#   At END s (from the arming): OUT/vq_res.txt "end T writes N faults F message yes|no", the machine paused.
set ::VQ_DIR [file dirname [file normalize [info script]]]
source [file join $::VQ_DIR .. openmsx_game.tcl]
source [file join $::VQ_DIR .. openmsx_walk.tcl]

proc vq_label {path name} {
    set f [open $path r]
    set d [read $f]
    close $f
    if {![regexp -line "^${name}:\\s+equ\\s+\\\$(\[0-9a-fA-F\]+)" $d -> hex]} { error "no $name in $path" }
    return [expr {"0x$hex"}]
}
proc vq_go {rom romdir machine out seed end checks {keys ""}} {
    vq_init $romdir $out $end $checks
    if {$keys eq ""} { set keys $::fxkeys }
    rg_fresh $machine $rom [list vq_start $seed $keys]
}
# vq_init ROMDIR OUT END CHECKS: the state alone, for a run started otherwise; vq_with_v9run: tools/v9k/v9run.tcl's
# v9r_go then runs these checks beside its dumps (v9r_start calls vq_watch after its own set-up)
proc vq_with_v9run {} {
    if {[info procs v9r_start0] eq ""} { rename v9r_start v9r_start0 }
    proc v9r_start {args} { v9r_start0 {*}$args; vq_watch }
}
proc vq_init {romdir out end checks} {
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    file mkdir $out
    foreach f [glob -nocomplain -directory $out vq_*.txt] { file delete $f }
    set ::vq_out $out
    set ::vq_armed 0
    set ::vq_latch 0
    set ::vq_writes 0
    set ::vq_faults 0
    set ::vq_msg no
    set ::vq_end $end
    set ::vq_checks $checks
    set ::vq_flow [vq_label [file join $romdir game_v9k.far2.labels] x_flow_go]
    set ::vq_flowbank [vq_label [file join $romdir game_v9k.labels] FAR2_BANK]
    array unset ::vq_n
    array unset ::vq_first
}
proc vq_start {seed keys} {
    rg_ram_random $seed
    rg_keys $keys
    vq_watch
}
proc vq_watch {} {
    # (m2r5) the game ROM's own block debuggable by name: "<carta's path> romblocks" (openMSX names a cartridge ROM's after
    # its file). The last "* romblocks" in `debug list` was another device's on the FS-A1GT ("Firmware romblocks"): its
    # labels were 255 or 0, so the x_flow_go check below never fired (m2r4's e6 and e7).
    set ::vq_romdbg ""
    set rom [lindex [carta] 1]
    foreach d [debug list] {
        if {$d eq "$rom romblocks"} { set ::vq_romdbg $d }
    }
    if {$::vq_romdbg eq ""} {
        foreach d [debug list] {
            if {[string match -nocase "*.rom romblocks" $d]} { set ::vq_romdbg $d }
        }
    }
    debug set_watchpoint write_io {0x98 0x9B} {} vq_w
    debug set_watchpoint read_io 0x99 {} {set ::vq_latch 0}
    set ::vq_bp [debug set_bp 0x0100 {[pc_in_slot 3 0]} vq_arm]
    debug set_bp $::vq_flow "\[debug read {$::vq_romdbg} $::vq_flow\] == $::vq_flowbank" vq_flowgo
}
proc vq_state {} {
    set s [debug read_block VRAM 0 [debug size VRAM]]
    foreach r {0 1 2 3 4 5 6 7 8 9 10 11 12 13 18 23 25 26 27} {
        set v [debug read {VDP regs} $r]
        if {$r == 0} { set v [expr {$v & 0xEF}] }
        if {$r == 1} { set v [expr {$v & 0xDF}] }
        append s [binary format c $v]
    }
    append s [debug read_block {VDP palette} 0 [debug size {VDP palette}]]
    return $s
}
proc vq_arm {} {
    if {$::vq_armed} return
    set ::vq_armed 1
    set ::vq_t0 [machine_info time]
    set ::vq_r0 [debug read {VDP regs} 0]
    set ::vq_r1 [debug read {VDP regs} 1]
    set ::vq_ref [vq_state]
    if {[string first "THE PICTURE IS ON THE V9990" [string range $::vq_ref 0 4095]] >= 0} { set ::vq_msg yes }
    vq_log [format "armed t %.3f R#0 %02X R#1 %02X R#9 %02X R#23 %02X message %s" $::vq_t0 $::vq_r0 $::vq_r1 \
        [debug read {VDP regs} 9] [debug read {VDP regs} 23] $::vq_msg]
    foreach t $::vq_checks { after time $t [list vq_check $t] }
    after time $::vq_end vq_finish
}
proc vq_flowgo {} {
    if {!$::vq_armed} return
    set t [expr {[machine_info time] - $::vq_t0}]
    vq_log [format "x_flow_go t %.3f" $t]
    after time 8 [list vq_check [format "flow+8 (%.1f)" [expr {$t + 8}]]]
}
proc vq_w {} {
    set port [expr {$::wp_last_address & 0xFF}]
    set v [expr {$::wp_last_value & 0xFF}]
    if {$port == 0x99} {
        if {$::vq_latch == 0} {
            set ::vq_latch 1
            set ::vq_v1 $v
            set ::vq_pc1 [reg pc]
            return
        }
        set ::vq_latch 0
        if {!$::vq_armed} return
        set d $::vq_v1
        if {$v & 0x80} {
            set r [expr {$v & 0x3F}]
            if {$r == 15 || $r == 19} return
            if {$r == 0 && (($d ^ $::vq_r0) & 0xEF) == 0} return
            if {$r == 1 && (($d ^ $::vq_r1) & 0xDF) == 0} return
            vq_bad "R#$r" [format %02X $d] $::vq_pc1
        } else {
            vq_bad addr [format %02X%02X $v $d] $::vq_pc1
        }
        return
    }
    if {!$::vq_armed} return
    vq_bad [format port%02X $port] [format %02X $v] [reg pc]
}
proc vq_bad {kind val pc} {
    if {$pc >= 0x4000 && $pc < 0xC000 && $::vq_romdbg ne ""} {
        set blk [debug read $::vq_romdbg $pc]
    } elseif {$pc < 0x4000 && [pc_in_slot 0]} {
        set blk bios
    } else {
        set blk ram
    }
    set key [format "%s pc %04X blk %s" $kind $pc $blk]
    if {![info exists ::vq_n($key)]} {
        set ::vq_n($key) 0
        set ::vq_first($key) [format "t %.3f %s" [expr {[machine_info time] - $::vq_t0}] $val]
    }
    incr ::vq_n($key)
    incr ::vq_writes
}
proc vq_check {t} {
    set now [vq_state]
    if {$now eq $::vq_ref} {
        vq_log "check $t ok"
        return
    }
    incr ::vq_faults
    set nv [debug size VRAM]
    set nd 0
    set first -1
    for {set a 0} {$a < $nv} {incr a} {
        if {[string index $now $a] ne [string index $::vq_ref $a]} {
            incr nd
            if {$first < 0} { set first $a }
        }
    }
    set rest [expr {[string range $now $nv end] eq [string range $::vq_ref $nv end] ? "same" : "changed"}]
    vq_log [format "check %s FAULT vram %d bytes (first %05X) registers+palette %s" $t $nd $first $rest]
}
proc vq_log {line} {
    set f [open [file join $::vq_out vq_res.txt] a]
    puts $f $line
    close $f
}
proc vq_finish {} {
    set f [open [file join $::vq_out vq_io.txt] w]
    foreach key [lsort [array names ::vq_n]] {
        puts $f "$key n $::vq_n($key) first $::vq_first($key)"
    }
    close $f
    vq_log [format "end %.3f writes %d faults %d message %s" [expr {[machine_info time] - $::vq_t0}] \
        $::vq_writes $::vq_faults $::vq_msg]
    set ::pause on
}
