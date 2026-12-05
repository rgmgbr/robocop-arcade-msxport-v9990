# YM1 (2026-12-04): every write to the V9990's ports from power-on, through the attract (its film) and, after START,
# the story, on test ROM 34's build (FS-A1GT + gfx9000 + moonsound). Log lines:
#   D t HEX...        a run of P#0 (VRAM data) bytes
#   S t reg byte      a P#4 select (bit 7 WII)
#   R t reg val [ce]  a P#3 register write (R#52 with P#5's CE at the write)
#   E t dur           the command's end (P#5's CE back to 0, polled every 0.2 ms) and its duration
#   P t port val      any other port (61h palette, 66h interrupt flags, 67h, ...)
#   M t text          marks
# Usage: set ::ym_rom ROM; set ::ym_out PREFIX; set ::ym_start SECONDS; set ::ym_endt SECONDS; ym_fresh
set ::ym_k /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c
source $::ym_k/tools/openmsx_game.tcl
set ::ym_drun ""
set ::ym_sel 0
set ::ym_winc 1
set ::ym_ceid 0
proc ym_flush {} { if {$::ym_drun ne ""} { puts $::ym_fh $::ym_drun; set ::ym_drun "" } }
proc ym_st {} { if {[catch {debug read ioports 0x65} s]} { return -1 }; return $s }
proc ym_w {} {
    set a [expr {$::wp_last_address & 0xFF}]
    set v $::wp_last_value
    if {$a == 0x60} {
        if {$::ym_drun eq ""} { set ::ym_drun [format "D %.7f " [machine_info time]] }
        append ::ym_drun [format %02X $v]
        if {[string length $::ym_drun] > 4000} { ym_flush }
        return
    }
    ym_flush
    set t [machine_info time]
    if {$a == 0x64} {
        set ::ym_sel [expr {$v & 0x3F}]
        set ::ym_winc [expr {($v & 0x80) == 0}]
        puts $::ym_fh [format "S %.7f %d %02X" $t $::ym_sel $v]
        return
    }
    if {$a == 0x63} {
        set r $::ym_sel
        if {$::ym_winc} { set ::ym_sel [expr {($::ym_sel + 1) & 0x3F}] }
        if {$r == 52} {
            puts $::ym_fh [format "R %.7f %d %02X ce %d" $t $r $v [expr {[ym_st] & 1}]]
            incr ::ym_ceid
            set ::ym_ce0 $t
            after time 0.0002 [list ym_cechk $::ym_ceid]
            return
        }
        puts $::ym_fh [format "R %.7f %d %02X" $t $r $v]
        return
    }
    puts $::ym_fh [format "P %.7f %02X %02X" $t $a $v]
}
proc ym_cechk {id} {
    if {$id != $::ym_ceid} return
    if {[ym_st] & 1} { after time 0.0002 [list ym_cechk $id]; return }
    ym_flush
    set t [machine_info time]
    puts $::ym_fh [format "E %.7f %.5f" $t [expr {$t - $::ym_ce0}]]
}
proc ym_go {} {
    set ::ym_fh [open $::ym_out.log w]
    rg_dump9_now $::ym_out.t0 - -
    debug set_watchpoint write_io {0x60 0x6F} {} ym_w
    after time $::ym_start {
        ym_flush
        puts $::ym_fh [format "M %.7f START" [machine_info time]]
        rg_dump9_now $::ym_out.tS - -
        rg_press A
        after time 0.4 {rg_press -}
    }
    after time $::ym_endt ym_end
}
proc ym_end {} {
    ym_flush
    rg_dump9_now $::ym_out.tE - -
    close $::ym_fh
    set ::pause on
    set f [open $::ym_out.DONE w]; puts $f [machine_info time]; close $f
}
proc ym_fresh {} { rg_fresh Panasonic_FS-A1GT+gfx9000+moonsound $::ym_rom ym_go }

# YM1 item 3: the sound from power-on (random RAM, rg_ram_random) through the attract, START at 30 s, the story and the
# street to 110 s, recorded (openMSX's audio-only record); a queue of {machine prefix} run one after the other.
proc ym_snext {} {
    if {![llength $::ym_sq]} { set f [open $::ym_sdir/SND.DONE w]; puts $f done; close $f; set ::pause on; return }
    set ::ym_sq [lassign $::ym_sq e]
    lassign $e m pre
    set ::ym_spre $::ym_sdir/$pre
    rg_fresh $m $::ym_rom ym_sgo
}
proc ym_sgo {} {
    catch {rg_ram_random 7}
    set ::mute off
    if {[catch {record start -audioonly $::ym_spre.wav} e]} { set f [open $::ym_spre.err w]; puts $f $e; close $f }
    after time 30.0 {rg_press A; after time 0.4 {rg_press -}}
    after time 110.0 {catch {record stop}; after realtime 0.5 ym_snext}
}
