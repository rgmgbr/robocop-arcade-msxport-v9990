#!/usr/bin/env python3
"""The arcade's tunes for the MSX (docs/SOUND_PLAN.md): MAME's capture of each tune alone
(tools/mamesound.lua: the YM3812's writes with the sequencer's tick) onto the SCC's 5 voices and
the PSG's 3, tick for tick.

- The tick: the sound driver's sequencer steps when its tempo accumulator carries (the YM3812
  timer's IRQ, ~846 Hz, adds the tune's tempo: $10FF for stage 1 and ED-209, 17.8 ms a tick). The
  MSX plays one tick a VBL at 60 Hz (the rhythm exact, those tunes 6.7 % quicker), and at 50 Hz
  the tune's own tempo through an accumulator (the header's PAL step).
- A voice's pitch from the F-number and block, its level from the carrier's total level and its
  envelope (the YM3812's attack, decay, sustain and release rates at 3 MHz, simulated a tick at a
  time), as the SCC's 16 linear volumes or the PSG's 16 3-dB steps.
- An SCC voice's waveform from the voice's FM patch: one period of the 2-operator output (sine
  operators: the driver clears register 1, no waveform select) with the modulator at its level 3
  ticks after the key on, 32 samples. The SCC's voices 3 and 4 share one waveform: the tables put
  two voices of one patch family there and voice 4 takes voice 3's.
- The PSG: the drums as noise (its period from the note), the others as square waves at the
  carrier's frequency.

The streams (one a voice; the MSX player msx/sound.asm reads them): records of a duration in ticks
(1-255; 0 ends the stream: the voice goes on from its loop offset) and a ctl byte, then the fields
its bits give: bits 0-3 the volume; bit 4 the period (a word: the SCC's 12 bits, the PSG's tone 12
bits or noise 5 bits); bit 5 (SCC) the waveform's number (a byte).

usage: msxmusic.py preview <capture> <tune hex> <seconds> <out prefix>
       msxmusic.py build [--maps [--v9k]] <capture> <out dir>
"""
from __future__ import annotations

import math
import struct
import sys
import wave
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np

SCC_CLOCK = 3579545
PSG_CLOCK = 1789772.5
OPL_CLOCK = 3_000_000
OPL_SLOT = [0, 1, 2, 8, 9, 10, 16, 17, 18]
MULT = [0.5, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 12, 12, 15, 15]
EG_SCALE = 3579545 / OPL_CLOCK     # the YM3812's envelope times at 3.58 MHz, slower at 3 MHz
VBL_NTSC = 228 * 262 / SCC_CLOCK   # 16.69 ms
VBL_PAL = 228 * 313 / SCC_CLOCK    # 19.94 ms
VBL_NTSC = 228 * 262 / SCC_CLOCK   # 16.69 ms
RATE = 44100
MUSIC_DB = -9.0                    # the music under the effects (tools/msxsfx.py: the loudest at the SCC's
                                   # full): MAME's arcade mix has the effects some 15 dB over the music;
                                   # the SCC voices by their waveforms' amplitude (their 16 volumes kept
                                   # for the envelopes), the PSG's in their volumes, a sound never below 1
                                   # (test37 put it to 0: the drums lost their soft hits, the kick's
                                   # double its body)
SCC_W = 0.55                       # render(): an SCC voice (its waveform / 128 x volume / 15) in the mix
PSG_OVER_SCC_DB = 1.93             # openMSX (2026-11-10, Gradiente Expert, the cartridge's SCC): the PSG's
                                   # square at volume 15 is 1.93 dB over the SCC's (+-127 at volume 15)
PSG_W = SCC_W * 10 ** (PSG_OVER_SCC_DB / 20)    # a PSG voice (+-1 at volume 15) in render()'s mix
PSG_TRIM_DB = 3.67                 # the PSG's voices this much down: render() had the PSG at 0.45 / 0.55
                                   # (1.74 dB under the SCC) when the gains were measured against the
                                   # arcade, so test36-37 played them 3.67 dB louder than meant
PSG_SHIFT = round((MUSIC_DB - PSG_TRIM_DB) / 3)    # both in whole steps after test36's rounding: -4
                                   # (-12 dB; per state after it, the voices' balance moved by 2 dB)
SUB_HZ = 20.0                      # a voice silent while its pitch is under this: the arcade's driver keys a
                                   # note off by writing 0 to its B0 register, block and F-number's top
                                   # with it, so its release sounds at 0.2-18 Hz (none heard); test36-38
                                   # played those releases at the SCC's and PSG's lowest, 27.3 Hz: a buzz
                                   # after the notes (stage 1's PSG B 518 ticks, its melody 214)


@dataclass
class Tune:
    name: str
    scc: list            # 5 OPL voices for SCC voices 0-4 (3 and 4: one waveform, 3's)
    psg: list            # 3 for PSG voices A-C: "oplN" a tone, "oplN:noise" the noise
                         # (an entry may also be sections: ((0, voice), (tick, voice), ...), each
                         # voice from its tick in the loop (the tick modulo `loop`) on, a third item
                         # its own gain (dB): a tune whose voices change parts, map 7's $37; one kind,
                         # tone or noise, for all of a PSG voice's)
    loop: int            # the loop's length in ticks (found in the capture: tools/arcsound.py)
    gain: dict = field(default_factory=dict)    # dB a voice (its OPL name) against the arcade's balance
    tail: int = 0        # ticks of silence added after the capture's last write: a tune that ends
                         # (no loop) then loops on silence until the game stops it
    amp: float = 0.0     # (HW62) dB more for its SCC voices' waveforms: louder with the volumes under 15
    own: bool = False    # (HW62) each voice on the shortest loop of its own (own_loop): the same notes, fewer bytes


