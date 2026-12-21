# Gladiator V3 experimental - r4 TANK SPONSONS (2026-12-11, Claude), built on third deck r3. Concept massing, not for print.
# Jim 2026-12-11, verbatim: "Im thinking it makes more sense to build out over the tracks for extra space, like a typical
# tank does"
# r4 = r3 plus: full-width hull top over both tracks, closed sponson bays between the track tops and the hull top.
# Jim 2026-12-10, verbatim: "Im not liking the look of our experimental model right now. Lets get the s3 back on the main
# deck. Drop that wing. Lets commit more fully to the third deck - link up those two third deck pieces we have. Better
# yet, consider how far we would have to extend the deck rearward from the mast to mount the ultrasonic sensor at an
# angle, covering our the area in front of our rear tracks"
# Opens MASTER MODEL/Experimental/Gladiator_Experimental.FCStd READ-ONLY (Jim's overview folder, never written) and saves
# the result in this folder. Run: xvfb-run -a -s "-screen 0 2200x1600x24" freecad build_r3.py
import FreeCAD as App, FreeCADGui as Gui, Part, os, json, math, traceback
V = App.Vector
SRC = "/home/buralien/projects/gladiator-cad/MASTER MODEL/Experimental/Gladiator_Experimental.FCStd"
OUT = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/tank-sponsons-20261211/"
os.makedirs(OUT, exist_ok=True)
log = open(OUT + "build.log", "w")
FLOOR, HALF = -36.0, 15.0
MAST = (39.5, 113.0)
# rear sensor (from sweep: face under the deck, near beam edge on the floor at Y-30 = 25 mm behind the rear wheel contact)
RS_FACE = V(39.5, 0.0, 108.0)
RS_TILT = 26.8          # deg, rearward from straight down
DECK_REAR_Y = -6.0      # flush with the main deck's back edge = 119 mm behind the mast centre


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
    Gui.getMainWindow().resize(2100, 1500)
    doc = App.openDocument(SRC)
    App.setActiveDocument(doc.Name)
    Gui.setActiveDocument(doc.Name)
    gdoc = Gui.getDocument(doc.Name)

    def g(name):
        o = doc.getObject(name)
        s = o.Shape.copy()
        s.Placement = o.getGlobalPlacement()
        return o, s

    # ---- what this revision replaces ----
    REPLACED = ("P2_Main_Deck", "P5a_Half_Deck_front", "P5b_Half_Deck_rear", "P6_Rear_Sensor_Stalk", "E_S3_on_left_wing",
                "E_Hub_37x60_on_deck_centre", "E_Ultrasonic_Rear", "Beam_Rear", "Beam_Rear_spot", "Need_Rear_L001",
                "Need_Rear_R001", "Beam_Front", "Beam_Front_spot",
                "W_Wire_spine")   # r2 spine: its left gutter runs under the S3's V2 spot; re-route with the wiring model
    for n in REPLACED:
        o = doc.getObject(n)
        if o:
            o.ViewObject.Visibility = False
    _, neck = g("Neck_Main")
    _, mast = g("Mast_Tube_v2")
    _, ussF = g("E_Ultrasonic_Front")

    fixed = []
    for o in doc.Objects:
        if not o.isDerivedFrom("Part::Feature"):
            continue
        try:
            if not o.ViewObject.Visibility or o.Shape.isNull() or o.Shape.Volume < 0.5:
                continue
            # skip parents whose children are drawn (avoid double counting); skip wires
            s = o.Shape.copy()
            s.Placement = o.getGlobalPlacement()
            if s.BoundBox.XLength > 1e4:
                continue
            fixed.append((o, s))
        except Exception:
            continue
    P("visible solids kept:", len(fixed))

    S = doc.addObject("App::Part", "ThirdDeck_r3")
    S.Label = "V3 r4 TANK SPONSONS 2026-12-11 (concept, not for print)"
    new = []

    def add(name, shape, col, tr=0, group="piece"):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        S.addObject(o)
        vo = o.ViewObject
        vo.ShapeColor = col
        vo.LineColor = tuple(c * 0.55 for c in col)
        vo.Transparency = tr
        vo.DisplayMode = "Flat Lines"
        new.append(dict(o=o, s=shape, group=group))
        return o

    # ---- S3 back on the main deck at its V2 spot (fit-confirmed deck v4.1 position) ----
    o_s3 = doc.getObject("Ref_S3Board")
    s3 = o_s3.Shape.copy()
    s3.Placement = o_s3.getGlobalPlacement()
    b = s3.BoundBox
    s3.translate(V(-2.4 - b.XMin, 3.0 - b.YMin, 64.5 - b.ZMin))
    P("S3 placed", [round(v, 1) for v in (s3.BoundBox.XMin, s3.BoundBox.XMax, s3.BoundBox.YMin, s3.BoundBox.YMax, s3.BoundBox.ZMin, s3.BoundBox.ZMax)])
    add("E_S3_V2_spot", s3, (0.15, 0.15, 0.17), group="elec")
    add("E_S3_standoffs", Part.makeCompound([cyl(2.5, 6, (x, y, 58.5)) for x in (1.6, 41.5) for y in (7, 73)]), (0.75, 0.65, 0.2), group="elec")
    # sensor hub: back to the right of the S3 (where the 25 Nov concept had it)
    for n in ("Hub_Board_37x60", "Hub_XIAO_C6", "Hub_BNO08x", "Hub_JST_XH_row", "Hub_Caps"):
        o = doc.getObject(n)
        if o:
            o.ViewObject.Visibility = True
            s = o.Shape.copy()
            s.Placement = o.getGlobalPlacement()
            fixed.append((o, s))

    # ---- MAIN DECK r3: LEFT WING DROPPED, rear tongue gone (no stalk). Right wing kept (power board) ----
    # r4 HULL TOP: full width over both tracks (track outer faces X-50 / X129), Y-6..140; the outer strips run on to
    # Y146.5 so the front cradle pillars land on it (they overhung the r2/r3 deck). Cut round the driver wedges, which
    # dip to Z50.1 outboard.
    _, crad = g("P4_Driver_Cradles_with_pillars")
    deck = box(-50, -6, 54.5, 129, 140, 58.5).fuse([box(-50, 140, 54.5, 5, 146.5, 58.5), box(74, 140, 54.5, 129, 146.5, 58.5)])
    deck = deck.cut(cyl(10.3, 10, (MAST[0], MAST[1], 50))).cut(crad).removeSplitter()
    add("P2_Hull_Top_r4", deck, (0.16, 0.54, 0.65))
    # SPONSONS: closed bays over each track, fender floor 7 mm above the track top (Z7 -> Z14), 2.4 mm walls, open top
    # (the hull top is the lid: lift it and both bays are open). Cut round the driver wedges.
    FEND = 14.0
    def sponson(x0, x1):
        sh = box(x0, -6, FEND, x1, 146.5, 54.5).cut(box(x0 + 2.4, -3.6, FEND + 2.4, x1 - 2.4, 144.1, 55))
        return sh.cut(crad).removeSplitter()
    spL, spR = sponson(-50, 0), sponson(79, 129)
    add("P8_Sponson_L", spL, (0.45, 0.55, 0.35))
    add("P8_Sponson_R", spR, (0.45, 0.55, 0.35))
    bays = {}
    for nm, (x0, x1) in (("L", (-50, 0)), ("R", (79, 129))):
        cav = box(x0 + 2.4, -3.6, FEND + 2.4, x1 - 2.4, 144.1, 54.5).cut(crad)
        bays[nm] = round(cav.Volume / 1000, 1)
    P("sponson bay volume cm3", bays, "interior", 45.2, "x", 147.7, "x", round(54.5 - FEND - 2.4, 1))

    # ---- THIRD DECK: one deck from the front sensor to the main deck's back edge ----
    hd = box(-8, 83, 114, 87, 150, 118).cut(box(-60, 98.3, 113, -4.0, 131.3, 119)).cut(box(83.0, 98.3, 113, 140, 131.3, 119))
    hd = hd.fuse(box(-3, DECK_REAR_Y, 114, 82, 84, 118))            # rearward extension, main-deck width
    hd = hd.cut(neck).cut(mast)
    # S3 service window (reach the S3's top connectors without lifting the deck; optional)
    hd = hd.cut(box(4, 12, 113, 38, 66, 119))
    # rear sensor pocket: the HC-SR04 drops into the rear end, face 6 mm under the plate, tilted RS_TILT
    rot = App.Rotation(V(1, 0, 0), -RS_TILT)       # axis (0,0,-1) -> leans rearward (-Y)
    axis = rot.multVec(V(0, 0, -1))
    pl = App.Placement(RS_FACE + rot.multVec(V(0, 0, 13.6)), rot)   # PCB back plane
    pcb = box(-22.5, -10, -1.6, 22.5, 10, 0)
    cans = Part.makeCompound([cyl(8, 12, (-13, 0, -13.6)), cyl(8, 12, (13, 0, -13.6))])
    hdr = box(-6, 6, -1.6, 6, 12, 8)                 # 4-pin header + plug on the back, up through the deck
    sensor = pcb.fuse([cans, hdr])
    sensor.Placement = pl
    env_ = box(-23.5, -11, -15, 23.5, 13, 10)
    env_.Placement = pl
    seat_w = box(-26.5, -14, -6, 26.5, 15, 3).cut(box(-23, -10.5, -7, 23, 10.5, 4)).cut(box(-6.5, 5.5, -7, 6.5, 13, 4))
    seat_w.Placement = pl                            # angled collar round the PCB (screws into its 4 corner holes later)
    hd = hd.cut(env_).fuse(seat_w.common(box(-3, DECK_REAR_Y - 6, 100, 82, 40, 124))).removeSplitter()
    # split at the mast line into two prints (it has to go round the neck with the head on), LINKED by a half-lap
    # each side of the neck: front piece owns the lower 2 mm of Y101-113, rear piece the upper 2 mm of Y113-125;
    # 2 x M3 through each lap into heat-sets (4 total).
    lapX = [(-8, 24), (55, 87)]
    lap_lo = Part.makeCompound([box(x0, 101, 114, x1, 113, 116) for x0, x1 in lapX])
    lap_hi = Part.makeCompound([box(x0, 113, 116, x1, 125, 118) for x0, x1 in lapX])
    front = hd.common(box(-100, 113, 100, 200, 300, 130)).cut(lap_hi).fuse(hd.common(lap_lo)).removeSplitter()
    rear = hd.common(box(-100, -100, 100, 200, 113, 130)).cut(lap_lo).fuse(hd.common(lap_hi)).removeSplitter()
    screws = []
    for (x0, x1) in lapX:
        xc = (x0 + x1) / 2
        for y in (107, 119):
            screws.append(cyl(1.6, 10, (xc + (4 if x0 < 0 else -4), y, 111)))
    holes = Part.makeCompound([cyl(1.7, 12, (c.BoundBox.Center.x, c.BoundBox.Center.y, 110)) for c in screws])
    front = front.cut(holes)
    rear = rear.cut(holes)
    add("P5a_Third_Deck_front", front, (0.20, 0.70, 0.45))
    add("P5b_Third_Deck_rear", rear, (0.35, 0.80, 0.55))
    add("E_Lap_M3_x4", Part.makeCompound(screws), (0.85, 0.15, 0.15), group="screw")

    # rear pillars on the main deck's back corners carry the rear end (82 mm span to the cradle pillars at Y83)
    pil = box(-3, -6, 58.5, 5, 1, 114).fuse([box(74, -6, 58.5, 82, 1, 114)])
    add("P7_Rear_Pillars", pil, (0.60, 0.45, 0.80))

    add("E_Ultrasonic_Rear_r3", sensor, (0.10, 0.30, 0.65), group="elec")

    # ---- beams ----
    need = {"Need_Front_L": box(-50, 164, FLOOR, 0, 194, FLOOR + 1), "Need_Front_R": box(79, 164, FLOOR, 129, 194, FLOOR + 1),
            "Need_Rear_L": box(-50, -54, FLOOR, 0, -24, FLOOR + 1), "Need_Rear_R": box(79, -54, FLOOR, 129, -24, FLOOR + 1),
            "Need_Rear_between": box(0, -54, FLOOR, 79, -24, FLOOR + 1)}
    COVER = {}
    beams = {}
    for tag, face, ax in (("Front", V(39.5, 152.0, 120.0), App.Rotation(V(1, 0, 0), 12).multVec(V(0, 0, -1))),
                          ("Rear", RS_FACE, axis)):
        cone = Part.makeCone(0, 600 * math.tan(math.radians(HALF)), 600, face, ax)
        beam = cone.common(box(-300, -300, FLOOR, 400, 600, 300))
        foot = cone.common(box(-300, -300, FLOOR, 400, 600, FLOOR + 1))
        add(f"Beam_{tag}_r3", beam, (0.20, 0.75, 0.90), tr=80, group="beam")
        add(f"Beam_{tag}_spot_r3", foot, (0.05, 0.45, 0.85), group="beam")
        beams[tag] = beam
        COVER[tag] = {k: round(foot.common(v).Volume / v.Volume * 100, 1) for k, v in need.items() if tag in k}
        fb = foot.BoundBox
        COVER[tag + "_floor_spot_Y"] = [round(fb.YMin, 1), round(fb.YMax, 1)]
    for k, v in need.items():
        add(k + "_r3", v, (0.90, 0.20, 0.20), tr=35, group="need")
    P("coverage:", json.dumps(COVER))

    # ---- checks (bbox prefiltered, per solid) ----
    def hits(shape, ignore=()):
        out = []
        bb = shape.BoundBox
        for o, s in fixed:
            if o.Name.startswith(ignore) or not o.ViewObject.Visibility or not bb.intersect(s.BoundBox):
                continue
            try:
                v = shape.common(s).Volume
            except Exception:
                v = -1
            if v > 0.5 or v < 0:
                out.append((o.Name, round(v, 1)))
        return out

    pieces = [n for n in new if n["group"] in ("piece", "elec")]
    others = [(n["o"], n["s"]) for n in pieces]
    rep = {}
    for n in pieces:
        h = hits(n["s"], ("Ref_ChassisDeck", "P4_", "Hub_Board", "Component_"))
        for o2, s2 in others:
            if o2 is n["o"] or not n["s"].BoundBox.intersect(s2.BoundBox):
                continue
            v = n["s"].common(s2).Volume
            if v > 0.5:
                h.append((o2.Name, round(v, 1)))
        rep[n["o"].Name] = h
        P("clash", n["o"].Name, h if h else "clear")
    for tag, beam in beams.items():
        bh = []
        for o, s in fixed + others:
            if o.Name.startswith(("E_Ultrasonic", "Track_", "Wheel_", "Ref_ChassisDeck")) and tag == "Rear" and o.Name.startswith("E_Ultrasonic"):
                continue
            if o.Name.startswith("E_Ultrasonic") or not beam.BoundBox.intersect(s.BoundBox):
                continue
            if hasattr(o, "ViewObject") and not o.ViewObject.Visibility:
                continue
            try:
                v = beam.common(s).Volume
            except Exception:
                v = -1
            if v > 0.5 or v < 0:
                bh.append((o.Name, round(v, 1)))
        COVER[tag + "_beam_hits"] = bh
        P("beam", tag, "hits:", bh if bh else "nothing")
    BED = sorted((250, 220, 220))
    fit = {}
    for n in new:
        if n["o"].Name.startswith("P"):
            bb = n["s"].BoundBox
            dims = sorted((round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)))
            fit[n["o"].Name] = dict(dims=dims, fits=all(d <= m for d, m in zip(dims, BED)))
            P("bed", n["o"].Name, fit[n["o"].Name])
    # clearance S3 top -> third deck underside
    P("S3 top Z", round(s3.BoundBox.ZMax, 1), "deck underside Z 114 -> gap", round(114 - s3.BoundBox.ZMax, 1))
    doc.recompute()

    # ---- renders ----
    view = gdoc.activeView()
    vw, vh = view.getSize()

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
        Gui.updateGui()

    PTS = {"deck": V(100, 20, 58.5), "s3": V(-2, 40, 92), "win": V(21, 39, 118), "hub": V(80, 40, 70), "pwr": V(124, 34, 78),
           "tdF": V(60, 145, 118), "tdR": V(70, 40, 118), "lap": V(-8, 113, 118), "lapR": V(87, 113, 118),
           "pil": V(-3, -6, 90), "pilR": V(82, -6, 90), "usR": V(39.5, -2, 112), "usF": V(39.5, 156, 128),
           "spotR": V(39.5, -60, FLOOR), "spotF": V(39.5, 190, FLOOR), "needR": V(104, -39, FLOOR), "mast": V(39.5, 113, 150),
           "drv": V(-20, 115, 95), "wingoff": V(-25, 40, 58.5), "deckF": V(87, 145, 118), "deckT": V(70, 90, 118), "spL": V(-50, 60, 35), "spR": V(129, 60, 35), "hullL": V(-40, 30, 58.5), "fender": V(129, 120, 14), "spRear": V(-25, -6, 35)}
    shots = {}

    def shot(name, dirv, hide=()):
        changed = []
        for o, s in fixed + [(n["o"], n["s"]) for n in new]:
            if any(f(s.BoundBox) for f in hide) and o.ViewObject.Visibility:
                o.ViewObject.Visibility = False
                changed.append(o)
        cam(dirv)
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

    head = lambda b: b.ZMin > 135
    shot("r4_front_right", (-1, -1.15, -0.75), hide=(head,))
    shot("r4_rear_left", (1, 1.15, -0.6), hide=(head,))
    shot("r4_top", (0, 0, -1), hide=(lambda b: b.ZMin > 125,))
    shot("r4_side", (-1, 0, -0.02), hide=(head, lambda b: b.XMin > 45))
    shot("r4_bays_open", (1, -1.0, -1.1), hide=(lambda b: b.ZMin > 54, lambda b: b.ZMin > 50 and b.XLength > 170))
    json.dump(dict(bays_cm3=bays, shots=shots, coverage=COVER, clashes=rep, bed=fit, rear_sensor=dict(face=list(RS_FACE), tilt=RS_TILT),
                   deck_rear_Y=DECK_REAR_Y), open(OUT + "shots.json", "w"), indent=1)
    doc.saveAs(OUT + "Gladiator_V3_Experimental_Sponsons_r4.FCStd")
    P("saved")
except Exception:
    P(traceback.format_exc())
finally:
    log.close()
    os._exit(0)
