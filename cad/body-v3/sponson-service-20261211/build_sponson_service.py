"""Build the sponson and deck service study from the promoted Gladiator r6.
Run with: GLADIATOR_R6=<source> GLADIATOR_SPONSON_OUT=<dir> xvfb-run -a freecad build_sponson_service.py
"""
import hashlib
import json
import os
from pathlib import Path
import traceback

import FreeCAD as App
import FreeCADGui as Gui
import Part

V = App.Vector
SOURCE = Path(os.environ["GLADIATOR_R6"])
OUT = Path(os.environ["GLADIATOR_SPONSON_OUT"])
OUT.mkdir(parents=True, exist_ok=True)
RESULT = OUT / "sponson-fit.json"
R6_SHA = "a44c81352fc39054155e2c2ba1825a87a0c71f2d936fb88d0c921e7d6e496833"
DECK_BOTTOM, DECK_TOP = 54.5, 58.5
KEY_YS = (34.0, 109.0)
KEY_GAP = 0.35
PLATE_SEAT = 56.3
HATCH_X = (-41.0, -12.0)
HATCH_Y = (18.0, 62.0)
HATCH_RABBET = 2.6
HATCH_SCREW_XY = ((-25.0, 17.8), (-25.0, 62.2))
INTERFERENCE = 0.05


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cylinder(radius, bottom, top, x, y):
    return Part.makeCylinder(radius, top - bottom, V(x, y, bottom))


def move(shape, offset):
    result = shape.copy()
    result.translate(offset)
    return result


def world(obj):
    shape = obj.Shape.copy()
    shape.Placement = obj.getGlobalPlacement()
    return shape


def common_volume(a, b):
    if not a.BoundBox.intersect(b.BoundBox):
        return 0.0
    return a.common(b).Volume


def interference(shape, references):
    hits = {}
    for name, reference in references.items():
        volume = common_volume(shape, reference)
        if volume > INTERFERENCE:
            hits[name] = round(volume, 3)
    return hits


def prism(points, direction):
    return Part.Face(Part.makePolygon([*points, points[0]])).extrude(direction)


def make_sponson(shape, side):
    # u is distance from the inner wall toward the track's outer edge.
    x = (lambda u: -u) if side == "L" else (lambda u: 79.0 + u)
    parts, pockets, keys, bevels = [], [], [], []
    for y in KEY_YS:
        # The gusset extends from 2.4 mm inside the wall to the outboard edge
        # of the pad. Its underside rises at 45 degrees for floor-down printing.
        gusset = prism([V(x(0), y - 8, 48.0), V(x(6.5), y - 8, DECK_BOTTOM),
                         V(x(0), y - 8, DECK_BOTTOM)], V(0, 16, 0))
        low, high = sorted((x(1.0), x(6.0)))
        key_box = box(low, y - 5.5, DECK_BOTTOM, high, y + 5.5, 57.1)
        bottom = [V(low, y - 5.5, 57.1), V(high, y - 5.5, 57.1),
                  V(high, y + 5.5, 57.1), V(low, y + 5.5, 57.1)]
        top = [V(low + 0.6, y - 4.9, 57.9), V(high - 0.6, y - 4.9, 57.9),
               V(high - 0.6, y + 4.9, 57.9), V(low + 0.6, y + 4.9, 57.9)]
        tip = Part.makeLoft([Part.makePolygon([*corners, corners[0]]) for corners in (bottom, top)], True)
        key = key_box.fuse(tip).removeSplitter()
        parts.extend((gusset, key))
        keys.append(key)
        pockets.append(box(low - KEY_GAP, y - 5.5 - KEY_GAP, DECK_BOTTOM - 1,
                           high + KEY_GAP, y + 5.5 + KEY_GAP, DECK_TOP + 1))
    for y, sign in ((-24.0, 1), (164.0, -1)):
        # Clip the outside corner only, keeping the mid-track width and the
        # center of the nose available for its optical opening.
        bevels.append(prism([V(x(43), y - sign * 2, 13.0),
                             V(x(51), y - sign * 2, 13.0),
                             V(x(51), y + sign * 12, 13.0)], V(0, 0, 45.0)))
    result = shape.fuse(parts).cut(bevels).removeSplitter()
    return result, pockets, keys


