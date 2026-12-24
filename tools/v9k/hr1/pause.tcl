# tools/v9k/hr1/pause.tcl (HR1, 2026-12-20): the turbo R's PAUSE key held on through a whole game: the firmware's interrupt routine (main BIOS, 1A0Fh:
# IN A,(A7h)) holds the machine while the key's flip-flop is set, so it must never run once the game has the machine.
#   set ::hr_rom PREFIX (a D4 build with CHEAT=1: F5); set ::hr_out FOLDER; source .../tools/v9k/hr1/pause.tcl       (about a minute of a lane)
# then, once FOLDER/bn.done is there: python3 tools/v9k/hr1/pause.py FOLDER
# START, F5 through rounds 1, 2, the bonus round, 4, 5, 6, 7, 8 and 9 to the ending and the name entry, the flip-flop set from 9 s on (the setting turborpause). bn_log.txt: KEYINT (a run of
# the firmware's routine), HANG (a hold: released, then set again), NIM (a run of the neutral routine at NIM_RUN, msx/equ.inc).
source [file join [file dirname [file normalize [info script]]] .. bn2 bnqueue.tcl]
set ::hr_k 0; set ::hr_n 0; set ::hr_t 0
proc hr_hook {} {
    set ::turborpause off
    debug set_bp 0x1A0F {[peek 0x1A0F] == 0xDB && [peek 0x1A10] == 0xA7} {if {[machine_info time] > 8 && [incr ::hr_k] < 200} {bn_log "KEYINT $::hr_k bank [format %02X [peek $::rg_label(sh_a)]]"}}
    debug set_bp 0xFDF0 {} {if {[incr ::hr_n] < 400} {bn_log "NIM $::hr_n round [peek $::rg_label(st_round)]"}}
    after time 9 {bn_log "PAUSE on"; set ::turborpause on}
    hr_poll
}
proc hr_poll {} {
    set pc [reg PC]
    if {$::turborpause && $pc >= 0x1A0F && $pc <= 0x1A2E && [peek 0x1A0F] == 0xDB} {
        if {[incr ::hr_t] == 4} { bn_log "HANG round [peek $::rg_label(st_round)]"; set ::turborpause off; after time 1.5 {set ::turborpause on} }
    } else { set ::hr_t 0 }
    after time 0.25 hr_poll
}
set ::bn_queue {
 {set ::bn_machine Panasonic_FS-A1GT+gfx9000+moonsound; set ::bn_n $::hr_rom; set ::bn_o $::hr_out; set ::bn_end 350
  set ::bn_keys {0 - 10.00 A 10.30 - 26.0 A 26.3 -}; set ::bn_f5 {50 85 125 131.5 155 185 215 230 243}; set ::bn_hook hr_hook}
}
after realtime 1 bn_qnext
