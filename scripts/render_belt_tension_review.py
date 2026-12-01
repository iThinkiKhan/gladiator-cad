"""Belt tension review picture: vertical cut through the pan axis and the pan servo shaft (C 44), with the belt pull and the
lever arms it works on. Read-only. Run on cad-lab: python3 scripts/render_belt_tension_review.py
Writes cad/head/v2-mast-20261028/release/belt_tension_review.png
"""
import sys, math
sys.path.append('/usr/lib/freecad/lib')
from pathlib import Path
import FreeCAD as A, Part
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, FancyArrowPatch
from matplotlib.path import Path as MPath

V = A.Vector
ROOT = Path(__file__).resolve().parent.parent
REL = ROOT / 'cad/head/v2-mast-20261028/release'
AX = V(39.5, 113, 0)
ANG = 225.0                                 # the servo sits along this direction from the pan axis
d = A.openDocument(str(REL / 'Gladiator_Head_v2_RELEASE.FCStd'))
S = {o.Name: o.Shape.copy() for o in d.Objects if o.TypeId == 'Part::Feature'}
A.closeDocument(d.Name)


def faces_section(shape, a=ANG):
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
            if (sa < 0) == w.isSame(f.OuterWire):
                r_ = r_[::-1]
            rings.append(r_)
        res.append(rings)
    return res


def fill(ax, n, col, z=2):
    if n not in S:
        return
    for rings in faces_section(S[n]):
        verts, codes = [], []
        for r_ in rings:
            if len(r_) < 3:
                continue
            verts += r_ + [r_[0]]
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(r_) - 1) + [MPath.CLOSEPOLY]
        if verts:
            ax.add_patch(PathPatch(MPath(verts, codes), fc=col, ec='#222', lw=0.5, zorder=z))


COL = [('Neck_Main', '#bbbbbb'), ('Pan_Servo_Carriage', '#9fd39f'), ('SG90_Pan_Reference', '#5b7fb5'), ('Pan_Horn_Reference', '#f0f0f0'),
       ('Pan_Drive_Pulley', '#d9a0c8'), ('Pan_Belt_Reference', '#333333'), ('Tensioner_M3x20_Envelope', '#202020'),
       ('Tensioner_Nut_Envelope', '#606060'), ('Pan_Raised_Pedestal', '#7fc47f'), ('Pan_Rotor', '#8fb4d9'),
       ('Pan_Retainer_Half_A', '#e3b04b'), ('Pan_Retainer_Half_B', '#e3b04b'), ('Pan_Bearing_Lower', '#666'), ('Pan_Bearing_Upper', '#666')]
fig = plt.figure(figsize=(18, 7.6))
gs = fig.add_gridspec(1, 2, width_ratios=[1.7, 1])
ax = fig.add_subplot(gs[0, 0]); axk = fig.add_subplot(gs[0, 1])
for n, c in COL:
    fill(ax, n, c, z=3 if n in ('Pan_Belt_Reference', 'Tensioner_M3x20_Envelope') else 2)
ax.set_xlim(-25, 105); ax.set_ylim(148, 205); ax.set_aspect('equal'); ax.grid(alpha=.25, lw=.4); ax.tick_params(labelsize=7)
ax.set_xlabel('mm from the pan axis toward the pan servo (C 44 shown)', fontsize=8); ax.set_ylabel('height Z (mm)', fontsize=8)
ax.set_title('Cut through the pan axis and the pan servo shaft', fontsize=10.5, loc='left')

