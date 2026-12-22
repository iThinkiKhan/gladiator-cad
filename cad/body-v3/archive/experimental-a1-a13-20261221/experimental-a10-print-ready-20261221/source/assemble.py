"""Puts the A10 shapes into a copy of the A9 document (GUI needed so colours survive) and takes the pictures."""
import FreeCAD as A, FreeCADGui as G, Part, json, glob, os, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"; OUT=os.environ["OUT"]+"/"
def go():
    d=A.openDocument(os.environ["A9"]); G.getMainWindow().resize(1700,1250)
    PP=[json.load(open(f)) for f in glob.glob(OUT+"parts_*.json")]; new=[n for p in PP for n in p["new"]]
    for n in PP[0]["remove"]:
        if d.getObject(n): d.removeObject(n)
    LAB={"Front_Deck_Plate":"Front deck plate | flat, 2 x M3 x 6 (print 1)","C6_Carrier":"C6 + IMU carrier in the S3 sponson (print 1)","C6_Clamp":"C6 + IMU clamp bar, 1 x M2 x 5 (print 1)","C6_Board":"XIAO ESP32-C6 (pins down)","IMU_Board":"BNO085 IMU 26 x 15 (placement proposed)","Equipment_Tray":"Lift-out power tray | 8 mm under the board (print 1)","Battery_Lid":"Center lid | flush 40 x 40 M3 pattern, rear finger lip (print 1)"}
    for s in "LR": LAB.update({"Cradle_%s1"%s:s+" driver bracket, lower (same print, print 2)","Cradle_%s2"%s:s+" driver bracket, upper (same print, print 2)","Main_Lid_"+s:s+" sponson lid | flush 40 x 50 M3 pattern, finger lip","Nose_Lid_"+s:s+" nose lid | held by the driver brackets"})
    grp=lambda n: "G05_Electronics" if n in("C6_Board","IMU_Board") else "G12_Screws" if n.startswith(("S_","I_")) else "G01_Body"
    col={"C6_Board":(.10,.55,.30),"IMU_Board":(.45,.25,.65),"C6_Carrier":(.93,.55,.13),"C6_Clamp":(.98,.75,.25),"Front_Deck_Plate":(.16,.17,.18)}
    for n in new:
        s=Part.Shape(); s.importBrep(OUT+n+".brep"); o=d.getObject(n)
        if not o:
            o=d.addObject("Part::Feature",n); d.getObject(grp(n)).addObject(o)
            o.ViewObject.ShapeColor=col.get(n,(.82,.59,.24) if n.startswith("I_") else (.72,.75,.79)); o.ViewObject.LineWidth=1; o.Label=LAB.get(n,n.replace("_"," "))
        else:
            c=o.ViewObject.ShapeColor; o.Placement=A.Placement(); o.ViewObject.ShapeColor=c
        o.Shape=s; o.Label=LAB.get(n,o.Label)
    for g in ("A4_Harness","A4_Port_Gauges","A4_Space","A6_Accessory_Gauges"):
        q=d.getObject(g)
        if q:
            for o in list(q.Group): d.removeObject(o.Name)
            d.removeObject(g)
    d.READ_ME.Text="A10 | PRINT-READY REVIEW\n\nBased on the A9 master. See README.md in the A10 folder for changes, checks and open measurements.\nThe power unit lifts out with the center lid: remove the wing nut and washer, pull the lid back 4 mm by the rear lip while lifting, then straight up.\n"
    d.Label="Gladiator A10 | Print-ready review"; d.recompute(); d.saveAs(R+"Gladiator_A10_Print_Ready.FCStd")
    say("objects",len(d.Objects),"invalid",[o.Name for o in d.Objects if not o.isValid()])
    v=G.getDocument(d.Name).activeView()
    hide=("Beam_","Tool_","Encoder_Shim","Foot_Check"); shp=[o for o in d.Objects if o.TypeId=="Part::Feature"]
    for o in shp:
        if o.Name.startswith(hide): o.ViewObject.Visibility=False
    def shot(name,dr,c,h):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*900)); q.focalDistance.setValue(900); q.height.setValue(h); G.updateGui(); v.saveImage(R+"pictures/"+name+".png",1500,1050,"White")
    head=[o for o in shp if any(g.Name in("G06_Mast","G07_Head") for g in o.InList) or o.Name in("Mast_Tube","Neck")]
    for o in head: o.ViewObject.Visibility=False
    shot("deck",(.55,.75,-.85),(39.5,68,50),270)
    unit=("Battery_Lid","Equipment_Tray","Power_Board","Cassette_Insert","S_Cassette","I_Power_board","S_Power_board"); d.Wing_nut_M3.ViewObject.Visibility=False; d.Washer_M3.ViewObject.Visibility=False
    for o in shp:
        if o.Name.startswith(unit): o.Placement=A.Placement(V(0,-4,75),A.Rotation()).multiply(o.Placement)
    shot("power_unit_lifted",(.55,.95,-.55),(39.5,62,80),250)
    shot("power_unit_rear",(.45,-1,-.45),(39.5,45,80),230)
    for o in shp:
        if o.Name.startswith(("Main_Lid_L","S_Main_lid_L","Sponson_L_Mount","Antenna")): o.ViewObject.Visibility=False
        if o.Name.startswith(unit): o.ViewObject.Visibility=False
    shot("c6_in_left_sponson",(.35,.35,-1),(-12,62,45),190)
def say(*a): open(OUT+"assemble.txt","a").write(" ".join(map(str,a))+"\n")
try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
