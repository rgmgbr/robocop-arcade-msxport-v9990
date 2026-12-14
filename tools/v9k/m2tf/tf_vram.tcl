# tools/v9k/m2tf/tf_vram.tcl (m2tf, 2026-12-14): item 1's proof on map 2's courses (after tools/v9k/m2c/m2c_pilot.tcl).
# At each tick of round 2 from T (ED_PH non-zero), at its tk_go: layer B's pattern rows 61-65 (patterns 1952-2111:
# Way A's composites from VV_NC0 1952 and the door's patterns, VRAM 4F400h-507FFh) and layer B's name table
# (7E000h-7FFFFh), read from openMSX's {Sunrise GFX9000 VRAM} (the P1 CPU's addresses, as tools/v9990screen.py).
# Into COURSE/tf_vram/ (COURSE = m2c's course folder): "n N ed E ph P ds D nc NC dh H p 0|1 nm 0|1" a line a tick
# (p, nm: 1 when that block changed since the last tick; the first sample is always written), and the blocks that
# changed as pNNNNN.bin, nNNNNN.bin. VV_PH = tc_slot + 114, VV_NC = + 119 (word), VV_DH = + 131, VV_DS = + 132
# (msx/v9k/v9van.asm VV_REC = tc_slot + 111).
if {[info procs tf_tick0] eq ""} { rename m2c_tick tf_tick0 }
set ::tf_course ""
proc m2c_tick {} { tf_tick0; catch tf_samp }
proc tf_samp {} {
    if {![info exists ::m2c_go] || !$::m2c_go} return
    set ed [peek $::rg_label(ED_PH)]
    if {$ed == 0} return
    set c [lindex $::m2c_cfg 1]
    if {$c ne $::tf_course} {
        set ::tf_course $c
        set ::tf_d $c/tf_vram
        file mkdir $::tf_d
        set ::tf_pp ""
        set ::tf_pn ""
    }
    set n $::m2c_nt
    set ts $::rg_label(tc_slot)
    set p [debug read_block {Sunrise GFX9000 VRAM} 0x4F400 0x1400]
    set nm [debug read_block {Sunrise GFX9000 VRAM} 0x7E000 0x2000]
    set cp [expr {$p ne $::tf_pp}]
    set cn [expr {$nm ne $::tf_pn}]
    if {$cp} { tf_wr $::tf_d/p[format %05d $n].bin $p; set ::tf_pp $p }
    if {$cn} { tf_wr $::tf_d/n[format %05d $n].bin $nm; set ::tf_pn $nm }
    set f [open $::tf_d/tf_vram.txt a]
    puts $f [format "n %d ed %d ph %d ds %d nc %d dh %d p %d nm %d" $n $ed [peek [expr {$ts + 114}]] \
        [peek [expr {$ts + 132}]] [expr {[peek [expr {$ts + 119}]] | ([peek [expr {$ts + 120}]] << 8)}] \
        [peek [expr {$ts + 131}]] $cp $cn]
    close $f
}
proc tf_wr {path data} {
    set f [open $path w]
    fconfigure $f -translation binary
    puts -nonewline $f $data
    close $f
}
