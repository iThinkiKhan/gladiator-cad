import sys,os; sys.path.insert(0,os.environ["SRCDIR"])
from pod import *
P,B,G_=pod(),comp([board(),screw(0),screw(1)]),plug()
d=A.openDocument(os.environ["DOC"]); pl=d.getObject("Pod_Front_L").Placement
reg=place(comp([P,B,G_]),pl).BoundBox; reg.enlarge(30)
obs=[(x.Name,t.copy()) for x in d.Objects if x.TypeId=="Part::Feature" and not x.Name.startswith(("Beam_","ToF_Front","ToF_Rear","Pod_","S_Drop","I_Drop","S_Sensor_pod","Tool_","Foot_Check","Encoder_Shim","S3_Plugs","Installed_Board")) for t in x.Shape.Solids if reg.intersect(t.BoundBox)]
def hit(out,ang,up):
    mv=pl.multiply(A.Placement(V(0,up,-out),A.Rotation(V(1,0,0),ang),V(0,0,0))); r=0; who=set()
    for q in (place(P,mv),place(B,mv.multiply(PB)),place(G_,mv.multiply(PB))):
        for k,t in obs:
            if q.BoundBox.intersect(t.BoundBox):
                v=q.common(t).Volume
                if v>.05: r+=v; who.add(k)
    return round(r,1),who
for out in (0,2,4,6,8,10,13,16,20,24,28):
    best=None
    for ang in (0,6,12,18,23):
        for up in (0,-3,3,-6,6):
            h=hit(out,ang,up)
            if best is None or h[0]<best[0]: best=(h[0],ang,up,h[1])
            if best[0]==0: break
        if best[0]==0: break
    print("GG out",out,"best overlap",best,flush=True)
