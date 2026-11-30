# S1ab: the arcade's music on an OPL4's FM (2026-11-30, branch s1ab)

## Done
- **S1a, the data.** `make opl4tunes` (tools/opl4/mameopl.lua, now with `+cmd` chained commands): the 10 tunes the
  port asks for (mus_q 1-10) each alone and long enough for two loops ($37's loop: 6240 ticks; $39's: 2496), then $33
  faded as task_01 does. The fade, read from it: each $C0+2k rewrites operator 2's TL of all 9 channels at once with
  +2k (clamped at 63), and the driver adds it to every later operator-2 TL write.
  `make opl4music` (tools/opl4/opl4music.py): a stream a channel, each tick's writes but those that change nothing
  (and within a tick a register's last), references to earlier items (two levels), the F-number tables for the
  OPL4 (x 0.84148) and an OPL3 (x 0.83810). Its own check decodes the blob as the player does: every tick's register
  state equals the arcade's YM3812 over the intro and two loops of every tune (0 mismatches). No arcade data committed.
  - $33: 4565 ticks captured, tick 17.520 ms; intro 1402 + loop 2496 ticks; 7200 writes in MAME, 4233 kept; items 11851 B
  - $38: 1366 ticks captured, tick 17.553 ms; intro 5 + loop 624 ticks; 1408 writes in MAME, 650 kept; items 1984 B
  - $32: 324 ticks captured, tick 36.956 ms; no loop, 322 ticks; 434 writes in MAME, 335 kept; items 862 B
  - $3C: 216 ticks captured, tick 16.550 ms; no loop, 205 ticks; 236 writes in MAME, 172 kept; items 462 B
  - $31: 1839 ticks captured, tick 17.392 ms; intro 6 + loop 768 ticks; 973 writes in MAME, 638 kept; items 2148 B
  - $35: 6025 ticks captured, tick 16.588 ms; intro 5 + loop 3432 ticks; 7331 writes in MAME, 4165 kept; items 11961 B
  - $37: 14283 ticks captured, tick 17.502 ms; intro 2 + loop 6240 ticks; 12293 writes in MAME, 7130 kept; items 20389 B
  - $3A: 2694 ticks captured, tick 14.356 ms; no loop, 2694 ticks; 6466 writes in MAME, 4060 kept; items 11321 B
  - $39: 7241 ticks captured, tick 16.567 ms; intro 3 + loop 2496 ticks; 4584 writes in MAME, 2695 kept; items 7370 B
  - $3D: 1416 ticks captured, tick 21.163 ms; no loop, 1409 ticks; 1307 writes in MAME, 809 kept; items 2619 B
  - F-numbers: 30 (000h-3DDh); tokens 7381, references 4038
  - blob OPL: 25402 bytes (header 400)
- **Into the ROM** (tools/mkrom.py --opl): the linear blob into the room left (empty banks, then the effects' strips'
  slots left, then far banks' tails), each page read at A000h-B7FFh (the Pico+ rule, as the music's); the pages' table
  at the sound bank's 97C0h. OPL streams: 25402 bytes in 6 pages: bank 127 0000h-17FFh, bank 190 0000h-17FFh, bank 191 0000h-17FFh, bank 246 0800h-17FFh, bank 49 1300h-17FFh, bank 54 1000h-17FFh ROM budget: 256 of 256 banks hold data, 0 empty (the 2 MiB limit: docs/ROM_BUDGET.md)
- **S1b, the code** (msx/opl4/player.asm, included by msx/sound.asm into bank 3Fh; sound bank 5,921 bytes):
  - opl_init (from snd_init, every call; non-destructive): status not FFh, then timer 1's overflow (interrupts off
    meanwhile: the flag asserts the OPL's IRQ; a first ROM without the DI hung the game in openMSX), then 105h = 3 and
    wave register 2's ID; on an OPL4 the wave RAM's size (signatures from 200000h by 128 KiB, mirrors handled, the
    bytes put back). opl_on (msx/ram.inc SNDR+15): kind in bits 1-0, RAM blocks in bits 6-2. The FM: E0-F5 0, keys
    off, carriers at TL 3Fh; psg_mix = BFh for the effects.
  - opl_tick (one call site, x_snd_tick, when opl_on is nonzero): mus_q handed over; the tick accumulator (the tune's
    ticks a VBL x 4096, 60 or 50 Hz by RG9SAV as v1.0.0); 9 channel readers; the fade (v1.0.0's timing, +2 on the
    carriers a step, silence at the 15th); MQ_STOP silence. BUSY polled after every select and write.
  - State in mus_v (OPLR, 128 bytes): v1.0.0's tunes never start with an OPL. Guards: sound.asm ps_free and the PSG
    effect's voice marking skip mus_v when opl_on (they would write into it); far13.asm x_ending calls opl_res
    (carriers and keys written again) instead of v1.0.0's voice rewrite (labels xo1/xo2; tools/renderlint_known.txt
    gets `entry xo1`). msx/isr.asm untouched.
