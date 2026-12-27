import sys,os,json; sys.path.insert(0,os.getcwd()+"/new")
from pod import *
import numpy as np
from scipy.interpolate import splprep,splev
def pr(*a): print("GG",*a,flush=True)
d=A.openDocument(os.getcwd()+"/m.FCStd"); pl=d.getObject("Pod_Rear_L").Placement; F=pl.multiply(PB)
w=lambda x,y,z: np.array(F.multVec(V(x,y,z)))
OD=1.3
pr("wire over pod wall, world",w(0,-6,4.7).round(1),"at pin bend",w(0,5.75,3.6).round(1),"after wall",w(0,-9,4.7).round(1))
# flat ribbon: side by side, nested corners, no crossings. Under the USB plugs, up beside them, forward over the S3 between its plug rows, down to the rail
from itertools import combinations
from scipy.spatial.distance import cdist
pins={"XSHUT":5,"SDA":3,"SCL":2,"GND":1,"VIN":0}; W={}; SP=1.6; RF=3.0
SEG=[]
def fillet(P,r):
    arcs=[]; SEG.append([[float(c) for c in P[0]],arcs,[float(c) for c in P[-1]]])
    P=[np.array(p,float) for p in P]; out=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); u,v=u/lu,v/lv; th=np.arccos(np.clip(u@v,-1,1))
        if th>np.pi-.02: continue
        t=min(r/np.tan(th/2),.49*lu,.49*lv); R_=t*np.tan(th/2); m=(u+v)/np.linalg.norm(u+v); o=b+m*R_/np.sin(th/2); s,e=b+u*t-o,b+v*t-o; f=np.arccos(np.clip(s@e/R_**2,-1,1))
        out+=[o+(np.sin((1-k)*f)*s+np.sin(k*f)*e)/np.sin(f) for k in np.linspace(0,1,9)]; arcs.append([out[-9].tolist(),out[-5].tolist(),out[-1].tolist()])
    return np.array(out+[P[-1]])
def even(p,n=300):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,s[-1],n); return np.stack([np.interp(t,s,p[:,k]) for k in range(3)],1)
for k,(n,i) in enumerate(pins.items()):
    x=-6.35+2.54*i; X=F.multVec(V(x,0,0)).x; y=-5.8+SP*k; z=57.2-SP*k
    W[n]=even(fillet([w(x,5.75,1.6),w(x,5.75,4.6),(X,y,39.4),(-42,y,39.4),(-42,y,z),(-41,6.5,z),(-36.7,16,z),(-36.7,86,z),(-36.7,95,z-6)],RF))
    pr(n,"length mm",round(np.linalg.norm(np.diff(W[n],axis=0),axis=1).sum()))
pr("closest wire centers",min((round(cdist(W[a],W[b]).min(),2),a,b) for a,b in combinations(W,2)),"for 1.3 mm wire")
P=place(pod(),pl); B=place(comp([pcb().translated(V(0,Y0,0))]),F); sc=[place(screw(i),F) for i in (0,1)]
obs=[("Pod R2",P)]+[("Board screw %d"%i,s) for i,s in enumerate(sc)]
skip=("Beam_","Tool_","Pod_Rear_L","ToF_Rear_L","S_Drop_sensor_Rear_L","I_Drop_sensor_Rear_L","Run_","Bus_Plug_Room","IMU_Plug_Room")
for o in d.Objects:
    if o.TypeId!="Part::Feature" or o.Shape.isNull() or o.Name.startswith(skip): continue
    if o.Shape.BoundBox.intersect(A.BoundBox(-55,-20,30,-12,100,62)): obs+=[(o.Name,s) for s in o.Shape.Solids]
near={}
for n,p in W.items():
    line=Part.makePolygon([V(*q) for q in p[6::3]]) ; bb=line.BoundBox; bb.enlarge(4)
    for k,s in obs:
        if bb.intersect(s.BoundBox):
            g=line.distToShape(s)[0]-OD/2
            inside=any(s.isInside(V(*q),1e-3,False) for q in p[6::6])
            if inside: g=-9
            if g<near.get(k,(9,))[0]: near[k]=(round(g,2),n)
b=Part.makePolygon([V(*q) for p in W.values() for q in p[8:60]])
near["bare board"]=(round(min(Part.makePolygon([V(*q) for q in p[14:60]]).distToShape(B)[0] for p in W.values())-OD/2,2),"past the solder joint")
for k,g in sorted(near.items(),key=lambda x:x[1][0]): 
    if g[0]<4: pr("gap",k,g)
json.dump(dict(zip(W,SEG)),open("wires.json","w"))   # start, corner arcs (start, middle, end), end
os._exit(0)
