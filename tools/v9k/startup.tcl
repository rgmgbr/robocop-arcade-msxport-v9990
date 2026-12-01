# tools/v9k/startup.tcl (D1, 2026-12-01): the V9990 edition's start-up on the turbo R's set-ups, after release 1.0.1
# of the MSX2 edition (upstream's M1F500 and M2MFR: docs/M1F500.md, docs/M2MFR.md). tools/v9k/startup.py judges the log.
#
#   su_init OUT                          the log OUT/su_log.txt; the V9990 dumps OUT/dumps/TAG_60.* (rg_dump9_now)
#   su_set a|b|p ROM, su_set c           a set-up's commands after `machine`, the gfx9000 and moonsound with each:
#     a  the disk-first set-up (upstream's set-up d; tools/gate/v9k.tcl GT_V9D): the DDX 3.0 in slot 1, the ROM in
#        slot 2. The BIOS starts the disk ROM first: it hooks H.TIMI and looks for RAM by writing page 1 of every slot
#        (the game's 711Ch, its 6000h bank register). Release 1.0.0's start-up froze there.
#     b  a slot expander in slot 1: the DDX 3.0 in subslot 1-0, the ROM in 1-1 (the expander's slots cartc..cartf)
#     c  the MegaFlashROM SCC+ SD in slot 1 (its flash ROM in subslot 1-0), as su_flash left it
#     p  plain: the ROM alone in slot 1
#   su_flash MACHINE IMG DIR CMD THEN    M2MFR's flashing (SP/m2mfr/mfr_lab.tcl mf_flash, copied): a fresh MACHINE
#                                        with the MegaFlashROM SCC+ SD in slot 1, the SD card IMG made from DIR, the
#                                        game skipped (ESC held), MultiMente left (Q), "b:" and CMD at the DOS prompt
#                                        ("opfxsd NAME.ROM": the ROM disk's OPFXSD 1.18); logged at 230 s, then THEN.
#                                        The flash persists in openMSX's persistent folder (MSX-AI's overlay: its own
#                                        temporary home) for the runs that follow.
#   su_run JOBS [THEN]                   each job {TAG MACHINE SETUP PS MODE SEED LABELS}: MACHINE fresh, SETUP's
#                                        commands, every RAM debuggable and the V9990's VRAM and palette random from
#                                        SEED, reset; the run's clock starts at the game's init (a breakpoint at
#                                        LABELS' init in the ROM's slot PS: "2", "1 1", ...). MODE idle: no key, 90 s;
#                                        play: tools/openmsx_walk.tcl's shooting walk from init, 75 s, a V9990 dump at
#                                        60 s. A state line every 5 s; the BIOS hooks (FD9Ah-FFC9h) entered after init,
#                                        counted. Then THEN.
set ::SU_DIR [file dirname [file normalize [info script]]]
source [file join $::SU_DIR .. openmsx_game.tcl]
source [file join $::SU_DIR .. openmsx_walk.tcl]

