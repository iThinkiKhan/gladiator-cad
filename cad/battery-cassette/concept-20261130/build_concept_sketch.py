#!/usr/bin/env python3
"""Under-deck battery cassette concept sketch (2026-11-30, Claude).
Frame: origin rear-left of the lower deck, +X right, +Y front (mast end), +Z up; deck Z 0..2.
Measured: deck 79 x 140 x 2, slit positions (measurements/chassis.md), parts from Jim's 29 Nov order.
NOT measured: floor height, motor positions under the deck, side-plate inner faces. Drawn red/dashed.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

# ---- parameters -------------------------------------------------------------
CELL_D, CELL_L = 18.6, 65.2          # 18650 envelope
RIB, WALL, FLOOR = 1.0, 2.0, 1.8
SPRING_END, FLAT_END = 4.5, 1.5      # contact allowances (spring side compressed / flat plate side)
IN_X = CELL_L + SPRING_END + FLAT_END            # 71.2
IN_Y = 4 * CELL_D + 3 * RIB + 0.8                # 78.2
OUT_X, OUT_Y = IN_X + 2 * WALL, IN_Y + 2 * WALL  # 75.2 x 82.2
DEPTH = FLOOR + CELL_D + 0.6                     # 21.0 below deck underside
CX0 = (79 - OUT_X) / 2
CY0 = 23.5                                       # concept placement: behind the mast spigot (Y106), ahead of the rear motor guess
FLOOR_Z = -36.0                                  # approx: Track_Approx bottom in rev6 CAD, not a measurement

fig = plt.figure(figsize=(17, 11))
fig.suptitle("Gladiator under-deck battery cassette - CONCEPT 2026-11-30 (not a print file)\n"
             "Black = measured/known.   Red dashed = NOT measured yet (needs Jim's numbers).",
             fontsize=13, fontweight="bold")

# ---- top view -----------------------------------------------------------------
ax = fig.add_axes([0.03, 0.06, 0.36, 0.82])
ax.set_title("Top view, looking DOWN through the deck (front / mast = up)")
ax.add_patch(Rectangle((0, 0), 79, 140, fill=False, lw=2, ec="k"))
ax.text(39.5, 142, "lower deck 79 x 140 (measured)", ha="center", fontsize=8)
for x0 in (-50, 79):
    ax.add_patch(Rectangle((x0, -15), 50, 170, fc="0.88", ec="0.5"))
    ax.text(x0 + 25, 70, "track\n(approx)", ha="center", va="center", fontsize=8, color="0.3")
# slits (measured, chassis.md; coordinates unchanged by the 10-09 orientation flip)
slits = [(8.5, 7.5, 4, 33), (66.5, 7.5, 4, 33), (23.5, 58.75, 4, 73.75), (51.5, 58.75, 4, 73.75),
         (11.5, 99.5, 4, 33), (63.5, 99.5, 4, 33)]
for x, y, w, h in slits:
    ax.add_patch(Rectangle((x, y), w, h, fc="none", ec="k", lw=0.8, ls=":", zorder=5))
ax.add_patch(Circle((39.5, 113), 7, fc="w", ec="r", lw=1.5, zorder=5))
ax.text(39.5, 113, "mast\nspigot", ha="center", va="center", fontsize=6, zorder=6, color="r")
ax.annotate("mast spigot pokes 3.5-5 BELOW the deck at Y106-120:\ncassette must stop at Y106 (or notch around it)",
            xy=(46, 108), xytext=(-53, -14), fontsize=7.5, color="r", arrowprops=dict(arrowstyle="->", color="r"))
# motor zones (NOT measured)
ax.add_patch(Rectangle((0, 114), 70, 26, fc="none", ec="r", ls="--", hatch="//", lw=1.3))
ax.text(35, 132, "LEFT motor (front)\nposition NOT measured", ha="center", fontsize=8, color="r")
ax.add_patch(Rectangle((9, 0), 70, 26, fc="none", ec="r", ls="--", hatch="//", lw=1.3))
ax.text(44, 6, "RIGHT motor (rear)\nposition NOT measured", ha="center", fontsize=8, color="r")
# cassette
ax.add_patch(Rectangle((CX0, CY0), OUT_X, OUT_Y, fc=(0.2, 0.45, 0.9, 0.22), ec="b", lw=2, zorder=3))
for i in range(4):
    yc = CY0 + WALL + 0.4 + CELL_D / 2 + i * (CELL_D + RIB)
    ax.add_patch(FancyBboxPatch((CX0 + WALL + FLAT_END, yc - CELL_D / 2), CELL_L, CELL_D,
                                boxstyle="round,pad=0,rounding_size=4", fc="#f4c542", ec="k", zorder=4))
    ax.text(CX0 + OUT_X / 2 - 14, yc, f"cell {i+1}", ha="center", va="center", fontsize=8, zorder=6)
ax.text(CX0 + OUT_X / 2, CY0 - 1.5, f"cassette {OUT_X:.1f} x {OUT_Y:.1f} x {DEPTH:.1f} deep, cells lie across",
        ha="center", va="top", fontsize=9, color="b", fontweight="bold")
ax.annotate("hangs on M3 bolts through the two\nlong inner slits (X25 / X53, Y59-132)", xy=(25.5, 95),
            xytext=(-53, 150), fontsize=8, arrowprops=dict(arrowstyle="->"))
ax.set_xlim(-55, 134); ax.set_ylim(-20, 160); ax.set_aspect("equal")
ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)")

# ---- section ---------------------------------------------------------------
bx = fig.add_axes([0.42, 0.50, 0.56, 0.38])
bx.set_title("Section across the robot at the cassette (looking forward)")
bx.add_patch(Rectangle((0, 0), 79, 2, fc="0.6", ec="k"))
bx.add_patch(Rectangle((0, 2), 79, 19.5, fc="none", ec="0.5", ls=":"))
bx.text(39.5, 12, "old open-holder bay (Z 2..21.5) is FREED\noption B: BMS + charger sit up here", ha="center",
        fontsize=8, color="0.3")
for x0 in (-50, 79):
    bx.add_patch(Rectangle((x0, FLOOR_Z), 50, 43, fc="0.88", ec="0.5"))
bx.axhline(FLOOR_Z, color="r", ls="--")
bx.text(-48, FLOOR_Z - 3.5, "floor = Z-36 only from the approximate track model  -> MEASURE", color="r", fontsize=8)
bx.add_patch(Rectangle((CX0, -DEPTH), OUT_X, DEPTH, fc=(0.2, 0.45, 0.9, 0.22), ec="b", lw=2))
bx.add_patch(Rectangle((CX0 + WALL + FLAT_END, -DEPTH + FLOOR), CELL_L, CELL_D, fc="#f4c542", ec="k"))
bx.text(CX0 + OUT_X / 2, -DEPTH + FLOOR + CELL_D / 2, "18650 lying across (65.2 + contacts)", ha="center",
        va="center", fontsize=8)
bx.add_patch(Rectangle((CX0 + WALL, -DEPTH + FLOOR + 3), FLAT_END, CELL_D - 6, fc="k"))
bx.add_patch(Rectangle((CX0 + WALL + FLAT_END + CELL_L, -DEPTH + FLOOR + 3), SPRING_END, CELL_D - 6, fc="0.45"))
bx.annotate(f"{DEPTH:.1f} below the deck  ->  ground clearance ~{abs(FLOOR_Z) - DEPTH:.0f}\n(only if the floor really is at Z-36)",
            xy=(CX0 + OUT_X, -DEPTH), xytext=(60, -33), fontsize=8, color="b",
            arrowprops=dict(arrowstyle="->", color="b"))
bx.annotate(f"~{CX0:.1f} to the track each side\n(side plates below the deck NOT measured)",
            xy=(CX0, -10), xytext=(-53, -22), fontsize=8, color="r", arrowprops=dict(arrowstyle="->", color="r"))
bx.set_xlim(-55, 134); bx.set_ylim(-42, 26); bx.set_aspect("equal")
bx.set_xlabel("X (mm)"); bx.set_ylabel("Z (mm)")

# ---- wiring ------------------------------------------------------------------
cx = fig.add_axes([0.42, 0.04, 0.56, 0.40]); cx.axis("off")
cx.set_title("Wiring (same for both options)")
cx.set_xlim(0, 100); cx.set_ylim(0, 50)
for i in range(4):
    cx.add_patch(Rectangle((3 + i * 9, 30), 7, 12, fc="#f4c542", ec="k"))
    cx.text(6.5 + i * 9, 36, f"C{i+1}", ha="center", va="center", fontsize=9)
taps = ["0V (B-)", "4.2V", "8.4V", "12.6V", "16.8V (B+)"]
for i, t in enumerate(taps):
    x = 3 + i * 9 - (1 if i else 0)
    cx.plot([x, x], [30, 24], "k-", lw=1)
    cx.text(x, 23, t, rotation=55, ha="right", va="top", fontsize=7)
cx.text(22, 45, "5 wires from the cell contacts -> BMS pads 0V / 4.2 / 8.4 / 12.6 / 16.8", ha="center", fontsize=8)
cx.add_patch(Rectangle((45, 26), 20, 18, fc="#2e8b57", ec="k"))
cx.text(55, 35, "BMS 4S 40A\n60 x 45\nbalance = bleed\n43 ohm at 4.2 V", ha="center", va="center", color="w", fontsize=8)
cx.plot([39, 45], [36, 36], "k-", lw=2)
cx.add_patch(Rectangle((45, 3), 20, 13, fc="#333", ec="k"))
cx.text(55, 9.5, "USB-C charger 4S 2A\n39 x 18 x 6.3\n5 V in, 16.8 V ~0.56 A out", ha="center", va="center",
        color="w", fontsize=8)
cx.annotate("", xy=(55, 26), xytext=(55, 16), arrowprops=dict(arrowstyle="->", lw=2))
cx.text(56.5, 20, "OUT+ -> B+,  OUT- -> P-\n(charges THROUGH the BMS)", fontsize=7.5)
cx.add_patch(Rectangle((72, 29), 10, 12, fc="w", ec="k"))
cx.text(77, 35, "XT30\nP+ / P-", ha="center", va="center", fontsize=8)
cx.plot([65, 72], [35, 35], "k-", lw=2)
cx.text(83.5, 35, "-> fuse -> switch\n-> INA226 -> PDB\n(unchanged)", va="center", fontsize=8)
cx.text(69, 11, "Notes\n- robot switch OFF while charging (a load on P- keeps\n  the charger from finishing, so balancing never runs)\n"
        "- ~0.56 A: a 2.5 Ah pack takes about 5 h\n- balancing is top-bleed only, at 4.2 V per cell\n"
        "- vent slots over the BMS bleed resistors and the charger", fontsize=7.5, va="center")

out = "under_deck_cassette_concept.png"
fig.savefig(out, dpi=110)
print("wrote", out, f"cassette {OUT_X:.1f} x {OUT_Y:.1f} x {DEPTH:.1f}")
