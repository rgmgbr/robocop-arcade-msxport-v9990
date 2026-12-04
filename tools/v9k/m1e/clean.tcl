# M1E: a reused session's leftovers out before the next harness (run K lost its dumps: run A's breakpoints, watchpoints
# and rg_dump9b's state outlived rg_fresh's machine switch)
proc m1e_clean {} {
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    catch {foreach {n i} [debug condition list] { debug condition remove $n }}
    set ::v9b_bp ""; set ::v9b_q {}; set ::v9b_st wait; set ::v9b_stk {}
}
