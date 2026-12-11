"""Build replaceable nose hardware and bay wiring from the Gladiator sponson study."""
import hashlib
import json
import math
import os
from pathlib import Path
import traceback

import FreeCAD as App
import FreeCADGui as Gui
import MeshPart
import Part

V = App.Vector
SOURCE = Path(os.environ["GLADIATOR_SPONSON_BASE"])
OUT = Path(os.environ["GLADIATOR_SPONSON_OUT"])
SOURCE_SHA = "456e243cc8f0b1267d55058b0214063e3ffb52981be1ef84213e8fad72e70f78"
SIDES = {"L": (0.0, -1.0, -25.0), "R": (79.0, 1.0, 104.0)}
PORT_U, PORT_Y = 24.0, 72.0
FLOOR_Z, DECK_Z = 14.0, 58.5
TILT = math.degrees(math.atan(9.0/76.0)) + 13.5


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1-x0, y1-y0, z1-z0, V(x0, y0, z0))


def cyl(radius, length, origin, axis=V(0, 0, 1)):
    return Part.makeCylinder(radius, length, origin, axis)


def fuse(shapes):
    return shapes[0].fuse(shapes[1:]).removeSplitter() if len(shapes) > 1 else shapes[0]


def placed(shape, placement):
    result = shape.copy()
    result.Placement = placement.multiply(result.Placement)
    return result


def translated(shape, offset):
    result = shape.copy()
    result.translate(offset)
    return result


def world(obj):
    result = obj.Shape.copy()
    result.Placement = obj.getGlobalPlacement()
    return result


def common(a, b):
    a_box, b_box = a.BoundBox, b.BoundBox
    if not a_box.isValid() or not b_box.isValid() or not a_box.intersect(b_box):
        return 0.0
    return a.common(b).Volume


def hits(shape, references, threshold=0.04):
    result = {}
    for name, candidate in references.items():
        volume = common(shape, candidate)
        if volume > threshold:
            result[name] = round(volume, 3)
    return result


def prism(points, direction):
    return Part.Face(Part.makePolygon([*points, points[0]])).extrude(direction)


def route(points, radius):
    # Envelope of the flexible conductors, including rounded bends.
    straight = [cyl(radius, (b-a).Length, a, b-a) for a, b in zip(points, points[1:])]
    return fuse(straight + [Part.makeSphere(radius, p) for p in points[1:-1]])


def sensor_hardware():
    tray = box(-19, -9, -2.2, 15.2, 9, 2.0)
    pocket = box(-12.85, -6.85, 0, 12.85, 6.85, 2.2)
    optical = box(-7.0, -4.8, -2.3, 7.0, 4.8, 2.3)
    fastener = cyl(1.3, 8, V(-16, 0, -3))
    head = cyl(2.3, 1.6, V(-16, 0, -2.3))
    pin_centers = ((-13.85, -7.65), (13.85, 7.65))
    pin_seats = [cyl(0.95, 1.8, V(x, y, 0.3)) for x, y in pin_centers]
    tray = tray.cut([pocket, optical, fastener, head, *pin_seats]).removeSplitter()

    cap = box(-19, -9, 2.0, 15.2, 9, 4.0)
    cap = cap.cut([box(-9.0, -9.1, 1.9, 9.0, 9.1, 4.1), fastener])
    # Narrow bridges at the top and bottom of the connector tunnel join both sides.
    cap = fuse([*cap.Solids, box(-9.05, -9.0, 2.0, 9.05, -7.4, 4.0),
                box(-9.05, 7.4, 2.0, 9.05, 9.0, 4.0)])
    pins = [cyl(0.75, 1.3, V(x, y, 0.7)) for x, y in pin_centers]
    pads = [box(x-0.8, y-0.8, 1.75, x+0.8, y+0.8, 2.0)
            for x in (-11.5, 11.5) for y in (-5.4, 5.4)]
    cap = fuse([cap, *pins, *pads])
    board = fuse([box(-12.5, -6.5, 0, 12.5, 6.5, 1.6),
                  box(-2.5, -1.5, -1.0, 2.5, 1.5, 0),
                  box(-6.0, -2.0, 1.6, 6.0, 2.0, 6.0)])
    return tray, cap, board


def sensor_dock():
    # The cap seats at local z=4. The bolt goes through the tray into the left dock.
    left = fuse([box(-22, -10.1, -4.5, -19.45, 10.1, 11.2),
                 box(-21.8, -5.2, 4, -12.2, 5.2, 11.2)])
    right = fuse([box(15.65, -10.1, -4.5, 19.5, 10.1, 11.2),
                  box(12.2, -4.5, 4, 19.3, 4.5, 10.0)])
    return left, right, cyl(1.4, 5.0, V(-16, 0, 4.0))


