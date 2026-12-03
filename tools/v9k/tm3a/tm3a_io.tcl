# tools/v9k/tm3a/tm3a_io.tcl (TM3A, 2026-12-03): every access to the V9990 (60h-6Fh) and the OPL4 (C4h-C7h, 7Eh-7Fh)
# of a run, for tools/v9k/tm3a/iocmp.py. Consecutive accesses with the same key (direction, port, PC, what the port
# addresses: P#3's register by P#4's select and its auto-increments, the OPL4's register by its address port) and the
# same P#5 VR/HR bits (the beam: VR the vertical non-display period, HR the horizontal one, borders included) merge
# into one line:  A T0 T1 N DIR PORT PC EXTRA VRHR V0 V1   (V0/V1 the first and last value; a read's by peek).
# Every second P#5 is polled at each instruction for two frames: "H t" at each HR rise, "V t" at each VR rise (the
# beam's calibration). "M t text": marks.
#   tio_arm PATH        arm on the running machine (its watchpoints are its own)
#   tio_ref ROM OUT END  the reference game (ASCII16) on a fresh FS-A1GT + gfx9000 + moonsound, idle 0-60 s, then
#                        space taps and a walk to the right; a V9990 dump at 30, 59, 85 and END-1 s; OUT/DONE at END.
set ::tio_fh ""
set ::tio_wps {}
proc tio_arm {path} {
    catch {close $::tio_fh}
    set ::tio_fh [open $path w]
    set ::tio_key ""
    set ::tio_sel 0
    set ::tio_winc 1
    set ::tio_rinc 1
    set ::tio_oa 0
    set ::tio_ob 0
    set ::tio_ow 0
    set ::tio_hr 1
    set ::tio_vr 1
    foreach {d lo hi} {write 0x60 0x6F read 0x60 0x6F write 0xC4 0xC7 read 0xC4 0xC7 write 0x7E 0x7F read 0x7E 0x7F} {
        lappend ::tio_wps [debug set_watchpoint ${d}_io [list $lo $hi] {} [list tio_ev [string index $d 0]]]
    }
    tio_cal
}
proc tio_disarm {} {
    foreach w $::tio_wps { catch {debug remove_watchpoint $w} }
    set ::tio_wps {}
    tio_flush
    catch {close $::tio_fh}
    set ::tio_fh ""
}
proc tio_flush {} {
    if {$::tio_key ne ""} { puts $::tio_fh "A $::tio_t0 $::tio_t1 $::tio_n $::tio_key $::tio_v0 $::tio_v1" }
    set ::tio_key ""
}
proc tio_mark {s} { if {$::tio_fh ne ""} { tio_flush; puts $::tio_fh "M [machine_info time] $s"; flush $::tio_fh } }
proc tio_ev {dir} {
    set port [expr {$::wp_last_address & 0xFF}]
    if {$dir eq "w"} { set v $::wp_last_value } else { set v [debug read ioports $port] }
    set s5 [debug read ioports 0x65]
    set x -
    switch -- $port {
        100 { if {$dir eq "w"} { set ::tio_sel [expr {$v & 0x3F}]; set ::tio_winc [expr {!($v & 0x80)}]
                                 set ::tio_rinc [expr {!($v & 0x40)}]; set x $::tio_sel } }
        99  { set x R$::tio_sel
              if {($dir eq "w" && $::tio_winc) || ($dir eq "r" && $::tio_rinc)} { set ::tio_sel [expr {($::tio_sel + 1) & 0x3F}] } }
        196 { if {$dir eq "w"} { set ::tio_oa $v; set x $v } }
        197 { set x a$::tio_oa }
        198 { if {$dir eq "w"} { set ::tio_ob $v; set x $v } }
        199 { set x b$::tio_ob }
        126 { if {$dir eq "w"} { set ::tio_ow $v; set x $v } }
        127 { set x w$::tio_ow }
    }
    set key "$dir $port [reg pc] $x [expr {($s5 >> 5) & 3}]"
    set t [machine_info time]
    if {$key eq $::tio_key} {
        incr ::tio_n
        set ::tio_t1 $t
        set ::tio_v1 $v
    } else {
        tio_flush
        set ::tio_key $key
        set ::tio_n 1
        set ::tio_t0 $t
        set ::tio_t1 $t
        set ::tio_v0 $v
        set ::tio_v1 $v
    }
}
proc tio_step {} {
    set s [debug read ioports 0x65]
    set hr [expr {($s >> 5) & 1}]
    set vr [expr {($s >> 6) & 1}]
    if {$hr && !$::tio_hr} { puts $::tio_fh "H [machine_info time]" }
    if {$vr && !$::tio_vr} { puts $::tio_fh "V [machine_info time]" }
    set ::tio_hr $hr
    set ::tio_vr $vr
}
proc tio_cal {} {
    if {$::tio_fh eq ""} return
    tio_flush
    set ::tio_cond [debug set_condition 1 tio_step]
    after time 0.034 tio_calend
}
proc tio_calend {} {
    catch {debug remove_condition $::tio_cond}
    if {$::tio_fh eq ""} return
    flush $::tio_fh
    after time 1.0 tio_cal
}
proc tio_key {row mask down} { if {$down} { keymatrixdown $row $mask } else { keymatrixup $row $mask } }
proc tio_ref {rom out end} {
    set ::pause on
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    file mkdir $out
    file delete [file join $out DONE]
    set ::tio_out $out
    after realtime 0.1 [list tio_ref_go $rom $out $end]
}
proc tio_ref_go {rom out end} {
    machine Panasonic_FS-A1GT
    carta insert $rom -romtype ASCII16
    ext gfx9000
    ext moonsound
    set ::throttle off
    tio_arm [file join $out io.txt]
    foreach t {60 62 64 66 68} {
        after time $t [list tio_key 8 1 1]
        after time [expr {$t + 0.3}] [list tio_key 8 1 0]
    }
    after time 70 [list tio_key 8 0x80 1]
    for {set t 70.5} {$t < $end - 2} {set t [expr {$t + 0.5}]} {
        after time $t [list tio_key 8 1 1]
        after time [expr {$t + 0.2}] [list tio_key 8 1 0]
    }
    foreach t [list 30 59 85 [expr {$end - 1}]] { after time $t [list tio_dump $t] }
    after time $end tio_end
    set ::pause off
}
proc tio_dump {t} {
    rg_dump9_now [file join $::tio_out [format r%05.1f $t]] - -
}
proc tio_end {} {
    tio_disarm
    set f [open [file join $::tio_out DONE] w]; puts $f [machine_info time]; close $f
    set ::pause on
}
