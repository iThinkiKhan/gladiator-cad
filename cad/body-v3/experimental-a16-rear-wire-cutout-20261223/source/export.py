"""Export the A16 rear panel for printing, outside face down. Env: M = A16 FCStd, R = A16 folder."""
import FreeCAD as A, MeshPart, os
V=A.Vector; d=A.openDocument(os.environ["M"]); s=d.Rear_Panel.Shape.copy(); s.Placement=A.Placement(V(0,0,0),A.Rotation(V(1,0,0),90))*s.Placement
m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.02,AngularDeflection=.25); b=m.BoundBox; m.translate(-b.XMin,-b.YMin,-b.ZMin); b=m.BoundBox; m.write(os.environ["R"]+"/stl/17_Rear_Panel_x1.stl")
ok=len(s.Solids)==1 and s.isValid() and abs(m.Volume-s.Volume)<max(.004*s.Volume,3) and m.isSolid() and not m.hasNonManifolds() and not m.hasSelfIntersections() and m.countComponents()==1
print("GG 17 %.1f x %.1f x %.1f cad %.0f mesh %.0f"%(b.XMax,b.YMax,b.ZMax,s.Volume,m.Volume),"OK" if ok else "<<<< FAIL","| objects",len(d.Objects),"invalid",[o.Name for o in d.Objects if not o.isValid()])
