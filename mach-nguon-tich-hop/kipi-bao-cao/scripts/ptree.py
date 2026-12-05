import sys, os
os.environ["QT_QPA_PLATFORM"] = "offscreen"; os.environ["QT_QPA_FONTDIR"] = "C:/Windows/Fonts"
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qtpy.QtWidgets import QApplication
app = QApplication(["kipi"])
from kipi.sources import registry
from kipi.dc.pi.model import PISetup
from kipi.gui.power_tree import PowerTreeWindow
import setups
snap = registry.open_board(sys.argv[2]).load()
for sc in sys.argv[4:]:
    w = PowerTreeWindow(None); w.show_tree(PISetup.from_dict(setups.scenario(sc, "dc")), snap); app.processEvents()
    w.save_png(os.path.join(sys.argv[3], f"{sc}_00_power-tree_cay-nguon.png")); w.close(); print("ok", sc)
