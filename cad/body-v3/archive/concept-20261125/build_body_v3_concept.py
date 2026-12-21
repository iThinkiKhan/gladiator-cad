# Gladiator V3 experimental model (DRAFT; body v3 concept 2026-11-25, rev 2026-11-30, rev 2026-12-01, Claude).
# Rev 2026-12-04: unified V3 concept - third deck on the driver-board standoffs (neck anti-twist), front ultrasonic on it.
# Run on cad-lab:  xvfb-run -a -s "-screen 0 2200x1600x24" freecad build_body_v3_concept.py
# Opens the PRIMARY assembly rev6 (electronics/redesign-20261130-charging: cassette v2, step 13 neck, camera v4)
# READ-ONLY, adds the concept solids, renders views, saves Gladiator_V3_Experimental.FCStd.
import FreeCAD as App, FreeCADGui as Gui, Part, os, sys, json, math, traceback
V = App.Vector
HERE = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/concept-20261125/"
RED = "/home/buralien/projects/gladiator-cad/electronics/redesign-20261130-charging/"
CAS = "/home/buralien/projects/gladiator-cad/cad/battery-cassette/charge-cassette-v2-20261130/Charge_Cassette_v2.FCStd"
# rev6's own copies of cassette v2 (grey). The coloured copies come from CAS, so these are skipped.
REV6_CASSETTE = ("Charging cassette v2", "BMS envelope", "USB-C charger 39x18")
SPK = "/home/buralien/projects/gladiator-cad/cad/v2/speaker-mount/v1-20261020/Gladiator_Speaker_Rail_Bracket_v1.FCStd"
OUT = HERE + "renders/"
os.makedirs(OUT, exist_ok=True)
log = open(HERE + "concept_build.log", "w")


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    log.write(s + "\n")
    log.flush()


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, h, p, d=(0, 0, 1)):
    return Part.makeCylinder(r, h, V(*p), V(*d))


def tube(pts, r=2.0):
    """Schematic harness: chain of cylinders + spheres through the points."""
    sh = []
    for a, b in zip(pts, pts[1:]):
        a, b = V(*a), V(*b)
        d = b - a
        if d.Length < 0.1:
            continue
        sh.append(Part.makeCylinder(r, d.Length, a, d))
    for p in pts:
        sh.append(Part.makeSphere(r, V(*p)))
    return Part.makeCompound(sh)


