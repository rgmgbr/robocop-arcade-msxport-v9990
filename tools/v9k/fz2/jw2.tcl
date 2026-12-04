# FZ2: M1J's walk (m1j_work/jw.tcl) with SR1's probes (sr1_work/sprobe.tcl); ok_cmd's and op_tune's places from the
# build's labels; paltime.tcl's log beside (pt_arm: S34's and S33's paltime.txt) (test ROM 34's sound bank has ok_cmd at 92DEh, not 92D4h: FZ1's pcm_fr test in rfi_on)
# paltime.tcl first: it sources k4f_go.tcl, whose k4f_arm and k4f_run would replace the walk's own if sourced later
source SP/v9k/m1c/tools/v9k/paltime.tcl
source SP/m1j_work/jw.tcl
proc j_lab1 {file name} { set v ""; set f [open $file r]; foreach line [split [read $f] "\n"] { if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> n h] && $n eq $name} { set v [expr {"0x$h"}] } }; close $f; return $v }
proc j_sig {base} {
    set ::j_okad [j_lab1 $base.snd.labels ok_cmd]
    set ::j_otad [j_lab1 $base.snd.labels op_tune]; if {$::j_otad eq ""} { set ::j_otad [j_lab1 $base.labels op_tune] }
    set f [open $base.snd.bin rb]; fconfigure $f -translation binary; seek $f [expr {$::j_okad - 0x8000}]; set ::j_sig [read $f 6]; close $f
}
proc j_okc {} { expr {[debug read_block memory $::j_okad 6] eq $::j_sig} }
proc k4f_arm {} {
    k4f_arm_gl
    debug set_watchpoint write_mem $::rg_label(mus_q) {} {j_w MQ}
    debug set_watchpoint write_mem [list $::rg_label(sfx_qb) [expr {$::rg_label(sfx_qb) + 7}]] {} {j_w SQ}
    debug set_watchpoint write_mem $::j_otad {} {j_w OT}
    debug set_bp $::j_okad {[j_okc]} j_ok
    pt_arm
}
# after a walk: its paltime log closed, the watchpoints and paltime's flush gone (the next run is fz2.tcl's)
proc j_ptoff {} {
    catch {close $::pt_fh}; set ::pt_fh [open /dev/null w]
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    foreach line [split [after info] \n] { if {[string match {*pt_*} $line] && [regexp {^(after#[0-9]+):} $line -> id]} { after cancel $id } }
}
source SP/sr1_work/sprobe.tcl
