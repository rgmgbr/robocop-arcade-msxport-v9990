# OPL4 support: the study and the probe (S0, 2026-11-30)

The user (2026-11-30): "vamos incluir o suporte ao OPL4". With an OPL4 cartridge (MoonSound or compatible)
found at power-on, the arcade's YM3812 music plays on the OPL4's FM and its OKI samples on its wavetable;
without one, the sound is v1.0.0's. It is optional, never a requirement (CLAUDE.md, docs/V9990_PLAN.md
"OPL4"). This study answers how, measured; S1 implements it.

Marks: **V** measured or read in a named source; **I** inferred.

## The answers in short

- **The music:** replay the arcade's own YM3812 writes, captured once in MAME, as a stream of sequencer
  ticks (path a). Every write of every tune falls in a tick (V: 55,807 of 55,807), so a replay at the MSX
  frame loses no event. The OPL4's FM samples at 49,516 Hz against the arcade's 41,667 Hz: the
  F-numbers are scaled (within 2.04 cents, V) and the envelopes and LFOs run 18.8 % faster (I, from the
  clocks; the chip cannot slow them). In openMSX (the OPL3 cartridge's FM, the same core; the MoonSound
  could not load, below) 11.5 s of stage 1's tune against MAME: the octave bands 0.36 dB RMS apart, the
  10 ms frame levels within -0.87/+1.00 dB (quartiles), the pitch the same (V). Close, not bit-exact.
- **The samples:** the OKI's 18 phrases are 129,408 samples (17.08 s at 7,575.8 Hz): 126.4 KiB as 8-bit
  PCM, 189.6 KiB as 12-bit (the OKI's own resolution, exact), 252.8 KiB as 16-bit (V). The decoder here
  matches MAME's output (correlation 0.9999, V).
- **The YM2203:** the effects stay v1.0.0's SCC PCM (equal to MAME's at 7.85 kHz, V), or recorded samples
  on the wavetable when the RAM has room (512 KiB or more); the tunes' FM voices go to OPL3 four-operator
  voices fitted by ear and pitch, or stay on v1.0.0's PSG (I).
