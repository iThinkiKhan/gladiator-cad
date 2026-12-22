# check2.py: MODE print = overhangs + thin walls in print orientation; MODE fit = insert walls, removal paths, gaps
import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from asm import *
import body as b
import MeshPart
M = os.environ["MODE"]; t0 = time.time()
R = lambda ax, a: A.Rotation(V(*ax), a)
UP, FLIP = R((0, 0, 1), 0), R((1, 0, 0), 180)
OR = {"Spine": FLIP, "Sponson": UP, "Skirt": R((0, 1, 0), -90), "Bay_Lid": FLIP, "Grille": FLIP, "Battery_Lid": FLIP, "Lid_Knob": UP, "Driver_Bar_Front": UP, "Driver_Bar_Rear": UP, "Encoder_Mount": R((0, 1, 0), 90), "Magnet_Plug": R((0, 1, 0), 90), "Pod": UP,
      "Power_Tray": UP, "Front_Panel": R((1, 0, 0), -90), "Speaker_Box": R((1, 0, 0), -90), "Speaker_Strap": UP, "Rear_Panel": R((1, 0, 0), 90), "Switch_Keeper": R((1, 0, 0), 90), "Hub_Foot": UP, "Hub_Top": FLIP, "Mast_Lock": UP, "Lock_Shoe": UP, "Tool_Plate": R((0, 1, 0), 90), "Tool_Pin": R((0, 1, 0), -90), "Tool_Push": R((0, 1, 0), -90), "Foot_Check": UP, "H_Tilt_Axle": R((0, 1, 0), 90)}
def printcheck(n):
    s = load(n).copy(); s.Placement = A.Placement(V(0, 0, 0), OR[n]).multiply(s.Placement); bb = MeshPart.meshFromShape(Shape=s, LinearDeflection=.06, AngularDeflection=.4).BoundBox; s.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=.06, AngularDeflection=.4); pts, fac = m.Topology
    P = np.array([[p.x, p.y, p.z] for p in pts]); F = np.array(fac); a, b_, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; e1, e2 = b_-a, c-a; nn = np.cross(e1, e2); ar = .5*np.linalg.norm(nn, axis=1); nn = nn/np.maximum(2*ar, 1e-12)[:, None]; cen = (a+b_+c)/3
    bed = ar[(nn[:, 2] < -.99) & (cen[:, 2] < .03)].sum(); hang = (nn[:, 2] < -.725) & (cen[:, 2] > .3) & (ar > 1e-3)
    def clusters(ids, tol):
        lab = {}; out = []; ids = list(ids); V_ = {}
        for f in ids:
            for v in F[f]: V_.setdefault(tuple(np.round(P[v], 2)), []).append(f)
        for f in ids:
            if f in lab: continue
            k = len(out); st = [f]; lab[f] = k; mem = []
            while st:
                g = st.pop(); mem.append(g)
                for v in F[g]:
                    for h in V_[tuple(np.round(P[v], 2))]:
                        if h not in lab: lab[h] = k; st.append(h)
            out.append(mem)
        return out
    o = []
    for mem in clusters(np.where(hang)[0], 1):
        A_ = ar[mem].sum(); q = P[F[mem].ravel()]; d = q.max(0)-q.min(0); span = min(d[0], d[1])
        if A_ > 12 and span > 3.2: o.append("%.0f mm2 at z %.1f, %.0f x %.0f at (%.0f,%.0f)" % (A_, q[:, 2].min(), d[0], d[1], q[:, 0].mean(), q[:, 1].mean()))
    thick = np.full(len(F), np.inf); idx = np.where(ar > 1e-3)[0]
    for s0 in range(0, len(idx), 96):
        ii = idx[s0:s0+96]; og = cen[ii]-nn[ii]*1e-3; d = -nn[ii]; pv = np.cross(d[:, None, :], e2[None]); det = np.einsum("rtk,tk->rt", pv, e1); ok = np.abs(det) > 1e-12; inv = np.where(ok, 1/np.where(ok, det, 1), 0)
        tv = og[:, None, :]-a[None]; u = np.einsum("rtk,rtk->rt", tv, pv)*inv; qv = np.cross(tv, e1[None]); v = np.einsum("rk,rtk->rt", d, qv)*inv; t = np.einsum("tk,rtk->rt", e2, qv)*inv
        t = np.where(ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t > 2e-3), t, np.inf); t[np.arange(len(ii)), ii] = np.inf; thick[ii] = t.min(axis=1)
    th = []
    for mem in clusters(np.where(thick < .8)[0], 1):
        A_ = ar[mem].sum(); q = P[F[mem].ravel()]
        if A_ > 4: th.append("%.2f mm, %.0f mm2 at (%.0f,%.0f,%.0f)" % (thick[mem].min(), A_, *q.mean(0)))
    d = sorted((bb.XLength, bb.YLength)); fits = d[1] <= 215 and bb.ZLength <= 245
    print("GG PRINT %-16s %s %.0fx%.0fx%.0f bed %.0f mm2 | overhang: %s | thin: %s" % (n, "fits" if fits else "TOO BIG", bb.XLength, bb.YLength, bb.ZLength, bed, "; ".join(o) or "none", "; ".join(th[:6]) or "none"), flush=True)
