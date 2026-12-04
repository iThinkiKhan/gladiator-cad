import numpy as np
FLOOR=-36.0; HALF=np.radians(15)
# need zones: 30 mm ahead of each track
Z=[(-50,0,164,194),(79,129,164,194)]
gx,gy=np.meshgrid(np.arange(-60,140,0.5),np.arange(150,260,0.5))
def cover(fy,fz,tilt):
    t=np.radians(tilt); a=np.array([0,np.sin(t),-np.cos(t)])
    p=np.stack([gx-39.5,gy-fy,np.full_like(gx,FLOOR-fz)],-1)
    c=(p@a)/np.linalg.norm(p,axis=-1)
    m=c>=np.cos(HALF)
    out=[]
    for x0,x1,y0,y1 in Z:
        zm=(gx>=x0)&(gx<=x1)&(gy>=y0)&(gy<=y1)
        out.append(100*(m&zm).sum()/zm.sum())
    xs=gx[m]; return out,(xs.min(),xs.max()) if xs.size else None
best={}
for fz in range(56,151,4):
    for fy in (150,156,162):
        for tilt in range(0,41,2):
            (l,r),xr=cover(fy,fz,tilt)
            k=min(l,r)
            if k>0 and (fz not in best or k>best[fz][0]): best[fz]=(k,fy,tilt,l,r,xr)
for fz in sorted(best):
    k,fy,tilt,l,r,xr=best[fz]
    print(f"face Z{fz} (h {fz+36}) best: Y{fy} tilt {tilt}: L {l:.1f}% R {r:.1f}%  spot X {xr[0]:.0f}..{xr[1]:.0f}")
print("lowest heights with any clip listed first")
