# freecadcmd mesh_export.py : global-placement meshes of the body v3 concept for the web viewer (mm, FreeCAD frame)
import FreeCAD as App, json, struct, os
HERE = "/home/buralien/projects/gladiator-cad/cad/body-v3/archive/concept-20261125/"
doc = App.openDocument(HERE + "Gladiator_V3_Experimental.FCStd")
SHELL = ("Rear_Hood", "Front_Left", "Front_Right", "Lens_Plate", "Tablet_", "Letters_", "Scutum_", "Aquila_")
NEW = ("Hub_", "Pod_", "Speaker", "Amp_", "Fuse_", "USB_", "Ultrasonic_", "Beam_", "Need_", "Cassette_", "Keepout_", "ThirdDeck_", "Encoder_", "Liftoff_", "Harness_", "Cover_", "Spare_")


def desc(o, acc):
    for c in getattr(o, "Group", []) or []:
        if c not in acc:
            acc.add(c)
            desc(c, acc)
    return acc


wires = set()
for g in doc.Objects:
    if g.Label.startswith("03 - Individual parametric conductors"):
        desc(g, wires)
objs, blob = [], bytearray()
for o in doc.Objects:
    if not o.isDerivedFrom("Part::Feature") or o.TypeId == "PartDesign::CoordinateSystem" or o.Name.startswith("Ghost_"):
        continue
    try:
        if o.Shape.isNull() or o.Shape.Volume < 0.5:
            continue
    except Exception:
        continue
    lab = o.Label
    if o.Name.startswith(NEW):
        tag = "new"
    elif o in wires:
        tag = "wire"
    elif lab.startswith(SHELL):
        tag = "shell"
    elif lab.startswith("Hood_Speaker") or "Breadboard" in lab:
        tag = None
    elif o.Visibility:
        tag = "body"
    else:
        tag = None
    if tag is None:
        continue
    s = o.Shape.copy()
    s.Placement = o.getGlobalPlacement()
    if o.Name.startswith("Harness"):
        cs = [sol.CenterOfMass for sol in s.Solids if sol.Faces and sol.Faces[0].Surface.__class__.__name__ == "Sphere"]
        objs.append(dict(n=o.Name, l=lab, t="harness", pts=[[round(c.x, 2), round(c.y, 2), round(c.z, 2)] for c in cs]))
        continue
    if tag == "body" and s.BoundBox.ZMin > 112:
        tag = "head"
    try:
        tol = 5.0 if tag == "wire" else 0.6 if (tag == "head" or o.Name.startswith("Harness")) else 0.35
        pts, tris = s.tessellate(tol, True)
    except Exception:
        continue
    if not tris:
        continue
    p0 = len(blob)
    for p in pts:
        blob += struct.pack("<3f", p.x, p.y, p.z)
    i0 = len(blob)
    for t in tris:
        blob += struct.pack("<3I", *t)
    objs.append(dict(n=o.Name, l=lab, t=tag, p=[p0, len(pts)], i=[i0, len(tris)]))
open(HERE + "viewer_mesh.bin", "wb").write(blob)
json.dump(objs, open(HERE + "viewer_mesh.json", "w"))
print("objects", len(objs), "bytes", len(blob), {t: sum(1 for x in objs if x["t"] == t) for t in ("new", "body", "head", "shell", "wire")})
