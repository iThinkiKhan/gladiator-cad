"""Fit M2 heat-set joints and adjustable buck clips to the R7 cassette."""

import itertools
import json
import os
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part


V = App.Vector
HERE = Path(__file__).resolve().parent
SOURCE_NAME = "Gladiator_V3_R7_Power_Cassette.FCStd"
DEFAULT_SOURCE = HERE.parent / "power-cassette-r7-20261209" / SOURCE_NAME
if not DEFAULT_SOURCE.is_file():
    DEFAULT_SOURCE = HERE.parent / "r7-power-cassette-20261209" / SOURCE_NAME
SOURCE = Path(os.environ.get("GLADIATOR_ELECTRONICS_SOURCE", str(DEFAULT_SOURCE)))
OUT = Path(os.environ.get("GLADIATOR_ELECTRONICS_OUTPUT", str(HERE / "output")))
PILOT_R = 1.4
INSERT_R = 1.5
INSERT_LEN = 3.0
PARTS = ("01_R7_Heatset_Carrier", "02_Insulated_Heatset_Power_Tray", "03_INA_Board_Keeper",
         "04_Charger_Inner_Keeper", "05_Charger_Port_Keeper", "06_One_Piece_Outer_Cover",
         "07_Buck_Rear_Clip", "08_Buck_Front_Clip")
# X, Y, insert seating depth, exposed face of the part it retains.
CARRIER_JOINTS = {
    "INA_02": (7.55,24.8,10.0,11.6),
    "Charger_inboard_left": (48.5,99.3,11.7,12.95),
    "Charger_inboard_right": (63.7,99.3,11.7,12.95),
    "Charger_port_left": (45.1,139.1,11.7,12.95),
    "Charger_port_right": (68.3,138.3,11.7,12.95),
    "Tray_rear_left": (35.0,48.0,12.4,14.0),
    "Tray_rear_right": (54.0,48.0,12.4,14.0),
    "Tray_front_left": (23.0,98.55,12.4,14.0),
    "Tray_front_right": (58.7,98.55,12.4,14.0),
}
BUCK_JOINTS = {"Buck_rear": (38.7,69.65,19.7,21.5), "Buck_front": (41.1,97.6,19.7,21.5)}


def box(x0,x1,y0,y1,d0,d1):
    return Part.makeBox(x1-x0,y1-y0,d1-d0,V(x0,y0,-d1))


def cyl(x,y,r,d0,d1):
    return Part.makeCylinder(r,d1-d0,V(x,y,-d1))


def clean(shape):
    copy = Part.Shape()
    copy.importBrepFromString(shape.exportBrepToString())
    return copy


def compound(shapes):
    return Part.makeCompound(list(shapes))


def fuse(shapes):
    first, *rest = shapes
    return clean(first.multiFuse(rest).removeSplitter())


def insert_pocket(shape, axis, depth):
    x,y,face,_ = axis
    pilot = cyl(x,y,PILOT_R,face-depth,face+.05)
    entry = Part.makeCone(PILOT_R+.15,PILOT_R,.15,V(x,y,-face),V(0,0,1))
    return clean(shape.cut(pilot.fuse(entry)).removeSplitter())


def build_tray(tray):
    posts = [cyl(x,y,2.62,13.63,depth) for x,y,depth,_ in BUCK_JOINTS.values()]
    shape = fuse([tray,*posts])
    for joint in BUCK_JOINTS.values():
        shape = insert_pocket(shape,joint,3.6)
    return shape


def buck_clip(axis, direction):
    x,y,seat,outer = axis

    def limb(half_width, lo, hi, d0, d1):
        a,b = sorted((y+direction*lo,y+direction*hi))
        return box(x-half_width,x+half_width,a,b,d0,d1)

    # The lip reaches 0.65–0.70 mm past the PCB edge. The mounting slot lets
    # the installer locate it over a short, clear section of that edge.
    edge = abs((73 if direction > 0 else 94)-y)
    solid = fuse([limb(5.2,-2.35,3.18,seat,outer),
                  limb(2.55,edge-.68,edge-.12,16.25,20.65),
                  limb(2.55,edge-.32,edge+.67,15.9,17.0)])
    travel = 2.0
    slot = fuse([cyl(x-travel,y,1.15,seat-.1,outer+.15),cyl(x+travel,y,1.15,seat-.1,outer+.15),
                 box(x-travel,x+travel,y-1.15,y+1.15,seat-.1,outer+.15)])
    return clean(solid.cut(slot).removeSplitter())


