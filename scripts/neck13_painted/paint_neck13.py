"""Paint supports on the step-13 neck in an Orca-exported 3MF.  python3 paint_neck13.py in.3mf out.3mf [--list]

Enforcers (paint_supports="4"): every real overhang patch (downward faces flatter than 30 deg, not on the bed) that is OUTSIDE the
collar bore and not a wire-path bridge. Blockers (paint_supports="8"): every downward face inside the collar bore zone (the 4 mm roof,
key pad undersides, mouth), so even tree(auto) cannot fill the bore. Per-object settings: enable_support, tree(manual),
support_on_build_plate_only. Coordinates are the STL frame (min corner at the origin); the collar axis is at (66.443, 66.443).
"""
import re, sys, zipfile, json, numpy as np
from collections import defaultdict
from pathlib import Path

SRC, DST = Path(sys.argv[1]), Path(sys.argv[2])
LIST = '--list' in sys.argv
AXIS = np.array([66.443, 66.443])
z = zipfile.ZipFile(SRC)
files = {n: z.read(n) for n in z.namelist()}
VX = re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"/>')
TR = re.compile(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"')
NL = '\n'
obj = [n for n in files if n.startswith('3D/Objects/')][0]
b = files[obj]
v = np.array([[float(a) for a in m] for m in VX.findall(b)])
f = np.array([[int(a) for a in m] for m in TR.findall(b)])
t = v[f] - v.min(0)
nr = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
ar = np.linalg.norm(nr, axis=1) / 2
nz = nr[:, 2] / np.maximum(2 * ar, 1e-12)
cen = t.mean(1)
rad = np.hypot(cen[:, 0] - AXIS[0], cen[:, 1] - AXIS[1])
down = np.where((nz < -0.866) & (t[:, :, 2].min(1) > 0.15) & (ar > 1e-6))[0]


def comps(sel):
    vmap = defaultdict(list)
    for i in sel:
        for p in t[i]:
            vmap[tuple(np.round(p, 3))].append(i)
    par = {i: i for i in sel}

    def fd(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    for l in vmap.values():
        for j in l[1:]:
            par[fd(j)] = fd(l[0])
    c = defaultdict(list)
    for i in sel:
        c[fd(i)].append(i)
    return [np.array(x) for x in c.values()]


patches = []
for c in comps(down):
    patches.append(dict(idx=c, area=float(ar[c].sum()), z=float(t[c][:, :, 2].mean()), cx=float(cen[c, 0].mean()), cy=float(cen[c, 1].mean()),
                        rmin=float(rad[c].min()), rmax=float(rad[c].max())))
patches.sort(key=lambda p: -p['area'])
if LIST:
    for p in patches:
        print('z %5.2f area %7.1f centre (%.1f, %.1f) radius from collar axis %.1f..%.1f  tris %d' % (p['z'], p['area'], p['cx'], p['cy'], p['rmin'], p['rmax'], len(p['idx'])))
    sys.exit(0)


def paint(b, mark):
    k = [-1]

    def rep(m):
        k[0] += 1
        return m.group(0) + (b' paint_supports="%d"' % mark[k[0]] if k[0] in mark else b'')
    out = TR.sub(rep, b)
    assert k[0] + 1 == len(f)
    return out


cfg = json.load(open(Path(__file__).with_name('paint_neck13_selection.json')))
mark, R = {}, {'enforce': [], 'block': [], 'skip': []}
for p in patches:
    key = [round(p['z'], 1), round(p['area'], 1)]
    if any(abs(p['z'] - a) < 0.3 and abs(p['area'] - b_) < 1.5 for a, b_ in cfg['enforce']):
        for i in p['idx']:
            mark[int(i)] = 4
        R['enforce'].append(key)
    elif p['rmax'] < cfg['bore_zone_r']:
        for i in p['idx']:
            mark[int(i)] = 8
        R['block'].append(key)
    elif p['area'] >= 2:
        R['skip'].append(key + ['c(%.0f,%.0f)' % (p['cx'], p['cy']), 'r%.0f' % p['rmin']])
assert len(R["enforce"]) == len(cfg["enforce"]), (R, cfg)
# blockers on EVERY downward-ish face inside the collar zone (bore, roof, key pads, tunnel mouth), whatever its angle, so no auto
# support can grow in the bore even if the per-object settings are lost: centroid within r 15.3 of the axis and below Z 37.6
extra = [i for i in range(len(f)) if i not in mark and nz[i] < -0.3 and rad[i] < 15.3 and cen[i, 2] < 37.6 and t[i][:, 2].min() > 0.15]
for i in extra:
    mark[i] = 8
R['extra_block_tris'] = len(extra)
files[obj] = paint(b, mark)
R['tris_enforce'] = sum(1 for x in mark.values() if x == 4); R['tris_block'] = sum(1 for x in mark.values() if x == 8)
s = files['Metadata/model_settings.config'].decode()
mm = re.search(r'  <object id="(\d+)">\n    <metadata key="name" value="[^"]+"/>\n', s)
s = (s[:mm.end()] + '    <metadata key="enable_support" value="1"/>' + NL + '    <metadata key="support_type" value="tree(manual)"/>' + NL +
     '    <metadata key="support_on_build_plate_only" value="1"/>' + NL + s[mm.end():])
files['Metadata/model_settings.config'] = s.encode()
with zipfile.ZipFile(DST, 'w', zipfile.ZIP_DEFLATED) as o:
    for n in z.namelist():
        o.writestr(n, files[n])
print(json.dumps(R, indent=1))
