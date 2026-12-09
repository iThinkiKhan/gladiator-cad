"""Apply Jim's PCB measurements to the R7 heat-set electronics assembly."""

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
SOURCE = Path(os.environ.get("GLADIATOR_MEASURED_SOURCE", str(HERE.parent /
    "r7-electronics-mounts-20261209/Gladiator_V3_R7_Electronics_Mounts.FCStd")))
OUT = Path(os.environ.get("GLADIATOR_MEASURED_OUTPUT", str(HERE / "output")))
CHARGER_AXES = ((49.8,104.1),(63.2,104.1))
BUCK_AXES = ((25.3,75.5),(56.2,91.7))
A_ORIGINAL = (10.5,8.6)
A_SHIFT = V(.20/math.sqrt(2),.20/math.sqrt(2),0)
A_REVISED = (A_ORIGINAL[0]+A_SHIFT.x,A_ORIGINAL[1]+A_SHIFT.y)
CHARGER_PCB_THICKNESS = 1.6  # nominal for the screw-stack model
CHARGER_SEAT = 5.0
COVER_JOINTS = {
    "rear_left": (8.85,48.5,28.4,30), "rear_right": (68.6,48.5,28.4,30),
    "front_left": (10.4,98.65,28.4,30), "front_right": (68.6,98.65,28.4,30),
    "ina_end": (33.2,43.2,16.8,18.4), "usb_end": (71.65,136.9,28.4,30),
}
PARTS = {1:"01_R8_Measured_Carrier", 2:"02_Insulated_Buck_Registration_Tray", 3:"03_INA_Board_Keeper",
         5:"05_Charger_Port_Keeper", 6:"06_One_Piece_Outer_Cover", 7:"07_Buck_Rear_Clip", 8:"08_Buck_Front_Clip"}


def box(x0,x1,y0,y1,d0,d1):
    return Part.makeBox(x1-x0,y1-y0,d1-d0,V(x0,y0,-d1))


def cyl(x,y,r,d0,d1):
    return Part.makeCylinder(r,d1-d0,V(x,y,-d1))


def clean(shape):
    b = Part.Shape()
    b.importBrepFromString(shape.exportBrepToString())
    return b


def union(shapes):
    first,*rest = shapes
    return clean(first.multiFuse(rest).removeSplitter())


def compound(shapes):
    return Part.makeCompound(list(shapes))


def add_feature(doc,group,name,label,shape,color,visible):
    obj = doc.addObject("Part::Feature",name)
    obj.Label = label
    obj.Shape = shape
    group.addObject(obj)
    if App.GuiUp:
        obj.ViewObject.ShapeColor = color
        obj.Visibility = visible
    return obj


def insert_pocket(x,y,seat,depth=3.6):
    pilot = cyl(x,y,1.4,seat-depth,seat+.08)
    entry = Part.makeCone(1.55,1.4,.15,V(x,y,-seat),V(0,0,1))
    return pilot.fuse(entry)


def brass_insert(x,y,seat):
    return cyl(x,y,1.5,seat-3,seat).cut(cyl(x,y,1.02,seat-3.02,seat+.02))


def a_nut_pocket():
    x,y = A_REVISED
    r = 5.7/math.sqrt(3)
    corners = [V(x+r*math.cos(i*math.pi/3),y+r*math.sin(i*math.pi/3),-5.12) for i in range(6)]
    return Part.Face(Part.makePolygon(corners+corners[:1])).extrude(V(0,0,5.12-2.45))


