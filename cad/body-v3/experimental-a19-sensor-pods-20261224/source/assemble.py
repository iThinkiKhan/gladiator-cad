"""A19 = A18 FCStd with the R2 sensor pods, the real VL53L0X board, and soldered wires on the left rear board. Env: BASE (A18 FCStd), ROOT (A19 folder), WORK. Run in freecad under xvfb-run."""
import os,sys,json,traceback; R=os.environ["ROOT"]+"/"; W=os.environ["WORK"]+"/"; sys.path.insert(0,R+"source")
import FreeCADGui as G
from pod import *
def say(*a): open(W+"a19.txt","a").write("GG "+" ".join(map(str,a))+"\n")
COL={"VIN":(.9,.1,.1),"GND":(.1,.1,.1),"SCL":(.98,.8,.1),"SDA":(.1,.35,.95),"XSHUT":(.1,.7,.25)}
def bare():                       # board without header: wires are soldered straight in
    q=comp([pcb(),box(-2.2,-CHIP-1.2,-1,2.2,-CHIP+1.2,0)]+[cyl(.8,1.0,(-6.35+i*2.54,PIN,-1.0)) for i in (0,1,2,3,5)]); q.translate(V(0,Y0,0)); return q
def wire(q):
    a,arcs,z=q; e=[]; c=V(*a)
    for s,m,t in arcs:
        s,m,t=V(*s),V(*m),V(*t)
        if (s-c).Length>1e-4: e.append(Part.makeLine(c,s))
        e.append(Part.Arc(s,m,t).toShape()); c=t
    e.append(Part.makeLine(c,V(*z))); w=Part.Wire(e)
    return w.makePipeShell([Part.Wire(Part.makeCircle(.65,V(*a),e[0].tangentAt(e[0].FirstParameter)))],True,True)
def go():
    d=A.openDocument(os.environ["BASE"]); n0=len(d.Objects); P=pod()
    for n in ("Front_L","Front_R","Rear_L","Rear_R"):
        o=d.getObject("Pod_"+n); pl=o.Placement; o.Shape=P; o.Placement=pl
        t=d.getObject("ToF_"+n); b=bare() if n=="Rear_L" else board(); t.Shape=b; t.Placement=pl.multiply(PB).multiply(b.Placement)   # keep the board offset inside the pod
        t.Label=t.Label.split(" | ")[0]+" | VL53L0X board 24.7 x 10.3, from photo"+(", wires soldered, no header" if n=="Rear_L" else "")
        for i in (0,1):
            for pre,f in (("S_",screw),("I_",insert)): x=d.getObject(pre+"Drop_sensor_%s_%d"%(n,i+1)); x.Shape=f(i); x.Placement=pl.multiply(PB)
    old=d.getObject("Run_Drop_rear_left_Rail"); g=old.InList[0]; vis=old.ViewObject.Visibility; d.removeObject(old.Name); add=[]
    for n,q in json.load(open(R+"source/wires.json")).items():
        o=d.addObject("Part::Feature","Run_Drop_rear_left_"+n); o.Shape=wire(q); o.Label="Drop rear left "+n+" | 1.3 mm wire soldered to the board, under the USB plugs"; o.ViewObject.ShapeColor=COL[n]; o.ViewObject.LineWidth=1; o.ViewObject.Visibility=vis; g.addObject(o); add.append((o.Name,o.Shape.isValid(),round(o.Shape.Volume)))
    d.READ_ME.Text="A19 | SENSOR PODS\n\nA18 with new drop-off sensor pods made for the real VL53L0X board, and soldered wires on the left rear sensor. See README.md in the A19 folder.\n"
    d.recompute(); d.saveAs(R+"Gladiator_A19_Sensor_Pods.FCStd"); say("objects",n0,"->",len(d.Objects),"runs group",g.Label,"visible",vis,add,"invalid",[o.Name for o in d.Objects if not o.isValid()])
try: go(); say("ok")
except Exception: say(traceback.format_exc())
os._exit(0)
