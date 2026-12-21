# Rear ultrasonic on a rearward third-deck extension: how far back from the mast (Y113) must it go?
# Coords: chassis frame, +Y forward, floor Z -36. Cone half angle 15 deg (same model as massing r2).
import numpy as np, json, math
FLOOR=-36.0; HALF=math.radians(15)
OBST={ # boxes x0,x1,y0,y1,z0,z1 (experimental r2 minus left wing, S3 back at V2 spot)
 "main_deck_centre":(-3,82,-6,140,54.5,58.5), "main_deck_right_wing":(82,127,-6,83,54.5,58.5),
 "S3_V2_spot":(-2.4,45.5,3,77,64.5,92.8), "hub":(46.5,83.5,7.5,68,58.5,77.5), "power_board":(84,124,4,64,58.5,78),
 "frame_rear_wall":(9,70,0,8,24,54.5), "arch_L":(2,9,0,21,2,54.5), "arch_R":(70,77,0,21,2,54.5),
 "switch_box":(56,70,-13,0,28,46), "chassis":(0,79,0,140,0,2),
 "track_L":(-50,0,-15,155,-36,7), "track_R":(79,129,-15,155,-36,7),
 "wheel_RL":(-50.5,0.5,-24,14,-34,4), "wheel_RR":(78.5,129.5,-24,14,-34,4),
 "pillar_RL":(-8,0,-4,4,58.5,114), "pillar_RR":(79,87,-4,4,58.5,114)}
B=np.array(list(OBST.values()),float)
def cone_dirs(theta,n=1500):
    # axis: down, tilted rearward by theta (toward -Y)
    ax=np.array([0,-math.sin(theta),-math.cos(theta)])
    u=np.array([1,0,0]); v=np.cross(ax,u)
    k=np.arange(n); r=np.sqrt((k+0.5)/n)*HALF; phi=k*2.399963
    d=(np.cos(r)[:,None]*ax+np.sin(r)[:,None]*(np.cos(phi)[:,None]*u+np.sin(phi)[:,None]*v))
    return ax,d
def blocked(o,d):
    # ray o + t d, t in (0, t_floor); slab test vs all boxes -> hit name or None per ray
    tf=(FLOOR-o[2])/d[:,2]
    res=np.zeros(len(d),bool); who=set()
    for name,b in zip(OBST,B):
        lo=np.array([b[0],b[2],b[4]]); hi=np.array([b[1],b[3],b[5]])
        with np.errstate(divide="ignore",invalid="ignore"):
            t1=(lo-o)/d; t2=(hi-o)/d
        tmin=np.nanmax(np.minimum(t1,t2),axis=1); tmax=np.nanmin(np.maximum(t1,t2),axis=1)
        h=(tmax>=np.maximum(tmin,1e-3))&(tmin<tf-0.5)
        if h.any(): who.add(name)
        res|=h
    return res,who
# floor targets
gx=np.arange(-50,129.1,2.0); gy=np.arange(-54,-23.9,2.0)
X,Y=np.meshgrid(gx,gy); P=np.c_[X.ravel(),Y.ravel(),np.full(X.size,FLOOR)]
zoneL=(P[:,0]<=0); zoneR=(P[:,0]>=79); mid=~zoneL&~zoneR
def cover(o,theta):
    ax=np.array([0,-math.sin(theta),-math.cos(theta)])
    d=P-o; d/=np.linalg.norm(d,axis=1)[:,None]
    inc=(d@ax)>=math.cos(HALF)
    blk,_=blocked(o,d); vis=inc&~blk
    return [round(100*vis[m].mean(),1) for m in (zoneL,zoneR,mid)]
rows=[]
for Zs in (110.0,120.0):
  for Ys in np.arange(20,-41,-2.0):
    o=np.array([39.5,Ys,Zs])
    for th in range(0,46,1):
        t=math.radians(th); ax,d=cone_dirs(t)
        b,who=blocked(o,d)
        near=o[1]-(o[2]-FLOOR)*math.tan(t-HALF) if th>15 else o[1]+(o[2]-FLOOR)*math.tan(HALF-t)
        rows.append(dict(Zs=Zs,Ys=float(Ys),th=th,blk=round(100*b.mean(),2),who=sorted(who),near_floor_Y=round(near,1)))
json.dump(rows,open("sweep.json","w"))
# best per Ys: clear beam (blk==0), tilt giving the nearest floor hit behind the wheels (near edge <= -24 ideally) 
for Zs in (110.0,120.0):
  print("== sensor face Z",Zs)
  for Ys in np.arange(20,-41,-2.0):
    ok=[r for r in rows if r["Zs"]==Zs and r["Ys"]==Ys and r["blk"]==0]
    if not ok:
        r0=min([r for r in rows if r["Zs"]==Zs and r["Ys"]==Ys],key=lambda r:r["blk"]); print(f"Ys {Ys:6.1f} ext {113-Ys:6.1f}: no clear tilt (best blk {r0['blk']}% th {r0['th']} hits {r0['who']})"); continue
    ths=[r["th"] for r in ok]
    # smallest clear tilt = beam lands closest behind robot
    r=min(ok,key=lambda r:r["th"])
    c=cover(np.array([39.5,Ys,Zs]),math.radians(r["th"]))
    print(f"Ys {Ys:6.1f} ext {113-Ys:6.1f}: clear tilts {min(ths)}-{max(ths)} deg; at {r['th']}: floor near edge Y {r['near_floor_Y']}, cover L/R/mid {c}")
