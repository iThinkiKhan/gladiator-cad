"""Charging-circuit wiring diagram drawn from wiring-design.json (rev6, Claude 2026-11-30).
Run on cad-lab from electronics/redesign-20261130-charging:  python3 source/charging_wiring_diagram.py
Every line drawn is a conductor in wiring-design.json; the script asserts that.
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

O = Path(__file__).resolve().parents[1]
plan = json.loads((O / "wiring-design.json").read_text())
edges = {(e["from_port"], e["to_port"]): e for e in plan["connections"]}

def edge(a, b):
    e = edges.get((a, b)) or edges.get((b, a))
    assert e, (a, b)
    return e

NETC = {"VBATT_RAW": "#d62728", "CELL_NEG": "#222222", "GND": "#555555", "CELL_TAP_1": "#1f77b4",
        "CELL_TAP_2": "#2ca02c", "CELL_TAP_3": "#9467bd", "VBATT_SWITCHED": "#ff7f0e"}
f, ax = plt.subplots(figsize=(17, 13.5))
ax.set_xlim(0, 170); ax.set_ylim(-32, 105); ax.axis("off")
f.suptitle("Gladiator charging circuit, ECAD rev6 (electronics/redesign-20261130-charging): every line is a conductor in the design",
           fontsize=13, fontweight="bold")

def block(x, y, w, h, title, sub, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6", fc=fc, ec="k", lw=1.4))
    ax.text(x + w / 2, y + h - 2.2, title, ha="center", va="top", fontsize=11, fontweight="bold")
    ax.text(x + w / 2, y + 1.5, sub, ha="center", va="bottom", fontsize=8, color="0.25")

# deck bands
ax.add_patch(plt.Rectangle((0, 56), 170, 47, fc="#f3f0e6", ec="none"))
ax.add_patch(plt.Rectangle((0, 0), 170, 52, fc="#e8eef8", ec="none"))
ax.text(1, 101, "ON TOP of the lower deck", fontsize=10, color="0.35", fontweight="bold")
ax.text(1, 49.5, "UNDER the lower deck: charging cassette (tray + lid with charger fin)", fontsize=10, color="#2a4f8f", fontweight="bold")
ax.plot([0, 170], [54, 54], color="0.6", lw=3)
ax.text(85, 54.8, "deck: leads pass up through the lid windows and the inner slits, at the strip between battery case and mast base",
        ha="center", fontsize=8, color="0.3")

# blocks (port y positions)
block(6, 62, 34, 36, "BT1  4S holder", "cells in series inside the holder", "#fff7cc")
BT = {"PLUS": 92, "TAP_12V6": 84, "TAP_8V4": 77, "TAP_4V2": 70, "MINUS": 64}
for k, y in BT.items():
    ax.text(39, y, k.replace("TAP_", "link ").replace("V", ".").replace("4.2", "4.2 V").replace("8.4", "8.4 V").replace("12.6", "12.6 V")
            if k.startswith("TAP") else ("+ 16.8 V" if k == "PLUS" else "- 0 V"), ha="right", va="center", fontsize=9)
block(64, 72, 18, 25, "J9", "JST-XH 5P balance", "#ffffff")
J9 = {"BAL4": 92, "BAL3": 88, "BAL2": 84, "BAL1": 80, "BAL0": 76}
block(64, 57.5, 18, 11, "J8", "XT30: B- in, P- out", "#ffffff")
J8 = {"B_MINUS": 65, "P_MINUS": 60}
block(98, 2, 34, 46, "U11  BMS 4S 40A", "60 x 45 flat in the tray", "#dff3e3")
U11 = {"B4_16V8": 44, "B3_12V6": 39, "B2_8V4": 34, "B1_4V2": 29, "B0_0V": 24, "B_MINUS": 12, "P_MINUS": 6}
for k, y in U11.items():
    ax.text(99.5, y, k.replace("_", " "), ha="left", va="center", fontsize=8.5)
block(146, 18, 20, 28, "U12 charger", "USB-C faces FORWARD\n(own port, no cable)", "#e6e6e6")
U12 = {"OUT_PLUS": 37, "OUT_MINUS": 29}
for k, y in U12.items():
    ax.text(147, y, k.replace("_", " "), ha="left", va="center", fontsize=8.5)
block(122, 62, 22, 18, "SW1 power switch", "then INA226 -> fuse -> PDB", "#ffe3cc")
block(146, 62, 22, 18, "Robot GND bus", "J6 / RETURN (all modules)", "#eeeeee")

def wire(a, b, p0, p1, via=None, lab_at=0.5):
    e = edge(a, b)
    pts = [p0] + (via or []) + [p1]
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=NETC.get(e["net"], "k"), lw=2.2 if e["net"] in ("CELL_NEG", "GND", "VBATT_RAW") else 1.6,
            solid_capstyle="round")
    i = min(len(pts) - 2, int(lab_at * (len(pts) - 1)))
    mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
    ax.text(mx, my + 0.8, e["id"], fontsize=7, ha="center", color=NETC.get(e["net"], "k"),
            bbox=dict(fc="white", ec="none", pad=0.2))

for t, bal in [("PLUS", "BAL4"), ("TAP_12V6", "BAL3"), ("TAP_8V4", "BAL2"), ("TAP_4V2", "BAL1"), ("MINUS", "BAL0")]:
    wire("BT1." + t, "J9." + bal, (40.5, BT[t]), (63.4, J9[bal]))
for bal, pad in [("BAL4", "B4_16V8"), ("BAL3", "B3_12V6"), ("BAL2", "B2_8V4"), ("BAL1", "B1_4V2"), ("BAL0", "B0_0V")]:
    wire("J9." + bal, "U11." + pad, (82.6, J9[bal]), (97.4, U11[pad]), via=[(88 + 1.2 * int(bal[-1]), J9[bal]), (88 + 1.2 * int(bal[-1]), U11[pad])])
wire("BT1.MINUS", "J8.B_MINUS", (40.5, 63), (63.4, J8["B_MINUS"]))
wire("J8.B_MINUS", "U11.B_MINUS", (82.6, J8["B_MINUS"]), (97.4, U11["B_MINUS"]), via=[(86, J8["B_MINUS"]), (86, U11["B_MINUS"])], lab_at=0.6)
wire("U11.P_MINUS", "J8.P_MINUS", (97.4, U11["P_MINUS"]), (82.6, J8["P_MINUS"]), via=[(84.3, U11["P_MINUS"]), (84.3, J8["P_MINUS"])], lab_at=0.4)
wire("RETURN.J8_P_MINUS", "J8.P_MINUS", (157, 61.4), (63.4, J8["P_MINUS"]), via=[(157, 55.6), (60, 55.6), (60, J8["P_MINUS"])], lab_at=0.4)
wire("U12.OUT_PLUS", "U11.B4_16V8", (145.4, 37), (132.6, U11["B4_16V8"]), via=[(139, 37), (139, U11["B4_16V8"])])
wire("U12.OUT_MINUS", "U11.P_MINUS", (145.4, 29), (132.6, U11["P_MINUS"]), via=[(141, 29), (141, U11["P_MINUS"])])
wire("BT1.PLUS", "SW1.FUNCTIONAL_IN", (40.5, 95), (133, 80.6), via=[(52, 95), (52, 100), (133, 100)], lab_at=0.6)
ax.text(54, 96.5, "existing pack + lead to the switch (unchanged)", fontsize=8, color=NETC["VBATT_RAW"])

notes = ["CHANGED: the holder's - lead no longer goes to robot GND. It goes to the BMS B- (W121/W122).",
         "Robot GND is now the BMS P- output (W123 -> J8 -> W089 -> GND bus).",
         "NEW: three balance leads soldered to the holder's cell links (W127/W129/W131).",
         "Charger OUT+ is soldered at the BMS 16.8 V pad (= pack +), so its 0.56 A runs up balance lead W134/W133.",
         "Charger OUT- goes to P-: the charge passes through the BMS. The charger sits BEFORE the switch:",
         "   switch the robot OFF to charge, or the charger never finishes and the BMS never balances.",
         "B-/P-/XT30 carry the full robot current: use the same gauge as the existing pack leads."]
for i, t in enumerate(notes):
    ax.text(1, -5 - i * 3.8, t, fontsize=10, color="#7a1010" if i < 2 else "0.15")
f.savefig(O / "Charging_Wiring_rev6.png", dpi=110, bbox_inches="tight")
print("ok")
