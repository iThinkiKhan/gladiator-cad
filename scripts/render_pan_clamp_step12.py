"""Picture of release step 12 (pan stack M3 clamp): old vs new section through one screw, plus a top view of the new rotor.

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
       'Pan_M3x10_Bolts': '#202020', 'Pan_M3_Nuts': '#505050'}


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
         'Pan_Circlip_Envelope', 'Pan_Rotor', 'Pan_Retainer', 'Pan_Raised_Pedestal', 'Pan_M3x10_Bolts', 'Pan_M3_Nuts']
for ax, S, ttl in ((axo, OLD, 'BEFORE: 4 x M2 self-tap, 3 mm ring + 3 mm pedestal base'),
                   (axn, NEW, 'NEW: 4 x M3 x 10 into captured nuts, ring merged into pedestal')):
    for n in ORDER:
        if n in S:
            fill_faces(ax, S[n], COL.get(n, '#ccc'), z=4 if 'M3' in n else 2)
    ax.set_xlim(-30, 30); ax.set_ylim(147, 207); ax.set_aspect('equal')
    ax.set_title(ttl, fontsize=10.5, loc='left')
    ax.set_xlabel('mm from the pan axis, cut through one screw (servo side is right)', fontsize=8)
    ax.set_ylabel('height Z (mm)', fontsize=8)
    ax.grid(alpha=.25, lw=.4)
    ax.tick_params(labelsize=7)

# old M2 screw drawn by hand (not modelled in the CAD): M2 x 10 pan head from the pedestal top
for sgn in (1, -1):
    u = 18.8 * sgn
    axo.add_patch(plt.Rectangle((u - 1.0, 170.0), 2.0, 10.0, fc='#202020', zorder=4))
    axo.add_patch(plt.Rectangle((u - 1.9, 180.0), 3.8, 1.4, fc='#202020', zorder=4))
axo.annotate('M2 self-tap in a 2.35 pilot,\n~1.5 mm wall each side\n(one already stripped)', xy=(18.0, 172), xytext=(-5, 151.5), fontsize=8,
             arrowprops=dict(arrowstyle='->', lw=.7))
axo.annotate('Pan_Retainer ring (3 mm)', xy=(-21, 175.5), xytext=(-29, 162.5), fontsize=8, arrowprops=dict(arrowstyle='->', lw=.7))
axo.annotate('pedestal base 3 mm', xy=(-21, 178.5), xytext=(-29, 186), fontsize=8, arrowprops=dict(arrowstyle='->', lw=.7))
axo.annotate('drive pulley 1 mm above the base:\nM2 heads stand up into that gap', xy=(24, 181.6), xytext=(-5, 202.5), fontsize=8,
             arrowprops=dict(arrowstyle='->', lw=.7))

axn.annotate('M3 x 10 socket head,\nflush in a 6.2 x 3.2 counterbore', xy=(19.5, 179.3), xytext=(-5, 202.5), fontsize=8, arrowprops=dict(arrowstyle='->', lw=.7))
axn.annotate('M3 nut slides in sideways\n(slot 6.0 AF x 2.6, open to the outside)', xy=(22.5, 169), xytext=(-5, 151.5), fontsize=8,
             arrowprops=dict(arrowstyle='->', lw=.7))
axn.annotate('6 mm pedestal base = old ring + old base\n(bears on the bearing outer race as before)', xy=(-16, 175.5), xytext=(-29, 186), fontsize=8,
             arrowprops=dict(arrowstyle='->', lw=.7))
axn.annotate('rotor flange r 24.5\n(lower body r 21.5 unchanged:\nneck arm 1 mm away)', xy=(-24.4, 170), xytext=(-29, 160), fontsize=8,
             arrowprops=dict(arrowstyle='->', lw=.7))

# top view of the new rotor (looking down), slots and screws
rot = NEW['Pan_Rotor']
for z, col, lab in ((172.0, '#8fb4d9', None),):
    for w in rot.slice(V(0, 0, 1), z):
        pts = [((p_.x - AX.x), (p_.y - AX.y)) for p_ in w.discretize(Deflection=0.02)]
        axt.add_patch(Polygon(pts, closed=True, fc='none', ec='#2a5a8a', lw=1.0))
for w in rot.slice(V(0, 0, 1), 168.9):
    pts = [((p_.x - AX.x), (p_.y - AX.y)) for p_ in w.discretize(Deflection=0.02)]
    axt.add_patch(Polygon(pts, closed=True, fc='#8fb4d9', ec='#222', lw=0.6, alpha=.85))
for w in NEW['Pan_M3_Nuts'].slice(V(0, 0, 1), 169.0):
    pts = [((p_.x - AX.x), (p_.y - AX.y)) for p_ in w.discretize(Deflection=0.02)]
    axt.add_patch(Polygon(pts, closed=True, fc='#505050', ec='#111', lw=0.5))
axt.set_xlim(-28, 28); axt.set_ylim(-28, 28); axt.set_aspect('equal'); axt.grid(alpha=.25, lw=.4); axt.tick_params(labelsize=7)
axt.set_title('New rotor, top view, cut at the nut slots (Z 169)', fontsize=10, loc='left')
u = UDIR
axt.annotate('servo side', xy=(u.x * 24, u.y * 24), xytext=(u.x * 24 - 2, u.y * 24 - 3), fontsize=7, color='#555')

axk.axis('off')
txt = ('Parts to print (2 files, PLA):\n'
       '  09  Pan_Rotor_M3Nuts             lower bearing seat on the bed, no support\n'
       '  03  Pan_Raised_Pedestal_M3Clamp  base on the bed, supports under the top plate\n'
       '        (the old Pan_Retainer ring is not needed any more)\n\n'
       'Hardware: 4 x M3 x 10 socket head cap screw (not 8, not 12),\n'
       '          4 x M3 hex nut.\n'
       'Bearings, spacer, circlip, pulley: re-used, unchanged.\n\n'
       'Order: bearings into rotor, rotor onto the post, circlip.\n'
       'Push the 4 nuts into the side slots. Pedestal on, 4 screws\n'
       'down through the top-plate holes, then the yoke\n'
       '(2 of the screws are under the yoke floor; a 2.5 mm hex key\n'
       'still reaches all 4 with the yoke on).\n\n'
       'Section drawn with the belt at C 40 (near the tight end).')
axk.text(0, 1, txt, va='top', family='monospace', fontsize=8.6)
fig.suptitle('Gladiator masthead v2, release step 12: pan rotor to pedestal clamp (2026-11-09)', fontsize=12.5, x=0.01, ha='left')
fig.tight_layout(rect=(0, 0, 1, 0.96))
out = REL / 'pan_clamp_step12.png'
fig.savefig(out, dpi=130)
print('wrote', out)