def sensor_pose(cx, end):
    sign = 1 if end == "front" else -1
    direction = V(0, sign*math.sin(math.radians(TILT)), -math.cos(math.radians(TILT)))
    return App.Placement(V(cx, 161 if sign == 1 else -21, 40),
                         App.Rotation(V(0, 0, -1), direction)), direction


def make_rub_block(y):
    # u starts at the outside wall and is positive outboard for this part.
    points = [V(0, y-11, 29), V(3.8, y-7.5, 29), V(3.8, y+7.5, 29), V(0, y+11, 29)]
    block = prism(points, V(0, 0, 10))
    cuts = []
    for hole in (y-4.8, y+4.8):
        cuts += [cyl(1.3, 5, V(-0.5, hole, 34), V(1, 0, 0)),
                 cyl(2.2, 1.45, V(2.4, hole, 34), V(1, 0, 0))]
    return block.cut(cuts).removeSplitter()


def tie_anchor(x, y):
    profile = [V(x-2.3, y-3, 15), V(x+2.3, y-3, 15), V(x+2.3, y-3, 28),
               V(x+1.3, y-3, 30), V(x-1.3, y-3, 30), V(x-2.3, y-3, 28)]
    anchor = prism(profile, V(0, 6, 0))
    eye = box(x-3, y-1.45, 22, x+3, y+1.45, 25.5)
    return anchor.cut(eye)


def port_panel():
    # Trial aperture for the 6-circuit Micro-Fit panel plug. The 1.9 mm
    # web is within the specified clip thickness. Verify the actual clip.
    blank = box(-10.4, -6.2, 0, 10.4, 6.2, 1.9)
    wide = box(-7.0, -3.6, -0.1, 7.0, 3.6, 2.0)
    step = box(-5.2, -4.45, -0.1, 5.2, 4.45, 2.0)
    holes = [cyl(1.3, 3, V(u, 0, -0.5)) for u in (-8.6, 8.6)]
    return blank.cut([wide, step, *holes]).removeSplitter()


def port_support(x):
    y = PORT_Y
    posts = [box(x-11.6, yy, 15.0, x+11.6, yy+1.8, 52.4) for yy in (y-6.15, y+4.35)]
    pads = [box(x+u-3.0, y-5.0, 45.0, x+u+3.0, y+5.0, 52.4) for u in (-8.6, 8.6)]
    receivers = [cyl(1.4, 5.0, V(x+u, y, 52.4), V(0, 0, -1)) for u in (-8.6, 8.6)]
    return fuse([*posts, *pads]).cut(receivers).removeSplitter()


def recess_shell(shape, mouth, axis, depth=4):
    wall = cyl(2.4, depth, mouth, axis).cut(cyl(1.4, depth, mouth, axis))
    return round(common(wall, shape) / wall.Volume, 4)


def render(view, path, direction, focus, height):
    forward = V(*direction)
    forward.normalize()
    right = forward.cross(V(0, 0, 1))
    right.normalize()
    up = right.cross(forward)
    view.setCameraOrientation(App.Rotation(right, up, -forward, "ZXY"))
    view.setCameraType("Orthographic")
    view.fitAll()
    cam = view.getCameraNode()
    p = V(*focus) - forward*900
    cam.position.setValue(p.x, p.y, p.z)
    cam.focalDistance.setValue(900)
    cam.height.setValue(height)
    Gui.updateGui()
    view.saveImage(str(path), 1500, 995, "White")


def show_part(doc, group, name, label, shape, color):
    obj = doc.addObject("Part::Feature", name)
    group.addObject(obj)
    obj.Shape = shape
    obj.Label = label
    obj.ViewObject.ShapeColor = color
    obj.ViewObject.LineColor = (0.2, 0.2, 0.2)
    obj.ViewObject.DisplayMode = "Flat Lines"
    return obj


