# MSX turbo R Technical Hand Book: English index

The book: "MSX turbo R Technical Hand Book" (ASCII, Japanese), a scan without a text layer:
`reference/MSX-turboR-Technical-Handbook/MSX_turboR_technical_hand_book.pdf` (201 PDF pages, 124 MB,
git-ignored third-party material: never commit it or long transcriptions of it). Titles below are
translated in our own words. Chapter 1 says it re-edits MSX Magazine's Nov./Dec. 1990 articles
("MSX turbo R technical analysis" and "PCM to its limits").

**Page numbers: PDF page = book page + 4** wherever checked (book 2 -> PDF 6, 5 -> 9, 7 -> 11,
16 -> 20, 17 -> 21, 26 -> 30, 27 -> 31, 36 -> 40). PDF 1-4 are separate cover images outside the
book's numbering; PDF 5-10 are the front matter (book pp. 1-6). The contents' last entry is A.19
(PDF 190); PDF 191-201 are not indexed here.

**Reading the PDF:** the whole scan is over the Read tool's 100 MB limit. `make reference` also cuts it into
chunks of 10 PDF pages (tools/trth_split.swift, macOS PDFKit): open
`reference/MSX-turboR-Technical-Handbook/pages/trth_pNNN-MMM.pdf` whole with Read (for PDF page 23, the
chunk trth_p021-030.pdf, its 3rd page).

## Contents (book page / PDF page)

Front matter: contents pp. 7-10 (PDF 11-14), list of figures pp. 11-12 (PDF 15-16), list of tables
pp. 13-14 (PDF 17-18).

### Chapter 1 MSX turbo R — p. 15 / PDF 19
- 1.1 The MSX turbo R's hardware — 16 / 20
  - 1.1.1 The MSX turbo R's features — 16 / 20
  - 1.1.2 The MSX turbo R's system configuration (Fig. 1.1 block diagram, p. 17) — 16 / 20
  - 1.1.3 Elegant CPU switching — 18 / 22
  - 1.1.4 The ROM layout that packs everything in (Fig. 1.2, p. 19) — 18 / 22
  - 1.1.5 The system timer that regulates speed — 19 / 23
  - 1.1.6 The MSX turbo R's I/O ports (Table 1.1 I/O map, p. 21) — 20 / 24
  - 1.1.7 DRAM mode, to make the most of the speed — 22 / 26
  - 1.1.8 The R800's features — 23 / 27
  - 1.1.9 All about the R800 (Table 1.2 Z80 vs R800 timings p. 24; Figs. 1.3-1.4 pp. 25-26) — 23 / 27
- 1.2 Using the MSX turbo R — 27 / 31
  - 1.2.1 Programming that makes the most of the R800's speed — 27 / 31
  - 1.2.2 Cautions and problems when using the R800 — 27 / 31
  - 1.2.3 The added BIOS calls and what they do — 28 / 32
  - 1.2.4 Changed and removed BIOS calls (Table 1.3 BIOS/BASIC changes, p. 32) — 31 / 35
  - 1.2.5 Notes on application development — 32 / 36
  - 1.2.6 An example program that switches the CPU — 33 / 37
- 1.3 Using PCM to its limits — 37 / 41
  - 1.3.1 Basics: using it from BASIC — 37 / 41
  - 1.3.2 The PCM-related BASIC statements — 38 / 42
  - 1.3.3 Playing the BEEP through PCM — 39 / 43
  - 1.3.4 Advanced: PCM in machine language (Table 1.4 PCM I/O ports, p. 45) — 41 / 45

### Chapter 2 SLOT — p. 47 / PDF 51
- 2.1 What is a slot? — 48 / 52
  - 2.1.1 How are the CPU and memory connected? (Fig. 2.1, p. 49) — 48 / 52
  - 2.1.2 Inside the 8-bit Z80 CPU — 48 / 52
  - 2.1.3 Memory types differ by what they do — 50 / 54
  - 2.1.4 What is an MSX slot like? (Figs. 2.2-2.3 slot structure, pp. 51-52) — 50 / 54
  - 2.1.5 The secret of MSX expandability lies in the slots — 52 / 56
  - 2.1.6 How the MSX2+'s slots changed (Figs. 2.4-2.5, pp. 54-55) — 53 / 57
  - 2.1.7 Expanding the slots — 55 / 59
