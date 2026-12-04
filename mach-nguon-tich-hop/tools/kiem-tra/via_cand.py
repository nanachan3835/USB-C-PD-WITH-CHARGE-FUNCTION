"""Đề xuất vị trí via GND nối mảnh B.Cu (Q8) với thân F.Cu. argv: board plugin"""
import sys
sys.path.insert(0, sys.argv[2])
from kipi.sources import registry
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
snap = registry.open_board(sys.argv[1]).load()
z = [z for z in snap.zones if z.net == "GND"][0]
B = [Polygon(p.outline, p.holes) for p in z.filled[34]]
F = [Polygon(p.outline, p.holes) for p in z.filled[3]]
isl = [b for b in B if b.area < 200 and b.area > 100][0]
fmain = max(F, key=lambda g: g.area)
for fp in snap.footprints:
    if fp.reference in ("Q8", "Q7", "R37", "U6"): print(fp.reference, fp.position, fp.side)
for p in snap.pads:
    if p.footprint == "Q8": print("  Q8 pad", p.number, p.net, p.position, list(p.shapes))
R_VIA, CL = 0.305, 0.2
# vật cản khác net ở mọi lớp (via xuyên 4 lớp)
obs = []
for t in snap.tracks:
    if t.net != "GND": obs.append(LineString([t.start, t.end]).buffer(t.width_mm/2))
for v in snap.vias:
    obs.append(Point(v.position).buffer(v.diameter_mm/2 + (0 if v.net=="GND" else 0)))
for p in snap.pads:
    if p.net != "GND":
        for polys in p.shapes.values():
            for q in polys: obs.append(Polygon(q.outline))
    if p.drill_mm and p.drill_mm[0] > 0: obs.append(Point(p.position).buffer(p.drill_mm[0]/2))
for zz in snap.zones:
    if zz.net != "GND":
        for lay, polys in zz.filled.items():
            if lay in (3, 34):
                for q in polys: obs.append(Polygon(q.outline, q.holes))
O = unary_union(obs).buffer(CL + R_VIA)
ok = isl.buffer(-R_VIA).intersection(fmain.buffer(-R_VIA)).difference(O)
print("vùng đặt via hợp lệ: %.2f mm²" % ok.area)
q8s = [Point(p.position) for p in snap.pads if p.footprint == "Q8" and p.net == "GND"]
cands = []
import numpy as np
x0, y0, x1, y1 = ok.bounds
for x in np.arange(round(x0*4)/4, x1, 0.25):
    for y in np.arange(round(y0*4)/4, y1, 0.25):
        pt = Point(x, y)
        if ok.contains(pt): cands.append((min(pt.distance(q) for q in q8s), x, y))
cands.sort()
chosen = []
for d, x, y in cands:
    if all(((x-a)**2 + (y-b)**2) ** 0.5 >= 1.0 for a, b in chosen):
        chosen.append((x, y)); print(f"  via đề xuất ({x:.2f}, {y:.2f}) cách chân S Q8 gần nhất {d:.2f} mm")
    if len(chosen) >= 4: break
