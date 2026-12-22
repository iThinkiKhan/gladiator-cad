import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pod import *
d=A.openDocument(os.environ["DOC"]); P,B=pod(),board()
for n in ("Front_L","Front_R","Rear_L","Rear_R"):
    p,t=d.getObject("Pod_"+n),d.getObject("ToF_"+n); print("GG",n,abs(p.Shape.Volume-P.Volume)<.01,abs(t.Shape.Volume-B.Volume)<.01,p.Shape.isValid(),round(p.Shape.common(t.Shape).Volume,3),"|",t.Label)
print("GG objects",len(d.Objects),"invalid",[o.Name for o in d.Objects if not o.isValid()])
for n in ("Front_L","Front_R","Rear_L","Rear_R"):
    for i in "12":
        a,b=d.getObject("S_Drop_sensor_%s_%s"%(n,i)),d.getObject("I_Drop_sensor_%s_%s"%(n,i)); p=d.getObject("Pod_"+n).Shape
        print("GG",a.Label,"| overlap with pod",round(a.Shape.common(p).Volume,3),"| insert bite",round(b.Shape.common(p).Volume,3))
