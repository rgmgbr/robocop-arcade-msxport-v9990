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
