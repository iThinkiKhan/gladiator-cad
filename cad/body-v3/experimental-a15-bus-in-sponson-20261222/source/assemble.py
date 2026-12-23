import FreeCAD as A, FreeCADGui as G, Part, json, os, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"; OUT=os.environ["OUT"]+"/"
def say(*a): open(OUT+"assemble.txt","a").write("GG "+" ".join(map(str,a))+"\n")
LAB={"Bus_Rail":"I2C data rail, SDA and SCL, 9.5 x 9.25, cut to 41 mm","Bus_Plug_Room":"Room for Dupont plugs on the rail","IMU_Plug_Room":"Room for BNO plugs and wire bend","IMU_Board":"BNO085, flat, chip up, header to the robot left"}
def go():
    d=A.openDocument(os.environ["BASE"]); J=json.load(open(OUT+"parts_a15.json"))
    for n in J["remove"]: d.removeObject(n)
    for n in J["new"]:
        s=Part.Shape(); s.importBrep(OUT+n+".brep"); o=d.getObject(n)
        if not o:
            o=d.addObject("Part::Feature",n); d.getObject("G12_Screws" if n[:2] in("S_","I_") else "G05_Electronics").addObject(o); o.Label=n.replace("_"," ")
            o.ViewObject.ShapeColor=(.82,.59,.24) if n[:2]=="I_" else (.72,.75,.79) if n[:2]=="S_" else (.93,.93,.90); o.ViewObject.LineWidth=1
        o.Placement=A.Placement(); o.Shape=s
        if n in LAB: o.Label=LAB[n]
    for n in ("Bus_Plug_Room","IMU_Plug_Room"): d.getObject(n).ViewObject.Transparency=65; d.getObject(n).ViewObject.Visibility=False
    d.getObject("IMU_Board").ViewObject.ShapeColor=(.35,.20,.55)
    d.READ_ME.Text="A15 | I2C RAIL AND BNO IN THE LEFT SPONSON\n\nProposal on A14. See README.md in the A15 folder.\n"; d.Label="Gladiator A15 | Bus in the sponson"; d.recompute(); d.saveAs(R+"Gladiator_A15_Bus_In_Sponson.FCStd")
    F=[o for o in d.Objects if o.TypeId=="Part::Feature"]; say("objects",len(d.Objects),"invalid",[o.Name for o in d.Objects if not o.isValid()],"bad shapes",[o.Name for o in F if not o.Shape.isNull() and not o.Shape.isValid()])
    G.getMainWindow().resize(1700,1250); v=G.getDocument(d.Name).activeView()
    def vis(ns,on):
        for o in ns: o.ViewObject.Visibility=on
    vis([o for o in F if o.Name.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check","C6_Plug","USB_Plug","Brackets")) or any(g.Name in("G06_Mast","G07_Head") for g in o.InList) or o.Name in("Mast_Tube","Neck")],False)
    def shot(name,dr,c,h):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*900)); q.focalDistance.setValue(900); q.height.setValue(h); G.updateGui(); v.saveImage(R+"pictures/"+name+".png",1500,1050,"White")
    shot("rear_closed",(-.6,1,-.5),(39.5,70,30),260)
    top=[o for o in F if o.Name.startswith(("Main_Lid_L","S_Main_lid_L","Sponson_L_Mount","Nose_Lid_L","Cradle_L","Driver_L","Heatsink_L","S_Driver_bracket_L"))]; vis(top,False)
    shot("left_sponson_top",(.001,.02,-1),(-24,85,40),110)
    shot("left_sponson_open",(.75,.75,-1.0),(-24,92,35),105)
    vis([d.Bus_Plug_Room,d.IMU_Plug_Room],True); shot("left_sponson_plug_room",(.75,.75,-1.0),(-24,92,35),105); vis([d.Bus_Plug_Room,d.IMU_Plug_Room],False)
    keep={"Rear_Panel","Switch","Switch_Keeper","Antenna"}; vis([o for o in F if o.Name not in keep and not o.Name.startswith(("S_Rear_","S_Switch"))],False); shot("rear_panel_inside",(.35,-1,-.3),(39.5,-6,30),95)
try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
