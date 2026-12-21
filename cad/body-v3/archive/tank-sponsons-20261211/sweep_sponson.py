# Optional: one HC-SR04 in each sponson's rear end, over its own track (Jim said one per end for now - numbers only).
import math, numpy as np
exec(open("sweep.py").read().split("rows=[]")[0])
for Zs in (20.0, 30.0, 44.0):
    for Ys in (-8.0, -20.0, -26.0, -30.0):
        for x in (-25.0,):
            th = max(0.0, math.degrees(math.atan((Ys + 30) / (Zs - FLOOR))) + 15)
            o = np.array([x, Ys, Zs]); ax, d = cone_dirs(math.radians(th)); b, who = blocked(o, d)
            c = cover(o, math.radians(th))
            print(f"face ({x},{Ys},{Zs}) tilt {th:4.1f}  blocked {100*b.mean():4.1f}% {sorted(who)}  cover L/R/mid {c}")
