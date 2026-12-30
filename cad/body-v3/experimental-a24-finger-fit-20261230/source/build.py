"""A24: all three spine tabs of both sponsons looser, for finger fit in the printed spine. Env: M (A23 FCStd), OUT, GAP (front/rear gap per side), TAG. freecadcmd.
Front/rear: flanks from 0.17 to GAP, back from 0.2 to 0.35. Middle: flanks GAP + 0.15, back 0.4 as in A23. Rear corners of every tab cut 0.6 mm so they clear the socket corners.
Screw counterbore 6.2 on all three, so 0.65 mm or more stays behind the head. 45 degree seat, screw positions, outside unchanged."""
import sys,os,functools; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import MeshPart
print=functools.partial(print,flush=True); say=lambda *a:print("GG",*a)
OUT=os.environ["OUT"]+"/"; GAP=float(os.environ["GAP"]); TAG=os.environ.get("TAG",""); os.makedirs(OUT,exist_ok=True)
d=A.openDocument(os.environ["M"],True); SP=d.Spine.Shape; k=2.2/8.0; n=math.hypot(1,k); C=.6
def half(x,g): return 6.7+k*(x-2.0)-g*n                                   # socket half width is 6.7 at x 2.0; g = gap square to the flank
def eased(Y):
    g,bk=(GAP+.15,9.8) if Y==70.5 else (GAP,9.85); c=[box(bk,Y-11,50,11,Y+11,65)]
    for s in(1,-1):
        w=lambda x,o=0:Y+s*(half(x,g)+o)
        c.append(prism_z([(1.8,w(2.0)),(2.0,w(2.0)),(11,w(11)),(11,w(11,3)),(1.8,w(2.0,3))],50,65))
        c.append(prism_z([(bk-C,w(bk-C)),(bk,w(bk)-s*C),(bk+1,w(bk)-s*C),(bk+1,w(bk,3)),(bk-C,w(bk,3))],50,65))
    return c
def strip(S,marks):
    q=max(S.common(box(-3.2,16,44,12,125,66)).Solids,key=lambda q:q.Volume); b=q.BoundBox
    for i in range(marks): q=q.cut(box(b.XMin-1,50+i*5,40,b.XMin+1.0,52+i*5,70))
    return max(q.Solids,key=lambda q:q.Volume)
def save(s,f):
    m=s.copy(); b=m.BoundBox; m.translate(V(-b.XMin,-b.YMin,-b.ZMin)); m=MeshPart.meshFromShape(Shape=m,LinearDeflection=.02,AngularDeflection=.2,Relative=False); m.write(OUT+f); say(f,"closed",m.isSolid(),"parts",m.countComponents(),"self-cross",m.hasSelfIntersections(),[round(v,1) for v in(b.XLength,b.YLength,b.ZLength)])
for nm,fn in(("Sponson_L","02_Sponson_Left_x1.stl"),("Sponson_R","03_Sponson_Right_x1.stl")):
    if TAG and nm=="Sponson_R": continue
    R=nm=="Sponson_R"; S0=d.getObject(nm).Shape; T=[c for y in LUGS for c in eased(y)]
    ring=[cyl(3.4,3,(6,y,61.5)).cut(cyl(3.1,3,(6,y,61.5))) for y in LUGS]
    if R: T=[turn(t) for t in T]; ring=[turn(r) for r in ring]
    S=cut(S0.fuse(ring).removeSplitter(),T).removeSplitter(); S,rest=solid(S); a,b=S.cut(S0),S0.cut(S)
    say(nm,"valid",S.isValid(),"rest",rest,"removed",round(b.Volume,1),"added",round(a.Volume,1),"overlap spine",round(S.common(SP).Volume,4))
    for t,g in(("removed",b),("added",a)): bb=g.BoundBox; say("  ",t,"x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f"%(bb.XMin,bb.XMax,bb.YMin,bb.YMax,bb.ZMin,bb.ZMax))
    for y in LUGS:
        r=-1 if R else 1; c=(79-6 if R else 6)
        tb=S.common(box(69 if R else 1.81,y-12,60,77.19 if R else 10,y+12,64)); sk=SP.common(box(65 if R else -1,y-15,60,80 if R else 14,y+15,64))
        hit=lambda dx,dy:sk.common(tb.translated(V(dx,dy,0))).Volume>1e-4
        def play(ux,uy):
            for i in range(1,80):
                if hit(ux*i*.02,uy*i*.02): return round((i-1)*.02,2)
        say("   Y",y,"play front",play(0,1),"rear",play(0,-1),"in",play(r,0),"screw",round(S.distToShape(d.getObject("S_Sponson_to_spine_Y%d_6_%s_61p5_%s"%(int(y),("%g"%y).replace(".","p"),nm[-1])).Shape)[0],3))
    if not TAG: S.exportBrep(OUT+nm+".brep"); save(S,fn)
    if not R:
        q=strip(S,1 if not TAG else 2); say("strip g",round(q.Volume*1.24/1000,1),"overlap spine",round(q.common(SP).Volume,4)); save(q,os.environ["STRIP"]); q.exportBrep(OUT+"strip.brep")
        # lift path: straight up out of the spine
        say("lifts out",[z for z in(.2,.5,1,2,4,7,10,14) if S.translated(V(0,0,z)).common(SP).Volume>1e-3] or "free")
os._exit(0)