def hatch_deck(shape, key_pockets):
    x0, x1 = HATCH_X
    y0, y1 = HATCH_Y
    lap = HATCH_RABBET
    opening = box(x0, y0, 47, x1, y1, DECK_TOP + 1)
    rebate = box(x0 - lap, y0 - lap, PLATE_SEAT, x1 + lap, y1 + lap, DECK_TOP + 1)
    base = shape.cut([opening, rebate, *key_pockets])
    lid_gap = 0.30
    lid = box(x0 - lap + lid_gap, y0 - lap + lid_gap, PLATE_SEAT,
              x1 + lap - lid_gap, y1 + lap - lid_gap, DECK_TOP)
    lid = lid.cut(cylinder(3.2, PLATE_SEAT - 1, DECK_TOP + 1, x0 - lap, 40.0))
    for x, y in HATCH_SCREW_XY:
        # Heat-set starts at the ledge, with 1 mm of melt-out room and
        # 1 mm of intact material at the bottom of the pocket.
        boss = cylinder(3.6, PLATE_SEAT - 6.0, PLATE_SEAT, x, y)
        bore = cylinder(1.4, PLATE_SEAT - 5.0, PLATE_SEAT + 0.1, x, y)
        base = base.fuse(boss).cut(bore)
        # Preserve a closed hole and at least 0.8 mm of plastic toward the edge.
        assert min(y - (y0 - lap + lid_gap), (y1 + lap - lid_gap) - y) >= 2.1 - 1e-6
        lid = lid.cut(cylinder(1.3, PLATE_SEAT - 1, DECK_TOP + 1, x, y))
    return base.removeSplitter(), lid.removeSplitter()


def extents(shape):
    vertices, _ = shape.tessellate(0.04)
    return [round(max(getattr(p, axis) for p in vertices) -
                  min(getattr(p, axis) for p in vertices), 2) for axis in "xyz"]


def render(view, path, direction, focus, height):
    forward = V(*direction)
    forward.normalize()
    right = forward.cross(V(0, 0, 1))
    right.normalize()
    up = right.cross(forward)
    view.setCameraOrientation(App.Rotation(right, up, -forward, "ZXY"))
    view.setCameraType("Orthographic")
    view.fitAll()
    camera = view.getCameraNode()
    location = V(*focus) - forward * 850
    camera.position.setValue(location.x, location.y, location.z)
    camera.focalDistance.setValue(850)
    camera.height.setValue(height)
    Gui.updateGui()
    view.saveImage(str(path), 1500, 995, "White")