- `make rom` and `make test` pass (banklint, ramlint 0 new overlaps, renderlint).

## Checks (openMSX 22, FS-A1GT + gfx9000, product ROM, power-on, headless, lane a; tools/opl4/s1check.tcl)
- Detection: `ext moonsound`: opl_on 16h = OPL4, 5 blocks = 640 KiB (moonsound.xml's); OPL3 cartridge: opl_on 1;
  none: 0.
- Map 1's $33 (the game's own request after the start) and $38 (mus_q 2), 13 s each, the other devices muted,
  against MAME (`opl4cap.py cmp`, 11.5 s from the tune's first write):
```
moon $33: 11.5 s against MAME from 3.522 s; aligned by the level envelopes (20 ms), envelopes' correlation 0.294
   level: the recording +8.39 dB against MAME's (RMS); frame by frame (10 ms, both sounding) after the gain: median -0.04 dB, quartiles -0.99/+1.12 dB
   octave bands (each against MAME's, the median taken out): 64 -0.1, 128 -0.2, 256 +0.2, 512 +0.6, 1024 +0.6, 2048 -0.6, 4096 -0.5, 8192 +0.0, 16384 +0.5; RMS 0.45 dB
   dominant pitch (93 ms frames, 60 Hz-4 kHz): 46.7 % of 246 frames within 30 cents; median |diff| 291.3 cents; MAME's dominant among the recording's 5 strongest peaks (30 cents): 51.2 %
moon $38: 11.5 s against MAME from 84.038 s; aligned by the level envelopes (10 ms), envelopes' correlation 0.819
   level: the recording +8.26 dB against MAME's (RMS); frame by frame (10 ms, both sounding) after the gain: median +0.14 dB, quartiles -1.42/+1.49 dB
   octave bands (each against MAME's, the median taken out): 64 -0.4, 128 +0.2, 256 +0.8, 512 +0.1, 1024 +0.8, 2048 -0.8, 4096 -0.0, 8192 +0.0, 16384 -0.5; RMS 0.52 dB
   dominant pitch (93 ms frames, 60 Hz-4 kHz): 59.8 % of 224 frames within 30 cents; median |diff| 0.0 cents; MAME's dominant among the recording's 5 strongest peaks (30 cents): 21.4 %
opl3 $33: 11.5 s against MAME from 3.522 s; aligned by the level envelopes (20 ms), envelopes' correlation 0.296
   level: the recording +5.41 dB against MAME's (RMS); frame by frame (10 ms, both sounding) after the gain: median +0.03 dB, quartiles -1.06/+1.10 dB
   octave bands (each against MAME's, the median taken out): 64 -0.1, 128 -0.2, 256 +0.3, 512 +0.8, 1024 +0.6, 2048 -0.6, 4096 -0.2, 8192 +0.0, 16384 +0.5; RMS 0.46 dB
   dominant pitch (93 ms frames, 60 Hz-4 kHz): 47.6 % of 246 frames within 30 cents; median |diff| 157.8 cents; MAME's dominant among the recording's 5 strongest peaks (30 cents): 52.8 %
opl3 $38: 11.5 s against MAME from 84.038 s; aligned by the level envelopes (10 ms), envelopes' correlation 0.824
   level: the recording +5.26 dB against MAME's (RMS); frame by frame (10 ms, both sounding) after the gain: median +0.12 dB, quartiles -1.51/+1.52 dB
   octave bands (each against MAME's, the median taken out): 64 -0.4, 128 +0.2, 256 +0.8, 512 +0.0, 1024 +0.7, 2048 -0.1, 4096 -0.2, 8192 +0.0, 16384 -0.2; RMS 0.40 dB
   dominant pitch (93 ms frames, 60 Hz-4 kHz): 60.7 % of 224 frames within 30 cents; median |diff| 0.0 cents; MAME's dominant among the recording's 5 strongest peaks (30 cents): 21.9 %
```
  The bands and levels agree as in S0's probe; the dominant-partial metric is S0's voice-swap effect (faster
  envelopes on the OPL's clock, the 60 Hz grid); $38's dominant pitch median 0 cents. The absolute level is the
  recordings' (the metrics normalise it).
- v1.0.0's path: no OPL (FS-A1GT + gfx9000, power-on, space at 6/8/10/12 s, 30 s): v1.0.0's ROM 20956 PSG/SCC writes, S1ab's 20956; the same writes in the same order: yes; in the same frames: no (first difference at line 3954: ['818', 'io', '3744', '14'] / ['819', 'io', '3744', '14'])

## Open
- The tunes' YM2203 voices ($31, $32, $3C, $3D) are not played with an OPL (they were PSG squares in v1.0.0): S1d.
- The OKI samples (S1c): opl_on's RAM size is ready for it. The ROM is now full (256 of 256 banks hold data).
- A listening check by the user (build/s1ab/moon_33.wav, moon_38.wav, opl3_*.wav in the clone).
