# tools/v9k/jy5/r12run.tcl (jy5, 2026-12-18): are this build's rounds 1 and 2 still the closed ones? The check of every step after
# jy5 (about two minutes of a lane; the D4 build, since it starts at round 2 by the 2 key):
#   set ::r12_rom PREFIX; set ::r12_out FOLDER; source .../tools/v9k/jy5/r12run.tcl       (PREFIX: the build's, with .labels beside it)
# then, once FOLDER/r2quiet/bn.done is there:
#   for r in r1 r2 r2quiet; do python3 tools/v9k/jy5/r12same.py --get $r FOLDER/$r; done
# The runs (tools/v9k/jy5/r12same.tcl, a first game, FS-A1GT + gfx9000 + moonsound): r1 and r2 played to their clears (6,426 and
# 4,220 ticks), r2quiet without a shot to the van (1,117). Against the digests of tests/data/jy5_r12.json: test
# ROM 54's D4 build at first, test ROM 56's since step jytime (with the user's two orders in: how a new life stands,
# 2026-12-18, and TIME's red, 2026-12-19; to both clears its play is test ROM 55's tick for tick).
# A short run goes first (FOLDER/first): the first machine of an openMSX session starts 5 us later than the next ones, and at
# another moment of START test ROM 54 itself plays round 2 another way on the FS-A1ST (three ways, by the VBL's phase).
set ::R12_DIR [file dirname [file normalize [info script]]]
source [file join $::R12_DIR .. bn2 bnqueue.tcl]
set ::bn_queue {}
foreach {n map how ticks} {first 1 quiet 30 r1 1 play 9000 r2 2 play 9000 r2quiet 2 quiet 9000} {
    set k [expr {$map == 2 ? "0 - 10.00 A 10.30 - 26.0747 2A 26.3747 2 46.0747 -" : "0 - 10.00 A 10.30 - 26.0747 A 26.3747 -"}]
    lappend ::bn_queue "set ::bn_machine Panasonic_FS-A1GT+gfx9000+moonsound; set ::bn_n $::r12_rom; set ::bn_o $::r12_out/$n; set ::bn_end 420; set ::bn_keys {$k}; set ::rs_map $map; set ::rs_mode $how; set ::rs_n $ticks; set ::rs_dumps {}; set ::bn_hook {source $::R12_DIR/r12same.tcl}"
}
bn_qnext
