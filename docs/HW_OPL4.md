# The OPL4 and the other sound chips: the standard (hs1, 2026-12-20)

What map 1 and the front do with the sound chips, and real machines have shown right, written down so that every other passage of the game does the same. The user's order
(2026-12-20): map 1 is the reference for ALL the other maps, the bonus stages included. Its twin for the picture is docs/HW_V9990.md.

**How to use it.** Read it before writing code that starts a passage (a round, a bonus round, a screen of its own), asks for a tune, or touches a sound chip. A new passage follows every rule here and goes into
the table of section 2 and into tests/test_hs1.py, which refuses a build whose passage does not. A way of driving a chip that is not here needs the maker's manual or the reference game behind it, in writing.

**What a rule rests on,** in this order: (1) what map 1 and the front did when real machines played them right; (2) Yamaha's documents, with the PDF's page (docs/OPL4_MANUAL_INDEX.md); (3) the OPL4 reference game's
practice (docs/V9990_PLAN.md OR1); (4) never openMSX: it forgives a missed wait, a write on a busy chip, a wrong order. Its runs show what the code writes and when, and catch regressions, no more.

**Seen on a real machine** (a turbo R with an OPL4; test ROMs with map 1 only, but 56):

| Test ROM | What it showed |
|---|---|
| 35 (and before) | the music lost at moments; its start-up trusted one answer of the chip |
| 36 (OR2) | BUSY before every access, the waits, the whole start-up at every snd_init: the accesses of today |
| 37 (PW1) | the detection in attempts, with its proof; 38 (MN1): every register that can be read stays right while the OPL4 is silent |
| **39 (LV1)** | **the music at the chip's own level: "the problem was solved". Map 1, the front, GAME OVER, the continue** |
| 56 | map 1 right, map 2 and the bonus round without a complaint; round 4 and the name entry after it without music, each right after the firmware's PAUSE hold (section 5) |

