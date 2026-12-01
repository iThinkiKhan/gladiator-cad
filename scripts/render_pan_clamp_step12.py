"""Picture of release step 12 rev 2 (pan stack M2 nut clamp): old vs new section through one screw, plus top views of the rotor nut
slots and the split ring.

Run on cad-lab: python3 scripts/render_pan_clamp_step12.py
Reads the release FCStd (new) and the v2 base FCStd (old). Writes cad/head/v2-mast-20261028/release/pan_clamp_step12.png
"""
import sys, math
sys.path.append('/usr/lib/freecad/lib')
from pathlib import Path
import FreeCAD as A, Part
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, PathPatch
from matplotlib.path import Path as MPath

V = A.Vector
ROOT = Path(__file__).resolve().parent.parent
REL = ROOT / 'cad/head/v2-mast-20261028/release'
NEW_FC = REL / 'Gladiator_Head_v2_RELEASE.FCStd'
OLD_FC = ROOT / 'cad/head/v2-mast-20261028/Gladiator_Head_v2_Mast.FCStd'
AX = V(39.5, 113, 0)
ANG = 225.0                                   # section through the screw that faces the servo at pan 0
C_NOM = 44.0
UDIR = V(-math.sqrt(.5), -math.sqrt(.5), 0)


def load(fc):
    d = A.openDocument(str(fc))
    s = {o.Name: o.Shape.copy() for o in d.Objects if o.TypeId == 'Part::Feature'}
    A.closeDocument(d.Name)
    return s


COL = {'Pan_Rotor': '#8fb4d9', 'Pan_Retainer': '#e3b04b', 'Pan_Raised_Pedestal': '#7fc47f',
       'Neck_Main': '#bbbbbb', 'Pan_Bearing_Lower': '#666', 'Pan_Bearing_Upper': '#666', 'Pan_Inner_Spacer': '#999',
       'Pan_Circlip_Envelope': '#444', 'Pan_Drive_Pulley': '#d9a0c8', 'Pan_Servo_Carriage': '#cfcfcf',
       'Pan_M2x20_Screws': '#202020', 'Pan_M2_Nuts': '#505050', 'Pan_Retainer_Half_A': '#e3b04b', 'Pan_Retainer_Half_B': '#e3b04b'}


def faces_section(shape, a=ANG):
    """filled faces of the cut by the vertical plane through the pan axis at angle a, as rings of (u, z); u = radius along a"""
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    n = V(-s_, c, 0)
    try:
        wires = shape.slice(n, n.dot(AX))
        if not wires:
            return []
        face = Part.makeFace(wires, 'Part::FaceMakerBullseye')
    except Exception:
        return []
    res = []
    for f in face.Faces:
        rings = []
        for w in f.Wires:
            pts = w.discretize(Deflection=0.02)
            r_ = [((p_.x - AX.x) * c + (p_.y - AX.y) * s_, p_.z) for p_ in pts]
            sa = 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(r_, r_[1:] + r_[:1]))
            outer = w.isSame(f.OuterWire)
            if (sa < 0) == outer:                  # outer ring counter-clockwise, holes clockwise
                r_ = r_[::-1]
            rings.append(r_)
        res.append(rings)
    return res


def fill_faces(ax, shape, color, z=2, a=ANG, ec='#222'):
    for rings in faces_section(shape, a):
        verts, codes = [], []
        for r_ in rings:
            if len(r_) < 3:
                continue
            verts += r_ + [r_[0]]
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(r_) - 1) + [MPath.CLOSEPOLY]
        if verts:
            ax.add_patch(PathPatch(MPath(verts, codes), fc=color, ec=ec, lw=0.5, zorder=z))


NEW = load(NEW_FC)
OLD = load(OLD_FC)
shift = UDIR * (40.0 - C_NOM)                      # show the belt setting at C 40, near the tight end
for S in (NEW, OLD):
    for n in ('Pan_Drive_Pulley', 'Pan_Servo_Carriage', 'SG90_Pan_Reference', 'Pan_Horn_Reference'):
        if n in S:
            S[n] = S[n].copy(); S[n].translate(shift)

fig = plt.figure(figsize=(14, 13))
gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1])
axo = fig.add_subplot(gs[0, 0]); axn = fig.add_subplot(gs[0, 1]); axt = fig.add_subplot(gs[1, 0]); axk = fig.add_subplot(gs[1, 1])

ORDER = ['Neck_Main', 'Pan_Servo_Carriage', 'Pan_Drive_Pulley', 'Pan_Bearing_Lower', 'Pan_Bearing_Upper', 'Pan_Inner_Spacer',
         'Pan_Circlip_Envelope', 'Pan_Rotor', 'Pan_Retainer', 'Pan_Retainer_Half_A', 'Pan_Retainer_Half_B', 'Pan_Raised_Pedestal',
         'Pan_M2x20_Screws', 'Pan_M2_Nuts']
for ax, S, ttl in ((axo, OLD, 'BEFORE: 4 x M2 self-tap, 3 mm ring + 3 mm pedestal base'),
                   (axn, NEW, 'NEW: 4 x M2 x 20 into M2 nuts in the rotor; same pedestal, ring split in 2')):
    for n in ORDER:
        if n in S:
            fill_faces(ax, S[n], COL.get(n, '#ccc'), z=4 if 'M2' in n else 2)
    ax.set_xlim(-30, 30); ax.set_ylim(147, 207); ax.set_aspect('equal')
    ax.set_title(ttl, fontsize=10.5, loc='left')
    ax.set_xlabel('mm from the pan axis, cut through one screw (servo side is right)', fontsize=8)
    ax.set_ylabel('height Z (mm)', fontsize=8)
    ax.grid(alpha=.25, lw=.4)
    ax.tick_params(labelsize=7)