# Stage 1 ($33): opl0 the melody, opl2 its echo (+9 ticks, quieter), opl3 a counter-line, opl1 its
# echo, opl4 and opl5 the chords (patches 10 and 11 in common), opl6 the bass, opl7 the drums (FB 7
# noise and a metallic hat), opl8 the bass's attack (a kick on its notes). Left out: the echoes opl1
# and opl2.
# ED-209 ($38): opl0-opl3 a 4-voice brass chord (one patch: 2 and 3 share the waveform), opl4 the
# bass ostinato (B2), opl5 its held twin, opl8 its echo (+6 ticks, quieter), opl6 the snare, opl7
# the kick. Left out: opl5 and opl8.
# SCC channel 2 (None) is the sound effects' (msx/sound.asm): the music never gives a voice up to
# them; the voice it would have had plays on the PSG's C (2026-11-10: test37 lent channels 3-4 and 2
# to the effects, and the chords came and went with every shot).
# The gains: each voice's level against the arcade's, measured with `calibrate` (the arcade's voices
# alone, make sound with masks; 2026-11-09; the voices moved to the PSG's C 2026-11-10), toward their
# median. (Voices 6-8 alone gave levels that never decayed, the masking's artefact: theirs stay 0.)
TUNES = {
    # (F13b) The name entry's ($3D at $1DC04, 21.1 ms a tick; the Makefile's capture 30 s, longer than the entry's
    # 24 s: played once, then silence as $3C): opl0 the melody (32 notes, MIDI 65-84), opl1 a second
    # line in its range (31), opl3 (12, MIDI 48-77) and opl2 (7) held chords, opl4 a figure of 176 notes (MIDI 53-56),
    # opl5 and opl6 the bass (MIDI 36-50); the YM2203 has writes but no notes. A first conversion: its voices and
    # gains not yet weighed against MAME's (calibrate) nor heard by the user.
    0x3D: Tune("entry", ["opl0", "opl1", None, "opl3", "opl2"], ["opl5", "opl6", "opl4"], 16, tail=64),
    0x33: Tune("stage1", ["opl0", "opl6", None, "opl4", "opl5"], ["opl7:noise", "opl8", "opl3"], 2496,
               {"opl0": 1.5, "opl6": 2.2, "opl3": -6.5, "opl4": -1.4, "opl5": -2.5}),
    0x38: Tune("ed209", ["opl4", "opl0", None, "opl1", "opl2"], ["opl6:noise", "opl7", "opl3"], 624,
               {"opl4": -0.7, "opl0": 1.2, "opl1": 0.6, "opl3": -9.4}),
    # The intro story's ($32, 9 s, no loop): opl0 an ostinato (82 notes, MIDI 77-82), opl1 the bass,
    # opl2 and opl3 a held chord (one patch family: SCC voices 3 and 4), opl4 two high bell notes; the
    # YM2203's FM 0 and 1 an arpeggio and its echo 0.11 s behind (41 notes each, MIDI 53-77).
    0x32: Tune("intro", ["opl0", "opl1", None, "opl2", "opl3"], ["opn0", "opn1", "opl4"], 16, tail=64),
    # The continue's ($3C, 3 s, no loop: the port's game over): opl0 the melody (opl1 its echo, 0.2 s
    # behind, left out as stage 1's echoes), opl2 and opl3 a chord's two voices (one patch family),
    # opl6 its third, opl4 the bass and opl7 its low doubling (2 notes each), the YM2203's FM 0 a low
    # roll (as noise). opl5, a bell (modulator x6 over the carrier x2), left out: as a square wave it
    # stood out a semitone off the arcade's chord (pitch classes against MAME's: 0.55 with it on the
    # PSG, 0.75 with opl7 there instead).
    0x3C: Tune("continue", ["opl0", "opl6", None, "opl2", "opl3"], ["opl4", "opl7", "opn0:noise"], 16, tail=64),
    # The attract's ($31, from the round's start to the demo; 2026-11-11, build/mame/tune31): opl0 an
    # ostinato (MIDI 70-89, opl4 its echo 0.11 s behind), opl3 a lower line (46-53, opl7 its echo),
    # opl2 a middle line from 6.7 s (58-61, opl6 its echo), opl1 and opl5 held pads (46-48, 34-36; opl8
    # opl1's double), the YM2203's FM 1 a hit a bar. Its loop: 768 ticks (13.34 s) after an
    # intro without opl2. Left out: the echoes opl4 and opl6, opl8, and the YM2203's FM 1: a short quiet
    # thump a bar (30-75 Hz, gone in 0.15 s; MAME with every YM3812 voice masked: build/mame/tune31o)
    # that test59 played as the PSG's noise, a hiss the user found awful (2026-11-11). Also left out
    # (test61): the held pads opl1 and opl5, a bass drone at 58-65 Hz (opl1's patch at MUL 0.5) that the
    # SCC's 32-step waveform turned into a constant buzz under the whole tune ("fica constante na
    # intro e deixa a música horrível", the user, 2026-11-11).
    0x31: Tune("attract", ["opl0", "opl3", None, None, None], ["opl2", "opl7", None], 768,
               {"opl0": -0.6, "opl3": -1.4, "opl2": -5.0, "opl7": 3.8}),
    # (the gains: `calibrate` against the median, then all +3 dB: openMSX's recording of the attract
    # 3.5 dB under MAME's mix of the tune, which has the echoes left out here; pitch classes 0.955;
    # test64 all 4 dB lower: the voice $41, at the SCC's full, stands 11.7 dB over the tune in MAME)
    # The other maps' tunes (2026-11-11, `build --maps`; stage_tune_table $3BC4: $35 maps 2, 4 and 6,
    # $37 map 7), each voice's parts read from the Makefile's capture (one loop: notes, patches, echoes
    # by their notes' ticks and pitches). The YM2203 plays in none of them.
    # Maps 2, 4, 6 ($35, 16.60 ms a tick, its loop 3432 ticks, 57 s): opl0 the melody (MIDI 70-93), opl1
    # its echo (+6 ticks, 7.5 dB quieter), opl2 and opl3 the chords (one patch family, x1 over x1), opl4
    # a third chord voice and a plucked bass double, opl5 a fast figure (333 notes a loop, MIDI 43-88),
    # opl6 the bass (stage 1's patch), opl7 the drums (hat and FB 7 snare), opl8 the kick (stage 1's
    # opl8 patch). Left out: the echo opl1 and opl4.
    0x35: Tune("stage2", ["opl0", "opl6", None, "opl2", "opl3"], ["opl7:noise", "opl8", "opl5"], 3432,
               {"opl0": 3.2, "opl6": 4.0, "opl2": -0.5, "opl5": -1.3}),
    # Map 7 ($37, 17.51 ms a tick, its loop 6240 ticks, 109 s): opl0 the melody (a bell figure in
    # 3264-4992), opl1 a second line (melody, a fast arpeggio in 2400-3264, pads), opl2 and opl4 the
    # chords, opl3 a chord voice up to 1416, then the echo of opl0 or opl1 (+9 ticks, quieter). The
    # other voices change parts with
    # the sections (ticks in the loop): the bass is opl5 (0-768 and 4992 on), opl7 (768-3264), opl8
    # (3264-4992); the drums (hat, FB 7 snare) opl7 (0-768, 3264 on) and opl6 (768-3264); the kick or
    # the low note opl8 (0-3264, 4992 on) and opl6 (3264-4992). The MSX voices follow the parts: its
    # SCC 1 the bass, the PSG's A the drums, B the kick. Left out: opl3, and per section the part left
    # (opl6's few hats at 0-768 and 4992 on; opl5's chords at 768-3264, its bass's attack at 3264-4992).
    0x37: Tune("stage7", ["opl0", ((0, "opl5", -0.4), (768, "opl7", 1.8), (3264, "opl8", 2.9),
                                   (4992, "opl5", -0.4)), None, "opl2", "opl4"],
               [((0, "opl7:noise"), (768, "opl6:noise"), (3264, "opl7:noise")),
                ((0, "opl8"), (3264, "opl6"), (4992, "opl8")), "opl1"], 6240,
               {"opl2": 0.4, "opl4": -0.2, "opl1": -6.2}),
    # $3A (probably the bonus round's, not yet read in the program; 14.85 ms a tick, 40 s, no loop: it
    # ends, then loops on silence): opl0 a riff (MIDI 51-78), opl1 and opl3 held chords (one patch family),
    # opl2 opl1's echo (+6 ticks), opl4 a fast bell figure (modulator x12), opl5 the bass, opl8 its
    # double higher up, opl7 the drums, opl6 a cymbal a bar (FB 7, x7 over x15). Left out: opl2, opl6.
    # (A tick a VBL: at 60 Hz 12 % slower than the arcade, at 50 Hz its tempo.)
    0x3A: Tune("bonus", ["opl0", "opl5", None, "opl1", "opl3"], ["opl7:noise", "opl8", "opl4"], 16,
               {"opl0": -0.4, "opl5": 0.4, "opl1": 1.2, "opl3": 1.3, "opl8": -3.0, "opl4": -4.0}, tail=64),
    # $39 (map 7's handler asks for it; 16.57 ms a tick, its loop 2496 ticks, 41 s): stage 1's
    # instruments: opl0 the melody, opl2 its echo (+3 ticks), opl1 and opl3 two chord voices in step,
    # opl4 chords and accents with opl5 doubling a third of them, opl6 the bass, opl7 the drums, opl8
    # the bass's attack and the kick (stage 1's opl8). Left out: opl2, opl5.
    0x39: Tune("stage7b", ["opl0", "opl6", None, "opl1", "opl3"], ["opl7:noise", "opl8", "opl4"], 2496,
               {"opl0": 0.0, "opl6": -0.3, "opl3": 5.5, "opl4": -5.2}),
    # (the gains of $35, $37, $3A and $39: `calibrate` against the masked runs, 55 s of each ($3A 38 s,
    # $37 110 s: its bass by sections), toward the median of the melodic voices; the drums' noise and
    # the kick at 0, as stage 1's)
}
# (HW62) $31 once more, for the arrest after round 4's boss (msx/arrest9k.asm), without an OPL. The attract's stands low, under the
# voice $41 (test64: 6.5 dB under stage 1's $33 over the arrest's ten seconds); the arcade has the arrest level with it (+0.4 dB). The
# same voices and balance, UP dB louder (+0.4 dB in openMSX): UP_VOL of it by the volumes, whose loudest attack just fills the SCC's 15
# (no voice is cut), the rest by the SCC's waveforms; the PSG's voices, 3 dB a step, by their volumes alone. 0x100 on: the port's own
# numbers (the capture's command below them)
ARREST = 0x131
UP, UP_VOL = 6.8, 5.4
TUNES[ARREST] = replace(TUNES[0x31], name="arrest", amp=UP - UP_VOL, own=True,
                        gain={v: g + (UP_VOL if v in TUNES[0x31].scc else UP) for v, g in TUNES[0x31].gain.items()})