Test ROMs 40 to 44 (FX1: the phrases and the effects up by the music's rise) reached a real machine only as part of 56, whose map 1 has them.

## 1. The rules

"V" is the volume or level as written; times in openMSX unless a real chip is named. "Checked by" names what refuses a build or a run that breaks the rule;
hssil.py, hslev.py and hsphr.py print figures and refuse nothing: they are read by hand.

### A. Who touches the chip, and how

| # | Rule | Source | Where map 1 does it | Checked by |
|---|---|---|---|---|
| A1 | Only the driver writes the OPL4: msx/opl4/player.asm fm_w, wv_w; msx/opl4/okiload.asm okl_wr and the load's OUTI loop; msx/opl4/pwdet.asm pwf_w, the detection's (the test builds' monitor, pwmon.asm, selects a wave register too). No file outside msx/opl4 has its ports (C4h-C7h, 7Eh-7Fh; C0h-C3h for an OPL3) | (1) | all of them | test_hs1 Ports |
| A2 | BUSY (C4h bit 0) is read clear before every register select and before every data access, FM and wave part alike | p. 12; the reference game | fm_bz, okl_bz | hswire --check: a status read in each gap |
| A3 | After every access a fixed wait of at least 3.07 us (four DJNZ and the call), whatever BUSY said: over the chip's 1.65 us (FM, 56 clocks) and 2.60 us (wave, 88) | p. 11 | fm_dl, okl_dl | hswire --check: the shortest gaps |
| A4 | A poll has a deadline (26 counts of E6h, 100 us, for the FM and for the phrases in play; 103, 403 us, in the detection and the load). Past it op_fix is set: the fixed waits only, till the next start-up | none in the reference; ours, so that a dead chip never stops the game | fm_bz, okl_bz | hswire's state lines: op_fix 00 |
| A5 | LD (bit 1) is not waited for in play: a phrase writes its tone number, then its TL and its key on, no other header register | p. 19; the reference game | oki.asm ok_cmd | test_fx58 Phrase (each phrase's seven registers) |
| A6 | One register's select and data are never cut by another context's access of the same part: the FM from the music's tick alone (SND_RUN keeps a second tick out), the wave part's phrases with the interrupts off a register at a time (57 us) | (1), fx58; p. 7 (one address, then its data) | isr.asm snd_isr, oki.asm ok_ws | test_fx58 |
| A7 | The pace is the same in every passage, because the routine is: the driver runs from the cartridge's bank 3Fh. No copy in RAM, no faster writer | (1) | bank 3Fh at 8000h | hswire --check: the writes' addresses and gaps per passage |

The pace measured (test ROM 56, every passage from the power-on to the front again): select to data 22.9 us, FM data to the next select 41.9 us, wave data to the next select 33.0 us at the least (24.3 us in the
start-up), one status read in each gap, **the same figures in map 1, map 2, the bonus round, round 4 and the front**. A byte of the phrases' load 10.6 us.

### B. The start-up (msx/sound.asm x_snd_init, called as snd_init, 8003h in bank 3Fh)

| # | Rule | Source | Where | Checked by |
|---|---|---|---|---|
| B1 | **Every passage begins with the whole start-up, whatever came before it.** Nothing of the driver's state or of the chip's is trusted from the last passage | (1): map 1's two (START's and the round's own); the manual gives no other way to a known state than writing every register (p. 38: /IC clears them, and a cartridge has no /IC of its own) | x_front, fr_out, x_game_init, b9_go (section 2) | test_hs1 Ways; hswire --check |
| B2 | The order: the driver's RAM cleared; the OPL4 found (B3) and set (B4); its phrases looked for (D1); its keys off again; then the SCC's slot, the effects' routine and tables, the SCC's and the PSG's volumes 0 | (1) | x_snd_init | test_hs1 Startup: the 857 register writes, in order (tests/data/hs1_startup.txt); hswire --check: every start-up of a run |
| B3 | Found by three answers, in attempts (90 at the first start-up after a power-on, 3 later, 10 ms and the reset's work by hand between them): C4h is not FFh; 105h = 03h first, then BUSY and LD clear and wave register 02h's bits 7-5 = 001; timer 1 started and its overflow read (C0h) within 235 us, the interrupts off | pp. 12-13, 45; the reference game (C4h, 105h); probe 5B, test ROM 37 | pwdet.asm x_pw_det, pwd_prf | test_hs1 Startup (each wrong answer) |
| B4 | Every register of both parts, in the order of section 4: 105h and 104h; both banks' TL 3Fh, RR 15, keys off; the wave part's test registers 0, its 24 slots at TL 7Fh direct and keyed off with DAMP; 11-12 ms; wave 20h-F9h = 0, **F8h = 1Bh, F9h = 00h**, 02h = 10h; the FM's 20h-F5h = 0 but C0h-C8h = 30h; its test register, timers, 08h, BDh = 0 | pp. 17, 21-22, 38, 45; the reference's start-up | player.asm oi_set | test_hs1 Startup |
| B5 | It is called with the sound's bank at 8000h and from below B800h (an MSX Pico+ shows the SCC at B800h-BFFFh then), and the sprites' bank goes back to 8000h after it | (1): test41 | each caller | the callers' own `error` lines; test_hs1 Ways |
| B6 | Where the passage has its own effects' line routine (the front, the bonus round) pcm_front follows at once | (1): the front | x_front, b9_go | test_hs1 Ways |
| B7 | It takes its place in the black, before the passage's first picture: 95 ms (126 ms on the real chip: probe 5B), 1.75 s at the first one after a power-on, which loads the phrases (2.37 s on the real chip) | (1) | START's black; the round's set-up | the runs' marks (hswire) |
| B8 | No tune is asked for before it has ended; the first one comes 0.14 s (the attract) to 4.9 s (the bonus round) after it | (1) | st_tune at the shutter's end | hswire --check |

### C. The interrupts meanwhile

| # | Rule | Source | Where | Checked by |
|---|---|---|---|---|
| C1 | During a start-up no routine of the game's own runs. The detection keeps the interrupts off; around the rest they are off (the front, the bonus round) or lead to the neutral routine (a round's set-up: hr1's, msx/equ.inc NIM_TAB) | (1); hr1 | x_pw_det; nim_on | test_hr1 |
| C2 | **The firmware's interrupt routine never runs after the power-on's message.** While the PAUSE key's flip-flop is set it writes 1 to A5h (the machine's own sound off) and stands still: every silence of test ROM 56 followed such a hold (section 5) | the firmware, read; the Technical Hand Book's Table 1.4 (A5h bit 1, MUTE) | nim_on; fr_out | test_hr1; tools/v9k/hr1/pause.tcl |
| C3 | The music's tick (snd_isr) runs once a VBL with the interrupts on, never inside itself: a second one is counted in SND_RUN and run after the first. Amid the V9990's blank work it waits for that work's end (V9_BUSY) | (1), SR1, RH2 | isr.asm snd_isr, iv_clock | the state lines |
| C4 | The program writes none of the turbo R's A4h, A5h, A7h: the firmware leaves A5h 3 (the sound on) | (1) | - | the wire of hr1 |
| C5 | The effects' line interrupt (the SCC's samples: R#19 of the turbo R's own V9958) is set the same on every map: the same lines (C6), no write more. Until test ROM 59 rounds 2, 4 and 5 parked R#19 on line 244 after the split and set the split's line again at each blank, as the MSX2 edition must for a play field that R#23 scrolls; in this edition R#23 stays 0 on every map | (1) | sound.asm pv_x, xpp2 | test_eq1s Sound |
| C6 | **An effect's ring never runs dry, whatever the two video chips do to each other** (HW61, 2026-12-22). The samples lie in the 32 bytes of the SCC's channel 2, which plays on by itself, one every two lines: 62 lines are all the reserve there is. (a) Every refill counts the samples due by the turbo R's own timer (E6h, E7h), not by the line it was meant for, and fills the whole ring: one that comes late makes up for it, and after a wait longer than the ring the effect goes on in step. Position 0 and the clock's first reading are one piece, the interrupts off. (b) Six refills a frame, 43 lines apart at most: the V9958's blank (212), its lines 0, 43, 86, 128 and 170; one more at the end of the music's tick, and at its start and behind a channel of the tune that played something when the last one is 1 to 2 ms old. More of them (eight were tried) win nothing at any phase and cost the crowded places of round 5 pictures. (c) Amid a refill the V9990's line interrupt alone comes in (the HUD's bands); its frame, whose work takes up to 67 lines, waits for the refill's end, 5 lines, and the effects asked for in that blank give way to it: one goes, the others at the next blank, so its line 227 (15 lines on) never passes. (d) Nothing else holds the V9958's interrupts for longer than a band (17 lines in round 1, 11 in the others): C7, and docs/HW_V9990.md rule 20. Two places do, measured at every distance of the two chips and left as they are (steps hw62b and hw62f): the shooting range's colours (9 and 15 lines in every picture) and the front's palettes (16 to 24 lines). There a refill can come 1 to 14 lines too late, and 1 to 5 samples in a row (0.13 to 0.6 ms) of an effect are what sounded 4 ms before: with an OPL4 at 8 of the range's 262 distances, 14 to 18 times in the round, and at 9 of 53 in the attract's film; 35 to 40 dB under the effect, so nobody should hear them (reckoned, not listened to). Until test ROM 60 six refills a frame went by the lines: on a machine whose chips drift, as all real ones do, one effect in 20 was rough from its start to its end. Round 7's fullest play (step om4s, openMSX, a MAME run's keys, everybody in): at twelve distances with an OPL4 1,764 of 8,318,443 samples were old ones, one or two at a time, 684 of them at one distance in the boss's fight; at four without one none of 2,714,504; in the small machine at 14 of the 262 distances, 0.09 % at the most, where round 1 has 13 | measured: 17 games of 210 s through every phase (step EQ2) | sound.asm ps_refill, pcm_sch, x_snd_run; v9boot.asm v9_gate | test_hw61 Ring; tools/v9k/hw61/ring.py (the bank's own code under a clock, every phase); tools/v9k/eq2/ears.py (the samples as the SCC got them, a whole game) |
| C7 | **An OPL4's phrase starts with the music's tick,** before the tune's own notes, the interrupts on (HW61). Until test ROM 60 the V9958's blank sent it, amid whatever the V9990's blank work was doing: 9 lines each in which no other V9958 interrupt came through. The registers, their order and their pace are the same; it comes some microseconds later, and up to 4 ms when the V9990's blank work is under way (C3) | (1) for the registers; HW61 | oki.asm ok_play | test_hw61 Ring; test_fx58 Phrase |

### D. The phrases (the OKI's $3E-$4F and ED-209's shell $28 on the wave part)