- 2.2 Taking on slot switching — 57 / 61
  - 2.2.1 How to switch slots — 57 / 61
  - 2.2.2 How to specify a slot number (Fig. 2.6, p. 58) — 57 / 61
  - 2.2.3 The BIOS calls that work on slots — 58 / 62
  - 2.2.4 How to find out the slot layout — 60 / 64
  - 2.2.5 Exploring the system work area (Table 2.1 slot work area, p. 61) — 61 / 65
  - 2.2.6 The MSX2+'s hardware specification (Table 2.2 MSX2+ I/O ports, p. 64) — 64 / 68
  - 2.2.7 Device enable, which prevents collisions (Fig. 2.7, p. 65) — 65 / 69
- 2.3 The MSX turbo R's slot layout — 67 / 71
  - 2.3.1 At last a standard slot layout (Fig. 2.8 turbo R slot layout, p. 68) — 67 / 71

### Chapter 3 Kanji BASIC — p. 71 / PDF 75
- 3.1 Analysing Kanji BASIC — 72 / 76
  - 3.1.1 The hardware Kanji BASIC needs — 72 / 76
  - 3.1.2 What MSX-JE compatible software is (Table 3.1, p. 73) — 73 / 77
  - 3.1.3 How the kanji driver works (Fig. 3.1, p. 75) — 73 / 77
  - 3.1.4 JE-compatible hardware and software — 75 / 79
  - 3.1.5 The screen modes Kanji BASIC can use (Table 3.2, p. 77) — 76 / 80
  - 3.1.6 Kanji text and kanji graphics — 77 / 81
  - 3.1.7 The right way to use the kanji driver (Table 3.3 hooks, p. 79) — 78 / 82

### Chapter 4 V9958 VDP — p. 81 / PDF 85
(Table 4.1 VDP modes vs BASIC screens, p. 82)
- 4.1 The V9958's registers (Tables 4.2-4.4 mode, command, status registers, pp. 83-84) — 83 / 87
- 4.2 The V9958's new features — 85 / 89
  - 4.2.1 Horizontal scroll (Figs. 4.1-4.2) — 85 / 89
  - 4.2.2 Wait — 87 / 91
  - 4.2.3 Command — 87 / 91
  - 4.2.4 YJK display — 87 / 91
- 4.3 The V9958's dropped features — 89 / 93
- 4.4 The V9958's hardware specification, changed parts (Tables 4.5 pins, 4.6 DC) — 90 / 94
- 4.5 The V9958 and the MSX2+ — 91 / 95
  - 4.5.1 Twelve screen modes in all (Table 4.7) — 91 / 95
  - 4.5.2 Controlling the VDP's registers (Tables 4.8 VDP I/O ports, 4.9-4.12 work areas) — 92 / 96
  - 4.5.3 The V9958's registers (Fig. 4.3 added control registers, p. 96) — 95 / 99
  - 4.5.4 Horizontal scrolling by the VDP (Fig. 4.4) — 95 / 99
  - 4.5.5 Never use tricks, whatever happens — 98 / 102
- 4.6 Dissecting YJK — 99 / 103
  - 4.6.1 TV broadcasting and YJK — 99 / 103
  - 4.6.2 The data structures of RGB and YJK (Figs. 4.5-4.7) — 99 / 103
  - 4.6.3 A colour-chart program — 101 / 105
  - 4.6.4 The essential logical operations (Table 4.13, p. 104) — 103 / 107
  - 4.6.5 So-called colour artefacts — 105 / 109
  - 4.6.6 How SCREEN 10 and 11 differ — 105 / 109
  - 4.6.7 Captions in SCREEN 11 too — 106 / 110
  - 4.6.8 A trick to show text in SCREEN 12 — 108 / 112
  - 4.6.9 YJK and the VDP's registers — 108 / 112