# ----- the capture -----

def load(path: str):
    """[(t, tick, chip, reg, value)] for the chips' data writes; commands [(t, tick, code)]."""
    writes, cmds = [], []
    addr = {"opn": 0, "opl": 0}
    for line in open(path):
        if line[0] == "#":
            continue
        t, k, chip, off, d = line.split()
        t, k, d = float(t), int(k), int(d, 16)
        if chip == "cmd":
            cmds.append((t, k, d))
        elif chip == "oki":
            writes.append((t, k, "oki", 0, d))
        elif off == "0":
            addr[chip] = d
        else:
            writes.append((t, k, chip, addr[chip], d))
    return writes, cmds


def segment(writes, cmds, code):
    """The writes after `code` was sent, up to the next command; the tick period (s)."""
    i = next(i for i, c in enumerate(cmds) if c[2] == code)
    t0, t1 = cmds[i][0], cmds[i + 1][0] if i + 1 < len(cmds) else 1e9
    seg = [w for w in writes if t0 <= w[0] < t1]
    ts = np.array([w[0] for w in seg if w[2] == "opl"])
    ks = np.array([w[1] for w in seg if w[2] == "opl"])
    period = np.polyfit(ks, ts, 1)[0]
    return seg, period


# ----- the YM3812 -----

@dataclass
class Op:
    mult: float
    egt: int
    ksr: int
    tl: int
    ar: int
    dr: int
    sl: int
    rr: int


def ops(patch):
    """The modulator and carrier of a patch (registers 20h, 40h, 60h, 80h, E0h of each, then C0h)."""
    def op(r20, r40, r60, r80, _re0):
        return Op(MULT[r20 & 15], (r20 >> 5) & 1, (r20 >> 4) & 1, r40 & 63, r60 >> 4, r60 & 15, r80 >> 4,
                  r80 & 15)
    return op(*patch[0:5]), op(*patch[5:10]), (patch[10] >> 1) & 7, patch[10] & 1


def eg_rate(r, o: Op, block, fnum):
    """The effective rate (0-63) of a 4-bit rate with the key scaling."""
    if r == 0:
        return 0
    rof = (block * 2 + ((fnum >> 9) & 1)) >> (0 if o.ksr else 2)
    return min(63, 4 * r + rof)


def attack_s(rate):
    return 0.0 if rate >= 60 else (math.inf if rate < 4 else 2.826 * EG_SCALE / 2 ** ((rate - 4) / 4))


def decay_s(rate):
    """Seconds for 96 dB."""
    return math.inf if rate < 4 else 39.28 * EG_SCALE / 2 ** ((rate - 4) / 4)


class Env:
    """One operator's envelope (dB of attenuation), stepped a tick at a time."""

    def __init__(self):
        self.db = 96.0
        self.stage = "off"

    def key_on(self):
        self.stage = "attack"

    def key_off(self):
        if self.stage != "off":
            self.stage = "release"

    def step(self, dt, o: Op, block, fnum):
        sl = 93.0 if o.sl == 15 else o.sl * 3.0
        t = dt
        while t > 1e-9:
            if self.stage == "attack":
                a = attack_s(eg_rate(o.ar, o, block, fnum))
                if a == 0:
                    self.db, self.stage = 0.0, "decay"
                    continue
                if a == math.inf:
                    return
                # the attack is exponential: about 96 dB to 0 in `a` seconds, faster at first
                need = a * (1 - math.exp(-(self.db / 96.0) * 3)) / (1 - math.exp(-3))
                if need <= t:
                    t -= need
                    self.db, self.stage = 0.0, "decay"
                else:
                    frac = 1 - t / need
                    self.db *= frac
                    t = 0
            elif self.stage == "decay":
                d = decay_s(eg_rate(o.dr, o, block, fnum))
                to = sl - self.db
                need = d * to / 96.0 if d != math.inf else math.inf
                if need <= t:
                    t -= need
                    self.db = sl
                    self.stage = "sustain" if o.egt else "perc"
                else:
                    self.db += 96.0 * t / d if d != math.inf else 0
                    t = 0
            elif self.stage in ("perc", "release"):
                d = decay_s(eg_rate(o.rr, o, block, fnum))
                self.db = min(96.0, self.db + (96.0 * t / d if d != math.inf else 0))
                if self.db >= 96.0 and self.stage == "release":
                    self.stage = "off"
                t = 0
            else:
                t = 0


