import math, numpy as np, sys
exec(open("sweep.py").read().split("B=np.array")[0])
base=dict(OBST)
print("sensor UNDER the third-deck rear end (deck Z114-118 ends 6 mm behind the sensor face centre); near edge target Y-30")
for Zs in (104.0,108.0):
  for Ys in np.arange(12,-13,-2.0):
    OBST.clear(); OBST.update(base); OBST["third_deck"]=(-3,82,Ys-6,150,114,118)
    exec(open("sweep.py").read().split("B=np.array(list(OBST.values()),float)")[1].split("# floor targets")[0].replace("def cone_dirs","def _cd") if False else "")
    globals()["B"]=np.array(list(OBST.values()),float)
    exec(open("sweep.py").read().split("B=np.array(list(OBST.values()),float)")[1].split("rows=[]")[0])
    th=math.degrees(math.atan((Ys+30)/(Zs-FLOOR)))+15
    o=np.array([39.5,Ys,Zs]); ax,d=cone_dirs(math.radians(th)); b,who=blocked(o,d)
    c=cover(o,math.radians(th)) if b.mean()==0 else "-"
    print(f" Z{Zs:5.0f} Ys {Ys:5.1f} deck end Y {Ys-6:5.1f} = {113-(Ys-6):5.1f} behind mast  tilt {th:4.1f}  blocked {100*b.mean():5.1f}% {sorted(who)}  cover {c}")