- **The sample RAM:** 128 KiB (the MoonSound's base) holds the OKI's phrases at 8 bits and nothing else;
  256 KiB or more holds them at 12 bits (exact); openMSX's moonsound.xml has 640 KiB (V).
- **The blocker:** openMSX's MoonSound and DalSoRi R2 need Yamaha's YRW801 wave ROM (2 MiB), which is not
  installed here (V). The wavetable cannot be tested until the user supplies their own copy.
- **S1:** 6-9 days in 5 steps (section 8).

## 1. The arcade's chips at work (V: MAME 0.289, `make opl4cap`)

tools/opl4/mameopl.lua blocks the 68000's commands and sends each command alone after $01 and 0.5 s of
silence: every tune $31-$3D, every effect $05-$30 and every OKI command $3E-$4F. Each write to the
YM2203 ($0800/$0801), the YM3812 ($1000/$1001) and the OKI ($3800) is logged with MAME's time, its IRQ
(the driver's handler re-arms the YM3812's timer 1 first: register 4 = $80) and whether that IRQ's tempo
accumulator carried (a sequencer tick). 676 s emulated, 1.9 million lines, MAME's output to a 44.1 kHz
WAV. `tools/opl4/opl4cap.py stats` gives the table below (build/opl4/stats.txt).

| Command | Chips (writes) | Writes/s (busiest second) | In tick IRQs | Notes |
|---|---|---|---|---|
| $31 attract | OPL 1967, OPN 125 | 70 (211) | 100 % | OPN FM channel 1, 9 key-ons; intro 7 + loop 768 ticks |
| $32 intro story | OPL 437, OPN 504 | 79 (199) | 100 % | OPN FM 0-1, 109 key-ons; no loop |
| $33 stage 1 | OPL 8554 | 107 (243) | 100 % | intro 1403 + loop 2496 ticks |
| $34 (no site in the game) | OPL 1049 | 70 (173) | 100 % | no loop in 15 s |
| $35 stage 2 | OPL 12810 | 128 (213) | 100 % | intro 6 + loop 3432 ticks |
| $36 | OPL 750, OPN 1244 | 133 (321) | 100 % | OPN FM 0-2, 120 key-ons |
| $37 stage 7 | OPL 11707 | 117 (245) | 100 % | no loop in 100 s (a longer capture in S1) |
| $38 ED-209 | OPL 2353 | 118 (216) | 100 % | intro 6 + loop 624 ticks |
| $39 stage 7 (2) | OPL 7895 | 113 (232) | 100 % | no loop in 70 s (a longer capture in S1) |
| $3A bonus | OPL 4595 | 153 (237) | 100 % | |
| $3B clear jingle | OPL 652 | 123 (172) | 100 % | 5.3 s |
| $3C continue | OPL 238, OPN 139 | 105 (256) | 100 % | OPN FM 0, 21 key-ons |
| $3D | OPL 371, OPN 449 | 82 (232) | 100 % | OPN FM 0-1, 95 key-ons |
| $05-$30 effects | OPN only | 27-433 | 85 of 1,600 writes | per IRQ: pitch sweeps (e.g. $09: 78 F-number writes in 83 IRQs, 0.66 s) |
| $3E-$4F voices | OKI only (3 bytes) | | | phrase = command - $3E (table below) |

- **Which chip plays what:** the tunes are the YM3812's (all 13), with the YM2203's FM in $31, $32, $36,
  $3C and $3D; no tune writes the SSG or the OKI. The effects are the YM2203's (FM 0-2 and the SSG: $07,
  $08, $11, $14, $2B write the SSG). The voices are the OKI's. $15, $17, $1D-$1F, $22, $2A and $2C are a
  single key-off write each.
- **How fine:** every music write is a tick's (55,807 of 55,807 writes of the YM3812 and the YM2203); the
  vibrato and tremolo are the YM3812's own LFO (AM/VIB bits set in 4-280 writes a tune), not writes. The
  effects are timed per IRQ (85 of 1,600 writes in tick IRQs): their sweeps update every few IRQs, about
  120 Hz.
- **The tick:** stage 1's is 17.521 ms (4,560 ticks in 79.89 s), 1.0499 MSX frames at 60 Hz. The most
  writes in one IRQ: 102-164 (a tune's first tick: its patches).
- **The YM3812's registers in the tunes:** 20-35, 40-55, 60-75, 80-95, A0-A8, B0-B8, C0-C8. Never E0-F5
  (waveform select) nor BD (rhythm) in a tune; register 1 is 0 (the driver's reset,
  docs/ARCADE_ANALYSIS.md).
- **So a replay per MSX frame is exact in content:** each tick's writes at the frame where the tick falls
  (delays 0-16.7 ms, mean 8.4 ms; the arcade's tempo), or a tick a frame (v1.0.0's rule at 60 Hz: no
  delay, 5.0 % fast). The effects' sweeps would step at 60 Hz instead of about 120 Hz (I: why the
  effects are not replayed as register streams, section 4).

## 2. The OPL4 (YMF278B)

Sources (V): openMSX 22.0's source (github.com/openMSX/openMSX, tag RELEASE_22_0: src/sound/YMF278B.cc,
YMF278.cc, YMF262.cc, MSXMoonSound.cc), its installed share/extensions (moonsound.xml,
Jun_Soft_DalSoRi_R2.xml, OPL3Cartridge_Moonsound_compatible.xml) and the openMSX session's `iomap`.
Yamaha's datasheet is cited through openMSX's comments (its waits); its own text was not read here.