zb = sum(S['Pan_Belt_Reference'].BoundBox.ZMin + S['Pan_Belt_Reference'].BoundBox.ZMax for _ in [0]) / 2
zc = S['Pan_Servo_Carriage'].BoundBox.ZMax
tb = S['Tensioner_M3x20_Envelope'].BoundBox
zt = (tb.ZMin + tb.ZMax) / 2
zboss = S['SG90_Pan_Reference'].BoundBox.ZMin + 28.5
C = 44.0
ax.add_patch(FancyArrowPatch((C + 10, zb), (C - 2, zb), arrowstyle='-|>', mutation_scale=16, color='#c0392b', lw=2.2, zorder=6))
ax.text(C + 11, zb + 0.8, 'belt pull on the servo pulley\n(both strands, toward the pan axis)', fontsize=8, color='#c0392b', zorder=6)
ax.plot([C - 4, C + 52], [zb, zb], color='#c0392b', lw=.7, ls='--', zorder=5)
for k, (z, lab) in enumerate(((zboss, 'servo output boss'), (zc, 'carriage top / servo ears'), (zt, 'tensioner screw axis'))):
    x_ = C + 24 + 9 * k
    ax.plot([C + 2, x_ + 1], [z, z], color='#c0392b', lw=.7, ls='--', zorder=5)
    ax.annotate('', xy=(x_, z), xytext=(x_, zb), arrowprops=dict(arrowstyle='<->', lw=.8, color='#c0392b'), zorder=6)
    ax.text(x_ + .6, (z + zb) / 2, '%.1f' % (zb - z), fontsize=8.5, color='#c0392b', zorder=6, rotation=90, va='center')
    ax.text(x_ + 1.5, z - 1.6, lab, fontsize=7.5, color='#7a2418')
ax.text(-24, 202, 'belt line Z %.1f' % zb, fontsize=8)

axk.axis('off')
txt = ('Belt pull and what holds it (CAD heights, C 44)\n'
       '-----------------------------------------------\n'
       'SG90 stall 0.18 N.m on the 60T (r 19.1) = 9.3 N between the\n'
       'strands. To keep the slack strand from going loose the belt\n'
       'needs about 10 N total, which bends the servo:\n'
       '  %.1f mm above the output boss  -> 0.1 N.m on the SG90 shaft\n'
       '  %.1f mm above the ear screws   -> 0.2 N.m on 2 M2 self-tap\n'
       '        ear screws in a 3 mm PLA plate\n'
       '  %.1f mm above the tensioner screw tip (bears on PLA)\n\n'
       'Where tension is lost over rough ground\n'
       ' 1 tensioner screw not locked: vibration backs it off\n'
       ' 2 its tip presses bare PLA on the neck pad: creeps in\n'
       ' 3 servo ears flex, ear screws are self-tap in PLA\n'
       ' 4 pulley is cantilevered on the SG90 shaft + horn:\n'
       '   plastic gears, one bushing, horn spline play\n'
       ' 5 the carriage only holds by clamp friction\n'
       '   (fixed setting: any creep anywhere = looser belt)\n\n'
       'Options (none built yet)\n'
       ' A  no reprint: jam nut on the tensioner screw,\n'
       '    steel washer glued where its tip bears\n'
       ' B  carriage reprint: spring in the tensioner lug\n'
       '    = constant belt force, takes up creep and bumps;\n'
       '    screw sets the preload + hard stop against jumping\n'
       ' C  carriage reprint: M2 heat-set inserts for the\n'
       '    servo ears (no self-tap)\n'
       ' D  bearing over the pulley on a bridge from the\n'
       '    carriage: pulley held at both ends (bigger job)\n'
       ' E  MG90S (metal gears, ball-bearing shaft), same\n'
       '    size as the SG90: not checked against the horn\n'
       '    pocket' % (zb - zboss, zb - zc, zb - zt))
axk.text(0, 1, txt, va='top', family='monospace', fontsize=8.6, transform=axk.transAxes)
fig.suptitle('Gladiator masthead v2: pan belt tension review (2026-11-09)', fontsize=12.5, x=0.01, ha='left')
fig.tight_layout(rect=(0, 0, 1, 0.95))
out = REL / 'belt_tension_review.png'
fig.savefig(out, dpi=125)
print('wrote', out, 'belt', round(zb, 2), 'carriage top', round(zc, 2), 'tensioner axis', round(zt, 2), 'boss', round(zboss, 2))
