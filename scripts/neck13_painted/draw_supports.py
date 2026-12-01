"""Draw where the supports go, from the test G-code itself (top view by height, side view, and the collar bore at 3 layers).
python3 draw_supports.py test.gcode out.png"""
import re, sys, collections
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

G, OUT = sys.argv[1], sys.argv[2]
CX, CY = 135.44, 130.44
seg = {'wall': [], 'sup': [], 'int': []}      # (x0, y0, x1, y1, z, layer)
layer = 0; z = 0.0; feat = None; x = y = 0.0
for ln in open(G, errors='ignore'):
    if ln.startswith(';LAYER_CHANGE'): layer += 1
    elif ln.startswith(';Z:'): z = float(ln[3:])
    elif ln.startswith(';TYPE:'): feat = ln.split(':', 1)[1].strip()
    elif ln.startswith('G1') or ln.startswith('G0'):
        mx = re.search(r' X([\d.]+)', ln); my = re.search(r' Y([\d.]+)', ln)
        nx_ = float(mx.group(1)) if mx else x; ny_ = float(my.group(1)) if my else y
        if feat and ' E' in ln and (mx or my) and not re.search(r' E-', ln) and ln.startswith('G1'):
            k = 'wall' if feat in ('Outer wall', 'Inner wall', 'Overhang wall') else ('sup' if feat == 'Support' else ('int' if feat == 'Support interface' else None))
            if k: seg[k].append((x, y, nx_, ny_, z, layer))
        x, y = nx_, ny_
S = {k: np.array(v) for k, v in seg.items()}


def lc(a, ax, col, lw_mm, ax_range, fig_in, cmap=None, vals=None):
    segs = [[(r[0], r[1]), (r[2], r[3])] for r in a]
    lw = lw_mm * fig_in * 72 / ax_range
    c = LineCollection(segs, linewidths=lw, colors=col if cmap is None else None, cmap=cmap, capstyle='round')
    if cmap is not None:
        c.set_array(vals)
    ax.add_collection(c); return c


fig = plt.figure(figsize=(21, 13))
ax = fig.add_subplot(2, 3, 1)
lc(S['wall'][S['wall'][:, 5] == 1], ax, '#bbbbbb', 0.4, 140, 6)
lc(S['wall'], ax, '#d0d0d0', 0.4, 140, 6)
c = lc(S['sup'], ax, None, 0.4, 140, 6, cmap='viridis', vals=S['sup'][:, 4])
ax.set_xlim(60, 200); ax.set_ylim(55, 195); ax.set_aspect('equal'); ax.set_title('Top view: grey = neck walls, colour = support (by height)')
plt.colorbar(c, ax=ax, fraction=0.04, label='support height Z (mm)')
ax.plot([CX], [CY], 'r+', ms=14)
ax.annotate('collar bore (empty)', (CX, CY), (CX + 12, CY + 42), arrowprops=dict(arrowstyle='->', color='r'), color='r')

# side view: project onto the arm direction u (225 deg from the collar axis) and Z
ax = fig.add_subplot(2, 3, 2)
ux, uy = -np.sqrt(.5), -np.sqrt(.5)
def u(a): return (a[:, 0] - CX) * ux + (a[:, 1] - CY) * uy
for k, col, a_ in (('wall', '#777777', .5), ('sup', '#2a9d8f', .9), ('int', '#e76f51', .9)):
    if len(S[k]):
        ax.scatter(u(S[k][:, [0, 1]]), S[k][:, 4], s=0.3, c=col, alpha=a_ * 0.6, linewidths=0)
ax.set_xlim(-22, 82); ax.set_ylim(0, 66); ax.set_aspect('equal'); ax.set_xlabel('u toward the pan servo (mm)'); ax.set_ylabel('Z above bed (mm)')
ax.set_title('Side view (projected along the arm): grey part, green support, orange support interface'); ax.grid(alpha=.3)

# bore at three layers
def layer_pic(ax, L, title):
    for k, col in (('wall', '#999999'), ('sup', '#2a9d8f'), ('int', '#e76f51')):
        a = S[k][S[k][:, 5] == L]
        if len(a): lc(a, ax, col, 0.4, 56, 4.5)
    ax.set_xlim(CX - 28, CX + 28); ax.set_ylim(CY - 28, CY + 28); ax.set_aspect('equal'); ax.set_title(title, fontsize=10)
    from matplotlib.patches import Circle
    ax.add_patch(Circle((CX, CY), 10.3, fc='none', ec='r', lw=0.8, ls='--'))
for i, L in enumerate((20, 150, 183)):
    layer_pic(fig.add_subplot(2, 3, 4 + i), L, 'Layer %d (Z %.2f): red circle = collar bore, must have no green' % (L, 0.25 + 0.2 * (L - 1)))
ax = fig.add_subplot(2, 3, 3); ax.axis('off')
n_in = int(sum(1 for r in S['sup'] if np.hypot(r[2] - CX, r[3] - CY) < 10.0))
ax.text(0, 1, 'Test slice of the painted 3MF (Jim presets, scratch only, never delivered)\n\n'
              'supports: %d layers, first Z %.2f, last Z %.2f\n'
              'support segments ending inside the collar bore (r < 10): %d\n\n'
              'Support goes under: the servo pad, the flat part of both ribs,\n'
              'the C plate / flange and the riser step. Nothing in the bore,\n'
              'the post, or the lead tunnel and groove.' % (len(set(S['sup'][:, 5])), S['sup'][:, 4].min(), S['sup'][:, 4].max(), n_in), va='top', fontsize=12, family='monospace')
plt.tight_layout(); plt.savefig(OUT, dpi=55)
print('wrote', OUT, 'bore segments', n_in)