proc su_init {out} { set ::SU $out; file mkdir [file join $out dumps] }
proc su_log {s} { set f [open [file join $::SU su_log.txt] a]; puts $f $s; close $f }
proc su_set {kind {rom ""}} {
    set x {{ext gfx9000} {ext moonsound}}
    switch -- $kind {
        a { concat [list {exta DDX_3.0} "cartb insert {$rom} -romtype KonamiSCC"] $x }
        b { concat [list {exta slotexpander} {extc DDX_3.0} "cartd insert {$rom} -romtype KonamiSCC"] $x }
        c { concat [list {exta MegaFlashROM_SCC+_SD}] $x }
        p { concat [list "carta insert {$rom} -romtype KonamiSCC"] $x }
        default { error "su_set: no set-up $kind" }
    }
}
proc su_labels {path} {
    array unset ::suL
    set f [open $path r]
    foreach line [split [read $f] "\n"] { if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> n h]} { set ::suL($n) [expr {"0x$h"}] } }
    close $f
}
proc su_pk {n} { if {[info exists ::suL($n)]} { return [peek $::suL($n)] } { return -1 } }
proc su_state {} {
    format "%.2f pc %04X sp %04X im %d iff %d own %d v9vbl %3d vbl %3d v9r8 %02X r1 %02X map %d round %d flow %d fm %d A8 %02X" \
        [machine_info time] [reg pc] [reg sp] [reg im] [reg iff] [su_pk isr_own] [su_pk V9_VBL] [su_pk vbl_count] \
        [debug read {Sunrise GFX9000 regs} 8] [debug read {VDP regs} 1] [su_pk st_map] [su_pk st_round] [su_pk flow] \
        [su_pk front_mode] [debug read ioports 0xA8]
}
# every RAM debuggable random (M1F500b's lab_disk.tcl, as M2MFR's lab), then the V9990's VRAM and palette
proc su_ram_random {seed} {
    expr {srand($seed)}; set l {}; for {set i 0} {$i < 65536} {incr i} { lappend l [expr {int(rand() * 256)}] }
    set block [binary format c* $l]
    foreach d [debug list] {
        if {[string match -nocase "*RAM*" $d] && ![string match -nocase "*VRAM*" $d] && ![string match -nocase "*SRAM*" $d] && ![string match -nocase "*ROM*" $d] && ![string match -nocase "*regs*" $d] && ![string match -nocase "*SCC*" $d]} {
            set size [debug size $d]
            for {set a 0} {$a < $size} {incr a 65536} { set n [expr {$size - $a}]; if {$n > 65536} {set n 65536}; debug write_block $d $a [string range $block 0 [expr {$n - 1}]] }
        }
    }
    rg_v9_random $seed
}
proc su_run {jobs {then ""}} { set ::su_jobs $jobs; set ::su_then $then; after realtime 0.1 su_next }
proc su_next {} {
    if {![llength $::su_jobs]} { su_log "END"; if {$::su_then ne ""} { after realtime 0.1 $::su_then }; return }
    set ::su_job [lindex $::su_jobs 0]; set ::su_jobs [lrange $::su_jobs 1 end]
    lassign $::su_job tag mach setup ps mode seed labels
    if {[catch {
        su_labels $labels
        machine $mach
        foreach c $setup { uplevel #0 $c }
        set ::throttle off
        su_ram_random $seed
        set ::su_init 0
        if {[info exists ::su_bp]} { catch {debug remove_bp $::su_bp} }
        set ::su_bp [debug set_bp $::suL(init) "\[pc_in_slot $ps\]" su_atinit]
        su_hooks_on
        set ::su_t0 [clock seconds]
        reset
        set ::pause off
        after time 60 su_noinit
    } err]} { su_log "$tag ERROR $err"; after realtime 0.1 su_next; return }
    su_log "$tag START $mach {$setup} ps $ps $mode seed $seed | [string map {\n { | }} [slotmap]]"
}
proc su_noinit {} { if {!$::su_init} { su_log "[lindex $::su_job 0] NOINIT [su_state]"; su_end } }
proc su_atinit {} {
    if {$::su_init} return
    set ::su_init 1
    lassign $::su_job tag mach setup ps mode seed labels
    su_log "$tag INIT [format %.3f [machine_info time]] A8 [format %02X [debug read ioports 0xA8]] SP [format %04X [reg sp]]"
    set end [expr {$mode eq "idle" ? 90 : 75}]
    for {set t 5} {$t <= $end} {incr t 5} { after time $t su_sample }
    if {$mode eq "play"} {
        rg_keys $::fxkeys
        after time 60 [list rg_dump9_now [file join $::SU dumps ${tag}_60] - -]
    }
    after time [expr {$end + 0.01}] su_end
}
proc su_sample {} { su_log "[lindex $::su_job 0] S [su_state]" }
proc su_end {} {
    if {[info exists ::su_ended] && $::su_ended eq $::su_job} return
    set ::su_ended $::su_job
    rg_press ""
    su_hooks_off
    su_log "[lindex $::su_job 0] DONE [su_state] real [expr {[clock seconds] - $::su_t0}]s | [string map {\n { | }} [string trim [su_text]]]"
    after realtime 0.1 su_next
}
# the BIOS hooks entered after init: a breakpoint on each (FD9Ah-FFC9h), counted with the first time
proc su_hooks_on {} {
    array unset ::su_hk; array unset ::su_hkt; set ::su_hbp {}
    for {set a 0xFD9A} {$a < 0xFFCA} {incr a 5} { lappend ::su_hbp [debug set_bp $a {} [list su_hook $a]] }
}
proc su_hook {a} { if {$::su_init} { if {[info exists ::su_hk($a)]} { incr ::su_hk($a) } { set ::su_hk($a) 1; set ::su_hkt($a) [format %.2f [machine_info time]] } } }
proc su_hooks_off {} {
    foreach b $::su_hbp { catch {debug remove_bp $b} }; set ::su_hbp {}
    set l {}; foreach a [lsort -integer [array names ::su_hk]] { lappend l "[format %04X $a]:$::su_hk($a)@$::su_hkt($a)" }
    su_log "[lindex $::su_job 0] HOOKS [join $l { }]"
}
# the V9958's text screen (TEXT1/TEXT2) as text (M2MFR's mf_text)
proc su_text {} {
    set r0 [debug read {VDP regs} 0]; set r2 [debug read {VDP regs} 2]
    if {$r0 & 0x04} { set w 80; set base [expr {($r2 & 0x7C) << 10}] } else { set w 40; set base [expr {($r2 & 0x7F) << 10}] }
    set out ""
    for {set y 0} {$y < 24} {incr y} {
        set line [debug read_block {physical VRAM} [expr {$base + $y * $w}] $w]
        regsub -all {[^\x20-\x7E]} $line . line
        append out [string trimright $line] "\n"
    }
    return $out
}
proc su_flash_find {s} {
    set hits {}
    for {set a 0} {$a < 0x800000} {incr a 0x10000} {
        set b [debug read_block {MFR SCC+ SD flash} $a 0x10000]
        set i 0
        while {[set j [string first $s $b $i]] >= 0} { lappend hits [format %06X [expr {$a + $j}]]; set i [expr {$j + 1}] }
    }
    return $hits
}
proc su_flash {mach img dir cmd then} {
    machine $mach
    exta MegaFlashROM_SCC+_SD
    set ::power off
    file delete -force $img
    diskmanipulator create $img -nextor 15M 1M
    hda $img
    diskmanipulator import hda1 $dir
    set ::power on
    set ::throttle off
    keymatrixdown 7 0x04
    after time 10 {keymatrixup 7 0x04}
    after time 32 {type q}
    after time 36 {type "b:\r"}
    after time 38 [list type "$cmd\r"]
    after time 230 [list su_flash_end $then]
    set ::pause off
    su_log "flash FLASH $mach $cmd"
}
proc su_flash_end {then} {
    su_log "flash FLASHED tag [su_flash_find RCABANK] | [string map {\n { | }} [string trim [su_text]]]"
    after realtime 0.1 $then
}
