"""A18 = A17 FCStd with the new spine, moved deck screws and their washers; the foot check plate is dropped. Env: BASE (A17 FCStd), OUT (breps), ROOT (A18 folder), WORK. Run in freecad under xvfb-run."""
import FreeCAD as A, FreeCADGui as G, Part, os, glob, traceback
from FreeCAD import Vector as V
R=os.environ["ROOT"]+"/"; O=os.environ["OUT"]+"/"; W=os.environ["WORK"]+"/"
def say(*a): open(W+"a18.txt","a").write("GG "+" ".join(map(str,a))+"\n")
LAB={"W_Spine_bolt_A":"Washer M3, 9 mm outside, left rear","W_Spine_rear_right":"Washer M3, 7 mm, right rear","W_Spine_front_left":"Washer M3, 7 mm, left front","W_Spine_front_right":"Washer M3, 7 mm, right front","W_Spine_M2_left":"Washer M2, 6 mm, left of the mast","W_Spine_M2_right":"Washer M2, 6 mm, right of the mast"}
def go():
    d=A.openDocument(os.environ["BASE"]); n0=len(d.Objects); ref=d.getObject("S_Spine_to_deck_11p9_127_8_C"); grp=[g for g in ref.InList if g.Name.startswith("G12")][0]; add=[]
    for f in sorted(glob.glob(O+"*.brep")):
        n=os.path.basename(f)[:-5]; o=d.getObject(n); s=Part.Shape(); s.importBrep(f)
        if not o:
            assert n in LAB,n; o=d.addObject("Part::Feature",n); o.Label=LAB[n]; grp.addObject(o); o.ViewObject.ShapeColor=ref.ViewObject.ShapeColor; add.append(n)
        o.Placement=A.Placement(); o.Shape=s
    d.removeObject("Foot_Check")
    d.READ_ME.Text="A18 | SPINE FEET\n\nProposal on A17. Only the spine and its deck screws changed. See README.md in the A18 folder.\n"; d.recompute(); d.saveAs(R+"Gladiator_A18_Spine_Feet.FCStd")
    say("objects",n0,"->",len(d.Objects),"added",add,"invalid",[o.Name for o in d.Objects if not o.isValid()])
    G.getMainWindow().resize(1700,1250); v=G.getDocument(d.Name).activeView()
    F=[o for o in d.Objects if o.TypeId=="Part::Feature"]; keep=("Spine","S_Spine_to_deck","I_Spine_to_deck","W_Spine")
    for o in F: o.ViewObject.Visibility=o.Name.startswith(keep)
    d.Spine.ViewObject.ShapeColor=(.62,.65,.70)
    for o in F:
        if o.Name.startswith("W_Spine"): o.ViewObject.ShapeColor=(1.,.55,.1)
    def shot(name,dr,c,h,w=1500,hh=1050):
        e=V(*dr).normalize(); r=e.cross(V(0,0,1)).normalize(); v.setCameraType("Orthographic"); v.setCameraOrientation(A.Rotation(r,r.cross(e),-e,"ZXY")); v.fitAll(); G.updateGui()
        q=v.getCameraNode(); q.position.setValue(*(V(*c)-e*900)); q.focalDistance.setValue(900); q.height.setValue(h); G.updateGui(); v.saveImage(R+"pictures/"+name+".png",w,hh,"White")
    shot("under",(-.45,.55,1.),(39.5,70,20),150)

try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
