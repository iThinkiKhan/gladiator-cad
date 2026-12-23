"""Export the A18 spine, printed top face down like A14. Env: B = Spine.brep, R = A18 folder."""
import FreeCAD as A, Part, MeshPart, os
s=Part.Shape(); s.importBrep(os.environ["B"]); s.rotate(A.Vector(39.5,70,30),A.Vector(1,0,0),180)
m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.02,AngularDeflection=.25); b=m.BoundBox; m.translate(-b.XMin,-b.YMin,-b.ZMin); b=m.BoundBox; m.write(os.environ["R"]+"/stl/01_Spine_x1.stl")
ok=len(s.Solids)==1 and s.isValid() and abs(m.Volume-s.Volume)<max(.004*s.Volume,3) and m.isSolid() and not m.hasNonManifolds() and not m.hasSelfIntersections() and m.countComponents()==1
print("GG 01 %.1f x %.1f x %.1f cad %.0f mesh %.0f"%(b.XMax,b.YMax,b.ZMax,s.Volume,m.Volume),"OK" if ok else "<<<< FAIL",flush=True)