| # | Rule | Source | Where | Checked by |
|---|---|---|---|---|
| D1 | They are loaded once, at the first start-up that does not read their signature ("OKI", 20) at 2000F8h, and stay. Every start-up sizes the wave RAM without harming it and reads the signature; a load is proven by reading it back, and a load that fails leaves the voices to the SCC. **128 KB hold all of them but one** (step ots): there the last place holds $4B, the voice of round 9's talk, in round 9 alone, and everywhere else $4F, a cry that round 9 never asks for. The start-up puts the right one there (okl_sw: 4,435 or 5,468 bytes, 55 ms more of round 9's black); the byte at 2000FCh says which it is, and is 0 while they are changed, so that a reset meanwhile makes the next start-up load them all | p. 17 (02h bit 0 = 1 for the memory's access, every voice silent meanwhile), p. 19 (03h, 04h, 05h in this order) | okiload.asm x_ok_load, okl_sw | test_hs1 Startup (loaded, not loaded, no RAM); test_ots Memory (128 KB to 2 MB, a reset amid the change), Play (the talk on 128 KB) |
| D2 | 02h = 11h while the memory is read or written, 10h always after | pp. 17-18 | x_ok_load | test_hs1 Startup |
| D3 | The memory's bytes go at a fixed pace, no status read (the reference's own way) | p. 19 (28 clocks); the reference | okl5 | hswire: the memory's gap |
| D4 | A header's loop is its last byte, a quiet one (17 zeros; the 13 of 128 that $4B ended on up to step ots was a byte of the stub bank that its row named): what the slot holds until its key off is no sound. Its end is the length less one, inverted | pp. 29-31 | okl_one | test_hs1 Startup (the headers and their data as loaded); probe 5B: 18 headers read back on the real chip |
| D5 | A phrase's start: TL 7Fh direct, key off, octave, F-number, tone, TL direct, key on. Its end: TL 7Fh direct, then key off, by the count of VBLs. Every phrase is ended | the reference: every sound ends with a key off | oki.asm ok_cmd, ok_tick | test_fx58 |
| D6 | **ED-209's shell $28 is a nineteenth phrase** (step fx72, the user on test ROM 71: its shots had no sound), with 256 KB of wave RAM or more: tone 402, its header at 2000D8h, its 2,000 bytes behind $4B's (21 ms more of the first start-up), on slot 1, the hostages' ($47, $4F: none of them where $28 is asked for, but in round 2, whose van fires it twenty seconds after the last of them). Started, counted and ended as the others, by the same code: no register, no order and no pace of its own. In the arcade it is a YM2203's voice that nothing else of the fight takes; here the SCC's one slot (section 7) is held by his gun and the stomp. It is the one effect that leaves the slot. With 128 KB, an OPL3 or no OPL it stays there, at their priority (1: the newer of them sounds) | (1), D1-D5; the arcade's voices (tools/msxsfx.py) | oki.asm ok_its, OK_SHL; okiload.asm OKL_SHL | test_fx72; test_hs1 Startup; test_ots Memory |

### E. The levels

