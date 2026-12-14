# tools/v9k/m2ts2/snd_pl.tcl (m2ts2, 2026-12-14): the sound chips across the restart into round 2 (m2ts2 item 2), for a
# cr2_seq session sourced after tools/v9k/m2ts/ts_pl.tcl (its kinds; m2tst here: m2tsg's course on the FS-A1GT without
# the MoonSound, CR1_T).
#   snd_on LOG ADDR_FL_RS: "N tag cn time | psg R0-R15 | scc 80h-8Fh | mm 00h-3Fh | fm 000h-1FFh | wv 00h-FFh | wram H"
#   (PSG regs, the ROM's SCC, MSX-MUSIC, the MoonSound's FM and wave registers in full, a hash of its wave RAM; "-" for a
#   chip the machine lacks) at fl_rs's entry (FAR34, bank 60), at each snd_init's entry (si_in) and return (si_out; 8003h
#   with bank 63 at 8000h), at the $30 (sfx, A = 30h) and at the first logic tick after the opening (ts_pl's ::ts_tk).
proc cr2_m2tst {pre o done} { set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 0; cr5_kr1 $pre $o $done TST $::CR1_T 41 172 0 1 }
proc snd_put {s} { if {[catch {set f [open $::snd_log a]; puts $f $s; close $f}]} { catch {close $f} } }
proc snd_hex {dbg a n} { if {[catch {set b [debug read_block $dbg $a $n]}]} { return "-" }; binary scan $b H* h; return $h }
proc snd_snap {tag} {
    set scc [lindex [lsearch -inline -all [debug list] "* SCC SCC"] 0]
    set wr "-"
    if {[lsearch -exact [debug list] {Sunrise MoonSound wave RAM}] >= 0} {
        set wr [format %08x [zlib crc32 [debug read_block {Sunrise MoonSound wave RAM} 0 [debug size {Sunrise MoonSound wave RAM}]]]]
    }
    snd_put [format "N %s %d %.4f | psg %s | scc %s | mm %s | fm %s | wv %s | wram %s" $tag $::ts_cn [machine_info time] \
        [snd_hex {PSG regs} 0 16] [expr {$scc eq "" ? "-" : [snd_hex $scc 0x80 16]}] [snd_hex {MSX Music regs} 0 64] \
        [snd_hex {Sunrise MoonSound FM regs} 0 512] [snd_hex {Sunrise MoonSound wave regs} 0 256] $wr]
}
proc snd_ret {} {
    set sp [reg SP]
    set ra [expr {[peek $sp] | ([peek [expr {$sp + 1}]] << 8)}]
    set ::snd_rb [debug set_bp $ra {} {snd_snap si_out; debug remove_bp $::snd_rb}]
}
proc snd_on {log flrs} {
    set ::snd_log $log
    set ::snd_flrs $flrs
    set f [open $log w]; close $f
    if {[lsearch -exact [trace info execution machine] {leave snd_conm}] < 0} { trace add execution machine leave snd_conm }
}
proc snd_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    set ::snd_tk 0
    debug set_bp $::snd_flrs {[peek 0xF241] == 60} {snd_snap fl_rs; set ::snd_tk 1}
    debug set_bp 0x8003 {[peek 0xF240] == 63} {snd_snap si_in; snd_ret}
    debug set_bp $::ts_sfx {[reg A] == 0x30 && $::snd_tk} {snd_snap s30; set ::snd_tk 2}
    debug set_bp $::ts_tk {$::snd_tk == 2} {snd_snap tick1; set ::snd_tk 3}
}
