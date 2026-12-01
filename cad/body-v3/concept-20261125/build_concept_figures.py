"""Body v3 concept figures (2026-11-25, Claude).

Run on cad-lab from this folder:  python3 build_concept_figures.py
Inputs : cad_rev6_bboxes.json  (bounding boxes read from electronics/redesign-20261123/Gladiator_Redesign.FCStd)
         ../../../electronics/redesign-20261123/mechanical-interfaces.json  (hard points)
         photos/*.jpg  (Jim's 2026-11-25 survey photos)
Outputs: layout_now_vs_proposed.png, photos_annotated.jpg
Frame  : +X robot right, +Y front (mast end), +Z up; chassis plate X0..79, Y0..140.
Proposed items are CONCEPT positions only, not CAD.
"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BB = json.load(open(os.path.join(HERE, "cad_rev6_bboxes.json")))
MI = json.load(open(os.path.join(HERE, "../../../electronics/redesign-20261123/mechanical-interfaces.json")))
HP = {i["id"]: i["origin_mm"] for i in MI["interfaces"]}


def bb(label):
    for k, v in BB.items():
        if k.startswith(label):
            return v
    raise KeyError(label)


C = dict(track="#3a3a3a", chassis="#c9c9c9", rail="#8d8d8d", deck="#e9e4d8", under="#7a6a55", drv="#5b7fa6",
         s3="#2f6f4f", bb="#b04a4a", sw="#444444", new="#d9822b", hub="#2a9d8f", cover="#6a3d9a", wire="#c23b8f")


def rect(ax, x0, y0, x1, y1, fc, ec="k", lw=0.8, alpha=1.0, ls="-", hatch=None, label=None, z=2, tc="k", fs=7):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=lw, alpha=alpha, ls=ls, hatch=hatch, zorder=z))
    if label:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, label, ha="center", va="center", fontsize=fs, color=tc, zorder=z + 5)


def rbb(ax, lab, **kw):
    v = bb(lab)
    rect(ax, v[0], v[1], v[3], v[4], **kw)


def base(ax, title):
    rect(ax, -50, -15, 0, 155, C["track"], alpha=0.25, z=1)
    rect(ax, 79, -15, 129, 155, C["track"], alpha=0.25, z=1)
    ax.text(-25, 150, "left track", ha="center", fontsize=7, color="#333")
    ax.text(104, 150, "right track", ha="center", fontsize=7, color="#333")
    rect(ax, 0, 0, 79, 140, C["chassis"], alpha=0.5, z=1)
    rbb(ax, "BT1", fc="none", ec=C["under"], ls=":", lw=1.0, z=2)
    ax.text(39.5, 24, "battery (below deck)", ha="center", fontsize=6, color=C["under"])
    rbb(ax, "Ref_PowerBoardTray", fc="none", ec=C["under"], ls="--", lw=0.8, z=2)
    ax.text(39.5, 133, "power board tray (below)", ha="center", fontsize=6, color=C["under"])
    rbb(ax, "LEFT arch rail", fc=C["rail"], alpha=0.55, z=3)
    rbb(ax, "RIGHT arch rail", fc=C["rail"], alpha=0.55, z=3)
    rbb(ax, "Fit-confirmed upper deck", fc=C["deck"], alpha=0.55, z=3)
    v = bb("Ref_DrvV5_Wedge_L"); f = bb("Ref_DrvV5_Fins_L")
    rect(ax, min(v[0], f[0]), v[1], v[3], v[4], C["drv"], alpha=0.75, z=4, label="LEFT\nBTS7960\n+ fins", tc="w")
    v = bb("Ref_DrvV5_Wedge_R"); f = bb("Ref_DrvV5_Fins_R")
    rect(ax, v[0], v[1], max(v[3], f[3]), v[4], C["drv"], alpha=0.75, z=4, label="RIGHT\nBTS7960\n+ fins", tc="w")
    ax.add_patch(Circle((39.5, 113), 10, fc="#9aa6b2", ec="k", zorder=6))
    ax.text(39.5, 113, "mast", ha="center", va="center", fontsize=7, zorder=7)
    rbb(ax, "U1 - ESP32-S3", fc=C["s3"], alpha=0.8, z=5, label="S3 +\nexpander", tc="w")
    rbb(ax, "SW1", fc=C["sw"], alpha=0.8, z=5, label="switch", tc="w", fs=6)
    rbb(ax, "Rear_Hood", fc="none", ec=C["cover"], ls="-.", lw=0.8, z=8)
    ax.text(-38, -34, "hood outline", fontsize=6, color=C["cover"])
    for k in ("Rail_L_Hood_RearLow", "Rail_L_Hood_RearHigh", "Rail_L_Hood_Middle",
              "Rail_R_Hood_RearLow", "Rail_R_Hood_RearHigh", "Rail_R_Hood_Middle"):
        x, y, z = HP[k]
        ax.plot(x, y, "o", ms=6, mfc="#ffd23f", mec="k", zorder=12)
    for k in ("Rail_L_Foot_Front", "Rail_R_Foot_Front", "Rail_L_Foot_Rear", "Rail_R_Foot_Rear"):
        x, y, z = HP[k]
        ax.plot(x, y, "x", ms=6, color="k", zorder=12)
    for k in ("Ref_UpperDeck_Bore_1", "Ref_UpperDeck_Bore_2"):
        x, y, z = HP[k]
        ax.add_patch(Circle((x, y), 5, fc="white", ec="k", lw=0.8, zorder=9))
    ax.text(39.5, 44, "D10 deck\nwire holes", ha="center", va="center", fontsize=5.5, zorder=9)
    ax.set_xlim(-62, 141); ax.set_ylim(-52, 188); ax.set_aspect("equal")
    ax.set_title(title, fontsize=11)
    ax.set_xlabel("X mm  (robot right →)"); ax.set_ylabel("Y mm  (front / mast ↑)")
    ax.grid(alpha=0.2)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(17, 11))
base(a1, "NOW  (CAD assembly rev 6 + 25 Nov photos)")
rbb(a1, "Breadboard_Base_Measured", fc=C["bb"], alpha=0.8, z=5, label="mini\nbreadboard\nC6 + IMU", tc="w")
for x, y in ((60, 10), (76, 10)):
    a1.plot(x, y, "s", ms=5, mfc="w", mec="k", zorder=12)
a1.text(68, 4, "unused antenna\ninserts", ha="center", fontsize=5.5, zorder=12)
for (x0, y0), (x1, y1) in (((20, 70), (-5, 112)), ((25, 70), (80, 118)), ((30, 72), (39.5, 104)),
                           ((40, 60), (62, 40)), ((15, 72), (-20, 118)), ((35, 74), (90, 108))):
    a1.add_patch(FancyArrowPatch((x0, y0), (x1, y1), connectionstyle="arc3,rad=0.45", arrowstyle="-",
                                 color=C["wire"], lw=1.4, alpha=0.7, zorder=10))
a1.text(39, 92, "~25 single Dupont jumpers\nlooping 30-60 mm above the deck", ha="center", fontsize=7.5, color=C["wire"],
        zorder=13, bbox=dict(fc="w", ec=C["wire"], alpha=0.85))
a1.text(-58, 60, "fuse holder +\npower leads\nhang outside\n(photo 2)", fontsize=7, color="#a00", zorder=13)
a1.text(84, 75, "breadboard contacts:\nthe 21 Nov IMU fault\nwas a bad ground wire", fontsize=6.5, color=C["bb"], zorder=13)

base(a2, "PROPOSED  (concept: keep rails + deck v4.1, use the hard points)")
rect(a2, 42, 8, 82, 68, C["hub"], alpha=0.85, z=6)
a2.text(62, 22, "SENSOR HUB 40 x 60\nC6 + BNO08x +\nI2C / 5V bus, soldered", ha="center", va="center", fontsize=6.5,
        zorder=14, bbox=dict(fc="w", ec=C["hub"], alpha=0.9))
# harness channels
for pts in (((10, 77), (6, 92)), ((70, 70), (73, 92)), ((39.5, 70), (39.5, 100))):
    a2.add_patch(FancyArrowPatch(*pts, arrowstyle="-|>", mutation_scale=12, color=C["wire"], lw=3, zorder=11))
a2.text(-1, 84, "L driver\nharness", fontsize=6.5, color=C["wire"], ha="right", zorder=13)
a2.text(80, 84, "R driver\nharness", fontsize=6.5, color=C["wire"], ha="left", zorder=13)
a2.text(41, 86, "mast trunk\n(under deck)", fontsize=6.5, color=C["wire"], ha="left", zorder=13)
# speaker + amp on left rear hood points
L1, L2 = HP["Rail_L_Hood_RearLow"], HP["Rail_L_Hood_RearHigh"]
rect(a2, -17, 13, -2, 44, C["new"], alpha=0.9, z=7, label="SPK\n+ amp", tc="w", fs=6.5)
a2.text(-19, 28, "speaker bracket v1\non L rear pair", fontsize=6.5, ha="right", color=C["new"], zorder=13)
# right rear pair: power tidy
rect(a2, 81, 13, 95, 44, C["new"], alpha=0.6, z=7, label="fuse +\nlead\nclamp", tc="k", fs=6)
# cover points
for k in ("Rail_L_Hood_Middle", "Rail_R_Hood_Middle"):
    x, y, z = HP[k]
    a2.plot(x, y, "o", ms=11, mfc="none", mec=C["cover"], mew=2.2, zorder=13)
a2.text(-30, 64, "cover: 1 point per side\n(which one? assumed middle)", fontsize=6.5, color=C["cover"], ha="center", zorder=13)
# drop sensors
rect(a2, -22, 160, 23, 180, C["new"], alpha=0.9, z=7, label="drop sensor FL", tc="w", fs=6.5)
rect(a2, 56, 160, 101, 180, C["new"], alpha=0.9, z=7, label="drop sensor FR", tc="w", fs=6.5)
rect(a2, 17, -50, 62, -30, C["new"], alpha=0.9, z=7, label="drop sensor REAR", tc="w", fs=6.5)
a2.text(39.5, 152, "front bracket on existing chassis / rail-foot M3 (to measure)", ha="center", fontsize=6.5,
        color=C["new"], zorder=13)
# encoders
for (x, y, t) in ((-15, 110, "encoder\nL motor (front)"), (94, 10, "encoder\nR motor (rear)")):
    a2.plot(x, y, "D", ms=9, mfc=C["new"], mec="k", zorder=13)
    a2.text(x, y - 11, t, ha="center", fontsize=6.5, zorder=13)
a2.text(39.5, -12, "LIFT-OFF PLANE: upper unit unplugs at\none connector strip (motors, power,\nencoders, drop sensors)",
        ha="center", fontsize=6.5, zorder=13, bbox=dict(fc="w", ec="k", alpha=0.85))

hand = [Rectangle((0, 0), 1, 1, fc=C["deck"], ec="k"), Rectangle((0, 0), 1, 1, fc=C["drv"]),
        Rectangle((0, 0), 1, 1, fc=C["s3"]), Rectangle((0, 0), 1, 1, fc=C["hub"]), Rectangle((0, 0), 1, 1, fc=C["new"]),
        plt.Line2D([], [], marker="o", ls="", mfc="#ffd23f", mec="k"), plt.Line2D([], [], marker="x", ls="", color="k")]
fig.legend(hand, ["upper deck v4.1 (fits)", "drivers on wedges", "S3 + expander (signal hub)", "new sensor hub board",
                  "new parts (concept)", "rail hood inserts (6)", "rail feet"], loc="lower center", ncol=7, fontsize=9)
fig.suptitle("Gladiator body v3 concept - top view, real CAD positions; proposed items are concept only", fontsize=13)
fig.tight_layout(rect=(0, 0.04, 1, 0.97))
fig.savefig(os.path.join(HERE, "layout_now_vs_proposed.png"), dpi=110)
print("layout_now_vs_proposed.png")

# annotated photos
P = os.path.join(HERE, "photos")
notes = {
    "20261125_02_left-side-S3-expander-antenna.jpg": [
        ((640, 760), "1 S3 expander"), ((520, 520), "2 jumper loops"), ((925, 940), "3 fuse lead outside"),
        ((900, 470), "4 antenna"), ((470, 1000), "5 battery"), ((150, 700), "6 L driver"),
        ((835, 1075), "7 loose JST lead")],
    "20261125_03_right-side-C6-IMU-breadboard-switch.jpg": [
        ((470, 845), "1 C6"), ((640, 850), "2 IMU"), ((690, 790), "3 caps"), ((235, 730), "4 switch box"),
        ((620, 940), "5 hood insert"), ((110, 960), "6 SMA bracket"), ((620, 1110), "7 battery"),
        ((650, 380), "8 jumper loops")],
}
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 38)
except OSError:
    font = ImageFont.load_default()
tiles = []
for fn, pts in notes.items():
    im = Image.open(os.path.join(P, fn)).convert("RGB")
    d = ImageDraw.Draw(im)
    for (x, y), t in pts:
        d.ellipse((x - 16, y - 16, x + 16, y + 16), outline="#ffcc00", width=6)
        w = d.textlength(t, font=font)
        tx, ty = x + 22, y - 22
        if tx + w + 10 > im.width:
            tx = x - 22 - w - 6
        d.rectangle((tx - 4, ty - 2, tx + w + 6, ty + 44), fill=(0, 0, 0))
        d.text((tx, ty), t, fill="#ffcc00", font=font)
    tiles.append(im)
W = sum(t.width for t in tiles) + 20
sheet = Image.new("RGB", (W, max(t.height for t in tiles)), "white")
x = 0
for t in tiles:
    sheet.paste(t, (x, 0)); x += t.width + 20
sheet.thumbnail((2000, 2000))
sheet.save(os.path.join(HERE, "photos_annotated.jpg"), quality=85)
print("photos_annotated.jpg")
