"""Chạy KiPI headless: DC (điện-nhiệt) + AC + Coupled Noise, xuất báo cáo HTML/PDF/CSV của KiPI.
argv: board plugin_dir out_dir scenario(A|B) [steps=dc,ac,noise]
"""
import sys, json, time, copy, pickle
from pathlib import Path
sys.path.insert(0, sys.argv[2])
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from qtpy.QtWidgets import QApplication
_app = QApplication.instance() or QApplication(["kipi"])
from kipi.sources import registry
from kipi.dc.pi.model import PISetup
from kipi.core.progress import ProgressReporter
import setups

board, out, sc = sys.argv[1], Path(sys.argv[3]), sys.argv[4]
steps = (sys.argv[5] if len(sys.argv) > 5 else "dc,ac,noise").split(",")
out.mkdir(parents=True, exist_ok=True)
prog = ProgressReporter()
snap = registry.open_board(board).load()
summary = {"scenario": sc}
IMG = out.parent / "anh-thong-so"; IMG.mkdir(exist_ok=True)

def gui_save(widget, path, w=1500, h=850):
    """Xuất ảnh bằng hàm save_png của chính widget KiPI (như nút Save image)."""
    try:
        widget.resize(w, h); widget.show(); _app.processEvents()
        if hasattr(widget, "figure"):
            widget.figure.set_size_inches(w / 100, h / 100)
            widget.canvas.draw() if hasattr(widget, "canvas") else None
        widget.save_png(str(path)); print("  ảnh:", Path(path).name)
    except Exception as e:
        print("  ảnh lỗi", Path(path).name, e)

dc_setup = PISetup.from_dict(setups.scenario(sc, "dc"))
ac_setup = PISetup.from_dict(setups.scenario(sc, "ac"))
dc_setup.save(out / f"kich-ban-{sc}_dc.kipi-setup.yml")
ac_setup.save(out / f"kich-ban-{sc}_ac-noise.kipi-setup.yml")

tree = None
PK = Path(__file__).parent / "pkl"; PK.mkdir(exist_ok=True)
tree_pkl = PK / f"_tree_{sc}.pkl"
if "dc" in steps:
    from kipi.dc.thermal.cosim import solve_electrothermal
    from kipi.dc.viz.results import build_scenes
    from kipi.dc.report.html import write_report
    from kipi.dc.pi.report import export_csv
    t = time.time()
    tree = solve_electrothermal(snap, copy.deepcopy(dc_setup), dc_setup.thermal, prog)
    tree.solved_setup = dc_setup
    print(f"[DC {sc}] solved {time.time()-t:.1f}s warnings={tree.warnings}")
    scenes = build_scenes(tree, snap, prog)
    write_report(out / f"KiPI_DC_kich-ban-{sc}.html", tree, scenes, snap, dc_setup, prog)
    try:
        write_report(out / f"KiPI_DC_kich-ban-{sc}.pdf", tree, scenes, snap, dc_setup, prog)
    except Exception as e:
        print("PDF DC lỗi:", e)
    export_csv(tree, snap, out / f"csv_DC_{sc}", stem=f"dc_{sc}", via_limit_a=1.0,
               thermal_limits=dc_setup.thermal)
    # tóm tắt số liệu
    s = {"loads": [], "vrms": [], "links": [], "groups": {}}
    for l in tree.loads:
        s["loads"].append(dict(name=l.name, group=l.group, I=l.current, nom=l.nominal,
                               v_supply=l.v_supply, v_ground=l.v_ground, drop_mV=l.drop * 1e3,
                               drop_pct=l.drop_pct, status=l.status, passed=l.passed))
    for v in tree.vrms:
        s["vrms"].append(dict(name=v.name, kind=v.kind, group=v.group, v_out=v.v_out,
                              i_out=v.i_out, v_in=v.v_in, i_in=v.i_in, p_out=v.p_out,
                              p_in=v.p_in, p_loss=v.p_loss, v_ground=v.v_ground, passed=v.passed))
    layer_names = {c.id: c.name for c in snap.stackup.copper}
    for name, g in tree.groups.items():
        f = g.result.fields
        tl = g.result.mesh.tri_layer
        per_layer = {}
        for lid in np.unique(tl):
            m = tl == lid
            j = f.j_density[m]
            per_layer[layer_names.get(int(lid), str(lid))] = dict(
                Jmax=float(np.nanmax(j)), J99=float(np.nanpercentile(j, 99)),
                Jmean=float(np.nanmean(j)), P_mW=float(np.nansum(f.tri_power[m]) * 1e3))
        for sr in f.series:
            s["links"].append(dict(name=sr.name, group=name, R_mohm=sr.resistance * 1e3,
                                   I=sr.current, v_a=sr.v_a, v_b=sr.v_b, P_mW=sr.power * 1e3))
        vias = sorted(f.vias, key=lambda v: -abs(v.current))
        s["groups"][name] = dict(kind=g.kind, nets=sorted(g.nets), per_layer=per_layer,
                                 P_copper_mW=float(np.nansum(f.tri_power) * 1e3),
                                 P_vias_mW=float(sum(v.power for v in f.vias) * 1e3),
                                 n_vias=len(f.vias),
                                 vias_top=[dict(I=v.current, kind=v.kind, x=v.position[0],
                                                y=v.position[1], drill=v.drill_mm)
                                           for v in vias[:12]],
                                 terminals=[dict(name=t.name, kind=t.kind, I=t.current,
                                                 vmin=t.v_min, vmax=t.v_max)
                                            for t in f.terminals],
                                 summary=f.summary)
    th = getattr(tree, "thermal", None)
    if th is not None:
        from kipi.dc.pi.report import layer_temps
        s["thermal"] = [dict((k, getattr(r, k)) for k in r.__dataclass_fields__)
                        for r in layer_temps(tree, snap, dc_setup.thermal)]
    summary["dc"] = s
    try:
        from kipi.gui.power_tree import PowerTreeWindow
        ptw = PowerTreeWindow(None); ptw.show_tree(dc_setup, snap); _app.processEvents()
        ptw.save_png(str(IMG / f"{sc}_00_power-tree_cay-nguon.png")); ptw.close()
        print("  ảnh: power tree")
    except Exception as e:
        print("  power tree lỗi", e)
    try:
        pickle.dump(tree, open(tree_pkl, "wb"))
    except Exception as e:
        print("pickle tree lỗi:", e)
