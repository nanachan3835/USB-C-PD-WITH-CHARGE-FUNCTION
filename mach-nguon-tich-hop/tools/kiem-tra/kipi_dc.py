"""Giải DC IR drop bằng KiPI (không GUI) cho board mach-nguon-tich-hop.
argv: board.kicad_pcb  plugin_dir  out_prefix  [gnd]
Giả định trường hợp xấu nhất: chạy pin 3S (~11,1 V), xuất 5 V / 3 A ra J4.
  P_in buck = 15 W / 0,85 ≈ 17,6 W → I_bat ≈ 1,6 A.
"""
import sys, time
sys.path.insert(0, sys.argv[2])
from kipi.sources import registry
from kipi.dc.pi.model import PISetup
from kipi.dc.pi.tree import solve_tree

snap = registry.open_board(sys.argv[1]).load()

def pin(ref, net, *pins):
    return {"ref": ref, "net": net, "pins": list(pins)}

def vrm(name, out, v, gnd=None):
    return {"name": name, "output": out, "voltage": v, "kind": "source",
            "efficiency": 1.0, "quiescent_a": 0.0, "ground": gnd}

def load(name, sup, i, gnd=None):
    return {"name": name, "supply": sup, "current": i, "ground": gnd,
            "tol_min": -2.0, "tol_max": 2.0, "tol_pct": True}

IBAT, IOUT, ICHG, IUSB = 1.6, 3.0, 0.92, 1.7
G_U5 = pin("U5", "GND", "3", "5")
G_Q8 = pin("Q8", "GND", "1", "2", "3")
G_J4 = pin("J4", "GND", "A12", "B12")
G_J1 = pin("J1", "GND", "A1", "A12", "B1", "B12")
G_U4 = pin("U4", "GND", "2", "3", "7", "10")

d = {
 "vrms": [
  vrm("BAT_J6", pin("J6", "/BAT+", "1"), 11.1),
  vrm("F1_out", pin("F1", "/P+", "2"), 11.1),
  vrm("Q3_out", pin("Q3", "/VSYS", "1", "2", "3"), 11.0),
  vrm("U5_out", pin("U5", "+5V", "4"), 5.0, G_U5),
  vrm("L3_out", pin("L3", "/+5V_OUT", "2"), 5.0, G_U5),
  vrm("U5_sw", pin("U5", "/BUCK_SW", "2"), 5.0),
  vrm("Bminus_J6", pin("J6", "/B-", "2"), 1.0),
  vrm("Q7_mid", pin("Q7", "/BMS_MID", "5", "6", "7", "8"), 1.0),
  vrm("USB_J1", pin("J1", "+V_USB", "A4", "A9", "B4", "B9"), 20.0),
  vrm("D3_chg", pin("D3", "/CHG_SW", "1"), 13.0),
  vrm("L1_csp", pin("L1", "/CHG_CSP", "2"), 12.6),
 ],
 "loads": [
  load("F1_in", pin("F1", "/BAT+", "1"), IBAT),
  load("Q3_in", pin("Q3", "/P+", "5", "6", "7", "8"), IBAT),
  load("U5_vin", pin("U5", "/VSYS", "1"), IBAT),
  load("L3_in", pin("L3", "+5V", "1"), IOUT),
  load("J4_vbus", pin("J4", "/+5V_OUT", "A9", "B9"), IOUT, G_J4),
  load("L2_sw", pin("L2", "/BUCK_SW", "1"), IOUT),
  load("R37_shunt", pin("R37", "/B-", "1"), IBAT),
  load("Q8_mid", pin("Q8", "/BMS_MID", "5", "6", "7", "8"), IBAT),
  load("Q2_chg", pin("Q2", "+V_USB", "1", "2", "3"), 0.7),
  load("D5_vsys", pin("D5", "+V_USB", "2"), 1.0),
  load("U4_vcc", pin("U4", "+V_USB", "15"), 0.01),
  load("L1_sw", pin("L1", "/CHG_SW", "1"), ICHG),
  load("R15_csp", pin("R15", "/CHG_CSP", "1"), ICHG),
 ],
 "via_current_limit_a": 1.0,
}

if len(sys.argv) > 4 and sys.argv[4] == "gnd":
    d = {"vrms": [vrm("Q8_gnd", pin("Q8", "GND", "1", "2", "3"), 1.0)],
         "loads": [load("U5_gnd", pin("U5", "GND", "3", "5"), IBAT)],
         "via_current_limit_a": 1.0}
setup = PISetup.from_dict(d)
t = time.time()
res = solve_tree(snap, setup)
print(f"solve {time.time()-t:.1f}s, warnings: {res.warnings}")
print("\n== LOADS")
for l in res.loads:
    print(f"{l.name:10s} grp={l.group:12s} I={l.current:5.2f}A nom={l.nominal:6.3f} "
          f"Vsup={l.v_supply:7.4f} Vgnd={l.v_ground if l.v_ground is None else round(l.v_ground,4)} "
          f"drop={l.drop*1000:7.1f}mV ({l.drop_pct:.2f}%) {l.verdict} {l.status}")
print("\n== VRMS")
for v in res.vrms:
    print(f"{v.name:10s} grp={v.group:12s} Iout={v.i_out:5.2f}A Vout={v.v_out:.4f} Vgnd={v.v_ground}")
print("\n== GROUPS")
for name, g in res.groups.items():
    r = g.result
    attrs = [a for a in dir(r) if not a.startswith("_")]
    print(f"[{name}] kind={g.kind} nets={g.nets} conv={g.converged}")
    if name == list(res.groups)[0]: print("   attrs:", attrs)
import pickle
pickle.dump(res, open(sys.argv[3], "wb"))

import numpy as np
print("\n== MẬT ĐỘ DÒNG / TỔN HAO / VIA theo nhóm")
for name, g in res.groups.items():
    f = g.result.fields
    j = f.j_density
    top = sorted(f.vias, key=lambda v: -abs(v.current))[:3]
    vs = ", ".join(f"{v.current:.2f}A@({v.position[0]:.2f},{v.position[1]:.2f}) d={v.drill_mm}" for v in top)
    print(f"[{name:10s}] Jmax={np.nanmax(j) if len(j) else 0:7.1f} A/mm² J99={np.nanpercentile(j,99) if len(j) else 0:6.1f} "
          f"P={np.nansum(f.tri_power)*1000:6.1f} mW  nvia={len(f.vias)} top: {vs}")
from kipi.dc.pi.report import via_rows, export_csv
try:
    rows = via_rows(res, snap, 1.0)
    bad = [r for r in rows if getattr(r, "passed", True) is False]
    print("via vượt 1 A:", len(bad), bad[:5])
except Exception as e:
    print("via_rows lỗi:", e)
try:
    out = sys.argv[3] + "_csv"
    import os; os.makedirs(out, exist_ok=True)
    print("csv:", export_csv(res, snap, out, stem="kipi"))
except Exception as e:
    print("export_csv lỗi:", e)
