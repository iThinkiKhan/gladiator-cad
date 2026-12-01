"""Labels the v2 FreeCAD renders (2026-11-30, Claude)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = Path(__file__).resolve().parent
S = json.load(open(HERE / "_r_shots.json"))
TITLE = {
    "front": "v2 from the front-right, below the deck: the charger's own USB-C port faces forward at the deck's front edge",
    "under": "v2 from below the rear-left: shallow BMS box between the motors, thin web to C, charger fin in the front-right pocket",
    "inside": "v2 open: BMS in the tray; the lid carries the charger fin (charger slides in from the back, tray wall stops it)",
}
NOTE = ("Motors grey at Jim's measurements (rear motor face 37.5 from the rear edge, cans touching the deck). Red = nuts and screw tips. "
        "BMS box 64 x 52.5 x 12.6 below the deck; charger fin 9.9 wide x 22.3 deep. No extension cable.")
for name, s in S.items():
    im = Image.open(s["file"]); w, h = im.size
    vw, vh = s["size"]; kk = h / vh
    f = plt.figure(figsize=(w / 100, h / 100 + 0.9), dpi=100)
    ax = f.add_axes([0, 0.06, 1, 0.88]); ax.imshow(im); ax.set_axis_off()
    for lab, (x, y) in s["pts"].items():
        if "notch" in lab or "slides" in lab: continue   # hidden behind the lifted lid in this view
        X, Y = w / 2 + (x - vw / 2) * kk, h / 2 - (y - vh / 2) * kk
        ax.annotate(lab, xy=(X, Y), xytext=(X + 60, Y - 60), fontsize=15, color="#b00000", fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color="#b00000", lw=1.8),
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#b00000", alpha=0.85))
    f.text(0.01, 0.965, TITLE[name], fontsize=16, fontweight="bold")
    f.text(0.01, 0.015, NOTE, fontsize=11)
    f.savefig(HERE / ("render_%s.png" % name)); plt.close(f)
    print(name)
