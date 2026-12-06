# Yamaha YMF278B (OPL4) Application Manual: where it is, and its index

- **The document:** Yamaha, "YMF278B (OPL4) Application Manual: FM + Wave Table Synthesizer", catalog No.
  LSI-6MF2782, March 1994. A scan in English, 71 PDF pages. It is the user's copy (2026-12-06).
- **Where it is:** reference/YMF278B-OPL4-Application-Manual/YMF278B_OPL4_Application_Manual.pdf, SHA-256
  17d09d70a0cc9b94ca63380073daf5581e2c459835cfce3cb255e2d2b861a825.
  - reference/ is git-ignored. Never commit the manual, nor more of its text than a short quote.
  - It cannot be fetched: if it is missing, ask the user for the file.
- **Searching it:** manual.txt, beside the PDF, holds the OCR of every page.
  - `make reference` builds it when the PDF is there (`swift tools/pdf_text.swift <pdf> > manual.txt`).
  - Each page starts with "=== page N (ocr)", where N is the PDF's page.
  - The OCR misreads some figures and tables. Check a value on the page's picture: the Read tool opens the PDF, up to
    20 pages a call (`pages: "12"`).
- **Page numbers:** the PDF's page is the printed page + 3.
- **Beside it:** Yamaha's YMF278B datasheet (20 scanned pages, map.grauw.nl). Its OCR is in
  build/archive/rh1/ocr/ymf278b.txt (step RH1).
- **What it is not:** openMSX's OPL4 (src/sound/YMF278*.cc) is an emulator. It is no proof of what the real chip does.

## Contents

| Section | Printed page | PDF page |
|---|---|---|
| Overview, features | 1 | 4 |
| Block diagram | 2 | 5 |
| Pin layout | 3 | 6 |
| Description of pin functions | 4 | 7-9 |
| CPU interface: the address and data write modes | 7 | 10-11 |
| Status register: BUSY, LD | 9 | 12-13 |
| Overview of wave table synthesis | 11 | 14 |
| The wave table synthesis and mixing registers: the map | 12 | 15 |
| Channel: the 24 slots | 13 | 16 |
| Registers (wave table synthesizer) | 14 | 17-24 |
| Envelope | 22 | 25 |
| How to calculate the actual rate | 23 | 26 |
| Relation between rate value and actual time | 24 | 27-28 |
| External memory data format | 26 | 29 |
| Header part: the wave's header, its loop and end | 27 | 30-31 |
| Connection to external memory | 29 | 32 |
| External memory chip select signals | 30 | 33-35 |
| Overview of FM synthesizer | 33 | 36-37 |
| Register table for FM synthesis | 35 | 38 |
| Register setting | 36 | 39-43 |
| Registers (FM) | 41 | 44-56 |
| Envelope graph (FM) | 54 | 57 |
| Rate value and actual time table | 55 | 58-59 |
| Input clock | 57 | 60 |
| Connection to D/A converter and effect processor | 58 | 61 |
| DAC output circuit example | 59 | 62 |
| Audio output interface; output timing | 60 | 63 |
| Electrical characteristics: the write cycle and the memory's timing | 61 | 64-69 |
| External dimensions | | 70 |

## Rules for programmers (OR1, 2026-12-06)
Each rule with its PDF page and at most a short quote. "Clocks" are master clocks: 33.8688 MHz, 29.5 ns each.
- **The start.**
  - /IC clears the registers, except C0h-C8h's CHA and CHB (p. 38).
  - NEW and NEW2 (105h) are 0 after reset: "when used as OPL4, set both the NEW and NEW2" (p. 45).
  - The wave part's test registers 00h-01h: "All the bits should be set left at "0" for normal operation" (p. 17).
- **The waits** (p. 11).
  - After an address write, 56 clocks (FM) or 88 (PCM, MIX) before writing or reading data.
  - After a data write, "56 master clock cycles (for FM) or 88 cycles (for PCM) are needed before the next address or
    data write cycle".
  - The memory's address and data registers have their own times (p. 19).
- **BUSY** (p. 12).
  - It is valid only after NEW2 = 1; before that it reads 0.
  - "Confirm that the BUSY flag is "0" before accessing a register."
  - "When the BUSY flag is "1", do not execute a write or read operation".
- **LD** (p. 13).
  - It is valid only after NEW2; it stays 1 while a header loads, about 300 us.
  - The status after initialisation reads 06h on an OPL2, 00h on an OPL3.
  - On the YMF278B, the first read after NEW2 = 1 gives 02h, once.
- **Memory access** (p. 17).
  - 02h bit 0 = 1 lets the CPU read and write the external memory: "All the channels can not generate the sound in
    this mode".
  - Bit 1 is the memory type: 0 ROM only, 1 SRAM plus ROM (the chip selects: pp. 33-35).
  - Bits 4-2 place tones 384-511's headers: 100 = from the 16-Mbit area, 200000h (pp. 17-18).
- **The memory's address and data** (p. 19).
  - "Always set the addresses sequentially from the highest-order address". The address is complete when 05h is
    written, and it goes up by one at each data access.
  - 28 clocks before the next data write; 38 before the next data read.
- **The header** (pp. 29-31).
  - 12 bytes a tone: data bits (00 = 8-bit), start, loop, end, then LFO/VIB, AR/D1R, DL/D2R, RC/RR, AM.
  - The end is the count of data less one, inverted.
  - "A loop address and end address must be specified for all the sounds" (p. 31).
- **The wave number** (p. 19).
  - Write N8 (20h bit 0) before N0-N7 (08h): the 08h write starts the header's load, about 300 us.
  - "Do not access the wave table number, LFO, VIB, AR, D1R, DL, D2R, rate correction, RR, or AM register of that
    channel while a Wave Table header is being loaded". The other channels may be accessed.
- **Pitch** (p. 20). FN 0 with octave 1 plays at 44.1 kHz. "Do not set -8 at octave".
- **Level** (p. 21).
  - With level direct = 1, TL takes effect at once.
  - With 0 it is interpolated: 78.2 ms from the minimum to the maximum, 156.4 ms back.
- **Key on, key off, damp** (pp. 21-22).
  - 68h-7Fh: bit 7 key on, bit 6 DAMP (a forced decay: -96 dB in about 10.9 ms), bit 5 LFO reset, bit 4 CH (the
    output), bits 3-0 the panpot.
  - Pseudo-reverb is off during damping.
- **The mix** (pp. 22, 24, 63).
  - DO2 carries the FM channels with CHA/CHB set in C0h-C8h, plus the wave slots with CH = 0, mixed at F8h (FM) and
    F9h (PCM).
  - After reset, F8h gives -9 dB and F9h 0 dB.
  - DO0 is FM only (CHC/CHD); DO1 is wave only (CH = 1).