- **The FM against the YM3812.** The OPL4's FM is the YMF262 (OPL3) core, run at 33.8688 MHz / 684 =
  49,516 Hz (openMSX `calcInputRate`; an OPL3 cartridge at 14.31818 MHz / 288 = 49,716 Hz). The arcade's
  YM3812 runs at 3 MHz / 72 = 41,667 Hz (MAME's -listxml: 3,000,000 Hz). Same operators, sine table,
  algorithms and feedback, but:
  - the pitch: an F-number gives 1.1884 times the arcade's pitch: the stream's F-numbers x 0.84148
    (OPL4) or x 0.83810 (OPL3), block kept: over the 12,100 key-ons of all tunes the rounding is at most
    2.04 cents (median 0.75) (V, `opl4cap.py`);
  - the envelopes and the LFO count samples: attack, decay and release times x 0.84, the AM and vibrato
    LFOs x 1.19 faster (I, from the clocks). A rate's steps are quarter-octaves (x 1.189), nearly this
    ratio, but only the key-scale offset could take one off, and only for some notes: no general fix;
  - the OPL3's own differences (openMSX's YMF262 notes): waveform select always enabled (the arcade
    writes no E0-F5: no effect), envelope rates 15,x take no time, operator 1 in sync with operator 2
    (on the OPL2 one sample later), no CSM;
  - in OPL3 mode (register 105h bit 0, NEW) C0-C8 need bits 4-5 (outputs A and B) or the channel is
    silent; with NEW = 0 the FM stays in OPL2 mode (outputs always on, bank 1 closed but for 105h).
- **The ports** (moonsound.xml, `iomap`): FM bank 0 at C4h (register select; read: the status) and C5h
  (data), bank 1 at C6h/C7h; the wave part at 7Eh (register select) and 7Fh (data). On the FS-A1GT 7Eh-7Fh
  are free (MSX-MUSIC is at 7Ch-7Dh); the GFX9000 is at 60h-6Fh.
- **The status and the waits** (YMF278B.cc, its constants "the number given in the datasheet" and tests
  on real chips): the status (C4h) bit 0 BUSY, bit 1 LD (a tone's header loading). After an FM register
  select or write 56 master cycles (1.65 us); a wave register select or write 88 (2.60 us); a memory write
  28 (0.83 us), a read 38 (1.12 us); a header's load 10,000 (295 us; the datasheet says about 300 us). An
  MSX never sees BUSY on memory writes (its bus is slower). The wave ports ignore writes while NEW2
  (105h bit 1) is 0. Wave register 2 reads 001 in bits 7-5: the OPL4's ID (detection).
- **The wavetable** (YMF278.cc): 24 slots at 44.1 kHz (33.8688 MHz / 768); samples of 8 bits, 12 bits
  (two in three bytes: byte 0 the first's bits 11-4, byte 1 the second's bits 3-0 in its high nibble and
  the first's in its low, byte 2 the second's 11-4) or 16 bits (big-endian); a 4 MiB address space. Tones 0-383 have their
  12-byte headers in the ROM at 0, tones 384-511 at register 2's base x 512 KiB (4: 200000h, the RAM's
  start). A header: the format and a 22-bit start, the loop and the end (16 bits, the end stored negated:
  a tone is at most 65,536 samples), then LFO/VIB, AR/D1R, DL/D2R, RC/RR, AM. Pitch: 44,100 Hz x 2^(OCT-1) x
  (1024 + FN) / 1024 (S1c, V in openMSX: its calcStep; the study had 2^OCT, an octave high).
