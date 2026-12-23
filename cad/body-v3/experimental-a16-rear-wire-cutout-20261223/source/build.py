"""A16 proposal on A15: cutout in the rear panel floor, wire runs drawn in, right sensor labels corrected. Env: BASE, ROOT, WORK."""
import FreeCAD as A, FreeCADGui as G, Part, json, os, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"; W=os.environ["WORK"]+"/"
def say(*a): open(W+"a16.txt","a").write("GG "+" ".join(map(str,a))+"\n")
C={"power":(.90,.10,.10),"motor":(1.,.55,.0),"data":(.0,.45,1.),"other":(.1,.65,.2)}
def kind(k):
    if k.startswith("Motor"): return "motor"
    if k.startswith(("Cassette","Power board")) or k=="Mast inside>Power board": return "power"
    if k.startswith(("Speaker","Pi antenna")): return "other"
    return "data"
def go():
    d=A.openDocument(os.environ["BASE"]); o=d.Rear_Panel; s0=o.Shape.copy()
    x0,x1,y0,z0,z1=22.,54.,-9.6,-3.,.75
    n=Part.makeBox(x1-x0,20,z1-z0+1,V(x0,y0,z0)); n=n.makeFillet(2.5,[e for e in n.Edges if abs(e.BoundBox.YMax-y0)<1e-6 and e.BoundBox.ZLength>1])
    s=s0.cut(n); say("panel",s.isValid(),len(s.Solids),"removed mm3",round(s0.Volume-s.Volume),"added",round(s.cut(s0).Volume,3)); o.Shape=s; s.exportBrep(W+"Rear_Panel_A16.brep")
    for a,b in (("Pod_Front_R","Pod_Rear_R"),("ToF_Front_R","ToF_Rear_R"),("Beam_Front_R","Beam_Rear_R")):
        p,q=d.getObject(a),d.getObject(b); assert p.Shape.BoundBox.Center.y<q.Shape.BoundBox.Center.y or a[0]=="B"; u,v=p.Label,q.Label; p.Label="tmp_label"; q.Label=u; p.Label=v; say("label",a,"now",p.Label,"|",b,"now",q.Label)
    g=d.addObject("App::DocumentObjectGroup","G14_Wire_Runs"); g.Label="14 Wire runs, first pass (centre lines)"; ws=[]
    for k,(w,p) in json.load(open(W+"short_notch.json")).items():
        if k.startswith(("Charger","Mast foot","Cassette front","Speaker>S3")): continue
        P=[V(*q) for q in p]; P=[a for i,a in enumerate(P) if i==0 or a.distanceToPoint(P[i-1])>.01]; e=Part.makePolygon(P)
        f=d.addObject("Part::Feature","Run_"+"".join(c if c.isalnum() else "_" for c in k)); f.Shape=e; f.Label=k.replace(">"," to ")+" | %g mm bundle"%w; g.addObject(f); c=C[kind(k)]; f.ViewObject.LineColor=c; f.ViewObject.PointColor=c; f.ViewObject.LineWidth=6; f.ViewObject.PointSize=9; ws.append(f)
    d.READ_ME.Text="A16 | REAR WIRE CUTOUT\n\nProposal on A15. A15 is still the Experimental master. See README.md in the A16 folder.\n"; d.Label="Gladiator A16 | Rear wire cutout (proposal)"; d.recompute()
    os.path.exists(R+"Gladiator_A16_Rear_Wire_Cutout.FCStd") and os.remove(R+"Gladiator_A16_Rear_Wire_Cutout.FCStd"); d.saveAs(R+"Gladiator_A16_Rear_Wire_Cutout.FCStd"); say("objects",len(d.Objects),"invalid",[q.Name for q in d.Objects if not q.isValid()],"runs",len(ws))
    G.getMainWindow().resize(1700,1250); v=G.getDocument(d.Name).activeView(); F=[q for q in d.Objects if q.TypeId=="Part::Feature"]
    def vis(ns,on):
        for q in ns: q.ViewObject.Visibility=on
    grp=lambda q:[z.Name for z in q.InList]
    vis([q for q in F if q.Name.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check","Brackets","USB_Plug","Pi_Plug_Room","Bus_Plug","IMU_Plug","S3_Plugs","R9_W","R9_S_","R9_I_")) or any(z in("G07_Head",) for z in grp(q))],False)
    head=[q for q in F if "G06_Mast" in grp(q) or q.Name=="Neck"]; vis(head,False)
    def shot(name,dr,c,h):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*900)); q.focalDistance.setValue(900); q.height.setValue(h); G.updateGui(); v.saveImage(R+"pictures/"+name+".png",1600,1100,"White")
    top=[q for q in F if q.Name.startswith(("Main_Lid","S_Main_lid","I_Main_lid","Sponson_L_Mount","Sponson_R_Mount","Nose_Lid","Cradle_","Driver_","Heatsink_","S_Driver","I_Driver","Battery_Lid","Front_Deck","S_Deck","I_Deck","Stud","Washer","Wing","Mast_Front"))]
    vis(ws,False); shot("rear_from_below",(.25,.8,.75),(39.5,0,0),130)
    vis(top+[d.Mast_Tube,d.Antenna],False); vis(ws,True)
    for q in F:
        if q.Name in("Spine","Sponson_L","Sponson_R","Rear_Panel","Front_Panel","Skirt_L","Skirt_R","Deck","Equipment_Tray","Power_Board","Holder","Cells","R9_P01","R9_P06"): q.ViewObject.Transparency=78; q.ViewObject.LineWidth=1
    shot("wire_runs_top",(.001,.02,-1),(39.5,70,30),225); shot("wire_runs_rear",(-.45,.8,-.6),(39.5,60,15),250)
try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
