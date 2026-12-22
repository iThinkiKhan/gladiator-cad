import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import MeshPart
d=A.openDocument(os.environ["ROOT"]+"/Gladiator_A11_Rear_Hub.FCStd"); r=lambda a,x:A.Rotation(V(*a),x)
for f,n,o in [("01_Spine_x1","Spine",r((1,0,0),180)),("14_C6_Carrier_x1","C6_Carrier",r((0,0,1),0)),("15_C6_Clamp_x1","C6_Clamp",r((1,0,0),180)),("17_Rear_Panel_x1","Rear_Panel",r((1,0,0),90)),("23_Rear_Hub_Box_x1","Hub_Box",r((1,0,0),90))]:
    s=d.getObject(n).Shape.copy(); s.Placement=A.Placement(V(0,0,0),o).multiply(s.Placement); zb=s.BoundBox.ZMin
    bed=0; ov=[]
    for q in s.Faces:
        u=q.ParameterRange; nz=q.normalAt((u[0]+u[1])/2,(u[2]+u[3])/2).z
        if nz<-.72:
            if q.BoundBox.ZMax-zb<.01: bed+=q.Area
            elif q.Area>8 and q.Surface.TypeId=="Part::GeomPlane": ov.append("%.0f mm2 %.0fx%.0f at z%.1f"%(q.Area,q.BoundBox.XLength,q.BoundBox.YLength,q.BoundBox.ZMin-zb))
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.02,AngularDeflection=.25); b=m.BoundBox; m.translate(-b.XMin,-b.YMin,-b.ZMin); b=m.BoundBox; m.write(os.environ["ROOT"]+"/stl/"+f+".stl")
    ok=len(s.Solids)==1 and s.Volume>20 and abs(m.Volume-s.Volume)<max(.004*s.Volume,3) and m.isSolid() and not m.hasNonManifolds() and not m.hasSelfIntersections() and m.countComponents()==1
    print("GG %s %.1f x %.1f x %.1f cad %.0f mesh %.0f"%(f,b.XMax,b.YMax,b.ZMax,s.Volume,m.Volume),"OK" if ok else "<<<< FAIL","| bed %.0f mm2 | overhang"%bed,ov[:6],flush=True)
