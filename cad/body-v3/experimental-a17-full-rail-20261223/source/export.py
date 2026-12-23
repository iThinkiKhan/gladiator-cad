"""Export the A17 left sponson, printed floor down. Env: M = A17 FCStd, R = A17 folder."""
import FreeCAD as A, MeshPart, os
d=A.openDocument(os.environ["M"]); s=d.Sponson_L.Shape.copy()
m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.02,AngularDeflection=.25); b=m.BoundBox; m.translate(-b.XMin,-b.YMin,-b.ZMin); b=m.BoundBox; m.write(os.environ["R"]+"/stl/02_Sponson_Left_x1.stl")
ok=len(s.Solids)==1 and s.isValid() and abs(m.Volume-s.Volume)<max(.004*s.Volume,3) and m.isSolid() and not m.hasNonManifolds() and not m.hasSelfIntersections() and m.countComponents()==1
print("GG 02 %.1f x %.1f x %.1f cad %.0f mesh %.0f"%(b.XMax,b.YMax,b.ZMax,s.Volume,m.Volume),"OK" if ok else "<<<< FAIL",flush=True)
