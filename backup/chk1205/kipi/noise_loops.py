"""argv: board plugin_dir scripts_dir out_dir"""
import sys, os, copy, time, json, pickle
sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[3])
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from qtpy.QtWidgets import QApplication
_app = QApplication.instance() or QApplication(["kipi"])
from kipi.sources import registry
from kipi.dc.pi.model import PISetup
from kipi.core.progress import ProgressReporter
import setups
out = sys.argv[4]; prog = ProgressReporter()
snap = registry.open_board(sys.argv[1]).load()
d0 = setups.scenario("B", "ac"); d0["noise"]["scan"] = False
st = PISetup.from_dict(d0)
from kipi.noise.solver import solve_noise
from kipi.noise.html_report import write_noise_report
def dump(o, d=0):
    if d > 3: return repr(o)[:300]
    if hasattr(o, "__dataclass_fields__"): return {k: dump(getattr(o, k), d+1) for k in o.__dataclass_fields__ if k not in ("fields","field_views","waveforms","mesh")}
    if isinstance(o, dict): return {str(k): dump(v, d+1) for k, v in list(o.items())[:30]}
    if isinstance(o, (list, tuple)): return [dump(v, d+1) for v in o[:30]]
    if isinstance(o, (int, float, str, bool)) or o is None: return o
    return repr(o)[:300]
for agg in [a.name for a in st.aggressors]:
    t = time.time()
    res = solve_noise(snap, copy.deepcopy(st), agg, prog, None)
    print("=====", agg, "%.0fs" % (time.time()-t), flush=True)
    try: pickle.dump(res, open(os.path.join(out, f"res_{agg}.pkl"), "wb"))
    except Exception as e: print("pickle loi", e)
    sl = getattr(res, "summary_lines", None)
    try: sl = sl() if callable(sl) else sl
    except Exception as e: sl = ["summary_lines loi: %s" % e]
    for l in sl or []: print("  ", l, flush=True)
    print("WARN", getattr(res, "warnings", None))
    D = {}
    for k in ("hot_loops","loop_paths","emi","victims","operating","board_note","scan"):
        try:
            v = getattr(res, k, None); v = v() if callable(v) else v; D[k] = dump(v)
        except Exception as e: D[k] = "loi %s" % e
    json.dump(D, open(os.path.join(out, f"noise_{agg}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    res.solved_setup = st
    try: write_noise_report(os.path.join(out, f"KiPI_Noise_{agg}.html"), res, snap, st, prog)
    except Exception as e: print("html loi", e)