def check(a,b):
    gap = a.distToShape(b)[0]
    if gap > .001:
        return {"gap_mm":round(gap,3),"overlap_mm3":0.0,"hits":[]}
    intersection = a.common(b)
    return {"gap_mm":round(gap,3),"overlap_mm3":round(intersection.Volume,5),
            "hits":[str(s.BoundBox) for s in intersection.Solids if s.Volume>.001]}


def clone(doc,obj,group):
    out = doc.addObject("Part::Feature",obj.Name)
    out.Label = obj.Label
    out.Shape = clean(obj.Shape)
    group.addObject(out)
    if App.GuiUp:
        out.ViewObject.ShapeColor = obj.ViewObject.ShapeColor
        out.ViewObject.Transparency = obj.ViewObject.Transparency
        out.Visibility = obj.Visibility
    return out


def group(doc,name,label):
    item = doc.addObject("App::DocumentObjectGroup",name)
    item.Label = label
    return item


def put(group_obj,name,label,shape,color,visible=True):
    item = group_obj.Document.addObject("Part::Feature",name)
    item.Label = label
    item.Shape = shape
    group_obj.addObject(item)
    if App.GuiUp:
        item.ViewObject.ShapeColor = color
        item.Visibility = visible
    return item


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    source = App.openDocument(str(SOURCE))
    doc = App.newDocument("GladiatorV3R7ElectronicsMounts")
    doc.Label = "Gladiator V3 — R7 electronics mounts and heat-set inserts"
    printed = group(doc,"PrintedParts","Carrier, board mounts and cover")
    features = {}
    for name in ("Chassis","Boards","Routes","Clamps"):
        src_group = source.getObject(name)
        dst_group = group(doc,name,src_group.Label)
        for obj in src_group.Group:
            features[obj.Name] = clone(doc,obj,dst_group)
    prior_parts = [clean(source.getObject("P%02d"%i).Shape) for i in range(1,7)]
    App.closeDocument(source.Name)

    carrier = prior_parts[0]
    for joint in CARRIER_JOINTS.values():
        carrier = insert_pocket(carrier,joint,4.0)
    # The right charger screw head sits next to the cover nose post.
    carrier = clean(carrier.cut(cyl(68.3,138.3,2.08,11.95,13.1)).removeSplitter())
    tray = build_tray(prior_parts[1])
    rear_clip = buck_clip(BUCK_JOINTS["Buck_rear"],1)
    front_clip = buck_clip(BUCK_JOINTS["Buck_front"],-1)
    parts = [carrier,tray,*prior_parts[2:],rear_clip,front_clip]
    objs = []
    for i,(name,shape) in enumerate(zip(PARTS,parts),1):
        rgb = (.25,.54,.74) if i == 6 else (.4,.73,.77)
        if i in (7,8):
            rgb = (.79,.68,.36)
        objs.append(put(printed,"P%02d"%i,name.replace("_"," "),shape,rgb))

    # Track the only areas that can take an overlapping insulating clip lip.
    # Their full length covers the slot's adjustment and remains in the
    # outer 0.7 mm of the PCB. Actual bare edge is checked during fitting.
    keepouts = group(doc,"BuckContact","Buck clip landing windows — inspect bare PCB edges")
    landing = [box(34.0,43.4,73,73.71,15.9,17.0),box(36.4,45.8,93.32,94,15.9,17.0)]
    buck_components = features["BuckParts"].Shape
    buck_no_contact = clean(buck_components.cut(compound(landing)).removeSplitter())
    for i,shape in enumerate(landing,1):
        put(keepouts,"Landing%d"%i,"Provisional bare PCB strip %d"%i,shape,(.94,.48,.26),False)

    hardware = group(doc,"BoardHardware","11 M2 board-mount inserts and screws")
    hardware_shapes = []
    drivers = {}
    for name,(x,y,seat,face) in (CARRIER_JOINTS|BUCK_JOINTS).items():
        insert = cyl(x,y,INSERT_R,seat-INSERT_LEN,seat).cut(cyl(x,y,1.02,seat-3.1,seat+.1))
        if name in BUCK_JOINTS:
            head = cyl(x,y,1.9,face,face+1.5)
            stem = cyl(x,y,1.0,seat-3.2,face)
            driver_origin = face+1.48
        else:
            head = Part.makeCone(1.95,1.0,.95,V(x,y,-face),V(0,0,1))
            stem = cyl(x,y,1.0,face-5.0,face-.9)
            driver_origin = face-.06
        screw = clean(head.fuse(stem).removeSplitter())
        put(hardware,"I_"+name,name.replace("_"," ")+" · M2 insert",insert,(.9,.64,.27),False)
        put(hardware,"S_"+name,name.replace("_"," ")+" · M2 screw",screw,(.74,.76,.79),False)
        hardware_shapes.append(screw)
        drivers[name] = cyl(x,y,1.35,driver_origin,34.0)

    pads = group(doc,"BMSInsulation","BMS insulating shim lands — fit to actual board")
    for i,(x,y) in enumerate(itertools.product((10.2,64.3),(53.1,92.4)),1):
        pad = box(x,x+4.1,y,y+2.5,12,12.4)
        put(pads,"BMSShim%d"%i,"Dielectric shim %d"%i,pad,(.83,.62,.21),False)

    chassis = compound(features[n].Shape for n in ("FrontMotor","RearMotor","Skirts","MastScrews","MastSpigot","IdlerAxles"))
    boards = {o.Name:o.Shape for o in doc.Boards.Group}
    nominal_boards = compound(boards.values())
    clips_boards = compound([*(shape for n,shape in boards.items() if n!="BuckParts"),buck_no_contact])
    leads = features["LeadSweepTrial"].Shape
    harness = compound(features[n].Shape for n in ("USBInsertion","I2CPlug","INATurnedWireRoute","ServoReturnEnvelope","ChargerOutputenvelope"))
    clamps = compound(features[n].Shape for n in ("ClampA","ClampE","ClampF","ClampK"))
    if not all(shape.isValid() and len(shape.Solids)==1 for shape in parts):
        raise RuntimeError([(name,shape.isValid(),[(s.Volume,str(s.BoundBox)) for s in shape.Solids])
                            for name,shape in zip(PARTS,parts)])
    checks = {}
    print("MOUNT GEOMETRY READY",flush=True)
    for i,(label,shape) in enumerate(zip(PARTS,parts),1):
        electronics = clips_boards if i in (7,8) else nominal_boards
        for key,other in (("boards",electronics),("chassis",chassis),("lead_trial",leads),("harness",harness),("clamps",clamps)):
            checks[label+"_vs_"+key] = check(shape,other)
    for (name_a,a),(name_b,b) in itertools.combinations(zip(PARTS,parts),2):
        checks[name_a+"_vs_"+name_b] = check(a,b)
    for name,shape in zip(CARRIER_JOINTS|BUCK_JOINTS,hardware_shapes):
        checks[name+"_screw_vs_electronics"] = check(shape,nominal_boards)
        checks[name+"_screw_vs_printed_parts"] = check(shape,compound(parts))
        checks[name+"_driver_vs_electronics"] = check(drivers[name],nominal_boards)
    receivers = {}
    for name,(x,y,seat,_) in (CARRIER_JOINTS|BUCK_JOINTS).items():
        on_tray = name in BUCK_JOINTS
        body = tray if on_tray else carrier
        hole = cyl(x,y,1.35,seat-INSERT_LEN,seat)
        floor_depth = 3.6 if on_tray else 4.3
        floor = cyl(x,y,1.35,seat-floor_depth-.25,seat-floor_depth-.05)
        fill = min(1.0,body.common(floor).Volume/floor.Volume)
        receivers[name] = {"bore_clear":check(body,hole)["overlap_mm3"]<=.001,"solid_floor_fraction":round(fill,3)}
    for name,clip in zip(BUCK_JOINTS,(rear_clip,front_clip)):
        for offset in (-2,2):
            positioned = clip.translated(V(offset,0,0))
            checks[f"{name}_clip_shift_{offset}_vs_tray_and_boards"] = check(positioned,compound([tray,clips_boards]))
    for name in ("FrontLead","RearLead"):
        b = features[name].Shape.BoundBox
        region = box(b.XMin,b.XMax,b.YMin,b.YMax,15,40)
        checks[name+"_15mm_limit"] = check(region,compound([*parts,*hardware_shapes,nominal_boards,clamps]))
    for shift in (.5,1,2,3,4,5,7,9,12,15,18,21,24,28,33,38):
        moved = parts[5].translated(V(0,0,-shift))
        stationary = compound([*parts[:5],*parts[6:],*hardware_shapes,chassis,nominal_boards,harness,leads,clamps])
        checks[f"Cover_withdrawal_{shift}"] = check(moved,stationary)

    failed = [label for label,result in checks.items() if result["overlap_mm3"]>.001]
    failed.extend(name+" receiver" for name,value in receivers.items()
                  if not value["bore_clear"] or value["solid_floor_fraction"]<.99)
    meshes = {}
    for i,(name,shape) in enumerate(zip(PARTS,parts),1):
        model = shape.copy()
        if i in (1,2):
            model.rotate(V(0,0,0),V(1,0,0),180)
        b = model.BoundBox
        model.translate(V(-b.XMin,-b.YMin,-b.ZMin))
        mesh = MeshPart.meshFromShape(Shape=model,LinearDeflection=.045,AngularDeflection=.2)
        b = mesh.BoundBox
        valid = shape.isValid() and len(shape.Solids)==1 and mesh.isSolid() and b.XMax<=220 and b.YMax<=220 and b.ZMax<=250
        meshes[name] = {"valid":valid,"size_xyz_mm":[round(n,3) for n in (b.XLength,b.YLength,b.ZLength)]}
        if valid:
            mesh.write(str(OUT/(name+".stl")))
        else:
            failed.append(name+" mesh")

    doc.recompute()
    cover = objs[5]
    if App.GuiUp:
        cover.Visibility = False
        for obj in hardware.Group:
            obj.Visibility = True
        view = Gui.activeDocument().activeView()
        z = V(.54,-.37,-1).normalize()
        x = V(0,0,1).cross(z).normalize()
        view.setCameraOrientation(App.Rotation(x,z.cross(x).normalize(),z,"ZXY").Q)
        view.fitAll()
    doc.saveAs(str(OUT/"Gladiator_V3_R7_Electronics_Mounts.FCStd"))
    if App.GuiUp:
        Gui.updateGui()
        view.saveImage(str(OUT/"R7_Electronics_Mounts.png"),1550,1180,"Current")
        for name in ("FrontMotor","RearMotor","Deck"):
            features[name].Visibility = False
        for i,obj in enumerate(objs,1):
            obj.Visibility = i in (2,7,8)
        for name,obj in features.items():
            if name in boards:
                obj.Visibility = name in ("BuckPCB","BuckParts")
        for obj in hardware.Group:
            obj.Visibility = "Buck" in obj.Name
        view.fitAll()
        Gui.updateGui()
        view.saveImage(str(OUT/"R7_Buck_Clip_Detail.png"),1400,1050,"Current")
    report = {"source":SOURCE.name,"pilot_diameter_mm":2*PILOT_R,"insert_length_mm":INSERT_LEN,
              "carrier_axes":CARRIER_JOINTS,"tray_axes":BUCK_JOINTS,"buck_edge_landing_provisional":True,
              "parts":meshes,"insert_receivers":receivers,"checks":checks,"failed_checks":failed}
    (OUT/"electronics-mount-validation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("ELECTRONICS_RESULT",failed,flush=True)
    if App.GuiUp and os.environ.get("GLADIATOR_ELECTRONICS_BATCH")=="1":
        App.closeDocument(doc.Name)
        Gui.getMainWindow().close()


main()
