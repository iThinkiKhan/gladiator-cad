"""R9 clean outer cover (Claude, 2026-12-09). Jim: "Yes, rebuild cover".

Runs after build_r9.py on its FCStd. Keeps the R8/R9 cover's layout, screw points and clearances, and rebuilds the
parts that printed badly:
  * the five post channels (4 tub corners + USB end) become full round collars, 1.6 wall (USB end 1.2),
    instead of U-channels cut through the walls (those left 0.1-0.2 mm ledges and needles);
  * the INA cap walls go from 0.77 to 1.2 mm;
  * a sliver pass: anything the wall-thickness scan still finds under 0.6 mm is cut away (small local boxes),
    then the part is rescanned.
Then every clash / drop / receiver check is rerun against the whole assembly and the STL is rewritten.
"""
import FreeCAD as App, Part, MeshPart, numpy as np, os, json, time
from pathlib import Path
V = App.Vector
OUT = Path(os.environ.get("GLADIATOR_R9_DIR", os.getcwd()))
doc = App.openDocument(str(OUT / "Gladiator_V3_R9_Secured_Power_Cassette.FCStd"))
T0 = time.time()
def log(*a): print("R9C", round(time.time() - T0), *a, flush=True)
def clean(s):
    b = Part.Shape(); b.importBrepFromString(s.exportBrepToString()); return b
def box(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def cyl(x, y, r, z0, z1): return Part.makeCylinder(r, z1 - z0, V(x, y, z0))
def safe(c, op, tool):
    r = clean(getattr(clean(c), op)(clean(tool)).removeSplitter())
    if r.isValid() and len(r.Solids) == 1:
        return r
    big = sorted(r.Solids, key=lambda q: -q.Volume) if r.Solids else []
    if big and all(q.Volume < 2.0 for q in big[1:]):
        return clean(big[0])
    log("  skipped", op, "valid", r.isValid(), "solids", len(r.Solids))
    return c

S = lambda n: clean(doc.getObject(n).Shape)
cv = S("P06")
FLOOR_BOT, FLOOR_TOP, WALL_TOP = -31.0, -29.4, -14.45

# ---- 2. INA cap walls 0.77 -> 1.2 (added on the inside), then the INA pockets recut
CAP_FLOOR_BOT = -18.4
cap_walls = [box(7.8, 9.0, 30.2, 44.7, CAP_FLOOR_BOT, WALL_TOP),       # left
             box(7.8, 33.9, 30.2, 31.4, CAP_FLOOR_BOT, WALL_TOP),      # rear
             box(32.7, 33.9, 30.2, 40.5, CAP_FLOOR_BOT, WALL_TOP)]     # right, stops short of the INA-end post
for b in cap_walls:
    cv = safe(cv, "fuse", b)
term_body = max(S("INATerminals").Solids, key=lambda s: s.Volume)
for o_ in [term_body] + list(S("I2CPlug").Solids) + list(S("INATurnedWireRoute").Solids):
    og = o_.BoundBox
    near = box(og.XMin - 0.4, og.XMax + 0.4, og.YMin - 0.4, og.YMax + 0.4, og.ZMin - 0.4, og.ZMax + 0.4)
    hit = clean(cv.common(near))
    if hit.isNull() or hit.Volume < 1e-4:
        continue
    hb = hit.BoundBox
    cv = safe(cv, "cut", box(hb.XMin - 0.4, hb.XMax + 0.4, hb.YMin - 0.4, hb.YMax + 0.4, og.ZMin - 0.4, 0.5))
    log("pocket", [round(v, 2) for v in (hb.XMin, hb.XMax, hb.YMin, hb.YMax, og.ZMin - 0.4)])
log("cap done", cv.isValid(), len(cv.Solids))

# ---- 1. full round collars at the post channels
# (x, y, post r, wall, clip above z_clip or None). The ring fills the old channel's hairline walls solid.
# Rear-left: the INA wire route passes 0.2 from the post on +X above Z -21, so up there the collar is a C ending at
# x 11.0. USB end: the idler axle is 0.6 away on -Y above Z -22, so up there it is a C ending on the old edge y 135.5.
import math
def sector(x, y, ang_deg, half_deg, z0, z1, R=12.0):
    """wedge prism from the post axis, opening toward ang, +-half: removing it leaves square (radial) collar ends"""
    pts = [V(x, y, z0)]
    for k in range(9):
        a = math.radians(ang_deg - half_deg + 2 * half_deg * k / 8)
        pts.append(V(x + R * math.cos(a), y + R * math.sin(a), z0))
    pts.append(V(x, y, z0))
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, z1 - z0))
# rear-left: open toward +X (60 deg each side) above Z -21.3, ends stay 0.2+ clear of the wire route keep-out.
# USB end: open toward -Y (50 deg each side) above Z -22.3, ends stay clear of the idler axle keep-out.
COLLARS = [(8.85, 48.5, 2.45, 1.6, sector(8.85, 48.5, 0, 60, -21.3, 1)), (68.6, 48.5, 2.45, 1.6, None),
           (10.4, 98.65, 2.45, 1.6, None), (68.6, 98.65, 2.45, 1.6, None),
           (71.65, 136.9, 2.3, 1.2, sector(71.65, 136.9, -90, 50, -22.3, 1))]
