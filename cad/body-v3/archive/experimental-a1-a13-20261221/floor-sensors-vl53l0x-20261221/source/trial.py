import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pod import *
H="/home/buralien/projects/gladiator-cad-v3-wt/"
p=pod(); q=board(); g=plug(); o=old_pod()
print("GG HS",HS,"old",round(o.Volume,1),"new",round(p.Volume,1),"solids",len(p.Solids),p.isValid(),"pod-board",round(p.common(place(q,PB)).Volume,3),"pod-plug",round(p.common(place(g,PB)).Volume,3))
bm=cone(1.,1.+330*math.tan(math.radians(13.5)),330,(0,0,-1),(0,0,-1))
for dx in (-1.0,0,1.0):
  for dy in (-1.0,0,1.0):
    b=bm.copy(); b.translate(V(dx,dy,0)); v=p.common(place(b,PB)).Volume
    if v>.01: print("GG beam clips pod",dx,dy,round(v,2))
print("GG screw/pod",[round(p.common(place(screw(i),PB)).Volume,3) for i in (0,1)],"screw/header",[round(screw(i).common(x).Volume,3) for i in (0,1) for x in q.Solids[1:2]+q.Solids[2:]] )
for i,(x,y) in enumerate(INS):
    for w in (1.0,1.2,1.5):
        t=cyl(M2I+w,BD-.05,(x,y,-.02),(0,0,-1)).cut(cyl(M2I+.01,BD+1,(x,y,.5),(0,0,-1))); print("GG insert",i,"wall",w,"filled %.1f%%"%(100*p.common(place(t,PB)).Volume/t.Volume))
    f=cyl(M2I,1.0,(x,y,-BD-.02),(0,0,-1)); print("GG floor 1.0 under bore %.1f%%"%(100*p.common(place(f,PB)).Volume/f.Volume))
for f in (H+"MASTER MODEL/Experimental/Gladiator_Experimental.FCStd",H+"cad/body-v3/experimental-a11-rear-hub-20261221/Gladiator_A11_Rear_Hub.FCStd"):
    d=A.openDocument(f); print("GG",os.path.basename(f))
    obs=[x for x in d.Objects if x.TypeId=="Part::Feature" and not x.Name.startswith(("Beam_","ToF_Front","ToF_Rear","Pod_","S_Drop","I_Drop","Tool_","Foot_Check","Encoder_Shim","S3_Plugs","Installed_Board"))]
    for n in ("Front_L","Front_R","Rear_L","Rear_R"):
        pl=d.getObject("Pod_"+n).Placement
        for nm,s in (("pod",place(p,pl)),("board",place(q,pl.multiply(PB))),("screws",place(comp([screw(0),screw(1)]),pl.multiply(PB))),("plug",place(g,pl.multiply(PB))),("beam",place(bm,pl.multiply(PB)))):
            for x in obs:
                if not s.BoundBox.intersect(x.Shape.BoundBox): continue
                v=0
                for t in x.Shape.Solids:
                    if s.BoundBox.intersect(t.BoundBox): v+=s.common(t.copy()).Volume
                if v>.05: print("GG  ",n,nm,"hits",x.Name,[y.Name for y in x.InList][:1],round(v,2))
