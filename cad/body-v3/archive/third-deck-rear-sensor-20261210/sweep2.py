import math, numpy as np, sys
sys.argv=["x"]; exec(open("sweep.py").read().split("rows=[]")[0])
print("target near edge, sensor face Z120: Ys, deck ext from mast, tilt, clear?, cover L/R/mid, floor incidence at spot centre")
for target in (-25.0,-30.0,-35.0):
  print("== beam near edge on floor at Y",target, "(rear wheel contact ~Y-5, rear wheel back ~Y-24)")
  for Ys in np.arange(14,-31,-2.0):
    Zs=120.0; h=Zs-FLOOR
    th=math.degrees(math.atan((Ys-target)/h))+15
    if th<0: continue
    o=np.array([39.5,Ys,Zs]); ax,d=cone_dirs(math.radians(th)); b,who=blocked(o,d)
    c=cover(o,math.radians(th)) if b.mean()==0 else "-"
    print(f"  Ys {Ys:6.1f}  deck end ~Y {Ys-8:6.1f} = {113-(Ys-8):5.1f} mm behind mast  tilt {th:4.1f}  blocked {100*b.mean():5.1f}% {sorted(who)}  cover {c}")
