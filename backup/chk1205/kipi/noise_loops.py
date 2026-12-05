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
st = PISetup.from_dict(setups.scenario("B", "ac"))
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
    print("=====", agg, "%.0fs" % (time.time()-t))
    for l in getattr(res, "summary_lines", []) or []: print("  ", l)
    print("WARN", getattr(res, "warnings", None))
    D = {k: dump(getattr(res, k)) for k in ("hot_loops","loop_paths","emi","victims","operating","board_note","scan")}
    json.dump(D, open(os.path.join(out, f"noise_{agg}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    res.solved_setup = st
    try: write_noise_report(os.path.join(out, f"KiPI_Noise_{agg}.html"), res, snap, st, prog)
    except Exception as e: print("html loi", e)
