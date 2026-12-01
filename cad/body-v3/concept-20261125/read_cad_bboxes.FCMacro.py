import FreeCAD, json, sys
doc=FreeCAD.openDocument("/home/buralien/projects/gladiator-cad/electronics/redesign-20261123/Gladiator_Redesign.FCStd")
out={}
for o in doc.Objects:
    if not hasattr(o,"Shape"): continue
    try:
        s=o.Shape
        if s.isNull() or s.Volume<1: continue
        b=s.BoundBox
    except Exception: continue
    if o.Label.startswith(("W","Port_","Mount_")): continue
    out[o.Label]=[round(b.XMin,1),round(b.YMin,1),round(b.ZMin,1),round(b.XMax,1),round(b.YMax,1),round(b.ZMax,1),o.TypeId]
json.dump(out,open("/home/buralien/scratch_claude/v3concept/bbox.json","w"),indent=0)
print(len(out))
