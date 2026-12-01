; msx/v9k/fvmac.inc (K10a): the front's VDP accesses (msx/far3.asm, msx/far15.asm). In the V9990 edition each is a
; call to the front's layer in RAM (msx/v9k/v9front.asm, FV_AT: the same port protocol, drawn on the V9990); in
; release 1.0.0's build (V9K 0) each is the V9938's own instruction, byte for byte.
v_oc:   macro                   ; OUT (99h),A
        if V9K
        call FV_CTRL
        else
        out (VDP_CTRL),a
        endif
        endm
v_od:   macro                   ; OUT (98h),A
        if V9K
        call FV_DATA
        else
        out (VDP_DATA),a
        endif
        endm
v_ocd:  macro                   ; OUT (C),A with C = 98h
        if V9K
        call FV_DATA
        else
        out (c),a
        endif
        endm
v_op:   macro                   ; OUT (9Ah),A
        if V9K
        call FV_PAL
        else
        out (VDP_PAL),a
        endif
        endm
v_ic:   macro                   ; IN A,(99h)
        if V9K
        call FV_STAT
        else
        in a,(VDP_CTRL)
        endif
        endm
v_otd:  macro                   ; OTIR with C = 98h
        if V9K
        call FV_OTIRD
        else
        otir
        endif
        endm
v_ind:  macro                   ; INIR with C = 98h
        if V9K
        call FV_INIRD
        else
        inir
        endif
        endm
v_otp:  macro                   ; OTIR with C = 9Ah
        if V9K
        call FV_OTIRP
        else
        otir
        endif
        endm
v_busy: macro
        if V9K
        call FV_BUSY
        else
        call vdp_busy
        endif
        endm
v_wait: macro
        if V9K
        call FV_WAIT
        else
        call vdp_wait
        endif
        endm
v_jwait: macro
        if V9K
        jp FV_WAIT
        else
        jp vdp_wait
        endif
        endm
v_cmd:  macro
        if V9K
        call FV_CMD
        else
        call vdp_cmd
        endif
        endm
v_jcmd: macro
        if V9K
        jp FV_CMD
        else
        jp vdp_cmd
        endif
        endm
v_wrreg: macro
        if V9K
        call FV_WRREG
        else
        call wrreg
        endif
        endm
v_vat:  macro
        if V9K
        call FV_VRAMAT
        else
        call vram_at
        endif
        endm
v_jvati: macro
        if V9K
        jp FV_VRAMAT
        else
        jp vram_ati
        endif
        endm
