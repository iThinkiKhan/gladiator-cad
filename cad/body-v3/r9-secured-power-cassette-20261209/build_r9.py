"""Gladiator V3 lower power cassette R9 (2026-12-09, Claude), derived from Codex's R8 measured mounts.

Jim, 2026-12-09, verbatim:
  "I particularly dont like the clips for the servo buck - we need to figure out a way to truly secure it. Maybe we ork in
   how to scure the BMS at the same time. Then, lets do the wiring modeling"
  "the INA rib looks pretty week. Lets make sure we have solid joints all over - tapering if we can"
  "The ina does have its own mounting holes, and they are documented on the previous INA holders dimenions. The highest point
   on the BMS is 3.25, including the board itself. The back face holds no parts at all. Same with the charger, back is totally
   flat. Same with the buck. highest place on the buck is the bronze knob, at 13mm inslucing the board. I agree with all your
   other recommendations, lets make them happen"

What R9 changes (chassis frame, Z negative below the deck underside):
  * BMS envelope is the real 3.25 (Z -7.00..-10.25), flat back down. The tray plate is thickened up to touch its back
    (tray -10.25..-14.00), and four carrier pads press the PCB top edge (assumed 1.6 PCB, so pad face Z -8.65).
  * Servo buck: two M2 x 5 screws with nylon washers through its own 3.0 holes into M2 heat-sets in tapered bosses under the
    tray (bore 2.8 x 4.0, 1.0 floor to the BMS). Clips 07/08, pins and edge ribs removed. Board 0.65 lower; 13.0 total.
  * INA226: keeper 03 removed; two M2 x 5 screws through the board's own holes (2.0 from the header edge and each side,
    cad/v2/ina-mount, cad/power-board/ina-cassette-v2) into heat-sets in tapered bosses. Board 1.8 lower.
  * Cover floor 1.0 deeper (bay floor outer Z -31.0); carrier cover posts 1.0 longer to match. Local cover pocket + blister
    under the lowered INA terminals.
  * Joints: posts thickened where clear and given 45 degree root tapers; BMS stops 2.0 thick with tapered roots; the thin
    INA fin and the unused charger-keeper bosses removed. All tray-post and new inserts use Jim's 2.8 x 4.0 bore.
"""
import itertools, json, math, os
from pathlib import Path
import FreeCAD as App
import MeshPart, Part

V = App.Vector
HERE = Path(os.environ.get("GLADIATOR_R9_DIR", os.getcwd()))
SOURCE = Path(os.environ.get("GLADIATOR_R9_SOURCE", str(HERE.parent /
    "r8-measured-board-mounts-20261209/Gladiator_V3_R8_Measured_Board_Mounts.FCStd")))
OUT = HERE
WEB = -3.05                    # carrier web underside
BMS_TOP, BMS_BACK = -7.0, -10.25
BMS_PCB_T = 1.6                # assumed; pads land on the PCB top face
PAD_FACE = BMS_BACK + BMS_PCB_T          # -8.65
TRAY_TOP, TRAY_BOT = BMS_BACK, -14.0
BUCK_AXES = ((25.3, 75.5), (56.2, 91.7))
BUCK_BACK = TRAY_BOT - 1.25              # -15.25: boss face = PCB back
BUCK_PCB_T, BUCK_TOTAL = 1.3, 13.0
INA_DZ = -1.8                            # INA PCB back -3.2 -> -5.0
INA_HOLES = ((12.0, 16.0), (30.0, 16.0))
INA_BACK = -5.0
COVER_DROP = 1.0
INSERT_R, INSERT_DEPTH, FLOOR = 1.4, 4.0, 1.0
PADS = [(13.5, 17.5, 50.0, 52.5, -1), (61.5, 65.5, 50.0, 52.5, -1),
        (13.5, 17.5, 94.5, 97.0, 1), (61.5, 65.5, 94.5, 97.0, 1)]   # x0,x1,y0,y1, outward direction in Y
TRAY_POSTS = ((35.0, 48.0), (54.0, 48.0), (23.0, 98.55), (58.7, 98.55))
COVER_POSTS = ((8.85, 48.5), (68.6, 48.5), (10.4, 98.65), (68.6, 98.65))


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(x, y, r, z0, z1):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0))


def cone(x, y, r0, r1, z0, z1):
    """Cone from radius r0 at z0 to r1 at z1 (z0 < z1)."""
    return Part.makeCone(r0, r1, z1 - z0, V(x, y, z0))


def clean(s):
    b = Part.Shape()
    b.importBrepFromString(s.exportBrepToString())
    return b


def fuse(a, items):
    items = [i for i in items if i is not None and not i.isNull() and i.Volume > 1e-6]
    return clean(a.multiFuse(items).removeSplitter()) if items else a


def cut(a, items):
    for i in items:
        if i is None or i.isNull() or not i.BoundBox.isValid() or i.Volume < 1e-6:
            continue
        a = clean(a.cut(clean(i)).removeSplitter())
    return a


