import FreeCAD as A, FreeCADGui as G, Part, json, os, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"; OUT=os.environ["OUT"]+"/"
def say(*a): open(OUT+"assemble.txt","a").write(" ".join(map(str,a))+"\n")
def go():
    d=A.openDocument(os.environ["A10"]); G.getMainWindow().resize(1700,1250); new=json.load(open(OUT+"new.json"))
    col={"Hub_Box":(.93,.55,.13),"Breadboard":(.93,.93,.90),"IMU_Board":(.45,.25,.65),"Plug_Room":(.35,.65,.90)}
    LAB={"Hub_Box":"Rear hub box | holds the breadboard (print 1)","Breadboard":"Existing breadboard 35.5 x 46.3 (measured)","IMU_Board":"BNO085 IMU, upright","Plug_Room":"Room for Dupont plugs (measured height)","C6_Carrier":"C6 carrier in the S3 sponson (print 1)","C6_Clamp":"C6 clamp bar (print 1)"}
    for n in new:
        s=Part.Shape(); s.importBrep(OUT+n+".brep"); o=d.getObject(n)
        if not o:
            o=d.addObject("Part::Feature",n); d.getObject("G12_Screws" if n[:2] in("S_","I_") else "G01_Body" if n=="Hub_Box" else "G05_Electronics").addObject(o)
            o.ViewObject.ShapeColor=col.get(n,(.82,.59,.24) if n[:2]=="I_" else (.72,.75,.79)); o.ViewObject.LineWidth=1; o.Label=n.replace("_"," ")
        o.Placement=A.Placement(); o.Shape=s; o.Label=LAB.get(n,o.Label)
    d.Plug_Room.ViewObject.Transparency=65; d.Plug_Room.ViewObject.Visibility=False
    d.READ_ME.Text="A11 | REAR HUB REVIEW\n\nBased on A10. See README.md in the A11 folder.\n"; d.Label="Gladiator A11 | Rear hub review"; d.recompute(); d.saveAs(R+"Gladiator_A11_Rear_Hub.FCStd")
    say("objects",len(d.Objects),"invalid",[o.Name for o in d.Objects if not o.isValid()])
    v=G.getDocument(d.Name).activeView(); shp=[o for o in d.Objects if o.TypeId=="Part::Feature"]
    for o in shp:
        if o.Name.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check")) or any(g.Name in("G06_Mast","G07_Head") for g in o.InList) or o.Name in("Mast_Tube","Neck"): o.ViewObject.Visibility=False
    def shot(name,dr,c,h):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*900)); q.focalDistance.setValue(900); q.height.setValue(h); G.updateGui(); v.saveImage(R+"pictures/"+name+".png",1500,1050,"White")
    shot("rear_closed",(.45,1,-.35),(39.5,0,40),170)
    for n in ("Hub_Box","Breadboard","IMU_Board","Plug_Room","S_Hub_box_1","S_Hub_box_2","S_Hub_box_3"): o=d.getObject(n); o.Placement=A.Placement(V(0,-70,0),A.Rotation()).multiply(o.Placement)
    shot("hub_box_off",(.75,1,-.45),(39.5,-30,35),170)
    keep=("Hub_Box","Breadboard","IMU_Board","Plug_Room")
    for o in shp: o.ViewObject.Visibility=o.Name in keep
    shot("hub_inside",(-.6,-1,-.35),(38,-78,25),85)
try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
