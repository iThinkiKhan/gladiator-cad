"""Rough voxel FE of the Neck_Main before / after release step 13 (Claude, 2026-11-13). NOT a certified analysis.

8-node brick elements, 1 mm voxels, isotropic PLA E = 2000 MPa, nu 0.35 (printed parts are weaker across layers: only the RATIO between the
two necks means anything, the absolute millimetres are not predictions). The mast tube is treated as rigid: every node on the collar bore wall
(r < 11, Z <= 149) is fixed. The clamp split, bolt play and the 1 mm bridged post plate are not resolved.

Load cases (local frame: u along the arm toward the pan servo, v across it, 225 deg in world):
  belt50N     belt pull 50 N (2 x 25 N): ring pulled toward the servo (+u) at the two bearing seats (the force is at Z 190, so the upper
              bearing carries 2.09 x and the lower -1.09 x), carriage pulls the pad toward the post (-u) at the pad top plus the tipping couple
              from the belt height (belt Z 188 over the pad top 164.7) as +-F*23.3/36 vertical forces at the pad ends.
              Reported: belt_slack = how much the pulley/ring centre distance closes (mm).
  head_u_10N / head_v_10N   10 N sideways on the head at Z 190 through the bearing seats, along / across the arm: post deflection at Z 190.

Run on cad-lab:  python3 scripts/neck_stiffness_fe_step13.py
Reads cad/head/v2-mast-20261028/release/Gladiator_Head_v2_RELEASE.FCStd (new neck) and release/superseded_step13_neck/Neck_Main_before_step13.brep.
Writes release/neck_stiffness_step13.json.
"""
import sys, time, json
sys.path.append('/usr/lib/freecad/lib')
from pathlib import Path
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from matplotlib.path import Path as MPath
import FreeCAD as A
import Part

V = A.Vector
ROOT = Path(__file__).resolve().parent.parent
REL = ROOT / 'cad/head/v2-mast-20261028/release'
AX = V(39.5, 113.0, 0)
H, E, NU = 1.0, 2000.0, 0.35
U0, U1, V0, V1, Z0, Z1 = -22.0, 81.0, -28.0, 17.0, 113.0, 178.0
nx, ny, nz = int((U1 - U0) / H), int((V1 - V0) / H), int((Z1 - Z0) / H)


def to_local(shape):
    s = shape.copy(); s.translate(-AX); s.rotate(V(), V(0, 0, 1), -225.0); return s


def rings_z(shape, z):
    w = shape.slice(V(0, 0, 1), z)
    if not w:
        return []
    f = Part.makeFace(w, 'Part::FaceMakerBullseye')
    return [wi.discretize(Deflection=0.05) for fc in f.Faces for wi in fc.Wires]


def voxelize(shape_local):
    xs = U0 + H * (np.arange(nx) + 0.5); ys = V0 + H * (np.arange(ny) + 0.5)
    X, Y = np.meshgrid(xs, ys, indexing='ij'); pts = np.c_[X.ravel(), Y.ravel()]
    m = np.zeros((nx, ny, nz), bool)
    for k in range(nz):
        try:
            rings = rings_z(shape_local, Z0 + H * (k + 0.5))
        except Exception:
            continue
        acc = np.zeros(len(pts), bool)
        for r in rings:
            acc ^= MPath(np.array([(p.x, p.y) for p in r])).contains_points(pts)
        m[:, :, k] = acc.reshape(nx, ny)
    return m


def ke_unit():
    D = E / ((1 + NU) * (1 - 2 * NU)) * np.array([[1 - NU, NU, NU, 0, 0, 0], [NU, 1 - NU, NU, 0, 0, 0], [NU, NU, 1 - NU, 0, 0, 0],
                                                  [0, 0, 0, (1 - 2 * NU) / 2, 0, 0], [0, 0, 0, 0, (1 - 2 * NU) / 2, 0], [0, 0, 0, 0, 0, (1 - 2 * NU) / 2]])
    nodes = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
    g = 1 / np.sqrt(3); K = np.zeros((24, 24))
    for gx in (-g, g):
        for gy in (-g, g):
            for gz in (-g, g):
                dN = 0.125 * np.array([[n[0] * (1 + n[1] * gy) * (1 + n[2] * gz), n[1] * (1 + n[0] * gx) * (1 + n[2] * gz),
                                        n[2] * (1 + n[0] * gx) * (1 + n[1] * gy)] for n in nodes]) * 2.0
                B = np.zeros((6, 24))
                for i in range(8):
                    B[0, 3 * i] = dN[i, 0]; B[1, 3 * i + 1] = dN[i, 1]; B[2, 3 * i + 2] = dN[i, 2]
                    B[3, 3 * i] = dN[i, 1]; B[3, 3 * i + 1] = dN[i, 0]; B[4, 3 * i + 1] = dN[i, 2]; B[4, 3 * i + 2] = dN[i, 1]
                    B[5, 3 * i] = dN[i, 2]; B[5, 3 * i + 2] = dN[i, 0]
                K += B.T @ D @ B * 0.125
    return K


KE = ke_unit()