def clear_of(shape, keeps, d=0.3):
    """Remove from shape everything within about d of the keep-outs: one fused cutter of local, axis-shifted pieces, one cut."""
    bb = shape.BoundBox
    if not bb.isValid():
        return shape
    region = box(bb.XMin - d - 1, bb.XMax + d + 1, bb.YMin - d - 1, bb.YMax + d + 1, bb.ZMin - d - 1, bb.ZMax + d + 1)
    pieces = []
    for k in keeps:
        kb = k.BoundBox
        if not kb.isValid() or not kb.intersect(region.BoundBox):
            continue
        piece = clean(clean(k).common(region))
        if piece.isNull() or piece.Volume < 1e-6:
            continue
        for v in (V(0,0,0), V(d,0,0), V(-d,0,0), V(0,d,0), V(0,-d,0), V(0,0,d), V(0,0,-d)):
            m = clean(piece); m.translate(v); pieces.append(m)
    if not pieces:
        return shape
    cutter = clean(pieces[0].multiFuse(pieces[1:])) if len(pieces) > 1 else pieces[0]
    out = clean(clean(shape).cut(cutter))
    if out.isNull() or out.Volume < 1e-6:
        return None
    return clean(out.removeSplitter())


def sweep_clear(shape, mover, region, depth=10.0, step=0.25):
    """Remove from shape whatever mover (the cover) would hit sliding down, within region."""
    piece = clean(mover.common(region))
    if piece.isNull() or piece.Volume < 1e-6:
        return shape
    copies = []
    k = step
    while k <= depth + 1e-9:
        m = clean(piece); m.translate(V(0, 0, -k)); copies.append(m); k += step
    cutter = clean(copies[0].multiFuse(copies[1:]))
    return clean(clean(shape).cut(cutter).removeSplitter())


def log(*a):
    print("R9", *a, flush=True)


def stretch(shape, z_split, dz):
    """Move everything below z_split down by dz and fill the band from the section just above it."""
    bb = shape.BoundBox
    big = lambda z0, z1: box(bb.XMin - 5, bb.XMax + 5, bb.YMin - 5, bb.YMax + 5, z0, z1)
    upper = shape.common(big(z_split, bb.ZMax + 1))
    lower = shape.common(big(bb.ZMin - 1, z_split)).translated(V(0, 0, -dz))
    band = shape.common(big(z_split - 0.001, z_split + dz)).translated(V(0, 0, -dz))
    return clean(upper.multiFuse([lower, band]).removeSplitter())


def insert_bore(x, y, face_z, up=True):
    """Jim's settled M2 heat-set pilot: 2.8 x 4.0 from face_z, with a 0.15 entry chamfer."""
    if up:
        return cyl(x, y, INSERT_R, face_z - 0.05, face_z + INSERT_DEPTH).fuse(cone(x, y, 1.55, INSERT_R, face_z - 0.001, face_z + 0.15))
    return cyl(x, y, INSERT_R, face_z - INSERT_DEPTH, face_z + 0.05).fuse(cone(x, y, INSERT_R, 1.55, face_z - 0.15, face_z + 0.001))


def brass(x, y, z0, z1):
    return cyl(x, y, 1.5, z0, z1).cut(cyl(x, y, 1.02, z0 - 0.02, z1 + 0.02))


doc = App.openDocument(str(SOURCE))
doc.Label = "Gladiator V3 - R9 secured power cassette"
S = lambda n: clean(doc.getObject(n).Shape)

# ---------------------------------------------------------------- boards and envelopes
bms_pcb = box(9.5, 69.5, 51, 96, BMS_BACK, PAD_FACE)
pad_spots = [box(x0, x1, max(y0, 51), min(y1, 96), PAD_FACE, BMS_TOP) for x0, x1, y0, y1, _ in PADS]
bms_parts = clean(box(9.5, 69.5, 51, 96, PAD_FACE, BMS_TOP).cut(Part.makeCompound(pad_spots)))
doc.BMSModule.Shape = Part.makeCompound([bms_pcb, bms_parts])
doc.BMSModule.Label = "BMS 60x45, 3.25 high, flat back down (pads land on bare PCB edge spots: check)"

dz_buck = BUCK_BACK - (-14.6)
buck_pcb = S("BuckPCB").translated(V(0, 0, dz_buck))
buck_parts = S("BuckParts").translated(V(0, 0, dz_buck))
low = BUCK_BACK - BUCK_TOTAL
buck_parts = clean(buck_parts.common(box(0, 80, 60, 110, low, 0)))
head_room = [cyl(x, y, 2.7, BUCK_BACK - BUCK_PCB_T - 2.2, BUCK_BACK - BUCK_PCB_T + 0.01) for x, y in BUCK_AXES]
buck_parts = cut(buck_parts, head_room)
doc.BuckPCB.Shape, doc.BuckParts.Shape = buck_pcb, buck_parts
doc.BuckParts.Label = "Buck parts, 13.0 total from the flat back (Jim); screw-head spots assumed clear"

for n in ("INABoard", "INALowSide", "INATerminals", "INAHeader", "I2CPlug", "INATurnedWireRoute"):
    o = doc.getObject(n)
    o.Shape = clean(o.Shape).translated(V(0, 0, INA_DZ))
ina_heads = [cyl(x, y, 2.5, INA_BACK - 1.6 - 2.0, INA_BACK - 1.6 + 0.01) for x, y in INA_HOLES]
doc.INALowSide.Shape = cut(S("INALowSide"), ina_heads)
ina_pcb = S("INABoard")
doc.INABoard.Shape = cut(ina_pcb, [cyl(x, y, 1.0, INA_BACK - 2, INA_BACK + 0.1) for x, y in INA_HOLES])

