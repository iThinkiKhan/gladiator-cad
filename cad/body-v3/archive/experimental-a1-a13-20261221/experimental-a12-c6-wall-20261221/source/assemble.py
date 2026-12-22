import FreeCAD as A, FreeCADGui as G, Part, json, os, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"; OUT=os.environ["OUT"]+"/"
def say(*a): open(OUT+"assemble.txt","a").write(" ".join(map(str,a))+"\n")
def go():
    d=A.openDocument(os.environ["A11"]); G.getMainWindow().resize(1700,1250); P=json.load(open(OUT+"new.json"))
    for n in P["gone"]:
        if d.getObject(n): d.removeObject(n)
    LAB={"C6_Wall_Holder":"C6 wall holder, left sponson (print 1)","C6_Board":"XIAO ESP32-C6, on edge, USB forward","C6_Plug_Room":"Room for C6 Dupont and USB plugs"}
    col={"C6_Wall_Holder":(.93,.55,.13),"C6_Board":(.10,.55,.30),"C6_Plug_Room":(.35,.65,.90)}
    for n in P["new"]:
        s=Part.Shape(); s.importBrep(OUT+n+".brep"); o=d.getObject(n)
        if not o:
            o=d.addObject("Part::Feature",n); d.getObject("G12_Screws" if n[:2] in("S_","I_") else "G01_Body" if n=="C6_Wall_Holder" else "G05_Electronics").addObject(o)
            o.ViewObject.ShapeColor=col.get(n,(.82,.59,.24) if n[:2]=="I_" else (.72,.75,.79)); o.ViewObject.LineWidth=1; o.Label=n.replace("_"," ")
        o.Placement=A.Placement(); o.Shape=s; o.Label=LAB.get(n,o.Label)
    d.C6_Plug_Room.ViewObject.Transparency=65; d.C6_Plug_Room.ViewObject.Visibility=False
    d.READ_ME.Text="A12 | C6 ON THE SPONSON WALL\n\nBased on A11. See README.md in the A12 folder.\n"; d.Label="Gladiator A12 | C6 on the sponson wall"; d.recompute(); d.saveAs(R+"Gladiator_A12_C6_Wall.FCStd")
    say("objects",len(d.Objects),"invalid",[o.Name for o in d.Objects if not o.isValid()])
    v=G.getDocument(d.Name).activeView(); shp=[o for o in d.Objects if o.TypeId=="Part::Feature"]
    for o in shp:
        if o.Name.startswith(("Beam_","Tool_","Encoder_Shim","Foot_Check","Main_Lid_L","S_Main_lid_L","Sponson_L_Mount","Antenna")) or any(g.Name in("G06_Mast","G07_Head") for g in o.InList) or o.Name in("Mast_Tube","Neck"): o.ViewObject.Visibility=False
    def shot(name,dr,c,h):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*900)); q.focalDistance.setValue(900); q.height.setValue(h); G.updateGui(); v.saveImage(R+"pictures/"+name+".png",1500,1050,"White")
    shot("c6_on_wall",(-.55,.3,-.9),(-28,72,45),150)
    keep=("C6_Wall_Holder","C6_Board","S_C6_clamp_1","S_C6_clamp_2","S_C6_holder","C6_Plug_Room")
    for o in shp: o.ViewObject.Visibility=o.Name in keep
    shot("c6_holder",(-1,-.6,-.5),(-45,95,42),60)
try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
