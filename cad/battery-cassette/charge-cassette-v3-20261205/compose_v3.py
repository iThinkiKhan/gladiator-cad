"""Labels the v3 FreeCAD renders (2026-12-05, Claude)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = Path(__file__).resolve().parent
S = json.load(open(HERE / "_r_shots.json"))
TITLE = {
    "front": "v3 from the front-right, below the deck: the charger's own USB-C port faces forward at the deck's front edge",
    "under": "v3 from below the rear-left: shallow BMS box between the motors, thin web to C, slimmer charger fin",
    "inside": "v3 open: BMS in the tray; the lid carries the charger fin (charger slides in from the back, tray wall stops it)",
    "lid_under": "v3 lid with charger, seen from below",
}
NOTE = ("Motors grey at Jim's measurements. Red = nuts and screw tips. BMS box 64 x 52.5 x 12.6 below the deck; "
        "charger fin 7.8 wide x 22.3 deep. Pad and LED spots are estimated from photos (about 1 mm).")
OFF = {"front": {"USB-C port faces FORWARD": (140, -150), "charger fin": (200, -20), "BMS box, 12.6 deep": (-330, -90),
                 "front motor": (110, 90), "free: right of the fin": (-370, 120), "deck front edge": (-330, -60)},
       "lid_under": {"closed cup over each hex nut": (110, 120), "other nut cup": (-250, -90),
                     "USB-C port through the front plate": (-420, 110), "open end: charger wires leave here": (180, 40),
                     "LED window (the taller slot)": (-330, 190)}}
for name, s in S.items():
    im = Image.open(s["file"]); w, h = im.size
    vw, vh = s["size"]; kk = h / vh
    f = plt.figure(figsize=(w / 100, h / 100 + 0.9), dpi=100)
    ax = f.add_axes([0, 0.06, 1, 0.88]); ax.imshow(im); ax.set_axis_off()
    for lab, (x, y) in s["pts"].items():
        if "notch" in lab or "slides" in lab: continue   # hidden behind the lifted lid in this view
        X, Y = w / 2 + (x - vw / 2) * kk, h / 2 - (y - vh / 2) * kk
        dx, dy = OFF.get(name, {}).get(lab, (60, -60))
        ax.annotate(lab, xy=(X, Y), xytext=(X + dx, Y + dy), fontsize=15, color="#b00000", fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color="#b00000", lw=1.8),
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#b00000", alpha=0.85))
    f.text(0.01, 0.965, TITLE[name], fontsize=16, fontweight="bold")
    f.text(0.01, 0.015, NOTE, fontsize=11)
    f.savefig(HERE / ("render_%s.png" % name)); plt.close(f)
    print(name)