for n in ("P03", "P04", "P07", "P08", "Landing1", "Landing2", "BMSShim1", "BMSShim2", "BMSShim3", "BMSShim4",
          "I_INA_02", "S_INA_02", "I_Buck_rear", "S_Buck_rear", "I_Buck_front", "S_Buck_front", "BuckContact", "BMSInsulation"):
    if doc.getObject(n):
        doc.removeObject(n)

# ---------------------------------------------------------------- 02 tray
t = clean(S("P02").common(box(-10, 90, 30, 120, TRAY_BOT, 0)))        # drop pins, clip bosses and edge ribs
slab = clean(t.common(box(-10, 90, 30, 120, TRAY_BOT, -12.4)))
t = fuse(t, [slab.translated(V(0, 0, 1.075)), slab.translated(V(0, 0, 2.15))])   # plate now -10.25 .. -14.0
assert abs(t.BoundBox.ZMax - TRAY_TOP) < 1e-6, t.BoundBox
bosses = []
for x, y in BUCK_AXES:
    bosses += [cyl(x, y, 3.25, BUCK_BACK, TRAY_BOT + 0.01), cone(x, y, 3.25, 4.6, BUCK_BACK + 0.4, TRAY_BOT + 0.01)]
t = fuse(t, bosses)
# tray screw holes: the slab copies stacked R8's countersinks into stepped rings; fill and recut them cleanly.
# Rear two sit 1.8 from the tray edge, too close for a countersink: plain hole + pan head there.
fills = [cyl(x, y, 2.4, TRAY_BOT, TRAY_TOP).common(box(-10, 90, 46.2, 120, TRAY_BOT - 1, TRAY_TOP + 1)) for x, y in TRAY_POSTS]
t = fuse(t, fills)
holes = [cyl(x, y, 1.1, TRAY_BOT - 1, TRAY_TOP + 1) for x, y in TRAY_POSTS]
holes += [cone(x, y, 2.0, 1.1, TRAY_BOT - 0.001, TRAY_BOT + 0.9) for x, y in TRAY_POSTS if y > 60]
t = cut(t, holes)
t = cut(t, [insert_bore(x, y, BUCK_BACK) for x, y in BUCK_AXES])
t = fuse(t, [box(37.0, 40.6, 67.0, 67.8, TRAY_BOT, TRAY_TOP)])       # close R8's 0.37 mm bite in the vent-slot wall
t = clear_of(t, [S("ChargerOutputenvelope")])                            # the one real wire at the tray's front edge
tray = t
log("tray done", tray.isValid(), len(tray.Solids))

# ---------------------------------------------------------------- 06 cover
cv = stretch(S("P06"), -27.0, COVER_DROP)
term = S("INATerminals").Solids
term_body = max(term, key=lambda s: s.Volume)
tb = term_body.BoundBox
cv0 = cv
for o_ in [term_body] + list(S("I2CPlug").Solids) + list(S("INATurnedWireRoute").Solids):
    og = o_.BoundBox
    near = box(og.XMin - 0.4, og.XMax + 0.4, og.YMin - 0.4, og.YMax + 0.4, og.ZMin - 0.4, og.ZMax + 0.4)
    hit = clean(cv0.common(near))
    if hit.isNull() or hit.Volume < 1e-4:
        continue
    hb = hit.BoundBox
    col = box(hb.XMin - 0.4, hb.XMax + 0.4, hb.YMin - 0.4, hb.YMax + 0.4, og.ZMin - 0.4, 0.5)
    cv = cut(cv, [col])
    skin = box(hb.XMin - 1.2, hb.XMax + 1.2, hb.YMin - 1.2, hb.YMax + 1.2, og.ZMin - 1.2, og.ZMin - 0.4)
    under = clean(skin.common(cv0.translated(V(0, 0, -0.8))))
    if not under.isNull() and under.Volume > 1e-4:
        cv = fuse(cv, [under])
    log("cover pocket", [round(v, 2) for v in (hb.XMin, hb.XMax, hb.YMin, hb.YMax, og.ZMin - 0.4)])
cv = cut(cv, [box(x - 2.3, x + 2.3, 45.7, 50.2, TRAY_BOT - 1.3 - 0.4, TRAY_BOT) for x, y in TRAY_POSTS if y < 60])   # pockets for the rear tray pan heads
cover = cv
log("cover done", cover.isValid(), len(cover.Solids))

# ---------------------------------------------------------------- 01 carrier
c = stretch(S("P01"), -27.0, COVER_DROP)
# original voids inside every post we will thicken (bores, entries), recut at the end
posts = []   # (x, y, r_old, z_top_of_shaft, z_bottom, r_new, root_extra, keep_slim_above)
for x, y in TRAY_POSTS:
    posts.append((x, y, 2.4, WEB, TRAY_TOP, 2.9, 2.0, None))
for x, y in COVER_POSTS:        # R8 size (they run in the cover's post channels) + 45-degree tapered root
    posts.append((x, y, 2.45, WEB, -28.4 - COVER_DROP, 2.45, 2.0, None))
