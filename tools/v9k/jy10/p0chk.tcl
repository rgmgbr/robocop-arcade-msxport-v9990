# tools/v9k/jy10/p0chk.tcl (jy10, 2026-12-18): the rules' page (msx/v9k/v9rul4.inc) watched through a run: nothing runs or reads where it
# should not. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl. Page 0's segment is read from the mapper's port (0FCh).
#   1. with the rules' segment there: no write but into the crowd's slots (0000h-00FFh), GWORK (2F80h-2FFFh) and the gate's bytes (3FD4h on);
#      no read and no instruction from a place that no piece covers; no call of the renderer's jump table (V9R_AT on)
#   2. with another one there: no entry of a piece is reached, and the gate's bytes and the crowd's second run are used by the picture
#      alone (listed by place: "o" lines, to be looked at)
#   4. (nf4, 2026-12-19) with the rules' segment there: no DATA read of a piece by code that is not in page 0 itself ("bad_d"). A piece reads its
#      own tables from its copy; whoever reads a piece from page 1, 2 or a bank takes it for the picture's page 0, which is not there
#      (STAGE CLEAR's letters: msx/v9k/v9text.asm sc_arm found no HUD call to change; the read fell on a piece, and rule 1 let it pass)
#   3. the longest time that the interrupts stay off from a DI of T4_15, T4_09, T4_IQ, M4W1's callers: "di" (us), the worst of each place
# OUT/p0chk.txt at the run's end: "bad KIND PC BANK count FIRST-LAST" lines first (none: "ok"), then the "o" lines, the ticks seen.
# (nf4, 2026-12-19) ::pk_map 3: round 5's (msx/v9k/v9rul5.inc, msx/v9k/v9gate5.asm); there 3902h and 3903h too are the ticks' (the pieces' file says why)
if {![info exists ::pk_map]} { set ::pk_map 4 }
set ::pk_inc [expr {$::pk_map == 3 ? "v9rul5.inc" : "v9rul4.inc"}]
set ::pk_far [expr {$::pk_map == 3 ? 43 : 36}]
if {![array exists ::bl$::pk_far]} { bn_labels $::pk_far }
array unset ::pk_c
array set ::pk_c {}
set ::pk_n 0
set ::pk_rs {}
set ::pk_pc {}
set f [open $::J/msx/v9k/$::pk_inc]
while {[gets $f ln] >= 0} {
    if {[regexp {^(RS\w+):\s+equ\s+0?([0-9A-F]+)h} $ln - n v]} { set ::pk_s($n) [scan $v %x] }
    if {[regexp {^;@ FAR(\d*) (RS\w+) (\w+) (\w+)} $ln - n s a b]} {
        if {![array exists ::bl$n]} { bn_labels $n }
        lappend ::pk_pc [expr {[set ::bl${n}($a)] - $::pk_s($s)}] [expr {([set ::bl${n}($b)] - [set ::bl${n}($a)] + 15) / 16 * 16 + [set ::bl${n}($a)] - $::pk_s($s)}]
    }
}
close $f
proc pk_seg {} { return [expr {([debug read ioports 0xA8] & 3) == 3 ? [debug read ioports 0xFC] & 31 : -1}] }     ;# (-1: the BIOS there)
# the fixed code that reads a table through a pointer which a piece has just given it, the piece's own copy of it: "t" lines, no fault
#   ed0        a type's death script (msx/enemies.asm en_death: HL from the type bank's ty_death)
#   en_muzzle  a shot's dx, dy, direction (HL from the type bank's shooters)
set ::pk_tab {ed0 ed_gone en_muzzle gs1}
proc pk_kind {} {
    set pc [reg PC]
    foreach {a b} $::pk_tab { if {$pc >= $::rg_label($a) && $pc < $::rg_label($b)} { return t_r } }
    return bad_d
}
proc pk_hit {kind} {                            ;# counted by the place of the code; the addresses' first and last beside it
    set pc [reg PC]
    set ba [expr {$pc >= 0xA000 && $pc < 0xC000 ? [peek $::rg_label(sh_a)] : 0}]
    set a [expr {$kind in {bad_tick bad_pic} ? 0 : $::wp_last_address}]
    set k "$kind [format %04X $pc] $ba"
    if {[info exists ::pk_c($k)]} {
        lassign $::pk_c($k) n lo hi
        set ::pk_c($k) [list [incr n] [expr {$a < $lo ? $a : $lo}] [expr {$a > $hi ? $a : $hi}]]
    } else {
        set ::pk_c($k) [list 1 $a $a]
        bn_log "pk $k at [format %04X $a] tick $::pk_n state [peek $::rg_label(r_state)] flow [peek $::rg_label(flow)]"
    }
}
# the places that no piece and no data of the ticks covers
set ::pk_gap {}
set at 0x100
foreach {a b} [concat {*}[lsort -integer -index 0 [concat [lmap {a b} $::pk_pc {list $a $b}] [list {0x2F80 0x3000} {0x3FD4 0x4000}] [expr {$::pk_map == 3 ? {{0x3902 0x3904}} : {}}]]]] {
    if {$a > $at} { lappend ::pk_gap [list $at [expr {$a - 1}]] }
    set at $b
}
bn_log "pk gaps [lmap g $::pk_gap {format %04X-%04X {*}$g}]"
foreach g $::pk_gap {
    debug set_watchpoint read_mem $g {[pk_seg] == 15} {pk_hit bad_r}
}
foreach {a b} $::pk_pc {
    debug set_watchpoint read_mem [list $a [expr {$b - 1}]] {[reg PC] >= 0x4000 && [pk_seg] == 15} {pk_hit [pk_kind]}
}
debug set_watchpoint write_mem {0x0100 0x2F7F} {[pk_seg] == 15} {pk_hit bad_w}
if {$::pk_map == 3} {
    debug set_watchpoint write_mem {0x3000 0x3901} {[pk_seg] == 15} {pk_hit bad_w}
    debug set_watchpoint write_mem {0x3904 0x3FD3} {[pk_seg] == 15} {pk_hit bad_w}
} else {
    debug set_watchpoint write_mem {0x3000 0x3FD3} {[pk_seg] == 15} {pk_hit bad_w}
}
debug set_watchpoint read_mem {0x3FD4 0x3FFF} {[pk_seg] != 15 && [peek $::rg_label(st_map)] == $::pk_map} {pk_hit o_r}
debug set_watchpoint write_mem {0x3FD4 0x3FFF} {[pk_seg] != 15 && [peek $::rg_label(st_map)] == $::pk_map} {pk_hit o_w}
debug set_watchpoint write_mem {0x0000 0x00FF} {[pk_seg] != 15 && [peek $::rg_label(st_map)] == $::pk_map} {pk_hit o_w}
debug set_bp $::rg_label(gun_ask) {[peek $::rg_label(st_map)] == $::pk_map} {incr ::pk_n; if {[pk_seg] != 15} {set ::wp_last_address 0; pk_hit bad_tick}}
debug set_bp $::rg_label(picture) {[peek $::rg_label(st_map)] == $::pk_map && [pk_seg] == 15} {set ::wp_last_address 0; pk_hit bad_pic}
debug set_bp [set ::bl${::pk_far}(t4_t0)] {[peek $::rg_label(st_map)] == $::pk_map} {bn_log "pk t4_t0: the rules' page takes the set-up's bytes, tick $::pk_n"}
proc pk_out {} {
    set f [open [file join $::bn_o p0chk.txt] w]
    set bad 0
    foreach k [lsort [array names ::pk_c bad*]] { puts $f "$k [format {%d times %04X-%04X} {*}$::pk_c($k)]"; incr bad }
    if {!$bad} { puts $f "ok" }
    foreach k [lsort [array names ::pk_c {[ot]*}]] { puts $f "$k [format {%d times %04X-%04X} {*}$::pk_c($k)]" }
    puts $f "ticks $::pk_n pieces [lmap {a b} $::pk_pc {format %04X-%04X $a $b}]"
    close $f
}
proc pk_rep {} { pk_out; after time 1 pk_rep }          ;# (a pilot may end the run before its time)
pk_rep