for x, y, rp, w, clip in COLLARS:
    r_in, r_out = rp + 0.3, rp + 0.3 + w
    ring = cyl(x, y, r_out, FLOOR_BOT, WALL_TOP).cut(cyl(x, y, r_in, FLOOR_TOP, 1))
    if clip:
        ring = ring.cut(clip)
    cv = safe(cv, "fuse", ring)
    cv = safe(cv, "cut", cyl(x, y, r_in, FLOOR_TOP, 0))
    if clip:                       # old R8 wisps left inside the opening, next to the bore
        cv = safe(cv, "cut", clip.common(cyl(x, y, r_in + 0.45, -40, 1)))
    log("collar", x, y, cv.isValid(), len(cv.Solids))

# INA-end screw pad: R8 left it as an island 0.3 from the rear wall (the slit). One solid block tied to the wall.
cv = safe(cv, "fuse", box(30.9, 37.8, 40.4, 47.8, -18.4, -16.8))

# ---- screw joints: floor under each cover screw 0.8 thicker (pad under the post), post shortened 0.8 and its
# insert moved up 0.8, so the head recess (0.9 deep) still leaves 1.5 of floor under the head.
JOINTS = [(x, y, rp, FLOOR_TOP, FLOOR_BOT) for x, y, rp, w, c in COLLARS] + [(33.2, 43.2, 2.4, -16.8, -18.4)]
car = S("P01")
for x, y, rp, ftop, fbot in JOINTS:
    car = safe(car, "cut", cyl(x, y, rp + 0.05, ftop - 1, ftop + 0.8))
    car = safe(car, "cut", cyl(x, y, 1.4, ftop + 0.79, ftop + 0.8 + 4.0))
    cv = safe(cv, "fuse", cyl(x, y, rp, ftop - 0.01, ftop + 0.8))
    cv = safe(cv, "cut", cyl(x, y, 1.2, fbot - 1, ftop + 1))
    cv = safe(cv, "cut", cyl(x, y, 2.15, fbot - 1, fbot + 0.9))
    if (x, y) == (33.2, 43.2):     # head pocket open on the wire side: no skin between it and the pad edge
        cv = safe(cv, "cut", box(29.5, x, y - 2.15, y + 2.15, fbot - 1, fbot + 0.9))
    for o in doc.CoverHardware.Group:
        b = o.Shape.BoundBox
        if o.Name.startswith("I_") and abs((b.XMin + b.XMax) / 2 - x) < 0.3 and abs((b.YMin + b.YMax) / 2 - y) < 0.3:
            o.Shape = clean(o.Shape).translated(V(0, 0, 0.8))
    log("joint", x, y, cv.isValid(), len(cv.Solids), car.isValid(), len(car.Solids))
