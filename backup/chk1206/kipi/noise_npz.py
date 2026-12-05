"""argv: board plugin_dir scripts_dir out_dir aggressors(comma)"""
import sys, os, copy, time, numpy as np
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
for agg in sys.argv[5].split(","):
    t = time.time(); res = solve_noise(snap, copy.deepcopy(st), agg, prog, None)
    print("=====", agg, "%.0fs" % (time.time()-t), flush=True)
    sl = res.summary_lines; sl = sl() if callable(sl) else sl
    for l in sl or []: print("  ", l, flush=True)
    D = {}
    for k in dir(res):
        if k.startswith("_"): continue
        try: a = getattr(res, k)
        except Exception: continue
        if isinstance(a, np.ndarray) and a.ndim == 1 and a.size > 100: D["res_" + k] = a
    em = getattr(res, "emi", None)
    for v in res.victims:
        for side in ("receiver_v", "driver_v"):
            rv = getattr(v, side, None)
            tot = rv["total"] if isinstance(rv, dict) else getattr(rv, "total", None)
            if tot is not None: D[side + "|" + v.name] = np.asarray(tot.c)
    for k in dir(res.victims[0]):
        if not k.startswith("_"): print("  victim attr:", k, type(getattr(res.victims[0], k)).__name__)
    np.savez(os.path.join(out, f"spec_{agg}.npz"), **D)
    print("saved", list(D)[:12], flush=True)