# old M2 screw drawn by hand (not modelled in the CAD): pan head from the pedestal top into the 2.35 pilot
for sgn in (1, -1):
    u = 18.8 * sgn
    axo.add_patch(plt.Rectangle((u - 1.0, 167.0), 2.0, 13.0, fc='#202020', zorder=4))
    axo.add_patch(plt.Rectangle((u - 2.0, 180.0), 4.0, 1.6, fc='#202020', zorder=4))
axo.annotate('M2 self-tap in a 2.35 pilot,\n7 mm deep, ~1.5 mm wall each side\n(one already stripped)', xy=(18.0, 171), xytext=(-5, 151.5),
             fontsize=8, arrowprops=dict(arrowstyle='->', lw=.7))
axo.annotate('Pan_Retainer ring (3 mm)', xy=(-17, 175.5), xytext=(-29, 162.5), fontsize=8, arrowprops=dict(arrowstyle='->', lw=.7))
axo.annotate('pedestal base 3 mm', xy=(-21, 178.5), xytext=(-29, 186), fontsize=8, arrowprops=dict(arrowstyle='->', lw=.7))
axo.annotate('drive pulley 1 mm above the base', xy=(24, 181.6), xytext=(-5, 202.5), fontsize=8,
             arrowprops=dict(arrowstyle='->', lw=.7))

axn.annotate('same pedestal, not reprinted\n(its own 2.6 holes, same screw place)', xy=(-21, 178.5), xytext=(-29, 186), fontsize=8,
             arrowprops=dict(arrowstyle='->', lw=.7))
axn.annotate('ring: same shape, split in 2 halves', xy=(-17, 175.5), xytext=(-29, 158), fontsize=8, arrowprops=dict(arrowstyle='->', lw=.7))
axn.annotate('M2 x 20 through a 2.6 hole', xy=(18.8, 171), xytext=(-5, 202.5), fontsize=8, arrowprops=dict(arrowstyle='->', lw=.7))
axn.annotate('M2 nut slides in from the side (slot 4.5 AF x 3.0),\nbelow the bearing seat where the wall is 6.5 mm', xy=(20.5, 164.3),
             xytext=(-14, 150), fontsize=8, arrowprops=dict(arrowstyle='->', lw=.7))


def draw_slice(ax, shape, z, dx=0.0, dy=0.0, **kw):
    for w in shape.slice(V(0, 0, 1), z):
        pts = [((p_.x - AX.x) + dx, (p_.y - AX.y) + dy) for p_ in w.discretize(Deflection=0.02)]
        ax.add_patch(Polygon(pts, closed=True, **kw))


rot = NEW['Pan_Rotor']
draw_slice(axt, rot, 172.0, fc='none', ec='#2a5a8a', lw=1.0)
draw_slice(axt, rot, 164.3, fc='#8fb4d9', ec='#222', lw=0.6, alpha=.85)
draw_slice(axt, NEW['Pan_M2_Nuts'], 165.0, fc='#505050', ec='#111', lw=0.5)
axt.set_xlim(-25, 25); axt.set_ylim(-25, 25); axt.set_aspect('equal'); axt.grid(alpha=.25, lw=.4); axt.tick_params(labelsize=7)
axt.set_title('Rotor from above, cut at the nut slots (Z 164.3); blue line = bearing seat', fontsize=9.5, loc='left')
u = UDIR
axt.annotate('servo side', xy=(u.x * 22, u.y * 22), xytext=(u.x * 22 - 2, u.y * 22 - 3), fontsize=7, color='#555')

for h, col in (('Pan_Retainer_Half_A', '#e3b04b'), ('Pan_Retainer_Half_B', '#d18f1f')):
    draw_slice(axk, NEW[h], 175.5, dx=70, dy=-5, fc=col, ec='#222', lw=0.5)
axk.text(48, -31, 'split ring, 2 identical halves', fontsize=8.5)
axk.set_xlim(0, 95); axk.set_ylim(-35, 25); axk.set_aspect('equal'); axk.axis('off')
txt = ('Print (PLA, your presets):\n'
       ' 09 Pan_Rotor_M2Nuts\n'
       '    lower seat on the bed, no support\n'
       ' 10 Pan_Retainer_Half_print2\n'
       '    flat, print 2\n'
       ' Pedestal: NOT reprinted.\n\n'
       'Hardware: 4 x M2 x 20 pan head\n'
       ' (x 18 fits too), 4 x M2 nut\n'
       ' (nylon-insert M2 nuts fit too).\n\n'
       'Ring swap, head stays on the post:\n'
       ' back the 4 screws up, lift the\n'
       ' head a hair, slide halves out.\n'
       'Rotor swap: lift the head off the\n'
       ' post in one piece (yoke stays on).')
axk.text(0, 24, txt, va='top', family='monospace', fontsize=7.8)
fig.suptitle('Gladiator masthead v2, release step 12 rev 2: pan rotor to pedestal clamp (2026-11-09)', fontsize=12.5, x=0.01, ha='left')
fig.tight_layout(rect=(0, 0, 1, 0.96))
out = REL / 'pan_clamp_step12.png'
fig.savefig(out, dpi=130)
print('wrote', out)