elif tree_pkl.exists():
    tree = pickle.load(open(tree_pkl, "rb"))

if "ac" in steps:
    from kipi.ac.solver import solve_ac
    from kipi.ac.html_report import write_ac_report
    from kipi.ac.report import write_csv
    summary["ac"] = {}
    rails = [("LM2596", "GND")] + ([("PIN_3S", "/B-")] if sc == "A" else
                                   [("USB_PD_20V", "GND"), ("CN3703", "GND")])
    for vrm, gnd in rails:
        t = time.time()
        try:
            res = solve_ac(snap, copy.deepcopy(ac_setup), vrm, gnd, prog, tree)
        except Exception as e:
            print(f"[AC {sc} {vrm}] lỗi: {e}")
            summary["ac"][vrm] = {"error": str(e)}
            continue
        res.solved_setup = ac_setup
        print(f"[AC {sc} {vrm}] solved {time.time()-t:.1f}s")
        write_ac_report(out / f"KiPI_AC_kich-ban-{sc}_{vrm}.html", res, snap, ac_setup, prog)
        try:
            write_ac_report(out / f"KiPI_AC_kich-ban-{sc}_{vrm}.pdf", res, snap, ac_setup, prog)
        except Exception as e:
            print("PDF AC lỗi:", e)
        write_csv(out / f"csv_AC_{sc}_{vrm}.csv", res)
        from kipi.ac.gui.plot import ImpedancePlot
        from kipi.ac.gui.board_map import BoardMap
        from kipi.ac.gui.transient_plot import TransientPlot
        wdg = ImpedancePlot(); wdg.set_result(res); gui_save(wdg, IMG / f"{sc}_AC_{vrm}_tro-khang-PDN.png")
        wdg = BoardMap(); wdg.set_map(res.board_map); gui_save(wdg, IMG / f"{sc}_AC_{vrm}_board-map.png", 1300, 1100)
        wdg = TransientPlot(); wdg.set_result(res); gui_save(wdg, IMG / f"{sc}_AC_{vrm}_dap-ung-qua-do.png")
        info = {}
        f = np.asarray(res.freqs)
        for pname, z in res.z.items() if isinstance(getattr(res, "z", None), dict) else []:
            mag = np.abs(np.asarray(z))
            i = int(np.argmax(mag))
            info[pname] = dict(z_max=float(mag[i]), f_at_max=float(f[i]),
                               z_1k=float(np.interp(1e3, f, mag)), z_100k=float(np.interp(1e5, f, mag)),
                               z_1M=float(np.interp(1e6, f, mag)), z_10M=float(np.interp(1e7, f, mag)))
        summary["ac"][vrm] = info or {"attrs": [a for a in dir(res) if not a.startswith("_")]}
        try:
            pickle.dump(res, open(PK / f"_ac_{sc}_{vrm}.pkl", "wb"))
        except Exception as e:
            print("pickle ac lỗi:", e)

if "noise" in steps:
    from kipi.noise.solver import solve_noise
    from kipi.noise.html_report import write_noise_report
    summary["noise"] = {}
    for agg in [a.name for a in ac_setup.aggressors]:
        t = time.time()
        try:
            res = solve_noise(snap, copy.deepcopy(ac_setup), agg, prog, tree)
        except Exception as e:
            print(f"[NOISE {sc} {agg}] lỗi: {e}")
            summary["noise"][agg] = {"error": str(e)}
            continue
        res.solved_setup = ac_setup
        print(f"[NOISE {sc} {agg}] solved {time.time()-t:.1f}s")
        write_noise_report(out / f"KiPI_Noise_kich-ban-{sc}_{agg}.html", res, snap, ac_setup, prog)
        try:
            write_noise_report(out / f"KiPI_Noise_kich-ban-{sc}_{agg}.pdf", res, snap, ac_setup, prog)
        except Exception as e:
            print("PDF noise lỗi:", e)
        from kipi.noise.gui.plot import NoisePlot, VIEWS
        np_ = NoisePlot(); np_.set_result(res)
        for key, text in VIEWS:
            if key in ("victim", "states"):
                continue
            np_.set_view(key); gui_save(np_, IMG / f"{sc}_Noise_{agg}_{key}_{text.replace(' ', '-').replace('/', '')}.png")
        for v in getattr(res, "victims", [])[:6]:
            np_.set_view("victim"); np_.set_victim(v.name)
            gui_save(np_, IMG / f"{sc}_Noise_{agg}_victim_{v.name.strip('/').replace('/', '_').replace(' ', '')}.png")
        try:
            pickle.dump(res, open(PK / f"_noise_{sc}_{agg}.pkl", "wb"))
        except Exception as e:
            print("pickle noise lỗi:", e)
        summary["noise"][agg] = {"attrs": [a for a in dir(res) if not a.startswith("_")]}

old = {}
sp = out / f"tom-tat_{sc}.json"
if sp.exists():
    old = json.load(open(sp, encoding="utf-8"))
old.update(summary)
json.dump(old, open(sp, "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
print("XONG", sc, steps)
