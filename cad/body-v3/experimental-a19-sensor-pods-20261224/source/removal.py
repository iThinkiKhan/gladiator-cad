import sys,os; sys.path.insert(0,os.environ["SRCDIR"])
from pod import *
P=pod(); parts=[("pod",P),("board",place(comp([board(),screw(0),screw(1)]),PB)),("plug",place(plug(),PB))]
d=A.openDocument(os.getcwd()+"/m.FCStd"); T0=os.environ["TAG"]
def pr(*a): print("GG",T0,*a,flush=True)
for n in os.environ["N"].split():
    pl=d.getObject("Pod_"+n).Placement; reg=place(comp([q for _,q in parts]),pl).BoundBox; reg.enlarge(14)
    obs=[]
    for x in d.Objects:
        if x.TypeId!="Part::Feature" or x.Name.startswith(("Beam_","ToF_","Pod_","S_Drop","I_Drop","S_Sensor_pod","Tool_","Encoder_Shim","S3_Plugs","Installed_Board")): continue
        for t in x.Shape.Solids:
            if reg.intersect(t.BoundBox):
                c=t.common(Part.makeBox(reg.XLength,reg.YLength,reg.ZLength,V(reg.XMin,reg.YMin,reg.ZMin)))   # local piece only: fast
                obs+=[(x.Name,s) for s in c.Solids]
    def hit(out,ang,up,stop=False,skip=()):
        mv=pl.multiply(A.Placement(V(0,up,-out),A.Rotation(V(1,0,0),ang),V(0,0,0))); r=[]
        for nm,q in parts:
            q=place(q,mv)
            for k,t in obs:
                if k not in skip and q.BoundBox.intersect(t.BoundBox):
                    v=q.common(t).Volume
                    if v>.05:
                        r.append((nm,k,round(v,1)))
                        if stop: return r
        return r
    pr(n,"seated:",hit(0,0,0) or "clear")
    if "path" in os.environ.get("DO",""):
        last=None; path=[]
        for out in (1,2,3,4,5,6,7,8,10,13,17,22,28):
            c=[(a,u) for a in (0,3,6,9,12,15,18) for u in (0,-1,1,-2,2,-3,3,-4.5,-6)]
            if last: c.sort(key=lambda q:abs(q[0]-last[0])/3+abs(q[1]-last[1]))
            g=next((q for q in c if not hit(out,*q,stop=True,skip=("USB_Plug_Room",))),None); path.append((out,g)); last=g or last
        pr(n,"way out (mm out, (tilt, up)):",path)
os._exit(0)
