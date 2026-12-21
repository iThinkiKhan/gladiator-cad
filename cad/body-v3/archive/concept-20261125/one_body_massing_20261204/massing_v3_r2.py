# Gladiator V3 ONE-BODY MASSING STUDY r2 (2026-12-04, Claude). r2 (Jim): no battery hatch - the whole top lifts off for the
# cells; no big rear pod - speaker/amp/fuse hang under the deck in the dead bay behind the battery (grille in the frame's
# rear wall), rear ultrasonic on a slim stalk, switch box on the frame's rear face.
# Concept blocks only: no detail, not for print.
# Jim: design the rails + deck, driver mounts + a half/third deck, sensor pods and hub mounts as ONE body, then split it
# into printable pieces with mating joints. Shell ignored for now. Mast keyed in the body. Wiring planned from the ground
# up; S3 + power board stay put but get clear wiring/maintenance access; drivers keep venting; battery cells come out
# without taking anything else apart.
# Opens Gladiator_V3_Experimental.FCStd read-only, hides the printed v2/v3 parts it replaces, adds massing blocks,
# checks clashes + bed fit, renders. Run: xvfb-run -a -s "-screen 0 2200x1600x24" freecad massing_v3.py
import FreeCAD as App, FreeCADGui as Gui, Part, os, sys, json, math, traceback
V = App.Vector
HERE = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/concept-20261125/"
RED = "/home/buralien/projects/gladiator-cad/electronics/redesign-20261130-charging/"
OUT = HERE + "one_body_massing_20261204_r2/"
os.makedirs(OUT, exist_ok=True)
log = open(OUT + "massing.log", "w")


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    log.write(s + "\n")
    log.flush()


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, h, p, d=(0, 0, 1)):
    return Part.makeCylinder(r, h, V(*p), V(*d))


def prism_xz(pts, y0, y1):
    w = Part.makePolygon([V(x, y0, z) for x, z in pts] + [V(pts[0][0], y0, pts[0][1])])
    return Part.Face(w).extrude(V(0, y1 - y0, 0))


