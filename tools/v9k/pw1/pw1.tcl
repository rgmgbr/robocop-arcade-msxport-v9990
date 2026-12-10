# tools/v9k/pw1/pw1.tcl (PW1, 2026-12-10): the OPL4 start-up's checks, one run a case, each from a fresh power-on
# (tools/openmsx_game.tcl rg_fresh), the faults injected by breakpoints in the ROM's own code (no ROM patch).
# Usage: set ::pw_rom ROM; set ::pw_lab PREFIX (build/rom/game_v9k_testN: its .labels, .far16.labels, .snd.labels);
#   set ::pw_dir DIR; set ::pw_q {{TAG MACHINE RAM FAULTS END KEYS} ...}; source tools/openmsx_game.tcl; source this;
#   pw_start. DIR/ALLDONE at the end. RAM: - or rN (rg_ram_random N). KEYS: {} or a list {time keys ...} (rg_press).
# FAULTS: ff1 (op_s1 reads FFh at its first read only), ffall (always), ffboot (through the first opl_init), idall (the
#   ID wrong always), pfall (the proof fails always: pwp_s2 never reads the overflow), dead20 (the proof and the load's read
#   back fail till 20 s; at 20 s the wave RAM's signature erased, as writes that never landed).
# DIR/pw.log: RUN, SI (x_snd_init), DET (x_pw_det), OUT (pwd_e: C, attempts), OIDI (oi_di: B), LOAD/RB (x_ok_load's
# load and its read back), OPLQ (op_quiet: opl_init's end), WRUN/WPF (the watch's run and its proof: C), REDO/REDOEND,
# MQ (mus_q), OK (ok_cmd: the command, opl_on), FMS (FM data writes a second), HOOK (the tick's hook: VBLs with the
# watch on, its mean and longest cost), END (the state), HUD (row 2's columns 1-5 from the renderer's RAM).
proc pw_log {s} { set f [open $::pw_dir/pw.log a]; puts $f $s; close $f }
proc pw_t {} { format %.6f [machine_info time] }
proc pw_lab {file arr} {
    upvar #0 $arr L
    set f [open $file]; set d [read $f]; close $f
    foreach {- n v} [regexp -all -inline -line {^([A-Za-z_0-9]+):\s+equ \$([0-9a-fA-F]+)} $d] { set L($n) [expr {"0x$v"}] }
}
proc pw_start {} {
    file mkdir $::pw_dir
    pw_lab $::pw_lab.labels ::PM; pw_lab $::pw_lab.far16.labels ::PF; pw_lab $::pw_lab.snd.labels ::PS
    set f [open $::pw_rom rb]; set ::pw_img [read $f]; close $f
    pw_next
}
# a condition: the ROM's 3 bytes at ADDR of BANK (8 KiB) are at ADDR now (the bank mapped there)
proc pw_sig {addr bank} {
    set o [expr {$bank * 8192 + ($addr & 0x1FFF)}]
    binary scan [string range $::pw_img $o [expr {$o + 2}]] cucucu a b c
    return "\[peek $addr\] == $a && \[peek [expr {$addr + 1}]\] == $b && \[peek [expr {$addr + 2}]\] == $c"
}
proc pw_bpf {n cmd} { debug set_bp $::PF($n) [pw_sig $::PF($n) 45] $cmd }
proc pw_bps {n cmd} { debug set_bp $::PS($n) [pw_sig $::PS($n) 63] $cmd }
proc pw_next {} {
    if {![llength $::pw_q]} { set f [open $::pw_dir/ALLDONE w]; puts $f done; close $f; set ::pause on; return }
    set ::pw_q [lassign $::pw_q e]
    lassign $e ::pw_tag ::pw_mach ::pw_ram ::pw_flt ::pw_end ::pw_keys
    rg_fresh $::pw_mach $::pw_rom pw_go
}
proc pw_go {} {
    if {[string match r* $::pw_ram]} { rg_ram_random [string range $::pw_ram 1 end] }
    pw_log "RUN $::pw_tag $::pw_mach ram $::pw_ram faults {$::pw_flt} end $::pw_end keys {$::pw_keys}"
    array unset ::pw_fm; set ::pw_s2 -1; set ::pw_stopped 0; set ::pw_ff 0; set ::pw_det 0; set ::pw_dead 1
    set ::pw_hk 0; set ::pw_hn 0; set ::pw_hs 0.0; set ::pw_hm 0.0; set ::pw_on 0
    set ::pw_wvd ""; foreach d [debug list] { if {[string match -nocase *moon*wave*ram* $d]} { set ::pw_wvd $d } }
    if {[lsearch -glob [split $::pw_mach +] moonsound] >= 0} {
        debug set_watchpoint write_io 0xC5 {} {incr ::pw_fm([expr {int([machine_info time])}])}
        debug set_watchpoint write_io 0xC6 {} {set ::pw_s2 $::wp_last_value}
        debug set_watchpoint write_io 0xC7 {} {incr ::pw_fm([expr {int([machine_info time])}]); if {$::pw_s2 == 5} { pw_log "NEW [pw_t] [format %02X $::wp_last_value]" }}
    }
    debug set_watchpoint write_mem $::PM(mus_q) {} {if {$::wp_last_value} { pw_log "MQ [pw_t] [format %02X $::wp_last_value]" }}
    pw_bps x_snd_init {pw_log "SI [pw_t]"}
    pw_bpf x_pw_det {set ::pw_t0 [machine_info time]; incr ::pw_det; pw_log "DET [pw_t] n $::pw_det"}
    pw_bpf pwd_e {pw_log [format "OUT %s C %d attempts %d kind %d took %.3f ms op_fix %d" [pw_t] [reg c] [peek $::PM(OPLR)] [peek [expr {$::PM(OPLR) + 3}]] [expr {([machine_info time] - $::pw_t0) * 1000}] [peek [expr {$::PM(OPLR) + 126}]]]}
    pw_bps oi_di {pw_log "OIDI [pw_t] B [reg b]"}
    pw_bpf okl_go {set ::pw_tl [machine_info time]; pw_log "LOAD [pw_t]"}
    set ::pw_rbb 0
    pw_bpf okl_ok {if {!$::pw_rbb} { pw_log [format "RB %s ok load %.1f ms" [pw_t] [expr {([machine_info time] - $::pw_tl) * 1000}]] }; set ::pw_rbb 0}
    pw_bpf okl_bad {set ::pw_rbb 1; pw_log [format "RB %s bad load %.1f ms" [pw_t] [expr {([machine_info time] - $::pw_tl) * 1000}]]}
    pw_bps op_quiet {if {$::pw_det > $::pw_on} { pw_log [format "OPLQ %s opl_on %02X op_fix %d pw %s" [pw_t] [peek $::PM(opl_on)] [peek [expr {$::PM(OPLR) + 126}]] [pw_pw]]; set ::pw_on $::pw_det }}
    pw_bpf pwt0 {set ::pw_tw [machine_info time]}
    set a [expr {$::PF(pwt_pf) + 1}]
    debug set_bp $a [pw_sig $a 45] {pw_log [format "WPF %s C %02X run %.3f ms" [pw_t] [reg a] [expr {([machine_info time] - $::pw_tw) * 1000}]]; set ::pw_tr [machine_info time]}
    pw_bpf pwt2 {pw_log [format "REDOEND %s %.3f ms pw %s" [pw_t] [expr {([machine_info time] - $::pw_tr) * 1000}] [pw_pw]]}
    pw_bps ok_cmd {pw_log [format "OK %s %02X opl_on %02X" [pw_t] [reg c] [peek $::PM(opl_on)]]}
    pw_bps opl_tick {set ::pw_h0 [machine_info time]; set ::pw_hw [peek $::PM(pw_wt)]}
    pw_bps ot0 {if {$::pw_hw} { set d [expr {[machine_info time] - $::pw_h0}]; incr ::pw_hn; set ::pw_hs [expr {$::pw_hs + $d}]; if {$d > $::pw_hm} { set ::pw_hm $d } }}
    # the faults
    if {"ff1" in $::pw_flt} { pw_bpf op_s1 {if {!$::pw_ff} { set ::pw_ff 1; set ::pw_fa [expr {[reg pc] + 2}] }} }
    if {"ffall" in $::pw_flt || "ffboot" in $::pw_flt || "ff1" in $::pw_flt} {
        debug set_bp [expr {$::PF(op_s1) + 2}] [pw_sig [expr {$::PF(op_s1) + 2}] 45] pw_ffhit
    }
    if {"idall" in $::pw_flt} { debug set_bp $::PF(pwd_id) [pw_sig $::PF(pwd_id) 45] {reg a 0} }
    set a [expr {$::PF(pwp_s2) + 2}]
    if {"pfall" in $::pw_flt} { debug set_bp $a [pw_sig $a 45] {reg a 0} }
    if {"dead20" in $::pw_flt} {
        debug set_bp $a [pw_sig $a 45] {if {$::pw_dead} { reg a 0 }}
        pw_bpf okl_rb {if {$::pw_dead} { reg a [expr {[peek [reg hl]] ^ 0xFF}] }}
        after time 20.0 pw_alive
    }
    foreach {t k} $::pw_keys { after time $t [list rg_press $k] }
    after time $::pw_end pw_stop
}
proc pw_ffhit {} {
    set f $::pw_flt
    if {"ffall" in $f || ("ffboot" in $f && $::pw_det <= 1) || ("ff1" in $f && $::pw_ff == 1)} { reg a 0xFF }
    if {"ff1" in $f && $::pw_ff == 1} { set ::pw_ff 2 }
}
proc pw_alive {} {
    set ::pw_dead 0
    if {$::pw_wvd ne ""} { foreach a {0xF8 0xF9 0xFA 0xFB} { debug write $::pw_wvd $a 0 } }
    pw_log "ALIVE [pw_t] wave $::pw_wvd"
}
proc pw_pw {} { set l {}; for {set i 0} {$i < 5} {incr i} { lappend l [format %02X [peek [expr {$::PM(PW_RAM) + $i}]]] }; join $l . }
proc pw_hud {} {
    set n [debug size {Main RAM}]
    for {set s 0} {$s * 16384 < $n} {incr s} {
        set b [expr {$s * 16384 + 0x3780}]
        if {[debug read {Main RAM} [expr {$b + 1}]] == 7 && [debug read {Main RAM} [expr {$b + 2}]] == 11 && [debug read {Main RAM} [expr {$b + 12}]] == 3} {
            set l {}; for {set i 1} {$i < 6} {incr i} { set v [debug read {Main RAM} [expr {$b + $i}]]; lappend l [expr {$v ? $v - 4 : "_"}] }
            return "seg $s row2 [join $l {}]"
        }
    }
    return none
}
proc pw_stop {} {
    if {$::pw_stopped} return
    set ::pw_stopped 1
    set l {}; for {set s 0} {$s < $::pw_end} {incr s} { lappend l [expr {[info exists ::pw_fm($s)] ? $::pw_fm($s) : 0}] }
    pw_log "FMS $l"
    pw_log [format "HOOK vbls %d mean %.4f ms max %.4f ms" $::pw_hn [expr {$::pw_hn ? $::pw_hs / $::pw_hn * 1000 : 0}] [expr {$::pw_hm * 1000}]]
    pw_log "END [pw_t] opl_on [format %02X [peek $::PM(opl_on)]] op_fix [peek [expr {$::PM(OPLR) + 126}]] op_on [peek [expr {$::PM(OPLR) + 117}]] pw [pw_pw]"
    pw_log "HUD [pw_hud]"
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    foreach line [split [after info] \n] { if {[string match {*pw_*} $line] && [regexp {^(after#[0-9]+):} $line -> id]} { catch {after cancel $id} } }
    rg_press ""
    after realtime 0.3 pw_next
}