def relocate_a(coupon,carrier):
    old_x,old_y = A_ORIGINAL
    new_x,new_y = A_REVISED
    coupon_new = clean(coupon.fuse(cyl(old_x,old_y,1.82,0,1.05)).removeSplitter())
    coupon_new = clean(coupon_new.cut(cyl(new_x,new_y,1.7,-.05,1.12)).removeSplitter())
    web = clean(carrier.cut(cyl(old_x,old_y,4.1,3.05,5.12)).removeSplitter())
    web = union([web,cyl(old_x,old_y,3.4,0,3.05),cyl(new_x,new_y,4.0,2.98,5.05)])
    exact_bore = cyl(new_x,new_y,1.7,-.05,5.12)
    updated = clean(web.cut(exact_bore.fuse(a_nut_pocket())).removeSplitter())
    return coupon_new,updated


def save_coupon(coupon):
    doc = App.newDocument("GladiatorDeckMountingPlateR8")
    doc.Label = "Gladiator V3 deck mounting plate R8 — A right 0.141, down 0.141 mm"
    shape = coupon.translated(V(-7.5,-3,1.05))
    obj = doc.addObject("Part::Feature","MountPlate_R8")
    obj.Label = "R8 mounting plate · 1.05 mm fit coupon"
    obj.Shape = shape
    doc.recompute()
    if App.GuiUp:
        view = Gui.activeDocument().activeView()
        view.viewTop()
        view.fitAll()
    doc.saveAs(str(OUT/"Gladiator_V3_Deck_Mounting_Plate_R8.FCStd"))
    printable = shape.translated(V(-shape.BoundBox.XMin,-shape.BoundBox.YMin,-shape.BoundBox.ZMin))
    mesh = MeshPart.meshFromShape(Shape=printable,LinearDeflection=.035,AngularDeflection=.15)
    assert shape.isValid() and len(shape.Solids)==1 and mesh.isSolid()
    mesh.write(str(OUT/"Gladiator_V3_Deck_Mounting_Plate_R8.stl"))
    App.closeDocument(doc.Name)


def charger_mounts(carrier):
    bosses = [cyl(x,y,2.60,2.75,CHARGER_SEAT) for x,y in CHARGER_AXES]
    result = union([carrier,*bosses])
    for x,y in CHARGER_AXES:
        result = clean(result.cut(insert_pocket(x,y,CHARGER_SEAT)).removeSplitter())
    # Backside logic-pin tails extend 1 mm past the INA226 bare PCB.
    # A closed recess leaves 1.7 mm of material against the chassis.
    return clean(result.cut(box(15.5,26.5,13.7,15.85,1.7,3.45)).removeSplitter())


def buck_tray(tray):
    (x0,y0),(x1,y1) = BUCK_AXES
    primary = cyl(x0,y0,1.35,14.55,15.55)
    relieved = cyl(x1,y1,1.35,14.55,15.55)
    stop = box(x1-1.10,x1+1.10,y1-1.8,y1+1.8,14.5,15.6)
    stop.rotate(V(x1,y1,0),V(0,0,1),math.degrees(math.atan2(y1-y0,x1-x0)))
    return union([tray,primary,relieved.common(stop)])


def cover_screw_relief(cover):
    # The rear bridge extension obscures part of the original countersink.
    x,y,_,face = COVER_JOINTS["rear_left"]
    pilot = cyl(x,y,1.22,face-3.1,face+.1)
    entry = Part.makeCone(2.23,1.22,1.01,V(x,y,-face),V(0,0,1))
    return clean(cover.cut(pilot.fuse(entry)).removeSplitter())


