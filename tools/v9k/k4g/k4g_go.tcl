# tools/v9k/k4g/k4g_go.tcl (K4g, 2026-12-02): K4f's crowd-gate runs (tools/v9k/k4f/k4f_go.tcl: the same arguments, log and
# keys) with each 0.5-s sample also giving the spawner's three queues (enemies waiting: the street's, up high, the
# field's), their heads' waits so far (g_wt, ticks) and ED-209's phase (ED_PH), so the enemies still held when a round
# ends are seen:  "S t camxw npic ticks im I sp SP g holds sumw maxw ovf n most q n0 n1 n2 w w0 w1 w2 ed PH"
# run: source this file, then k4f_run ROM LABELS31 LABELS30 MACHINE OUT SEED END KEYS DUMPS BURSTS (k4f_go.tcl's)
source [file join [file dirname [info script]] .. k4f k4f_go.tcl]
proc k4f_sample {t} {
    if {$t > 12 && !$::k4f_crashed && ([reg sp] < 0xC800 || [reg sp] > 0xF380)} {
        set ::k4f_crashed 1
        k4f_put [format "C %.3f pc %04X sp %04X" [machine_info time] [reg pc] [reg sp]]
    }
    set q $::rg_label(sp_q)
    set ql $::rg_label(SPQ_LEN)
    k4f_put [format "S %.2f %d %d %d im %s sp %04X g %d %d %d ovf %d %d q %d %d %d w %d %d %d ed %d" $t [k4f_w16 0x3911] \
        [k4f_w16 0x3902] $::v9r_nt [reg im] [reg sp] [k4f_w16 0x3FDE] [k4f_w16 0x3FE0] [k4f_w16 0x3FE2] [k4f_w16 0x3908] \
        [peek 0x390A] [peek $q] [peek [expr {$q + $ql}]] [peek [expr {$q + 2 * $ql}]] [k4f_w16 0x3FD8] [k4f_w16 0x3FDA] \
        [k4f_w16 0x3FDC] [peek $::rg_label(ED_PH)]]
}
