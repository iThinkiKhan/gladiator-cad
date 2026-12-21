import FreeCAD as App, Part, json
B = "/home/buralien/projects/gladiator-cad/cad/body-v3/"
def top(path, name):
    s = App.openDocument(path).getObject(name).Shape
    f = [f for f in s.Faces if abs(f.normalAt(0, 0).z) > 0.99 and f.BoundBox.ZMax > s.BoundBox.ZMax - 1e-3][0]
    return f
f4 = top(B + "deck-fit-coupon-r4-20261209/Gladiator_V3_Deck_Fit_Coupon_R4.FCStd", "FitPlate_R4")
f5 = top(B + "deck-fit-coupon-r5-20261209/Gladiator_V3_Deck_Fit_Coupon_R5.FCStd", "FitPlate_R5")
r = lambda fs: [(round(x.BoundBox.Center.x, 1), round(x.BoundBox.Center.y, 1), round(x.Area, 1)) for x in fs if x.Area > 0.05]
print("added vs R4:", r(f5.cut(f4).Faces))
print("removed vs R4:", r(f4.cut(f5).Faces))
# measure round holes from the real R5 geometry
holes = []
for w in f5.Wires:
    if w.isSame(f5.OuterWire): continue
    e = w.Edges[0]
    if len(w.Edges) == 1 and hasattr(e.Curve, "Radius"):
        holes.append((round(e.Curve.Center.x, 3), round(e.Curve.Center.y, 3), round(e.Curve.Radius * 2, 2)))
print("round holes (x, y, dia):", sorted(holes))
def h(d, near):
    return min([x for x in holes if x[2] == d], key=lambda x: abs(x[0] - near[0]) + abs(x[1] - near[1]))
A = h(3.4, (3, 5.6)); Bh = h(3.2, (10, 10)); C = h(2.4, (10, 5))
print("A", A, "B", Bh, "C", C)
print("C above A by", round(A[1] - C[1], 3), " C right of A by", round(C[0] - A[0], 3))
print("B right edge", round(Bh[0] + 1.6, 3), " C right edge", round(C[0] + 1.2, 3))
print("B-C gap", round(((Bh[0] - C[0])**2 + (Bh[1] - C[1])**2) ** 0.5 - 1.6 - 1.2, 3))
print("A to plate top edge ring", round(A[1] - 1.7, 2), " C to top edge", round(C[1] - 1.2, 2))
json.dump({"old": [[(p.x, p.y) for p in w.discretize(Deflection=0.02)] for w in f4.Wires],
           "new": [[(p.x, p.y) for p in w.discretize(Deflection=0.02)] for w in f5.Wires]},
          open(B + "deck-fit-coupon-r5-20261209/outlines.json", "w"))
