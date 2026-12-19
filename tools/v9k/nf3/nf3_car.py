#!/usr/bin/env python3
"""nf3_car.py: the police car at round 5's start, round 4's way (tools/v9k/jy3/jy3_car.py): cells of its own in bank 1, whose free entries its
band writes from window line 120 on. Here it stands 17 lines lower in the window than on round 4: its last line is 203, not 187.

    build(banks, start) -> jy3_car.py's dict; start: nf3_hud.py's Play.start, what the rest shows there while the car is on the screen"""
import json
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import jy3_car as CAR4  # noqa: E402

BAND = (120, 204)


def build(banks, start, bank=1):
    """Round 4's builder with round 5's lines and palette (its own file stays as it is: round 4's data are made again when it changes)."""
    keep = CAR4.BAND, CAR4.J.Run
    CAR4.BAND, CAR4.J.Run = BAND, lambda name: types.SimpleNamespace(pal=C.pal())
    try:
        return CAR4.build(banks, start, bank)
    finally:
        CAR4.BAND, CAR4.J.Run = keep


if __name__ == "__main__":
    import nf3_bank0 as B0
    import nf3_hud as H
    import nf3_sprites as S
    f = B0.fit(range(1), kicks=5)
    b = S.build(f)
    p = H.Play(b, f)
    for bank in (1, 2, 3):
        r = build(b.m4.banks(), p.start, bank)
        print(bank, "free", r["free"], "swapped", r["swapped"], "loss", r["loss"], json.dumps(r["runs"]))
