"""Tìm mảnh vùng GND không nối với thân chính. argv: board plugin_dir"""
import sys
sys.path.insert(0, sys.argv[2])
from kipi.sources import registry
from shapely.geometry import Polygon, Point, LineString
from shapely.strtree import STRtree

snap = registry.open_board(sys.argv[1]).load()
LN = {3: "F.Cu", 4: "GND1", 5: "PWR", 34: "B.Cu"}
EPS = 0.005
nodes = []          # (label, layer, geom)
def add(label, layer, g): nodes.append((label, layer, g.buffer(EPS)))

for z in snap.zones:
    if z.net != "GND": continue
    for lay, polys in z.filled.items():
        for i, p in enumerate(polys):
            g = Polygon(p.outline, [h for h in p.holes])
            add(f"ZONE {z.name} {LN[lay]} #{i}", lay, g)
zone_idx = list(range(len(nodes)))
for p in snap.pads:
    if p.net != "GND": continue
    for lay, polys in p.shapes.items():
        for q in polys:
            add(f"PAD {p.footprint}.{p.number}", lay, Polygon(q.outline))
        if p.drill_mm and p.drill_mm[0] > 0:
            pass
    # PTH: nối mọi lớp đồng
    if p.drill_mm and p.drill_mm[0] > 0:
        for lay in LN:
            if lay not in p.shapes:
                add(f"PAD {p.footprint}.{p.number}", lay, Point(p.position).buffer(p.drill_mm[0] / 2))
for v in snap.vias:
    if v.net != "GND": continue
    for lay in v.layers:
        add(f"VIA ({v.position[0]:.2f},{v.position[1]:.2f})", lay, Point(v.position).buffer(v.pad_mm.get(lay, v.diameter_mm) / 2))
for t in snap.tracks:
    if t.net != "GND": continue
    add(f"TRACK {LN[t.layer]} {t.start}->{t.end}", t.layer, LineString([t.start, t.end]).buffer(t.width_mm / 2))

# union-find: cùng nhãn (pad/via nhiều lớp) => nối; giao nhau cùng lớp => nối
par = list(range(len(nodes)))
def f(a):
    while par[a] != a:
        par[a] = par[par[a]]; a = par[a]
    return a
def u(a, b): par[f(a)] = f(b)
first = {}
for i, (lab, lay, g) in enumerate(nodes):
    if lab.startswith(("PAD", "VIA")):
        if lab in first: u(i, first[lab])
        else: first[lab] = i
for lay in LN:
    ids = [i for i, n in enumerate(nodes) if n[1] == lay]
    tree = STRtree([nodes[i][2] for i in ids])
    for k, i in enumerate(ids):
        for j in tree.query(nodes[i][2], predicate="intersects"):
            u(i, ids[j])

comps = {}
for i in range(len(nodes)): comps.setdefault(f(i), []).append(i)
zc = sorted({f(i) for i in zone_idx}, key=lambda c: -sum(nodes[i][2].area for i in comps[c] if i in zone_idx))
print(f"mảnh vùng: {len(zone_idx)}, nhóm liên thông chứa vùng: {len(zc)}, tổng nhóm GND: {len(comps)}")
for n, c in enumerate(zc):
    zs = [i for i in comps[c] if i in zone_idx]
    area = sum(nodes[i][2].area for i in zs)
    print(f"\n== Nhóm {n} ({'THÂN CHÍNH' if n == 0 else 'BỊ TÁCH'}) diện tích vùng {area:.1f} mm²")
    for i in zs:
        b = nodes[i][2].bounds
        if n > 0 or nodes[i][2].area > 50:
            print(f"   {nodes[i][0]}: {nodes[i][2].area:.2f} mm², bbox ({b[0]:.2f},{b[1]:.2f})-({b[2]:.2f},{b[3]:.2f})")
    if n > 0:
        labs = sorted({nodes[i][0] for i in comps[c] if i not in zone_idx})
        print("   phần tử trong nhóm:", labs)
# nhóm GND không có vùng (pad mồ côi)
orph = [c for c in comps if c not in zc]
for c in orph:
    labs = sorted({nodes[i][0] for i in comps[c]})
    print("\nGND KHÔNG CHẠM VÙNG:", labs)
