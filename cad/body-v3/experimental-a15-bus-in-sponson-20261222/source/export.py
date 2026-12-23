import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import MeshPart
for f,k,o in (("02_Sponson_Left_x1","Sponson_L",A.Rotation()),("17_Rear_Panel_x1","Rear_Panel",A.Rotation(V(1,0,0),90))):
    s=Part.Shape(); s.importBrep(os.environ["OUT"]+"/"+k+".brep"); s.Placement=A.Placement(V(0,0,0),o)
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.02,AngularDeflection=.25); b=m.BoundBox; m.translate(-b.XMin,-b.YMin,-b.ZMin); b=m.BoundBox; m.write(os.environ["ROOT"]+"/stl/"+f+".stl")
    ok=len(s.Solids)==1 and abs(m.Volume-s.Volume)<max(.004*s.Volume,3) and m.isSolid() and not m.hasNonManifolds() and not m.hasSelfIntersections() and m.countComponents()==1
    print("GG %s %.1f x %.1f x %.1f cad %.0f mesh %.0f"%(f,b.XMax,b.YMax,b.ZMax,s.Volume,m.Volume),"OK" if ok else "<<<< FAIL",flush=True)