- **The memory** (MSXMoonSound.cc): the YRW801 ROM (2 MiB, Yamaha's General MIDI samples) at 000000h,
  the RAM from 200000h: 128 KiB (one chip), 256, 512, 640 (512 + 128), 1024 or 2048 KiB. openMSX's
  default is 512 KiB, moonsound.xml sets 640 KiB.
- **Loading samples:** register 2 bit 0 on (memory access), registers 3-5 the address, then register 6
  written byte after byte (the address increments). In openMSX the R800's OTIR to 7Fh takes 3.17 us a
  byte (the probe: 4,352 bytes in 3,526 E6h counts, 13.8 ms; V for openMSX's timing, I for a real turbo
  R): 126.4 KiB in 0.41 s, 189.6 KiB in 0.62 s, 640 KiB in 2.1 s. The datasheet's 0.83 us is under that.

## 3. The music's path

**(a) The arcade's register writes replayed (recommended).**
- The stream: per tick, a count and its register-value pairs (the YM2203's marked), a byte for a run of
  empty ticks; intro plus one loop. All 13 tunes as captured (V): 112,229 bytes raw, 20,926 deflated,
  19,296 lzma ($31 2,760; $33 16,693; $35 17,013; $37 27,810 for its first 100 s; the table's others
  1-18 KB raw). $37 and $39 need longer captures for their loops (I: some 20-40 KB raw more). Against the edition's 2 MiB ROM: about 14-20 banks of 8 KiB raw, or 3-4 compressed with an
  unpacker (I).
- The notes, patches and levels are the arcade's by construction (as v1.0.0's conversion is); the
  F-numbers are scaled for the chip found (the OPL4's or an OPL3's factor, a table or the R800's MULUW at
  play time).
- The player at the VBL: the ticks due by the frame's time through an accumulator (the arcade's tempo,
  as v1.0.0 does at 50 Hz; delays 0-16.7 ms) or a tick a frame (v1.0.0's 60 Hz rule). The cost: the
  probe's writes take about 15 us each on the R800 in openMSX with BUSY polled (its opening state, about
  200 writes, 3.1 ms): the
  busiest second's 321 writes 4.8 ms, the busiest tick's 164 writes 2.5 ms (I for a real turbo R).
- **Measured** (the probe, section 6): the same notes and spectrum as MAME's; the differences are the FM
  clock's (envelopes) and, on the 60 Hz grid, the delays.

