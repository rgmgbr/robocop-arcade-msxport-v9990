#!/usr/bin/env python3
"""games.py PREFIX --as PREFIX [chance.py's other options] (ot0, 2026-12-23): tools/v9k/sim/chance.py's games by chance on two builds, with the keys at moments that both have in common. There
each pause between two keys is counted from where the machine stopped, and it stops behind an instruction: a front that takes some microseconds more or less (a stream read from another place)
moves every key after it by up to 50 microseconds, and a key that comes just as a tick reads the joystick is then seen by one build and not by the other: the two plays part for good, and
neither is wrong. Here the pauses are counted on a clock of their own. What a game still differs in is the program's own. Exit 1 as there."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "sim")]
import chance  # noqa: E402
from machine import Machine  # noqa: E402


class Clocked(Machine):
    clock = 0.0

    def run(self, sec=None, until=None, steps=4_000_000_000):
        self.clock = until if until is not None else self.clock + sec
        return super().run(until=self.clock, steps=steps)


if __name__ == "__main__":
    chance.Machine = Clocked
    sys.exit(chance.main())
