#!/usr/bin/env python3
"""Charging-circuit cassette under the lower deck: layout check v2 (2026-11-30, Claude).
Drawn in the SAME orientation as Jim's underside photo of 2026-11-30:
front (mast end) on the LEFT, robot-left skirt at the TOP, looking UP at the underside.
Deck frame (measurements/chassis.md): X 0 left .. 79 right, Y 0 rear .. 140 front, deck underside Z 0.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

def P(x, y):            # deck (X,Y) -> plot (u,v): u = front-to-left, v = left-at-top
    return (140 - y, x)

def rect(ax, x0, y0, x1, y1, **kw):
    u0, v0 = P(x0, y1); ax.add_patch(Rectangle((u0, v0), y1 - y0, x1 - x0, **kw))

fig, ax = plt.subplots(figsize=(16, 10))
fig.suptitle("Charging cassette under the lower deck - layout check v2 (NOT a print file)\n"
             "Same view as your photo: looking UP at the underside, FRONT/mast on the LEFT, robot-LEFT skirt at the TOP",
             fontsize=12, fontweight="bold")

# deck + skirts
rect(ax, 0, 0, 79, 140, fill=False, ec="k", lw=2)
rect(ax, 0, 0, 4.5, 140, fc="0.75", ec="0.4"); rect(ax, 74.5, 0, 79, 140, fc="0.75", ec="0.4")
ax.text(*P(2.2, 70), "LEFT skirt (70 between skirts - Jim)", ha="center", va="center", fontsize=8)
ax.text(*P(76.8, 70), "RIGHT skirt", ha="center", va="center", fontsize=8)

# measured slits / holes (chassis.md)
for x0, y0, x1, y1 in [(8.5, 7.5, 12.5, 40.5), (66.5, 7.5, 70.5, 40.5), (23.5, 58.75, 27.5, 132.5),
                       (51.5, 58.75, 55.5, 132.5), (11.5, 99.5, 15.5, 132.5), (63.5, 99.5, 67.5, 132.5)]:
    rect(ax, x0, y0, x1, y1, fc="w", ec="k", lw=0.8, zorder=6)
for x, y in [(15.5, 12), (63.5, 12)]:
    ax.add_patch(Circle(P(x, y), 2, fc="w", ec="k", zorder=6))
ax.add_patch(Circle(P(39.5, 113), 7, fc="0.3", ec="k", zorder=6))
ax.text(*P(39.5, 113), "mast\nspigot", color="w", ha="center", va="center", fontsize=6, zorder=7)

# motors (Jim: 33 dia x 40 long, left motor forward; 66 between them. Y placement ASSUMED)
GAP_R, GAP_F = 37.0, 103.0
rect(ax, 4.5, GAP_F, 44.5, GAP_F + 33, fc="#c9d3dc", ec="k", hatch="..", zorder=3)
ax.text(*P(24.5, GAP_F + 16.5), "LEFT motor (front)\n33 x 40", ha="center", va="center", fontsize=8, zorder=4)
rect(ax, 34.5, GAP_R - 33, 74.5, GAP_R, fc="#c9d3dc", ec="k", hatch="..", zorder=3)
ax.text(*P(54.5, GAP_R - 16.5), "RIGHT motor (rear)\n33 x 40", ha="center", va="center", fontsize=8, zorder=4)
ax.annotate("", xy=P(60, GAP_F), xytext=P(60, GAP_R), arrowprops=dict(arrowstyle="<->", color="m"))
ax.text(*P(62, 70), "66 between motors (Jim)", color="m", fontsize=8, va="center")

# battery holder footprint on TOP of the deck, and the strip Jim marked
rect(ax, 0, 21, 79, 96.5, fill=False, ec="0.55", ls=":", lw=1.2, zorder=2)
ax.text(*P(40, 24), "battery holder sits on TOP here (Y 21-96.5)", ha="center", fontsize=7, color="0.4", zorder=2)
rect(ax, 0, 96.5, 79, 99.5, fc=(1, 0.6, 0, 0.35), ec="none", zorder=2)
ax.annotate("your long left circle: strip between battery-case front and mast base\n(screw heads / wires reachable from the top here)",
            xy=P(5, 98), xytext=(-2, -16), fontsize=8, color="#b35900",
            arrowprops=dict(arrowstyle="->", color="#b35900"))

# cassette main box
BX0, BX1, BY0, BY1 = 5.5, 73.5, GAP_R + 2, GAP_F - 2
rect(ax, BX0, BY0, BX1, BY1, fc=(0.2, 0.45, 0.9, 0.18), ec="b", lw=2.2, zorder=5)
rect(ax, 8.5, BY0 + 2.5, 68.5, BY0 + 2.5 + 45, fc="#2e8b57", ec="k", zorder=5)
ax.text(*P(38.5, BY0 + 25), "BMS 4S 40A\n60 x 45 (flat)", ha="center", va="center", color="w", fontsize=9, zorder=6)
rect(ax, 20, BY0 + 50.5, 59, BY0 + 50.5 + 6.3, fc="#333", ec="k", zorder=5)
ax.text(*P(39.5, BY0 + 53.6), "USB-C charger 39 x 18, on edge", ha="center", va="center", color="w",
        fontsize=7, rotation=90, zorder=6)
ax.text(*P(84, 70), "cassette 68 x 62, about 22 deep (motors are 33)", ha="center", va="center", color="b",
        fontsize=10, fontweight="bold", zorder=6)

# mount points Jim circled (M2 into heat-set inserts in cassette bosses, screws from the top)
for lbl, (x, y), note in [("A", (13.5, 101.0), "A: left outer slit, rear end"),
                          ("B", (65.5, 101.0), "B: right outer slit"),
                          ("C", (15.5, 12.0), "C: 4 mm hole, rear-left")]:
    ax.add_patch(Circle(P(x, y), 3.3, fc="r", ec="k", zorder=8))
    ax.text(*P(x, y), lbl, color="w", ha="center", va="center", fontsize=8, fontweight="bold", zorder=9)
# arm to C through the pocket beside the rear motor
arm = [P(11.5, BY0), P(19.5, BY0), P(19.5, 8.7), P(11.5, 8.7)]
ax.add_patch(Polygon(arm, closed=True, fc=(0.2, 0.45, 0.9, 0.18), ec="b", lw=2.2, zorder=5))
ax.text(*P(15.5, 26), "arm\nto C", ha="center", va="center", color="b", fontsize=7, zorder=6)

# protrusions seen in the photo (estimated positions)
for x, y in [(9.3, 63), (71, 62)]:
    ax.add_patch(Circle(P(x, y), 3.5, fc="none", ec="r", ls="--", lw=1.3, zorder=7))
ax.annotate("hex nuts poke down (photo est.)\n-> recess in the cassette lid", xy=P(9.3, 63), xytext=(52, -14),
            color="r", fontsize=8, arrowprops=dict(arrowstyle="->", color="r"), zorder=7)
ax.annotate("", xy=P(71, 62), xytext=(70, -10), arrowprops=dict(arrowstyle="->", color="r", alpha=0.0))
ax.plot([P(0, 9)[0], P(9, 9)[0]], [P(0, 9)[1], P(9, 9)[1]], color="r", lw=4, zorder=7)
ax.text(*P(-3, 9), "rear-left wheel bolt\n(photo est.)", color="r", fontsize=7, ha="center", va="bottom")

# wires
ax.annotate("BMS wires: up through the inner slit\nin the orange strip, to the holder",
            xy=P(25.5, 98), xytext=(30, 98), fontsize=8, color="g",
            arrowprops=dict(arrowstyle="->", color="g"))

ax.set_xlim(-12, 152); ax.set_ylim(92, -24); ax.set_aspect("equal")
ax.set_xlabel("<- FRONT (mast)                         along the robot                         REAR ->")
ax.set_ylabel("robot LEFT (top) ... RIGHT (bottom)")
ax.set_xticks([]); ax.set_yticks([])
fig.text(0.01, 0.015,
         "Known: deck slits/holes (chassis.md), motor size and 66 gap and 70 width (Jim). ASSUMED: where along the deck the 66 gap sits "
         "(motors drawn at Y 4-37 and 103-136), nut and bolt positions (estimated from your photo).", fontsize=8)
fig.savefig("cassette_layout_v2.png", dpi=110, bbox_inches="tight")
print("ok")
