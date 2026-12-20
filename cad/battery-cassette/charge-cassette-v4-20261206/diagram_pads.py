"""Where each BMS and charger wire goes: top view of the open v4 tray (2026-12-06, Claude)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

HERE = Path(__file__).resolve().parent
G = json.load(open(HERE / "cassette_geometry.json"))
P = G["bms_pads_deck_XY"]
x0, x1, y0, y1 = G["bms_envelope"][:4]
C = G["charger_envelope"]
f, ax = plt.subplots(figsize=(14, 10.5), dpi=120)
ax.set_xlim(-48, 128); ax.set_ylim(33, 152); ax.set_aspect("equal"); ax.axis("off")
ax.add_patch(Rectangle((7.5, 49), 64, 52.5, fc="#dbe6fb", ec="#2a4f8f", lw=2.5))
ax.add_patch(Rectangle((13.5, 36), 4, 13, fc="#dbe6fb", ec="#2a4f8f", lw=1.5))
ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#2f7d4a", ec="k", lw=1.2))
ax.text((x0 + x1) / 2, (y0 + y1) / 2 - 4, "BMS, parts up\n60 x 45", ha="center", va="center", color="white", fontsize=15)
for x, y in [(9.3, 63), (71, 62)]:
    ax.add_patch(Circle((x, y), 5.8, fc="none", ec="#b00000", lw=1.4, ls="--"))
ax.text(40, 62, "dashed red = nut cups under the lid", ha="center", fontsize=9, color="white")
for wx in (22.5, 50.5):
    ax.add_patch(Rectangle((wx, 92), 6, G["lead_windows"][0][3] - 92, fc="none", ec="#111111", lw=2, ls=":"))
ax.text(39.5, 85, "dotted = lid windows:\nwires go up here", ha="center", va="center", fontsize=9, color="white")
# charger lying flat in its pod (parts up)
PX0, PX1, PY0, PY1 = G["pod"]
ax.add_patch(Rectangle((PX0, PY0), PX1 - PX0, PY1 - PY0, fc="#cfe0f5", ec="#2a4f8f", lw=1.5))
ax.add_patch(Rectangle((C[0], C[2]), C[1] - C[0], 36.7, fc="#1c6b3a", ec="k", lw=0.8))
ax.add_patch(Rectangle((C[0] + 1.5, C[2] + 4), C[1] - C[0] - 3, 22, fc="#444444", ec="none"))
ax.add_patch(Rectangle(((C[0] + C[1]) / 2 - 4.47, C[3] - 7.8), 8.94, 7.8, fc="#bbbbbb", ec="k", lw=0.8))
ax.text((C[0] + C[1]) / 2, C[2] + 14, "charger, flat,\nparts up", fontsize=10, va="center", ha="center", color="white")
ax.annotate("USB-C faces forward", xy=((C[0] + C[1]) / 2, C[3]), xytext=(78, 143), fontsize=11, fontweight="bold",
            arrowprops=dict(arrowstyle="->", lw=1.5))
nx0, nx1 = G["charger_lead_notch"][:2]
ax.add_patch(Rectangle((nx0, 99.9), nx1 - nx0, 1.6, fc="none", ec="#b00000", lw=2, ls="--"))
ax.text(-47, 150, "Open tray seen from above. FRONT of the robot is at the TOP.", fontsize=15, fontweight="bold", va="top")

def pad(key, text, tx, ty, col):
    x, y = P[key]
    ax.add_patch(Circle((x, y), 2.4, fc="#f2c230", ec="k", lw=1))
    ax.annotate(text, xy=(x, y), xytext=(tx, ty), fontsize=11.5, va="center", ha="left", color=col, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=col, lw=1.4),
                arrowprops=dict(arrowstyle="->", color=col, lw=1.8, shrinkB=6))

K, B, R = "#222222", "#1558a8", "#b00000"
pad("12.6", "12.6 pad\nthin balance lead", -47, 99, B)
pad("8.4", "8.4 pad\nthin balance lead", -47, 76, B)
pad("0V (B-)", "0V pad\nTHICK B- to XT30 pin 1\n+ thin 0 V balance lead", -47, 48, K)
pad("16.8", "16.8 pad\nthin balance lead\n+ charger BAT wire", 88, 100, R)
pad("+", "(+) pad\nnot used", 88, 83, "#777777")
pad("- (P-)", "(-) pad\nTHICK P- to XT30 pin 2\n+ charger GND wire", 88, 66, K)
pad("4.2", "4.2 pad\nthin balance lead", 88, 48, B)
ax.annotate("charger wires: BAT and GND leave the\nREAR end of the charger (nearest the BMS)\nand go through the dashed notch",
            xy=(56.5, 102.5), xytext=(-8, 128), fontsize=11.5, color=R, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=R, lw=1.4),
            arrowprops=dict(arrowstyle="->", color=R, lw=1.8))
ax.text(-47, 35, "Pad spots are estimated from Jim's photos (about 1 mm). Check each wire against the label printed on the board.",
        fontsize=10)
f.savefig(HERE / "render_wiring_pads.png", bbox_inches="tight")
print("ok")
