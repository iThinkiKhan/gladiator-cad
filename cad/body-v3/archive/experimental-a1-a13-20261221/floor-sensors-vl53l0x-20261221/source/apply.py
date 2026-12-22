# SRC -> DST: put the new pods and VL53L0X boards in. Needs the GUI (colours are lost otherwise).
import sys,os,traceback; sys.path.insert(0,os.environ["SRCDIR"])
import FreeCADGui as G
from pod import *
def say(*a): open(os.environ["LOG"],"a").write(" ".join(map(str,a))+"\n")
def go():
    d=A.openDocument(os.environ["SRC"]); G.getMainWindow().resize(1700,1250); n0=len(d.Objects)
    ref={o.Name:round(o.Shape.Volume,3) for o in d.Objects if o.TypeId=="Part::Feature"}; vis={o.Name:o.ViewObject.Visibility for o in d.Objects}
    P,B=pod(),board()
    for n in ("Front_L","Front_R","Rear_L","Rear_R"):
        o=d.getObject("Pod_"+n); pl=o.Placement; o.Shape=P; o.Placement=pl
        t=d.getObject("ToF_"+n); t.Shape=B; t.Placement=pl.multiply(PB); t.ViewObject.ShapeColor=(.10,.10,.12)
        t.Label=t.Label.split(" floor")[0].split(" drop-off")[0]+" drop-off sensor | VL53L0X board 25 x 10.9 (listing size)"
        for i in (0,1):
            for pre,f,col,lab in (("S_",screw,(.72,.75,.79),"M2 x 5"),("I_",insert,(.82,.59,.24),"M2 heat-set insert, 0.5 below the seat")):
                nm=pre+"Drop_sensor_%s_%d"%(n,i+1); x=d.getObject(nm)
                if not x:
                    x=d.addObject("Part::Feature",nm); d.getObject("G12_Screws").addObject(x); x.ViewObject.ShapeColor=col; x.ViewObject.LineWidth=1
                x.Shape=f(i); x.Placement=pl.multiply(PB); x.Label="Drop-off sensor board "+n.replace("_"," ")+" no. %d, "%(i+1)+lab+(" screw" if pre=="S_" else "")
    r=d.getObject("READ_ME")
    if r and "VL53L0X" not in r.Text: r.Text=r.Text.rstrip("\n")+"\n\n2026-12-21: four VL53L0X drop-off sensors fitted, pods redrawn. See cad/body-v3/floor-sensors-vl53l0x-20261221/README.md\n"
    d.recompute(); d.saveAs(os.environ["DST"])
    ch=[k for k,v in ref.items() if abs(d.getObject(k).Shape.Volume-v)>.002]
    say("objects",n0,len(d.Objects),"changed",ch,"vis changed",[k for k,v in vis.items() if d.getObject(k).ViewObject.Visibility!=v])
    pic=os.environ.get("PIC")
    if not pic: return
    A.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("UseNavigationAnimations",False); v=G.getDocument(d.Name).activeView(); shp=[o for o in d.Objects if o.TypeId=="Part::Feature"]
    def shot(name,dr,c,h):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); G.updateGui(); rot=A.Rotation(r,r.cross(e),-e,"ZXY")
        q=v.getCameraNode(); q.orientation.setValue(*rot.Q); q.position.setValue(*(V(*c)-e*900)); q.focalDistance.setValue(900); q.nearDistance.setValue(1); q.farDistance.setValue(3000); q.height.setValue(h); G.updateGui(); v.saveImage(pic+"/"+name+".png",1500,1050,"White")
    for o in shp:
        if o.Name.startswith(("Tool_","Encoder_Shim","Foot_Check")): o.ViewObject.Visibility=False
    for g in ("BEAMS","G11_Beams"):
        if d.getObject(g): d.getObject(g).ViewObject.Visibility=True
    for o in shp:
        if o.Name.startswith("Beam_"): o.ViewObject.Visibility=True; o.ViewObject.Transparency=80
    shot("robot_with_beams",(-1,-1.1,-.45),(39.5,70,10),420)
    for o in shp: o.ViewObject.Visibility=o.Name in("Pod_Front_L","ToF_Front_L") or "Drop_sensor_Front_L" in o.Name
    t=d.getObject("ToF_Front_L"); c=d.Pod_Front_L.Placement.multVec(V(0,1.2,5))
    shot("pod_front",(0,-1,.55),tuple(c),42)
    shot("pod_back",(-.35,1,-.75),tuple(c),42)
    k=t.Placement
    def up(n,z): o=d.getObject(n); o.Placement=k.multiply(A.Placement(V(0,0,z),A.Rotation()))
    up("ToF_Front_L",14)
    for i in "12": up("S_Drop_sensor_Front_L_"+i,24); up("I_Drop_sensor_Front_L_"+i,6)
    shot("board_and_inserts",(-.55,1,-.35),tuple(c+V(0,-7,8)),62)
try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