def fit():
    AL = items(); I = {i.name: i for i in AL}; J = r.joints(); low = []; nj = 0
    for n, host, k, seat, d, ln, off, side in J:
        if off is None or k == "M3N" or host is None: continue
        h = I.get(host+"_L") or I.get(host) or I.get("H_"+host); hs = h.shape
        if host == "Power_Tray": hs = turn(hs)
        ro, l = (M3I, 5.0) if k[:2] == "M3" else (M2I, 3.0); dd = V(*d); p = V(*seat)+dd*(off+.1)
        ring = Part.makeCylinder(ro+1.2, l-.2, p, dd).cut(Part.makeCylinder(ro+.02, l+2, p-dd, dd)); f = vol(ring, hs)/ring.Volume; nj += 1
        plug = Part.makeCylinder(ro-.05, l-.2, p, dd); blocked = vol(plug, hs)
        eng = ln-(.5 if k == "M3W" else 0)-off; tip = V(*seat)+dd*(ln-(.5 if k == "M3W" else 0)); t = Part.makeCylinder((.75 if k[1] == "3" else .5), max(.1, ln-off), V(*seat)+dd*off, dd); tb = vol(t, hs)
        if f < .97 or blocked > .3 or eng < 3 or tb > .2: low.append("%s at %s: wall %.0f%%, bore blocked %.1f, engagement %.1f, tip in plastic %.1f" % (n, seat, 100*f, blocked, eng, tb))
    print("GG INSERTS", nj, "checked;", "problems:" if low else "all have 1.2 mm of wall, an open bore and 3+ mm of thread", *low, sep="\n   GG " if low else " ")
    if os.environ.get("ONLY") == "screws":
        want = {"Bay_lid": (), "Grille": (), "Battery_lid": ()}; res = {}
        for n, host, k, seat, d, ln, off, side in J:
            dd = V(*d); hh = 3.0 if k == "M3C" else 2.5 if k == "M3W" else 2.0 if k[1] == "3" else 1.5; t = Part.makeCylinder(2.4 if k[1] == "3" else 1.6, 90, V(*seat)-dd*(hh+90+.05), dd)
            if side == "R": t = turn(t)
            hit = [i.name for i in AL if i.kind not in ("beam", "tool") and vol(t, i.shape) > .5]
            res.setdefault((n, tuple(sorted(set(hit)))), []).append(tuple(round(q, 1) for q in seat))
        for (n, h), p in res.items(): print("GG ACCESS", n, len(p), "screws:", "clear" if not h else "first remove "+", ".join(h))
        return
try:
    if M == "fit": fit()
    else:
        for n in [x for x in OR if x in M.split(",")] if "," in M or M in OR else OR: printcheck(n)
        print("GG print done %.0fs" % (time.time()-t0))
except Exception: print("GG", traceback.format_exc().replace("\n", " // "))
sys.stdout.flush(); os._exit(0)