| # | Rule | Source | Where | Checked by |
|---|---|---|---|---|
| E1 | The FM at the chip's own level: F8h = 1Bh (-9 dB, the reset's value), the carriers as the arcade wrote them (OPL_BAL 0). Never lower: 16.5 dB lower was test ROMs 35 to 38, silent on the real machine | p. 24; test ROM 39 | equ.inc OPL_BAL, OPL_MIX | test_hs1 Startup (F8h, F9h) |
| E2 | The wave part's mix at 0 dB (F9h = 00h), every phrase of the OKI's at TL 0 (OPL_UP 22); ED-209's shell 6 dB below (TL register 21h), which is the arcade's level against the boss's tune by the rule of the phrases' (recorded: 3.8 dB under the tune, the arcade 4.1) | p. 24; FX1; fx72 | oki.asm okc1; tools/v9k/fx72/mkshell.py | test_hs1 Startup; hsphr.py; hsvol.py --check; test_fx72 |
| E3 | The effects on the SCC up by the same 16.5 dB where they were not at the full 15. Without an OPL4 the shell $28 has the arcade's level too (volume 9; 1 up to test ROM 71): of the scale of the others it was not heard under the tune | FX1; fx72 | sound.asm fx_up | test_fx72 |
| E4 | A tune starts at its own level from its first note, with no fade in; the fade out adds the arcade's 2 steps of TL 15 times in 0.75 s, then the stop | the arcade | player.asm op_cmd, op_fd | hslev.py (section 3) |
| E5 | **The volumes of map 1 on every passage** (the user, 2026-12-21: the sound's fault on map 1 was one of volumes, and the standard that ended it holds for all the other maps). No round, text, clear or screen has a volume of its own: E1's mix from its start-up on, no attenuation of the music (op_lvl 0, no fade left over as a tune starts), E2's voices, E3's effects, the ones made for the later rounds too ($02, $0C, $23, $2B; $0E, $26; $1B, $1C; $29; $27; $21) | the user; (1) | one driver for all | hsvol.py --check (a whole game played: section 6); test_hs2 |
| E6 | **A tune sounds the same whatever came before it.** Its first tick writes every register of the voices that it strikes, their levels included, so nothing that a fade, a stop (TL 3Fh on the nine carriers of bank 0) or another tune leaves on the chip stays in it; a fade cut short by a new tune ends there (op_fade 0) | (1) | player.asm op_cmd; tools/opl4's streams | hsnext.py; test_eq1s Next (every way of section 2 that has no start-up of its own) |

### F. What goes off, and in which order

| When | What | Where |
|---|---|---|
| A stop ($01, MQ_STOP) | the player off; both banks' keys off (B0h-B8h = 0); the carriers at TL 3Fh | op_stop, op_quiet |
| A fade ($C0, MQ_FADE) | the carriers' TL up by 2 every 3 VBLs, 15 times, then as a stop | op_fd |
| A round's end | the round's tune fades before the boss (G4), the boss's tune is stopped at its death (MQ_STOP), the clear's jingle plays, the stop comes again as the texts' black begins; the next passage's start-up in its own black | map_end; r4_end (v9map4, v9map5), bn_next |
| A death with lives left | nothing: the tune plays on through the shutter and into the new life, as the arcade's | v9b_open's vo_life |
| The last life | the continue's tune (request 4) at the last picture; the record's restart (bt_restart, fl_rs) runs the start-up over whatever still plays | v9b_over, m2_over, sh_over |
| START | the start-up at once (fr_out), over the attract's tune; the round's own 0.5 s later | far3.asm |

### G. The silences

| # | Rule | Source | Checked by |
|---|---|---|---|
| G1 | On the way from one passage to the next the port keeps the OPL4 silent for 9.9 s at the most (map 1's stop to map 2's gun draw, heard right on a real machine: test ROM 56); the attract's own are 5.5 and 8.6 s, round after round. No step of the port makes one longer. **The game's own quiet stretches are longer, as the arcade's are** (a whole game played, no F5): 25.3 s from the end of the bonus round's tune, which has no loop and ends as TIME does, through its results and its rating to round 4's $4A (17 to 27 s by the points and the texts). (This line also called 46.8 s of round 2, between its tune's fade and the van's, the arcade's. They were not: the port's own wait, G4) | (1) | hswire.py --check on the F5 run (10.5 s) |
| G2 | The game never stands still in a passage. If a pause is ever wanted, the driver ticks on through it, or the tune is started again after a whole start-up | section 5 | test_hr1 |
| G3 | What ends a silence is a phrase at TL 0 (the gun's draw $4A, 1.1 s before the tune, in maps 2, 4 and 5) or the tune itself at its full level: in map 1 and the front the tune alone, whose first second peaks 2 dB below a full-scale phrase | (1) | hssil.py, hsphr.py |
| G4 | **A round keeps its tune while it waits for its boss** (eq1s, 2026-12-21; map 1's order, msx/ed209.asm et_wait). The crowd's gate may still hold enemies when the camera reaches the boss's place. The tune plays on while anybody waits; in the first tick in which nobody does, the fade; the arcade's 63 ticks (map 1: 64) later the boss, with its tune (round 2: a walker who comes on the window in those ticks holds the van 150 ticks at most, map 1's G_EDIN; one who never goes, only once, before the fade). On round 2 a street walker on the window waits too, 1,863 ticks at most, as the van has waited for them since step m2tg; map 1 decides its hold by the records alone. So with nobody at the gate but a thug still standing there at the boss's place, the van comes as many ticks later than test ROM 59's as he stands there, 63 (2.1 s) at the most. Nobody waiting at the boss's place: the arcade's ticks. Up to test ROM 59 rounds 2, 4 and 5 faded first and waited after it: 62.2 s with no tune in a logged game of round 2, 46.7 of them with nothing struck; whoever waited in rounds 4 and 5 did the same there. The same game since: 2.09 s in round 2 (its tune for 62.2 s more), 2.10 in rounds 4 and 5, 2.14 in map 1; 3.8 s at the most from a boss's end to the jingle | (1); the arcade's 63 ticks | hsvol.py --check (2.5 s and 4 s); test_eq1s Wait; test_hs1 Places (each fade asked) |

### H. The other chips, and no OPL4

- **The SCC and the PSG** are set by the same start-up, after the OPL4: SCC_DEF 0, the five channels on, every volume 0; PSG registers 8-10 = 0, R7 = BFh. An effect's volume is written once, by pq_take.
- **Without an OPL4** the same start-up finds C4h reading FFh three times (90 attempts are for a chip that answers), looks for an OPL3 at C0h-C3h, and leaves the music to the SCC and the PSG as the MSX2 edition has
  it. Every rule of B, C and F holds there too; nothing of A, D and E runs. Its $31 stands 6.3 dB under round 1's $33 in the attract, on purpose, so that the voice $41 is heard over it; the arrest after round 4's
  boss asks for the same notes as a tune of their own, request 11, 6.8 dB louder: its ten seconds stand at +0.4 dB, as the arcade's own (HW62; tools/msxmusic.py ARREST, test_hw62; with an OPL 11 is the jingle $3B).
- **An OPL3** (a cartridge without the wave part): the FM's rules, the phrases on the SCC.

## 2. The ways through the game

Every way from one passage to the next is a restart: three of them (msx/far2.asm fx_restart_m, msx/far15.asm bt_restart, msx/v9k/v9text.asm fl_rs) and the bonus round's (msx/v9k/v9bflow.asm fb_rs) end at msx/game.asm
rs_det, which has three set-ups: the front (x_front), a round (x_game_init), the bonus round (x_bonus, b9_go). **Each set-up runs the whole start-up itself**, so no way can miss it. The table gives each way's
start-ups, and what is written to the chip between the last sound and the first (test ROM 56 unless noted; F5's builds, whose stop takes the jingle's place).

| Way | The last sound's end | Start-ups | Then | OPL4 silent for | Held against the rules |
|---|---|---|---|---|---|
| Power-on to the front | - | x_front (90 attempts, the phrases loaded: 1.75 s) | tune 5 ($31) 0.14 s later | since the power-on | the standard |
| START to round 1 | MQ_STOP as the story ends | fr_out, x_game_init (0.5 s apart) | tune 1 ($33) as the shutter is open, 2.7 s after | 5.5 s | **the standard (test ROMs 39, 56)** |
| A death, a new life | the tune goes on | none | the same tune | none | right |
| GAME OVER, the continue's count | request 4 ($3C) over the round's tune | none | then the record or the attract: bt_restart or fl_rs, then x_front, tune 10 or 5 | 2.4 s from the tune's own end | right (round 4 played to its GAME OVER on the mended build, the attract, a second game in round 1) |
| Round 1 to 2 | the clear's stop | x_game_init | $4A at the gun's draw, 1.1 s later tune 6 ($35) | 9.8 s | right (the real machine: test ROM 56). fl_rs runs none of its own since m2ts2: one is enough |
| **Round 2 to the bonus round** | the clear's stop | **none, from bn2 (test ROM 54) to test ROM 58**; now b9_go, in the black before the text | tune 8 ($3A) at GO!, 4.9 s after it | 8.9 s | **a departure from B1, mended by hs1**: the text comes 67.5 ms (4 frames) later than before |
| The bonus round to round 4 | MQ_STOP at the rating's end (bn_next) | x_game_init | $4A, 1.1 s later tune 6 ($35) | 25.3 s when the round is played to its end (its tune ends with TIME); 6.5 s when F5 cuts it amid its tune | right on the wire: write by write round 2's. Silent on the real machine after the PAUSE hold (section 5) |
| The test builds' 3 key (D4 alone) | MQ_STOP as the story ends | fr_out, msx/gameinit_far.asm's part for these keys, b9_go | tune 8 ($3A) at GO! | - | not in a release |
| Round 4 to 5 | MQ_STOP (r4_end) | x_game_init | $4A, 1.1 s later tune 1 ($33), round 1's own | 9.4 s | right (the mended build) |
| Round 5 to 6, the second shooting range (from test ROM 64 on, step R6) | MQ_STOP (r4_end) | b9_go, in the black before the text: round 2's own way (fb_go) | tune 8 ($3A) at GO! | - (the tune starts 14.2 s after the clear's jingle does; into the bonus round 14.6 s) | right: the bonus round's code, and in the same play the same effects, count by count (hsvol) |
| **Round 6 to 7** (step om2a on) | MQ_STOP at the rating's end (bn_next) | x_game_init | $4A at the gun's draw, 1.1 s later tune 1 ($33), round 1's own | 23.9 s when round 6 is played to its end (its tune ends with TIME; the bonus round to round 4 in the same play: 23.9 s); 6.5 s when F5 cuts it | right: the start-up map 1's write by write (hswire, step om4s), a whole game played through it (hsvol) |
| **Round 7 to 8** (step oc2 on) | MQ_STOP (r4_end) | x_game_init | $4A at the gun's draw, 1.1 s later tune 6 ($35), rounds 2's and 4's own | 10.4 s when F5 cuts the round | right: the start-up map 1's write by write (hswire, step ocs) |
| **Round 8 to 9** (step ots on) | MQ_STOP (r4_end) | x_game_init, 3.9 s before the tune | $4A at the gun's draw, 1.1 s later tune 7 ($37), this round's alone | 8.9 s when round 8 is played to its end; 10.0 s when F5 cuts it | right: the start-up map 1's write by write (hswire, nine rounds); round 8 played to its clear and three lives lost in round 9, with an OPL4 and without (ears, ringon) |
| **Round 9 to the ending** (step ote on) | the fade of the round's tune as its last picture begins to fade (the arcade's $C0), MQ_STOP in the black | v9end.asm end_in, in the black (fb_rs, x_bonus lead there) | tune 1 ($33), round 1's own, 0.42 s later with the first picture; it ends by MQ_STOP as all fades out | 1.2 s; 1.9 to 2.0 s when F5 cuts the fade, the fight, the rescue or the talk (step ots) | right: the start-up round 1's write by write, and every write of the tune after it (otesound.py) |
| The test builds' 0 key (D4 alone): the ending alone | MQ_STOP as the story ends | fr_out, fx_restart_m, end_in | tune 1 ($33) | - | not in a release |
| The ending to the name entry | MQ_STOP as all fades out (the arcade's $01) | fl_rs, then x_front | tune 10 ($3D) with the page | 1.9 s | right on the wire |
| The test builds' 4, 5, 7, 8 and 9 keys (D4 alone) | MQ_STOP as the story ends | fr_out, x_game_init | $4A, 1.1 s later the round's tune | 11.6 s (7), 9.3 s (9) | not in a release: no round before it, so the round's black is longer than a way's |
| Round 6 to the name entry (test ROM 64: its game ended there) | MQ_STOP at the rating's end (bn_next) | fl_rs, then x_front | tune 10 ($3D) | the rating's length, whose tune ends with TIME | right on the wire |
| The last round to the name entry | MQ_STOP or the continue's tune | fl_rs or bt_restart, then x_front | tune 10 ($3D) with the page, 0.54 s after | 4.1 to 4.7 s; round 7 (step om4s) 3.9 s after its clear, 3.1 s after its GAME OVER's tune; round 8 (step ocs) 4.6 s when F5 ends it, 3.4 s after its GAME OVER's tune; round 9 (step ots) 3.4 s after its GAME OVER's tune, 1.9 s after the ending's | right on the wire; silent on the real machine after the PAUSE hold |
| The name entry to the attract | MQ_STOP | none: the same passage | tune 5 | 0.02 s | right |
| The attract's round again | MQ_STOP before the demo | none | $46 and tune 5 again | 5.5 and 8.6 s | right (the real machine: the front) |
| A second game | as the first | as the first | as the first | as the first | right |

## 3. The tunes' levels

Each recorded alone from its first note (tools/v9k/hs1/hstune.tcl, hslev.py; the FM alone, dBFS on openMSX's scale; test ROM 56). Heard right on the real machine: $33, $38, $32, $3C, $31, $3B (test ROM 39), $35 (56, map 2).

| Request | Tune | Where | First second RMS / peak | First 3 s | Median | Peak |
|---|---|---|---|---|---|---|
| 1 | $33 | rounds 1, 5 and 7, the ending's credits | -24.1 / -12.0 | -24.3 / -12.0 | -23.9 | -6.2 |
| 2 | $38 | the bosses | -23.4 / -7.8 | -22.5 / -7.4 | -23.4 | -3.7 |
| 3 | $32 | the story | -25.7 / -14.4 | -26.4 / -14.4 | -26.9 | -7.9 |
| 4 | $3C | GAME OVER, the continue | -21.9 / -10.2 | -23.4 / -10.2 | short | -10.2 |
| 5 | $31 | the attract | -24.4 / -11.2 | -25.1 / -11.2 | -23.5 | -6.0 |
| 6 | $35 | rounds 2 and 4 | -25.5 / -11.7 | -27.1 / -11.7 | -24.1 | -6.0 |
| 7 | $37 | round 9 | -21.1 / -10.3 | -20.7 / -8.6 | -22.2 | -5.0 |
| 8 | $3A | the bonus round | -26.3 / -14.6 | -26.1 / -13.4 | -26.1 | -7.6 |
| 9 | $39 | round 9's rescue | -23.0 / -12.6 | -22.7 / -11.3 | -22.3 | -5.8 |
| 10 | $3D | the name entry | -25.7 / -13.2 | -22.2 / -7.5 | -29.5 | -7.3 |
| 11 | $3B | the clear's jingle | -27.2 / -13.2 | -27.2 / -12.5 | -31.2 | -12.5 |

- All start at once: no tune has a silent beginning.
- The quietest start is the bonus round's $3A, 0.6 dB under the story's $32, which test ROM 39 played right; the name entry's $3D starts as loud as the story's and is 4 dB louder within three seconds. Nothing has to
  change for them to start as map 1's do.
- The phrases, at TL 0 since FX1, all peak within 0.9 dB of the chip's full scale (hsphr.py). $4A, which comes before the tune in maps 2, 4 and 5, peaks at -0.2 dBFS (its loudest 20 ms at -3.9 dB RMS): over $3E and $3F as test
  ROMs 37 and 38 had them (-1.2 and -1.0; -6.1 and -6.7), the two phrases that ended those ROMs' silences.

## 4. What a start-up writes, and what it does not

PART:FIRST-LAST=VALUE; b: bank 0 then bank 1, register by register; w: the wave part. 857 writes to 660 registers (tests/data/hs1_startup.txt), and the wave memory's sizing (165 writes of its address, 96 of its bytes), 95 ms.

    the detection     1:05=03 0:04=60 0:04=80 0:02=FF 0:04=21 [timer 1's overflow read] 0:04=60 0:04=80
    the modes         1:05=03 1:04=38
    all silent        b:40-55=3F b:80-95=0F b:B0-B8=00 w:00-01=00 w:50-67=FF w:68-7F=40 [11-12 ms]
    the wave part     w:20-F9=00 w:F8=1B w:F9=00 w:02=10
    the FM            b:20-BF=00 b:C0-C8=30 b:C9-F5=00 b:01-03=00 b:08=00 b:BD=00
    the wave RAM      w:02=11 [its size, block by block, every byte put back] w:02=10
    the phrases       w:F8=1B w:F9=00 w:02=11 [2000F8h-2000FBh read; the load if they are not the signature] w:02=10
    the keys off      b:B0-B8=00 0:43-45=3F 0:4B-4D=3F 0:53-55=3F

Not written, and why it does no harm:
- **the tone numbers 08h-1Fh** (the low 8 bits): a phrase writes its slot's own before its key on; slots 4-23 are never keyed on;
- **06h**, the memory's data port; **03h-05h** stay at 2000FCh, and every later access writes all three first;
- the registers that do not exist (FM 00h, 05h-07h of bank 0, 09h-1Fh, F6h-FFh; wave 07h, FAh-FFh).
- What no register reaches: the phases and envelopes inside the chip. The FM's keys are off with RR 15 for 11-12 ms and its TL at the lowest, the slots damped to -96 dB (p. 22: 10.9 ms) before their registers go to 0.
- The timers are stopped, their flags and the IRQ reset (04h = 80h).
- Every register that the game writes between two start-ups is among the 660, or is a tone number (08h, 0Ah, 0Bh: the wire of every passage of test ROMs 56 and 58, and of rounds 1 and 4 played).

## 5. Why round 4 and the name entry had no music (test ROM 56 on the real machine)

The player: in "the third stage" (round 4: they do not count the bonus round) no music, and again at the name entry, "only some effects stay". Both times the turbo R had stood still in the firmware's PAUSE loop just
before, until the player pressed PAUSE. The hypotheses, each with what settles it:

- **(a) A start-up skipped: no.** Both passages ran it whole: round 4's after the hold, the name entry's before it. The one passage without its own, the bonus round, brought no complaint. (A departure all the same: mended.)
- **(b) A tune too quiet to end the cut that test ROMs 37 and 38 had: no, not by itself.** Round 4's tune is map 2's, which was heard. And 1.1 s before it the gun's draw plays $4A at the chip's full scale, louder than the
  two phrases that ended those silences.
- **(c) The hold spoils the player's state or loses a request: no.** Played with holds of 25 s at each passage, the state, the requests and every write of the first six seconds of every tune are those of a free run.
  A5h is 3 after the hold, as the firmware's own start leaves it.
- **What is left: the silence before it, and the hold in it.** On the wire map 2 (heard) and round 4 (silent) are the same: the same start-up, the same first phrase, the same tune, write by write, at the same pace. Two things
  differ: the silence before round 4, some 25 s after a bonus round played to its end against map 2's 9.9 s; and the hold, which made it longer by as long as the player waited, with the machine's own output muted meanwhile. **How that keeps the OPL4 silent afterwards is open:**
  no register shows it, openMSX does not have it.
- **The levels beside each other** (section 3, RMS / peak in dBFS): $33 (round 1, heard) starts at -24.1 / -12.0 in its first second and -24.3 / -12.0 in three; $35 (round 2, heard, and round 4, silent) at -25.5 / -11.7 and
  -27.1 / -11.7: 1.4 and 2.8 dB less, the same peaks; $3D (the name entry) at -25.7 / -13.2 and -22.2 / -7.5: over $33 within three seconds. Test ROMs 37's and 38's music was 16.5 dB lower than any of them.
- **$4A is no click.** At TL 0 it lasts 1.10 s, 0.72 s of it over -12 dBFS and 0.52 s over -9 (20 ms RMS). $3E, whose sound ended test ROM 37's silence: 0.60 s, 0.22 s over -12. $3F, which ended test ROM 38's: 0.27 s, 0.02 s over
  -12, a punch. Round 4's first phrase was above both in level and in length.
- **"Only some effects" fits the whole OPL4 silent, not the music alone.** Nearly all of round 4's effects are the SCC's and the PSG's: 34 s played ask for 259 of them ($08, $0B, $12, $1D, $25, $30, $51, $52, $60) and for 4 of the
  OPL4's ($4A at the start, $3E at each life lost). The name entry's letters ($2D) made no sound in the port up to test ROM 59 (their row of build/rom/sfx_tabv.inc was empty: section 7), so the effects heard there
  were its pages' typing ($2E). In round 1 the OPL4 has one effect in five ($48, $3F, $45, $40, $3E, $4A).
- **Inferred, not shown:** a long digital silence cuts the OPL4's output until a loud enough sound. Test ROMs 37 and 38 fit it (their music was too low to end the cut; a phrase at full level did). Round 4 fits only if the cut after a
  hold, far longer than 10 s, needs more than one loud second: $4A alone did not end it there. What ends it is not known.
- **What test ROM 59 changes about it:** no hold any more: some 25 s before round 4 (6.5 s after an F5), 9.4 s before round 5, 4.7 s before the name entry, 2.4 s after a GAME OVER. The first is longer than the 9.9 s that a real machine is
  known to bear between two rounds. Whether the length alone matters is not known; against it: since test ROM 39 the attract's tune is heard after the longer silence of the power-on, and test ROMs 37 and 38 tied the cut to a low level,
  not to a time. Round 4 reached both ways on a real machine (the bonus round cut by F5; played to its end) would settle it.
- **(d) Something only the real chip shows: open.** Nothing was found that round 4 does and map 2 does not: the pace, the BUSY polls and the gaps are equal. Step KN1 (2026-12-22; docs/HW_V9990.md rule 21) then held
  every write to the chip in whole games of all the rounds against round 1's and the front's: no other register and no other bit of one, other values of the instruments' registers alone, and no shorter gap.
- **The mending** takes away the hold, the one fault found there: the firmware's routine never runs in the game any more (C2, hr1), so no passage is longer than the game makes it (G1, G2).
- **If it comes back:** the test builds show the OPL4 monitor on the turbo R's own screen (msx/opl4/pwmon.asm). A photo of it while the music is missing tells whether the player plays (TUNE, KEY, TL, POS), whether the chip
  holds its registers (CHIP) and which phrases came (PHRS); and whether his gun's draw and the cries (the OPL4's wave part) are heard, or only shots and explosions (the SCC), tells how much of the OPL4 is silent.
- **The sound keys** (step eq1k, 2026-12-21; the test builds only, an OPL4 only: msx/opl4/pwmon.asm mn_key, tests/test_eq1k.py): three things for the player to try while the music is missing, one at a time, the least first.
  Each leaves its line in the monitor's log (KEY1 to KEY3: F8h read back, op_tune, op_on).
  - **F1**, the gun's draw ($4A) once, at the chip's full scale: heard, the chip's output is open and the fault is the music's alone; not heard, the whole OPL4 is silent.
  - **F2**, the FM's mix a step (3 dB) louder: F8h 1Bh, 12h, 09h, 00h, 1Bh. If the music comes at a step, a level ends the cut; that step tells which.
  - **F3**, the chip set up from nothing, as at the power-on (105h off and on again, every register of both parts, the phrases left in its memory) and the tune from its start: if it comes back here alone, the registers were lost.
  - None of the three brings it: the cause lies behind the chip (its converter, the cartridge's output), and no register mends it.

## 6. The checks

- **tests/test_hs1.py** (make test; on the newest V9990 build, or on the one that HS1_BUILD names). *Startup*: the start-up run from the ROM in a small Z80 against a model of the chip, its writes held against
  tests/data/hs1_startup.txt, with a good chip, one without its phrases yet, one without memory, and each wrong answer. *Ways*: each set-up and each restart of section 2 runs the whole start-up before any request, and
  restart leads to the three set-ups only. *Places*: every restart, every start-up and every request for a tune in the source stands in its tables; a new one is refused until it is in section 2 and there. *Ports*: no port
  of the chip outside the driver. *Verdict*: hswire.py's own faults. It refuses test ROM 56's build at the bonus round, and each of twelve faults put into the ROM (tools/v9k/hs1/hsfault.py).
- **tools/v9k/hs1/hspass.tcl + hswire.py --check** (openMSX, about a minute): a game played through every passage, the ports logged. Exit 1 when a passage is missing from the run, a first tune has no start-up of its own or no
  note within half a second, a start-up is not map 1's write by write (or map 1's not the standard), an access comes before the chip's wait or without a status read, or a deadline passed. For every test ROM before it is
  sent: a cheat build (F5) with `::hp_keys {0 - 10.00 A 10.30 - 26.0 A 26.3 -}`, `::hp_f5 {52 74 100 125 150 175 185 199 211}`, `::hp_end 330` (nine rounds and the ending: nobody is at the keys, and from round 7 on he is dead
  after some ten seconds, his last life in round 9 at 213.3 s, so F5 comes before); a new round adds its F5 there and one to ROUNDS in hswire.py.
- **tools/v9k/hs1/hsvol.tcl + hsvol.py --check** (openMSX, about three minutes): rounds 1 to 5 (step om4s: 1 to 7) played to their real ends, the bonus round, the name entry and the front, with every volume that the game writes (the OPL4's mix and TLs, the
  voices, the effects on the SCC) and the OPL4 recorded. Exit 1 when a passage leaves E5, or a round's boss comes more than 2.5 s after its tune's fade
  (G4: test ROM 59's round 2 fails here; eq1s's build: nothing), or its jingle more than 4 s after the boss's end. Volumes: no departure in test ROM 59's 23 passages, 11 start-ups, 375 voices and 3,155 effects,
  nor since; the music's median within 0.8 dB of round 1's on rounds 2, 4 and 5, the bonus round's 2.4 dB under it, as the arcade's own tunes are. **tests/test_hs2.py**: its verdict refuses eight faults, each put into a small log; the driver's table and the mix's writers are what it takes them for.
- **tests/test_eq1s.py**: *Wait*, the boss's places of rounds 2, 4 and 5 run from the ROM's banks with invented crowds (G4); *Sound*, the line register (C5) and the name entry's letter (section 7); *Next*, E6. All but
  *Next* refuse test ROM 59.
- **tools/v9k/hs1/hsnext.py**: E6, the ways between two tunes with no start-up between, each key's voice held against the one after a whole start-up (the small Z80; some seconds).
- **tools/v9k/om4/r7snd.py** (the small machine, three minutes for all of MAME's 19 runs, with an OPL4 and without): round 7's every sound command beside the port's, by the run's own keys: asked on which tick, heard whole or cut, by whom, how late it begins, every sample against the ROM's. Exit 1 when a
  command of the arcade's ends in an empty row, a sample is wrong or an effect begins more than 25 ms after its request. **r7keys.py + r7keys.tcl + r7ear.py** (openMSX): the same keys there, with ears.tcl's recordings: each effect against the ROM's samples and, in level and length, against
  MAME's own. **tools/v9k/ocs/r8snd.py, r8keys.py + r8keys.tcl**: the same for round 8 (step oc1's runs), whose recordings r7ear.py reads too; **tests/test_ocs.py**: its laser. **tools/v9k/ots/r9snd.py, r9keys.py + r9keys.tcl**: the same for round 9 (step ot1's runs), its fight, rescue and talk included;
  **tests/test_ots.py**: the missile's launch and the voice of the talk against the capture, the wave memory of every size, the talk on 128 KB, every command of a run, ED-209's guns. **tests/test_om4s.py**: the spikes' sound over its two banks, the rest of the boss's shots, the one request of the six gunmen, no empty row; each refused with a fault put in.
- **tools/v9k/hs1/hssil.py**: the OPL4's silences, what ends each and how loud. **hstune.tcl + hslev.py**: section 3's table. **hsphr.py**: the phrases'. **startup.py**: a build's start-up in section 4's words; from step ots on also with a wave memory of any size, what an earlier start-up left in it, and a reset after so many bytes.

## 7. The arcade's sounds in rounds 1 to 9 and the front, and the port's

Every place of the arcade's program that asks for a sound (REA, 2026-12-21: 92 writes of a command to $FF8DD5, and the tables of proj_spawn $70C8, player_attack $185E7, boss_voices $BA28 and the typing's $1AC8E; $EE6 and $110F0 are tests that send any command), held
against the port's calls of sfx and mus_q and the logs of a whole game (hsvol.tcl). Every sound that is heard there is asked for here at its place, but for these:

| The arcade's | Where | In the port |
|---|---|---|
| **$2D, a letter entered** | $1E098 and $1E4A6, the name entry's two pages, at each press on a letter | **missing up to test ROM 59**: msx/far15.asm asked for it and its row was empty. Now its first 0.39 s of 0.96 (tools/v9k/eq1s/mkq15sfx.py; the end of FAR27's bank), 4 to 5 ms after the press (logged and recorded). In the arcade it is cut by the next letter too. The whole of it needs 4.4 KB more than any bank has free below B7C0h; FAR27's own code (2,907 bytes, map 5's robots' bombs, in no round of this edition) moved elsewhere would give 0.77 s |
| The attract's demo: $30, the tune $33, its shots, the gun's draw $4A | the recorded game after COMMAND.COM (stage_setup $38A2 in the demo's mode) | no demo, so none of its sounds: the user's order (2026-11-11, docs/PORT_PLAN.md) |
| $2A, a stop | $8D62, obj_11: the bar of rounds 2 and 5 drops when he is near; it keys off the YM2203's FM voice 0 (his shot's lower half, his landing, the shutter) | not asked: no sound of its own |
| $03 | $2BBE, 31 ticks after the boss's fade; $135D6, the bonus round's results | not asked: it plays nothing |
| $04 | a game's start (MAME) | not asked: it plays nothing |
| $19 at the van's door | $1D5BA, 36 us before $1A ($1D5FE) | $1A alone: the arcade's driver keeps the last command that it read, and plays $1A alone too (MAME) |
| $42 in the bonus round's burst | $13A38, overwritten by $0F before it is sent | $0F |

The sounds that only later rounds ask for came with them ($11, $14 and $29 with round 7, $27 with round 8, $21 and the voice $4B with round 9: below): since step ots every sound that the arcade makes in its nine rounds has its row here.

**Round 7** (step om4s, 2026-12-23; MAME's 19 runs of the round by their own keys: tools/v9k/om4/r7snd.py). The arcade sends 6,515 commands there, 35 different ones and the fade's steps; each that is heard has its sound here (all of them, with who cuts whom and their levels: docs/V9990_PLAN.md, OM4S). What the round has of its own:

| The arcade's | Where | In the port |
|---|---|---|
| $29, the floor's spikes | $8E14, as each leaves its hiding | made by step om4s: 0.88 s of 1.09, with a fade where it stands 11 dB down, over the end of one bank and the start of the next (docs/ROM_BUDGET.md); its level over the arcade's 1.9 dB above round 1's way with an OPL4, 0.3 without |
| $11, the flame; $28, the turrets' shot; $10, the troopers'; $0F, the gunmen's | $70B4 (proj_spawn) | the rows that they have on the other maps and in the MSX2 edition, whole ($28: D6) |
| $0A, the boss's cannon; $14, his lob | $70B4, in the same tick as his stomp $20 ($B9D6) | the stomp takes the one slot in that tick; the rest of the shot, from its 1,310th sample on (0.17 s), is asked for 5 ticks later as the row $36 or $34 (msx/boss5.asm b5s4). In three fights with an OPL4 his cannon is heard for 20.3 s, where it was never, and his lob for 19.7, where it was 7.0 |
| $0F four or six times in a tick, the gunmen at their windows | $70B4, 25 ticks with six in MAME's runs, 13 with four | asked for once (msx/v9k/v9gate5.asm j7i_sf, this round alone): the arcade's driver, too, sounds the last command that it has read. Where the V9958's blank takes one request a frame (C6 (c)) the other five had kept what came behind them waiting for up to 0.11 s |
| $10 with each trooper's bullet | $70B4, 2,343 times in MAME's runs | asked for with the bullet alone (msx/v9k/v9gate5.asm j7i_tq, this round alone): the trooper's own request (msx/far10.asm o8_shot) had been a second one for every shot, and sounded alone for 321 of 2,781, from out of the view, whose bullet is never born: the arcade is silent there (9 of the 321 fell on a tick with a shot of the arcade's) |
| $05, the coin | the coin slot | no coin slot here |

Known, small, shared with other rounds, so left: rounds 4 and 5 keep the troopers' second request for $10; the clear's first voice
comes 42 ticks after the boss's stop also when RoboCop is in the air then, where the arcade waits for his landing (22 ticks later in the one run that has it).

**Round 8** (step ocs, 2026-12-23; step oc1 measured the arcade's in MAME, docs/V9990_PLAN.md, OC1). Of the commands that it sends there one had no sound here:

| The arcade's | Where | In the port |
|---|---|---|
| $27, a ceiling laser's beam | $8EDC + $52, at each beam of a laser near the view: 31 to 144 times in a run | made by step ocs: 0.77 s of 0.97, all that one bank can play, with a fade where it stands 10 dB down (docs/ROM_BUDGET.md); its level over the arcade's 1.4 dB under round 1's way with an OPL4, 3.0 without: 41 % of the arcade's sound lies above 3.9 kHz, which no effect of the port has (8 bits at 7,850 Hz, every round's) |
| $0A, the olive robot's cannon; $14, its lob | $70B4, 4 ticks after its stomp $20 | step oc5: the stomp's voice stops there, the shot sounds from its first sample on, and its rest (round 7's rows $36 and $34) again when another sound has cut it; when that was ED-209's stomp, which may cut every effect of the fight, it stops first, 8 or 9 ticks old and its loud part over (step ck8b, tests/test_ck8b.py): without that the cannon was heard for its first half second alone as long as both robots lived |

**Round 9** (step ots, 2026-12-24; step ot1's runs in MAME by their own keys: tools/v9k/ots/r9snd.py). The arcade sends 7,154 commands in 23 runs, 41 different ones and the fade's steps. Two of them had no sound of their own here:

| The arcade's | Where | In the port |
|---|---|---|
| $21, ED-209's missile going up | obj_26 + $56, 21 ticks after a stomp $20 | made by step ots: 0.44 s of 0.53, all that the banks have left for it, with a fade where it stands 10 dB down (docs/ROM_BUDGET.md); its level over the arcade's 3.6 dB under round 1's way with an OPL4, 5.3 without: two thirds of the arcade's sound lie above 3.9 kHz, which no effect of the port has. It takes the slot from the stomp, whose loud 0.27 s are long over: in two long fights with an OPL4 all 66 launches are heard, 0.40 s of the arcade's 0.47 on the mean (49 whole; 14 cut by $25, 3 by his own shot); without one 39 of 66, the voices of the two men hold the slot for the others |
| $4B, the voice that says his name in the talk | talk_type + $12A | the arcade's phrase, whole; its loudest 50 ms stand between those of $4A before it and of $4C. Up to step ots its row named the stub bank: an OPL4 with 256 KB and more would have held 4,325 bytes of program code as that voice, and without one the SCC would have played them. 128 KB have it too now (D1) |
| $28, ED-209's shells; $14, its lob | $70B4, beside its stomp | the stomp $20 held the one slot from one stride to the next: of 348 shells 20 were heard, of 65 lobs none. From its 8th tick on it keeps nobody out (msx/v9k/v9ed9.asm e5_quiet, the way of round 8's jingle): with an OPL4 171 shells and 56 lobs are heard, without one 112 and 29; no stomp ends before 0.33 s, and none of the cuts clicks (its step is under the sounds' own). **Since step fx72 (D6)** an OPL4 plays every shell beside the slot: in run n9q 82 of 82 (37 before), every stomp, lob and launch too; without one 52 of 82 (25 before), and a shell may end a stomp or a launch: 5 of 18 stomps before 0.33 s |
| $14 of a dome robot that is out of the view | $70B4 | not played: the user's decision of 2026-11-28 |
| $C0 at the round's end | the talk over | the fade of the tune; no jingle, as in the arcade, and then the ending's $33 |

**Round 1's ED-209** (step fx72, 2026-12-30; the user on test ROM 71: "os tiros do ed209 nao tem som"). It had been known and left, the round being closed: of 40 shells in 40 s of fight with an OPL4 5 began while he shot (0.5 s of them in all) and 28 while he did not; without one 3 and 18.
Its level was at fault too: 11 to 16 dB under the boss's tune between 2 and 3 kHz, where the arcade's shell stands 4 to 7 dB over it. Now (D6) with an OPL4 all of them, 40 of 40 and 48 of 48 in openMSX, beside his gun and the stomp, which begin and last as before; without one 27 and 28 of 40.
The gun of round 2's van and the turrets of rounds 7 to 9 ask for the same command and go the same way (round 8's run n8q, both robots and the turrets: 175 of 175, 35 before; without an OPL4 155).

Known, so left: in the attract, the fire's $24, asked for in the frame in which the attract's tune stops, misses 42 to 56 samples (5 to 7 ms) from its
246th on: the set-up of the next page holds the interrupts there. Test ROM 67 has it at the same samples, on both machines.

**One slot.** The arcade's effects have the YM2203's six voices; the port's one slot of the SCC plays one at a time, by voice and priority (msx/sound.asm pq_row). So an effect may be cut by a newer one there
that the arcade would play beside it. That is the port's form on every map, map 1 included; with an OPL4 the shell $28 alone is out of it (D6).
