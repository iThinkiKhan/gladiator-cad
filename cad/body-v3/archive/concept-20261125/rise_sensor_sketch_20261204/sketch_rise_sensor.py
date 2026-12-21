# Sketch (2026-12-04, Claude): front ultrasonic moved from the lower-deck bracket to the TOP DECK front edge,
# with its larger floor spot. DRAFT, not measured, not for print. Opens Gladiator_V3_Experimental.FCStd read-only,
# saves a separate sketch file + renders into topdeck_sensor_sketch_20261204/.
# Run on cad-lab: xvfb-run -a -s "-screen 0 2200x1600x24" freecad sketch_topdeck_sensor.py
import FreeCAD as App, FreeCADGui as Gui, Part, os, sys, json, math, traceback
V = App.Vector
HERE = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/concept-20261125/"
RED = "/home/buralien/projects/gladiator-cad/electronics/redesign-20261130-charging/"
OUT = HERE + "rise_sensor_sketch_20261204/"
os.makedirs(OUT, exist_ok=True)
log = open(OUT + "sketch.log", "w")


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    log.write(s + "\n")
    log.flush()


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, h, p, d=(0, 0, 1)):
    return Part.makeCylinder(r, h, V(*p), V(*d))


try:
    sys.path.insert(0, RED + "runtime/GladiatorHarness")
    try:
        import gladiator_harness  # noqa: F401
    except Exception as e:
        P("harness import skipped:", e)
    mw = Gui.getMainWindow()
    mw.resize(2100, 1500)
    doc = App.openDocument(HERE + "Gladiator_V3_Experimental.FCStd")
    App.setActiveDocument(doc.Name)
    Gui.setActiveDocument(doc.Name)
    gdoc = Gui.getDocument(doc.Name)

    FLOOR = -36.0
    HALF = 15.0
    TILT = 16
    FACE = V(39.5, 150.0, 108.0)  # lowest face that clips both track zones (scan_rise.py)
    _c = FACE + App.Rotation(V(1, 0, 0), TILT).multVec(V(0, 0, 12))
    CEN = (_c.x, _c.y, _c.z)

    # hide the lower-deck front sensor, its bracket, beam and lead; keep its footprint as the "today" reference
    old_foot = None
    for o in doc.Objects:
        if o.Name.startswith(("Ultrasonic_Front", "Beam_Front_cone", "Harness_Ultrasonic_front")):
            o.ViewObject.Visibility = False
        if o.Name == "Beam_Front_footprint":
            old_foot = o
            o.ViewObject.ShapeColor = (0.95, 0.55, 0.10)
            o.ViewObject.LineColor = (0.70, 0.35, 0.05)
            o.ViewObject.Transparency = 0

    # obstacles: every visible solid in the file, global placement
    solids = []
    for o in doc.Objects:
        if not o.isDerivedFrom("Part::Feature"):
            continue
        try:
            if not o.ViewObject.Visibility or o.Shape.isNull() or o.Shape.Volume < 0.5:
                continue
            s = o.Shape.copy()
            s.Placement = o.getGlobalPlacement()
            if s.BoundBox.XLength > 1e5:
                continue
        except Exception:
            continue
        if o.Name.startswith(("Beam", "Need", "Keepout")):
            continue
        solids.append((o, s))

    def hits(shape, ignore=()):
        out = []
        b = shape.BoundBox
        for o, s in solids:
            if o.Name.startswith(ignore) or not b.intersect(s.BoundBox):
                continue
            try:
                v = shape.common(s).Volume
            except Exception:
                v = -1
            if v > 0.3 or v < 0:
                out.append((o.Name, round(v, 1)))
        return out

    P("near the raised sensor (X0-80, Y115-170, Z90-140):")
    zone = box(0, 115, 90, 80, 170, 140)
    for o, s in solids:
        if s.BoundBox.intersect(zone.BoundBox):
            b = s.BoundBox
            P(f"  {o.Name:32s} X{b.XMin:6.1f}..{b.XMax:6.1f} Y{b.YMin:6.1f}..{b.YMax:6.1f} Z{b.ZMin:6.1f}..{b.ZMax:6.1f}")

    S = doc.addObject("App::Part", "TopDeck_Sensor_Sketch")
    S.Label = "Raised front ultrasonic on driver-mount bridge SKETCH 2026-12-04 (DRAFT, not measured, not for print)"
    new = []

    def add(name, shape, col, tr=0):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        S.addObject(o)
        vo = o.ViewObject
        vo.ShapeColor = col
        vo.LineColor = tuple(c * 0.55 for c in col)
        vo.Transparency = tr
        vo.DisplayMode = "Flat Lines"
        new.append(o)
        return o

    # sensor (HC-SR04 envelope: 45x20 PCB, two 16 mm cans 12 long), tilted 30 deg forward-down
    pl = App.Placement(V(*CEN), App.Rotation(V(1, 0, 0), TILT))
    pcb = box(-22.5, -10, 0, 22.5, 10, 1.6)
    cans = Part.makeCompound([cyl(8, 12, (-13, 0, -12)), cyl(8, 12, (13, 0, -12))])
    pcb.Placement = pl
    cans.Placement = pl
    face = pl.multVec(V(0, 0, -12))
    axis = pl.Rotation.multVec(V(0, 0, -1))

    # bracket: pad on the deck top between the driver-mount bases, a tongue over the front edge, two cheeks with an
    # M3 pivot through the PCB centre line so the tilt can be set by hand. Fixing to the deck = TBD (no hole chosen).
    DT = 99.0  # bridge top: bridge rests on both driver-mount wedge tops (Z95), screws into the mounts TBD
    bridge = box(4, 126, 95, 75, 142, DT)
    cheekL = box(13.5, 132, DT, 16.5, 156, CEN[2] + 7)
    cheekR = box(62.5, 132, DT, 65.5, 156, CEN[2] + 7)
    brk = bridge.fuse([cheekL, cheekR]).removeSplitter()
    pivot = cyl(1.5, 56, (11.5, CEN[1], CEN[2]), (1, 0, 0))
    add("Rise_Ultrasonic_Bridge", brk, (0.10, 0.60, 0.75))
    add("Rise_Ultrasonic_Pivot_M3", pivot, (0.30, 0.30, 0.32))
    add("Rise_Ultrasonic_PCB", pcb, (0.10, 0.30, 0.65))
    add("Rise_Ultrasonic_Cans", cans, (0.80, 0.82, 0.85))

    L = 600
    cone = Part.makeCone(0, L * math.tan(math.radians(HALF)), L, face, axis)
    beam = cone.common(box(-300, -300, FLOOR, 400, 600, 300))
    foot = cone.common(box(-300, -300, FLOOR, 400, 600, FLOOR + 1.0))
    add("Rise_Beam_cone", beam, (0.20, 0.75, 0.90), tr=78)
    add("Rise_Beam_footprint", foot, (0.05, 0.45, 0.85))
    lead = Part.makeCompound([cyl(1.5, 20, (39.5, 132, DT + 2), (0, -1, 0))])
    add("Rise_Ultrasonic_lead", lead, (0.10, 0.60, 0.75))

    if old_foot is not None:  # today's spot, lifted 1.5 mm so it shows on top of the new one
        of = old_foot.Shape.copy()
        of.translate(V(0, 0, 1.5))
        old_foot.ViewObject.Visibility = False
        add("Today_LowerDeck_footprint", of, (0.95, 0.55, 0.10))
    for o, s in solids:
        if True:
            c = brk.common(s)
            if c.Volume > 0.3:
                cb = c.BoundBox
                P("bracket overlaps", o.Name, round(c.Volume, 1), [round(q, 1) for q in (cb.XMin, cb.YMin, cb.ZMin, cb.XMax, cb.YMax, cb.ZMax)])
    fb = foot.BoundBox
    need ={o.Name: o for o in doc.Objects if o.Name.startswith("Need_Front")}
    seen = {}
    for k, o in need.items():
        nb = o.Shape.BoundBox
        big = box(nb.XMin, nb.YMin, FLOOR, nb.XMax, nb.YMax, FLOOR + 1)
        seen[k] = round(foot.common(big).Volume / big.Volume * 100, 1)
    ob = old_foot.Shape.BoundBox if old_foot else None
    R = dict(face=[round(face.x, 1), round(face.y, 1), round(face.z, 1)], height_above_floor=round(face.z - FLOOR, 1),
             tilt=TILT, spot_w=round(fb.XLength, 1), spot_l=round(fb.YLength, 1),
             spot_x=[round(fb.XMin, 1), round(fb.XMax, 1)], spot_y=[round(fb.YMin, 1), round(fb.YMax, 1)],
             old_spot=[round(ob.XLength, 1), round(ob.YLength, 1)] if ob else None, track_zone_seen=seen,
             hits_sensor=hits(pcb.fuse(cans)), hits_bracket=hits(brk, ignore=("Ref_UpperDeck", "Upper_Deck")),
             bracket_vs_deck=hits(brk, ignore=()), hits_beam=hits(beam))
    P("RESULT", json.dumps(R))

    # ---------- renders ----------
    view = gdoc.activeView()
    vw, vh = view.getSize()
    hidden_side = []

    def cam(dirv, focus=None, height=None):
        dx, dy, dz = dirv
        Ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        d = V(dx / Ln, dy / Ln, dz / Ln)
        up = V(0, 0, 1) if abs(d.z) < 0.99 else V(0, 1, 0)
        r = d.cross(up)
        r.normalize()
        u = r.cross(d)
        u.normalize()
        view.setCameraOrientation(App.Rotation(r, u, d * -1, "ZXY"))
        view.setCameraType("Orthographic")
        view.fitAll()
        if focus is not None:
            c = view.getCameraNode()
            c.position.setValue(focus[0] - d.x * 800, focus[1] - d.y * 800, focus[2] - d.z * 800)
            c.focalDistance.setValue(800)
            c.height.setValue(height)
        Gui.updateGui()

    PTS = {
        "sensor": V(39.5, 152, CEN[2] + 4),
        "bracket": V(70, 134, DT),
        "pivot": V(64, CEN[1], CEN[2]),
        "newspot": V(39.5, (fb.YMin + fb.YMax) / 2, FLOOR),
        "newspot_edge": V(fb.XMax - 3, (fb.YMin + fb.YMax) / 2, FLOOR),
        "oldspot": V((ob.XMin + ob.XMax) / 2, (ob.YMin + ob.YMax) / 2, FLOOR) if ob else V(39.5, 200, FLOOR),
        "needR": V(104, 179, FLOOR),
        "needL": V(-25, 179, FLOOR),
        "deck": V(70, 110, 68),
        "face": face,
    }
    shots = {}

    def shot(name, dirv, focus=None, height=None, hide=()):
        changed = []
        for o, s in solids:
            if any(f(s.BoundBox) for f in hide) and o.ViewObject.Visibility:
                o.ViewObject.Visibility = False
                changed.append(o)
        cam(dirv, focus, height)
        fn = OUT + name + ".png"
        view.saveImage(fn, vw, vh, "White")
        pts = {}
        for k, p in PTS.items():
            try:
                pts[k] = list(view.getPointOnScreen(p))
            except Exception:
                pts[k] = None
        shots[name] = dict(file=fn, size=[vw, vh], pts=pts)
        for o in changed:
            o.ViewObject.Visibility = True
        P("shot", name)

    head = lambda b: b.ZMin > 112
    right_side = lambda b: b.XMin > 60
    shot("rise_close_up", (-1, -1.6, -0.9), focus=(40, 150, 50), height=300)
    shot("rise_side_section", (-1, 0, 0), focus=(40, 160, 50), height=300, hide=(right_side,))
    shot("rise_top", (0, 0, -1), focus=(40, 175, 0), height=330, hide=(lambda b: b.ZMin > 135,))
    json.dump(dict(shots=shots, result=R), open(OUT + "shots.json", "w"), indent=1)

    for o in new:
        o.ViewObject.Visibility = True
    S.ViewObject.Visibility = True
    doc.saveAs(OUT + "Rise_Sensor_Sketch.FCStd")
    P("saved sketch FCStd")
except Exception:
    P(traceback.format_exc())
finally:
    log.close()
    os._exit(0)
