import FreeCAD as App, Part, json
def wires(path,name):
    s=App.openDocument(path).getObject(name).Shape
    f=[f for f in s.Faces if abs(f.normalAt(0,0).z)>0.99 and f.BoundBox.ZMax>s.BoundBox.ZMax-1e-3][0]
    return f, [[(p.x,p.y) for p in w.discretize(Deflection=0.02)] for w in f.Wires]
f1,w1=wires("/home/buralien/projects/gladiator-cad/cad/body-v3/archive/deck-fit-coupon-r3-20261208/Gladiator_V3_Deck_Fit_Coupon_R3.FCStd","FitPlate_R3")
f2,w2=wires("/home/buralien/projects/gladiator-cad/cad/body-v3/archive/deck-fit-coupon-r4-20261209/Gladiator_V3_Deck_Fit_Coupon_R4.FCStd","FitPlate_R4")
print("added:",[(round(x.BoundBox.Center.x,1),round(x.BoundBox.Center.y,1),round(x.Area,1)) for x in f2.cut(f1).Faces if x.Area>0.05])
print("removed:",[(round(x.BoundBox.Center.x,1),round(x.BoundBox.Center.y,1),round(x.Area,1)) for x in f1.cut(f2).Faces if x.Area>0.05])
json.dump({"old":w1,"new":w2},open("/home/buralien/projects/gladiator-cad/cad/body-v3/archive/deck-fit-coupon-r4-20261209/outlines.json","w"))
