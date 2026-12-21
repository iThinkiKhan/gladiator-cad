# VL53L1X corner drop sensors, one over each track at each end, in the sponson ends (r5).
# Track outer = stadium: belt round the end wheels, centres Y-5 / Y145, Z-15, R22 (top Z7, floor -37).
# VL53L1X full FoV 27 deg (half 13.5). Near beam edge target: 25 mm beyond the wheel contact (rear Y-30, front Y170).
import numpy as np, math
FLOOR=-36.0; HALF=math.radians(13.5)
def inside_track(p, xlo, xhi):
    x,y,z=p[...,0],p[...,1],p[...,2]
    inx=(x>=xlo)&(x<=xhi)
    yc=np.clip(y,-5,145)
    return inx&(((y-yc)**2+(z+15)**2)<=22**2)
def boxes_hit(p, B):
    h=np.zeros(p.shape[:-1],bool)
    for b in B:
        h|=(p[...,0]>=b[0])&(p[...,0]<=b[1])&(p[...,1]>=b[2])&(p[...,1]<=b[3])&(p[...,2]>=b[4])&(p[...,2]<=b[5])
    return h
def cone(o, tilt_deg, fwd, n=1200):
    t=math.radians(tilt_deg); s=1 if fwd else -1
    ax=np.array([0,s*math.sin(t),-math.cos(t)]); u=np.array([1.,0,0]); v=np.cross(ax,u)
    k=np.arange(n); r=np.sqrt((k+0.5)/n)*HALF; ph=k*2.399963
    return ax,(np.cos(r)[:,None]*ax+np.sin(r)[:,None]*(np.cos(ph)[:,None]*u+np.sin(ph)[:,None]*v))
def run(o,tilt,fwd,xlo,xhi,zone,own_box):
    ax,d=cone(o,tilt,fwd)
    tf=(FLOOR-o[2])/d[:,2]
    ts=np.linspace(0.02,0.995,300)[None,:]*tf[:,None]
    P=o[None,None,:]+d[:,None,:]*ts[:,:,None]
    blk=(inside_track(P,-50,0)|inside_track(P,79,129)|boxes_hit(P,own_box)).any(axis=1)
    F=o+d*tf[:,None]
    inz=(F[:,0]>=zone[0])&(F[:,0]<=zone[1])&(F[:,1]>=zone[2])&(F[:,1]<=zone[3])
    # zone coverage by footprint area: sample zone grid
    gx,gy=np.meshgrid(np.arange(zone[0],zone[1]+.1,1.),np.arange(zone[2],zone[3]+.1,1.))
    G=np.c_[gx.ravel(),gy.ravel(),np.full(gx.size,FLOOR)]-o; G/=np.linalg.norm(G,axis=1)[:,None]
    cov=((G@ax)>=math.cos(HALF)).mean()*100
    fy=F[:,1]; fx=F[:,0]
    return 100*blk.mean(), cov, (round(fy.min(),1),round(fy.max(),1)), (round(fx.min(),1),round(fx.max(),1))
# sponson box (as an obstacle for the beam: only the parts BELOW the sensor matter) - fender floor Z14..16.4
for end,fwd,ytgt in (("REAR",False,-30.0),("FRONT",True,170.0)):
    zone=(-50,0,-54,-24) if not fwd else (-50,0,164,194)
    print("==",end,"left track (right mirrors). zone",zone)
    for Zs in (20.0,30.0,40.0):
        for Ys in ((-6,-12,-18,-24,-28) if not fwd else (146.5,152,158,164,168)):
            h=Zs-FLOOR; dy=abs(ytgt-Ys)
            tilt=max(0.0,math.degrees(math.atan(dy/h))-13.5) if dy>0 else 0.0
            # near edge = ytgt -> axis tilt = atan(dy/h)+13.5 measured from vertical toward travel direction
            tilt=math.degrees(math.atan(dy/h))+13.5 if (Ys>ytgt if not fwd else Ys<ytgt) else 13.5
            o=np.array([-25.0,Ys,Zs])
            fend=[(-50,0,-6,146.5,14,16.4)]  # sponson floor
            b,c,fy,fx=run(o,tilt,fwd,-50,0,zone,fend)
            print(f"  face Z{Zs:4.0f} Y{Ys:6.1f}  tilt {tilt:4.1f}  blocked {b:5.1f}%  zone cover {c:5.1f}%  spot Y{fy} X{fx}")
