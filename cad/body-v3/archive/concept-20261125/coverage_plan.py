"""Floor coverage at the FRONT of Gladiator (top view): one fixed ultrasonic vs alternatives. Rear is the mirror image.
Frame: X right, Y forward, floor Z=-36 (rev6 track bottom). Tracks X-50..0 and 79..129; front wheels end at Y164."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

FLOOR = -36.0


def rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def hit(p, d):
    d = d / np.linalg.norm(d)
    if d[2] >= -1e-6:
        return None
    t = (FLOOR - p[2]) / d[2]
    return p + t * d


def cone_footprint(p, axis, half_deg, n=180):
    axis = axis / np.linalg.norm(axis)
    a = np.cross(axis, [1, 0, 0])
    if np.linalg.norm(a) < 1e-6:
        a = np.cross(axis, [0, 1, 0])
    a /= np.linalg.norm(a)
    b = np.cross(axis, a)
    h = np.tan(np.radians(half_deg))
    pts = []
    for t in np.linspace(0, 2 * np.pi, n):
        q = hit(p, axis + h * (np.cos(t) * a + np.sin(t) * b))
        if q is not None:
            pts.append(q[:2])
    return np.array(pts)


def incidence(p, q):
    v = q - p
    return np.degrees(np.arccos(abs(v[2]) / np.linalg.norm(v)))


def base(ax, title):
    for x0 in (-50, 79):
        ax.add_patch(Rectangle((x0, -15), 50, 179, fc="#9a9da2", ec="#555", lw=1))
        ax.add_patch(Rectangle((x0, 164), 50, 30, fc="#e04040", alpha=.35, ec="#b02020", lw=1.2))
    ax.add_patch(Rectangle((0, 0), 79, 140, fc="#d8dadc", ec="#777", lw=1))
    ax.text(-25, 205, "floor ahead of\nLEFT track", ha="center", fontsize=9, color="#a01818")
    ax.text(104, 205, "floor ahead of\nRIGHT track", ha="center", fontsize=9, color="#a01818")
    ax.set_xlim(-75, 155)
    ax.set_ylim(95, 290)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=11.5, loc="left", fontweight="bold")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.text(39.5, 120, "robot\n(front end)", ha="center", fontsize=9, color="#444")


fig, axs = plt.subplots(2, 2, figsize=(15, 13.5))
axs = axs.flatten()
# A: one fixed ultrasonic, as modelled (face (39.5,174,5.6), tilted 30 deg forward, +-15 deg beam)
p = np.array([39.5, 174.0, 5.6])
ax = axs[0]
base(ax, "A. One fixed ultrasonic, tilted 30° (what you asked for)")
fp = cone_footprint(p, rot_x(np.radians(30)) @ np.array([0, 0, -1.0]), 15)
ax.add_patch(Polygon(fp, fc="#1a99bf", alpha=.75, ec="#0a5f80"))
ax.plot(*p[:2], "o", color="#1a4da6")
ax.text(39.5, 232, "beam spot\n26 mm wide", ha="center", fontsize=9, color="#0a5f80")
ax.text(-72, 270, "Sees only the floor BETWEEN the tracks: 0% of either red zone.\n"
        "To reach the red zones it must aim 55-60° off vertical; hard floors\n"
        "then bounce the sound away (no echo = false 'drop').\n"
        "It also reports only the NEAREST echo, so floor under one track\n"
        "hides a drop under the other.", fontsize=9, va="top")

# B: one ultrasonic on a small servo, higher (front of the deck, 86 mm up), aimed at each zone in turn
p = np.array([39.5, 160.0, 50.0])  # front of the deck, 86 mm above the floor
ax = axs[1]
base(ax, "B. One ultrasonic on a servo, mounted high, 3 aims (100% of each zone)")
for tx, col in ((-25, "#1a99bf"), (39.5, "#7fc6dd"), (104, "#1a99bf")):
    q = np.array([tx, 182.0, FLOOR])
    fp = cone_footprint(p, q - p, 15)
    ax.add_patch(Polygon(fp, fc=col, alpha=.6, ec="#0a5f80"))
    ang = incidence(p, q)
    ax.text(tx, 230 if tx != 39.5 else 248, f"{ang:.0f}° off vertical", ha="center", fontsize=9, color="#0a5f80")
ax.plot(*p[:2], "o", color="#1a4da6")
ax.text(-72, 285, "Covers both zones, one at a time (about 3 x 60 ms per sweep).\n"
        "Still about 40° off vertical at the tracks: works on carpet, doubtful\n"
        "on smooth hard floors. Adds a servo (shares one PWM pin front + rear).", fontsize=9, va="top")

# C: one 8x8 time-of-flight sensor (VL53L7CX type, 60 x 60 deg), same high mount, tilted 40 deg forward
ax = axs[2]
base(ax, "C. One 8x8 ToF sensor per end, mounted high (about 25% of each zone)")
R = rot_x(np.radians(10))
ys = np.radians(np.linspace(-30, 30, 9))
for i in range(8):
    for j in range(8):
        corners = []
        for (a, b) in ((ys[i], ys[j]), (ys[i + 1], ys[j]), (ys[i + 1], ys[j + 1]), (ys[i], ys[j + 1])):
            d = R @ np.array([np.tan(a), np.tan(b), -1.0])
            q = hit(p, d)
            if q is not None:
                corners.append(q[:2])
        if len(corners) == 4:
            ax.add_patch(Polygon(np.array(corners), fc="#2b9b48", alpha=.28, ec="#1d6b31", lw=.6))
ax.plot(*p[:2], "o", color="#1d6b31")
ax.text(-72, 285, "64 separate distances per reading (I2C, no extra GPIO; light, so no\n"
        "bounce-off on hard floors). But 60° x 60° from the centre only reaches\n"
        "the INNER quarter of each track zone this close to the wheels;\n"
        "further out the view widens, but from the centre it never\n"
        "reaches the outer half of either track.", fontsize=9, va="top")
# D: two fixed ultrasonics per end, straight down over each zone (the 25 Nov concept)
ax = axs[3]
base(ax, "D. Two fixed ultrasonics per end, pointing down (100%)")
for tx in (-25, 104):
    p = np.array([tx, 179.0, 0.0])
    fp = cone_footprint(p, np.array([0, 0, -1.0]), 15)
    ax.add_patch(Polygon(fp, fc="#1a99bf", alpha=.6, ec="#0a5f80"))
    ax.plot(tx, 179, "o", color="#1a4da6")
ax.text(-72, 285, "Each sensor looks straight down at its own track zone: best echo on\n"
        "any floor, no moving parts, no sweep delay. Costs 4 sensors and 5 GPIO\n"
        "(shared trigger + 4 echo) instead of 2 sensors and 3 GPIO.", fontsize=9, va="top")
fig.suptitle("Gladiator front drop sensing: floor seen ahead of the tracks (top view, front at the top; rear is the mirror image)",
             fontsize=13, x=0.01, ha="left")
fig.text(0.01, 0.015, "Concept geometry on assembly rev6. Ultrasonic beam drawn at ±15° (HC-SR04 '15°' read generously). "
         "ToF drawn at 60° x 60° (VL53L7CX class). Red = 30 mm of floor ahead of each track.", fontsize=9, color="#666")
plt.tight_layout(rect=(0, 0.03, 1, 0.95), h_pad=3.5)
plt.savefig("coverage_plan_front.png", dpi=100)
print("ok")
