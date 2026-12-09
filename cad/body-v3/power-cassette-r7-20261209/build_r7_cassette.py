"""Build the R7 carrier and check the lower power cassette in FreeCAD."""

import itertools
import json
import math
import os
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part


V = App.Vector
HERE = Path(__file__).resolve().parent
R7 = Path(os.environ.get("GLADIATOR_R7_PLATE", str(
    HERE.parent / "deck-mounting-plate-r7-20261209/Gladiator_V3_Deck_Mounting_Plate_R7.FCStd")))
PACKING = Path(os.environ.get("GLADIATOR_PACKING", str(HERE / "Packing_Reference.FCStd")))
OUT = Path(os.environ.get("GLADIATOR_R7_OUTPUT", str(HERE / "output")))
WEB = 3.05
MOUNTS = {
    # label: X, Y, pad radius, pad depth, nut seat, maximum installed depth
    "A": (10.5, 8.6, 4.0, 5.05, 2.45, 5.7),
    "E": (10.3, 58.7, 4.0, 5.05, 2.45, 5.7),
    "F": (67.8, 58.7, 4.2, 5.05, 2.45, 5.7),
    "K": (50.707, 131.707, 4.6, 4.15, 1.6, 4.45),
}
PARTS = (
    "01_R7_Deck_Carrier", "02_Insulated_Power_Tray", "03_INA_Board_Keeper",
    "04_Charger_Inner_Keeper", "05_Charger_Port_Keeper", "06_One_Piece_Outer_Cover",
)


def box(x0, x1, y0, y1, d0, d1):
    return Part.makeBox(x1-x0, y1-y0, d1-d0, V(x0, y0, -d1))


def cylinder(x, y, radius, near, far):
    return Part.makeCylinder(radius, far-near, V(x, y, -far))


def capsule(x, y0, y1, width, near, far):
    radius = width / 2
    return cylinder(x, y0, radius, near, far).fuse(
        box(x-radius, x+radius, y0, y1, near, far)).fuse(
        cylinder(x, y1, radius, near, far))


def hex_pocket(x, y, across_flats, near, far):
    radius = across_flats / math.sqrt(3)
    corners = [V(x + radius*math.cos(i*math.pi/3), y + radius*math.sin(i*math.pi/3), -far)
               for i in range(6)]
    return Part.Face(Part.makePolygon(corners + corners[:1])).extrude(V(0, 0, far-near))


def compound(shapes):
    return Part.makeCompound(list(shapes))


def detached(shape):
    clean = Part.Shape()
    clean.importBrepFromString(shape.exportBrepToString())
    return clean


def nearest_faces(plate):
    return max((f for f in plate.Faces if abs(f.BoundBox.ZMin) < 1e-6), key=lambda f: f.Area)


def r7_carrier(coupon, prior):
    face = nearest_faces(coupon)
    plate = face.extrude(V(0, 0, -WEB))
    # The R7 face supplies the chassis contact. The former carrier supplies
    # support geometry and undercut wings beneath that contact face.
    supports = prior.cut(box(-1, 80, -1, 146, -1, 1.18))
    rear_wing = box(32.45, 34.2, 23.2, 44, 1.35, 3.35)
    front_port_wing = box(43.1, 70.55, 136.81, 140.95, 1.35, 3.65)
    rear_bridge = box(7.41, 9.85, 39.85, 46.4, 1.45, 3.35)
    materials = [supports, rear_wing, front_port_wing, rear_bridge,
                 *(cylinder(x, y, radius, 1.2, depth) for x,y,radius,depth,_,_ in MOUNTS.values())]
    shape = detached(plate.multiFuse(materials).removeSplitter())

    # Carry the coupon holes through the working plate and through any
    # overlapping inherited web. Clamp openings remain coaxial with R7.
    holes = [wire.Edges[0].Curve for wire in face.Wires if not wire.isSame(face.OuterWire)]
    tools = [cylinder(hole.Center.x, hole.Center.y, hole.Radius+0.001, -.05, 8.0) for hole in holes]
    tools.extend(hex_pocket(x, y, 5.7, seat, 8.2) for x,y,_,_,seat,_ in MOUNTS.values())
    # Preserve the open R7 wheel hardware notch L in the lower web as well.
    tools.append(capsule(66.5, 124.23, 127.23, 7.2, -0.01, 5.05).fuse(
        box(66.5, 76.0, 120.63, 130.83, -0.01, 5.05)))
    # Blind deck-side reliefs accommodate the existing mast-screw trial.
    # Their depth is limited to leave separation from the charger envelope.
    tools.extend(cylinder(61.2, y, 1.5, -0.01, 4.2) for y in (111, 128))
    tools.append(box(11.6, 30.4, 33.0, 40.2, .58, 3.33))  # INA terminal tails
    tools.extend(capsule(x, 86.5, 94.5, 3.35, -0.01, 3.5) for x in (25.5,53.5))
    for tool in tools:
        shape = detached(shape.cut(tool).removeSplitter())
    if not shape.isValid() or len(shape.Solids) != 1:
        print("R7_CARRIER_GEOMETRY",shape.isValid(),[(s.Volume,str(s.BoundBox)) for s in shape.Solids],flush=True)
    return shape, plate