def opl_ticks(seg, k0, k1, period):
    """Each OPL channel's state at the end of each tick k0..k1-1: (key, fnum, block, patch, retrig)
    and its carrier's and modulator's envelope levels (dB) for that tick."""
    regs = [0] * 256
    by_tick = {}
    for t, k, chip, r, v in seg:
        if chip == "opl":
            by_tick.setdefault(k, []).append((r, v))
    out = {c: [] for c in range(9)}
    env = {c: (Env(), Env()) for c in range(9)}
    keyed = [False] * 9
    for k in range(k0, k1):
        trig = [False] * 9
        for r, v in by_tick.get(k, []):
            prev = regs[r]
            regs[r] = v
            if 0xB0 <= r <= 0xB8:
                c = r - 0xB0
                if v & 0x20 and not prev & 0x20:
                    trig[c] = True
                elif not v & 0x20 and prev & 0x20:
                    keyed[c] = False
                    env[c][0].key_off()
                    env[c][1].key_off()
        for c in range(9):
            m, kk = OPL_SLOT[c], OPL_SLOT[c] + 3
            patch = tuple(regs[b + s] for s in (m, kk) for b in (0x20, 0x40, 0x60, 0x80, 0xE0)) + (regs[0xC0 + c],)
            fnum = regs[0xA0 + c] | (regs[0xB0 + c] & 3) << 8
            block = (regs[0xB0 + c] >> 2) & 7
            key = bool(regs[0xB0 + c] & 0x20)
            mo, co, fb, conn = ops(patch)
            if trig[c]:
                keyed[c] = True
                env[c][0].key_on()
                env[c][1].key_on()
            env[c][0].step(period, mo, block, fnum)
            env[c][1].step(period, co, block, fnum)
            freq = fnum * 2.0 ** (block - 20) * OPL_CLOCK / 72.0
            out[c].append(dict(key=key, freq=freq, patch=patch, trig=trig[c], fnum=fnum, block=block,
                               mdb=env[c][0].db, cdb=env[c][1].db))
    return out


# ----- the YM2203's FM voices (tunes $31, $32, $36, $3C, $3D use them besides the YM3812) -----
# The arcade's YM2203 at 1.5 MHz (MAME dec0: 12 MHz / 8); its driver writes $2D then $2E: the FM's
# prescaler 1/3, so a note's frequency is fnum x 1.5 MHz x 2^(block - 1) / (72 x 2^20) (checked on
# $32's arpeggio: F3, F4, G#4, F5, D#5 in tune) and its sample rate 41.7 kHz, the YM3812's at 3 MHz:
# the envelopes' rates (2 x the 5-bit ones plus the key scaling, the release 4 x RR + 2) are timed as
# the YM3812's. Those voices go to the PSG as square waves at the pitch's octave nearest the carrier,
# their level the loudest carrier's (its total level and envelope).
OPN_CLOCK = 1_500_000
OPN_PRESCALE = 3
OPN_SLOT = [0, 8, 4, 12]            # the register offsets of operators 1-4
OPN_CARRIERS = {0: (3,), 1: (3,), 2: (3,), 3: (3,), 4: (1, 3), 5: (1, 2, 3), 6: (1, 2, 3), 7: (0, 1, 2, 3)}


@dataclass
class OpnOp:
    mult: float
    tl: int
    ks: int
    ar: int
    d1r: int
    d2r: int
    d1l: int
    rr: int


def opn_ops(regs, ch):
    out = []
    for s_ in OPN_SLOT:
        r = ch + s_
        dtml, ksar, slrr = regs[0x30 + r], regs[0x50 + r], regs[0x80 + r]
        out.append(OpnOp((dtml & 15) or 0.5, regs[0x40 + r] & 0x7F, ksar >> 6, ksar & 31, regs[0x60 + r] & 31,
                         regs[0x70 + r] & 31, slrr >> 4, slrr & 15))
    return out, regs[0xB0 + ch] & 7


class OpnEnv:
    """One YM2203 operator's envelope (dB of attenuation), a tick at a time."""

    def __init__(self):
        self.db = 96.0
        self.stage = "off"

    def key_on(self):
        self.stage = "attack"

    def key_off(self):
        if self.stage != "off":
            self.stage = "release"

    def step(self, dt, o: OpnOp, block, fnum):
        rof = ((block << 2) | ((fnum >> 9) & 3)) >> (3 - o.ks)

        def rate(r2):
            return 0 if r2 == 0 else min(63, r2 + rof)
        sl = 93.0 if o.d1l == 15 else o.d1l * 3.0
        t = dt
        while t > 1e-9:
            if self.stage == "attack":
                a = attack_s(rate(2 * o.ar))
                if a == 0:
                    self.db, self.stage = 0.0, "decay"
                    continue
                if a == math.inf:
                    return
                need = a * (1 - math.exp(-(self.db / 96.0) * 3)) / (1 - math.exp(-3))
                if need <= t:
                    t -= need
                    self.db, self.stage = 0.0, "decay"
                else:
                    self.db *= 1 - t / need
                    t = 0
            elif self.stage == "decay":
                d = decay_s(rate(2 * o.d1r))
                need = d * (sl - self.db) / 96.0 if d != math.inf else math.inf
                if need <= t:
                    t -= need
                    self.db, self.stage = sl, "sustain"
                else:
                    self.db += 96.0 * t / d if d != math.inf else 0
                    t = 0
            elif self.stage in ("sustain", "release"):
                d = decay_s(rate(2 * o.d2r) if self.stage == "sustain" else rate(4 * o.rr + 2))
                self.db = min(96.0, self.db + (96.0 * t / d if d != math.inf else 0))
                if self.db >= 96.0 and self.stage == "release":
                    self.stage = "off"
                t = 0
            else:
                t = 0


def opn_ticks(seg, k0, k1, period):
    """Each YM2203 FM channel's state at each tick k0..k1-1: its pitch (Hz), the carrier's multiple,
    the loudest carrier's attenuation (dB) and whether a note started."""
    regs = [0] * 256
    by_tick = {}
    for t, k, chip, r, v in seg:
        if chip == "opn":
            by_tick.setdefault(k, []).append((r, v))
    out = {c: [] for c in range(3)}
    env = {c: [OpnEnv() for _ in range(4)] for c in range(3)}
    for k in range(k0, k1):
        trig = [False] * 3
        for r, v in by_tick.get(k, []):
            regs[r] = v
            if r == 0x28 and (v & 3) < 3:
                c = v & 3
                for i in range(4):
                    e = env[c][i]
                    if v >> (4 + i) & 1:
                        if e.stage in ("off", "release"):
                            e.key_on()
                            trig[c] = True
                    else:
                        e.key_off()
        for c in range(3):
            ops_, alg = opn_ops(regs, c)
            fnum = regs[0xA0 + c] | (regs[0xA4 + c] & 7) << 8
            block = (regs[0xA4 + c] >> 3) & 7
            for i in range(4):
                env[c][i].step(period, ops_[i], block, fnum)
            car = OPN_CARRIERS[alg]
            db = min(ops_[i].tl * 0.75 + env[c][i].db for i in car)
            freq = fnum * OPN_CLOCK * 2.0 ** (block - 1) / (OPN_PRESCALE * 24 * 2 ** 20)
            out[c].append(dict(freq=freq, cmult=ops_[car[-1]].mult, db=db, trig=trig[c]))
    return out


