"""Độ dài và độ rộng dây theo net. argv: board plugin"""
import sys, math, collections
sys.path.insert(0, sys.argv[2])
from kipi.sources import registry
snap = registry.open_board(sys.argv[1]).load()
LN = {3: "F", 4: "In1", 5: "In2", 34: "B"}
PWR = ["+V_USB","/VSYS","/BAT+","/P+","/B-","/BMS_MID","/BMS_N","/+5V_OUT","+5V","+3V3","/BUCK_SW","/CHG_SW","/CHG_CSP","Net-(D3-A)","GND"]
L = collections.defaultdict(lambda: collections.defaultdict(float)); W = collections.defaultdict(list); N = collections.Counter()
for t in snap.tracks:
    l = math.dist(t.start, t.end)
    L[t.net][LN[t.layer]] += l; W[t.net].append(t.width_mm); N[t.net] += 1
V = collections.Counter(v.net for v in snap.vias)
tot = sum(sum(d.values()) for d in L.values())
print(f"Tổng: {len(snap.tracks)} đoạn, {tot:.1f} mm dây, {len(snap.vias)} via")
print(f"{'net':14s} {'đoạn':>5s} {'tổng mm':>8s}  {'theo lớp':30s} {'W min-max mm':>13s} {'via':>4s}")
for n in PWR:
    if n not in L and not V[n]: print(f"{n:14s} (không có dây)  via={V[n]}"); continue
    by = " ".join(f"{k}:{v:.1f}" for k, v in sorted(L[n].items()))
    w = W[n] or [0]
    print(f"{n:14s} {N[n]:5d} {sum(L[n].values()):8.1f}  {by:30s} {min(w):5.2f}-{max(w):5.2f} {V[n]:4d}")
sig = sorted(((sum(d.values()), n) for n, d in L.items() if n not in PWR), reverse=True)[:8]
print("\nDây tín hiệu dài nhất:"); [print(f"  {n:16s} {l:6.1f} mm  lớp {dict((k, round(v,1)) for k, v in L[n].items())}") for l, n in sig]