**(b) The 6502 driver ported to the R800.** The sound CPU's 32 KiB program (ep03-3) translated by hand
or interpreted, its 846 Hz timer IRQ replaced. It gains nothing for the music (every write is a tick's,
and the FM clock's difference stays), it would not drive the YM2203's effects on the OPL4 either (another
chip), and it costs weeks (I). Not recommended.

**The commands' path (v1.0.0's, docs/SOUND_PLAN.md, msx/sound.asm's header):** the game asks through
mus_q (a tune, MQ_FADE, MQ_STOP) and sfx (a ring of 8 commands read at the VBL). With an OPL4 found at
power-on, snd_tick hands mus_q to the OPL4 player (the fade by adding attenuation to the carriers' TL,
the arcade's 15 steps; the FM mix register F8h has only 3 dB steps), the OKI commands $3E-$4F to the
wavetable (four slots for the OKI's four voices, the arcade's stop byte kept: a playing voice goes on)
and the YM2203 commands to their path (section 4). Without one, all as v1.0.0.

## 4. The YM2203's parts

| Option | Pitch | Timbre | Cost |
|---|---|---|---|
| OPL3 four-operator voices (bank 1, register 104h: three 4-op channels for the OPN's three) | exact (F-number conversion) | approximate: 4 connections against the OPN's 8 algorithms, no detune, no D2R or SSG-EG, no channel-3 special mode (the metallic effects); 8 waveforms to fit with | a fit per patch with previews; the effects' 120 Hz sweeps at 60 Hz (I) |
| Recorded samples on the wavetable (MAME's output, v1.0.0's method) | exact | exact (any rate to 44.1 kHz, several at once) | RAM: v1.0.0's 36 sounds (voices included) last 39.8 s: up to 312 KB at 7.85 kHz 8-bit (I) |
| v1.0.0's (effects as SCC PCM; the tunes' FM voices as PSG squares) | exact (effects); exact (voices) | effects equal to MAME's at 7.85 kHz 8-bit (V, docs/SOUND_PLAN.md); voices as squares | none: done |

Recommended (I): the effects on v1.0.0's SCC path with 128 KiB, on the wavetable with 512 KiB or more;
the tunes' FM voices ($31, $32, $36, $3C, $3D: 9-120 key-ons each) as OPL3 four-operator voices fitted
by pitch track and previews (MEMORY: "Judge synth sounds by pitch"), v1.0.0's PSG kept if the user
prefers. The YM2203's SSG stays on the PSG, as in v1.0.0.

## 5. The samples (V: the OKI ROM ep02 in the set, MAME's clock)

| Phrase (command) | ADPCM bytes | Samples | Seconds |
|---|---|---|---|
| 0 ($3E) | 2,240 | 4,480 | 0.591 |
| 1 ($3F) | 1,024 | 2,048 | 0.270 |
| 2 ($40) | 2,560 | 5,120 | 0.676 |
| 3 ($41) | 13,888 | 27,776 | 3.666 |
| 4 ($42) | 3,072 | 6,144 | 0.811 |
| 5 ($43) | 3,136 | 6,272 | 0.828 |
| 6 ($44) | 4,224 | 8,448 | 1.115 |
| 7 ($45) | 2,368 | 4,736 | 0.625 |
| 8 ($46) | 3,136 | 6,272 | 0.828 |
| 9 ($47) | 3,456 | 6,912 | 0.912 |
| 10 ($48) | 1,024 | 2,048 | 0.270 |
| 11 ($49) | 1,536 | 3,072 | 0.406 |
| 12 ($4A) | 4,096 | 8,192 | 1.081 |
| 13 ($4B) | 2,048 | 4,096 | 0.541 |
| 14 ($4C) | 5,376 | 10,752 | 1.419 |
| 15 ($4D) | 4,736 | 9,472 | 1.250 |
| 16 ($4E) | 4,224 | 8,448 | 1.115 |
| 17 ($4F) | 2,560 | 5,120 | 0.676 |
| all | 64,704 | 129,408 | 17.08 |

- The OKI runs at 1 MHz / 132 = 7,575.8 Hz (MAME's -listxml: 1,000,000 Hz, pin 7 high). On the wavetable
  OCT -2, FN 383: 7,574.4 Hz (-0.3 cents). The longest phrase (27,776 samples) fits a tone's 65,536.
- The ADPCM decodes to 12-bit samples (tools/opl4/opl4cap.py `oki_decode`, MAME's algorithm): phrase 10
  against MAME's output of $48 correlates 0.9999 (V). As PCM: 8-bit 129,408 B (126.4 KiB), 12-bit 194,112 B
  (189.6 KiB, exact), 16-bit 258,816 B (252.8 KiB).
- Against the RAM: 128 KiB holds all 18 at 8 bits (126.6 KiB with their headers, 1.4 KiB left); 256 KiB
  holds them at 12 bits; 512 KiB or more leaves room for the YM2203's samples. The RAM's size is found at
  power-on (a write and read-back per 128 KiB block, with openMSX's mirrors in mind).
- Loading once at power-on: 0.41 s (8-bit) or 0.62 s (12-bit) at openMSX's 3.17 us a byte. Per round
  is possible (each round's phrases) but not needed when they fit.

## 6. The probe in openMSX (V: openMSX 22.0, the MCP's isolated home, 2026-11-30)

- **The OPL4 extensions do not load here:** `ext moonsound` and `ext Jun_Soft_DalSoRi_R2` on the FS-A1GT
  answer "Couldn't find ROM file for "Sunrise MoonSound wave ROM" yrw801.rom (sha1:
  32760893ce06dbe3930627755ba065cc3d8ec6ca)". openMSX's YMF278 requires the 2 MiB YRW801 (YMF278.cc); it
  is not on this Mac (searched). It is Yamaha's ROM: the user's own copy only, never downloaded.
- **The FM probed instead** with the installed `OPL3Cartridge_Moonsound_compatible` (Luciano Sturaro,
  2004: a YMF262 at the MoonSound's FM ports C4h-C7h): machine `Panasonic_FS-A1GT`, `ext gfx9000`, that
  extension, the probe in slot 1 (`carta probe.rom -romtype Page12`). `slotmap`: the GFX9000 and the OPL3
  cartridge take no slot (I/O only). `iomap`: 60-6F GFX9000, 7C-7D MSX Music, C4-C7 OPL3 Cartridge, E6-E7
  Turbo-R timer; 7E-7F free.
- **The probe** (msx/opl4/probe.asm, `make opl4probe`, 32 KiB, 20,823 bytes used): finds the FM (C4h not
  FFh), sets 105h = 3 (NEW, NEW2), reads wave register 2 for the OPL4's ID, then plays tune $33's first
  12 s (tools/opl4/opl4cap.py `probe`: the YM3812's state at the command, then its writes, F-numbers
  scaled for the chip found, C0-C8 with outputs A-B, E0-F5 at 0) twice on the turbo R's E6h timer: as
  timed in the arcade (4,887 bytes) and each IRQ's writes at the next 60 Hz frame (3,090 bytes); on an
  OPL4 it loads OKI phrase 10 as 16-bit PCM after tone 384's header at 200000h and plays it (OCT -3,
  FN 383, LD waited for), else it times the same OTIR to 7Fh. Results at C000h: ID 1 (FM without the
  wave part), register 2 read FFh, the CPU R800 (ROM mode), the worst lateness 3.1 ms (the opening state's
  writes, about 200), the OTIR 3.17 us a byte.
- **Recorded** (`record start -audioonly`, the other sound devices at volume 0, throttle off) and
  compared with MAME's output from the same first write (`opl4cap.py cmp`, build/opl4/cmp.txt, 11.5 s):

| Against MAME's $33 | Octave bands (RMS) | 10 ms levels: median, quartiles | Dominant pitch: median, frames within 30 cents | Envelopes' correlation |
|---|---|---|---|---|
| the arcade's timing | 0.36 dB | +0.11, -0.87/+1.00 dB | 0.0 cents, 60.6 % | 0.529 |
| the 60 Hz grid | 0.74 dB | +0.01, -1.09/+1.02 dB | 59.7 cents, 50.0 % | 0.343 |
| (the grid against the arcade timing, both openMSX) | 0.57 dB | -0.03, -0.77/+0.71 dB | 0.0 cents, 54.9 % | 0.589 |
| (MAME against itself: the metrics' ceiling) | 0.00 dB | 0.00, -0.04/+0.04 dB | 0.0 cents, 100 % | 0.999 |

  The spectrum and the levels agree closely; where the dominant partial differs (40 % of frames) two
  voices change places as the faster envelopes (19 % on this OPL3, 18.8 % on an OPL4) shorten the
  notes, not a wrong pitch (the F-numbers are within 2.3 cents). The grid's delays lower the envelopes'
  correlation further. A listening check by the user belongs to S1's previews (build/opl4/probe/opl3fm.wav
  holds both runs: the arcade's timing from 4.92 s, the grid from 17.9 s).
- **Not probed:** the wavetable (no YRW801), a real OPL4's FM clock (openMSX's OPL3 cartridge runs at
  49,716 Hz; the probe uses the OPL4's factor when it finds one).

## 7. The hardware (I: the makers' own pages were not found)

- **MoonSound** (Sunrise, 1995; openMSX's moonsound.xml): YMF278B, the YRW801 ROM, 128 KiB RAM in the
  first version; later versions two sockets (up to 1 MiB; Wikipedia's "Moonsound", the MSX FAQ's
  opl4.html: secondary sources). Sunrise is gone; no maker's page.
- **DalSoRi R2** (Jun Soft, 2017; openMSX's Jun_Soft_DalSoRi_R2.xml: "Yamaha OPL4 sound cartridge with 4MB
  sample RAM", FM ports enabled by software, a flash ROM in a slot). Its maker's page was not found.
- **WOZBLASTER** (an OPL4 cartridge; "Wozblaster Reloaded", open hardware by Cristiano Goncalves on
  PCBWay's project pages). Not checked further.
- **FM-only cartridges** at the MoonSound's FM ports (the OPL3 cartridge): the tunes could play on their
  FM, the samples staying v1.0.0's (an option for S1: the detection tells the two apart).
- **On a turbo R with a V9990 board:** the game's cartridge and the GFX9000 take both slots, so the OPL4
  cartridge needs a slot expander. A MoonSound is I/O only, so any subslot serves (openMSX: no slot in
  its config); a DalSoRi R2 also has a slot of its own (its flash). The expander must pass the I/O
  signals and the power (I; real hardware is outside the project's tests).
- **README (Requirements), proposed:** "Optional: an OPL4 sound cartridge (MoonSound or compatible:
  YMF278B at I/O ports C4h-C7h and 7Eh-7Fh, 128 KiB of sample RAM or more): the arcade's music on its FM
  and its voices on its wavetable. With the GFX9000 and this cartridge in the turbo R's two slots it needs
  a slot expander. Tested in openMSX only (its moonsound extension needs Yamaha's YRW801 ROM)."

## 8. S1: steps, days, risks (I)

| Step | Work | Days |
|---|---|---|
| S1a | Longer captures ($37, $39 loops; the fades $C0-$DF); tools/opl4: each tune's tick stream, the F-number tables for the OPL4 and an OPL3; into the ROM | 1 |
| S1b | Power-on detection (C4h, 105h, wave register 2's ID, the RAM's size); the player at the VBL (tick accumulator, fade by TL, stop); mus_q handed over; v1.0.0's path untouched without an OPL4 | 1.5 |
| S1c | The OKI phrases (8-bit for 128 KiB, 12-bit for 256 KiB or more), their load at power-on, four slots with the arcade's stop byte, sfx handed over | 1.5 |
| S1d | The YM2203: effects on the SCC or as wavetable samples by RAM size; the tunes' FM voices as OPL3 4-op voices with previews | 2-3 |
| S1e | Tests: recordings against MAME per tune and per phrase (`opl4cap.py cmp`), the probe's checks in the product ROM, a candidate for the user | 1-2 |

Risks:
- **The wavetable cannot be tested in openMSX** without the YRW801 ROM: S1c-S1e's sample work needs the
  user's own copy in openMSX's systemroms (the user's decision; never downloaded). Until then only the FM
  can be verified (the OPL3 cartridge).
- **The FM's clock:** envelopes and LFOs 18.8 % faster than the arcade's on any OPL4: inherent; the user
  judges by ear.
- **RAM sizes vary:** 128 KiB forces 8-bit voices and no YM2203 samples; the design must work on each.
- **Real hardware is untested** (the project's rule): the datasheet's waits are followed (BUSY polled,
  LD waited for), the R800's I/O cost on hardware unknown (openMSX: about 15 us a register write).
- **The slot expander** on a turbo R with the GFX9000: documented, not tested.

## Files

- tools/opl4/mameopl.lua, `make opl4cap`: the capture (build/opl4/cap/opl.txt, opl.wav).
- tools/opl4/opl4cap.py: `stats` (build/opl4/stats.txt), `probe` (the probe's data), `cmp` (recordings
  against MAME: build/opl4/cmp.txt).
- msx/opl4/probe.asm, `make opl4probe`: build/opl4/probe/probe.rom (sha256 999aafd4...4271 for this run).
- No arcade data is committed: captures, streams and samples stay in build/.