def opn_states(tr, gain=0.0, noise=False):
    """A YM2203 voice on the PSG: (volume, period, None) per tick; as noise (a drum, a rumble: $3C's
    FM 0 rolls at MIDI 16-19), its period from the note as the YM3812 drums'."""
    out = []
    for s_ in tr:
        db = s_["db"] - gain
        f = s_["freq"] * 2.0 ** round(math.log2(s_["cmult"]))
        if noise:
            midi = 69 + 12 * math.log2(f / 440) if f > 0 else 60
            per = max(1, min(31, round(8 * 2 ** ((60 - midi) / 12))))
            vol = psg_music_vol(db)
            out.append((vol, per, None) if vol else (0, None, None))
            continue
        if f < SUB_HZ:
            db = 96
        per = max(1, min(4095, round(PSG_CLOCK / (16 * f)))) if f > 0 else 0
        vol = psg_music_vol(db)
        out.append((vol, per, None) if vol else (0, None, None))
    return out


# ----- the SCC's waveforms -----

def sine(phase):
    return np.sin(2 * np.pi * phase)


OPL_RATE = OPL_CLOCK / 72         # the YM3812's sample rate (its feedback acts per sample)


def wave_of(patch, mod_db, freq, amp=0.0):
    """32 signed samples: one period of the patch's output at the gcd of its operators' frequencies
    (returned: that frequency over the note's), simulated at the chip's own sample rate at the note's
    frequency `freq` (a feedback's effect depends on it), the modulator `mod_db` below full; kept
    to harmonics 1-15 (the SCC's 32 samples) by a DFT of the last period; `amp` dB over MUSIC_DB."""
    mo, co, fb, conn = ops(patch)
    a, b = int(mo.mult * 2), int(co.mult * 2)
    base = math.gcd(a, b) / 2
    P = OPL_RATE / (freq * base)                # chip samples a period of the base
    n = int(P * 24) + 2
    am = 10 ** (-(mo.tl * 0.75 + mod_db) / 20)
    ac = 10 ** (-(co.tl * 0.75) / 20)
    pm = pc = 0.0
    f0 = f1 = 0.0
    out = np.zeros(n)
    dm, dc = freq * mo.mult / OPL_RATE, freq * co.mult / OPL_RATE
    for i in range(n):
        off = ((f0 + f1) / 2 ** (10 - fb)) / 1024 if fb else 0.0
        v = 8191 * am * math.sin(2 * math.pi * (pm + off))
        f1, f0 = f0, v
        out[i] = math.sin(2 * math.pi * (pc + v / 2048)) if conn == 0 else ac * math.sin(2 * math.pi * pc) + v / 8191
        pm += dm
        pc += dc
    t = np.linspace(n - 1 - P, n - 1, 512, endpoint=False)
    x = np.interp(t, np.arange(n), out)
    X = np.fft.rfft(x)
    X[16:] = 0
    X[0] = 0
    w = np.fft.irfft(X, 512)[::16]
    peak = np.abs(w).max() or 1
    return tuple(int(v) for v in np.clip(np.round(w / peak * 127 * 10 ** ((MUSIC_DB + amp) / 20)), -128, 127)), base


def wave_key(patch):
    """A patch without its carrier's total level when the carrier only sets the volume (conn 0)."""
    p = list(patch)
    if patch[10] & 1 == 0:
        p[6] &= 0xC0
    return tuple(p)


# ----- the MSX voices -----

def scc_vol(db):
    return max(0, min(15, round(15 * 10 ** (-db / 20))))


def psg_vol(db):
    return max(0, min(15, 15 - round(db / 3.0)))


def psg_music_vol(db):
    """A PSG voice's volume in the game: PSG_SHIFT steps down, never below 1 while psg_vol(db) (the full
    level) is audible."""
    return max(1, psg_vol(db) + PSG_SHIFT) if psg_vol(db) else 0


def voice_states(tr, kind, waves, gain=0.0, amp=0.0):
    """A voice's (ctl volume, period, wave) per tick from its OPL channel's ticks, `gain` dB louder."""
    out = []
    for s in tr:
        mo, co, fb, conn = ops(s["patch"])
        base = math.gcd(int(mo.mult * 2), int(co.mult * 2)) / 2      # its pitch: freq x base
        if conn == 0:
            db = co.tl * 0.75 + s["cdb"]
        else:
            db = min(co.tl * 0.75 + s["cdb"], mo.tl * 0.75 + s["mdb"])
        db -= gain
        if s["freq"] * base < SUB_HZ:
            db = 96
        if kind == "scc":
            key = wave_key(s["patch"])
            if key not in waves:
                waves[key] = wave_of(s["patch"], 0.0, s["freq"] if s["freq"] > 0 else 262.0, amp)
            w, base = waves[key]
            f = s["freq"] * base
            per = max(0, min(4095, round(SCC_CLOCK / (32 * f)) - 1)) if f > 0 else 0
            vol = scc_vol(db)
            out.append((vol, per, key) if vol else (0, None, None))
        elif kind == "tone":                    # the pitch's octave nearest the carrier's: stage 1's
            f = s["freq"] * base * 2 ** round(math.log2(co.mult / base))   # opl8 (carrier x5 over a
                                                # modulator x0.5) played x5 till test38, a major third
                                                # over each bass note
            per = max(1, min(4095, round(PSG_CLOCK / (16 * f)))) if f > 0 else 0
            vol = psg_music_vol(db)
            out.append((vol, per, None) if vol else (0, None, None))
        else:                                   # noise: its period from the note (MIDI 60: 8)
            midi = 69 + 12 * math.log2(s["freq"] / 440) if s["freq"] > 0 else 60
            bright = co.mult >= 4                  # the metallic hat (carrier at 7x): the shortest
            per = 1 if bright else max(1, min(31, round(8 * 2 ** ((60 - midi) / 12))))
            vol = psg_music_vol(db)
            out.append((vol, per, None) if vol else (0, None, None))
    return out


def mod_level_waves(tracks, voices, waves, amp=0.0):
    """The SCC voices' waveforms: each patch's at its notes' median frequency, with the modulator at
    its median level 3 ticks into a note."""
    notes = {}
    for v in voices:
        if v is None:
            continue
        tr = tracks[v]
        for i, s in enumerate(tr):
            if s["trig"] and i + 3 < len(tr) and s["freq"] > 0:
                notes.setdefault(wave_key(s["patch"]), (s["patch"], []))[1].append((s["freq"], tr[i + 3]["mdb"]))
    for key, (patch, ns) in notes.items():
        if key not in waves:
            f = float(np.median([x[0] for x in ns]))
            m = float(np.median([x[1] for x in ns]))
            waves[key] = wave_of(patch, m, f, amp)


