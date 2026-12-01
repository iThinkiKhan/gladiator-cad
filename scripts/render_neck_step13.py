"""Picture of release step 13 (stiffer, fully seating neck): old vs new, in print orientation (collar on the bed).

Run on cad-lab: python3 scripts/render_neck_step13.py
Reads release/Gladiator_Head_v2_RELEASE.FCStd (new), release/superseded_step13_neck/Neck_Main_before_step13.brep (old),
release/neck_stiffness_step13.json (if present). Writes release/neck_step13.png
"""
import sys, math, json
sys.path.append('/usr/lib/freecad/lib')
from pathlib import Path
import numpy as np
import FreeCAD as A, Part, MeshPart
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Circle, Rectangle
from matplotlib.path import Path as MP
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

V = A.Vector
ROOT = Path(__file__).resolve().parent.parent
REL = ROOT / 'cad/head/v2-mast-20261028/release'
AX = V(39.5, 113.0, 0)
doc = A.openDocument(str(REL / 'Gladiator_Head_v2_RELEASE.FCStd'))
S = {o.Name: o.Shape.copy() for o in doc.Objects if o.TypeId == 'Part::Feature'}
NEW = S['Neck_Main']
OLD = Part.Shape(); OLD.read(str(REL / 'superseded_step13_neck' / 'Neck_Main_before_step13.brep'))
fe = json.loads((REL / 'neck_stiffness_step13.json').read_text()) if (REL / 'neck_stiffness_step13.json').exists() else None


def to_local(shape):
    s = shape.copy(); s.translate(-AX); s.rotate(V(), V(0, 0, 1), -225.0); return s


def rings(shape, n, d):
    try:
        w = shape.slice(n, d)
        if not w:
            return []
        f = Part.makeFace(w, 'Part::FaceMakerBullseye')
    except Exception:
        return []
    return [wi.discretize(Deflection=0.04) for fc in f.Faces for wi in fc.Wires]


def patch(ax, rs, proj, fc, a=0.9, ec='k', lw=0.4, ls='-', fill=True):
    verts, codes = [], []
    for pts in rs:
        q = [proj(p) for p in pts]; verts += q + [q[0]]; codes += [MP.MOVETO] + [MP.LINETO] * (len(q) - 1) + [MP.CLOSEPOLY]
    if verts:
        ax.add_patch(PathPatch(MP(verts, codes), fc=fc if fill else 'none', ec=ec, lw=lw, ls=ls, alpha=a))


def iso(ax, shape, el=22, az=125):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.2, Relative=False)
    tri = np.array([[(m.Points[i].x, m.Points[i].y, m.Points[i].z) for i in f] for f in m.Topology[1]]) if False else None
    pts = [(p.x, p.y, p.z) for p in m.Points]; tri = np.array([[pts[i] for i in f] for f in m.Facets_idx]) if hasattr(m, 'Facets_idx') else None
    if tri is None:
        pts = np.array([(p.x, p.y, p.z) for p in m.Points]); fcs = np.array([f.PointIndices for f in m.Facets]); tri = pts[fcs]
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nrm /= (np.linalg.norm(nrm, axis=1)[:, None] + 1e-12)
    light = np.array([0.35, -0.5, 0.8]); sh = np.clip(nrm @ light / np.linalg.norm(light), 0, 1) * 0.65 + 0.35
    ax.add_collection3d(Poly3DCollection(tri, facecolors=np.c_[sh, sh, sh], edgecolor='none'))
    c = np.array([14.0, 93.0, 146.0]); r = 47
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(el, az); ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()


fig = plt.figure(figsize=(21, 13))
ax = fig.add_subplot(2, 3, 1, projection='3d'); iso(ax, OLD); ax.set_title('BEFORE (print orientation, collar on the bed)', fontsize=11)
ax = fig.add_subplot(2, 3, 2, projection='3d'); iso(ax, NEW); ax.set_title('AFTER: two ribs under the pad, collar OD 30, wider post plate ring', fontsize=11)

# side section through a rib, arm frame (u along the arm toward the servo, z up)
ax = fig.add_subplot(2, 3, 3)
Cn, SGn, Rn, Tn, PDn, BLn, BUn = [to_local(S[k]) for k in ('Pan_Servo_Carriage', 'SG90_Pan_Reference', 'Pan_Rotor', 'Mast_Tube_v2', 'Pan_Raised_Pedestal', 'Pan_Bearing_Lower', 'Pan_Bearing_Upper')]
Nn, No = to_local(NEW), to_local(OLD)
yv = V(0, 1, 0)
for sh, col, a in ((Tn, '#8fb4d9', .6), (Rn, '#e3b04b', .5), (BLn, '#555', .6), (BUn, '#555', .6), (PDn, '#7fc47f', .35), (Cn, '#ddd', .5), (SGn, '#d66', .45)):
    patch(ax, rings(sh, yv, 10.5), lambda p: (p.x, p.z), col, a)
patch(ax, rings(Nn, yv, 10.5), lambda p: (p.x, p.z), '#bbbbbb', .9)
patch(ax, rings(No, yv, 10.5), lambda p: (p.x, p.z), None, 1, ec='r', lw=1.1, ls='--', fill=False)
ax.set_xlim(-24, 90); ax.set_ylim(108, 200); ax.set_aspect('equal'); ax.grid(alpha=.3)
ax.set_title('Side section through a rib (v = 10.5). Red dashed = old neck', fontsize=11); ax.set_xlabel('u, toward the pan servo (mm)'); ax.set_ylabel('Z (mm)')
ax.annotate('pad\n(servo + carriage on top)', (60, 163), (62, 183), fontsize=9, arrowprops=dict(arrowstyle='->'))
ax.annotate('rib: collar Z 119 up to the pad underside,\non under the pad strips to u 66', (30, 140), (32, 118), fontsize=9, arrowprops=dict(arrowstyle='->'))