def build():
    source_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert source_hash == R6_SHA, f"Expected the promoted r6, got {source_hash}"
    Gui.getMainWindow().resize(1980, 1330)
    doc = App.openDocument(str(SOURCE))
    names = ("P8_Sponson_L", "P8_Sponson_R", "P2_Hull_Top")
    left, right, deck = (doc.getObject(name) for name in names)
    base_left, base_right, base_deck = map(world, (left, right, deck))
    trial_left, slots_left, keys_left = make_sponson(base_left, "L")
    trial_right, slots_right, keys_right = make_sponson(base_right, "R")
    trial_deck, lid_shape = hatch_deck(base_deck, slots_left + slots_right)
    root = doc.getObject("V3_Body_r6")
    root.Label = "V3 body - r6 sponson support and service study"
    left.Label = "P8 Left sponson - keyed to upper deck"
    right.Label = "P8 Right sponson - keyed to upper deck"
    deck.Label = "P2 Upper deck - rail and sponson screws, left hatch"
    lid = doc.addObject("Part::Feature", "P10_Left_Service_Lid")
    root.addObject(lid)
    lid.Label = "P10 Left service lid - two M2 screws"
    lid.ViewObject.ShapeColor = (0.93, 0.67, 0.19)
    lid.ViewObject.LineColor = (0.28, 0.22, 0.12)

    fixed, beams = {}, {}
    for obj in doc.Objects:
        if obj.Name in (*names, lid.Name) or not obj.isDerivedFrom("Part::Feature"):
            continue
        if obj.Shape.isNull() or not obj.ViewObject.Visibility:
            continue
        if obj.Name.startswith("Beam_ToF_"):
            beams[obj.Name] = world(obj)
        elif obj.Shape.Volume > 0.5 and not obj.Name.startswith(("Need_", "Spot_")):
            fixed[obj.Name] = world(obj)

    old = dict(zip(names, (base_left, base_right, base_deck)))
    trial = dict(zip((*names, lid.Name), (trial_left, trial_right, trial_deck, lid_shape)))
    new_geometry = {name: shape.cut(old[name]) if name in old else shape for name, shape in trial.items()}
    new_collisions = {name: interference(shape, fixed) for name, shape in new_geometry.items()}
    pair_collisions = {name: interference(shape, {other: trial[other] for other in list(trial)[i+1:]})
                       for i, (name, shape) in enumerate(trial.items())}
    beam_hits = {name: interference(shape, beams) for name, shape in new_geometry.items()}
    assert len(beams) == 4
    hatch_obstacles = fixed | {name: trial[name] for name in names}
    hatch_path = {f"+{step} mm": interference(move(lid_shape, V(0, 0, step)), hatch_obstacles)
                  for step in (0, 1, 3, 5, 10, 18, 25)}
    tools = {str((x, y)): interference(cylinder(2.6, DECK_TOP + 0.1, DECK_TOP + 40, x, y), fixed)
             for x, y in HATCH_SCREW_XY}
    wall_bearing = {}
    insert_wall = {}
    for x, y in HATCH_SCREW_XY:
        wall = cylinder(2.4, PLATE_SEAT - 4.0, PLATE_SEAT, x, y).cut(
            cylinder(1.4, PLATE_SEAT - 4.1, PLATE_SEAT + 0.1, x, y))
        insert_wall[str((x, y))] = round(trial_deck.common(wall).Volume / wall.Volume, 4)
    for side, keys in (("L", keys_left), ("R", keys_right)):
        for y, key in zip(KEY_YS, keys):
            # At 0.8 mm lateral offset the inserted straight flank must
            # interfere: there is a positive stop after the planned 0.35 gap.
            wall_bearing[f"{side} {y:g}"] = [
                round(common_volume(move(key, V(dx, 0, 0)), trial_deck), 4)
                for dx in (-0.8, -0.2, 0.0, 0.2, 0.8)]
    tracks = {name: shape for name, shape in fixed.items() if name.startswith(("Track_Approx", "Wheel_Approx"))}
    track_gap = {name: round(min(trial[name].distToShape(shape)[0] for shape in tracks.values()), 2)
                 for name in names[:2]}
    baseline_gap = {name: round(min(old[name].distToShape(shape)[0] for shape in tracks.values()), 2)
                    for name in names[:2]}
    volume = {name: round(shape.Volume / 1000.0, 3) for name, shape in trial.items()}
    volume_old = {name: round(shape.Volume / 1000.0, 3) for name, shape in old.items()}
    dimensions = {name: extents(shape) for name, shape in trial.items()}
    valid_solids = {name: shape.isValid() and len(shape.Solids) == 1 for name, shape in trial.items()}
    report = dict(source_sha256=source_hash, dimensions_xyz_mm=dimensions, volumes_cm3=volume,
                  r6_volumes_cm3=volume_old, valid_single_solids=valid_solids,
                  new_geometry_interferences_mm3=new_collisions, modified_pair_interferences_mm3=pair_collisions,
                  added_geometry_in_tof_beams_mm3=beam_hits, hatch_lift_sample_interferences_mm3=hatch_path,
                  hatch_driver_interferences_mm3=tools, insert_wall_fraction=insert_wall,
                  key_lateral_bearing_sample_offsets_mm=[-0.8, -0.2, 0, 0.2, 0.8],
                  key_lateral_bearing_interference_mm3=wall_bearing, r6_static_track_gap_mm=baseline_gap,
                  candidate_static_track_gap_mm=track_gap)
    RESULT.write_text(json.dumps(report, indent=2) + "\n")
    assert all(valid_solids.values()), valid_solids
    assert all(all(d <= limit for d, limit in zip(dims, (220, 220, 250))) for dims in dimensions.values()), dimensions
    for overlaps in (new_collisions, pair_collisions, beam_hits, hatch_path, tools):
        assert not any(overlaps.values()), overlaps
    assert min(insert_wall.values()) >= 0.999, insert_wall
    assert all(row[0] > 1 and row[-1] > 1 and row[1:4] == [0, 0, 0] for row in wall_bearing.values()), wall_bearing
    assert all(track_gap[name] >= baseline_gap[name] for name in track_gap), track_gap

    for obj in (left, right, deck, lid):
        # These r6 parts are untransformed Part::Features in an identity group.
        assert obj.getGlobalPlacement().isIdentity(), obj.Name
        obj.Shape = trial[obj.Name]
    hidden = [o for o in doc.Objects if o.ViewObject.Visibility and o.Name.startswith(("Beam_ToF_", "Need_", "Spot_ToF_"))]
    for obj in hidden:
        obj.ViewObject.Visibility = False
    doc.recompute()
    view = Gui.activeDocument().activeView()
    render(view, OUT / "Sponson_Service_Installed.png", (0.95, 1.20, -1.10), (39.5, 69, 43), 266)
    doc.saveAs(str(OUT / "Gladiator_V3_Sponson_Service.FCStd"))
    # Show service access and the two left keys without saving an altered placement.
    lid.Placement = App.Placement(V(0, 0, 22), App.Rotation())
    render(view, OUT / "Sponson_Service_Open.png", (0.60, 0.95, -1.05), (-20, 39, 48), 113)
    lid.ViewObject.Visibility = False
    deck.ViewObject.Visibility = False
    for name in ("P9_Driver_Brackets_x4", "E_BTS7960_x2_fins_up", "E_S3_V2_spot",
                 "E_PowerBoard_on_hull_right"):
        doc.getObject(name).ViewObject.Visibility = False
    render(view, OUT / "Sponson_Deck_Keys.png", (0.55, 0.50, -1.50), (-14, 70, 35), 183)


try:
    build()
except Exception:
    (OUT / "build-error.txt").write_text(traceback.format_exc())
    os._exit(1)
os._exit(0)
