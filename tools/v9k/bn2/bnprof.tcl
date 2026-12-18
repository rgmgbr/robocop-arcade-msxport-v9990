# tools/v9k/bn2/bnprof.tcl (bn2, 2026-12-18): where the time of a frame goes. Sourced after bnrun.tcl (::bn_hook sources both):
# ::pf_steps: the steps (msx/far9.asm bn_step's count, ::br_n) whose frame is profiled, from b9_vi's entry to the next one:
# OUT/prNNNNN.txt, a line a PC: "PC BANK SECONDS COUNT" (BANK: sh_a for A000h-BFFFh, sh_8 for 8000h-9FFFh, else -1).
set ::pf_on 0
proc pf_vi {} {
    if {$::pf_on} {
        debug remove_condition $::pf_c
        set ::pf_on 0
        set f [open [file join $::bn_o [format pr%05d.txt $::pf_n]] w]
        foreach k [array names ::pf_t] { puts $f "$k [format %.9f $::pf_t($k)] $::pf_k($k)" }
        close $f
    }
    if {[lsearch -exact $::pf_steps $::br_n] >= 0} {
        set ::pf_steps [lsearch -all -inline -not -exact $::pf_steps $::br_n]
        set ::pf_n $::br_n
        array unset ::pf_t
        array unset ::pf_k
        set ::pf_on 1
        set ::pf_l ""
        set ::pf_c [debug set_condition 1 pf_i]
    }
}
proc pf_i {} {
    set t [machine_info time]
    if {$::pf_l ne ""} {
        if {![info exists ::pf_t($::pf_l)]} { set ::pf_t($::pf_l) 0; set ::pf_k($::pf_l) 0 }
        set ::pf_t($::pf_l) [expr {$::pf_t($::pf_l) + $t - $::pf_0}]
        incr ::pf_k($::pf_l)
    }
    set pc [reg PC]
    set b -1
    if {$pc >= 0xA000 && $pc < 0xC000} { set b [peek $::rg_label(sh_a)] } elseif {$pc >= 0x8000 && $pc < 0xA000} { set b [peek $::rg_label(sh_8)] }
    set ::pf_l [format "%04X %d" $pc $b]
    set ::pf_0 $t
}
debug set_bp [br_ram b9_vi] {} pf_vi