# plan section through the collar below the split top: ribs, split, key pads, bolt axis
ax = fig.add_subplot(2, 3, 4)
for z, ls_, col in ((135.0, '-', '#bbbbbb'),):
    patch(ax, rings(Tn, V(0, 0, 1), z), lambda p: (p.x, p.y), '#8fb4d9', .7)
    patch(ax, rings(Nn, V(0, 0, 1), z), lambda p: (p.x, p.y), col, .9)
    patch(ax, rings(No, V(0, 0, 1), z), lambda p: (p.x, p.y), None, 1, ec='r', lw=1.0, ls='--', fill=False)
# world-frame axes for the clamp parts: bolt along world X, split on world -Y, key on +Y; draw them in the arm frame
th = math.radians(-225.0)
def wl(dx, dy): return (dx * math.cos(th) - dy * math.sin(th), dx * math.sin(th) + dy * math.cos(th))
bx0, by0 = wl(-19, 0); bx1, by1 = wl(19, 0)
ax.plot([bx0, bx1], [by0, by1], 'b-.', lw=1)
ax.annotate('bolt head side (-X lug)', (bx0, by0), (14, -25), color='b', fontsize=9, arrowprops=dict(arrowstyle='->', color='b'))
ax.annotate('wingnut side', (bx1, by1), (-34, 22), color='b', fontsize=9, arrowprops=dict(arrowstyle='->', color='b'))
sx, sy = wl(0, -15.5); ax.annotate('clamp split, open', (sx, sy), (14, 24), color='g', fontsize=9, arrowprops=dict(arrowstyle='->', color='g'))
kx, ky = wl(0, 11); ax.annotate('key pads on the flat (+Y)', (kx, ky), (-34, -22), color='m', fontsize=9, arrowprops=dict(arrowstyle='->', color='m'))
ax.text(14, 15.5, 'rib', fontsize=9); ax.text(14, -14.5, 'rib', fontsize=9)
ax.set_xlim(-36, 40); ax.set_ylim(-30, 30); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title('Plan at Z 135 (arm frame): ribs, collar OD 30, split stays open', fontsize=11)

# seat: section through the mast axis on the key plane, world YZ (key/flat on +Y)
ax = fig.add_subplot(2, 3, 5)
xv = V(1, 0, 0)
for sh, col, a in ((S['Mast_Tube_v2'], '#8fb4d9', .75),):
    patch(ax, rings(sh, xv, AX.x), lambda p: (p.y - AX.y, p.z), col, a)
patch(ax, rings(NEW, xv, AX.x), lambda p: (p.y - AX.y, p.z), '#bbbbbb', .9)
patch(ax, rings(OLD, xv, AX.x), lambda p: (p.y - AX.y, p.z), None, 1, ec='r', lw=1.0, ls='--', fill=False)
ax.set_xlim(-18, 18); ax.set_ylim(108, 160); ax.set_aspect('equal'); ax.grid(alpha=.3)
ax.set_title('Seat, section through the mast axis (+Y = key side, right). Red dashed = old', fontsize=11)
ax.annotate('two 12 mm key pads\n(was one 34 mm key)', (10, 121), (-17, 114), fontsize=9, arrowprops=dict(arrowstyle='->'))
ax.annotate('1 mm lead-in', (10.6, 113.4), (11, 108.8), fontsize=9, arrowprops=dict(arrowstyle='->'))
ax.annotate('tube top seats here (Z 150)', (-8, 150), (-17, 156), fontsize=9, arrowprops=dict(arrowstyle='->'))
ax.text(-17, 128, 'clamp split\n(gap, Z 113-142)', fontsize=9, color='g')

# numbers
ax = fig.add_subplot(2, 3, 6); ax.axis('off')
rows = ['WHAT CHANGED (all interfaces unchanged: post 20.05, circlip groove, bearing seats,',
        'pad and nut pockets, lead tunnel and groove, flange height, tube, key flat, bolt height)', '',
        'Flex:    2 truss ribs (4 mm) from the collar wall to the pad underside and on under the pad strips',
        'Spindle: collar OD 28 -> 30; post plate ring out to r 13 (0.6 mm tall, 0.4 under the bearing; seat untouched)',
        'Seat:    bore 10.2 -> 10.3, 1.0 mm lead-in, key 34 long -> two 12 mm pads, bolt hole -> 5.6 mm tall slot', '']
if fe:
    b, a = fe['belt50N']['before'], fe['belt50N']['after']
    rows += ['ROUGH FE (relative only, tube rigid, PLA E 2000 MPa), 50 N belt pull:',
             '  pad moves toward the post:  %.2f mm -> %.2f mm' % (abs(b['pad_u_mm']), abs(a['pad_u_mm'])),
             '  pad tips:                   %.1f deg -> %.1f deg' % (abs(b['pad_tilt_deg']), abs(a['pad_tilt_deg'])),
             '  belt centre distance lost:  %.1f mm -> %.1f mm  (x%.1f stiffer)' % (b['belt_slack_mm'], a['belt_slack_mm'], b['belt_slack_mm'] / a['belt_slack_mm']),
             '  post at the head, 10 N:     %.3f mm -> %.3f mm (the post itself was never the flexible part)' % (abs(fe['head_u_10N']['before']['post_u_at_z190_mm']), abs(fe['head_u_10N']['after']['post_u_at_z190_mm']))]
ax.text(0, 1, '\n'.join(rows), va='top', fontsize=10, family='monospace')
plt.tight_layout(); plt.savefig(REL / 'neck_step13.png', dpi=60)
print('wrote', REL / 'neck_step13.png')
