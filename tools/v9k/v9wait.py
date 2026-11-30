#!/usr/bin/env python3
"""Wait for a run's result file with a deadline (K3d): v9wait.py FILE SECONDS. Exit 0 and print it when it appears,
4 at the deadline (every wait has a deadline: the project's rule)."""
import os
import sys
import time

path, limit = sys.argv[1], float(sys.argv[2])
end = time.time() + limit
while time.time() < end:
    if os.path.exists(path) and os.path.getsize(path):
        time.sleep(0.5)
        print(open(path).read().strip())
        sys.exit(0)
    time.sleep(2)
print(f"v9wait: {path}: none after {limit:.0f} s")
sys.exit(4)
