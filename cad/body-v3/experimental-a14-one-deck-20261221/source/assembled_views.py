import FreeCAD as A, FreeCADGui as G, os, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"
def go():
    d=A.openDocument(R+"Gladiator_A14_One_Deck.FCStd"); G.getMainWindow().resize(1700,1250); v=G.getDocument(d.Name).activeView()
    for o in d.Objects:
        if o.TypeId!="Part::Feature": continue
        if o.Name.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check","Plug_Room","C6_Plug","USB_Plug","S3_Plugs")) or o.Name=="Brackets": o.ViewObject.Visibility=False
        if any(g.Name in("G06_Mast","G07_Head") for g in o.InList): o.ViewObject.Visibility=True
    for n in ("G06_Mast","G07_Head"): d.getObject(n).ViewObject.Visibility=True
    def shot(name,dr,h,c=(39.5,70,113)):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*1500)); q.focalDistance.setValue(1500); q.height.setValue(h); G.updateGui(); v.saveImage(R+"pictures/"+name+".png",1500,1400,"White")
    shot("assembled_front",(.75,-1,-.45),385); shot("assembled_rear",(-.75,1,-.45),385); shot("assembled_side",(-1,-.001,-.03),350); shot("assembled_head_on",(0,-1,-.04),350)
try: go(); m="ok"
except Exception: m=traceback.format_exc()
open(os.environ["OUT"]+"/as.txt","w").write(m); os._exit(0)