def add_group(doc, name, label):
    group = doc.addObject("App::DocumentObjectGroup", name)
    group.Label = label
    return group


def put(doc, group, name, label, shape, color, transparency=0, visible=True):
    feature = doc.addObject("Part::Feature", name)
    feature.Label = label
    feature.Shape = shape
    group.addObject(feature)
    if App.GuiUp:
        feature.ViewObject.ShapeColor = color
        feature.ViewObject.Transparency = transparency
        feature.Visibility = visible
    return feature


def check(a, b):
    intersection = a.common(b)
    return {"gap_mm": round(a.distToShape(b)[0],3), "overlap_mm3": round(intersection.Volume,5),
            "overlap_bounds": [str(s.BoundBox) for s in intersection.Solids if s.Volume > .001]}


def set_view(view):
    z = V(1, -.48, -.78).normalize()
    x = V(0,0,1).cross(z).normalize()
    view.setCameraOrientation(App.Rotation(x, z.cross(x).normalize(), z, "ZXY").Q)
    view.fitAll()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rd = App.openDocument(str(R7))
    coupon = detached(rd.MountPlate_R7.Shape)
    coupon.translate(V(7.5, 3.0, -coupon.BoundBox.ZMax))
    App.closeDocument(rd.Name)
    base = App.openDocument(str(PACKING))
    chassis_names = ("Deck", "FrontMotor", "RearMotor", "Skirts", "MastScrews", "MastSpigot", "IdlerAxles")
    boards = ("ChargerBounds", "USBPort", "INABoard", "INALowSide", "INATerminals", "INAHeader",
              "BMSModule", "BuckPCB", "BuckParts")
    paths = ("FrontLead", "RearLead", "LeadSweepTrial", "USBInsertion", "I2CPlug", "INATurnedWireRoute",
             "ServoReturnEnvelope", "ChargerOutputenvelope")
    pids = ["P%02d" % i for i in range(1,7)]
    ref = {name: detached(base.getObject(name).Shape) for name in (*chassis_names, *boards, *paths, *pids)}
    App.closeDocument(base.Name)
    carrier, web = r7_carrier(coupon, ref["P01"])
    parts = [carrier, *(ref[name] for name in pids[1:])]
    outer = parts[-1]
    chassis = compound(ref[n] for n in chassis_names if n != "Deck")
    electronics = compound(ref[n] for n in boards)
    harness = compound(ref[n] for n in paths[4:])
    fasteners = {}
    for name, (x,y,_,depth,seat,limit) in MOUNTS.items():
        fasteners[name] = cylinder(x,y,1.5,0,limit).fuse(hex_pocket(x,y,5.5,seat,min(seat+2.4,depth)))

    checks = {}
    for name, part in zip(PARTS,parts):
        for label, other in (("chassis",chassis), ("lead_motion",ref["LeadSweepTrial"]),
                             ("electronics",electronics), ("clamps",compound(fasteners.values()))):
            checks[f"{name}_vs_{label}"] = check(part, other)
    for (label,a), (other,b) in itertools.combinations(zip(PARTS,parts),2):
        checks[f"{label}_vs_{other}"] = check(a,b)
    envelope = compound(parts)
    for label in paths[3:]:
        checks[f"{label}_vs_case"] = check(ref[label],envelope)
    for label, fastener in fasteners.items():
        for target, shape in (("electronics",electronics),("chassis",chassis),("lead_motion",ref["LeadSweepTrial"]),("harness",harness)):
            checks[f"clamp_{label}_vs_{target}"] = check(fastener,shape)
    for label, (x,y,*_) in MOUNTS.items():
        checks[f"R7_{label}_axis_clearance"] = check(carrier,cylinder(x,y,1.699,0,WEB))
    for label in ("FrontLead", "RearLead"):
        b = ref[label].BoundBox
        keepout = box(b.XMin,b.XMax,b.YMin,b.YMax,15,40)
        checks[label+"_15mm_depth"] = check(compound([envelope,electronics,*fasteners.values()]),keepout)
    for d in (.5,1,2,3,4,5,7,9,12,15,18,21,24,28,33,38):
        dropped = outer.translated(V(0,0,-d))
        obstruction = compound([chassis,electronics,harness,ref["LeadSweepTrial"],*fasteners.values(),*parts[:-1]])
        checks[f"cover_drop_{d}_vs_installed_parts"] = check(dropped,obstruction)

    doc = App.newDocument("GladiatorV3R7PowerCassette")
    doc.Label = "Gladiator V3 — R7 lower power cassette fit study"
    fitted = add_group(doc,"PrintedParts","Case and board mounts")
    removal = add_group(doc,"ServiceView","Service view — cover lowered 38 mm")
    context = add_group(doc,"Chassis","Chassis and R7 reference")
    modules = add_group(doc,"Boards","Lower power electronics")
    keepouts = add_group(doc,"Routes","Lead, axle and wire clearances")
    hardware = add_group(doc,"Clamps","A / E / F / K clamp hardware trials")
    for i,(label,shape) in enumerate(zip(PARTS,parts),1):
        put(doc,fitted,pids[i-1],label.replace("_"," "),shape,(.25,.54,.74) if i == 6 else (.40,.73,.77))
    for name in chassis_names:
        put(doc,context,name,name,ref[name],(.64,.68,.73),75 if name == "Deck" else 17,
            visible=name in ("Deck","FrontMotor","RearMotor"))
    for name in boards:
        put(doc,modules,name,name,ref[name],(.24,.46,.85) if name.startswith("Buck") else (.21,.62,.36))
    for name in paths:
        put(doc,keepouts,name,name,ref[name],(.94,.51,.20),62,False)
    for name, shape in fasteners.items():
        put(doc,hardware,"Clamp"+name,"Clamp "+name,shape,(.95,.72,.25),visible=False)
    put(doc,context,"R7Coupon","R7 accepted outline, 1.05 mm",coupon,(.95,.78,.30),55,False)
    lower = put(doc,removal,"LoweredCover","Outer cover in removal position",outer.translated(V(0,0,-38)),(.25,.54,.74),visible=False)

    failed = [name for name,data in checks.items() if data["overlap_mm3"] > .001]
    meshes = {}
    for i,(label,shape) in enumerate(zip(PARTS,parts),1):
        mesh_shape = shape.copy()
        if i in (1,2):
            mesh_shape.rotate(V(0,0,0),V(1,0,0),180)
        b = mesh_shape.BoundBox
        mesh_shape.translate(V(-b.XMin,-b.YMin,-b.ZMin))
        mesh = MeshPart.meshFromShape(Shape=mesh_shape,LinearDeflection=.045,AngularDeflection=.2)
        b = mesh.BoundBox
        valid = shape.isValid() and len(shape.Solids)==1 and mesh.isSolid() and b.XMax <= 220 and b.YMax <= 220 and b.ZMax <= 250
        meshes[label] = {"checked":valid,"size_xyz_mm":[round(t,3) for t in (b.XLength,b.YLength,b.ZLength)],
                         "solids":len(shape.Solids)}
        if valid:
            mesh.write(str(OUT/(label+".stl")))
        else:
            failed.append(label+" mesh")

    report = {"r7_source":R7.name,"r7_local_to_chassis_mm":[7.5,3.0],"carrier_web_mm":WEB,
              "clamps":{n:{"xy_mm":[a[0],a[1]],"pad_depth_mm":a[3],"nut_seat_mm":a[4],"max_hardware_depth_mm":a[5]} for n,a in MOUNTS.items()},
              "case_depth_mm":round(-outer.BoundBox.ZMin,3),"checks":checks,"parts":meshes,"failed_checks":failed}
    (OUT/"r7-cassette-validation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    doc.recompute()
    if App.GuiUp:
        view = Gui.activeDocument().activeView()
        set_view(view)
    doc.saveAs(str(OUT/"Gladiator_V3_R7_Power_Cassette.FCStd"))
    if App.GuiUp:
        Gui.updateGui()
        view.saveImage(str(OUT/"R7_Cassette_Installed.png"),1550,1180,"Current")
        doc.P06.Visibility = False
        lower.Visibility = True
        for name in fasteners:
            doc.getObject("Clamp"+name).Visibility = True
        set_view(view)
        Gui.updateGui()
        view.saveImage(str(OUT/"R7_Cassette_Service.png"),1550,1180,"Current")
        for name in (*chassis_names, *boards, *pids[1:], "LoweredCover"):
            doc.getObject(name).Visibility = False
        view.viewBottom()
        view.fitAll()
        Gui.updateGui()
        view.saveImage(str(OUT/"R7_Carrier_Clamps.png"),1300,1250,"Current")
    print("R7_RESULT",failed,flush=True)
    if App.GuiUp and os.environ.get("GLADIATOR_R7_BATCH") == "1":
        App.closeDocument(doc.Name)
        Gui.getMainWindow().close()


main()