- 4.7 Studying line interrupts — 110 / 114
  - 4.7.1 How is a monitor picture shown? (Fig. 4.8) — 110 / 114
  - 4.7.2 Interlaced TV broadcasting — 111 / 115
  - 4.7.3 Interlaced screens on the MSX2 (Fig. 4.9) — 112 / 116
  - 4.7.4 The principle of line interrupts (Fig. 4.10) — 113 / 117
  - 4.7.5 Line-interrupt examples (Fig. 4.11 procedure) — 114 / 118
  - 4.7.6 On to the practice — 116 / 120
  - 4.7.7 The VDP registers for line interrupts (Figs. 4.12-4.15) — 116 / 120
  - 4.7.8 How to assemble it, and what the BASIC part does — 119 / 123
  - 4.7.9 How the assembler part works — 121 / 125
  - 4.7.10 The line-interrupt machine-code routine — 128 / 132

### Chapter 5 MSX-MUSIC — p. 129 / PDF 133
- 5.1 What is FM sound? — 130 / 134
  - 5.1.1 The history of electronic instruments up to FM (Fig. 5.1, Table 5.1) — 130 / 134
  - 5.1.2 Analysing instrument sounds (Fig. 5.2) — 132 / 136
  - 5.1.3 Pitch is not always equal temperament (Fig. 5.3, Table 5.2) — 134 / 138
  - 5.1.4 Analysing MSX-MUSIC (Table 5.3 tunings) — 135 / 139
  - 5.1.5 Rhythm sounds with FM — 137 / 141
- 5.2 Controlling the FM sound — 139 / 143
  - 5.2.1 Sound from a machine-code program — 139 / 143
  - 5.2.2 An outline of the library — 141 / 145
  - 5.2.3 Compiling with MSX-C — 149 / 153
- 5.3 The FM data structures — 150 / 154
  - 5.3.1 Making FM data (Tables 5.4-5.6) — 150 / 154
  - 5.3.2 Specifying percussion data (Fig. 5.4) — 152 / 156
  - 5.3.3 Specifying instrument data (Tables 5.7-5.8) — 154 / 158
  - 5.3.4 What the OPLL driver cannot do — 156 / 160
  - 5.3.5 Adding voice data (Fig. 5.5) — 156 / 160
  - 5.3.6 The sample data explained — 158 / 162
- 5.4 Odds and ends about FM sound — 160 / 164
  - 5.4.1 Corrections to the "Powerful Usage" book (Fig. 5.6 OPLL registers, p. 161) — 160 / 164
  - 5.4.2 The MSX-MUSIC voice data list (Table 5.9, p. 163) — 162 / 166

### Appendix A R800 instruction table — p. 165 / PDF 169
- A.1 How to use the instruction table — 166 / 170
- A.2 8-bit loads — 168 / 172; A.3 16-bit loads — 169 / 173
- A.4 Exchanges — 171 / 175; A.5 Stack operations — 171 / 175
- A.6 Block transfers — 172 / 176; A.7 Block searches — 172 / 176; A.8 Multiplication — 172 / 176
- A.9 Addition — 173 / 177; A.10 Subtraction — 175 / 179; A.11 Comparison — 176 / 180
- A.12 Logical operations — 177 / 181; A.13 Bit operations — 178 / 182
- A.14 Rotates — 179 / 183; A.15 Shifts — 181 / 185
- A.16 Branches — 182 / 186; A.17 Calls — 183 / 187
- A.18 Input/output — 185 / 189; A.19 CPU control — 186 / 190

## Where to look (this project's topics)

Markers: [seen] = summarised from the page itself; [contents] = placed from the contents and the
lists of figures and tables only (open the page before relying on it).

### The R800: modes, timing, waits
- PDF 27 (1.1.8) [seen]: 7.16 MHz, about a 29 MHz Z80 when it runs without waits; 16x16->32-bit
  multiply; IXH/IXL/IYH/IYL access made official.
