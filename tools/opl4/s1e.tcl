# S1e's runs (openMSX 22, FS-A1GT + gfx9000, overlay mode, lane a): the three OPL extensions' tunes, the traces
# without an OPL, the idle run, the 8 FM effects on the SCC (the product ROM) and on the MoonSound's wavetable.
# Set ::W (the work dir: s1e.rom, main.rom, wt_data.tcl from fxprev.py's companion, chk/) and ::C (the clone) first.
source $::C/tools/opl4/s1check.tcl
source $::C/tools/opl4/s1d.tcl
source $::C/tools/opl4/s1c.tcl
source $::W/wt_data.tcl
set ::s1d_rom $::W/s1e.rom
set ::e_main $::W/main.rom
set ::s1d_dir $::W/chk
set ::e_list {{4 5 c3c} {5 15 c31} {3 13 c32} {10 31 c3d}}
proc e_log {msg} { set f [open $::W/chk/log.txt a]; puts $f "[clock format [clock seconds] -format %H:%M:%S] $msg"; close $f }
proc e_info {tag} {
    set f [open $::W/chk/info_$tag.txt w]
    puts $f "opl_on [debug read memory 0xF24F] at [machine_info time]"
    foreach d [debug list] {
        if {[string match -nocase "*regs*" $d] && ([string match -nocase "*opl*" $d] || [string match -nocase "*moon*" $d])} {
            set s [debug size $d]; set v {}
            foreach a {0x04 0x05 0x08 0xBD 0x104 0x105} { if {$a < $s} { lappend v "[format %X $a]=[format %02X [debug read $d $a]]" } }
            puts $f "$d size $s $v"
        }
    }
    close $f
}
proc e_run {ext tag next} { e_log "run $tag ($ext)"; s1d_tunes2 $ext $tag $::e_list $next; after time 15 [list e_info $tag] }
proc e_all {} { e_run moonsound moon e_2 }
proc e_2 {} { e_run OPL3Cartridge_Moonsound_compatible opl3m e_3 }
proc e_3 {} { e_run OPL3Cartridge opl3c e_4 }
proc e_trace {tag secs} {
    set ::e_f [open $::W/chk/$tag.trace w]
    foreach t {6 8 10 12} { s1_space $t }
    set ::e_w1 [debug set_watchpoint write_io {0xA0 0xA1} {} {puts $::e_f "[expr {int([machine_info time] * 60)}] io $::wp_last_address $::wp_last_value"}]
    set ::e_w2 [debug set_watchpoint write_mem {0x9800 0x98FF} {} {puts $::e_f "[expr {int([machine_info time] * 60)}] scc $::wp_last_address $::wp_last_value"}]
    set ::e_w3 [debug set_watchpoint write_io {0xA4 0xA5} {} {puts $::e_f "[expr {int([machine_info time] * 60)}] pcm $::wp_last_address $::wp_last_value"}]
    after time $secs {debug remove_watchpoint $::e_w1; debug remove_watchpoint $::e_w2; debug remove_watchpoint $::e_w3; close $::e_f}
}
proc e_4 {} { e_log "trace main"; s1_boot $::e_main {}; e_trace main 30; after time 31 e_5 }
proc e_5 {} { e_log "trace s1e"; s1_boot $::s1d_rom {}; e_trace s1e 30; after time 31 e_6 }
proc e_rg {n i} { if {[catch {set v [reg $n]}]} { set v [debug read {CPU regs} $i] }; return $v }
proc e_6 {} {
    e_log "idle"; s1_boot $::s1d_rom moonsound; set ::e_sp {}
    for {set t 1} {$t <= 90} {incr t} { after time $t e_idle_s }
    after time 90.5 e_6b
}
proc e_idle_s {} { lappend ::e_sp [format "%.1f sp=%04X pc=%04X im=%s iff=%s opl_on=%d" [machine_info time] [reg sp] [reg pc] [e_rg im 26] [e_rg iff 27] [debug read memory 0xF24F]] }
proc e_6b {} { set f [open $::W/chk/idle.txt w]; foreach l $::e_sp { puts $f $l }; close $f; e_fx }
proc e_fx {} {
    e_log "fx scc"; s1_boot $::s1d_rom {}
    foreach d [machine_info sounddevice] { if {[string match -nocase "*music*" $d] || [string match -nocase "*keyclick*" $d]} { set "::${d}_volume" 0 } }
    set ::s1c_f [open $::W/chk/fx_scc.txt w]
    puts $::s1c_f "# devices: [machine_info sounddevice]"
    set ::s1_st 0
    for {set t 3} {$t < 60} {incr t} { after time $t {s1_press} }
    set ::s1_wp [debug set_watchpoint write_mem $::s1_mq {} {e_fxq}]
    after time 150 {if {$::s1_st == 0} { set ::s1_st 9; e_log "fx: no map 1"; e_wt }}
}
proc e_fxq {} {
    if {$::s1_st == 0 && $::wp_last_value == 1} {
        set ::s1_st 1
        keymatrixup 8 1
        debug remove_watchpoint $::s1_wp
        after time 0.05 {debug write memory 0xF242 0xFF}
        set ::s1c_t0 [machine_info time]
        record start -audioonly $::W/chk/fx_scc.wav
        set ::s1c_w [debug set_watchpoint write_mem {0xF2D2 0xF2D9} {} {puts $::s1c_f "[format %.4f [expr {[machine_info time] - $::s1c_t0}]] game $::wp_last_address $::wp_last_value"}]
        set t 3.0
        foreach pass {1 2} { foreach c $::wt_fx { after time $t [list s1c_put [list $c]]; set t [expr {$t + 2.2}] } }
        after time [expr {$t + 0.5}] e_fx_end
    }
}
proc e_fx_end {} { record stop; debug remove_watchpoint $::s1c_w; close $::s1c_f; e_wt }
proc e_io {p v} { debug write ioports $p $v }
proc e_ww {r v} { e_io 0x7E $r; e_io 0x7F $v }
proc e_wt {} {
    e_log "fx wave"; machine Panasonic_FS-A1GT; ext moonsound; reset; set ::throttle off
    foreach d [machine_info sounddevice] { if {![string match -nocase "*wave*" $d]} { set "::${d}_volume" 0 } }
    after time 4 e_wt0
}
proc e_wt0 {} {
    e_io 0xC6 0x05; e_io 0xC7 0x03
    e_ww 0xF9 0x00
    set ::wt_f [open $::W/chk/fx_wave.txt w]
    puts $::wt_f "# devices: [machine_info sounddevice]; wave reg 2 [e_rd 2]"
    set ::wt_t0 [machine_info time]
    record start -audioonly $::W/chk/fx_wave.wav
    set t 1.0
    foreach c $::wt_fx { after time $t [list e_wt1 $c]; set t [expr {$t + 2.5}] }
    after time [expr {$t + 0.5}] e_wt_end
}
proc e_rd {r} { e_io 0x7E $r; return [debug read ioports 0x7F] }
proc e_wt1 {c} {
    set d $::wt_d($c); set n [llength $d]; set st 0x200100
    set lp [expr {$n - 1}]; set en [expr {(0x10000 - $n) & 0xFFFF}]
    e_ww 0x68 0x00
    e_ww 0x02 0x11
    e_ww 0x03 0x20; e_ww 0x04 0x00; e_ww 0x05 0x00
    e_io 0x7E 0x06
    foreach b [list [expr {($st >> 16) & 0x3F}] [expr {($st >> 8) & 0xFF}] [expr {$st & 0xFF}] [expr {$lp >> 8}] [expr {$lp & 0xFF}] [expr {$en >> 8}] [expr {$en & 0xFF}] 0 0xF0 0x00 0x0F 0] { e_io 0x7F $b }
    e_ww 0x03 0x20; e_ww 0x04 0x01; e_ww 0x05 0x00
    e_io 0x7E 0x06
    foreach b $d { e_io 0x7F $b }
    e_ww 0x02 0x10
    e_ww 0x20 0x65; e_ww 0x38 0xE3; e_ww 0x50 0x01; e_ww 0x08 0x80
    puts $::wt_f "[format %.4f [expr {[machine_info time] - $::wt_t0}]] [format 0x%02X $c] $n"
    after time 0.002 {e_ww 0x68 0x80}
    after time [expr {$n / 7848.8 + 0.1}] {e_ww 0x68 0x00}
}
proc e_wt_end {} { record stop; close $::wt_f; e_log "done"; set f [open $::W/chk/done.txt w]; close $f }
