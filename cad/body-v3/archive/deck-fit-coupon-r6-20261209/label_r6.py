import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
o = json.load(open("outlines.json"))
fig = plt.figure(figsize=(11.5, 13), dpi=130); ax = fig.add_axes([0.04, 0.04, 0.6, 0.9])
v = []; c = []
for w in o["new"]: v += w + [w[0]]; c += [Path.MOVETO] + [Path.LINETO] * (len(w) - 1) + [Path.CLOSEPOLY]
ax.add_patch(PathPatch(Path(v, c), fc="#a3161a", ec="k", lw=0.8, label="R6"))
for i, w in enumerate(o["old"]):
    ax.plot([p[0] for p in w] + [w[0][0]], [p[1] for p in w] + [w[0][1]], "--", color="#2a7fff", lw=1.0, label="R5" if i == 0 else None)
# letter, x, y, label x, label y, changed?, note
H = [("A", 3.0, 5.6, -10, 2, 0, ""), ("B", 10.3, 10.23, 19, 14, 1, "right 0.2, down 0.5 (with C)"),
     ("C", 10.7, 5.95, 19, 3, 1, "right 0.2, down 0.5 (with B)"),
     ("D", 4.05, 31, -10, 31, 0, ""), ("E", 2.8, 55.7, -10, 55.7, 0, ""), ("F", 60.3, 55.7, 74, 48, 0, ""),
     ("G", 46, 96, 36, 91, 0, ""), ("H", 59.95, 98.5, 74, 93, 0, ""), ("J", 53.05, 108.85, 32, 110, 0, ""),
     ("K", 43.207, 128.707, 31, 131, 1, "1 mm diagonal, down-right"), ("L", 60.0, 122.73, 74, 122, 1, "down 1 mm, 1 mm deeper")]
for k, x, y, lx, ly, ch, _ in H:
    ax.plot([x, lx], [y, ly], "-", color="black", lw=1.0, zorder=3)
    ax.plot(x, y, "o", color="yellow", ms=3.5, mec="k", mew=0.6, zorder=4)
    ax.text(lx, ly, k, fontsize=15, fontweight="bold", ha="center", va="center", zorder=5,
            bbox=dict(boxstyle="circle,pad=0.22", fc="#ff9f1c" if ch else "#ffe066", ec="k"))
ax.set_xticks(range(0, 66, 5)); ax.set_yticks(range(0, 141, 5)); ax.tick_params(labelsize=7)
ax.grid(alpha=0.35, lw=0.6); ax.set_xlim(-15, 80); ax.set_ylim(141, -5); ax.set_aspect("equal")
ax.set_title("Deck-fit coupon R6 vs R5 (same letters)\nsame way round as your photos (5 mm grid)", fontsize=12)
ax.legend(loc="lower left", fontsize=9)
t = fig.add_axes([0.66, 0.04, 0.33, 0.9]); t.axis("off"); t.set_xlim(0, 1); t.set_ylim(0, 1)
t.text(0, 0.97, "Changed (orange letters)", fontsize=11, fontweight="bold")
i = 0
for k, *_, ch, note in H:
    if ch:
        t.text(0, 0.93 - i * 0.04, f"  {k}  {note}", fontsize=9.5); i += 1
y0 = 0.93 - i * 0.04 - 0.04
t.text(0, y0, "Unchanged: A, D, E, F, G, H, J", fontsize=10)
t.text(0, y0 - 0.06, "Directions (as in your photos)", fontsize=11, fontweight="bold")
for j, s in enumerate(["up    = toward A (rear)", "down  = toward K, L (front)", "left  = the A / E side", "right = the F / L side"]):
    t.text(0, y0 - 0.1 - j * 0.035, s, fontsize=9.5, family="monospace")
fig.savefig("Coupon_R6_hole_labels.png")
