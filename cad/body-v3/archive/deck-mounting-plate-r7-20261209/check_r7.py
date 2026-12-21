import FreeCAD as App, Part, json
B = "/home/buralien/projects/gladiator-cad/cad/body-v3/"
def top(path, name):
    s = App.openDocument(path).getObject(name).Shape
    return [f for f in s.Faces if abs(f.normalAt(0, 0).z) > 0.99 and f.BoundBox.ZMax > s.BoundBox.ZMax - 1e-3][0]
f5 = top(B + "deck-fit-coupon-r6-20261209/Gladiator_V3_Deck_Fit_Coupon_R6.FCStd", "FitPlate_R6")
f6 = top(B + "deck-mounting-plate-r7-20261209/Gladiator_V3_Deck_Mounting_Plate_R7.FCStd", "MountPlate_R7")
r = lambda fs: [(round(x.BoundBox.Center.x, 1), round(x.BoundBox.Center.y, 1), round(x.Area, 1)) for x in fs if x.Area > 0.05]
print("added vs R6:", r(f6.cut(f5).Faces))
print("removed vs R6:", r(f5.cut(f6).Faces))
def holes(f):
    out = []
    for w in f.Wires:
        if w.isSame(f.OuterWire): continue
        e = w.Edges[0]
        if len(w.Edges) == 1 and hasattr(e.Curve, "Radius"):
            out.append((round(e.Curve.Center.x, 3), round(e.Curve.Center.y, 3), round(e.Curve.Radius * 2, 2)))
    return sorted(out)
h5, h6 = holes(f5), holes(f6)
print("R6 holes:", h5); print("R7 holes:", h6)
def near(hs, d, p): return min([x for x in hs if x[2] == d], key=lambda x: abs(x[0]-p[0]) + abs(x[1]-p[1]))
for k, d, p in [("A",3.4,(3,5.6)),("B",3.2,(10.2,10)),("C",2.4,(10.6,5.7)),("K",3.4,(43,128.5)),("J",4.5,(53,108.85))]:
    a, b = near(h5, d, p), near(h6, d, p)
    print(k, "R6", a, "R7", b, "move dx", round(b[0]-a[0], 3), "dy", round(b[1]-a[1], 3))
def slot(f):
    pts = [p for p in f.OuterWire.discretize(Deflection=0.005) if p.x > 50 and 110 < p.y < 135]
    deep = min(pts, key=lambda p: p.x)
    mouth = [p for p in pts if abs(p.x - 59) < 0.01]
    return round(deep.x, 3), round(deep.y, 3)
print("L deepest point R5", slot(f5), "R6", slot(f6))
json.dump({"old": [[(p.x, p.y) for p in w.discretize(Deflection=0.02)] for w in f5.Wires],
           "new": [[(p.x, p.y) for p in w.discretize(Deflection=0.02)] for w in f6.Wires]},
          open(B + "deck-mounting-plate-r7-20261209/outlines.json", "w"))