def solve(mask, loads_fn):
    ii, jj, kk = np.nonzero(mask)
    nid = lambda i, j, k: (i * (ny + 1) + j) * (nz + 1) + k
    corners = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    conn = np.stack([nid(ii + a, jj + b, kk + c) for a, b, c in corners], 1)
    used = np.unique(conn); remap = -np.ones((nx + 1) * (ny + 1) * (nz + 1), int); remap[used] = np.arange(len(used))
    conn = remap[conn]; nn = len(used)
    dof = (conn[:, :, None] * 3 + np.arange(3)).reshape(len(conn), 24)
    K = sp.coo_matrix((np.tile(KE.ravel(), len(conn)) * H, (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())), shape=(3 * nn, 3 * nn)).tocsr()
    gi = used // ((ny + 1) * (nz + 1)); gj = (used // (nz + 1)) % (ny + 1); gk = used % (nz + 1)
    X = np.c_[U0 + H * gi, V0 + H * gj, Z0 + H * gk]; r = np.hypot(X[:, 0], X[:, 1])
    fixed = np.where((r < 11.0) & (X[:, 2] <= 149.0))[0]
    free = np.ones(3 * nn, bool)
    for d in range(3):
        free[3 * fixed + d] = False
    f = np.zeros(3 * nn); loads_fn(X, r, f)
    Kff = K[free][:, free]; dinv = 1.0 / Kff.diagonal()
    u_f, info = spl.cg(Kff, f[free], rtol=1e-7, maxiter=20000, M=spl.LinearOperator(Kff.shape, matvec=lambda x: dinv * x))
    assert info == 0, info
    u = np.zeros(3 * nn); u[free] = u_f
    return X, r, u.reshape(nn, 3)


def band(X, r, z0, z1): return np.where((r >= 9.0) & (r <= 10.5) & (X[:, 2] >= z0) & (X[:, 2] <= z1))[0]


def pad_nodes(X): return np.where((X[:, 2] >= 164.2) & (X[:, 2] <= 165.2) & (X[:, 0] >= 38) & (X[:, 0] <= 78) & (np.abs(X[:, 1]) >= 7.0) & (np.abs(X[:, 1]) <= 15.6))[0]


def head_load(direction, F):
    def fn(X, r, f):
        up, lo = band(X, r, 168, 175), band(X, r, 151, 158)
        for idx, Ft in ((up, F * (190 - 154.5) / 17.0), (lo, -F * (190 - 171.5) / 17.0)):
            for d in range(3):
                if direction[d]:
                    f[3 * idx + d] += direction[d] * Ft / len(idx)
    return fn


def belt_load(F=50.0):
    def fn(X, r, f):
        head_load((1, 0, 0), F)(X, r, f)
        pad = pad_nodes(X)
        f[3 * pad + 0] += -F / len(pad)
        near, far = pad[X[pad, 0] <= 52], pad[X[pad, 0] >= 64]
        Fz = F * 23.3 / 36.0
        f[3 * near + 2] += -Fz / len(near); f[3 * far + 2] += Fz / len(far)
    return fn


def metrics(X, r, u):
    up, lo = band(X, r, 168, 175), band(X, r, 151, 158)
    th_u, th_v = (u[up, 0].mean() - u[lo, 0].mean()) / 17.0, (u[up, 1].mean() - u[lo, 1].mean()) / 17.0
    out = {'post_u_at_z190_mm': u[up, 0].mean() + th_u * (190 - 171.5), 'post_v_at_z190_mm': u[up, 1].mean() + th_v * (190 - 171.5)}
    pad = pad_nodes(X); near, far = pad[X[pad, 0] <= 52], pad[X[pad, 0] >= 64]
    th = -(u[far, 2].mean() - u[near, 2].mean()) / (X[far, 0].mean() - X[near, 0].mean())
    out['pad_u_mm'] = u[pad, 0].mean(); out['pad_tilt_deg'] = float(np.degrees(th))
    out['pulley_u_at_z188_mm'] = u[pad, 0].mean() + th * (188 - 164.7)
    out['belt_slack_mm'] = out['post_u_at_z190_mm'] - out['pulley_u_at_z188_mm']
    return {k: round(float(v), 4) for k, v in out.items()}


if __name__ == '__main__':
    doc = A.openDocument(str(REL / 'Gladiator_Head_v2_RELEASE.FCStd'))
    new = [o for o in doc.Objects if o.Name == 'Neck_Main'][0].Shape.copy()
    old = Part.Shape(); old.read(str(REL / 'superseded_step13_neck' / 'Neck_Main_before_step13.brep'))
    res = {}
    for label, sh in (('before', old), ('after', new)):
        m = voxelize(to_local(sh))
        for case, fn in (('belt50N', belt_load(50.0)), ('head_u_10N', head_load((1, 0, 0), 10.0)), ('head_v_10N', head_load((0, 1, 0), 10.0))):
            t0 = time.time(); X, r, u = solve(m, fn)
            res.setdefault(case, {})[label] = metrics(X, r, u)
            print(label, case, 'voxels', int(m.sum()), '%.0f s' % (time.time() - t0), flush=True)
    for case in res:
        a, b = res[case]['before'], res[case]['after']
        res[case]['ratio_after_over_before'] = {k: round(b[k] / a[k], 3) for k in a if abs(a[k]) > 1e-6}
    res['note'] = 'relative only: E 2000 MPa isotropic, tube rigid, 1 mm voxels; belt_slack_mm is the loss of pulley/ring centre distance at 50 N'
    (REL / 'neck_stiffness_step13.json').write_text(json.dumps(res, indent=1))
    print(json.dumps(res['belt50N'], indent=1))
