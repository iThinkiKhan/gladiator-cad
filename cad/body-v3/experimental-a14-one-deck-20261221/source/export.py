import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib10 import *
import MeshPart
d=A.openDocument(os.environ["ROOT"]+"/Gladiator_A14_One_Deck.FCStd",True); r=lambda a,x:A.Rotation(V(*a),x); UP,FL=r((0,0,1),0),r((1,0,0),180)
L=[("01_Spine_x1","Spine",FL),("02_Sponson_Left_x1","Sponson_L",UP),("03_Sponson_Right_x1","Sponson_R",UP),("04_Track_Skirt_x2","Skirt_L",r((0,1,0),-90)),("05_Center_Lid_x1","Battery_Lid",FL),("07_Sponson_Lid_Left_x1","Main_Lid_L",FL),("08_Sponson_Lid_Right_x1","Main_Lid_R",FL),("09_Nose_Lid_Left_x1","Nose_Lid_L",FL),("10_Nose_Lid_Right_x1","Nose_Lid_R",FL),("11_Front_Deck_Plate_x1","Front_Deck_Plate",FL),("12_Driver_Bracket_Lower_x2","Cradle_L1",r((1,0,0),70)),("13_Driver_Bracket_Upper_x2_SUPPORT","Cradle_L2",r((1,0,0),90)),("16_Front_Panel_x1","Front_Panel",r((1,0,0),-90)),("17_Rear_Panel_x1","Rear_Panel",r((1,0,0),90)),("24_Corner_Bumper_x4","Bumper_Rear_L",UP),("26_Front_Grille_Left_x1","Grille_Plate_Front_L",r((1,0,0),90)),("27_Front_Grille_Right_x1","Grille_Plate_Front_R",r((1,0,0),90)),("28_USB_Cover_x1","Port_Plate_Rear_L",r((1,0,0),-90)),("29_Charge_Port_Plate_x1","Port_Plate_Rear_R",r((1,0,0),-90)),("30_Pi_Tray_x1","Pi_Tray",UP)]
if os.environ.get("ONLY"): L=[q for q in L if q[0][:2] in os.environ["ONLY"].split(",")]
i,n=map(int,os.environ.get("SHARD","0/1").split("/"))
for f,k,o in L[i::n]:
    s=d.getObject(k).Shape.copy(); s.Placement=A.Placement(V(0,0,0),o).multiply(s.Placement)
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.02,AngularDeflection=.25); b=m.BoundBox; m.translate(-b.XMin,-b.YMin,-b.ZMin); b=m.BoundBox; m.write(os.environ["ROOT"]+"/stl/"+f+".stl")
    ok=len(s.Solids)==1 and abs(m.Volume-s.Volume)<max(.004*s.Volume,3) and m.isSolid() and not m.hasNonManifolds() and not m.hasSelfIntersections() and m.countComponents()==1
    print("GG %s %.1f x %.1f x %.1f cad %.0f mesh %.0f"%(f,b.XMax,b.YMax,b.ZMax,s.Volume,m.Volume),"OK" if ok else "<<<< FAIL",flush=True)
if i==0 and not os.environ.get("ONLY"):
    def same(a,b,rot):
        q=d.getObject(a).Shape.copy(); q.rotate(V(39.5,70.5,0),V(0,0,1),rot) ; t=d.getObject(b).Shape; print("GG same print",a,b,"%.2f mm3 different"%(q.cut(t).Volume),flush=True)
    same("Bumper_Rear_L","Bumper_Front_R",180); same("Skirt_L","Skirt_R",180)
    q=d.Bumper_Rear_L.Shape.copy(); q.rotate(V(-61.5,-25.5,0),V(0,0,1),-90); q.translate(V(0,192,0)); print("GG same print Bumper_Rear_L Bumper_Front_L %.2f mm3 different"%q.cut(d.Bumper_Front_L.Shape).Volume)
