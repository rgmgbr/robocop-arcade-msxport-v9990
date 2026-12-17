# tools/v9k/m2van/m2van_tcmp.py (m2van, 2026-12-17): the tick-by-tick logic of two runs of a course (m2c_log.txt's
# T lines without the time field), the first difference, and the records made at another tick (N lines).
#     m2van_tcmp.py BASE_RUN AFTER_RUN COURSE [COURSE ...]   (each RUN/COURSE/m2c_log.txt)
import sys, os
def load(d):
    T, N = {}, {}
    for l in open(os.path.join(d, 'm2c_log.txt')):
        f = l.split()
        if not f: continue
        if f[0] == 'T': T[int(f[1])] = f[3:]
        elif f[0] == 'N': N.setdefault(int(f[2]), int(f[1]))
    return T, N
a, b = sys.argv[1], sys.argv[2]
for k in sys.argv[3:]:
    Ta, Na = load(os.path.join(a, k)); Tb, Nb = load(os.path.join(b, k))
    common = sorted(set(Ta) & set(Tb))
    first = next((t for t in common if Ta[t] != Tb[t]), None)
    diffN = sorted(r for r in set(Na) | set(Nb) if Na.get(r) != Nb.get(r))
    print(f"{k}: ticks A {len(Ta)} B {len(Tb)}; T lines equal to tick {first - 1 if first else common[-1]}" +
          (f"; first difference at {first}: A {' '.join(Ta[first][:14])} | B {' '.join(Tb[first][:14])}" if first else " (all common ticks equal)"))
    print(f"   records made at another tick: {len(diffN)}: " + " ".join(f"{r}:{Na.get(r,'-')}->{Nb.get(r,'-')}" for r in diffN[:40]))
