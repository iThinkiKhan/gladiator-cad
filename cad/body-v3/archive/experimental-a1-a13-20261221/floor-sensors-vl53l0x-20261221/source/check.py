import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pod import *
import MeshPart
P,B,G_=pod(),board(),plug(); mode=os.environ["MODE"]
if mode=="part":
    hdr=comp([B]); print("GG board lift-out",[round(P.common(place(B,PB.multiply(A.Placement(V(0,0,x),A.Rotation())))).Volume,2) for x in (0,.5,1,2,4,6,8,10)])
    r=A.Rotation(V(1,0,0),0); s=P.copy(); zb=s.BoundBox.ZMin; ov=[]
    for q in s.Faces:
        u=q.ParameterRange; z=q.normalAt((u[0]+u[1])/2,(u[2]+u[3])/2).z
        if z<-.72 and q.BoundBox.ZMax-zb>.01 and q.Area>4: ov.append("%s %.0fmm2 %.1fx%.1f z%.1f"%(q.Surface.TypeId[12:],q.Area,q.BoundBox.XLength,q.BoundBox.YLength,q.BoundBox.ZMin-zb))
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.02,AngularDeflection=.25); b=m.BoundBox; m.translate(-b.XMin,-b.YMin,-b.ZMin); b=m.BoundBox; m.write(os.environ["STL"])
    print("GG stl %.1fx%.1fx%.1f"%(b.XMax,b.YMax,b.ZMax),"solid",m.isSolid(),"nonmanifold",m.hasNonManifolds(),"selfx",m.hasSelfIntersections(),"parts",m.countComponents(),round(m.Volume,1),round(s.Volume,1)); print("GG overhang",ov)
    import random; random.seed(1); thin={}
    for q in s.Faces:                                   # wall thickness by inward rays
        for _ in range(int(min(150,20+q.Area/2))):
            u=q.ParameterRange; a,c=random.uniform(u[0],u[1]),random.uniform(u[2],u[3]); p=q.valueAt(a,c)
            if not q.isInside(p,1e-3,True): continue
            n=q.normalAt(a,c); l=Part.makeLine(p-n*.01,p-n*1.0)
            d=l.distToShape(s.Shells[0])[0]; k=s.Shells[0].common(l) if False else None
            pts=[x[0] for x in l.distToShape(s.Shells[0])[1]] if d<1e-6 else []
            if pts:
                t=min((p-x).Length for x in pts)
                if t<.8: thin.setdefault((q.Surface.TypeId[12:],round(p.x),round(p.y),round(p.z)),round(t,2))
    print("GG thin<0.8:",len(thin),sorted(thin.items(),key=lambda x:x[1])[:14])
else:
    d=A.openDocument(os.environ["DOC"]); obs=[]
    for x in d.Objects:
        if x.TypeId!="Part::Feature" or x.Name.startswith(("Beam_","ToF_Front","ToF_Rear","Pod_","S_Sensor_pod","Tool_","Foot_Check","Encoder_Shim","S3_Plugs","Installed_Board")): continue
        obs+=[(x.Name,t.copy()) for t in x.Shape.Solids]
    for n in ("Front_L","Front_R","Rear_L","Rear_R"):
        pl=d.getObject("Pod_"+n).Placement; bad=[]
        for s in (0,.5,1,2,3,5,7,10,13,16,20,25,30):
            mv=pl.multiply(A.Placement(V(0,0,-s),A.Rotation()))
            for nm,q in (("pod",place(P,mv)),("board",place(B,mv.multiply(PB))),("plug",place(G_,mv.multiply(PB)))):
                for k,t in obs:
                    if q.BoundBox.intersect(t.BoundBox):
                        v=q.common(t).Volume
                        if v>.05: bad.append((s,nm,k,round(v,2)))
        print("GG",os.path.basename(os.environ["DOC"]),n,"removal with plugs on:",bad or "clear")
