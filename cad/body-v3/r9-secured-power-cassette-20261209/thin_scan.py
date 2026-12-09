"""Printability scan: local wall thickness by inward ray cast from every facet; flags < THIN mm, clusters them."""
import FreeCAD as App, MeshPart, numpy as np, os, json, time
D = os.environ["R9DIR"] + "/"
THIN = float(os.environ.get("THIN", "0.8"))
doc = App.openDocument(D + "Gladiator_V3_R9_Secured_Power_Cassette.FCStd")
out = {}
for name in os.environ.get("PARTS", "P01,P02,P05,P06").split(","):
    t0 = time.time()
    m = MeshPart.meshFromShape(Shape=doc.getObject(name).Shape, LinearDeflection=0.05, AngularDeflection=0.35)
    pts, fac = m.Topology
    P = np.array([[p.x, p.y, p.z] for p in pts]); F = np.array(fac)
    A, B, C = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    e1, e2 = B - A, C - A
    n = np.cross(e1, e2); area = 0.5 * np.linalg.norm(n, axis=1); n = n / np.maximum(2 * area, 1e-12)[:, None]
    cen = (A + B + C) / 3
    keep = area > 1e-4
    idx = np.where(keep)[0]
    thick = np.full(len(F), np.inf)
    for s in range(0, len(idx), 128):
        ii = idx[s:s + 128]
        o = cen[ii] - n[ii] * 1e-3; d = -n[ii]
        # Moller-Trumbore, rays x triangles
        pv = np.cross(d[:, None, :], e2[None, :, :])
        det = np.einsum("rtk,tk->rt", pv, e1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
        tv = o[:, None, :] - A[None, :, :]
        u = np.einsum("rtk,rtk->rt", tv, pv) * inv
        qv = np.cross(tv, e1[None, :, :])
        v = np.einsum("rk,rtk->rt", d, qv) * inv
        t = np.einsum("tk,rtk->rt", e2, qv) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 2e-3)
        t = np.where(hit, t, np.inf)
        t[np.arange(len(ii)), ii] = np.inf
        thick[ii] = t.min(axis=1)
    flag = np.where(thick < THIN)[0]
    # cluster flagged facets: link centroids within 1.0 mm
    cl = []
    rem = list(flag)
    pos = cen
    lab = -np.ones(len(F), int)
    for f0 in flag:
        if lab[f0] >= 0: continue
        k = len(cl); stack = [f0]; lab[f0] = k; mem = []
        while stack:
            f = stack.pop(); mem.append(f)
            near = flag[(np.linalg.norm(pos[flag] - pos[f], axis=1) < 1.0) & (lab[flag] < 0)]
            lab[near] = k; stack.extend(near.tolist())
        mem = np.array(mem)
        ar = float(area[mem].sum())
        if ar < 0.3: continue
        lo, hi = pos[mem].min(0), pos[mem].max(0)
        cl.append({"min_mm": round(float(thick[mem].min()), 2), "area_mm2": round(ar, 2),
                   "box": [round(float(x), 1) for x in (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])]})
    cl.sort(key=lambda c: -c["area_mm2"])
    out[name] = cl
    print("SCAN", name, "facets", len(F), "flagged", len(flag), "clusters", len(cl), "s", round(time.time() - t0, 1), flush=True)
    for c in cl: print("SCAN  ", name, c, flush=True)
json.dump(out, open(D + "r9-thin-scan.json", "w"), indent=1)