try:
    sys.path.insert(0, RED + "runtime/GladiatorHarness")
    try:
        import gladiator_harness  # noqa: F401
    except Exception as e:
        P("harness import skipped:", e)
    Gui.getMainWindow().resize(2100, 1500)
    doc = App.openDocument(HERE + "Gladiator_V3_Experimental.FCStd")
    App.setActiveDocument(doc.Name)
    Gui.setActiveDocument(doc.Name)
    gdoc = Gui.getDocument(doc.Name)

    # ---- hide what the one body replaces (printed v2/v3 parts, relocated boards, old concept blocks) ----
    HIDE = ("Ref_ArchRail", "Ref_UpperDeck", "Rear_Hood", "Front_Left", "Front_Right", "Lens_Plate", "Tablet_",
            "Letters_", "Scutum_", "Aquila_", "Hood_", "Ref_MastBase", "Ref_PowerBoardTray", "Ref_BaseLeft",
            "Ref_BaseRight", "Breadboard", "Ref_S3Board", "Ref_BoardReference", "Ref_INA226", "Ref_INA_Mount", "Mount_")
    conc = doc.getObject("BodyV3_Concept")
    concept_names = {o.Name for o in (conc.Group if conc else [])}
    KEEP_CONCEPT = ("Cassette_", "Motor_", "Keepout_")
    for o in doc.Objects:
        try:
            vo = o.ViewObject
        except Exception:
            continue
        if vo is None:
            continue
        if o.Name in concept_names and not o.Name.startswith(KEEP_CONCEPT):
            vo.Visibility = False
        if o.Name.startswith(HIDE) or o.Label.startswith(HIDE):
            vo.Visibility = False
        if (o.Name.startswith("Component_") or o.Label.startswith("Component_")) and "BT1" not in o.Label:
            vo.Visibility = False

    fixed = []   # visible solids we must clear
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
        fixed.append((o, s))
    P("fixed visible solids:", len(fixed))
    P("kept:", sorted(o.Name for o, s in fixed))
    G = {o.Name: s for o, s in fixed}
    mast = G["Mast_Tube_v2"]
    neck = G["Neck_Main"]

    def hits(shape, ignore=()):
        out = []
        b = shape.BoundBox
        for o, s in fixed:
            if o.Name.startswith(ignore) or not b.intersect(s.BoundBox):
                continue
            try:
                v = shape.common(s).Volume
            except Exception:
                v = -1
            if v > 0.5 or v < 0:
                out.append((o.Name, round(v, 1)))
        return out

    S = doc.addObject("App::Part", "OneBody_Massing")
    S.Label = "V3 ONE-BODY MASSING 2026-12-04 (concept blocks, not for print)"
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

    # ================= PIECES (one body, split into prints) =================
    # 1. FRAME: two arches (legs at the ends, beam over the battery) + front cross member with the LOW MAST SOCKET
    #    (replaces the printed mast base) + rear cross member. Bolts to the chassis at the rail-foot M3 hard points.
    archL = box(2, 0, 2, 9, 21, 54.5).fuse([box(2, 97, 2, 9, 140, 54.5), box(2, 0, 24, 9, 140, 54.5)])
    archR = archL.copy()
    archR.translate(V(68, 0, 0))
    front_x = box(9, 97, 38, 70, 140, 48)                      # front cross member ABOVE the mast's low wire window (Z24-36)
    sock_lo = box(16, 99, 2, 63, 127, 22).cut(cyl(10.3, 40, (39.5, 113, 0)))
    rear_x = box(9, 0, 24, 70, 8, 54.5).cut(box(16, -1, 28, 47, 9, 52))   # rear wall with the speaker grille opening
    frame = archL.fuse([archR, front_x, sock_lo, rear_x]).cut(cyl(10.3, 60, (39.5, 113, 0))).removeSplitter()
    add("P1_Frame", frame, (0.93, 0.55, 0.13))

    # 2. MAIN DECK: wide (wings over the tracks carry the boards), Z54.5-58.5, with the battery HATCH cut out of the
    #    middle. Front centre keeps the mast opening.
    deck = box(-3, -6, 54.5, 82, 140, 58.5).fuse([box(-48, -6, 54.5, -3, 83, 58.5), box(82, -6, 54.5, 127, 83, 58.5)])
    deck = deck.fuse([box(29, -20, 54.5, 50, -6, 58.5)])      # rear tongue for the sensor stalk
    deck = deck.cut(cyl(10.3, 10, (39.5, 113, 50)))           # NO hatch (Jim): the whole top lifts off for the cells
    add("P2_Main_Deck", deck, (0.16, 0.54, 0.65))

    # 4. DRIVER CRADLES: the proven v5 wedge + base geometry, absorbed, extended up into PILLARS at each board end
    #    that carry the half deck (no load through standoffs or boards). Boards + fins keep their open-air position.
    cr = []
    for nm in ("Ref_DrvV5_Base_L", "Ref_DrvV5_Wedge_L", "Ref_DrvV5_Base_R", "Ref_DrvV5_Wedge_R"):
        o = doc.getObject(nm)
        s = o.Shape.copy()
        s.Placement = o.getGlobalPlacement()
        o.ViewObject.Visibility = False
        cr.append(s)
    pillars = [box(-6, 83, 58.5, 4, 89, 114), box(-6, 140.5, 58.5, 4, 146.5, 114),
               box(75, 83, 58.5, 85, 89, 114), box(75, 140.5, 58.5, 85, 146.5, 114)]
    cradles = cr[0].fuse(cr[1:] + pillars).removeSplitter()
    add("P4_Driver_Cradles_with_pillars", cradles, (0.60, 0.45, 0.80))

    # 5. HALF DECK (front, Z114-118): sits on the four pillars, HIGH MAST LOCK = cut round the neck column + its lug
    #    (anti-twist key), carries the front ultrasonic + the sensor hub (C6 radio high, IMU on the mast line).
    #    Split front/rear through the mast so it can go on with the head in place.
    hd = box(-8, 83, 114, 87, 150, 118).cut(box(-60, 98.3, 113, -4.0, 131.3, 119)).cut(box(83.0, 98.3, 113, 140, 131.3, 119))
    hd = hd.cut(neck).cut(mast)
    hd_front = hd.common(box(-100, 113, 100, 200, 300, 130))
    hd_rear = hd.common(box(-100, 0, 100, 200, 113, 130))
    add("P5a_Half_Deck_front", hd_front, (0.20, 0.70, 0.45))
    add("P5b_Half_Deck_rear", hd_rear, (0.35, 0.80, 0.55))

    # 6. REAR TOWER (rear pod, integrated): on the rear cross member + deck, rear ultrasonic HIGH to mirror the front,
    #    speaker/amp/fuse inside, switch enclosure on its right face (kept from v2).
    stalk = box(33, -20, 58.5, 46, -10, 114).fuse([box(17, -37, 114, 62, -10, 118)])   # slim post + arm, out of the beam
    add("P6_Rear_Sensor_Stalk", stalk, (0.55, 0.40, 0.85))

    # ================= ELECTRONICS ENVELOPES (placed, not designed) =================
    E = []

    def env(name, shape, col):
        E.append(name)
        add(name, shape, col, group="elec")

    env("E_S3_on_left_wing", box(-47, 4, 58.5, -2, 74, 86), (0.15, 0.15, 0.17))          # 45 x 70, ~28 tall
    env("E_PowerBoard_on_right_wing", box(84, 4, 58.5, 124, 64, 78), (0.10, 0.40, 0.20))  # 40 x 60
    env("E_INA226_by_power_board", box(88, 67, 58.5, 121, 79, 80.5), (0.10, 0.25, 0.60))
    env("E_Hub_37x60_on_deck_centre", box(21, 15, 58.5, 58, 75, 68), (0.93, 0.55, 0.13))   # full size, IMU near the CG
    env("E_Speaker_rear_bay", box(16, 8.5, 26, 47, 17.5, 54), (0.30, 0.20, 0.60))          # fires through the rear grille
    env("E_Amp_rear_bay", box(49, 9, 30, 63, 17, 50), (0.10, 0.45, 0.25))
    env("E_Fuse_rear_bay", box(18, 18, 22.5, 53, 27, 32.5), (0.12, 0.12, 0.12))
    env("E_Switch_enclosure_v2_on_frame_rear", box(56, -13, 28, 70, 0, 46), (0.80, 0.10, 0.10))
    env("E_Liftoff_strip_under_deck", box(57, 52, 40, 70, 93, 54), (0.85, 0.20, 0.60))

    # ultrasonics: front on the half deck (4 Dec position), rear on the tower top, mirrored
    FLOOR, HALF = -36.0, 15.0
    need = {"Need_Front_L": box(-50, 164, FLOOR, 0, 194, FLOOR + 1), "Need_Front_R": box(79, 164, FLOOR, 129, 194, FLOOR + 1),
            "Need_Rear_L": box(-50, -54, FLOOR, 0, -24, FLOOR + 1), "Need_Rear_R": box(79, -54, FLOOR, 129, -24, FLOOR + 1)}
    COVER = {}
    for tag, face, tilt in (("Front", V(39.5, 152.0, 120.0), 12), ("Rear", V(39.5, -40.0, 120.0), -4)):
        rot = App.Rotation(V(1, 0, 0), tilt)
        c = face + rot.multVec(V(0, 0, 12))
        pl = App.Placement(c, rot)
        pcb = box(-22.5, -10, 0, 22.5, 10, 1.6)
        pcb.Placement = pl
        cans = Part.makeCompound([cyl(8, 12, (-13, 0, -12)), cyl(8, 12, (13, 0, -12))])
        cans.Placement = pl
        axis = rot.multVec(V(0, 0, -1))
        cone = Part.makeCone(0, 600 * math.tan(math.radians(HALF)), 600, face, axis)
        beam = cone.common(box(-300, -300, FLOOR, 400, 600, 300))
        foot = cone.common(box(-300, -300, FLOOR, 400, 600, FLOOR + 1))
        env(f"E_Ultrasonic_{tag}", pcb.fuse(cans), (0.10, 0.30, 0.65))
        add(f"Beam_{tag}", beam, (0.20, 0.75, 0.90), tr=80, group="beam")
        add(f"Beam_{tag}_spot", foot, (0.05, 0.45, 0.85), group="beam")
        COVER[tag] = {k: round(foot.common(v).Volume / v.Volume * 100, 1) for k, v in need.items() if tag in k}
        COVER[tag + "_beam_hits"] = hits(beam)
        COVER[tag + "_beam_hits_new_parts"] = [(n["o"].Name, round(beam.common(n["s"]).Volume, 1)) for n in new
            if n["group"] in ("piece", "elec") and not n["o"].Name.startswith("E_Ultrasonic")
            and n["s"].BoundBox.intersect(beam.BoundBox) and beam.common(n["s"]).Volume > 0.5]
    for k, v in need.items():
        add(k, v, (0.90, 0.20, 0.20), tr=35, group="need")
    P("ultrasonic coverage:", json.dumps(COVER))

    # ================= WIRE SPINE (planned first, Jim) =================
    # two gutters along the hatch edges on the deck + a front cross duct behind the mast that drops to the mast's low
    # wire window (Z24-36, front face); a power riser from under the chassis at the rear left; a short rear duct.
    sp = [box(4, -2, 58.5, 10, 83, 64), box(69, -2, 58.5, 75, 83, 64),     # side gutters (open-top troughs)
          box(4, 83, 58.5, 75, 89, 64),                                     # cross duct behind the driver cradles
          box(36, 89, 24, 43, 103, 64),                                     # drop behind the mast to its window band
          box(4, -6, 58.5, 75, -2, 64),                                     # rear duct (tower, switch, INA)
          box(2, 8, 2, 9, 16, 54.5)]                                        # power riser (BMS/XT30 up, rear left)
    add("W_Wire_spine", Part.makeCompound(sp), (0.98, 0.85, 0.20), tr=40, group="wire")

    doc.recompute()

    # ================= CHECKS =================
    rep = {}
    for n in new:
        if n["group"] in ("beam", "need", "wire"):
            continue
        ign = ("Ref_ChassisDeck",)
        if n["o"].Name.startswith("P4_"):
            ign = ("Ref_DrvV5_Board",)
        h = hits(n["s"], ign)
        rep[n["o"].Name] = h
        P("clash", n["o"].Name, h if h else "clear")
    # pieces vs each other (should only touch)
    pcs = [n for n in new if n["o"].Name.startswith("P")]
    for i in range(len(pcs)):
        for j in range(i + 1, len(pcs)):
            a, b = pcs[i], pcs[j]
            if a["s"].BoundBox.intersect(b["s"].BoundBox):
                v = a["s"].common(b["s"]).Volume
                if v > 0.5:
                    P("pieces overlap", a["o"].Name, b["o"].Name, round(v, 1))
    BED = sorted((250, 220, 220))
    fit = {}
    for n in pcs:
        b = n["s"].BoundBox
        dims = sorted((round(b.XLength, 1), round(b.YLength, 1), round(b.ZLength, 1)))
        fit[n["o"].Name] = dict(dims=dims, fits_220x220x250=all(d <= m for d, m in zip(dims, BED)))
        P("bed", n["o"].Name, fit[n["o"].Name])

    # ================= RENDERS =================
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
        if focus is not None:
            c = view.getCameraNode()
            c.position.setValue(focus[0] - d.x * 900, focus[1] - d.y * 900, focus[2] - d.z * 900)
            c.focalDistance.setValue(900)
            c.height.setValue(height)
        Gui.updateGui()

    PTS = {"frame": V(5.5, 60, 40), "deck": V(-40, 78, 58.5), "cradle": V(85, 143, 100),
           "half": V(-4, 140, 118), "stalk": V(46, -15, 95), "grille": V(16, 0, 40), "lift": V(70, 72, 47), "amp": V(63, 13, 45), "s3": V(-24, 40, 86), "pwr": V(104, 34, 78),
           "ina": V(104, 73, 80.5), "hub": V(58, 45, 68), "spk": V(31, 8.5, 40), "sw": V(70, -6, 46), "spare": V(70, 100, 118),
           "usF": V(39.5, 156, 128), "usR": V(39.5, -44, 128), "spine": V(72, 50, 64), "duct": V(60, 86, 64),
           "riser": V(5.5, 12, 30), "socklo": V(60, 113, 12), "spotF": V(39.5, 190, FLOOR), "spotR": V(39.5, -75, FLOOR),
           "needF": V(104, 179, FLOOR), "needR": V(104, -39, FLOOR), "neck": V(54.5, 113, 118), "drv": V(-20, 115, 95)}
    shots = {}

    def shot(name, dirv, focus=None, height=None, hide=()):
        changed = []
        for o, s in fixed:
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

    head = lambda b: b.ZMin > 130
    shot("m_front_right", (-1, -1.15, -0.75), hide=(head,))
    shot("m_rear_left", (1, 1.15, -0.75), hide=(head,))
    shot("m_top", (0, 0, -1), hide=(lambda b: b.ZMin > 125,))
    shot("m_side", (-1, 0, -0.02), hide=(head, lambda b: b.XMin > 60))
    shot("m_rear_low", (0.55, 1, -0.3), hide=(head,))
    json.dump(dict(shots=shots, coverage=COVER, clashes=rep, bed=fit), open(OUT + "shots.json", "w"), indent=1)
    doc.saveAs(OUT + "OneBody_Massing.FCStd")
    P("saved")
except Exception:
    P(traceback.format_exc())
finally:
    log.close()
    os._exit(0)
