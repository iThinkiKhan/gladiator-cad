"""A22: every lid screw mount in both sponsons grows out of the wall on a slope. Env: M (A21 FCStd), OUT. freecadcmd.
1. the slopes under three mounts per side stood about 1 mm off the outer wall and started in mid-air: the gap is filled.
2. the round ends stuck out 5 to 6 mm with a flat underside: the slope now runs on to the tip."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import MeshPart
OUT=os.environ["OUT"]+"/"; d=A.openDocument(os.environ["M"],True); say=lambda *a:print("GG",*a,flush=True)
F={o.Name:o.Shape for o in d.Objects if o.TypeId=="Part::Feature" and not o.Shape.isNull() and o.Shape.Solids}
nose=lambda y:(.90,50.0,60.45,y-4.1,y+4.1); main=lambda y:(1.15,53.0,57.0,y-3.55,y+3.55)
FIX={"Sponson_L":(-59.0,1,[nose(118),nose(144),main(98)]),"Sponson_R":(138.1,-1,[nose(118),main(98),main(-4.5)])}
K=.90                                                 # rise per mm out: 42 degrees from level, as steep as the old slopes or steeper
def ramp(tip,zb,r,y,wall,s,top=None):                          # s: direction from the wall to the tip
    tip-=s*.08; r-=.08; c=tip-s*r; w=wall-s*.12;       # .08 inside the mount outline: no shared faces
    o=cyl(r,60,(c,y,20)).fuse(box(min(c,w),y-r,20,max(c,w),y+r,80))
    L=abs(tip-w); up=[(tip,zb+.4),(w,zb+.4)] if top is None else [(tip,zb+.4),(top[0],zb+.4),(top[0],top[1]),(w,top[1])]
    return o.common(prism_y([(tip,zb)]+up+[(w,zb-K*L)],y-r-1,y+r+1))
for n,fn in (("Sponson_L","02_Sponson_Left_x1.stl"),("Sponson_R","03_Sponson_Right_x1.stl")):
    xw,s,L=FIX[n]; S0=F[n]; e=.12; add=[]
    for g,zt,top,y0,y1 in L: add.append(prism_y([(xw-s*e,zt-g-e),(xw+s*g,zt),(xw+s*(g+.25),zt+.25),(xw+s*(g+.25),top),(xw-s*e,top)],y0,y1))
    for f in S0.Faces:
        b=f.BoundBox
        if f.Surface.__class__.__name__!="Plane" or b.ZLength>1e-4 or not 55<b.ZMin<59 or f.normalAt(0,0).z>-.9 or f.Area<8: continue
        yc=b.Center.y; near=lambda l:min(l,key=lambda q:abs(q-yc)); out=(b.Center.x<-30) if s>0 else (b.Center.x>110)
        q=s if out else -s; tip=b.XMax if q>0 else b.XMin
        if abs(b.ZMin-55.5)<.01: r,y=4.6,near((118,144))
        elif abs(b.ZMin-58.3)<.1: r,y=b.YLength/2,yc
        elif b.YMin>147: continue                     # already joined on two sides, sticks out 3.5 mm
        else: r,y=3.7,near((98,-4.5))
        # wall inner face on this side: first solid met going outwards 6 mm below the mount, beside it
        if out: wall=xw
        else:
            ray=[S0.common(box(min(tip,tip-q*16),y+k-.05,b.ZMin-z-.05,max(tip,tip-q*16),y+k+.05,b.ZMin-z)) for z in(5,8,11) for k in(-r+.3,0,r-.3)]
            wx=[min((p.BoundBox.XMin if q<0 else -p.BoundBox.XMax) for p in t.Solids) for t in ray if t.Solids]; wall=sorted(wx)[-1]*(1 if q<0 else -1)
        t=ramp(tip,b.ZMin,r,y,wall,q,(131.0,56.8) if r<3 else None);      # the small pad: stay under the screw bore of the mount behind it
        add.append(t); say(n,"ramp tip %.1f y %.1f underside %.1f wall %.2f low end %.1f"%(tip,y,b.ZMin,wall,t.BoundBox.ZMin))
    S=S0.fuse(add).removeSplitter(); S=S.Solids[0] if len(S.Solids)==1 else S
    # mounts keep their screw bores: nothing may be added inside them
    df=S.cut(S0); say(n,"solids",len(S.Solids),"valid",S.isValid(),"volume",round(S0.Volume),"->",round(S.Volume),"removed",round(S0.cut(S).Volume,4),"lowest added",round(df.BoundBox.ZMin,1),"highest",round(df.BoundBox.ZMax,1))
    say("  bbox same",all(abs(getattr(S.BoundBox,k)-getattr(S0.BoundBox,k))<1e-6 for k in("XMin","XMax","YMin","YMax","ZMin","ZMax")))
    H=[];near=[]
    for m,o in F.items():
        if m==n or not df.BoundBox.intersect(o.BoundBox): continue
        v=sum(a.common(b).Volume for a in df.Solids for b in o.Solids if a.BoundBox.intersect(b.BoundBox))
        if v>.01: H.append((m,round(v,2)))
        else:
            g=df.distToShape(o)[0]
            if g<2: near.append((m,round(g,2)))
    say("  hits",H,"closer than 2 mm",near)
    S.exportBrep(OUT+n+".brep"); q=S.copy(); b=q.BoundBox; q.translate(V(-b.XMin,-b.YMin,-b.ZMin)); m=MeshPart.meshFromShape(Shape=q,LinearDeflection=.02,AngularDeflection=.2,Relative=False); m.write(OUT+fn); say(fn,"closed",m.isSolid(),"parts",m.countComponents(),"self-cross",m.hasSelfIntersections())
os._exit(0)
