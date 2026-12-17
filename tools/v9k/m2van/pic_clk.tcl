# tools/v9k/m2van/pic_clk.tcl (m2van, 2026-12-17): course CLK (tools/v9k/m2tg2/m2tg2_kw.tcl's m2clk: the pilot shoots
# the street walkers while the van waits for its entrance) for tools/v9k/m2pf3/lane_pic.tcl, which sources only m2c's
# pilot. Source it before lane_pic.tcl and give ::p3_items {{m2clk PREFIX OUTDIR/}}: cr2_seq calls this cr2_m2clk, which
# sources m2tg2_kw.tcl then (after the pilot's m2c_fight exists, so that it is wrapped) and runs the course.
set ::m2van_pclk [file join [file dirname [file dirname [file normalize [info script]]]] m2tg2 m2tg2_kw.tcl]
proc cr2_m2clk {pre o done} {
    source $::m2van_pclk
    set ::m2kw_on 1
    m2c_kind $pre $o $done CLK clear $::CR1_G 41 260
}
