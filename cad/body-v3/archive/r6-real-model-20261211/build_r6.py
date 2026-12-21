# Gladiator V3 experimental - r6 REAL MODEL (2026-12-11, Claude). Candidate to replace the experimental master.
# Jim 2026-12-11, verbatim:
#  "Im thinking it makes more sense to build out over the tracks for extra space, like a typical tank does"
#  "I think the motor mounts would move out too. We are better off with two sensors each side, and maybe not ultrasonics"
#   (answered: motor mounts = the BTS7960 driver-board cradles; sensor = VL53L1X ToF)
#  "drop the third deck too, we have plenty of space now"
#  Mast twist lock: "Low socket only"
#  "it can be inserted before the sides are mounted. im thinking the sides will be supported by hard points in the deck
#   and on the rails.I am thinking I can actually reach it with current rail geometry"
#  Side tabs: "Bolt into rails"
#  "I like this experimental design better. Lets build it into a real model, and get ready for it take the place of the
#   current experimental master model"
# Opens MASTER MODEL/Experimental/Gladiator_Experimental.FCStd READ-ONLY; saves a candidate copy HERE. Never writes MASTER.
# Run: xvfb-run -a -s "-screen 0 2200x1600x24" freecad build_r6.py
import FreeCAD as App, FreeCADGui as Gui, Part, os, json, math, traceback
V = App.Vector
SRC = "/home/buralien/projects/gladiator-cad/MASTER MODEL/Experimental/Gladiator_Experimental.FCStd"
OUT = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/r6-real-model-20261211/"
os.makedirs(OUT, exist_ok=True)
log = open(OUT + "build.log", "w")
FLOOR = -36.0
MAST = (39.5, 113.0)
HT0, HT1 = 54.5, 58.5           # hull top plate
HULL_Y = (-6.0, 146.5)
NOSE_Y = (-24.0, 164.0)
FEND = 14.0
WALL = 2.4
SPX = {"L": (-50.0, 0.0), "R": (79.0, 129.0)}
TOF_Z, TOF_HALF = 40.0, 13.5
TOF_NEAR = {"rear": -30.0, "front": 170.0}
TRACK_CX = {"L": -25.0, "R": 104.0}
DRV_Y = (88.0, 139.0)           # BTS7960 51 axis along Y (moved 4 back from r5 so the front foot fits on the hull top)
# fasteners (Jim's stock rule: heat-sets on every service joint; M2 bore 2.8 x 4 settled)
M2_HS = (1.4, 4.0)              # M2 heat-set bore radius, depth
M2_CLR, M2_HEAD = 1.2, 2.25     # M2 clearance r, head clearance r
M3_CLR, M3_HEAD = 1.7, 3.3


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    log.write(s + "\n")
    log.flush()


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, h, p, d=(0, 0, 1)):
    return Part.makeCylinder(r, h, V(*p), V(*d))


def fuse(shapes):
    s = shapes[0]
    if len(shapes) > 1:
        s = s.fuse(shapes[1:])
    return s.removeSplitter()


INSERTS = []                    # (part, kind, pos, axis) for the README table