cv = safe(cv, "cut", box(32.4, 34.6, 40.1, 41.0, -16.75, WALL_TOP + 0.1))   # INA cap wall end clear of the post

# ---- 3. sliver pass
def scan(shape, thin=0.6):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.05, AngularDeflection=0.35)
    pts, fac = m.Topology
    P = np.array([[p.x, p.y, p.z] for p in pts]); F = np.array(fac)
    A, B, C = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    e1, e2 = B - A, C - A
    n = np.cross(e1, e2); area = 0.5 * np.linalg.norm(n, axis=1); n = n / np.maximum(2 * area, 1e-12)[:, None]
    cen = (A + B + C) / 3
    idx = np.where(area > 1e-4)[0]
    thick = np.full(len(F), np.inf)
    for s0 in range(0, len(idx), 128):
        ii = idx[s0:s0 + 128]
        o = cen[ii] - n[ii] * 1e-3; d = -n[ii]
        pv = np.cross(d[:, None, :], e2[None, :, :])
        det = np.einsum("rtk,tk->rt", pv, e1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
        tv = o[:, None, :] - A[None, :, :]
        u = np.einsum("rtk,rtk->rt", tv, pv) * inv
        qv = np.cross(tv, e1[None, :, :])
        v = np.einsum("rk,rtk->rt", d, qv) * inv
        t = np.einsum("tk,rtk->rt", e2, qv) * inv
        t = np.where(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 2e-3), t, np.inf)
        t[np.arange(len(ii)), ii] = np.inf
        thick[ii] = t.min(axis=1)
    flag = np.where(thick < thin)[0]
    lab = -np.ones(len(F), int); out = []
    for f0 in flag:
        if lab[f0] >= 0: continue
        k = len(out); stack = [f0]; lab[f0] = k; mem = []
        while stack:
            f = stack.pop(); mem.append(f)
            nb = flag[(np.linalg.norm(cen[flag] - cen[f], axis=1) < 1.0) & (lab[flag] < 0)]
            lab[nb] = k; stack.extend(nb.tolist())
        mem = np.array(mem)
        lo, hi = cen[mem].min(0), cen[mem].max(0)
        out.append({"min": float(thick[mem].min()), "area": float(area[mem].sum()), "lo": lo.tolist(), "hi": hi.tolist()})
    return [c for c in out if c["area"] >= 0.3]

# keep-outs for filling: everything the cover must clear (0.3 gap), plus the post clearance bores
KEEP = [S(n) for n in ("P01", "P02", "P05", "USBInsertion", "I2CPlug", "INATurnedWireRoute", "ServoReturnEnvelope",
                       "ChargerOutputenvelope", "LeadSweepTrial", "FrontMotor", "RearMotor", "IdlerAxles",
                       "ClampA", "ClampE", "ClampF", "ClampK")]
KEEP += [o.Shape for o in doc.Boards.Group] + [o.Shape for o in doc.BoardHardware.Group + doc.CoverHardware.Group]
KEEP += [cyl(x, y, rp + 0.3, FLOOR_TOP + 0.8, 0) for x, y, rp, ft, fb in JOINTS]
def keepout(region):
    pcs = []
    big = box(region.BoundBox.XMin - 1, region.BoundBox.XMax + 1, region.BoundBox.YMin - 1, region.BoundBox.YMax + 1,
              region.BoundBox.ZMin - 1, region.BoundBox.ZMax + 1)
    for k in KEEP:
        if not k.BoundBox.intersect(big.BoundBox): continue
        loc = clean(k).common(big)
        if loc.isNull() or loc.Volume < 1e-4: continue
        pcs.append(loc)
        for dv in ((.3, 0, 0), (-.3, 0, 0), (0, .3, 0), (0, -.3, 0), (0, 0, .3), (0, 0, -.3)):
            pcs.append(loc.translated(V(*dv)))
    return pcs