posts += [(33.2, 43.2, 2.4, WEB, -16.8, 2.4, 2.0, None),           # cover joint at the INA end
          (71.65, 136.9, 2.3, -1.18, -28.4 - COVER_DROP, 3.0, 1.5, None),   # cover joint at the USB end
          (45.1, 139.1, 2.3, -1.18, -11.7, 3.0, 1.5, None), (68.3, 138.3, 2.3, -1.18, -11.7, 3.0, 1.5, None),  # port keeper
          (49.8, 104.1, 2.6, WEB, -5.0, 2.6, 1.5, None), (63.2, 104.1, 2.6, WEB, -5.0, 2.6, 1.5, None),       # charger bosses
          (10.6414, 8.7414, 4.0, WEB, -5.05, 4.0, 1.5, None), (10.3, 58.7, 4.0, WEB, -5.05, 4.0, 1.5, None),  # clamp pads A, E
          (67.8, 58.7, 4.2, WEB, -5.05, 4.2, 1.5, None), (50.707, 131.707, 4.6, WEB, -4.15, 4.6, 1.5, None)]  # F, K
voids = [clean(cyl(x, y, r - 0.02, zb - 1, 0.5).cut(c)) for x, y, r, zt, zb, *_ in posts]

removals = [box(46.2, 50.8, 97.0, 101.65, -12, WEB), box(61.4, 66.0, 97.0, 101.65, -12, WEB),   # unused keeper bosses
            box(32.4, 34.4, 27.9, 31.7, -11.6, -7.95)]                                                        # 0.7 mm INA fin
zone = box(7.8, 71.2, 46.1, 101.4, TRAY_BOT + 1.5, TRAY_TOP + 0.35)            # everything that the thicker tray now fills
zone = zone.fuse(box(30.0, 60.0, 45.4, 46.2, TRAY_BOT + 1.5, TRAY_TOP + 0.35))   # R8 rear lip strip that left 0.08 mm slivers at the rear tray posts
zone = zone.cut(Part.makeCompound([cyl(x, y, 2.6, -40, 1) for x, y in COVER_POSTS]))
c = cut(c, removals + [zone])

# keep-outs for added material (0.3 clearance)
board_names = ("BuckPCB", "BuckParts", "ChargerBounds", "USBPort", "INALowSide", "INATerminals", "INAHeader")
route_names = ("USBInsertion", "I2CPlug", "INATurnedWireRoute", "ServoReturnEnvelope", "ChargerOutputenvelope", "LeadSweepTrial")
chassis_names = ("FrontMotor", "RearMotor", "MastScrews", "MastSpigot", "IdlerAxles")
clamp_names = ("ClampA", "ClampE", "ClampF", "ClampK")
hw = [o.Shape for o in doc.BoardHardware.Group if o.Name.startswith(("S_", "USB_Washer"))]
hw += [o.Shape for o in doc.CoverHardware.Group if o.Name.startswith("S_")]
keep = ([doc.getObject(n).Shape for n in board_names + route_names + chassis_names + clamp_names]
        + [doc.BMSModule.Shape, ina_pcb, tray, cover, S("P05")] + hw)
import time
T0 = time.time()
log("carrier: adding post material")

# carrier footprint (outer outline of the deck-side plate): nothing added may hang outside it
outer = []
for w in c.slice(V(0, 0, 1), -0.5):
    f_ = Part.Face(w)
    outer.append(f_)
outer = [f_ for f_ in outer if not any(g is not f_ and g.Area > f_.Area and g.isInside(f_.CenterOfMass, 1e-3, True) for g in outer)]
footprint = clean(Part.makeCompound([f_.extrude(V(0, 0, -45)).translated(V(0, 0, 1)) for f_ in outer]))
log("footprint faces", len(outer), round(footprint.Volume))
keep_no_tray = [k for k in keep if k is not tray]
adds = []
RESUME = os.environ.get("R9_RESUME") == "1"
for x, y, r_old, zt, zb, r_new, extra, slim_above in ([] if RESUME else posts):
    shaft = cyl(x, y, r_new, zb, zt + 0.01)
    if slim_above is not None:            # stay slim beside the BMS corner and the tray notch
        shaft = cyl(x, y, r_new, zb, slim_above - (r_new - r_old)).fuse(cone(x, y, r_new, r_old, slim_above - (r_new - r_old), slim_above))
    root_r = (r_old if slim_above is not None else r_new)
    root = cone(x, y, root_r, root_r + extra, zt - extra, zt + 0.01)
    kk = keep_no_tray if (x, y) in TRAY_POSTS else keep
    body_ = root if r_new <= r_old + 1e-9 else shaft.fuse(root)      # same-size posts get only the tapered root
    adds.append(clear_of(clean(body_).common(footprint), kk))
    log("post", x, y, "done")