try:
    sys.path.insert(0, RED + "runtime/GladiatorHarness")
    try:
        import gladiator_harness  # noqa: F401  (feature-python proxies used by the rev6 file)
    except Exception as e:
        P("harness import skipped:", e)
    mw = Gui.getMainWindow()
    mw.resize(2100, 1500)
    doc = App.openDocument(RED + "Gladiator_Redesign.FCStd")
    App.setActiveDocument(doc.Name)
    Gui.setActiveDocument(doc.Name)
    gdoc = Gui.getDocument(doc.Name)

    # ---------- existing model: classify visible leaf solids ----------
    def desc(o, acc):
        for c in getattr(o, "Group", []) or []:
            if c not in acc:
                acc.add(c)
                desc(c, acc)
        return acc

    wires_grp = [o for o in doc.Objects if o.Label.startswith("03 - Individual parametric conductors")]
    wire_objs = set()
    for g in wires_grp:
        desc(g, wire_objs)
    SHELL = ("Rear_Hood", "Front_Left", "Front_Right", "Lens_Plate", "Tablet_", "Letters_", "Scutum_",
             "Aquila_", "Hood_Speaker_envelope")
    BB = ("Breadboard", "C6_Photo", "IMU_Photo", "BB_")
    leaves = []
    rev6_cassette = []
    for o in doc.Objects:
        if not o.isDerivedFrom("Part::Feature") or o.TypeId == "PartDesign::CoordinateSystem":
            continue
        try:
            vo = o.ViewObject
            if vo is None:
                continue
            if (not o.Visibility or not vo.Visibility) and not o.Label.startswith(SHELL):
                continue
            if o.Shape.isNull() or o.Shape.Volume < 0.5:
                continue
            if o.Label.startswith(REV6_CASSETTE):
                rev6_cassette.append(o)
                continue
        except Exception:
            continue
        gp = o.getGlobalPlacement()
        s = o.Shape.copy()
        s.Placement = gp
        kind = "wire" if o in wire_objs else "shell" if o.Label.startswith(SHELL) else \
            "bb" if any(k in o.Label for k in BB) else "body"
        leaves.append(dict(o=o, s=s, kind=kind, bb=s.BoundBox, col=tuple(vo.ShapeColor[:3])))
    P("visible leaf solids:", len(leaves), {k: sum(1 for l in leaves if l["kind"] == k) for k in
                                           ("body", "shell", "wire", "bb")})
    for l in leaves:
        if l["kind"] == "bb":
            P("  replaced by hub:", l["o"].Label, [round(x, 1) for x in (l["bb"].XMin, l["bb"].YMin, l["bb"].XMax, l["bb"].YMax)])
    body = [l for l in leaves if l["kind"] == "body"]

    def hits(shape, ignore=()):
        out = []
        b = shape.BoundBox
        for l in body:
            if l["o"].Label.startswith(ignore) or not b.intersect(l["bb"]):
                continue
            try:
                v = shape.common(l["s"]).Volume
            except Exception:
                v = -1
            if v > 0.3 or v < 0:
                out.append((l["o"].Label, round(v, 1)))
        return out

    # ---------- concept parts ----------
    C = doc.addObject("App::Part", "BodyV3_Concept")
    C.Label = "BodyV3_Concept - DRAFT concept solids 2026-11-25, rev 2026-11-30 (not measured, not for print)"
    new = []

    def add(name, shape, col, group="part", tr=0):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        C.addObject(o)
        vo = o.ViewObject
        vo.ShapeColor = col
        vo.LineColor = tuple(c * 0.55 for c in col)
        vo.Transparency = tr
        new.append(dict(o=o, group=group, col=col))
        return o

    DECK_TOP = 58.5  # deck plate top (peg-slot datum)
    # 1. sensor hub 40 x 60 perfboard: find the first X that clears the S3 expander
    s3 = [l for l in body if l["bb"].XMax > 30 and l["bb"].XMin < 50 and l["bb"].ZMin > 60 and l["bb"].YMax < 80]
    HW = 37.0  # hub width in X (40x60 perfboard trimmed by 3 mm: the hood wall is at X85.6)
    hx = None
    for x0 in [42 + 0.5 * i for i in range(13)]:
        trial = box(x0, 8, DECK_TOP + 8, x0 + HW, 68, DECK_TOP + 21)
        hh = hits(trial, ignore=("Ref_UpperDeck",))
        if x0 in (42, 46):
            P("  hub trial", x0, hh)
        if not hh:
            hx = x0
            break
    hx = (hx if hx is not None else 46.0) + 0.5
    P("hub board X", hx, "..", hx + HW)
    hz = DECK_TOP + 8
    hub = [box(hx, 8, hz, hx + HW, 68, hz + 1.6)]
    for (sx, sy) in ((60, 10), (76, 10), (60, 64), (76, 64)):
        hub.append(cyl(2.5, 8, (sx, sy, DECK_TOP)))
    add("Hub_Board_37x60", Part.makeCompound(hub), (0.93, 0.55, 0.13), "hub")
    add("Hub_XIAO_C6", box(hx + 4, 40, hz + 1.6, hx + 21.5, 61, hz + 11), (0.20, 0.20, 0.22), "hub")
    add("Hub_BNO08x", box(hx + 21, 34, hz + 1.6, hx + 36, 60, hz + 9), (0.55, 0.12, 0.55), "hub")
    jst = [box(hx + 1.5 + 7.0 * i, 9, hz + 1.6, hx + 1.5 + 7.0 * i + 6.0, 15, hz + 8.6) for i in range(5)]
    add("Hub_JST_XH_row", Part.makeCompound(jst), (0.96, 0.96, 0.92), "hub")
    add("Hub_Caps", Part.makeCompound([cyl(2.5, 7, (hx + 10, 26, hz + 1.6)), cyl(2.5, 7, (hx + 16, 26, hz + 1.6))]),
        (0.15, 0.25, 0.75), "hub")

    # 1b. Charging cassette v2 (2026-11-30) and the two motors it was built around, copied from its own model
    #     (same frame: X0-79, Y0-140, chassis underside Z0). Obstacles for everything below.
    P("rev6 cassette copies skipped (coloured copies from cassette v2 used):", [o.Label for o in rev6_cassette])
    cdoc = App.openDocument(CAS)
    cas = {}
    for o in cdoc.Objects:
        if o.isDerivedFrom("Part::Feature") and not o.Shape.isNull():
            sh = o.Shape.copy()
            sh.Placement = o.getGlobalPlacement()
            cas[o.Name] = sh
    App.closeDocument(cdoc.Name)
    App.setActiveDocument(doc.Name)
    Gui.setActiveDocument(doc.Name)
    CASMAP = [("Tray", "Cassette_Tray", (0.36, 0.62, 0.55)), ("Lid_Fin", "Cassette_Lid_Fin", (0.55, 0.75, 0.68)),
              ("WasherA", "Cassette_Washer_A", (0.36, 0.62, 0.55)), ("WasherB", "Cassette_Washer_B", (0.36, 0.62, 0.55)),
              ("Ref_BMS", "Cassette_BMS_4S_40A", (0.15, 0.35, 0.70)), ("Ref_Charger", "Cassette_USB_C_charger", (0.15, 0.15, 0.17)),
              ("Ref_USB_Plug", "Cassette_USB_C_plug_forward", (0.30, 0.30, 0.30)),
              ("Ref_MotorFront", "Motor_Front_Left_ref", (0.50, 0.52, 0.55)), ("Ref_MotorRear", "Motor_Rear_Right_ref", (0.50, 0.52, 0.55))]
    for src, nm, col in CASMAP:
        if src in cas:
            ob = add(nm, cas[src], col, "motor" if nm.startswith("Motor") else "cassette")
            body.append(dict(o=ob, s=cas[src], kind="body", bb=cas[src].BoundBox, col=col))
    P("cassette parts copied:", [k for k in cas])
    # keep-out: the charging plug's path straight forward from the charger port (Y140.8) out past the front wheels
    pb = cas["Ref_USB_Plug"].BoundBox
    plug_path = box(pb.XMin - 0.5, pb.YMax, pb.ZMin - 0.5, pb.XMax + 0.5, 200, pb.ZMax + 0.5)
    ko = add("Keepout_USB_C_plug_path", plug_path, (0.95, 0.60, 0.10), "keepout", tr=70)
    body.append(dict(o=ko, s=plug_path, kind="body", bb=plug_path.BoundBox, col=(0.95, 0.60, 0.10)))

    # 2. REAR POD (one printed part) behind the chassis, inside the current hood's rear section:
    #    speaker (cone rearward), amp, inline fuse, rear ultrasonic (angled back).
    #    Rev 2026-12-01: no USB-C port on the pod any more; cassette v2's charger port faces forward at the deck front.
    #    Rev 2026-11-30: the rear motor (X34.5-74.5, Y4.5-37.5, under the chassis) blocks the old right arm, so the pod
    #    fixes to the LEFT rail rear-foot M3 (8.7,10) and ONE NEW M3 hole at (57,5.5) behind the rear motor.
    pod = [box(5.7, -31, -4, 11.7, 13, -1), box(54, -31, -4, 60, 8.5, -1),       # arms under the belly
           box(5.7, -31, -4, 60, -1, -1),                                          # tray
           box(6, -14, -1, 9, -11, 44), box(55, -14, -1, 58, -11, 44),             # side posts
           box(6, -14, 12, 58, -11, 44),                                           # upright wall
           cyl(2, 4.6, (13.25, -14, 28), (0, -1, 0)), cyl(2, 4.6, (49.75, -14, 28), (0, -1, 0)),  # speaker ear posts
           box(18, -50, -4, 46, -31, -1),                                          # tongue for the rear ultrasonic
           box(7.5, -52, -4, 9.5, -31, 14), box(54.5, -52, -4, 56.5, -31, 14)]    # sensor cheeks
    add("Pod_Tray_Wall", Part.makeCompound(pod), (0.62, 0.52, 0.90), "pod")
    add("Pod_Fixings_M3", Part.makeCompound([cyl(3.2, 2.4, (8.7, 10, -3.9)), cyl(3.2, 2.4, (57, 5.5, -3.9)),
                                             cyl(2.7, 2.0, (57, 5.5, 2))]), (0.75, 0.75, 0.75), "pod")
    spk = [box(16, -27.5, 14, 47, -18.5, 42), box(9, -21.5, 26.6, 53, -18.7, 29.4), cyl(12.5, 1, (31.5, -27.5, 28), (0, -1, 0))]
    add("Speaker_28x31x15", Part.makeCompound(spk), (0.30, 0.20, 0.60), "pod")
    add("Amp_board_assumed_MAX98357A_size", Part.makeCompound([box(22, -8.5, 18, 40, -6.9, 37.5),
        cyl(1.4, 2.5, (24, -11, 20), (0, 1, 0)), cyl(1.4, 2.5, (38, -11, 35.5), (0, 1, 0))]), (0.10, 0.45, 0.25), "pod")
    add("Fuse_holder_inline", Part.makeCompound([box(10, -10, -1, 45, -1, 9), box(20, -10.5, -1, 23, -0.5, 9.6),
        box(32, -10.5, -1, 35, -0.5, 9.6)]), (0.12, 0.12, 0.12), "pod")

    # 3. ONE ultrasonic per end (Jim 2026-11-30), HC-SR04 size, tilted to look at the floor ahead.
    FLOOR = -36.0
    HALF = 15.0  # beam half-angle used for the drawing (HC-SR04 "15 degree" taken as +-15, the generous reading)

    def sensor(center, tilt):
        pl = App.Placement(V(*center), App.Rotation(V(1, 0, 0), tilt))
        pcb = box(-22.5, -10, 0, 22.5, 10, 1.6)
        cans = Part.makeCompound([cyl(8, 12, (-13, 0, -12)), cyl(8, 12, (13, 0, -12))])
        pcb.Placement = pl
        cans.Placement = pl
        face = pl.multVec(V(0, 0, -12))
        axis = pl.Rotation.multVec(V(0, 0, -1))
        L = 400
        cone = Part.makeCone(0, L * math.tan(math.radians(HALF)), L, face, axis)
        above = box(-300, -300, FLOOR, 400, 500, 200)
        beam = cone.common(above)
        foot = cone.common(box(-300, -300, FLOOR + 0.1, 400, 500, FLOOR + 0.6))
        return pcb, cans, beam, foot, face, axis

    COVER = {}
    # rev 2026-12-04: the FRONT sensor moves up onto the THIRD DECK's front edge (section 3b): face 156 mm above the
    # floor, tilted 12 deg (Jim: "that sensor range can be acceptable"). The rear stays on the pod.
    F_TILT = 12
    F_FACE = V(39.5, 152.0, 120.0)
    _fc = F_FACE + App.Rotation(V(1, 0, 0), F_TILT).multVec(V(0, 0, 12))
    F_CEN = (_fc.x, _fc.y, _fc.z)
    for tag, center, tilt in (("Front", F_CEN, F_TILT), ("Rear", (32, -41, 8), -30)):
        pcb, cans, beam, foot, face, axis = sensor(center, tilt)
        add(f"Ultrasonic_{tag}_PCB", pcb, (0.10, 0.30, 0.65), "drop")
        add(f"Ultrasonic_{tag}_Cans", cans, (0.80, 0.82, 0.85), "drop")
        add(f"Beam_{tag}_cone", beam, (0.20, 0.75, 0.90), "beam", tr=80)
        add(f"Beam_{tag}_footprint", foot, (0.05, 0.60, 0.85), "beam")
        fb = foot.BoundBox
        COVER[tag] = dict(face=[round(face.x, 1), round(face.y, 1), round(face.z, 1)], height_above_floor=round(face.z - FLOOR, 1),
                          tilt_deg=tilt, footprint_x=[round(fb.XMin, 1), round(fb.XMax, 1)], footprint_y=[round(fb.YMin, 1), round(fb.YMax, 1)])
    # floor that must be seen: 30 mm ahead of each track (front wheels end at Y164, rear wheels at Y-24; tracks X-50..0 / 79..129)
    need = {"Need_Front_L": box(-50, 164, FLOOR, 0, 194, FLOOR + 0.3), "Need_Front_R": box(79, 164, FLOOR, 129, 194, FLOOR + 0.3),
            "Need_Rear_L": box(-50, -54, FLOOR, 0, -24, FLOOR + 0.3), "Need_Rear_R": box(79, -54, FLOOR, 129, -24, FLOOR + 0.3)}
    for k, sh in need.items():
        add(k, sh, (0.90, 0.20, 0.20), "need", tr=35)
    for tag in ("Front", "Rear"):
        ft = [n["o"] for n in new if n["o"].Name == f"Beam_{tag}_footprint"][0].Shape
        seen = {}
        for k, sh in need.items():
            if tag in k:
                big = box(sh.BoundBox.XMin, sh.BoundBox.YMin, FLOOR, sh.BoundBox.XMax, sh.BoundBox.YMax, FLOOR + 1)
                seen[k] = round(ft.common(big).Volume / 0.5 / (sh.BoundBox.XLength * sh.BoundBox.YLength) * 100, 1)
        COVER[tag]["percent_of_track_zone_seen"] = seen
    P("single-ultrasonic coverage:", json.dumps(COVER))
    # (the 1 Dec lower-deck front bracket under the chassis is gone: the front sensor now rides on the third deck)

    # 3b. THIRD DECK (Jim 2026-12-04). A plate just above the driver-board tops (Z110) and below where the neck column
    #     starts flaring out, held OVER THE TOP of each driver board by that board's top standoff pair: a new 10 mm
    #     M3 male-female standoff threads onto the existing standoff's male end through the board, so the board stays
    #     clamped as now ("going over the top of the driver boards with the mounts, rather than between the board and
    #     the standoff"). Seat bosses sit square to the 45 deg standoff axes, so weight goes ALONG the standoffs (the
    #     plate ties left and right together, like an A-frame). The plate is cut round the neck column and its foot lug,
    #     so it keys the neck (fixed to the mast, Jim) against twisting. Carries the front ultrasonic; free area for parts.
    neck_s = [l["s"] for l in leaves if l["o"].Name == "Neck_Main"][0]
    mast_s = [l["s"] for l in leaves if l["o"].Name == "Mast_Tube_v2"][0]
    TD_B, TD_T = 114.0, 118.0
    plate = box(-12, 86, TD_B, 91, 146, TD_T)
    plate = plate.cut(box(-60, 98.3, TD_B - 1, -4.0, 131.3, TD_T + 1)).cut(box(83.0, 98.3, TD_B - 1, 140, 131.3, TD_T + 1))
    plate = plate.cut(neck_s).cut(mast_s)
    td_parts = [box(13.5, 146, TD_B, 65.5, 150, TD_T),                                   # nose for the sensor
                box(13.5, 140, TD_T, 16.5, 158, F_CEN[2] + 7), box(62.5, 140, TD_T, 65.5, 158, F_CEN[2] + 7)]  # cheeks
    so = []
    for sx in (1, -1):                      # +1 = left board (top edge X4.5), -1 = right board (top edge X74.5)
        top = V(4.5 if sx == 1 else 74.5, 0, 110.0)
        u = V(-0.7071 * sx, 0, -0.7071)     # down the board slope, away from its top edge
        nrm = V(-0.7071 * sx, 0, 0.7071)    # board outward normal = standoff axis
        for y in (93.5, 136.0):             # top holes assumed 3.5 mm in from the top edge and the Y ends
            p = top + u * 3.5 + V(0, y, 0) + nrm * 3.2
            so.append(Part.makeCylinder(2.75, 10, p, nrm))
            td_parts.append(Part.makeCylinder(4.5, 6, p + nrm * 10, nrm))           # seat boss, square to the axis
    deck3 = plate.fuse(td_parts).removeSplitter()
    add("ThirdDeck_Plate", deck3, (0.16, 0.54, 0.65), "deck3")
    add("ThirdDeck_Standoffs_M3x10_over_board", Part.makeCompound(so), (0.93, 0.90, 0.80), "deck3")
    add("ThirdDeck_Sensor_Pivot_M3", cyl(1.5, 56, (11.5, F_CEN[1], F_CEN[2]), (1, 0, 0)), (0.30, 0.30, 0.32), "deck3")
    P("third deck: plate area (top face) cm2 =", round(max(f.Area for f in deck3.Faces if abs(f.normalAt(0, 0).z) > 0.99) / 100, 1))

    # 4. hood inserts: cover on the MIDDLE pair (assumed, question 1); rear pairs shown as spare rings
    cov = [cyl(2.8, 3, (7.1, 58.9, 45), (-1, 0, 0)), cyl(1.5, 10, (7.1, 58.9, 45), (-1, 0, 0)),
           cyl(2.8, 3, (71.9, 58.9, 45), (1, 0, 0)), cyl(1.5, 10, (71.9, 58.9, 45), (1, 0, 0))]
    add("Cover_Screws_Middle_pair", Part.makeCompound(cov), (0.15, 0.70, 0.25), "cover")

    def ring(x, y, z, d):
        return cyl(3.6, 1.2, (x, y, z), d).cut(cyl(2.3, 1.2, (x, y, z), d))
    add("Spare_Hood_Inserts_marker", Part.makeCompound([ring(7.5, 21.9, 40, (-1, 0, 0)), ring(7.4, 35.4, 46, (-1, 0, 0)),
        ring(71.5, 21.9, 40, (1, 0, 0)), ring(71.6, 35.4, 46, (1, 0, 0))]), (0.95, 0.80, 0.10), "spare")

    # 6. encoders (purchased; model not known to Claude): envelope at each motor's INNER end (the free end).
    #    Rev 2026-12-01: search the longest envelope (24 mm disc + 1.5 mm board across the can) that clears
    #    cassette v2, then draw that. ENC_R = disc radius, board 24 x 25 (Y x Z) at the far end.
    ENC = {}

    def enc_shape(x0, sgn, yc, L):
        x1 = x0 + sgn * L
        disc = cyl(12, max(L - 1.5, 0.1), (x0, yc, -16.5), (sgn, 0, 0))
        brd = box(min(x1, x1 - sgn * 1.5), yc - 12, -29, max(x1, x1 - sgn * 1.5), yc + 12, -4)
        return Part.makeCompound([disc, brd])

    for tag, x0, sgn, yc in (("Front", 44.5, 1, 120.0), ("Rear", 34.5, -1, 21.0)):
        best = 0.0
        for i in range(2, 81):
            L = i * 0.5
            if hits(enc_shape(x0, sgn, yc, L), ("Ref_ChassisDeck", "Motor_", "Track_", "Wheel_")):
                break
            best = L
        first = hits(enc_shape(x0, sgn, yc, best + 0.5), ("Ref_ChassisDeck", "Motor_", "Track_", "Wheel_"))
        ENC[tag] = dict(max_length_mm=best, first_obstacle=first)
        P(f"encoder {tag}: longest envelope that clears = {best} mm; next step hits {first}")
        add(f"Encoder_{tag}_motor_envelope", enc_shape(x0, sgn, yc, max(best, 2.0)), (0.85, 0.15, 0.15), "enc")

    # 7. lift-off connector strip under the rear of the deck (lifts with the upper unit)
    ls = [box(19, 2, 44, 60, 18, 45.6), box(19, 8, 45.6, 22, 12, DECK_TOP - 4), box(57, 8, 45.6, 60, 12, DECK_TOP - 4)]
    add("Liftoff_Strip_Board", Part.makeCompound(ls), (0.85, 0.20, 0.60), "strip")
    add("Liftoff_JST_row", Part.makeCompound([box(21 + 6.4 * i, 5, 37.5, 26 + 6.4 * i, 15, 44) for i in range(6)]),
        (0.96, 0.96, 0.92), "strip")

    # 8. schematic harness routes (one cable per device)
    H = {
        "Harness_Left_driver": ([(8, 76, 66), (1, 82, 61), (-2, 90, 63), (-4, 97, 80)], (0.95, 0.95, 0.95)),
        "Harness_Right_driver": ([(40, 76, 66), (62, 77, 62), (81, 80, 62), (82, 90, 64), (84, 97, 80)], (0.95, 0.95, 0.95)),
        "Harness_Mast_trunk": ([(23, 44, 66), (23, 44, 50), (26, 62, 47), (30, 92, 47), (31, 103, 34)], (0.20, 0.70, 0.30)),
        "Harness_Strip_to_S3": ([(30, 15, 44), (30, 30, 48), (56, 44, 50), (56, 44, 66)], (0.85, 0.20, 0.60)),
        "Harness_Hub_to_S3": ([(hx + 6, 12, hz + 8), (hx + 2, 22, hz + 10), (40, 26, hz + 12)], (0.93, 0.55, 0.13)),
        "Harness_Pod_audio": ([(31, -7, 30), (31, -2, 36), (31, 6, 38)], (0.30, 0.20, 0.60)),
        "Harness_Ultrasonic_front": ([(39.5, 141, 121), (62, 128, 121), (78, 88, 121), (82, 82, 90), (81, 76, 66),
                                      (70, 60, 70)], (0.10, 0.60, 0.75)),
        "Harness_Ultrasonic_rear": ([(32, -36, 12), (50, -26, 12), (52, -6, 12), (50, 2, 30), (50, 8, 38)], (0.10, 0.60, 0.75)),
        # front encoder lead passes UNDER the charger fin (fin bottom Z-22.3) to the right outer slit
        "Harness_Encoder_front": ([(44.5 + ENC["Front"]["max_length_mm"], 120, -25), (60, 122, -25), (62, 112, -3),
                                   (66, 110, 2), (70, 100, 30)], (0.85, 0.15, 0.15)),
        "Harness_Encoder_rear": ([(34.5 - ENC["Rear"]["max_length_mm"], 21, -5), (29, 3, -2), (30, -2, 4), (36, 6, 38)],
                                 (0.85, 0.15, 0.15)),
    }
    for k, (pts, col) in H.items():
        add(k, tube(pts, 1.8), col, "harness")
    doc.recompute()

    # ---------- collision report ----------
    rep = {}
    for n in new:
        if n["group"] in ("harness", "cassette", "motor", "beam", "need", "keepout", "enc"):
            continue
        ign = ("Ref_UpperDeck",) if n["o"].Name.startswith("Hub") else ()
        if n["o"].Name.startswith(("Cover", "Spare")):
            ign = ("Ref_ArchRail",)
        if n["o"].Name.startswith("Pod"):
            ign = ("Ref_ChassisDeck",)
        if n["o"].Name.startswith(("Ultrasonic", "Encoder", "USB")):
            ign = ("Ref_ChassisDeck", "Motor_")
        if n["o"].Name.startswith("Encoder"):
            ign = ("Ref_ChassisDeck", "Motor_", "Track_", "Wheel_")
        if n["o"].Name.startswith("Liftoff"):
            ign = ("Ref_UpperDeck",)
        if n["o"].Name.startswith("ThirdDeck_Standoffs"):
            ign = ("Ref_DrvV5_Board",)
        h = hits(n["o"].Shape, ign)
        rep[n["o"].Name] = h
        P("collide", n["o"].Name, h if h else "clear")
    shell = [l for l in leaves if l["kind"] == "shell"]
    out_of_shell = []
    for n in new:
        b = n["o"].Shape.BoundBox
        if n["o"].Name.startswith(("Cover", "Spare", "Harness", "Beam", "Need", "Keepout")):
            continue
        for l in shell:
            if b.intersect(l["bb"]):
                try:
                    v = n["o"].Shape.common(l["s"]).Volume
                except Exception:
                    v = -1
                if v > 0.3:
                    cb = n["o"].Shape.common(l["s"]).BoundBox
                    out_of_shell.append((n["o"].Name, l["o"].Label, round(v, 1),
                                         [round(q, 1) for q in (cb.XMin, cb.YMin, cb.ZMin, cb.XMax, cb.YMax, cb.ZMax)]))
    P("shell overlaps:", out_of_shell)

    # ---------- renders ----------
    view = gdoc.activeView()
    try:
        Gui.runCommand("Std_ViewFitAll")
    except Exception:
        pass
    vw, vh = view.getSize()
    P("view size", vw, vh)
    allnew = [n["o"] for n in new]
    ghosts = []
    for l in leaves:
        if l["kind"] == "shell" and not l["o"].Label.startswith("Hood_Speaker"):
            g = doc.addObject("Part::Feature", "Ghost_" + l["o"].Name)
            g.Shape = l["s"]
            g.ViewObject.ShapeColor = (0.78, 0.22, 0.22)
            g.ViewObject.LineColor = (0.55, 0.15, 0.15)
            g.ViewObject.Transparency = 78
            g.ViewObject.DisplayMode = "Flat Lines"
            ghosts.append(g)

    def style(mode):
        for l in leaves:
            vo = l["o"].ViewObject
            vo.Visibility = True
            vo.Transparency = 0
            vo.DisplayMode = "Flat Lines"
            if mode == "now":
                vo.ShapeColor = l["col"]
                vo.Visibility = l["kind"] in ("body", "wire", "bb")
            else:
                vo.Visibility = l["kind"] == "body" or (mode == "shell" and l["kind"] == "shell")
                ele = l["bb"].ZMin > 55 or l["o"].Label.startswith(("Ref_S3", "Ref_DrvV5_Board", "Ref_INA226"))
                vo.ShapeColor = (0.60, 0.62, 0.65) if ele else (0.80, 0.81, 0.82)
                vo.LineColor = (0.45, 0.46, 0.48)
                if l["kind"] == "shell":
                    vo.ShapeColor = (0.75, 0.25, 0.25)
                    vo.Transparency = 75
        for o in allnew:
            o.ViewObject.Visibility = mode != "now"
        C.ViewObject.Visibility = mode != "now"
        for g in ghosts:
            g.ViewObject.Visibility = mode == "shell"

    def head(hide):
        for l in leaves:
            if hide and l["bb"].ZMin > 112 and l["o"].ViewObject.Visibility:
                l["o"].ViewObject.Visibility = False

    def cam(dirv):
        dx, dy, dz = dirv
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        d = V(dx / L, dy / L, dz / L)
        up = V(0, 0, 1) if abs(d.z) < 0.99 else V(0, 1, 0)
        r = d.cross(up)
        r.normalize()
        u = r.cross(d)
        u.normalize()
        view.setCameraOrientation(App.Rotation(r, u, d * -1, "ZXY"))
        view.setCameraType("Orthographic")
        view.fitAll()
        Gui.updateGui()

    CALL = {
        "hub": ("Sensor hub", V(hx + 20, 38, hz + 12)),
        "pod": ("Rear pod", V(31.5, -27.5, 36)),
        "amp": ("Amp", V(31, -7, 30)),
        "fuse": ("Fuse", V(27, -5, 9)),
        "dropR": ("Rear ultrasonic", V(32, -41, 10)),
        "dropF": ("Front ultrasonic", V(39.5, 152, F_CEN[2] + 6)),
        "beamF": ("Front beam footprint", V(39.5, (COVER["Front"]["footprint_y"][0] + COVER["Front"]["footprint_y"][1]) / 2, -36)),
        "deck3": ("Third deck", V(84, 140, TD_T)),
        "beamR": ("Rear beam footprint", V(32, -62, -36)),
        "needF": ("Floor to see", V(104, 179, -36)),
        "needFL": ("", V(-25, 179, -36)),
        "needR": ("", V(104, -39, -36)),
        "needRL": ("", V(-25, -39, -36)),
        "enc": ("Encoder", V(34.5 - ENC["Rear"]["max_length_mm"] / 2, 21, -16.5)),
        "encF": ("", V(44.5 + ENC["Front"]["max_length_mm"] / 2, 120, -16.5)),
        "strip": ("Lift-off strip", V(40, 10, 40)),
        "harn": ("Harness", V(-2, 90, 63)),
        "cover": ("Cover", V(73, 58.9, 45)),
        "coverL": ("", V(6, 58.9, 45)),
        "spare": ("Spare", V(73, 28.6, 43)),
        "cass": ("Cassette", V(40, 75, -12)),
        "usb": ("USB-C", V(53.4, 150, -11.4)),
    }
    shots = {}

    def shot(name, dirv, mode, hidehead=True):
        style(mode)
        head(hidehead)
        cam(dirv)
        fn = OUT + name + ".png"
        view.saveImage(fn, vw, vh, "White")
        pts = {}
        for k, (lab, p) in CALL.items():
            try:
                x, y = view.getPointOnScreen(p)
                pts[k] = [x, y]
            except Exception as e:
                pts[k] = None
        # orientation probe for y flip
        a = view.getPointOnScreen(V(40, 70, 200))
        b = view.getPointOnScreen(V(40, 70, -36))
        shots[name] = dict(file=fn, size=[vw, vh], pts=pts, probe=[list(a), list(b)], dir=dirv, mode=mode)
        P("shot", name)

    ISO_FR = (-1, -1.15, -0.8)   # looking from front-right-above
    ISO_RL = (1, 1.15, -0.8)     # from rear-left-above
    ISO_FL = (1, -1.15, -0.8)
    ISO_RR = (-1, 1.15, -0.8)
    shot("now_front_right", ISO_FR, "now")
    shot("now_rear_left", ISO_RL, "now")
    shot("now_top", (0, 0, -1), "now")
    shot("concept_front_right", ISO_FR, "concept")
    shot("concept_rear_left", ISO_RL, "concept")
    shot("concept_rear_right", ISO_RR, "concept")
    shot("concept_front_left", ISO_FL, "concept")
    shot("concept_top", (0, 0, -1), "concept")
    shot("concept_under_front", (-0.7, -1.0, 0.55), "concept")
    shot("concept_side_left", (1, 0, -0.05), "concept")
    shot("concept_side_right", (-1, 0, -0.05), "concept")
    shot("concept_rear_low", (0.35, 1, -0.25), "concept")
    shot("concept_under_rear", (0.7, 1.0, 0.55), "concept")
    shot("concept_bottom", (0, 0, 1), "concept")
    shot("concept_shell_front_right", ISO_FR, "shell")
    shot("concept_shell_rear_left", ISO_RL, "shell")
    shot("concept_shell_rear_right", ISO_RR, "shell")
    json.dump(dict(shots=shots, callouts={k: v[0] for k, v in CALL.items()},
                   p3={k: [v[1].x, v[1].y, v[1].z] for k, v in CALL.items()}, encoders=ENC, hub_x=hx, collisions=rep, coverage=COVER,
                   shell_overlaps=out_of_shell), open(OUT + "shots.json", "w"), indent=1)

    # ---------- save concept copy + exports ----------
    for g in ghosts:
        doc.removeObject(g.Name)
    ghosts = []
    style("concept")
    head(False)
    Part.export([n["o"] for n in new if n["group"] not in ("harness", "keepout", "beam", "need")],
                HERE + "Gladiator_V3_Experimental_new_parts.step")
    for o in rev6_cassette:  # rev6's grey duplicates of cassette v2 stay in the file, hidden
        o.ViewObject.Visibility = False
    for l in leaves:  # saved copy keeps the rev6 colours; wires and breadboard hidden, shell hidden
        vo = l["o"].ViewObject
        vo.ShapeColor = l["col"]
        vo.Transparency = 0
        vo.Visibility = l["kind"] == "body"
    for o in allnew:
        o.ViewObject.Visibility = True
    C.ViewObject.Visibility = True
    C.Label = "Gladiator V3 experimental - new parts (DRAFT concept, not measured, not for print)"
    doc.saveAs(HERE + "Gladiator_V3_Experimental.FCStd")
    P("saved concept FCStd")
except Exception:
    traceback.print_exc()
    traceback.print_exc(file=log)
log.close()
os._exit(0)
