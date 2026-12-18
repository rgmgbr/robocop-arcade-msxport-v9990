# tools/v9k/jy2/segs.tcl (jy2, 2026-12-18): which of the turbo R's mapper segments the game leaves alone. A ::bn_hook of
# tools/v9k/bn2/bn2.tcl. Options before it: ::seg_t (the second the fill is made at, 9), ::seg_seed (1), ::seg_free (the
# segments filled: {1 2 3 5 6 7 9 10 11 12 13 14 15}), ::seg_chk (the seconds they are read back at).
# Every byte of those segments is written with a fixed pseudo-random pattern straight into the RAM chip (openMSX's
# "Main RAM"); each check counts the bytes that differ, a segment. A segment nobody writes keeps its 16,384 bytes; two
# runs with two seeds that log the same play show that nobody reads them either. Writes OUT/segs.txt.
foreach {v d} {seg_t 9 seg_seed 1 seg_free {1 2 3 5 6 7 9 10 11 12 13 14 15} seg_chk {60 120}} {
    if {![info exists ::$v]} { set ::$v $d }
}
proc seg_ram {} {
    foreach d [debug list] { if {[string match -nocase "*main ram*" $d] && [debug size $d] >= 65536} { return $d } }
    error "no main RAM in [debug list]"
}
proc seg_pat {s} {
    set x [expr {($::seg_seed * 7919 + $s * 104729 + 12345) & 0x7FFFFFFF}]
    set l {}
    for {set i 0} {$i < 512} {incr i} {
        set x [expr {($x * 1103515245 + 12345) & 0x7FFFFFFF}]
        lappend l [expr {($x >> 16) & 255}]
    }
    return [string repeat [binary format c* $l] 32]
}
proc seg_out {line} {
    set f [open [file join $::bn_o segs.txt] a]
    puts $f [format "t %.3f %s" [machine_info time] $line]
    close $f
}
proc seg_fill {} {
    set r [seg_ram]
    seg_out "RAM '$r' [debug size $r] bytes = [expr {[debug size $r] / 16384}] segments; filled $::seg_free, seed $::seg_seed"
    foreach s $::seg_free { debug write_block $r [expr {$s * 16384}] [seg_pat $s] }
}
proc seg_check {} {
    set r [seg_ram]
    set out {}
    foreach s $::seg_free {
        set b [debug read_block $r [expr {$s * 16384}] 16384]
        set p [seg_pat $s]
        if {$b eq $p} { lappend out "$s:0" } else {
            binary scan $b cu* bl; binary scan $p cu* pl
            set n 0; set first -1
            foreach x $bl y $pl { if {$x != $y} { if {$first < 0} { set first $n }; incr n } }
            lappend out "$s:$n"
        }
    }
    seg_out "bytes changed, by segment: $out (map [peek $::rg_label(st_map)] round [peek $::rg_label(st_round)])"
}
after time $::seg_t seg_fill
foreach t $::seg_chk { after time $t seg_check }
