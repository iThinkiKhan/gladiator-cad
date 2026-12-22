import sys,os,random; sys.path.insert(0,os.environ["SRCDIR"])
from pod import *
for nm,s in (("old",old_pod()),("new",pod())):
    # solid sections across x: area of slivers left after shrinking walls 0.4 each side
    for x in (0,-3,3,-6,6):
        f=s.common(box(x-.05,-30,-10,x+.05,30,30)); out=[]
        sec=s.slice(V(1,0,0),x)
        for w in sec:
            pts=w.discretize(400); n=len(pts); m=9; at=None
            for i in range(0,n,2):
                for j in range(i+25,n,2):
                    if n-j+i<25: continue
                    q=(pts[i]-pts[j]).Length
                    if q<m and s.isInside((pts[i]+pts[j])*.5,1e-4,False): m=q; at=pts[i]
            out.append((round(m,2),(round(at.y,1),round(at.z,1)) if at else None,round(w.BoundBox.YLength,1)))
        print("GG",nm,"x",x,"narrowest neck per loop",out,flush=True)