filled_once = set()
for it in range(int(os.environ.get("SLIVER_IT", "4"))):
    cl = scan(cv)
    log("scan", it, len(cl), [(round(c["min"], 2), [round(v, 1) for v in c["lo"] + c["hi"]]) for c in cl])
    if not cl:
        break
    for c in cl:
        lo, hi = c["lo"], c["hi"]
        key = tuple(round(v) for v in lo + hi)
        if key not in filled_once:          # first try: fill it out to solid (trimmed back from everything)
            filled_once.add(key)
            fb = box(lo[0] - 0.6, hi[0] + 0.6, lo[1] - 0.6, hi[1] + 0.6, max(lo[2] - 0.6, FLOOR_BOT), min(hi[2] + 0.6, WALL_TOP))
            ko = keepout(fb)
            if ko:
                fb = clean(fb.cut(ko[0].multiFuse(ko[1:]) if len(ko) > 1 else ko[0]))
            if not fb.isNull() and fb.Volume > 1e-3:
                cv = safe(cv, "fuse", fb)
        else:                                # still thin after a fill: cut it away
            cv = safe(cv, "cut", box(lo[0] - 0.35, hi[0] + 0.35, lo[1] - 0.35, hi[1] + 0.35, lo[2] - 0.35, hi[2] + 0.35))
if os.environ.get("OPEN"):
    t_ = time.time()
    try:
        r = float(os.environ["OPEN"])
        inn = cv.makeOffsetShape(-r, 0.005, join=2)
        log("offset in", round(time.time() - t_), inn.isValid(), len(inn.Solids), round(inn.Volume))
        opn = inn.makeOffsetShape(r, 0.005, join=2)
        log("offset out", round(time.time() - t_), opn.isValid(), len(opn.Solids), round(opn.Volume), "was", round(cv.Volume))
        opn = clean(opn)
        if opn.isValid() and opn.Solids:
            big = max(opn.Solids, key=lambda q: q.Volume)
            cv = clean(cv.common(big))          # never add material: opening result clipped to the original
            log("opened", cv.isValid(), len(cv.Solids), round(cv.Volume))
    except Exception as e:
        log("offset failed", e)
log("sliver pass done", cv.isValid(), len(cv.Solids))
final_scan = scan(cv, 0.8)

# ---- 4. put it in the document and rerun the assembly checks on the cover
doc.P06.Shape = cv
doc.P01.Shape = car
cs = car.copy(); cb = cs.BoundBox; cs.translate(V(-cb.XMin, -cb.YMin, -cb.ZMin))
cm_ = MeshPart.meshFromShape(Shape=cs, LinearDeflection=.04, AngularDeflection=.2)
car_ok = car.isValid() and len(car.Solids) == 1 and cm_.isSolid() and not cm_.hasNonManifolds()
log("carrier ok", car_ok)
if car_ok:
    cm_.write(str(OUT / "01_R9_Carrier.stl"))
doc.P06.Label = "06 R9 outer cover - clean rebuild (round post collars, 1.2 INA cap walls, no slivers)"
parts = {i: clean(doc.getObject("P%02d" % i).Shape) for i in (1, 2, 5, 6)}
def solids_of(b):
    out = []
    for sh in (b if isinstance(b, (list, tuple)) else [b]):
        out += list(sh.Solids) if sh.Solids else [sh]
    return out
def check(a, b):
    vol, hits = 0.0, []
    for sa in solids_of(a):
        for sb in solids_of(b):
            if not sa.BoundBox.intersect(sb.BoundBox): continue
            cm = sa.common(sb)
            if cm.Volume > 1e-3:
                vol += cm.Volume; hits.append(str(cm.BoundBox))
    return {"overlap_mm3": round(vol, 4), "hits": hits}