- PDF 28 (Table 1.2) [seen]: Z80 (MSX2+) vs R800 times in µs for common instructions, measured without
  waits (LD r,r' 1.40 vs 0.14; MULTU 1.96, MULTUW 5.03). 8-bit external bus, 16-bit inside; the S1990,
  not the R800's own mapper, runs the slots and memory.
- PDF 29-30 (Figs. 1.3-1.4) [seen]: R800 block diagram; DRAM page access (RAS held while the high
  address byte stays) ≈ 140 ns per cycle against ≈ 280 ns the usual way.
- PDF 31 (1.2.1-1.2.2) [seen]: the waits: 3 on an external slot, 2 on the internal ROM, 1 on internal
  DRAM when the page access fails (high address byte changes), 1 on every jump taken or not; PUSH HL is
  4 or 5 clocks depending on whether SP's high byte matches the code's; DRAM refresh every 31 µs for
  280 ns, so exact timing cannot be predicted.
- PDF 36-37 (1.2.5) [seen]: the same waits again, with tips: run cartridge code from RAM, keep accesses
  inside 256-byte pages, never time with loops (use the system timer).
- PDF 26-27 (1.1.7) [seen]: DRAM mode: the last 64 KB of main RAM leaves the mapper, receives the
  BIOS/BASIC/sub-ROM/kanji-driver ROMs and is write-protected. PDF 32: the three modes (see BIOS).
- PDF 169-190 (Appendix A) [contents]: the R800 instruction table by group; A.1 (PDF 170) explains it;
  multiplication PDF 176, I/O PDF 189, CPU control PDF 190.

### The S1990 (ports E4h/E5h)
- PDF 21 (Fig. 1.1) [seen]: system block diagram: the R800 and its DRAM reach the bus through the
  S1990, which relays VDP accesses and waits the R800 to the Z80's timing, and maps memory for the Z80
  (the TC9769 "MSX-Engine" holds the Z80 and the PSG).
- PDF 22 [seen]: 160-pin flat package; 1.1.3: it switches the CPU while a program runs.
  PDF 22-23 (1.1.4) [seen]: its mega-ROM control (see slots).
- PDF 25 (Table 1.1) [seen]: E3h-E5h are marked "?": in no documentation; the editors guess factory
  test registers inside the S1990. **The book does not document the S1990's E4h/E5h registers.**

### The system timer (ports E6h/E7h)
- PDF 23-24 (1.1.5) [seen]: a 16-bit counter that counts up every 3.911 µs; low byte E6h, high byte
  E7h; read only one of the two (the count can change between reads). Listing 1.1 TIMER.Z80 waits
  B x 3.911 µs (B not 0, interrupts off); with the high byte, B x 1001.2 µs.
- PDF 25 (Table 1.1) [seen]: E6h-E7h new on the turbo R. PDF 37 [seen]: time with it, not with loops.

### The VDP access wait on the R800
- PDF 23 (1.1.5) [seen]: the S1990's built-in VDP interface waits the R800 automatically when it
  accesses the V9958 within 8 µs of the previous access; other peripheral chips get no automatic wait,
  so software must pace them (the reason for the system timer). PDF 21 [seen]: the same, in the overview.
- PDF 25-26 [seen]: because of the speed, use the BIOS for PSG, joysticks, mouse, printer, keyboard, clock.
- PDF 91 (4.2.2) [contents]: the V9958's own wait feature, a different thing (shares a page with 4.2.3-4.2.4).

### The PCM (ports A4h/A5h)
- PDF 24-25 (1.1.6, Table 1.1) [seen]: A4h-A5h "D/A converter", new on the turbo R: PCM recording and
  playback without the BIOS; details deferred to 1.3.
- PDF 33-35 (1.2.3) [seen]: BIOS PCMPLY (0186h) and PCMREC (0189h): data in main RAM or VRAM (A bit 7),
  EHL address, DBC length; 15.75 kHz (R800 DRAM mode only), 7.875, 5.25, 3.9375 kHz; carry + A report
  errors (1 bad rate, 2 STOP key); PCMREC adds a trigger level (bits 6-3) and compression (bit 2).
- PDF 41-44 (1.3.1-1.3.3) [contents]: PCM from BASIC; the BEEP through PCM (PDF 43).
- PDF 45-50 (1.3.4) [contents]: PCM from machine language; Table 1.4, the PCM I/O ports, on PDF 49.

### BIOS CHGCPU and GETCPU
- PDF 32 (1.2.3) [seen]: CHGCPU at 0180h: A bits 1-0 = 00 Z80, 01 R800 ROM, 10 R800 DRAM; bit 7 = 1
  also switches the CPU LED; bits 6-2 must be 0.
- PDF 33 [seen]: registers pass to the new CPU except AF and R; interrupts are enabled after the switch.
  GETCPU at 0183h returns A = 0 Z80, 1 R800 ROM, 2 R800 DRAM (F changed); call only on a turbo R.
- PDF 35-36 (1.2.4, Table 1.3) [seen]: the turbo R test: main ROM byte 002Dh = 3 (accept >= 3); added,
  changed and removed BIOS entries and BASIC statements (cassette calls fail with carry, paddle and
  light-pen calls return 0).
- PDF 37-40 (1.2.6) [seen]: Listing 1.2 CHGCPU.Z80 (RDSLT of 002Dh, DOS2 check, CALSLT to 0180h with
  bit 7 set); Listing 1.3 GAMEBOOT.Z80 boots a non-DOS2 game disk in R800 mode.

### Slots and the memory map
- PDF 22-23 (1.1.4, Fig. 1.2) [seen]: one 512 KB ROM behind the S1990's mega-ROM control holds main,
  sub, kanji driver, OPLL driver, DOS and both kanji levels (the 512 KB dictionary ROM is separate);
  kanji level 1 still answers at I/O D8h/D9h; the 64 KB DOS ROM (MSX-DOS 16 KB + DOS2 48 KB) sits in
  slot 3-2's 16 KB window as 4 banks.
- PDF 26 [seen]: the memory mapper (FCh-FFh) through the extended BIOS; reset status F4h only through
  BIOS 017Ah/017Dh (its logic differs between machines). PDF 26-27: DRAM mode (see the R800).
- PDF 51-74 (chapter 2) [contents]: what a slot is (Figs. 2.2-2.3, PDF 55-56), switching and the slot
  BIOS calls (PDF 61-63), the slot work area (Table 2.1, PDF 65), device enable (Fig. 2.7, PDF 69),
  and the turbo R's standard slot layout (2.3.1, Fig. 2.8, PDF 72).

### MIDI (FS-A1GT)
- Not in the book: no MIDI section in the contents, and Table 1.1's I/O map (PDF 25) [seen] lists no
  MIDI ports. (Inference: its articles date from late 1990, before the FS-A1GT.)

### The pause key
- PDF 24-25 (1.1.6, Table 1.1) [seen]: port A7h "pause key control", new on the turbo R: enables or
  disables stopping a program with the pause key, apparently so a stop cannot break a disk write; no
  bit layout on these pages.
- PDF 36 (Table 1.3) [seen]: BASIC's new CALL PAUSE statement.

### The cartridge slots' signals and timing (V9990 board, OPL4 cartridge)
- Not covered: the contents have no pinout, bus-signal or bus-timing section.
- PDF 22 [seen]: the cartridge slots are unchanged from earlier MSX.
- PDF 31, 36 [seen]: an R800 access to an external slot costs 3 waits.
- PDF 23 [seen]: only the V9958 gets the S1990's automatic wait; other peripheral chips do not, so R800
  code must space its I/O to them itself (applies to a V9990 board or an OPL4 cartridge).
- PDF 25 (Table 1.1) [seen]: 00h-3Fh home-made hardware, 40h-7Bh maker options (60h-6Fh falls inside);
  88h-8Bh (external VDP) and C0h-C1h (MSX-Audio) removed from the turbo R's specification; C4h-C7h
  not listed.