def check(a,b):
    distance = a.distToShape(b)[0]
    if distance > .001:
        return {"gap_mm":round(distance,3),"overlap_mm3":0,"hits":[]}
    common = a.common(b)
    return {"gap_mm":round(distance,3),"overlap_mm3":round(common.Volume,5),
            "hits":[str(s.BoundBox) for s in common.Solids if s.Volume>.001]}


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    doc = App.openDocument(str(SOURCE))
    doc.Label = "Gladiator V3 — measured electronics mounting and R8 hole A"
    coupon_original = clean(doc.R7Coupon.Shape)
    coupon,carrier = relocate_a(coupon_original,clean(doc.P01.Shape))
    doc.R7Coupon.Shape = coupon
    doc.R7Coupon.Label = "R8 chassis pattern · A right 0.141, down 0.141 mm"
    doc.ClampA.Shape = clean(doc.ClampA.Shape.translated(A_SHIFT))
    doc.P01.Shape = charger_mounts(carrier)
    doc.P02.Shape = buck_tray(clean(doc.P02.Shape))
    doc.P06.Shape = cover_screw_relief(clean(doc.P06.Shape))
    doc.P01.Label = "01 R8 carrier with charger mounting bosses"
    doc.P02.Label = "02 Insulated buck tray with registration pins"
    doc.P04.Visibility = False
    for part in ("Charger_inboard_left","Charger_inboard_right"):
        for prefix in ("I_","S_"):
            doc.removeObject(prefix+part)
    doc.BoardHardware.Label = "Eleven M2 board-mount heat sets and screws"

    # Represent true mounting holes in their PCB envelopes. The full charger
    # envelope still reserves exterior space except at each screw head.
    charger = clean(doc.ChargerBounds.Shape)
    pcb_face = CHARGER_SEAT + CHARGER_PCB_THICKNESS
    head_depth = pcb_face + .35 + 1.5
    charger_screws = []
    for i,(x,y) in enumerate(CHARGER_AXES,1):
        hole = cyl(x,y,1.30,4.98,pcb_face+.02)
        head_space = cyl(x,y,2.04,pcb_face,head_depth+.32)
        charger = clean(charger.cut(hole.fuse(head_space)).removeSplitter())
        insert = brass_insert(x,y,CHARGER_SEAT)
        screw = union([cyl(x,y,1.0,pcb_face+.35-5.0,pcb_face+.36),
                       cyl(x,y,1.9,pcb_face+.35,head_depth)])
        washer = cyl(x,y,2.0,pcb_face,pcb_face+.35).cut(cyl(x,y,1.08,pcb_face-.02,pcb_face+.37))
        add_feature(doc,doc.BoardHardware,f"I_USB_Direct_{i}",f"Charger {i} M2 insert",insert,(.91,.66,.27),True)
        add_feature(doc,doc.BoardHardware,f"S_USB_Direct_{i}",f"Charger {i} M2 screw",screw,(.74,.76,.79),True)
        add_feature(doc,doc.BoardHardware,f"USB_Washer_{i}",f"Charger {i} dielectric washer",washer,(.88,.86,.73),True)
        charger_screws.append((screw,washer,head_space))
    doc.ChargerBounds.Shape = charger
    pcb = clean(doc.BuckPCB.Shape)
    for x,y in BUCK_AXES:
        pcb = clean(pcb.cut(cyl(x,y,1.5,14.45,16.05)).removeSplitter())
    doc.BuckPCB.Shape = pcb

    # The terminal body keeps its prior envelope. Only the PCB-back pin-tail
    # dimensions change, using the measured 1.6 mm and 1.0 mm protrusions.
    terminal_body = max(doc.INATerminals.Shape.Solids,key=lambda s:s.Volume)
    measured_tails = box(12,30,34,39,1.6,3.2)
    logic_tails = box(15.9,26.1,14,15.5,2.2,3.2)
    doc.INATerminals.Shape = compound([terminal_body,measured_tails,logic_tails])

    cover_hardware = doc.addObject("App::DocumentObjectGroup","CoverHardware")
    cover_hardware.Label = "Six M2 heat-set cover joints"
    cover_screws = []
    for name,(x,y,seat,face) in COVER_JOINTS.items():
        insert = brass_insert(x,y,seat)
        screw = union([cyl(x,y,1.0,face-5,face-.90),
                       Part.makeCone(1.95,1.0,.95,V(x,y,-face),V(0,0,1))])
        add_feature(doc,cover_hardware,"I_Cover_"+name,name.replace("_"," ")+" M2 insert",insert,(.91,.66,.27),False)
        add_feature(doc,cover_hardware,"S_Cover_"+name,name.replace("_"," ")+" M2 screw",screw,(.74,.76,.79),False)
        cover_screws.append(screw)

    parts = {i:clean(doc.getObject(f"P{i:02d}").Shape) for i in PARTS}
    if not all(shape.isValid() and len(shape.Solids)==1 for shape in parts.values()):
        raise RuntimeError([(i,shape.isValid(),len(shape.Solids)) for i,shape in parts.items()])
    chassis = compound(doc.getObject(n).Shape for n in ("FrontMotor","RearMotor","Skirts","MastScrews","MastSpigot","IdlerAxles"))
    boards = compound(o.Shape for o in doc.Boards.Group)
    routing = compound(doc.getObject(n).Shape for n in ("USBInsertion","I2CPlug","INATurnedWireRoute","ServoReturnEnvelope","ChargerOutputenvelope"))
    clamps = compound(doc.getObject(n).Shape for n in ("ClampA","ClampE","ClampF","ClampK"))
    lead_sweep = doc.LeadSweepTrial.Shape
    envelope = compound(parts.values())
    hardware_shapes = [o.Shape for o in doc.BoardHardware.Group if o.Name.startswith("S_")]
    hardware = compound([*hardware_shapes,*cover_screws])

    checks = {}
    allowed_a = cyl(*A_ORIGINAL,1.7,-.03,1.1).fuse(cyl(*A_REVISED,1.7,-.03,1.1))
    delta = compound([coupon.cut(coupon_original),coupon_original.cut(coupon)])
    extra = delta.cut(allowed_a).Volume
    checks["coupon_change_outside_A"] = {"gap_mm":0,"overlap_mm3":round(extra,5),"hits":[]}
    checks["revised_A_clearance"] = check(parts[1],cyl(*A_REVISED,1.699,0,2.45))
    for i in (1,2):
        for label,target in (("boards",boards),("chassis",chassis),("routing",routing),("clamps",clamps),("leads",lead_sweep)):
            checks[f"P{i:02d}_vs_{label}"] = check(parts[i],target)
    for (i,a),(j,b) in itertools.combinations(parts.items(),2):
        checks[f"P{i:02d}_vs_P{j:02d}"] = check(a,b)
    for i,(screw,washer,reservation) in enumerate(charger_screws,1):
        checks[f"charger_{i}_screw_and_washer_vs_boards"] = check(compound([screw,washer]),boards)
        checks[f"charger_{i}_screw_vs_printed_parts"] = check(screw,envelope)
        checks[f"charger_{i}_head_clearance"] = check(reservation,envelope)
        x,y = CHARGER_AXES[i-1]
        driver = cyl(x,y,1.35,head_depth,33.0)
        checks[f"charger_{i}_driver_access_cover_off"] = check(driver,compound([chassis,*(p for j,p in parts.items() if j!=6)]))
    for i,screw in enumerate(cover_screws,1):
        checks[f"cover_{i}_screw_vs_printed_parts"] = check(screw,envelope)
        checks[f"cover_{i}_screw_vs_chassis_leads_and_boards"] = check(screw,compound([chassis,lead_sweep,boards]))
    for name in ("FrontLead","RearLead"):
        b = doc.getObject(name).Shape.BoundBox
        mask = box(b.XMin,b.XMax,b.YMin,b.YMax,15,40)
        checks[name+"_15mm_depth_limit"] = check(mask,compound([envelope,boards,hardware,clamps]))
    stationary = compound([*(p for i,p in parts.items() if i!=6),boards,chassis,lead_sweep,routing,clamps,*hardware_shapes])
    for offset in (.5,1,2,3,4,5,7,9,12,15,18,21,24,28,33,38):
        checks[f"cover_drop_{offset}"] = check(parts[6].translated(V(0,0,-offset)),stationary)

    receiver_checks = {}
    axes = [(f"Charger_{i}",x,y,CHARGER_SEAT,3.6,1) for i,(x,y) in enumerate(CHARGER_AXES,1)]
    axes.extend(("Cover_"+n,x,y,seat,4.3,1) for n,(x,y,seat,_) in COVER_JOINTS.items())
    for obj in doc.BoardHardware.Group:
        if obj.Name.startswith("I_") and not obj.Name.startswith("I_USB_Direct_"):
            b = obj.Shape.BoundBox
            on_tray = obj.Name.startswith("I_Buck")
            axes.append((obj.Name[2:],b.Center.x,b.Center.y,-b.ZMin,3.6 if on_tray else 4.3,2 if on_tray else 1))
    for name,x,y,seat,depth,number in axes:
        body = parts[number]
        bore = cyl(x,y,1.35,seat-3,seat)
        floor = cyl(x,y,1.35,seat-depth-.25,seat-depth-.05)
        receiver_checks[name] = {"bore_clear":check(body,bore)["overlap_mm3"]<=.001,
                                 "floor_fraction":round(min(1,body.common(floor).Volume/floor.Volume),3)}

    failed = [n for n,ct in checks.items() if ct["overlap_mm3"]>.001]
    failed.extend(n for n,c in receiver_checks.items() if not c["bore_clear"] or c["floor_fraction"]<.98)
    meshes = {}
    for i,name in PARTS.items():
        shape = parts[i].copy()
        if i in (1,2):
            shape.rotate(V(0,0,0),V(1,0,0),180)
        b = shape.BoundBox
        shape.translate(V(-b.XMin,-b.YMin,-b.ZMin))
        mesh = MeshPart.meshFromShape(Shape=shape,LinearDeflection=.045,AngularDeflection=.2)
        b = mesh.BoundBox
        valid = mesh.isSolid() and b.XMax<=220 and b.YMax<=220 and b.ZMax<=250
        meshes[name] = {"closed":valid,"size_xyz_mm":[round(n,3) for n in (b.XLength,b.YLength,b.ZLength)]}
        if valid:
            mesh.write(str(OUT/(name+".stl")))
        else:
            failed.append(name+" mesh")

    doc.recompute()
    if App.GuiUp:
        doc.P06.Visibility = False
        view = Gui.activeDocument().activeView()
        z = V(.54,-.37,-1).normalize()
        x = V(0,0,1).cross(z).normalize()
        view.setCameraOrientation(App.Rotation(x,z.cross(x).normalize(),z,"ZXY").Q)
        view.fitAll()
    doc.saveAs(str(OUT/"Gladiator_V3_R8_Measured_Board_Mounts.FCStd"))
    if App.GuiUp:
        Gui.updateGui()
        view.saveImage(str(OUT/"R8_Measured_Board_Mounts.png"),1550,1180,"Current")
    save_coupon(coupon)
    report = {"charger_xy_mm":CHARGER_AXES,"buck_xy_mm":BUCK_AXES,"charger_pcb_thickness_trial_mm":CHARGER_PCB_THICKNESS,
              "ina_backside_terminal_mm":1.6,"ina_backside_logic_mm":1.0,"m2_board_inserts":11,"m2_cover_inserts":6,
              "A_chassis_xy_original_mm":A_ORIGINAL,"A_chassis_xy_revised_mm":A_REVISED,
              "A_shift_xy_mm":[A_SHIFT.x,A_SHIFT.y],
              "parts":meshes,"receivers":receiver_checks,"checks":checks,"failed_checks":failed}
    (OUT/"measured-board-mount-validation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("MEASURED_MOUNTS_RESULT",failed,flush=True)
    if App.GuiUp and os.environ.get("GLADIATOR_MEASURED_BATCH")=="1":
        App.closeDocument(doc.Name)
        Gui.getMainWindow().close()


main()
