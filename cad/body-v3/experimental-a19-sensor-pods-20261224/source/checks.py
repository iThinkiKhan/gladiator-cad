"""A19 checks. Env: NEW, OLD (FCStd), PART: same | Front_L | Front_R | Rear_L | Rear_R | stl. Run the parts side by side with freecadcmd."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pod import *
import time; TT=time.time(); p=os.environ["PART"]; say=lambda *a:print("GG",p,"%.0fs"%(time.time()-TT),*a,flush=True)
CH=lambda n:n.startswith(("Pod_","ToF_","S_Drop_sensor_","I_Drop_sensor_","Run_Drop_rear_left"))
if p=="same":
    def sig(f):
        d=A.openDocument(f); r={}
        for o in d.Objects:
            if o.TypeId=="Part::Feature":
                s=o.Shape; b=s.BoundBox; r[o.Name]=(round(s.Volume,2),round(s.Area,2),len(s.Faces))+tuple(round(x,3) for x in (b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax))+(o.Label,)
            else: r[o.Name]=(o.TypeId,o.Label)
        return r
    a,b=sig(os.environ["OLD"]),sig(os.environ["NEW"]); say("gone",sorted(set(a)-set(b)),"added",sorted(set(b)-set(a)))
    c=[n for n in a if n in b and a[n]!=b[n]]; say("changed",len(c),"unexpected",[n for n in c if not CH(n)])
elif p=="stl":
    import Mesh
    d=A.openDocument(os.environ["NEW"]); m=Mesh.Mesh(os.path.dirname(os.environ["NEW"])+"/stl/22_Sensor_Pod_VL53L0X_x4.stl")
    say("volume stl",round(m.Volume,1),"model",[round(d.getObject("Pod_"+n).Shape.Volume,1) for n in ("Front_L","Front_R","Rear_L","Rear_R")],"closed",m.isSolid(),"parts",m.countComponents())
else:
    d=A.openDocument(os.environ["NEW"]); new=[o for o in d.Objects if CH(o.Name) and p in o.Name or (p=="Rear_L" and o.Name.startswith("Run_Drop_rear_left"))]
    skip=("Beam_","Tool_"); hits=[]; n=0
    for i,o in enumerate(new):
        for q in d.Objects:
            if q.TypeId!="Part::Feature" or q.Name.startswith(skip) or q.Shape.isNull() or q in new[:i+1] or not q.Shape.BoundBox.intersect(o.Shape.BoundBox): continue
            for s in o.Shape.Solids:
                for t in q.Shape.Solids:
                    if s.BoundBox.intersect(t.BoundBox):
                        n+=1; v=s.common(t).Volume
                        if v>.01: hits.append((o.Name,q.Name,round(v,2)))
    say("objects",len(new),"pairs",n,"overlaps",hits)
    pl=d.getObject("Pod_"+p).Placement; H=math.tan(math.radians(17.5)); bad=[]
    for x in (-1.5,1.5):
        b=place(place(cone(.35,.35+80*H,80,(x,0,-1),(0,0,-1)),PB),pl)
        for q in d.Objects:
            if q.TypeId=="Part::Feature" and not q.Name.startswith(skip+("ToF_",)) and not q.Shape.isNull() and q.Shape.BoundBox.intersect(b.BoundBox):
                v=sum(b.common(t).Volume for t in q.Shape.Solids if t.BoundBox.intersect(b.BoundBox))
                if v>.01: bad.append((q.Name,round(v,2)))
    say("35 degree view:",bad or "clear")
os._exit(0)
