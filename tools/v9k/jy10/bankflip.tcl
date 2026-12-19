# tools/v9k/jy10/bankflip.tcl (jy10, 2026-12-18): at every tick's end of round 4 (gun_ask) the bank at A000h and its shadow sh_a exchanged,
# FAR for FAR2 and back. The run stays equal tick by tick to the one without it (tools/v9k/jy10/tickcmp.py): nothing after the tick's stages
# relies on the bank that they leave. Part of a ::bn_hook beside the pilot and tickst.tcl, sourced before tickst.tcl.
set ::bf_n 0
proc bf_do {} {
    set a $::rg_label(sh_a)
    set w [expr {[peek $a] == $::rg_label(FAR_BANK) ? $::rg_label(FAR2_BANK) : $::rg_label(FAR_BANK)}]
    poke $a $w
    poke $::rg_label(BANK_A000) $w
    incr ::bf_n
}
debug set_bp $::rg_label(gun_ask) {[peek $::rg_label(st_map)] == 4} bf_do
