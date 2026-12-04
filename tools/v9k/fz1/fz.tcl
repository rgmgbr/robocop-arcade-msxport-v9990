# FZ1: the front from power-on with no key, under variants (base, broken = cmdtiming broken, drift = the V9958 at 50 Hz
# against the V9990's 60 Hz, as TM2E's lab 90 but from power-on and through the front, z80 = '1' held at boot, rand = RAM
# random from the seed). Every V9958 frame: PC, IFF, SP, the stack's top word, vbl_count, FR_PQN, the V9990's R#9, P#6,
# P#5, the front's command count. FREEZE when vbl_count stays for 120 frames (after 8 s): registers, stack, ISR_RAM,
# the V9990's registers, a PC histogram. drift2: the V9990 at 50 Hz (its R#7 PAL bit) against the V9958's 60 Hz.
# (openMSX headless renders no frame: `after frame` never fires; the sampling is every 1/60 s of emulated time.)  Usage: set ::fz_out DIR; set ::fz_q {{TAG PREFIX VARIANT SEED SECONDS} ...}; fz_next
set SP /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
source $SP/v9k/m1c/tools/openmsx_game.tcl
proc fz_lab {file arr} {
    upvar #0 $arr A
    array unset A
    set f [open $file r]
    foreach line [split [read $f] "\n"] { if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> n h]} { set A($n) [expr {"0x$h"}] } }
    close $f
}
proc fz_log {s} { puts $::fz_fh $s; flush $::fz_fh }
proc fz_cancel {} {
    foreach line [split [after info] \n] {
        if {[string match {*fz_*} $line] && [regexp {^(after#[0-9]+):} $line -> id]} { after cancel $id }
    }
}
proc fz_next {} {
    fz_cancel
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    if {![llength $::fz_q]} { set f [open $::fz_out/ALLDONE w]; puts $f done; close $f; set ::pause on; return }
    lassign [lindex $::fz_q 0] ::FT ::FP ::FV ::FS ::FD ::FM
    if {$::FM eq ""} { set ::FM Panasonic_FS-A1GT+gfx9000 }
    set ::fz_q [lrange $::fz_q 1 end]
    set ::fz_fh [open $::fz_out/$::FT.log w]
    fz_lab $::FP.labels ::L
    fz_lab $::FP.far3.labels ::L3
    fz_lab $::FP.far32.labels ::L32
    set ::fz_last -1; set ::fz_still 0; set ::fz_frz 0; set ::fz_nc 0; set ::fz_fr 0; set ::fz_maxst 0
    fz_log "RUN $::FT $::FV seed $::FS dur $::FD machine $::FM rom $::FP.rom"
    set ::fz_nt 0
    rg_fresh $::FM $::FP.rom fz_go
}
proc fz_go {} {
    if {$::FV eq "broken"} { set ::cmdtiming broken } else { set ::cmdtiming real }
    if {$::FS > 0} { rg_ram_random $::FS }
    if {$::FV eq "z80"} { keymatrixdown 0 0x02; after time 4.0 {fz_key1up} }
    set c3 "\[peek $::L(sh_a)\] == $::L3(FAR3_BANK)"
    foreach n {fr_title bp_screen bp_type fr_story fr_film x_front fr_isr zj_end} {
        if {[info exists ::L3($n)]} { debug set_bp $::L3($n) $c3 [list fz_ev $n] }
    }
    debug set_bp $::L32(fv_exec) {} {incr ::fz_nc}
    debug set_bp $::L(tk_go) {} {incr ::fz_nt}
    if {$::FD > 100} { after time [expr {$::FD - 35}] fz_start }
    if {$::FV eq "nov9"} { after time 8.0 fz_text; after time 20.0 fz_text }
    set ::fz_ng 0
    debug set_bp $::L(ISR_RAM) "\[peek $::L(ISR_RAM)\] == 0xF5 && \[peek [expr {$::L(ISR_RAM) + 1}]\] != 0xC5" fz_gate
    after time 0.0166833 fz_frame
    after time $::FD fz_end
    if {$::FV eq "game"} {
        after time 5.0 fz_text
        after time 10.0 {rg_press A; after time 0.4 {rg_press -}}
        after time 30.0 {fz_dump hud}
    }
    fz_log "GO cmdtiming $::cmdtiming"
}
proc fz_key1up {} { keymatrixup 0 0x02; fz_log [format "KEY1UP %.4f r800 %s" [machine_info time] [expr {[catch {machine_info} x] ? "?" : "-"}]] }
proc fz_start {} { fz_log [format "START %.4f nt %d" [machine_info time] $::fz_nt]; rg_press A; after time 0.4 {rg_press -} }
proc fz_text {} {
    if {![catch {get_screen} t]} { fz_log "TEXT [format %.4f [machine_info time]] [string map [list \n |] [string trim $t]]"; return }
    set s ""
    for {set y 0} {$y < 24} {incr y} {
        set l ""
        for {set x 0} {$x < 40} {incr x} { set c [vpeek [expr {(([vdpreg 2] & 0x7F) << 10) + $y * 40 + $x}]]; append l [expr {$c >= 32 && $c < 127 ? [format %c $c] : " "}] }
        set l [string trimright $l]; if {$l ne ""} { append s "|$l" }
    }
    fz_log "TEXT [format %.4f [machine_info time]] $s"
}
proc fz_dump {n} { rg_dump9_now $::fz_out/$::FT.$n - -; fz_log [format "DUMP %.4f %s" [machine_info time] $n] }
# the front's routine entered with ISR_RAM's 2nd and 3rd bytes not its own (rfi_on's V9_GATE over them): the
# interrupted PC (the stack's top), HL (where "push af / jp (hl)" goes), the V9990's P#6 and the V9958's R#19
proc fz_gate {} {
    incr ::fz_ng
    set sp [reg sp]
    fz_log [format "GATE %.6f n %d bytes %02X%02X ret %04X hl %04X sp %04X p6 %02X vbl %d" [machine_info time] $::fz_ng [peek [expr {$::L(ISR_RAM) + 1}]] [peek [expr {$::L(ISR_RAM) + 2}]] [expr {[peek $sp] | ([peek [expr {$sp + 1}]] << 8)}] [reg hl] $sp [debug read ioports 0x66] [peek $::L(vbl_count)]]
}
proc fz_ev {n} { puts $::fz_fh [format "E %.4f %s vbl %d nc %d" [machine_info time] $n [peek $::L(vbl_count)] $::fz_nc] }
proc fz_frame {} {
    incr ::fz_fr
    set t [machine_info time]
    set v [expr {[peek $::L(vbl_count)] + $::fz_nt}]
    set sp [reg sp]
    if {![rg_v9]} { puts $::fz_fh [format "F %.4f pc %04X iff %d sp %04X" $t [reg pc] [reg iff] $sp]; after time 0.0166833 fz_frame; return }
    set w [expr {[peek $sp] | ([peek [expr {($sp + 1) & 0xFFFF}]] << 8)}]
    puts $::fz_fh [format "F %.4f pc %04X iff %d sp %04X s0 %04X vbl %d pq %d r9 %02X p6 %02X p5 %02X nc %d nt %d" $t [reg pc] [reg iff] $sp $w [peek $::L(vbl_count)] [peek $::L(FR_PQN)] [debug read {Sunrise GFX9000 regs} 9] [debug read ioports 0x66] [debug read ioports 0x65] $::fz_nc $::fz_nt]
    if {$::FV eq "drift"} {
        set r [debug read {VDP regs} 9]; if {!($r & 2)} { debug write {VDP regs} 9 [expr {$r | 2}] }
        poke 0xffe8 [expr {[peek 0xffe8] | 2}]
    }
    if {$::FV eq "drift2"} {
        set r [debug read {Sunrise GFX9000 regs} 7]; if {!($r & 8)} { debug write {Sunrise GFX9000 regs} 7 [expr {$r | 8}] }
    }
    if {$v == $::fz_last} { incr ::fz_still } else { set ::fz_still 0; set ::fz_last $v }
    if {$::fz_still > $::fz_maxst && $t > 8.0} { set ::fz_maxst $::fz_still }
    if {$::fz_still == 120 && $t > 8.0} { fz_freeze }
    after time 0.0166833 fz_frame
}
proc fz_freeze {} {
    incr ::fz_frz
    set sp [reg sp]
    set s ""; for {set i 0} {$i < 32} {incr i} { append s [format %02X [peek [expr {($sp + $i) & 0xFFFF}]]] }
    set isr ""; for {set i 0} {$i < 48} {incr i} { append isr [format %02X [peek [expr {$::L(ISR_RAM) + $i}]]] }
    set r ""; foreach x {pc sp af bc de hl ix iy i im iff} { append r " $x [format %X [reg $x]]" }
    set v9 ""; if {[rg_v9]} { for {set i 0} {$i < 64} {incr i} { append v9 [format %02X [debug read {Sunrise GFX9000 regs} $i]] } }
    set sr [expr {[info exists ::L(SND_RUN)] ? [peek $::L(SND_RUN)] : -1}]
    fz_log "FREEZE [format %.4f [machine_info time]]$r stack $s isr $isr v9 $v9 im2 [format %02X [peek $::L(IM2_TAB)]] sha [peek $::L(sh_a)] snd_run $sr fv_ie [peek $::L32(fv_ie)] vdp0 [vdpreg 0] vdp19 [vdpreg 19]"
    set ::fz_pcs {}
    for {set k 1} {$k <= 400} {incr k} { after time [expr {$k * 0.00013}] fz_pcs_add }
    after time 0.06 fz_pcs_log
}
proc fz_pcs_add {} { lappend ::fz_pcs [format %04X [reg pc]] }
proc fz_pcs_log {} {
    set h [dict create]
    foreach p $::fz_pcs { dict incr h $p }
    set out ""; foreach {k n} [lsort -stride 2 -index 1 -integer -decreasing $h] { append out " $k:$n" }
    fz_log "PCS$out"
}
proc fz_end {} {
    fz_log [format "END %.4f frames %d freezes %d maxstill %d nc %d nt %d gates %d vbl %d pc %04X sp %04X im %d iff %d" [machine_info time] $::fz_fr $::fz_frz $::fz_maxst $::fz_nc $::fz_nt $::fz_ng [peek $::L(vbl_count)] [reg pc] [reg sp] [reg im] [reg iff]]
    close $::fz_fh
    fz_cancel
    after realtime 0.1 fz_next
}