# ----- the streams -----

def encode(states, loop_at, kind, wave_ids, shared_from=None):
    """A voice's stream (bytes) and the offset of its loop's first record."""
    out = bytearray()
    loop_off = None
    cur = (None, None, None)
    i = 0
    n = len(states)
    while i < n:
        if i == loop_at:
            loop_off = len(out)
            cur = (None, None, None)            # (the loop's first record gives everything)
        vol, per, w = states[i]
        if shared_from is not None:
            w = shared_from[i]
        j = i + 1
        while j < n and j != loop_at and states[j][:2] == states[i][:2] and \
                (shared_from is None or shared_from[j] == shared_from[i]) and j - i < 255:
            j += 1
        ctl = vol & 15
        fields = b""
        if vol and per is not None and per != cur[1]:
            ctl |= 0x10
            fields += struct.pack("<H", per)
        if kind == "scc" and vol and w is not None and w != cur[2]:
            ctl |= 0x20
            fields += bytes([wave_ids[w]])
        out += bytes([j - i, ctl]) + fields
        cur = (vol, per if vol else cur[1], w if vol and w is not None else cur[2])
        i = j
    out += b"\x00"
    return bytes(out), loop_off


def find_intro(states_all, loop_len):
    """The first tick from which every voice's state repeats `loop_len` ticks later (the last
    mismatch's tick + 1). The capture's last tick is not compared: the next command can come in
    the middle of its writes (map 7's $37 in the Makefile's capture: half its voices' notes cut)."""
    n = len(states_all[0])
    last = -1
    for k in range(n - loop_len - 1):
        if any(st[k] != st[k + loop_len] for st in states_all):
            last = k
    if last + 1 > n - 2 * loop_len:
        bad = [i for i, st in enumerate(states_all) if st[last] != st[last + loop_len]]
        raise SystemExit(f"no loop of {loop_len} ticks: voices {bad} differ at tick {last} of {n}")
    return last + 1


def own_loop(states, intro, end):
    """(HW62) A voice's states up to its own loop's end and the loop's first tick. The loop is the shortest part of the tune's that
    the voice repeats, from a tick where a note begins (its first record gives the period in any case); a voice that never sounds:
    one record of 255 ticks."""
    if not any(s[0] for s in states[:end]):
        return states[:255], 0
    loop = end - intro
    at = [states[k] if k < end else states[intro + (k - intro) % loop] for k in range(end + 2 * loop)]
    p = next(p for p in range(1, loop + 1) if loop % p == 0 and all(at[k] == at[k + p] for k in range(intro, end)))
    first = next((k for k in range(intro, intro + p) if at[k][0] and (k == 0 or at[k][1:] != at[k - 1][1:])), intro)
    return at[:first + p], first


def section_of(spec, k, loop):
    """The section, (tick, voice) or (tick, voice, dB: its own gain, else the tune's for that voice),
    that a voice's sections give at tick k (its place in the loop)."""
    p = k % loop
    return [s for s in spec if s[0] <= p][-1]


def section_gain(tune, s):
    return s[2] if len(s) > 2 else tune.gain.get(s[1].partition(":")[0], 0.0)


def convert(path, code):
    tune = TUNES[code]
    writes, cmds = load(path)
    seg, period = segment(writes, cmds, code & 0xFF)
    ks = [w[1] for w in seg if w[2] in ("opl", "opn")]
    k0, k1 = min(ks), max(ks) + 1 + tune.tail
    tracks_raw = opl_ticks(seg, k0, k1, period)
    tracks = {f"opl{c}": tracks_raw[c] for c in range(9)}
    opn = opn_ticks(seg, k0, k1, period)
    tracks.update({f"opn{c}": opn[c] for c in range(3)})
    n = len(tracks["opl0"])
    scc_names = []
    for i, v in enumerate(tune.scc):            # (a voice in sections: its notes as one track, so that
        if isinstance(v, tuple):                # each patch's waveform comes from its sections' notes)
            tracks[f"scc{i}"] = [tracks[section_of(v, k, tune.loop)[1]][k] for k in range(n)]
            v = f"scc{i}"
        scc_names.append(v)
    waves = {}
    mod_level_waves(tracks, scc_names, waves, tune.amp)
    states = []
    kinds = []
    for v in tune.scc:
        if v is None:                           # (the effects' channel: silent)
            states.append([(0, None, None)] * n)
        elif isinstance(v, tuple):              # (each section's voice with its gain)
            per = {s: voice_states(tracks[s[1]], "scc", waves, section_gain(tune, s), tune.amp) for s in v}
            states.append([per[section_of(v, k, tune.loop)][k] for k in range(n)])
        else:
            states.append(voice_states(tracks[v], "scc", waves, tune.gain.get(v, 0.0), tune.amp))
        kinds.append("scc")
    for v in tune.psg:
        if v is None:                           # (a PSG voice left silent)
            kinds.append("tone")
            states.append([(0, None, None)] * n)
            continue
        if isinstance(v, tuple):
            noise = {s[1].partition(":")[2] for s in v}
            assert len(noise) == 1, f"${code:02X}: a PSG voice's sections are all tone or all noise"
            kinds.append("noise" if noise.pop() else "tone")
            per = {s: voice_states(tracks[s[1].partition(":")[0]], kinds[-1], waves, section_gain(tune, s))
                   for s in v}
            states.append([per[section_of(v, k, tune.loop)][k] for k in range(n)])
            continue
        name, _, noise = v.partition(":")
        kinds.append("noise" if noise else "tone")
        if name.startswith("opn"):
            states.append(opn_states(tracks[name], tune.gain.get(name, 0.0), bool(noise)))
        else:
            states.append(voice_states(tracks[name], kinds[-1], waves, tune.gain.get(name, 0.0)))
    # SCC voice 4 plays voice 3's waveform: the latest one voice 3 set
    shared = []
    last = None
    for k in range(len(states[3])):
        if states[3][k][2] is not None:
            last = states[3][k][2]
        shared.append(last if last is not None else states[4][k][2])
    # a voice 4 note before voice 3 ever played: its own until then
    loop = tune.loop
    ratio = period / VBL_NTSC                   # a slow tune ($32: 36.9 ms a tick; F13c: the entry's $3D,
    if ratio > 1.2:                             # 21.1 ms, played 27 % quick before) resampled to the
        n = len(states[0])                      # 60 Hz VBL, the player's tick (one a VBL; at 50 Hz the
                                                # header's step adds the rest). The others lie within 5 %
        idx = [min(n - 1, int(j / ratio)) for j in range(int(n * ratio))]
        states = [[st[i] for i in idx] for st in states]
        shared = [shared[i] for i in idx]
        loop = round(loop * ratio)
        period = VBL_NTSC
    intro = find_intro([[s[:2] for s in st] for st in states], loop)
    end = intro + loop
    states = [st[:end] for st in states]
    shared = shared[:end]
    used = []
    for st in states[:4]:
        for vol, per, w in st:
            if w is not None and w not in used:
                used.append(w)
    for w in shared:
        if w is not None and w not in used:
            used.append(w)
    wave_ids = {w: i for i, w in enumerate(used)}
    streams = []
    for i, st in enumerate(states):
        if tune.own:
            assert i != 4 or not any(s[0] for s in st), "own loops: SCC voice 4 plays voice 3's waveform, the tune's loop alone keeps them together"
            streams.append(encode(*own_loop(st, intro, end), kinds[i], wave_ids))
            continue
        streams.append(encode(st, intro, kinds[i], wave_ids, shared if i == 4 else None))
    return dict(tune=tune, period=period, intro=intro, end=end, streams=streams, kinds=kinds,
                waves=[waves[w][0] for w in used], wave_ids=wave_ids, states=states, shared=shared)


