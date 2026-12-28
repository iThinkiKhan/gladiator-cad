"""A23: the middle spine tab of both sponsons is looser, so front and rear tabs alone locate the sponson. Env: M (A22 FCStd), OUT. freecadcmd.
Slanted sides 0.25 mm in, back 0.2 mm in, screw counterbore 6.6 -> 6.2 (keeps 0.7 mm behind the screw head). Lower 45 degree seat unchanged."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import MeshPart
OUT=os.environ["OUT"]+"/"; d=A.openDocument(os.environ["M"],True); say=lambda *a:print("GG",*a,flush=True)
F={o.Name:o.Shape for o in d.Objects if o.TypeId=="Part::Feature" and not o.Shape.isNull() and o.Shape.Solids}
Y=70.5; SIDE,BACK=.25,.20; k=2.2/8.0; q=math.hypot(1,k)*SIDE            # side slope; sideways shift for SIDE measured square to the face
def eased():                                                              # left side coordinates
    c=[]
    for s in(1,-1):
        w=lambda x,o:Y+s*(6.5+k*(x-2.0)-q+o)
        c.append(prism_z([(1.8,w(2.0,0)),(2.0,w(2.0,0)),(11,w(11,0)),(11,w(11,3)),(1.8,w(2.0,3))],50,65))   # from 1.8: the neck too
    c.append(box(10-BACK,Y-11,50,11,Y+11,65)); return c
for n,fn in(("Sponson_L","02_Sponson_Left_x1.stl"),("Sponson_R","03_Sponson_Right_x1.stl")):
    S0=F[n]; T=eased(); ring=cyl(3.4,3,(6,Y,61.5)).cut(cyl(3.1,3,(6,Y,61.5)))
    if n=="Sponson_R": T=[turn(t) for t in T]; ring=turn(ring)
    S=cut(S0.fuse(ring).removeSplitter(),T).removeSplitter(); S,rest=solid(S)
    a,b=S.cut(S0),S0.cut(S); say(n,"valid",S.isValid(),"rest",rest,"removed",round(b.Volume,1),"added",round(a.Volume,1))
    for t,g in(("removed",b),("added",a)): bb=g.BoundBox; say("  ",t,"x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f"%(bb.XMin,bb.XMax,bb.YMin,bb.YMax,bb.ZMin,bb.ZMax))
    x0=1.9 if n=="Sponson_L" else 67.9
    for y in LUGS:
        cl=lambda s,o:s.common(box(x0-o,y-12-o,60,x0+9.2+o,y+12+o,64)); tb=S.common(box(1.81 if n=="Sponson_L" else 69,y-12,52,10 if n=="Sponson_L" else 77.19,y+12,64)); sk=cl(F["Spine"],3); up=tb.common(box(0,y-12,60,80,y+12,64)); mv=lambda dx,dy:sum(a.common(b).Volume for a in up.translated(V(dx,dy,0)).Solids for b in sk.Solids); play=lambda ux,uy:max([i*.02 for i in range(60) if mv(ux*i*.02,uy*i*.02)<1e-4]); say("   tab play alone, mm: front",round(play(0,1),2),"rear",round(play(0,-1),2),"right",round(play(1,0),2),"left",round(play(-1,0),2)); say("   gap to spine at",y,round(cl(S,0).distToShape(cl(F["Spine"],3))[0],3),"screw",round(S.distToShape(F["S_Sponson_to_spine_Y%d_6_%s_61p5_%s"%(int(y),("%g"%y).replace(".","p"),n[-1])])[0],3))
    S.exportBrep(OUT+n+".brep"); m=S.copy(); b=m.BoundBox; m.translate(V(-b.XMin,-b.YMin,-b.ZMin)); m=MeshPart.meshFromShape(Shape=m,LinearDeflection=.02,AngularDeflection=.2,Relative=False); m.write(OUT+fn); say(fn,"closed",m.isSolid(),"parts",m.countComponents(),"self-cross",m.hasSelfIntersections())
os._exit(0)
