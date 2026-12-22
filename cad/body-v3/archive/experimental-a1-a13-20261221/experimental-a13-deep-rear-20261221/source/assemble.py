import FreeCAD as A, FreeCADGui as G, Part, json, os, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"; OUT=os.environ["OUT"]+"/"
def say(*a): open(OUT+"assemble.txt","a").write(" ".join(map(str,a))+"\n")
def go():
    d=A.openDocument(os.environ["BASE"]); G.getMainWindow().resize(1700,1250); P=json.load(open(OUT+"new.json"))
    for n in P["gone"]:
        if d.getObject(n): d.removeObject(n)
    LAB={"Rear_Panel":"Rear panel, 10 mm deeper, holds breadboard, switch, antenna (print 1)","C6_Wall_Holder":"C6 wall holder, left sponson (print 1)","C6_Board":"XIAO ESP32-C6, on edge, USB forward","C6_Plug_Room":"Room for C6 Dupont and USB plugs"}
    col={"C6_Wall_Holder":(.93,.55,.13),"C6_Board":(.10,.55,.30),"C6_Plug_Room":(.35,.65,.90)}
    for n in P["new"]:
        s=Part.Shape(); s.importBrep(OUT+n+".brep"); o=d.getObject(n)
        if not o:
            o=d.addObject("Part::Feature",n); d.getObject("G12_Screws" if n[:2] in("S_","I_") else "G01_Body" if n=="C6_Wall_Holder" else "G05_Electronics").addObject(o)
            o.ViewObject.ShapeColor=col.get(n,(.82,.59,.24) if n[:2]=="I_" else (.72,.75,.79)); o.ViewObject.LineWidth=1; o.Label=n.replace("_"," ")
        o.Placement=A.Placement(); o.Shape=s; o.Label=LAB.get(n,o.Label)
    d.C6_Plug_Room.ViewObject.Transparency=65; d.C6_Plug_Room.ViewObject.Visibility=False
    d.READ_ME.Text="A13 | DEEPER REAR PANEL\n\nBased on A12. See README.md in the A13 folder.\n"; d.Label="Gladiator A13 | Deeper rear panel"; d.recompute(); d.saveAs(R+"Gladiator_A13_Deep_Rear.FCStd")
    say("objects",len(d.Objects),"invalid",[o.Name for o in d.Objects if not o.isValid()])
    v=G.getDocument(d.Name).activeView(); shp=[o for o in d.Objects if o.TypeId=="Part::Feature"]
    for o in shp:
        if o.Name.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check")) or any(g.Name in("G06_Mast","G07_Head") for g in o.InList) or o.Name in("Mast_Tube","Neck"): o.ViewObject.Visibility=False
    def shot(name,dr,c,h):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*900)); q.focalDistance.setValue(900); q.height.setValue(h); G.updateGui(); v.saveImage(R+"pictures/"+name+".png",1500,1050,"White")
    shot("rear_closed",(.45,1,-.35),(39.5,0,40),170)
    shot("rear_side",(-1,.12,-.1),(39.5,20,45),150)
    mv=("Rear_Panel","Breadboard","IMU_Board","Plug_Room","Antenna","Switch","S_Breadboard","I_Breadboard","S_Switch","I_Switch","S_Rear")
    for o in shp:
        if o.Name.startswith(mv): o.Placement=A.Placement(V(0,-75,0),A.Rotation()).multiply(o.Placement)
    d.Plug_Room.ViewObject.Visibility=False
    shot("panel_off",(.75,1,-.45),(39.5,-30,40),185)
    for o in shp: o.ViewObject.Visibility=o.Name.startswith(mv) and o.Name!="Antenna" and not o.Name.startswith("S_Rear")
    d.Rear_Panel.ViewObject.ShapeColor=(.55,.57,.60); d.Plug_Room.ViewObject.Visibility=False
    shot("panel_inside",(-.45,-1,-.45),(39.5,-83,25),95)
try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
