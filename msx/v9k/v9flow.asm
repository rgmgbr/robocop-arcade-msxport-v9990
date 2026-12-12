; msx/v9k/v9flow.asm (FAR34, m2a, 2026-12-12): the V9990 edition's bank for map 2's flow and logic (steps m2r, m2h,
; m2j, m2t), in the V9K build only (the Makefile's V9K --far list). Its stub entry point until they come.

        include "main_labels.inc"

        org FAR_AT
        jp fl_none              ; FAR_AT+0: the stub entry point
fl_none:
        ret
