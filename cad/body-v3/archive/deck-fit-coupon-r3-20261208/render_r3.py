import FreeCAD as App, Part, json
D="/home/buralien/projects/gladiator-cad/cad/body-v3/archive/deck-fit-coupon-r3-20261208"
def wires(path,name):
    s=App.openDocument(path).getObject(name).Shape
    f=[f for f in s.Faces if abs(f.normalAt(0,0).z)>0.99 and f.BoundBox.ZMax>s.BoundBox.ZMax-1e-3][0]
    return s, f, [[(p.x,p.y) for p in w.discretize(Deflection=0.02)] for w in f.Wires]
s1,f1,w1=wires("/home/buralien/projects/gladiator-cad/cad/body-v3/archive/deck-fit-coupon-r2-20261208/Gladiator_V3_Deck_Fit_Coupon_R2.FCStd","FitPlate_R2")
s2,f2,w2=wires(D+"/Gladiator_V3_Deck_Fit_Coupon_R3.FCStd","FitPlate_R3")
# area difference regions (2D) between R1 and R2 faces
a=f1.copy(); a.translate(App.Vector(0,0,-a.BoundBox.ZMin)); b=f2.copy(); b.translate(App.Vector(0,0,-b.BoundBox.ZMin))
add=b.cut(a); rem=a.cut(b)
diff=[(round(x.BoundBox.Center.x,1),round(x.BoundBox.Center.y,1),round(x.Area,1)) for x in add.Faces]
gone=[(round(x.BoundBox.Center.x,1),round(x.BoundBox.Center.y,1),round(x.Area,1)) for x in rem.Faces]
print("material added (x,y,area):",diff); print("material removed:",gone)
json.dump({"r1":w1,"r2":w2},open(D+"/outlines.json","w"))