def hs(part, p, axis=(0, 0, -1), kind="M2 heat-set"):
    """heat-set bore; p = mouth centre, axis = direction into the material"""
    INSERTS.append((part, kind, tuple(round(v, 1) for v in p), axis))
    r, d = M2_HS
    return cyl(r, d + 1.0, p, axis)   # 1 mm extra for melt-out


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

    _, frame0 = g("P1_Frame")
    _, tube = g("Mast_Tube_v2")
    o_s3 = doc.getObject("Ref_S3Board")
    s3 = o_s3.Shape.copy()
    s3.Placement = o_s3.getGlobalPlacement()
    _, pwr = g("E_PowerBoard_on_right_wing")

    # ---- DELETE superseded concept parts from this COPY (r2/r3 deck, cradles, half decks, stalk, wing S3, ultrasonics) ----
    DELETE = ["P1_Frame", "P2_Main_Deck", "P4_Driver_Cradles_with_pillars", "P5a_Half_Deck_front", "P5b_Half_Deck_rear",
              "P6_Rear_Sensor_Stalk", "E_S3_on_left_wing", "E_PowerBoard_on_right_wing", "E_Ultrasonic_Front",
              "E_Ultrasonic_Rear", "Beam_Front", "Beam_Front_spot", "Beam_Rear", "Beam_Rear_spot", "Need_Rear_L001",
              "Need_Rear_R001", "W_Wire_spine", "E_Hub_37x60_on_deck_centre"]
    todel = {n for n in DELETE if doc.getObject(n)}
    changed = True
    while changed:
        changed = False
        for n in list(todel):
            for c in doc.getObject(n).OutList:
                if c.Name not in todel and c.InList and all(p.Name in todel for p in c.InList):
                    todel.add(c.Name)
                    changed = True
    for n in sorted(todel, key=lambda n: -len(doc.getObject(n).OutListRecursive)):
        if doc.getObject(n):
            doc.removeObject(n)
    P("deleted from the copy:", len(todel), sorted(todel))
    # hide (keep) the old driver-board placements and the R9 trial wire routes (deck they ran under is gone)
    for o in doc.Objects:
        if o.Name.startswith(("Ref_DrvV5_", "Harness_", "R9_Route", "R9_Jacket", "Component_U3", "Component_U4")):
            try:
                o.ViewObject.Visibility = False
                for c in getattr(o, "OutListRecursive", []):
                    c.ViewObject.Visibility = False
            except Exception:
                pass
    doc.recompute()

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

    BODY = doc.addObject("App::Part", "V3_Body_r6")
    BODY.Label = "V3 body r6 2026-12-11: frame, hull top, sponsons, driver brackets (real model, master candidate)"
    ELEC = doc.addObject("App::Part", "V3_Electronics_r6")
    ELEC.Label = "V3 r6 electronics + fasteners (placeholders where marked)"
    new = []

    def add(name, shape, col, tr=0, group="piece", label=None):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        (BODY if group == "piece" else ELEC).addObject(o)
        if label:
            o.Label = label
        vo = o.ViewObject
        vo.ShapeColor = col
        vo.LineColor = tuple(c * 0.55 for c in col)
        vo.Transparency = tr
        vo.DisplayMode = "Flat Lines"
        new.append(dict(o=o, s=shape, group=group))
        return o

    # =====================================================================================================
    # P1 FRAME (replaces both V2 arch rails + the printed mast base). Start from the agreed one-body frame and add:
    #  - chassis fixings at PROVEN V2 spots: 4 x M3 at the V2 rail-foot holes (into the existing aluminium slots, nut
    #    under), 6 x M2 self-tap at the existing chassis pilots (V2 mast-base x4 + rear x2). Each has a tool bore from above.
    #  - mast cross-bolt (low socket only) + 8 mm tool holes through both legs (r5).
    #  - rail heat-sets for the sponson side tabs ("Bolt into rails"), at the V2 rail shell-hard-point heights.
    #  - hull-top heat-sets on the leg tops and front wall.
    # =====================================================================================================
    fr_add, fr_cut = [], []
    FEET_M3 = [(8.7, 10.0), (10.3, 127.0), (70.3, 10.0), (68.7, 127.0)]
    PILOTS_M2 = [(17.8, 111.0), (17.8, 128.0), (61.2, 111.0), (61.2, 128.0), (15.5, 15.8), (63.5, 15.8)]
    for x, y in FEET_M3:
        fr_add.append(cyl(6.0, 6.0, (x, y, 2.0)))                     # foot pad (no-op where the frame is solid)
        fr_cut += [cyl(M3_CLR, 10, (x, y, -1)), cyl(M3_HEAD + 0.2, 60, (x, y, 8.0))]
    for x, y in PILOTS_M2:
        fr_add.append(cyl(4.5, 5.0, (x, y, 2.0)))
        fr_cut += [cyl(M2_CLR, 10, (x, y, -1)), cyl(M2_HEAD + 0.25, 60, (x, y, 7.0))]
    BZ, BY = 13.0, MAST[1]
    tool = Part.makeCylinder(4.0, 100, V(-20, BY, BZ), V(1, 0, 0)).common(box(-20, 0, 0, 16, 200, 60)).fuse(
        Part.makeCylinder(4.0, 100, V(63, BY, BZ), V(1, 0, 0)).common(box(63, 0, 0, 100, 200, 60)))
    fr_cut += [tool, Part.makeCylinder(M3_CLR, 60, V(10, BY, BZ), V(1, 0, 0)),
               Part.makeCylinder(M3_HEAD, 12, V(15, BY, BZ), V(1, 0, 0)),          # head pocket X15-27
               Part.makeCylinder(3.4, 12, V(52, BY, BZ), V(1, 0, 0))]              # nut / wrench pocket X52-64
    RAIL_HS = [(21.9, 40.0), (58.9, 45.0), (100.0, 40.0)]   # V2 shell hard points RearLow / Middle + one forward
    for y, z in RAIL_HS:
        fr_cut += [hs("P1_Frame", (2.0, y, z), (1, 0, 0), "M2 heat-set (sponson tab)"),
                   hs("P1_Frame", (77.0, y, z), (-1, 0, 0), "M2 heat-set (sponson tab)")]
    FRAME_TOP_HS = [(5.5, 40.0), (5.5, 80.0), (5.5, 134.0), (73.5, 40.0), (73.5, 80.0), (73.5, 134.0)]
    for x, y in FRAME_TOP_HS:
        fr_cut.append(hs("P1_Frame", (x, y, HT0), (0, 0, -1), "M2 heat-set (hull top)"))
    frame = frame0.fuse(fr_add).cut(Part.makeCompound(fr_cut)).removeSplitter()
    # keep pads only where they touch the frame (the fuse can leave floating pads in open interior: drop tiny solids)
    sol = sorted(frame.Solids, key=lambda s: -s.Volume)
    if len(sol) > 1:
        P("frame: extra solids dropped", [round(s.Volume, 1) for s in sol[1:]])
    frame = sol[0]
    add("P1_Frame_V3", frame, (0.93, 0.55, 0.13), label="P1 Frame V3 (rails + mast socket), r6")
    bolt = Part.makeCylinder(1.5, 25, V(27, BY, BZ), V(1, 0, 0)).fuse(Part.makeCylinder(2.75, 3, V(24, BY, BZ), V(1, 0, 0)))
    add("F_Mast_crossbolt_M3x25_nut", bolt.fuse(Part.makeCylinder(3.1, 2.4, V(52, BY, BZ), V(1, 0, 0))), (0.85, 0.15, 0.15),
        group="screw")
    P("cross-bolt: tool line vs frame:", round(tool.common(frame).Volume, 2), "| bolt vs tube:",
      round(Part.makeCylinder(1.5, 25, V(27, BY, BZ), V(1, 0, 0)).common(tube).Volume, 2))

    # =====================================================================================================
    # P8 SPONSONS L/R: printed fender-floor DOWN. Noses solid (sparse infill) so the sloped tops need no support; the
    # VL53L1X sits in a slot in each nose, slid in from the bay; window cone to the floor. Corner columns carry the
    # hull-top heat-sets; 3 tabs on the inner wall bolt into the frame rails (M2 from inside the bay).
    # =====================================================================================================
    tof_parts, tof_beams, tof_info, nose_cuts = [], {}, {}, []
    for side, cx in TRACK_CX.items():
        for end in ("rear", "front"):
            fwd = end == "front"
            yf = (NOSE_Y[1] - 3.0) if fwd else (NOSE_Y[0] + 3.0)
            h = TOF_Z - FLOOR
            tilt = math.degrees(math.atan(abs(TOF_NEAR[end] - yf) / h)) + TOF_HALF
            s = 1 if fwd else -1
            ax = V(0, s * math.sin(math.radians(tilt)), -math.cos(math.radians(tilt)))
            face = V(cx, yf, TOF_Z)
            pl = App.Placement(face, App.Rotation(V(0, 0, -1), ax))
            t = box(-12.5, -6.5, 0.0, 12.5, 6.5, 1.6).fuse([box(-2.5, -1.5, -1.0, 2.5, 1.5, 0.0), box(-6, -2.0, 1.6, 6, 2.0, 6.0)])
            t.Placement = pl
            tof_parts.append(t)
            slot = box(-13.3, -7.3, -1.2, 13.3, 7.3, 7.0)                  # board slot (25 x 13 + 0.8)
            slot.Placement = pl
            # open the slot back into the bay so the board slides in and the cable runs out
            yb0, yb1 = (yf - 2, HULL_Y[1] + 1) if fwd else (HULL_Y[0] - 1, yf + 2)
            chan = box(cx - 13.3, min(yb0, yb1), TOF_Z - 6, cx + 13.3, max(yb0, yb1), TOF_Z + 7)
            win = Part.makeCone(5.5, 5.5 + 32 * math.tan(math.radians(TOF_HALF + 2)), 32, V(0, 0, 0), V(0, 0, -1))
            win.Placement = pl
            nose_cuts += [slot, chan, win]
            cone = Part.makeCone(0, 400 * math.tan(math.radians(TOF_HALF)), 400, face, ax)
            beam = cone.common(box(-300, -300, FLOOR, 400, 600, 300))
            foot = cone.common(box(-300, -300, FLOOR, 400, 600, FLOOR + 1))
            key = f"{side}_{end}"
            tof_beams[key] = (beam, foot)
            fb = foot.BoundBox
            tof_info[key] = dict(face=[cx, yf, TOF_Z], tilt=round(tilt, 1), spot_Y=[round(fb.YMin, 1), round(fb.YMax, 1)])

    SP_DECK_HS = {}
    hull_holes = []

    def sponson(side):
        x0, x1 = SPX[side]
        outer = box(x0, NOSE_Y[0], FEND, x1, NOSE_Y[1], HT0)
        for yA, yB in ((NOSE_Y[0], HULL_Y[0]), (HULL_Y[1], NOSE_Y[1])):
            yend = yA if yA == NOSE_Y[0] else yB
            ystart = yB if yA == NOSE_Y[0] else yA
            w = Part.makePolygon([V(x0 - 1, ystart, HT0 + 0.1), V(x0 - 1, yend, HT0 + 0.1), V(x0 - 1, yend, 46.0),
                                  V(x0 - 1, ystart, HT0 + 0.1)])
            outer = outer.cut(Part.Face(w).extrude(V(x1 - x0 + 2, 0, 0)))
        bay = box(x0 + WALL, HULL_Y[0], FEND + WALL, x1 - WALL, HULL_Y[1], HT0 + 0.1)
        sh = outer.cut(bay)
        # corner columns (floor to rim) carrying hull-top heat-sets; 7 x 7 in each bay corner
        adds, cuts = [], []
        pts = []
        for yy in (HULL_Y[0] + 3.5, HULL_Y[1] - 3.5):
            for xx in (x0 + WALL + 3.5, x1 - WALL - 3.5):
                adds.append(box(xx - 3.5, yy - 3.5, FEND, xx + 3.5, yy + 3.5, HT0))
                pts.append((xx, yy))
        # mid-length pair of columns on the outer wall (hull top is 152 long)
        xo = x0 + WALL + 3.5 if side == "L" else x1 - WALL - 3.5
        adds.append(box(xo - 3.5, 66.5, FEND, xo + 3.5, 73.5, HT0))
        pts.append((xo, 70.0))
        for xx, yy in pts:
            cuts.append(hs(f"P8_Sponson_{side}", (xx, yy, HT0), (0, 0, -1), "M2 heat-set (hull top)"))
            hull_holes.append((xx, yy))
        # rail tabs: inner wall -> frame leg outer face (gap 2 mm), M2 screw from inside the bay
        xi0, xi1 = (x1 - WALL, x1 + 2.0) if side == "L" else (x0 - 2.0, x0 + WALL)
        for y, z in RAIL_HS:
            adds.append(box(xi0, y - 6, z - 6, xi1, y + 6, z + 6))
            # 45 deg gusset under the tab, inside the bay
            gx0, gx1 = (x1 - WALL - 4, x1 - WALL) if side == "L" else (x0 + WALL, x0 + WALL + 4)
            wedge = Part.makePolygon([V(gx0 if side == "L" else gx1, y - 6, z - 6), V(gx1 if side == "L" else gx0, y - 6, z - 6),
                                      V(gx1 if side == "L" else gx0, y - 6, z - 10), V(gx0 if side == "L" else gx1, y - 6, z - 6)])
            adds.append(Part.Face(wedge).extrude(V(0, 12, 0)))
            ax = (1, 0, 0) if side == "L" else (-1, 0, 0)
            xs = x1 - WALL - 6 if side == "L" else x0 + WALL + 6
            cuts.append(cyl(M2_CLR, 14, (xs, y, z), ax))
        sh = sh.fuse(adds).cut(Part.makeCompound(cuts))
        for c in nose_cuts:
            if c.BoundBox.intersect(sh.BoundBox):
                sh = sh.cut(c)
        # ToF / service cable pass from each bay into the frame interior is through the hull top (see hull holes)
        return sh.removeSplitter()

    spL, spR = sponson("L"), sponson("R")
    add("P8_Sponson_L", spL, (0.45, 0.55, 0.35), label="P8 Sponson L (print fender floor down)")
    add("P8_Sponson_R", spR, (0.45, 0.55, 0.35), label="P8 Sponson R (print fender floor down)")
    add("E_VL53L1X_x4_placeholder", Part.makeCompound(tof_parts), (0.55, 0.15, 0.55), group="elec",
        label="VL53L1X x4 - 25 x 13 PLACEHOLDER (module TBD)")
    for k, (beam, foot) in tof_beams.items():
        add(f"Beam_ToF_{k}", beam, (0.95, 0.55, 0.20), tr=75, group="beam")
        add(f"Spot_ToF_{k}", foot, (0.90, 0.40, 0.05), group="beam")

    # =====================================================================================================
    # P9 DRIVER BRACKETS x4 + BTS7960 x2 (fins up, mounted by the rear face only; Jim 2026-09-20).
    # Each bracket: arm on the 9.5 strip beside the heatsink (M3 + nyloc through the board, slotted +-2 for the
    # unmeasured hole pitch), leg down to a foot on the hull top, 2 x M2 into hull-top heat-set bosses.
    # =====================================================================================================
    drv_env, brackets, brk_hs = [], [], []
    pcb_z = HT1 + 16.0
    for side, (x0, x1) in (("L", (-49.5, 0.0)), ("R", (79.0, 128.5))):
        y0, y1 = DRV_Y
        pcb = box(x0, y0, pcb_z, x1, y1, pcb_z + 1.6)
        comp = box(x0 + 2, y0 + 2, pcb_z - 13, x1 - 2, y1 - 2, pcb_z)
        hsk = box(x0, y0 + 9.5, pcb_z + 1.6, x1, y1 - 9.5, pcb_z + 1.6 + 28)
        drv_env.append(pcb.fuse([comp, hsk]))
        for end in (0, 1):
            if end == 0:
                arm = box(x0 - 0.5, y0 - 3, pcb_z + 1.6, x1 + 0.5, y0 + 9.0, pcb_z + 4.6)
                leg = box(x0 - 0.5, y0 - 3, HT1, x1 + 0.5, y0, pcb_z + 4.6)
                foot = box(x0 - 0.5, y0 - 9, HT1, x1 + 0.5, y0, HT1 + 3)
                fy = y0 - 6
                hy = y0 + 4.75
            else:
                arm = box(x0 - 0.5, y1 - 9.0, pcb_z + 1.6, x1 + 0.5, y1 + 3, pcb_z + 4.6)
                leg = box(x0 - 0.5, y1, HT1, x1 + 0.5, y1 + 3, pcb_z + 4.6)
                foot = box(x0 - 0.5, y1, HT1, x1 + 0.5, y1 + 7.0, HT1 + 3)
                fy = HULL_Y[1] - 3.5            # = the sponson corner-column heat-sets: one screw clamps all three
                hy = y1 - 4.75
            b = arm.fuse([leg, foot])
            cuts = []
            for hx in (x0 + 5.0, x1 - 5.0):                               # board holes, slotted along X
                cuts.append(cyl(M3_CLR, 10, (hx - 2, hy, pcb_z), (0, 0, 1)).fuse(
                    [cyl(M3_CLR, 10, (hx + 2, hy, pcb_z), (0, 0, 1)), box(hx - 2, hy - M3_CLR, pcb_z, hx + 2, hy + M3_CLR, pcb_z + 10)]))
            sx0, sx1 = SPX[side]
            for fx in (sx0 + WALL + 3.5, sx1 - WALL - 3.5):
                cuts.append(cyl(M2_CLR, 10, (fx, fy, HT1 - 1)))
                if end == 0:
                    brk_hs.append((fx, fy))
            b = b.cut(Part.makeCompound(cuts)).removeSplitter()
            # open the middle of the leg for air / wires (keep 9 mm posts at each side)
            b = b.cut(box(x0 + 9, (y0 - 4) if end == 0 else (y1 - 1), HT1 + 3, x1 - 9, (y0 + 1) if end == 0 else (y1 + 4), pcb_z - 1))
            brackets.append(b)
    add("E_BTS7960_x2_fins_up", Part.makeCompound(drv_env), (0.80, 0.80, 0.85), group="elec",
        label="BTS7960 x2 envelope (measured 49.5 x 51, heatsink 28, parts 13)")
    add("P9_Driver_Brackets_x4", Part.makeCompound(brackets), (0.60, 0.45, 0.80), label="P9 Driver brackets x4 (print on side)")

    # =====================================================================================================
    # P2 HULL TOP: one 179 x 152.5 x 4 plate. M2 clearance holes to frame + sponson heat-sets; integral bosses with
    # M2 heat-sets for the S3 (V2 insert pattern), driver-bracket feet; wire passages.
    # =====================================================================================================
    ht = box(-50, HULL_Y[0], HT0, 129, HULL_Y[1], HT1)
    adds, cuts = [], [cyl(10.3, 10, (MAST[0], MAST[1], HT0 - 1))]
    for x, y in FRAME_TOP_HS + hull_holes:
        cuts.append(cyl(M2_CLR, 10, (x, y, HT0 - 1)))
    S3_HS = [(1.5, 8.0), (41.6, 8.0), (1.5, 72.1), (41.6, 72.1)]          # V2 upper-deck S3 expander inserts
    for x, y in S3_HS:
        adds.append(cyl(3.2, 6.0, (x, y, HT1)))                            # 6 mm standoff boss, top Z 64.5
        cuts.append(hs("P2_Hull_Top", (x, y, HT1 + 6.0), (0, 0, -1), "M2 heat-set (S3)"))
    for x, y in brk_hs:
        adds.append(cyl(3.5, 6.0, (x, y, HT0 - 6.0)))                      # boss under the plate, in the sponson bay
        cuts.append(hs("P2_Hull_Top", (x, y, HT1), (0, 0, -1), "M2 heat-set (driver bracket)"))
    # wire passages: V2 deck bores (23,44),(56,44); driver feeds by each driver's terminal end; one ToF/service pass
    # over each sponson bay near each end
    cuts += [cyl(6.0, 10, (23.0, 44.0, HT0 - 1)), cyl(6.0, 10, (56.0, 44.0, HT0 - 1)),
             box(12.0, 84.0, HT0 - 1, 24.0, 94.0, HT1 + 1), box(55.0, 84.0, HT0 - 1, 67.0, 94.0, HT1 + 1)]
    for side, (x0, x1) in SPX.items():
        xc = (x1 - WALL - 12) if side == "L" else (x0 + WALL + 12)
        for yy in (8.0, 132.0):
            cuts.append(cyl(5.0, 10, (xc, yy, HT0 - 1)))
    hull = ht.fuse(adds).cut(Part.makeCompound(cuts)).removeSplitter()
    add("P2_Hull_Top", hull, (0.16, 0.54, 0.65), label="P2 Hull top (one print, 179 x 152.5 x 4)")

    # electronics on the hull top
    b = s3.BoundBox
    s3.translate(V(-2.4 - b.XMin, 3.0 - b.YMin, 64.5 - b.ZMin))
    add("E_S3_V2_spot", s3, (0.15, 0.15, 0.17), group="elec", label="S3 (V2 position, on 4 x M2 standoff bosses)")
    add("E_PowerBoard_on_hull_right", pwr, (0.10, 0.45, 0.20), group="elec", label="Power board PLACEHOLDER (holes TBD)")
    for n in ("Hub_Board_37x60", "Hub_XIAO_C6", "Hub_BNO08x", "Hub_JST_XH_row", "Hub_Caps"):
        o = doc.getObject(n)
        if o:
            o.ViewObject.Visibility = True
            s = o.Shape.copy()
            s.Placement = o.getGlobalPlacement()
            fixed.append((o, s))

    # =====================================================================================================
    # CHECKS
    # =====================================================================================================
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

    pieces = [n for n in new if n["group"] in ("piece", "elec", "screw")]
    rep = {}
    for n in pieces:
        h = hits(n["s"], ("Ref_ChassisDeck", "Hub_Board", "Component_", "Mast_Tube") if n["o"].Name.startswith("F_") else
                 ("Ref_ChassisDeck", "Hub_Board", "Component_"))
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
            if o.Name.startswith("E_VL53") or not beam.BoundBox.intersect(s.BoundBox) or not o.ViewObject.Visibility:
                continue
            try:
                v = beam.common(s).Volume
            except Exception:
                v = -1
            if v > 0.3 or v < 0:
                bh.append((o.Name, round(v, 1)))
        tof_info[k]["beam_hits"] = bh
    need = {"rear_L": box(-50, -54, FLOOR, 0, -24, FLOOR + 1), "rear_R": box(79, -54, FLOOR, 129, -24, FLOOR + 1),
            "front_L": box(-50, 164, FLOOR, 0, 194, FLOOR + 1), "front_R": box(79, 164, FLOOR, 129, 194, FLOOR + 1)}
    for k, v in need.items():
        add("Need_" + k, v, (0.90, 0.20, 0.20), tr=35, group="need")
    for k, (beam, foot) in tof_beams.items():
        side, end = k.split("_")
        z = need[f"{end}_{side}"]
        tof_info[k]["zone_cover_pct"] = round(foot.common(z).Volume / z.Volume * 100, 1)
        P("tof", k, tof_info[k])
    # fastener engagement: every heat-set bore must sit in solid material 1 mm all round (shell check)
    eng = []
    partshape = {"P1_Frame": frame, "P8_Sponson_L": spL, "P8_Sponson_R": spR, "P2_Hull_Top": hull}
    for part, kind, p, axis in INSERTS:
        sh = partshape.get(part)
        if sh is None:
            continue
        shell = cyl(M2_HS[0] + 1.0, M2_HS[1], p, axis).cut(cyl(M2_HS[0], M2_HS[1], p, axis))
        frac = shell.common(sh).Volume / shell.Volume
        eng.append((part, kind, p, round(frac * 100)))
        if frac < 0.9:
            P("THIN insert wall", part, kind, p, f"{frac*100:.0f}% solid")
    P("inserts:", len(INSERTS), "thin:", sum(1 for e in eng if e[3] < 90))
    BED = sorted((250, 220, 220))
    fit = {}
    for n in new:
        if n["o"].Name.startswith("P"):
            parts = n["s"].Solids
            for i, so in enumerate(parts):
                bb = so.BoundBox
                dims = sorted((round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)))
                fit[f"{n['o'].Name}[{i}]"] = dict(dims=dims, fits=all(d <= m for d, m in zip(dims, BED)), cm3=round(so.Volume / 1000, 1))
            P("bed", n["o"].Name, [(k, v) for k, v in fit.items() if k.startswith(n["o"].Name)][:2], "solids", len(parts))
    doc.recompute()

    # =====================================================================================================
    # RENDERS
    # =====================================================================================================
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
        if focus:
            c = view.getCameraNode()
            c.position.setValue(focus[0] - d.x * 900, focus[1] - d.y * 900, focus[2] - d.z * 900)
            c.focalDistance.setValue(900)
            c.height.setValue(height)
        Gui.updateGui()

    PTS = {"hull": V(-40, 30, HT1), "hullR": V(100, 75, HT1), "spL": V(-50, 60, 35), "spR": V(129, 60, 35),
           "drvL": V(-25, 113, 104), "drvR": V(104, 113, 104), "s3": V(10, 40, 92.8), "pwr": V(124, 34, 78),
           "tofLR": V(-25, -24, 40), "tofRR": V(104, -24, 40), "tofLF": V(-25, 164, 40), "tofRF": V(104, 164, 40),
           "spotLR": V(-25, -45, FLOOR), "spotRF": V(104, 188, FLOOR), "spotRR": V(104, -45, FLOOR),
           "mast": V(39.5, 113, 120), "frameL": V(2, 40, 30), "frameR": V(77, 40, 30), "tabR": V(79, 58.9, 51),
           "tabL": V(0, 58.9, 51), "railhs": V(77, 58.9, 45), "foot": V(70.3, 10, 8), "pilot": V(63.5, 15.8, 7),
           "toolR": V(77, 113, 13), "tophs": V(73.5, 40, HT0), "brk": V(128.5, 85, HT1 + 3), "brkF": V(128.5, 142, 78),
           "s3boss": V(41.6, 72.1, 64.5), "wire": V(61, 89, HT1), "column": V(126.6, 143, 40), "slot": V(104, 150, 40), "tabRin": V(81.4, 21.9, 46), "colR": V(123.1, 143, HT0), "s3hs": V(1.5, 72.1, HT0)}
    shots = {}

    def shot(name, dirv, hide=(), focus=None, height=None):
        changed = []
        for o, s in fixed + [(n["o"], n["s"]) for n in new]:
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

    head = lambda b: b.ZMin > 135
    isn = lambda *names: (lambda b, _n=names: False)
    shot("r6_front_right", (-1, -1.15, -0.75), hide=(head,))
    shot("r6_rear_left", (1, 1.15, -0.6), hide=(head,))
    shot("r6_top", (0, 0, -1), hide=(lambda b: b.ZMin > 125,))
    shot("r6_side", (-1, 0, -0.02), hide=(head, lambda b: b.XMin > 30))
    # frame + sponson R with the hull top, drivers, S3, hub, power, head removed: shows rail tabs, heat-sets, feet
    hulltop = lambda b: b.XLength > 170 and b.ZMin > HT0 - 7 and b.ZMax < HT1 + 7
    over = lambda b: b.ZMin > HT1 - 0.5
    shot("r6_frame_sponson", (-0.55, 0.75, -1), hide=(head, hulltop, over), focus=(75, 70, 30), height=210)
    shot("r6_frame_alone", (-1, -0.8, -0.7), hide=(head, hulltop, over, lambda b: b.ZMin < -30 and b.ZMax < 10,
                                                   lambda b: b.YLength > 185 and b.ZLength > 30), focus=(40, 70, 25), height=190)
    json.dump(dict(tof=tof_info, shots=shots, clashes=rep, bed=fit, inserts=[list(e) for e in eng],
                   deleted=sorted(todel)), open(OUT + "shots.json", "w"), indent=1)
    doc.saveAs(OUT + "Gladiator_Experimental_r6_candidate.FCStd")
    P("saved")
except Exception:
    P(traceback.format_exc())
finally:
    log.close()
    os._exit(0)
