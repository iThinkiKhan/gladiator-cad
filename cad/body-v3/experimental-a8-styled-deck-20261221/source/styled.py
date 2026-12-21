"""Apply the attached A3 style cuts to the A7 review assembly."""
from deck import *

PROJECT = Path(__file__).resolve().parents[1]
A7_MODEL = WORK / "Gladiator_A7_Closed_Deck.FCStd"
A3_MODEL = PROJECT.parent / "experimental-a2-20261220/print-build/A3/Gladiator_A3_Body/Gladiator_A3_27.FCStd"
TRANSFER = ("Skirt_L", "Skirt_R", "Battery_Lid", "Front_Panel", "Rear_Panel")


def original_doc():
    return A.openDocument(str(A7_MODEL))


def reference_shape(name):
    p = PROJECT / "style_reference" / (name+".brep")
    shape = Part.Shape()
    shape.importBrep(str(p))
    assert shape.isValid(), name
    return shape


def transfer_styles(doc):
    a3 = A.openDocument(str(A3_MODEL))
    revised = {}
    for name in TRANSFER:
        source = a3.getObject(name).Shape
        styled = reference_shape(name)
        available = doc.getObject(name).Shape
        lost = source.copy().cut(styled.copy())
        assert abs(lost.Volume + styled.Volume - source.Volume) < 0.08, name
        revised[name] = available.copy().cut(lost.copy()).removeSplitter()
        print("Attachment",name,"available cut",round(lost.Volume,3),
              "actual",round(available.Volume-revised[name].Volume,3),flush=True)
    A.closeDocument(a3.Name)
    return revised


def bevel_along_edge(axis, coordinate, outward, start, end, depth):
    # A 45-degree chamfer with a taper at each end. The chamfer fades
    # before reaching the full-thickness lands around the lid screws.
    def profile(station, depth):
        a, b = coordinate - outward*depth, coordinate + outward*1.2
        coords = [(b,TOP+1.2), (a-outward*1.2,TOP+1.2), (b,TOP-depth-1.2)]
        if axis == "Y":
            pts = [V(p,station,z) for p,z in coords]
        else:
            pts = [V(station,p,z) for p,z in coords]
        return Part.Wire(Part.makePolygon(pts+[pts[0]]).Edges)
    stations = [(start,.025),(start+3.5,depth),(end-3.5,depth),(end,.025)]
    return Part.makeLoft([profile(t,d) for t,d in stations],True,True)


def lid_styles(doc):
    # A7 has a different outline and screw pattern. Carry over the A3
    # 1.6 mm visual break without moving any deck seams or screw seats.
    out = {}
    for side in ("L","R"):
        for role in ("Main","Nose"):
            name = f"{role}_Lid_{side}"
            q = doc.getObject(name).Shape
            if role == "Main":
                cuts = [bevel_along_edge("Y",-59.75,-1,2,91.5,1.6),
                        bevel_along_edge("X",-12.35,-1,-53,-2.8,1.6)]
            else:
                cuts = [bevel_along_edge("Y",-59.75,-1,113.2,141.5,1.6),
                        bevel_along_edge("X",152.75,1,-47,-13,1.6)]
            out[name] = q.copy().cut([hand(k,side) for k in cuts]).removeSplitter()
    return out


def build(doc):
    return transfer_styles(doc) | lid_styles(doc)


def verify(doc, updates):
    protected = [(o.Name,o.Shape) for o in doc.Objects
                 if o.TypeId=="Part::Feature" and (o.Name.startswith(("S_","I_","Cassette_Insert_"))
                 or "_Fastener_" in o.Name or "_Insert_" in o.Name or "_Mount_" in o.Name
                 or o.Name in ("Stud_M3","Washer_M3","Wing_nut_M3",
                               "Equipment_Tray","Speaker_Strap","Speaker"))]
    for name,shape in updates.items():
        old = doc.getObject(name).Shape
        assert shape.isValid() and len(shape.Solids)==1,name
        diff = old.copy().cut(shape.copy())
        removed = old.Volume-shape.Volume
        assert removed>1 and abs(diff.Volume-removed)<0.06,(name,removed,diff.Volume)
        assert not collisions(diff,protected),(name,collisions(diff,protected))
        near = min((diff.distToShape(s)[0],n) for n,s in protected if s.BoundBox.isValid())
        print(name,f"{removed:.2f} mm3 removed",f"nearest protected geometry {near[0]:.2f} mm ({near[1]})",flush=True)
    print("All nine parts are valid inside their A7 outlines. No fasteners or mating equipment intersect the style cuts.",flush=True)


if __name__=="__main__":
    d=original_doc()
    verify(d,build(d))
