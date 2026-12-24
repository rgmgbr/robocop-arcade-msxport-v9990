#!/usr/bin/env python3
"""The verdict of tools/v9k/hr1/pause.tcl's run (HR1, 2026-12-20): pause.py FOLDER. Exit 1 when the firmware's interrupt routine ran after the game's
start or held it, or when the run did not go through every round with the PAUSE key's flip-flop set."""
import re
import sys
from pathlib import Path

ROUNDS = [1, 2, 3, 4, 5, 6, 7, 8, 9]                                        # (6 from step R6, test ROM 64, on; 7 from om4s; 8 from ck8b; 9 from ots)


def verdict(text):
    """(faults, summary) of a bn_log.txt"""
    bad, on = [], re.search(r"^t (\S+) PAUSE on", text, re.M)
    if not on:
        return ["the flip-flop was never set"], ""
    after = [ln for ln in text.splitlines() if ln.startswith("t ") and float(ln.split()[1]) >= float(on[1])]
    for word, what in (("KEYINT", "runs of the firmware's interrupt routine"), ("HANG", "holds")):
        n = [ln for ln in after if f" {word} " in ln]
        if n:
            bad.append(f"{len(n)} {what}, the first at {n[0].split()[1]} s")
    seen = []
    for ln in after:
        m = re.search(r" sec map \d+ round (\d+) ", ln)
        if m and int(m[1]) and (not seen or seen[-1] != int(m[1])):
            seen.append(int(m[1]))
    if seen != ROUNDS:
        bad.append(f"the rounds gone through: {seen}, not {ROUNDS}")
    if not re.search(r" sec map 0 round 0 ", "\n".join(after[-12:])):
        bad.append("the run did not come back to the front")
    nim = sum(" NIM " in ln for ln in after)
    if not nim:
        bad.append("the neutral routine never ran: the check saw nothing")
    return bad, f"rounds {seen}, the neutral routine {nim} times"


if __name__ == "__main__":
    faults, line = verdict((Path(sys.argv[1]) / "bn_log.txt").read_text())
    print(line)
    for f in faults:
        print("FAULT:", f)
    print("PASS" if not faults else "FAIL")
    sys.exit(1 if faults else 0)