def build():
    source_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert source_hash == SOURCE_SHA, source_hash
    Gui.getMainWindow().resize(1960, 1330)
    doc = App.openDocument(str(SOURCE))
    body = doc.getObject("V3_Body_r6")
    body.Label = "V3 sponsons - replaceable nose hardware and bay wiring"
    service = doc.addObject("App::DocumentObjectGroup", "SponsonServiceHardware")
    service.Label = "Sponson service parts"
    electrical = doc.addObject("App::DocumentObjectGroup", "SponsonWiringStudy")
    electrical.Label = "Sponson wiring and nominal connector envelopes"
    plate = doc.getObject("P2_Hull_Top")
    base_deck = world(plate)
    base_sides = {side: world(doc.getObject("P8_Sponson_" + side)) for side in SIDES}
    known_fixed = {}
    beam_refs = {}
    for obj in doc.Objects:
        if not obj.isDerivedFrom("Part::Feature") or obj.Name in (
                "P2_Hull_Top", "P8_Sponson_L", "P8_Sponson_R", "E_VL53L1X_x4_placeholder"):
            continue
        if obj.Name.startswith("Beam_ToF_"):
            beam_refs[obj.Name] = world(obj)
        elif obj.ViewObject.Visibility and not obj.Shape.isNull() and obj.Shape.Volume > 0.5:
            known_fixed[obj.Name] = world(obj)
    doc.getObject("E_VL53L1X_x4_placeholder").ViewObject.Visibility = False

    local_tray, local_cap, local_board = sensor_hardware()
    local_dock_l, local_dock_r, local_insert = sensor_dock()
    local_slot = box(-19.35, -9.35, -20, 15.55, 9.35, 4.0)
    sensors, blocks, ports, panels, wires = {}, {}, {}, {}, {}
    sponsons, plate_cutouts = {}, []
    wall_tests = {}
    for side, (base_x, out, sensor_x) in SIDES.items():
        x = lambda u: base_x + out*u
        port_x = x(PORT_U)
        additions = [port_support(port_x)]
        panels[side] = translated(port_panel(), V(port_x, PORT_Y, 52.4))
        for index, u in enumerate((-8.6, 8.6), start=1):
            wall_tests[f"{side}_port_{index}"] = (side, V(port_x+u, PORT_Y, 52.4), V(0, 0, -1))
        additions += [tie_anchor(x(7.0), y) for y in (28, 63, 86, 119)]
        pockets, blind_bores = [], []
        for end, sign, rub_y in (("rear", -1, -0.5), ("front", 1, 142.0)):
            key = f"{side}_{end}"
            pose, removal_axis = sensor_pose(sensor_x, end)
            tray, cap, board = [placed(part, pose) for part in (local_tray, local_cap, local_board)]
            sensors[key] = (tray, cap, board, removal_axis)
            additions += [placed(shape, pose) for shape in (local_dock_l, local_dock_r)]
            blind_bores.append(placed(local_insert, pose))
            wall_tests[key + "_sensor"] = (side, pose.multVec(V(-16, 0, 4)), -removal_axis)

            # Reuse the r6 nose opening, with clearance for the carrier and its connector.
            exit_y = (-5 if sign == -1 else 145)
            through_nose = [pose.multVec(V(0, 0, 6.3)),
                            V(sensor_x, (pose.Base.y + exit_y)/2, 42.5),
                            V(sensor_x, exit_y - 4*sign, 40)]
            pockets += [placed(local_slot, pose), route(through_nose, 4.4),
                        placed(box(-7.4, -4, 3.8, 7.4, 4, 10.5), pose)]
            after_nose = V(x(10.8), 14 if sign == -1 else 126, 24.7)
            rise_y = PORT_Y + sign*1.7
            path = [*through_nose, after_nose, V(x(10.8), rise_y, 24.7),
                    V(port_x, rise_y, 41), V(port_x, rise_y, 48.0)]
            wires[key] = route(path, 1.25)

            flip = App.Rotation(V(0, 0, 1), 180) if out < 0 else App.Rotation()
            # For the left block reverse y as well, preserving a proper mirrored placement.
            local_block = make_rub_block(out*rub_y)
            blocks[key] = placed(local_block, App.Placement(V(x(50), 0, 0), flip))
            for index, y in enumerate((rub_y-4.8, rub_y+4.8)):
                axis = V(-out, 0, 0)
                mouth = V(x(50), y, 34)
                additions.append(cyl(3.5, 6.4, mouth, axis))
                blind_bores.append(cyl(1.4, 5.0, mouth, axis))
                wall_tests[f"{key}_rub_{index+1}"] = (side, mouth, axis)

        panel_opening = box(port_x-9.2, PORT_Y-5.1, 53.5, port_x+9.2, PORT_Y+5.1, 59.5)
        plate_cutouts.append(panel_opening)
        lower = box(port_x-4.98, PORT_Y-3.48, 48.0, port_x+4.98, PORT_Y+3.48, 64.9)
        ears = box(port_x-6.94, PORT_Y-3.30, 52.45, port_x+6.94, PORT_Y+3.30, 55.25)
        lower = lower.fuse(ears).removeSplitter()
        plug = box(port_x-6.2, PORT_Y-4.4, 64.9, port_x+6.2, PORT_Y+4.4, 73.0)
        ports[side] = (lower, plug)
        # Cut the old nose first, add the new printed hardware, then cut the
        # connector tunnels and insert receivers through all affected material.
        shell = base_sides[side].cut(pockets).fuse(additions).cut([*pockets, *blind_bores]).removeSplitter()
        sponsons[side] = shell

    deck = base_deck.cut(plate_cutouts).removeSplitter()
    solid_parts = {"Deck": deck, **{f"Sponson_{s}": p for s, p in sponsons.items()}}
    for key, (tray, cap, board, _) in sensors.items():
        solid_parts.update({f"Tray_{key}": tray, f"Retainer_{key}": cap, f"ToF_{key}": board})
    solid_parts.update({f"Rub_{key}": rub for key, rub in blocks.items()})
    solid_parts.update({f"PortPanel_{side}": panel for side, panel in panels.items()})
    for side, (jack, plug) in ports.items():
        solid_parts[f"Jack_{side}"], solid_parts[f"Plug_{side}"] = jack, plug

    rail_track_refs = {name: shape for name, shape in known_fixed.items() if name.startswith(("Track_Approx", "Wheel_Approx"))}
    full_checks = known_fixed | solid_parts
    additions = {"Deck": deck.cut(base_deck), **{f"Sponson_{s}": p.cut(base_sides[s]) for s, p in sponsons.items()}}
    part_clashes = {}
    for name, shape in solid_parts.items():
        positive = additions.get(name, shape)
        part_clashes[name] = hits(positive, {n: c for n, c in full_checks.items() if n != name})
    optics = {name: hits(shape, beam_refs) for name, shape in
              (additions | {n: s for n, s in solid_parts.items() if n.startswith(("Rub_", "Tray_", "Retainer_"))}).items()}
    cable_clashes = {key: hits(shape, {n: s for n, s in full_checks.items()
                                       if not n.startswith(("Jack_", "ToF_"))}, 0.12)
                     for key, shape in wires.items()}
    insert_walls = {key: recess_shell(sponsons[side], point, axis) for key, (side, point, axis) in wall_tests.items()}

    pulls = {}
    for key, (tray, cap, board, pull) in sensors.items():
        excluded = {f"Tray_{key}", f"Retainer_{key}", f"ToF_{key}"}
        obstacles = {n: s for n, s in full_checks.items() if n not in excluded}
        package = Part.makeCompound([tray, cap, board])
        pulls[key] = {str(d): hits(translated(package, pull*d), obstacles)
                      for d in (0, 1, 3, 6, 10, 15, 20)}
    for side, (jack, plug) in ports.items():
        obstacles = {n: s for n, s in full_checks.items() if n not in (f"Plug_{side}", f"Jack_{side}")}
        pulls[f"Plug_{side}"] = {str(d): hits(translated(plug, V(0, 0, d)), obstacles)
                                 for d in (0, 2, 5, 10, 16, 24)}
        cx = SIDES[side][0] + SIDES[side][1]*PORT_U
        pulls[f"Plug_{side}"]["grip"] = hits(box(cx-11.0, PORT_Y-5.1, 64.9,
                                                cx+11.0, PORT_Y+5.1, 85.0), obstacles)

    track_gap = {}
    for side in SIDES:
        new_shapes = (sponsons[side], *(s for n, s in solid_parts.items()
                                       if n.endswith(f"_{side}_rear") or n.endswith(f"_{side}_front")))
        track_gap[side] = {
            "before": round(min(base_sides[side].distToShape(t)[0] for t in rail_track_refs.values()), 2),
            "after": round(min(s.distToShape(t)[0] for t in rail_track_refs.values() for s in new_shapes), 2),
        }
    units = {"Deck": deck, "Sponson_L": sponsons["L"], "Sponson_R": sponsons["R"],
             "SensorTray": local_tray, "SensorRetainer": local_cap, "RubBlock": make_rub_block(0),
             "PortPanel": port_panel()}
    valid = {key: s.isValid() and len(s.Solids) == 1 for key, s in units.items()}
    report = {
        "source_sha256": source_hash, "valid_single_solids": valid,
        "part_interference_mm3": part_clashes, "added_optical_interference_mm3": optics,
        "cable_jacket_interference_mm3": cable_clashes, "blind_insert_wall_fraction": insert_walls,
        "release_path_samples_mm3": pulls, "static_track_gap_mm": track_gap,
    }
    (OUT/"fit-checks.json").write_text(json.dumps(report, indent=2) + "\n")
    assert all(valid.values()), valid
    assert not any(part_clashes.values()), part_clashes
    assert not any(optics.values()), optics
    assert not any(cable_clashes.values()), cable_clashes
    assert all(v >= 0.995 for v in insert_walls.values()), insert_walls
    assert not any(hit for results in pulls.values() for hit in results.values()), pulls
    assert all(gap["after"] >= gap["before"] for gap in track_gap.values()), track_gap

    for side, shape in sponsons.items():
        obj = doc.getObject("P8_Sponson_" + side)
        assert obj.getGlobalPlacement().isIdentity()
        obj.Shape = shape
    assert plate.getGlobalPlacement().isIdentity()
    plate.Shape = deck
    show = lambda group, name, label, shape, color: show_part(doc, group, name, label, shape, color)
    for key, (tray, cap, board, _) in sensors.items():
        show(service, f"ToFTray_{key}", f"{key.replace('_', ' ')} sensor carrier", tray, (0.9, 0.58, 0.2))
        show(service, f"ToFRetainer_{key}", f"{key.replace('_', ' ')} sensor retaining cap", cap, (0.94, 0.71, 0.3))
        show(electrical, f"ToFBoard_{key}", f"{key.replace('_', ' ')} 25 × 13 ToF board - nominal", board, (0.56, 0.20, 0.60))
        show(service, f"RubBlock_{key}", f"{key.replace('_', ' ')} replaceable rub block", blocks[key], (0.36, 0.39, 0.43))
        show(electrical, f"ToFLead_{key}", f"{key.replace('_', ' ')} 2.5 mm cable envelope", wires[key], (0.15, 0.73, 0.84))
    for side, (jack, plug) in ports.items():
        show(service, f"PortPanel_{side}", f"{side} lift-out socket panel", panels[side], (0.92, 0.66, 0.25))
        show(electrical, f"BayJack_{side}", f"{side} bay socket - Micro-Fit 43020-0600 envelope", jack, (0.20, 0.50, 0.67))
        show(electrical, f"BayPlug_{side}", f"{side} deck-side plug - Micro-Fit 43025-0600 envelope", plug, (0.25, 0.75, 0.79))

    doc.recompute()
    view = Gui.activeDocument().activeView()
    render(view, OUT/"Sponson_Hardware_Installed.png", (1.0, 1.1, -1.0), (38, 68, 41), 268)
    doc.saveAs(str(OUT/"Gladiator_V3_Sponson_Hardware.FCStd"))

    for name in ("P2_Hull_Top", "P10_Left_Service_Lid", "P9_Driver_Brackets_x4", "E_BTS7960_x2_fins_up",
                 "E_S3_V2_spot", "E_PowerBoard_on_hull_right", "BayPlug_L", "BayPlug_R"):
        doc.getObject(name).ViewObject.Visibility = False
    render(view, OUT/"Sponson_Bay_Wiring.png", (0.4, 0.60, -1.55), (-10, 67, 26), 185)
    for name in ("ToFTray_L_rear", "ToFRetainer_L_rear", "ToFBoard_L_rear"):
        obj = doc.getObject(name)
        obj.Placement = App.Placement(sensors["L_rear"][3]*16, App.Rotation()).multiply(obj.Placement)
    block = doc.getObject("RubBlock_L_rear")
    block.Placement = App.Placement(V(-12, 0, 0), App.Rotation()).multiply(block.Placement)
    render(view, OUT/"Sponson_Replaceable_Nose.png", (0.8, 1.1, -0.62), (-28, -12, 32), 95)

    # Geometry-only meshes for the small replaceable pieces. Take the retainer
    # off its pins for printing by turning the large, flat upper face down.
    meshes = OUT/"fit-parts"
    meshes.mkdir(exist_ok=True)
    for name, shape in (("Connector_Panel_Fit", port_panel()), ("ToF_Tray", local_tray), ("ToF_Retainer", placed(local_cap, App.Placement(
            V(), App.Rotation(V(1, 0, 0), 180)))),
            ("Rub_Block", placed(make_rub_block(0), App.Placement(V(), App.Rotation(V(0, 1, 0), -90))))):
        bounds = shape.BoundBox
        shape = translated(shape, V(-bounds.XMin, -bounds.YMin, -bounds.ZMin))
        mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.035, AngularDeflection=0.12, Relative=False)
        assert mesh.isSolid()
        assert mesh.BoundBox.XLength <= 220 and mesh.BoundBox.YLength <= 220 and mesh.BoundBox.ZLength <= 250
        mesh.write(str(meshes/(name + ".stl")))


OUT.mkdir(parents=True, exist_ok=True)
try:
    build()
except Exception:
    (OUT/"build-error.txt").write_text(traceback.format_exc())
    os._exit(1)
os._exit(0)
