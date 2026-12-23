import FreeCAD as A, FreeCADGui as G, Part, json, os, glob, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"; O=os.environ["OUT"]+"/"; W=os.environ["WORK"]+"/"
def say(*a): open(W+"a17.txt","a").write("GG "+" ".join(map(str,a))+"\n")
LAB={"Bus_Rail":"I2C data rail, SDA and SCL, 82.5 x 9.5 x 9.25, uncut, rear end under the S3","IMU_Board":"BNO085, flat, chip up, header to the robot left"}
def go():
    d=A.openDocument(os.environ["BASE"]); n0=len(d.Objects)
    for f in glob.glob(O+"*.brep"):
        n=os.path.basename(f)[:-5]; o=d.getObject(n); assert o,n; s=Part.Shape(); s.importBrep(f); o.Placement=A.Placement(); o.Shape=s
        if n in LAB: o.Label=LAB[n]
    for k,(w,p) in json.load(open(W+"short_notch.json")).items():
        o=d.getObject("Run_"+"".join(c if c.isalnum() else "_" for c in k))
        if o: P=[V(*q) for q in p]; P=[a for i,a in enumerate(P) if i==0 or a.distanceToPoint(P[i-1])>.01]; o.Shape=Part.makePolygon(P)
    d.READ_ME.Text="A17 | FULL I2C RAIL, UNCUT\n\nProposal on A16. See README.md in the A17 folder.\n"; d.recompute(); d.saveAs(R+"Gladiator_A17_Full_Rail.FCStd")
    F=[o for o in d.Objects if o.TypeId=="Part::Feature"]; say("objects",n0,len(d.Objects),"invalid",[o.Name for o in d.Objects if not o.isValid()])
    G.getMainWindow().resize(1700,1250); v=G.getDocument(d.Name).activeView()
    def vis(ns,on):
        for o in ns: o.ViewObject.Visibility=on
    def shot(name,dr,c,h):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*900)); q.focalDistance.setValue(900); q.height.setValue(h); G.updateGui(); v.saveImage(R+"pictures/"+name+".png",1500,1050,"White")
    vis([o for o in F if o.Name.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check","USB_Plug","Pi_Plug_Room","Brackets","S3_Plugs","Run_","Bus_Plug","IMU_Plug","Main_Lid_L","S_Main_lid_L","Sponson_L_Mount","Nose_Lid_L","Cradle_L","Driver_L","Heatsink_L","S_Driver_bracket_L")) or any(g.Name in("G06_Mast","G07_Head") for g in o.InList) or o.Name in("Mast_Tube","Neck")],False)
    shot("open_sponson",(.75,.75,-1.0),(-26,85,35),130)
    vis([d.Bus_Plug_Room,d.IMU_Plug_Room],True); d.Bus_Plug_Room.ViewObject.Transparency=d.IMU_Plug_Room.ViewObject.Transparency=60; shot("plug_room",(.75,.75,-1.0),(-26,85,35),130); vis([d.Bus_Plug_Room,d.IMU_Plug_Room],False)
    d.S3.ViewObject.Transparency=70; d.Bus_Rail.ViewObject.ShapeColor=(1.,.85,.35); shot("top_s3_see_through",(.001,.02,-1),(-28,72,40),135)
try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
