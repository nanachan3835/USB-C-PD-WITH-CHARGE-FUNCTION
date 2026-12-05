"""Tách kết quả DC của KiPI (cây nguồn đã giải) theo TỪNG NET / TỪNG LỚP (zone đồng).
argv: plugin_dir board tree_pkl out_json
"""
import sys, json, pickle
import numpy as np
sys.path.insert(0, sys.argv[1])
from kipi.sources import registry
from kipi.core.geometry.copper import net_layer_copper, contains_xy

snap = registry.open_board(sys.argv[2]).load()
tree = pickle.load(open(sys.argv[3], "rb"))
lname = {c.id: c.name for c in snap.stackup.copper}
pads = [(p.position[0], p.position[1], f"{p.footprint}.{p.number}", p.net) for p in snap.pads if p.footprint]
PX = np.array([[a, b] for a, b, _, _ in pads])
via_net = {v.id: v.net for v in snap.vias}
pad_net = {p.id: p.net for p in snap.pads}
pad_lbl = {p.id: f"{p.footprint}.{p.number}" for p in snap.pads}


def near(x, y, net=None, k=3):
    d = np.hypot(PX[:, 0] - x, PX[:, 1] - y)
    idx = np.argsort(d)
    out = []
    for i in idx:
        if net is None or pads[i][3] == net:
            out.append(f"{pads[i][2]}({d[i]:.1f}mm)")
        if len(out) >= k:
            break
    return out


res = {}
for gname, g in tree.groups.items():
    r = g.result
    m, f, sol = r.mesh, r.fields, r.solution
    P = m.points
    c = P[m.tris].mean(axis=1)
    tv = np.nanmean(sol.node_v[m.tris], axis=1)
    gd = {"kind": g.kind, "nets": {}}
    for net in sorted(g.nets):
        nd = {"layers": {}, "vias": {}}
        for lid in m.layers:
            sel = m.tri_layer == lid
            if not sel.any():
                continue
            geom = net_layer_copper(snap, net, lid)
            if geom.is_empty:
                continue
            inside = np.zeros(len(c), bool)
            inside[sel] = contains_xy(geom, c[sel, 0], c[sel, 1])
            if not inside.any():
                continue
            j = f.j_density[inside]
            ii = np.where(inside)[0]
            k = ii[int(np.nanargmax(j))]
            # điểm "nóng" thực (bỏ điểm kỳ dị góc pad): vị trí phân vị 99,5
            j995 = float(np.nanpercentile(j, 99.5))
            kk = ii[int(np.nanargmin(np.abs(j - j995)))]
            nd["layers"][lname[lid]] = dict(
                area_mm2=float(f.tri_area[inside].sum()), Jmax=float(j.max()),
                J99_5=j995, Jmean=float(np.average(j, weights=f.tri_area[inside])),
                P_mW=float(np.nansum(f.tri_power[inside]) * 1e3),
                Vmin=float(np.nanmin(tv[inside])), Vmax=float(np.nanmax(tv[inside])),
                hot_xy=[round(float(c[kk, 0]), 2), round(float(c[kk, 1]), 2)],
                hot_near=near(c[kk, 0], c[kk, 1], net))
        vs = [v for v in f.vias if (via_net.get(v.owner_id) or pad_net.get(v.owner_id)) == net]
        if vs:
            top = sorted(vs, key=lambda v: -abs(v.current))[:5]
            nd["vias"] = dict(n=len(vs), n_over_1A=sum(abs(v.current) > 1.0 for v in vs),
                              n_over_0_5A=sum(abs(v.current) > 0.5 for v in vs),
                              P_mW=float(sum(v.power for v in vs) * 1e3),
                              top=[dict(I=round(float(v.current), 3), kind=v.kind,
                                        what=pad_lbl.get(v.owner_id, "via"),
                                        xy=[round(v.position[0], 2), round(v.position[1], 2)],
                                        drill=v.drill_mm, near=near(v.position[0], v.position[1], k=3))
                                   for v in top])
        gd["nets"][net] = nd
    res[gname] = gd

json.dump(res, open(sys.argv[4], "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=float)
for gname, gd in res.items():
    print("==", gname)
    for net, nd in gd["nets"].items():
        for l, s in nd["layers"].items():
            print(f"  {net:12s} {l:5s} A={s['area_mm2']:7.1f} Jmax={s['Jmax']:6.1f} J99.5={s['J99_5']:6.1f} "
                  f"P={s['P_mW']:6.2f}mW V=[{s['Vmin']:.4f},{s['Vmax']:.4f}] hot {s['hot_xy']} {s['hot_near'][:2]}")
        if nd["vias"]:
            v = nd["vias"]
            print(f"  {net:12s} vias n={v['n']} >1A={v['n_over_1A']} >0.5A={v['n_over_0_5A']} top={[(t['I'], t['what'], t['near'][0]) for t in v['top'][:3]]}")
