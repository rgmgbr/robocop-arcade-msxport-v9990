# tools/v9k/m2s16/lane_s16.tcl (m2s16, 2026-12-17): map 2's six courses on one build in one fresh openMSX session, for
# the lines over 16 (m2tg2's harness: tools/v9k/m2tg/lane_g2.tcl, with tools/v9k/m2tg2/m2tg2_kw.tcl's course CLK).
# Before sourcing: ::s16_pre (the build's prefix, made by tools/v9k/m2t45/mkp45.sh), ::s16_out (the runs' folder, a
# trailing /). KRGF runs first (lane_g2.tcl runs it only in a session's first batch), then CLR, CLS, CLK, QUI, QUS.
set ::p3_pre $::s16_pre
set ::p3_out $::s16_out
set ::p3_plan {0 0 0 0 0 0 0 0}
if {![info exists ::s16_items]} { set ::s16_items {m2krgf m2clear m2clears m2clk m2quiet m2quiets} }
set ::p3_items $::s16_items
set S16 [file dirname [file normalize [info script]]]
source $S16/../m2tg/lane_g2.tcl
source $S16/../m2tg2/m2tg2_kw.tcl