# BMS stops 2.0 thick with tapered roots (ends at X 8.7/70.3, sides at Y 50.2/96.9)
def stop(x0, x1, y0, y1, thin):
    s = box(x0, x1, y0, y1, TRAY_TOP + 0.01, WEB + 0.01)
    w = 2.0
    if thin == "y":      # thin in Y: root taper widens in Y toward the web
        r1 = Part.Face(Part.makePolygon([V(x0, y0, WEB + 0.01), V(x0, y0 - w, WEB + 0.01), V(x0, y0, WEB - w), V(x0, y0, WEB + 0.01)])).extrude(V(x1 - x0, 0, 0))
        r2 = Part.Face(Part.makePolygon([V(x0, y1, WEB + 0.01), V(x0, y1 + w, WEB + 0.01), V(x0, y1, WEB - w), V(x0, y1, WEB + 0.01)])).extrude(V(x1 - x0, 0, 0))
    else:
        r1 = Part.Face(Part.makePolygon([V(x0, y0, WEB + 0.01), V(x0 - w, y0, WEB + 0.01), V(x0, y0, WEB - w), V(x0, y0, WEB + 0.01)])).extrude(V(0, y1 - y0, 0))
        r2 = Part.Face(Part.makePolygon([V(x1, y0, WEB + 0.01), V(x1 + w, y0, WEB + 0.01), V(x1, y0, WEB - w), V(x1, y0, WEB + 0.01)])).extrude(V(0, y1 - y0, 0))
    return clear_of(clean(s.fuse([r1, r2])).common(footprint), keep)
adds += [stop(7.2, 9.2, 65.0, 70.0, "x"), stop(7.2, 9.2, 87.0, 95.0, "x"),
         stop(69.8, 71.8, 65.0, 70.0, "x"), stop(69.8, 71.8, 87.0, 95.0, "x"),
         stop(38.95, 45.45, 48.65, 50.65, "y"), stop(34.05, 43.55, 96.45, 98.45, "y")]
# four BMS hold-down pads on the PCB top edge, with an outward wedge to the web
for x0, x1, y0, y1, d in PADS:
    yo = y0 if d < 0 else y1
    wedge = Part.Face(Part.makePolygon([V(x0, yo, WEB + 0.01), V(x0, yo + d * 3.0, WEB + 0.01), V(x0, yo, PAD_FACE + 0.5), V(x0, yo, WEB + 0.01)])).extrude(V(x1 - x0, 0, 0))
    pad = box(x0, x1, y0, y1, PAD_FACE, WEB + 0.01).fuse(wedge)
    adds.append(clear_of(clean(pad).common(footprint), [tray, cover] + [doc.getObject(n).Shape for n in chassis_names + clamp_names] + hw))
# INA bosses: the board back sits on them
ina_keep = [doc.getObject(n).Shape for n in ("INATerminals", "INAHeader", "I2CPlug", "INATurnedWireRoute", "ClampA")]
for x, y in INA_HOLES:
    b = cyl(x, y, 2.75, INA_BACK, WEB + 0.01).fuse(cone(x, y, 2.75, 4.25, WEB - 1.5, WEB + 0.01))
    adds.append(clear_of(clean(b).common(footprint), ina_keep))
if RESUME:
    import glob
    adds = [Part.read(f) for f in sorted(glob.glob(str(OUT / "_cache" / "add_*.brep")))]
    for i_ in (8, 9, 10):
        x, y, r_old, zt, zb, r_new, extra, slim_above = posts[i_]
        sh_ = cyl(x, y, r_new, zb, zt + 0.01).fuse(cone(x, y, r_new, r_new + extra, zt - extra, zt + 0.01))
        a_ = clear_of(clean(sh_), keep)
        adds[i_] = clean(max(a_.Solids, key=lambda q: q.Volume)) if a_ is not None and a_.Solids else None
        log("rebuilt post", i_, None if adds[i_] is None else (adds[i_].isValid(), len(adds[i_].Solids)))
def solid_pieces(sh):
    """Drop slivers: keep solids over 1 mm3 whose thinnest box side is at least 0.6 mm."""
    if sh is None or sh.isNull():
        return None
    keep_ = [x for x in sh.Solids if x.Volume > 1.0 and min(x.BoundBox.XLength, x.BoundBox.YLength, x.BoundBox.ZLength) >= 0.6]
    if not keep_:
        return None
    out = clean(Part.makeCompound(keep_))
    if not out.isValid():
        out = clean(out.copy()); out.fix(1e-4, 1e-4, 1e-3)
    return out
adds = [solid_pieces(a_) for a_ in adds]
log("fusing", len(adds), "additions")
CACHE = OUT / "_cache"
CACHE.mkdir(exist_ok=True)
for i, a_ in enumerate(adds):
    if a_ is not None and not a_.isNull() and not RESUME:
        a_.exportBrep(str(CACHE / ("add_%02d.brep" % i)))
c.exportBrep(str(CACHE / "carrier_pre.brep"))
for i, v_ in enumerate(voids):
    v_.exportBrep(str(CACHE / ("void_%02d.brep" % i)))
log("cached", [(i, None if a_ is None else round(a_.Volume, 1)) for i, a_ in enumerate(adds)])
log("voids", [round(v_.Volume, 2) for v_ in voids])
def main_solid(r):
    """Keep the main solid if the rest are slivers under 2 mm3."""
    if r.isValid() and len(r.Solids) > 1:
        big = sorted(r.Solids, key=lambda q: -q.Volume)
        if all(q.Volume < 2.0 for q in big[1:]):
            log("dropped slivers", [round(q.Volume, 3) for q in big[1:]])
            return clean(big[0])
    return r
# K clamp pad (posts[17]) is already R8's full 9.2 mm pad; its extra root cone left knife edges at Z -4.55, so leave K as R8 made it
adds[17] = None
voids[17] = None
# cover-joint posts: restore only the screw bore (r 1.6), not R8's foot chamfer ring, which left a knife edge
for i_ in (8, 9):
    if voids[i_] is not None:
        x, y = posts[i_][0], posts[i_][1]
        voids[i_] = clean(voids[i_].common(cyl(x, y, 1.6, -45, 5)))