# ----- the MSX's rendering (what msx/sound.asm plays) -----

PSG_LEVEL = [0.0] + [10 ** (-(15 - v) * 3 / 20) for v in range(1, 16)]


def decode(stream, loop_off, ticks):
    """A stream's (vol, period, wave number) per tick, looping."""
    out = []
    p = 0
    vol, per, w = 0, 0, 0
    while len(out) < ticks:
        d = stream[p]
        if d == 0:
            if stream[loop_off] == 0:           # (an empty stream: silent)
                return out + [(0, 0, 0)] * (ticks - len(out))
            p = loop_off
            continue
        ctl = stream[p + 1]
        p += 2
        vol = ctl & 15
        if ctl & 0x10:
            per = stream[p] | stream[p + 1] << 8
            p += 2
        if ctl & 0x20:
            w = stream[p]
            p += 1
        out += [(vol, per, w)] * d
    return out[:ticks]


def render(conv, seconds, tick_s):
    """The MSX's output: the SCC's 5 voices (voice 4 on voice 3's waveform) and the PSG's 3."""
    ticks = int(seconds / tick_s)
    spt = RATE * tick_s
    n = int(ticks * spt)
    mix = np.zeros(n)
    waves = [np.array(w, float) / 128 for w in conv["waves"]]
    for i, (stream, loop_off) in enumerate(conv["streams"]):
        st = decode(stream, loop_off, ticks)
        kind = conv["kinds"][i]
        out = np.zeros(n)
        ph = 0.0
        rng = np.random.default_rng(i)
        lfsr_state = 1
        for k, (vol, per, w) in enumerate(st):
            a, b = int(k * spt), int((k + 1) * spt)
            if not vol:
                continue
            m = b - a
            if kind == "scc":
                f = SCC_CLOCK / (32 * (per + 1))
                idx = (ph + np.arange(m) * f * 32 / RATE).astype(np.int64) % 32
                ph = (ph + m * f * 32 / RATE) % 32
                wv = waves[w if i != 4 else w]
                out[a:b] = wv[idx] * vol / 15
            elif kind == "tone":
                f = PSG_CLOCK / (16 * per)
                x = (ph + np.arange(m) * f / RATE) % 1.0
                ph = (ph + m * f / RATE) % 1.0
                out[a:b] = np.where(x < 0.5, 1.0, -1.0) * PSG_LEVEL[vol]
            else:
                f = PSG_CLOCK / (16 * per)          # noise clock: a new random bit at f
                hold = max(1, int(RATE / f))
                bits = rng.choice([-1.0, 1.0], m // hold + 2)
                out[a:b] = np.repeat(bits, hold)[:m] * PSG_LEVEL[vol]
        mix += out * (SCC_W if kind == "scc" else PSG_W)
    return mix


def write_wav(path, x, rate=RATE):
    x = np.clip(x / max(1e-9, np.abs(x).max()) * 0.9, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((x * 32000).astype("<i2").tobytes())


def arcade_cut(capture, code, seconds, out):
    """The arcade's own recording of the tune (the capture's sound.wav) from its command on."""
    writes, cmds = load(capture)
    t0 = next(c[0] for c in cmds if c[2] == code)
    wav = Path(capture).with_name("sound.wav")
    with wave.open(str(wav), "rb") as w:
        rate, ch = w.getframerate(), w.getnchannels()
        w.setpos(int(t0 * rate))
        x = np.frombuffer(w.readframes(int(seconds * rate)), "<i2").astype(float)
    if ch == 2:
        x = x.reshape(-1, 2).mean(1)
    write_wav(out, x, rate)


def main(argv):
    if len(argv) == 6 and argv[1] == "preview":
        code = int(argv[3], 16)
        conv = convert(argv[2], code)
        secs = float(argv[4])
        out = Path(argv[5])
        out.parent.mkdir(parents=True, exist_ok=True)
        write_wav(f"{out}_msx_ntsc.wav", render(conv, secs, VBL_NTSC))
        write_wav(f"{out}_msx_arcade_tempo.wav", render(conv, secs, conv["period"]))
        arcade_cut(argv[2], code, secs, f"{out}_arcade.wav")
        sizes = [len(s) for s, _ in conv["streams"]]
        print(f"{conv['tune'].name}: tick {conv['period'] * 1000:.2f} ms, intro {conv['intro']} + loop "
              f"{conv['tune'].loop} ticks, {len(conv['waves'])} waveforms, streams {sizes} = {sum(sizes)} bytes")
        return 0
    if len(argv) == 4 and argv[1] == "build":
        build(argv[2], argv[3])
        return 0
    if len(argv) == 5 and argv[1] == "build" and argv[2] == "--maps":
        build(argv[3], argv[4], maps=True)
        return 0
    if len(argv) == 6 and argv[1:4] == ["build", "--maps", "--v9k"]:
        build(argv[4], argv[5], maps=True, v9k=True)
        return 0
    if len(argv) == 6 and argv[1] == "calibrate":
        rows = calibrate(argv[2], argv[3], int(argv[4], 16), float(argv[5]))
        off = max(r[2] - r[3] for r in rows)
        print("voice      MSX dB  arcade dB  MSX-arcade(rel)  centroid MSX / arcade Hz")
        for i, name, m, a, cm, ca in rows:
            print(f"{i} {name:6s} {m:7.1f} {a:9.1f} {m - a - off:10.1f}      {cm:7.0f} / {ca:7.0f}")
        return 0
    print(__doc__.strip().splitlines()[-2], file=sys.stderr)
    return 2



# ----- calibration against the arcade's voices alone (make sound with masks: tools/mamesound.lua) -----

def wav_span(wav, t0, seconds):
    with wave.open(str(wav), "rb") as w:
        rate, ch = w.getframerate(), w.getnchannels()
        w.setpos(int(t0 * rate))
        x = np.frombuffer(w.readframes(int(seconds * rate)), "<i2").astype(float) / 32768
    if ch == 2:
        x = x.reshape(-1, 2).mean(1)
    return x, rate


def centroid(x, rate):
    n = 4096
    S = np.zeros(n // 2 + 1)
    for s in range(0, len(x) - n, n):
        S += np.abs(np.fft.rfft(x[s:s + n] * np.hanning(n)))
    f = np.fft.rfftfreq(n, 1 / rate)
    return float((S * f).sum() / max(1e-12, S.sum()))


def calibrate(tune_capture, voices_capture, code, seconds):
    """Each MSX voice's level and brightness against its arcade voice alone (the masks' runs in
    `voices_capture`, `seconds` from each send)."""
    conv = convert(tune_capture, code)
    tune = conv["tune"]
    writes, cmds = load(voices_capture)
    wav = Path(voices_capture).with_name("sound.wav")
    sends = [c for c in cmds if c[2] == code]
    # the runs: voice 0..8 alone, in order, and one with all voices before or after them (the
    # loudest of the ten is that one)
    if len(sends) > 9:
        lv = [np.sqrt(np.mean(wav_span(wav, t0, seconds)[0] ** 2)) for t0, _k, _c in sends[:10]]
        sends = sends[1:10] if int(np.argmax(lv)) == 0 else sends[:9]
    arcade = {}
    for c, (t0, _k, _code) in enumerate(sends[:9]):
        x, rate = wav_span(wav, t0, seconds)
        arcade[f"opl{c}"] = (np.sqrt(np.mean(x ** 2)), centroid(x, rate))
    names = [v if isinstance(v, str) else None for v in tune.scc] + \
        [v.split(":")[0] if isinstance(v, str) else None for v in tune.psg]    # (voices in sections: none)
    ticks = int(seconds / conv["period"])
    rows = []
    for i, name in enumerate(names):
        if name is None or name not in arcade:    # (the YM2203's voices: no masked runs)
            continue
        one = dict(conv)
        one["streams"] = [s if j == i else (b"\x00", 0) for j, s in enumerate(conv["streams"])]
        x = render(one, seconds, conv["period"])
        rms = np.sqrt(np.mean(x ** 2))
        a_rms, a_c = arcade[name]
        rows.append((i, name, 20 * math.log10(max(1e-9, rms)), 20 * math.log10(max(1e-9, a_rms)), centroid(x, RATE), a_c))
    return rows


# ----- the ROM's blob (msx/sound.asm reads it) -----

BANK = 8192
PAGE = 6144                   # the bytes of a bank the music uses: A000h-B7FFh. It reads them with bank
                              # 3Fh at 9000h (the SCC on), and the MSX Pico+ then shows the SCC's
                              # registers at B800h-BFFFh too (robocop2's docs/PICO_CACHE.md): its tunes
                              # read there came out as the SCC's bytes (test36-39)
MUSIC = [0x33, 0x38, 0x32, 0x3C, 0x31]    # the MSX's tunes 1, 2, ... (msx/sound.asm: mus_q)
MUSIC_MAPS = [0x35, 0x37, 0x3A, 0x39, 0x3D]   # tunes 6-10 after them (10: F13b's name entry, $3D) (`build --maps`): maps 2, 4 and 6, map 7,
                                          # the bonus round, map 7's $39. They need the Makefile's TUNELIST
                                          # with 35:300,37:300,3a:120,39:120 after 31:60 (tunes 1-5's
                                          # capture and bytes stay the same) and room for the blob's 10
                                          # banks (3 without them)
MUSIC_V9K = [ARREST]                      # (HW62) tune 11, the V9990 edition's alone (`build --maps --v9k`), after them all: no other
                                          # tune moves. With an OPL the number 11 is the jingle $3B (tools/opl4/opl4music.py)


def phys(o):
    """A place in the tunes (PAGE bytes a bank) as an offset in the blob (BANK bytes a bank)."""
    return o // PAGE * BANK + o % PAGE


def build(capture, out_dir, maps=False, v9k=False):
    """build/conv/music.bin and music_tab.inc (msx/sound.asm's; not music.inc, which tools/mkrom.py
    would add to the main code's rom.inc): each tune a header (its voices' kinds, channels, streams'
    and loops' offsets from the blob's start: bank MUS_BANK + offset / 8192, address A000h +
    offset % 8192), its waveforms (32 bytes each, inside one bank) and its streams; each bank holds
    PAGE bytes (msx/sound.asm's rd goes on at the next bank's A000h past B7FFh). With `maps`, the
    other maps' tunes (MUSIC_MAPS) after MUSIC's; with `v9k`, MUSIC_V9K's after those."""
    blob = bytearray()
    table = []
    notes = []
    for code in MUSIC + (MUSIC_MAPS if maps else []) + (MUSIC_V9K if v9k else []):
        conv = convert(capture, code)
        nv = len(conv["streams"])
        hdr_len = 4 + nv * 8
        waves = b"".join(bytes(x & 0xFF for x in w) for w in conv["waves"])
        need = hdr_len + len(waves)
        if len(blob) // PAGE != (len(blob) + need - 1) // PAGE:     # (header and waves in one bank)
            blob += bytes(PAGE - len(blob) % PAGE)
        start = len(blob)
        at = start + need
        voices = []
        for i, (stream, loop_off) in enumerate(conv["streams"]):
            kind = conv["kinds"][i]
            kc = {"scc": 0, "tone": 1, "noise": 2}[kind]
            ch = i if kind == "scc" else i - 5
            voices.append((kc, ch, at, at + loop_off))
            at += len(stream)
        # the 50 Hz step: ticks a PAL VBL above one, x 256 (the arcade's tempo; 60 Hz: one a VBL)
        pal = max(0, min(255, round((VBL_PAL / conv["period"] - 1) * 256)))
        hdr = bytes([nv, pal, len(conv["waves"]), 0])
        for kc, ch, so, lo in voices:
            hdr += bytes([kc, ch]) + phys(so).to_bytes(3, "little") + phys(lo).to_bytes(3, "little")
        blob += hdr + waves
        for stream, _ in conv["streams"]:
            blob += stream
        table.append(phys(start))
        notes.append(f"; tune {len(table)}: ${code & 0xFF:02X} {conv['tune'].name}, {at - start} bytes, tick "
                     f"{conv['period'] * 1000:.2f} ms, intro {conv['intro']} + loop {conv['end'] - conv['intro']} ticks")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    image = bytearray()
    for k in range((len(blob) + PAGE - 1) // PAGE):
        image += blob[k * PAGE:(k + 1) * PAGE].ljust(PAGE, b"\0") + bytes(BANK - PAGE)
    (out / "music.bin").write_bytes(bytes(image))
    lines = ["; generated by tools/msxmusic.py: the tunes in blob MUS (msx/sound.asm)"] + notes + [
        f"MUS_TUNES:  equ {len(table)}",
        "mus_tab:                ; each tune's header: its offset in the blob (3 bytes)"]
    lines += [f"        db {t & 255}, {(t >> 8) & 255}, {t >> 16}" for t in table]
    (out / "music_tab.inc").write_text("\n".join(lines) + "\n")
    print(f"{out / 'music.bin'}: {len(table)} tunes, {len(blob)} bytes in {len(image) // BANK} banks")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