names = lambda group: [o.Shape for o in doc.getObject(group).Group]
boards = [o.Shape for o in doc.Boards.Group]
routes = [S(n) for n in ("USBInsertion", "I2CPlug", "INATurnedWireRoute", "ServoReturnEnvelope", "ChargerOutputenvelope", "LeadSweepTrial")]
chassis = [S(n) for n in ("FrontMotor", "RearMotor", "MastScrews", "MastSpigot", "IdlerAxles")]
clamps = [S(n) for n in ("ClampA", "ClampE", "ClampF", "ClampK")]
hw = [o.Shape for o in doc.BoardHardware.Group + doc.CoverHardware.Group if o.Name.startswith(("S_", "W_", "USB_Washer"))]
checks = {}
for lab, tgt in (("P01_vs_boards", boards), ("P01_vs_hardware", [o.Shape for o in doc.BoardHardware.Group + doc.CoverHardware.Group if not o.Name.startswith("I_")])):
    checks[lab] = check(car, tgt)
for o in doc.CoverHardware.Group:
    if o.Name.startswith("I_"):
        b = o.Shape.BoundBox; cx, cy = (b.XMin + b.XMax) / 2, (b.YMin + b.YMax) / 2
        checks["insert_beyond_knurl_" + o.Name] = check(o.Shape, [car.cut(cyl(cx, cy, 1.55, b.ZMin - 1, b.ZMax + 1))])
for lab, tgt in (("boards", boards), ("routes", routes), ("chassis", chassis), ("clamps", clamps), ("P01", [parts[1]]),
                 ("P02", [parts[2]]), ("P05", [parts[5]]), ("screws", [h for h in hw])):
    checks["P06_vs_" + lab] = check(cv, tgt)
for lab in ("FrontLead", "RearLead"):
    b = doc.getObject(lab).Shape.BoundBox
    checks[lab + "_15mm_depth_limit"] = check(box(b.XMin, b.XMax, b.YMin, b.YMax, -40, -15), [cv])
stationary = [parts[1], parts[2], parts[5]] + boards + chassis + routes + clamps + [h for o, h in
              zip(doc.BoardHardware.Group + doc.CoverHardware.Group, hw) if not o.Name.startswith("S_Cover")]
stationary = [o.Shape for o in doc.BoardHardware.Group if o.Name.startswith(("S_", "W_", "USB_Washer"))] + \
             [parts[1], parts[2], parts[5]] + boards + chassis + routes + clamps
for d in (1, 5, 15, 38):
    checks["cover_drop_%g" % d] = check(cv.translated(V(0, 0, -d)), stationary)
skirts = check(cv, [S("Skirts")])
failed = [k for k, v in checks.items() if v["overlap_mm3"] > 1e-3]
log("checks", "failed", failed, "skirts overlap (envelope, info only)", skirts["overlap_mm3"])
for k in failed:
    log("  HIT", k, checks[k])

s = cv.copy(); b = s.BoundBox; s.translate(V(-b.XMin, -b.YMin, -b.ZMin))
m = MeshPart.meshFromShape(Shape=s, LinearDeflection=.04, AngularDeflection=.2)
ok = cv.isValid() and len(cv.Solids) == 1 and m.isSolid() and not m.hasNonManifolds()
if ok:
    m.write(str(OUT / "06_R9_Outer_Cover.stl"))
doc.recompute(); doc.save()
rep = {"failed": failed, "mesh_ok": ok, "carrier_ok": car_ok, "size_mm": [round(v, 2) for v in (m.BoundBox.XLength, m.BoundBox.YLength, m.BoundBox.ZLength)],
       "thin_under_0p8": [{"min": round(c["min"], 2), "area": round(c["area"], 2), "lo": [round(v, 1) for v in c["lo"]], "hi": [round(v, 1) for v in c["hi"]]} for c in final_scan],
       "checks": checks, "skirts_envelope_overlap_mm3": skirts["overlap_mm3"]}
(OUT / "r9c-cover-validation.json").write_text(json.dumps(rep, indent=1) + "\n")
print("R9C_RESULT", json.dumps({k: rep[k] for k in ("failed", "mesh_ok", "carrier_ok", "size_mm", "thin_under_0p8")}))