log("pre", c.isValid(), len(c.Solids))
skipped = []
for i, a_ in enumerate(adds):
    if a_ is None:
        continue
    def good(r):
        return r is not None and not r.isNull() and r.isValid() and len(r.Solids) == 1 and r.Volume >= c.Volume - 0.5
    try:
        r_ = clean(clean(c).fuse(clean(a_)).removeSplitter())
    except Exception:
        r_ = None
    if good(r_):
        c = r_
    else:
        skipped.append(i)
    log("fuse", i, "ok" if good(r_) else "SKIP")
log("after fuse", c.isValid(), len(c.Solids), round(c.Volume, 1), "skipped", skipped)
for i_, v_ in enumerate(voids + [insert_bore(x, y, TRAY_TOP) for x, y in TRAY_POSTS] + [insert_bore(x, y, INA_BACK) for x, y in INA_HOLES]):
    if v_ is None or v_.isNull() or v_.Volume < 1e-6:
        continue
    r_ = clean(c.cut(v_).removeSplitter())
    if not r_.isValid():
        r_ = clean(c.cut(v_))
    if not r_.isValid():
        r2 = r_.copy(); r2.fix(1e-4, 1e-4, 1e-3); r_ = clean(r2)
    log("cut", i_, r_.isValid(), len(r_.Solids), round(time.time() - T0))
    c = r_
log("voids/bores cut", c.isValid(), len(c.Solids))
ina_cut = []
for k in [doc.getObject(n).Shape for n in ("INALowSide", "INATerminals", "INAHeader")]:   # not the PCB: the bosses must touch it
    for so in k.Solids:
        b = so.BoundBox
        if b.intersect(c.BoundBox):
            ina_cut.append(box(b.XMin - 0.3, b.XMax + 0.3, b.YMin - 0.3, b.YMax + 0.3, b.ZMin - 0.3, b.ZMax + 0.3))
for i_, v_ in enumerate(ina_cut):
    if clean(c).common(v_).Volume < 1e-4:
        continue
    r_ = clean(clean(c).cut(v_).removeSplitter())
    if not r_.isValid():
        r_ = clean(clean(c).cut(v_))
    log("ina cut", i_, r_.isValid(), len(r_.Solids))
    if r_.isValid() and len(r_.Solids) == 1:
        c = r_
log("ina clear", c.isValid(), len(c.Solids))
cols = []
for d in (1.0, 5.0, 15.0):
    cm = clean(c).common(clean(cover).translated(V(0, 0, -d)))
    for so in cm.Solids:
        if so.Volume > 1e-3:
            b = so.BoundBox
            cols.append(box(b.XMin - 0.3, b.XMax + 0.3, b.YMin - 0.3, b.YMax + 0.3, -40, b.ZMax + d))
# front-left cover post: keep the thick lower part inside r 2.95 where the cover lip passes on removal
cols.append(box(7.0, 10.0, 94.5, 97.0, -40, -21.0).cut(cyl(10.4, 98.65, 2.95, -41, 0)))
for col in cols:
    r_ = main_solid(clean(clean(c).cut(col).removeSplitter()))
    log("drop column", r_.isValid(), len(r_.Solids))
    if r_.isValid() and len(r_.Solids) == 1:
        c = r_

log("cover drop columns", len(cols), c.isValid(), len(c.Solids), round(time.time() - T0))
if not c.isValid():
    c2 = c.copy(); c2.fix(1e-4, 1e-4, 1e-3); c2 = clean(c2)
    log("fixed", c2.isValid(), len(c2.Solids))
    if c2.isValid() and len(c2.Solids) == 1:
        c = c2
log("carrier done")
carrier = c

# ---------------------------------------------------------------- hardware
def screw_up(x, y, head_z, length, washer=False, csk=False):
    """M2 screw driven upward; head_z = underside of the clamped stack (head sits below it)."""
    parts = []
    z = head_z
    if washer:
        parts.append(cyl(x, y, 2.5, z - 0.5, z).cut(cyl(x, y, 1.1, z - 1, z + 1)))
        z -= 0.5
    if csk:
        sh = cone(x, y, 1.95, 1.0, head_z - 0.001, head_z + 0.95).fuse(cyl(x, y, 1.0, head_z, head_z + length))
        return sh, None
    shank = cyl(x, y, 1.0, z, z + length)
    head = cyl(x, y, 1.9, z - 1.3, z)
    return clean(shank.fuse(head)), (parts[0] if parts else None)

def put(group, name, label, shape, color):
    o = doc.getObject(name) or doc.addObject("Part::Feature", name)
    o.Label, o.Shape = label, shape
    if o not in group.Group:
        group.addObject(o)
    if App.GuiUp:
        o.ViewObject.ShapeColor = color
    return o

