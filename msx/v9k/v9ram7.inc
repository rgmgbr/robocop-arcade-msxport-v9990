; msx/v9k/v9ram7.inc (om2, 2026-12-22): what map 5 (round 7, the OMNI headquarters) has of its own in the memory that
; msx/v9k/v9ram4.inc lays out for map 4. Equates only; after msx/v9k/v9ram4.inc. Round 7 runs in round 4's own segments and places
; (page 0 in R4_SEG, M4_JT, H4_TAB, M4_W1: the same addresses, so that FAR34 and FAR37 serve the three rounds), and the three are
; never in memory together. The "7" is the round's number: st_map is 5 (msx/v9k/v9map7.asm).
;
; The main RAM on this map (msx/ram.inc) is not maps 3's and 4's: the row table takes C000h-C01Fh, the fixed fighters $17 and $1F
; (msx/fighters.inc) C080h-C0EBh and C760h-C840h, where maps 2 to 4 have their first run of crowd slots (XS_B2): map 5 has none there.
