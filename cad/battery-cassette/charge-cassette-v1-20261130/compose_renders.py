"""Labels the FreeCAD renders (2026-11-30, Claude). Run after render_cassette_gui.py: python3 compose_renders.py"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = Path(__file__).resolve().parent
S = json.load(open(HERE / "_r_shots.json"))
TITLE = {
    "under": "Under the robot, seen from below the rear-left: cassette (blue) between the motors, lid (light blue) against the deck",
    "side": "From the robot's right side, just below deck height: the cassette sits between the two motors and stays above their bottoms",
    "inside": "Inside, lid off (as printed): BMS flat on the floor, charger on edge, 90-degree USB-C plug, cable out of the rear bay",
    "exploded": "How it fixes on: A and B screw down from the top into heat-set inserts; C screws up from below into the deck",
}
NOTE = ("Motors = grey, at Jim's measurements (rear motor face 37.5 from the deck rear edge, 66 gap, cans modelled touching the deck). "
        "Red = nuts. Box 68 x 62 mm plus rear bay, 23 mm below the deck.")
for name, s in S.items():
    im = Image.open(s["file"]); w, h = im.size
    vw, vh = s["size"]; kk = h / vh                    # saveImage keeps the height mapping, centred
    f = plt.figure(figsize=(w / 100, h / 100 + 0.9), dpi=100)
    ax = f.add_axes([0, 0.06, 1, 0.88]); ax.imshow(im); ax.set_axis_off()
    for k, (x, y) in s["pts"].items():
        X, Y = w / 2 + (x - vw / 2) * kk, h / 2 - (y - vh / 2) * kk
        ax.annotate(k, xy=(X, Y), xytext=(X + 60, Y - 60), fontsize=15, color="#b00000", fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color="#b00000", lw=1.8),
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#b00000", alpha=0.85))
    f.text(0.01, 0.965, TITLE[name], fontsize=17, fontweight="bold")
    f.text(0.01, 0.015, NOTE, fontsize=12)
    out = HERE / ("render_%s.png" % name)
    f.savefig(out); plt.close(f)
    print(out)
