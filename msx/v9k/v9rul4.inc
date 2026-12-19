; msx/v9k/v9rul4.inc (jy10, 2026-12-18): round 4's ticks with page 0 on a segment of their own (R4_RUL, the mapper's 15): the rules' page.
;
; The R800 reads the cartridge at some 4.5 cycles a byte and its RAM at 1, and 41 % of a tick in the junk yard's crowd was code run
; from the cartridge. Here that code is copied into the mapper's free segment, which page 0 shows from a tick's first instruction to its
; last; the picture and the interrupts keep page 0 on their own (R4_SEG, 9). The instructions are the same, at another place: the copy's
; addresses are moved as it is made (tools/v9k/rul4.py, msx/v9k/v9gate4.asm r4_rul). No rule changes, no picture.
;
; Segment 15, as the ticks see it: 0004h-00F9h the crowd's second run of slots (msx/ram.inc XS_BB), which lives here (T4_PI gives the
; picture its copy); 2F80h-2FFFh the crowd gate's lines (GWORK), 3FC0h-3FFFh its bytes (G_V9, sp_ap); the pieces between them:
;   a bank's routines at their own place less RSnn, each piece from a label up to another (tools/v9k/rul4.py reads these lines)
;   (what the ticks have there beside them:)
;= 0000h 0100h the crowd's slots
;= 2F80h 3000h the gate's lines
;= 3D00h 3E00h the picture's counts
;= 3FC0h 4000h the gate's bytes
RS40:      equ 9F00h            ; the type bank, whole but for its jump table
RS36:      equ 7F00h            ; the crowd gate
RS10:      equ 7B00h            ; RoboCop's ground and knock-back, the troopers and the sniper, the scenery's frames
RS2:       equ 7900h            ; the camera
RS12:      equ 6D00h            ; the presses
RS14:      equ 6200h            ; the magnets
;@ FAR40 RS40 tr_of j4_e40
;@ FAR36 RS36 g4_gate j4_img
;@ FAR10 RS10 pg_cell of_x64
;@ FAR10 RS10 x_an10 x4_o12
;@ FAR2 RS2 x_cam_ydecide x_vrows
;@ FAR12 RS12 x_prs12 bm_first
;@ FAR14 RS14 x_mg_tick mg_boom

R4_RUL:    equ 15               ; the segment (the others: msx/v9k/v9ram4.inc)
; page 1's own (msx/v9k/v9gate4.asm t4_img, in the RAM copy on map 4 alone)
T4_AT:     equ 5B00h            ; past the gate's loops (g4_img), in the MSX2 edition's sprite budget's room
T4_15:     equ T4_AT            ; page 0 on the rules' segment, the V9990's interrupt by way of T4_IQ (HL, A spent)
T4_09:     equ T4_AT+13         ; page 0 on the picture's, the interrupt as it was: for a routine of the renderer's that a tick calls
T4_SO:     equ T4_AT+26         ; the picture's walk of the solids (msx/v9k/v9pic4.asm r4_sol): HL = FAR35's routine for one, A = their number
T4_16:     equ T4_AT+385        ; a solid's lines counted (msx/v9k/v9pic4.asm q4_sol): A = its first entry, C = its index
T4_COL:    equ 5D00h            ; 256: the solids by 32 dots of the map across, two bytes each (msx/v9k/v9gate4.asm t4_ct, t4_sd)
T4_OP:     equ V9_DISP+11       ; the dispatcher's call of v9_irq (msx/v9k/v9boot.asm v9_vecst): its operand
