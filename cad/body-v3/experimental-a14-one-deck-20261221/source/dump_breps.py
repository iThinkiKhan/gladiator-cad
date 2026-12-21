import FreeCAD as A,os
d=A.openDocument("/home/buralien/scratch_claude/a14/a13.FCStd",True); os.makedirs("br",exist_ok=True)
for o in d.Objects:
    if o.TypeId=="Part::Feature" and not o.Shape.isNull(): o.Shape.exportBrep("br/"+o.Name+".brep")
