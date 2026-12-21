# Gladiator V3 experimental - r5 (2026-12-11, Claude). Concept massing, not for print.
# Jim 2026-12-11, verbatim:
#  "Im thinking it makes more sense to build out over the tracks for extra space, like a typical tank does"
#  "I think the motor mounts would move out too. We are better off with two sensors each side, and maybe not ultrasonics"
#   (answered: motor mounts = the BTS7960 driver-board cradles; sensor = VL53L1X ToF)
#  "drop the third deck too, we have plenty of space now"
#  Mast twist lock, after the third deck went: "Low socket only"
#  "it can be inserted before the sides are mounted. im thinking the sides will be supported by hard points in the deck
#   and on the rails.I am thinking I can actually reach it with current rail geometry"
# Opens MASTER MODEL/Experimental/Gladiator_Experimental.FCStd READ-ONLY; saves here.
# Run: xvfb-run -a -s "-screen 0 2200x1600x24" freecad build_r5.py
import FreeCAD as App, FreeCADGui as Gui, Part, os, json, math, traceback
V = App.Vector
SRC = "/home/buralien/projects/gladiator-cad/MASTER MODEL/Experimental/Gladiator_Experimental.FCStd"
OUT = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/r5-drivers-out-tof-20261211/"
os.makedirs(OUT, exist_ok=True)
log = open(OUT + "build.log", "w")
FLOOR = -36.0
MAST = (39.5, 113.0)
HULL_Y = (-6.0, 146.5)          # hull top / sponson body
NOSE_Y = (-24.0, 164.0)         # sponson fender noses (sensor faces); track stadium ends at -27 / 167
FEND = 14.0                     # fender floor, 7 mm over the track top
TOF_Z, TOF_HALF = 40.0, 13.5    # VL53L1X face height; half FoV (27 deg full)
TOF_NEAR = {"rear": -30.0, "front": 170.0}   # near beam edge: 25 mm beyond each end wheel's floor contact
TRACK_CX = {"L": -25.0, "R": 104.0}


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

    HIDE = ("P1_Frame", "P2_Main_Deck", "P4_Driver_Cradles_with_pillars", "P5a_Half_Deck_front", "P5b_Half_Deck_rear",
            "P6_Rear_Sensor_Stalk", "E_S3_on_left_wing", "E_Hub_37x60_on_deck_centre", "E_Ultrasonic_Front",
            "E_Ultrasonic_Rear", "Beam_Front", "Beam_Front_spot", "Beam_Rear", "Beam_Rear_spot", "Need_Rear_L001",
            "Need_Rear_R001", "W_Wire_spine", "Component_U3", "Component_U4", "Ref_DrvV5_Fins_L", "Ref_DrvV5_Fins_R",
            "Ref_DrvV5_Board_L", "Ref_DrvV5_Board_R")
    for o in doc.Objects:
        if o.Name in HIDE or o.Name.startswith(("Ref_DrvV5_", "Harness_")):
            try:
                o.ViewObject.Visibility = False
                for c in getattr(o, "OutList", []):
                    if c.Name.startswith(("Ref_DrvV5", "BTS", "Component_U3", "Component_U4")):
                        c.ViewObject.Visibility = False
            except Exception:
                pass
    # driver-board reference children may live under U3/U4 groups: hide everything inside them
    for gname in ("Component_U3", "Component_U4"):
        grp = doc.getObject(gname)
        if grp:
            for c in grp.OutListRecursive:
                try:
                    c.ViewObject.Visibility = False
                except Exception:
                    pass

    fixed = []
    for o in doc.Objects:
        if not o.isDerivedFrom("Part::Feature"):
            continue
        try:
            if not o.ViewObject.Visibility or o.Shape.isNull() or o.Shape.Volume < 0.5:
                continue
            s = o.Shape.copy()
            s.Placement = o.getGlobalPlacement()
            if s.BoundBox.XLength > 1e4:
                continue
            fixed.append((o, s))
        except Exception:
            continue
    P("visible solids kept:", len(fixed))

    S = doc.addObject("App::Part", "R5")
    S.Label = "V3 r5 2026-12-11: hull + sponsons, drivers out, 4x VL53L1X, no third deck (concept)"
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

    # ---- S3 at its V2 spot + hub beside it (as r3/r4) ----
    o_s3 = doc.getObject("Ref_S3Board")
    s3 = o_s3.Shape.copy()
    s3.Placement = o_s3.getGlobalPlacement()
    b = s3.BoundBox
    s3.translate(V(-2.4 - b.XMin, 3.0 - b.YMin, 64.5 - b.ZMin))
    add("E_S3_V2_spot", s3, (0.15, 0.15, 0.17), group="elec")
    add("E_S3_standoffs", Part.makeCompound([cyl(2.5, 6, (x, y, 58.5)) for x in (1.6, 41.5) for y in (7, 73)]), (0.75, 0.65, 0.2), group="elec")
    for n in ("Hub_Board_37x60", "Hub_XIAO_C6", "Hub_BNO08x", "Hub_JST_XH_row", "Hub_Caps"):
        o = doc.getObject(n)
        if o:
            o.ViewObject.Visibility = True
            s = o.Shape.copy()
            s.Placement = o.getGlobalPlacement()
            fixed.append((o, s))

    # ---- HULL TOP: plain full-width rectangle (nothing to cut round now), mast hole ----
    hull = box(-50, HULL_Y[0], 54.5, 129, HULL_Y[1], 58.5).cut(cyl(10.3, 10, (MAST[0], MAST[1], 50))).removeSplitter()
    add("P2_Hull_Top_r5", hull, (0.16, 0.54, 0.65))

    # ---- SPONSONS with fender noses; VL53L1X pocket in each nose end ----
    tof_parts, tof_beams, tof_info, nose_cuts = [], {}, {}, []
    for side, cx in TRACK_CX.items():
        for end in ("rear", "front"):
            fwd = end == "front"
            yf = (NOSE_Y[1] - 3.0) if fwd else (NOSE_Y[0] + 3.0)   # face 3 mm inside the nose end, behind a window
            h = TOF_Z - FLOOR
            tilt = math.degrees(math.atan(abs(TOF_NEAR[end] - yf) / h)) + TOF_HALF
            s = 1 if fwd else -1
            ax = V(0, s * math.sin(math.radians(tilt)), -math.cos(math.radians(tilt)))
            face = V(cx, yf, TOF_Z)
            rot = App.Rotation(V(0, 0, -1), ax)
            pl = App.Placement(face, rot)
            brd = box(-12.5, -6.5, 0.0, 12.5, 6.5, 1.6)          # VL53L1X breakout ~25 x 13 (module TBD)
            chip = box(-2.5, -1.5, -1.0, 2.5, 1.5, 0.0)          # sensor window side faces the floor
            hdr = box(-6, -2.0, 1.6, 6, 2.0, 6.0)                # right-angle header + plug, low behind the board
            t = brd.fuse([chip, hdr])
            t.Placement = pl
            # offset the board 2 mm back inside the nose so the face sits in the end wall window
            tof_parts.append(t)
            pocket = box(-15, -9, -3, 15, 9, 7.5)
            pocket.Placement = pl
            win = Part.makeCone(5.5, 5.5 + 32 * math.tan(math.radians(TOF_HALF + 2)), 32, V(0, 0, 0), V(0, 0, -1))
            win.Placement = pl
            nose_cuts += [pocket, win]
            cone = Part.makeCone(0, 400 * math.tan(math.radians(TOF_HALF)), 400, face, ax)
            beam = cone.common(box(-300, -300, FLOOR, 400, 600, 300))
            foot = cone.common(box(-300, -300, FLOOR, 400, 600, FLOOR + 1))
            key = f"{side}_{end}"
            tof_beams[key] = (beam, foot)
            fb = foot.BoundBox
            tof_info[key] = dict(face=[cx, yf, TOF_Z], tilt=round(tilt, 1), spot_Y=[round(fb.YMin, 1), round(fb.YMax, 1)],
                                 spot_X=[round(fb.XMin, 1), round(fb.XMax, 1)])

    def sponson(x0, x1):
        outer = box(x0, NOSE_Y[0], FEND, x1, NOSE_Y[1], 54.5)
        # tank-style sloped nose tops: chamfer the top of each nose down to Z 44 at the end face
        for yA, yB in ((NOSE_Y[0], HULL_Y[0]), (HULL_Y[1], NOSE_Y[1])):
            yend = yA if yA == NOSE_Y[0] else yB
            ystart = yB if yA == NOSE_Y[0] else yA
            w = Part.makePolygon([V(x0 - 1, ystart, 54.6), V(x0 - 1, yend, 54.6), V(x0 - 1, yend, 46.0), V(x0 - 1, ystart, 54.6)])
            outer = outer.cut(Part.Face(w).extrude(V(x1 - x0 + 2, 0, 0)))
        # cavity: open-topped under the hull top (the hull top is the lid); the noses stay closed (cavity stops at
        # Z 43.6, 2.4 under the lowest point of the sloped nose top)
        cav = box(x0 + 2.4, HULL_Y[0], FEND + 2.4, x1 - 2.4, HULL_Y[1], 54.6).fuse([
            box(x0 + 2.4, NOSE_Y[0] + 2.4, FEND + 2.4, x1 - 2.4, HULL_Y[0] + 0.1, 43.6),
            box(x0 + 2.4, HULL_Y[1] - 0.1, FEND + 2.4, x1 - 2.4, NOSE_Y[1] - 2.4, 43.6)])
        sh = outer.cut(cav)
        for c in nose_cuts:
            if c.BoundBox.intersect(sh.BoundBox):
                sh = sh.cut(c)
        return sh.removeSplitter()

    spL, spR = sponson(-50, 0), sponson(79, 129)
    add("P8_Sponson_L", spL, (0.45, 0.55, 0.35))
    add("P8_Sponson_R", spR, (0.45, 0.55, 0.35))
    bays = {}
    for nm, (x0, x1) in (("L", (-50, 0)), ("R", (79, 129))):
        cav = box(x0 + 2.4, HULL_Y[0], FEND + 2.4, x1 - 2.4, HULL_Y[1], 54.5)
        bays[nm] = round(cav.Volume / 1000, 1)
    P("sponson bay (under the hull top) cm3", bays)
    add("E_VL53L1X_x4", Part.makeCompound(tof_parts), (0.55, 0.15, 0.55), group="elec")
    for k, (beam, foot) in tof_beams.items():
        add(f"Beam_ToF_{k}", beam, (0.95, 0.55, 0.20), tr=75, group="beam")
        add(f"Spot_ToF_{k}", foot, (0.90, 0.40, 0.05), group="beam")

    # ---- BTS7960 drivers out over the tracks, flat, fins UP in open air (measured: board 49.5 x 51, heatsink 28 on
    #      the rear face, components 13 on the front). Mount bears on the rear face only (Jim 2026-09-20): a bridge
    #      whose two 8.5 arms sit on the 9.5 strips beside the heatsink; the board hangs under it, components down,
    #      screw terminals toward the hull centre. Open sides for air. ----
    drv_env, bridges = [], []
    for side, (x0, x1) in (("L", (-49.5, 0.0)), ("R", (79.0, 128.5))):
        y0, y1 = 92.0, 143.0                        # 51 along Y, centred where the old drivers were
        pcb_z = 58.5 + 16.0                         # 13 of components + 3 clearance under the board
        pcb = box(x0, y0, pcb_z, x1, y1, pcb_z + 1.6)
        comp = box(x0 + 2, y0 + 2, pcb_z - 13, x1 - 2, y1 - 2, pcb_z)
        hs = box(x0, y0 + 9.5, pcb_z + 1.6, x1, y1 - 9.5, pcb_z + 1.6 + 28)   # 32 across the 51 axis
        drv_env.append(pcb.fuse([comp, hs]))
        arms = box(x0 - 0.5, y0 + 0.5, pcb_z + 1.6, x1 + 0.5, y0 + 9.0, pcb_z + 4.6).fuse(
            [box(x0 - 0.5, y1 - 9.0, pcb_z + 1.6, x1 + 0.5, y1 - 0.5, pcb_z + 4.6)])
        legs = box(x0 - 0.5, y0 - 3, 58.5, x1 + 0.5, y0, pcb_z + 4.6).fuse(
            [box(x0 - 0.5, y1, 58.5, x1 + 0.5, y1 + 3, pcb_z + 4.6)])
        arms = arms.fuse([box(x0 - 0.5, y0 - 3, pcb_z + 1.6, x1 + 0.5, y0 + 0.5, pcb_z + 4.6),
                          box(x0 - 0.5, y1 - 0.5, pcb_z + 1.6, x1 + 0.5, y1 + 3, pcb_z + 4.6)])
        bridges.append(arms.fuse(legs).removeSplitter())
    add("E_BTS7960_x2_fins_up", Part.makeCompound(drv_env), (0.80, 0.80, 0.85), group="elec")
    add("P9_Driver_Bridges", Part.makeCompound(bridges), (0.60, 0.45, 0.80))

    # ---- FRAME r5 + MAST CROSS-BOLT (Jim: "Low socket only"; the bolt goes in before the sides are mounted, reached
    #      through the rails). M3 through the low socket and the mast's existing 3.6 cross-hole (X axis, Y113, Z13):
    #      head counterbore on the left of the socket, nut pocket on the right, and 8 mm tool holes through both frame
    #      legs on the bolt line (the current V2 rails already leave this line open - checked: 12 mm3 graze each). ----
    _, frame0 = g("P1_Frame")
    BZ, BY = 13.0, 113.0
    tool = Part.makeCylinder(4.0, 100, V(-20, BY, BZ), V(1, 0, 0)).common(box(-20, 0, 0, 16, 200, 60)).fuse(
        Part.makeCylinder(4.0, 100, V(63, BY, BZ), V(1, 0, 0)).common(box(63, 0, 0, 100, 200, 60)))
    bore = Part.makeCylinder(1.7, 60, V(10, BY, BZ), V(1, 0, 0))
    cbore = Part.makeCylinder(3.3, 12, V(15, BY, BZ), V(1, 0, 0))               # M3 head pocket, X15-27
    nutp = Part.makeCylinder(3.4, 12, V(52, BY, BZ), V(1, 0, 0))                # M3 nut / socket-wrench pocket, X52-64
    frame = frame0.cut(tool).cut(bore).cut(cbore).cut(nutp).removeSplitter()
    add("P1_Frame_r5_bolt_access", frame, (0.93, 0.55, 0.13))
    boltp = Part.makeCylinder(1.5, 25, V(27, BY, BZ), V(1, 0, 0)).fuse(Part.makeCylinder(2.75, 3, V(24, BY, BZ), V(1, 0, 0)))
    nut = Part.makeCylinder(3.1, 2.4, V(52, BY, BZ), V(1, 0, 0))
    add("E_Mast_crossbolt_M3x25", boltp.fuse(nut), (0.85, 0.15, 0.15), group="screw")
    _, tube = g("Mast_Tube_v2")
    P("cross-bolt: tool line left/right clear of frame:", round(tool.common(frame).Volume, 2),
      "| bolt vs tube (0 = passes the existing hole):", round(Part.makeCylinder(1.5, 25, V(27, BY, BZ), V(1, 0, 0)).common(tube).Volume, 2))

    # ---- SPONSON HARD POINTS (Jim: "hard points in the deck and on the rails") ----
    #  deck: 4 bosses per sponson under the hull top (M3 down through the hull top into heat-sets);
    #  rails: 2 tabs per sponson, from the inner wall onto the frame leg's outer face, M3 sideways into heat-sets.
    hp = []
    for side, (x0, x1) in (("L", (-50, 0)), ("R", (79, 129))):
        for yy in (-1.0, 141.5):
            for xx in (x0 + 2.4, x1 - 2.4 - 7):
                hp.append(box(xx, yy - 3.5, 44.5, xx + 7, yy + 3.5, 54.5))
        for yy in (10.5, 128.0):
            if side == "L":
                hp.append(box(-2.4, yy - 5, 28, 2.0, yy + 5, 40))
            else:
                hp.append(box(77.0, yy - 5, 28, 81.4, yy + 5, 40))
    for n in new:
        if n["o"].Name in ("P8_Sponson_L", "P8_Sponson_R"):
            mine = [h for h in hp if (h.BoundBox.XMax < 40) == (n["o"].Name.endswith("L"))]
            n["s"] = n["s"].fuse(mine).removeSplitter()
            n["o"].Shape = n["s"]
    holes = []
    for side, (x0, x1) in (("L", (-50, 0)), ("R", (79, 129))):
        for yy in (-1.0, 141.5):
            for xx in (x0 + 2.4 + 3.5, x1 - 2.4 - 3.5):
                holes.append(cyl(1.7, 6, (xx, yy, 53)))
    hull_h = Part.makeCompound(holes)
    for n in new:
        if n["o"].Name == "P2_Hull_Top_r5":
            n["s"] = n["s"].cut(hull_h)
            n["o"].Shape = n["s"]

    # ---- checks ----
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
    rep = {}
    for n in pieces:
        h = hits(n["s"], ("Ref_ChassisDeck", "Hub_Board", "Component_"))
        for m in pieces:
            if m is n or not n["s"].BoundBox.intersect(m["s"].BoundBox):
                continue
            v = n["s"].common(m["s"]).Volume
            if v > 0.5:
                h.append((m["o"].Name, round(v, 1)))
        rep[n["o"].Name] = h
        P("clash", n["o"].Name, h if h else "clear")
    for k, (beam, foot) in tof_beams.items():
        bh = []
        for o, s in fixed + [(m["o"], m["s"]) for m in pieces]:
            if o.Name.startswith("E_VL53") or not beam.BoundBox.intersect(s.BoundBox):
                continue
            if not o.ViewObject.Visibility:
                continue
            try:
                v = beam.common(s).Volume
            except Exception:
                v = -1
            if v > 0.3 or v < 0:
                bh.append((o.Name, round(v, 1)))
        tof_info[k]["beam_hits"] = bh
        P("tof", k, tof_info[k])
    need = {"rear_L": box(-50, -54, FLOOR, 0, -24, FLOOR + 1), "rear_R": box(79, -54, FLOOR, 129, -24, FLOOR + 1),
            "front_L": box(-50, 164, FLOOR, 0, 194, FLOOR + 1), "front_R": box(79, 164, FLOOR, 129, 194, FLOOR + 1)}
    for k, v in need.items():
        add("Need_" + k, v, (0.90, 0.20, 0.20), tr=35, group="need")
    for k, (beam, foot) in tof_beams.items():
        side, end = k.split("_")
        z = need[f"{end}_{side}"]
        tof_info[k]["zone_cover_pct"] = round(foot.common(z).Volume / z.Volume * 100, 1)
    P("zone cover", {k: v["zone_cover_pct"] for k, v in tof_info.items()})
    BED = sorted((250, 220, 220))
    fit = {}
    for n in new:
        if n["o"].Name.startswith("P"):
            bb = n["s"].BoundBox
            parts = n["s"].Solids if n["o"].Name.startswith("P9") else [n["s"]]
            bb = parts[0].BoundBox
            dims = sorted((round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)))
            fit[n["o"].Name] = dict(dims=dims, fits=all(d <= m for d, m in zip(dims, BED)))
            P("bed", n["o"].Name, fit[n["o"].Name])
    doc.recompute()

    # ---- renders ----
    view = gdoc.activeView()
    vw, vh = view.getSize()

    def cam(dirv):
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

    PTS = {"hull": V(-40, 30, 58.5), "hullR": V(100, 75, 58.5), "spL": V(-50, 60, 35), "spR": V(129, 60, 35),
           "drvL": V(-25, 117, 104), "drvR": V(104, 117, 104), "s3": V(10, 40, 92.8), "pwr": V(124, 34, 78),
           "tofLR": V(-25, -24, 40), "tofRR": V(104, -24, 40), "tofLF": V(-25, 164, 40), "tofRF": V(104, 164, 40),
           "spotLR": V(-25, -45, FLOOR), "spotRF": V(104, 188, FLOOR), "spotLF": V(-25, 188, FLOOR), "spotRR": V(104, -45, FLOOR),
           "mast": V(39.5, 113, 120), "bolt": V(24, 113, 13), "toolL": V(2.0, 113, 13), "toolR": V(77, 113, 13), "hpRail": V(2, 128, 40), "hpDeck": V(-46, 141.5, 54.5), "noseR": V(129, 155, 50), "noseL": V(-50, -15, 50), "bridgeR": V(128.5, 95, 78)}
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
    shot("r5_front_right", (-1, -1.15, -0.75), hide=(head,))
    shot("r5_rear_left", (1, 1.15, -0.6), hide=(head,))
    shot("r5_top", (0, 0, -1), hide=(lambda b: b.ZMin > 125,))
    shot("r5_side", (-1, 0, -0.02), hide=(head, lambda b: b.XMin > 30))
    # close-up of the mast key: hull top, sponsons, drivers, S3 hidden; camera from the front-left, low
    def zoom(name, dirv, focus, height, hide=()):
        changed = []
        for o, s in fixed + [(n["o"], n["s"]) for n in new]:
            if any(f(s.BoundBox) for f in hide) and o.ViewObject.Visibility:
                o.ViewObject.Visibility = False
                changed.append(o)
        cam(dirv)
        dx, dy, dz = dirv
        Ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        c = view.getCameraNode()
        c.position.setValue(focus[0] - dx / Ln * 900, focus[1] - dy / Ln * 900, focus[2] - dz / Ln * 900)
        c.focalDistance.setValue(900)
        c.height.setValue(height)
        Gui.updateGui()
        fn = OUT + name + ".png"
        view.saveImage(fn, vw, vh, "White")
        pts = {k: list(view.getPointOnScreen(p)) for k, p in PTS.items()}
        shots[name] = dict(file=fn, size=[vw, vh], pts=pts)
        for o in changed:
            o.ViewObject.Visibility = True
        P("shot", name)
    above = lambda b: b.ZMin > 54
    trk = lambda b: b.ZMin < -30 and b.ZMax < 10
    zoom("r5_mast_bolt", (1.0, -0.55, -0.3), (20, 113, 18), 95,
         hide=(above, lambda b: b.ZMin >= 54.4, lambda b: b.XLength > 170, lambda b: b.YLength > 180 and b.XLength < 60,
               lambda b: b.ZMin < -30, lambda b: b.YLength > 180 and b.ZLength < 25, lambda b: b.XMax < 0.5 and b.ZMax < 20))
    json.dump(dict(bays_cm3=bays, tof=tof_info, shots=shots, clashes=rep, bed=fit), open(OUT + "shots.json", "w"), indent=1)
    doc.saveAs(OUT + "Gladiator_V3_Experimental_r5.FCStd")
    P("saved")
except Exception:
    P(traceback.format_exc())
finally:
    log.close()
    os._exit(0)