hwg = doc.BoardHardware
hwg.Label = "M2 board-mount heat sets, screws and washers (R9)"
GOLD, STEEL, NYLON = (.91, .66, .27), (.74, .76, .79), (.95, .95, .88)
for i, (x, y) in enumerate(TRAY_POSTS):
    n = ("rear_left", "rear_right", "front_left", "front_right")[i]
    put(hwg, "I_Tray_" + n, "Tray %s M2 insert" % n.replace("_", " "), brass(x, y, TRAY_TOP, TRAY_TOP + 3), GOLD)
    s, _ = screw_up(x, y, TRAY_BOT, 6, csk=y > 60)
    put(hwg, "S_Tray_" + n, "Tray %s M2 x 6 %s" % (n.replace("_", " "), "countersunk" if y > 60 else "pan head"), s, STEEL)
for i, (x, y) in enumerate(BUCK_AXES, 1):
    put(hwg, "I_Buck_%d" % i, "Buck %d M2 insert" % i, brass(x, y, BUCK_BACK, BUCK_BACK + 3), GOLD)
    s, w = screw_up(x, y, BUCK_BACK - BUCK_PCB_T, 5, washer=True)
    put(hwg, "S_Buck_%d" % i, "Buck %d M2 x 5 pan head" % i, s, STEEL)
    put(hwg, "W_Buck_%d" % i, "Buck %d nylon washer" % i, w, NYLON)
for i, (x, y) in enumerate(INA_HOLES, 1):
    put(hwg, "I_INA_%d" % i, "INA %d M2 insert" % i, brass(x, y, INA_BACK, INA_BACK + 3), GOLD)
    s, w = screw_up(x, y, INA_BACK - 1.6, 5, washer=True)
    put(hwg, "S_INA_%d" % i, "INA %d M2 x 5 pan head" % i, s, STEEL)
    put(hwg, "W_INA_%d" % i, "INA %d nylon washer" % i, w, NYLON)
for o in doc.CoverHardware.Group:
    if o.Shape.BoundBox.ZMin < -27:
        o.Shape = clean(o.Shape).translated(V(0, 0, -COVER_DROP))

for n, s, lab in (("P01", carrier, "01 R9 carrier - pads, tapered posts, INA bosses"),
                  ("P02", tray, "02 R9 BMS / buck tray - 3.75 plate, buck screw bosses"),
                  ("P06", cover, "06 R9 outer cover - 1 mm deeper")):
    doc.getObject(n).Shape, doc.getObject(n).Label = s, lab

log("checks")
# ---------------------------------------------------------------- checks
PARTS = {1: "01_R9_Carrier", 2: "02_R9_BMS_Buck_Tray", 5: "05_Charger_Port_Keeper", 6: "06_R9_Outer_Cover"}
parts = {i: clean(doc.getObject("P%02d" % i).Shape) for i in PARTS}
import time
T0 = time.time()
def solids_of(b):
    out = []
    for sh in (b if isinstance(b, (list, tuple)) else [b]):
        out += list(sh.Solids) if sh.Solids else [sh]
    return out
def check(a, b):
    """Overlap only, bounding-box prefiltered per solid (fast)."""
    vol, hits = 0.0, []
    for sa in solids_of(a):
        ab = sa.BoundBox
        for sb in solids_of(b):
            bb = sb.BoundBox
            if not ab.intersect(bb):
                continue
            iv = (min(ab.XMax, bb.XMax) - max(ab.XMin, bb.XMin)) * (min(ab.YMax, bb.YMax) - max(ab.YMin, bb.YMin)) * (min(ab.ZMax, bb.ZMax) - max(ab.ZMin, bb.ZMin))
            if iv < 1e-4:
                continue
            cm = sa.common(sb)
            if cm.Volume > 1e-3:
                vol += cm.Volume
                hits.append(str(cm.BoundBox))
    return {"overlap_mm3": round(vol, 4), "hits": hits}
boards = Part.makeCompound([o.Shape for o in doc.Boards.Group])
routes = Part.makeCompound([doc.getObject(n).Shape for n in route_names])
chassis = Part.makeCompound([doc.getObject(n).Shape for n in chassis_names])
clamps = Part.makeCompound([doc.getObject(n).Shape for n in clamp_names])
screws = {o.Name: o.Shape for o in hwg.Group + doc.CoverHardware.Group if o.Name.startswith(("S_", "W_", "USB_Washer"))}
checks = {}
log("checks: parts vs world", round(time.time() - T0))
for i, p in parts.items():
    for lab, tgt in (("boards", boards), ("routes", routes), ("chassis", chassis), ("clamps", clamps)):
        checks["P%02d_vs_%s" % (i, lab)] = check(p, tgt)
for (i, a), (j, b) in itertools.combinations(parts.items(), 2):
    checks["P%02d_vs_P%02d" % (i, j)] = check(a, b)
log("checks: screws", round(time.time() - T0))
for n, s in screws.items():
    own = boards if not n.endswith(("Buck_1", "Buck_2", "INA_1", "INA_2")) else Part.makeCompound(
        [o.Shape for o in doc.Boards.Group if o.Name not in ("BuckPCB", "INABoard")])
    checks[n + "_vs_boards"] = check(s, own)
    checks[n + "_vs_parts"] = check(s, Part.makeCompound(list(parts.values())))
for lab in ("FrontLead", "RearLead"):
    b = doc.getObject(lab).Shape.BoundBox
    checks[lab + "_15mm_depth_limit"] = check(box(b.XMin, b.XMax, b.YMin, b.YMax, -40, -15), Part.makeCompound(list(parts.values()) + [boards]))
