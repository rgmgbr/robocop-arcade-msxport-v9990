# TM3L: the name entry's timing probes (an emeas run: tools/v9k/tm3i/ti.tcl's entry with no dump): x_bt_entry (XBE),
# every bt_cellxy start (CX: the glyph, column, line) and end (CE), be_vbl's write (BEV), the display-on (BDO), the
# tune's request (MUSQ), the music tick (SND), the V9990's frame (VB). Set SP OUT TAG ROM MM first.
catch {rename tc_go_ti {}}
set ::env(SP) $SP
source $SP/v9k/tm3c/tools/v9k/tm3i/ti.tcl
if {[info procs tc_go_ti] eq ""} { rename tc_go tc_go_ti }
proc ej {tag} { if {![info exists ::ej_t0]} return; if {[machine_info time] > $::ej_t0 + 1.0} return; th_log [format "J %.6f %s vbl %d" [machine_info time] $tag [peek $::L(vbl_count)]] }
proc tc_go {} {
    tc_go_ti
    unset -nocomplain ::ej_t0 ::ej_end
    set c15 "\[peek $::L(sh_a)\] == $::L15(FAR15_BANK)"
    debug set_bp $::L15(x_bt_entry) $c15 {set ::ej_t0 [machine_info time]; ej XBE}
    debug set_bp $::L15(bt_cellxy) $c15 {ej [format "CX a%02X h%d l%d" [reg a] [reg h] [reg l]]}
    debug set_bp [expr {$::L15(bt_chars) - 1}] $c15 {ej CE}
    debug set_watchpoint write_mem $::L15(be_vbl) {} {ej "BEV $::wp_last_value"}
    if {[info exists ::L15(q15_bdo2)]} { set a $::L15(q15_bdo2) } else { set a [expr {$::L15(q15_bdo1) + 3}] }
    debug set_bp $a $c15 {ej BDO; if {![info exists ::ej_end]} {set ::ej_end 1; if {$::TCMODE eq "emeas"} {after time 1.2 tc_end}}}
    catch {debug set_watchpoint write_mem $::L(mus_q) {} {ej "MUSQ [peek $::L(mus_q)]"}}
    catch {debug set_bp $::L(snd_isr) {} {ej SND}}
    debug set_bp $::L(FV_VBL) {} {ej VB}
}
source $SP/tm3k_work/play.tcl
proc tc_end_hook {} {}
tc_init $OUT
set ::tc_q [list [list $TAG $ROM.rom $ROM $MM 41 $MODE]]
tc_next
