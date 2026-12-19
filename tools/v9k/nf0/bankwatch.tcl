# tools/v9k/nf0/bankwatch.tcl (nf0, 2026-12-19): which ROM banks a run maps, by the round it is in. For the proof that what
# step nf0 took out of the ROM is never read: the banks that went out are flagged, and a poison build (make rom V9K_POISON=1)
# has them filled with a marker. After a bn2.tcl run's start (its ::bn_hook):
#   set ::nw_flag {46 47 48 52 213}     the banks to be told of one by one (the code that maps them, the first time)
#   source tools/v9k/nf0/bankwatch.tcl  from then on every write to a mapper's register is counted; OUT/banks.txt every 20 s of the
#                                       game's time and at the run's end: a line "ctx C page P: BANK:COUNT ..." for each round C
#                                       (rR.mM: st_round, st_map), then "flag BANK page P ctx C: COUNT first T pc PC in BANK (SP) W"
#   set ::nw_head {159 0x40}            (optional) a bank whose first bytes may be read (round 4's effect $0E ends there: msx/sound.asm
#                                       ps_refill's next bank, its PAD): while it is mapped every read of it is seen, and those past the
#                                       head are counted: "head BANK: reads N, past 40h M, the highest offset read"
# A context's name is taken once a frame at the most (st_round and st_map do not change faster).
if {![info exists ::nw_flag]} { set ::nw_flag {} }
if {![info exists ::nw_head]} { set ::nw_head {-1 0} }
set ::nw_hw {}
set ::nw_hn 0
set ::nw_hp 0
set ::nw_hm -1
proc nw_hread {} {
    set o [expr {$::wp_last_address & 0x1FFF}]
    incr ::nw_hn
    if {$o > $::nw_hm} { set ::nw_hm $o }
    if {$o >= [lindex $::nw_head 1]} { incr ::nw_hp }
}
array unset ::nw_c
array unset ::nw_s
array unset ::nw_f
foreach b $::nw_flag { set ::nw_f($b) 1 }
array set ::nw_cur {2 ? 3 ? 4 ? 5 ?}
set ::nw_ctx boot
proc nw_hit {} {
    set a $::wp_last_address
    set v [expr {$::wp_last_value & 0xFF}]
    if {(([debug read ioports 0xA8] >> (2 * ($a >> 14))) & 3) != 1} return
    set seg [expr {$a >> 13}]
    set ::nw_cur($seg) $v
    if {$v == [lindex $::nw_head 0] && $::nw_hw eq "" && $seg >= 4} {
        set ::nw_hs $seg
        set ::nw_hw [debug set_watchpoint read_mem [list [expr {$seg << 13}] [expr {($seg << 13) + 0x1FFF}]] {} nw_hread]
    } elseif {$::nw_hw ne "" && $seg == $::nw_hs && $v != [lindex $::nw_head 0]} {
        debug remove_watchpoint $::nw_hw
        set ::nw_hw {}
    }
    incr ::nw_c($::nw_ctx,$seg,$v)
    if {[info exists ::nw_f($v)]} {
        set pc [reg PC]
        set ps [expr {$pc >> 13}]
        set in [expr {$ps >= 2 && $ps <= 5 ? $::nw_cur($ps) : "ram"}]
        set s "$v [format %04X [expr {$seg << 13}]] $::nw_ctx [format %04X $pc] $in [format %04X [peek16 [reg SP]]]"
        if {[info exists ::nw_s($s)]} { incr ::nw_s($s) } else { set ::nw_s($s) 1; set ::nw_t($s) [format %.3f [machine_info time]] }
    }
}
proc nw_context {} {
    set ::nw_ctx "r[peek $::rg_label(st_round)].m[peek $::rg_label(st_map)]"
    after time 0.02 nw_context
}
proc nw_write {} {
    set f [open [file join $::bn_o banks.txt] w]
    puts $f "time [machine_info time]"
    set ctx {}
    foreach k [array names ::nw_c] { lassign [split $k ,] c p b; lappend pg($c,$p) $b; if {$c ni $ctx} { lappend ctx $c } }
    foreach c [lsort $ctx] {
        foreach p {2 3 4 5} {
            if {![info exists pg($c,$p)]} continue
            set l {}
            foreach b [lsort -integer $pg($c,$p)] { lappend l "$b:$::nw_c($c,$p,$b)" }
            puts $f "ctx $c page [format %04X [expr {$p << 13}]]: $l"
        }
    }
    foreach s [lsort -dictionary [array names ::nw_s]] {
        lassign $s v page c pc in sp
        puts $f "flag $v page $page ctx $c: $::nw_s($s) first $::nw_t($s) pc $pc in $in (SP) $sp"
    }
    puts $f "flagged [array size ::nw_s]"
    if {[lindex $::nw_head 0] >= 0} { puts $f "head [lindex $::nw_head 0]: reads $::nw_hn, past [lindex $::nw_head 1] $::nw_hp, the highest offset read $::nw_hm" }
    close $f
}
proc nw_tick {} { nw_write; after time 20 nw_tick }
foreach r {0x5000 0x7000 0x9000 0xB000} { debug set_watchpoint write_mem [list $r [expr {$r + 0x7FF}]] {} nw_hit }
after time 8 nw_context
after time 20 nw_tick
if {[info procs nw_done0] eq ""} { rename bn_done nw_done0; proc bn_done {} { nw_write; nw_done0 } }