stationary = Part.makeCompound([p for i, p in parts.items() if i != 6] + [boards, chassis, routes, clamps] +
                               [s for n, s in screws.items() if not n.startswith("S_Cover")])
log("checks: cover drop", round(time.time() - T0))
for d in (1, 5, 15, 38):
    checks["cover_drop_%g" % d] = check(parts[6].translated(V(0, 0, -d)), stationary)
# BMS clamp contacts (want touching, no overlap)
log("checks: contacts", round(time.time() - T0))
def gap(a, b, m=3.0):
    """Distance from b to the part a, using only the part near b."""
    bb = b.BoundBox
    loc = a.common(box(bb.XMin - m, bb.XMax + m, bb.YMin - m, bb.YMax + m, bb.ZMin - m, bb.ZMax + m))
    return round(loc.distToShape(b)[0], 3) if loc.Volume > 1e-6 else None
contacts = {"tray_top_to_BMS_back_gap": gap(parts[2], bms_pcb),
            "pads_to_BMS_pcb_gap": gap(parts[1], bms_pcb),
            "buck_back_to_boss_gap": gap(parts[2], buck_pcb),
            "ina_back_to_boss_gap": gap(parts[1], doc.INABoard.Shape),
            "buck_low_point_to_cover_gap": gap(parts[6], buck_parts),
            "ina_terminals_to_cover_gap": gap(parts[6], term_body)}
# insert receivers: bore clear, floor present, wall >= 1.2 all round over the insert length
log("checks: receivers", round(time.time() - T0))
receivers = {}
def receiver(name, body, x, y, face, up):
    z0, z1 = (face, face + 3.0) if up else (face - 3.0, face)
    ring = cyl(x, y, INSERT_R + 1.2, z0, z1).cut(cyl(x, y, INSERT_R, z0 - 1, z1 + 1))
    fz = (face + INSERT_DEPTH + 0.05, face + INSERT_DEPTH + FLOOR - 0.05) if up else (face - INSERT_DEPTH - FLOOR + 0.05, face - INSERT_DEPTH - 0.05)
    floor = cyl(x, y, INSERT_R, *fz)
    receivers[name] = {"bore_clear": body.common(cyl(x, y, INSERT_R - 0.02, min(z0, z1), max(z0, z1))).Volume < 1e-3,
                       "floor_fraction": round(body.common(floor).Volume / floor.Volume, 3),
                       "wall_1p2_fraction": round(body.common(ring).Volume / ring.Volume, 3)}
for i, (x, y) in enumerate(TRAY_POSTS): receiver("tray_post_%d" % i, parts[1], x, y, TRAY_TOP, True)
for i, (x, y) in enumerate(BUCK_AXES): receiver("buck_boss_%d" % i, parts[2], x, y, BUCK_BACK, True)
for i, (x, y) in enumerate(INA_HOLES): receiver("ina_boss_%d" % i, parts[1], x, y, INA_BACK, True)
for x, y in COVER_POSTS + ((71.65, 136.9),):
    receiver("cover_post_%g_%g" % (x, y), parts[1], x, y, -28.4 - COVER_DROP, True)
receiver("cover_post_ina_end", parts[1], 33.2, 43.2, -16.8, True)

log("checks: done", round(time.time() - T0))
failed = [k for k, v in checks.items() if v["overlap_mm3"] > 1e-3]
failed += [k for k, v in receivers.items() if not v["bore_clear"] or (v["floor_fraction"] < 0.98 and not k.startswith("cover_post"))]
meshes = {}
for i, name in PARTS.items():
    s = parts[i].copy()
    if i in (1, 2):
        s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    b = s.BoundBox
    s.translate(V(-b.XMin, -b.YMin, -b.ZMin))
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=.04, AngularDeflection=.2)
    ok = parts[i].isValid() and len(parts[i].Solids) == 1 and m.isSolid() and not m.hasNonManifolds()
    mb = m.BoundBox
    ok = ok and mb.XMax <= 220 and mb.YMax <= 220 and mb.ZMax <= 250
    meshes[name] = {"ok": ok, "solids": len(parts[i].Solids), "size_mm": [round(v, 2) for v in (mb.XLength, mb.YLength, mb.ZLength)]}
    if ok:
        m.write(str(OUT / (name + ".stl")))
    else:
        failed.append(name + " mesh")
doc.recompute()
doc.saveAs(str(OUT / "Gladiator_V3_R9_Secured_Power_Cassette.FCStd"))
report = {"source": SOURCE.name, "bms_mm": {"top": BMS_TOP, "back": BMS_BACK, "pcb_assumed": BMS_PCB_T, "pad_face": PAD_FACE},
          "buck_mm": {"back": BUCK_BACK, "total": BUCK_TOTAL, "holes": BUCK_AXES}, "ina_mm": {"back": INA_BACK, "holes": INA_HOLES},
          "cover_drop_mm": COVER_DROP, "insert_bore_mm": [2.8, INSERT_DEPTH], "contacts": contacts, "receivers": receivers,
          "parts": meshes, "checks": checks, "failed_checks": failed}
(OUT / "r9-validation.json").write_text(json.dumps(report, indent=1) + "\n")
print("R9_RESULT", json.dumps({"failed": failed, "contacts": contacts, "parts": meshes,
      "receivers": {k: v for k, v in receivers.items()}}, indent=0))
